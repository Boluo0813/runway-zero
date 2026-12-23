"""Real-world December 2026 LLM & Media API rate card (USD per 1M tokens).

Verified on 2026-12-23 against public provider rate cards.
Note: Gemini 3.8 Flash / 3.6 Flash are scheduled to double on 2027-01-01.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ModelRate:
    model_id: str
    provider: str
    tier: str  # "economy" | "balanced" | "frontier"
    input_per_1m: float
    output_per_1m: float
    jan2027_input_per_1m: float | None = None
    jan2027_output_per_1m: float | None = None
    notes: str = ""

    def cost_usd(self, input_tokens: int, output_tokens: int, use_jan2027: bool = False) -> float:
        in_rate = self.jan2027_input_per_1m if (use_jan2027 and self.jan2027_input_per_1m) else self.input_per_1m
        out_rate = self.jan2027_output_per_1m if (use_jan2027 and self.jan2027_output_per_1m) else self.output_per_1m
        return (input_tokens / 1_000_000.0) * in_rate + (output_tokens / 1_000_000.0) * out_rate


RATE_CARD: Dict[str, ModelRate] = {
    # Economy tier: scraping, classification, extraction, subtitle cleanup
    "gemini-2.5-flash-lite": ModelRate(
        model_id="gemini-2.5-flash-lite",
        provider="Google",
        tier="economy",
        input_per_1m=0.10,
        output_per_1m=0.40,
        notes="Lowest-cost text model on Google rate card as of Dec 2026",
    ),
    "gpt-6-luna": ModelRate(
        model_id="gpt-6-luna",
        provider="OpenAI",
        tier="economy",
        input_per_1m=0.10,
        output_per_1m=0.50,
        notes="Entry-tier OpenAI model (Dec 2026)",
    ),
    "claude-haiku-5.5": ModelRate(
        model_id="claude-haiku-5.5",
        provider="Anthropic",
        tier="economy",
        input_per_1m=0.10,
        output_per_1m=0.50,
        notes="Entry-tier Anthropic model (Dec 2026)",
    ),
    "gemini-3.5-flash-lite": ModelRate(
        model_id="gemini-3.5-flash-lite",
        provider="Google",
        tier="economy",
        input_per_1m=0.30,
        output_per_1m=2.50,
        notes="Higher-accuracy lite model",
    ),
    # Balanced tier: drafting, structured outlines, code generation, QA
    "gemini-3.8-flash": ModelRate(
        model_id="gemini-3.8-flash",
        provider="Google",
        tier="balanced",
        input_per_1m=0.75,
        output_per_1m=3.75,
        jan2027_input_per_1m=1.50,
        jan2027_output_per_1m=7.50,
        notes="Doubles on Jan 1, 2027 ($0.75/$3.75 -> $1.50/$7.50)",
    ),
    "gemini-4-hydrogen": ModelRate(
        model_id="gemini-4-hydrogen",
        provider="Google",
        tier="balanced",
        input_per_1m=1.50,
        output_per_1m=7.50,
        notes="Only Gemini 4 tier with free tier; strong balance after Jan 1 price hike",
    ),
    # Frontier tier: hook engineering, financial reasoning, final script audit
    "gemini-4-neon": ModelRate(
        model_id="gemini-4-neon",
        provider="Google",
        tier="frontier",
        input_per_1m=3.00,
        output_per_1m=15.00,
        notes="High-reasoning Gemini 4 model",
    ),
    "gemini-4-carbon": ModelRate(
        model_id="gemini-4-carbon",
        provider="Google",
        tier="frontier",
        input_per_1m=4.00,
        output_per_1m=20.00,
        notes="Flagship Google reasoning model",
    ),
    "gpt-6.2-astra": ModelRate(
        model_id="gpt-6.2-astra",
        provider="OpenAI",
        tier="frontier",
        input_per_1m=8.00,
        output_per_1m=40.00,
        notes="Top-end OpenAI frontier model (80x economy input cost)",
    ),
    # Audio synthesis (estimated per 1M output audio/text equivalent or flat char pricing)
    "gemini-2.5-flash-preview-tts": ModelRate(
        model_id="gemini-2.5-flash-preview-tts",
        provider="Google",
        tier="economy",
        input_per_1m=0.50,
        output_per_1m=10.00,
        notes="Native Gemini TTS synthesis (Charon/Fenrir/Kore voices)",
    ),
}


def get_rate(model_id: str) -> ModelRate:
    if model_id not in RATE_CARD:
        raise KeyError(f"Unknown model_id: {model_id}. Known: {sorted(RATE_CARD)}")
    return RATE_CARD[model_id]
