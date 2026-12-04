#!/usr/bin/env python3
"""Render the world news of Thursday 3 December 2026 as one image.

Deterministic: fixed strings, fixed bundled fonts, no network, no time,
no randomness. Running it twice writes identical bytes to /output/entry.png.

Usage: python3 main.py   (writes /output/entry.png, and entry.png beside
this file for a quick local preview)
"""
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
    "headline": "Xi and Kim pledge closer ties in Beijing",
    "body": "Kim Jong Un makes his first state visit to China, meeting Xi Jinping "
            "as the two neighbours agree to deepen cooperation.",
}

STORIES = [
    {
        "tag": "WAR IN UKRAINE",
        "headline": "Russian strikes kill 17 across Ukraine",
        "body": "Six die at a Kharkiv bus station and eight in Kyiv. NATO ministers "
                "warn the war could spill over.",
    },
    {
        "tag": "MIDDLE EAST",
        "headline": "Lebanon and Israel hold first direct talks in decades",
        "body": "The two neighbours meet face to face for the first time in decades.",
    },
    {
        "tag": "DISASTER",
        "headline": "Hong Kong fire death toll hits 159",
        "body": "The toll rises as searchers comb the towers after the blaze.",
    },
    {
        "tag": "WASHINGTON",
        "headline": "US halts immigration applications for 19 nations",
        "body": "Washington freezes applications as the administration tightens entry.",
    },
    {
        "tag": "TECHNOLOGY",
        "headline": "Nvidia chief grilled over AI chips reaching China",
        "body": "CEO Jensen Huang and the company's top lawyer face lawmakers on "
                "Capitol Hill.",
    },
    {
        "tag": "AVIATION",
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


def draw_story(draw, x, y, w, story, head_size, body_size, tag_size):
    f_tag = font(SANS_BOLD, tag_size)
    f_head = font(SANS_BOLD, head_size)
    f_body = font(SANS, body_size)
    draw.text((x, y), story["tag"], font=f_tag, fill=RED)
    y += tag_size + 8
    for line in wrap(draw, story["headline"], f_head, w):
        draw.text((x, y), line, font=f_head, fill=INK)
        y += head_size + 4
    y += 2
    for line in wrap(draw, story["body"], f_body, w):
        draw.text((x, y), line, font=f_body, fill=(60, 60, 60))
        y += body_size + 5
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

    # Lead story
    y = 152
    y = draw_story(draw, 36, y, W - 72, LEAD, 40, 24, 20)
    draw.line([36, y + 10, W - 36, y + 10], fill=RULE, width=2)
    y += 26

    # Grid: 2 columns x 3 rows
    col_w = (W - 72 - 28) // 2
    row_h = 218
    for i, story in enumerate(STORIES):
        cx = 36 + (i % 2) * (col_w + 28)
        cy = y + (i // 2) * row_h
        draw_story(draw, cx, cy, col_w, story, 25, 19, 16)
        if i % 2 == 0:
            draw.line([cx + col_w + 14, cy, cx + col_w + 14, cy + row_h - 28],
                      fill=RULE, width=1)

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
