import math
import unittest
from dataclasses import replace

from mark_core.compute.backend import CPUBackend, BudgetExceeded
from mark_core.compute.attention import attention_step
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.neural.incremental import IncrementalDecoder
from mark_core.runtime import DevelopmentRuntime
from mark_core.security.control import Cancelled, CancellationToken, StopSupervisor


class IncrementalTests(unittest.TestCase):
    def test_prefix_parity(self):
        for config in (DecoderConfig(), DecoderConfig(width=12, heads=3, layers=3, ff_width=17)):
            for seed in (0, 42):
                d = SyntheticDecoder.create(config, seed=seed)
                ids = [257, 65, 0, 255, 65, 258]
                s = IncrementalDecoder(d)
                for i, ident in enumerate(ids):
                    self.assertEqual(s.step(ident), d.forward(ids[:i+1], last_only=True)[0])
                self.assertEqual(s.logical_cache_bytes, 16*len(ids)*config.width*config.layers)
                s.close()
                self.assertEqual(s.logical_cache_bytes, 0)
                with self.assertRaises(ValueError):
                    s.step(1)

    def test_attention_independent_oracle(self):
        q = [1., 2.]
        keys = [[0., 1.], [2., -1.], [1., 0.]]
        values = [[1., 2.], [3., 4.], [5., 6.]]
        weights = [math.exp(sum(a*b for a,b in zip(q,k))/math.sqrt(2)) for k in keys]
        expected = [sum(w*v[c] for w,v in zip(weights,values))/sum(weights) for c in range(2)]
        for a,b in zip(attention_step(q, keys, values), expected):
            self.assertAlmostEqual(a,b,places=14)
        for bad in ([], [[float('nan'), 1]], [[1]]):
            with self.assertRaises(ValueError):
                attention_step(q, bad, values)

    def test_context_and_session_isolation(self):
        d = SyntheticDecoder.create(DecoderConfig(context=2))
        a, b = IncrementalDecoder(d), IncrementalDecoder(d)
        self.assertIsNone(a.step(65, output=False))
        for bad in (True, -1, 256, 259):
            with self.assertRaises(ValueError):
                a.step(bad)
        self.assertEqual(a.position, 1)
        self.assertEqual(b.step(66), d.forward([66])[0])
        self.assertEqual(a.step(66), d.forward([65,66])[-1])
        with self.assertRaises(ValueError):
            a.step(67)
        self.assertEqual(a.position, 2)

    def test_failed_step_atomic(self):
        d = SyntheticDecoder.create()
        b = CPUBackend(100)
        s = IncrementalDecoder(d, backend=b)
        with self.assertRaises(BudgetExceeded):
            s.step(65)
        self.assertEqual(s.position, 0)
        self.assertEqual(s.logical_cache_bytes, 0)
        self.assertGreater(b.stats().work_units, 0)
        calls = 0
        def cancelled():
            nonlocal calls
            calls += 1
            return calls >= 4
        s = IncrementalDecoder(d, token=CancellationToken(cancelled))
        with self.assertRaises(Cancelled):
            s.step(65)
        self.assertEqual(s.position, 0)

    def test_work_savings_against_repeated_prefixes(self):
        d = SyntheticDecoder.create(seed=7)
        ids = list(range(16))
        a, b = CPUBackend(), CPUBackend()
        s = IncrementalDecoder(d, backend=b)
        for i, ident in enumerate(ids):
            self.assertEqual(s.step(ident), d.forward(ids[:i+1], backend=a, last_only=True)[0])
        self.assertLess(b.stats().work_units, a.stats().work_units)
        self.assertEqual(s.logical_cache_bytes, 2048)

    def test_runtime_authorization_and_parity(self):
        d = SyntheticDecoder.create()
        sup = StopSupervisor()
        r = DevelopmentRuntime(d, sup)
        p = Principal('lab', 'tester', Audience.INTERNAL,
                      frozenset({Grant('Neko', 'general', Effort.LOW)}), laboratory=True)
        req = Request('lab', 'Neko', 'general', Effort.LOW)
        ids = [1, 2, 3]
        for last in (False, True):
            out = r.inspect_profile(p, req, ids, task_id=str(last), incremental=True, last_only=last)
            self.assertEqual(out.logits, d.forward(ids, last_only=last))
            self.assertIsNone(out.energy_joules)
        with self.assertRaises(PermissionError):
            r.inspect_profile(replace(p, grants=frozenset()), req, ids, task_id='denied', incremental=True)
        with self.assertRaises(ValueError):
            r.inspect_profile(p, req, [1, 256], task_id='bad', incremental=True)
        with self.assertRaises(Cancelled):
            sup.admit('child', parent='bad')
        sup.stop_all()
        with self.assertRaises(Cancelled):
            r.inspect_profile(p, req, ids, task_id='stopped', incremental=True)
