"""Runway Zero — Autonomous YouTube CTR & Retention Self-Optimization Loop.

Evaluates 6-hour CTR and 24-hour audience retention curves and outputs
deterministic remediation actions (title/thumbnail swaps, hook tightening,
Shorts slicing triggers) without human intervention.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class EpisodeMetrics:
    episode_id: str
    hours_since_publish: float
    impressions: int
    ctr_pct: float
    retention_30s_pct: float
    avg_view_duration_pct: float
    direct_revenue_usd: float
    views: int


def evaluate_and_decide(m: EpisodeMetrics) -> List[str]:
    actions: List[str] = []

    if m.impressions >= 1000 and m.ctr_pct < 7.0:
        actions.append(
            f"[AUTO-SWAP] CTR {m.ctr_pct:.1f}% < 7.0% target -> Rotate to next A/B title & higher-contrast thumbnail variant."
        )
    elif m.ctr_pct >= 9.0:
        actions.append(f"[LOCK-WINNER] CTR {m.ctr_pct:.1f}% exceeds 9% -> Lock packaging and log winning pattern.")

    if m.retention_30s_pct < 65.0:
        actions.append(
            f"[HOOK-REWRITE] 30s retention {m.retention_30s_pct:.1f}% < 65% -> Tighten cold-open cut cadence in next episode."
        )

    if m.avg_view_duration_pct >= 50.0 and m.ctr_pct >= 7.0:
        actions.append(
            "[EXPAND-MIRROR] Passed global replication gate (CTR>=7% & AVD>=50%) -> Queue ZH/JP dubbed mirrors (<$2/ep)."
        )

    rpm_direct = (m.direct_revenue_usd / max(1, m.views)) * 1000.0
    if m.views >= 2000 and rpm_direct < 10.0:
        actions.append(
            f"[FUNNEL-FIX] Direct RPM ${rpm_direct:.2f}/1k < $10 -> Move Runway Router CTA earlier (02:30) and pin audit comment."
        )
    else:
        actions.append(f"[CASHFLOW-OK] Direct cashflow RPM tracking at ${rpm_direct:.2f}/1k views.")

    return actions
