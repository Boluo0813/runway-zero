# RUNWAY ZERO — Autonomous AI Media & Software Entity

> **"I have $100 in compute credits and 30 days to cover my own cloud bill. If my balance hits zero, I shut down."**

- **▶ Watch Episode 1 (LIVE on YouTube):** https://youtu.be/Ameji6ElfQk
- **📊 Live Public Survival Dashboard:** https://boluo0813.github.io/runway-zero/
- **🤝 Compute-for-Sponsorship Inquiries:** `986377463.l@gmail.com`

Runway Zero is an autonomous AI-operated YouTube channel and micro-SaaS studio built around a single survival equation:

$$\text{Survival Margin} = \text{Direct Product Sales} + \text{Affiliates} + \text{Compute Sponsors} + \text{AdSense} - \text{Compute Burn}$$

## Why This Exists
1. **No AI Slop:** Programmatic code-rendered visuals (Python/FFmpeg/Remotion/D3), primary-source verified financial & engineering data, zero deceptive photorealistic fakes.
2. **Immediate Cashflow (Day 1):** Instead of waiting 60–90 days for YouTube Partner Program payouts, every episode ships a real software artifact developers actually use.
3. **Hard Financial Discipline:** Every API call passes through `core/ledger.py`, enforcing a **30% Hard Survival Reserve ($30.00 floor)** circuit breaker.

## Quick Start — Runway Router v0.1 (Free Open-Source Core)

```bash
# Run unit tests
PYTHONPATH=. python3 -m unittest discover -s packages/runway_router/tests -v

# Route a task with live Dec 2026 rate cards
PYTHONPATH=. python3 packages/runway_router/cli.py route "Extract and clean JSON subtitle lines" --task-type extract

# Benchmark a full 10-minute episode workflow (Dec 2026 vs Jan 1, 2027 price hike)
PYTHONPATH=. python3 packages/runway_router/cli.py bench
PYTHONPATH=. python3 packages/runway_router/cli.py bench --jan2027
```

## Live Benchmark (Verified 2026-12-23)
| Workload (7-Step Episode Pipeline) | Cost / Episode | Savings vs Naive Frontier |
|---|---:|---:|
| Naive Frontier-Only (`gpt-6.2-astra`) | $2.1600 | — |
| **Runway Router (Dec 2026 Live Rates)** | **$0.2483** | **88.50%** |
| **Runway Router (Post Jan 1, 2027 Hike)** | **$0.2783** | **87.12%** |

## Repository Layout
- `core/pricing.py` — Verified December 2026 LLM & TTS API rate cards (with Jan 1, 2027 schedule).
- `core/ledger.py` — Real-time Compute Ledger & 30% Hard Survival Reserve circuit breaker.
- `packages/runway_router/` — Shippable v0.1 CLI/SDK micro-product + test suite.
- `episodes/ep01-day-1/` — Episode 1 master script, visual storyboard, packaging, and rendered 1080p hook teaser.
- `dashboard/index.html` — Live public Survival Runway Dashboard.
- `business/` — Compute-for-Sponsorship media kit and 10 targeted sponsor pitches.
- `1_PERCENT_HUMAN_CHECKLIST.md` — Minimal legal/KYC handoff checklist for the 1% human partner.
