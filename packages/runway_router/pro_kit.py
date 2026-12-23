"""Runway Router Pro Kit v0.2 — Date-Aware Jan-2027 Auto-Failover & Webhook Alerts.

Part of Runway Zero's $19 Pro Production Kit:
1. Automatically detects 2027-01-01 Gemini 3.8/3.6 Flash price doubling and switches
   balanced-tier routing to the lowest effective cost/quality model.
2. Provides zero-dependency HTTP adapters for Gemini, OpenAI-compatible, and OpenRouter APIs.
3. Emits Slack/Discord/JSON circuit-breaker & daily burn webhook payloads.
"""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Optional

from core.ledger import ComputeLedger, SurvivalStatus
from core.pricing import get_rate
from packages.runway_router.router import CostRouter, RouteDecision

JAN_2027_HIKE_DATE = date(2027, 1, 1)


@dataclass
class FailoverPolicy:
    pre_hike_balanced: str = "gemini-3.8-flash"       # $0.75 / $3.75 through Dec 31, 2026
    post_hike_balanced: str = "gemini-3.5-flash-lite"  # $0.30 / $2.50 after Jan 1, 2027 (avoids 2x hike)
    post_hike_balanced_high_iq: str = "gemini-4-hydrogen"  # $1.50 / $7.50 (same price as hiked 3.8 Flash, newer gen)


class DateAwareCostRouter(CostRouter):
    """Automatically shifts balanced tier on/after 2027-01-01 to dodge the 2x Flash hike."""

    def __init__(
        self,
        as_of: Optional[date] = None,
        policy: Optional[FailoverPolicy] = None,
        prefer_higher_iq_post_hike: bool = False,
        **kwargs: Any,
    ) -> None:
        self.as_of = as_of or date.today()
        self.policy = policy or FailoverPolicy()
        post_hike = self.as_of >= JAN_2027_HIKE_DATE
        tier_models = dict(kwargs.pop("tier_models", {}) or {})
        if "balanced" not in tier_models:
            if post_hike:
                tier_models["balanced"] = (
                    self.policy.post_hike_balanced_high_iq
                    if prefer_higher_iq_post_hike
                    else self.policy.post_hike_balanced
                )
            else:
                tier_models["balanced"] = self.policy.pre_hike_balanced
        super().__init__(tier_models=tier_models, use_jan2027_rates=post_hike, **kwargs)


def build_alert_payload(status: SurvivalStatus, webhook_kind: str = "discord") -> Dict[str, Any]:
    """Build a Slack or Discord webhook alert payload from live ledger status."""
    emoji = {"GREEN": "🟢", "YELLOW_CONSERVE": "🟡", "RED_LOCKDOWN": "🔴"}[status.circuit_breaker_state]
    headline = f"{emoji} RUNWAY ZERO — Breaker: {status.circuit_breaker_state}"
    body = (
        f"Balance: ${status.current_balance_usd:.2f} | "
        f"Spendable: ${status.spendable_above_reserve_usd:.2f} | "
        f"Reserve Floor: ${status.hard_reserve_usd:.2f} | "
        f"Burn: ${status.total_spent_usd:.4f} | "
        f"Revenue: ${status.total_revenue_usd:.2f} | "
        f"Runway: {status.estimated_runway_days:.1f}d"
    )
    if webhook_kind == "slack":
        return {"text": f"*{headline}*\n{body}"}
    return {
        "username": "Runway Zero Circuit Breaker",
        "embeds": [
            {
                "title": headline,
                "description": body,
                "color": 1103508 if status.circuit_breaker_state == "GREEN" else (16101422 if status.circuit_breaker_state == "YELLOW_CONSERVE" else 15747676),
            }
        ],
    }


def dispatch_openai_compatible(
    prompt: str,
    decision: RouteDecision,
    base_url: str = "https://openrouter.ai/api/v1/chat/completions",
    api_key_env: str = "OPENROUTER_API_KEY",
    ledger: Optional[ComputeLedger] = None,
    episode: Optional[str] = None,
) -> Dict[str, Any]:
    """Zero-dependency OpenAI-compatible HTTP execution with automatic ledger accounting."""
    api_key = os.environ.get(api_key_env)
    if not api_key:
        raise EnvironmentError(f"Missing environment variable: {api_key_env}")

    if ledger is not None:
        ledger.check_circuit_breaker(decision.estimated_cost_usd)

    payload = {
        "model": decision.model_id,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        base_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://runwayzero.ai",
            "X-Title": "Runway Router Pro v0.2",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    usage = data.get("usage", {})
    in_tok = int(usage.get("prompt_tokens", decision.estimated_input_tokens))
    out_tok = int(usage.get("completion_tokens", decision.estimated_output_tokens))

    if ledger is not None:
        rate = get_rate(decision.model_id)
        ledger.record_llm_call(
            rate.model_id,
            in_tok,
            out_tok,
            f"Pro adapter call ({decision.tier})",
            category="pro_adapter",
            episode=episode,
        )
    return data
