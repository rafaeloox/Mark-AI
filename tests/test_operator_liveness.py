import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from mark_core.cognition.intent import Gate, Intent
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.runtime import SupervisedRuntime
from mark_core.security.control import Cancelled
from mark_core.security.operator import require_operator
from mark_core.security.persistent import PersistentStopSupervisor
from mark_core.security.process import ProcessSupervisor
from tests.operator_fixture import running_operator


@unittest.skipUnless(sys.platform == 'linux', 'Linux operator support required')
class OperatorLivenessTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root/'operator.sock'
        self.controller = PersistentStopSupervisor.initialize(self.root/'control.db')
        self.uid = os.geteuid()

    def check(self):
        require_operator(self.path, server_uid=self.uid, epoch=self.controller.epoch)

    def sample(self, intent=Intent(True)):
        p = Principal('lab', 'tester', Audience.INTERNAL,
                      frozenset({Grant('Neko', 'general', Effort.LOW)}), laboratory=True)
        r = Request('lab', 'Neko', 'general', Effort.LOW)
        runtime = SupervisedRuntime(self.controller, operator_socket=self.path, operator_uid=self.uid)
        return runtime.sample_verified(p, r, [65], task_id='sample', intent=intent, max_new_tokens=1)

    def test_missing_service_blocks_launch_and_admission(self):
        with patch('mark_core.security.process.subprocess.Popen', side_effect=AssertionError('Unexpected launch')):
            with self.assertRaises(Cancelled):
                self.sample()
            self.assertIs(self.sample(Intent(False)).gate, Gate.CLARIFY)
        self.assertFalse(self.controller.admit('sample').cancelled)

    def test_wrong_controller_and_stopped_controller(self):
        wrong = PersistentStopSupervisor.initialize(self.root/'wrong.db')
        with running_operator(self.path, wrong):
            with self.assertRaises(Cancelled):
                self.check()
        with running_operator(self.path, self.controller):
            self.check()
            self.controller.stop_all()
            with self.assertRaises(Cancelled):
                self.check()

    def test_service_loss_during_execution_retires_task(self):
        with running_operator(self.path, self.controller):
            calls = 0
            def check():
                nonlocal calls
                calls += 1
                if calls == 2:
                    self.path.unlink()
                self.check()
            runner = ProcessSupervisor(self.controller, (sys.executable, '-c', 'import time; time.sleep(30)'),
                                       liveness=check)
            with self.assertRaises(Cancelled):
                runner.run('worker', verify=lambda _: True)
        self.assertEqual(calls, 2)
        with self.assertRaises(Cancelled):
            self.controller.admit('child', parent='worker')

    def test_service_loss_during_verification_rejects_result(self):
        with running_operator(self.path, self.controller):
            runner = ProcessSupervisor(self.controller, (sys.executable, '-c', 'print("ok")'), liveness=self.check)
            def verify(_):
                self.path.unlink()
                return True
            with self.assertRaises(Cancelled):
                runner.run('worker', verify=verify)
        with self.assertRaises(Cancelled):
            self.controller.complete_task('worker')

    def test_uid_mismatch_and_success(self):
        with running_operator(self.path, self.controller):
            with self.assertRaises(Cancelled):
                require_operator(self.path, server_uid=(self.uid+1)%(2**32-1), epoch=self.controller.epoch)
            self.assertIs(self.sample().gate, Gate.DELIVER)

    def test_actual_service_death_kills_running_child(self):
        service = subprocess.Popen([sys.executable, '-m', 'mark_core.security.operator', 'serve',
                                    str(self.root/'control.db'), str(self.path), '--uid', str(self.uid)],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        marker = self.root/'pid'
        code = (f'import os,time,pathlib; p=pathlib.Path({str(marker)!r}); '
                'tmp=p.with_suffix(".tmp"); tmp.write_text(str(os.getpid())); tmp.replace(p); time.sleep(30)')
        try:
            until = time.monotonic()+3
            while True:
                try:
                    self.check()
                    break
                except Cancelled:
                    if service.poll() is not None or time.monotonic() >= until:
                        raise
                    time.sleep(0.01)
            runner = ProcessSupervisor(self.controller, (sys.executable, '-c', code), liveness=self.check)
            with ThreadPoolExecutor(1) as pool:
                future = pool.submit(runner.run, 'child-process', verify=lambda _: True)
                until = time.monotonic()+3
                while not marker.exists() and not future.done() and time.monotonic() < until:
                    time.sleep(0.01)
                self.assertTrue(marker.exists())
                pid = int(marker.read_text())
                service.terminate()
                service.wait(timeout=3)
                with self.assertRaises(Cancelled):
                    future.result(timeout=3)
                with self.assertRaises(ProcessLookupError):
                    os.kill(pid, 0)
            with self.assertRaises(Cancelled):
                self.controller.admit('descendant', parent='child-process')
        finally:
            if service.poll() is None:
                service.kill()
            service.wait(timeout=3)
