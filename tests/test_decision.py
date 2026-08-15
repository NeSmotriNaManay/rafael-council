from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rafael_council.config import CouncilConfig
from rafael_council.decision import DecisionEngine
from rafael_council.models import Finding, Vote


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = CouncilConfig.load(ROOT)
        cls.panel = [
            cls.config.agents["application-security"],
            cls.config.agents["product-manager"],
            cls.config.agents["devils-advocate"],
        ]

    @staticmethod
    def finding(area: str = "security", severity: str = "P1", evidence: list[str] | None = None) -> Finding:
        return Finding(
            id="RAF-SEC-001",
            product="Demo",
            area=area,
            agent="application-security",
            problem="Authorization is not enforced server-side.",
            evidence=evidence if evidence is not None else ["src/api.py:42 trusts a client role"],
            impact="A user can access another tenant.",
            risk="Cross-tenant data disclosure.",
            severity=severity,
            recommendation="Enforce tenant authorization in the service layer.",
            estimated_effort="M",
            confidence=0.9,
        )

    def test_valid_security_veto_rejects(self) -> None:
        votes = [
            Vote("RAF-SEC-001", "application-security", "REJECTED", 0.9, "Exploit is evidenced.", True),
            Vote("RAF-SEC-001", "product-manager", "APPROVED", 0.8, "Business value is high."),
            Vote("RAF-SEC-001", "devils-advocate", "APPROVED", 0.7, "Can be fixed later."),
        ]
        record = DecisionEngine().decide(self.finding(), votes, self.panel)
        self.assertEqual("REJECTED", record.decision)
        self.assertEqual(["application-security"], record.valid_vetoes)

    def test_invalid_veto_is_recorded_but_does_not_block(self) -> None:
        votes = [
            Vote("RAF-SEC-001", "application-security", "REJECTED", 0.4, "Preference only.", True),
            Vote("RAF-SEC-001", "product-manager", "APPROVED", 0.9, "Evidence supports release."),
            Vote("RAF-SEC-001", "devils-advocate", "APPROVED", 0.8, "Risk is bounded."),
        ]
        record = DecisionEngine().decide(
            self.finding(area="ux", severity="P3"), votes, self.panel
        )
        self.assertEqual("APPROVED", record.decision)
        self.assertEqual(["application-security"], record.invalid_vetoes)

    def test_missing_quorum_requires_research(self) -> None:
        votes = [Vote("RAF-SEC-001", "product-manager", "APPROVED", 1.0, "Looks good.")]
        record = DecisionEngine(quorum=0.6).decide(self.finding(), votes, self.panel)
        self.assertFalse(record.quorum_met)
        self.assertEqual("NEEDS_RESEARCH", record.decision)


if __name__ == "__main__":
    unittest.main()
