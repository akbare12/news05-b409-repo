#!/usr/bin/env python3
"""Render the 5 Dec 2026 world-news sheet (1024x1024) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W = H = 1024
BG = (246, 239, 227); INK = (24, 32, 40); TEAL = (13, 43, 51)
TEAL2 = (18, 64, 74); RED = (196, 48, 49); GOLD = (222, 164, 55)
CREAM = (250, 246, 238); MUT = (96, 104, 110); LINE = (205, 196, 178)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")

def wrap(text, font, width, max_lines=3):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
            if len(lines) == max_lines: break
    if cur and len(lines) < max_lines: lines.append(cur)
    return lines[:max_lines]

def text(x, y, s, font, fill=INK, anchor="la", spacing=2):
    d.multiline_text((x, y), s, font=font, fill=fill, anchor=anchor, spacing=spacing)

def wrapped(x, y, s, font, width, fill=INK, lh=15, max_lines=3):
    for i, ln in enumerate(wrap(s, font, width, max_lines)):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(wrap(s, font, width, max_lines)) * lh

def pill(x, y, label, dark=False):
    col = {"CONFIRMED": (28, 122, 74), "REPORTED": (176, 116, 18),
           "CLAIM": (150, 52, 120)}[label]
    f = F(COND, 10); w = d.textlength(label, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], 7, fill=col)
    d.text((x + w / 2, y + 7), label, font=f, fill=(255, 255, 255), anchor="mm")
    return x + w

def badge(x, y, num, col=RED):
    d.ellipse([x, y, x + 24, y + 24], fill=col, outline=(255, 255, 255), width=2)
    d.text((x + 12, y + 12), str(num), font=F(BOLD, 12), fill=(255, 255, 255), anchor="mm")

# ---------- masthead ----------
d.rectangle([0, 0, W, 100], fill=(250, 246, 238))
d.rectangle([0, 100, W, 124], fill=TEAL)
d.text((18, 12), "THE WORLD IN ONE DAY  •  GLOBAL NEWS SHEET", font=F(COND, 14), fill=RED)
d.text((16, 36), "Saturday 5 December 2026", font=F(SERIF, 40), fill=TEAL)
d.rounded_rectangle([756, 12, 1006, 88], 8, outline=RED, width=2)
text(881, 18, "29 STORIES\n13 PICTURED\n7 KEY NUMBERS", F(BOLD, 16), INK, "ma", 4)
ticker = ("KYIV BARRAGE  •  GAMBIA VOTES WITH MARBLES  •  FORT HOOD EXECUTION SET  •  "
          "F-16 DOWN NEAR HORMUZ  •  FUJIAN TUNNEL FIRE KILLS 26  •  BITCOIN BELOW $50K")
d.text((14, 105), ticker, font=F(COND, 14), fill=(255, 255, 255))

# ---------- KPI strip ----------
KPIS = [("1.15M", "Gambia voters"), ("123", "drones over Kyiv"),
        ("25", "cruise missiles"), ("26", "dead in Fujian"),
        ("5 + ~30", "Reko Diq killed/hostages"), ("1961", "last US execution"),
        ("3rd", "night over Riyadh")]
kw = W / 7
for i, (big, small) in enumerate(KPIS):
    x = i * kw
    d.rectangle([x + 3, 130, x + kw - 3, 172], fill=TEAL2, outline=TEAL)
    d.text((x + kw / 2, 133), big, font=F(BOLD, 20), fill=GOLD, anchor="ma")
    text(x + kw / 2, 155, small, F(SANS, 10), CREAM, "ma", 0)

# ---------- flat scene painter ----------
def sky(x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([x, y + i, x + w, y + i], fill=c)

def buildings(x, y, w, h, col, seed=3):
    bw = w // 7
    for i in range(7):
        bh = h * (0.35 + ((i * seed) % 5) * 0.11)
        d.rectangle([x + i * bw + 2, y + h - bh, x + (i + 1) * bw - 2, y + h], fill=col)
        for r in range(3):
            for cc in range(2):
                if (i + r + cc) % 2 == 0:
                    d.rectangle([x + i * bw + 6 + cc * 9, y + h - bh + 7 + r * 12,
                                 x + i * bw + 11 + cc * 9, y + h - bh + 12 + r * 12],
                                fill=(255, 214, 120))

def scene(kind, x, y, w, h):
    d.save() if hasattr(d, "save") else None
    if kind == "kyiv":
        sky(x, y, w, h, (16, 24, 54), (70, 60, 90))
        d.ellipse([x + w - 42, y + 8, x + w - 16, y + 34], fill=(240, 235, 210))
        for i in range(9):
            px, py = x + 14 + i * (w - 30) / 8, y + 14 + (i % 3) * 13
            d.line([px - 7, py, px + 7, py], fill=(255, 190, 90), width=2)
            d.line([px, py - 5, px, py + 5], fill=(255, 190, 90), width=2)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 120, 70))
        buildings(x, y + h * 0.42, w, h * 0.58, (22, 28, 44), 3)
        d.polygon([(x + w * .45, y + h), (x + w * .58, y + h * .55), (x + w * .66, y + h)],
                  fill=(255, 150, 60))
    elif kind == "gambia":
        sky(x, y, w, h, (120, 190, 225), (245, 220, 160))
        d.ellipse([x + 12, y + 8, x + 46, y + 42], fill=(255, 205, 70))
        d.rectangle([x, y + h * .72, x + w, y + h], fill=(196, 150, 90))
        bx, by = x + w * .30, y + h * .34
        d.rounded_rectangle([bx, by, bx + w * .42, by + h * .42], 6, fill=(240, 240, 235),
                            outline=TEAL, width=3)
        d.rectangle([bx + 8, by + 8, bx + w * .42 - 8, by + 18], fill=TEAL)
        for i, c in enumerate([RED, GOLD, (40, 130, 90), (60, 90, 180)]):
            cx = bx + 18 + i * (w * .42 - 30) / 3
            d.ellipse([cx - 8, by + h * .42 - 20, cx + 8, by + h * .42 - 4], fill=c)
        d.ellipse([x + w * .52, y + 12, x + w * .52 + 20, y + 32], fill=RED)
        for i in range(4):
            px = x + 14 + i * (w - 28) / 3
            d.ellipse([px - 6, y + h * .80, px + 6, y + h * .80 + 12], fill=(90, 60, 40))
            d.rectangle([px - 7, y + h * .80 + 12, px + 7, y + h], fill=(50, 90, 130))
    elif kind == "fort":
        sky(x, y, w, h, (150, 195, 230), (240, 235, 215))
        d.rectangle([x, y + h * .78, x + w, y + h], fill=(120, 140, 90))
        bx, bw2 = x + w * .16, w * .68
        d.polygon([(bx - 8, y + h * .38), (bx + bw2 / 2, y + h * .16), (bx + bw2 + 8, y + h * .38)],
                  fill=(120, 70, 55))
        d.rectangle([bx, y + h * .38, bx + bw2, y + h * .80], fill=(235, 228, 210))
        for i in range(5):
            cx = bx + 12 + i * (bw2 - 24) / 4
            d.rectangle([cx - 5, y + h * .44, cx + 5, y + h * .78], fill=(255, 255, 255))
        d.line([x + w * .88, y + 8, x + w * .88, y + h * .8], fill=INK, width=3)
        for i in range(4):
            d.rectangle([x + w * .88, y + 8 + i * 7, x + w * .88 + 34, y + 15 + i * 7],
                        fill=RED if i % 2 == 0 else (255, 255, 255))
        d.rectangle([x + w * .88, y + 8, x + w * .88 + 15, y + 22], fill=(40, 60, 140))
    elif kind == "jet":
        sky(x, y, w, h, (90, 160, 215), (215, 235, 245))
        d.rectangle([x, y + h * .74, x + w, y + h], fill=(35, 100, 150))
        for i in range(5):
            d.arc([x + 8 + i * w / 5, y + h * .78, x + 34 + i * w / 5, y + h * .92],
                  180, 360, fill=(200, 230, 245), width=2)
        cx, cy = x + w * .48, y + h * .40
        d.polygon([(cx - w * .34, cy + 10), (cx + w * .30, cy - 12), (cx + w * .38, cy),
                   (cx - w * .10, cy + 16)], fill=(105, 118, 130))
        d.polygon([(cx - 6, cy + 4), (cx - w * .20, cy + h * .30), (cx + w * .08, cy + 12)],
                  fill=(80, 92, 105))
        d.polygon([(cx - w * .30, cy + 6), (cx - w * .40, cy - h * .22), (cx - w * .16, cy + 2)],
                  fill=(80, 92, 105))
        d.ellipse([cx + w * .10, cy - 13, cx + w * .26, cy - 1], fill=(60, 120, 170))
        d.ellipse([cx - w * .44, cy + 16, cx - w * .34, cy + 30], fill=(255, 160, 70))
        d.ellipse([x + w * .78, y + h * .62, x + w * .78 + 16, y + h * .62 + 16], fill=(255, 255, 255))
        d.line([x + w * .78 + 8, y + h * .62 + 16, x + w * .78 + 8, y + h * .86], fill=INK, width=2)
    elif kind == "tunnel":
        d.rectangle([x, y, x + w, y + h], fill=(52, 56, 62))
        d.pieslice([x + w * .08, y + h * .06, x + w * .92, y + h * 1.25], 180, 360,
                   fill=(18, 18, 22))
        d.rectangle([x + w * .08, y + h * .62, x + w * .92, y + h], fill=(18, 18, 22))
        tx, ty = x + w * .30, y + h * .56
        d.rectangle([tx, ty, tx + w * .34, ty + h * .26], fill=(210, 120, 50))
        d.rectangle([tx + w * .34, ty + h * .08, tx + w * .46, ty + h * .26], fill=(170, 90, 40))
        for cx in (tx + 12, tx + w * .38):
            d.ellipse([cx - 8, ty + h * .24, cx + 8, ty + h * .24 + 16], fill=(20, 20, 20))
        for i in range(6):
            fx = tx + 6 + i * w * .07
            d.polygon([(fx, ty + 4), (fx + 9, ty - h * .30 - (i % 3) * 7), (fx + 18, ty + 4)],
                      fill=(255, 120 + i * 14, 40))
        d.ellipse([x + w * .18, y + 6, x + w * .55, y + h * .34], fill=(105, 105, 110, 170))
    elif kind == "mine":
        sky(x, y, w, h, (235, 200, 150), (250, 235, 200))
        d.polygon([(x, y + h), (x + w * .42, y + h * .18), (x + w * .72, y + h)],
                  fill=(150, 105, 70))
        d.polygon([(x + w * .45, y + h), (x + w * .78, y + h * .34), (x + w, y + h)],
                  fill=(120, 84, 58))
        d.polygon([(x + w * .36, y + h * .30), (x + w * .42, y + h * .18), (x + w * .48, y + h * .30)],
                  fill=(245, 240, 230))
        d.rectangle([x + w * .40, y + h * .68, x + w * .56, y + h * .92], fill=(40, 32, 26))
        d.line([x + w * .62, y + h * .92, x + w * .86, y + h * .55], fill=INK, width=3)
        d.line([x + w * .86, y + h * .55, x + w * .86, y + h * .72], fill=INK, width=2)
        d.rectangle([x + w * .80, y + h * .72, x + w * .92, y + h * .84], fill=GOLD)
    elif kind == "btc":
        d.rectangle([x, y, x + w, y + h], fill=(24, 28, 44))
        pts = [(x + 8 + i * (w - 16) / 6, y + h * v) for i, v in
               enumerate([.22, .30, .26, .45, .55, .72, .82])]
        d.line(pts, fill=RED, width=4)
        for px, py in pts: d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 255, 255))
        d.ellipse([x + w - 52, y + 8, x + w - 12, y + 48], fill=(247, 147, 26))
        d.text((x + w - 32, y + 28), "B", font=F(BOLD, 26), fill=(255, 255, 255), anchor="mm")
        d.text((x + 30, y + 6), "$50k", font=F(COND, 13), fill=(255, 210, 130))
    elif kind == "tanker":
        sky(x, y, w, h, (240, 190, 140), (250, 225, 190))
        d.rectangle([x, y + h * .66, x + w, y + h], fill=(40, 105, 145))
        hx, hy = x + w * .10, y + h * .52
        d.polygon([(hx, hy), (hx + w * .78, hy), (hx + w * .68, hy + h * .20),
                   (hx + w * .10, hy + h * .20)], fill=(70, 76, 86))
        d.rectangle([hx + w * .08, hy - h * .16, hx + w * .52, hy], fill=(150, 70, 55))
        d.rectangle([hx + w * .58, hy - h * .30, hx + w * .72, hy], fill=(235, 235, 230))
        for i in range(4):
            fx = hx + w * (.14 + i * .11)
            d.polygon([(fx, hy - h * .16), (fx + 8, hy - h * .44 - (i % 2) * 8),
                       (fx + 16, hy - h * .16)], fill=(255, 125, 45))
        d.ellipse([hx + w * .20, y + 4, hx + w * .58, y + h * .30], fill=(90, 90, 95, 160))
    elif kind == "power":
        sky(x, y, w, h, (40, 48, 84), (110, 105, 130))
        cx = x + w / 2
        d.line([cx, y + 8, cx - w * .22, y + h], fill=(20, 22, 30), width=4)
        d.line([cx, y + 8, cx + w * .22, y + h], fill=(20, 22, 30), width=4)
        for i in range(4):
            yy = y + 14 + i * h * .20
            d.line([cx - w * .30 + i * 4, yy, cx + w * .30 - i * 4, yy], fill=(20, 22, 30), width=3)
        d.polygon([(cx + 16, y + h * .30), (cx - 4, y + h * .58), (cx + 8, y + h * .58),
                   (cx - 14, y + h * .88), (cx + 22, y + h * .50), (cx + 8, y + h * .50)],
                  fill=(255, 215, 70))
        buildings(x, y + h * .66, w, h * .34, (26, 30, 46), 4)
    elif kind == "doha":
        sky(x, y, w, h, (250, 205, 150), (190, 220, 235))
        d.ellipse([x + w - 44, y + 8, x + w - 14, y + 38], fill=(255, 190, 80))
        buildings(x, y + h * .30, w, h * .70, (96, 110, 130), 2)
        d.polygon([(x + w * .46, y + h), (x + w * .52, y + h * .12), (x + w * .58, y + h)],
                  fill=(60, 130, 150))
        d.rectangle([x, y + h * .90, x + w, y + h], fill=(60, 140, 170))
    elif kind == "dam":
        sky(x, y, w, h, (140, 190, 220), (225, 240, 240))
        d.rectangle([x, y + h * .62, x + w, y + h], fill=(45, 120, 165))
        d.polygon([(x + w * .12, y + h * .30), (x + w * .88, y + h * .30),
                   (x + w * .78, y + h * .78), (x + w * .22, y + h * .78)], fill=(165, 170, 175))
        for i in range(4):
            px = x + w * (.28 + i * .15)
            d.line([px, y + h * .34, px - 6, y + h * .74], fill=(120, 128, 135), width=3)
        d.polygon([(x + w * .55, y + h * .30), (x + w * .63, y + h * .52),
                   (x + w * .52, y + h * .70)], fill=(255, 150, 70))
        d.line([x + w * .12, y + h * .30, x + w * .88, y + h * .30], fill=INK, width=3)
    elif kind == "sarov":
        sky(x, y, w, h, (200, 205, 210), (240, 238, 230))
        buildings(x, y + h * .48, w, h * .52, (110, 112, 118), 5)
        cx = x + w * .52
        d.ellipse([cx - 26, y + 6, cx + 26, y + h * .42], fill=(120, 120, 125, 190))
        d.polygon([(cx - 14, y + h * .62), (cx, y + h * .28), (cx + 14, y + h * .62)],
                  fill=(255, 130, 50))
        d.text((x + 30, y + h - 20), "radiation normal", font=F(COND, 11), fill=TEAL)
    elif kind == "riyadh":
        sky(x, y, w, h, (18, 26, 58), (80, 70, 100))
        d.ellipse([x + 12, y + 8, x + 36, y + 32], fill=(240, 235, 210))
        d.arc([x + w * .18, y - h * .30, x + w * .95, y + h * .85], 200, 330,
              fill=(255, 190, 90), width=3)
        ex, ey = x + w * .66, y + h * .30
        for a in range(8):
            import math
            d.line([ex, ey, ex + 20 * math.cos(a * .785), ey + 20 * math.sin(a * .785)],
                   fill=(255, 160, 60), width=3)
        buildings(x, y + h * .52, w, h * .48, (24, 30, 50), 6)
    d.rectangle([x, y, x + w, y + h], outline=LINE, width=1)

# ---------- hero cards ----------
HEROES = [
    (5, "kyiv", "EUROPE • WAR", "Russian barrage hits Kyiv and Kaniv",
     "123 drones and 25 cruise missiles overnight; 4 killed.",
     "WHY: capital and grid hit again.", "CONFIRMED"),
    (1, "gambia", "AFRICA • ELECTION", "Gambia votes — with marbles",
     "1.15M voters; President Barrow seeks a third term, 7 candidates run.",
     "WHY: marble ballot, young democracy.", "CONFIRMED"),
    (3, "fort", "AMERICAS • JUSTICE", "Fort Hood execution set for 1pm CST",
     "Hasan firing squad scheduled; first US military execution since 1961.",
     "WHY: 2009 attack killed 13.", "CONFIRMED"),
]
hx, hy, hw, hh = 8, 180, 222, 232
for i, (num, kind, kick, head, body, why, st) in enumerate(HEROES):
    x = hx + i * (hw + 7)
    d.rounded_rectangle([x, hy, x + hw, hy + hh], 8, fill=(255, 252, 245), outline=LINE)
    scene(kind, x + 6, hy + 6, hw - 12, 100)
    badge(x + 10, hy + 10, num)
    d.text((x + 9, hy + 111), kick, font=F(COND, 11), fill=RED)
    yy = wrapped(x + 9, hy + 125, head, F(BOLD, 17), hw - 18, INK, 19, 2)
    yy = wrapped(x + 9, yy + 1, body, F(SANS, 12), hw - 18, (55, 62, 70), 14, 2)
    wrapped(x + 9, hy + hh - 38, why, F(BOLD, 11), hw - 92, TEAL2, 13, 2)
    pill(x + hw - 78, hy + hh - 17, st)

# ---------- ten pictured cards ----------
CARDS = [
    (7, "mine", "ASIA • ATTACK", "Reko Diq mine attack", "5 killed; ~24–30 hostages held.", "REPORTED"),
    (4, "jet", "MIDDLE EAST • AIR", "US F-16 down near Hormuz", "Pilot ejected, rescued by drone boat off Oman.", "CLAIM"),
    (2, "riyadh", "MIDDLE EAST • MISSILES", "Missile downed over Riyadh", "Houthi launch intercepted, 3rd night.", "REPORTED"),
    (6, "tunnel", "ASIA • DISASTER", "Fujian tunnel fire kills 26", "Truck blaze inside tunnel traps victims.", "CONFIRMED"),
    (11, "tanker", "GULF • SHIPPING", "Tankers hit off Fujairah", "Fires reported near Hormuz shipping lanes.", "REPORTED"),
    (8, "btc", "MARKETS • CRYPTO", "Bitcoin below $50k", "Slides into ~$41–45k intraday range.", "REPORTED"),
    (12, "sarov", "EUROPE • BLAST", "Sarov explosion kills 5", "Radiation readings reported normal.", "REPORTED"),
    (9, "power", "EUROPE • ENERGY", "Ukraine in all-day power cuts", "Grid strikes force nationwide rationing.", "CONFIRMED"),
    (10, "doha", "MIDDLE EAST • DIPLOMACY", "Doha Forum opens", "Iran–US stalemate tops the agenda.", "REPORTED"),
    (13, "dam", "EUROPE • WAR", "Kaniv dam reported hit", "Traffic closed after strike report.", "CLAIM"),
]
cx0, cy0, cw, ch = 8, 420, 132, 112
for i, (num, kind, kick, head, body, st) in enumerate(CARDS):
    x = cx0 + (i % 5) * (cw + 5); y = cy0 + (i // 5) * (ch + 6)
    d.rounded_rectangle([x, y, x + cw, y + ch], 7, fill=(255, 252, 245), outline=LINE)
    scene(kind, x + 5, y + 5, cw - 10, 42)
    badge(x + 8, y + 8, num, TEAL2)
    d.text((x + 7, y + 50), kick, font=F(COND, 9), fill=RED)
    yy = wrapped(x + 7, y + 60, head, F(BOLD, 12), cw - 14, INK, 13, 2)
    wrapped(x + 7, max(yy, y + 86), body, F(SANS, 10), cw - 14, (55, 62, 70), 11, 2)
    pill(x + cw - 70, y + 8, st)

# ---------- world map with numbered pins ----------
mx, my, mw, mh = 8, 658, 428, 322
d.rounded_rectangle([mx, my, mx + mw, my + mh], 8, fill=(18, 58, 66), outline=TEAL)
d.text((mx + 10, my + 7), "WHERE IT HAPPENED — pins match story numbers",
       font=F(COND, 13), fill=GOLD)
LAND = (206, 188, 138); LAND2 = (172, 202, 168)
# rough continent blobs in map-local coordinates
def blob(pts, col=LAND):
    d.polygon([(mx + px, my + 24 + (py - 24) * 1.34) for px, py in pts], fill=col)
blob([(18, 70), (70, 44), (128, 40), (150, 66), (128, 96), (104, 104), (96, 128),
      (70, 118), (44, 104), (22, 92)])                                   # N America
blob([(104, 138), (132, 132), (146, 160), (132, 206), (116, 226), (104, 186),
      (96, 156)], LAND2)                                                # S America
blob([(196, 58), (232, 46), (252, 62), (238, 82), (210, 86), (196, 74)])  # Europe
blob([(204, 96), (246, 92), (262, 122), (248, 176), (226, 196), (208, 150),
      (198, 118)], LAND2)                                               # Africa
blob([(254, 52), (330, 38), (392, 56), (398, 92), (356, 108), (330, 132),
      (306, 112), (282, 122), (262, 92), (250, 70)])                    # Asia
blob([(316, 128), (344, 122), (352, 146), (330, 158), (314, 146)], LAND2)  # SE Asia
blob([(356, 168), (398, 162), (408, 192), (378, 208), (354, 192)])       # Australia
for gx in range(40, mw, 40):
    d.line([mx + gx, my + 26, mx + gx, my + mh - 8], fill=(42, 92, 102))
for gy in range(50, mh, 40):
    d.line([mx + 8, my + gy, mx + mw - 8, my + gy], fill=(42, 92, 102))
PINS = {1: (204, 116), 2: (266, 100), 3: (82, 92), 4: (292, 104), 5: (240, 62),
        6: (356, 104), 7: (310, 98), 8: (150, 60), 9: (254, 78), 10: (274, 120),
        11: (296, 122), 12: (268, 52), 13: (228, 80)}
for num, (px, py) in PINS.items():
    py = 24 + (py - 24) * 1.34
    d.ellipse([mx + px - 9, my + py - 9, mx + px + 9, my + py + 9],
              fill=RED, outline=(255, 255, 255), width=2)
    d.text((mx + px, my + py), str(num), font=F(BOLD, 10),
           fill=(255, 255, 255), anchor="mm")
d.text((mx + 10, my + mh - 20), "8 = markets (global)   •   4/11 = Hormuz–Fujairah",
       font=F(SANS, 10), fill=(190, 215, 218))

# ---------- date check + legend beside map ----------
dx, dy, dw = 444, 658, 248
d.rounded_rectangle([dx, dy, dx + dw, dy + 188], 8, fill=(255, 248, 230), outline=GOLD, width=2)
d.text((dx + 10, dy + 8), "DATE CHECK", font=F(BOLD, 16), fill=(150, 100, 10))
wrapped(dx + 10, dy + 32,
        "Bolton 6-month sentence, US jobs −6,000 and Tunisia's 23 migrant deaths "
        "are 4 Dec finals — kept out of today's leads.",
        F(SANS, 12), dw - 20, INK, 15, 4)
wrapped(dx + 10, dy + 104,
        "Sarov blast reported 4–5 Dec — labelled REPORTED. "
        "Bitcoin shown as a range, not one price.",
        F(SANS, 12), dw - 20, INK, 15, 3)
wrapped(dx + 10, dy + 152,
        "Hormuz F-16 cause + Kaniv dam = CLAIM, not settled fact.",
        F(BOLD, 12), dw - 20, (120, 40, 100), 15, 3)
d.rounded_rectangle([dx, dy + 196, dx + dw, dy + 322], 8, fill=(255, 252, 245), outline=LINE)
d.text((dx + 10, dy + 208), "HOW TO READ", font=F(BOLD, 14), fill=TEAL)
yy = dy + 236
for lab, note in [("CONFIRMED", "verified by sources"), ("REPORTED", "single-source so far"),
                  ("CLAIM", "disputed / unproven")]:
    ex = pill(dx + 10, yy, lab)
    d.text((ex + 6, yy + 1), note, font=F(SANS, 11), fill=INK)
    yy += 26
d.text((dx + 10, yy + 2), "Numbers match map pins + ALSO.", font=F(SANS, 11), fill=MUT)

# ---------- ALSO column (stories 14-29) ----------
ax, ay, aw, ah = 700, 180, 316, 800
d.rounded_rectangle([ax, ay, ax + aw, ay + ah], 8, fill=(243, 226, 190), outline=GOLD, width=2)
d.text((ax + 14, ay + 10), "ALSO TODAY", font=F(SERIF, 24), fill=TEAL)
d.text((ax + aw - 14, ay + 16), "14–29", font=F(BOLD, 15), fill=RED, anchor="ra")
ALSO = [
    (14, "Marbles decide the vote", "7 candidates chase Barrow's third term.", "CONFIRMED"),
    (15, "Farasan pier hit", "Strike reported off Saudi coast.", "REPORTED"),
    (16, "First since 1961", "Fort Hood firing squad set, not yet done.", "CONFIRMED"),
    (17, "F-16 cause disputed", "Iran friendly-fire claim vs US SAM belief.", "CLAIM"),
    (18, "Kaniv traffic closed", "Dam strike report shuts crossings.", "CLAIM"),
    (19, "950+ secured at mine", "Mine staff accounted for after attack.", "REPORTED"),
    (20, "Hostages: foreigners", "~24–30 held at the mine site.", "REPORTED"),
    (21, "Bitcoin $41–45k slide", "Range, not one fixed price.", "REPORTED"),
    (22, "Quantum fears hit crypto", "Encryption debate fuels the sell-off.", "REPORTED"),
    (23, "Grid strikes darken Kyiv", "All-day cuts after overnight barrage.", "CONFIRMED"),
    (24, "Araghchi at Doha Forum", "Iran–US stalemate on the table.", "REPORTED"),
    (25, "Hormuz shipping on edge", "Tanker fires rattle Gulf lanes.", "REPORTED"),
    (26, "Sarov radiation normal", "Readings steady after deadly blast.", "REPORTED"),
    (27, "Waltz press secretary", "White House role reported filled.", "REPORTED"),
    (28, "Qassem protest drive", "Hezbollah chief rallies supporters.", "REPORTED"),
    (29, "Artex claim denied", "China-linked hackers alleged.", "CLAIM"),
]
yy = ay + 52
for num, head, sub, st in ALSO:
    d.ellipse([ax + 12, yy, ax + 34, yy + 22], fill=TEAL)
    d.text((ax + 23, yy + 11), str(num), font=F(BOLD, 11), fill=CREAM, anchor="mm")
    d.text((ax + 42, yy - 1), head, font=F(BOLD, 13), fill=INK)
    d.text((ax + 42, yy + 16), sub, font=F(SANS, 11), fill=(90, 82, 66))
    pill(ax + aw - 76, yy + 2, st)
    yy += 46
    if num != 29:
        d.line([ax + 42, yy - 4, ax + aw - 12, yy - 4], fill=(214, 192, 150))

# ---------- footer ----------
d.rectangle([0, 988, W, H], fill=TEAL)
d.text((14, 997),
       "Sources: wire + aggregator cross-check for 5 Dec 2026  •  Scheduled events labelled as set, not done  •  One image, one day",
       font=F(SANS, 12), fill=CREAM)
d.text((W - 14, 997), "29 stories", font=F(BOLD, 12), fill=GOLD, anchor="ra")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, os.path.getsize(out))
