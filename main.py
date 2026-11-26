#!/usr/bin/env python3
"""The World in One Day - 26 November 2026.

Draws a 1024x1024 news poster summing up Thursday 26 November 2026.
Stdlib + Pillow only, no network, fully deterministic (fixed seed, no
timestamps, no dict-order dependence). Writes entry.png to
$MAKEFUN_OUTPUT_DIR (default ./output).
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (13, 27, 46)
NAVY2 = (19, 38, 62)
CARD = (24, 48, 76)
CARD2 = (28, 56, 88)
WHITE = (245, 246, 248)
MUTED = (178, 196, 214)
GOLD = (232, 184, 68)
RED = (226, 74, 62)
AMBER = (240, 150, 48)
TEAL = (64, 190, 178)
SKY = (86, 158, 230)
VIOLET = (158, 124, 224)
GREEN = (96, 196, 110)
RULE = (58, 92, 128)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default(size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_flame(d, cx, cy, s, color):
    # simple flame: layered polygons
    d.polygon([(cx, cy - s), (cx + s * 0.55, cy - s * 0.1),
               (cx + s * 0.45, cy + s * 0.45), (cx + s * 0.15, cy + s * 0.62),
               (cx - s * 0.3, cy + s * 0.62), (cx - s * 0.55, cy + s * 0.2)],
              fill=color)
    d.polygon([(cx, cy - s * 0.35), (cx + s * 0.25, cy + s * 0.1),
               (cx + s * 0.12, cy + s * 0.4), (cx - s * 0.2, cy + s * 0.35)],
              fill=(255, 214, 90))


def icon_drop(d, cx, cy, s, color):
    d.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.1),
               (cx + s * 0.55, cy + s * 0.55), (cx - s * 0.55, cy + s * 0.55),
               (cx - s * 0.7, cy + s * 0.1)], fill=color)
    d.ellipse([cx - s * 0.55, cy + s * 0.05, cx + s * 0.55, cy + s * 0.95],
              fill=color)


def icon_jet(d, cx, cy, s, color):
    d.polygon([(cx - s, cy + s * 0.25), (cx + s * 0.2, cy - s * 0.35),
               (cx + s, cy - s * 0.55), (cx + s * 0.55, cy + s * 0.15),
               (cx + s * 0.9, cy + s * 0.55), (cx + s * 0.3, cy + s * 0.35),
               (cx - s * 0.2, cy + s * 0.6)], fill=color)


def icon_atom(d, cx, cy, s, color):
    d.ellipse([cx - s * 0.18, cy - s * 0.18, cx + s * 0.18, cy + s * 0.18],
              fill=color)
    for ang in (0, 60, 120):
        d.arc([cx - s, cy - s * 0.45, cx + s, cy + s * 0.45],
              start=ang, end=ang + 180, fill=color, width=4)


def icon_sat(d, cx, cy, s, color):
    d.rectangle([cx - s * 0.28, cy - s * 0.2, cx + s * 0.28, cy + s * 0.2],
                fill=color)
    d.rectangle([cx - s, cy - s * 0.32, cx - s * 0.34, cy + s * 0.32],
                outline=color, width=4)
    d.rectangle([cx + s * 0.34, cy - s * 0.32, cx + s, cy + s * 0.32],
                outline=color, width=4)
    d.line([cx - s * 0.34, cy, cx - s, cy], fill=color, width=4)
    d.line([cx + s * 0.34, cy, cx + s, cy], fill=color, width=4)


def icon_globe(d, cx, cy, s, color):
    d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=5)
    d.ellipse([cx - s * 0.45, cy - s, cx + s * 0.45, cy + s],
              outline=color, width=3)
    d.line([cx - s, cy, cx + s, cy], fill=color, width=3)
    d.arc([cx - s, cy - s * 0.55, cx + s, cy + s * 0.55], 0, 180,
          fill=color, width=3)


ICONS = {
    "flame": icon_flame,
    "drop": icon_drop,
    "jet": icon_jet,
    "atom": icon_atom,
    "sat": icon_sat,
    "globe": icon_globe,
}


# ---------------------------------------------------------------- poster
def draw_poster():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # subtle vertical banding for depth
    for i in range(0, H, 4):
        shade = 13 + (i % 8 == 0) * 1
        d.line([(0, i), (W, i)], fill=(shade, 27, 46))

    mx = 28  # margin

    # ---- masthead
    title = "THE WORLD IN ONE DAY"
    tf = SERIF_B(46)
    d.text((mx, 30), title, font=tf, fill=WHITE)
    tw = d.textlength(title, font=tf)
    d.text((mx + tw + 18, 42), "26 NOV 2026", font=SANS_B(26), fill=GOLD)
    d.line([(mx, 108), (W - mx, 108)], fill=RULE, width=3)
    d.text((mx, 116), "THURSDAY  \u2022  SIX STORIES THAT SHAPED THE DAY",
           font=SANS_B(17), fill=MUTED)

    # ---- lead story: US tariffs
    lx, ly, lw, lh = mx, 148, W - 2 * mx, 268
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=14, fill=NAVY2,
                        outline=RULE, width=2)
    d.rounded_rectangle([lx, ly, lx + lw, ly + 8], radius=4, fill=GOLD)
    # left text
    tx = lx + 26
    d.text((tx, ly + 22), "TRADE  \u2022  WASHINGTON", font=SANS_B(17), fill=GOLD)
    head = "AMERICA'S NEW TARIFF SHOCK"
    hf = SANS_B(40)
    text_block(d, tx, ly + 52, wrap(d, head, hf, 560), hf, WHITE, leading=46)
    body = ("The Trump administration proposes levies on 14 trading "
            "partners \u2014 China, the EU, Japan and India in the firing "
            "line \u2014 in the biggest tariff move of the year.")
    bf = SANS(20)
    text_block(d, tx, ly + 158, wrap(d, body, bf, 560), bf, MUTED, leading=27)
    # right graphic: big 14 + partner chips + rising bars
    gx = lx + lw - 380
    d.text((gx, ly + 26), "14", font=SANS_B(100), fill=GOLD)
    d.text((gx + 138, ly + 56), "TRADING\nPARTNERS", font=SANS_B(22),
           fill=WHITE, spacing=4)
    partners = ["CHINA", "EU", "JAPAN", "INDIA"]
    px = gx
    for p in partners:
        pf = SANS_B(15)
        pw = d.textlength(p, font=pf) + 18
        d.rounded_rectangle([px, ly + 178, px + pw, ly + 206], radius=10,
                            outline=GOLD, width=2)
        d.text((px + 9, ly + 183), p, font=pf, fill=GOLD)
        px += pw + 10
    # rising bars
    bx, by = gx, ly + 226
    heights = [14, 22, 30, 40]
    for i, hgt in enumerate(heights):
        x0 = bx + i * 34
        d.rectangle([x0, by + 40 - hgt, x0 + 22, by + 40], fill=RED)
    d.line([(bx - 4, by + 44), (bx + 140, by + 44)], fill=RULE, width=2)

    # ---- grid: 5 stories + numbers box
    gy = 434
    gw = (W - 2 * mx - 2 * 14) // 3
    gh = 252
    gap = 14

    stories = [
        ("MIDDLE EAST \u2022 ENERGY", "Houthis hit Saudi refinery",
         "Yemen's Houthis claim strikes on Saudi ports and the Ras Tanura "
         "refinery. Brent crude tops $94 a barrel.", "drop", RED),
        ("DISASTER \u2022 EGYPT", "31 killed in Cairo tanker fire",
         "A fuel tanker overturned and burst into flames on Cairo's ring "
         "road; 21 more people were injured.", "flame", AMBER),
        ("WAR \u2022 UKRAINE", "Ukraine hits Russian airbase",
         "Kyiv says it damaged five jets \u2014 three MiG-31s and two "
         "Su-34s \u2014 at Savasleyka airfield.", "jet", SKY),
        ("NORTH KOREA", "Kim: widen tactical nukes",
         "Kim Jong Un orders tactical nuclear weapons deployed across "
         "more domains, state media reports.", "atom", VIOLET),
        ("SPACE \u2022 CHINA", "First Pakistani in orbit",
         "Muhammad Zeeshan Ali boards China's Tiangong station aboard "
         "Shenzhou-24 \u2014 the first foreign national there.", "sat",
         TEAL),
    ]

    def panel(cx, cy, kicker, headline, body, icon, color):
        d.rounded_rectangle([cx, cy, cx + gw, cy + gh], radius=12, fill=CARD,
                            outline=RULE, width=1)
        d.rounded_rectangle([cx, cy, cx + gw, cy + 6], radius=3, fill=color)
        ICONS[icon](d, cx + 34, cy + 52, 22, color)
        d.text((cx + 66, cy + 38), kicker, font=SANS_B(14), fill=color)
        hf2 = SANS_B(23)
        y = text_block(d, cx + 20, cy + 84,
                       wrap(d, headline, hf2, gw - 40), hf2, WHITE, leading=28)
        bf2 = SANS(16)
        text_block(d, cx + 20, y + 8, wrap(d, body, bf2, gw - 40), bf2,
                   MUTED, leading=21)

    for i, s in enumerate(stories):
        row, col = divmod(i, 3)
        panel(mx + col * (gw + gap), gy + row * (gh + gap), *s)

    # numbers box (last cell, row 1 col 2)
    nx = mx + 2 * (gw + gap)
    ny = gy + (gh + gap)
    d.rounded_rectangle([nx, ny, nx + gw, ny + gh], radius=12, fill=CARD2,
                        outline=GOLD, width=2)
    d.text((nx + 20, ny + 18), "THE DAY IN NUMBERS", font=SANS_B(15),
           fill=GOLD)
    nums = [
        ("14", "partners face US tariffs"),
        ("$94", "Brent crude a barrel"),
        ("5", "jets damaged at Savasleyka"),
        ("1M", "satellites OK'd for SpaceX"),
        ("13", "miners trapped in Indonesia"),
    ]
    yy = ny + 48
    for val, label in nums:
        d.text((nx + 20, yy), val, font=SANS_B(20), fill=WHITE)
        d.text((nx + 92, yy + 3), label, font=SANS(15), fill=MUTED)
        yy += 38

    # ---- footer
    d.line([(mx, 986), (W - mx, 986)], fill=RULE, width=2)
    d.text((mx, 994),
           "All facts from reports published on 26 November 2026  \u2022  "
           "Poster drawn entirely in code",
           font=SANS(14), fill=MUTED)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw_poster()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path, img.size)


if __name__ == "__main__":
    main()
