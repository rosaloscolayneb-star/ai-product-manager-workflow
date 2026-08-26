# Workflow Contract

## State Model

| State | Meaning | Required next proof |
| --- | --- | --- |
| `discovery` | User, job or problem is still unclear | Concrete user, trigger, current workaround and desired outcome |
| `evidence_required` | Product claims exist but material evidence is missing | Evidence delta that can change a decision |
| `decision_ready` | Evidence supports a recommendation but approval is absent | Named human approval or explicit rejection |
| `spec_draft` | Approved direction is being converted into a product contract | Complete AI/Agent behavior, evaluation and acceptance sections |
| `review_pending` | Draft exists and awaits independent review | Version-matched verdict and findings |
| `delivery_ready` | All gates passed for development handoff | No additional product work; publishing remains separately authorized |
| `human_gate` | A business, safety or authority choice cannot be inferred | Decision owner response and exact resume point |
| `blocked` | Required facts or access are unavailable | Missing input/access plus recovery condition |

## Entry Resolution

1. Inspect conversation and authorized workspace artifacts.
2. Identify the requested outcome: explore, decide, specify, review or hand off.
3. Find the earliest unclosed gate that materially affects that outcome.
4. Enter there. Do not force upstream work that is already evidenced and approved.
5. If artifacts disagree, treat the latest explicitly approved decision as authority; otherwise enter `human_gate` rather than selecting by timestamp alone.

For a first-turn fuzzy idea, stay at `discovery` even if the user asks for a complete solution. Return only a provisional problem frame, plausible product forms, the largest unknown and 1–3 high-leverage questions. Do not manufacture detailed architecture, staffing, schedule or success thresholds before the minimum discovery facts exist.

Evidence-state precedence:

1. Stay in `discovery` when the user, trigger, current workaround or observable desired outcome is too vague to define what evidence would test.
2. Enter `evidence_required` only when that minimum problem frame is concrete and a material falsifiable claim exists but lacks sufficient evidence.
3. Existing weak evidence never advances a vague idea out of `discovery`.

## Stage Gates

### Discovery complete

- A specific user or buyer is named.
- A trigger and current workaround are concrete.
- Desired outcome and failure consequence are observable.
- Existing evidence and the largest unknown are explicit.
- The smallest useful validation is identified.

### Evidence sufficient

- Each material claim has an evidence standard.
- Sources are traceable and dated.
- Evidence strength and limitations are recorded.
- Contradictions are not hidden.
- The remaining gap no longer changes the immediate decision, or is explicitly accepted by the decision owner.

### Decision approved

- Recommendation and at least one credible alternative are compared.
- Scope, non-goals, assumptions, risks and reversal conditions are explicit.
- AI/Agent necessity and complexity level are justified.
- A named owner explicitly approves, rejects or requests revision.

### Specification complete

- Product behavior covers success, failure, cancellation and recovery.
- Each evaluation threshold has an operational contract: metric, sample/cohort, time window, baseline or source, target, owner and approval gate. A missing target may remain explicit in `spec_draft` with a measurement plan, but must not be invented and cannot satisfy specification completion until evidence-backed or owner-approved.
- Agent tools, permissions, memory and human control are defined when applicable.
- Acceptance criteria are observable.
- Unresolved items are either non-blocking or assigned to a human gate.

### Delivery ready

- All artifacts identify the same product and revision.
- An independent reviewer returns `GO` with zero P0/P1 findings.
- The review report records SHA-256 values for the exact product brief, evidence ledger, decision card and PRD that were reviewed, and each value matches the current file.
- The deterministic validator passes.
- No template placeholder remains.

### Review verdict precedence

Choose one verdict in this order:

1. `GO` when P0 = 0 and P1 = 0 and all applicable gates pass.
2. Otherwise `HUMAN_GATE` when at least one blocker requires new business authority, risk acceptance, budget or product preference that the reviewer cannot infer.
3. Otherwise `RETURN` when every P0/P1 can be closed by the author under already-approved constraints.

After review, `RETURN` keeps the workflow in `review_pending`; `HUMAN_GATE` moves it to `human_gate` with a named owner and resume point; only `GO` may advance toward delivery. If an upstream artifact changes after review, discard the old review binding and resume from the earliest affected state.

## Iteration Policy

Work on one material gap per cycle. Return an evidence, design or artifact delta rather than rewriting everything. Stop and enter `human_gate` when any condition holds:

- Three cycles have been attempted.
- Two consecutive cycles produce no material delta.
- The remaining choice is preference, budget, risk acceptance or authority.
- Continuing requires ungranted access or an external side effect.

Record `state`, `active_gap`, `owner`, `next_action` and `resume_from` at every pause.
