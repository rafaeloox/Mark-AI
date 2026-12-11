# ADR 0002 — Neural scale ambition
Status: accepted strategic target, owner direction 2026-12-11.

Target for 2030: at least 600,000,000,000,000 actually trained unique neural parameters, with a stretch objective of 1,800,000,000,000,000. Design assumption: aggregate across the seven Cats Models, deduplicating shared weights; allocation per model is not yet decided. This is an ambitious research and delivery target, not an assertion of feasibility, a funded commitment, or a guarantee of delivery by 2030. Architecture capacity alone does not satisfy the target. If targets cannot be achieved, report actual trained, validated and deployable counts without relabeling them. Quality and safety gates remain mandatory.

Independent proprietary weights and inference, no external teacher/model dependency. Development first, training planned from late 2027, budget and infrastructure explicitly gated under ADR 0001. No purchase, provisioning or training authorized by this ADR.

Design contracts for hierarchical sparse experts, distributed training and inference, heterogeneous backends, memory/storage tiering, sharded checkpoints and verifiable parameter accounting. Keep CPU reference implementation bounded; never allocate tensors at target scale for tests. Scaling experiments must establish quality, utilization, energy, communication and cost before progression. See [scale specification](../architecture/SCALING.md).
