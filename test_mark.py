import io
import json
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from types import SimpleNamespace

from mark import ask, double_point, evaluate, hkdf_blocks, modexp


class MathTests(unittest.TestCase):
    def test_answer_keys(self):
        vectors = {
            "field-255": modexp(5, 65537, 2**255 - 19),
            "curve": double_point(17, 2, 2, 5, 1),
            "hkdf": hkdf_blocks("sha256", 48),
            "inverse-base": modexp(-3, 19, 101),
            "second-curve": double_point(11, 1, 6, 2, 4),
            "full-block": hkdf_blocks("sha384", 96),
        }
        for path in Path("evaluation").glob("*.jsonl"):
            for row in map(json.loads, path.read_text().splitlines()):
                self.assertEqual(vectors.pop(row["id"]), row["expected"])
        self.assertFalse(vectors)

    def test_boundaries(self):
        self.assertEqual(modexp(0, 0, 7), "1")
        self.assertIn("infinity", double_point(7, 1, 0, 0, 0))
        self.assertIn("0 blocks", hkdf_blocks("sha256", 0))
        self.assertIn("255 blocks", hkdf_blocks("sha256", 8160))
        for fn, args in [(hkdf_blocks, ("sha256", 8161)), (modexp, (1, -1, 2)),
                         (double_point, (15, 2, 2, 5, 1)), (double_point, (17, 0, 0, 0, 0)),
                         (double_point, (17, 2, 2, 1, 1)), (modexp, (1, 2**4096, 7))]:
            with self.assertRaises(ValueError):
                fn(*args)

    def test_model_boundary(self):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"fixture"},"finish_reason":"stop"}]}')

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                args = SimpleNamespace(port=server.server_port, model="fixture", mode="off",
                                       suite="cryptography.jsonl")
                self.assertEqual(ask(args.port, args.model, "What is 2 + 2?", "on"), "fixture")
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(evaluate(args), 1)
                cases = list(map(json.loads, Path("evaluation/cryptography.jsonl").read_text().splitlines()))
                for case, data in zip(cases, requests[1:], strict=True):
                    system, user = data["messages"]
                    self.assertIn("/no_think", system["content"])
                    self.assertEqual(user["content"], case["input"])
                    self.assertNotIn(case["expected"], json.dumps(data))
                self.assertTrue(all(not r["exact_match"] for r in map(json.loads, out.getvalue().splitlines())))
            finally:
                server.shutdown()
                worker.join()
