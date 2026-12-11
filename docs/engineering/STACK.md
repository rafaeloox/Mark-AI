# Engineering stack
Base inicial: Python, standard library, unittest/pytest, NumPy, PyTorch (quando necessário e disponível CPU), C++ para kernels, Git, Linux. Rust para componentes críticos conforme necessidade. Sem instalar ou provisionar todos os candidatos antecipadamente.
| Área | Principal/candidatos |
|---|---|
| Neural | PyTorch, NumPy, C++, safetensors, SentencePiece; Triton, JAX, FSDP, DeepSpeed, Megatron-Core, ONNX para avaliação |
| Paralelo | CUDA, HIP/ROCm, OpenMP, MPI, NCCL/RCCL; SYCL e outros em compute |
| Compiladores | LLVM, MLIR, Clang, GCC, OpenXLA, StableHLO, ANTLR, Tree-sitter, Wasm, SPIR-V |
| Formal | Lean, Rocq, Z3, TLA+, Isabelle/HOL, CBMC, Kani, SPARK |
| Backend/frontend | FastAPI, Rust/Axum, TypeScript/React; gRPC, OpenAPI, Next.js quando necessário (interfaces Mark, não CRM) |
| Distribuído | gRPC, NATS JetStream; Kafka/Ray/Kubernetes conforme escala |
| Dados | SQLite dev, PostgreSQL/pgvector; Redis/Valkey, Qdrant, S3, Arrow/Parquet |
| Infra | Linux, OCI, GitHub Actions, OpenTofu, Ansible, Slurm; microVMs/gVisor/Firecracker |
| Robótica/física | ROS 2, Gazebo, MuJoCo, OpenFOAM, FEniCSx, FreeCAD, OpenModelica |
| Hardware | KiCad, ngspice, Verilog/VHDL, Verilator, Yosys, Zephyr |
| Segurança | Semgrep, CodeQL, Gitleaks, OSV-Scanner, Trivy, Syft, Cosign, OpenBao/KMS, OPA/Cedar |
| Testes | unittest/pytest, Hypothesis, GoogleTest, Cargo test, Vitest, Playwright, k6, sanitizers/fuzzing |
| Observabilidade | OpenTelemetry, Prometheus, Grafana, Loki, Tempo, Linux perf, Nsight, ROCm profiler |
Escolher por licença, necessidade, manutenção, segurança, compatibilidade, custo e evidência. Registrar ADR para dependência nova. Separar desenvolvimento e produção; não armazenar segredos, prompts ou pesos no Git. Ver [compute](../compute/COMPUTE.md) e [segurança](../../SEGURANCA.md).

A ordem de avaliação e os critérios de seleção estão em [TECHNICAL-REVIEW.md](TECHNICAL-REVIEW.md). A lista acima é catálogo de candidatos, não dependências instaladas. Revisar versões/licenças/compatibilidade no momento da adoção; PyTorch e JAX são alternativas experimentais, não escolhas definitivas para todos os modelos.
