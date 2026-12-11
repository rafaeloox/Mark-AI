"""Exercise launch isolation and actual kernel-enforced worker ceilings."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mark_core.cognition.intent import Gate, Intent
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.runtime import SupervisedRuntime
from mark_core.security.persistent import PersistentStopSupervisor
from mark_core.security.process import ProcessSupervisor
from tests.operator_fixture import running_operator


@unittest.skipUnless(sys.platform == 'linux', 'Linux worker support required')
class WorkerHardeningTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.controller = PersistentStopSupervisor.initialize(self.root/'control.db')

    def test_shadow_package_and_pythonpath_are_ignored(self):
        shadow = self.root/'mark_core'
        shadow.mkdir()
        marker = self.root/'executed'
        payload = f'from pathlib import Path; Path({str(marker)!r}).touch(); raise RuntimeError("shadow")'
        (shadow/'__init__.py').write_text(payload)
        (self.root/'sitecustomize.py').write_text(payload)
        path = self.enterContext(running_operator(self.root/'operator.sock', self.controller))
        runtime = SupervisedRuntime(self.controller, operator_socket=path, operator_uid=os.geteuid())
        principal = Principal('lab', 'tester', Audience.INTERNAL,
                              frozenset({Grant('Neko','general',Effort.LOW)}), laboratory=True)
        request = Request('lab','Neko','general',Effort.LOW)
        cwd = os.getcwd()
        try:
            os.chdir(self.root)
            with patch.dict(os.environ, {'PYTHONPATH': str(self.root), 'PYTHONHOME': str(self.root)}):
                result = runtime.sample_verified(principal, request, [65], task_id='isolated',
                                                 intent=Intent(True), max_new_tokens=2)
        finally:
            os.chdir(cwd)
        self.assertIs(result.gate, Gate.DELIVER)
        self.assertFalse(marker.exists())

    def test_clean_environment_and_working_directory(self):
        code = 'import os,json; print(json.dumps([os.getenv("MARK_TEST_SECRET"),os.getcwd()]))'
        runner = ProcessSupervisor(self.controller, (sys.executable, '-I', '-S', '-c', code),
                                   clean_environment=True, cwd=str(self.root))
        with patch.dict(os.environ, {'MARK_TEST_SECRET': 'synthetic-fixture'}):
            raw = runner.run('environment', verify=lambda data: json.loads(data) == [None, str(self.root)])
        self.assertEqual(json.loads(raw), [None, str(self.root)])

    def test_resource_ceilings_and_actual_allocation_denial(self):
        code = '''import resource, mmap, json
from mark_core.security.limits import apply_worker_limits
apply_worker_limits()
limits = [resource.getrlimit(k) for k in (resource.RLIMIT_CORE, resource.RLIMIT_FSIZE, resource.RLIMIT_CPU, resource.RLIMIT_AS, resource.RLIMIT_NOFILE)]
try:
    mmap.mmap(-1, 512*1024*1024)
except (OSError, MemoryError):
    denied = True
else:
    denied = False
print(json.dumps([limits, denied]))'''
        runner = ProcessSupervisor(self.controller, (sys.executable, '-B', '-c', code))
        raw = runner.run('limits', verify=lambda _: True)
        limits, denied = json.loads(raw)
        for (soft, hard), maximum in zip(limits, (0, 0, 2, 256*1024*1024, 32), strict=True):
            self.assertTrue(0 <= soft == hard <= maximum)
        self.assertTrue(denied)

    def test_stricter_inherited_limits_preserved(self):
        code = '''import resource
from mark_core.security.limits import apply_worker_limits
resource.setrlimit(resource.RLIMIT_NOFILE, (16, 16))
apply_worker_limits()
assert resource.getrlimit(resource.RLIMIT_NOFILE) == (16, 16)
print('ok')'''
        runner = ProcessSupervisor(self.controller, (sys.executable, '-B', '-c', code))
        self.assertEqual(runner.run('inherited', verify=lambda x: x == b'ok\n'), b'ok\n')

    def test_invalid_launch_configuration(self):
        for kwargs in ({'clean_environment': 1}, {'cwd': '.'}, {'cwd': '/bad\x00path'}):
            with self.assertRaises(ValueError):
                ProcessSupervisor(self.controller, (sys.executable,), **kwargs)
