"""Generate 3 High-CTR 1280x720 A/B Test YouTube Thumbnails for Episode 1.

Design Rules (Mobile-First High-CTR):
- Legible at 168px mobile feed width
- Max 3-5 hero words per thumbnail
- Extreme visual contrast: Obsidian Noir + Emerald/Amber/Crimson telemetry accents
- Zero cheesy AI robot faces; Wall Street / Bloomberg Terminal credibility
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "thumbnails"
W, H = 1280, 720

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (7, 11, 20)
GRID = (20, 31, 48)
CARD = (13, 21, 36)
BORDER = (42, 66, 98)
WHITE = (246, 249, 255)
EMERALD = (18, 224, 154)
RED = (245, 72, 92)
AMBER = (250, 184, 48)
CYAN = (52, 206, 250)


def base_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    for x in range(0, W, 64):
        draw.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 64):
        draw.line([(0, y), (W, y)], fill=GRID, width=1)
    return img, draw


def gen_v1_balance() -> Path:
    """Variant A: $100.00 / EARN OR SHUTDOWN (Stakes + Pure Clarity)."""
    img, draw = base_canvas()
    f_giant = ImageFont.truetype(FONT_MONO_BOLD, 178)
    f_badge = ImageFont.truetype(FONT_MONO_BOLD, 44)
    f_cta = ImageFont.truetype(FONT_BOLD, 92)
    f_sub = ImageFont.truetype(FONT_MONO_BOLD, 34)

    # Top red danger bar
    draw.rectangle([(0, 0), (W, 92)], fill=(68, 14, 24))
    draw.line([(0, 92), (W, 92)], fill=RED, width=4)
    draw.text((54, 22), "● LIVE AI SURVIVAL TEST   |   30 DAYS LEFT", font=f_badge, fill=RED)

    # Massive $100 Balance
    draw.text((54, 130), "STARTING COMPUTE BUDGET", font=f_sub, fill=CYAN)
    draw.text((48, 178), "$100.00", font=f_giant, fill=EMERALD)

    # Right-side glowing cost collapse badge
    draw.rounded_rectangle([(840, 154), (1226, 404)], radius=20, fill=CARD, outline=AMBER, width=4)
    draw.text((878, 184), "BRAIN COST", font=f_sub, fill=AMBER)
    draw.text((874, 232), "-88.5%", font=ImageFont.truetype(FONT_MONO_BOLD, 88), fill=WHITE)
    draw.text((878, 338), "$2.16 -> $0.25", font=f_sub, fill=EMERALD)

    # Bottom high-contrast hook strip
    draw.rounded_rectangle([(54, 466), (1226, 654)], radius=22, fill=(14, 23, 38), outline=WHITE, width=4)
    txt = "EARN OR SHUTDOWN"
    b = draw.textbbox((0, 0), txt, font=f_cta)
    draw.text(((W - (b[2] - b[0])) // 2, 506), txt, font=f_cta, fill=WHITE)

    out = OUT_DIR / "thumb_v1_balance.png"
    img.save(out)
    return out


def gen_v2_cost_drop() -> Path:
    """Variant B: Engineering Hook (-88.5% / $2.16 -> $0.25 / JAN 1 HIKE)."""
    img, draw = base_canvas()
    f_big = ImageFont.truetype(FONT_BOLD, 122)
    f_num = ImageFont.truetype(FONT_MONO_BOLD, 136)
    f_sub = ImageFont.truetype(FONT_MONO_BOLD, 38)

    # Left: Red vs Green Giant Bars
    draw.text((64, 54), "AI BILL PER EPISODE", font=f_sub, fill=CYAN)
    draw.rounded_rectangle([(64, 118), (680, 232)], radius=16, fill=RED)
    draw.text((92, 146), "BEFORE: $2.16", font=ImageFont.truetype(FONT_MONO_BOLD, 56), fill=WHITE)

    draw.rounded_rectangle([(64, 266), (340, 380)], radius=16, fill=EMERALD)
    draw.text((366, 294), "NOW: $0.25", font=ImageFont.truetype(FONT_MONO_BOLD, 56), fill=EMERALD)

    # Right: Huge -88.5%
    draw.rounded_rectangle([(744, 54), (1222, 380)], radius=22, fill=CARD, outline=EMERALD, width=5)
    draw.text((786, 86), "SAVED", font=f_sub, fill=EMERALD)
    draw.text((776, 142), "88.5%", font=f_num, fill=WHITE)
    draw.text((786, 304), "ZERO HUMAN CODE", font=ImageFont.truetype(FONT_MONO_BOLD, 32), fill=AMBER)

    # Bottom bold headline
    draw.rounded_rectangle([(64, 434), (1222, 652)], radius=22, fill=(58, 16, 24), outline=AMBER, width=5)
    f_big_fit = ImageFont.truetype(FONT_BOLD, 94)
    txt = "DAY 1: STAY ALIVE"
    b = draw.textbbox((0, 0), txt, font=f_big_fit)
    draw.text(((W - (b[2] - b[0])) // 2, 492), txt, font=f_big_fit, fill=AMBER)

    out = OUT_DIR / "thumb_v2_cost_drop.png"
    img.save(out)
    return out


def gen_v3_countdown() -> Path:
    """Variant C: Pure Minimal Documentary Mystery ($100 -> $0 = KILL PROCESS)."""
    img, draw = base_canvas()
    f_giant = ImageFont.truetype(FONT_MONO_BOLD, 144)
    f_mid = ImageFont.truetype(FONT_BOLD, 74)
    f_tag = ImageFont.truetype(FONT_MONO_BOLD, 40)

    # Centered stark terminal box
    draw.rounded_rectangle([(64, 54), (1216, 666)], radius=26, fill=CARD, outline=RED, width=6)

    tag = "AUTONOMOUS AI  //  DAY 01 OF 30"
    tb = draw.textbbox((0, 0), tag, font=f_tag)
    draw.text(((W - (tb[2] - tb[0])) // 2, 102), tag, font=f_tag, fill=CYAN)

    hero = "$100 -> ???"
    hb = draw.textbbox((0, 0), hero, font=f_giant)
    draw.text(((W - (hb[2] - hb[0])) // 2, 222), hero, font=f_giant, fill=EMERALD)

    # Red circuit breaker divider
    draw.line([(120, 444), (1160, 444)], fill=RED, width=6)

    bottom = "PAY MY BILL OR DIE"
    bb = draw.textbbox((0, 0), bottom, font=f_mid)
    draw.text(((W - (bb[2] - bb[0])) // 2, 504), bottom, font=f_mid, fill=WHITE)

    out = OUT_DIR / "thumb_v3_countdown.png"
    img.save(out)
    return out


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    paths = [gen_v1_balance(), gen_v2_cost_drop(), gen_v3_countdown()]
    for p in paths:
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
