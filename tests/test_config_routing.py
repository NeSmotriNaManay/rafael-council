from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rafael_council.config import CouncilConfig
from rafael_council.models import ReviewRequest
from rafael_council.routing import AgentRouter


class ConfigRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = CouncilConfig.load(ROOT)

    def test_catalog_is_complete_and_chair_is_neutral(self) -> None:
        self.assertEqual(39, len(self.config.agents))
        self.assertEqual(38, sum(1 for agent in self.config.agents.values() if agent.voting))
        self.assertFalse(self.config.chairman.voting)
        self.assertEqual([], self.config.validate())

    def test_router_applies_gates_and_area_coverage_beyond_soft_limit(self) -> None:
        request = ReviewRequest.from_dict(
            {
                "title": "Cross-functional review",
                "product": "Demo",
                "objective": "Validate concept",
                "users": ["operator"],
                "business_goal": "Reduce handling time",
                "areas": ["product", "telegram", "architecture", "security", "data", "qa", "cost"],
            }
        )
        plan = AgentRouter(self.config).route(request, max_agents=5)
        selected = set(plan.selected_ids)
        self.assertTrue(
            {
                "application-security",
                "iam-specialist",
                "software-architect",
                "telegram-bot-architect",
                "telegram-miniapps-specialist",
                "devils-advocate",
                "simplicity-advocate",
            }.issubset(selected)
        )
        for area in request.areas:
            self.assertTrue(
                any(area in self.config.agents[agent_id].tags for agent_id in selected),
                f"missing selected coverage for {area}",
            )
        self.assertGreater(len(selected), 5, "hard coverage must be able to exceed a soft budget")

    def test_unknown_required_agent_is_rejected(self) -> None:
        request = ReviewRequest.from_dict(
            {
                "title": "Review",
                "product": "Demo",
                "objective": "Validate",
                "users": [],
                "business_goal": "Learn",
                "areas": ["product"],
                "required_agents": ["does-not-exist"],
            }
        )
        with self.assertRaisesRegex(ValueError, "unknown required agent"):
            AgentRouter(self.config).route(request)


if __name__ == "__main__":
    unittest.main()
