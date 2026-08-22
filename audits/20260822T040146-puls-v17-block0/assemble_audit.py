#!/usr/bin/env python3
"""Assemble the manually collected Rafael Council stages for Block 0.

This helper deliberately does not call a model and does not modify the reviewed
product workspace.  It validates the recorded specialist payloads, applies the
repository's deterministic routing and decision rules, and then atomically
writes the canonical audit artifacts.

Run from the Rafael Council repository with Python 3.11+::

    PYTHONPATH=src python audits/20260822T040146-puls-v17-block0/assemble_audit.py

All stage inputs must exist before running.  A validation failure is recorded in
``errors.json`` and exits non-zero; no computed stage artifacts are written.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any, Iterable
import json
import os
import re
import sys


RUN_ID = "20260822T040146-puls-v17-block0"
PRODUCT_WORKSPACE = Path(r"C:\Users\Рафаэль\Documents\ChatGPT\CouncilWorkspaces\puls-logistika-v0.1")
EXPECTED_PANEL_SIZE = 17
RAF_ID = re.compile(r"^RAF-[A-Z0-9]+-[0-9]{3}$")
SOURCE_ID = re.compile(r"^(?P<agent>[a-z0-9-]+)#(?P<index>[1-9][0-9]*)$")

RUN_DIR = Path(__file__).resolve().parent
REPO_ROOT = RUN_DIR.parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from rafael_council.config import CouncilConfig  # noqa: E402
from rafael_council.decision import DecisionEngine  # noqa: E402
from rafael_council.models import Finding, ReviewRequest, Vote, safe_context_paths  # noqa: E402
from rafael_council.routing import AgentRouter  # noqa: E402


class AssemblyError(ValueError):
    """A clear, user-correctable problem in a recorded stage artifact."""


def fail(message: str) -> None:
    raise AssemblyError(message)


def read_json(path: Path) -> Any:
    if not path.is_file():
        fail(f"missing required input: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path}: line {exc.lineno}, column {exc.colno}: {exc.msg}")


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def atomic_write_json(path: Path, payload: Any) -> None:
    atomic_write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def require_object(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        fail(f"{where} must be a JSON object")
    return value


def require_array(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        fail(f"{where} must be a JSON array")
    return value


def require_keys(
    value: dict[str, Any],
    where: str,
    required: Iterable[str],
    *,
    allowed: Iterable[str] | None = None,
) -> None:
    required_set = set(required)
    missing = sorted(required_set - set(value))
    if missing:
        fail(f"{where} is missing keys: {', '.join(missing)}")
    if allowed is not None:
        extra = sorted(set(value) - set(allowed))
        if extra:
            fail(f"{where} has unsupported keys: {', '.join(extra)}")


def require_text(value: Any, where: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str):
        fail(f"{where} must be a string")
    if nonempty and not value.strip():
        fail(f"{where} must be non-empty")
    return value.strip()


def require_number(value: Any, where: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        fail(f"{where} must be a number")
    result = float(value)
    if not low <= result <= high:
        fail(f"{where} must be between {low} and {high}")
    return result


def require_integer(value: Any, where: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        fail(f"{where} must be an integer")
    if not low <= value <= high:
        fail(f"{where} must be between {low} and {high}")
    return value


def require_string_array(value: Any, where: str, *, nonempty: bool = False) -> list[str]:
    items = require_array(value, where)
    result: list[str] = []
    for index, item in enumerate(items):
        result.append(require_text(item, f"{where}[{index}]"))
    if nonempty and not result:
        fail(f"{where} must contain at least one item")
    return result


INDEPENDENT_KEYS = {"summary", "findings", "missed_opportunities", "questions"}
RAW_FINDING_KEYS = {
    "area",
    "problem",
    "evidence",
    "impact",
    "risk",
    "severity",
    "recommendation",
    "estimated_effort",
    "confidence",
    "impact_score",
    "risk_score",
    "cost_score",
    "complexity_score",
}


def validate_raw_finding(raw: Any, where: str, product: str, agent_id: str) -> None:
    item = require_object(raw, where)
    require_keys(item, where, RAW_FINDING_KEYS, allowed=RAW_FINDING_KEYS)
    require_text(item["area"], f"{where}.area")
    for key in ("problem", "impact", "risk", "recommendation", "estimated_effort"):
        require_text(item[key], f"{where}.{key}")
    require_string_array(item["evidence"], f"{where}.evidence", nonempty=True)
    if item["severity"] not in {"P0", "P1", "P2", "P3", "P4"}:
        fail(f"{where}.severity is invalid: {item['severity']!r}")
    require_number(item["confidence"], f"{where}.confidence", 0, 1)
    for key in ("impact_score", "risk_score", "cost_score", "complexity_score"):
        require_integer(item[key], f"{where}.{key}", 1, 5)
    try:
        Finding.from_payload("RAF-RAW-001", product, agent_id, item)
    except (TypeError, ValueError) as exc:
        fail(f"{where} is not a valid Finding payload: {exc}")


def validate_independent_payload(raw: Any, path: Path, product: str, agent_id: str) -> dict[str, Any]:
    payload = require_object(raw, str(path))
    require_keys(payload, str(path), INDEPENDENT_KEYS, allowed=INDEPENDENT_KEYS)
    require_text(payload["summary"], f"{path}.summary")
    findings = require_array(payload["findings"], f"{path}.findings")
    for index, finding in enumerate(findings, start=1):
        validate_raw_finding(finding, f"{path}.findings[{index}]", product, agent_id)
    require_string_array(payload["missed_opportunities"], f"{path}.missed_opportunities")
    require_string_array(payload["questions"], f"{path}.questions")
    return payload


def exact_role_files(directory: Path, expected_roles: set[str], stage: str) -> dict[str, Path]:
    if not directory.is_dir():
        fail(f"missing required {stage} directory: {directory}")
    files = {path.stem: path for path in directory.glob("*.json") if path.is_file()}
    missing = sorted(expected_roles - set(files))
    extra = sorted(set(files) - expected_roles)
    if missing or extra:
        parts = []
        if missing:
            parts.append("missing: " + ", ".join(missing))
        if extra:
            parts.append("unexpected: " + ", ".join(extra))
        fail(f"{stage} files must match the routed panel exactly ({'; '.join(parts)})")
    return files


def read_git_head(workspace: Path) -> tuple[str, str | None]:
    git_marker = workspace / ".git"
    if git_marker.is_dir():
        git_dir = git_marker
    elif git_marker.is_file():
        marker = git_marker.read_text(encoding="utf-8").strip()
        if not marker.lower().startswith("gitdir:"):
            fail(f"unsupported .git pointer in {git_marker}")
        git_dir = Path(marker.split(":", 1)[1].strip())
        if not git_dir.is_absolute():
            git_dir = (workspace / git_dir).resolve()
    else:
        fail(f"product workspace is not a Git worktree: {workspace}")

    head_path = git_dir / "HEAD"
    if not head_path.is_file():
        fail(f"missing Git HEAD: {head_path}")
    head = head_path.read_text(encoding="ascii").strip()
    if not head.startswith("ref:"):
        return head, None

    ref = head.split(":", 1)[1].strip()
    ref_path = git_dir / ref
    if ref_path.is_file():
        commit = ref_path.read_text(encoding="ascii").strip()
    else:
        packed = git_dir / "packed-refs"
        commit = ""
        if packed.is_file():
            for line in packed.read_text(encoding="ascii").splitlines():
                if line and not line.startswith(("#", "^")):
                    candidate, candidate_ref = line.split(" ", 1)
                    if candidate_ref == ref:
                        commit = candidate
                        break
        if not commit:
            fail(f"cannot resolve Git ref {ref!r} in {git_dir}")
    branch = ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else ref
    return commit, branch


def validate_source_workspace(request: ReviewRequest) -> tuple[list[str], str, str | None]:
    if not PRODUCT_WORKSPACE.is_dir():
        fail(f"product workspace does not exist: {PRODUCT_WORKSPACE}")
    try:
        context_paths = safe_context_paths(PRODUCT_WORKSPACE, request.context_paths)
    except ValueError as exc:
        fail(f"invalid request context path: {exc}")
    actual_commit, actual_branch = read_git_head(PRODUCT_WORKSPACE)
    expected_commit = require_text(request.metadata.get("source_commit"), "request.metadata.source_commit")
    expected_branch = require_text(request.metadata.get("source_branch"), "request.metadata.source_branch")
    if actual_commit.lower() != expected_commit.lower():
        fail(f"product commit mismatch: expected {expected_commit}, found {actual_commit}")
    if actual_branch != expected_branch:
        fail(f"product branch mismatch: expected {expected_branch}, found {actual_branch}")
    return context_paths, actual_commit, actual_branch


def validate_canonical_findings(
    raw: Any,
    request: ReviewRequest,
    panel_ids: tuple[str, ...],
    independent: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], list[Finding], dict[str, dict[str, Any]]]:
    document = require_object(raw, str(RUN_DIR / "03-findings.json"))
    required_top = {
        "product",
        "source_branch",
        "source_commit",
        "raw_count",
        "canonical_count",
        "findings",
        "normalization_map",
        "unmerged_tensions",
    }
    require_keys(document, "03-findings.json", required_top)
    if require_text(document["product"], "03-findings.json.product") != request.product:
        fail("03-findings.json.product does not match 01-request.json")
    for key in ("source_branch", "source_commit"):
        expected = require_text(request.metadata.get(key), f"request.metadata.{key}")
        actual = require_text(document[key], f"03-findings.json.{key}")
        if actual != expected:
            fail(f"03-findings.json.{key} does not match the request")

    all_sources = {
        f"{agent_id}#{index}"
        for agent_id, payload in independent.items()
        for index, _ in enumerate(payload["findings"], start=1)
    }
    if require_integer(document["raw_count"], "03-findings.json.raw_count", 0, 1_000_000) != len(all_sources):
        fail("03-findings.json.raw_count does not match the independent submissions")

    raw_findings = require_array(document["findings"], "03-findings.json.findings")
    canonical_count = require_integer(
        document["canonical_count"], "03-findings.json.canonical_count", 0, 1_000_000
    )
    if canonical_count != len(raw_findings):
        fail("03-findings.json.canonical_count does not match findings length")

    panel_set = set(panel_ids)
    finding_objects: list[Finding] = []
    finding_payloads: dict[str, dict[str, Any]] = {}
    source_owner: dict[str, str] = {}
    required_canonical_extras = {
        "source_submissions",
        "normalization_note",
        "acceptance_evidence",
        "proposed_block",
    }
    for index, raw_finding in enumerate(raw_findings):
        where = f"03-findings.json.findings[{index}]"
        item = require_object(raw_finding, where)
        require_keys(item, where, RAW_FINDING_KEYS | {"id", "product", "agent"} | required_canonical_extras)
        finding_id = require_text(item["id"], f"{where}.id")
        if not RAF_ID.fullmatch(finding_id):
            fail(f"{where}.id must match RAF-<AREA>-NNN: {finding_id!r}")
        if finding_id in finding_payloads:
            fail(f"duplicate canonical finding id: {finding_id}")
        if require_text(item["product"], f"{where}.product") != request.product:
            fail(f"{where}.product does not match the request")
        agent_id = require_text(item["agent"], f"{where}.agent")
        if agent_id not in panel_set:
            fail(f"{where}.agent is not in the routed panel: {agent_id}")
        validate_raw_finding({key: item[key] for key in RAW_FINDING_KEYS}, where, request.product, agent_id)
        sources = require_string_array(item["source_submissions"], f"{where}.source_submissions", nonempty=True)
        if len(sources) != len(set(sources)):
            fail(f"{where}.source_submissions contains duplicates")
        for source in sources:
            match = SOURCE_ID.fullmatch(source)
            if not match or source not in all_sources:
                fail(f"{where}.source_submissions references an unknown submission: {source}")
            if source in source_owner:
                fail(f"source submission {source} appears in both {source_owner[source]} and {finding_id}")
            source_owner[source] = finding_id
        if not any(source.startswith(agent_id + "#") for source in sources):
            fail(f"{where}.agent must be represented in source_submissions")
        for key in ("normalization_note", "acceptance_evidence", "proposed_block"):
            require_text(item[key], f"{where}.{key}")
        try:
            finding = Finding.from_payload(finding_id, request.product, agent_id, item)
        except (TypeError, ValueError) as exc:
            fail(f"{where} is not a valid canonical Finding: {exc}")
        finding_objects.append(finding)
        finding_payloads[finding_id] = item

    if set(source_owner) != all_sources:
        missing = sorted(all_sources - set(source_owner))
        fail("canonical provenance does not cover every independent submission: " + ", ".join(missing))

    normalization_map = require_object(document["normalization_map"], "03-findings.json.normalization_map")
    if set(normalization_map) != all_sources:
        missing = sorted(all_sources - set(normalization_map))
        extra = sorted(set(normalization_map) - all_sources)
        fail(f"normalization_map keys do not match raw submissions; missing={missing}, extra={extra}")
    for source, finding_id in normalization_map.items():
        require_text(finding_id, f"normalization_map[{source}]")
        if finding_id not in finding_payloads:
            fail(f"normalization_map[{source}] references unknown finding {finding_id}")
        if source_owner[source] != finding_id:
            fail(
                f"normalization_map[{source}]={finding_id} disagrees with "
                f"source_submissions ({source_owner[source]})"
            )

    tensions = require_array(document["unmerged_tensions"], "03-findings.json.unmerged_tensions")
    for index, raw_tension in enumerate(tensions):
        where = f"03-findings.json.unmerged_tensions[{index}]"
        tension = require_object(raw_tension, where)
        for key in ("topic", "tension", "preservation"):
            if key in tension:
                require_text(tension[key], f"{where}.{key}")
        if "sources" in tension:
            for source in require_string_array(tension["sources"], f"{where}.sources", nonempty=True):
                if source not in all_sources:
                    fail(f"{where}.sources references unknown submission {source}")
    return document, finding_objects, finding_payloads


DEBATE_POSITIONS = {"AGREE", "CHALLENGE", "EXTEND", "ALTERNATIVE"}
DEBATE_KEYS = {"finding_id", "position", "argument", "evidence", "proposed_change"}


def validate_debate_payload(raw: Any, path: Path, finding_ids: set[str]) -> dict[str, Any]:
    payload = require_object(raw, str(path))
    require_keys(payload, str(path), {"responses"}, allowed={"responses"})
    seen: set[str] = set()
    for index, raw_response in enumerate(require_array(payload["responses"], f"{path}.responses")):
        where = f"{path}.responses[{index}]"
        response = require_object(raw_response, where)
        require_keys(response, where, DEBATE_KEYS, allowed=DEBATE_KEYS)
        finding_id = require_text(response["finding_id"], f"{where}.finding_id")
        if finding_id not in finding_ids:
            fail(f"{where} references unknown finding {finding_id}")
        if finding_id in seen:
            fail(f"{path} contains duplicate debate responses for {finding_id}")
        seen.add(finding_id)
        if response["position"] not in DEBATE_POSITIONS:
            fail(f"{where}.position is invalid: {response['position']!r}")
        require_text(response["argument"], f"{where}.argument")
        require_string_array(response["evidence"], f"{where}.evidence")
        require_text(response["proposed_change"], f"{where}.proposed_change", nonempty=False)
    return payload


COUNTER_POSITIONS = {"ACCEPT", "PARTIAL", "DEFEND", "WITHDRAW"}
COUNTER_KEYS = {"finding_id", "response", "argument", "revised_recommendation"}


def validate_counterarguments(
    directory: Path,
    debate: dict[str, dict[str, Any]],
    finding_payloads: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    if not directory.is_dir():
        fail(f"missing required counterargument directory: {directory}")
    challenged_by_author: defaultdict[str, set[str]] = defaultdict(set)
    for payload in debate.values():
        for response in payload["responses"]:
            if response["position"] in {"CHALLENGE", "ALTERNATIVE"}:
                finding_id = response["finding_id"]
                challenged_by_author[finding_payloads[finding_id]["agent"]].add(finding_id)

    expected_roles = set(challenged_by_author)
    files = exact_role_files(directory, expected_roles, "counterargument")
    result: dict[str, dict[str, Any]] = {}
    for agent_id in sorted(expected_roles):
        path = files[agent_id]
        payload = require_object(read_json(path), str(path))
        require_keys(payload, str(path), {"responses"}, allowed={"responses"})
        seen: set[str] = set()
        for index, raw_response in enumerate(require_array(payload["responses"], f"{path}.responses")):
            where = f"{path}.responses[{index}]"
            response = require_object(raw_response, where)
            require_keys(response, where, COUNTER_KEYS, allowed=COUNTER_KEYS)
            finding_id = require_text(response["finding_id"], f"{where}.finding_id")
            if finding_id not in challenged_by_author[agent_id]:
                fail(f"{where} is not a challenged finding authored by {agent_id}: {finding_id}")
            if finding_id in seen:
                fail(f"{path} contains duplicate counterarguments for {finding_id}")
            seen.add(finding_id)
            if response["response"] not in COUNTER_POSITIONS:
                fail(f"{where}.response is invalid: {response['response']!r}")
            require_text(response["argument"], f"{where}.argument")
            require_text(
                response["revised_recommendation"],
                f"{where}.revised_recommendation",
                nonempty=False,
            )
        missing = sorted(challenged_by_author[agent_id] - seen)
        if missing:
            fail(f"{path} omits challenged findings: {', '.join(missing)}")
        result[agent_id] = payload
    return result


VOTE_KEYS = {"finding_id", "decision", "confidence", "rationale", "blocker"}


def validate_vote_payload(
    raw: Any,
    path: Path,
    agent_id: str,
    finding_ids: set[str],
) -> tuple[dict[str, Any], list[Vote]]:
    payload = require_object(raw, str(path))
    require_keys(payload, str(path), {"votes"}, allowed={"votes"})
    votes: list[Vote] = []
    seen: set[str] = set()
    for index, raw_vote in enumerate(require_array(payload["votes"], f"{path}.votes")):
        where = f"{path}.votes[{index}]"
        item = require_object(raw_vote, where)
        require_keys(item, where, VOTE_KEYS, allowed=VOTE_KEYS)
        finding_id = require_text(item["finding_id"], f"{where}.finding_id")
        if finding_id not in finding_ids:
            fail(f"{where} references unknown finding {finding_id}")
        if finding_id in seen:
            fail(f"{path} contains more than one vote for {finding_id}")
        seen.add(finding_id)
        if not isinstance(item["blocker"], bool):
            fail(f"{where}.blocker must be boolean")
        require_number(item["confidence"], f"{where}.confidence", 0, 1)
        require_text(item["rationale"], f"{where}.rationale")
        try:
            votes.append(Vote.from_payload(agent_id, item))
        except (TypeError, ValueError) as exc:
            fail(f"{where} is not a valid vote: {exc}")
    missing = sorted(finding_ids - seen)
    if missing:
        fail(f"{path} does not contain exactly one vote per canonical finding; missing: {', '.join(missing)}")
    if len(votes) != len(finding_ids):
        fail(f"{path} must contain exactly {len(finding_ids)} votes")
    return payload, votes


def validate_chairman_draft(raw: Any) -> dict[str, Any]:
    payload = require_object(raw, "chairman-draft.json")
    keys = {"summary", "contradictions", "research_gaps", "owner_choices"}
    require_keys(payload, "chairman-draft.json", keys, allowed=keys)
    require_text(payload["summary"], "chairman-draft.json.summary")
    for key in ("contradictions", "research_gaps", "owner_choices"):
        require_string_array(payload[key], f"chairman-draft.json.{key}")
    return payload


def validate_block_order(raw: Any, finding_ids: set[str]) -> tuple[Any, list[dict[str, Any]]]:
    if isinstance(raw, list):
        blocks = raw
    else:
        document = require_object(raw, "07-block-order-draft.json")
        keys = [key for key in ("blocks", "block_order", "order") if key in document]
        if len(keys) != 1:
            fail("07-block-order-draft.json must have exactly one of blocks, block_order, or order")
        blocks = require_array(document[keys[0]], f"07-block-order-draft.json.{keys[0]}")

    normalized: list[dict[str, Any]] = []
    seen_blocks: set[str] = set()
    assigned_findings: set[str] = set()
    for index, raw_block in enumerate(blocks, start=1):
        where = f"07-block-order-draft.json.blocks[{index - 1}]"
        block = require_object(raw_block, where)
        block_id = block.get("id", block.get("block_id"))
        block_id = require_text(block_id, f"{where}.id")
        if block_id in seen_blocks:
            fail(f"duplicate block id in 07-block-order-draft.json: {block_id}")
        seen_blocks.add(block_id)
        raw_ids = block.get("finding_ids", block.get("source_findings", block.get("findings", [])))
        ids = require_string_array(raw_ids, f"{where}.finding_ids")
        for finding_id in ids:
            if finding_id not in finding_ids:
                fail(f"{where} references unknown finding {finding_id}")
            if finding_id in assigned_findings:
                fail(f"finding {finding_id} is assigned to more than one block")
            assigned_findings.add(finding_id)
        order = block.get("order", index)
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            fail(f"{where}.order must be a non-negative integer when supplied")
        title = block.get("title", block.get("name", block_id))
        title = require_text(title, f"{where}.title")
        normalized.append(
            {
                "order": order,
                "id": block_id,
                "title": title,
                "finding_ids": ids,
                "source": deepcopy(block),
            }
        )
    normalized.sort(key=lambda item: (item["order"], item["id"]))
    if assigned_findings != finding_ids:
        missing = sorted(finding_ids - assigned_findings)
        fail(
            "07-block-order-draft.json must assign every canonical finding exactly once; "
            "missing: " + ", ".join(missing)
        )
    return raw, normalized


def extract_rating_snippets(summary: str) -> list[str]:
    snippets: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", summary.strip()):
        if re.search(r"\b(?:10(?:[.,]0+)?|[0-9](?:[.,][0-9]+)?)/10\b", sentence):
            snippets.append(sentence.strip())
    return snippets[:3]


def markdown_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", "<br>")


def build_russian_report(
    request: ReviewRequest,
    routing: dict[str, Any],
    independent: dict[str, dict[str, Any]],
    canonical_document: dict[str, Any],
    finding_payloads: dict[str, dict[str, Any]],
    decisions: list[Any],
    tasks: list[dict[str, Any]],
    verification: dict[str, Any],
    chairman: dict[str, Any],
    normalized_blocks: list[dict[str, Any]],
    preflight: dict[str, Any] | None,
) -> str:
    records = {record.finding_id: record for record in decisions}
    decision_counts = Counter(record.decision for record in decisions)
    severity_counts = Counter(item["severity"] for item in finding_payloads.values())
    p0_p1 = sum(severity_counts[key] for key in ("P0", "P1"))
    source_repo = request.metadata.get("source_repository", "")
    source_commit = request.metadata.get("source_commit", "")
    source_url = (
        f"https://github.com/{source_repo}/tree/{source_commit}" if source_repo and source_commit else ""
    )
    audit_path = f"audits/{RUN_ID}"

    lines = [
        f"# Rafael Council — {request.title}",
        "",
        "## Исполнительное резюме",
        "",
        chairman["summary"],
        "",
        f"Совет зарегистрировал **{len(finding_payloads)}** канонических RAF-находок из "
        f"**{canonical_document['raw_count']}** независимых заявок. P0/P1: **{p0_p1}**. "
        f"Детерминированные решения: "
        + ", ".join(f"{key} — {value}" for key, value in sorted(decision_counts.items()))
        + ".",
        "",
        f"Статус реализации: **{verification['status']}**. Блок 0 не изменял код или данные продукта; "
        "принятые задачи требуют отдельного Issue → ветка → draft PR → проверка.",
        "",
        "## Контрольная точка, статус и оценки",
        "",
        f"- Run: `{RUN_ID}`",
        f"- Продукт: {request.product}",
        f"- Ветка источника: `{request.metadata.get('source_branch', '')}`",
        f"- Commit: `{source_commit}`" + (f" ([GitHub]({source_url}))" if source_url else ""),
        f"- Панель: {len(routing['selected_agents'])} специалистов",
        f"- Артефакты аудита: `{audit_path}`",
        f"- Baseline evidence: `{audit_path}/baseline-evidence.md`",
        "",
        "Числовые оценки ниже — только дословные фрагменты независимых заключений; они не заменяют "
        "доказательства, security/privacy/accessibility gates или итоговое голосование.",
        "",
        "| Специалист | Авторская оценка/статус |",
        "|---|---|",
    ]
    for agent_id in routing["selected_agents"]:
        snippets = extract_rating_snippets(independent[agent_id]["summary"])
        rating = " / ".join(snippets) if snippets else "Отдельная числовая оценка не указана"
        lines.append(f"| `{agent_id}` | {markdown_cell(rating)} |")

    lines.extend(
        [
            "",
            "## Решения по RAF",
            "",
            "Полные голоса и причины находятся в `06-decisions.json`; таблица не подменяет этот "
            "структурированный реестр.",
            "",
            "| RAF | Приоритет | Область | Решение | Баллы голосов | Вето | Priority score | Блок |",
            "|---|---:|---|---|---|---|---:|---|",
        ]
    )
    severity_rank = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "P4": 4}
    final_block_by_finding = {
        finding_id: block["id"]
        for block in normalized_blocks
        for finding_id in block["finding_ids"]
    }
    ordered_findings = sorted(
        finding_payloads.values(),
        key=lambda item: (severity_rank[item["severity"]], -records[item["id"]].priority_score, item["id"]),
    )
    for item in ordered_findings:
        record = records[item["id"]]
        veto = ", ".join(record.valid_vetoes) or "—"
        if record.invalid_vetoes:
            veto += f"; недейств.: {', '.join(record.invalid_vetoes)}"
        lines.append(
            f"| `{item['id']}` | {item['severity']} | {markdown_cell(item['area'])} | "
            f"**{record.decision}** | {markdown_cell(record.scores)} | {markdown_cell(veto)} | "
            f"{record.priority_score:.4f} | "
            f"`{markdown_cell(final_block_by_finding.get(item['id'], item['proposed_block']))}` |"
        )

    lines.extend(["", "## Несогласия и вето", ""])
    records_with_dissent = [
        record
        for record in decisions
        if record.dissent or record.valid_vetoes or record.invalid_vetoes
    ]
    if not records_with_dissent:
        lines.append("Несогласий и попыток вето не зарегистрировано.")
    for record in records_with_dissent:
        lines.append(f"### {record.finding_id} — {record.decision}")
        lines.append("")
        lines.append(f"- Действительные вето: {', '.join(record.valid_vetoes) or 'нет'}")
        lines.append(f"- Недействительные вето: {', '.join(record.invalid_vetoes) or 'нет'}")
        if record.dissent:
            lines.append("- Несогласные голоса:")
            for vote in record.dissent:
                lines.append(
                    f"  - `{vote['agent_id']}` → **{vote['decision']}** "
                    f"({vote['confidence']:.2f}): {vote['rationale']}"
                )
        else:
            lines.append("- Несогласных голосов нет.")
        lines.append("")

    lines.extend(["## Порядок блоков", ""])
    if not normalized_blocks:
        lines.append("Черновик порядка блоков не предоставлен; `proposed_block` сохранён у каждой RAF-находки.")
    else:
        for block in normalized_blocks:
            findings = ", ".join(f"`{item}`" for item in block["finding_ids"]) or "не перечислены"
            lines.append(f"{block['order']}. **{block['title']}** (`{block['id']}`) — {findings}")
            source = block["source"]
            if source.get("objective"):
                lines.append(f"   - Цель: {source['objective']}")
            if source.get("scope"):
                lines.append(f"   - Охват: {source['scope']}")
            if source.get("required_perspectives"):
                lines.append(
                    "   - Обязательные перспективы: "
                    + ", ".join(f"`{item}`" for item in source["required_perspectives"])
                )
            if source.get("dependencies"):
                lines.append("   - Зависимости: " + "; ".join(source["dependencies"]))
            if source.get("entry_criteria"):
                lines.append("   - Критерии входа: " + "; ".join(source["entry_criteria"]))
            if source.get("internal_gates"):
                gates = []
                for gate in source["internal_gates"]:
                    gate_ids = ", ".join(gate.get("finding_ids", [])) or "verification only"
                    gates.append(
                        f"фаза {gate['phase']} «{gate['name']}» [{gate_ids}] — {gate['gate']}"
                    )
                lines.append("   - Внутренние шлюзы: " + "; ".join(gates))
            if source.get("exit_evidence"):
                lines.append("   - Выходные доказательства: " + "; ".join(source["exit_evidence"]))
            if source.get("github_workflow"):
                lines.append(f"   - GitHub-процесс: {source['github_workflow']}")

    lines.extend(["", "## План реализации принятых решений", ""])
    if not tasks:
        lines.append("APPROVED/EXPERIMENT задач нет.")
    for task in tasks:
        lines.extend(
            [
                f"### {task['id']} — {task['source_finding']} — {task['decision']}",
                "",
                f"- Блок: `{task['block']}`",
                f"- Совет-владелец: `{task['owner_council']}`",
                f"- Действие: {task['action']}",
                f"- Acceptance evidence: {task['acceptance_evidence']}",
                f"- Оценка усилий: {task['estimated_effort']}",
                f"- Источники: {', '.join(task['source_submissions'])}",
                "",
            ]
        )

    lines.extend(["## Противоречия председателя", ""])
    if not chairman["contradictions"]:
        lines.append("Отдельных противоречий председатель не зарегистрировал.")
    else:
        lines.extend(f"- {item}" for item in chairman["contradictions"])

    lines.extend(["", "## Решения владельца", ""])
    owner_findings = [record.finding_id for record in decisions if record.decision == "OWNER_DECISION"]
    owner_items = list(chairman["owner_choices"])
    owner_items.extend(
        f"{finding_id}: {finding_payloads[finding_id]['problem']}" for finding_id in owner_findings
    )
    if not owner_items:
        lines.append("Отдельных решений владельца не зарегистрировано.")
    else:
        lines.extend(f"- {item}" for item in dict.fromkeys(owner_items))

    lines.extend(["", "## Пробелы исследования", ""])
    research_findings = [record.finding_id for record in decisions if record.decision == "NEEDS_RESEARCH"]
    research_items = list(chairman["research_gaps"])
    research_items.extend(
        f"{finding_id}: {finding_payloads[finding_id]['problem']}" for finding_id in research_findings
    )
    if not research_items:
        lines.append("Председатель и голосование не зарегистрировали отдельные research gaps.")
    else:
        lines.extend(f"- {item}" for item in dict.fromkeys(research_items))
    question_count = sum(len(payload["questions"]) for payload in independent.values())
    lines.append(
        f"- Независимая стадия содержит {question_count} исходных вопросов; они сохранены без потерь "
        "в `02-independent.json`."
    )

    lines.extend(["", "## Сохранённые противоречия нормализации", ""])
    tensions = canonical_document["unmerged_tensions"]
    if not tensions:
        lines.append("Отдельных противоречий нормализации не записано.")
    for tension in tensions:
        topic = tension.get("topic", "Без названия")
        text = tension.get("tension", "")
        preservation = tension.get("preservation", "")
        sources = ", ".join(tension.get("sources", []))
        lines.append(f"- **{topic}** ({sources}): {text} Сохранение: {preservation}")

    lines.extend(["", "## Ограничения процесса", ""])
    if preflight:
        lines.append(
            f"- Запрошенный provider `{preflight.get('requested_provider', 'не указан')}`: "
            f"**{preflight.get('provider_preflight', 'UNKNOWN')}**. "
            f"Fallback: {preflight.get('fallback', 'не указан')}."
        )
        if preflight.get("provider_error"):
            lines.append(f"- Ошибка preflight: {preflight['provider_error']}")
    lines.extend(
        [
            "- Независимые заявки сохранены отдельно до debate; сводный реестр не является новым доказательством.",
            "- Из-за лимита native fallback 17 ролевых проходов выполнялись последовательно в "
            "четырёх переиспользуемых worker-контекстах. Blind Stage 2 не передавал peer findings, "
            "но статистическую независимость 17 отдельных model runtimes утверждать нельзя; "
            "голоса следует читать как коррелированное экспертное суждение.",
            "- Проверялся зафиксированный commit и только явно перечисленные context paths.",
            "- Полнота голосов проверена машинно: ровно один голос каждого участника по каждой RAF-находке.",
            "- Решения вычислены `DecisionEngine`; председатель не менял routing, quorum, veto validity или итоговый статус.",
            "- Этот отчёт фиксирует аудит, а не подтверждение реализации. Проверка остаётся `PENDING_IMPLEMENTATION`.",
            "",
            "## Артефакты и трассируемость",
            "",
            f"- Request: `{audit_path}/01-request.json`",
            f"- Context: `{audit_path}/01-context.json`",
            f"- Routing: `{audit_path}/01-routing.json`",
            f"- Independent: `{audit_path}/02-independent.json` и `{audit_path}/02-independent/*.json`",
            f"- Canonical RAF: `{audit_path}/03-findings.json`",
            f"- Debate: `{audit_path}/04-debate.json` и `{audit_path}/04-debate/*.json`",
            f"- Counterarguments: `{audit_path}/05-counterarguments.json`",
            f"- Decisions and dissent: `{audit_path}/06-decisions.json`",
            f"- Implementation plan: `{audit_path}/07-implementation-plan.json`",
            f"- Verification contract: `{audit_path}/08-verification.json`",
            f"- Chairman: `{audit_path}/chairman.json`",
            "",
        ]
    )
    return "\n".join(lines)


def assemble() -> dict[str, Any]:
    if RUN_DIR.name != RUN_ID:
        fail(f"script location mismatch: expected directory {RUN_ID}, found {RUN_DIR.name}")
    config = CouncilConfig.load(REPO_ROOT)
    request = ReviewRequest.from_dict(require_object(read_json(RUN_DIR / "01-request.json"), "01-request.json"))
    context_paths, actual_commit, actual_branch = validate_source_workspace(request)

    router = AgentRouter(config)
    routing_plan = router.route(request)
    panel_ids = routing_plan.selected_ids
    if len(panel_ids) != EXPECTED_PANEL_SIZE:
        fail(
            f"routing drift: Block 0 requires exactly {EXPECTED_PANEL_SIZE} specialists, "
            f"current configuration selected {len(panel_ids)}"
        )
    panel = router.selected_agents(routing_plan)
    panel_set = set(panel_ids)

    independent_files = exact_role_files(RUN_DIR / "02-independent", panel_set, "independent")
    independent: dict[str, dict[str, Any]] = {}
    for agent_id in panel_ids:
        path = independent_files[agent_id]
        independent[agent_id] = validate_independent_payload(
            read_json(path), path, request.product, agent_id
        )

    canonical_document, findings, finding_payloads = validate_canonical_findings(
        read_json(RUN_DIR / "03-findings.json"), request, panel_ids, independent
    )
    finding_ids = set(finding_payloads)

    debate_files = exact_role_files(RUN_DIR / "04-debate", panel_set, "debate")
    debate: dict[str, dict[str, Any]] = {}
    for agent_id in panel_ids:
        path = debate_files[agent_id]
        debate[agent_id] = validate_debate_payload(read_json(path), path, finding_ids)

    counterarguments = validate_counterarguments(
        RUN_DIR / "05-counterarguments", debate, finding_payloads
    )
    counterargument_by_finding = {
        response["finding_id"]: {"agent_id": agent_id, **deepcopy(response)}
        for agent_id, payload in counterarguments.items()
        for response in payload["responses"]
    }

    vote_files = exact_role_files(RUN_DIR / "06-votes", panel_set, "vote")
    raw_votes: dict[str, dict[str, Any]] = {}
    votes: list[Vote] = []
    for agent_id in panel_ids:
        path = vote_files[agent_id]
        raw_payload, valid_votes = validate_vote_payload(
            read_json(path), path, agent_id, finding_ids
        )
        raw_votes[agent_id] = raw_payload
        votes.extend(valid_votes)
    expected_vote_count = len(panel_ids) * len(findings)
    if len(votes) != expected_vote_count:
        fail(f"expected {expected_vote_count} validated votes, found {len(votes)}")

    decision_config = config.raw.get("decision", {})
    engine = DecisionEngine(
        quorum=float(decision_config.get("quorum", 0.60)),
        veto_severities=tuple(
            str(item) for item in decision_config.get("veto_severities", ["P0", "P1"])
        ),
    )
    decisions = [engine.decide(finding, votes, panel) for finding in findings]
    decision_by_id = {record.finding_id: record for record in decisions}

    decided_findings: list[dict[str, Any]] = []
    for finding in findings:
        payload = deepcopy(finding_payloads[finding.id])
        counterargument = counterargument_by_finding.get(finding.id)
        if counterargument:
            payload["author_counterargument"] = deepcopy(counterargument)
            payload["effective_recommendation"] = (
                counterargument["revised_recommendation"]
                if counterargument["response"] in {"ACCEPT", "PARTIAL"}
                else finding.recommendation
            )
        else:
            payload["effective_recommendation"] = finding.recommendation
        payload["council_votes"] = [
            vote.to_dict() for vote in votes if vote.finding_id == finding.id
        ]
        payload["decision"] = decision_by_id[finding.id].decision
        payload["status"] = "DECIDED"
        decided_findings.append(payload)

    block_order_path = RUN_DIR / "07-block-order-draft.json"
    if block_order_path.is_file():
        block_order, normalized_blocks = validate_block_order(read_json(block_order_path), finding_ids)
    else:
        block_order, normalized_blocks = {"status": "NOT_PROVIDED", "blocks": []}, []
    block_rank = {block["id"]: block["order"] for block in normalized_blocks}
    final_block_by_finding = {
        finding_id: block["id"]
        for block in normalized_blocks
        for finding_id in block["finding_ids"]
    }

    task_candidates: list[tuple[Any, Finding, dict[str, Any]]] = []
    for finding in findings:
        record = decision_by_id[finding.id]
        if record.decision in {"APPROVED", "EXPERIMENT"}:
            task_candidates.append((record, finding, finding_payloads[finding.id]))
    task_candidates.sort(
        key=lambda item: (
            block_rank.get(
                final_block_by_finding.get(item[1].id, item[2]["proposed_block"]),
                1_000_000,
            ),
            -item[0].priority_score,
            item[1].id,
        )
    )
    tasks: list[dict[str, Any]] = []
    for index, (record, finding, payload) in enumerate(task_candidates, start=1):
        tasks.append(
            {
                "id": f"TASK-{index:03d}",
                "source_finding": finding.id,
                "source_submissions": deepcopy(payload["source_submissions"]),
                "severity": finding.severity,
                "block": final_block_by_finding.get(finding.id, payload["proposed_block"]),
                "owner_council": config.agents[finding.agent].council,
                "action": (
                    counterargument_by_finding[finding.id]["revised_recommendation"]
                    if finding.id in counterargument_by_finding
                    and counterargument_by_finding[finding.id]["response"] in {"ACCEPT", "PARTIAL"}
                    else finding.recommendation
                ),
                "estimated_effort": finding.estimated_effort,
                "acceptance_evidence": payload["acceptance_evidence"],
                "decision": record.decision,
                "priority_score": record.priority_score,
            }
        )

    verification_checks = []
    for record, finding, payload in task_candidates:
        verification_checks.append(
            {
                "finding_id": finding.id,
                "decision": record.decision,
                "required_reviewers": sorted({finding.agent, *record.valid_vetoes}),
                "required_evidence": payload["acceptance_evidence"],
                "implementation_status": "PENDING",
            }
        )
    verification = {
        "run_id": RUN_ID,
        "source_commit": actual_commit,
        "status": "PENDING_IMPLEMENTATION" if verification_checks else "NO_APPROVED_WORK",
        "checks": verification_checks,
    }

    chairman_path = RUN_DIR / "chairman-draft.json"
    chairman = (
        validate_chairman_draft(read_json(chairman_path))
        if chairman_path.is_file()
        else {
            "summary": (
                "Нарратив председателя не предоставлен; каноническими остаются "
                "структурированные находки, голоса и детерминированные решения."
            ),
            "contradictions": [],
            "research_gaps": [],
            "owner_choices": [],
        }
    )
    preflight_path = RUN_DIR / "00-preflight.json"
    preflight = require_object(read_json(preflight_path), "00-preflight.json") if preflight_path.is_file() else None

    context = {
        "workspace": str(PRODUCT_WORKSPACE),
        "context_paths": context_paths,
        "mode": "full",
        "workspace_access": "read-only-for-review",
        "source_branch": actual_branch,
        "source_commit": actual_commit,
    }
    routing = routing_plan.to_dict()
    routing["panel_size"] = len(panel_ids)
    routing["request_areas"] = list(request.areas)
    decisions_document = {
        "raw_votes": raw_votes,
        "decisions": [record.to_dict() for record in decisions],
        "findings": decided_findings,
        "normalization_map": deepcopy(canonical_document["normalization_map"]),
        "unmerged_tensions": deepcopy(canonical_document["unmerged_tensions"]),
    }
    implementation_plan = {
        "run_id": RUN_ID,
        "status": "PENDING_IMPLEMENTATION" if tasks else "NO_APPROVED_WORK",
        "block_order": block_order,
        "tasks": tasks,
    }
    report = build_russian_report(
        request,
        routing,
        independent,
        canonical_document,
        finding_payloads,
        decisions,
        tasks,
        verification,
        chairman,
        normalized_blocks,
        preflight,
    )

    outputs = {
        RUN_DIR / "01-context.json": context,
        RUN_DIR / "01-routing.json": routing,
        RUN_DIR / "02-independent.json": independent,
        RUN_DIR / "04-debate.json": debate,
        RUN_DIR / "05-counterarguments.json": counterarguments,
        RUN_DIR / "06-decisions.json": decisions_document,
        RUN_DIR / "07-implementation-plan.json": implementation_plan,
        RUN_DIR / "08-verification.json": verification,
        RUN_DIR / "chairman.json": chairman,
        RUN_DIR / "errors.json": [],
    }
    for path, payload in outputs.items():
        atomic_write_json(path, payload)
    atomic_write_text(RUN_DIR / "report.md", report)
    atomic_write_text(REPO_ROOT / "reports" / f"{RUN_ID}.md", report)
    return {
        "run_id": RUN_ID,
        "selected_agents": list(panel_ids),
        "finding_count": len(findings),
        "vote_count": len(votes),
        "task_count": len(tasks),
        "decision_counts": dict(sorted(Counter(record.decision for record in decisions).items())),
        "report": str(RUN_DIR / "report.md"),
    }


def main() -> int:
    try:
        result = assemble()
    except Exception as exc:
        error = {
            "stage": "manual-assembly",
            "error_type": type(exc).__name__,
            "error": str(exc),
        }
        try:
            atomic_write_json(RUN_DIR / "errors.json", [error])
        except Exception:
            pass
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
