"""Untrained, reversible UTF-8 byte tokenizer for CPU reference tests."""
from itertools import islice


class ByteTokenizer:
    PAD, BOS, EOS = 256, 257, 258
    vocab_size = 259

    def __init__(self, max_bytes: int = 8192):
        if type(max_bytes) is not int or not 1 <= max_bytes <= 1_048_576:
            raise ValueError("Invalid byte budget.")
        self.max_bytes = max_bytes

    def encode(self, text: str, *, frame: bool = True) -> list[int]:
        if not isinstance(text, str) or type(frame) is not bool:
            raise TypeError("Expected text and a Boolean frame flag.")
        if len(text) > self.max_bytes:
            raise ValueError("Input exceeds the byte budget.")
        data = text.encode("utf-8", errors="strict")
        if len(data) > self.max_bytes:
            raise ValueError("Input exceeds the byte budget.")
        return [self.BOS, *data, self.EOS] if frame else list(data)

    def decode(self, tokens, *, frame: bool = True) -> str:
        if type(frame) is not bool:
            raise TypeError("Expected a Boolean frame flag.")
        limit = self.max_bytes + (2 if frame else 0)
        ids = list(islice(iter(tokens), limit + 1))
        if len(ids) > limit or any(type(i) is not int for i in ids):
            raise ValueError("Invalid token sequence.")
        if frame:
            if len(ids) < 2 or ids[0] != self.BOS or ids[-1] != self.EOS:
                raise ValueError("Missing sequence boundaries.")
            ids = ids[1:-1]
        if any(not 0 <= i <= 255 for i in ids):
            raise ValueError("Unexpected token ID.")
        return bytes(ids).decode("utf-8", errors="strict")
