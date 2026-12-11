"""Small, bounded CPU oracle for causal scaled dot-product attention."""
import math
from ..security.control import CancellationToken


def causal_attention(q, k, v, *, token: CancellationToken | None = None):
    if not all(isinstance(m, (list, tuple)) for m in (q, k, v)):
        raise ValueError("Expected matrices.")
    n = len(q)
    if not 1 <= n <= 128 or len(k) != n or len(v) != n:
        raise ValueError("Invalid sequence length.")
    if not all(isinstance(m[0], (tuple, list)) for m in (q, k, v)):
        raise ValueError("Expected matrix rows.")
    d, dv = len(q[0]), len(v[0])
    if not 1 <= d <= 128 or not 1 <= dv <= 128:
        raise ValueError("Invalid dimensions.")
    for matrix, width in ((q, d), (k, d), (v, dv)):
        for row in matrix:
            if not isinstance(row, (list, tuple)) or len(row) != width:
                raise ValueError("Invalid matrix shape.")
            if any(type(x) not in (int, float) or not -1e6 <= x <= 1e6 for x in row):
                raise ValueError("Invalid numeric value.")
    result = []
    for i, query in enumerate(q):
        if token is not None:
            token.checkpoint()
        result.append(_attend_row(query, k[:i+1], v[:i+1]))
    if token is not None:
        token.checkpoint()
    return result


def _attend_row(query, keys, values):
    scale = math.sqrt(len(query))
    scores = [math.fsum(a*b for a, b in zip(query, key)) / scale for key in keys]
    peak = max(scores)
    weights = [math.exp(s - peak) for s in scores]
    total = math.fsum(weights)
    return [math.fsum(w / total * value[c] for w, value in zip(weights, values))
            for c in range(len(values[0]))]


def attention_step(query, keys, values, *, token=None):
    """Single query over a bounded, already causal prefix of keys and values."""
    if token is not None:
        token.checkpoint()
    if (not isinstance(keys, (list, tuple)) or not isinstance(values, (list, tuple))
            or not 1 <= len(keys) <= 128 or len(keys) != len(values)
            or not isinstance(query, (list, tuple)) or not 1 <= len(query) <= 128
            or not isinstance(values[0], (list, tuple)) or not 1 <= len(values[0]) <= 128):
        raise ValueError("Invalid attention prefix.")
    for rows, width in (((query,), len(query)), (keys, len(query)), (values, len(values[0]))):
        for row in rows:
            if (not isinstance(row, (list, tuple)) or len(row) != width
                    or any(type(x) not in (int, float) or not -1e6 <= x <= 1e6 for x in row)):
                raise ValueError("Invalid attention prefix values.")
    result = _attend_row(query, keys, values)
    if token is not None:
        token.checkpoint()
    return result
