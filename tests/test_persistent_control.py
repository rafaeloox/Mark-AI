from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mark_core.cognition.intent import Gate, Intent, Risk
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.neural.decoder import SyntheticDecoder
from mark_core.runtime import DevelopmentRuntime
from mark_core.security.control import Cancelled
from mark_core.security.persistent import PersistentStopSupervisor


class PersistentControlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'control.db'
        self.s = PersistentStopSupervisor.initialize(self.path)

    def test_independent_process_global_stop(self):
        token = self.s.admit('root')
        subprocess.run([sys.executable, '-m', 'mark_core.security.switch_off', str(self.path)],
                       check=True, timeout=10)
        self.assertTrue(token.cancelled)
        reopened = PersistentStopSupervisor(self.path)
        with self.assertRaises(Cancelled):
            reopened.admit('new')
        reopened.stop_all()
        with self.assertRaises(FileExistsError):
            PersistentStopSupervisor.initialize(self.path)

    def test_cross_process_cascade(self):
        root = self.s.admit('root')
        other = PersistentStopSupervisor(self.path)
        child = other.admit('child', parent='root')
        unrelated = other.admit('unrelated')
        subprocess.run([sys.executable, '-m', 'mark_core.security.switch_off', str(self.path),
                        '--task', 'root'], check=True, timeout=10)
        self.assertTrue(root.cancelled and child.cancelled)
        self.assertFalse(unrelated.cancelled)
        with self.assertRaises(Cancelled):
            other.admit('grandchild', parent='child')
        with self.assertRaises(ValueError):
            other.admit('root')

    def test_missing_or_replaced_controller_fails_closed(self):
        token = self.s.admit('old')
        self.path.unlink()
        self.assertTrue(token.cancelled)
        with self.assertRaises(Cancelled):
            PersistentStopSupervisor(self.path)
        fresh = PersistentStopSupervisor.initialize(self.path)
        self.assertFalse(fresh.admit('fresh').cancelled)
        self.assertTrue(token.cancelled)
        with self.assertRaises(Cancelled):
            self.s.admit('new')

    def test_identity_pin_and_registry_bound(self):
        token = self.s.admit('old')
        self.path.unlink()
        fresh = PersistentStopSupervisor.initialize(self.path)
        fresh.admit('old')
        self.assertTrue(token.cancelled)
        with patch('mark_core.security.persistent.MAX_TASKS', 1):
            with self.assertRaises(Cancelled):
                fresh.admit('extra')

    def test_corrupted_controller_fails_closed(self):
        token = self.s.admit('old')
        self.path.write_bytes(b'not sqlite')
        self.assertTrue(token.cancelled)
        with self.assertRaises(Cancelled):
            PersistentStopSupervisor(self.path)

    def test_concurrent_duplicate_admission(self):
        other = PersistentStopSupervisor(self.path)
        def attempt(supervisor):
            try:
                return supervisor.admit('same')
            except ValueError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, (self.s, other)))
        self.assertEqual(sum(token is not None for token in results), 1)
        self.s.stop_all()
        self.assertTrue(next(token for token in results if token is not None).cancelled)

    def test_guarded_runtime(self):
        runtime = DevelopmentRuntime(SyntheticDecoder.create(), self.s)
        principal = Principal('lab', 'tester', Audience.INTERNAL,
                              frozenset({Grant('Neko', 'general', Effort.LOW)}), laboratory=True)
        request = Request('lab', 'Neko', 'general', Effort.LOW)
        for intent, gate in ((Intent(False), Gate.CLARIFY),
                             (Intent(True, decision_needed=True), Gate.CLARIFY),
                             (Intent(True, risk=Risk.ELEVATED), Gate.APPROVAL_REQUIRED),
                             (Intent(True, risk=Risk.PROHIBITED), Gate.BLOCKED)):
            with patch.object(runtime, 'inspect_profile', side_effect=AssertionError('Unexpected compute')):
                result = runtime.inspect_verified(principal, request, [1], task_id='blocked', intent=intent)
                self.assertIs(result.gate, gate)
                self.assertIsNone(result.inspection)
        result = runtime.inspect_verified(principal, request, [1, 2], task_id='ok', intent=Intent(True))
        self.assertIs(result.gate, Gate.DELIVER)
        self.assertEqual(len(result.inspection.logits), 2)
        self.s.stop_all()
        with self.assertRaises(Cancelled):
            runtime.inspect_verified(principal, request, [1], task_id='new', intent=Intent(True))

    def test_guarded_output_rejects_bad_shape_and_nonfinite(self):
        from dataclasses import replace
        runtime = DevelopmentRuntime(SyntheticDecoder.create(), self.s)
        principal = Principal('lab', 'tester', Audience.INTERNAL,
                              frozenset({Grant('Neko', 'general', Effort.LOW)}), laboratory=True)
        request = Request('lab', 'Neko', 'general', Effort.LOW)
        good = runtime.inspect_profile(principal, request, [1], task_id='good')
        for rows in ([[0.]], [[float('nan')]*259], [[True]*259], [None], None):
            with patch.object(runtime, 'inspect_profile', return_value=replace(good, logits=rows)):
                result = runtime.inspect_verified(principal, request, [1], task_id='bad', intent=Intent(True))
                self.assertIs(result.gate, Gate.INCOMPLETE)
                self.assertIsNone(result.inspection)
