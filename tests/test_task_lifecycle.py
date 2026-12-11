import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from mark_core.security.control import Cancelled
from mark_core.security.persistent import PersistentStopSupervisor


class TaskLifecycleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'control.db'
        self.controller = PersistentStopSupervisor.initialize(self.path)

    def test_empty_registry_and_live_tasks_unchanged(self):
        snapshot = self.controller.registry_snapshot()
        self.assertEqual((snapshot.registered, snapshot.retired, snapshot.open_records), (0, 0, 0))
        self.assertFalse(snapshot.global_stopped)
        token = self.controller.admit('live')
        self.assertEqual(self.controller.reconcile_stopped(), 0)
        self.assertFalse(token.cancelled)
        self.assertEqual(self.controller.registry_snapshot().open_records, 1)

    def test_reconcile_cascade_without_affecting_unrelated_tasks(self):
        root = self.controller.admit('root')
        child = self.controller.admit('child', parent='root')
        grandchild = self.controller.admit('grandchild', parent='child')
        other = self.controller.admit('other')
        self.controller.stop_task('root')
        self.assertTrue(root.cancelled and child.cancelled and grandchild.cancelled)
        self.assertEqual(self.controller.registry_snapshot().open_records, 3)
        self.assertEqual(self.controller.reconcile_stopped(), 2)
        self.assertEqual(self.controller.reconcile_stopped(), 0)
        self.assertEqual(self.controller.registry_snapshot().open_records, 1)
        self.assertFalse(other.cancelled)
        with self.assertRaises(Cancelled):
            self.controller.complete_task('grandchild')
        with self.assertRaises(ValueError):
            self.controller.admit('child')

    def test_crashed_owner_record_requires_explicit_stop(self):
        code = ('import sys; from mark_core.security.persistent import PersistentStopSupervisor; '
                'PersistentStopSupervisor(sys.argv[1]).admit("orphan")')
        subprocess.run([sys.executable, '-c', code, str(self.path)], check=True, timeout=5)
        reopened = PersistentStopSupervisor(self.path)
        self.assertEqual(reopened.registry_snapshot().open_records, 1)
        self.assertEqual(reopened.reconcile_stopped(), 0)
        reopened.stop_task('orphan')
        self.assertEqual(reopened.registry_snapshot().open_records, 0)
        with self.assertRaises(ValueError):
            reopened.admit('orphan')

    def test_global_stop_reconciliation_persists_and_is_idempotent(self):
        token = self.controller.admit('root')
        self.controller.admit('child', parent='root')
        self.controller.stop_all()
        reopened = PersistentStopSupervisor(self.path)
        self.assertEqual(reopened.reconcile_stopped(), 2)
        self.assertEqual(self.controller.reconcile_stopped(), 0)
        snapshot = reopened.registry_snapshot()
        self.assertTrue(snapshot.global_stopped and token.cancelled)
        self.assertEqual((snapshot.registered, snapshot.retired), (2, 2))
        with self.assertRaises(Cancelled):
            reopened.admit('new')
        with self.assertRaises(Cancelled):
            reopened.complete_task('root')

    def test_reconciliation_never_reclaims_id_capacity(self):
        with patch('mark_core.security.persistent.MAX_TASKS', 2):
            self.controller.admit('root')
            self.controller.admit('child', parent='root')
            self.controller.stop_task('root')
            self.assertEqual(self.controller.reconcile_stopped(), 1)
            self.assertEqual(self.controller.registry_snapshot().capacity, 2)
            with self.assertRaises(Cancelled):
                self.controller.admit('new')
            with self.assertRaises(ValueError):
                self.controller.admit('child')

    def test_concurrent_reconciliation_is_serialized(self):
        self.controller.admit('root')
        for index in range(8):
            self.controller.admit(str(index), parent='root')
        self.controller.stop_task('root')
        other = PersistentStopSupervisor(self.path)
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda c: c.reconcile_stopped(), (self.controller, other)))
        self.assertEqual(sorted(results), [0, 8])
        self.assertEqual(self.controller.registry_snapshot().retired, 9)

    def test_lost_controller_fails_closed(self):
        self.path.unlink()
        with self.assertRaises(Cancelled):
            self.controller.reconcile_stopped()
        with self.assertRaises(Cancelled):
            self.controller.registry_snapshot()
