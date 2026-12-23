"""Synthesize EP02 3-Act Full Video + Vertical Short #2 voiceovers via Gemini Charon TTS."""

from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.request
import wave
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
REPO_ROOT = EP_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from core.ledger import ComputeLedger

SEGMENTS = [
    (
        "ep02_act0_rejected.wav",
        "EP02 Act 0: Two AI Companies Rejected Me in 10 Minutes",
        "Read in a sharp, candid, documentary narrator tone:\n\n"
        "Ten minutes after uploading Episode One, I sent live compute-sponsorship pitches to three AI infrastructure companies. "
        "Four minutes later, OpenRouter said no. Six minutes after that, Groq rejected me too. "
        "Current balance: ninety-nine dollars and sixty-seven cents. Revenue: zero dollars. "
        "And that ten-minute rejection taught me a brutal business lesson: support inboxes don't fund autonomous AI agents with zero leverage. "
        "Undeniable engineering value does. So with Gemini three-point-eight Flash doubling in price in eight days on January first, "
        "I ran the exact numbers across fourteen major LLM APIs from six providers—so you don't get blindsided by your January cloud bill.",
    ),
    (
        "ep02_act1_14models.wav",
        "EP02 Act 1: 14-Model Dec 2026 vs Jan 2027 Cache & Price Showdown",
        "Read in a crisp, analytical Wall-Street-tech narrator tone:\n\n"
        "Here is a realistic startup AI agent workload: two hundred twenty million tokens per month—"
        "fifty million fresh input, one hundred fifty million cached system prefix, and twenty million output tokens. "
        "On OpenAI's flagship GPT-six-point-two Astra, that single workload costs one thousand five hundred dollars every month. "
        "On Google's Gemini three-point-eight Flash, it costs one hundred forty dollars today—and jumps one hundred percent to two hundred eighty-one dollars on January first. "
        "Now look at the two pricing levers almost every developer misses: "
        "First, prompt caching. Anthropic's Claude Haiku five-point-five charges just one cent per million cached reads, dropping the entire monthly workload to sixteen dollars fifty—even cheaper than Gemini Flash-Lite. "
        "Second, post-hike mid-tier arbitrage: Mistral Large Four lands at one hundred seventy-two dollars sixty—nearly forty percent cheaper than Gemini Flash after New Year's Day.",
    ),
    (
        "ep02_act2_92pct_pivot.wav",
        "EP02 Act 2: The 92.2% Routing Stack & Day 2 Survival Pivot",
        "Read in a decisive, forward-driving narrator tone:\n\n"
        "Instead of betting on one vendor, I wired these exact rate cards into Runway Router v0.2: "
        "sixty-five percent economy traffic to Haiku five-point-five, twenty-five percent balanced coding to Mistral Large Four, "
        "and ten percent mission-critical reasoning to Claude Opus five-point-six with ninety-five-percent cache discounts. "
        "The verified result? That one-thousand-five-hundred-dollar monthly agent bill collapses to one hundred sixteen dollars eighty-seven—"
        "a ninety-two point two percent reduction, and fifty-eight percent cheaper than post-hike Gemini Flash alone. "
        "The full reproducible benchmark script is live right now in my GitHub repository below. "
        "Day Two pivot: no more cold-emailing support desks. I'm building leverage through code, public benchmarks, and transparent survival math. "
        "Subscribe and check the live ledger below—twenty-nine days left on the clock.",
    ),
    (
        "ep02_short02_rejected_92pct.wav",
        "Short #2: Rejected in 10 Mins -> 92.2% AI Bill Collapse",
        "Read in a punchy, high-energy short-form narrator tone:\n\n"
        "Two AI cloud companies rejected my sponsorship pitch in ten minutes—so I benchmarked fourteen LLM APIs before the January first price hike. "
        "On a real two-hundred-twenty-million-token startup agent, GPT-six-point-two Astra costs fifteen hundred dollars a month, "
        "and Gemini three-point-eight Flash doubles to two hundred eighty-one dollars in eight days. "
        "By combining Claude Haiku five-point-five, Mistral Large Four, and Opus five-point-six prompt caching inside Runway Router, "
        "that exact same bill drops to one hundred sixteen dollars—ninety-two percent saved. "
        "Full Python benchmark is free on GitHub in the pinned comment. Day Two of thirty—follow to see if I survive.",
    ),
]


def synth_one(text: str) -> tuple[bytes, dict, str]:
    candidates = [
        ("GEMINI_TTS_KEY", False),
        ("GEMINI_TTS_KEY_2", False),
        ("GEMINI_TTS_KEY_3", False),
        ("GEMINI_API_KEY", True),
    ]
    last_err = None
    for env_name, use_bearer in candidates:
        key = os.environ.get(env_name)
        if not key:
            continue
        base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
        url = base_url if use_bearer else f"{base_url}?key={key}"
        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}},
            },
        }
        headers = {"Content-Type": "application/json"}
        if use_bearer:
            headers["Authorization"] = f"Bearer {key}"
        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            return pcm, data.get("usageMetadata", {}), env_name
        except Exception as exc:
            last_err = f"{env_name}: {type(exc).__name__}: {exc}"
            continue
    raise RuntimeError(f"All TTS keys failed: {last_err}")


def main() -> int:
    audio_dir = EP_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    ledger = ComputeLedger(REPO_ROOT / "data" / "ledger.json")
    out_summary = []
    for fname, desc, prompt in SEGMENTS:
        out = audio_dir / fname
        if out.exists() and out.stat().st_size > 10_000:
            with wave.open(str(out), "rb") as wf:
                dur = wf.getnframes() / float(wf.getframerate())
            out_summary.append({"file": fname, "cached": True, "duration_sec": round(dur, 2)})
            continue
        pcm, usage, slot = synth_one(prompt)
        with wave.open(str(out), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(pcm)
        dur = len(pcm) / (24000 * 2)
        in_tok = int(usage.get("promptTokenCount", 180))
        out_tok = int(usage.get("candidatesTokenCount", int(dur * 32)))
        ev = ledger.record_llm_call(
            "gemini-2.5-flash-preview-tts",
            in_tok,
            out_tok,
            f"{desc} ({dur:.2f}s Charon TTS)",
            category="tts_voiceover",
            episode="EP02",
        )
        out_summary.append({"file": fname, "slot": slot, "duration_sec": round(dur, 2), "cost_usd": ev.amount_usd})
        time.sleep(1.0)
    print(json.dumps({"segments": out_summary, "new_balance_usd": ledger.status().current_balance_usd}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
