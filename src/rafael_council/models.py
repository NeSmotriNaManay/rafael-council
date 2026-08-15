from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
import re


SEVERITIES = ("P0", "P1", "P2", "P3", "P4")
DECISIONS = (
    "APPROVED",
    "REJECTED",
    "NEEDS_RESEARCH",
    "OWNER_DECISION",
    "EXPERIMENT",
    "BACKLOG",
)


def _required_text(value: Any, field_name: str) -> str:
    text = str(value or "").strip()
    if not text:
        raise ValueError(f"{field_name} must be a non-empty string")
    return text


def _string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"{field_name} must be an array")
    return [str(item).strip() for item in value if str(item).strip()]


def normalize_tag(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


@dataclass(frozen=True)
class Agent:
    id: str
    name: str
    council: str
    mission: str
    tags: tuple[str, ...]
    priority: int = 50
    voting: bool = True
    critical: bool = False
    veto_areas: tuple[str, ...] = ()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Agent":
        return cls(
            id=normalize_tag(_required_text(data.get("id"), "agent.id")),
            name=_required_text(data.get("name"), "agent.name"),
            council=normalize_tag(_required_text(data.get("council"), "agent.council")),
            mission=_required_text(data.get("mission"), "agent.mission"),
            tags=tuple(normalize_tag(item) for item in _string_list(data.get("tags"), "agent.tags")),
            priority=int(data.get("priority", 50)),
            voting=bool(data.get("voting", True)),
            critical=bool(data.get("critical", False)),
            veto_areas=tuple(
                normalize_tag(item) for item in _string_list(data.get("veto_areas"), "agent.veto_areas")
            ),
        )


@dataclass(frozen=True)
class ReviewRequest:
    title: str
    product: str
    objective: str
    users: tuple[str, ...]
    business_goal: str
    areas: tuple[str, ...]
    constraints: tuple[str, ...] = ()
    context_paths: tuple[str, ...] = ()
    required_agents: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ReviewRequest":
        if not isinstance(data, dict):
            raise ValueError("request must be a JSON object")
        areas = tuple(normalize_tag(item) for item in _string_list(data.get("areas"), "areas"))
        if not areas:
            raise ValueError("areas must contain at least one review area")
        return cls(
            title=_required_text(data.get("title"), "title"),
            product=_required_text(data.get("product"), "product"),
            objective=_required_text(data.get("objective"), "objective"),
            users=tuple(_string_list(data.get("users"), "users")),
            business_goal=_required_text(data.get("business_goal"), "business_goal"),
            areas=areas,
            constraints=tuple(_string_list(data.get("constraints"), "constraints")),
            context_paths=tuple(_string_list(data.get("context_paths"), "context_paths")),
            required_agents=tuple(
                normalize_tag(item) for item in _string_list(data.get("required_agents"), "required_agents")
            ),
            metadata=dict(data.get("metadata") or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Finding:
    id: str
    product: str
    area: str
    agent: str
    problem: str
    evidence: list[str]
    impact: str
    risk: str
    severity: str
    recommendation: str
    estimated_effort: str
    confidence: float
    impact_score: int = 3
    risk_score: int = 3
    cost_score: int = 3
    complexity_score: int = 3
    council_votes: list[dict[str, Any]] = field(default_factory=list)
    decision: str = ""
    status: str = "OPEN"

    @classmethod
    def from_payload(
        cls,
        finding_id: str,
        product: str,
        agent_id: str,
        data: dict[str, Any],
    ) -> "Finding":
        severity = str(data.get("severity", "")).upper()
        if severity not in SEVERITIES:
            raise ValueError(f"invalid severity {severity!r}")
        confidence = float(data.get("confidence", 0))
        if not 0 <= confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
        scores = {
            key: int(data.get(key, 0))
            for key in ("impact_score", "risk_score", "cost_score", "complexity_score")
        }
        if any(not 1 <= value <= 5 for value in scores.values()):
            raise ValueError("impact, risk, cost, and complexity scores must be between 1 and 5")
        evidence = _string_list(data.get("evidence"), "finding.evidence")
        return cls(
            id=finding_id,
            product=product,
            area=normalize_tag(_required_text(data.get("area"), "finding.area")),
            agent=agent_id,
            problem=_required_text(data.get("problem"), "finding.problem"),
            evidence=evidence,
            impact=_required_text(data.get("impact"), "finding.impact"),
            risk=_required_text(data.get("risk"), "finding.risk"),
            severity=severity,
            recommendation=_required_text(data.get("recommendation"), "finding.recommendation"),
            estimated_effort=_required_text(data.get("estimated_effort"), "finding.estimated_effort"),
            confidence=confidence,
            **scores,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Vote:
    finding_id: str
    agent_id: str
    decision: str
    confidence: float
    rationale: str
    blocker: bool = False

    @classmethod
    def from_payload(cls, agent_id: str, data: dict[str, Any]) -> "Vote":
        decision = str(data.get("decision", "")).upper()
        if decision not in DECISIONS:
            raise ValueError(f"invalid vote decision {decision!r}")
        confidence = float(data.get("confidence", 0))
        if not 0 <= confidence <= 1:
            raise ValueError("vote confidence must be between 0 and 1")
        return cls(
            finding_id=_required_text(data.get("finding_id"), "vote.finding_id"),
            agent_id=agent_id,
            decision=decision,
            confidence=confidence,
            rationale=_required_text(data.get("rationale"), "vote.rationale"),
            blocker=bool(data.get("blocker", False)),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DecisionRecord:
    finding_id: str
    decision: str
    quorum_met: bool
    participation: float
    scores: dict[str, float]
    valid_vetoes: list[str]
    invalid_vetoes: list[str]
    dissent: list[dict[str, Any]]
    priority_score: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def safe_context_paths(workspace: Path, paths: tuple[str, ...]) -> list[str]:
    root = workspace.resolve()
    resolved: list[str] = []
    for raw in paths:
        candidate = (root / raw).resolve() if not Path(raw).is_absolute() else Path(raw).resolve()
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"context path escapes workspace: {raw}") from exc
        if not candidate.exists():
            raise ValueError(f"context path does not exist: {raw}")
        resolved.append(str(candidate))
    return resolved
