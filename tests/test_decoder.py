import math
import unittest
from dataclasses import replace
from unittest.mock import patch

from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.security.control import Cancelled, CancellationToken, StopSupervisor
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder, rms_norm, rotary, silu
from mark_core.runtime import DevelopmentRuntime
from mark_core.neural.tokenizer import ByteTokenizer


class DecoderTests(unittest.TestCase):
    def test_config_and_parameter_count(self):
        c = DecoderConfig()
        self.assertEqual(c.parameter_count, 2736)
        for kwargs in ({"width": 7}, {"heads": 0}, {"context": 65}, {"layers": True}, {"ff_width": 129}):
            with self.assertRaises(ValueError):
                DecoderConfig(**kwargs)
        d = SyntheticDecoder.create(c)
        count = sum(len(r) for r in d.embeddings) + len(d.final_norm)
        for w in d.blocks:
            count += sum(len(r) for m in (w.q, w.k, w.v, w.out, w.gate, w.up, w.down) for r in m)
            count += len(w.attention_norm) + len(w.ff_norm)
        self.assertEqual(count, c.parameter_count)

    def test_math_reference(self):
        self.assertAlmostEqual(rms_norm([3., 4.], [1., 1.])[0], 3 / math.sqrt(12.5 + 1e-5))
        self.assertEqual(rotary([2., 3.], 0), [2., 3.])
        r = rotary([1., 0.], 1)
        self.assertAlmostEqual(r[0], math.cos(1))
        self.assertAlmostEqual(r[1], math.sin(1))
        self.assertAlmostEqual(silu(1), 1/(1+math.exp(-1)))
        self.assertTrue(math.isfinite(silu(-1000)))

    def test_determinism_and_causal_prefix(self):
        c = DecoderConfig(layers=2)
        d = SyntheticDecoder.create(c, seed=42)
        a = d.forward([257, 65, 66])
        self.assertEqual(a, SyntheticDecoder.create(c, seed=42).forward([257, 65, 66]))
        self.assertNotEqual(a, SyntheticDecoder.create(c, seed=43).forward([257, 65, 66]))
        self.assertEqual(a[:2], d.forward([257, 65]))
        self.assertEqual(a[:2], d.forward([257, 65, 90])[:2])
        self.assertTrue(all(len(row) == 259 and all(math.isfinite(x) for x in row) for row in a))

    def test_zero_fixture(self):
        d = SyntheticDecoder.create()
        zero = tuple((0.,)*d.config.width for _ in range(ByteTokenizer.vocab_size))
        self.assertEqual(replace(d, embeddings=zero).forward([257, 65]), [[0.]*259]*2)

    def test_bad_tokens_and_stop(self):
        d = SyntheticDecoder.create(DecoderConfig(context=2))
        for ids in ([], [256], [-1], [259], [True], [1, 2, 3], iter([1])):
            with self.assertRaises(ValueError):
                d.forward(ids)
        with self.assertRaises(ValueError):
            SyntheticDecoder.create(seed=-1)
        calls = 0
        def cancel():
            nonlocal calls
            calls += 1
            return calls >= 4
        with self.assertRaises(Cancelled):
            d.forward([1, 2], token=CancellationToken(cancel))


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.d = SyntheticDecoder.create()
        self.s = StopSupervisor()
        self.runtime = DevelopmentRuntime(self.d, self.s)
        self.p = Principal("lab", "tester", Audience.INTERNAL,
                           frozenset({Grant("Neko", "general", Effort.LOW)}), laboratory=True)
        self.r = Request("lab", "Neko", "general", Effort.LOW)

    def test_authorized_and_retired_task(self):
        ids = ByteTokenizer().encode("Hi")
        self.assertEqual(self.runtime.inspect_logits(self.p, self.r, ids, task_id="a"), self.d.forward(ids))
        with self.assertRaises(Cancelled):
            self.s.admit("child", parent="a")

    def test_denial_before_compute(self):
        with patch.object(SyntheticDecoder, "forward", side_effect=AssertionError("Unauthorized compute")):
            for p, r in ((replace(self.p, laboratory=False), self.r),
                         (replace(self.p, audience=Audience.INDIVIDUAL), self.r),
                         (replace(self.p, grants=frozenset()), self.r),
                         (self.p, replace(self.r, tenant="other")),
                         (self.p, replace(self.r, effort=Effort.HIGH))):
                with self.assertRaises(PermissionError):
                    self.runtime.inspect_logits(p, r, [1], task_id="denied")
            self.s.stop_all()
            with self.assertRaises(Cancelled):
                self.runtime.inspect_logits(self.p, self.r, [1], task_id="stopped")

    def test_failure_retires_task(self):
        with self.assertRaises(ValueError):
            self.runtime.inspect_logits(self.p, self.r, [256], task_id="bad")
        with self.assertRaises(Cancelled):
            self.s.admit("child", parent="bad")


if __name__ == "__main__":
    unittest.main()
