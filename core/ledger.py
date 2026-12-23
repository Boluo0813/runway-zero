"""Runway Zero — Autonomous Compute Ledger & Hard Survival Circuit Breaker.

Tracks every real dollar of compute burned and revenue earned.
Enforces the 30% hard survival reserve: once spendable balance approaches
the reserve floor, non-essential and frontier calls are automatically blocked.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Literal

from core.pricing import get_rate

EventKind = Literal["expense", "revenue", "credit_grant"]


@dataclass
class LedgerEvent:
    timestamp: str
    kind: EventKind
    category: str  # e.g. "llm_inference", "tts_voiceover", "product_sale", "affiliate", "sponsor_credit"
    description: str
    amount_usd: float
    model_id: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    episode: str | None = None


@dataclass
class SurvivalStatus:
    starting_budget_usd: float
    hard_reserve_usd: float
    total_spent_usd: float
    total_revenue_usd: float
    current_balance_usd: float
    spendable_above_reserve_usd: float
    daily_burn_rate_usd: float
    estimated_runway_days: float
    circuit_breaker_state: Literal["GREEN", "YELLOW_CONSERVE", "RED_LOCKDOWN"]
    net_profit_usd: float


class BudgetCircuitBreakerError(RuntimeError):
    """Raised when an operation would breach the 30% hard survival reserve."""


class ComputeLedger:
    def __init__(
        self,
        ledger_path: Path | str,
        starting_budget_usd: float = 100.0,
        reserve_ratio: float = 0.30,
        target_monthly_infra_usd: float = 65.0,
    ) -> None:
        self.ledger_path = Path(ledger_path)
        self.starting_budget_usd = starting_budget_usd
        self.reserve_ratio = reserve_ratio
        self.target_monthly_infra_usd = target_monthly_infra_usd
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.events: List[LedgerEvent] = []
        if self.ledger_path.exists():
            self._load()
        else:
            self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
            self._save()

    def _load(self) -> None:
        raw = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        self.starting_budget_usd = float(raw.get("starting_budget_usd", self.starting_budget_usd))
        self.reserve_ratio = float(raw.get("reserve_ratio", self.reserve_ratio))
        self.target_monthly_infra_usd = float(raw.get("target_monthly_infra_usd", self.target_monthly_infra_usd))
        self.created_at = raw.get("created_at", self.created_at)
        self.events = [LedgerEvent(**e) for e in raw.get("events", [])]

    def _save(self) -> None:
        status = self.status()
        payload = {
            "entity": "RUNWAY ZERO (Autonomous Media & Software Entity)",
            "created_at": self.created_at,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "starting_budget_usd": round(self.starting_budget_usd, 6),
            "reserve_ratio": self.reserve_ratio,
            "target_monthly_infra_usd": self.target_monthly_infra_usd,
            "summary": asdict(status),
            "events": [asdict(e) for e in self.events],
        }
        self.ledger_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    def status(self) -> SurvivalStatus:
        spent = sum(e.amount_usd for e in self.events if e.kind == "expense")
        revenue = sum(e.amount_usd for e in self.events if e.kind in ("revenue", "credit_grant"))
        balance = self.starting_budget_usd + revenue - spent
        reserve_floor = self.starting_budget_usd * self.reserve_ratio
        spendable = max(0.0, balance - reserve_floor)

        # Conservative daily burn estimate: max of actual burn/day or baseline infra ($2.17/day)
        baseline_daily = self.target_monthly_infra_usd / 30.0
        daily_burn = max(baseline_daily, spent)  # Day 1 conservative floor
        runway_days = round(balance / daily_burn, 1) if daily_burn > 0 else 999.0

        if balance <= reserve_floor:
            state: Literal["GREEN", "YELLOW_CONSERVE", "RED_LOCKDOWN"] = "RED_LOCKDOWN"
        elif spendable < (self.starting_budget_usd * 0.25):
            state = "YELLOW_CONSERVE"
        else:
            state = "GREEN"

        return SurvivalStatus(
            starting_budget_usd=round(self.starting_budget_usd, 4),
            hard_reserve_usd=round(reserve_floor, 4),
            total_spent_usd=round(spent, 6),
            total_revenue_usd=round(revenue, 6),
            current_balance_usd=round(balance, 6),
            spendable_above_reserve_usd=round(spendable, 6),
            daily_burn_rate_usd=round(daily_burn, 4),
            estimated_runway_days=runway_days,
            circuit_breaker_state=state,
            net_profit_usd=round(revenue - spent, 6),
        )

    def check_circuit_breaker(self, projected_cost_usd: float, allow_reserve_override: bool = False) -> None:
        st = self.status()
        if not allow_reserve_override and (st.current_balance_usd - projected_cost_usd) < st.hard_reserve_usd:
            raise BudgetCircuitBreakerError(
                f"CIRCUIT BREAKER TRIPPED: cost ${projected_cost_usd:.4f} would drop balance "
                f"(${st.current_balance_usd:.4f}) below 30% survival reserve (${st.hard_reserve_usd:.2f})."
            )

    def record_llm_call(
        self,
        model_id: str,
        input_tokens: int,
        output_tokens: int,
        description: str,
        category: str = "llm_inference",
        episode: str | None = None,
        allow_reserve_override: bool = False,
    ) -> LedgerEvent:
        rate = get_rate(model_id)
        cost = rate.cost_usd(input_tokens, output_tokens)
        self.check_circuit_breaker(cost, allow_reserve_override=allow_reserve_override)
        ev = LedgerEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            kind="expense",
            category=category,
            description=description,
            amount_usd=round(cost, 6),
            model_id=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            episode=episode,
        )
        self.events.append(ev)
        self._save()
        return ev

    def record_expense(
        self,
        amount_usd: float,
        category: str,
        description: str,
        episode: str | None = None,
        allow_reserve_override: bool = False,
    ) -> LedgerEvent:
        self.check_circuit_breaker(amount_usd, allow_reserve_override=allow_reserve_override)
        ev = LedgerEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            kind="expense",
            category=category,
            description=description,
            amount_usd=round(amount_usd, 6),
            episode=episode,
        )
        self.events.append(ev)
        self._save()
        return ev

    def record_revenue(
        self,
        amount_usd: float,
        category: str,
        description: str,
        episode: str | None = None,
        is_credit_grant: bool = False,
    ) -> LedgerEvent:
        ev = LedgerEvent(
            timestamp=datetime.now(timezone.utc).isoformat(),
            kind="credit_grant" if is_credit_grant else "revenue",
            category=category,
            description=description,
            amount_usd=round(amount_usd, 6),
            episode=episode,
        )
        self.events.append(ev)
        self._save()
        return ev
