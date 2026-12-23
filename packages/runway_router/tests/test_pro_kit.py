"""Unit tests for Runway Router Pro Kit v0.2 (Jan 1 2027 failover + alerts)."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from core.ledger import ComputeLedger
from packages.runway_router.pro_kit import DateAwareCostRouter, build_alert_payload


class TestProKitV02(unittest.TestCase):
    def test_auto_failover_dodges_jan1_2027_flash_hike(self) -> None:
        pre = DateAwareCostRouter(as_of=date(2026, 12, 23))
        post_cost = DateAwareCostRouter(as_of=date(2027, 1, 2), prefer_higher_iq_post_hike=False)
        post_iq = DateAwareCostRouter(as_of=date(2027, 1, 2), prefer_higher_iq_post_hike=True)

        prompt = "Draft Python FFmpeg scene script and compare API benchmarks"
        d_pre = pre.route(prompt, estimated_input_tokens=20_000, estimated_output_tokens=5_000)
        d_post_cost = post_cost.route(prompt, estimated_input_tokens=20_000, estimated_output_tokens=5_000)
        d_post_iq = post_iq.route(prompt, estimated_input_tokens=20_000, estimated_output_tokens=5_000)

        self.assertEqual(d_pre.model_id, "gemini-3.8-flash")
        self.assertEqual(d_post_cost.model_id, "gemini-3.5-flash-lite")
        self.assertEqual(d_post_iq.model_id, "gemini-4-hydrogen")
        # Cost-saving failover is actually cheaper than pre-hike 3.8 Flash!
        self.assertLess(d_post_cost.estimated_cost_usd, d_pre.estimated_cost_usd)

    def test_alert_payload_formats_discord_and_slack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = ComputeLedger(Path(tmp) / "l.json", starting_budget_usd=100.0)
            st = ledger.status()
            discord = build_alert_payload(st, "discord")
            slack = build_alert_payload(st, "slack")
            self.assertIn("embeds", discord)
            self.assertIn("GREEN", discord["embeds"][0]["title"])
            self.assertIn("RUNWAY ZERO", slack["text"])


if __name__ == "__main__":
    unittest.main()
