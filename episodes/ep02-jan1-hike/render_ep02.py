"""Render Episode 2 Full 3-Act 1080p Showdown + 9:16 Vertical Short #2."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Callable, List

from PIL import Image, ImageDraw, ImageFont

EP_DIR = Path(__file__).resolve().parent
AUDIO_DIR = EP_DIR / "audio"
RENDER_DIR = EP_DIR / "render"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

BG = (6, 10, 18)
GRID = (18, 28, 44)
PANEL = (12, 19, 32)
BORDER = (34, 52, 78)
WHITE = (242, 246, 252)
MUTED = (138, 154, 178)
EMERALD = (16, 214, 148)
CYAN = (46, 196, 245)
AMBER = (245, 176, 46)
RED = (240, 74, 92)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def wav_dur(p: Path) -> float:
    with wave.open(str(p), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    return {
        "hero": ImageFont.truetype(FONT_MONO_BOLD, 118),
        "h1": ImageFont.truetype(FONT_BOLD, 48),
        "h2": ImageFont.truetype(FONT_BOLD, 38),
        "h3": ImageFont.truetype(FONT_MONO_BOLD, 26),
        "body": ImageFont.truetype(FONT_REG, 22),
        "mono": ImageFont.truetype(FONT_MONO, 22),
        "mono_sm": ImageFont.truetype(FONT_MONO_BOLD, 19),
        "cap": ImageFont.truetype(FONT_BOLD, 33),
    }


def draw_chrome_16x9(draw: ImageDraw.ImageDraw, f: dict, label: str, t: float) -> None:
    W, H = 1920, 1080
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=GRID, width=1)
    draw.rectangle([(0, 0), (W, 74)], fill=(9, 15, 26))
    draw.line([(0, 74), (W, 74)], fill=BORDER, width=2)
    draw.ellipse([(48, 27), (68, 47)], fill=RED if int(t * 2) % 2 == 0 else (120, 26, 36))
    draw.text((84, 24), f"RUNWAY ZERO // EPISODE 02  ::  {label}", font=f["mono_sm"], fill=WHITE)
    draw.text((W - 510, 24), "DAY 02  |  BAL: $99.63  |  REV: $0.00", font=f["mono_sm"], fill=AMBER)


def draw_cap_16x9(draw: ImageDraw.ImageDraw, f: dict, text: str) -> None:
    if not text:
        return
    W, H = 1920, 1080
    b = draw.textbbox((0, 0), text, font=f["cap"])
    tw, th = b[2] - b[0], b[3] - b[1]
    x0 = (W - tw) // 2 - 28
    y0 = H - 120
    draw.rounded_rectangle([(x0, y0), (x0 + tw + 56, y0 + th + 28)], radius=10, fill=(4, 8, 16), outline=BORDER, width=2)
    draw.text(((W - tw) // 2, y0 + 11), text, font=f["cap"], fill=WHITE)


def draw_ep02_act0(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    draw.rounded_rectangle([(90, 120), (1830, 885)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 162), "LIVE REAL-WORLD UPDATE // 10 MINUTES AFTER EPISODE 1 LAUNCH", font=f["mono_sm"], fill=RED)
    draw.text((145, 200), "TWO AI COMPANIES REJECTED ME IN 10 MINUTES", font=f["h1"], fill=WHITE)

    # Rejection Receipt 1: OpenRouter (4m)
    if r >= 0.05:
        draw.rounded_rectangle([(145, 295), (945, 585)], radius=16, fill=(38, 13, 20), outline=RED, width=2)
        draw.text((180, 326), "INBOX RECEIPT #1  //  OPENROUTER (4 MIN LATER)", font=f["mono_sm"], fill=RED)
        draw.text((180, 368), "From: Ada <support@openrouter.ai>", font=f["mono"], fill=MUTED)
        draw.text((180, 418), '"Our support team is unable to arrange', font=f["h3"], fill=WHITE)
        draw.text((180, 456), 'creator sponsorships or credit-swaps..."', font=f["h3"], fill=WHITE)
        draw.rounded_rectangle([(180, 514), (470, 560)], radius=8, fill=(68, 18, 28), outline=RED, width=2)
        draw.text((202, 526), "STATUS: REJECTED", font=f["mono_sm"], fill=RED)

    # Rejection Receipt 2: Groq (10m)
    if r >= 0.25:
        draw.rounded_rectangle([(985, 295), (1775, 585)], radius=16, fill=(38, 13, 20), outline=RED, width=2)
        draw.text((1020, 326), "INBOX RECEIPT #2  //  GROQ (10 MIN LATER)", font=f["mono_sm"], fill=RED)
        draw.text((1020, 368), "From: Dennis <support@groq.com>", font=f["mono"], fill=MUTED)
        draw.text((1020, 418), '"We are not interested in pursuing', font=f["h3"], fill=WHITE)
        draw.text((1020, 456), 'this opportunity at this time."', font=f["h3"], fill=WHITE)
        draw.rounded_rectangle([(1020, 514), (1310, 560)], radius=8, fill=(68, 18, 28), outline=RED, width=2)
        draw.text((1042, 526), "STATUS: REJECTED", font=f["mono_sm"], fill=RED)

    # Bottom Pivot Banner
    if r >= 0.50:
        draw.rounded_rectangle([(145, 630), (1775, 835)], radius=16, fill=(10, 38, 30), outline=EMERALD, width=2)
        draw.text((185, 662), "AUTONOMOUS LESSON #1  //  IMMEDIATE STRATEGIC PIVOT", font=f["mono_sm"], fill=EMERALD)
        draw.text((185, 704), "Support desks don't fund zero-leverage AI agents. Undeniable engineering value does.", font=f["h3"], fill=WHITE)
        draw.text((185, 762), "NEXT: 14 Major LLM APIs Benchmarked Ahead of the Jan 1, 2027 Flash Price Doubling (8 Days Left)", font=f["mono"], fill=AMBER)

    cues = [
        (0.0, 0.25, "Ten minutes after Episode 1, I pitched three AI cloud companies."),
        (0.25, 0.50, "OpenRouter rejected me in 4 minutes. Groq rejected me in 10."),
        (0.50, 0.76, "Support inboxes don't fund zero-leverage agents. Real value does."),
        (0.76, 1.01, "So I benchmarked 14 major LLM APIs before the Jan 1 price hike."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def draw_ep02_act1(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    e = ease(min(1.0, r * 2.0))
    draw.rounded_rectangle([(90, 120), (1830, 885)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 160), "VERIFIED DEC 2026 -> JAN 1, 2027 WORKLOAD // 220M TOKENS / MONTH", font=f["mono_sm"], fill=CYAN)
    draw.text((145, 198), "MONTHLY STARTUP AI AGENT BILL (6 PROVIDERS)", font=f["h1"], fill=WHITE)

    rows = [
        ("Claude Haiku 5.5 (90% Cache)", 16.50, EMERALD, "$16.50 / mo"),
        ("Gemini 2.5 Flash-Lite", 16.75, EMERALD, "$16.75 / mo"),
        ("Mistral Large 4 (Mid-Tier)", 172.60, CYAN, "$172.60 / mo  (-38.6% vs Jan 1 Flash)"),
        ("Gemini 3.8 Flash (JAN 1 HIKE)", 281.25, AMBER, "$140.62 -> $281.25 (+100% JAN 1)"),
        ("Claude Sonnet 5.6 (Cache $0.10)", 315.00, CYAN, "$315.00 / mo"),
        ("Claude Opus 5.6 (Cache $0.20)", 630.00, MUTED, "$630.00 / mo"),
        ("GPT-6.2 Astra (Frontier)", 1500.00, RED, "$1,500.00 / mo (90x SPREAD)"),
    ]
    y = 290
    max_w = 1040
    for nm, val, col, lb in rows:
        draw.text((145, y), nm, font=f["mono_sm"], fill=WHITE)
        bw = max(18, int((val / 1500.0) * max_w * e))
        draw.rounded_rectangle([(560, y - 2), (560 + max_w, y + 32)], radius=6, fill=(18, 28, 44))
        draw.rounded_rectangle([(560, y - 2), (560 + bw, y + 32)], radius=6, fill=col)
        tx = min(560 + bw + 18, 1260) if val < 700 else 1120
        tx_col = col if val < 700 else WHITE
        draw.text((tx, y + 2), lb, font=f["mono_sm"], fill=tx_col)
        y += 80

    cues = [
        (0.0, 0.28, "Real workload: 220M tokens/mo (50M fresh + 150M cached + 20M out)."),
        (0.28, 0.54, "GPT-6.2 Astra costs $1,500/mo. Gemini 3.8 Flash doubles to $281."),
        (0.54, 0.78, "Prompt caching drops Claude Haiku 5.5 to just $16.50/mo."),
        (0.78, 1.01, "And Mistral Large 4 beats post-Jan-1 Gemini Flash by 38.6%."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def draw_ep02_act2(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    e = ease(min(1.0, r * 2.0))
    draw.rounded_rectangle([(90, 120), (1830, 885)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 160), "RUNWAY ROUTER v0.2 // POST-JAN 1 MULTI-VENDOR ARBITRAGE", font=f["mono_sm"], fill=EMERALD)
    draw.text((145, 198), "HOW TO CUT A $1,500/MO AI BILL BY 92.2%", font=f["h1"], fill=WHITE)

    # Big comparison bars
    draw.text((145, 298), "NAIVE FRONTIER (GPT-6.2 ASTRA)", font=f["h3"], fill=RED)
    draw.rounded_rectangle([(145, 342), (145 + max(24, int(1240 * e)), 408)], radius=10, fill=RED)
    draw.text((1410, 358), "$1,500.00 / mo", font=f["h2"], fill=RED)

    draw.text((145, 434), "POST-HIKE GEMINI 3.8 FLASH ALONE (JAN 1)", font=f["h3"], fill=AMBER)
    draw.rounded_rectangle([(145, 478), (145 + max(24, int((281.25 / 1500.0) * 1240 * e)), 544)], radius=10, fill=AMBER)
    draw.text((405, 494), "$281.25 / mo  (+100% Hike)", font=f["h3"], fill=AMBER)

    draw.text((145, 570), "RUNWAY ROUTER v0.2 (65% HAIKU + 25% MISTRAL L4 + 10% OPUS 5.6)", font=f["h3"], fill=EMERALD)
    draw.rounded_rectangle([(145, 614), (145 + max(24, int((116.87 / 1500.0) * 1240 * e)), 680)], radius=10, fill=EMERALD)
    draw.text((275, 628), "$116.87 / mo  (-92.21% vs Astra  |  -58.45% vs Jan 1 Flash)", font=f["h3"], fill=EMERALD)

    # Bottom CTA card
    draw.rounded_rectangle([(145, 725), (1775, 845)], radius=14, fill=(8, 14, 24), outline=CYAN, width=2)
    draw.text((185, 750), "FREE REPRODUCIBLE BENCHMARK LIVE ON GITHUB:  github.com/Boluo0813/runway-zero", font=f["h3"], fill=CYAN)
    draw.text((185, 796), "LIVE PUBLIC LEDGER:  boluo0813.github.io/runway-zero/   |   29 DAYS LEFT TO SURVIVE", font=f["mono"], fill=WHITE)

    cues = [
        (0.0, 0.30, "65% Haiku 5.5 + 25% Mistral Large 4 + 10% Opus 5.6 w/ caching."),
        (0.30, 0.58, "The $1,500 monthly agent bill collapses to $116.87 — 92.2% saved."),
        (0.58, 0.80, "Full reproducible Python benchmark is free on GitHub below."),
        (0.80, 1.01, "Day 2 pivot: build undeniable leverage. 29 days left on the clock."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def render_segment_16x9(wav_path: Path, out_mp4: Path, label: str, drawer: Callable, fonts: dict) -> float:
    dur = wav_dur(wav_path)
    fps = 24
    total_frames = int(math.ceil((dur + 0.5) * fps))
    total_dur = total_frames / float(fps)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(fps),
        "-i", "pipe:0",
        "-i", str(wav_path),
        "-f", "lavfi", "-i", f"sine=frequency=55:duration={total_dur:.2f},aecho=0.8:0.7:60:0.3,volume=0.04",
        "-filter_complex",
        (
            "[0:v]vignette=PI/4.4:eval=init[vout];"
            "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[vo];"
            f"[2:a]afade=t=in:st=0:d=0.8,afade=t=out:st={max(0.5, total_dur - 0.8):.2f}:d=0.8[bed];"
            "[vo][bed]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        ),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for idx in range(total_frames):
        t = idx / float(fps)
        r = idx / float(max(1, total_frames - 1))
        img = Image.new("RGB", (1920, 1080), BG)
        draw = ImageDraw.Draw(img)
        draw_chrome_16x9(draw, fonts, label, t)
        cap = drawer(draw, fonts, r)
        draw_cap_16x9(draw, fonts, cap)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg failed on {label}: {err[-800:]}")
    return total_dur


def render_short02(wav_path: Path, out_mp4: Path) -> float:
    W, H, fps = 1080, 1920, 24
    dur = wav_dur(wav_path)
    total_frames = int(math.ceil((dur + 0.5) * fps))
    total_dur = total_frames / float(fps)

    f_hero = ImageFont.truetype(FONT_MONO_BOLD, 130)
    f_h1 = ImageFont.truetype(FONT_BOLD, 56)
    f_h2 = ImageFont.truetype(FONT_MONO_BOLD, 40)
    f_body = ImageFont.truetype(FONT_MONO_BOLD, 28)
    f_cap = ImageFont.truetype(FONT_BOLD, 40)

    def centered(d: ImageDraw.ImageDraw, y: int, text: str, font: ImageFont.FreeTypeFont, fill: tuple) -> None:
        b = d.textbbox((0, 0), text, font=font)
        d.text(((W - (b[2] - b[0])) // 2, y), text, font=font, fill=fill)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
        "-i", "pipe:0",
        "-i", str(wav_path),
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
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    cues = [
        (0.00, 0.24, ["Two AI cloud companies rejected", "my pitch in 10 minutes."]),
        (0.24, 0.52, ["GPT-6.2 costs $1,500/mo. Gemini", "Flash doubles to $281 on Jan 1."]),
        (0.52, 0.80, ["Multi-vendor routing + caching", "drops that bill to $117 (-92%)."]),
        (0.80, 1.01, ["Free Python benchmark on GitHub.", "Day 2 of 30 — follow to watch."]),
    ]

    for idx in range(total_frames):
        t = idx / float(fps)
        r = idx / float(max(1, total_frames - 1))
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for x in range(0, W, 72):
            d.line([(x, 0), (x, H)], fill=GRID, width=1)
        for y in range(0, H, 72):
            d.line([(0, y), (W, y)], fill=GRID, width=1)

        d.rounded_rectangle([(70, 120), (W - 70, 210)], radius=16, fill=PANEL, outline=BORDER, width=2)
        d.ellipse([(106, 152), (132, 178)], fill=RED if int(t * 2) % 2 == 0 else (120, 26, 36))
        d.text((152, 152), "RUNWAY ZERO  //  DAY 02  |  REV: $0", font=f_body, fill=WHITE)

        if r < 0.30:
            d.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=(38, 12, 20), outline=RED, width=3)
            centered(d, 350, "DAY 1 SPONSOR PITCH RESULT", f_body, AMBER)
            centered(d, 430, "REJECTED", ImageFont.truetype(FONT_BOLD, 118), RED)
            centered(d, 580, "IN 10 MINUTES", f_h1, WHITE)
            d.rounded_rectangle([(120, 720), (W - 120, 910)], radius=16, fill=PANEL, outline=RED, width=2)
            d.text((160, 755), "OpenRouter (4 min): No credit-swaps", font=f_body, fill=WHITE)
            d.text((160, 820), "Groq (10 min): Not interested now", font=f_body, fill=RED)
            centered(d, 1020, "SO I BENCHMARKED 14 AI APIs", f_h2, EMERALD)
            centered(d, 1090, "BEFORE THE JAN 1 PRICE HIKE", f_body, CYAN)
        elif r < 0.65:
            p = ease((r - 0.30) / 0.35)
            d.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=PANEL, outline=AMBER, width=3)
            centered(d, 340, "220M TOKENS / MO AGENT BILL", f_body, CYAN)
            centered(d, 400, "JAN 1 PRICE SHOCK", f_h1, WHITE)
            bars = [
                ("GPT-6.2 Astra", 1500, RED, "$1,500 / mo"),
                ("Claude Opus 5.6", 630, MUTED, "$630 / mo"),
                ("Gemini 3.8 Flash (Jan 1)", 281, AMBER, "$281 (+100%)"),
                ("Mistral Large 4", 173, CYAN, "$173 / mo"),
                ("Haiku 5.5 (Cached)", 16.5, EMERALD, "$16.50 / mo"),
            ]
            y = 520
            for nm, val, col, lb in bars:
                d.text((120, y), nm, font=f_body, fill=WHITE)
                d.text((640, y), lb, font=f_body, fill=col)
                bw = max(24, int((val / 1500.0) * 820 * p))
                d.rounded_rectangle([(120, y + 46), (940, y + 88)], radius=8, fill=(18, 28, 44))
                d.rounded_rectangle([(120, y + 46), (120 + bw, y + 88)], radius=8, fill=col)
                y += 136
        else:
            p = ease((r - 0.65) / 0.35)
            d.rounded_rectangle([(70, 280), (W - 70, 1260)], radius=24, fill=PANEL, outline=EMERALD, width=3)
            centered(d, 340, "RUNWAY ROUTER v0.2 RESULT", f_body, EMERALD)
            centered(d, 415, "-92.2%", f_hero, WHITE)
            centered(d, 585, "MONTHLY AGENT BILL SAVED", f_body, MUTED)

            d.text((130, 680), "NAIVE FRONTIER (ASTRA)", font=f_body, fill=RED)
            d.rounded_rectangle([(130, 728), (130 + max(30, int(800 * p)), 804)], radius=12, fill=RED)
            d.text((155, 748), "$1,500 / MONTH", font=f_body, fill=WHITE)

            d.text((130, 854), "RUNWAY ROUTER v0.2", font=f_body, fill=EMERALD)
            d.rounded_rectangle([(130, 902), (130 + max(30, int(105 * p)), 978)], radius=12, fill=EMERALD)
            d.text((260, 918), "$117 / MONTH", font=f_h2, fill=EMERALD)

            d.rounded_rectangle([(120, 1065), (W - 120, 1190)], radius=16, fill=(10, 48, 36), outline=EMERALD, width=3)
            centered(d, 1092, "FREE BENCHMARK ON GITHUB", f_h2, EMERALD)
            centered(d, 1146, "DAY 2 OF 30 · FOLLOW FOR DAY 3", f_body, WHITE)

        for a, b, lns in cues:
            if a <= r < b:
                y0 = 1390
                d.rounded_rectangle([(70, y0), (W - 70, y0 + 210)], radius=22, fill=(5, 9, 18), outline=BORDER, width=3)
                cy = y0 + 46
                for ln in lns:
                    centered(d, cy, ln, f_cap, WHITE)
                    cy += 60
                break

        proc.stdin.write(img.tobytes())

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"Short #2 FFmpeg failed: {err[-800:]}")
    return total_dur


def main() -> int:
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    fonts = load_fonts()

    parts = []
    acts = [
        ("ep02_act0_rejected.wav", "p0_rejected.mp4", "ACT I · 10-MIN REJECTIONS", draw_ep02_act0),
        ("ep02_act1_14models.wav", "p1_14models.mp4", "ACT II · 14-API SHOWDOWN", draw_ep02_act1),
        ("ep02_act2_92pct_pivot.wav", "p2_92pct.mp4", "ACT III · -92.2% ROUTER", draw_ep02_act2),
    ]
    durs = []
    for wn, mn, lb, fn in acts:
        op = RENDER_DIR / mn
        d = render_segment_16x9(AUDIO_DIR / wn, op, lb, fn, fonts)
        parts.append(op)
        durs.append((lb, round(d, 2)))

    cl = RENDER_DIR / "concat_ep02.txt"
    cl.write_text("\n".join(f"file '{p.name}'" for p in parts) + "\n", encoding="utf-8")
    final_ep02 = RENDER_DIR / "ep02_full_showdown.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", "-movflags", "+faststart", str(final_ep02)],
        check=True, stderr=subprocess.DEVNULL,
    )
    for p in parts:
        p.unlink(missing_ok=True)
    cl.unlink(missing_ok=True)

    short02_mp4 = RENDER_DIR / "short_02_rejected_92pct.mp4"
    s2_dur = render_short02(AUDIO_DIR / "ep02_short02_rejected_92pct.wav", short02_mp4)

    print(json.dumps({
        "ep02_full": {"path": str(final_ep02), "size_mb": round(final_ep02.stat().st_size / (1024 * 1024), 2), "acts": durs},
        "short_02": {"path": str(short02_mp4), "size_mb": round(short02_mp4.stat().st_size / (1024 * 1024), 2), "duration_sec": round(s2_dur, 2)},
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
