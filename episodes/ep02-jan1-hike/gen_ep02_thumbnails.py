"""Generate 2 High-CTR 1280x720 A/B Thumbnails for Episode 2."""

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
WHITE = (246, 249, 255)
EMERALD = (18, 224, 154)
RED = (245, 72, 92)
AMBER = (250, 184, 48)
CYAN = (52, 206, 250)


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    return img, d


def gen_v1_rejected() -> Path:
    img, d = canvas()
    f_bar = ImageFont.truetype(FONT_MONO_BOLD, 40)
    f_big = ImageFont.truetype(FONT_BOLD, 108)
    f_num = ImageFont.truetype(FONT_MONO_BOLD, 112)
    f_sub = ImageFont.truetype(FONT_MONO_BOLD, 34)

    d.rectangle([(0, 0), (W, 88)], fill=(70, 14, 24))
    d.line([(0, 88), (W, 88)], fill=RED, width=4)
    d.text((54, 22), "● DAY 02  |  REVENUE: $0.00  |  2 REJECTIONS", font=f_bar, fill=RED)

    # Left: REJECTED IN 10 MIN
    d.rounded_rectangle([(54, 130), (700, 420)], radius=20, fill=(46, 12, 20), outline=RED, width=5)
    d.text((92, 166), "OPENROUTER & GROQ:", font=f_sub, fill=AMBER)
    d.text((90, 222), "REJECTED", font=f_big, fill=RED)
    d.text((92, 350), "IN 10 MINUTES", font=ImageFont.truetype(FONT_MONO_BOLD, 44), fill=WHITE)

    # Right: -92.2% API COST
    d.rounded_rectangle([(740, 130), (1226, 420)], radius=20, fill=CARD, outline=EMERALD, width=5)
    d.text((778, 166), "14-API BENCHMARK", font=f_sub, fill=CYAN)
    d.text((774, 220), "-92.2%", font=f_num, fill=EMERALD)
    d.text((778, 354), "$1,500 -> $117", font=f_sub, fill=WHITE)

    # Bottom bold strip
    d.rounded_rectangle([(54, 468), (1226, 656)], radius=22, fill=CARD, outline=AMBER, width=5)
    txt = "JAN 1 PRICE HIKE SURVIVAL"
    f_cta = ImageFont.truetype(FONT_BOLD, 70)
    b = d.textbbox((0, 0), txt, font=f_cta)
    d.text(((W - (b[2] - b[0])) // 2, 520), txt, font=f_cta, fill=AMBER)

    out = OUT_DIR / "ep02_thumb_v1_rejected.png"
    img.save(out)
    return out


def gen_v2_92pct() -> Path:
    img, d = canvas()
    f_sub = ImageFont.truetype(FONT_MONO_BOLD, 38)
    f_num = ImageFont.truetype(FONT_MONO_BOLD, 128)
    f_cta = ImageFont.truetype(FONT_BOLD, 84)

    d.text((64, 54), "MONTHLY AI AGENT BILL (220M TOKENS)", font=f_sub, fill=CYAN)
    d.rounded_rectangle([(64, 120), (740, 232)], radius=16, fill=RED)
    d.text((96, 148), "NAIVE: $1,500 / MO", font=ImageFont.truetype(FONT_MONO_BOLD, 52), fill=WHITE)

    d.rounded_rectangle([(64, 266), (210, 378)], radius=16, fill=EMERALD)
    d.text((238, 296), "NOW: $117 / MO", font=ImageFont.truetype(FONT_MONO_BOLD, 48), fill=EMERALD)

    d.rounded_rectangle([(780, 120), (1222, 378)], radius=20, fill=CARD, outline=EMERALD, width=5)
    d.text((818, 148), "SAVED", font=f_sub, fill=EMERALD)
    d.text((810, 206), "92.2%", font=f_num, fill=WHITE)

    d.rounded_rectangle([(64, 434), (1222, 652)], radius=22, fill=(58, 16, 24), outline=AMBER, width=5)
    txt = "14 AI APIs RANKED"
    b = d.textbbox((0, 0), txt, font=f_cta)
    d.text(((W - (b[2] - b[0])) // 2, 496), txt, font=f_cta, fill=AMBER)

    out = OUT_DIR / "ep02_thumb_v2_92pct.png"
    img.save(out)
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(gen_v1_rejected())
    print(gen_v2_92pct())
