from __future__ import annotations

from pathlib import Path
from typing import Sequence
import argparse
import json
import sys

from .config import CouncilConfig
from .engine import CouncilEngine
from .models import ReviewRequest
from .providers import CodexProvider
from .routing import AgentRouter


def _load_request(path: str) -> ReviewRequest:
    request_path = Path(path)
    try:
        payload = json.loads(request_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"request file not found: {request_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"request file is not valid JSON: {exc}") from exc
    return ReviewRequest.from_dict(payload)


def _config(root: str | None) -> CouncilConfig:
    return CouncilConfig.load(root) if root else CouncilConfig.discover()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rafael-council", description="Run Rafael Council reviews")
    parser.add_argument("--root", help="Rafael Council repository root")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("validate", help="Validate configuration and required assets")

    roster = subparsers.add_parser("roster", help="List configured specialists")
    roster.add_argument("--json", action="store_true", help="Print machine-readable JSON")

    plan = subparsers.add_parser("plan", help="Route a request without calling a model")
    plan.add_argument("request", help="Path to review request JSON")
    plan.add_argument("--max-agents", type=int, help="Soft panel limit within configured bounds")
    plan.add_argument("--json", action="store_true", help="Print machine-readable JSON")

    run = subparsers.add_parser("run", help="Execute an auditable council review")
    run.add_argument("request", help="Path to review request JSON")
    run.add_argument("--provider", choices=["codex"], default="codex")
    run.add_argument("--mode", choices=["full", "quick"], default="full")
    run.add_argument("--workspace", default=".", help="Product workspace reviewed by agents")
    run.add_argument("--max-agents", type=int, help="Soft panel limit within configured bounds")
    return parser


def _validate_assets(config: CouncilConfig) -> list[str]:
    errors = config.validate()
    prompt_dir = config.path("prompt_directory", "prompts/stages")
    schema_dir = config.path("schema_directory", "templates")
    for name in ("independent", "debate", "counterargument", "vote", "chairman"):
        if not (prompt_dir / f"{name}.md").is_file():
            errors.append(f"missing prompt: {name}.md")
    for name in (
        "agent-review.schema.json",
        "debate.schema.json",
        "counterargument.schema.json",
        "votes.schema.json",
        "chairman.schema.json",
    ):
        path = schema_dir / name
        if not path.is_file():
            errors.append(f"missing schema: {name}")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON schema {name}: {exc}")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        config = _config(args.root)
        if args.command == "validate":
            errors = _validate_assets(config)
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
            voting = sum(1 for agent in config.agents.values() if agent.voting)
            print(f"OK: {voting} specialists, 1 chairman, {len(config.councils)} councils")
            return 0

        if args.command == "roster":
            agents = [
                {
                    "id": agent.id,
                    "name": agent.name,
                    "council": agent.council,
                    "voting": agent.voting,
                    "veto_areas": list(agent.veto_areas),
                }
                for agent in sorted(config.agents.values(), key=lambda item: (item.council, item.id))
            ]
            if args.json:
                print(json.dumps(agents, ensure_ascii=False, indent=2))
            else:
                for agent in agents:
                    suffix = " [chairman]" if not agent["voting"] else ""
                    print(f"{agent['council']:14} {agent['id']:32} {agent['name']}{suffix}")
            return 0

        request = _load_request(args.request)
        if args.command == "plan":
            plan = AgentRouter(config).route(request, max_agents=args.max_agents)
            if args.json:
                print(json.dumps(plan.to_dict(), ensure_ascii=False, indent=2))
            else:
                print(f"Selected {len(plan.selected_ids)} agents:")
                entries = {entry.agent_id: entry for entry in plan.considered}
                for agent_id in plan.selected_ids:
                    print(f"- {agent_id}: {entries[agent_id].reason}")
            return 0

        if args.command == "run":
            provider = CodexProvider(config)
            provider.preflight()
            engine = CouncilEngine(config, provider)
            result = engine.run(
                request,
                Path(args.workspace),
                mode=args.mode,
                max_agents=args.max_agents,
                progress=lambda message: print(message, file=sys.stderr),
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 1
