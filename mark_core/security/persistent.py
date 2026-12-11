"""Persistent laboratory stop latch, shared by trusted local processes."""
import os
import sqlite3
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from threading import Event

from .control import CancellationToken, Cancelled

MAX_TASKS = 4096
MAX_DEPTH = 32


def _task_id(value):
    if type(value) is not str or not 1 <= len(value) <= 128 or not value.strip():
        raise ValueError("Invalid task ID.")
    return value


@dataclass(frozen=True)
class RegistrySnapshot:
    global_stopped: bool
    registered: int
    retired: int
    capacity: int

    @property
    def open_records(self):
        """Records not explicitly retired; not a count of live processes."""
        return self.registered - self.retired


class PersistentStopSupervisor:
    """Explicit provisioning; no reset API. Requires a trusted local directory.

    SQLite commits coordinate independent processes. Workers still cooperate;
    this is not an OS privilege boundary or a distributed control service.
    """
    @classmethod
    def initialize(cls, path):
        path = Path(path).absolute()
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        db = sqlite3.connect(path, timeout=1)
        try:
            with db:
                db.execute("CREATE TABLE state (id INTEGER PRIMARY KEY CHECK(id=1), epoch TEXT NOT NULL, stopped INTEGER NOT NULL CHECK(stopped IN (0,1)))")
                db.execute("CREATE TABLE tasks (id TEXT PRIMARY KEY, parent TEXT REFERENCES tasks(id), stopped INTEGER NOT NULL CHECK(stopped IN (0,1)))")
                db.execute("INSERT INTO state VALUES (1, ?, 0)", (uuid.uuid4().hex,))
        finally:
            db.close()
        return cls(path)

    def __init__(self, path):
        self._uri = Path(path).absolute().as_uri() + "?mode=rw"
        self._fault = Event()
        self._epoch = None
        with self._transaction() as db:
            self._epoch, _ = self._state(db)

    @contextmanager
    def _transaction(self, *, write=False):
        if self._fault.is_set():
            raise Cancelled("Controller fault is latched.")
        db = None
        try:
            db = sqlite3.connect(self._uri, uri=True, timeout=1, isolation_level=None)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db
            db.commit()
        except (sqlite3.Error, OSError) as exc:
            self._fault.set()
            raise Cancelled("Persistent controller unavailable.") from exc
        finally:
            if db is not None:
                db.close()

    def _state(self, db):
        rows = db.execute("SELECT epoch, stopped FROM state WHERE id=1").fetchall()
        if len(rows) != 1 or rows[0][1] not in (0, 1):
            self._fault.set()
            raise Cancelled("Invalid controller state.")
        epoch, stopped = rows[0]
        if (not isinstance(epoch, str) or len(epoch) != 32 or
                (self._epoch is not None and epoch != self._epoch)):
            self._fault.set()
            raise Cancelled("Controller identity changed.")
        return epoch, bool(stopped)

    @property
    def epoch(self):
        return self._epoch

    def require_running(self, expected_epoch):
        """Read a live snapshot of the expected controller without mutating it."""
        with self._transaction() as db:
            epoch, stopped = self._state(db)
            if stopped or epoch != expected_epoch:
                raise Cancelled("Controller is stopped or identity differs.")

    def _lineage(self, db, task_id):
        depth = 0
        while task_id is not None:
            depth += 1
            if depth > MAX_DEPTH:
                raise Cancelled("Task lineage limit exceeded.")
            row = db.execute("SELECT parent, stopped FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row is None or row[1] != 0:
                raise Cancelled("Unknown or stopped task lineage.")
            task_id = row[0]
        return depth

    def admit(self, task_id, *, parent=None):
        _task_id(task_id)
        if parent is not None:
            _task_id(parent)
        with self._transaction(write=True) as db:
            if self._state(db)[1]:
                raise Cancelled("Supervisor is stopped.")
            if db.execute("SELECT 1 FROM tasks WHERE id=?", (task_id,)).fetchone():
                raise ValueError("Task ID already registered.")
            if self._lineage(db, parent) >= MAX_DEPTH:
                raise Cancelled("Task lineage limit exceeded.")
            if db.execute("SELECT count(*) FROM tasks").fetchone()[0] >= MAX_TASKS:
                raise Cancelled("Task registry is full.")
            db.execute("INSERT INTO tasks VALUES (?, ?, 0)", (task_id, parent))
        latched = Event()

        def cancelled():
            if latched.is_set():
                return True
            try:
                with self._transaction() as db:
                    if self._state(db)[1]:
                        raise Cancelled("Supervisor is stopped.")
                    self._lineage(db, task_id)
            except Cancelled:
                latched.set()
            return latched.is_set()

        return CancellationToken(cancelled)

    def stop_task(self, task_id):
        _task_id(task_id)
        with self._transaction(write=True) as db:
            self._state(db)
            if db.execute("UPDATE tasks SET stopped=1 WHERE id=?", (task_id,)).rowcount != 1:
                raise ValueError("Unknown task.")

    def stop_all(self):
        with self._transaction(write=True) as db:
            self._state(db)
            db.execute("UPDATE state SET stopped=1 WHERE id=1")

    def complete_task(self, task_id):
        """Linearize successful completion against persistent stop transactions."""
        _task_id(task_id)
        with self._transaction(write=True) as db:
            if self._state(db)[1]:
                raise Cancelled("Supervisor is stopped.")
            self._lineage(db, task_id)
            db.execute("UPDATE tasks SET stopped=1 WHERE id=?", (task_id,))

    def registry_snapshot(self):
        """Read metadata only, consistently with the controller latch."""
        with self._transaction() as db:
            _, stopped = self._state(db)
            total, retired = db.execute(
                "SELECT count(*), coalesce(sum(stopped), 0) FROM tasks"
            ).fetchone()
            return RegistrySnapshot(stopped, total, retired, MAX_TASKS)

    def reconcile_stopped(self):
        """Retire globally or ancestrally stopped records, never delete IDs.

        This does not infer process death. A trusted operator must explicitly
        stop an orphan's task (or the entire controller) before reconciliation.
        """
        with self._transaction(write=True) as db:
            _, stopped = self._state(db)
            if stopped:
                db.execute("UPDATE tasks SET stopped=1 WHERE stopped=0")
            else:
                db.execute("""WITH RECURSIVE blocked(id) AS (
                    SELECT id FROM tasks WHERE stopped=1
                    UNION
                    SELECT tasks.id FROM tasks JOIN blocked ON tasks.parent=blocked.id
                ) UPDATE tasks SET stopped=1 WHERE stopped=0 AND id IN (SELECT id FROM blocked)""")
            return db.execute("SELECT changes()").fetchone()[0]
