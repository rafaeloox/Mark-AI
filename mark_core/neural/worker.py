"""Fixed synthetic token worker. Private protocol, not an authorization boundary."""
import json
import sys
from dataclasses import asdict

from ..compute.backend import CPUBackend
from ..security.limits import apply_worker_limits
from .decoder import SyntheticDecoder
from .sampling import SamplingConfig, generate_tokens


def decode_object(raw, keys):
    def pairs(items):
        obj = dict(items)
        if len(obj) != len(items):
            raise ValueError("Duplicate JSON field.")
        return obj
    if type(raw) is not bytes or not 1 <= len(raw) <= 4096:
        raise ValueError("Invalid protocol length.")
    obj = json.loads(raw, object_pairs_hook=pairs)
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError("Invalid protocol fields.")
    return obj


def main():
    apply_worker_limits()
    obj = decode_object(sys.stdin.buffer.read(4097),
                        ("version", "ids", "max_new_tokens", "temperature", "top_k", "seed", "work"))
    if type(obj["version"]) is not int or obj["version"] != 1:
        raise ValueError("Unsupported worker protocol.")
    config = SamplingConfig(obj["temperature"], obj["top_k"], obj["seed"])
    backend = CPUBackend(obj["work"])
    result = generate_tokens(SyntheticDecoder.create(), obj["ids"],
                             max_new_tokens=obj["max_new_tokens"], config=config, backend=backend)
    sys.stdout.write(json.dumps({"version": 1, **asdict(result)}, separators=(",", ":")))


if __name__ == "__main__":
    main()
