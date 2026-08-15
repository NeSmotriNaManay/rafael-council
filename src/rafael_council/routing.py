from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .config import CouncilConfig
from .models import Agent, ReviewRequest


@dataclass(frozen=True)
class RoutingEntry:
    agent_id: str
    selected: bool
    score: float
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "selected": self.selected,
            "score": self.score,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class RoutingPlan:
    selected_ids: tuple[str, ...]
    considered: tuple[RoutingEntry, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "selected_agents": list(self.selected_ids),
            "considered": [entry.to_dict() for entry in self.considered],
        }


class AgentRouter:
    def __init__(self, config: CouncilConfig) -> None:
        self.config = config

    def route(self, request: ReviewRequest, max_agents: int | None = None) -> RoutingPlan:
        selection = self.config.raw.get("selection", {})
        configured_max = int(selection.get("max_agents", 9))
        configured_min = int(selection.get("min_agents", 5))
        default_agents = int(selection.get("default_agents", min(configured_max, 7)))
        soft_max = max(configured_min, min(max_agents or default_agents, configured_max))
        voting_agents = [agent for agent in self.config.agents.values() if agent.voting]
        areas = set(request.areas)

        scores: dict[str, float] = {}
        reasons: dict[str, list[str]] = {agent.id: [] for agent in voting_agents}
        for agent in voting_agents:
            overlap = areas.intersection(agent.tags)
            score = len(overlap) * 20 + agent.priority / 10
            if "all" in agent.tags:
                score += 8
                reasons[agent.id].append("cross-cutting mandate")
            if overlap:
                reasons[agent.id].append("matched " + ", ".join(sorted(overlap)))
            scores[agent.id] = score

        forced: list[str] = []

        def force(agent_id: str, reason: str) -> None:
            if agent_id not in self.config.agents:
                raise ValueError(f"unknown required agent: {agent_id}")
            if not self.config.agents[agent_id].voting:
                raise ValueError(f"non-voting agent cannot be selected: {agent_id}")
            if agent_id not in forced:
                forced.append(agent_id)
            reasons[agent_id].append(reason)
            scores[agent_id] += 1000

        for agent_id in selection.get("always_include", []):
            force(str(agent_id), "always-included adversarial role")
        for area in sorted(areas):
            for agent_id in self.config.raw.get("gates", {}).get(area, []):
                force(str(agent_id), f"required gate for {area}")
        for agent_id in request.required_agents:
            force(agent_id, "explicitly required by request")

        ranked = sorted(voting_agents, key=lambda agent: (-scores[agent.id], -agent.priority, agent.id))
        selected = list(forced)
        for agent in ranked:
            if len(selected) >= soft_max:
                break
            if agent.id not in selected:
                selected.append(agent.id)

        # A budget is a preference, not permission to omit an entire requested discipline.
        for area in sorted(areas):
            configured_owners = [
                str(agent_id) for agent_id in self.config.raw.get("coverage", {}).get(area, [])
            ]
            if configured_owners:
                if any(agent_id in selected for agent_id in configured_owners):
                    continue
                candidates = [self.config.agents[agent_id] for agent_id in configured_owners]
            elif any(area in self.config.agents[agent_id].tags for agent_id in selected):
                continue
            else:
                candidates = [agent for agent in ranked if area in agent.tags]
            if candidates:
                force(candidates[0].id, f"coverage required for requested area {area}")
                if candidates[0].id not in selected:
                    selected.append(candidates[0].id)

        # Gates and domain coverage may exceed the soft limit; never drop them for cost alone.
        entries: list[RoutingEntry] = []
        for agent in sorted(voting_agents, key=lambda item: item.id):
            chosen = agent.id in selected
            detail = reasons[agent.id]
            if not detail:
                detail = ["no direct area match; lower routing score"]
            elif not chosen:
                detail.append("not selected within panel budget")
            entries.append(RoutingEntry(agent.id, chosen, round(scores[agent.id], 2), "; ".join(detail)))
        return RoutingPlan(tuple(selected), tuple(entries))

    def selected_agents(self, plan: RoutingPlan) -> list[Agent]:
        return [self.config.agents[agent_id] for agent_id in plan.selected_ids]
