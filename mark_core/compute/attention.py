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
    scale = math.sqrt(d)
    result = []
    for i, query in enumerate(q):
        if token is not None:
            token.checkpoint()
        scores = [math.fsum(a * b for a, b in zip(query, k[j])) / scale for j in range(i + 1)]
        peak = max(scores)
        weights = [math.exp(s - peak) for s in scores]
        total = math.fsum(weights)
        result.append([math.fsum(w / total * v[j][c] for j, w in enumerate(weights))
                       for c in range(dv)])
    if token is not None:
        token.checkpoint()
    return result
