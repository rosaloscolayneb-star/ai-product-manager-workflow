#!/usr/bin/env python3
"""Validate an AI Product Manager Workflow delivery package."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any


ALLOWED_STATUSES = {
    "discovery",
    "evidence_required",
    "decision_ready",
    "spec_draft",
    "review_pending",
    "delivery_ready",
    "human_gate",
    "blocked",
}

ALLOWED_PRODUCT_KINDS = {
    "agent",
    "copilot",
    "rag",
    "generative-feature",
    "workflow",
    "other",
}

ALLOWED_DECISIONS = {"proceed", "conditional", "hold", "reject"}
ALLOWED_APPROVAL_STATUSES = {
    "pending",
    "approved",
    "rejected",
    "revision-requested",
}
ALLOWED_REVIEW_VERDICTS = {"GO", "RETURN", "HUMAN_GATE", "SELF_CHECK"}
UPSTREAM_ARTIFACT_KEYS = (
    "product_brief",
    "evidence_ledger",
    "decision_card",
    "prd",
)
REVIEW_GATE_NAMES = (
    "Product truth",
    "Solution discipline",
    "Interaction and control",
    "Data, tools and memory",
    "Evaluation and operations",
    "Delivery integrity",
)

REQUIRED_BY_STATUS = {
    "discovery": ("product_brief",),
    "evidence_required": ("product_brief", "evidence_ledger"),
    "decision_ready": ("product_brief", "evidence_ledger", "decision_card"),
    "spec_draft": ("product_brief", "evidence_ledger", "decision_card", "prd"),
    "review_pending": (
        "product_brief",
        "evidence_ledger",
        "decision_card",
        "prd",
        "review_report",
    ),
    "delivery_ready": (
        "product_brief",
        "evidence_ledger",
        "decision_card",
        "prd",
        "review_report",
    ),
    "human_gate": (),
    "blocked": (),
}

REQUIRED_HEADINGS = {
    "product_brief": (
        "Target User",
        "Trigger and Current Workflow",
        "Problem and Consequence",
        "Desired Outcome",
        "Existing Evidence",
        "Smallest Validation Wedge",
        "Constraints and Non-goals",
        "Largest Unknown",
    ),
    "evidence_ledger": (
        "Claim Ledger",
        "Source Register",
        "Inferences",
        "Contradictions and Gaps",
    ),
    "decision_card": (
        "Decision Question",
        "Recommendation",
        "Evidence Used",
        "Alternatives",
        "Scope and Non-goals",
        "Assumptions",
        "Reversal Conditions",
        "Risks and Mitigations",
        "Approval",
    ),
    "prd": (
        "Product Decision",
        "User and Job",
        "AI or Agent Role",
        "Workflow and States",
        "Tools and Permissions",
        "Context and Memory",
        "Human Control",
        "Failure and Recovery",
        "Evaluation",
        "Non-functional Requirements",
        "Scope and Non-goals",
        "Acceptance Criteria",
    ),
    "review_report": (
        "Reviewed Artifacts",
        "Verdict",
        "Findings",
        "Gate Results",
        "Residual Risks",
        "Resume Point",
    ),
}

PLACEHOLDER_RE = re.compile(
    r"<[^>\n]{1,160}>|\[\s*TODO\s*\]|\b(?:TODO|TBD)\b", re.IGNORECASE
)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
META_RE = re.compile(r"^-\s*(Product|Revision|Revision reviewed):\s*(.+?)\s*$", re.MULTILINE)
VERDICT_RE = re.compile(
    r"^-\s*Verdict:\s*(GO|RETURN|HUMAN_GATE|SELF_CHECK)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
INDEPENDENT_RE = re.compile(
    r"^-\s*Independent:\s*(true|false)\s*$", re.MULTILINE | re.IGNORECASE
)
REVIEWER_RE = re.compile(r"^-\s*Reviewer:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
DECISION_RE = re.compile(
    r"^-\s*Decision:\s*(proceed|conditional|hold|reject)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
APPROVAL_STATUS_RE = re.compile(
    r"^-\s*Status:\s*(pending|approved|rejected|revision-requested)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
APPROVED_BY_RE = re.compile(
    r"^-\s*Approved by:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE
)
APPROVED_AT_RE = re.compile(
    r"^-\s*Approved at:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE
)
PRIORITY_COUNT_RE = re.compile(
    r"^-\s*(P[012]):\s*(\d+)\s*$", re.MULTILINE | re.IGNORECASE
)
FINDING_ROW_RE = re.compile(
    r"^\|\s*([^|\n]+?)\s*\|\s*(P[012])\s*\|", re.MULTILINE | re.IGNORECASE
)
SHA256_RE = re.compile(r"^[a-f0-9]{64}$", re.IGNORECASE)


@dataclass
class Result:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checked_files: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def strip_fenced_code(text: str) -> str:
    output: list[str] = []
    fence_char: str | None = None
    fence_length = 0
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^[ \t]{0,3}(`{3,}|~{3,})", line)
        if fence_char is None and marker:
            fence_char = marker.group(1)[0]
            fence_length = len(marker.group(1))
            output.append("\n" if line.endswith("\n") else "")
            continue
        if fence_char is not None:
            closing = re.match(
                rf"^[ \t]{{0,3}}{re.escape(fence_char)}{{{fence_length},}}[ \t]*$",
                line.rstrip("\r\n"),
            )
            if closing:
                fence_char = None
                fence_length = 0
            output.append("\n" if line.endswith("\n") else "")
            continue
        output.append(line)
    return "".join(output)


def load_json(path: Path, result: Result) -> dict[str, Any] | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        result.error(f"missing manifest: {path}")
        return None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        result.error(f"cannot read manifest {path}: {exc}")
        return None
    if not isinstance(payload, dict):
        result.error("manifest root must be a JSON object")
        return None
    return payload


def resolve_artifact(root: Path, value: Any, key: str, result: Result) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        result.error(f"artifacts.{key} must be a non-empty relative path")
        return None
    candidate = (root / value).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        result.error(f"artifacts.{key} escapes delivery directory: {value}")
        return None
    if not candidate.is_file():
        result.error(f"missing artifact {key}: {value}")
        return None
    return candidate


def normalized_headings(text: str) -> set[str]:
    text = strip_fenced_code(text)
    return {match.group(1).strip().casefold() for match in HEADING_RE.finditer(text)}


def document_preamble(text: str) -> str:
    text = strip_fenced_code(text)
    first_section = HEADING_RE.search(text)
    return text[: first_section.start()] if first_section else text


def find_single_match(
    pattern: re.Pattern[str],
    text: str,
    label: str,
    path: Path,
    result: Result,
) -> re.Match[str] | None:
    matches = list(pattern.finditer(text))
    if not matches:
        result.error(f"{path.name}: missing parseable '{label}' line")
        return None
    if len(matches) > 1:
        result.error(f"{path.name}: duplicate '{label}' line")
        return None
    return matches[0]


def extract_section(text: str, heading: str) -> str:
    text = strip_fenced_code(text)
    matches = list(HEADING_RE.finditer(text))
    target = heading.casefold()
    for index, match in enumerate(matches):
        if match.group(1).strip().casefold() != target:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        return text[match.end() : end].strip()
    return ""


def check_headings(key: str, text: str, path: Path, result: Result) -> None:
    text = strip_fenced_code(text)
    counts: dict[str, int] = {}
    for match in HEADING_RE.finditer(text):
        normalized = match.group(1).strip().casefold()
        counts[normalized] = counts.get(normalized, 0) + 1
    for heading in REQUIRED_HEADINGS.get(key, ()):
        count = counts.get(heading.casefold(), 0)
        if count == 0:
            result.error(f"{path.name}: missing heading '{heading}'")
        elif count > 1:
            result.error(f"{path.name}: duplicate heading '{heading}'")


def has_meaningful_section_content(section: str) -> bool:
    section = re.sub(r"<!--.*?-->", "", section, flags=re.DOTALL)
    lines = [line.strip() for line in section.splitlines() if line.strip()]
    if not lines:
        return False
    prose_lines = [
        line
        for line in lines
        if not line.startswith("|")
        and not re.fullmatch(r"(?:-{3,}|_{3,}|(?:\*\s*){3,})", line)
        and not re.fullmatch(r"#{1,6}\s+.+", line)
    ]
    if prose_lines:
        return True
    table_rows: list[str] = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        table_rows.append(line)
    return len(table_rows) >= 2


def check_section_content(
    key: str, text: str, path: Path, result: Result, *, strict: bool
) -> None:
    for heading in REQUIRED_HEADINGS.get(key, ()):
        if heading.casefold() not in normalized_headings(text):
            continue
        if key == "review_report" and heading == "Findings":
            continue
        if has_meaningful_section_content(extract_section(text, heading)):
            continue
        message = f"{path.name}: empty required section '{heading}'"
        if strict:
            result.error(message)
        else:
            result.warn(message)


def check_identity(
    key: str,
    text: str,
    product_name: str,
    revision: str,
    path: Path,
    result: Result,
) -> None:
    identity: dict[str, str] = {}
    for match in META_RE.finditer(document_preamble(text)):
        identity_key = match.group(1).casefold()
        if identity_key == "revision reviewed":
            identity_key = "revision"
        if identity_key in identity:
            result.error(f"{path.name}: duplicate '- {match.group(1)}:' identity")
            continue
        identity[identity_key] = match.group(2).strip()
    if "product" not in identity:
        result.error(f"{path.name}: missing '- Product:' identity")
    elif identity["product"] != product_name:
        result.error(
            f"{path.name}: product '{identity['product']}' does not match manifest '{product_name}'"
        )
    if "revision" not in identity:
        result.error(f"{path.name}: missing revision identity")
    elif identity["revision"] != revision:
        result.error(
            f"{path.name}: revision '{identity['revision']}' does not match manifest '{revision}'"
        )


def normalize_optional(value: Any) -> str | None:
    if value is None:
        return None
    normalized = str(value).strip()
    if normalized.casefold() in {"", "null", "none", "n/a", "na", "-"}:
        return None
    return normalized


def is_iso_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def is_timezone_aware_iso_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or "T" not in value:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def check_decision_content(
    text: str, decision: dict[str, Any], path: Path, result: Result
) -> None:
    recommendation = extract_section(text, "Recommendation")
    recommendation_match = find_single_match(
        DECISION_RE, recommendation, "- Decision:", path, result
    )
    approval = extract_section(text, "Approval")
    status_match = find_single_match(
        APPROVAL_STATUS_RE, approval, "- Status:", path, result
    )
    approved_by_match = find_single_match(
        APPROVED_BY_RE, approval, "- Approved by:", path, result
    )
    approved_at_match = find_single_match(
        APPROVED_AT_RE, approval, "- Approved at:", path, result
    )

    if recommendation_match and recommendation_match.group(1).lower() != decision.get(
        "recommendation"
    ):
        result.error(f"{path.name}: decision does not match manifest.decision.recommendation")

    if not status_match:
        return

    content_status = status_match.group(1).lower()
    if content_status != decision.get("approval_status"):
        result.error(
            f"{path.name}: approval status does not match manifest.decision.approval_status"
        )

    content_approved_by = normalize_optional(
        approved_by_match.group(1) if approved_by_match else None
    )
    manifest_approved_by = normalize_optional(decision.get("approved_by"))
    if content_approved_by != manifest_approved_by:
        result.error(f"{path.name}: approver does not match manifest.decision.approved_by")

    content_approved_at = normalize_optional(
        approved_at_match.group(1) if approved_at_match else None
    )
    manifest_approved_at = normalize_optional(decision.get("approved_at"))
    if content_approved_at != manifest_approved_at:
        result.error(
            f"{path.name}: approval timestamp does not match manifest.decision.approved_at"
        )

    if content_status == "approved":
        if not content_approved_by or PLACEHOLDER_RE.search(content_approved_by):
            result.error(f"{path.name}: approved decision requires a named approver")
        if not content_approved_at or PLACEHOLDER_RE.search(content_approved_at):
            result.error(f"{path.name}: approved decision requires an approval timestamp")


def parse_gate_results(section: str, path: Path, result: Result) -> dict[str, str]:
    expected = {name.casefold(): name for name in REVIEW_GATE_NAMES}
    parsed: dict[str, str] = {}
    for line in section.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        key = cells[0].casefold()
        value = cells[1].casefold()
        if key not in expected or value not in {"pass", "fail", "human"}:
            continue
        if key in parsed:
            result.error(f"{path.name}: duplicate gate row '{expected[key]}'")
        parsed[key] = value
    return parsed


def check_reviewed_artifacts(
    text: str,
    resolved: dict[str, Path],
    path: Path,
    result: Result,
    *,
    required: bool,
) -> None:
    expected = set(UPSTREAM_ARTIFACT_KEYS)
    parsed: dict[str, str] = {}
    section = extract_section(text, "Reviewed Artifacts")
    for line in section.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        key, digest = cells[0], cells[1].lower()
        if key.casefold() == "artifact" or re.fullmatch(r":?-{3,}:?", key):
            continue
        if key not in expected:
            result.error(f"{path.name}: unknown reviewed artifact '{key}'")
            continue
        if key in parsed:
            result.error(f"{path.name}: duplicate reviewed artifact '{key}'")
            continue
        if not SHA256_RE.fullmatch(digest):
            result.error(f"{path.name}: invalid reviewed SHA-256 for {key}")
            continue
        parsed[key] = digest

    if required:
        for key in UPSTREAM_ARTIFACT_KEYS:
            if key not in parsed:
                result.error(f"{path.name}: missing reviewed artifact hash for {key}")

    for key, digest in parsed.items():
        artifact_path = resolved.get(key)
        if artifact_path is None:
            result.error(f"{path.name}: reviewed artifact '{key}' is unavailable")
            continue
        actual = sha256_file(artifact_path)
        if digest != actual:
            result.error(
                f"{path.name}: reviewed SHA-256 for {key} does not match current artifact"
            )


def check_review_content(
    text: str,
    review: dict[str, Any],
    path: Path,
    result: Result,
    *,
    require_complete_gates: bool,
) -> None:
    verdict_section = extract_section(text, "Verdict")
    verdict_match = find_single_match(
        VERDICT_RE, verdict_section, "- Verdict:", path, result
    )
    preamble = document_preamble(text)
    independent_match = find_single_match(
        INDEPENDENT_RE, preamble, "- Independent:", path, result
    )
    reviewer_match = find_single_match(REVIEWER_RE, preamble, "- Reviewer:", path, result)
    if not verdict_match:
        content_verdict = None
    else:
        content_verdict = verdict_match.group(1).upper()
        if content_verdict != str(review.get("verdict", "")).upper():
            result.error(f"{path.name}: verdict does not match manifest.review.verdict")
    if not independent_match:
        content_independent = None
    else:
        content_value = independent_match.group(1).lower() == "true"
        content_independent = content_value
        if content_value is not review.get("independent"):
            result.error(f"{path.name}: independence does not match manifest.review.independent")

    if reviewer_match and reviewer_match.group(1).strip() != str(
        review.get("reviewer", "")
    ).strip():
        result.error(f"{path.name}: reviewer does not match manifest.review.reviewer")

    reported_counts: dict[str, int] = {}
    for match in PRIORITY_COUNT_RE.finditer(verdict_section):
        priority = match.group(1).lower()
        if priority in reported_counts:
            result.error(f"{path.name}: duplicate '- {priority.upper()}:' line")
            continue
        reported_counts[priority] = int(match.group(2))
    for priority in ("p0", "p1", "p2"):
        if priority not in reported_counts:
            result.error(f"{path.name}: missing parseable '- {priority.upper()}:' line")
            continue
        manifest_count = review.get(priority)
        if type(manifest_count) is not int or manifest_count < 0:
            result.error(f"manifest.review.{priority} must be a non-negative integer")
        elif reported_counts[priority] != manifest_count:
            result.error(
                f"{path.name}: {priority.upper()} count does not match manifest.review.{priority}"
            )

    finding_counts = {"p0": 0, "p1": 0, "p2": 0}
    finding_ids: set[str] = set()
    findings_section = extract_section(text, "Findings")
    for match in FINDING_ROW_RE.finditer(findings_section):
        finding_id = match.group(1).strip()
        priority = match.group(2).lower()
        if finding_id in finding_ids:
            result.error(f"{path.name}: duplicate finding ID '{finding_id}'")
        finding_ids.add(finding_id)
        finding_counts[priority] += 1
    for priority, reported in reported_counts.items():
        if finding_counts[priority] != reported:
            result.error(
                f"{path.name}: reported {priority.upper()}={reported} but Findings contains {finding_counts[priority]} row(s)"
            )

    gate_results = parse_gate_results(
        extract_section(text, "Gate Results"), path, result
    )
    if require_complete_gates:
        for gate in REVIEW_GATE_NAMES:
            if gate.casefold() not in gate_results:
                result.error(f"{path.name}: missing parseable gate row '{gate}'")
    if content_verdict == "GO":
        if content_independent is not True:
            result.error(f"{path.name}: GO requires an independent review")
        if reported_counts.get("p0") != 0 or reported_counts.get("p1") != 0:
            result.error(f"{path.name}: GO requires P0 = 0 and P1 = 0")
        for gate, value in gate_results.items():
            if value != "pass":
                result.error(f"{path.name}: GO cannot contain gate result '{value}' for {gate}")
    elif content_verdict == "RETURN":
        if reported_counts.get("p0", 0) == 0 and reported_counts.get("p1", 0) == 0:
            result.error(f"{path.name}: RETURN requires at least one P0 or P1 finding")
    elif content_verdict == "SELF_CHECK" and content_independent is True:
        result.error(f"{path.name}: SELF_CHECK cannot be independent")


def validate(root: Path, *, strict: bool = False, update_hashes: bool = False) -> Result:
    root = root.resolve()
    result = Result()
    manifest_path = root / "delivery-manifest.json"
    manifest = load_json(manifest_path, result)
    if manifest is None:
        return result

    if manifest.get("schema_version") != "1.0":
        result.error("schema_version must be '1.0'")

    status = manifest.get("status")
    if status not in ALLOWED_STATUSES:
        result.error(f"invalid status: {status!r}")
        return result

    product_kind = manifest.get("product_kind")
    if product_kind not in ALLOWED_PRODUCT_KINDS:
        result.error(f"invalid product_kind: {product_kind!r}")

    product_name = manifest.get("product_name")
    revision = manifest.get("revision")
    for key, value in (("product_name", product_name), ("revision", revision)):
        if not isinstance(value, str) or not value.strip() or PLACEHOLDER_RE.search(value):
            result.error(f"{key} must be a concrete non-placeholder string")
    if not is_iso_date(manifest.get("updated_at")):
        result.error("updated_at must be an ISO date in YYYY-MM-DD format")

    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict):
        result.error("artifacts must be a JSON object")
        return result

    required_keys = REQUIRED_BY_STATUS[status]
    resolved: dict[str, Path] = {}
    for key in required_keys:
        if key not in artifacts:
            result.error(f"status {status} requires artifacts.{key}")

    for key, value in artifacts.items():
        if key not in REQUIRED_HEADINGS:
            message = f"unknown artifact key ignored: {key}"
            if status == "delivery_ready" or strict:
                result.error(message)
            else:
                result.warn(message)
            continue
        path = resolve_artifact(root, value, key, result)
        if path is not None:
            resolved[key] = path

    path_owners: dict[Path, str] = {}
    file_owners: dict[tuple[int, int], str] = {}
    for key, path in resolved.items():
        if path in path_owners:
            result.error(
                f"artifacts.{key} and artifacts.{path_owners[path]} resolve to the same file"
            )
        else:
            path_owners[path] = key
        stat = path.stat()
        file_identity = (stat.st_dev, stat.st_ino)
        if file_identity in file_owners:
            result.error(
                f"artifacts.{key} and artifacts.{file_owners[file_identity]} refer to the same underlying file"
            )
        else:
            file_owners[file_identity] = key

    artifact_text: dict[str, str] = {}
    for key, path in resolved.items():
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            result.error(f"cannot read artifact {path}: {exc}")
            continue
        result.checked_files.append(str(path.relative_to(root)))
        artifact_text[key] = text
        check_headings(key, text, path, result)
        check_section_content(
            key,
            text,
            path,
            result,
            strict=(status == "delivery_ready" or strict),
        )
        if isinstance(product_name, str) and isinstance(revision, str):
            check_identity(key, text, product_name, revision, path, result)
        if status == "delivery_ready" and PLACEHOLDER_RE.search(text):
            result.error(f"{path.name}: contains unresolved placeholder")
        elif strict and PLACEHOLDER_RE.search(text):
            result.warn(f"{path.name}: contains unresolved placeholder")

    decision = manifest.get("decision")
    if isinstance(decision, dict):
        recommendation = decision.get("recommendation")
        approval_status = decision.get("approval_status")
        if recommendation not in ALLOWED_DECISIONS:
            result.error(f"invalid decision.recommendation: {recommendation!r}")
        if approval_status not in ALLOWED_APPROVAL_STATUSES:
            result.error(f"invalid decision.approval_status: {approval_status!r}")
        if "decision_card" in artifact_text:
            check_decision_content(
                artifact_text["decision_card"],
                decision,
                resolved["decision_card"],
                result,
            )
    if status in {"decision_ready", "spec_draft", "review_pending", "delivery_ready"}:
        if not isinstance(decision, dict):
            result.error(f"status {status} requires decision object")
    if status in {"spec_draft", "review_pending", "delivery_ready"} and isinstance(
        decision, dict
    ):
        if decision.get("recommendation") not in {"proceed", "conditional"}:
            result.error(f"status {status} requires a proceed or conditional decision")
        if status == "delivery_ready" and decision.get("recommendation") != "proceed":
            result.error("delivery_ready requires decision.recommendation 'proceed'")
        if decision.get("approval_status") != "approved":
            result.error(f"status {status} requires an approved decision")
        elif not decision.get("approved_by") or PLACEHOLDER_RE.search(
            str(decision.get("approved_by"))
        ):
            result.error(f"status {status} requires a named decision approver")
        elif not decision.get("approved_at") or PLACEHOLDER_RE.search(
            str(decision.get("approved_at"))
        ):
            result.error(f"status {status} requires a decision approval timestamp")
        elif not is_timezone_aware_iso_timestamp(decision.get("approved_at")):
            result.error(
                f"status {status} requires an ISO approval timestamp with timezone"
            )

    review = manifest.get("review")
    if isinstance(review, dict):
        verdict = str(review.get("verdict", "")).upper()
        if verdict not in ALLOWED_REVIEW_VERDICTS:
            result.error(f"invalid review.verdict: {review.get('verdict')!r}")
    if "review_report" in artifact_text:
        if not isinstance(review, dict):
            result.error("review must be a JSON object when review_report exists")
        else:
            check_review_content(
                artifact_text["review_report"],
                review,
                resolved["review_report"],
                result,
                require_complete_gates=status in {"review_pending", "delivery_ready"},
            )
            check_reviewed_artifacts(
                artifact_text["review_report"],
                resolved,
                resolved["review_report"],
                result,
                required=status in {"review_pending", "delivery_ready"},
            )

    if status == "delivery_ready":
        if not isinstance(review, dict):
            result.error("delivery_ready requires review object")
        else:
            if review.get("verdict") != "GO":
                result.error("delivery_ready requires review.verdict 'GO'")
            if review.get("independent") is not True:
                result.error("delivery_ready requires an independent reviewer")
            if review.get("p0") != 0 or review.get("p1") != 0:
                result.error("delivery_ready requires p0 = 0 and p1 = 0")
            reviewer = review.get("reviewer")
            if not reviewer or PLACEHOLDER_RE.search(str(reviewer)):
                result.error("delivery_ready requires a named reviewer")

    hashes = manifest.get("sha256")
    if not isinstance(hashes, dict):
        result.error("sha256 must be a JSON object")
        hashes = {}

    if strict and result.warnings:
        result.errors.extend(f"strict: {warning}" for warning in result.warnings)
        result.warnings.clear()

    if update_hashes:
        if status == "delivery_ready":
            result.error(
                "cannot update hashes for delivery_ready; return to an earlier state and obtain a new review"
            )
        if result.errors:
            if status != "delivery_ready":
                result.error("hash update refused because non-hash validation failed")
        else:
            manifest["sha256"] = {
                key: sha256_file(path) for key, path in resolved.items()
            }
            try:
                with tempfile.NamedTemporaryFile(
                    "w",
                    encoding="utf-8",
                    dir=manifest_path.parent,
                    prefix=".delivery-manifest.",
                    suffix=".tmp",
                    delete=False,
                ) as handle:
                    json.dump(manifest, handle, ensure_ascii=False, indent=2)
                    handle.write("\n")
                    temporary_path = Path(handle.name)
                try:
                    temporary_path.replace(manifest_path)
                finally:
                    temporary_path.unlink(missing_ok=True)
            except OSError as exc:
                result.error(f"cannot update manifest hashes: {exc}")
            else:
                hashes = manifest["sha256"]

    for key, expected in hashes.items():
        path = resolved.get(key)
        if path is None:
            result.error(f"sha256 references missing artifact key: {key}")
            continue
        actual = sha256_file(path)
        if expected != actual:
            result.error(f"stale sha256 for {key}: expected {expected}, actual {actual}")

    if status == "delivery_ready":
        for key in required_keys:
            if key not in hashes:
                result.error(f"delivery_ready requires sha256.{key}")

    if strict and result.warnings:
        result.errors.extend(f"strict: {warning}" for warning in result.warnings)
        result.warnings.clear()

    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery_directory", type=Path)
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument(
        "--update-hashes",
        action="store_true",
        help="atomically write current hashes before sealing; refused for delivery_ready",
    )
    parser.add_argument("--json", action="store_true", help="emit machine-readable output")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    root = args.delivery_directory.resolve()
    if not root.is_dir():
        print(f"error: delivery directory does not exist: {root}", file=sys.stderr)
        return 2

    result = validate(root, strict=args.strict, update_hashes=args.update_hashes)
    payload = {
        "ok": result.ok,
        "errors": result.errors,
        "warnings": result.warnings,
        "checked_files": result.checked_files,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        label = "PASS" if result.ok else "FAIL"
        print(f"{label}: checked {len(result.checked_files)} artifact(s)")
        for message in result.errors:
            print(f"ERROR: {message}")
        for message in result.warnings:
            print(f"WARNING: {message}")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
