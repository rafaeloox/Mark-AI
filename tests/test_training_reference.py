import math
import unittest
from dataclasses import replace
from unittest.mock import patch

from mark_core.compute.backend import BudgetExceeded
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.neural.tokenizer import ByteTokenizer as T
from mark_core.security.control import CancellationToken, Cancelled
from mark_core.training.dry_run import DryRunPlan, inspect_objective
from mark_core.training.objective import cross_entropy


class ObjectiveTests(unittest.TestCase):
    def test_uniform_and_shift_invariance(self):
        row = cross_entropy([0., 0., 0.], 1)
        self.assertAlmostEqual(row.loss, math.log(3))
        self.assertEqual(row, cross_entropy([1e6]*3, 1))
        for actual, expected in zip(row.gradient, (1/3, -2/3, 1/3), strict=True):
            self.assertAlmostEqual(actual, expected)

    def test_extreme_logits_and_small_tail(self):
        self.assertEqual(cross_entropy([1e6, -1e6], 1).loss, 2e6)
        row = cross_entropy([0., -40.], 0)
        self.assertGreater(row.loss, 0)
        self.assertLess(row.gradient[0], 0)
        self.assertAlmostEqual(row.loss / math.exp(-40), 1.)
        self.assertEqual(math.fsum(row.gradient), 0.)

    def test_finite_difference(self):
        logits = [0.2, -1.4, 2.1, 0.3]
        for target in range(len(logits)):
            row = cross_entropy(logits, target)
            for i, derivative in enumerate(row.gradient):
                plus, minus = logits.copy(), logits.copy()
                plus[i] += 1e-5
                minus[i] -= 1e-5
                numerical = (cross_entropy(plus, target).loss-cross_entropy(minus, target).loss)/2e-5
                self.assertAlmostEqual(derivative, numerical, places=8)
            self.assertAlmostEqual(math.fsum(row.gradient), 0.)

    def test_invalid_objective_inputs(self):
        for logits, target in (([0], 0), ([0, 1], True), ([0, 1], 2),
                               ([0, float('nan')], 0), ([0, float('inf')], 0),
                               ([True, 0], 0), ([0]*4097, 0), ([0, 1e7], 0)):
            with self.assertRaises(ValueError):
                cross_entropy(logits, target)


class DryRunTests(unittest.TestCase):
    def test_shifted_targets_and_exact_reproducibility(self):
        plan = DryRunPlan(seed=7)
        batch = ((T.BOS, 65, T.EOS), (T.BOS, 66, 67, T.EOS))
        actual = inspect_objective(plan, batch)
        self.assertEqual(actual, inspect_objective(plan, batch))
        decoder = SyntheticDecoder.create(plan.decoder, seed=7)
        # Independent moderate-logit scalar probability reference.
        expected = [math.log(math.fsum(math.exp(v) for v in row))-row[y]
                    for seq in batch for row, y in zip(decoder.forward(seq[:-1]), seq[1:], strict=True)]
        self.assertEqual(actual.target_tokens, 5)
        self.assertAlmostEqual(actual.mean_loss, math.fsum(expected)/5, places=12)
        self.assertGreater(actual.forward_work.work_units, 0)
        self.assertTrue(0 < actual.max_abs_logit_gradient <= 1)

    def test_invalid_batches_rejected_before_decoder_creation(self):
        plan = DryRunPlan(decoder=DecoderConfig(context=2), max_target_tokens=2)
        with patch.object(SyntheticDecoder, 'create', side_effect=AssertionError('Unexpected compute')):
            for batch in ((), ((T.BOS, T.PAD, T.EOS),), ((T.BOS, True, T.EOS),),
                          ((T.BOS, 65, 66, T.EOS),), ((65, T.EOS),),
                          ((T.BOS, 65, T.EOS), (T.BOS, T.EOS))):
                with self.assertRaises(ValueError):
                    inspect_objective(plan, batch)

    def test_plan_and_shared_work_budget(self):
        for options in ({'seed': True}, {'max_target_tokens': 129}, {'max_work_units': 0}):
            with self.assertRaises(ValueError):
                DryRunPlan(**options)
        batch = ((T.BOS, T.EOS),)
        plan = DryRunPlan()
        work = inspect_objective(plan, batch).forward_work.work_units
        with self.assertRaises(BudgetExceeded):
            inspect_objective(replace(plan, max_work_units=work), batch*2)

    def test_cancellation_and_no_weight_mutation(self):
        plan = DryRunPlan(seed=2)
        fixture = SyntheticDecoder.create(plan.decoder, seed=2)
        snapshot = SyntheticDecoder.create(plan.decoder, seed=2)
        with patch.object(SyntheticDecoder, 'create', return_value=fixture):
            inspect_objective(plan, ((T.BOS, 65, T.EOS),))
            self.assertEqual(fixture, snapshot)
        with self.assertRaises(Cancelled):
            inspect_objective(plan, ((T.BOS, T.EOS),), token=CancellationToken(lambda: True))
