"""Exercise parent death in isolated Linux processes, not the test runner."""
import ctypes
import os
import select
import signal
import subprocess
import sys
import time
import unittest
from threading import Thread

from mark_core.security.limits import bind_worker_lifetime


def _child(expected):
    bind_worker_lifetime(expected)
    print(os.getpid(), flush=True)
    time.sleep(30)


def _launch_child():
    return subprocess.Popen([sys.executable, '-m', 'tests.test_worker_lifetime',
                             'child', str(os.getpid())], stdout=subprocess.PIPE, text=True)


def _ready(process):
    if not select.select([process.stdout], [], [], 3)[0]:
        raise RuntimeError('Child readiness timed out.')
    return int(process.stdout.readline())


def _parent():
    with _launch_child() as child:
        print(_ready(child), flush=True)
        child.wait()


def _death_harness():
    # Keep orphan reaping within this disposable test process.
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    if prctl(36, 1, 0, 0, 0) != 0:  # PR_SET_CHILD_SUBREAPER
        raise OSError(ctypes.get_errno(), 'Cannot set test subreaper.')
    pid = None
    reaped = False
    with subprocess.Popen([sys.executable, '-m', 'tests.test_worker_lifetime', 'parent'],
                          stdout=subprocess.PIPE, text=True) as parent:
        try:
            pid = _ready(parent)
            parent.kill()
            parent.wait(timeout=3)
            until = time.monotonic() + 3
            while time.monotonic() < until:
                found, status = os.waitpid(pid, os.WNOHANG)
                if found:
                    reaped = True
                    if not os.WIFSIGNALED(status) or os.WTERMSIG(status) != signal.SIGKILL:
                        raise AssertionError('Worker did not exit from parent-death SIGKILL.')
                    return
                time.sleep(0.01)
            raise AssertionError('Orphan worker still alive.')
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.wait(timeout=3)
            if pid is not None and not reaped:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)


@unittest.skipUnless(sys.platform == 'linux', 'Linux parent-death support required')
class WorkerLifetimeTests(unittest.TestCase):
    def test_invalid_expected_parent(self):
        for value in (True, 1, 0, -1, '42'):
            with self.assertRaises(ValueError):
                bind_worker_lifetime(value)

    def test_wrong_parent_fails_before_work(self):
        code = ('import os; from mark_core.security.limits import bind_worker_lifetime; '
                'bind_worker_lifetime(os.getpid()); print("unexpected")')
        result = subprocess.run([sys.executable, '-c', code], capture_output=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'Worker parent changed', result.stderr)
        self.assertEqual(result.stdout, b'')

    def test_real_parent_death_kills_worker(self):
        result = subprocess.run([sys.executable, '-m', 'tests.test_worker_lifetime', 'harness'],
                                capture_output=True, timeout=12)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_launching_thread_death_kills_worker(self):
        children, ready = [], []

        def launch():
            child = _launch_child()
            children.append(child)
            ready.append(_ready(child))
        thread = Thread(target=launch)
        thread.start()
        try:
            thread.join(5)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(children), 1)
            self.assertEqual(ready, [children[0].pid])
            self.assertEqual(children[0].wait(timeout=3), -signal.SIGKILL)
        finally:
            for child in children:
                if child.poll() is None:
                    child.kill()
                child.wait(timeout=3)
                child.stdout.close()


if __name__ == '__main__':
    if sys.argv[1:2] == ['child']:
        _child(int(sys.argv[2]))
    elif sys.argv[1:2] == ['parent']:
        _parent()
    elif sys.argv[1:2] == ['harness']:
        _death_harness()
    else:
        unittest.main()
