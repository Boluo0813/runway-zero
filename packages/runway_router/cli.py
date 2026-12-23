"""CLI entrypoint for Runway Router v0.1."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running directly from repo root
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from packages.runway_router.router import CostRouter, benchmark_episode_workflow


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="runway-router",
        description="Runway Router v0.1 — Deterministic LLM Cost Router & Spend Circuit Breaker",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_route = sub.add_parser("route", help="Route a single prompt and estimate cost savings")
    p_route.add_argument("prompt", help="Prompt text or task description")
    p_route.add_argument("--task-type", default=None, help="Optional task hint (scrape/draft/hook/audit)")
    p_route.add_argument("--in-tokens", type=int, default=4000)
    p_route.add_argument("--out-tokens", type=int, default=1200)
    p_route.add_argument("--max-cost", type=float, default=None, help="Hard per-call USD cap")
    p_route.add_argument("--conserve", action="store_true", help="Enable yellow circuit-breaker conserve mode")
    p_route.add_argument("--jan2027", action="store_true", help="Simulate Jan 1, 2027 rate hike")

    p_bench = sub.add_parser("bench", help="Benchmark full YouTube episode LLM workflow savings")
    p_bench.add_argument("--jan2027", action="store_true", help="Simulate Jan 1, 2027 rate hike")

    args = parser.parse_args(argv)
    if args.cmd == "route":
        router = CostRouter(use_jan2027_rates=args.jan2027, conserve_mode=args.conserve)
        dec = router.route(
            args.prompt,
            estimated_input_tokens=args.in_tokens,
            estimated_output_tokens=args.out_tokens,
            task_type=args.task_type,
            max_call_cost_usd=args.max_cost,
        )
        print(json.dumps(dec.__dict__, indent=2))
        return 0

    if args.cmd == "bench":
        report = benchmark_episode_workflow(use_jan2027=args.jan2027)
        print(json.dumps(report, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
