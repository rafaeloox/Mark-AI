"""Opt-in CPU autodiff experiments on immutable synthetic parameters only."""
import math
from dataclasses import dataclass, fields

from ..compute.differentiable import DifferentiableBackend
from ..neural.decoder import BlockWeights, SyntheticDecoder
from .dry_run import validate_batch


@dataclass(frozen=True)
class ParameterGradient:
    name: str
    shape: tuple[int, ...]
    values: tuple[float, ...]


@dataclass(frozen=True)
class GradientReport:
    framework: str
    mean_loss: float
    gradients: tuple[ParameterGradient, ...]


def parameter_groups(decoder):
    yield "embeddings", decoder.embeddings
    for index, block in enumerate(decoder.blocks):
        for field in fields(BlockWeights):
            yield f"blocks.{index}.{field.name}", getattr(block, field.name)
    yield "final_norm", decoder.final_norm


def bind_parameters(config, tensors):
    """Bind each unique tensor once; output projection reuses embeddings."""
    count = len(fields(BlockWeights))
    if len(tensors) != 2+config.layers*count:
        raise ValueError("Invalid parameter group count.")
    blocks = tuple(BlockWeights(*tensors[1+i*count:1+(i+1)*count]) for i in range(config.layers))
    return SyntheticDecoder(config, tensors[0], blocks, tensors[-1])


def _batch_loss(xp, rows, targets):
    """Target-relative softplus; preserve tiny loss and target derivatives."""
    pairs = tuple(zip(rows, targets, strict=True))
    selected = xp.stack([row[target] for row, target in pairs])
    other = xp.stack([xp.concatenate((row[:target], row[target+1:]))
                      for row, target in pairs])
    peak = xp.amax(other, axis=1, keepdims=True)
    delta = (peak[:, 0]-selected) + xp.log(xp.sum(xp.exp(other-peak), axis=1))
    return xp.logaddexp(delta, xp.zeros_like(delta))


def inspect_gradients(plan, sequences, *, framework, token=None):
    """Differentiate mean next-token loss, never apply an optimizer step.

    Optional frameworks are loaded only on explicit request. CPU forward work
    is capped; graph construction, backward work and host memory are not metered.
    """
    if token is not None:
        token.checkpoint()
    total = validate_batch(plan, sequences)
    cfg = plan.decoder
    if cfg.width > 8 or cfg.ff_width > 16 or cfg.layers > 2 or total > 8:
        raise ValueError("Autodiff experiment exceeds small-fixture limits.")
    if type(framework) is not str or framework not in ("torch", "jax"):
        raise ValueError("Unsupported experimental framework.")
    groups = tuple(parameter_groups(SyntheticDecoder.create(cfg, seed=plan.seed)))

    def objective(xp, tensors):
        decoder = bind_parameters(cfg, tensors)
        backend = DifferentiableBackend(xp, plan.max_work_units)
        rows, targets = [], []
        for seq in sequences:
            rows.extend(decoder.forward(seq[:-1], backend=backend, token=token))
            targets.extend(seq[1:])
        if token is not None:
            token.checkpoint()
        loss = xp.mean(_batch_loss(xp, rows, targets))
        if token is not None:
            token.checkpoint()
        return loss

    if framework == "torch":
        import torch

        with torch.inference_mode(False), torch.enable_grad():
            tensors = tuple(torch.tensor(v, device="cpu", dtype=torch.float64, requires_grad=True)
                            for _, v in groups)
            loss = objective(torch, tensors)
            gradients = torch.autograd.grad(loss, tensors)
            result = _report(framework, groups, loss.detach(), gradients, token)
    else:
        import jax
        import jax.numpy as jnp

        with jax.enable_x64(), jax.default_device(jax.devices("cpu")[0]):
            tensors = tuple(jnp.asarray(v, dtype=jnp.float64) for _, v in groups)
            loss, gradients = jax.value_and_grad(lambda params: objective(jnp, params))(tensors)
            result = _report(framework, groups, loss, gradients, token)
    return result


def _report(framework, groups, loss, gradients, token):
    result = []
    for (name, original), grad in zip(groups, gradients, strict=True):
        if token is not None:
            token.checkpoint()
        shape = (len(original), len(original[0])) if isinstance(original[0], tuple) else (len(original),)
        if tuple(grad.shape) != shape:
            raise ValueError("Invalid gradient shape.")
        values = tuple(float(v) for v in grad.reshape(-1).tolist())
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Nonfinite parameter gradient.")
        result.append(ParameterGradient(name, shape, values))
    mean_loss = float(loss)
    if not math.isfinite(mean_loss) or mean_loss < 0:
        raise ValueError("Invalid objective value.")
    if token is not None:
        token.checkpoint()
    return GradientReport(framework, mean_loss, tuple(result))
