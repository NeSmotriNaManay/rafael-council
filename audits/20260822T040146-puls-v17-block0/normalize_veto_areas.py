#!/usr/bin/env python3
"""Normalize canonical finding areas to deterministic Council veto domains.

The detailed pre-normalization label is retained as ``subarea``.  This is a
mechanical governance rewrite: it does not change evidence, severity, scores,
recommendations, provenance, or stable RAF identifiers.
"""

from __future__ import annotations

from pathlib import Path
import json
import os


PATH = Path(__file__).resolve().with_name("03-findings.json")


def broad_area(finding_id: str) -> str:
    if finding_id.startswith("RAF-A11Y-"):
        return "accessibility"
    if finding_id.startswith("RAF-ARCH-"):
        return "architecture"
    if finding_id.startswith("RAF-AUDIT-"):
        return "compliance"
    if finding_id.startswith("RAF-BI-"):
        return "analytics"
    if finding_id.startswith("RAF-DATA-"):
        return "database"
    if finding_id.startswith("RAF-FE-"):
        return "frontend"
    if finding_id.startswith("RAF-PERF-"):
        return "performance"
    if finding_id in {"RAF-IAM-002", "RAF-IAM-003", "RAF-IAM-004"}:
        return "authentication"
    if finding_id in {"RAF-IAM-005", "RAF-IAM-006"}:
        return "authorization"
    if finding_id.startswith("RAF-IAM-"):
        return "iam"
    if finding_id.startswith("RAF-LEG-"):
        return "legal"
    if finding_id in {"RAF-OPS-002", "RAF-OPS-005", "RAF-REL-001"}:
        return "reliability"
    if finding_id.startswith("RAF-OPS-"):
        return "operations"
    if finding_id.startswith("RAF-PRIV-"):
        return "privacy"
    if finding_id.startswith("RAF-PROD-"):
        return "product"
    if finding_id.startswith("RAF-QA-"):
        return "qa"
    if finding_id.startswith("RAF-SEC-"):
        return "security"
    if finding_id.startswith("RAF-SIM-"):
        return "engineering"
    if finding_id.startswith("RAF-UI-"):
        return "ui"
    if finding_id.startswith("RAF-UX-"):
        return "ux"
    raise ValueError(f"unmapped RAF id: {finding_id}")


def main() -> None:
    document = json.loads(PATH.read_text(encoding="utf-8"))
    findings = document.get("findings")
    if not isinstance(findings, list) or len(findings) != 57:
        raise ValueError("expected exactly 57 canonical findings")
    for finding in findings:
        current = finding.get("area")
        if not isinstance(current, str) or not current.strip():
            raise ValueError(f"missing area for {finding.get('id')}")
        existing_subarea = finding.get("subarea")
        if existing_subarea is not None and existing_subarea != current:
            raise ValueError(f"refusing to overwrite subarea for {finding.get('id')}")
        finding["subarea"] = current
        finding["area"] = broad_area(finding["id"])
    document["area_normalization_note"] = (
        "Canonical area uses an exact agents/catalog.toml domain so DecisionEngine can "
        "validate veto authority deterministically; subarea preserves the detailed label."
    )
    temporary = PATH.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, PATH)


if __name__ == "__main__":
    main()
