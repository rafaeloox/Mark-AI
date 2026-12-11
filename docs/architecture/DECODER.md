# Causal decoder reference — development slice 2

This is a bounded, standard-library CPU implementation for Neko architecture experiments, not a trained model. No external weights, inference service, dataset, training, or infrastructure acquisition.

## Design
DecoderConfig validates positive integer dimensions: width <=64, heads <=8, feed-forward width <=128, layers <=4, context <=64; each head has even width for rotary position encoding. Default width 8, two heads, FF width 16, one layer, context 32, vocabulary 259. Parameters: V*d + L*(4*d*d + 3*d*f + 2*d) + d = 2,736 by default. Input and output embeddings are tied. Bias-free, pre-normalized causal blocks: RMSNorm, Q/K/V projections, per-head RoPE, existing causal attention, output projection/residual, RMSNorm, SwiGLU/residual. Final RMSNorm and tied projection return raw logits for all input positions. The existing byte tokenizer supplies IDs; padding and overlong sequences are rejected.

SyntheticDecoder.create builds immutable tuple fixtures from a bounded seed, not learned weights. Direct construction and helper math are trusted internal reference code, not a validated checkpoint loader. No sampling, KV cache, gradients, training or generation implemented. Do not interpret logits as knowledge. No claim of numerical equivalence across hardware or optimal architecture.

## Runtime and security boundary
DevelopmentRuntime requires a trusted Principal, explicit grant, matching tenant, INTERNAL audience and laboratory flag; only Neko/general inspection is available. Authorization happens before computation. StopSupervisor admits the task; cooperative cancellation is checked during the forward pass and before returning, and tasks are retired on success/error. The supervisor retains task records; bounded lifecycle cleanup, atomic publication, process isolation, authenticated independent persistent Switch Off and resource quotas remain pending. This harness is not a service, public inference interface, or security boundary against arbitrary Python callers. Effort authorization is enforced, but effort-specific compute allocation is not yet implemented.

## Evidence
Python 3.13.5 CPU: python -m unittest discover -v, 26 passed, 0 failures/skips (3.692 s). Eight new tests cover parameter count/configuration, numeric references, seed reproducibility, causal prefix invariance, finite output, zero fixture, invalid tokens, cancellation and permission checks before computation, task retirement on success/error. Smoke check: "Mark" tokenizes into six IDs and yields logits shape 6 x 259. Existing 18 tests still pass. Source and test blob hashes must match tested local files before merge.

## Next
Add backend tensor contract and independent end-to-end numeric oracle, then incremental inference/KV cache parity, bounded sampling and synthetic checkpoint manifest/load validation. Develop the independent persistent shutdown supervisor and lifecycle limits before exposing any service. No weight updates until the approved training window.
