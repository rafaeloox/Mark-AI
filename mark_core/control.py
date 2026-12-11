"""In-process reference supervisor; not a production security boundary."""
from threading import Event, Lock
from typing import Callable


class Cancelled(RuntimeError):
    pass


class CancellationToken:
    def __init__(self, cancelled: Callable[[], bool]):
        self._cancelled = cancelled

    @property
    def cancelled(self) -> bool:
        return self._cancelled()

    def checkpoint(self) -> None:
        if self.cancelled:
            raise Cancelled("Execution stopped.")


class StopSupervisor:
    """Trusted supervisor owns the stop events; workers receive only tokens.

    A global stop is latched for this process. Persistence, OS isolation,
    authentication, and termination of noncooperative workers are future gates.
    """
    def __init__(self):
        self._lock = Lock()
        self._global = Event()
        self._tasks: dict[str, tuple[Event, tuple[Event, ...]]] = {}

    def admit(self, task_id: str, *, parent: str | None = None) -> CancellationToken:
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("Invalid task ID.")
        with self._lock:
            if self._global.is_set():
                raise Cancelled("Supervisor is stopped.")
            if task_id in self._tasks:
                raise ValueError("Task ID already registered.")
            lineage = ()
            if parent is not None:
                if parent not in self._tasks:
                    raise ValueError("Unknown parent task.")
                event, ancestors = self._tasks[parent]
                lineage = (*ancestors, event)
                if any(e.is_set() for e in lineage):
                    raise Cancelled("Parent task is stopped.")
            event = Event()
            self._tasks[task_id] = (event, lineage)
            return CancellationToken(lambda: self._global.is_set() or event.is_set()
                                     or any(e.is_set() for e in lineage))

    def stop_task(self, task_id: str) -> None:
        with self._lock:
            if task_id not in self._tasks:
                raise ValueError("Unknown task.")
            self._tasks[task_id][0].set()

    def stop_all(self) -> None:
        with self._lock:
            self._global.set()
