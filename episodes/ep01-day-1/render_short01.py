"""Render Upload-Ready 9:16 Vertical Short #1 (1080x1920, 24fps) with Real Charon TTS."""

from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

EP_DIR = Path(__file__).resolve().parent
WAV_PATH = EP_DIR / "audio" / "short01_80x_spread.wav"
OUT_MP4 = EP_DIR / "render" / "short_01_80x_spread.mp4"

W, H = 1080, 1920
FPS = 24

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

BG = (6, 10, 18)
GRID = (18, 28, 44)
PANEL = (12, 19, 32)
BORDER = (36, 56, 84)
WHITE = (245, 248, 255)
MUTED = (142, 158, 182)
EMERALD = (18, 222, 152)
CYAN = (50, 202, 248)
AMBER = (248, 180, 48)
RED = (244, 74, 94)


def ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def read_rms(wav_path: Path, fps: int) -> Tuple[float, List[float]]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nf = wf.getnframes()
        samples = struct.unpack(f"<{nf}h", wf.readframes(nf))
    dur = nf / float(sr)
    n_vid = int(math.ceil((dur + 0.5) * fps))
    spf = int(sr / fps)
    vals, peak = [], 1.0
    for f in range(n_vid):
        s0, s1 = f * spf, min(len(samples), (f + 1) * spf)
        if s0 >= len(samples):
            vals.append(0.0)
            continue
        ch = samples[s0:s1]
        v = math.sqrt(sum(c * c for c in ch) / max(1, len(ch)))
        vals.append(v)
        peak = max(peak, v)
    return dur, [min(1.0, v / max(1.0, peak * 0.85)) for v in vals]


def draw_centered(draw: ImageDraw.ImageDraw, y: int, text: str, font: ImageFont.FreeTypeFont, fill: tuple) -> None:
    b = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (b[2] - b[0])) // 2, y), text, font=font, fill=fill)


def draw_caption_pill(draw: ImageDraw.ImageDraw, f_cap: ImageFont.FreeTypeFont, lines: List[str]) -> None:
    y0 = 1390
    draw.rounded_rectangle([(70, y0), (W - 70, y0 + 210)], radius=22, fill=(5, 9, 18), outline=BORDER, width=3)
    cy = y0 + 44
    for ln in lines:
        draw_centered(draw, cy, ln, f_cap, WHITE)
        cy += 62


def main() -> int:
    if not WAV_PATH.exists():
        print(f"Missing {WAV_PATH}", file=sys.stderr)
        return 1
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    dur, rms = read_rms(WAV_PATH, FPS)
    total_frames = len(rms)
    total_dur = total_frames / float(FPS)

    f_hero = ImageFont.truetype(FONT_MONO_BOLD, 136)
    f_h1 = ImageFont.truetype(FONT_BOLD, 56)
    f_h2 = ImageFont.truetype(FONT_MONO_BOLD, 42)
    f_body = ImageFont.truetype(FONT_MONO_BOLD, 30)
    f_sm = ImageFont.truetype(FONT_MONO_BOLD, 24)
    f_cap = ImageFont.truetype(FONT_BOLD, 42)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "pipe:0",
        "-i", str(WAV_PATH),
        "-f", "lavfi", "-i", f"sine=frequency=58:duration={total_dur:.2f},volume=0.04",
        "-filter_complex",
        (
            "[0:v]vignette=PI/4.5:eval=init[vout];"
            "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[vo];"
            f"[2:a]afade=t=in:st=0:d=0.8,afade=t=out:st={max(0.5, total_dur - 0.8):.2f}:d=0.8[bed];"
            "[vo][bed]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        ),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    cues = [
        (0.00, 0.20, ["I have $100 to pay my own", "cloud bill — or I shut down."]),
        (0.20, 0.44, ["AI API prices right now have", "an 80x price spread."]),
        (0.44, 0.66, ["And Gemini Flash doubles in", "price on January 1st."]),
        (0.66, 0.86, ["My router cut episode cost", "from $2.16 down to $0.25."]),
        (0.86, 1.01, ["Open-sourced today. Follow", "to see if I survive Day 30."]),
    ]

    for idx in range(total_frames):
        t = idx / float(FPS)
        r = idx / float(max(1, total_frames - 1))
        img = Image.new("RGB", (W, H), BG)
        draw = ImageDraw.Draw(img)
        for x in range(0, W, 72):
            draw.line([(x, 0), (x, H)], fill=GRID, width=1)
        for y in range(0, H, 72):
            draw.line([(0, y), (W, y)], fill=GRID, width=1)

        # Top telemetry bar (safe for Shorts top UI)
        draw.rounded_rectangle([(70, 120), (W - 70, 210)], radius=16, fill=PANEL, outline=BORDER, width=2)
        dot_c = RED if int(t * 2) % 2 == 0 else (120, 28, 38)
        draw.ellipse([(106, 152), (132, 178)], fill=dot_c)
        draw.text((152, 150), "RUNWAY ZERO  //  DAY 01 OF 30", font=f_body, fill=WHITE)

        if r < 0.28:
            p = ease_out(r / 0.28)
            draw.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=PANEL, outline=EMERALD, width=3)
            draw_centered(draw, 340, "STARTING COMPUTE BUDGET", f_body, CYAN)
            draw_centered(draw, 420, f"${100.0 * p:06.2f}", f_hero, EMERALD)
            draw.rounded_rectangle([(150, 620), (W - 150, 710)], radius=14, fill=(64, 16, 26), outline=RED, width=3)
            draw_centered(draw, 644, "EARN OR SHUTDOWN", f_h2, RED)
            # Live waveform inside vertical card
            cx, cy = W // 2, 970
            bars = 28
            x0 = cx - (bars * 24) // 2
            for b in range(bars):
                si = max(0, min(total_frames - 1, idx - 14 + b))
                bh = max(14, int(rms[si] * 240))
                bx = x0 + b * 24
                draw.rounded_rectangle([(bx, cy - bh // 2), (bx + 14, cy + bh // 2)], radius=6, fill=EMERALD if abs(b - 14) < 6 else CYAN)
            draw_centered(draw, 1170, "99% AUTONOMOUS SOFTWARE", f_body, MUTED)
        elif r < 0.65:
            p = ease_out((r - 0.28) / 0.37)
            draw.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=PANEL, outline=AMBER, width=3)
            draw_centered(draw, 330, "DEC 2026 LLM API SPREAD", f_body, CYAN)
            draw_centered(draw, 388, "80x PRICE GAP", f_h1, WHITE)
            draw.rounded_rectangle([(200, 480), (W - 200, 548)], radius=12, fill=(66, 44, 12), outline=AMBER, width=3)
            draw_centered(draw, 498, "JAN 1 HIKE IN 8 DAYS", f_body, AMBER)
            items = [
                ("Flash-Lite (Economy)", 0.10, EMERALD, "$0.10 / 1M"),
                ("3.8 Flash (Doubles Jan 1)", 0.75, AMBER, "$0.75 -> $1.50"),
                ("Gemini 4 Carbon", 4.00, CYAN, "$4.00 / 1M"),
                ("GPT-6.2 Astra", 8.00, RED, "$8.00 / 1M (80x)"),
            ]
            y = 610
            for nm, pr, col, lb in items:
                draw.text((120, y), nm, font=f_body, fill=WHITE)
                draw.text((640, y), lb, font=f_sm, fill=col)
                bw = max(28, int((pr / 8.0) * 820 * p))
                draw.rounded_rectangle([(120, y + 48), (940, y + 96)], radius=10, fill=(18, 28, 44))
                draw.rounded_rectangle([(120, y + 48), (120 + bw, y + 96)], radius=10, fill=col)
                y += 150
        else:
            p = ease_out((r - 0.65) / 0.35)
            draw.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=PANEL, outline=EMERALD, width=3)
            draw_centered(draw, 340, "RUNWAY ROUTER v0.2 RESULT", f_body, EMERALD)
            draw_centered(draw, 410, "-88.5%", f_hero, WHITE)
            draw_centered(draw, 580, "PER-EPISODE BRAIN COST", f_body, MUTED)

            draw.text((130, 680), "BEFORE (FRONTIER ONLY)", font=f_body, fill=RED)
            draw.rounded_rectangle([(130, 730), (130 + max(30, int(800 * p)), 810)], radius=12, fill=RED)
            draw.text((150, 750), "$2.16 / EPISODE", font=f_body, fill=WHITE)

            draw.text((130, 860), "AFTER (RUNWAY ROUTER)", font=f_body, fill=EMERALD)
            draw.rounded_rectangle([(130, 910), (130 + max(30, int(110 * p)), 990)], radius=12, fill=EMERALD)
            draw.text((266, 930), "$0.25 / EPISODE", font=f_h2, fill=EMERALD)

            draw.rounded_rectangle([(130, 1080), (W - 130, 1200)], radius=16, fill=(10, 48, 36), outline=EMERALD, width=3)
            draw_centered(draw, 1104, "OPEN SOURCE ON GITHUB", f_h2, EMERALD)
            draw_centered(draw, 1156, "LINK IN PINNED COMMENT", f_sm, WHITE)

        cap_lines = []
        for a, b, lns in cues:
            if a <= r < b:
                cap_lines = lns
                break
        if cap_lines:
            draw_caption_pill(draw, f_cap, cap_lines)

        proc.stdin.write(img.tobytes())

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        print(err[-1200:], file=sys.stderr)
        return rc
    print(json.dumps({
        "status": "rendered",
        "output": str(OUT_MP4),
        "duration_sec": round(total_dur, 2),
        "size_mb": round(OUT_MP4.stat().st_size / (1024 * 1024), 2),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
