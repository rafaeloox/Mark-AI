"""Tensor backend contract and bounded CPU reference accounting."""
import math
from dataclasses import dataclass
from typing import Protocol

from .attention import attention_step, causal_attention
from ..security.control import CancellationToken


class BudgetExceeded(RuntimeError):
    pass


class TensorBackend(Protocol):
    def join_heads(self, parts): ...
    def linear(self, row, weights): ...
    def rms_norm(self, row, scale): ...
    def rotary(self, row, position): ...
    def residual(self, left, right): ...
    def swiglu(self, gate, up): ...
    def attention(self, q, k, v, *, token: CancellationToken | None = None): ...
    def attention_step(self, query, keys, values, *, token: CancellationToken | None = None): ...


def linear(row, weights):
    return [math.fsum(x*w for x, w in zip(row, out, strict=True)) for out in weights]


def rms_norm(row, scale):
    rms = math.sqrt(math.fsum(x*x for x in row) / len(row) + 1e-5)
    return [x*s/rms for x, s in zip(row, scale, strict=True)]


def rotary(row, position):
    result = []
    for j in range(0, len(row), 2):
        angle = position / (10000 ** (j / len(row)))
        c, s = math.cos(angle), math.sin(angle)
        a, b = row[j:j+2]
        result.extend((a*c - b*s, a*s + b*c))
    return result


def residual(left, right):
    return [x+y for x, y in zip(left, right, strict=True)]


def silu(x):
    if x >= 0:
        return x / (1 + math.exp(-x))
    z = math.exp(x)
    return x*z / (1 + z)


@dataclass(frozen=True)
class WorkStats:
    mac_terms: int
    element_units: int
    kernel_calls: int

    @property
    def work_units(self):
        return self.mac_terms + self.element_units


class CPUBackend:
    """Per-run CPU oracle. Work units are a proxy, not FLOPs, joules or billing."""
    def __init__(self, max_work_units=32_000_000):
        if type(max_work_units) is not int or not 1 <= max_work_units <= 32_000_000:
            raise ValueError("Invalid work budget.")
        self._limit = max_work_units
        self._mac = self._elements = self._calls = 0

    def stats(self):
        return WorkStats(self._mac, self._elements, self._calls)

    def _charge(self, mac=0, elements=0):
        if self._mac + self._elements + mac + elements > self._limit:
            raise BudgetExceeded("Reference work budget exceeded.")
        self._mac += mac
        self._elements += elements
        self._calls += 1

    def join_heads(self, parts):
        return [value for part in parts for value in part]

    def linear(self, row, weights):
        self._charge(mac=len(row)*len(weights))
        return linear(row, weights)

    def rms_norm(self, row, scale):
        self._charge(elements=len(row))
        return rms_norm(row, scale)

    def rotary(self, row, position):
        self._charge(elements=len(row))
        return rotary(row, position)

    def residual(self, left, right):
        self._charge(elements=len(left))
        return residual(left, right)

    def swiglu(self, gate, up):
        self._charge(elements=len(gate))
        return [silu(g)*u for g, u in zip(gate, up, strict=True)]

    def attention(self, q, k, v, *, token=None):
        pairs = len(q)*(len(q)+1)//2
        self._charge(mac=pairs*(len(q[0])+len(v[0])), elements=pairs)
        return causal_attention(q, k, v, token=token)

    def attention_step(self, query, keys, values, *, token=None):
        pairs = len(keys)
        self._charge(mac=pairs*(len(query)+len(values[0])), elements=pairs)
        return attention_step(query, keys, values, token=token)
