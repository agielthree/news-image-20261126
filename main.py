#!/usr/bin/env python3
"""The World in One Day -- 26 November 2026.

Pure-stdlib poster renderer. No third-party imports, no system fonts,
no network access, no timestamps, no random state. Fully deterministic:
the same run always produces the same bytes.

Writes entry.png (1024x1024 RGB) to $MAKEFUN_OUTPUT_DIR (default ./output).

Text is drawn with a hand-built vector stroke font: every glyph is a list
of line segments on a 5x7 grid, rasterised by our own line drawer.
The PNG file is encoded by hand (signature, IHDR, IDAT via zlib, IEND).
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- colors
NAVY = (10, 30, 60)        # page background
NAVY2 = (17, 44, 82)       # story panel background
NAVY3 = (8, 24, 48)        # dark band
GOLD = (212, 160, 23)      # accent
GOLD_LT = (233, 192, 64)   # light accent
WHITE = (245, 241, 230)    # headline text
GRAY = (178, 190, 205)     # body text
RULE = (120, 135, 160)     # hairline

# ------------------------------------------------------- vector stroke font
# Grid: x 0..4 left to right, y 0..6 top to bottom.
# Each glyph is a tuple of segments (x1, y1, x2, y2).
GLYPHS = {
    "A": ((0, 6, 0, 2), (0, 2, 2, 0), (2, 0, 4, 2), (4, 2, 4, 6), (0, 4, 4, 4)),
    "B": ((0, 0, 0, 6), (0, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 2), (4, 2, 3, 3),
          (3, 3, 0, 3), (3, 3, 4, 4), (4, 4, 4, 5), (4, 5, 3, 6), (3, 6, 0, 6)),
    "C": ((4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 5), (0, 5, 1, 6),
          (1, 6, 3, 6), (3, 6, 4, 5)),
    "D": ((0, 0, 0, 6), (0, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6),
          (3, 6, 0, 6)),
    "E": ((0, 0, 0, 6), (0, 0, 4, 0), (0, 3, 3, 3), (0, 6, 4, 6)),
    "F": ((0, 0, 0, 6), (0, 0, 4, 0), (0, 3, 3, 3)),
    "G": ((4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 5), (0, 5, 1, 6),
          (1, 6, 3, 6), (3, 6, 4, 5), (4, 5, 4, 3), (4, 3, 2, 3)),
    "H": ((0, 0, 0, 6), (4, 0, 4, 6), (0, 3, 4, 3)),
    "I": ((0, 0, 4, 0), (2, 0, 2, 6), (0, 6, 4, 6)),
    "J": ((4, 0, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6), (1, 6, 0, 5), (0, 5, 0, 4)),
    "K": ((0, 0, 0, 6), (4, 0, 0, 3), (0, 3, 4, 6)),
    "L": ((0, 0, 0, 6), (0, 6, 4, 6)),
    "M": ((0, 6, 0, 0), (0, 0, 2, 3), (2, 3, 4, 0), (4, 0, 4, 6)),
    "N": ((0, 6, 0, 0), (0, 0, 4, 6), (4, 6, 4, 0)),
    "O": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5), (0, 5, 0, 1), (0, 1, 1, 0)),
    "P": ((0, 6, 0, 0), (0, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 2), (4, 2, 3, 3),
          (3, 3, 0, 3)),
    "Q": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5), (0, 5, 0, 1), (0, 1, 1, 0), (2, 4, 4, 6)),
    "R": ((0, 6, 0, 0), (0, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 2), (4, 2, 3, 3),
          (3, 3, 0, 3), (2, 3, 4, 6)),
    "S": ((4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 2), (0, 2, 1, 3),
          (1, 3, 3, 3), (3, 3, 4, 4), (4, 4, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5)),
    "T": ((0, 0, 4, 0), (2, 0, 2, 6)),
    "U": ((0, 0, 0, 5), (0, 5, 1, 6), (1, 6, 3, 6), (3, 6, 4, 5), (4, 5, 4, 0)),
    "V": ((0, 0, 2, 6), (2, 6, 4, 0)),
    "W": ((0, 0, 1, 6), (1, 6, 2, 3), (2, 3, 3, 6), (3, 6, 4, 0)),
    "X": ((0, 0, 4, 6), (4, 0, 0, 6)),
    "Y": ((0, 0, 2, 3), (2, 3, 4, 0), (2, 3, 2, 6)),
    "Z": ((0, 0, 4, 0), (4, 0, 0, 6), (0, 6, 4, 6)),
    "0": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5), (0, 5, 0, 1), (0, 1, 1, 0)),
    "1": ((1, 1, 2, 0), (2, 0, 2, 6), (0, 6, 4, 6)),
    "2": ((0, 1, 1, 0), (1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 2), (4, 2, 0, 6),
          (0, 6, 4, 6)),
    "3": ((0, 0, 4, 0), (4, 0, 4, 2), (1, 3, 4, 3), (4, 3, 4, 6), (0, 6, 4, 6)),
    "4": ((0, 0, 0, 3), (0, 3, 4, 3), (3, 0, 3, 6)),
    "5": ((4, 0, 0, 0), (0, 0, 0, 3), (0, 3, 3, 3), (3, 3, 4, 4), (4, 4, 4, 5),
          (4, 5, 3, 6), (3, 6, 0, 6)),
    "6": ((3, 0, 1, 0), (1, 0, 0, 2), (0, 2, 0, 5), (0, 5, 1, 6), (1, 6, 3, 6),
          (3, 6, 4, 5), (4, 5, 4, 3), (4, 3, 3, 3), (3, 3, 1, 3), (1, 3, 0, 4)),
    "7": ((0, 0, 4, 0), (4, 0, 1, 6)),
    "8": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5), (0, 5, 0, 1), (0, 1, 1, 0), (0, 3, 4, 3)),
    "9": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6),
          (1, 6, 0, 5), (0, 5, 0, 4), (0, 4, 1, 3), (1, 3, 4, 3)),
    " ": (),
    ".": ((2, 6, 2, 6),),
    ",": ((2, 5, 2, 6), (2, 6, 1, 6)),
    ":": ((2, 1, 2, 1), (2, 5, 2, 5)),
    ";": ((2, 1, 2, 1), (2, 5, 2, 6), (2, 6, 1, 6)),
    "'": ((2, 0, 2, 2),),
    "\u2019": ((2, 0, 2, 2),),
    "!": ((2, 0, 2, 4), (2, 6, 2, 6)),
    "?": ((1, 0, 3, 0), (3, 0, 4, 1), (4, 1, 4, 2), (4, 2, 3, 3), (2, 3, 2, 4),
          (2, 6, 2, 6)),
    "-": ((0, 3, 4, 3),),
    "\u2013": ((0, 3, 4, 3),),
    "\u2014": ((0, 3, 4, 3),),
    "\u2022": ((1, 2, 3, 2), (1, 3, 3, 3), (1, 4, 3, 4)),
    "/": ((4, 0, 0, 6),),
    "(": ((3, 0, 2, 1), (2, 1, 2, 5), (2, 5, 3, 6)),
    ")": ((1, 0, 2, 1), (2, 1, 2, 5), (2, 5, 1, 6)),
    "%": ((4, 0, 0, 6), (0, 1, 2, 1), (0, 2, 2, 2), (2, 4, 4, 4), (2, 5, 4, 5)),
    "$": ((2, 0, 2, 6), (4, 1, 3, 0), (3, 0, 1, 0), (1, 0, 0, 1), (0, 1, 0, 2),
          (0, 2, 1, 3), (1, 3, 3, 3), (3, 3, 4, 4), (4, 4, 4, 5), (4, 5, 3, 6),
          (3, 6, 1, 6), (1, 6, 0, 5)),
    "+": ((2, 1, 2, 5), (0, 3, 4, 3)),
    "&": ((4, 0, 3, 0), (3, 0, 2, 1), (2, 1, 2, 2), (2, 2, 3, 3), (3, 3, 4, 4),
          (4, 4, 4, 5), (4, 5, 3, 6), (3, 6, 1, 6), (1, 6, 0, 5), (0, 5, 0, 4),
          (0, 4, 1, 3), (1, 3, 2, 3)),
    "=": ((0, 2, 4, 2), (0, 4, 4, 4)),
    '"': ((1, 0, 1, 2), (3, 0, 3, 2)),
    "_": ((0, 6, 4, 6),),
    "[": ((3, 0, 1, 0), (1, 0, 1, 6), (1, 6, 3, 6)),
    "]": ((1, 0, 3, 0), (3, 0, 3, 6), (3, 6, 1, 6)),
    "<": ((4, 1, 1, 3), (1, 3, 4, 5)),
    ">": ((0, 1, 3, 3), (3, 3, 0, 5)),
    "*": ((2, 0, 2, 6), (0, 2, 4, 4), (4, 2, 0, 4)),
    "#": ((1, 0, 1, 6), (3, 0, 3, 6), (0, 2, 4, 2), (0, 4, 4, 4)),
}

# Glyph metrics: 5 units wide, 7 units tall, 1 unit gap between glyphs.
GW, GH, GAP = 5, 7, 1


def text_width(text, scale):
    """Pixel width of text at the given scale (no trailing gap)."""
    if not text:
        return 0
    return len(text) * (GW + GAP) * scale - GAP * scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap. Returns a list of lines that fit max_w pixels."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines

# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.buf[o] = color[0]
            self.buf[o + 1] = color[1]
            self.buf[o + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.buf[o:o + len(row)] = row

    def fill_square(self, cx, cy, t, color):
        # t x t square centred on (cx, cy); t == 1 is a single pixel.
        half = t // 2
        self.fill_rect(cx - half, cy - half, t, t, color)

    def draw_line(self, x0, y0, x1, y1, t, color):
        # Integer interpolation along the dominant axis; a thick dot at
        # every step. Handles zero-length segments (a single dot).
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            self.fill_square(x0, y0, t, color)
            return
        for i in range(steps + 1):
            px = x0 + (dx * i) // steps
            py = y0 + (dy * i) // steps
            self.fill_square(px, py, t, color)

    def hline(self, x0, x1, y, t, color):
        self.fill_rect(x0, y - t // 2, x1 - x0, t, color)

    def vline(self, x, y0, y1, t, color):
        self.fill_rect(x - t // 2, y0, t, y1 - y0, color)

    def rect_outline(self, x, y, w, h, t, color):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)


# -------------------------------------------------------------- text engine
def _thick(scale):
    # Stroke thickness grows with scale; small text stays 1px.
    return max(1, (scale + 1) // 2)


def draw_char(cv, x, y, ch, scale, color, thick=None):
    """Draw one glyph with its top-left at (x, y). Returns advance in px."""
    if thick is None:
        thick = _thick(scale)
    segs = GLYPHS.get(ch.upper(), GLYPHS.get(ch, ()))
    for (gx1, gy1, gx2, gy2) in segs:
        cv.draw_line(x + gx1 * scale, y + gy1 * scale,
                     x + gx2 * scale, y + gy2 * scale, thick, color)
    return (GW + GAP) * scale


def draw_text(cv, x, y, text, scale, color, thick=None):
    """Draw text left-aligned starting at (x, y). Returns width in px."""
    cx = x
    for ch in text:
        cx += draw_char(cv, cx, y, ch, scale, color, thick)
    return cx - x - (GAP * scale if text else 0)


def draw_text_centered(cv, cx, y, text, scale, color, thick=None):
    w = text_width(text, scale)
    draw_text(cv, cx - w // 2, y, text, scale, color, thick)
    return w


def draw_text_block(cv, x, y, text, scale, color, max_w, thick=None,
                    line_gap=4):
    """Word-wrapped left-aligned block. Returns the y after the last line."""
    lines = wrap_text(text, scale, max_w)
    lh = GH * scale + line_gap
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * lh, line, scale, color, thick)
    return y + len(lines) * lh

# -------------------------------------------------------------- PNG encoder
def _chunk(tag, data):
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ------------------------------------------------------------------ layout
def draw_masthead(cv):
    cv.fill_rect(0, 0, W, 8, GOLD)
    draw_text_centered(cv, W // 2, 30, "THE WORLD IN ONE DAY", 6, WHITE)
    cv.hline(40, 984, 86, 3, GOLD)
    draw_text_centered(cv, W // 2, 100, "26 NOV 2026 \u2022 THURSDAY", 3, GOLD)
    draw_text_centered(cv, W // 2, 128, "SIX STORIES THAT SHAPED THE DAY", 2, GRAY)
    cv.hline(40, 984, 152, 2, RULE)


def draw_lead(cv):
    # LEAD tag
    cv.fill_rect(40, 168, 74, 26, GOLD)
    draw_text(cv, 54, 174, "LEAD", 2, NAVY)
    # Headline, two lines
    draw_text(cv, 40, 206, "AMERICA'S NEW", 5, WHITE)
    draw_text(cv, 40, 248, "TARIFF SHOCK", 5, WHITE)
    # Sub-headline
    draw_text_block(cv, 40, 296, "TRUMP PROPOSES TARIFFS ON 14 TRADING PARTNERS",
                    2, GRAY, 620, line_gap=4)
    # Rising bars: China, EU, Japan, India
    labels = ("CHINA", "EU", "JAPAN", "INDIA")
    heights = (70, 100, 130, 160)
    base = 330
    for i in range(4):
        bx = 702 + i * 77
        cv.fill_rect(bx, base - heights[i], 50, heights[i], GOLD)
        cv.fill_rect(bx, base - heights[i], 50, 4, GOLD_LT)
        draw_text_centered(cv, bx + 25, 338, labels[i], 2, WHITE)
    # Rising arrow above the bars
    cv.draw_line(710, 280, 968, 140, 3, GOLD_LT)
    cv.draw_line(968, 140, 946, 146, 3, GOLD_LT)
    cv.draw_line(968, 140, 960, 162, 3, GOLD_LT)
    cv.hline(40, 984, 366, 2, GOLD)


STORIES = (
    ("01", "HOUTHIS CLAIM STRIKE ON SAUDI PORT AND RAS TANURA REFINERY",
     "BRENT CRUDE TOPS $94 A BARREL AS MARKETS WEIGH SUPPLY RISK"),
    ("02", "31 KILLED AS FUEL TANKER OVERTURNS AND BURNS IN CAIRO",
     "21 INJURED IN BLAZE ON THE CAPITAL'S RING ROAD"),
    ("03", "UKRAINE CLAIMS FIVE JETS DESTROYED AT SAVASLEYKA AIRBASE",
     "3 MIG-31 AND 2 SU-34 HIT IN STRIKE ON RUSSIAN BASE"),
    ("04", "KIM JONG UN ORDERS EXPANSION OF TACTICAL NUCLEAR WEAPONS",
     "NORTH KOREA TO WIDEN DEPLOYMENT OF BATTLEFIELD ARSENAL"),
    ("05", "PAKISTAN'S FIRST ASTRONAUT RIDES SHENZHOU-24 TO TIANGONG",
     "MUHAMMAD ZEESHAN ALI BECOMES FIRST PAKISTANI IN SPACE"),
)


def draw_stories(cv):
    y = 380
    for num, head, body in STORIES:
        cv.fill_rect(40, y, 944, 74, NAVY2)
        draw_text(cv, 58, y + 23, num, 4, GOLD)
        cv.vline(128, y + 12, y + 62, 2, GOLD)
        draw_text_block(cv, 148, y + 13, head, 2, WHITE, 820, line_gap=4)
        draw_text_block(cv, 148, y + 40, body, 2, GRAY, 820, thick=1,
                        line_gap=4)
        y += 82


def draw_numbers(cv):
    cv.rect_outline(40, 796, 944, 124, 3, GOLD)
    draw_text_centered(cv, W // 2, 810, "THE DAY IN NUMBERS", 3, GOLD)
    cells = (
        ("14", "TRADING PARTNERS"),
        ("$94", "BRENT CRUDE"),
        ("5", "JETS DESTROYED"),
        ("1M", "SATELLITES OK'D FOR SPACEX"),
        ("13", "MINERS TRAPPED IN INDONESIA"),
    )
    cw = 944 // 5
    for i in range(5):
        cx = 40 + i * cw + cw // 2
        if i:
            cv.vline(40 + i * cw, 846, 912, 1, GOLD)
        big, label = cells[i]
        draw_text_centered(cv, cx, 846, big, 4, WHITE)
        lines = wrap_text(label, 2, cw - 8)
        ly = 882
        for line in lines:
            draw_text_centered(cv, cx, ly, line, 2, GRAY, thick=1)
            ly += 18


def draw_footer(cv):
    draw_text_centered(cv, W // 2, 938,
                       "COMPILED FROM PUBLIC NEWS REPORTS \u2022 26 NOV 2026",
                       2, GRAY, thick=1)
    cv.fill_rect(0, 1016, W, 8, GOLD)


def build_poster():
    cv = Canvas(W, H, NAVY)
    draw_masthead(cv)
    draw_lead(cv)
    draw_stories(cv)
    draw_numbers(cv)
    draw_footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = encode_png(build_poster())
    with open(path, "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
