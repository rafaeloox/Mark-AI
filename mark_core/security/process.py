"""Bounded POSIX laboratory process runner for operator-configured programs."""
import os
import selectors
import subprocess
import tempfile
from contextlib import nullcontext
from time import monotonic

from .persistent import PersistentStopSupervisor


class ProcessFailure(RuntimeError):
    pass


class ProcessSupervisor:
    """Trusted operator configures argv and verifier; never accept model commands.

    Supervises one direct child, not a sandbox or a descendant containment service.
    Persistent completion is the result acceptance point, not external publication.
    """
    def __init__(self, controller, argv, *, timeout=5.0, max_bytes=65536,
                 clean_environment=False, cwd=None, liveness=None):
        if os.name != "posix":
            raise NotImplementedError("POSIX pipe selection required.")
        if not isinstance(controller, PersistentStopSupervisor):
            raise ValueError("Persistent controller required.")
        if (type(argv) is not tuple or not 1 <= len(argv) <= 32
                or any(type(arg) is not str or not 0 < len(arg) <= 4096 or '\x00' in arg for arg in argv)
                or not os.path.isabs(argv[0])):
            raise ValueError("Expected trusted absolute executable and bounded arguments.")
        if (type(timeout) not in (float, int) or not 0.01 <= timeout <= 60
                or type(max_bytes) is not int or not 1 <= max_bytes <= 1024*1024):
            raise ValueError("Invalid process limits.")
        if type(clean_environment) is not bool or (cwd is not None and
                (type(cwd) is not str or not os.path.isabs(cwd) or "\x00" in cwd)):
            raise ValueError("Invalid trusted launch configuration.")
        if liveness is not None and not callable(liveness):
            raise ValueError("Invalid trusted liveness check.")
        self._liveness = liveness
        self._environment = {} if clean_environment else None
        self._cwd = cwd
        self._controller = controller
        self._argv = argv
        self._timeout = timeout
        self._max_bytes = max_bytes

    def run(self, task_id, *, verify, parent=None, input_data=None):
        if not callable(verify):
            raise ValueError("Trusted result verifier required.")
        if input_data is not None and (type(input_data) is not bytes or len(input_data) > 4096):
            raise ValueError("Invalid bounded worker input.")
        self._check_liveness()
        token = self._controller.admit(task_id, parent=parent)
        completed = False
        try:
            token.checkpoint()
            deadline = monotonic() + self._timeout
            with (tempfile.TemporaryFile() if input_data is not None else nullcontext()) as source:
                if source is not None:
                    source.write(input_data)
                    source.seek(0)
                with subprocess.Popen(self._argv, stdin=source if source is not None else subprocess.DEVNULL,
                                      stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, close_fds=True,
                                      env=self._environment, cwd=self._cwd) as child:
                    try:
                        output = self._collect(child, token, deadline)
                    finally:
                        if child.poll() is None:
                            child.kill()
                        child.wait()
            token.checkpoint()
            if verify(output) is not True:
                raise ProcessFailure("Result rejected.")
            self._check_liveness()
            if monotonic() >= deadline:
                raise ProcessFailure("Process deadline exceeded.")
            self._controller.complete_task(task_id)
            completed = True
            return output
        finally:
            if not completed:
                self._controller.stop_task(task_id)

    def _check_liveness(self):
        if self._liveness is not None:
            self._liveness()

    def _collect(self, child, token, deadline):
        output = bytearray()
        next_check = 0.0
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            while True:
                now = monotonic()
                if now >= deadline:
                    raise ProcessFailure("Process deadline exceeded.")
                if now >= next_check:
                    token.checkpoint()
                    self._check_liveness()
                    now = monotonic()
                    next_check = now + 0.02
                if not selector.get_map():
                    # EOF may precede process exit; wait without busy-spinning.
                    try:
                        code = child.wait(timeout=min(0.02, deadline-now))
                    except subprocess.TimeoutExpired:
                        continue
                    if code != 0:
                        raise ProcessFailure("Child exited unsuccessfully.")
                    return bytes(output)
                for key, _ in selector.select(max(0, min(next_check, deadline)-now)):
                    chunk = os.read(key.fd, min(65536, self._max_bytes-len(output)+1))
                    if not chunk:
                        selector.unregister(key.fileobj)
                    elif len(output)+len(chunk) > self._max_bytes:
                        raise ProcessFailure("Child output limit exceeded.")
                    else:
                        output.extend(chunk)
