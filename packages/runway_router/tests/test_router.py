"""Unit tests for Runway Zero ComputeLedger and Runway Router v0.1."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from core.ledger import BudgetCircuitBreakerError, ComputeLedger
from packages.runway_router.router import CostRouter, benchmark_episode_workflow


class TestRunwayZeroCore(unittest.TestCase):
    def test_circuit_breaker_protects_30pct_reserve(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger = ComputeLedger(Path(tmp) / "ledger.json", starting_budget_usd=100.0, reserve_ratio=0.30)
            ledger.record_expense(60.0, "compute", "Bulk pipeline run")
            self.assertAlmostEqual(ledger.status().current_balance_usd, 40.0)
            self.assertEqual(ledger.status().circuit_breaker_state, "YELLOW_CONSERVE")

            # Spending $15 would leave $25 < $30 reserve -> MUST TRIP
            with self.assertRaises(BudgetCircuitBreakerError):
                ledger.record_expense(15.0, "compute", "Unsafe frontier burn")

            # Earning revenue unlocks headroom again
            ledger.record_revenue(50.0, "product_sale", "Pro router bundle sales")
            self.assertEqual(ledger.status().circuit_breaker_state, "GREEN")
            ledger.record_expense(15.0, "compute", "Now safely within reserve")
            self.assertAlmostEqual(ledger.status().current_balance_usd, 75.0)

    def test_router_tier_separation_and_savings(self) -> None:
        router = CostRouter()
        low = router.route("Extract and clean JSON subtitle lines", task_type="extract")
        high = router.route(
            "Audit financial unit economics and design viral retention hook strategy",
            task_type="strategy",
        )
        self.assertEqual(low.tier, "economy")
        self.assertEqual(high.tier, "frontier")
        self.assertGreater(low.savings_pct, 95.0)
        self.assertGreater(high.estimated_cost_usd, low.estimated_cost_usd)

    def test_router_per_call_cost_cap_downgrades(self) -> None:
        router = CostRouter()
        capped = router.route(
            "Audit financial valuation strategy",
            estimated_input_tokens=50_000,
            estimated_output_tokens=10_000,
            task_type="strategy",
            max_call_cost_usd=0.05,
        )
        self.assertTrue(capped.downgraded_by_budget)
        self.assertEqual(capped.tier, "economy")

    def test_episode_benchmark_cuts_cost_over_80pct(self) -> None:
        dec_report = benchmark_episode_workflow(use_jan2027=False)
        jan_report = benchmark_episode_workflow(use_jan2027=True)
        self.assertGreater(dec_report["savings_pct"], 80.0)
        self.assertLess(dec_report["routed_llm_cost_usd"], 0.40)
        self.assertGreater(jan_report["routed_llm_cost_usd"], dec_report["routed_llm_cost_usd"])


if __name__ == "__main__":
    unittest.main()
