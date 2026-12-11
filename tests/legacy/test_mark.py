import json
import unittest
from pathlib import Path

from mark import ask, double_point, hkdf_blocks, modexp
import subprocess
import sys
from unittest.mock import patch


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
        with patch("socket.create_connection", side_effect=AssertionError("Network access")):
            with self.assertRaisesRegex(ValueError, "Legacy external inference is disabled"):
                ask(8000, "fixture", "What is 2 + 2?", "on")
        for args in (["ask", "--model", "fixture", "test"],
                     ["evaluate", "--model", "fixture"],
                     ["compare", "--baseline", "fixture", "--candidate", "fixture"]):
            result = subprocess.run([sys.executable, "mark.py", *args], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Legacy external inference is disabled", result.stderr)
