# Review Gates

## Reviewer Independence

Review the exact artifact revision without rewriting it first. The maker may provide context but must not determine the verdict. If only the maker is available, label the result `SELF_CHECK`; it cannot satisfy the independent review gate.

## Finding Levels

| Level | Meaning | Effect |
| --- | --- | --- |
| `P0` | Unsafe, unauthorized, contradictory, unverifiable or fundamentally wrong product direction | Blocks all handoff |
| `P1` | Material gap in user value, Agent behavior, failure handling, evaluation or acceptance | Blocks `GO` |
| `P2` | Non-blocking clarity, maintainability or polish issue | Can ship with an owner and follow-up |

Each finding must name evidence, affected behavior, consequence, smallest closure criterion and owner. Avoid generic “add more detail.”

## Gate Checklist

### Product truth

- Problem, user and workflow are concrete.
- Demand claims match evidence strength.
- Assumptions and contradictions remain visible.
- Recommendation would change when reversal conditions occur.

### Solution discipline

- A lower-complexity alternative was considered.
- Agent autonomy is justified and bounded.
- Multi-Agent coordination, if present, has explicit value and failure ownership.
- Scope and non-goals protect the validation goal.

### Interaction and control

- Users know what the system is doing and what remains uncertain.
- Protected actions require the right confirmation.
- Cancellation, correction, escalation and recovery are possible.
- Empty, loading, partial, failure and success states are defined where relevant.

### Data, tools and memory

- Tool permissions follow least privilege.
- Side effects, idempotency and retries are explicit.
- Context, durable state and long-term memory are not conflated.
- Data provenance, retention, correction and deletion are defined.

### Evaluation and operations

- Eval cases cover normal, edge, adversarial and failure conditions.
- Metrics have samples, thresholds and owners.
- Latency and cost are measured per successful user outcome.
- Traces can reconstruct approvals, actions, failures and recovery.

### Delivery integrity

- Artifacts share product identity and revision.
- The report records current SHA-256 values for the exact product brief, evidence ledger, decision card and PRD reviewed.
- PRD implements the approved decision.
- Acceptance criteria are observable.
- No P0/P1 remains and deterministic validation passes.

## Verdict

Choose the single verdict in this order:

1. `GO`: all applicable gates pass; P0 = 0 and P1 = 0.
2. `HUMAN_GATE`: at least one blocker requires new authority, risk acceptance, budget or product preference that the reviewer cannot infer.
3. `RETURN`: every P0/P1 can be closed through a concrete product or artifact revision under already-approved constraints.

`HUMAN_GATE` therefore takes precedence when a case also contains ordinary revision findings. Name the human decision, owner and exact resume point; do not use it merely because the revision is difficult. `RETURN` keeps the workflow in review and must list the smallest closure criterion for every blocking finding.

Always list residual risks and P2 owners even when verdict is `GO`.
