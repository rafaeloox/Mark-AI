# Neural scale specification — 2030
Canonical decision: [ADR 0002](../adr/0002-neural-scale.md). The objective is trained and usable proprietary weights, not merely addressable space. No guarantee of feasibility.

## Accounting contract
Use exact integer arithmetic, never floating-point for counts, offsets or byte sizes. Document integer width and overflow constraints in every serialization/backend. Use checked arithmetic and canonical decimal strings when exchanging integers outside the guaranteed exact range of the protocol. Model registry stores versioned manifests for logical tensors with stable identity, shape, dtype, element count, ownership, shared/tied relationships, shard coverage and integrity hashes. Distinguish:
- designed capacity, initialized unique scalar weights, actually trained unique scalar weights with provenance, validated unique weights, deployed resident/accessible weights, active weights per token/task, and trainable weights per phase;
- unique logical scalars vs replicas, tied weights, optimizer states, activations, quantization metadata and caches; never count copies, tokens, retrieved documents or procedural fixtures as parameters.
Track expert training evidence and utilization; unused/random experts do not count as trained. Validate disjoint shard coverage, no gaps or duplicates, shared identity and counts. No allocation of giant tensors just to test manifests.

## Research architecture
Evaluate dense baselines, hierarchical mixture-of-experts, sparse activation, learned routing/load balancing, shared trunks only when supported by evidence, expert/tensor/pipeline/data/context parallelism, memory hierarchies, offloading, asynchronous prefetch and heterogeneous devices. Preserve model/tenant permissions and inherited budgets at every routing boundary. No bypass via specialist selection. Each candidate requires measurable quality, routing stability, load, communication, memory bandwidth, latency, fault recovery, energy and security. Sparse activation is not a substitute for training all claimed weights.

Separate mathematical reference, tensor backend interface, compiler lowering, device topology/scheduler and distributed runtime. CPU oracle first; later CUDA/HIP and other verified SDKs. Checkpoint manifests version architecture, weights, training provenance, optimizer state, data split, precision and shard integrity; stream and recover shards, reject incomplete/corrupt/mismatched sets. Research fault-tolerant collectives and resumption with consistent optimizer state. No production deployment before authorization and independent shutdown gates.

## Scale ladder
Current CPU decoder: 2,736 synthetic parameters, zero trained weights. Next: bounded mathematical tests and virtual manifests at 600T and 1.8Q; then small trainable prototypes (10–100M candidate first training after late 2027 approval), 1–7B, 30–100B, trillion-scale and beyond only after measured improvement, sufficient data, compute and funding. Intermediate sizes are research candidates, not promises or dates. At every gate report unique trained and deployed counts, active distribution, independent quality metrics, training cost, inference cost, safety and rollback evidence.

## Physical lower bounds
Decimal units; raw weights only, not total system memory.
| Objective | BF16 | 8-bit | 4-bit ideal packed |
|---|---:|---:|---:|
| 600T | 1.2 PB | 600 TB | 300 TB |
| 1.8Q | 3.6 PB | 1.8 PB | 900 TB |
Quantization may introduce metadata, padding and quality loss; these numbers exclude replicas, optimizer states, activations and networking. Training estimates must model active and total experts, tokens and expert exposure, measured throughput, communications, failure overhead, storage, energy and budget. Do not use dense 6ND as a reliable estimate for arbitrary sparse architectures. Do not infer timelines from peak hardware specifications.

## Next acceptance criteria
Implement bounded metadata-only tests for both targets, tied-weight deduplication, checked products and integer serialization, shard coverage and corruption rejection. Then independently verify tensor backend and incremental decoder parity at small sizes. Record actual evidence in ESTADO.md. No weight updates, paid resources or claim of target-scale execution in this development stage.
