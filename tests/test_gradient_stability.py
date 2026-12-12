"""Regression tests for the batched differentiable objective and head assembly."""
import importlib.util
import math
import sys
import unittest

from mark_core.compute.backend import CPUBackend
from mark_core.compute.differentiable import DifferentiableBackend
from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.training.dry_run import DryRunPlan
from mark_core.training.gradients import _batch_loss, inspect_gradients
from mark_core.training.objective import cross_entropy

ROWS = ((0., -40., -45.), (-45., -40., 0.), (0., 0., 0.),
        (-1e6, 1e6, 0.), (1e6, 1e6, -1e6), (0., -700., -710.))
TARGETS = (0, 2, 1, 0, 1, 0)
TORCH = importlib.util.find_spec('torch') is not None
JAX = importlib.util.find_spec('jax') is not None


class GradientStabilityTests(unittest.TestCase):
    def assert_reference(self, losses, derivatives, *, allow_subnormal_flush=False):
        for row, target, loss, gradient in zip(ROWS, TARGETS, losses, derivatives, strict=True):
            reference = cross_entropy(row, target)
            self.assertTrue(math.isclose(loss, reference.loss, rel_tol=1e-12, abs_tol=0.0))
            for actual, expected in zip(gradient, reference.gradient, strict=True):
                # XLA CPU may flush FP64 subnormals; never permit this for normal values.
                if allow_subnormal_flush and actual == 0.0 and 0 < abs(expected) < sys.float_info.min:
                    continue
                self.assertTrue(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-320),
                                (row, target, actual, expected))

    @unittest.skipUnless(TORCH, 'Optional PyTorch experiment not installed')
    def test_torch_extreme_batched_loss_and_gradient(self):
        import torch

        x = torch.tensor(ROWS, dtype=torch.float64, device='cpu', requires_grad=True)
        losses = _batch_loss(torch, x, TARGETS)
        gradient, = torch.autograd.grad(losses.sum(), x)
        self.assert_reference(losses.tolist(), gradient.tolist())

    @unittest.skipUnless(JAX, 'Optional JAX experiment not installed')
    def test_jax_extreme_batched_loss_and_gradient(self):
        import jax
        import jax.numpy as jnp

        with jax.enable_x64(), jax.default_device(jax.devices('cpu')[0]):
            x = jnp.asarray(ROWS, dtype=jnp.float64)
            losses = _batch_loss(jnp, x, TARGETS)
            gradient = jax.grad(lambda v: _batch_loss(jnp, v, TARGETS).sum())(x)
            self.assert_reference(losses.tolist(), gradient.tolist(), allow_subnormal_flush=True)

    @unittest.skipUnless(TORCH, 'Optional PyTorch experiment not installed')
    def test_torch_caller_inference_mode_is_restored(self):
        import torch

        plan, batch = DryRunPlan(seed=7), ((257, 65, 258),)
        expected = inspect_gradients(plan, batch, framework='torch')
        with torch.inference_mode(), torch.device('meta'):
            self.assertEqual(inspect_gradients(plan, batch, framework='torch'), expected)
            self.assertTrue(torch.is_inference_mode_enabled())
            self.assertEqual(torch.empty(0).device.type, 'meta')
        self.assertFalse(torch.is_inference_mode_enabled())

    @unittest.skipUnless(TORCH, 'Optional PyTorch experiment not installed')
    def test_head_join_preserves_tensor_gradient(self):
        import torch

        backend = DifferentiableBackend(torch, 100)
        parts = (torch.tensor([1., 2.], requires_grad=True),
                 torch.tensor([3., 4.], requires_grad=True))
        joined = backend.join_heads(parts)
        self.assertEqual(joined.tolist(), [1., 2., 3., 4.])
        self.assertEqual(tuple(g.tolist() for g in torch.autograd.grad(joined.sum(), parts)),
                         ([1., 1.], [1., 1.]))
        self.assertIs(backend.join_heads(parts[:1]), parts[0])
        self.assertEqual(backend.stats().work_units, 0)

    def test_scalar_causal_prefix_and_work_accounting(self):
        for heads in (1, 2, 4):
            fixture = SyntheticDecoder.create(DecoderConfig(heads=heads), seed=7)
            backend = CPUBackend()
            full = fixture.forward([257, 65, 66], backend=backend)
            self.assertEqual(full[:2], fixture.forward([257, 65]))
            last = CPUBackend()
            self.assertEqual(full[-1:], fixture.forward([257, 65, 66], backend=last, last_only=True))
            self.assertEqual(backend.stats().work_units-last.stats().work_units, 2*(259*8+8))
