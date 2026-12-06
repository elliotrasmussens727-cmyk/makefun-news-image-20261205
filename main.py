#!/usr/bin/env python3
"""
World News — Saturday 5 December 2026
---------------------------------------
Deterministic, offline newspaper front page generator.

Run:
    python3 main.py

Output:
    output/entry.png   (1024 x 1024, <= 1 MiB)

Determinism:
  * No network, no clock, no randomness, no environment input.
  * All text is embedded in STORIES below.
  * Fixed fonts (DejaVu, searched in a fixed order), fixed colours,
    fixed layout and fixed PNG encoder settings.
  * Pillow writes no timestamp metadata into the PNG by default,
    and we add none, so two runs produce byte-identical output.

Requires: Pillow only.  Compatible with Python 3.12 / 3.13.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
W, H = 1024, 1024
MARGIN = 40
CONTENT_W = W - 2 * MARGIN  # 944

INK = (17, 17, 17)          # near-black
PAPER = (253, 248, 238)     # off-white newsprint
PAPER_DARK = (244, 236, 220)
RED = (178, 34, 24)         # accent red, used sparingly
GREY = (90, 90, 90)
RULE = (17, 17, 17)
BAND_BG = (17, 17, 17)      # black band for the final story
BAND_FG = (253, 248, 238)

TITLE = "WORLD NEWS \u2014 SATURDAY 5 DECEMBER 2026"

# ---------------------------------------------------------------------------
# Stories — the only facts in the image.  No quotes, no invented details.
# Each summary is wrapped to fit its box; see wrap() below.
# ---------------------------------------------------------------------------
STORIES = [
    {
        "kicker": "UKRAINE  \u00b7  KYIV",
        "headline": "Russian strikes hit Kyiv overnight",
        "summary": (
            "Two people were killed and 17 wounded in overnight "
            "strikes on the Ukrainian capital, officials said."
        ),
    },
    {
        "kicker": "PAKISTAN  \u00b7  BALOCHISTAN",
        "headline": "Attack on Reko Diq mine camp",
        "summary": (
            "Baloch separatists attacked a mine camp, killing 5 to 9 "
            "people and holding hostages."
        ),
    },
    {
        "kicker": "CHINA  \u00b7  FUJIAN",
        "headline": "Tunnel truck fire kills 26 in Fujian",
        "summary": (
            "A truck fire in an expressway tunnel in Fujian killed "
            "26 people."
        ),
    },
    {
        "kicker": "GULF  \u00b7  STRAIT OF HORMUZ",
        "headline": "F-16 down near Hormuz; pilot rescued",
        "summary": (
            "A US F-16 crashed near Hormuz; its pilot was rescued "
            "amid reported strikes on Qeshm."
        ),
    },
    {
        "kicker": "UNITED STATES  \u00b7  FORT HOOD",
        "headline": "Fort Hood gunman executed by firing squad",
        "summary": (
            "Nidal Hasan was executed by firing squad, the first US "
            "military execution in 65 years."
        ),
    },
    {
        "kicker": "SCIENCE & MARKETS",
        "headline": "Samples, a $40 HIV drug, and a market slide",
        "summary": (
            "China's Tianwen-2 sampled asteroid Kamo'oalewa; a $40 "
            "generic lenacapavir HIV drug reached Zambia; Nvidia "
            "delayed its 10-Q as the S&P fell 1.5% and Nasdaq 2.4%."
        ),
    },
]

# ---------------------------------------------------------------------------
# Fonts — fixed search order, first match wins.  DejaVu ships with most
# Linux systems (including the make.fun Python image).  Failing loudly
# is better than silently falling back to a tiny bitmap font.
# ---------------------------------------------------------------------------
FONT_CANDIDATES = {
    "serif_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
    ],
    "serif": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ],
}


def load_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(
        f"No usable font found for {kind!r}; tried: {FONT_CANDIDATES[kind]}"
    )


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    """Greedy word wrap measured in pixels (deterministic)."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            trial = f"{line} {word}".strip()
            if draw.textlength(trial, font=font) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_centered(draw, y, text, font, fill, width=W):
    draw.text((width / 2, y), text, font=font, fill=fill, anchor="ma")


def main() -> int:
    out_dir = Path(__file__).resolve().parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- outer frame -------------------------------------------------------
    d.rectangle([12, 12, W - 13, H - 13], outline=RULE, width=3)
    d.rectangle([20, 20, W - 21, H - 21], outline=RULE, width=1)

    # --- masthead: the exact title, on one line ---------------------------
    title_font = load_font("serif_bold", 33)
    draw_centered(d, 44, TITLE, title_font, INK)
    d.line([(MARGIN, 104), (W - MARGIN, 104)], fill=RULE, width=3)
    d.line([(MARGIN, 110), (W - MARGIN, 110)], fill=RULE, width=1)

    sub_font = load_font("sans", 18)
    draw_centered(
        d, 122,
        "SIX STORIES FROM 5 DECEMBER 2026  \u00b7  FACTS AS REPORTED",
        sub_font, GREY,
    )
    d.line([(MARGIN, 152), (W - MARGIN, 152)], fill=RULE, width=1)

    # --- story 1: lead, full width ---------------------------------------
    y = 168
    kicker_font = load_font("sans_bold", 17)
    d.text((MARGIN, y), "01  \u00b7  " + STORIES[0]["kicker"],
           font=kicker_font, fill=RED)
    y += 30
    head_font = load_font("serif_bold", 46)
    for line in wrap(d, STORIES[0]["headline"], head_font, CONTENT_W):
        d.text((MARGIN, y), line, font=head_font, fill=INK)
        y += 54
    y += 4
    body_font = load_font("serif", 24)
    for line in wrap(d, STORIES[0]["summary"], body_font, CONTENT_W):
        d.text((MARGIN, y), line, font=body_font, fill=INK)
        y += 32
    # stat strip for the lead story
    y += 10
    d.rectangle([MARGIN, y, MARGIN + 210, y + 36], outline=RED, width=2)
    d.text((MARGIN + 105, y + 18), "2 KILLED", font=load_font("sans_bold", 18),
           fill=RED, anchor="mm")
    d.rectangle([MARGIN + 226, y, MARGIN + 436, y + 36], outline=RULE, width=2)
    d.text((MARGIN + 331, y + 18), "17 WOUNDED", font=load_font("sans_bold", 18),
           fill=INK, anchor="mm")
    y += 52
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=2)

    # --- stories 2-5: two-column grid ------------------------------------
    grid_top = y + 18
    col_w = (CONTENT_W - 28) // 2
    row_h = 196
    for idx, story in enumerate(STORIES[1:5], start=1):
        pos = idx - 1  # 0..3 across the 2x2 grid
        col = pos % 2
        row = pos // 2
        x = MARGIN + col * (col_w + 28)
        cy = grid_top + row * row_h
        if col == 1:
            d.line([(x - 14, cy), (x - 14, cy + row_h - 24)], fill=GREY, width=1)
        d.text((x, cy), f"0{idx + 1}  \u00b7  {story['kicker']}",
               font=load_font("sans_bold", 15), fill=RED)
        hy = cy + 26
        hfont = load_font("serif_bold", 27)
        for line in wrap(d, story["headline"], hfont, col_w):
            d.text((x, hy), line, font=hfont, fill=INK)
            hy += 33
        by = hy + 4
        bfont = load_font("serif", 19)
        for line in wrap(d, story["summary"], bfont, col_w):
            d.text((x, by), line, font=bfont, fill=INK)
            by += 26
        if row == 0:
            d.line([(MARGIN, cy + row_h - 6), (W - MARGIN, cy + row_h - 6)],
                   fill=GREY, width=1)

    band_top = grid_top + 2 * row_h + 6

    # --- story 6: full-width black band -----------------------------------
    # Height is computed from the wrapped text so nothing is clipped.
    band_head_lines = wrap(d, STORIES[5]["headline"],
                           load_font("serif_bold", 30), CONTENT_W - 40)
    band_body_lines = wrap(d, STORIES[5]["summary"],
                           load_font("serif", 20), CONTENT_W - 40)
    band_h = 16 + 28 + len(band_head_lines) * 36 + 4 + len(band_body_lines) * 28 + 16
    d.rectangle([MARGIN, band_top, W - MARGIN, band_top + band_h], fill=BAND_BG)
    bx, by = MARGIN + 20, band_top + 16
    d.text((bx, by), "06  \u00b7  " + STORIES[5]["kicker"],
           font=load_font("sans_bold", 16), fill=(255, 190, 170))
    by += 28
    hfont = load_font("serif_bold", 30)
    for line in band_head_lines:
        d.text((bx, by), line, font=hfont, fill=BAND_FG)
        by += 36
    by += 4
    bfont = load_font("serif", 20)
    for line in band_body_lines:
        d.text((bx, by), line, font=bfont, fill=BAND_FG)
        by += 28

    # --- footer -------------------------------------------------------------
    fy = band_top + band_h + 14
    d.line([(MARGIN, fy), (W - MARGIN, fy)], fill=RULE, width=1)
    foot_font = load_font("sans", 14)
    draw_centered(
        d, fy + 10,
        "GENERATED OFFLINE  \u00b7  NO PHOTOS, NO LOGOS  \u00b7  SOURCES IN README.md",
        foot_font, GREY,
    )

    img.save(out_path, format="PNG", optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
