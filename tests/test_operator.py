import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mark_core.security.control import Cancelled
from mark_core.security.operator import operator_listener, request_stop, serve_one
from mark_core.security.persistent import PersistentStopSupervisor


@unittest.skipUnless(sys.platform == 'linux', 'Linux peer credentials required')
class OperatorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root/'operator.sock'
        self.db = self.root/'control.db'
        self.controller = PersistentStopSupervisor.initialize(self.db)
        self.uid = os.geteuid()

    def exchange(self, callback, *, allowed_uid=None):
        with operator_listener(self.path) as listener, ThreadPoolExecutor(1) as pool:
            listener.settimeout(3)
            job = pool.submit(serve_one, listener, self.controller,
                              allowed_uid=self.uid if allowed_uid is None else allowed_uid)
            try:
                return callback(), job.result(timeout=3)
            finally:
                job.result(timeout=3)

    def raw(self, packet):
        with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
            client.settimeout(2)
            client.connect(str(self.path))
            client.sendall(packet)
            return client.recv(32)

    def test_actual_operator_process_global_stop(self):
        token = self.controller.admit('root')
        def stop():
            subprocess.run([sys.executable, '-m', 'mark_core.security.operator', 'stop', str(self.path),
                            '--server-uid', str(self.uid)], check=True, timeout=5)
        self.assertEqual(self.exchange(stop), (None, True))
        self.assertTrue(token.cancelled)
        with self.assertRaises(Cancelled):
            PersistentStopSupervisor(self.db).admit('later')

    def test_task_stop_cascades_only_to_children(self):
        root = self.controller.admit('root')
        child = self.controller.admit('child', parent='root')
        other = self.controller.admit('other')
        self.assertEqual(self.exchange(lambda: request_stop(self.path, server_uid=self.uid, task_id='root')),
                         (None, True))
        self.assertTrue(root.cancelled and child.cancelled)
        self.assertFalse(other.cancelled)

    def test_peer_uid_mismatch_does_not_stop(self):
        token = self.controller.admit('root')
        wrong = (self.uid+1) % (2**32-1)
        def denied():
            try:
                return self.raw(b'STOP')
            except (ConnectionResetError, BrokenPipeError):
                # Rejecting before reading unauthenticated input may reset the connection.
                return b'DENIED'
        self.assertEqual(self.exchange(denied, allowed_uid=wrong), (b'DENIED', False))
        self.assertFalse(token.cancelled)

    def test_client_rejects_wrong_server_uid(self):
        token = self.controller.admit('root')
        def call():
            with self.assertRaises(PermissionError):
                request_stop(self.path, server_uid=(self.uid+1) % (2**32-1))
        self.assertEqual(self.exchange(call), (None, False))
        self.assertFalse(token.cancelled)

    def test_invalid_packets_and_unknown_task(self):
        token = self.controller.admit('root')
        for packet in (b'RESTART', b'STOP\x00', b'TASK missing', b'TASK \xff', b'TASK '+b'x'*2048):
            self.assertEqual(self.exchange(lambda: self.raw(packet)), (b'REJECTED', False))
        self.assertFalse(token.cancelled)

    def test_slow_client_times_out(self):
        def idle():
            with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
                client.settimeout(2)
                client.connect(str(self.path))
                return client.recv(32)
        self.assertEqual(self.exchange(idle), (b'REJECTED', False))

    def test_socket_collision_and_private_directory(self):
        self.path.write_text('preserve')
        with self.assertRaises(OSError):
            with operator_listener(self.path):
                self.fail('Unexpected listener')
        self.assertEqual(self.path.read_text(), 'preserve')
        self.path.unlink()
        self.root.chmod(0o755)
        with self.assertRaises(PermissionError):
            with operator_listener(self.path):
                self.fail('Unexpected listener')
        self.root.chmod(0o700)
        self.assertFalse(self.path.exists())

    def test_controller_fault_never_acknowledged(self):
        self.db.unlink()
        self.assertEqual(self.exchange(lambda: self.raw(b'STOP')), (b'REJECTED', False))

    def test_unavailable_listener_never_acknowledged(self):
        with self.assertRaises(OSError):
            request_stop(self.path, server_uid=self.uid)

    def test_independent_service_process(self):
        token = self.controller.admit('root')
        with subprocess.Popen([sys.executable, '-m', 'mark_core.security.operator', 'serve',
                               str(self.db), str(self.path), '--uid', str(self.uid)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as service:
            try:
                deadline = time.monotonic()+3
                while not self.path.exists() and service.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.01)
                # Binding precedes listen; retry only a connection refused during startup.
                while True:
                    try:
                        request_stop(self.path, server_uid=self.uid)
                        break
                    except (FileNotFoundError, ConnectionRefusedError):
                        if service.poll() is not None or time.monotonic() >= deadline:
                            raise
                        time.sleep(0.01)
                self.assertTrue(token.cancelled)
            finally:
                if service.poll() is None:
                    service.terminate()
                service.wait(timeout=3)
        with self.assertRaises(Cancelled):
            PersistentStopSupervisor(self.db).admit('later')
