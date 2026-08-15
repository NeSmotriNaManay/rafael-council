from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rafael_council.config import CouncilConfig
from rafael_council.engine import CouncilEngine
from rafael_council.models import ReviewRequest
from rafael_council.providers import ScriptedProvider


class RecordingProvider(ScriptedProvider):
    def __init__(self) -> None:
        super().__init__()
        self.calls: list[tuple[str, str]] = []
        self.lock = threading.Lock()

    def _record(self, stage: str, agent_id: str) -> None:
        with self.lock:
            self.calls.append((stage, agent_id))

    def independent_review(self, agent, request, workspace):
        self._record("independent", agent.id)
        findings = []
        if agent.id == "product-manager":
            findings = [
                {
                    "area": "product",
                    "problem": "The success metric has no baseline.",
                    "evidence": ["The request states a target but no current value."],
                    "impact": "The team cannot measure improvement.",
                    "risk": "A successful-looking launch may create no value.",
                    "severity": "P2",
                    "recommendation": "Measure the baseline before implementation.",
                    "estimated_effort": "S",
                    "confidence": 0.9,
                    "impact_score": 4,
                    "risk_score": 3,
                    "cost_score": 1,
                    "complexity_score": 1,
                }
            ]
        return {"summary": "Reviewed.", "findings": findings, "missed_opportunities": [], "questions": []}

    def debate(self, agent, request, findings, workspace):
        self._record("debate", agent.id)
        return {"responses": []}

    def vote(self, agent, request, findings, debate, counterarguments, workspace):
        self._record("vote", agent.id)
        return {
            "votes": [
                {
                    "finding_id": finding.id,
                    "decision": "APPROVED",
                    "confidence": 0.8,
                    "rationale": "The recommendation is bounded and testable.",
                    "blocker": False,
                }
                for finding in findings
            ]
        }

    def summarize(self, chairman, dossier, workspace):
        self._record("chairman", chairman.id)
        return {"summary": "Approve baseline measurement.", "contradictions": [], "research_gaps": [], "owner_choices": []}


class EngineTests(unittest.TestCase):
    def test_full_run_persists_all_stages_and_keeps_independent_stage_isolated(self) -> None:
        source = CouncilConfig.load(ROOT)
        with tempfile.TemporaryDirectory() as temp_dir:
            raw = deepcopy(source.raw)
            raw["audit_directory"] = str(Path(temp_dir) / "audits")
            raw["report_directory"] = str(Path(temp_dir) / "reports")
            config = CouncilConfig(source.root, raw, source.agents, source.councils)
            provider = RecordingProvider()
            request = ReviewRequest.from_dict(
                {
                    "title": "Baseline review",
                    "product": "Demo",
                    "objective": "Validate metric",
                    "users": ["operator"],
                    "business_goal": "Reduce handling time",
                    "areas": ["product"],
                    "required_agents": ["product-manager"],
                }
            )
            result = CouncilEngine(config, provider).run(request, ROOT, mode="full")
            run_dir = Path(result["audit_directory"])
            for filename in (
                "01-request.json",
                "01-routing.json",
                "02-independent.json",
                "03-findings.json",
                "04-debate.json",
                "05-counterarguments.json",
                "06-decisions.json",
                "07-implementation-plan.json",
                "08-verification.json",
                "chairman.json",
                "errors.json",
                "report.md",
            ):
                self.assertTrue((run_dir / filename).is_file(), filename)
            decisions = json.loads((run_dir / "06-decisions.json").read_text(encoding="utf-8"))
            self.assertEqual("RAF-PROD-001", decisions["findings"][0]["id"])
            self.assertEqual("APPROVED", decisions["decisions"][0]["decision"])
            first_debate = next(index for index, call in enumerate(provider.calls) if call[0] == "debate")
            independent_calls = [call for call in provider.calls[:first_debate] if call[0] == "independent"]
            self.assertEqual(len(result["selected_agents"]), len(independent_calls))
            self.assertEqual(1, result["task_count"])
            self.assertEqual(0, result["error_count"])


if __name__ == "__main__":
    unittest.main()
