"""Runway Router v0.1 — Zero-Dependency LLM Cost Router & Spend Circuit Breaker.

Shipped as Runway Zero's Day-1 open-source + Pro micro-product.
Routes tasks across Economy / Balanced / Frontier models using deterministic
complexity heuristics, calculates exact savings vs. naive Frontier-only usage,
and enforces hard per-run and monthly spend caps.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Literal, Tuple

from core.pricing import RATE_CARD, ModelRate, get_rate

Tier = Literal["economy", "balanced", "frontier"]

# Default optimal model per tier (updated for Dec 2026 + Jan 2027 price shift awareness)
DEFAULT_TIER_MODELS: Dict[Tier, str] = {
    "economy": "gemini-2.5-flash-lite",   # $0.10 / $0.40 per 1M
    "balanced": "gemini-3.8-flash",       # $0.75 / $3.75 (switches to gemini-4-hydrogen on Jan 1 if preferred)
    "frontier": "gemini-4-carbon",        # $4.00 / $20.00 per 1M
}

HIGH_STAKES_SIGNALS = (
    "financial",
    "unit economics",
    "architecture",
    "security",
    "audit",
    "hook",
    "strategy",
    "negotiate",
    "contract",
    "theorem",
    "proof",
    "root cause",
    "valuation",
    "monetization",
    "viral",
    "retention",
)

MEDIUM_SIGNALS = (
    "refactor",
    "python",
    "typescript",
    "remotion",
    "ffmpeg",
    "script",
    "outline",
    "compare",
    "benchmark",
    "sql",
    "api",
    "test",
    "summary",
    "draft",
)

LOW_SIGNALS = (
    "extract",
    "classify",
    "tag",
    "clean",
    "format",
    "json",
    "csv",
    "translate",
    "subtitle",
    "scrape",
    "dedupe",
    "regex",
    "title case",
)


@dataclass
class RouteDecision:
    tier: Tier
    model_id: str
    complexity_score: float
    reasons: List[str]
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_cost_usd: float
    frontier_baseline_cost_usd: float
    estimated_savings_usd: float
    savings_pct: float
    downgraded_by_budget: bool = False


class CostRouter:
    """Deterministic, zero-overhead task complexity router with hard budget protection."""

    def __init__(
        self,
        tier_models: Dict[Tier, str] | None = None,
        frontier_baseline_model: str = "gpt-6.2-astra",
        use_jan2027_rates: bool = False,
        conserve_mode: bool = False,
    ) -> None:
        self.tier_models = dict(DEFAULT_TIER_MODELS)
        if tier_models:
            self.tier_models.update(tier_models)
        self.frontier_baseline_model = frontier_baseline_model
        self.use_jan2027_rates = use_jan2027_rates
        self.conserve_mode = conserve_mode

    def score_complexity(self, prompt: str, task_type: str | None = None) -> Tuple[float, List[str]]:
        """Score task complexity from 0.0 (trivial) to 1.0 (mission-critical reasoning)."""
        text = f"{task_type or ''} {prompt}".lower()
        score = 0.25
        reasons: List[str] = []

        # Length and structural complexity
        word_count = len(re.findall(r"\w+", text))
        if word_count > 120:
            score += 0.15
            reasons.append(f"long prompt ({word_count} words)")
        elif word_count < 20:
            score -= 0.08
            reasons.append("short prompt")

        if "```" in prompt or "def " in prompt or "class " in prompt:
            score += 0.12
            reasons.append("contains code block")

        # Keyword signals
        high_hits = [k for k in HIGH_STAKES_SIGNALS if k in text]
        med_hits = [k for k in MEDIUM_SIGNALS if k in text]
        low_hits = [k for k in LOW_SIGNALS if k in text]

        if high_hits:
            boost = min(0.45, 0.22 + 0.08 * (len(high_hits) - 1))
            score += boost
            reasons.append(f"high-stakes signals: {', '.join(high_hits[:3])}")
        if med_hits:
            score += min(0.22, 0.10 + 0.04 * (len(med_hits) - 1))
            reasons.append(f"engineering/drafting signals: {', '.join(med_hits[:3])}")
        if low_hits and not high_hits:
            score -= min(0.25, 0.15 + 0.03 * (len(low_hits) - 1))
            reasons.append(f"mechanical/extraction signals: {', '.join(low_hits[:3])}")

        if task_type:
            t = task_type.lower()
            if t in ("scrape", "classify", "extract", "subtitle", "clean"):
                score = min(score, 0.25)
                reasons.append(f"explicit economy task_type={t}")
            elif t in ("hook", "strategy", "audit", "finance"):
                score = max(score, 0.78)
                reasons.append(f"explicit frontier task_type={t}")

        return max(0.0, min(1.0, round(score, 3))), reasons or ["default baseline heuristic"]

    def route(
        self,
        prompt: str,
        estimated_input_tokens: int = 2000,
        estimated_output_tokens: int = 800,
        task_type: str | None = None,
        max_call_cost_usd: float | None = None,
    ) -> RouteDecision:
        score, reasons = self.score_complexity(prompt, task_type=task_type)

        if score >= 0.70:
            tier: Tier = "frontier"
        elif score >= 0.35:
            tier = "balanced"
        else:
            tier = "economy"

        downgraded = False
        # In conserve mode (yellow circuit breaker), cap routine frontier calls to balanced
        if self.conserve_mode and tier == "frontier" and score < 0.88:
            tier = "balanced"
            downgraded = True
            reasons.append("conserve_mode: downgraded frontier -> balanced")

        model_id = self.tier_models[tier]
        rate: ModelRate = get_rate(model_id)
        cost = rate.cost_usd(estimated_input_tokens, estimated_output_tokens, use_jan2027=self.use_jan2027_rates)

        # Hard per-call spend cap enforcement: auto-step down tiers if needed
        if max_call_cost_usd is not None and cost > max_call_cost_usd:
            for fallback_tier in ("balanced", "economy"):
                fb_model = self.tier_models[fallback_tier]
                fb_cost = get_rate(fb_model).cost_usd(
                    estimated_input_tokens, estimated_output_tokens, use_jan2027=self.use_jan2027_rates
                )
                if fb_cost <= max_call_cost_usd or fallback_tier == "economy":
                    tier = fallback_tier
                    model_id = fb_model
                    cost = fb_cost
                    downgraded = True
                    reasons.append(f"max_call_cost_usd (${max_call_cost_usd:.4f}) cap -> stepped down to {tier}")
                    break

        baseline = get_rate(self.frontier_baseline_model).cost_usd(
            estimated_input_tokens, estimated_output_tokens, use_jan2027=self.use_jan2027_rates
        )
        savings = max(0.0, baseline - cost)
        savings_pct = (savings / baseline * 100.0) if baseline > 0 else 0.0

        return RouteDecision(
            tier=tier,
            model_id=model_id,
            complexity_score=score,
            reasons=reasons,
            estimated_input_tokens=estimated_input_tokens,
            estimated_output_tokens=estimated_output_tokens,
            estimated_cost_usd=round(cost, 6),
            frontier_baseline_cost_usd=round(baseline, 6),
            estimated_savings_usd=round(savings, 6),
            savings_pct=round(savings_pct, 2),
            downgraded_by_budget=downgraded,
        )


def benchmark_episode_workflow(use_jan2027: bool = False) -> Dict[str, object]:
    """Simulate a full 10-minute YouTube episode production workload.

    Compares naive Frontier-only execution vs. Runway Router tiered routing.
    """
    router = CostRouter(use_jan2027_rates=use_jan2027)
    workload = [
        ("scrape", "Extract and dedupe 40 Hacker News & arXiv posts into JSON", 45_000, 6_000),
        ("classify", "Classify 40 topics by RPM potential and viewer search intent", 20_000, 3_000),
        ("strategy", "Design viral opening 30-second retention hook & financial thesis", 12_000, 2_500),
        ("draft", "Draft full 1,600-word YouTube script with timestamped visual cues", 18_000, 4_000),
        ("audit", "Fact-check unit economics and financial math against primary sources", 16_000, 2_000),
        ("draft", "Generate Remotion/FFmpeg Python scene code and chart specs", 15_000, 5_000),
        ("subtitle", "Clean SRT timestamps and format 5 Shorts descriptions", 14_000, 3_500),
    ]

    decisions = [
        router.route(prompt, estimated_input_tokens=inp, estimated_output_tokens=out, task_type=tt)
        for tt, prompt, inp, out in workload
    ]
    routed_total = sum(d.estimated_cost_usd for d in decisions)
    frontier_total = sum(d.frontier_baseline_cost_usd for d in decisions)
    saved = frontier_total - routed_total
    pct = (saved / frontier_total * 100.0) if frontier_total else 0.0

    return {
        "pricing_regime": "Jan 2027 (post-hike)" if use_jan2027 else "Dec 2026 (live)",
        "steps": len(decisions),
        "routed_llm_cost_usd": round(routed_total, 4),
        "naive_frontier_cost_usd": round(frontier_total, 4),
        "saved_usd": round(saved, 4),
        "savings_pct": round(pct, 2),
        "breakdown": [
            {
                "tier": d.tier,
                "model": d.model_id,
                "cost_usd": d.estimated_cost_usd,
                "baseline_usd": d.frontier_baseline_cost_usd,
                "savings_pct": d.savings_pct,
            }
            for d in decisions
        ],
    }
