import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from mark_core.security.control import Cancelled
from mark_core.security.persistent import PersistentStopSupervisor
from mark_core.security.process import ProcessFailure, ProcessSupervisor


@unittest.skipUnless(os.name == 'posix', 'POSIX pipe support required')
class ProcessSupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'control.db'
        self.controller = PersistentStopSupervisor.initialize(self.path)

    def runner(self, code, **limits):
        return ProcessSupervisor(self.controller, (sys.executable, '-c', code), **limits)

    def test_success_and_retirement(self):
        result = self.runner('print("ok")').run('task', verify=lambda data: data == b'ok\n')
        self.assertEqual(result, b'ok\n')
        with self.assertRaises(Cancelled):
            self.controller.admit('child', parent='task')
        with self.assertRaises(ValueError):
            self.controller.admit('task')

    def test_output_cap_and_bad_exit(self):
        for task, code in (('large', 'print("x"*10000)'), ('exit', 'raise SystemExit(1)')):
            with self.assertRaises(ProcessFailure):
                self.runner(code, max_bytes=32).run(task, verify=lambda _: True)
            with self.assertRaises(Cancelled):
                self.controller.admit(task+'child', parent=task)

    def test_timeout_noncooperative(self):
        start = time.monotonic()
        with self.assertRaises(ProcessFailure):
            self.runner('import time; time.sleep(30)', timeout=0.1).run('timeout', verify=lambda _: True)
        self.assertLess(time.monotonic()-start, 3)

    def test_stop_during_verification_blocks_acceptance(self):
        def verify(_):
            PersistentStopSupervisor(self.path).stop_all()
            return True
        with self.assertRaises(Cancelled):
            self.runner('print("ok")').run('task', verify=verify)

    def test_rejected_result(self):
        with self.assertRaises(ProcessFailure):
            self.runner('print("bad")').run('task', verify=lambda _: False)
        with self.assertRaises(Cancelled):
            self.controller.admit('child', parent='task')

    def test_cross_process_stop_kills_direct_child(self):
        marker = Path(self.tmp.name) / 'pid'
        code = (f'import os,time,pathlib; p=pathlib.Path({str(marker)!r}); '
                'tmp=p.with_suffix(".tmp"); tmp.write_text(str(os.getpid())); tmp.replace(p); time.sleep(30)')
        errors = []
        def run():
            try:
                self.runner(code).run('task', verify=lambda _: True)
            except Exception as exc:
                errors.append(exc)
        thread = threading.Thread(target=run)
        thread.start()
        try:
            until = time.monotonic()+3
            while not marker.exists() and time.monotonic()<until:
                time.sleep(0.01)
            self.assertTrue(marker.exists())
            pid = int(marker.read_text())
            subprocess.run([sys.executable, '-m', 'mark_core.security.switch_off', str(self.path)], check=True, timeout=3)
            thread.join(3)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(errors), 1)
            self.assertIsInstance(errors[0], Cancelled)
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)
        finally:
            self.controller.stop_all()
            thread.join(6)

    def test_complete_rejects_stopped_lineage(self):
        self.controller.admit('root')
        self.controller.admit('child', parent='root')
        self.controller.stop_task('root')
        with self.assertRaises(Cancelled):
            self.controller.complete_task('child')

    def test_controller_loss_rejects_completion(self):
        def verify(_):
            self.path.unlink()
            return True
        with self.assertRaises(Cancelled):
            self.runner('print("ok")').run('task', verify=verify)
