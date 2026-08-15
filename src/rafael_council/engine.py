from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable
import re

from .config import CouncilConfig
from .decision import DecisionEngine
from .models import Agent, Finding, ReviewRequest, Vote, safe_context_paths
from .providers import CouncilProvider
from .report import build_report
from .routing import AgentRouter
from .storage import RunStore


ProgressCallback = Callable[[str], None]


AREA_CODES = {
    "security": "SEC",
    "authentication": "AUTH",
    "authorization": "AUTHZ",
    "privacy": "PRIV",
    "personal-data": "PRIV",
    "ux": "UX",
    "ui": "UI",
    "product": "PROD",
    "business": "BIZ",
    "qa": "QA",
    "testing": "QA",
    "architecture": "ARCH",
    "engineering": "ENG",
    "frontend": "FE",
    "backend": "BE",
    "database": "DB",
    "integration": "INT",
    "data": "DATA",
    "ai": "AI",
    "llm": "AI",
    "telegram": "TG",
    "operations": "OPS",
    "cost": "COST",
    "legal": "LEGAL",
    "compliance": "LEGAL",
    "accessibility": "A11Y",
    "performance": "PERF",
    "innovation": "INNO",
}


def area_code(area: str) -> str:
    if area in AREA_CODES:
        return AREA_CODES[area]
    compact = re.sub(r"[^A-Z0-9]", "", area.upper())
    return (compact[:6] or "GEN")


class CouncilEngine:
    def __init__(self, config: CouncilConfig, provider: CouncilProvider) -> None:
        self.config = config
        self.provider = provider
        self.router = AgentRouter(config)
        decision = config.raw.get("decision", {})
        self.decision_engine = DecisionEngine(
            quorum=float(decision.get("quorum", 0.60)),
            veto_severities=tuple(str(item) for item in decision.get("veto_severities", ["P0", "P1"])),
        )
        self.max_parallel = int(config.raw.get("provider", {}).get("codex", {}).get("max_parallel", 4))

    def _parallel(
        self,
        agents: list[Agent],
        fn: Callable[[Agent], dict[str, Any]],
    ) -> tuple[dict[str, dict[str, Any]], list[dict[str, str]]]:
        results: dict[str, dict[str, Any]] = {}
        errors: list[dict[str, str]] = []
        with ThreadPoolExecutor(max_workers=max(1, min(self.max_parallel, len(agents) or 1))) as pool:
            pending = {pool.submit(fn, agent): agent for agent in agents}
            for future in as_completed(pending):
                agent = pending[future]
                try:
                    value = future.result()
                    if not isinstance(value, dict):
                        raise ValueError("provider result must be an object")
                    results[agent.id] = value
                except Exception as exc:  # keep the audit alive when one worker fails
                    errors.append({"agent_id": agent.id, "error": str(exc)})
        return results, errors

    def run(
        self,
        request: ReviewRequest,
        workspace: Path,
        mode: str = "full",
        max_agents: int | None = None,
        progress: ProgressCallback | None = None,
    ) -> dict[str, Any]:
        if mode not in {"full", "quick"}:
            raise ValueError("mode must be 'full' or 'quick'")
        workspace = workspace.resolve()
        if not workspace.is_dir():
            raise ValueError(f"workspace is not a directory: {workspace}")
        context_paths = safe_context_paths(workspace, request.context_paths)
        plan = self.router.route(request, max_agents=max_agents)
        panel = self.router.selected_agents(plan)
        store = RunStore(
            self.config.path("audit_directory", "audits"),
            self.config.path("report_directory", "reports"),
        )
        errors: list[dict[str, str]] = []

        def emit(message: str) -> None:
            if progress:
                progress(message)

        emit(f"{store.run_id}: Stage 1/8 context")
        store.write_json("01-request.json", request.to_dict())
        store.write_json(
            "01-context.json",
            {"workspace": str(workspace), "context_paths": context_paths, "mode": mode},
        )
        store.write_json("01-routing.json", plan.to_dict())

        emit(f"{store.run_id}: Stage 2/8 independent review ({len(panel)} agents)")
        independent, stage_errors = self._parallel(
            panel, lambda agent: self.provider.independent_review(agent, request, workspace)
        )
        errors.extend({"stage": "independent", **item} for item in stage_errors)
        store.write_json("02-independent.json", independent)

        emit(f"{store.run_id}: Stage 3/8 normalize findings")
        findings: list[Finding] = []
        invalid_findings: list[dict[str, str]] = []
        opportunities: list[dict[str, str]] = []
        research_questions: list[dict[str, str]] = []
        counters: defaultdict[str, int] = defaultdict(int)
        for agent in panel:
            payload = independent.get(agent.id, {})
            for opportunity in payload.get("missed_opportunities", []):
                if str(opportunity).strip():
                    opportunities.append({"agent_id": agent.id, "opportunity": str(opportunity).strip()})
            for question in payload.get("questions", []):
                if str(question).strip():
                    research_questions.append({"agent_id": agent.id, "question": str(question).strip()})
            raw_findings = payload.get("findings", [])
            if not isinstance(raw_findings, list):
                invalid_findings.append({"agent_id": agent.id, "error": "findings must be an array"})
                continue
            for index, raw in enumerate(raw_findings):
                try:
                    if not isinstance(raw, dict):
                        raise ValueError("finding must be an object")
                    code = area_code(str(raw.get("area", "general")).strip().lower())
                    counters[code] += 1
                    finding_id = f"RAF-{code}-{counters[code]:03d}"
                    findings.append(Finding.from_payload(finding_id, request.product, agent.id, raw))
                except Exception as exc:
                    invalid_findings.append({"agent_id": agent.id, "index": str(index), "error": str(exc)})
        store.write_json(
            "03-findings.json",
            {
                "findings": [item.to_dict() for item in findings],
                "invalid": invalid_findings,
                "missed_opportunities": opportunities,
                "research_questions": research_questions,
            },
        )

        debate_records: dict[str, dict[str, Any]] = {}
        counter_records: dict[str, dict[str, Any]] = {}
        if mode == "full" and findings:
            emit(f"{store.run_id}: Stage 4/8 debate")
            debate_records, stage_errors = self._parallel(
                panel, lambda agent: self.provider.debate(agent, request, findings, workspace)
            )
            errors.extend({"stage": "debate", **item} for item in stage_errors)
            store.write_json("04-debate.json", debate_records)

            emit(f"{store.run_id}: Stage 5/8 counterargument")
            challenges_by_author: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
            finding_by_id = {finding.id: finding for finding in findings}
            for reviewer_id, payload in debate_records.items():
                for response in payload.get("responses", []):
                    if not isinstance(response, dict):
                        continue
                    finding = finding_by_id.get(str(response.get("finding_id", "")))
                    if finding and response.get("position") in {"CHALLENGE", "ALTERNATIVE"}:
                        challenges_by_author[finding.agent].append({"reviewer": reviewer_id, **response})
            challenged_agents = [agent for agent in panel if challenges_by_author.get(agent.id)]
            authored = defaultdict(list)
            for finding in findings:
                authored[finding.agent].append(finding)
            counter_records, stage_errors = self._parallel(
                challenged_agents,
                lambda agent: self.provider.counterargument(
                    agent,
                    request,
                    authored[agent.id],
                    challenges_by_author[agent.id],
                    workspace,
                ),
            )
            errors.extend({"stage": "counterargument", **item} for item in stage_errors)
            store.write_json("05-counterarguments.json", counter_records)
        else:
            store.write_json("04-debate.json", {"skipped": True, "reason": f"mode={mode} or no findings"})
            store.write_json("05-counterarguments.json", {"skipped": True, "reason": f"mode={mode} or no findings"})

        emit(f"{store.run_id}: Stage 6/8 decision")
        debate_flat = [{"agent_id": key, **value} for key, value in debate_records.items()]
        counter_flat = [{"agent_id": key, **value} for key, value in counter_records.items()]
        vote_payloads: dict[str, dict[str, Any]] = {}
        votes: list[Vote] = []
        if findings:
            vote_payloads, stage_errors = self._parallel(
                panel,
                lambda agent: self.provider.vote(
                    agent, request, findings, debate_flat, counter_flat, workspace
                ),
            )
            errors.extend({"stage": "vote", **item} for item in stage_errors)
            valid_ids = {finding.id for finding in findings}
            for agent in panel:
                for raw in vote_payloads.get(agent.id, {}).get("votes", []):
                    try:
                        vote = Vote.from_payload(agent.id, raw)
                        if vote.finding_id not in valid_ids:
                            raise ValueError(f"vote references unknown finding {vote.finding_id}")
                        votes.append(vote)
                    except Exception as exc:
                        errors.append({"stage": "vote-validation", "agent_id": agent.id, "error": str(exc)})
        decisions = [self.decision_engine.decide(finding, votes, panel) for finding in findings]
        decisions_by_id = {item.finding_id: item for item in decisions}
        for finding in findings:
            finding.council_votes = [vote.to_dict() for vote in votes if vote.finding_id == finding.id]
            record = decisions_by_id[finding.id]
            finding.decision = record.decision
            finding.status = "DECIDED"
        store.write_json(
            "06-decisions.json",
            {
                "raw_votes": vote_payloads,
                "decisions": [item.to_dict() for item in decisions],
                "findings": [item.to_dict() for item in findings],
            },
        )

        emit(f"{store.run_id}: Stage 7/8 implementation plan")
        agent_map = self.config.agents
        tasks: list[dict[str, Any]] = []
        for finding in findings:
            record = decisions_by_id[finding.id]
            if record.decision not in {"APPROVED", "EXPERIMENT"}:
                continue
            tasks.append(
                {
                    "id": f"TASK-{len(tasks) + 1:03d}",
                    "source_finding": finding.id,
                    "owner_council": agent_map[finding.agent].council,
                    "action": finding.recommendation,
                    "estimated_effort": finding.estimated_effort,
                    "acceptance_evidence": f"Reproduce evidence for {finding.id} and show the stated risk is removed or bounded.",
                    "decision": record.decision,
                    "priority_score": record.priority_score,
                }
            )
        tasks.sort(key=lambda item: (-item["priority_score"], item["id"]))
        store.write_json("07-implementation-plan.json", {"tasks": tasks})

        emit(f"{store.run_id}: Stage 8/8 verification contract")
        verification = {
            "run_id": store.run_id,
            "status": "PENDING_IMPLEMENTATION",
            "checks": [
                {
                    "finding_id": finding.id,
                    "required_reviewers": sorted(
                        {
                            finding.agent,
                            *decisions_by_id[finding.id].valid_vetoes,
                        }
                    ),
                    "required_evidence": f"Implementation diff plus direct verification evidence for {finding.problem}",
                }
                for finding in findings
                if decisions_by_id[finding.id].decision in {"APPROVED", "EXPERIMENT"}
            ],
        }
        store.write_json("08-verification.json", verification)

        dossier = {
            "request": request.to_dict(),
            "routing": plan.to_dict(),
            "findings": [item.to_dict() for item in findings],
            "decisions": [item.to_dict() for item in decisions],
            "implementation_tasks": tasks,
            "missed_opportunities": opportunities,
            "research_questions": research_questions,
            "errors": errors,
        }
        try:
            chairman = self.provider.summarize(self.config.chairman, dossier, workspace)
        except Exception as exc:
            errors.append({"stage": "chairman", "agent_id": self.config.chairman.id, "error": str(exc)})
            chairman = {
                "summary": "Chairman synthesis failed; structured artifacts remain canonical.",
                "contradictions": [],
                "research_gaps": [],
                "owner_choices": [],
            }
        store.write_json("chairman.json", chairman)
        store.write_json("errors.json", errors)
        report = build_report(
            store.run_id,
            request,
            plan,
            findings,
            decisions,
            tasks,
            opportunities,
            research_questions,
            str(chairman.get("summary", "")),
        )
        audit_report, report_path = store.write_report(report)
        emit(f"{store.run_id}: complete")
        return {
            "run_id": store.run_id,
            "audit_directory": str(store.run_dir),
            "audit_report": str(audit_report),
            "report": str(report_path),
            "selected_agents": list(plan.selected_ids),
            "finding_count": len(findings),
            "task_count": len(tasks),
            "error_count": len(errors),
        }
