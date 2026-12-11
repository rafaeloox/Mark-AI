import json
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from mark_core.cognition.intent import Gate, Intent, Risk
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.neural.decoder import SyntheticDecoder
from mark_core.neural.sampling import SamplingConfig, generate_tokens
from mark_core.runtime import SupervisedRuntime
from mark_core.security.control import Cancelled
from mark_core.security.persistent import PersistentStopSupervisor
from mark_core.security.process import ProcessFailure, ProcessSupervisor
from tests.operator_fixture import running_operator


@unittest.skipUnless(sys.platform == 'linux', 'Linux worker support required')
class SupervisedRuntimeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.controller = PersistentStopSupervisor.initialize(Path(tmp.name)/'control.db')
        path = self.enterContext(running_operator(Path(tmp.name)/'operator.sock', self.controller))
        self.runtime = SupervisedRuntime(self.controller, operator_socket=path, operator_uid=os.geteuid())
        self.p = Principal('lab', 'tester', Audience.INTERNAL,
                           frozenset({Grant('Neko', 'general', Effort.LOW)}), laboratory=True)
        self.r = Request('lab', 'Neko', 'general', Effort.LOW)

    def run_sample(self, task='task', **kwargs):
        params = dict(task_id=task, intent=Intent(True), max_new_tokens=3)
        params.update(kwargs)
        return self.runtime.sample_verified(self.p, self.r, [257, 65], **params)

    def test_real_worker_parity(self):
        for i, config in enumerate((SamplingConfig(), SamplingConfig(1, 5, 42))):
            actual = self.run_sample(str(i), config=config)
            self.assertIs(actual.gate, Gate.DELIVER)
            self.assertEqual(actual.result, generate_tokens(SyntheticDecoder.create(), [257,65],
                                                           max_new_tokens=3, config=config))

    def test_authorization_and_intent_precede_launch(self):
        with patch.object(self.runtime._runner, 'run', side_effect=AssertionError('Unexpected launch')):
            for intent, gate in ((Intent(False), Gate.CLARIFY), (Intent(True, decision_needed=True), Gate.CLARIFY),
                                 (Intent(True, risk=Risk.ELEVATED), Gate.APPROVAL_REQUIRED),
                                 (Intent(True, risk=Risk.PROHIBITED), Gate.BLOCKED)):
                self.assertIs(self.run_sample(intent=intent).gate, gate)
            with self.assertRaises(PermissionError):
                self.runtime.sample_verified(replace(self.p, grants=frozenset()), self.r, [1],
                                             task_id='denied', intent=Intent(True), max_new_tokens=1)
            with self.assertRaises(ValueError):
                self.run_sample(max_new_tokens=64)

    def test_output_verification_rejects_invalid_worker_data(self):
        for i, obj in enumerate(({'version':1,'token_ids':[256],'stop_reason':'eos'},
                                 {'version':1,'token_ids':[1],'stop_reason':'limit'},
                                 {'version':1,'token_ids':[258,1,2],'stop_reason':'limit'},
                                 {'version':True,'token_ids':[1,2,3],'stop_reason':'limit'})):
            raw = json.dumps(obj)
            self.runtime._runner = ProcessSupervisor(self.controller, (sys.executable,'-c',f'print({raw!r})'))
            with self.assertRaises(ProcessFailure):
                self.run_sample(str(i))

    def test_stop_before_acceptance(self):
        original = self.controller.complete_task
        def stop(task):
            self.controller.stop_all()
            original(task)
        with patch.object(self.controller, 'complete_task', side_effect=stop):
            with self.assertRaises(Cancelled):
                self.run_sample()
        with self.assertRaises(Cancelled):
            self.run_sample('next')

    def test_bounded_input_and_private_transport(self):
        runner = ProcessSupervisor(self.controller, (sys.executable, '-c', 'import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())'))
        self.assertEqual(runner.run('echo', verify=lambda b: b == b'abc', input_data=b'abc'), b'abc')
        with self.assertRaises(ValueError):
            runner.run('oversized', verify=lambda _: True, input_data=b'x'*4097)

    def test_worker_rejects_duplicate_fields(self):
        runner = ProcessSupervisor(self.controller, (sys.executable, '-m', 'mark_core.neural.worker'))
        with self.assertRaises(ProcessFailure):
            runner.run('duplicate', verify=lambda _: True, input_data=b'{"version":1,"version":1}')
