from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import tomllib

from .models import Agent


@dataclass(frozen=True)
class CouncilConfig:
    root: Path
    raw: dict[str, Any]
    agents: dict[str, Agent]
    councils: set[str]

    @classmethod
    def load(cls, root: Path | str) -> "CouncilConfig":
        project_root = Path(root).resolve()
        config_path = project_root / "council.config.toml"
        if not config_path.is_file():
            raise ValueError(f"missing configuration: {config_path}")
        with config_path.open("rb") as handle:
            raw = tomllib.load(handle)

        agent_path = project_root / str(raw.get("agent_catalog", "agents/catalog.toml"))
        council_path = project_root / str(raw.get("council_catalog", "councils/catalog.toml"))
        with agent_path.open("rb") as handle:
            agent_raw = tomllib.load(handle)
        with council_path.open("rb") as handle:
            council_raw = tomllib.load(handle)

        agents: dict[str, Agent] = {}
        for item in agent_raw.get("agents", []):
            agent = Agent.from_dict(item)
            if agent.id in agents:
                raise ValueError(f"duplicate agent id: {agent.id}")
            agents[agent.id] = agent
        councils = {str(item.get("id", "")).strip() for item in council_raw.get("councils", [])}
        result = cls(project_root, raw, agents, councils)
        errors = result.validate()
        if errors:
            raise ValueError("invalid council configuration:\n- " + "\n- ".join(errors))
        return result

    @classmethod
    def discover(cls, start: Path | str | None = None) -> "CouncilConfig":
        current = Path(start or Path.cwd()).resolve()
        for candidate in (current, *current.parents):
            if (candidate / "council.config.toml").is_file():
                return cls.load(candidate)
        raise ValueError("could not find council.config.toml in current directory or its parents")

    def validate(self) -> list[str]:
        errors: list[str] = []
        chairmen = [agent for agent in self.agents.values() if agent.council == "chair"]
        if len(chairmen) != 1:
            errors.append("exactly one chairman is required")
        elif chairmen[0].voting:
            errors.append("chairman must not vote")
        for agent in self.agents.values():
            if agent.council != "chair" and agent.council not in self.councils:
                errors.append(f"agent {agent.id} references unknown council {agent.council}")
        selection = self.raw.get("selection", {})
        for agent_id in selection.get("always_include", []):
            if agent_id not in self.agents:
                errors.append(f"always_include references unknown agent {agent_id}")
        for area, ids in self.raw.get("gates", {}).items():
            for agent_id in ids:
                if agent_id not in self.agents:
                    errors.append(f"gate {area} references unknown agent {agent_id}")
        for area, ids in self.raw.get("coverage", {}).items():
            for agent_id in ids:
                if agent_id not in self.agents:
                    errors.append(f"coverage {area} references unknown agent {agent_id}")
        minimum = int(selection.get("min_agents", 1))
        maximum = int(selection.get("max_agents", minimum))
        default = int(selection.get("default_agents", min(maximum, 7)))
        if not 1 <= minimum <= default <= maximum:
            errors.append("selection must satisfy 1 <= min_agents <= default_agents <= max_agents")
        quorum = float(self.raw.get("decision", {}).get("quorum", 0.6))
        if not 0 < quorum <= 1:
            errors.append("decision.quorum must be in (0, 1]")
        return errors

    @property
    def chairman(self) -> Agent:
        return next(agent for agent in self.agents.values() if agent.council == "chair")

    def path(self, key: str, default: str) -> Path:
        return self.root / str(self.raw.get(key, default))
