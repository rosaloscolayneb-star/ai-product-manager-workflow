# AI/Agent 产品需求文档 / Product Requirements Document

- Product: <product-name>
- Revision: <revision>
- Decision card: <path-and-revision>
- Owner: <owner>
- Status: spec_draft
- Updated: <YYYY-MM-DD>

## Product Decision

<approved recommendation, evidence references and constraints>

## User and Job

<target user, trigger, current workflow, desired outcome and failure consequence>

## AI or Agent Role

<why AI is needed, selected product form, owned tasks, autonomy and user-visible uncertainty>

## Workflow and States

<entry, normal flow, state transitions, success, cancel, timeout, partial failure and resume>

## Tools and Permissions

| Tool/action | Purpose | Read/write effect | Permission | Confirmation | Idempotency | Failure recovery |
| --- | --- | --- | --- | --- | --- | --- |
| <tool> | <purpose> | <effect> | <scope> | <rule> | <key/strategy> | <recovery> |

## Context and Memory

<policy context, task state, history, long-term memory, retrieval provenance, retention and deletion>

## Human Control

<approval points, protected actions, correction, cancellation, escalation and takeover>

## Failure and Recovery

| Failure | Detection | User feedback | Retry limit | Fallback | Recovery point | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| <failure> | <signal> | <message> | <limit> | <safe fallback> | <checkpoint> | <owner> |

## Evaluation

| Metric | Eval set/sample | Scoring method | Threshold | Owner | Action on failure |
| --- | --- | --- | --- | --- | --- |
| <metric> | <sample> | <method> | <threshold> | <owner> | <response> |

## Non-functional Requirements

<latency, cost, availability, privacy, security, observability and audit requirements>

## Scope and Non-goals

<MVP must, must not, later and rollout boundary>

## Acceptance Criteria

| ID | Precondition | Action | Observable result | Evidence method |
| --- | --- | --- | --- | --- |
| AC-001 | <given> | <when> | <then> | <test/log/review> |

