"""Linux-local authenticated stop endpoint for trusted laboratory operators."""
import argparse
import os
import socket
import stat
import struct
import sys
from contextlib import contextmanager
from pathlib import Path

from .control import Cancelled
from .persistent import PersistentStopSupervisor, _task_id

MAX_PACKET = 1024
IO_TIMEOUT = 0.5


def _uid(value):
    if type(value) is not int or not 0 <= value < 2**32-1:
        raise ValueError("Invalid operator UID.")
    return value


def _require_linux():
    if sys.platform != "linux":
        raise NotImplementedError("Linux peer credentials required.")


def _peer_uid(connection):
    credentials = struct.Struct("=iII")
    _, uid, _ = credentials.unpack(connection.getsockopt(
        socket.SOL_SOCKET, socket.SO_PEERCRED, credentials.size))
    return uid


@contextmanager
def operator_listener(path):
    """Bind in a trusted private directory; never remove a preexisting socket."""
    _require_linux()
    path = Path(path).absolute()
    parent = path.parent.stat()
    if parent.st_uid != os.geteuid() or stat.S_IMODE(parent.st_mode) & 0o077:
        raise PermissionError("Operator socket requires a private owned directory.")
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as listener:
        listener.bind(str(path))
        try:
            path.chmod(0o600)
            listener.listen(8)
            yield listener
        finally:
            path.unlink(missing_ok=True)


def serve_one(listener, controller, *, allowed_uid):
    """Handle exactly one bounded stop request; never accept restart commands."""
    _require_linux()
    allowed_uid = _uid(allowed_uid)
    with listener.accept()[0] as connection:
        connection.settimeout(IO_TIMEOUT)
        try:
            if _peer_uid(connection) != allowed_uid:
                connection.sendall(b"DENIED")
                return False
            packet, _, flags, _ = connection.recvmsg(MAX_PACKET)
            if flags & socket.MSG_TRUNC:
                raise ValueError("Oversized request.")
            if packet == b"STOP":
                controller.stop_all()
            elif packet.startswith(b"TASK "):
                controller.stop_task(_task_id(packet[5:].decode("utf-8")))
            else:
                raise ValueError("Invalid stop request.")
        except (OSError, ValueError, Cancelled):
            try:
                connection.sendall(b"REJECTED")
            except OSError:
                pass
            return False
        # Commit has already happened. Lost acknowledgement does not undo stop.
        try:
            connection.sendall(b"OK")
        except OSError:
            pass
        return True


def request_stop(path, *, server_uid, task_id=None):
    """Require the expected server UID and an explicit committed-stop ACK."""
    _require_linux()
    server_uid = _uid(server_uid)
    packet = b"STOP" if task_id is None else b"TASK " + _task_id(task_id).encode("utf-8")
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as connection:
        connection.settimeout(2.0)
        connection.connect(os.fspath(path))
        if _peer_uid(connection) != server_uid:
            raise PermissionError("Unexpected operator service identity.")
        connection.sendall(packet)
        response, _, flags, _ = connection.recvmsg(32)
        if flags & socket.MSG_TRUNC or response != b"OK":
            raise Cancelled("Stop not acknowledged; inspect controller state.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve")
    serve.add_argument("database")
    serve.add_argument("socket")
    serve.add_argument("--uid", type=int, required=True)
    stop = sub.add_parser("stop")
    stop.add_argument("socket")
    stop.add_argument("--server-uid", type=int, required=True)
    stop.add_argument("--task")
    args = parser.parse_args()
    if args.command == "serve":
        allowed_uid = _uid(args.uid)
        controller = PersistentStopSupervisor(args.database)
        with operator_listener(args.socket) as listener:
            while True:
                serve_one(listener, controller, allowed_uid=allowed_uid)
    else:
        request_stop(args.socket, server_uid=args.server_uid, task_id=args.task)


if __name__ == "__main__":
    main()
