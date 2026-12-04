"""Render entry.png: a one-page illustrated broadsheet of Thursday 3 December 2026.

Layout: masthead + ticker, a "Thursday in numbers" stat strip, three lead
stories with drawn scenes, fourteen smaller story cards in three rows, a
dotted world map with numbered pins, a briefs column, a date-check strip
and a footer. Every story carries named sources and a verification badge
(OFFICIAL = agency data, CONFIRMED = two or more outlets, REPORTED =
single-source or unverified figures). All scenes are drawn with plain
shapes; the render is deterministic.
"""

import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 246, 238)
INK = (26, 26, 26)
NAVY = (16, 32, 56)
RED = (178, 34, 34)
MUTED = (110, 104, 92)
RULE = (196, 186, 166)
GOLD = (217, 164, 65)
ORANGE = (230, 126, 34)
GREEN = (46, 139, 87)
SKY = (174, 205, 226)
SEA = (84, 138, 178)
SAND = (232, 214, 170)
CARD = (255, 253, 248)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


LEADS = [
    {
        "n": 1, "tag": "UKRAINE · WAR", "scene": "mall", "chip": "4 KILLED",
        "headline": "Russian drone strikes Kyiv shopping mall, killing four",
        "body": "A Shahed drone hit the roof of the Oasis mall in Obolon minutes "
                "after an all-clear. A fifth person died elsewhere in Kyiv; 31 "
                "were injured.",
        "why": "Third straight day of daytime strikes on the capital — "
               "Wednesday's attacks killed 24.",
        "sources": "AP · Al Jazeera", "badge": "CONFIRMED",
        "pin": (30.5, 50.4),
    },
    {
        "n": 2, "tag": "GLOBAL · CLIMATE", "scene": "climate", "chip": "+2.05°C",
        "headline": "November crosses 2°C heat mark for first time",
        "body": "Copernicus puts November 2.05°C above pre-industrial levels — "
                "the largest monthly anomaly on record, beating December 2023 "
                "by 0.27°C.",
        "why": "A 'super' El Niño drove the spike; the WMO says it will "
               "persist into 2027.",
        "sources": "Copernicus · WMO", "badge": "OFFICIAL",
        "pin": None,
    },
    {
        "n": 3, "tag": "INDIA · PARLIAMENT", "scene": "parliament", "chip": "177–65",
        "headline": "Upper house backs 850-seat lower house",
        "body": "Lawmakers voted 177–65 to expand the Lok Sabha from 543 seats "
                "and reserve a third for women, clearing Modi's electoral "
                "overhaul.",
        "why": "State assemblies must still ratify; changes target the 2029 "
               "election.",
        "sources": "Reuters · Nikkei", "badge": "CONFIRMED",
        "pin": (77.2, 28.6),
    },
]

SMALL = [
    {"n": 4, "tag": "US · ECONOMY", "scene": "jobless", "chip": "181,000",
     "headline": "US jobless claims fall to lowest since 1969",
     "body": "Weekly filings dropped to 181,000 — a 57-year low, the Labor "
             "Department said.",
     "sources": "US Labor Dept · Reuters", "badge": "OFFICIAL", "pin": (-77.0, 38.9)},
    {"n": 5, "tag": "EUROPE · DIPLOMACY", "scene": "visa", "chip": "8 STEPS",
     "headline": "EU ministers agree to cut Russian visas to a minimum",
     "body": "All 27 interior ministers backed tougher screening and "
             "ex-combatant bans.",
     "sources": "EU Council · Reuters", "badge": "OFFICIAL", "pin": (4.4, 50.8)},
    {"n": 6, "tag": "US · TECH", "scene": "chip", "chip": "'SMUGGLED'",
     "headline": "Huang tells Senate Nvidia chips 'are being smuggled'",
     "body": "In a three-hour grilling, Huang admitted smuggling to China "
             "but denied sharing secrets.",
     "sources": "Al Jazeera · Nikkei", "badge": "CONFIRMED", "pin": (-77.0, 38.9)},
    {"n": 7, "tag": "GAZA · HUMANITARIAN", "scene": "tents", "chip": "22,500 TENTS",
     "headline": "Winter storm floods 22,500 Gaza tents",
     "body": "A five-year-old drowned as rain swamped displacement camps "
             "for a second day.",
     "sources": "Reuters · UN OCHA", "badge": "REPORTED", "pin": (34.3, 31.4)},
    {"n": 8, "tag": "NEPAL · DISASTER", "scene": "nepal", "chip": "3,915",
     "headline": "Nepal declares 3,915 flood missing dead",
     "body": "The August flood's toll rises to 5,366, including 623 "
             "foreigners from 19 countries.",
     "sources": "AFP · NDRRMA", "badge": "CONFIRMED", "pin": (85.3, 27.7)},
    {"n": 9, "tag": "CHINA · N. KOREA", "scene": "train", "chip": "3-DAY VISIT",
     "headline": "Kim wraps up first state visit, takes train home",
     "body": "Kim toured Tianjin's port and a smart dairy plant before "
             "leaving by armoured train.",
     "sources": "Yonhap · KCNA", "badge": "CONFIRMED", "pin": (117.2, 39.1)},
    {"n": 10, "tag": "HONG KONG · DISASTER", "scene": "towers", "chip": "159",
     "headline": "Tower fire toll reaches 159 as search ends",
     "body": "Police finished searching all seven towers; 31 people are "
             "still missing.",
     "sources": "Xinhua · AFP", "badge": "CONFIRMED", "pin": (114.2, 22.4)},
    {"n": 11, "tag": "S. KOREA · JUSTICE", "scene": "court", "chip": "9 YEARS",
     "headline": "Ex-first lady's five-year term finalized",
     "body": "The Supreme Court upheld her gifts-for-favours sentence, "
             "taking her total to nine years.",
     "sources": "Yonhap · Reuters", "badge": "CONFIRMED", "pin": (127.0, 37.5)},
    {"n": 12, "tag": "BRAZIL · POLITICS", "scene": "shield", "chip": "EC 142",
     "headline": "Brazil enacts sweeping security amendment",
     "body": "Amendment 142 creates a security ministry and tougher rules "
             "for crime factions.",
     "sources": "Xinhua · UPI", "badge": "CONFIRMED", "pin": (-47.9, -15.8)},
    {"n": 13, "tag": "AUSTRALIA · DISASTER", "scene": "quake", "chip": "M5.3",
     "headline": "M5.3 quake shakes Queensland coast",
     "body": "The offshore tremor near Mackay was felt 800 km away; no "
             "tsunami threat.",
     "sources": "Geoscience Australia", "badge": "OFFICIAL", "pin": (149.2, -21.1)},
    {"n": 14, "tag": "SPACE · SCIENCE", "scene": "clipper", "chip": "20:14 UTC",
     "headline": "Europa Clipper swings past Earth",
     "body": "NASA's probe skimmed 3,200 km over Africa, stealing speed "
             "for Jupiter.",
     "sources": "NASA · JPL", "badge": "OFFICIAL", "pin": None},
    {"n": 15, "tag": "AFRICA · HUMANITARIAN", "scene": "congo", "chip": "~6,000 FLED",
     "headline": "Thousands flee DR Congo fighting into Burundi",
     "body": "Kabila-led rebels seized towns on the road to Uvira; about "
             "6,000 crossed into Burundi.",
     "sources": "BBC · UNICEF", "badge": "REPORTED", "pin": (29.2, -3.4)},
    {"n": 16, "tag": "MIDDLE EAST · DIPLOMACY", "scene": "talks", "chip": "NEXT WEEK",
     "headline": "Israel–Lebanon military talks set to resume",
     "body": "Israeli media say a US-mediated round meets next week; "
             "Beirut says no invitation yet.",
     "sources": "Jerusalem Post · Naharnet", "badge": "REPORTED", "pin": (35.5, 33.9)},
    {"n": 17, "tag": "SPORT · CHESS", "scene": "chess", "chip": "5–3",
     "headline": "Sindarov holds Gukesh, keeps 5–3 lead",
     "body": "Game 8 in Geneva ended drawn after 41 moves; Sindarov needs "
             "2.5 points for the title.",
     "sources": "FIDE · Times of India", "badge": "CONFIRMED", "pin": (1.0, 43.5)},
]

STATS = [
    ("4", "killed in Kyiv mall drone strike"),
    ("+2.05°C", "November above pre-industrial"),
    ("543→850", "India lower-house seats backed"),
    ("181,000", "US jobless claims, low since 1969"),
    ("3,915", "Nepal missing declared dead"),
    ("20:14 UTC", "Europa Clipper closest approach"),
]

BRIEFS = [
    ("MAURITANIA", "Boat toll rises to 224; 171 survived the 1 Dec sinking", "BBC"),
    ("SRI LANKA", "Cyclone Ditwah toll passes 350; 1.1m in shelters; Bangladesh aid lands", "DMC"),
    ("VATICAN", "Pope Leo calls West Bank church arson 'racist'; Israel arrests 13", "AP"),
    ("US POLICY", "USCIS memo freezes immigration cases from 19 nations", "USCIS"),
    ("CLIMATE", "WMO: El Niño near-certain to last through March", "WMO"),
    ("UKRAINE", "Kyiv declares 4 December a day of mourning", "Ukrainska Pravda"),
]


def _sky(draw, x, y, w, h, top=SKY, ground=None, ground_h=0):
    draw.rectangle([x, y, x + w, y + h], fill=top)
    if ground:
        draw.rectangle([x, y + h - ground_h, x + w, y + h], fill=ground)


def _flame(draw, cx, cy, s, outer=ORANGE, inner=GOLD):
    pts = [(cx, cy - s), (cx + s * 0.55, cy - s * 0.25), (cx + s * 0.7, cy + s * 0.3),
           (cx + s * 0.4, cy + s * 0.8), (cx - s * 0.4, cy + s * 0.8),
           (cx - s * 0.7, cy + s * 0.3), (cx - s * 0.35, cy - s * 0.3)]
    draw.polygon(pts, fill=outer)
    pts2 = [(cx, cy - s * 0.25), (cx + s * 0.3, cy + s * 0.25),
            (cx + s * 0.2, cy + s * 0.75), (cx - s * 0.2, cy + s * 0.75),
            (cx - s * 0.3, cy + s * 0.25)]
    draw.polygon(pts2, fill=inner)


def scene(draw, kind, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    if kind == "mall":
        _sky(draw, x, y, w, h, ground=(120, 116, 108), ground_h=h // 6)
        bx, bw, bh = x + w // 6, w * 2 // 3, h * 3 // 5
        by = y + h - h // 6 - bh
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(226, 222, 214), outline=INK, width=2)
        for r in range(3):
            for c in range(6):
                wx = bx + 8 + c * (bw - 16) // 6
                wy = by + 8 + r * (bh - 16) // 3
                draw.rectangle([wx, wy, wx + (bw - 16) // 6 - 5, wy + (bh - 16) // 3 - 5],
                               fill=(70, 90, 110))
        draw.polygon([(bx + bw // 2 - 14, by), (bx + bw // 2 + 14, by),
                      (bx + bw // 2, by + 16)], fill=RED)
        _flame(draw, bx + bw // 2, by + 26, 16)
        for i in range(5):  # drone trajectory
            px = x + w - 52 - i * 15
            py = y + 12 + i * 6
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
        dx, dy = x + w - 46, y + 8
        draw.polygon([(dx, dy), (dx + 16, dy + 6), (dx, dy + 12), (dx - 7, dy + 6)], fill=INK)
        draw.rectangle([x + 8, y + h - h // 6 - 14, x + 42, y + h - h // 6], fill=RED)
        draw.rectangle([x + 32, y + h - h // 6 - 9, x + 42, y + h - h // 6 - 4], fill=(220, 232, 240))
        draw.ellipse([x + 12, y + h - h // 6 - 4, x + 20, y + h - h // 6 + 4], fill=INK)
        draw.ellipse([x + 30, y + h - h // 6 - 4, x + 38, y + h - h // 6 + 4], fill=INK)
    elif kind == "climate":
        _sky(draw, x, y, w, h, top=(240, 236, 224))
        base = y + h - 12
        vals = [0.25, 0.32, 0.3, 0.42, 0.5, 0.62, 0.78, 1.0]
        cols = [(70, 120, 180), (80, 140, 180), (90, 155, 175), (120, 170, 150),
                (180, 180, 110), (220, 160, 80), (235, 120, 60), (200, 50, 40)]
        bw = (w - 70) // 8
        for i, v in enumerate(vals):
            bh = int((h - 30) * v)
            draw.rectangle([x + 10 + i * bw, base - bh, x + 10 + i * bw + bw - 4, base],
                           fill=cols[i])
        ly = base - int((h - 30) * 0.85)
        for i in range(0, w - 60, 10):
            draw.line([x + 8 + i, ly, x + 14 + i, ly], fill=RED, width=2)
        tx = x + w - 30
        draw.rounded_rectangle([tx, y + 8, tx + 12, base - 6], radius=6,
                               outline=INK, width=2)
        draw.rectangle([tx + 3, base - int((h - 30) * 0.92), tx + 9, base - 6], fill=RED)
        draw.ellipse([tx - 2, base - 14, tx + 14, base + 2], fill=RED)
    elif kind == "parliament":
        _sky(draw, x, y, w, h, top=(226, 232, 240), ground=SAND, ground_h=h // 7)
        bx, bw = x + w // 8, w // 3
        by = y + h - h // 7 - h // 2
        draw.rectangle([bx, by + 16, bx + bw, by + h // 2], fill=(214, 192, 150), outline=INK, width=2)
        draw.pieslice([bx + bw // 4, by - 6, bx + bw * 3 // 4, by + 30], 180, 360,
                      fill=(196, 168, 120), outline=INK, width=2)
        for i in range(4):
            px = bx + 8 + i * (bw - 16) // 4
            draw.line([px, by + 22, px, by + h // 2 - 4], fill=INK, width=2)
        sx, sy = x + w * 3 // 5, y + h - h // 7 - 4
        for ring, (rad, cnt) in enumerate([(w // 6, 9), (w // 6 - 14, 7), (w // 6 - 28, 5)]):
            for i in range(cnt):
                a = math.pi * (0.08 + 0.84 * i / max(cnt - 1, 1))
                px = sx + rad * math.cos(a)
                py = sy - rad * 0.62 * math.sin(a)
                draw.ellipse([px - 3, py - 3, px + 3, py + 3],
                             fill=ORANGE if ring == 0 else NAVY)
    elif kind == "jobless":
        _sky(draw, x, y, w, h, top=(240, 236, 224))
        base = y + h - 10
        vals = [1.0, 0.88, 0.8, 0.66, 0.55, 0.4, 0.28]
        bw = (w - 24) // 7
        pts = []
        for i, v in enumerate(vals):
            bh = int((h - 24) * v)
            draw.rectangle([x + 10 + i * bw, base - bh, x + 10 + i * bw + bw - 4, base],
                           fill=GREEN if i == 6 else (110, 140, 110))
            pts.append((x + 10 + i * bw + bw // 2, base - bh - 4))
        draw.line(pts, fill=RED, width=2)
    elif kind == "visa":
        _sky(draw, x, y, w, h, top=(226, 232, 240))
        draw.rounded_rectangle([cx - 26, y + 8, cx + 26, y + h - 8], radius=5, fill=NAVY)
        draw.ellipse([cx - 11, y + 18, cx + 11, y + 40], outline=GOLD, width=2)
        draw.line([cx - 15, y + h - 26, cx + 15, y + h - 26], fill=GOLD, width=2)
        draw.line([cx - 11, y + h - 18, cx + 11, y + h - 18], fill=GOLD, width=2)
        r = min(w, h) // 3
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=5)
        draw.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7], fill=RED, width=5)
    elif kind == "chip":
        _sky(draw, x, y, w, h, top=(30, 36, 48))
        for i in range(3):
            px = x + 10 + i * 12
            draw.rectangle([px, y + 12, px + 6, y + h - 12], fill=(120, 130, 145))
            px2 = x + w - 16 - i * 12
            draw.rectangle([px2, y + 12, px2 + 6, y + h - 12], fill=(120, 130, 145))
        s = min(w, h) // 2
        draw.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], fill=INK,
                       outline=GREEN, width=2)
        draw.rectangle([cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4], outline=GREEN, width=2)
        for i in range(4):
            px = cx - s // 2 + 6 + i * (s - 12) // 3
            draw.line([px, cy - s // 2 - 8, px, cy - s // 2], fill=GREEN, width=2)
            draw.line([px, cy + s // 2, px, cy + s // 2 + 8], fill=GREEN, width=2)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=GREEN)
    elif kind == "tents":
        _sky(draw, x, y, w, h, top=(150, 165, 180), ground=(96, 104, 112), ground_h=h // 4)
        for i in range(3):
            tx = x + 10 + i * (w - 20) // 3
            tw = (w - 20) // 3 - 6
            ty = y + h - h // 4
            draw.polygon([(tx, ty), (tx + tw // 2, ty - h // 3), (tx + tw, ty)],
                         fill=(240, 240, 238), outline=INK, width=1)
            draw.polygon([(tx + tw // 2 - 6, ty), (tx + tw // 2, ty - h // 6),
                          (tx + tw // 2 + 6, ty)], fill=(60, 60, 60))
        for i in range(14):
            rx = x + 6 + (i * 37) % (w - 12)
            ry = y + 4 + (i * 23) % (h // 2)
            draw.line([rx, ry, rx - 3, ry + 9], fill=(210, 225, 240), width=2)
        draw.ellipse([x + w // 3, y + h - 12, x + w * 2 // 3, y + h - 3], fill=SEA)
    elif kind == "nepal":
        _sky(draw, x, y, w, h, top=(200, 220, 238))
        peaks = [(x + 4, y + h - 18, x + w // 3, y + 10, x + w * 3 // 5, y + h - 18),
                 (x + w // 3, y + h - 18, x + w * 3 // 5, y + 16, x + w - 6, y + h - 18)]
        for p in peaks:
            draw.polygon(p, fill=(120, 130, 145), outline=INK, width=1)
            draw.polygon([(p[2] - 9, p[3] + 12), (p[2], p[3]), (p[2] + 9, p[3] + 12)],
                         fill=(255, 255, 255))
        wave = [(x + i * 8, y + h - 12 + int(4 * math.sin(i * 0.9))) for i in range(w // 8 + 1)]
        draw.line(wave, fill=SEA, width=3)
        draw.rectangle([x, y + h - 9, x + w, y + h], fill=SEA)
    elif kind == "train":
        _sky(draw, x, y, w, h, top=(214, 228, 240), ground=(120, 116, 108), ground_h=10)
        ty = y + h - 10 - h // 3
        draw.rounded_rectangle([x + 8, ty, x + w - 8, ty + h // 3], radius=6,
                               fill=(46, 84, 52), outline=INK, width=2)
        draw.rectangle([x + 8, ty + h // 6, x + w - 8, ty + h // 6 + 4], fill=GOLD)
        for i in range(5):
            wx = x + 16 + i * (w - 32) // 5
            draw.rectangle([wx, ty + 4, wx + (w - 32) // 5 - 6, ty + max(8, h // 6)],
                           fill=(220, 232, 240))
        for i in range(4):
            wx = x + 18 + i * (w - 36) // 3
            draw.ellipse([wx, y + h - 12, wx + 9, y + h - 3], fill=INK)
        draw.line([x + 12, y + 6, x + 12, ty], fill=INK, width=2)
        draw.rectangle([x + 12, y + 6, x + 30, y + 16], fill=RED)
        draw.line([x + w - 30, y + 6, x + w - 30, ty], fill=INK, width=2)
        draw.rectangle([x + w - 30, y + 6, x + w - 12, y + 10], fill=NAVY)
        draw.rectangle([x + w - 30, y + 10, x + w - 12, y + 13], fill=(255, 255, 255))
        draw.rectangle([x + w - 30, y + 13, x + w - 12, y + 16], fill=RED)
    elif kind == "towers":
        _sky(draw, x, y, w, h, top=(60, 58, 66), ground=(40, 38, 42), ground_h=8)
        for i, th in enumerate([h * 3 // 4, h - 16, h * 2 // 3]):
            tx = x + 12 + i * (w - 24) // 3
            tw = (w - 24) // 3 - 8
            draw.rectangle([tx, y + h - 8 - th, tx + tw, y + h - 8],
                           fill=(52, 50, 56), outline=(150, 145, 140), width=1)
            for r in range(5):
                for c in range(3):
                    wx = tx + 5 + c * (tw - 10) // 3
                    wy = y + h - 8 - th + 6 + r * (th - 12) // 5
                    draw.rectangle([wx, wy, wx + max(2, (tw - 10) // 3 - 4),
                                    wy + max(2, (th - 12) // 5 - 4)],
                                   fill=(200, 170, 90) if (r + c + i) % 3 == 0 else (30, 28, 32))
        _flame(draw, x + w // 2, y + 22, 15)
    elif kind == "court":
        _sky(draw, x, y, w, h, top=(226, 232, 240), ground=SAND, ground_h=8)
        draw.polygon([(x + 10, y + 14), (cx, y + 4), (x + w - 10, y + 14)], fill=NAVY)
        draw.rectangle([x + 10, y + 14, x + w - 10, y + 18], fill=NAVY)
        for i in range(5):
            px = x + 16 + i * (w - 32) // 4
            draw.rectangle([px, y + 20, px + 6, y + h - 12], fill=(214, 208, 196), outline=INK, width=1)
        draw.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 8], fill=NAVY)
        draw.line([cx, y + 20, cx, y + 28], fill=INK, width=2)
        draw.line([cx - 14, y + 24, cx + 14, y + 24], fill=INK, width=2)
        draw.pieslice([cx - 20, y + 24, cx - 8, y + 34], 0, 180, fill=GOLD)
        draw.pieslice([cx + 8, y + 24, cx + 20, y + 34], 0, 180, fill=GOLD)
    elif kind == "shield":
        _sky(draw, x, y, w, h, top=(220, 236, 222))
        sw, sh = min(w, h) * 3 // 5, min(w, h) * 3 // 4
        sx, sy = cx - sw // 2, cy - sh // 2
        pts = [(sx, sy), (sx + sw, sy), (sx + sw, sy + sh // 2),
               (cx, sy + sh), (sx, sy + sh // 2)]
        draw.polygon(pts, fill=GREEN, outline=NAVY, width=2)
        draw.line([cx - sw // 4, cy, cx - sw // 12, cy + sh // 5], fill=(255, 255, 255), width=4)
        draw.line([cx - sw // 12, cy + sh // 5, cx + sw // 4, cy - sh // 6], fill=(255, 255, 255), width=4)
    elif kind == "quake":
        _sky(draw, x, y, w, h, top=(226, 232, 240), ground=(150, 140, 120), ground_h=12)
        hx, hw = x + 12, w // 3
        hy = y + h - 12 - h // 3
        draw.rectangle([hx, hy, hx + hw, y + h - 12], fill=(240, 238, 232), outline=INK, width=2)
        draw.polygon([(hx - 4, hy), (hx + hw // 2, hy - 14), (hx + hw + 4, hy)], fill=RED)
        draw.rectangle([hx + hw // 2 - 6, y + h - 26, hx + hw // 2 + 6, y + h - 12], fill=NAVY)
        pts = []
        for i in range(16):
            px = x + w // 2 + i * (w // 2 - 8) // 15
            amp = [0, 2, -3, 8, -10, 14, -16, 12, -8, 5, -3, 2, -1, 0, 0, 0][i]
            pts.append((px, cy + amp))
        draw.line(pts, fill=RED, width=2)
        draw.line([x + w // 2, cy, x + w - 6, cy], fill=MUTED, width=1)
    elif kind == "clipper":
        _sky(draw, x, y, w, h, top=(18, 24, 40))
        for i in range(18):
            sx = x + (i * 53) % w
            sy = y + (i * 29) % (h // 2)
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 228, 240))
        draw.pieslice([x + w // 4, y + h - 26, x + w * 3 // 4, y + h + 30], 180, 360, fill=SEA)
        draw.pieslice([x + w // 4 + 10, y + h - 20, x + w * 3 // 4 - 14, y + h + 22], 190, 320,
                      fill=GREEN)
        for i in range(7):
            px = x + 10 + i * (w - 20) // 6
            py = y + h - 30 - int(14 * math.sin(math.pi * i / 6))
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=GOLD)
        draw.rectangle([cx - 4, y + 16, cx + 4, y + 30], fill=(200, 205, 215))
        draw.rectangle([cx - 26, y + 19, cx - 6, y + 27], fill=(70, 110, 170))
        draw.rectangle([cx + 6, y + 19, cx + 26, y + 27], fill=(70, 110, 170))
        draw.ellipse([cx - 7, y + 10, cx + 7, y + 20], outline=(200, 205, 215), width=2)
    elif kind == "congo":
        _sky(draw, x, y, w, h, top=(214, 228, 240))
        draw.polygon([(x, y + h), (x, y + h // 2), (x + w // 3, y + h // 4),
                      (x + w * 2 // 3, y + h // 2), (x + w, y + h // 3), (x + w, y + h)],
                     fill=(96, 130, 84))
        draw.rectangle([x, y + h - 14, x + w, y + h], fill=SEA)
        for i in range(5):
            px = x + 16 + i * (w - 32) // 4
            py = y + h - 26 - (i % 2) * 8
            draw.ellipse([px - 3, py - 8, px + 3, py - 2], fill=INK)
            draw.line([px, py - 2, px, py + 6], fill=INK, width=2)
            draw.line([px, py + 6, px - 4, py + 12], fill=INK, width=2)
            draw.line([px, py + 6, px + 4, py + 12], fill=INK, width=2)
    elif kind == "talks":
        _sky(draw, x, y, w, h, top=(226, 232, 240))
        draw.rectangle([cx - w // 4, cy + 6, cx + w // 4, cy + 12], fill=(120, 90, 60))
        draw.line([cx - w // 4 + 4, cy + 12, cx - w // 4 + 4, cy + 24], fill=(120, 90, 60), width=3)
        draw.line([cx + w // 4 - 4, cy + 12, cx + w // 4 - 4, cy + 24], fill=(120, 90, 60), width=3)
        draw.line([cx - w // 4, cy - 18, cx - w // 4, cy + 6], fill=INK, width=2)
        draw.rectangle([cx - w // 4, cy - 18, cx - w // 4 + 18, cy - 12], fill=(255, 255, 255))
        draw.rectangle([cx - w // 4, cy - 12, cx - w // 4 + 18, cy - 10], fill=SEA)
        draw.rectangle([cx - w // 4, cy - 10, cx - w // 4 + 18, cy - 6], fill=(255, 255, 255))
        draw.line([cx + w // 4, cy - 18, cx + w // 4, cy + 6], fill=INK, width=2)
        draw.rectangle([cx + w // 4 - 18, cy - 18, cx + w // 4, cy - 15], fill=RED)
        draw.rectangle([cx + w // 4 - 18, cy - 15, cx + w // 4, cy - 12], fill=(255, 255, 255))
        draw.rectangle([cx + w // 4 - 18, cy - 12, cx + w // 4, cy - 9], fill=GREEN)
        draw.rounded_rectangle([cx - 26, y + 6, cx - 4, y + 20], radius=4, fill=NAVY)
        draw.rounded_rectangle([cx + 4, y + 6, cx + 26, y + 20], radius=4, fill=GREEN)
    elif kind == "chess":
        _sky(draw, x, y, w, h, top=(240, 236, 224))
        bx, by = cx - h // 2 + 6, y + 6
        cell = (h - 12) // 4
        for r in range(4):
            for c in range(4):
                fill = (240, 230, 205) if (r + c) % 2 == 0 else (150, 110, 70)
                draw.rectangle([bx + c * cell, by + r * cell,
                                bx + (c + 1) * cell, by + (r + 1) * cell], fill=fill)
        kx, ky = bx + cell * 2, by + cell
        draw.polygon([(kx + 2, ky + cell * 2 - 2), (kx + 2, ky + cell // 2),
                      (kx + cell - 4, ky + 2), (kx + cell, ky + cell // 2),
                      (kx + cell - 2, ky + cell * 2 - 2)], fill=INK)
        draw.ellipse([kx + cell - 8, ky + 4, kx + cell - 3, ky + 9], fill=(240, 230, 205))


LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-74, 40), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21),
     (-87, 21), (-83, 9), (-79, 9), (-83, 15), (-92, 15), (-97, 16), (-105, 20),
     (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54),
     (-140, 60), (-152, 60), (-162, 61)],
    # Greenland
    [(-58, 64), (-44, 60), (-32, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80), (-58, 76)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39), (-65, -41),
     (-67, -46), (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-73, -37),
     (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 49), (1, 51), (5, 53), (8, 55), (10, 57), (18, 56),
     (21, 59), (24, 59), (28, 60), (30, 62), (28, 66), (33, 69), (45, 68), (60, 69),
     (75, 72), (90, 75), (105, 77), (120, 73), (135, 72), (150, 70), (165, 69),
     (178, 66), (170, 60), (162, 58), (156, 52), (142, 50), (141, 45), (135, 35),
     (129, 33), (122, 31), (120, 25), (110, 20), (108, 12), (105, 9), (103, 1),
     (100, 6), (98, 10), (94, 17), (91, 22), (88, 22), (80, 13), (77, 8), (72, 20),
     (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (43, 12), (39, 21),
     (35, 28), (34, 31), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (12, 44),
     (7, 44), (3, 43), (0, 39), (-2, 37)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (41, -2), (40, -10), (37, -18), (35, -24),
     (31, -29), (26, -34), (19, -35), (17, -32), (15, -27), (13, -18), (12, -6),
     (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21),
     (-13, 27), (-9, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (141, -13), (142, -17), (140, -18), (136, -15), (135, -12),
     (132, -11), (126, -14), (122, -17), (118, -20), (114, -22)],
    # Indonesia / Papua (coarse)
    [(95, 5), (102, -2), (108, -6), (115, -8), (122, -10), (130, -8), (138, -5),
     (146, -6), (147, -9), (140, -8), (132, -10), (124, -11), (116, -9), (108, -7),
     (100, 0), (96, 3)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42),
     (139, 38), (135, 34), (131, 32)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-8, 55), (-6, 52)],
    # New Zealand
    [(167, -45), (172, -41), (174, -37), (178, -37), (176, -40), (174, -41), (169, -46)],
]


def _in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            xin = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < xin:
                inside = not inside
    return inside


def draw_map(draw, x, y, w, h, stories):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 242, 240), outline=RULE, width=1)
    lon0, lon1, lat0, lat1 = -180, 180, 80, -60
    step = 5
    cols, rows = w // step, h // step
    for r in range(rows):
        lat = lat0 - (r + 0.5) * (lat0 - lat1) / rows
        for c in range(cols):
            lon = lon0 + (c + 0.5) * (lon1 - lon0) / cols
            if any(_in_poly(lon, lat, p) for p in LAND):
                px, py = x + c * step + 1, y + r * step + 1
                draw.ellipse([px, py, px + 2, py + 2], fill=(150, 160, 150))

    def xy(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat0 - lat) / (lat0 - lat1) * h)

    f_pin = font(SANS_BOLD, 8)
    for s in stories:
        if not s["pin"]:
            continue
        px, py = xy(*s["pin"])
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        t = str(s["n"])
        draw.text((px - draw.textlength(t, font=f_pin) / 2, py - 4), t,
                  font=f_pin, fill=(255, 255, 255))
    px, py = xy(-15, -5)  # Clipper closest approach, west of Africa
    draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=NAVY, outline=(255, 255, 255), width=1)
    draw.text((px - draw.textlength("14", font=f_pin) / 2, py - 4), "14",
              font=f_pin, fill=(255, 255, 255))


BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": (176, 116, 32)}


def draw_badge(draw, x, y, text):
    f = font(SANS_BOLD, 9)
    w = draw.textlength(text, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=BADGE_FILL[text])
    draw.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def draw_card(draw, x, y, w, h, s, lead=False):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    sh = 84 if lead else 36
    simg = Image.new("RGB", (w - 2, sh), PAPER)
    scene(ImageDraw.Draw(simg), s["scene"], 0, 0, w - 2, sh)
    draw._image.paste(simg, (x + 1, y + 1))
    f_num = font(SANS_BOLD, 11 if lead else 9)
    r = 10 if lead else 8
    draw.ellipse([x + 5, y + 5, x + 5 + 2 * r, y + 5 + 2 * r], fill=RED,
                 outline=(255, 255, 255), width=1)
    t = str(s["n"])
    draw.text((x + 5 + r - draw.textlength(t, font=f_num) / 2, y + 5 + r - 6), t,
              font=f_num, fill=(255, 255, 255))
    f_chip = font(SANS_BOLD, 10 if lead else 8)
    cw = draw.textlength(s["chip"], font=f_chip) + 10
    draw.rounded_rectangle([x + w - cw - 5, y + 5, x + w - 5, y + 5 + (16 if lead else 13)],
                           radius=3, fill=RED)
    draw.text((x + w - cw, y + 7), s["chip"], font=f_chip, fill=(255, 255, 255))
    ty = y + sh + 5
    f_tag = font(SANS_BOLD, 11 if lead else 9)
    draw.text((x + 8, ty), s["tag"], font=f_tag, fill=RED)
    ty += 14 if lead else 11
    f_head = font(SERIF, 19 if lead else 13)
    for line in wrap(draw, s["headline"], f_head, w - 16)[:2 if lead else 3]:
        draw.text((x + 8, ty), line, font=f_head, fill=INK)
        ty += 22 if lead else 15
    ty += 2
    f_body = font(SANS, 12 if lead else 10)
    line_h = 15 if lead else 12
    max_lines = max(2, (y + h - 19 - ty) // line_h)
    for line in wrap(draw, s["body"], f_body, w - 16)[:max_lines]:
        draw.text((x + 8, ty), line, font=f_body, fill=(60, 58, 54))
        ty += line_h
    if lead:
        ty += 3
        f_why = font(SANS_BOLD, 11)
        draw.text((x + 8, ty), "WHY IT MATTERS", font=font(SANS_BOLD, 9), fill=NAVY)
        ty += 12
        for line in wrap(draw, s["why"], font(SANS, 11), w - 16)[:2]:
            draw.text((x + 8, ty), line, font=font(SANS, 11), fill=(60, 58, 54))
            ty += 13
    fy = y + h - 17
    draw.text((x + 8, fy + 1), s["sources"], font=font(SANS, 9 if lead else 8), fill=MUTED)
    bw = draw.textlength(s["badge"], font=font(SANS_BOLD, 9)) + 10
    draw_badge(draw, x + w - bw - 6, fy, s["badge"])


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 16

    # Masthead
    draw.rectangle([0, 0, W, 90], fill=NAVY)
    draw.text((M, 8), "THE WORLD IN ONE DAY", font=font(SANS_BOLD, 13), fill=(200, 210, 230))
    meta = "17 DRAWN STORIES · 6 IN BRIEF · SOURCES ON EVERY STORY"
    draw.text((W - M - draw.textlength(meta, font=font(SANS, 11)), 9), meta,
              font=font(SANS, 11), fill=(200, 210, 230))
    draw.text((M, 24), "Thursday 3 December 2026", font=font(SERIF, 44), fill=(255, 255, 255))
    ticker = "Kyiv mall hit  ·  November breaks 2°C  ·  India backs 850-seat house  ·  Europa Clipper flies past Earth"
    draw.text((M, 72), ticker, font=font(SANS_BOLD, 13), fill=(255, 214, 130))

    # Stat strip
    y = 90
    draw.rectangle([0, y, W, y + 54], fill=(246, 240, 226))
    draw.text((M, y + 6), "THURSDAY", font=font(SANS_BOLD, 11), fill=RED)
    draw.text((M, y + 20), "IN NUMBERS", font=font(SANS_BOLD, 11), fill=RED)
    sx = M + 96
    sw = (W - M - sx) // 6
    for i, (num, label) in enumerate(STATS):
        x = sx + i * sw
        if i:
            draw.line([x - 6, y + 8, x - 6, y + 46], fill=RULE, width=1)
        draw.text((x, y + 5), num, font=font(SERIF, 19), fill=NAVY)
        for j, line in enumerate(wrap(draw, label, font(SANS, 9), sw - 12)[:2]):
            draw.text((x, y + 30 + j * 11), line, font=font(SANS, 9), fill=(80, 76, 68))

    # Leads
    y = 152
    lw = (W - 2 * M - 16) // 3
    for i, s in enumerate(LEADS):
        draw_card(draw, M + i * (lw + 8), y, lw, 262, s, lead=True)

    # Small rows: 5 + 5 + 4
    y = 422
    rows = [SMALL[0:5], SMALL[5:10], SMALL[10:14]]
    for row in rows:
        cw = (W - 2 * M - 8 * (len(row) - 1)) // len(row)
        for i, s in enumerate(row):
            draw_card(draw, M + i * (cw + 8), y, cw, 152, s)
        y += 160

    # Bottom: map + briefs
    y = 900
    draw.text((M, y), "THE DAY ON THE MAP", font=font(SANS_BOLD, 11), fill=NAVY)
    draw_map(draw, M, y + 15, 308, 72, LEADS + SMALL)
    bx = M + 320
    draw.text((bx, y), "ALSO ON THURSDAY 3 DECEMBER", font=font(SANS_BOLD, 11), fill=NAVY)
    rt = "6 MORE STORIES · ALL SOURCED"
    draw.text((W - M - draw.textlength(rt, font=font(SANS, 9)), y + 2), rt,
              font=font(SANS, 9), fill=MUTED)
    bw2 = (W - M - bx - 12) // 2
    for i, (tag, text, src) in enumerate(BRIEFS):
        col, rowi = i % 2, i // 2
        x = bx + col * (bw2 + 12)
        yy = y + 16 + rowi * 26
        draw.text((x, yy), tag, font=font(SANS_BOLD, 9), fill=RED)
        tw = draw.textlength(tag, font=font(SANS_BOLD, 9)) + 6
        lines = wrap(draw, text + " — " + src, font(SANS, 10), bw2 - tw)
        for j, line in enumerate(lines[:2]):
            draw.text((x + tw, yy + j * 12), line, font=font(SANS, 10), fill=(60, 58, 54))

    # Date-check strip
    y = 990
    draw.rectangle([0, y, W, y + 18], fill=(250, 238, 232))
    dc = ("DATE CHECK — Hong Kong's fire began 26 Nov: today the tower search ended · "
          "Nepal's flood was 26 Aug: today the missing were declared dead · "
          "Kim arrived 1 Dec: today he left")
    draw.text((M, y + 4), dc, font=font(SANS, 10), fill=(120, 60, 50))

    # Footer
    draw.text((M, 1009),
              "Every story above happened or broke on Thursday 3 December 2026. Scenes are drawn, not photographs.",
              font=font(SANS, 9), fill=MUTED)
    leg = "OFFICIAL = agency data · CONFIRMED = 2+ outlets · REPORTED = single-source"
    draw.text((W - M - draw.textlength(leg, font=font(SANS, 9)), 1009), leg,
              font=font(SANS, 9), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    render()
