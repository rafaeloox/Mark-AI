"""Bounded FP64 reference for categorical cross-entropy and logit derivatives."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class LossRow:
    loss: float
    gradient: tuple[float, ...]


def cross_entropy(logits, target):
    """Return -log p(target) and d(loss)/d(logits), not weight gradients."""
    if (type(logits) not in (list, tuple) or not 2 <= len(logits) <= 4096
            or type(target) is not int or not 0 <= target < len(logits)
            or any(type(x) not in (int, float) or not -1e6 <= x <= 1e6 for x in logits)):
        raise ValueError("Invalid categorical objective input.")
    peak_index = max(range(len(logits)), key=logits.__getitem__)
    peak = logits[peak_index]
    weights = [math.exp(x-peak) for x in logits]
    tail = math.fsum(w for i, w in enumerate(weights) if i != peak_index)
    normalizer = 1.0 + tail
    gradient = [w/normalizer for w in weights]
    # Avoid cancellation when target probability rounds to one.
    gradient[target] = -math.fsum(p for i, p in enumerate(gradient) if i != target)
    loss = (peak-logits[target]) + math.log1p(tail)
    return LossRow(loss, tuple(gradient))
