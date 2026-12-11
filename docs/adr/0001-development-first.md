# ADR 0001 — Independent models, development first
Status: accepted by owner, 2026-12-11.
- Target Mark: proprietary architectures, weights and inference; no third-party model dependency, API fallback, pretrained weights or model distillation. Libraries, compilers, mathematical frameworks and hardware SDKs are permitted after review.
- CRM is initial customer; its development and rented AI providers are outside Mark scope. External AI communication is interoperability only, never delegated inference to bypass independence.
- Seven approved names and distribution: FAMILIA.md.
- Develop first, CPU-first, no actual neural training until planned late 2027 and approved budget/data/safety. No paid infrastructure commitment without separate financial authorization. Launch target 2030, selective by gates.
- Preserve existing prototypes and historical test evidence. Prior docs suggesting Nemotron, Qwen, GPT or legacy media roles are superseded; source history remains in Git. Remove/isolate the legacy inference adapter in a later tested code PR, not by rewriting history.
- Constitution and Switch Off are non-bypassable controls. Future research can challenge theories but not runtime safeguards.
- Candidate architectures, frameworks, sizes, thresholds and hardware procurement require evidence and separate ADRs. Authorization to develop all phases is not evidence that gates are met.
