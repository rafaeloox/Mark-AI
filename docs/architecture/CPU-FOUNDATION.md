# CPU foundation — first executable slice
Development only; no neural training, weights, GPU provisioning or dependency installation. The new mark_core package uses the Python standard library.
- Catalog: all seven models and audience/effort limits; capabilities are a small initial allowlist, not a commercial release. Explicit Grant and same-tenant validation. Principal must come from a trusted identity layer; authentication, delegation, risk policies and tool enforcement remain pending.
- ByteTokenizer: reversible UTF-8, 256 byte IDs plus PAD/BOS/EOS, strict framing, bounded input. Untrained baseline; future tokenizer learning is deferred.
- Causal attention: bounded pure-Python scaled dot-product attention, stable softmax and causal mask, cooperative checkpoints. This is a CPU oracle, not a complete Transformer, tensor library or training engine.
- StopSupervisor: in-process task/global latch, descendants inherit stops, concurrent admission is serialized. No restart API. A cooperative token is not an OS security boundary; persistence, independent process, authentication, leases, hard termination, fault/heartbeat and noncooperative workers are pending. Never use this prototype for real machinery or safety-critical decisions.
- Legacy: network inference disabled; math and procedural media fixtures remain. Comparative scoring functions retained for mocked tests only.
Acceptance evidence, 2026-12-11: Python 3.13.5 CPU, `python -m unittest discover -v`: 18 passed, no failures or skips (4.010 s), including nine new foundation tests, legacy math/media/comparison and rejection of external inference commands. All 14 code/test/fixture blob hashes match the tested local files. CLI model listing and Unicode tokenization also verified. Full runtime integration and production security are not claimed. No trainable model has been released.

Current source paths follow [CODE-ORGANIZATION.md](../engineering/CODE-ORGANIZATION.md); historical acceptance evidence above is unchanged.
