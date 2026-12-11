"""Bounded metadata-only parameter accounting; never allocate model weights."""
import hashlib
import hmac
import json
import math
import re
from dataclasses import dataclass

from ..contracts import MODELS

MAX_U64 = (1 << 64) - 1
MAX_RECORDS = 4096
MAX_JSON = 4 * 1024 * 1024
MAX_VERIFY_BYTES = 16 * 1024 * 1024
BITS = {"fp64": 64, "fp32": 32, "bf16": 16, "fp16": 16, "fp8": 8, "int8": 8, "int4": 4}
_ID = re.compile(r"[A-Za-z0-9_.-]{1,128}\Z")
_HASH = re.compile(r"[0-9a-f]{64}\Z")


def checked(value):
    if type(value) is not int or not 0 <= value <= MAX_U64:
        raise ValueError("Integer outside uint64 range.")
    return value


def decimal(value):
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]{0,19}", value):
        raise ValueError("Expected a canonical unsigned decimal string.")
    return checked(int(value))


def identifier(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError("Invalid identifier.")
    return value


def fields(obj, names):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError("Unexpected manifest fields.")
    return obj


def records(value):
    if not isinstance(value, list) or len(value) > MAX_RECORDS:
        raise ValueError("Invalid record list.")
    return value


def raw_bytes(count, dtype):
    checked(count)
    if not isinstance(dtype, str) or dtype not in BITS:
        raise ValueError("Unsupported dtype.")
    return checked((count * BITS[dtype] + 7) // 8)


@dataclass(frozen=True)
class Shard:
    start: int
    count: int
    sha256: str | None = None

    def __post_init__(self):
        checked(self.start)
        if not checked(self.count):
            raise ValueError("Empty shard.")
        checked(self.start + self.count)
        if self.sha256 is not None and (not isinstance(self.sha256, str) or not _HASH.fullmatch(self.sha256)):
            raise ValueError("Invalid SHA-256 digest.")


@dataclass(frozen=True)
class Tensor:
    id: str
    shape: tuple[int, ...]
    dtype: str
    shards: tuple[Shard, ...]

    def __post_init__(self):
        identifier(self.id)
        if not isinstance(self.shape, tuple) or not 1 <= len(self.shape) <= 16:
            raise ValueError("Invalid tensor rank.")
        for dim in self.shape:
            if not checked(dim):
                raise ValueError("Empty dimension.")
        count = self.count
        raw_bytes(count, self.dtype)
        if not isinstance(self.shards, tuple) or not 1 <= len(self.shards) <= MAX_RECORDS:
            raise ValueError("Invalid shard list.")
        offset = 0
        for shard in self.shards:
            if not isinstance(shard, Shard) or shard.start != offset:
                raise ValueError("Shard gap, overlap, or unordered coverage.")
            offset = checked(offset + shard.count)
        if offset != count:
            raise ValueError("Incomplete tensor coverage.")
        checked(sum(raw_bytes(s.count, self.dtype) for s in self.shards))

    @property
    def count(self):
        return checked(math.prod(self.shape))


@dataclass(frozen=True)
class Binding:
    model: str
    name: str
    tensor_id: str

    def __post_init__(self):
        if not isinstance(self.model, str) or self.model not in MODELS:
            raise ValueError("Unknown model.")
        identifier(self.name)
        identifier(self.tensor_id)


@dataclass(frozen=True)
class Manifest:
    revision: str
    kind: str
    tensors: tuple[Tensor, ...]
    bindings: tuple[Binding, ...]

    def __post_init__(self):
        identifier(self.revision)
        if self.kind not in ("virtual", "synthetic"):
            raise ValueError("Only virtual or synthetic development manifests are supported.")
        if (not isinstance(self.tensors, tuple) or not 1 <= len(self.tensors) <= MAX_RECORDS
                or not isinstance(self.bindings, tuple) or not 1 <= len(self.bindings) <= MAX_RECORDS):
            raise ValueError("Invalid manifest records.")
        by_id = {}
        for t in self.tensors:
            if not isinstance(t, Tensor) or t.id in by_id:
                raise ValueError("Duplicate or invalid tensor.")
            by_id[t.id] = t
            if any((s.sha256 is not None) != (self.kind == "synthetic") for s in t.shards):
                raise ValueError("Digest policy does not match manifest kind.")
        if sum(len(t.shards) for t in self.tensors) > MAX_RECORDS:
            raise ValueError("Too many total shards.")
        names, referenced = set(), set()
        for b in self.bindings:
            if not isinstance(b, Binding) or b.tensor_id not in by_id or (b.model, b.name) in names:
                raise ValueError("Invalid or duplicate binding.")
            names.add((b.model, b.name))
            referenced.add(b.tensor_id)
        if referenced != set(by_id):
            raise ValueError("Unreferenced tensor.")
        self.summary()

    def summary(self):
        return {
            "designed_unique": checked(sum(t.count for t in self.tensors)),
            "initialized_verified": 0,
            "trained_verified": 0,
            "validated_verified": 0,
            "deployed_verified": 0,
            "active_per_token": None,
            "raw_tensor_bytes": checked(sum(raw_bytes(t.count, t.dtype) for t in self.tensors)),
            "packed_shard_bytes": checked(sum(raw_bytes(s.count, t.dtype) for t in self.tensors for s in t.shards)),
        }

    def to_json(self):
        obj = {"version": 1, "revision": self.revision, "kind": self.kind,
               "tensors": [{"id": t.id, "shape": [str(d) for d in t.shape], "dtype": t.dtype,
                            "shards": [{"start": str(s.start), "count": str(s.count), "sha256": s.sha256}
                                       for s in t.shards]} for t in self.tensors],
               "bindings": [{"model": b.model, "name": b.name, "tensor_id": b.tensor_id} for b in self.bindings]}
        return json.dumps(obj, sort_keys=True, separators=(",", ":"))

    @classmethod
    def from_json(cls, data):
        if not isinstance(data, str) or len(data) > MAX_JSON or len(data.encode("utf-8")) > MAX_JSON:
            raise ValueError("Manifest exceeds input budget.")

        def unique_pairs(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("Duplicate JSON key.")
                result[key] = value
            return result

        try:
            obj = fields(json.loads(data, object_pairs_hook=unique_pairs), "version revision kind tensors bindings")
            if type(obj["version"]) is not int or obj["version"] != 1:
                raise ValueError("Unsupported manifest version.")
            tensors = []
            for t in records(obj["tensors"]):
                fields(t, "id shape dtype shards")
                shards = []
                for s in records(t["shards"]):
                    fields(s, "start count sha256")
                    shards.append(Shard(decimal(s["start"]), decimal(s["count"]), s["sha256"]))
                tensors.append(Tensor(t["id"], tuple(decimal(d) for d in records(t["shape"])), t["dtype"], tuple(shards)))
            bindings = tuple(Binding(**fields(b, "model name tensor_id")) for b in records(obj["bindings"]))
            return cls(obj["revision"], obj["kind"], tuple(tensors), bindings)
        except (TypeError, RecursionError, OverflowError) as exc:
            raise ValueError("Invalid manifest.") from exc

    def verify_shard(self, tensor_id, start, stream):
        """Check a small synthetic shard's exact length and digest; no weight loading."""
        if self.kind != "synthetic":
            raise ValueError("Virtual manifests do not contain payloads.")
        identifier(tensor_id)
        checked(start)
        for t in self.tensors:
            if t.id == tensor_id:
                for s in t.shards:
                    if s.start == start:
                        size = raw_bytes(s.count, t.dtype)
                        if size > MAX_VERIFY_BYTES:
                            raise ValueError("Shard exceeds the CPU verification budget.")
                        digest = hashlib.sha256()
                        left = size
                        while left:
                            chunk = stream.read(min(left, 65536))
                            if not isinstance(chunk, bytes) or not 0 < len(chunk) <= min(left, 65536):
                                raise ValueError("Truncated or invalid payload.")
                            digest.update(chunk)
                            left -= len(chunk)
                        if stream.read(1) != b"" or not hmac.compare_digest(digest.hexdigest(), s.sha256):
                            raise ValueError("Shard length or digest mismatch.")
                        return True
        raise ValueError("Unknown shard.")
