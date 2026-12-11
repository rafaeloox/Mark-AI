"""Bounded synthetic next-token objective inspection; never updates weights."""
import math
from dataclasses import dataclass

from ..compute.backend import CPUBackend, WorkStats
from ..neural.decoder import DecoderConfig, SyntheticDecoder
from ..neural.tokenizer import ByteTokenizer
from .objective import cross_entropy


@dataclass(frozen=True)
class DryRunPlan:
    decoder: DecoderConfig = DecoderConfig()
    seed: int = 0
    max_target_tokens: int = 128
    max_work_units: int = 32_000_000

    def __post_init__(self):
        if (type(self.decoder) is not DecoderConfig
                or type(self.seed) is not int or not 0 <= self.seed < 2**64
                or type(self.max_target_tokens) is not int or not 1 <= self.max_target_tokens <= 128
                or type(self.max_work_units) is not int or not 1 <= self.max_work_units <= 32_000_000):
            raise ValueError("Invalid dry-run plan.")


@dataclass(frozen=True)
class DryRunResult:
    target_tokens: int
    mean_loss: float
    max_abs_logit_gradient: float
    forward_work: WorkStats


def validate_batch(plan, sequences):
    if type(plan) is not DryRunPlan or type(sequences) is not tuple or not 1 <= len(sequences) <= 8:
        raise ValueError("Invalid dry-run batch.")
    total = 0
    for ids in sequences:
        if (type(ids) is not tuple or not 2 <= len(ids) <= plan.decoder.context+1
                or any(type(i) is not int for i in ids)
                or ids[0] != ByteTokenizer.BOS or ids[-1] != ByteTokenizer.EOS
                or any(not 0 <= i <= 255 for i in ids[1:-1])):
            raise ValueError("Expected a framed synthetic token sequence.")
        total += len(ids)-1
    if total > plan.max_target_tokens:
        raise ValueError("Dry-run target token limit exceeded.")
    return total


def inspect_objective(plan, sequences, *, token=None):
    """Trusted synthetic fixtures only; no optimizer, corpus loader or training loop."""
    if token is not None:
        token.checkpoint()
    total = validate_batch(plan, sequences)
    decoder = SyntheticDecoder.create(plan.decoder, seed=plan.seed)
    backend = CPUBackend(plan.max_work_units)
    losses = []
    maximum = 0.0
    for ids in sequences:
        logits = decoder.forward(ids[:-1], token=token, backend=backend)
        for row, target in zip(logits, ids[1:], strict=True):
            if token is not None:
                token.checkpoint()
            result = cross_entropy(row, target)
            losses.append(result.loss)
            maximum = max(maximum, max(map(abs, result.gradient)))
    if token is not None:
        token.checkpoint()
    return DryRunResult(total, math.fsum(losses)/total, maximum, backend.stats())
