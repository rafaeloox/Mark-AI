"""Linux lifetime and resource guards for the fixed trusted synthetic worker."""
import os
import signal
import sys


def apply_worker_limits():
    """Lower inherited limits; never raise a stricter limit or silently continue."""
    if sys.platform != "linux":
        raise NotImplementedError("Linux worker resource limits required.")
    import resource

    ceilings = (
        (resource.RLIMIT_CORE, 0),
        (resource.RLIMIT_FSIZE, 0),
        (resource.RLIMIT_CPU, 2),
        (resource.RLIMIT_AS, 256 * 1024 * 1024),
        (resource.RLIMIT_NOFILE, 32),
    )
    for kind, ceiling in ceilings:
        soft, hard = resource.getrlimit(kind)
        limit = min([ceiling] + [value for value in (soft, hard) if value != resource.RLIM_INFINITY])
        resource.setrlimit(kind, (limit, limit))


def bind_worker_lifetime(expected_parent):
    """Arm kernel parent-thread death notification before processing requests."""
    if sys.platform != "linux":
        raise NotImplementedError("Linux parent-death signal required.")
    if type(expected_parent) is not int or expected_parent <= 1:
        raise ValueError("Invalid expected parent PID.")
    import ctypes

    prctl = ctypes.CDLL(None, use_errno=True).prctl
    prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong,
                      ctypes.c_ulong, ctypes.c_ulong)
    prctl.restype = ctypes.c_int
    # PR_SET_PDEATHSIG: kernel kills the worker when its launching thread dies.
    if prctl(1, signal.SIGKILL, 0, 0, 0) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    # Reject if the parent process exited before the signal could be armed.
    if os.getppid() != expected_parent:
        raise RuntimeError("Worker parent changed before lifetime guard was armed.")
