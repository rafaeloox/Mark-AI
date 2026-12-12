"""Experimental differentiable tensor adapter; trusted small CPU fixtures only."""
import math

from .backend import CPUBackend


class DifferentiableBackend(CPUBackend):
    """Share reference forward accounting; array operations retain autodiff graphs."""
    def __init__(self, array_module, max_work_units):
        super().__init__(max_work_units)
        self._xp = array_module

    def _array(self, row):
        return self._xp.stack(row) if isinstance(row, (list, tuple)) else row

    def join_heads(self, parts):
        return parts[0] if len(parts) == 1 else self._xp.concatenate(parts)

    def linear(self, row, weights):
        self._charge(mac=len(row)*len(weights))
        return weights @ self._array(row)

    def rms_norm(self, row, scale):
        self._charge(elements=len(row))
        row = self._array(row)
        return row*scale/self._xp.sqrt(self._xp.mean(row*row)+1e-5)

    def rotary(self, row, position):
        self._charge(elements=len(row))
        values = []
        for j in range(0, len(row), 2):
            angle = position/(10000**(j/len(row)))
            c, s = math.cos(angle), math.sin(angle)
            a, b = row[j], row[j+1]
            values.extend((a*c-b*s, a*s+b*c))
        return self._array(values)

    def residual(self, left, right):
        self._charge(elements=len(left))
        return self._array(left)+self._array(right)

    def swiglu(self, gate, up):
        self._charge(elements=len(gate))
        return gate/(1+self._xp.exp(-gate))*up

    def _attend(self, query, keys, values):
        scores = keys @ query / math.sqrt(len(query))
        weights = self._xp.exp(scores-self._xp.max(scores))
        return (weights/self._xp.sum(weights)) @ values

    def attention(self, q, k, v, *, token=None):
        pairs = len(q)*(len(q)+1)//2
        self._charge(mac=pairs*(len(q[0])+len(v[0])), elements=pairs)
        keys, values = self._array(k), self._array(v)
        result = []
        for i, query in enumerate(q):
            if token is not None:
                token.checkpoint()
            result.append(self._attend(query, keys[:i+1], values[:i+1]))
        return result

    def attention_step(self, query, keys, values, *, token=None):
        raise NotImplementedError("Experimental adapter supports full forward only.")
