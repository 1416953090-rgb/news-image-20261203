#!/usr/bin/env python3
"""Render the world news of Thursday 3 December 2026 as one image.

Deterministic: fixed strings, fixed bundled fonts, no network, no time,
no randomness. Running it twice writes identical bytes to /output/entry.png.

Usage: python3 render.py   (writes /output/entry.png, and entry.png beside
this file for a quick local preview; main.py then delivers entry.png)
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
MUTED = (90, 90, 90)
RULE = (200, 192, 175)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

LEAD = {
    "tag": "ASIA  ·  DIPLOMACY",
    "icon": "flags",
    "headline": "Xi and Kim pledge closer ties in Beijing",
    "body": "Kim Jong Un makes his first state visit to China, meeting Xi Jinping "
            "as the two neighbours agree to deepen cooperation.",
}

STORIES = [
    {
        "tag": "WAR IN UKRAINE",
        "icon": "burst",
        "headline": "Russian strikes kill 17 across Ukraine",
        "body": "Six die at a Kharkiv bus station and eight in Kyiv. NATO ministers "
                "warn the war could spill over.",
    },
    {
        "tag": "MIDDLE EAST",
        "icon": "talks",
        "headline": "Lebanon and Israel hold first direct talks in decades",
        "body": "The two neighbours meet face to face for the first time in decades.",
    },
    {
        "tag": "DISASTER",
        "icon": "flame",
        "headline": "Hong Kong fire death toll hits 159",
        "body": "The toll rises as searchers comb the towers after the blaze.",
    },
    {
        "tag": "WASHINGTON",
        "icon": "passport",
        "headline": "US halts immigration applications for 19 nations",
        "body": "Washington freezes applications as the administration tightens entry.",
    },
    {
        "tag": "TECHNOLOGY",
        "icon": "chip",
        "headline": "Nvidia chief grilled over AI chips reaching China",
        "body": "CEO Jensen Huang and the company's top lawyer face lawmakers on "
                "Capitol Hill.",
    },
    {
        "tag": "AVIATION",
        "icon": "plane",
        "headline": "Search for long-missing flight MH370 to resume",
        "body": "Malaysia says the hunt for the vanished airliner will restart.",
    },
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


GOLD = (217, 164, 65)
ORANGE = (230, 126, 34)
GREEN = (46, 139, 87)


def draw_icon(draw, kind, x, y, s=54):
    """One small pictogram per story, drawn with plain shapes so each
    story reads at a glance even when the page is shrunk."""
    cx, cy = x + s // 2, y + s // 2
    if kind == "flags":  # two flags side by side: a state visit
        draw.line([x + 10, y + 2, x + 10, y + s - 2], fill=INK, width=3)
        draw.rectangle([x + 10, y + 4, x + 30, y + 18], fill=RED)
        draw.ellipse([x + 14, y + 8, x + 21, y + 15], fill=GOLD)
        draw.line([x + 34, y + 2, x + 34, y + s - 2], fill=INK, width=3)
        draw.rectangle([x + 34, y + 4, x + s - 2, y + 9], fill=NAVY)
        draw.rectangle([x + 34, y + 9, x + s - 2, y + 13], fill=(255, 255, 255))
        draw.rectangle([x + 34, y + 13, x + s - 2, y + 18], fill=RED)
    elif kind == "burst":  # a strike: starburst
        pts = []
        for i in range(24):
            r = s * 0.48 if i % 2 == 0 else s * 0.26
            a = math.pi * i / 12
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        draw.polygon(pts, fill=ORANGE, outline=RED)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
    elif kind == "talks":  # direct talks: two speech bubbles
        draw.rounded_rectangle([x + 2, y + 4, x + 32, y + 26], radius=6,
                               fill=NAVY)
        draw.polygon([(x + 8, y + 26), (x + 16, y + 26), (x + 8, y + 36)],
                     fill=NAVY)
        draw.rounded_rectangle([x + s - 32, y + 28, x + s - 2, y + 50], radius=6,
                               fill=GREEN)
        draw.polygon([(x + s - 16, y + 50), (x + s - 8, y + 50),
                      (x + s - 8, y + s - 2)], fill=GREEN)
        for bx in (x + 10, x + 17, x + 24):
            draw.ellipse([bx - 2, y + 13, bx + 2, y + 17], fill=(255, 255, 255))
        for bx in (x + s - 24, x + s - 17, x + s - 10):
            draw.ellipse([bx - 2, y + 37, bx + 2, y + 41], fill=(255, 255, 255))
    elif kind == "flame":  # the fire
        outer = [(cx, y + 2), (cx + 12, y + 18), (cx + 16, y + 30),
                 (cx + 10, y + s - 6), (cx - 10, y + s - 6), (cx - 16, y + 30),
                 (cx - 8, y + 16)]
        draw.polygon(outer, fill=ORANGE)
        inner = [(cx, y + 20), (cx + 7, y + 32), (cx + 5, y + s - 8),
                 (cx - 5, y + s - 8), (cx - 7, y + 32)]
        draw.polygon(inner, fill=GOLD)
    elif kind == "passport":  # immigration applications frozen
        draw.rounded_rectangle([x + 12, y + 4, x + s - 12, y + s - 4], radius=4,
                               fill=NAVY)
        draw.ellipse([cx - 9, y + 14, cx + 9, y + 32], outline=GOLD, width=2)
        draw.line([x + 18, y + 38, x + s - 18, y + 38], fill=GOLD, width=2)
        draw.line([x + 22, y + 44, x + s - 22, y + 44], fill=GOLD, width=2)
    elif kind == "chip":  # AI chips
        draw.rectangle([x + 14, y + 14, x + s - 14, y + s - 14], fill=INK)
        draw.rectangle([x + 21, y + 21, x + s - 21, y + s - 21], outline=GREEN,
                       width=2)
        for i in range(4):
            px = x + 17 + i * 7
            draw.line([px, y + 6, px, y + 14], fill=INK, width=3)
            draw.line([px, y + s - 14, px, y + s - 6], fill=INK, width=3)
            py = y + 17 + i * 7
            draw.line([x + 6, py, x + 14, py], fill=INK, width=3)
            draw.line([x + s - 14, py, x + s - 6, py], fill=INK, width=3)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=GREEN)
    elif kind == "plane":  # the MH370 search resumes
        body = [(cx, y + 4), (cx + 4, y + 18), (cx + 20, y + 30), (cx + 20, y + 36),
                (cx + 4, y + 32), (cx + 3, y + 44), (cx + 9, y + 50), (cx + 9, y + s - 2),
                (cx - 9, y + s - 2), (cx - 9, y + 50), (cx - 3, y + 44),
                (cx - 4, y + 32), (cx - 20, y + 36), (cx - 20, y + 30),
                (cx - 4, y + 18)]
        draw.polygon(body, fill=NAVY)
        for i in range(5):  # dotted search arc under the plane
            a = math.radians(200 + i * 35)
            px = cx + 24 * math.cos(a)
            py = cy + 24 * math.sin(a)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)


def draw_tracked(draw, x, y, text, fnt, fill, tracking=2):
    """Draw text with extra letter spacing, newspaper-kicker style."""
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def story_height(draw, w, story, head_size, body_size, tag_size):
    """Pixel height a story block needs at the given sizes."""
    f_head = font(SANS_BOLD, head_size)
    f_body = font(SANS, body_size)
    tw = w - 66  # text column, leaving room for the pictogram
    h = tag_size + 8
    h += len(wrap(draw, story["headline"], f_head, tw)) * (head_size + 5)
    h += 2
    h += len(wrap(draw, story["body"], f_body, tw)) * (body_size + 6)
    return h


def draw_story(draw, x, y, w, story, head_size, body_size, tag_size, drop_cap=False):
    f_tag = font(SANS_BOLD, tag_size)
    f_head = font(SANS_BOLD, head_size)
    f_body = font(SANS, body_size)
    tw = w - 66
    draw_icon(draw, story["icon"], x + w - 58, y - 2)
    draw_tracked(draw, x, y, story["tag"], f_tag, RED, tracking=2)
    y += tag_size + 8
    for line in wrap(draw, story["headline"], f_head, tw):
        draw.text((x, y), line, font=f_head, fill=INK)
        y += head_size + 5
    y += 2
    body = story["body"]
    if drop_cap and body:
        cap = body[0]
        f_cap = font(SERIF, body_size * 2 + 14)
        cap_w = draw.textlength(cap, font=f_cap) + 8
        draw.text((x, y - 6), cap, font=f_cap, fill=NAVY)
        first, rest = body[1:], ""
        lines = wrap(draw, first, f_body, tw - cap_w)
        if lines:
            draw.text((x + cap_w, y), lines[0], font=f_body, fill=(60, 60, 60))
            y += body_size + 6
            for line in lines[1:]:
                draw.text((x + cap_w, y), line, font=f_body, fill=(60, 60, 60))
                y += body_size + 6
        return y
    for line in wrap(draw, body, f_body, tw):
        draw.text((x, y), line, font=f_body, fill=(60, 60, 60))
        y += body_size + 6
    return y


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw.rectangle([0, 0, W, 128], fill=NAVY)
    f_title = font(SERIF, 58)
    draw.text((36, 22), "THE WORLD IN ONE PAGE", font=f_title, fill=(255, 255, 255))
    f_date = font(SANS_BOLD, 22)
    draw.text((36, 92), "THURSDAY, 3 DECEMBER 2026", font=f_date, fill=(255, 214, 130))
    f_edition = font(SANS, 20)
    draw.text((W - 36 - draw.textlength("SEVEN STORIES THAT DEFINED THE DAY", font=f_edition), 94),
              "SEVEN STORIES THAT DEFINED THE DAY", font=f_edition, fill=(200, 210, 230))

    # Lead story, with a drop cap on its first body letter
    y = 152
    y = draw_story(draw, 36, y, W - 72, LEAD, 40, 24, 20, drop_cap=True)
    draw.line([36, y + 10, W - 36, y + 10], fill=RULE, width=2)
    y += 26

    # Grid: 2 columns x 3 rows, each row as tall as its taller story,
    # with a horizontal rule between rows like a broadsheet page. Any
    # leftover height is spread evenly between the rows so the grid
    # fills the page down to the footer instead of leaving a gap.
    col_w = (W - 72 - 28) // 2
    rows = [STORIES[r * 2: r * 2 + 2] for r in range(3)]
    heights = [max(story_height(draw, col_w, s, 26, 20, 16) for s in pair)
               for pair in rows]
    grid_bottom = H - 44 - 26
    leftover = grid_bottom - y - sum(heights)
    gap = max(26, leftover // 3)
    for row, pair in enumerate(rows):
        row_h = heights[row]
        for col, story in enumerate(pair):
            cx = 36 + col * (col_w + 28)
            draw_story(draw, cx, y, col_w, story, 26, 20, 16)
            if col == 0:
                draw.line([cx + col_w + 14, y, cx + col_w + 14, y + row_h - 6],
                          fill=RULE, width=1)
        y += row_h + gap
        if row < 2:
            draw.line([36, y - gap // 2, W - 36, y - gap // 2], fill=RULE, width=1)

    # Footer
    fy = H - 44
    draw.line([36, fy - 10, W - 36, fy - 10], fill=RULE, width=2)
    f_foot = font(SANS, 17)
    draw.text((36, fy), "Sources: Reuters, Associated Press, Agence France-Presse",
              font=f_foot, fill=MUTED)
    credit = "make.fun  ·  news-image-20261203"
    draw.text((W - 36 - draw.textlength(credit, font=f_foot), fy), credit,
              font=f_foot, fill=MUTED)
    return img


def main():
    img = render()
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")
    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
