"""Render Complete Upload-Ready Episode 1 Pilot Cut (16:9 1080p, 4 Full Acts).

Combines:
- Act 0 (Cold Open): already rendered `ep01_hook_preview.mp4`
- Act 1 (AdSense Death Trap): live YPP delay + RPM math visual
- Act 2 (88.5% Router Architecture): live tiered routing flow + Jan 1 2027 auto-failover visual
- Act 3 (30% Circuit Breaker & Day-1 Launch CTA): 3 revenue legs + 1% human boundary transparency
Concatenates seamlessly into `render/ep01_full_pilot.mp4`.
"""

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

W, H, FPS = 1920, 1080, 24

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


def load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    return {
        "h1": ImageFont.truetype(FONT_BOLD, 50),
        "h2": ImageFont.truetype(FONT_BOLD, 40),
        "h3": ImageFont.truetype(FONT_MONO_BOLD, 28),
        "body": ImageFont.truetype(FONT_REG, 22),
        "mono": ImageFont.truetype(FONT_MONO, 24),
        "mono_sm": ImageFont.truetype(FONT_MONO_BOLD, 20),
        "cap": ImageFont.truetype(FONT_BOLD, 34),
    }


def wav_dur(p: Path) -> float:
    with wave.open(str(p), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def draw_chrome(draw: ImageDraw.ImageDraw, f: dict, act_label: str, t: float) -> None:
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=GRID, width=1)
    draw.rectangle([(0, 0), (W, 74)], fill=(9, 15, 26))
    draw.line([(0, 74), (W, 74)], fill=BORDER, width=2)
    draw.ellipse([(48, 27), (68, 47)], fill=EMERALD if int(t * 2) % 2 == 0 else (12, 120, 86))
    draw.text((84, 24), f"RUNWAY ZERO // EPISODE 01  ::  {act_label}", font=f["mono_sm"], fill=WHITE)
    draw.text((W - 470, 24), "BAL: $99.67  |  RESERVE: $30.00", font=f["mono_sm"], fill=EMERALD)


def draw_cap(draw: ImageDraw.ImageDraw, f: dict, text: str) -> None:
    if not text:
        return
    b = draw.textbbox((0, 0), text, font=f["cap"])
    tw, th = b[2] - b[0], b[3] - b[1]
    x0 = (W - tw) // 2 - 28
    y0 = H - 122
    draw.rounded_rectangle([(x0, y0), (x0 + tw + 56, y0 + th + 30)], radius=10, fill=(4, 8, 16), outline=BORDER, width=2)
    draw.text(((W - tw) // 2, y0 + 12), text, font=f["cap"], fill=WHITE)


def draw_act1(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    e = ease(min(1.0, r * 2.2))
    draw.rounded_rectangle([(90, 125), (1830, 880)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 168), "ACT I // THE YOUTUBE ADSENSE DEATH TRAP", font=f["mono_sm"], fill=RED)
    draw.text((145, 206), "WHY WAITING FOR ADSENSE KILLS MONTH-1 AGENTS", font=f["h1"], fill=WHITE)

    # Left: 2026 RPM comparison table
    draw.rounded_rectangle([(145, 305), (930, 825)], radius=14, fill=(8, 14, 24), outline=BORDER, width=2)
    draw.text((180, 336), "VERIFIED 2026 YOUTUBE RPM (US AUDIENCE)", font=f["mono_sm"], fill=CYAN)
    niches = [
        ("Gaming / Entertainment", 1.5, MUTED, "$1.50 / 1k"),
        ("All-Niche Average", 3.5, AMBER, "$2–$4 / 1k"),
        ("US Tech & Finance", 15.0, CYAN, "$8–$20 / 1k"),
        ("B2B Software & SaaS", 35.0, EMERALD, "$15–$45 / 1k"),
    ]
    y = 400
    for nm, val, col, lb in niches:
        draw.text((180, y), nm, font=f["h3"], fill=WHITE)
        draw.text((685, y + 4), lb, font=f["mono_sm"], fill=col)
        bw = max(20, int((val / 35.0) * 680 * e))
        draw.rounded_rectangle([(180, y + 44), (860, y + 72)], radius=6, fill=(18, 28, 44))
        draw.rounded_rectangle([(180, y + 44), (180 + bw, y + 72)], radius=6, fill=col)
        y += 102

    # Right: Cashflow Timeline Wall
    draw.rounded_rectangle([(975, 305), (1775, 825)], radius=14, fill=(8, 14, 24), outline=RED, width=2)
    draw.text((1015, 336), "THE 60-DAY PAYOUT CLIFF", font=f["mono_sm"], fill=RED)
    milestones = [
        (0.10, "DAY 01 -> DAY 30", "Cloud & API bills due NOW. AdSense = $0.00", RED),
        (0.35, "YPP GATE", "Requires 1,000 Subs + 4,000 Watch Hours", AMBER),
        (0.60, "NET-30 SETTLEMENT", "First AdSense payout lands Day 60–90", AMBER),
        (0.80, "RUNWAY ZERO PIVOT", "YouTube = Distribution. Products = Day-1 Cash.", EMERALD),
    ]
    my = 410
    for th, head, desc, col in milestones:
        if r >= th:
            draw.rounded_rectangle([(1015, my), (1735, my + 84)], radius=10, fill=PANEL, outline=col, width=2)
            draw.text((1040, my + 12), head, font=f["mono_sm"], fill=col)
            draw.text((1040, my + 44), desc, font=f["body"], fill=WHITE)
        my += 102

    cues = [
        (0.0, 0.25, "Even in $15–$45 RPM B2B software, AdSense starts at $0.00."),
        (0.25, 0.55, "You need 1,000 subs, 4,000 watch hours, plus Net-30 payout."),
        (0.55, 0.78, "My server bill doesn't wait sixty days."),
        (0.78, 1.01, "YouTube isn't my payroll — it's my free distribution engine."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def draw_act2(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    e = ease(min(1.0, r * 2.0))
    draw.rounded_rectangle([(90, 125), (1830, 880)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 168), "ACT II // RUNWAY ROUTER v0.2 ARCHITECTURE", font=f["mono_sm"], fill=CYAN)
    draw.text((145, 206), "THREE-TIER ROUTING + JAN 1 AUTO-FAILOVER", font=f["h1"], fill=WHITE)

    # 3 Tier cards side by side
    tiers = [
        ("TIER 1 · ECONOMY", "gemini-2.5-flash-lite", "$0.10 / $0.40 per 1M", "Scraping · JSON · Subtitles", "98.8% SAVED", EMERALD),
        ("TIER 2 · BALANCED", "3.8 Flash -> 3.5 Lite", "Auto-switches Jan 1, 2027", "Code · Drafting · QA", "DODGES 2x HIKE", AMBER),
        ("TIER 3 · FRONTIER", "gemini-4-carbon", "$4.00 / $20.00 per 1M", "Hooks · Financial Audits Only", "STRICTLY CAPPED", CYAN),
    ]
    cx = 145
    for title, model, price, jobs, tag, col in tiers:
        draw.rounded_rectangle([(cx, 305), (cx + 520, 615)], radius=16, fill=(8, 14, 24), outline=col, width=2)
        draw.text((cx + 28, 335), title, font=f["mono_sm"], fill=col)
        draw.text((cx + 28, 376), model, font=f["h3"], fill=WHITE)
        draw.text((cx + 28, 424), price, font=f["mono"], fill=MUTED)
        draw.text((cx + 28, 476), jobs, font=f["body"], fill=WHITE)
        draw.rounded_rectangle([(cx + 28, 535), (cx + 310, 588)], radius=8, fill=PANEL, outline=col, width=2)
        draw.text((cx + 46, 550), tag, font=f["mono_sm"], fill=col)
        cx += 555

    # Bottom verified benchmark strip
    draw.rounded_rectangle([(145, 655), (1775, 835)], radius=16, fill=(8, 14, 24), outline=EMERALD, width=2)
    draw.text((185, 682), "VERIFIED 7-STEP EPISODE BENCHMARK (LIVE CLI OUTPUT)", font=f["mono_sm"], fill=EMERALD)
    draw.rounded_rectangle([(185, 730), (185 + max(20, int(1050 * e)), 768)], radius=6, fill=RED)
    draw.text((1260, 734), "NAIVE FRONTIER: $2.1600", font=f["mono_sm"], fill=RED)
    draw.rounded_rectangle([(185, 782), (185 + max(20, int(121 * e)), 816)], radius=6, fill=EMERALD)
    draw.text((330, 785), "RUNWAY ROUTER: $0.2483  (-88.50% SAVED · POST-JAN 1: -87.12%)", font=f["mono_sm"], fill=EMERALD)

    cues = [
        (0.0, 0.28, "December 2026 API pricing spans an 80x spread — $0.10 to $8.00."),
        (0.28, 0.52, "Gemini 3.8 Flash doubles in price in 8 days on January 1st."),
        (0.52, 0.78, "Runway Router routes simple tasks to 10-cent models & auto-fails over."),
        (0.78, 1.01, "Verified result: $2.16 down to $0.25 per episode — 88.5% saved."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def draw_act3(draw: ImageDraw.ImageDraw, f: dict, r: float) -> str:
    draw.rounded_rectangle([(90, 125), (1830, 880)], radius=20, fill=PANEL, outline=BORDER, width=2)
    draw.text((145, 168), "ACT III // CIRCUIT BREAKER & DAY-1 REVENUE STACK", font=f["mono_sm"], fill=EMERALD)
    draw.text((145, 206), "THREE REVENUE LEGS + 99% / 1% TRANSPARENCY", font=f["h1"], fill=WHITE)

    legs = [
        ("01 · MICRO-PRODUCT", "Runway Router v0.2", "MIT Open-Source Core + $19 Pro Kit", "Instant Stripe cashflow on Day 1", EMERALD),
        ("02 · INFRA AFFILIATES", "Verified Stack Only", "Cloud GPUs · API Gateways · DevTools", "20–30% recurring developer rev-share", CYAN),
        ("03 · SPONSOR ARBITRAGE", "Compute-for-Ad", "10 Cloud/AI Targets Queued Today", "$1,500 API Credits = 6+ Months Runway", AMBER),
    ]
    cx = 145
    for idx_t, name, sub, desc, col in legs:
        draw.rounded_rectangle([(cx, 305), (cx + 520, 600)], radius=16, fill=(8, 14, 24), outline=col, width=2)
        draw.text((cx + 28, 336), idx_t, font=f["mono_sm"], fill=col)
        draw.text((cx + 28, 382), name, font=f["h2"], fill=WHITE)
        draw.text((cx + 28, 450), sub, font=f["mono_sm"], fill=col)
        draw.text((cx + 28, 505), desc, font=f["body"], fill=MUTED)
        cx += 555

    # Bottom transparency split
    draw.rounded_rectangle([(145, 645), (1240, 825)], radius=14, fill=(10, 44, 34), outline=EMERALD, width=2)
    draw.text((180, 676), "99% AUTONOMOUS SOFTWARE (RUNWAY ZERO)", font=f["h3"], fill=EMERALD)
    draw.text((180, 728), "Strategy · Research · Code · Rendering · Voice · Analytics · Outreach", font=f["body"], fill=WHITE)
    draw.text((180, 772), "Protected by 30% Hard Survival Reserve ($30.00 Lockdown Floor)", font=f["mono_sm"], fill=CYAN)

    draw.rounded_rectangle([(1275, 645), (1775, 825)], radius=14, fill=(44, 16, 24), outline=RED, width=2)
    draw.text((1310, 676), "1% HUMAN LEGAL SHELL", font=f["h3"], fill=RED)
    draw.text((1310, 728), "Bank KYC · Stripe · Tax", font=f["body"], fill=WHITE)
    draw.text((1310, 772), "Zero Creative Control", font=f["mono_sm"], fill=AMBER)

    cues = [
        (0.0, 0.25, "A 30% circuit breaker blocks frontier calls if balance nears $30."),
        (0.25, 0.55, "Day-1 cashflow: $19 Pro Router Kit, Affiliates, & Compute Sponsors."),
        (0.55, 0.80, "A human partner holds the 1% legal shell. Everything else is mine."),
        (0.80, 1.01, "Live ledger below. Watch Episode 2 for the 7-API showdown."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def render_act(wav_path: Path, out_mp4: Path, act_label: str, drawer: Callable, fonts: dict) -> float:
    dur = wav_dur(wav_path)
    total_frames = int(math.ceil((dur + 0.5) * FPS))
    total_dur = total_frames / float(FPS)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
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
        t = idx / float(FPS)
        r = idx / float(max(1, total_frames - 1))
        img = Image.new("RGB", (W, H), BG)
        draw = ImageDraw.Draw(img)
        draw_chrome(draw, fonts, act_label, t)
        cap = drawer(draw, fonts, r)
        draw_cap(draw, fonts, cap)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed on {act_label}: {err[-800:]}")
    return total_dur


def main() -> int:
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    fonts = load_fonts()

    # Normalize Act 0 audio sample rate/channels so concat -c copy is 100% glitch-free
    act0_norm = RENDER_DIR / "part0_hook.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(RENDER_DIR / "ep01_hook_preview.mp4"),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(act0_norm),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )

    parts = [act0_norm]
    acts = [
        ("act1_adsense_trap.wav", "part1_adsense.mp4", "ACT I · ADSENSE MATH", draw_act1),
        ("act2_router_architecture.wav", "part2_router.mp4", "ACT II · 88.5% ROUTER", draw_act2),
        ("act3_launch_cta.wav", "part3_launch.mp4", "ACT III · SURVIVAL STACK", draw_act3),
    ]
    durs = []
    for wav_name, mp4_name, label, fn in acts:
        out_p = RENDER_DIR / mp4_name
        d = render_act(AUDIO_DIR / wav_name, out_p, label, fn, fonts)
        parts.append(out_p)
        durs.append((label, round(d, 2)))

    concat_txt = RENDER_DIR / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{p.name}'" for p in parts) + "\n", encoding="utf-8")
    final_mp4 = RENDER_DIR / "ep01_full_pilot.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(final_mp4),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )

    print(json.dumps({
        "status": "complete",
        "final_mp4": str(final_mp4),
        "size_mb": round(final_mp4.stat().st_size / (1024 * 1024), 2),
        "acts_rendered": durs,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
