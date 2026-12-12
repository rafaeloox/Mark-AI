"""Bounded, untrained decoder reference. No training, downloads, or external inference."""
import random
from dataclasses import dataclass

from ..compute.backend import CPUBackend, TensorBackend, linear, rms_norm, rotary, residual, silu
from ..security.control import CancellationToken
from .tokenizer import ByteTokenizer


@dataclass(frozen=True)
class DecoderConfig:
    width: int = 8
    heads: int = 2
    ff_width: int = 16
    layers: int = 1
    context: int = 32

    def __post_init__(self):
        for value, limit in ((self.width, 64), (self.heads, 8), (self.ff_width, 128),
                             (self.layers, 4), (self.context, 64)):
            if type(value) is not int or not 1 <= value <= limit:
                raise ValueError("Invalid decoder dimensions.")
        if self.width % (2 * self.heads):
            raise ValueError("Each attention head must have an even width.")

    @property
    def parameter_count(self):
        d, f = self.width, self.ff_width
        return ByteTokenizer.vocab_size * d + self.layers * (4*d*d + 3*d*f + 2*d) + d



@dataclass(frozen=True)
class BlockWeights:
    q: tuple
    k: tuple
    v: tuple
    out: tuple
    gate: tuple
    up: tuple
    down: tuple
    attention_norm: tuple
    ff_norm: tuple


@dataclass(frozen=True)
class SyntheticDecoder:
    """Deterministic synthetic fixture only; output logits have no learned meaning."""
    config: DecoderConfig
    embeddings: tuple
    blocks: tuple[BlockWeights, ...]
    final_norm: tuple

    @classmethod
    def create(cls, config: DecoderConfig = DecoderConfig(), *, seed: int = 0):
        if not isinstance(config, DecoderConfig) or type(seed) is not int or not 0 <= seed < 2**64:
            raise ValueError("Invalid synthetic fixture configuration.")
        rng = random.Random(seed)
        d, f = config.width, config.ff_width

        def matrix(rows, cols):
            return tuple(tuple(rng.uniform(-0.1, 0.1) for _ in range(cols)) for _ in range(rows))

        embeddings = matrix(ByteTokenizer.vocab_size, d)
        blocks = tuple(BlockWeights(matrix(d, d), matrix(d, d), matrix(d, d), matrix(d, d),
                                    matrix(f, d), matrix(f, d), matrix(d, f), (1.0,)*d, (1.0,)*d)
                       for _ in range(config.layers))
        return cls(config, embeddings, blocks, (1.0,)*d)

    def forward(self, ids, *, token: CancellationToken | None = None,
                backend: TensorBackend | None = None, last_only: bool = False):
        if token is not None:
            token.checkpoint()
        if (not isinstance(ids, (list, tuple)) or not 1 <= len(ids) <= self.config.context
                or any(type(i) is not int or not 0 <= i < ByteTokenizer.vocab_size
                       or i == ByteTokenizer.PAD for i in ids)):
            raise ValueError("Invalid unpadded token sequence.")
        if type(last_only) is not bool:
            raise ValueError("Invalid output selection.")
        backend = CPUBackend() if backend is None else backend
        x = [self.embeddings[i] for i in ids]
        for block in self.blocks:
            if token is not None:
                token.checkpoint()
            x = self._block(x, block, token, backend)
        logits = []
        for row in (x[-1:] if last_only else x):
            if token is not None:
                token.checkpoint()
            logits.append(backend.linear(backend.rms_norm(row, self.final_norm), self.embeddings))
        if token is not None:
            token.checkpoint()
        return logits

    def _block(self, rows, w, token, backend):
        normalized = [backend.rms_norm(row, w.attention_norm) for row in rows]
        q, k, v = ([backend.linear(row, matrix) for row in normalized] for matrix in (w.q, w.k, w.v))
        size = self.config.width // self.config.heads
        joined = [[] for _ in rows]
        for head in range(self.config.heads):
            if token is not None:
                token.checkpoint()
            start, end = head*size, (head+1)*size
            qh = [backend.rotary(row[start:end], i) for i, row in enumerate(q)]
            kh = [backend.rotary(row[start:end], i) for i, row in enumerate(k)]
            vh = [row[start:end] for row in v]
            for out, part in zip(joined, backend.attention(qh, kh, vh, token=token), strict=True):
                out.append(part)
        result = []
        for row, attn in zip(rows, joined, strict=True):
            if token is not None:
                token.checkpoint()
            result.append(finish_block(row, backend.join_heads(attn), w, backend))
        return result


def finish_block(row, attention, weights, backend):
    """Shared output projection, residual and feed-forward operations."""
    x = backend.residual(row, backend.linear(attention, weights.out))
    norm = backend.rms_norm(x, weights.ff_norm)
    hidden = backend.swiglu(backend.linear(norm, weights.gate), backend.linear(norm, weights.up))
    return backend.residual(x, backend.linear(hidden, weights.down))
