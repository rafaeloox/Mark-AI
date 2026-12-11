# Critical engineering and technology selection

Owner directive, 2026-12-11. Applies to all engineering changes, research architectures and Cats Models. Independence of weights and inference does not prohibit audited mathematical frameworks. Never equate a preferred initial stack with the final architecture. Preserve the CPU oracle and compare viable alternatives; avoid speculative complexity and unnecessary parallel implementations.

## Before writing production code
1. Inspect existing implementation, tests, dependencies, failure modes and relevant specifications. Define the problem, non-negotiable constraints and measurable acceptance criteria.
2. Compare the existing baseline and at least one materially different feasible approach for consequential architectural, algorithmic, framework and infrastructure choices. Include a no-change option where useful. Minor reversible edits need proportionate review, not a lengthy ADR.
3. Check official documentation, maintenance/security status, licensing, supported platforms and compatibility before choosing a dependency/version. Pin reviewed versions, verify supply chain, and isolate optional dependencies behind contracts. No new paid resources or training without approval.
4. Record chosen option, rejected alternatives, rationale, known weaknesses, reversibility, expected benefit, and evidence in an ADR for consequential decisions. State unverified hypotheses as such. Select provisional candidates for experiments, not permanent universal winners.
5. Implement the smallest cohesive change. Review every changed function for invariants, ownership, types, boundaries, numerical precision, complexity, allocation, copying, I/O, concurrency, cancellation, failure handling and testability. Prefer explicit intent and predictable control flow; no broad exception suppression, silently fabricated defaults or premature abstractions. Do not optimize solely for fewer lines.
6. Compare baseline and candidate using reproducible tests: independent numeric oracle, boundary/adversarial cases, property and differential tests, integration, failure injection, concurrency, resource bounds and profiling appropriate to the risk. Measure quality, time, memory, transfer, compute proxy, measured energy when available, and cost. Use representative fixed workloads and distinguish cold/compiled/warm runs. Do not claim speed or energy improvements without measurement.
7. Review security separately from performance. Fail closed on invalid authority, uncertain intent, failed integrity or lost control; never weaken mandatory safeguards for an optimization. Review diff, run actual applicable tests, confirm exact revision, document remaining defects, and merge only after acceptance. Roll back on regression.

## Function-level acceptance and forward design
Owner clarification, 2026-12-11: every implementation must be deliberate, efficient, secure and reviewed from multiple perspectives. Before editing, identify the next intended change, its caller, state transition, failure behavior, ownership and how the next slice will use it; do not add unused speculative code. For every changed function, ask what happens for normal inputs, invalid/extreme inputs, concurrent calls, resource exhaustion, interrupted execution, hostile inputs, hardware differences and future scale. Review invariants and algorithmic complexity; avoid repeated allocations, unnecessary I/O, redundant computation and hidden side effects. Prefer clear maintainable code over artificial line-count minimization. Identify concrete defects and compare repairs; fix in scope, or record severity, evidence and a specific next action with a blocker if outside scope. A passing test suite is not proof of absence of defects. Examine the diff as a user, maintainer, performance engineer, security reviewer and operations engineer. No claim of independent reviewers unless actually used. Record measurements and uncertainty; energy unknown unless measured. Reject changes that weaken mandatory safety or correctness. Do not create a parallel implementation just to avoid understanding existing code.

## Technology decision matrix

These are prioritized evaluation candidates, not installed dependencies or confirmed performance results.

| Domain | First candidate / baseline | Alternatives and decision criteria |
|---|---|---|
| Mathematical reference | Python stdlib FP64 | Keep independent, transparent oracle; NumPy for vectorized reference if justified; do not ship Python loops as scalable kernels |
| Differentiation and neural experiments | PyTorch, own architecture and random initialization | JAX jit/grad/vmap/sharding; compare numeric parity, compilation overhead, portability, memory, developer cost; no external model weights |
| Optimized compute | C++ and vendor libraries; CUDA/HIP | Triton, SYCL, Metal, OpenXLA, vendor SDKs; benchmark per workload and device; no vendor lock-in in neural contracts |
| Distributed training | PyTorch FSDP2 as first evaluation candidate | Megatron-Core, DeepSpeed, JAX sharding; compare collective traffic, expert/tensor/pipeline parallelism, recovery, memory and actual throughput; not selected for production |
| Systems and control | Python lab supervisor, SQLite baseline | Rust independent daemon, Linux process groups/pidfds/cgroups v2; compare hard cancellation, permissions, IPC authentication, liveness, crash recovery, stop latency. C++ when native runtime integration justifies it. |
| Compiler | Existing framework compilation | LLVM/MLIR, OpenXLA/StableHLO, custom IR only after demonstrated benefit |
| Data/checkpoints | Existing bounded manifests | safetensors, Arrow/Parquet, object storage, distributed checkpoint libraries; compare integrity, streaming, schema evolution, provenance and recovery |
| Tests and assurance | unittest and independent reference | pytest/Hypothesis, fuzzing, sanitizers, formal modeling (TLA+/Lean/Z3) for suitable invariants; adopt only with evidence and review |

Official starting points: https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html ; https://docs.jax.dev/en/latest/201/index.html ; https://mlir.llvm.org/ ; https://docs.kernel.org/admin-guide/cgroup-v2.html . Revalidate compatibility and versions at adoption. This comparison is based on documented capabilities and engineering reasoning, not measured Mark benchmarks.

## Neural research, not one universal model
Retain dense Transformer as control. Evaluate sparse MoE, GQA and efficient attention, state-space/recurrent or hybrid networks for sequence workloads; graph networks, PINNs and numerical operators for scientific/physical tasks; diffusion, flow matching, autoregressive, audio/time-series architectures for media. Select independently by modality and held-out quality/cost/safety. Compare tokenization and retrieval alternatives, data efficiency, active compute and verified reasoning. Multiple architectures may coexist behind versioned contracts; do not duplicate a shared operation unnecessarily. No weight update before authorized training window. The 600T/1.8Q goal remains a target, not feasibility evidence.

## Immediate critical review of current laboratory
- CPUBackend counts proxy units, not FLOPs, heap or joules; row/list materialization and KV-cache copying are excluded. Keep it as oracle, profile real alternatives before adopting an accelerator.
- PersistentStopSupervisor queries SQLite at checkpoints, retains tombstones and has no authenticated process boundary or hard termination. Compare cooperative cancellation alone, independent process supervisor, and Linux process containment. No production release with these gaps.
- inspect_verified checks numerical shape and finiteness only; direct laboratory entry points bypass intent checks. Make gates mandatory at the future execution boundary; test authorized/denied paths, output publication races and failed verification. Do not claim semantic comprehension from structured gates.
- Synthetic checkpoint verification regenerates the fixture; useful provenance check for tiny tests but unsuitable for giant trained checkpoints. Future loader must stream, validate authenticated provenance and avoid duplicate allocations.
- Current tests do not establish learned intelligence, numerical parity across accelerators, distributed recovery or actual energy savings.

### Concrete audit: stop-control hot path (2026-12-11)

Source verified against main: persistent.py blob 99a03c392c321d7c5f35f72eed658882fa8d2959, control.py 30df30ee9660bc36d5621c9706c2e82c96a3350a, runtime.py 0dc29a609447b21adb1010d2fa8679a32b3d9957. Local Python 3.13.5; 5 repetitions of 1,000 successful token.checkpoint calls per supervisor and lineage depth, after 20 warmup calls; median per call, wall/process CPU microseconds. Single thread, temporary database, no contention or stop in this workload.

| Lineage levels | In-process wall / CPU (µs) | SQLite wall / CPU (µs) |
|---:|---:|---:|
| 1 | 0.257 / 0.256 | 113.046 / 113.035 |
| 8 | 0.524 / 0.523 | 133.512 / 133.488 |
| 32 | 1.327 / 1.326 | 216.014 / 215.142 |

Measured checkpoint overhead, not shutdown latency, inference throughput, power or energy. The supervisors are not security-equivalent. Persistent checks open a connection and walk ancestors on each call; the in-memory reference lacks persistent and cross-process stop visibility. Do not replace persistent control with in-memory-only state. Compare an independent controller with IPC notification/lease expiry and bounded polling, including failure and stop-publication races, before adoption. Measure idle CPU, latency distributions, load and failure cases. A future optimized implementation must bound cancellation latency and fail closed on controller loss; no performance improvement claim yet.

Additional findings: the direct laboratory entry points still lack mandatory intent checks; inspect_verified validates shape/finite values after the inner inspection has retired its task, so a stop during final verification/publication is not covered by an atomic gate. The SQLite registry retains tombstones and reaches a fixed capacity; controller fault is local to observing handles. These are design gaps, not evidence of an exploited incident. Keep public execution blocked. Next design must explicitly define admission, authorization, execution, verification, cancellation, publication, retirement and recovery ordering and test the races; do not hide cleanup failure or silently evict safety state.

Next implementation slice: select a bounded independent-process supervisor design after threat model and alternatives review. Test child lifecycle, noncooperative cancellation, controller loss, race conditions, bounded resource use and stop latency under load in the local environment. Consider standard-library process/IPC as reversible laboratory baseline before Rust or platform-specific containment. No dependency or framework adoption solely because it is listed here.
