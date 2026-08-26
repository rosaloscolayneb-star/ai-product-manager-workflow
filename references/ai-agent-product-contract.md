# AI and Agent Product Contract

## Choose the Minimum Necessary Form

Evaluate solutions in this order:

1. Non-AI product or process change.
2. Deterministic rules or automation.
3. One model call for classification, extraction or generation.
4. RAG or Copilot with a human driving the workflow.
5. Single Agent with tools and bounded autonomy.
6. Multiple Agents with explicit role separation.

Choose an Agent only when multi-step planning, environmental interaction, dynamic tool selection, stateful recovery or bounded autonomy creates user value. Choose multiple Agents only when independent roles improve quality, security or parallel throughput enough to justify coordination, latency and debugging cost.

## AI/Agent Role Contract

Define:

- User job and outcome owned by the product.
- Tasks owned by AI, tasks owned by deterministic code and tasks retained by humans.
- Inputs, outputs, confidence or citation behavior, and user-visible uncertainty.
- Autonomy level: suggest, draft, act with confirmation, act within policy, or fully autonomous.
- Start, success, stop, cancel and escalation conditions.

Do not use personality or role prose as a substitute for executable behavior.

## Tools and Permissions

For every tool specify purpose, allowed inputs, read/write effect, data sensitivity, confirmation rule, idempotency, rate/usage limit, failure signal and compensating action. Default to least privilege.

Require fresh human confirmation for destructive, irreversible, financial, public, identity-changing or externally communicative actions unless the product has an explicitly approved policy and a visible audit path.

## Context, State and Memory

Separate:

- Immutable product and policy context.
- Current task state and checkpoint.
- Conversation or session history.
- Long-term user/team memory.
- Retrieved external knowledge with provenance.

Define write criteria, retention, deletion, correction, conflict resolution and privacy boundaries. Never imply that model context is durable state. A recoverable workflow needs explicit checkpoints and ownership.

## Failure and Human Control

Cover at least:

- Bad or missing input.
- Retrieval/tool unavailable.
- Model timeout, refusal or malformed output.
- Low-confidence or contradictory result.
- Partial side effect and retry.
- User cancellation.
- Stale state or resume after interruption.
- Policy or permission denial.

For each failure define detection, user-visible message, automatic retry limit, safe fallback, human action and recovery point. Avoid infinite autonomous loops.

## Evaluation Contract

Define a representative eval set before declaring readiness. Include normal, edge, adversarial, ambiguous and tool-failure cases.

Measure product outcomes and system behavior:

- Task success and user outcome.
- Factuality, groundedness or correctness appropriate to the task.
- Unsafe/unauthorized action rate.
- Human correction and escalation rate.
- Tool success, retry and recovery rate.
- End-to-end latency and cost per successful task.
- Abandonment and repeat-use signals.

For every metric specify sample, scoring method, threshold, owner and action on failure. Offline eval cannot replace monitored real-user validation; online metrics cannot excuse unsafe baseline behavior.

## Observability

Preserve a reconstructable trace without exposing unnecessary sensitive reasoning or data: product/version, inputs or safe references, decisions, tool calls, approvals, state transitions, failures, recovery and final outcome. Define who can inspect, retain and delete the trace.

