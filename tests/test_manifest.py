import hashlib
import io
import json
import unittest
from dataclasses import replace

from mark_core.storage.manifest import Binding, Manifest, Shard, Tensor, MAX_U64, raw_bytes


def virtual(count, dtype="bf16"):
    t = Tensor("shared", (count,), dtype, (Shard(0, count // 2), Shard(count // 2, count - count // 2)))
    return Manifest("scale-v1", "virtual", (t,), (Binding("Neko", "embedding", t.id),
                    Binding("Neko", "output", t.id), Binding("Isaac", "shared", t.id)))


class ManifestTests(unittest.TestCase):
    def test_targets_without_allocating(self):
        for count in (600_000_000_000_000, 1_800_000_000_000_000):
            m = virtual(count)
            self.assertEqual(m.summary()["designed_unique"], count)
            self.assertEqual(m.summary()["raw_tensor_bytes"], 2 * count)
            self.assertEqual(m.summary()["trained_verified"], 0)
            self.assertIsNone(m.summary()["active_per_token"])
            self.assertEqual(Manifest.from_json(m.to_json()), m)

    def test_exact_integer_beyond_js_precision(self):
        m = virtual(2**53 + 1, "int4")
        self.assertEqual(Manifest.from_json(m.to_json()).summary()["designed_unique"], 2**53 + 1)
        self.assertIn('"9007199254740993"', m.to_json())
        self.assertEqual(raw_bytes(3, "int4"), 2)
        self.assertEqual(virtual(2, "int4").summary()["packed_shard_bytes"], 2)

    def test_checked_overflow(self):
        for args in ((MAX_U64 + 1,), (True,), (0,)):
            with self.assertRaises(ValueError):
                Tensor("x", args, "int4", (Shard(0, 1),))
        with self.assertRaises(ValueError):
            Tensor("x", (MAX_U64, 2), "int4", (Shard(0, 1),))
        with self.assertRaises(ValueError):
            raw_bytes(MAX_U64, "fp64")
        with self.assertRaises(ValueError):
            Shard(MAX_U64, 1)

    def test_coverage_rejected(self):
        for shards in ((Shard(0, 4), Shard(5, 5)), (Shard(0, 6), Shard(5, 5)),
                       (Shard(0, 9),), (Shard(5, 5), Shard(0, 5))):
            with self.assertRaises(ValueError):
                Tensor("x", (10,), "bf16", shards)

    def test_bindings_and_unique_counts(self):
        m = virtual(10)
        for kwargs in ({"bindings": m.bindings + (m.bindings[0],)}, {"tensors": m.tensors * 2},
                       {"bindings": (Binding("Neko", "x", "missing"),)}, {"kind": "trained"},
                       {"tensors": m.tensors + (Tensor("extra", (1,), "int8", (Shard(0, 1),)),)}):
            with self.assertRaises(ValueError):
                replace(m, **kwargs)
        self.assertEqual(m.summary()["designed_unique"], 10)

    def test_serialization_strict(self):
        original = virtual(10).to_json()
        for bad in (10, "010", "1e1", "-1", "18446744073709551616"):
            obj = json.loads(original)
            obj["tensors"][0]["shape"][0] = bad
            with self.assertRaises(ValueError):
                Manifest.from_json(json.dumps(obj))
        for bad in ('{"version":1,"version":1}', original.replace('"version":1', '"version":true'),
                    original.replace('"version":1', '"version":1,"trained":true')):
            with self.assertRaises(ValueError):
                Manifest.from_json(bad)

    def test_digest_and_length(self):
        data = b"abcd"
        s = Shard(0, 4, hashlib.sha256(data).hexdigest())
        t = Tensor("fixture", (4,), "int8", (s,))
        m = Manifest("v1", "synthetic", (t,), (Binding("Neko", "x", t.id),))
        self.assertTrue(m.verify_shard(t.id, 0, io.BytesIO(data)))
        for wrong in (b"abce", b"abc", b"abcde"):
            with self.assertRaises(ValueError):
                m.verify_shard(t.id, 0, io.BytesIO(wrong))
        with self.assertRaises(ValueError):
            m.verify_shard(t.id, 1, io.BytesIO(data))
        with self.assertRaises(ValueError):
            virtual(10).verify_shard("shared", 0, io.BytesIO(data))
        self.assertEqual(m.summary()["trained_verified"], 0)

    def test_digest_policy_and_budget(self):
        m = virtual(10)
        with self.assertRaises(ValueError):
            replace(m, kind="synthetic")
        t = Tensor("big", (17_000_000,), "int8", (Shard(0, 17_000_000, "a"*64),))
        m = Manifest("v1", "synthetic", (t,), (Binding("Neko", "x", t.id),))
        with self.assertRaises(ValueError):
            m.verify_shard(t.id, 0, io.BytesIO(b""))


if __name__ == "__main__":
    unittest.main()
