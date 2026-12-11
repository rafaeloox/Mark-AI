"""Local operator fixture shared by supervised execution regression tests."""
import os
import socket
from contextlib import contextmanager
from threading import Event, Thread

from mark_core.security.operator import operator_listener, serve_one


@contextmanager
def running_operator(path, controller):
    stopping = Event()
    with operator_listener(path) as listener:
        listener.settimeout(0.05)

        def serve():
            while not stopping.is_set():
                try:
                    serve_one(listener, controller, allowed_uid=os.geteuid())
                except socket.timeout:
                    continue

        thread = Thread(target=serve)
        thread.start()
        try:
            yield path
        finally:
            stopping.set()
            thread.join(2)
            if thread.is_alive():
                raise RuntimeError('Operator test fixture did not stop.')
