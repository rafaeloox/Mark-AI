# Code organization and dependency contract

Owner directive, 2026-12-11: keep implementation organized from the beginning, avoid duplication and preserve existing verified behavior. This document governs source layout; functional specifications remain in their respective documents.

## Current implementation

| Path | Responsibility |
|---|---|
| mark_core/contracts.py | Shared model catalog, request/identity/grant contracts and development policy |
| mark_core/runtime.py | Trusted composition of authorization, execution and profiling |
| mark_core/compute/ | CPU mathematical kernels, tensor backend contract and optional differentiable forward adapter; future hardware adapters here |
| mark_core/neural/ | Tokenizer, decoder, future model blocks, attention integration and incremental inference |
| mark_core/cognition/ | Structured intent, decisions, clarification and delivery gates |
| mark_core/security/ | Cooperative cancellation, persistent local stop control, bounded trusted subprocess supervisor and future independent security controls |
| mark_core/storage/ | Tensor and shard manifests, bounded synthetic checkpoint adapter |
| mark_core/training/ | Bounded synthetic objectives, dry-run mathematics and optional CPU parameter-gradient experiments; no weight updates |
| mark_core/science/ | Reusable bounded exact mathematical operations |
| mark_core/legacy/ | Historical procedural media and evaluation CLI, isolated from the new core |
| tests/ | Current unit and laboratory integration tests |
| tests/legacy/ | Historical regression and compatibility tests |
| evaluation/ | Existing versioned evaluation fixtures; not training data |
| docs/ | Technical specifications, ADRs and historical evidence |

Root mark.py and media_models.py are compatibility modules. Retain historical CLI commands and named arithmetic/media imports; legacy comparison functions remain available for mocked regression testing only. Internal mark_core module paths were migrated atomically with their callers and tests; they are not a stable external API. Do not add new behavior to compatibility modules. No model capability, permission, mathematical algorithm or training behavior is expanded by this reorganization.

## Dependency direction

Allowed cross-domain static imports (intra-domain imports allowed):
- contracts, cognition, security and science: no dependencies on other core domains.
- compute → security (cancellation contract).
- neural → compute, security.
- storage → contracts, neural (checkpoint adapter only; neural must not import storage).
- training → compute, neural (dry-run consumer; neither imports training).
- runtime → contracts, compute, neural, security, cognition.
- legacy → science.
- package CLI → contracts, neural.

No core module may depend on root compatibility modules or legacy experiments, except the legacy package itself. Keep dependencies acyclic across domains. New domain boundaries, or changes to the dependency matrix, require review and corresponding architecture test updates. Keep shared contracts small; move policy and catalog into separate owned modules when their responsibilities grow, with a tested migration. Do not create empty future packages merely to match the roadmap. Add Flowers, data, training, evaluation engines, connectors, media and industrial specializations only as their real implementation begins.

## Engineering rules

1. Inspect existing code, documentation and tests before creating a module; extend the owner of a responsibility instead of creating a parallel implementation.
2. Keep code cohesive: separate data contracts, computation, orchestration, security, persistence and I/O. Avoid generic dumping-ground modules and gratuitous abstraction. Use explicit imports and documented interfaces; no hidden global side effects.
3. Keep numerical reference implementations as independent test oracles when optimized kernels are added. Record quality/efficiency evidence and preserve regression tests.
4. Put tests in tests/ (legacy tests in tests/legacy/); mirror domains as the suite grows. Run the whole suite from repository root. The architecture tests check static imports, root test placement and absence of legacy imports during neural initialization; they are not a sandbox or exhaustive dynamic-import/cycle analyzer.
5. Keep caches, local environments, secrets and weight/checkpoint artifacts outside Git. .gitignore is not a secret-scanning or data-security mechanism.
6. Use thematic PRs, minimal change sets, exact verification and reversible migrations. Do not mix a structural refactor with neural feature changes. No new paid infrastructure or training.

## Verification of this migration

Baseline: 47 passing tests on the prior main source, verified by blob hashes. Reorganized source: 50 tests passed, including the 47 existing tests and three new structure checks; Python 3.13.5, CPU, 5.323 seconds, no failures or skips. Compileall, model catalog, Unicode tokenization and historical Isaac arithmetic CLI smoke tests passed. No neural training, dependencies or paid infrastructure added. Review actual source hashes before merging.
