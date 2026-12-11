"""Linux resource ceilings for the fixed trusted synthetic worker."""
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
