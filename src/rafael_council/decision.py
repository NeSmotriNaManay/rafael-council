from __future__ import annotations

from collections import defaultdict

from .models import Agent, DecisionRecord, Finding, Vote


class DecisionEngine:
    def __init__(self, quorum: float = 0.60, veto_severities: tuple[str, ...] = ("P0", "P1")) -> None:
        self.quorum = quorum
        self.veto_severities = set(veto_severities)

    def decide(
        self,
        finding: Finding,
        votes: list[Vote],
        panel: list[Agent],
    ) -> DecisionRecord:
        panel_by_id = {agent.id: agent for agent in panel if agent.voting}
        relevant = [vote for vote in votes if vote.finding_id == finding.id and vote.agent_id in panel_by_id]
        unique = {vote.agent_id: vote for vote in relevant}
        participation = len(unique) / len(panel_by_id) if panel_by_id else 0.0
        quorum_met = participation >= self.quorum
        scores: defaultdict[str, float] = defaultdict(float)
        valid_vetoes: list[str] = []
        invalid_vetoes: list[str] = []

        for vote in unique.values():
            agent = panel_by_id[vote.agent_id]
            scores[vote.decision] += max(0.05, vote.confidence)
            if vote.blocker:
                area_allowed = finding.area in set(agent.veto_areas)
                evidence_present = bool(finding.evidence and vote.rationale.strip())
                if area_allowed and finding.severity in self.veto_severities and evidence_present:
                    valid_vetoes.append(agent.id)
                else:
                    invalid_vetoes.append(agent.id)

        if valid_vetoes:
            decision = "REJECTED"
        elif not quorum_met:
            decision = "NEEDS_RESEARCH"
        elif not scores:
            decision = "NEEDS_RESEARCH"
        else:
            highest = max(scores.values())
            winners = sorted(key for key, value in scores.items() if value == highest)
            decision = winners[0] if len(winners) == 1 else "OWNER_DECISION"

        dissent = [vote.to_dict() for vote in unique.values() if vote.decision != decision]
        priority_score = (
            (finding.impact_score + finding.risk_score)
            * max(0.05, finding.confidence)
            / max(1, finding.cost_score + finding.complexity_score)
        )
        return DecisionRecord(
            finding_id=finding.id,
            decision=decision,
            quorum_met=quorum_met,
            participation=round(participation, 4),
            scores={key: round(value, 4) for key, value in sorted(scores.items())},
            valid_vetoes=valid_vetoes,
            invalid_vetoes=invalid_vetoes,
            dissent=dissent,
            priority_score=round(priority_score, 4),
        )
