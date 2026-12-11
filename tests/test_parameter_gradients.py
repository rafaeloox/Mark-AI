"""Compare complete autodiff gradients with an independent scalar decoder."""
import importlib.util
import math
import unittest
from dataclasses import replace
from unittest.mock import patch

from mark_core.compute.backend import BudgetExceeded
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.neural.tokenizer import ByteTokenizer as T
from mark_core.security.control import CancellationToken, Cancelled
from mark_core.training.dry_run import DryRunPlan, inspect_objective
from mark_core.training.gradients import bind_parameters, inspect_gradients, parameter_groups
from mark_core.training.objective import cross_entropy

TORCH = importlib.util.find_spec('torch') is not None
JAX = importlib.util.find_spec('jax') is not None


def scalar_loss(decoder, batch):
    losses = [cross_entropy(row, target).loss for seq in batch
              for row, target in zip(decoder.forward(seq[:-1]), seq[1:], strict=True)]
    return math.fsum(losses)/len(losses)


def perturb(tensor, epsilon):
    """Deterministic direction affecting every value; never mutate source fixture."""
    matrix = isinstance(tensor[0], tuple)
    rows = tensor if matrix else (tensor,)
    direction = tuple((i % 7-3)/7 for i in range(sum(map(len, rows))))
    iterator = iter(direction)
    changed = tuple(tuple(x+epsilon*next(iterator) for x in row) for row in rows)
    return changed if matrix else changed[0], direction


class GradientContractTests(unittest.TestCase):
    def test_parameter_inventory_and_shared_embedding(self):
        for config in (DecoderConfig(), DecoderConfig(width=4, heads=1, ff_width=8, layers=2)):
            decoder = SyntheticDecoder.create(config, seed=7)
            groups = tuple(parameter_groups(decoder))
            tensors = tuple(value for _, value in groups)
            self.assertEqual(len({name for name, _ in groups}), len(groups))
            self.assertEqual(sum(len(perturb(v, 0)[1]) for v in tensors), config.parameter_count)
            bound = bind_parameters(config, tensors)
            self.assertIs(bound.embeddings, decoder.embeddings)
            self.assertEqual(bound, decoder)
            with self.assertRaises(ValueError):
                bind_parameters(config, tensors[:-1])

    def test_limits_and_unknown_backend_before_fixture_creation(self):
        plan = DryRunPlan()
        batch = ((T.BOS, 65, T.EOS),)
        with patch.object(SyntheticDecoder, 'create', side_effect=AssertionError('Unexpected compute')):
            for p, b, framework in ((plan, batch, 'unknown'),
                                    (replace(plan, decoder=DecoderConfig(width=16)), batch, 'torch'),
                                    (plan, ((T.BOS, *([65]*8), T.EOS),), 'jax'),
                                    (plan, ((T.BOS, T.PAD, T.EOS),), 'torch')):
                with self.assertRaises(ValueError):
                    inspect_gradients(p, b, framework=framework)
            with self.assertRaises(Cancelled):
                inspect_gradients(plan, batch, framework='torch', token=CancellationToken(lambda: True))


@unittest.skipUnless(TORCH, 'Optional PyTorch experiment not installed')
class TorchGradientTests(unittest.TestCase):
    def test_all_parameter_groups_against_directional_finite_difference(self):
        plan = DryRunPlan(decoder=DecoderConfig(width=4, heads=1, ff_width=8, layers=2), seed=7)
        batch = ((T.BOS, 65, 65, T.EOS), (T.BOS, 66, T.EOS))
        fixture = SyntheticDecoder.create(plan.decoder, seed=plan.seed)
        groups = tuple(parameter_groups(fixture))
        tensors = tuple(v for _, v in groups)
        report = inspect_gradients(plan, batch, framework='torch')
        self.assertAlmostEqual(report.mean_loss, scalar_loss(fixture, batch), places=12)
        self.assertEqual(sum(len(g.values) for g in report.gradients), plan.decoder.parameter_count)
        epsilon = 1e-5
        for index, ((name, tensor), grad) in enumerate(zip(groups, report.gradients, strict=True)):
            self.assertEqual(grad.name, name)
            plus, direction = perturb(tensor, epsilon)
            minus, _ = perturb(tensor, -epsilon)
            a = bind_parameters(plan.decoder, tensors[:index]+(plus,)+tensors[index+1:])
            b = bind_parameters(plan.decoder, tensors[:index]+(minus,)+tensors[index+1:])
            numerical = (scalar_loss(a, batch)-scalar_loss(b, batch))/(2*epsilon)
            analytical = math.fsum(g*d for g, d in zip(grad.values, direction, strict=True))
            self.assertAlmostEqual(analytical, numerical, delta=2e-6, msg=name)
        self.assertEqual(fixture, SyntheticDecoder.create(plan.decoder, seed=plan.seed))

    def test_shared_forward_budget(self):
        plan = DryRunPlan()
        seq = (T.BOS, T.EOS)
        cap = inspect_objective(plan, (seq,)).forward_work.work_units
        with self.assertRaises(BudgetExceeded):
            inspect_gradients(replace(plan, max_work_units=cap), (seq, seq), framework='torch')


@unittest.skipUnless(TORCH and JAX, 'Optional cross-framework experiment not installed')
class CrossFrameworkTests(unittest.TestCase):
    def test_complete_gradient_parity(self):
        plan = DryRunPlan(seed=7)
        batch = ((T.BOS, 65, 65, T.EOS),)
        reference = inspect_objective(plan, batch)
        torch = inspect_gradients(plan, batch, framework='torch')
        jax = inspect_gradients(plan, batch, framework='jax')
        self.assertAlmostEqual(torch.mean_loss, reference.mean_loss, places=12)
        self.assertAlmostEqual(jax.mean_loss, reference.mean_loss, places=12)
        self.assertEqual(sum(len(g.values) for g in jax.gradients), plan.decoder.parameter_count)
        for left, right in zip(torch.gradients, jax.gradients, strict=True):
            self.assertEqual((left.name, left.shape), (right.name, right.shape))
            self.assertLessEqual(max(abs(x-y) for x, y in zip(left.values, right.values, strict=True)), 1e-12)
