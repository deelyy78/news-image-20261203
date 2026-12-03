#!/usr/bin/env python3
"""The World in One Day -- 3 December 2026 front page.

Draws a 1024x1024 newspaper front page for the make.fun competition
news-image-20261203 and writes it to /output/entry.png (or ./output/entry.png
when /output is not writable).

Pure Python standard library only: the PNG is encoded by hand (zlib +
struct), and all lettering comes from the embedded 1-bit bitmap font in
font.py (DejaVu Serif renderings, generated at build time by
tools/gen_font.py). No network access, no randomness, no clock reads:
two runs produce a byte-identical file.

Run:  python3 main.py
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from font import FONTS

W, H = 1024, 1024
PAPER = (247, 243, 234)   # warm newsprint
INK = (17, 17, 17)        # near-black
RED = (140, 29, 24)       # accent red for kickers
GREY = (90, 86, 78)       # secondary text


# ---------------------------------------------------------------- PNG writer

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, rgb):
    """rgb: bytes of W*H*3 row-major RGB. Deterministic: fixed filters/level."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------------- canvas

class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            for x in range(x0, x1 + 1):
                self.set(x, y + t, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            for y in range(y0, y1 + 1):
                self.set(x + t, y, color)


# -------------------------------------------------------------- text engine
# Glyphs are 1-bit bitmaps with a per-glyph dy (top relative to baseline).
# draw_text places text by its baseline; scale may be fractional and is
# applied by sampling the source bitmap (deterministic, no rounding drift).

_scaled_cache = {}


def _scaled(face, scale):
    key = (face, scale)
    if key in _scaled_cache:
        return _scaled_cache[key]
    glyphs = {}
    src = FONTS[face]["glyphs"]
    for ch, g in src.items():
        rows = g["rows"]
        if not rows:
            glyphs[ch] = (g["w"], [], g["dy"])
            continue
        sw, sh = len(rows[0]), len(rows)
        tw, th = max(1, int(sw * scale)), max(1, int(sh * scale))
        out_rows = []
        for oy in range(th):
            sy = min(sh - 1, int(oy / scale))
            row = rows[sy]
            out_rows.append("".join(row[min(sw - 1, int(ox / scale))] for ox in range(tw)))
        glyphs[ch] = (tw, out_rows, g["dy"])
    _scaled_cache[key] = glyphs
    return glyphs


def text_width(text, face, scale=1.0, tracking=1):
    glyphs = _scaled(face, scale)
    total = 0
    for ch in text:
        g = glyphs.get(ch)
        if g is None:
            continue
        total += g[0] + int(round(tracking * scale))
    return total - int(round(tracking * scale)) if text else 0


def draw_text(cv, x, baseline_y, text, face, scale=1.0, color=INK, tracking=1):
    """Draw text; x is the left edge, baseline_y the text baseline."""
    glyphs = _scaled(face, scale)
    cx = x
    step = int(round(tracking * scale))
    for ch in text:
        g = glyphs.get(ch)
        if g is None:
            continue
        gw, rows, dy = g
        top = baseline_y + int(round(dy * scale))
        for oy, row in enumerate(rows):
            for ox, bit in enumerate(row):
                if bit == "1":
                    cv.set(cx + ox, top + oy, color)
        cx += gw + step
    return cx


def wrap(text, face, scale, max_width, tracking=1):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, face, scale, tracking) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, first_baseline, lines, face, scale, color=INK,
                 leading=None, tracking=1):
    if leading is None:
        leading = int(round((FONTS[face]["ascent"] + FONTS[face]["descent"]) * scale)) + 4
    y = first_baseline
    for line in lines:
        draw_text(cv, x, y, line, face, scale, color, tracking)
        y += leading
    return y


# ------------------------------------------------------------------ content
# Every fact below was verified against wire reporting on 3 Dec 2026
# (Berkshire Hathaway release 1 Dec; Reuters; BBC; CNBC). ASCII only.

MASTHEAD = "THE WORLD IN ONE DAY"
DATE_LINE = "THURSDAY, 3 DECEMBER 2026"
VOL_LINE = "VOL. I - No. 337"

KICKER = "OBITUARY - OMAHA, NEBRASKA"
HEADLINE = "WARREN BUFFETT DIES AT 96"
DECK = ("The greatest investor of all time built Berkshire Hathaway from a "
        "failing textile mill into a giant. Tributes poured in from "
        "presidents and Wall Street.")

LEAD_COL1 = ("Warren Buffett, the investor who built Berkshire Hathaway from "
             "a failing New England textile mill into one of the world's "
             "great companies, died peacefully on Tuesday. He was 96.")
LEAD_COL2 = ("'History will record Warren as the greatest investor of all "
             "time,' chief executive Greg Abel wrote. 'Those who knew him "
             "will remember something rarer: a man who never stopped "
             "learning and teaching.'")
FACT_STRIP = "BORN 30 AUGUST 1930, OMAHA - DIED 1 DECEMBER 2026, AGED 96"

# (kicker, headline, summary) -- six cards, 3 columns x 2 rows.
CARDS = [
    ("WASHINGTON",
     "HUANG FACES THE SENATE",
     "Jensen Huang testifies in public today after 12 hours of closed-door "
     "questions on chips reaching China."),
    ("TEHRAN - THE GULF",
     "IRAN TO ANSWER BLOCKADE",
     "Iran says it will soon act against the US blockade, as Senate "
     "Democrats move to curb funding for the war."),
    ("MARKETS",
     "FED SET TO LIFT RATES 9 DEC",
     "All 93 economists polled expect a rise on 9 Dec; the dollar hits a "
     "19-month high as the yen passes 160."),
    ("ASIA",
     "ASIAN SHARES UP SIXTH DAY",
     "Asia-Pacific shares rise for a sixth day; Brent crude is $95.33 on "
     "Hormuz fears and bitcoin trades near $59,000."),
    ("LONDON",
     "UK ELECTRIC CARS HIT RECORD",
     "Battery electrics took a record 34.3% of UK registrations in "
     "November - 55,104 cars."),
    ("RIYADH",
     "US-SAUDI BOND UNDER STRAIN",
     "The Senate votes soon on Trump's 30-year nuclear deal; the UAE "
     "nears an $800m missile pact."),
]

BRIEF = [
    "US Senate passes bill to compel release of more Epstein documents.",
    "Democrats elect Chuck Schumer as Senate majority leader.",
    "Kim Jong Un holds talks with Xi Jinping in Beijing.",
    "French bank Bred hit by cyberattack on 1 December.",
    "Russian strikes kill 24 across Ukraine, Kyiv says.",
    "US Supreme Court weighs state bans on assault-style rifles.",
]

FOOTER = ("Sources: Berkshire Hathaway, Reuters, BBC, CNBC. "
          "All stories verified 3 December 2026.")


# ------------------------------------------------------------------- layout

def build():
    cv = Canvas()
    x0, x1 = 30, 994          # content margins
    cw = x1 - x0              # 964

    # Double border frame.
    cv.hline(14, 1009, 14, INK)
    cv.hline(14, 1009, 1009, INK)
    cv.vline(14, 14, 1009, INK)
    cv.vline(1009, 14, 1009, INK)
    cv.hline(18, 1005, 18, INK)
    cv.hline(18, 1005, 1005, INK)
    cv.vline(18, 18, 1005, INK)
    cv.vline(1005, 18, 1005, INK)

    # Masthead.
    mw = text_width(MASTHEAD, "bold_big", 1.75, tracking=2)
    draw_text(cv, x0 + (cw - mw) // 2, 84, MASTHEAD, "bold_big", 1.75,
              INK, tracking=2)
    cv.hline(x0, x1, 96, INK)
    draw_text(cv, x0, 118, DATE_LINE, "bold_small", 1.0, INK, tracking=1)
    vw = text_width(VOL_LINE, "bold_small", 1.0, tracking=1)
    draw_text(cv, x1 - vw, 118, VOL_LINE, "bold_small", 1.0, INK, tracking=1)
    cv.hline(x0, x1, 128, INK, thick=3)
    cv.hline(x0, x1, 134, INK)

    # Lead story.
    draw_text(cv, x0, 160, KICKER, "bold_small", 1.0, RED, tracking=1)
    hw = text_width(HEADLINE, "bold_big", 1.4, tracking=2)
    draw_text(cv, x0 + (cw - hw) // 2, 212, HEADLINE, "bold_big", 1.4,
              INK, tracking=2)
    deck_lines = wrap(DECK, "regular_small", 1.0, cw)
    assert len(deck_lines) == 2, deck_lines
    draw_wrapped(cv, x0, 244, deck_lines, "regular_small", 1.0,
                 color=INK, leading=22)
    cv.hline(x0, x1, 280, INK)

    col_w = 470
    col1 = wrap(LEAD_COL1, "regular_small", 1.0, col_w)
    col2 = wrap(LEAD_COL2, "regular_small", 1.0, col_w)
    assert len(col1) <= 5 and len(col2) <= 5, (col1, col2)
    draw_wrapped(cv, x0, 306, col1, "regular_small", 1.0, leading=19)
    draw_wrapped(cv, x0 + 494, 306, col2, "regular_small", 1.0, leading=19)
    cv.vline(x0 + 482, 292, 388, GREY)
    fw = text_width(FACT_STRIP, "bold_small", 1.0, tracking=1)
    draw_text(cv, x0 + (cw - fw) // 2, 414, FACT_STRIP, "bold_small", 1.0,
              INK, tracking=1)
    cv.hline(x0, x1, 428, INK, thick=2)

    # Section header.
    draw_text(cv, x0, 460, "THE WORLD", "bold_small", 2.0, INK, tracking=2)
    sw = text_width("SIX STORIES FROM A SINGLE DAY", "regular_small", 1.0)
    draw_text(cv, x1 - sw, 458, "SIX STORIES FROM A SINGLE DAY",
              "regular_small", 1.0, GREY, tracking=1)
    cv.hline(x0, x1, 470, INK)

    # Cards: 3 columns x 2 rows.
    card_w, card_h = 308, 170
    col_x = [x0, x0 + 328, x0 + 656]
    row_y = [482, 652]
    for i, (kicker, head, summary) in enumerate(CARDS):
        cx = col_x[i % 3]
        cy = row_y[i // 3]
        draw_text(cv, cx, cy + 16, kicker, "bold_small", 1.0, RED, tracking=1)
        head_lines = wrap(head, "bold_big", 0.75, card_w)
        assert len(head_lines) <= 2, head_lines
        draw_wrapped(cv, cx, cy + 44, head_lines, "bold_big", 0.75,
                     leading=24)
        sum_lines = wrap(summary, "regular_small", 1.0, card_w)
        assert len(sum_lines) <= 4, sum_lines
        draw_wrapped(cv, cx, cy + 100, sum_lines, "regular_small", 1.0,
                     leading=18)
        if i % 3:
            cv.vline(cx - 10, cy + 4, cy + card_h - 6, GREY)
        if i >= 3:
            cv.hline(cx, cx + card_w - 1, cy - 8, GREY)

    # In Brief.
    by = 836
    draw_text(cv, x0, by, "IN BRIEF", "bold_small", 1.0, RED, tracking=1)
    cv.hline(x0, x1, by + 8, INK)
    brief_w = 470
    for j, item in enumerate(BRIEF):
        bx = x0 if j < 3 else x0 + 494
        bl = by + 30 + (j % 3) * 36
        lines = wrap("- " + item, "regular_small", 1.0, brief_w)
        assert len(lines) <= 2, lines
        draw_wrapped(cv, bx, bl, lines, "regular_small", 1.0, leading=17)

    # Footer.
    fw = text_width(FOOTER, "regular_small", 1.0)
    draw_text(cv, x0 + (cw - fw) // 2, 988, FOOTER, "regular_small", 1.0,
              GREY, tracking=1)
    return cv


def main():
    outdir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    write_png(path, bytes(cv.px))
    print("wrote", path)


if __name__ == "__main__":
    main()
