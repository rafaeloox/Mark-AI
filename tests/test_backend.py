import math
import unittest
from dataclasses import replace
from unittest.mock import patch

from mark_core.compute.backend import BudgetExceeded, CPUBackend
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.security.control import Cancelled, StopSupervisor
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.runtime import DevelopmentRuntime


class BackendTests(unittest.TestCase):
    def test_linear_and_attention_reference(self):
        b = CPUBackend()
        self.assertEqual(b.linear([2, 3], [[4, 5], [6, 7]]), [23, 33])
        self.assertEqual(b.attention([[0], [0]], [[0], [0]], [[2], [6]]), [[2], [4]])
        self.assertEqual((b.stats().mac_terms, b.stats().element_units, b.stats().kernel_calls), (10, 3, 2))

    def test_budget_rejects_before_kernel(self):
        b = CPUBackend(3)
        with patch("mark_core.compute.backend.linear", side_effect=AssertionError("Executed")):
            with self.assertRaises(BudgetExceeded):
                b.linear([1, 2], [[1, 2], [3, 4]])
        self.assertEqual(b.stats().work_units, 0)
        for bad in (True, 0, 32_000_001):
            with self.assertRaises(ValueError):
                CPUBackend(bad)

    def test_last_only_parity_and_exact_savings(self):
        d = SyntheticDecoder.create(DecoderConfig(layers=2), seed=7)
        for n in (1, 4, 16):
            ids = list(range(n))
            full, last = CPUBackend(), CPUBackend()
            a = d.forward(ids, backend=full)
            b = d.forward(ids, backend=last, last_only=True)
            self.assertEqual(b, a[-1:])
            self.assertEqual(full.stats().mac_terms-last.stats().mac_terms, (n-1)*259*8)
            self.assertEqual(full.stats().element_units-last.stats().element_units, (n-1)*8)

    def test_independent_single_token_oracle(self):
        # With one token, attention is exactly V; Q/K/RoPE cannot change it.
        d = SyntheticDecoder.create(DecoderConfig(width=4, heads=2, ff_width=5, layers=2), seed=13)
        x = list(d.embeddings[65])
        def norm(a, scales):
            return [a[i]*scales[i]/math.sqrt(sum(v**2 for v in a)/len(a)+0.00001) for i in range(len(a))]
        def project(a, m):
            return [sum(a[j]*row[j] for j in range(len(a))) for row in m]
        for w in d.blocks:
            att = project(project(norm(x, w.attention_norm), w.v), w.out)
            x = [a+b for a,b in zip(x, att)]
            z = norm(x, w.ff_norm)
            g, u = project(z, w.gate), project(z, w.up)
            ff = project([a*b/(1+math.exp(-a)) for a,b in zip(g,u)], w.down)
            x = [a+b for a,b in zip(x, ff)]
        expected = project(norm(x, d.final_norm), d.embeddings)
        for actual, wanted in zip(d.forward([65])[0], expected, strict=True):
            self.assertAlmostEqual(actual, wanted, places=12)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.d = SyntheticDecoder.create(DecoderConfig(context=64))
        self.s = StopSupervisor()
        self.runtime = DevelopmentRuntime(self.d, self.s)
        self.p = Principal("lab", "tester", Audience.INTERNAL,
                           frozenset({Grant("Neko", "general", Effort.HIGH)}), laboratory=True)
        self.r = Request("lab", "Neko", "general", Effort.LOW)

    def test_profile_and_no_fabricated_energy(self):
        a = self.runtime.inspect_profile(self.p, self.r, [1, 2, 3, 4], task_id="a")
        b = self.runtime.inspect_profile(self.p, self.r, [1, 2, 3, 4], task_id="b", last_only=True)
        self.assertEqual(b.logits, a.logits[-1:])
        self.assertLess(b.work.work_units, a.work.work_units)
        self.assertEqual((a.input_tokens, a.output_values, a.logical_output_bytes), (4, 1036, 8288))
        self.assertEqual(b.logical_output_bytes, 2072)
        self.assertIsNone(a.energy_joules)
        self.assertGreaterEqual(a.elapsed_ns, 0)

    def test_effort_caps_and_task_retirement(self):
        with self.assertRaises(BudgetExceeded):
            self.runtime.inspect_profile(self.p, self.r, [1]*33, task_id="low")
        with self.assertRaises(Cancelled):
            self.s.admit("child", parent="low")
        m = self.runtime.inspect_profile(self.p, replace(self.r, effort=Effort.MEDIUM), [1]*33,
                                         task_id="medium", last_only=True)
        self.assertEqual(m.input_tokens, 33)
        large = SyntheticDecoder.create(DecoderConfig(width=64, heads=4, ff_width=128, context=32))
        with self.assertRaises(BudgetExceeded):
            DevelopmentRuntime(large, self.s).inspect_profile(self.p, self.r, [1]*8, task_id="work")
        with self.assertRaises(Cancelled):
            self.s.admit("child2", parent="work")

    def test_denial_and_stop_precede_backend(self):
        with patch("mark_core.runtime.CPUBackend", side_effect=AssertionError("Unauthorized work")):
            with self.assertRaises(PermissionError):
                self.runtime.inspect_profile(replace(self.p, grants=frozenset()), self.r, [1], task_id="denied")
            self.s.stop_all()
            with self.assertRaises(Cancelled):
                self.runtime.inspect_profile(self.p, self.r, [1], task_id="stopped")
