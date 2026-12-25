#!/usr/bin/env python3
"""Builds assets/banner-light.svg and assets/banner-dark.svg for the profile README.

Text is converted to outlines because GitHub shows SVGs as images, and images
can't load web fonts. Brand values (colours, fonts, copy) live at the top, so a
rebrand means editing this file and running it again.

    python3 -m venv .venv && .venv/bin/pip install uharfbuzz
    .venv/bin/python assets/banner/build.py
"""
import math
import os
import re
import urllib.request

import uharfbuzz as hb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
FONT_DIR = os.path.join(HERE, ".fonts")

FONTS = {  # Google Fonts, OFL
    "nunito": ("NunitoSans-VF.ttf", "nunitosans/NunitoSans%5BYTLC%2Copsz%2Cwdth%2Cwght%5D.ttf"),
    "josefin": ("JosefinSlab-VF.ttf", "josefinslab/JosefinSlab%5Bwght%5D.ttf"),
}

# Brand palette (lordemmo design system v1.0)
SKY, AMARANTH, TAUPE = "#5CC8FF", "#990033", "#93867F"
CHARCOAL, CHARCOAL_900, SNOW = "#343633", "#1F201F", "#FFFBFF"
TAUPE_300, TAUPE_700 = "#D4CCCC", "#5F5A55"

THEMES = {
    "light": dict(bg=SNOW, border=TAUPE_300, overline=AMARANTH, head=CHARCOAL, sub=TAUPE_700,
                  belt=TAUPE, gear=CHARCOAL, label=TAUPE_700),
    "dark": dict(bg=CHARCOAL_900, border=CHARCOAL, overline=SKY, head=SNOW, sub=TAUPE_300,
                 belt=TAUPE, gear=SNOW, label=TAUPE_300),
}

OVERLINE = "EMMANUEL OLUBIYI  ·  BACKEND ENGINEER"
HEADLINE = "I make money move reliably."
SUBLINE = "Payment, banking and compliance systems for regulated fintech."
NODES = ["BANKS", "PAYMENT RAILS", "KYC & AML", "REGULATORS"]

W, H, R = 1280, 360, 20
PANEL = 380  # sky panel on the right, as on the design-system cover
PAD = 72


def font_path(key):
    name, url = FONTS[key]
    path = os.path.join(FONT_DIR, name)
    if not os.path.exists(path):
        os.makedirs(FONT_DIR, exist_ok=True)
        urllib.request.urlretrieve(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{url}", path)
    return path


class _Pen:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s, self.d = ox, oy, s, []

    def _p(self, pt):
        return f"{self.ox + pt[0] * self.s:.2f} {self.oy - pt[1] * self.s:.2f}"

    # fontTools pen protocol, which uharfbuzz calls into
    def moveTo(self, p): self.d.append("M" + self._p(p))
    def lineTo(self, p): self.d.append("L" + self._p(p))
    def qCurveTo(self, *pts): self.d.append("Q" + " ".join(self._p(p) for p in pts))
    def curveTo(self, *pts): self.d.append("C" + " ".join(self._p(p) for p in pts))
    def closePath(self): self.d.append("Z")
    def endPath(self): pass


def text(s, key, size, weight, x, y, fill, tracking=0.0, anchor="start"):
    """Returns (svg_path, width). y is the baseline. tracking is in em."""
    blob = hb.Blob.from_file_path(font_path(key))
    font = hb.Font(hb.Face(blob))
    font.set_variations({"wght": weight})
    upem = font.face.upem
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    scale = size / upem
    track = tracking * upem
    width = sum(p.x_advance + track for p in buf.glyph_positions) - track
    if anchor == "middle":
        x -= width * scale / 2
    pen_x, parts = 0.0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = _Pen(x + (pen_x + pos.x_offset) * scale, y - pos.y_offset * scale, scale)
        font.draw_glyph_with_pen(info.codepoint, pen)
        parts.append("".join(pen.d))
        pen_x += pos.x_advance + track
    return f'<path fill="{fill}" d="{"".join(parts)}"/>', width * scale


def gear(cx, cy, r, color):
    """Small gear echoing the logo: ring plus square teeth."""
    teeth = []
    for i in range(10):
        a = i * 36
        teeth.append(f'<rect x="{cx - 2.2:.2f}" y="{cy - r - 4.2:.2f}" width="4.4" height="5" '
                     f'transform="rotate({a} {cx:.2f} {cy:.2f})"/>')
    return (f'<g fill="{color}">{"".join(teeth)}</g>'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{color}" stroke-width="3"/>')


def logo(size, x, y):
    src = open(os.path.join(HERE, "logo.svg")).read()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", src, re.S).group(1)
    s = size / 360
    # fill="none" is the logo's root default; without it the ring path fills black
    return f'<g fill="none" transform="translate({x:.2f} {y:.2f}) scale({s:.4f})">{inner}</g>'


def build(theme):
    t = THEMES[theme]
    left_w = W - PANEL - PAD * 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="Emmanuel Olubiyi, backend engineer. {HEADLINE}">',
           f'<clipPath id="card"><rect width="{W}" height="{H}" rx="{R}"/></clipPath>',
           f'<g clip-path="url(#card)">',
           f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
           f'<rect x="{W - PANEL}" width="{PANEL}" height="{H}" fill="{SKY}"/>',
           logo(232, W - PANEL + (PANEL - 232) / 2, (H - 232) / 2),
           "</g>",
           f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="{R - 0.75}" fill="none" '
           f'stroke="{t["border"]}" stroke-width="1.5"/>']

    p, _ = text(OVERLINE, "nunito", 15, 800, PAD, 92, t["overline"], tracking=0.16)
    out.append(p)
    size = 62
    while True:  # fit the headline to the text column
        p, w = text(HEADLINE, "nunito", size, 300, PAD, 168, t["head"], tracking=-0.01)
        if w <= left_w or size <= 40:
            break
        size -= 1
    out.append(p)
    p, _ = text(SUBLINE, "josefin", 25, 400, PAD + 2, 214, t["sub"])
    out.append(p)

    # belt: dotted line linking the four nodes, like the belts in the logo
    y, x0, x1 = 276, PAD + 12, PAD + left_w - 12
    out.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{t["belt"]}" stroke-width="3" '
               f'stroke-dasharray="5 5" stroke-linecap="butt"/>')
    step = (x1 - x0) / (len(NODES) - 1)
    for i, label in enumerate(NODES):
        cx = x0 + i * step
        out.append(f'<circle cx="{cx:.2f}" cy="{y}" r="15" fill="{t["bg"]}"/>')
        out.append(gear(cx, y, 9, t["gear"]))
        anchor = "start" if i == 0 else ("middle" if i < len(NODES) - 1 else "end")
        lx = cx - 14 if i == 0 else (cx + 14 if i == len(NODES) - 1 else cx)
        if anchor == "end":
            _, lw = text(label, "nunito", 12.5, 800, 0, 0, t["label"], tracking=0.14)
            lx -= lw
            anchor = "start"
        p, _ = text(label, "nunito", 12.5, 800, lx, y + 38, t["label"], tracking=0.14, anchor=anchor)
        out.append(p)
    out.append("</svg>")
    path = os.path.join(OUT, f"banner-{theme}.svg")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    print("wrote", os.path.relpath(path, os.path.dirname(OUT)), f"(headline {size}px)")


if __name__ == "__main__":
    for theme in THEMES:
        build(theme)
