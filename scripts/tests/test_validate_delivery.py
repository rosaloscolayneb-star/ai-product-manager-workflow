import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "validate_delivery.py"
SPEC = importlib.util.spec_from_file_location("validate_delivery", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


HEADINGS = MODULE.REQUIRED_HEADINGS


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class DeliveryValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_artifact(
        self,
        key: str,
        filename: str,
        *,
        review=False,
        placeholder=False,
        omit_revision=False,
        empty_heading=None,
        decision_recommendation="proceed",
        decision_status="pending",
        approved_by=None,
        approved_at=None,
        reviewer="Reviewer A",
        independent=True,
        review_verdict="GO",
        review_counts=(0, 0, 0),
        reviewed_hashes=None,
        gate_results=None,
    ):
        lines = [f"# {key}", "", "- Product: Demo"]
        if not omit_revision:
            revision_label = "Revision reviewed" if review else "Revision"
            lines.append(f"- {revision_label}: v1")
        if review:
            lines.extend(
                [
                    f"- Reviewer: {reviewer}",
                    f"- Independent: {str(independent).lower()}",
                    "",
                ]
            )
        else:
            lines.append("")
        for heading in HEADINGS[key]:
            lines.extend([f"## {heading}", ""])
            if heading == empty_heading:
                lines.append("")
                continue
            if key == "decision_card" and heading == "Recommendation":
                lines.extend(
                    [
                        f"- Decision: {decision_recommendation}",
                        "- Recommended form: single-agent",
                        "- Rationale: Evidence-backed rationale.",
                        "- Confidence: medium",
                    ]
                )
            elif key == "decision_card" and heading == "Approval":
                lines.extend(
                    [
                        f"- Status: {decision_status}",
                        f"- Approved by: {approved_by or 'null'}",
                        f"- Approved at: {approved_at or 'null'}",
                        "- Notes: Concrete decision note.",
                    ]
                )
            elif review and heading == "Reviewed Artifacts":
                lines.extend(["| Artifact | SHA-256 |", "| --- | --- |"])
                for artifact_key in MODULE.UPSTREAM_ARTIFACT_KEYS:
                    digest_value = (reviewed_hashes or {}).get(artifact_key, "0" * 64)
                    lines.append(f"| {artifact_key} | {digest_value} |")
            elif review and heading == "Verdict":
                p0, p1, p2 = review_counts
                lines.extend(
                    [
                        f"- Verdict: {review_verdict}",
                        f"- P0: {p0}",
                        f"- P1: {p1}",
                        f"- P2: {p2}",
                        "- Summary: Concrete review summary.",
                    ]
                )
            elif review and heading == "Findings":
                p0, p1, p2 = review_counts
                if p0 + p1 + p2 == 0:
                    lines.append("None.")
                else:
                    lines.extend(
                        [
                            "| ID | Priority | Evidence/location | Consequence | Closure criterion | Owner |",
                            "| --- | --- | --- | --- | --- | --- |",
                        ]
                    )
                    finding_id = 1
                    for priority, count in (("P0", p0), ("P1", p1), ("P2", p2)):
                        for _ in range(count):
                            lines.append(
                                f"| F-{finding_id:03d} | {priority} | Section | Impact | Observable closure | Owner A |"
                            )
                            finding_id += 1
            elif review and heading == "Gate Results":
                values = gate_results or {
                    gate: "pass" for gate in MODULE.REVIEW_GATE_NAMES
                }
                lines.extend(
                    [
                        "| Gate | Result | Evidence | Gap |",
                        "| --- | --- | --- | --- |",
                    ]
                )
                for gate in MODULE.REVIEW_GATE_NAMES:
                    lines.append(f"| {gate} | {values.get(gate, 'pass')} | Section | None |")
            else:
                lines.append("Concrete content.")
            lines.append("")
        if placeholder:
            lines.append("<unresolved>")
        path = self.root / filename
        path.write_text("\n".join(lines), encoding="utf-8")
        return path

    def manifest(self, status: str, artifacts: dict, **overrides):
        payload = {
            "schema_version": "1.0",
            "product_name": "Demo",
            "revision": "v1",
            "product_kind": "agent",
            "status": status,
            "updated_at": "2026-08-26",
            "artifacts": artifacts,
            "decision": {
                "recommendation": "proceed",
                "approval_status": "pending",
                "approved_by": None,
                "approved_at": None,
            },
            "review": {
                "verdict": "GO",
                "reviewer": "Reviewer A",
                "independent": True,
                "p0": 0,
                "p1": 0,
                "p2": 0,
            },
            "sha256": {},
        }
        payload.update(overrides)
        (self.root / "delivery-manifest.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return payload

    def test_missing_manifest_fails(self):
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertIn("missing manifest", result.errors[0])

    def test_discovery_package_passes(self):
        self.write_artifact("product_brief", "01-product-brief.md")
        self.manifest("discovery", {"product_brief": "01-product-brief.md"})
        result = MODULE.validate(self.root)
        self.assertTrue(result.ok, result.errors)

    def test_decision_ready_can_wait_for_approval(self):
        artifacts = {}
        for key, filename in (
            ("product_brief", "01-product-brief.md"),
            ("evidence_ledger", "02-evidence-ledger.md"),
            ("decision_card", "03-decision-card.md"),
        ):
            self.write_artifact(key, filename)
            artifacts[key] = filename
        self.manifest("decision_ready", artifacts)
        result = MODULE.validate(self.root)
        self.assertTrue(result.ok, result.errors)

    def test_decision_ready_requires_manifest_decision(self):
        artifacts = {}
        for key, filename in (
            ("product_brief", "01-product-brief.md"),
            ("evidence_ledger", "02-evidence-ledger.md"),
            ("decision_card", "03-decision-card.md"),
        ):
            self.write_artifact(key, filename)
            artifacts[key] = filename
        self.manifest("decision_ready", artifacts, decision=None)
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("requires decision object" in error for error in result.errors))

    def make_complete_package(self, *, placeholder=False):
        artifacts = {}
        for key, filename in (
            ("product_brief", "01-product-brief.md"),
            ("evidence_ledger", "02-evidence-ledger.md"),
            ("decision_card", "03-decision-card.md"),
            ("prd", "04-agent-product-prd.md"),
        ):
            path = self.write_artifact(
                key,
                filename,
                decision_status="approved" if key == "decision_card" else "pending",
                approved_by="Owner A" if key == "decision_card" else None,
                approved_at=(
                    "2026-08-26T10:00:00+08:00" if key == "decision_card" else None
                ),
                placeholder=(placeholder and key == "prd"),
            )
            artifacts[key] = filename
        upstream_hashes = {
            key: digest(self.root / filename) for key, filename in artifacts.items()
        }
        review_filename = "05-review-report.md"
        self.write_artifact(
            "review_report",
            review_filename,
            review=True,
            reviewed_hashes=upstream_hashes,
        )
        artifacts["review_report"] = review_filename
        hashes = {key: digest(self.root / filename) for key, filename in artifacts.items()}
        decision = {
            "recommendation": "proceed",
            "approval_status": "approved",
            "approved_by": "Owner A",
            "approved_at": "2026-08-26T10:00:00+08:00",
        }
        self.manifest("delivery_ready", artifacts, decision=decision, sha256=hashes)
        return artifacts

    def test_delivery_ready_passes(self):
        self.make_complete_package()
        result = MODULE.validate(self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertEqual(5, len(result.checked_files))

    def test_delivery_ready_rejects_self_review(self):
        self.make_complete_package()
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["review"]["independent"] = False
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("independent" in error for error in result.errors))

    def test_delivery_ready_rejects_placeholder(self):
        self.make_complete_package(placeholder=True)
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("placeholder" in error for error in result.errors))

    def test_stale_hash_fails(self):
        artifacts = self.make_complete_package()
        (self.root / artifacts["prd"]).write_text("changed", encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("stale sha256" in error for error in result.errors))

    def test_artifact_path_cannot_escape_root(self):
        self.manifest("discovery", {"product_brief": "../outside.md"})
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("escapes delivery directory" in error for error in result.errors))

    def test_update_hashes_writes_current_values(self):
        self.write_artifact("product_brief", "01-product-brief.md")
        self.manifest("discovery", {"product_brief": "01-product-brief.md"})
        result = MODULE.validate(self.root, update_hashes=True)
        self.assertTrue(result.ok, result.errors)
        payload = json.loads(
            (self.root / "delivery-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            digest(self.root / "01-product-brief.md"), payload["sha256"]["product_brief"]
        )

    def test_product_brief_requires_revision(self):
        self.make_complete_package()
        brief = self.root / "01-product-brief.md"
        brief.write_text(
            brief.read_text(encoding="utf-8").replace("- Revision: v1\n", ""),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("missing revision identity" in error for error in result.errors))

    def test_decision_body_must_match_manifest(self):
        self.make_complete_package()
        card = self.root / "03-decision-card.md"
        card.write_text(
            card.read_text(encoding="utf-8").replace(
                "- Status: approved", "- Status: rejected"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(
            any("approval status does not match" in error for error in result.errors)
        )

    def test_review_counts_must_match_manifest_and_findings(self):
        self.make_complete_package()
        report = self.root / "05-review-report.md"
        report.write_text(
            report.read_text(encoding="utf-8").replace("- P0: 0", "- P0: 1"),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("P0 count does not match" in error for error in result.errors))
        self.assertTrue(any("Findings contains 0 row" in error for error in result.errors))

    def test_review_reviewer_must_match_manifest(self):
        self.make_complete_package()
        report = self.root / "05-review-report.md"
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                "- Reviewer: Reviewer A", "- Reviewer: Reviewer B"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("reviewer does not match" in error for error in result.errors))

    def test_artifact_paths_must_be_unique(self):
        self.make_complete_package()
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["artifacts"]["prd"] = payload["artifacts"]["product_brief"]
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("resolve to the same file" in error for error in result.errors))

    def test_hardlinked_artifacts_are_not_distinct(self):
        self.make_complete_package()
        prd = self.root / "04-agent-product-prd.md"
        prd.unlink()
        os.link(self.root / "01-product-brief.md", prd)
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("same underlying file" in error for error in result.errors))

    def test_delivery_ready_rejects_empty_required_section(self):
        self.make_complete_package()
        prd = self.root / "04-agent-product-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8").replace(
                "## Evaluation\n\nConcrete content.\n", "## Evaluation\n\n"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("empty required section 'Evaluation'" in error for error in result.errors))

    def test_horizontal_rule_is_not_section_content(self):
        self.make_complete_package()
        prd = self.root / "04-agent-product-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8").replace(
                "## Evaluation\n\nConcrete content.\n", "## Evaluation\n\n---\n"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("empty required section 'Evaluation'" in error for error in result.errors))

    def test_headings_inside_fenced_code_do_not_count(self):
        self.make_complete_package()
        brief = self.root / "01-product-brief.md"
        brief.write_text(
            "```markdown\n" + brief.read_text(encoding="utf-8") + "\n```\n",
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("missing heading 'Target User'" in error for error in result.errors))

    def test_reviewed_hashes_bind_upstream_artifacts(self):
        self.make_complete_package()
        prd = self.root / "04-agent-product-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8") + "\nUnreviewed product change.\n",
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("reviewed SHA-256 for prd" in error for error in result.errors))

    def test_review_report_requires_all_reviewed_artifact_hashes(self):
        self.make_complete_package()
        report = self.root / "05-review-report.md"
        content = report.read_text(encoding="utf-8")
        content = "\n".join(
            line for line in content.splitlines() if not line.startswith("| prd |")
        )
        report.write_text(content, encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(
            any("missing reviewed artifact hash for prd" in error for error in result.errors)
        )

    def test_go_review_rejects_failed_gate(self):
        self.make_complete_package()
        report = self.root / "05-review-report.md"
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                "| Product truth | pass |", "| Product truth | fail |"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("GO cannot contain gate result" in error for error in result.errors))

    def test_duplicate_required_heading_fails(self):
        self.make_complete_package()
        prd = self.root / "04-agent-product-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8") + "\n## Evaluation\n\nDuplicate.\n",
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("duplicate heading 'Evaluation'" in error for error in result.errors))

    def test_duplicate_identity_fails(self):
        self.make_complete_package()
        brief = self.root / "01-product-brief.md"
        brief.write_text(
            brief.read_text(encoding="utf-8").replace(
                "- Product: Demo", "- Product: Wrong\n- Product: Demo"
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("duplicate '- Product:' identity" in error for error in result.errors))

    def test_duplicate_finding_id_fails(self):
        self.make_complete_package()
        report = self.root / "05-review-report.md"
        content = report.read_text(encoding="utf-8")
        content = content.replace("- Verdict: GO", "- Verdict: RETURN")
        content = content.replace("- P1: 0", "- P1: 2")
        content = content.replace(
            "## Findings\n\nNone.",
            "## Findings\n\n"
            "| ID | Priority | Evidence/location | Consequence | Closure criterion | Owner |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| F-001 | P1 | A | Impact | Close | Owner |\n"
            "| F-001 | P1 | B | Impact | Close | Owner |",
        )
        report.write_text(content, encoding="utf-8")
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["status"] = "review_pending"
        payload["review"]["verdict"] = "RETURN"
        payload["review"]["p1"] = 2
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("duplicate finding ID 'F-001'" in error for error in result.errors))

    def test_delivery_ready_update_hashes_is_refused_without_mutation(self):
        self.make_complete_package()
        manifest_path = self.root / "delivery-manifest.json"
        before = manifest_path.read_bytes()
        result = MODULE.validate(self.root, update_hashes=True)
        self.assertFalse(result.ok)
        self.assertTrue(any("cannot update hashes for delivery_ready" in error for error in result.errors))
        self.assertEqual(before, manifest_path.read_bytes())

    def test_strict_update_hashes_does_not_write_after_warning_promotion(self):
        self.write_artifact(
            "product_brief", "01-product-brief.md", placeholder=True
        )
        self.manifest("discovery", {"product_brief": "01-product-brief.md"})
        manifest_path = self.root / "delivery-manifest.json"
        before = manifest_path.read_bytes()
        result = MODULE.validate(self.root, strict=True, update_hashes=True)
        self.assertFalse(result.ok)
        self.assertTrue(any("strict:" in error for error in result.errors))
        self.assertEqual(before, manifest_path.read_bytes())

    def test_update_hashes_cannot_rebind_changed_prd_to_old_review(self):
        self.make_complete_package()
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["status"] = "review_pending"
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        before = manifest_path.read_bytes()
        prd = self.root / "04-agent-product-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8") + "\nUnreviewed change.\n",
            encoding="utf-8",
        )
        result = MODULE.validate(self.root, update_hashes=True)
        self.assertFalse(result.ok)
        self.assertTrue(any("reviewed SHA-256 for prd" in error for error in result.errors))
        self.assertEqual(before, manifest_path.read_bytes())

    def test_review_pending_can_hash_new_report_when_upstream_is_unchanged(self):
        self.make_complete_package()
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["status"] = "review_pending"
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        report = self.root / "05-review-report.md"
        report.write_text(
            report.read_text(encoding="utf-8").replace(
                "Concrete content.", "Updated concrete content.", 1
            ),
            encoding="utf-8",
        )
        result = MODULE.validate(self.root, update_hashes=True)
        self.assertTrue(result.ok, result.errors)
        updated = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(digest(report), updated["sha256"]["review_report"])

    def test_spec_draft_can_snapshot_upstream_hashes_before_review(self):
        artifacts = {}
        for key, filename in (
            ("product_brief", "01-product-brief.md"),
            ("evidence_ledger", "02-evidence-ledger.md"),
            ("decision_card", "03-decision-card.md"),
            ("prd", "04-agent-product-prd.md"),
        ):
            self.write_artifact(
                key,
                filename,
                decision_status="approved" if key == "decision_card" else "pending",
                approved_by="Owner A" if key == "decision_card" else None,
                approved_at=(
                    "2026-08-26T10:00:00+08:00" if key == "decision_card" else None
                ),
            )
            artifacts[key] = filename
        decision = {
            "recommendation": "proceed",
            "approval_status": "approved",
            "approved_by": "Owner A",
            "approved_at": "2026-08-26T10:00:00+08:00",
        }
        self.manifest("spec_draft", artifacts, decision=decision)
        result = MODULE.validate(self.root, update_hashes=True)
        self.assertTrue(result.ok, result.errors)
        payload = json.loads(
            (self.root / "delivery-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(artifacts), set(payload["sha256"]))

    def test_delivery_ready_rejects_approved_hold_decision(self):
        self.make_complete_package()
        card = self.root / "03-decision-card.md"
        card.write_text(
            card.read_text(encoding="utf-8").replace(
                "- Decision: proceed", "- Decision: hold"
            ),
            encoding="utf-8",
        )
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["decision"]["recommendation"] = "hold"
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(
            any("requires a proceed or conditional decision" in error for error in result.errors)
        )

    def test_approved_decision_requires_timezone_aware_timestamp(self):
        self.make_complete_package()
        card = self.root / "03-decision-card.md"
        card.write_text(
            card.read_text(encoding="utf-8").replace(
                "2026-08-26T10:00:00+08:00", "2026-08-26"
            ),
            encoding="utf-8",
        )
        manifest_path = self.root / "delivery-manifest.json"
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        payload["decision"]["approved_at"] = "2026-08-26"
        manifest_path.write_text(json.dumps(payload), encoding="utf-8")
        result = MODULE.validate(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("ISO approval timestamp" in error for error in result.errors))


if __name__ == "__main__":
    unittest.main()
