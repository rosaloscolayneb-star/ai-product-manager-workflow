# 独立评审报告 / Review Report

- Product: <product-name>
- Revision reviewed: <revision>
- Reviewer: <reviewer>
- Independent: <true|false>
- Updated: <YYYY-MM-DD>

## Reviewed Artifacts

Record the exact upstream files reviewed. Generate the current hashes before review; do not refresh these rows after an upstream artifact changes.

| Artifact | SHA-256 |
| --- | --- |
| product_brief | <64-hex-sha256> |
| evidence_ledger | <64-hex-sha256> |
| decision_card | <64-hex-sha256> |
| prd | <64-hex-sha256> |

## Verdict

- Verdict: <GO|RETURN|HUMAN_GATE|SELF_CHECK>
- P0: <count>
- P1: <count>
- P2: <count>
- Summary: <one evidence-backed paragraph>

## Findings

| ID | Priority | Evidence/location | Consequence | Closure criterion | Owner |
| --- | --- | --- | --- | --- | --- |
| F-001 | <P0|P1|P2> | <artifact section> | <impact> | <observable closure> | <owner> |

## Gate Results

| Gate | Result | Evidence | Gap |
| --- | --- | --- | --- |
| Product truth | <pass|fail|human> | <location> | <gap> |
| Solution discipline | <pass|fail|human> | <location> | <gap> |
| Interaction and control | <pass|fail|human> | <location> | <gap> |
| Data, tools and memory | <pass|fail|human> | <location> | <gap> |
| Evaluation and operations | <pass|fail|human> | <location> | <gap> |
| Delivery integrity | <pass|fail|human> | <location> | <gap> |

## Residual Risks

<accepted risks, owner and monitoring plan>

## Resume Point

<earliest artifact and section to revise, or handoff destination when GO>
