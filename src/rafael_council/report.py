from __future__ import annotations

from .models import DecisionRecord, Finding, ReviewRequest
from .routing import RoutingPlan


def build_report(
    run_id: str,
    request: ReviewRequest,
    routing: RoutingPlan,
    findings: list[Finding],
    decisions: list[DecisionRecord],
    implementation_tasks: list[dict],
    opportunities: list[dict],
    research_questions: list[dict],
    chairman_summary: str,
) -> str:
    records = {item.finding_id: item for item in decisions}
    lines = [
        f"# Rafael Council report: {request.title}",
        "",
        f"- Run: `{run_id}`",
        f"- Product: {request.product}",
        f"- Objective: {request.objective}",
        f"- Business goal: {request.business_goal}",
        f"- Areas: {', '.join(request.areas)}",
        f"- Panel: {', '.join(routing.selected_ids)}",
        "",
        "## Chairman summary",
        "",
        chairman_summary.strip() or "No narrative summary was produced; structured records below are canonical.",
        "",
        "## Findings and decisions",
        "",
    ]
    if not findings:
        lines.append("No findings were submitted.")
    for finding in findings:
        record = records.get(finding.id)
        decision = record.decision if record else "NEEDS_RESEARCH"
        lines.extend(
            [
                f"### {finding.id} — {finding.severity} — {decision}",
                "",
                f"- Area: {finding.area}",
                f"- Agent: {finding.agent}",
                f"- Problem: {finding.problem}",
                f"- Evidence: {'; '.join(finding.evidence) if finding.evidence else 'Not supplied'}",
                f"- Impact: {finding.impact}",
                f"- Risk: {finding.risk}",
                f"- Recommendation: {finding.recommendation}",
                f"- Estimated effort: {finding.estimated_effort}",
                f"- Confidence: {finding.confidence:.2f}",
                f"- Scores (impact/risk/cost/complexity): {finding.impact_score}/{finding.risk_score}/{finding.cost_score}/{finding.complexity_score}",
            ]
        )
        if record:
            lines.extend(
                [
                    f"- Participation: {record.participation:.0%}",
                    f"- Vote scores: {record.scores}",
                    f"- Valid vetoes: {', '.join(record.valid_vetoes) or 'none'}",
                    f"- Invalid vetoes: {', '.join(record.invalid_vetoes) or 'none'}",
                    f"- Dissenting votes: {len(record.dissent)}",
                    f"- Priority score: {record.priority_score:.4f}",
                ]
            )
        lines.append("")

    lines.extend(["## Implementation plan", ""])
    if not implementation_tasks:
        lines.append("No implementation tasks were approved.")
    for task in implementation_tasks:
        lines.extend(
            [
                f"### {task['id']} — {task['source_finding']}",
                "",
                f"- Owner council: {task['owner_council']}",
                f"- Action: {task['action']}",
                f"- Effort: {task['estimated_effort']}",
                f"- Priority score: {task['priority_score']:.4f}",
                f"- Acceptance evidence: {task['acceptance_evidence']}",
                "",
            ]
        )
    lines.extend(
        [
            "## Innovation review",
            "",
        ]
    )
    if not opportunities:
        lines.append("No missed opportunities were submitted.")
    for item in opportunities:
        lines.append(f"- **{item['agent_id']}**: {item['opportunity']}")
    lines.extend(
        [
            "",
            "## Research questions",
            "",
        ]
    )
    if not research_questions:
        lines.append("No open research questions were submitted.")
    for item in research_questions:
        lines.append(f"- **{item['agent_id']}**: {item['question']}")
    lines.extend(
        [
            "",
            "## Verification",
            "",
            "See `08-verification.json` in the audit directory. Approved work is not considered verified until the listed specialists re-check implementation evidence.",
            "",
        ]
    )
    return "\n".join(lines)
