import unittest
from dataclasses import replace
from unittest.mock import patch

from mark_core.compute.backend import BudgetExceeded
from mark_core.contracts import Audience, Effort, Grant, Principal, Request
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.neural.sampling import Sampler, SamplingConfig, generate_tokens
from mark_core.neural.tokenizer import ByteTokenizer as T
from mark_core.runtime import DevelopmentRuntime
from mark_core.security.control import Cancelled, StopSupervisor


class SamplingTests(unittest.TestCase):
    def test_greedy_masks_and_ties(self):
        logits = [0.]*259
        logits[T.PAD] = logits[T.BOS] = 100
        logits[7] = logits[8] = 10
        self.assertEqual(Sampler().sample(logits), 7)
        self.assertEqual(Sampler(SamplingConfig(1, 1, 4)).sample(logits), 7)

    def test_reproducibility_and_support(self):
        logits = [-1e6]*259
        logits[7], logits[9], logits[11] = 1., 0.5, 0.
        a, b = (Sampler(SamplingConfig(1, 2, 42)) for _ in range(2))
        values = [a.sample(logits) for _ in range(200)]
        self.assertEqual(values, [b.sample(logits) for _ in range(200)])
        self.assertEqual(set(values), {7, 9})

    def test_invalid_logits_and_config(self):
        for cfg in ({'temperature': float('nan')}, {'temperature': 1e-10}, {'top_k': 258}, {'seed': True}):
            with self.assertRaises(ValueError):
                SamplingConfig(**cfg)
        for logits in ([0]*258, [float('inf')]*259, [True]*259):
            with self.assertRaises(ValueError):
                Sampler().sample(logits)

    def test_generation_matches_full_prefix(self):
        d = SyntheticDecoder.create(seed=7)
        prompt = [T.BOS, 65]
        actual = generate_tokens(d, prompt, max_new_tokens=5)
        prefix = list(prompt)
        for _ in range(5):
            i = Sampler().sample(d.forward(prefix, last_only=True)[0])
            prefix.append(i)
            if i == T.EOS:
                break
        self.assertEqual(actual.token_ids, tuple(prefix[2:]))
        self.assertEqual(actual.stop_reason, 'eos' if prefix[-1] == T.EOS else 'limit')

    def test_eos_and_limits(self):
        d = SyntheticDecoder.create(DecoderConfig(context=4))
        with patch.object(Sampler, 'sample', return_value=T.EOS):
            result = generate_tokens(d, [T.BOS], max_new_tokens=3)
        self.assertEqual((result.token_ids, result.stop_reason), ((T.EOS,), 'eos'))
        for prompt, n in (([1],4), ([T.EOS],1), ([1,T.BOS],1), ([True],1), ([1],0)):
            with self.assertRaises(ValueError):
                generate_tokens(d, prompt, max_new_tokens=n)

    def test_runtime_authorization_budget_and_cancel(self):
        d = SyntheticDecoder.create(DecoderConfig(context=64))
        s = StopSupervisor()
        r = DevelopmentRuntime(d, s)
        p = Principal('lab', 'tester', Audience.INTERNAL, frozenset({Grant('Neko','general',Effort.LOW)}), laboratory=True)
        req = Request('lab','Neko','general',Effort.LOW)
        with self.assertRaises(PermissionError):
            r.sample_tokens(replace(p, grants=frozenset()), req, [1], task_id='deny', max_new_tokens=1)
        with self.assertRaises(BudgetExceeded):
            r.sample_tokens(p, req, [1]*32, task_id='cap', max_new_tokens=1)
        self.assertEqual(r.sample_tokens(p, req, [1], task_id='ok', max_new_tokens=2), generate_tokens(d,[1],max_new_tokens=2))
        with self.assertRaises(Cancelled):
            s.admit('child', parent='ok')
        s.stop_all()
        with self.assertRaises(Cancelled):
            r.sample_tokens(p, req, [1], task_id='stop', max_new_tokens=1)
