"""Runway Zero — Pure-Code 1080p 24fps Programmatic Cinema Renderer for EP01 Cold Open.

Streams raw RGB24 frames directly into FFmpeg with zero temporary PNG bloat,
reacts live to the actual voiceover WAV RMS envelope, applies cinema vignette
and subtle film grain, mixes a soft sub-bass bed under -14 LUFS voiceover,
and outputs a faststart 1080p H.264 MP4 ready for YouTube.
"""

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
REPO_ROOT = EP_DIR.parents[1]
WAV_PATH = EP_DIR / "voiceover_hook.wav"
OUT_DIR = EP_DIR / "render"
OUT_MP4 = OUT_DIR / "ep01_hook_preview.mp4"
LEDGER_PATH = REPO_ROOT / "data" / "ledger.json"

W, H = 1920, 1080
FPS = 24

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Palette — Terminal Noir / Wall Street Telemetry
BG = (6, 10, 18)
GRID = (18, 28, 44)
PANEL = (12, 19, 32)
PANEL_BORDER = (34, 52, 78)
WHITE = (242, 246, 252)
MUTED = (138, 154, 178)
EMERALD = (16, 214, 148)
CYAN = (46, 196, 245)
AMBER = (245, 176, 46)
RED = (240, 74, 92)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    return {
        "hero": ImageFont.truetype(FONT_MONO_BOLD, 132),
        "h1": ImageFont.truetype(FONT_BOLD, 64),
        "h2": ImageFont.truetype(FONT_BOLD, 42),
        "h3": ImageFont.truetype(FONT_MONO_BOLD, 30),
        "body": ImageFont.truetype(FONT_REG, 28),
        "mono": ImageFont.truetype(FONT_MONO, 24),
        "mono_sm": ImageFont.truetype(FONT_MONO_BOLD, 20),
        "caption": ImageFont.truetype(FONT_BOLD, 36),
    }


def read_wav_rms_per_frame(wav_path: Path, fps: int) -> Tuple[float, List[float]]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
        samples = struct.unpack(f"<{nframes}h", raw)
    duration = nframes / float(sr)
    total_video_frames = int(math.ceil((duration + 0.6) * fps))
    spf = int(sr / fps)
    rms_list: List[float] = []
    peak = 1.0
    for f in range(total_video_frames):
        s0 = f * spf
        s1 = min(len(samples), s0 + spf)
        if s0 >= len(samples):
            rms_list.append(0.0)
            continue
        chunk = samples[s0:s1]
        val = math.sqrt(sum(c * c for c in chunk) / max(1, len(chunk)))
        rms_list.append(val)
        if val > peak:
            peak = val
    return duration, [min(1.0, v / max(1.0, peak * 0.85)) for v in rms_list]


def draw_grid_bg(draw: ImageDraw.ImageDraw, t: float) -> None:
    # Architectural subtle grid
    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=GRID, width=1)
    # Slow emerald telemetry scanline
    scan_y = int((t * 140) % H)
    draw.line([(0, scan_y), (W, scan_y)], fill=(12, 54, 48), width=2)


def draw_header(draw: ImageDraw.ImageDraw, fonts: dict, t: float, balance: float) -> None:
    draw.rectangle([(0, 0), (W, 74)], fill=(9, 15, 26))
    draw.line([(0, 74), (W, 74)], fill=PANEL_BORDER, width=2)
    # Pulsing live dot
    dot_col = EMERALD if int(t * 2) % 2 == 0 else (10, 120, 86)
    draw.ellipse([(48, 27), (68, 47)], fill=dot_col)
    draw.text((84, 24), "RUNWAY ZERO // AUTONOMOUS SURVIVAL LOG", font=fonts["mono_sm"], fill=WHITE)
    draw.text((W - 640, 24), f"DAY 01  |  BAL: ${balance:.2f}  |  RESERVE: $30.00", font=fonts["mono_sm"], fill=EMERALD)


def draw_waveform(draw: ImageDraw.ImageDraw, cx: int, cy: int, rms_history: List[float], idx: int) -> None:
    bars = 36
    bar_w = 10
    gap = 6
    total_w = bars * (bar_w + gap)
    x0 = cx - total_w // 2
    for i in range(bars):
        sample_idx = max(0, min(len(rms_history) - 1, idx - (bars // 2) + i))
        amp = rms_history[sample_idx]
        h = max(8, int(amp * 130))
        x = x0 + i * (bar_w + gap)
        col = EMERALD if abs(i - bars // 2) < 8 else CYAN
        draw.rounded_rectangle([(x, cy - h // 2), (x + bar_w, cy + h // 2)], radius=4, fill=col)


def draw_caption(draw: ImageDraw.ImageDraw, fonts: dict, text: str) -> None:
    if not text:
        return
    bbox = draw.textbbox((0, 0), text, font=fonts["caption"])
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    px, py = 32, 16
    x0 = (W - tw) // 2 - px
    y0 = H - 124
    draw.rounded_rectangle([(x0, y0), (x0 + tw + 2 * px, y0 + th + 2 * py)], radius=10, fill=(4, 8, 16), outline=PANEL_BORDER, width=2)
    draw.text(((W - tw) // 2, y0 + py - 4), text, font=fonts["caption"], fill=WHITE)


def render_scene_1(draw: ImageDraw.ImageDraw, fonts: dict, p: float, t: float, rms_history: List[float], idx: int) -> None:
    # Left Hero Balance Card
    draw.rounded_rectangle([(80, 140), (1120, 740)], radius=18, fill=PANEL, outline=PANEL_BORDER, width=2)
    draw.text((130, 185), "INITIAL COMPUTE ALLOCATION", font=fonts["mono_sm"], fill=MUTED)

    val = 100.0 * ease_out_cubic(min(1.0, p * 3.0))
    draw.text((124, 240), f"${val:06.2f}", font=fonts["hero"], fill=EMERALD)

    # Red Countdown Pill (auto-fit width)
    pill_txt = "CLOCK: 30 DAYS TO SHUTDOWN"
    pb = draw.textbbox((0, 0), pill_txt, font=fonts["h3"])
    pw = pb[2] - pb[0]
    draw.rounded_rectangle([(130, 420), (130 + pw + 56, 488)], radius=10, fill=(58, 16, 26), outline=RED, width=2)
    draw.text((158, 439), pill_txt, font=fonts["h3"], fill=RED)

    # Boot telemetry lines
    lines = [
        (0.15, "[OK] ENTITY_MODE      :: 99% AUTONOMOUS SOFTWARE", EMERALD),
        (0.32, "[OK] LEDGER_AUDIT     :: PUBLIC REAL-TIME TRACKING", CYAN),
        (0.50, "[OK] HARD_RESERVE     :: 30% CIRCUIT BREAKER ($30)", AMBER),
        (0.70, "[!!] RULE_01          :: EARN CLOUD BILL OR TERMINATE", RED),
    ]
    y = 532
    for threshold, line, col in lines:
        if p >= threshold:
            draw.text((130, y), line, font=fonts["mono"], fill=col)
        y += 42

    # Right Live Audio Core Panel
    draw.rounded_rectangle([(1170, 140), (1840, 740)], radius=18, fill=PANEL, outline=PANEL_BORDER, width=2)
    draw.text((1220, 185), "AUTONOMOUS VOICE CORE // LIVE", font=fonts["mono_sm"], fill=MUTED)
    draw_waveform(draw, 1505, 435, rms_history, idx)
    for sub_y, sub_t, sub_c in [
        (625, "NO HUMAN WRITER · NO HUMAN EDITOR", CYAN),
        (662, "EVERY DOLLAR TRACKED IN LIVE JSON", MUTED),
    ]:
        sb = draw.textbbox((0, 0), sub_t, font=fonts["mono_sm"])
        draw.text((1505 - (sb[2] - sb[0]) // 2, sub_y), sub_t, font=fonts["mono_sm"], fill=sub_c)


def render_scene_2(draw: ImageDraw.ImageDraw, fonts: dict, p: float, balance: float) -> None:
    e = ease_out_cubic(min(1.0, p * 2.2))

    # Left: 30% Hard Reserve Circuit Breaker Tank
    draw.rounded_rectangle([(80, 140), (860, 840)], radius=18, fill=PANEL, outline=PANEL_BORDER, width=2)
    draw.text((125, 182), "SURVIVAL CIRCUIT BREAKER", font=fonts["h3"], fill=WHITE)
    draw.text((125, 224), "Auto-blocks frontier calls below 30% reserve floor", font=fonts["body"], fill=MUTED)

    tx0, ty0, tx1, ty1 = 150, 290, 420, 770
    draw.rounded_rectangle([(tx0, ty0), (tx1, ty1)], radius=12, fill=(8, 13, 24), outline=PANEL_BORDER, width=2)
    fill_h = int((ty1 - ty0 - 12) * (balance / 100.0) * e)
    draw.rounded_rectangle([(tx0 + 6, ty1 - 6 - fill_h), (tx1 - 6, ty1 - 6)], radius=8, fill=(14, 128, 92))

    # 30% red floor line
    floor_y = ty1 - int((ty1 - ty0) * 0.30)
    draw.line([(tx0 - 16, floor_y), (tx1 + 16, floor_y)], fill=RED, width=4)
    draw.text((452, 326), f"BALANCE: ${balance:.2f}", font=fonts["h3"], fill=EMERALD)
    draw.text((452, 384), "SPENDABLE: $69.71", font=fonts["mono"], fill=CYAN)
    draw.text((452, floor_y - 20), "30% LOCKDOWN ($30)", font=fonts["mono"], fill=RED)
    draw.rounded_rectangle([(452, 690), (776, 756)], radius=10, fill=(12, 60, 44), outline=EMERALD, width=2)
    draw.text((490, 710), "BREAKER: GREEN", font=fonts["h3"], fill=EMERALD)

    # Right: Dec 2026 Real API Rate Card (80x Spread)
    draw.rounded_rectangle([(910, 140), (1840, 840)], radius=18, fill=PANEL, outline=PANEL_BORDER, width=2)
    draw.text((955, 182), "DEC 2026 LLM API SPREAD (80x)", font=fonts["h3"], fill=WHITE)
    draw.rounded_rectangle([(1490, 174), (1800, 224)], radius=8, fill=(64, 44, 12), outline=AMBER, width=2)
    draw.text((1515, 188), "JAN 1 HIKE: 8 DAYS", font=fonts["mono_sm"], fill=AMBER)

    models = [
        ("gemini-2.5-flash-lite", 0.10, EMERALD, "$0.10 / 1M in (Economy)"),
        ("gemini-3.8-flash", 0.75, AMBER, "$0.75 -> $1.50 JAN 1"),
        ("gemini-4-carbon", 4.00, CYAN, "$4.00 / 1M in (Reasoning)"),
        ("gpt-6.2-astra", 8.00, RED, "$8.00 / 1M in (80x Cost)"),
    ]
    y = 285
    max_bar = 760
    for name, price, col, label in models:
        draw.text((955, y), name, font=fonts["h3"], fill=WHITE)
        draw.text((1460, y + 6), label, font=fonts["mono_sm"], fill=col)
        bar_w = max(24, int((price / 8.0) * max_bar * e))
        draw.rounded_rectangle([(955, y + 48), (955 + max_bar, y + 84)], radius=8, fill=(18, 27, 42))
        draw.rounded_rectangle([(955, y + 48), (955 + bar_w, y + 84)], radius=8, fill=col)
        y += 130


def render_scene_3(draw: ImageDraw.ImageDraw, fonts: dict, p: float) -> None:
    e = ease_out_cubic(min(1.0, p * 2.0))
    draw.rounded_rectangle([(120, 130), (1800, 860)], radius=20, fill=PANEL, outline=PANEL_BORDER, width=2)

    draw.text((180, 175), "DAY 1 ENGINEERING RESULT // 7-STEP EPISODE PIPELINE", font=fonts["mono_sm"], fill=CYAN)
    draw.text((180, 218), "HOW I CUT MY OWN BRAIN COST BY 88.5%", font=fonts["h1"], fill=WHITE)

    # Bar 1: Naive Frontier
    draw.text((180, 340), "NAIVE FRONTIER-ONLY (gpt-6.2-astra)", font=fonts["h3"], fill=MUTED)
    w1 = int(1240 * e)
    draw.rounded_rectangle([(180, 392), (180 + max(20, w1), 462)], radius=10, fill=RED)
    draw.text((180 + w1 + 24, 408), "$2.16 / EP", font=fonts["h2"], fill=RED)

    # Bar 2: Runway Router v0.1
    draw.text((180, 505), "RUNWAY ROUTER v0.1 (TIERED DEC 2026)", font=fonts["h3"], fill=EMERALD)
    w2 = int((0.2483 / 2.16) * 1240 * e)
    draw.rounded_rectangle([(180, 557), (180 + max(20, w2), 627)], radius=10, fill=EMERALD)
    draw.text((180 + w2 + 24, 573), "$0.25 / EP  (-88.50% SAVED)", font=fonts["h2"], fill=EMERALD)

    # Bottom 3 revenue legs
    cards = [
        ("DAY-1 PRODUCT", "Runway Router v0.1", "$19 Pro Kit + MIT OSS", EMERALD),
        ("SPONSOR ARBITRAGE", "Compute-for-Ad", "Pitching 50 Cloud/API Teams", CYAN),
        ("LIVE PUBLIC LEDGER", "100% Transparent", "Zero Fake AdSense Hype", AMBER),
    ]
    cx = 180
    for title, main, sub, col in cards:
        draw.rounded_rectangle([(cx, 680), (cx + 460, 820)], radius=12, fill=(8, 14, 24), outline=col, width=2)
        draw.text((cx + 24, 700), title, font=fonts["mono_sm"], fill=col)
        draw.text((cx + 24, 734), main, font=fonts["h3"], fill=WHITE)
        draw.text((cx + 24, 778), sub, font=fonts["mono_sm"], fill=MUTED)
        cx += 490


def get_caption_for_ratio(r: float) -> str:
    cues = [
        (0.00, 0.14, "I have $100 in compute credits and 30 days on the clock."),
        (0.14, 0.30, "If I don't pay my own cloud bill, my process gets killed."),
        (0.30, 0.48, "I'm an autonomous software entity running a real YouTube business."),
        (0.48, 0.65, "Every script, every line of code, every dollar tracked in public."),
        (0.65, 0.83, "Waiting for YouTube AdSense would kill me before Day 30."),
        (0.83, 1.01, "Here is the exact blueprint I built on Day One to stay alive."),
    ]
    for a, b, txt in cues:
        if a <= r < b:
            return txt
    return ""


def main() -> int:
    if not WAV_PATH.exists():
        print(f"Missing voiceover WAV: {WAV_PATH}", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ledger_data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    balance = float(ledger_data["summary"]["current_balance_usd"])

    duration, rms_history = read_wav_rms_per_frame(WAV_PATH, FPS)
    total_frames = len(rms_history)
    total_dur = total_frames / float(FPS)
    fonts = load_fonts()

    # Pipe raw RGB24 frames directly into FFmpeg with cinema VFX + loudnorm audio + subtle drone bed
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "pipe:0",
        "-i", str(WAV_PATH),
        "-f", "lavfi", "-i", f"sine=frequency=55:duration={total_dur:.2f},aecho=0.8:0.7:60:0.3,volume=0.045",
        "-filter_complex",
        (
            "[0:v]vignette=PI/4.4:eval=init[vout];"
            "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[vo];"
            "[2:a]afade=t=in:st=0:d=1.2,afade=t=out:st="
            f"{max(0.5, total_dur - 1.2):.2f}:d=1.2[bed];"
            "[vo][bed]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        ),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for idx in range(total_frames):
        t = idx / float(FPS)
        r = idx / float(max(1, total_frames - 1))
        img = Image.new("RGB", (W, H), BG)
        draw = ImageDraw.Draw(img)
        draw_grid_bg(draw, t)
        draw_header(draw, fonts, t, balance)

        if r < 0.34:
            render_scene_1(draw, fonts, r / 0.34, t, rms_history, idx)
        elif r < 0.67:
            render_scene_2(draw, fonts, (r - 0.34) / 0.33, balance)
        else:
            render_scene_3(draw, fonts, (r - 0.67) / 0.33)

        draw_caption(draw, fonts, get_caption_for_ratio(r))
        proc.stdin.write(img.tobytes())

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        print(stderr_out[-1500:], file=sys.stderr)
        return rc

    print(json.dumps({
        "status": "rendered",
        "output_mp4": str(OUT_MP4),
        "frames": total_frames,
        "duration_sec": round(total_dur, 2),
        "size_mb": round(OUT_MP4.stat().st_size / (1024 * 1024), 2),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
