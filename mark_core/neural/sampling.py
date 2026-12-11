"""Bounded sampling of synthetic token IDs, not meaningful language generation."""
import math
import random
from dataclasses import dataclass

from .incremental import IncrementalDecoder
from .tokenizer import ByteTokenizer


@dataclass(frozen=True)
class SamplingConfig:
    temperature: float = 0.0
    top_k: int = 0
    seed: int = 0

    def __post_init__(self):
        if (type(self.temperature) not in (int, float) or not 0 <= self.temperature <= 10
                or (self.temperature != 0 and self.temperature < 1e-4)
                or type(self.top_k) is not int or not 0 <= self.top_k <= 257
                or type(self.seed) is not int or not 0 <= self.seed < 2**64):
            raise ValueError("Invalid sampling configuration.")


class Sampler:
    """Task-local random state; PAD and BOS are never sampled."""
    def __init__(self, config=SamplingConfig()):
        if not isinstance(config, SamplingConfig):
            raise ValueError("Invalid sampling configuration.")
        self.config = config
        self._rng = random.Random(config.seed)

    def sample(self, logits):
        if (not isinstance(logits, (list, tuple)) or len(logits) != ByteTokenizer.vocab_size
                or any(type(x) not in (int, float) or not -1e6 <= x <= 1e6 for x in logits)):
            raise ValueError("Invalid logits.")
        ids = [i for i in range(len(logits)) if i not in (ByteTokenizer.PAD, ByteTokenizer.BOS)]
        if self.config.temperature == 0:
            return max(ids, key=lambda i: logits[i])
        ids.sort(key=lambda i: (-logits[i], i))
        if self.config.top_k:
            ids = ids[:self.config.top_k]
        peak = logits[ids[0]]
        weights = [math.exp((logits[i]-peak)/self.config.temperature) for i in ids]
        target = self._rng.random()*math.fsum(weights)
        cumulative = 0.0
        for ident, weight in zip(ids, weights, strict=True):
            cumulative += weight
            if target < cumulative:
                return ident
        return next(i for i, w in reversed(list(zip(ids, weights))) if w > 0)


@dataclass(frozen=True)
class TokenResult:
    token_ids: tuple[int, ...]
    stop_reason: str


def validate_prompt(prompt, max_new_tokens, *, context):
    if (not isinstance(prompt, (tuple, list)) or not 1 <= len(prompt) < context
            or type(max_new_tokens) is not int or not 1 <= max_new_tokens <= 64
            or len(prompt)+max_new_tokens > context
            or any(type(i) is not int or not 0 <= i < ByteTokenizer.vocab_size
                   or i == ByteTokenizer.PAD for i in prompt)):
        raise ValueError("Invalid prompt or generation budget.")
    if ByteTokenizer.EOS in prompt or ByteTokenizer.BOS in prompt[1:]:
        raise ValueError("Invalid prompt framing.")


def generate_tokens(decoder, prompt, *, max_new_tokens, config=SamplingConfig(), backend=None, token=None):
    """Synthetic test harness; caller owns authorization and backend budget."""
    if token is not None:
        token.checkpoint()
    validate_prompt(prompt, max_new_tokens, context=decoder.config.context)
    sampler = Sampler(config)
    session = IncrementalDecoder(decoder, backend=backend, token=token)
    try:
        for i, ident in enumerate(prompt):
            logits = session.step(ident, output=i == len(prompt)-1)
        result = []
        reason = "limit"
        for i in range(max_new_tokens):
            if token is not None:
                token.checkpoint()
            ident = sampler.sample(logits)
            result.append(ident)
            if ident == ByteTokenizer.EOS:
                reason = "eos"
                break
            if i+1 < max_new_tokens:
                logits = session.step(ident)
        if token is not None:
            token.checkpoint()
        return TokenResult(tuple(result), reason)
    finally:
        session.close()
