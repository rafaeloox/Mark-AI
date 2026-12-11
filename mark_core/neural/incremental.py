"""Task-local KV cache for the bounded, untrained decoder reference."""
from threading import Lock

from ..compute.backend import CPUBackend
from .decoder import SyntheticDecoder, finish_block
from .tokenizer import ByteTokenizer


class IncrementalDecoder:
    """Trusted single-task session. No shared cache, persistence or learned output.

    A failed step does not publish cache entries. Work already charged is retained.
    Closing drops references, not secure erasure of Python memory.
    """
    def __init__(self, decoder, *, backend=None, token=None):
        if not isinstance(decoder, SyntheticDecoder):
            raise ValueError("Expected a synthetic decoder.")
        self._decoder = decoder
        self._backend = CPUBackend() if backend is None else backend
        self._token = token
        self._cache = tuple(((), ()) for _ in decoder.blocks)
        self._position = 0
        self._closed = False
        self._lock = Lock()

    @property
    def position(self):
        with self._lock:
            return self._position

    @property
    def logical_cache_bytes(self):
        with self._lock:
            return 0 if self._closed else 16*self._position*self._decoder.config.width*len(self._cache)

    def close(self):
        with self._lock:
            self._cache = ()
            self._position = 0
            self._closed = True

    def _checkpoint(self):
        if self._token is not None:
            self._token.checkpoint()

    def step(self, token_id, *, output=True):
        with self._lock:
            if self._closed:
                raise ValueError("Session is closed.")
            self._checkpoint()
            d, b, pos = self._decoder, self._backend, self._position
            if (type(token_id) is not int or not 0 <= token_id < ByteTokenizer.vocab_size
                    or token_id == ByteTokenizer.PAD or pos >= d.config.context or type(output) is not bool):
                raise ValueError("Invalid incremental token or context limit.")
            row = list(d.embeddings[token_id])
            pending = []
            size = d.config.width // d.config.heads
            for w, (keys, values) in zip(d.blocks, self._cache, strict=True):
                self._checkpoint()
                norm = b.rms_norm(row, w.attention_norm)
                q, k, v = (b.linear(norm, m) for m in (w.q, w.k, w.v))
                rotated_q, rotated_k = [], []
                for start in range(0, d.config.width, size):
                    rotated_q.extend(b.rotary(q[start:start+size], pos))
                    rotated_k.extend(b.rotary(k[start:start+size], pos))
                next_keys = keys + (tuple(rotated_k),)
                next_values = values + (tuple(v),)
                joined = []
                for start in range(0, d.config.width, size):
                    self._checkpoint()
                    end = start + size
                    joined.extend(b.attention_step(rotated_q[start:end],
                                  [r[start:end] for r in next_keys],
                                  [r[start:end] for r in next_values], token=self._token))
                row = finish_block(row, joined, w, b)
                pending.append((next_keys, next_values))
            result = b.linear(b.rms_norm(row, d.final_norm), d.embeddings) if output else None
            self._checkpoint()
            self._cache = tuple(pending)
            self._position = pos + 1
            return result
