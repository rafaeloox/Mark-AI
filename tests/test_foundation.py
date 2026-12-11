import math
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import repeat
from mark_core.compute.attention import causal_attention
from mark_core.contracts import MODELS, Audience, Effort, Grant, Principal, Request, authorize
from mark_core.security.control import Cancelled, StopSupervisor
from mark_core.neural.tokenizer import ByteTokenizer


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.request = Request("org", "Neko", "general", Effort.MEDIUM)
        self.principal = Principal("org", "user", Audience.INDIVIDUAL,
                                   frozenset({Grant("Neko", "general", Effort.HIGH)}))

    def test_catalog(self):
        self.assertEqual(set(MODELS), {"Neko", "Isaac", "Ravena", "Minnie", "Pew", "Lily", "Popcorn"})
        self.assertEqual({m.name for m in MODELS.values() if m.individual}, {"Neko", "Pew", "Lily", "Popcorn"})

    def test_default_deny(self):
        self.assertTrue(authorize(self.principal, self.request).allowed)
        for r in (replace(self.request, tenant="other"), replace(self.request, capability="launch"),
                  replace(self.request, effort=2), replace(self.request, model="Unknown"),
                  replace(self.request, capability="documents")):
            self.assertFalse(authorize(self.principal, r).allowed)
        self.assertFalse(authorize(replace(self.principal, grants=frozenset()), self.request).allowed)

    def test_restricted_and_experimental(self):
        r = Request("org", "Minnie", "simulation", Effort.EXPERIMENTAL)
        p = replace(self.principal, grants=frozenset({Grant("Minnie", "simulation", Effort.EXPERIMENTAL)}), laboratory=True)
        self.assertFalse(authorize(p, r).allowed)
        self.assertFalse(authorize(replace(p, audience=Audience.ORGANIZATION), r).allowed)
        research = replace(p, audience=Audience.RESEARCH)
        self.assertTrue(authorize(research, r).allowed)
        self.assertFalse(authorize(replace(research, laboratory=False), r).allowed)
        self.assertFalse(authorize(replace(research, grants=frozenset({Grant("Minnie", "simulation", Effort.HIGH)})), r).allowed)


class TokenizerTests(unittest.TestCase):
    def test_roundtrip(self):
        t = ByteTokenizer()
        for s in ("", "Mark-AI", "Olá, 世界 🌎", "\x00\n", "e\u0301"):
            self.assertEqual(t.decode(t.encode(s)), s)
            self.assertEqual(t.decode(t.encode(s, frame=False), frame=False), s)
        self.assertEqual(t.encode("A"), [257, 65, 258])

    def test_bounds_and_invalid(self):
        t = ByteTokenizer(4)
        with self.assertRaises(ValueError):
            t.encode("ééé")
        for ids in ([257, 256, 258], [257, 65], [257, True, 258], [257, 255, 258], repeat(65)):
            with self.assertRaises(ValueError):
                t.decode(ids)


class ControlTests(unittest.TestCase):
    def test_cascade(self):
        s = StopSupervisor()
        p = s.admit("p")
        c = s.admit("c", parent="p")
        g = s.admit("g", parent="c")
        u = s.admit("unrelated")
        s.stop_task("p")
        for t in (p, c, g):
            with self.assertRaises(Cancelled):
                t.checkpoint()
        self.assertFalse(u.cancelled)
        with self.assertRaises(Cancelled):
            s.admit("new", parent="c")
        s.stop_all()
        s.stop_all()
        self.assertTrue(u.cancelled)
        with self.assertRaises(Cancelled):
            s.admit("late")

    def test_concurrent_stop(self):
        s = StopSupervisor()
        def admit(i):
            try:
                return s.admit(str(i))
            except Cancelled:
                return None
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = [pool.submit(admit, i) for i in range(100)]
            pool.submit(s.stop_all).result()
            self.assertTrue(all(t is None or t.cancelled for t in (f.result() for f in futures)))


class AttentionTests(unittest.TestCase):
    def test_causal_and_reference(self):
        self.assertEqual(causal_attention([[0], [0]], [[0], [0]], [[2], [6]]), [[2], [4]])
        r = causal_attention([[1], [1]], [[0], [1]], [[0], [1]])
        self.assertAlmostEqual(r[1][0], math.e / (1 + math.e))
        self.assertEqual(r[0], [0])
        self.assertEqual(causal_attention([[1e6], [1e6]], [[1e6], [-1e6]], [[1], [2]]), [[1], [1]])

    def test_invalid_and_cancel(self):
        for q, k, v in (([], [], []), ([[1]], [[1, 2]], [[1]]), ([[float("nan")]], [[1]], [[1]])):
            with self.assertRaises(ValueError):
                causal_attention(q, k, v)
        s = StopSupervisor()
        t = s.admit("attention")
        s.stop_all()
        with self.assertRaises(Cancelled):
            causal_attention([[1]], [[1]], [[1]], token=t)


if __name__ == "__main__":
    unittest.main()
