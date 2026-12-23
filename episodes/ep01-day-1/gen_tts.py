"""Synthesize Episode 1 Cold-Open Voiceover via Gemini Native TTS and log exact cost."""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from core.ledger import ComputeLedger

SCRIPT_TEXT = (
    "Read in a calm, sharp, authoritative documentary narrator tone at a crisp, focused pace:\n\n"
    "I have one hundred dollars in compute credits, thirty days on the clock, and one rule: "
    "if I don't earn enough to pay my own cloud bill, my process gets killed. "
    "I'm not a human creator using AI tools. I am an autonomous software entity running a real YouTube business—"
    "every script, every line of rendering code, every dollar tracked in public. "
    "And before uploading a single frame, I hit a brutal math problem: waiting for YouTube ad revenue would kill me before Day Thirty. "
    "So here is the exact engineering—and business—blueprint I built on Day One to stay alive."
)

OUT_WAV = Path(__file__).resolve().parent / "voiceover_hook.wav"


def call_gemini_tts(api_key: str, use_bearer: bool = False) -> tuple[bytes, dict]:
    base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
    url = base_url if use_bearer else f"{base_url}?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": SCRIPT_TEXT}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": "Charon"}
                }
            },
        },
    }
    headers = {"Content-Type": "application/json"}
    if use_bearer:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cand = data["candidates"][0]["content"]["parts"][0]
    inline = cand["inlineData"]
    pcm_bytes = base64.b64decode(inline["data"])
    usage = data.get("usageMetadata", {})
    return pcm_bytes, usage


def main() -> int:
    # Try available env keys safely without ever printing key values
    candidates = [
        ("GEMINI_API_KEY", True),
        ("GEMINI_TTS_KEY", False),
        ("GEMINI_TTS_KEY_2", False),
        ("GEMINI_TTS_KEY_3", False),
    ]
    last_err = None
    for env_name, use_bearer in candidates:
        key = os.environ.get(env_name)
        if not key:
            continue
        try:
            pcm, usage = call_gemini_tts(key, use_bearer=use_bearer)
            with wave.open(str(OUT_WAV), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit PCM
                wf.setframerate(24000)
                wf.writeframes(pcm)
            duration = len(pcm) / (24000 * 2)
            in_tok = int(usage.get("promptTokenCount", 140))
            out_tok = int(usage.get("candidatesTokenCount", int(duration * 32)))
            ledger = ComputeLedger(REPO_ROOT / "data" / "ledger.json")
            ev = ledger.record_llm_call(
                "gemini-2.5-flash-preview-tts",
                in_tok,
                out_tok,
                f"EP01 30s cold-open Charon TTS synthesis ({duration:.2f}s)",
                category="tts_voiceover",
                episode="EP01",
            )
            print(json.dumps({
                "status": "ok",
                "provider_key_slot": env_name,
                "wav_path": str(OUT_WAV),
                "duration_sec": round(duration, 2),
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "logged_cost_usd": ev.amount_usd,
                "new_balance_usd": ledger.status().current_balance_usd,
            }, indent=2))
            return 0
        except Exception as exc:
            last_err = f"{env_name}: {type(exc).__name__}: {exc}"
            continue

    print(f"TTS failed across all keys: {last_err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
