# PRD and Handoff Contract

## Product Package

Use a stable package for multi-turn work:

| Artifact | Purpose |
| --- | --- |
| `01-product-brief.md` | User, problem, current workflow, outcome and validation wedge |
| `02-evidence-ledger.md` | Traceable claims, evidence strength, contradictions and gaps |
| `03-decision-card.md` | Approved recommendation, alternatives, risks and reversal conditions |
| `04-agent-product-prd.md` | Implementable product and AI/Agent behavior contract |
| `05-review-report.md` | Independent findings and verdict |
| `delivery-manifest.json` | Version, artifact identity, approval and review state |

Do not generate every artifact when the user requests a narrow task. Preserve compatible existing artifacts and update only affected downstream documents.

## PRD Requirements

A buildable AI/Agent PRD contains:

1. Product decision and evidence reference.
2. Target user, trigger, current workflow and desired outcome.
3. AI/Agent role and why a lower-complexity form is insufficient.
4. User journey, product states and state transitions.
5. Tools, permissions, data effects and confirmation policy.
6. Context, state, memory and knowledge provenance.
7. Human control, cancellation and escalation.
8. Failure, retry, fallback, rollback and recovery.
9. Offline/online evaluation with thresholds.
10. Latency, cost, privacy, security and observability.
11. Scope, non-goals and rollout constraints.
12. Observable acceptance criteria.

Keep product intent and technical handoff distinct. Use interfaces, schemas or endpoints only when they reduce implementation ambiguity and the user requested development handoff.

## Acceptance Criteria

Write criteria as observable behavior, not adjectives. Include at least:

- Main success path.
- One invalid-input path.
- One model or tool failure path.
- Cancellation or human takeover.
- Permission denial for a protected action.
- Evaluation threshold and failure response.
- Latency/cost boundary where applicable.

Every criterion identifies precondition, action, observable result and evidence method. “Accurate,” “fast,” “friendly” and “secure” are incomplete without thresholds or tests.

## Change Propagation

When an upstream artifact changes:

- Product brief change invalidates evidence scope, decision and downstream PRD sections it affects.
- Evidence change invalidates the decision if it crosses a reversal condition.
- Decision change invalidates affected PRD, review and manifest approval.
- Any product brief, evidence ledger, decision card or PRD change invalidates the review verdict and its reviewed-artifact hash binding.
- Any content change invalidates stored hashes in the manifest.

Record revision and rationale. Do not reuse an old review or screenshot as evidence for changed content.

## Handoff Boundary

`delivery_ready` means the product package is coherent and reviewed for development handoff. It does not mean production implementation, legal approval, security certification, launch approval or permission to publish externally.

Treat `delivery_ready` as sealed: validate it read-only and never refresh hashes in place. To revise it, return to the earliest affected state, remove the old review, update upstream hashes, obtain a new independently authored report that records the exact upstream SHA-256 values, then seal a new revision.
