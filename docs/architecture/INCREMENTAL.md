# Incremental inference and KV cache — CPU reference

Task-local Key/Value cache for the synthetic decoder. Each token computes Q/K/V once per layer; RoPE uses the absolute session position. Cached rotated keys and values are reused when attending to the prefix. Full and incremental paths share attention-row and feed-forward math, avoiding duplicate kernels. The existing CPU oracle remains available. No training or generated text is implemented.

## Boundaries
The trusted lab runtime authorizes the request before admitting a task. Optional incremental mode uses the same token/work budgets and cooperative cancellation as the full path. The cache belongs to one session, is bounded by decoder context (maximum 64 tokens), never persisted or shared, and is closed in finally. A failed step does not publish pending KV entries or advance position; already charged work is retained. A lock serializes session operations. Closing drops references, not secure erasure; this is not a production isolation boundary. No cross-request reuse, eviction, accelerator allocation, authenticated persistent supervisor or public API. Cancellation remains cooperative, not atomic with external publication.

## Evidence
Python 3.13.5 CPU: baseline 50 passed (5.552 s); revised 56 passed (5.010 s), no failures/skips. Six new tests cover exact full-prefix parity across seeds and multilayer configurations, independent multi-key attention arithmetic, session isolation and bounds, failure/cancellation atomicity, work savings and runtime authorization. The independent oracle covers attention, not the entire multilayer decoder.

Default synthetic decoder, seed 7, input IDs 0–15: repeated prefix inference with last-only projection 143,712 proxy units, incremental 46,992 (67.301% fewer), all 16 final-position logit rows exactly equal. Kernel calls 2,240 vs 320. Logical cache payload 2,048 bytes assuming 8 bytes/scalar, not actual Python heap. This comparison is sequential prefix recomputation, not a single batched forward pass. Proxy units exclude copying, validation and memory overhead; no energy, latency or production throughput improvement is claimed.

Next: bounded sampling and synthetic checkpoint loader with verified shape, dtype, integrity and provenance; independent persistent supervisor and intent integration before service. No new dependencies, hardware or training.
