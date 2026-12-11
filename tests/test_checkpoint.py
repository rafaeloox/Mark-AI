import hashlib
import unittest
from dataclasses import replace

from mark_core.neural.decoder import DecoderConfig, SyntheticDecoder
from mark_core.storage.checkpoint import export_checkpoint, load_checkpoint, MAX_BYTES


class CheckpointTests(unittest.TestCase):
    def test_roundtrip_exact_logits(self):
        for c in (DecoderConfig(), DecoderConfig(width=12, heads=3, layers=2)):
            blob, digest = export_checkpoint(c, seed=42)
            self.assertEqual((blob, digest), export_checkpoint(c, seed=42))
            loaded = load_checkpoint(blob, expected_sha256=digest, config=c, seed=42)
            expected = SyntheticDecoder.create(c, seed=42)
            self.assertEqual(loaded, expected)
            self.assertEqual(loaded.forward([1,2,3]), expected.forward([1,2,3]))

    def test_corruption_even_with_recomputed_outer_digest(self):
        blob, digest = export_checkpoint()
        corrupted = blob[:-1]+bytes([blob[-1]^1])
        for data in (corrupted, blob[:-1], blob+b'x'):
            with self.assertRaises(ValueError):
                load_checkpoint(data, expected_sha256=digest)
            with self.assertRaises(ValueError):
                load_checkpoint(data, expected_sha256=hashlib.sha256(data).hexdigest())

    def test_identity_and_provenance(self):
        c = DecoderConfig()
        blob, digest = export_checkpoint(c, seed=5)
        for cfg, seed in ((c,0),(replace(c,context=33),5),(replace(c,heads=1),5)):
            with self.assertRaises(ValueError):
                load_checkpoint(blob,expected_sha256=digest,config=cfg,seed=seed)

    def test_bounds_and_pin(self):
        blob, digest = export_checkpoint()
        for pin in ('a'*64, 'é'*64, None):
            with self.assertRaises(ValueError):
                load_checkpoint(blob,expected_sha256=pin)
        with self.assertRaises(ValueError):
            load_checkpoint(b'x'*(MAX_BYTES+1),expected_sha256=digest)
        with self.assertRaises(ValueError):
            load_checkpoint(bytearray(blob),expected_sha256=digest)
