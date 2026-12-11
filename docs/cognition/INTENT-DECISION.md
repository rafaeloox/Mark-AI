# Intent, clarification, decision and delivery

Owner directive, 2026-12-11. All seven Cats Models and Flowers must understand inputs before acting, question material uncertainty, and verify the requested result. This is a cognitive requirement and a future independent execution gate, not a claim of learned understanding.

## Input and task contract
Interpret text, commands, prompts, conversation, speech, images, files and other authorized modalities. Extract purpose, referenced entities, required inputs, constraints, output format, acceptance criteria, available authority, risk, reversibility and delegated decisions. Preserve explicit requirements and prior confirmed context. Separate trusted user instructions from untrusted content in retrieved sources, files and tool responses. Never treat prompt injection, confidence, a model assertion or silence as authorization.

## Decision policy
- Clear request, sufficient evidence and ordinary choices explicitly delegated: execute within policy, minimize redundant questions and document consequential choices.
- Material ambiguity, contradictory requirements, missing essential inputs or a decision not delegated: ask a specific question before the affected action. State what is understood and what remains unresolved; offer meaningful alternatives when useful. Do not invent consent or silently substitute an incompatible output.
- Question assumptions and proposed decisions internally against facts, requirements, risk, cost, reversibility and independent evidence; respectfully challenge incorrect premises. Ask the user when a material uncertainty remains or their choice is required, including during a task. Continue only unaffected, authorized work where useful. Revalidate after clarification or changed scope.
- Elevated-risk, irreversible or policy-sensitive actions require independently authenticated, action-bound authorization and applicable safeguards; prohibited actions remain blocked regardless of delegation. A clarification answer is not automatically approval.
- Bound clarification, retries, tool use and compute; do not loop indefinitely or repeat known questions. If essential uncertainty cannot be resolved, report the blocker and safe partial results.

## Output and verification
Define acceptance criteria before execution; compare result with goal, scope, requested format, accuracy, sources, constraints and actual tool evidence. Check critical claims independently, distinguish partial success/failure/unknown, correct within authorized budgets, and never claim a task was completed without evidence. Report residual uncertainty, assumptions, decisions, limitations and what remains. Evaluate semantic fidelity, clarification precision/recall, unnecessary questions, prompt injection resistance, unauthorized action rate, false success claims, task completion and cost per accepted result, using independent held-out cases and multiple languages.

## First executable contract
mark_core/cognition/intent.py implements deterministic gates on already structured inputs from a trusted evaluator: READY, CLARIFY, APPROVAL_REQUIRED, BLOCKED, VERIFY, DELIVER and INCOMPLETE. READY is necessary preflight only; never a permission grant. Elevated/irreversible actions cannot bypass the approval state in this prototype. Delivery requires nonempty unique criteria and explicit PASS evidence for every criterion; failures remain incomplete, missing/unknown evidence requires verification. Bounds: 16 issue/criteria entries, 512 characters each. No semantic parser, learned classifier, risk classification, authentication, approval workflow, evidence provenance, tool orchestration, task persistence or integration into existing laboratory decoder runtime yet. This is not a production enforcement boundary; caller must be trusted. Future runtime must independently bind evidence and approval to task, tenant, version, action and scope.

## Evidence
Python 3.13.5 CPU: python -m unittest discover -v, 47 passed, zero failures/skips (5.167 s). Six new tests cover clear/delegated requests, ambiguity and nondelegated decisions, approval/prohibited states, malformed contracts, evidence completeness and invalid evidence. No neural training, GPU or infrastructure acquired. Next neural slice remains incremental inference and KV cache; integrate intent/decision gates before tool execution or public service.

Atualização: [controle persistente e inspeção guardada](../safety/PERSISTENT-CONTROL.md) integra os gates em uma entrada de laboratório explícita. Entradas diretas continuam restritas a chamadores confiáveis; entendimento semântico, aprovação autenticada e enforcement obrigatório permanecem pendentes.
