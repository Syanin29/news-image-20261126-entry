#!/usr/bin/env python3
"""Front page for Thursday 26 November 2026 — v2 (rank-1 formula).

Built from the verified facts in stories.py (50 stories). No hero photo:
the page is 13 drawn scene cards (vector code, deterministic), a
"BY THE NUMBERS" KPI strip, region + field bars, a UTC timeline, a
dotted world map with 13 numbered pins and framed zoom insets
(Gulf / Europe / US East Coast), an annotated "THE DAY IN MARKETS"
chart, a sourced list for stories 14-50, a DATE CHECK box and a
HOW SURE legend. Rendering is deterministic: seeded RNG only, bundled
fonts, no clock anywhere, so repeated runs produce identical bytes.

    python3 render.py [variant]

Variants: paper2 (default, light), night2 (dark), atlas2 (light,
alternate scene arrangement: 3 large cards in a left column + 10
small cards in a right grid).

Fonts resolve from the bundled fonts/ directory first, then the
machine's system fonts; the shipped entry.png needs no fonts at all.
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import stories
from land import LAND

HERE = Path(__file__).resolve().parent
PAGE = 1024
MAX_BYTES = 1024 * 1024
MARGIN = 24
SEED = 20261126

FONT_DIRS = [
    HERE / "fonts",
    Path("/usr/share/fonts/truetype/liberation"),
    Path("/usr/share/fonts/truetype/dejavu"),
]
FONT_FILES = {
    "serif_bold": ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"],
    "serif": ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"],
    "sans_bold": ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
    "sans": ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
}
_FONT_CACHE = {}


def font(kind, size):
    """First bundled, then system, font file for this kind, cached."""
    key = (kind, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for directory in FONT_DIRS:
        for name in FONT_FILES[kind]:
            path = Path(directory) / name
            if path.exists():
                found = ImageFont.truetype(str(path), size)
                _FONT_CACHE[key] = found
                return found
    found = ImageFont.load_default(size)
    _FONT_CACHE[key] = found
    return found


def wrap(pen, text, fnt, limit):
    """Greedy word wrap against a pixel width."""
    rows, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and pen.textlength(candidate, font=fnt) > limit:
            rows.append(line)
            line = word
        else:
            line = candidate
    if line:
        rows.append(line)
    return rows


def fit(pen, text, fnt, limit):
    """Trim with an ellipsis until the text fits the pixel width."""
    if pen.textlength(text, font=fnt) <= limit:
        return text
    while text and pen.textlength(text + "...", font=fnt) > limit:
        text = text[:-1]
    return text + "..."


def grain(img, seed, strength=10):
    """Seeded paper grain: deterministic, no clock anywhere."""
    rng = random.Random(seed)
    w, h = img.size
    noise = Image.new("L", (w, h))
    noise.putdata([rng.randint(0, 255) for _ in range(w * h)])
    overlay = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(img, overlay, 0.05)


# Okabe-Ito colourblind-safe accents used for charts and scenes.
OI_BLUE = (86, 180, 233)
OI_ORANGE = (230, 159, 0)
OI_GREEN = (0, 158, 115)
OI_RED = (213, 94, 0)
OI_SKY = (86, 180, 233)

LIGHT = {
    "paper": (247, 243, 234), "ink": (24, 22, 19), "muted": (96, 89, 77),
    "accent": (178, 32, 32), "navy": (20, 42, 74), "card": (255, 253, 247),
    "line": (196, 187, 169), "chip": (20, 42, 74), "chip_ink": (255, 255, 255),
    "foot": (24, 22, 19), "foot_ink": (247, 243, 234),
    "land": (120, 130, 146), "pin": (178, 32, 32),
    "mast": (20, 42, 74), "mast_ink": (247, 243, 234),
    "scene_sky_top": (22, 38, 66), "scene_sky_bot": (232, 146, 58),
    "scene_land": (38, 44, 54), "scene_sea": (28, 58, 92),
    "good": OI_GREEN, "bad": OI_RED, "up": OI_BLUE,
}
DARK = {
    "paper": (14, 17, 24), "ink": (238, 236, 230), "muted": (168, 172, 184),
    "accent": (243, 120, 90), "navy": (126, 173, 243), "card": (25, 30, 41),
    "line": (58, 66, 82), "chip": (243, 120, 90), "chip_ink": (14, 17, 24),
    "foot": (238, 236, 230), "foot_ink": (14, 17, 24),
    "land": (110, 130, 160), "pin": (196, 48, 48),
    "mast": (238, 236, 230), "mast_ink": (14, 17, 24),
    "scene_sky_top": (16, 26, 48), "scene_sky_bot": (198, 110, 44),
    "scene_land": (30, 36, 48), "scene_sea": (20, 44, 74),
    "good": (0, 204, 148), "bad": (255, 120, 60), "up": OI_BLUE,
}

# name -> (palette, scene layout A or B)
VARIANTS = {
    "paper2": (LIGHT, "A"),
    "night2": (DARK, "A"),
    "atlas2": (LIGHT, "B"),
}

LAT_TOP, LAT_BOTTOM = 78.0, -58.0


def polygons_with_boxes():
    out = []
    for ring in LAND:
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        out.append((ring, min(xs), max(xs), min(ys), max(ys)))
    return out


def inside_any(polygons, lon, lat):
    for ring, lo_x, hi_x, lo_y, hi_y in polygons:
        if lon < lo_x or lon > hi_x or lat < lo_y or lat > hi_y:
            continue
        hit = False
        px, py = ring[-1]
        for qx, qy in ring:
            if (qy > lat) != (py > lat):
                cross = (px - qx) * (lat - qy) / (py - qy) + qx
                if lon < cross:
                    hit = not hit
            px, py = qx, qy
        if hit:
            return True
    return False


def vgrad(img, box, top, bot):
    """Vertical gradient fill inside box (deterministic)."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    pen = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / h
        col = tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        pen.line([(x0, y), (x1, y)], fill=col)


# ---------------------------------------------------------------- scenes
# Every scene is drawn with vector code (no photos, no AI generation):
# a dusk sky gradient, a dark silhouette foreground, one Okabe-Ito
# accent. Spec per scene: see the v2 plan (subject + composition ->
# palette -> what to avoid). No text is drawn inside a scene.

def _smoke(pen, x, y, s, col=(120, 118, 112)):
    for dx, dy, r in ((-8, 0, 7), (0, -8, 9), (8, -2, 7), (2, -16, 8)):
        pen.ellipse([x + dx * s - r * s, y + dy * s - r * s,
                     x + dx * s + r * s, y + dy * s + r * s], fill=col)


def _flame(pen, x, y, s):
    pen.polygon([(x - 9 * s, y), (x, y - 18 * s), (x + 9 * s, y)],
                fill=OI_ORANGE)
    pen.polygon([(x - 5 * s, y), (x, y - 10 * s), (x + 5 * s, y)],
                fill=(240, 228, 66))


def _figure(pen, x, y, s, col):
    pen.ellipse([x - 3 * s, y - 12 * s, x + 3 * s, y - 6 * s], fill=col)
    pen.line([x, y - 6 * s, x, y + 2 * s], fill=col, width=max(2, int(2 * s)))
    pen.line([x, y + 2 * s, x - 4 * s, y + 8 * s], fill=col, width=max(2, int(2 * s)))
    pen.line([x, y + 2 * s, x + 4 * s, y + 8 * s], fill=col, width=max(2, int(2 * s)))


def scene_refinery(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # storage tanks + towers
    pen.rectangle([x0 + w * 0.06, y1 - h * 0.42, x0 + w * 0.30, y1 - h * 0.18],
                  fill=pal["scene_land"])
    pen.rectangle([x0 + w * 0.34, y1 - h * 0.55, x0 + w * 0.40, y1 - h * 0.18],
                  fill=pal["scene_land"])
    pen.rectangle([x0 + w * 0.44, y1 - h * 0.48, x0 + w * 0.62, y1 - h * 0.18],
                  fill=pal["scene_land"])
    pen.rectangle([x0 + w * 0.66, y1 - h * 0.62, x0 + w * 0.72, y1 - h * 0.18],
                  fill=pal["scene_land"])
    _flame(pen, x0 + w * 0.69, y1 - h * 0.62, max(0.7, h / 60))
    _smoke(pen, x0 + w * 0.69, y1 - h * 0.78, max(0.7, h / 60))
    # sea foreground
    pen.rectangle([x0, y1 - h * 0.18, x1, y1], fill=pal["scene_sea"])
    pen.line([x0, y1 - h * 0.18, x1, y1 - h * 0.18], fill=OI_SKY, width=1)


def scene_tower(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    # skyline
    for i, bh in enumerate((0.22, 0.34, 0.18, 0.28)):
        bx = x0 + w * (0.04 + i * 0.24)
        pen.rectangle([bx, y1 - h * bh, bx + w * 0.18, y1], fill=pal["scene_land"])
    # the tall tower
    pen.rectangle([cx - w * 0.07, y0 + h * 0.10, cx + w * 0.07, y1],
                  fill=(96, 116, 148))
    for j in range(9):
        yy = y0 + h * (0.16 + j * 0.085)
        pen.line([cx - w * 0.07, yy, cx + w * 0.07, yy], fill=(60, 76, 104), width=1)
    _smoke(pen, cx, y0 + h * 0.16, max(0.7, h / 70))
    # drone silhouette
    dx, dy = cx + w * 0.30, y0 + h * 0.22
    pen.line([dx - 8, dy, dx + 8, dy], fill=(20, 20, 20), width=2)
    pen.line([dx, dy - 4, dx, dy + 4], fill=(20, 20, 20), width=2)
    # emergency lights
    pen.ellipse([cx - w * 0.10, y1 - 8, cx - w * 0.10 + 5, y1 - 3], fill=OI_RED)
    pen.ellipse([cx + w * 0.06, y1 - 8, cx + w * 0.06 + 5, y1 - 3], fill=OI_BLUE)


def scene_siege(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], (52, 44, 66))
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # storefront at night, lit doorway
    pen.rectangle([x0 + w * 0.08, y0 + h * 0.30, x1 - w * 0.08, y1 - h * 0.22],
                  fill=pal["scene_land"])
    pen.rectangle([x0 + w * 0.42, y0 + h * 0.48, x0 + w * 0.58, y1 - h * 0.22],
                  fill=(240, 210, 110))
    # police cordon lights
    for i, c in enumerate((OI_BLUE, OI_RED, OI_BLUE, OI_RED)):
        lx = x0 + w * (0.12 + i * 0.24)
        pen.ellipse([lx, y1 - h * 0.20, lx + 6, y1 - h * 0.20 + 6], fill=c)
    # freed people walking out
    for i in range(3):
        _figure(pen, x0 + w * (0.30 + i * 0.12), y1 - h * 0.06,
                max(0.8, h / 70), (235, 235, 230))


def scene_ports(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # cranes
    for cx in (0.18, 0.72):
        bx = x0 + w * cx
        pen.line([bx, y0 + h * 0.15, bx, y1 - h * 0.30], fill=pal["scene_land"], width=3)
        pen.line([bx, y0 + h * 0.15, bx + w * 0.16, y0 + h * 0.28],
                 fill=pal["scene_land"], width=2)
    # two flashes on the horizon
    for fx in (0.42, 0.58):
        _flame(pen, x0 + w * fx, y1 - h * 0.34, max(0.6, h / 70))
    # sea + ship
    pen.rectangle([x0, y1 - h * 0.30, x1, y1], fill=pal["scene_sea"])
    pen.polygon([(x0 + w * 0.30, y1 - h * 0.30), (x0 + w * 0.70, y1 - h * 0.30),
                 (x0 + w * 0.66, y1 - h * 0.12), (x0 + w * 0.34, y1 - h * 0.12)],
                fill=(60, 60, 62))
    for i, c in enumerate((OI_ORANGE, OI_BLUE, OI_GREEN)):
        pen.rectangle([x0 + w * (0.36 + i * 0.09), y1 - h * 0.44,
                       x0 + w * (0.43 + i * 0.09), y1 - h * 0.30], fill=c)


def scene_jets(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # coastal city silhouette
    for i, bh in enumerate((0.20, 0.30, 0.16, 0.26, 0.20)):
        bx = x0 + w * (0.02 + i * 0.20)
        pen.rectangle([bx, y1 - h * bh, bx + w * 0.16, y1], fill=pal["scene_land"])
    # two jet silhouettes
    for jx, jy in ((0.30, 0.28), (0.62, 0.20)):
        jx, jy = x0 + w * jx, y0 + h * jy
        pen.polygon([(jx - 12, jy + 3), (jx + 12, jy), (jx - 12, jy - 3)],
                    fill=(20, 20, 20))
        pen.line([jx - 12, jy, jx - 20, jy + 5], fill=(20, 20, 20), width=2)
    # three city markers
    for mx in (0.22, 0.50, 0.78):
        pen.ellipse([x0 + w * mx - 3, y1 - h * 0.42 - 3,
                     x0 + w * mx + 3, y1 - h * 0.42 + 3], fill=OI_RED)


def scene_airbase(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], (120, 118, 130))
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # runway
    pen.polygon([(x0, y1 - h * 0.30), (x1, y1 - h * 0.45),
                 (x1, y1 - h * 0.30), (x0, y1 - h * 0.18)], fill=(70, 70, 74))
    # five jets: group of 3 + group of 2, one smoking
    for i, (jx, jy) in enumerate(((0.20, 0.55), (0.34, 0.48), (0.48, 0.55),
                                  (0.68, 0.42), (0.82, 0.50))):
        jx, jy = x0 + w * jx, y1 - h * jy
        pen.polygon([(jx - 10, jy + 3), (jx + 10, jy), (jx - 10, jy - 3)],
                    fill=(30, 30, 34))
    _smoke(pen, x0 + w * 0.82, y1 - h * 0.62, max(0.6, h / 70))


def scene_tally(img, box, pal):
    x0, y0, x1, y1 = box
    pen = ImageDraw.Draw(img)
    pen.rectangle(box, fill=(232, 228, 220) if pal is LIGHT else (30, 34, 46))
    w, h = x1 - x0, y1 - y0
    # dot field: each dot stands for many dead; one bar rises above
    cols, rows = 14, 4
    for r in range(rows):
        for c in range(cols):
            cx = x0 + w * (0.06 + c * 0.068)
            cy = y0 + h * (0.22 + r * 0.20)
            pen.ellipse([cx - 2, cy - 2, cx + 2, cy + 2],
                        fill=pal["muted"] if (r * cols + c) % 5 else OI_RED)
    pen.rectangle([x0 + w * 0.80, y1 - h * 0.78, x0 + w * 0.88, y1 - h * 0.10],
                  fill=OI_RED)
    pen.rectangle([x0 + w * 0.06, y1 - h * 0.10, x1 - w * 0.06, y1 - h * 0.06],
                  fill=pal["line"])


def scene_tariffs(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # container ship
    pen.polygon([(x0 + w * 0.10, y1 - h * 0.42), (x0 + w * 0.90, y1 - h * 0.42),
                 (x0 + w * 0.84, y1 - h * 0.16), (x0 + w * 0.16, y1 - h * 0.16)],
                fill=(60, 60, 62))
    for r in range(2):
        for c, col in enumerate((OI_ORANGE, OI_BLUE, OI_GREEN, OI_RED)):
            pen.rectangle([x0 + w * (0.16 + c * 0.17), y1 - h * (0.62 - r * 0.18),
                           x0 + w * (0.30 + c * 0.17), y1 - h * (0.46 - r * 0.18)],
                          fill=col)
    # stamp ring, scaled to scene height (no text inside the scene)
    sx, sy = x0 + w * 0.82, y0 + h * 0.24
    r = max(5, int(h * 0.30))
    pen.ellipse([sx - r, sy - r, sx + r, sy + r], outline=OI_RED, width=3)
    pen.line([sx - r * 0.66, sy + r * 0.66, sx + r * 0.66, sy - r * 0.66],
             fill=OI_RED, width=3)
    pen.rectangle([x0, y1 - h * 0.16, x1, y1], fill=pal["scene_sea"])


def scene_stocks(img, box, pal):
    x0, y0, x1, y1 = box
    pen = ImageDraw.Draw(img)
    pen.rectangle(box, fill=pal["card"])
    w, h = x1 - x0, y1 - y0
    # falling line
    pts = [(x0 + w * (0.08 + i * 0.21), y0 + h * (0.25 + i * 0.16))
           for i in range(5)]
    pen.line(pts, fill=OI_RED, width=3)
    for px, py in pts:
        pen.ellipse([px - 3, py - 3, px + 3, py + 3], fill=OI_RED)
    # chip silhouette, scaled to scene height
    cx, cy = x0 + w * 0.80, y0 + h * 0.62
    ch = max(5, int(h * 0.16))
    pen.rectangle([cx - ch, cy - ch, cx + ch, cy + ch], fill=(40, 42, 48))
    for k in range(3):
        off = -ch + k * ch
        pen.line([cx - ch, cy + off, cx - ch - 6, cy + off],
                 fill=(40, 42, 48), width=2)
        pen.line([cx + ch, cy + off, cx + ch + 6, cy + off],
                 fill=(40, 42, 48), width=2)


def scene_huawei(img, box, pal):
    x0, y0, x1, y1 = box
    pen = ImageDraw.Draw(img)
    pen.rectangle(box, fill=pal["card"])
    w, h = x1 - x0, y1 - y0
    # document + seal
    pen.rectangle([x0 + w * 0.10, y0 + h * 0.18, x0 + w * 0.58, y1 - h * 0.14],
                  fill=(255, 255, 255), outline=pal["line"], width=1)
    for j in range(3):
        pen.line([x0 + w * 0.16, y0 + h * (0.30 + j * 0.16),
                  x0 + w * 0.52, y0 + h * (0.30 + j * 0.16)], fill=pal["muted"], width=2)
    pen.ellipse([x0 + w * 0.44, y1 - h * 0.34, x0 + w * 0.56, y1 - h * 0.16],
                fill=OI_RED)
    # gavel
    pen.line([x0 + w * 0.68, y0 + h * 0.30, x0 + w * 0.88, y0 + h * 0.62],
             fill=(90, 60, 30), width=4)
    pen.rectangle([x0 + w * 0.62, y0 + h * 0.20, x0 + w * 0.80, y0 + h * 0.38],
                  fill=(90, 60, 30))


def scene_court(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # courthouse: pediment + columns
    pen.polygon([(x0 + w * 0.10, y0 + h * 0.42), (x0 + w * 0.50, y0 + h * 0.14),
                 (x0 + w * 0.90, y0 + h * 0.42)], fill=pal["scene_land"])
    for i in range(4):
        cx = x0 + w * (0.20 + i * 0.20)
        pen.rectangle([cx - 4, y0 + h * 0.42, cx + 4, y1 - h * 0.10],
                      fill=(220, 216, 206))
    pen.rectangle([x0 + w * 0.08, y1 - h * 0.10, x1 - w * 0.08, y1 - h * 0.04],
                  fill=pal["scene_land"])
    # scales of justice, small, bottom right
    sx, sy = x0 + w * 0.82, y1 - h * 0.30
    pen.line([sx, sy - 10, sx, sy + 8], fill=OI_ORANGE, width=2)
    pen.line([sx - 10, sy - 8, sx + 10, sy - 8], fill=OI_ORANGE, width=2)
    pen.polygon([(sx - 13, sy + 2), (sx - 7, sy + 2), (sx - 10, sy + 8)],
                fill=OI_ORANGE)
    pen.polygon([(sx + 7, sy + 2), (sx + 13, sy + 2), (sx + 10, sy + 8)],
                fill=OI_ORANGE)


def scene_gaza(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, (18, 20, 32), (64, 52, 60))
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    for i, bh in enumerate((0.30, 0.44, 0.26, 0.38, 0.22)):
        bx = x0 + w * (0.02 + i * 0.20)
        pen.rectangle([bx, y1 - h * bh, bx + w * 0.16, y1], fill=(24, 24, 30))
    # single strike flash + smoke, restrained
    _flame(pen, x0 + w * 0.62, y1 - h * 0.52, max(0.6, h / 70))
    _smoke(pen, x0 + w * 0.62, y1 - h * 0.66, max(0.6, h / 70),
           col=(90, 88, 84))


def scene_diplomat(img, box, pal):
    x0, y0, x1, y1 = box
    vgrad(img, box, pal["scene_sky_top"], pal["scene_sky_bot"])
    pen = ImageDraw.Draw(img)
    w, h = x1 - x0, y1 - y0
    # departure board (lines only, no text)
    pen.rectangle([x0 + w * 0.06, y0 + h * 0.14, x0 + w * 0.44, y0 + h * 0.52],
                  fill=(30, 30, 34))
    for j in range(3):
        pen.line([x0 + w * 0.10, y0 + h * (0.24 + j * 0.10),
                  x0 + w * 0.40, y0 + h * (0.24 + j * 0.10)], fill=OI_GREEN, width=2)
    # plane taking off, diagonal
    px, py = x0 + w * 0.62, y0 + h * 0.42
    pen.polygon([(px - 16, py + 4), (px + 16, py - 6), (px - 14, py - 2)],
                fill=(235, 235, 235))
    pen.polygon([(px - 4, py - 2), (px + 2, py - 14), (px + 6, py - 2)],
                fill=(235, 235, 235))
    pen.line([x0, y1 - h * 0.14, x1, y1 - h * 0.14], fill=pal["scene_land"], width=3)


SCENES = {
    1: scene_refinery, 2: scene_ports, 3: scene_tower, 4: scene_jets,
    5: scene_airbase, 6: scene_tally, 7: scene_tariffs, 8: scene_stocks,
    9: scene_huawei, 10: scene_court, 11: scene_gaza, 12: scene_diplomat,
    13: scene_siege,
}


def soft_shadow(img, box, radius=8):
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", (PAGE, PAGE), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0 + 3, y0 + 5, x1 + 3, y1 + 5], radius, fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, shadow).convert("RGB"), (0, 0))


# ---------------------------------------------------------------- map
# Main map: equirectangular lon -180..180, lat 78..-58. Pins are numbered
# dots (number INSIDE the dot, no leader lines on the main map — that is
# what made v1's map tangle). Tight pairs (7/8, 10/11, 1/3) are nudged a
# few pixels apart with a 1px leader to the true spot. The framed zoom
# insets (d3js zoom principle: a second view at a larger scale, framed,
# same pin numbers, leader line to the region) carry the crowded clusters.

PIN_NUDGE = {  # number -> (dx, dy) display pixels on the main map
    1: (-7, -7), 3: (8, 6), 7: (-8, -4), 8: (9, 3),
    10: (-8, -7), 11: (9, 6),
}
INSET_NUDGE = {  # number -> (dx, dy) display pixels inside insets
    10: (-7, -6), 11: (8, 5),
}

INSETS = [
    # (title, lon0, lon1, lat0, lat1, pins, anchor lon/lat on main map)
    # Order matches inset_boxes in draw_map_section:
    # Europe top-left, Gulf bottom-right, US East bottom-left.
    ("EUROPE  ×3", 28.0, 50.0, 48.0, 62.0, [5, 6], (10.0, 48.0)),
    ("GULF  ×2", 30.0, 60.0, 12.0, 35.0, [1, 2, 3, 4, 10, 11], (45.0, 24.0)),
    ("US EAST  ×3", -85.0, -65.0, 30.0, 45.0, [7, 8], (-75.0, 38.0)),
]


def draw_map_dots(pen, box, pal, polygons, lon0, lon1, lat0, lat1,
                  pins, dot_r, num_fnt):
    """Dotted land inside a lon/lat window + numbered pin dots."""
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0

    def to_xy(lon, lat):
        return (x0 + (lon - lon0) * width / (lon1 - lon0),
                y0 + (lat0 - lat) * height / (lat0 - lat1))

    step = 6 if width > 400 else 4
    for gy in range(int(y0) + 3, int(y1) - 2, step):
        lat = lat0 - (gy - y0) * (lat0 - lat1) / height
        for gx in range(int(x0) + 3, int(x1) - 2, step):
            lon = lon0 + (gx - x0) * (lon1 - lon0) / width
            if inside_any(polygons, lon, lat):
                pen.ellipse([gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5],
                            fill=pal["land"])
    return to_xy


def draw_pins(pen, to_xy, pins, nudge, dot_r, num_fnt, pal):
    for n in pins:
        story = stories.STORIES[n - 1]
        _n, _h, _f, lon, lat, _s, _r, _fd, _st, _sh, _b = story
        cx, cy = to_xy(lon, lat)
        dx, dy = nudge.get(n, (0, 0))
        lx, ly = cx + dx, cy + dy
        if (dx, dy) != (0, 0):
            pen.line([cx, cy, lx, ly], fill=pal["pin"], width=1)
        pen.ellipse([lx - dot_r, ly - dot_r, lx + dot_r, ly + dot_r],
                    fill=pal["pin"], outline=(255, 255, 255), width=2)
        tw = pen.textlength(str(n), font=num_fnt)
        pen.text((lx - tw / 2, ly - dot_r + 1), str(n), font=num_fnt,
                 fill=(255, 255, 255))


def draw_map_section(img, pen, pal, box, polygons):
    """Full-width map with three framed zoom insets."""
    x0, y0, x1, y1 = box
    to_xy = draw_map_dots(pen, (x0 + 6, y0 + 4, x1 - 6, y1 - 4), pal,
                          polygons, -180.0, 180.0, LAT_TOP, LAT_BOTTOM,
                          stories.PIN_NUMBERS, 9, font("sans_bold", 10))
    draw_pins(pen, to_xy, stories.PIN_NUMBERS, PIN_NUDGE, 9,
              font("sans_bold", 10), pal)
    # framed insets: Europe top-left, Gulf bottom-right, US East bottom-left.
    # Each sits over empty ocean so no main-map pin is covered; leaders
    # run over open water and never cross each other. (The Gulf inset was
    # top-centre in the first draft, where it covered the Europe anchor.)
    inset_boxes = [
        (x0 + 10, y0 + 8, x0 + 178, y0 + 84),        # Europe
        (x1 - 178, y1 - 84, x1 - 10, y1 - 8),        # Gulf
        (x0 + 10, y1 - 84, x0 + 160, y1 - 8),        # US East
    ]
    for (title, lon0, lon1, lat0, lat1, pins, anchor), ibox in zip(INSETS, inset_boxes):
        ix0, iy0, ix1, iy1 = ibox
        # leader line from inset to the region anchor on the main map
        ax, ay = to_xy(*anchor)
        ex = ix0 + (ix1 - ix0) // 2
        ey = iy1 if iy0 < ay else iy0
        pen.line([ex, ey, ax, ay], fill=pal["pin"], width=1)
        pen.ellipse([ax - 3, ay - 3, ax + 3, ay + 3], outline=pal["pin"], width=2)
        # framed inset box
        pen.rounded_rectangle(ibox, 6, fill=pal["card"],
                              outline=pal["accent"], width=2)
        inner = (ix0 + 4, iy0 + 16, ix1 - 4, iy1 - 4)
        to_in = draw_map_dots(pen, inner, pal, polygons, lon0, lon1,
                              lat0, lat1, pins, 7, font("sans_bold", 8))
        draw_pins(pen, to_in, pins, INSET_NUDGE, 7, font("sans_bold", 8), pal)
        pen.text((ix0 + 8, iy0 + 3), title, font=font("sans_bold", 9),
                 fill=pal["accent"])


# ---------------------------------------------------------------- markets chart
def draw_markets_chart(img, pen, pal, box):
    """Annotated diverging bar chart (d3js scale/axis principles, in PIL):
    % change on a linear scale, zero line, tick labels, value labels,
    one annotation. Data verified vs NEWS-SOURCES.md."""
    x0, y0, x1, y1 = box
    pen.text((x0, y0), "THE DAY IN MARKETS",
             font=font("sans_bold", 12), fill=pal["accent"])
    pen.text((x0, y0 + 15), "Brent settles $94.61 after the Ras Tanura claim",
             font=font("sans", 10), fill=pal["muted"])
    # plot area: linear scale domain [-8, +4] % -> x range. Labels sit
    # ABOVE each bar; the value label is right-aligned to the bar end
    # (positive) or to the zero line (negative), so it can never collide
    # with the row label or run off the card.
    px0, px1 = x0 + 10, x1 - 8
    py0, py1 = y0 + 34, y1 - 28
    lo, hi = -8.0, 4.0

    def sx(v):
        return px0 + (v - lo) * (px1 - px0) / (hi - lo)

    # zero line + gridlines + tick labels
    for t in (-8, -4, 0, 4):
        tx = sx(t)
        pen.line([tx, py0, tx, py1], fill=pal["line"], width=1)
        lab = f"{t:+d}%" if t else "0"
        tw = pen.textlength(lab, font=font("sans", 9))
        pen.text((tx - tw / 2, py1 + 4), lab, font=font("sans", 9),
                 fill=pal["muted"])
    pen.line([sx(0), py0, sx(0), py1], fill=pal["ink"], width=1)
    row_h = (py1 - py0) // 3
    for i, (label, change, value) in enumerate(stories.MARKETS_CHART):
        ry = py0 + i * row_h
        pen.text((px0, ry + 2), label, font=font("sans_bold", 10),
                 fill=pal["ink"])
        z = sx(0)
        v = sx(change)
        col = pal["good"] if change > 0 else pal["bad"]
        pen.rectangle([min(z, v), ry + 14, max(z, v), ry + 28], fill=col)
        vlab = f"{change:+.1f}%" + (f"  {value}" if value else "")
        f_v = font("sans_bold", 10)
        anchor_x = v if change > 0 else z
        pen.text((anchor_x - pen.textlength(vlab, font=f_v), ry + 2), vlab,
                 font=f_v, fill=pal["ink"])
    pen.text((x0, y1 - 12), "Reuters / Yonhap, 25–26 Nov",
             font=font("sans", 9), fill=pal["muted"])


# ---------------------------------------------------------------- sections
def masthead(img, pen, pal, y):
    pen.rectangle([0, 0, PAGE, y], fill=pal["mast"])
    f_title = font("serif_bold", 36)
    title = "THE WORLD TODAY"
    tw = pen.textlength(title, font=f_title)
    pen.text(((PAGE - tw) / 2, 2), title, font=f_title, fill=pal["mast_ink"])
    f_date = font("sans_bold", 13)
    date = "THURSDAY 26 NOVEMBER 2026  •  50 STORIES  •  7 REGIONS  •  6 CONTINENTS"
    dw = pen.textlength(date, font=f_date)
    pen.text(((PAGE - dw) / 2, y - 19), date, font=f_date, fill=pal["mast_ink"])
    pen.rectangle([0, y, PAGE, y + 4], fill=pal["accent"])
    return y + 4


def region_fields(pen, pal, y):
    from collections import Counter
    regions = Counter(s[6] for s in stories.STORIES)
    fields = Counter(s[7] for s in stories.STORIES)
    assert sum(regions.values()) == 50, f"region sum {sum(regions.values())}"
    assert sum(fields.values()) == 50, f"field sum {sum(fields.values())}"
    f_lab = font("sans_bold", 11)
    parts = []
    for key, label in stories.REGION_LABELS:
        parts.append(f"{label} {regions[key]}")
    line = "  ·  ".join(parts)
    tw = pen.textlength(line, font=f_lab)
    pen.text(((PAGE - tw) / 2, y), line, font=f_lab, fill=pal["ink"])
    y += 18
    ford = sorted(fields.items(), key=lambda kv: -kv[1])
    fline = "9 FIELDS:  " + "  ·  ".join(f"{k} {v}" for k, v in ford)
    f2 = font("sans", 11)
    tw = pen.textlength(fline, font=f2)
    pen.text(((PAGE - tw) / 2, y), fline, font=f2, fill=pal["muted"])
    return y + 18


def kpi_strip(img, pen, pal, y, h):
    pen.text((MARGIN, y), "BY THE NUMBERS", font=font("sans_bold", 12),
             fill=pal["accent"])
    y += 16
    card_h = h - 16
    card_w = (PAGE - 2 * MARGIN - 4 * 10) // 5
    for i, (big, label, ctx) in enumerate(stories.KPI):
        assert big and label and ctx, "KPI card needs big + label + context"
        x0 = MARGIN + i * (card_w + 10)
        box = (x0, y, x0 + card_w, y + card_h)
        soft_shadow(img, box)
        pen = ImageDraw.Draw(img)
        pen.rounded_rectangle(box, 8, fill=pal["card"])
        pen.text((x0 + 10, y + 2), big, font=font("sans_bold", 18),
                 fill=pal["accent"])
        pen.text((x0 + 10, y + 22), fit(pen, label, font("sans", 10), card_w - 20),
                 font=font("sans", 10), fill=pal["ink"])
        pen.text((x0 + 10, y + 33), fit(pen, ctx, font("sans_bold", 10), card_w - 20),
                 font=font("sans_bold", 10), fill=pal["muted"])
    return y + card_h


def scene_card(img, pen, pal, box, story, big, scene_h=None, side=False,
               head_size=None):
    """One drawn scene card: number + headline + body + SOURCE + status.

    Body lines are adaptive: as many whole lines (max 2) as fit above the
    source line, so text can never overlap it."""
    n, headline, figure, _lon, _lat, src, _r, _f, status, _sh, body = story
    x0, y0, x1, y1 = box
    soft_shadow(img, box)
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle(box, 8, fill=pal["card"])
    if scene_h is None:
        scene_h = 72 if big else 26
    if head_size is None:
        head_size = 15 if big else 9
    f_head = font("serif_bold", head_size) if big else font("sans_bold", head_size)
    f_body = font("sans", 11 if big else 10)
    f_src = font("sans_bold", 10 if big else 9)
    if side:
        SCENES[n](img, (x0 + 2, y0 + 2, x0 + 98, y1 - 2), pal)
        pen = ImageDraw.Draw(img)
        tx0 = x0 + 104
        text_w = x1 - tx0 - 6
        ty = y0 + 5
    else:
        SCENES[n](img, (x0 + 2, y0 + 2, x1 - 2, y0 + 2 + scene_h), pal)
        pen = ImageDraw.Draw(img)
        tx0 = x0 + 6
        text_w = x1 - x0 - 12
        ty = y0 + 2 + scene_h + 4
    # number chip on the scene, top-left
    pen.ellipse([x0 + 6, y0 + 6, x0 + 28, y0 + 28], fill=pal["pin"],
                outline=(255, 255, 255), width=2)
    f_num = font("sans_bold", 12 if big else 11)
    tw = pen.textlength(str(n), font=f_num)
    pen.text((x0 + 17 - tw / 2, y0 + 10), str(n), font=f_num,
             fill=(255, 255, 255))
    max_lines = 2
    lines = wrap(pen, headline, f_head, text_w)
    for j, line in enumerate(lines[:max_lines]):
        pen.text((tx0, ty + j * (f_head.size + 2)), line, font=f_head,
                 fill=pal["ink"])
    ty += min(len(lines), max_lines) * (f_head.size + 2) + 2
    body_lines = wrap(pen, body, f_body, text_w)
    avail = (y1 - 14) - ty
    n_body = 2 if avail >= 2 * (f_body.size + 1) else (
        1 if avail >= f_body.size + 1 else 0)
    for j in range(n_body):
        line = body_lines[j]
        if j == n_body - 1 and len(body_lines) > n_body:
            line = fit(pen, line + " …", f_body, text_w)
        pen.text((tx0, ty + j * (f_body.size + 1)), line,
                 font=f_body, fill=pal["muted"])
    src_line = f"SOURCE: {src}  •  {status}" if big else f"{src}  •  {status}"
    pen.text((tx0, y1 - 13),
             fit(pen, src_line, f_src, text_w),
             font=f_src, fill=pal["accent"])
    return n


def scenes_band(img, pen, pal, y, h, layout):
    pen.text((MARGIN, y), "THE DAY IN PICTURES — STORIES 1–13",
             font=font("sans_bold", 12), fill=pal["accent"])
    y += 16
    drawn = []
    if layout == "A":
        large_h, small_h = 152, 92
        gap = 6
        lw = (PAGE - 2 * MARGIN - 2 * 12) // 3
        for i in range(3):
            x0 = MARGIN + i * (lw + 12)
            drawn.append(scene_card(
                img, pen, pal, (x0, y, x0 + lw, y + large_h),
                stories.STORIES[i], big=True))
        y += large_h + gap
        sw = (PAGE - 2 * MARGIN - 4 * 12) // 5
        for row in range(2):
            for c in range(5):
                x0 = MARGIN + c * (sw + 12)
                drawn.append(scene_card(
                    img, pen, pal,
                    (x0, y + row * (small_h + 4), x0 + sw,
                     y + row * (small_h + 4) + small_h),
                    stories.STORIES[3 + row * 5 + c], big=False))
        return y + 2 * small_h + 4, drawn
    # layout B: 3 large stacked in a left column, 10 small in a right grid
    col_w = 300
    large_h = 106
    for i in range(3):
        drawn.append(scene_card(
            img, pen, pal,
            (MARGIN, y + i * (large_h + 6), MARGIN + col_w,
             y + i * (large_h + 6) + large_h),
            stories.STORIES[i], big=True, scene_h=40, head_size=13))
    gx0 = MARGIN + col_w + 12
    gw = PAGE - MARGIN - gx0
    sw = (gw - 12) // 2
    sh = 64
    for row in range(5):
        for c in range(2):
            x0 = gx0 + c * (sw + 12)
            drawn.append(scene_card(
                img, pen, pal,
                (x0, y + row * (sh + 6), x0 + sw, y + row * (sh + 6) + sh),
                stories.STORIES[3 + row * 2 + c], big=False, side=True))
    # band height = the taller column (right grid: 5*64 + 4*6 = 344)
    return y + max(3 * large_h + 2 * 6, 5 * sh + 4 * 6), drawn


def utc_strip(pen, pal, y, h):
    pen.text((MARGIN, y), "THE DAY IN UTC",
             font=font("sans_bold", 12), fill=pal["accent"])
    y += 13
    col_w = (PAGE - 2 * MARGIN - 4 * 10) // 5
    for i, (t, event, n) in enumerate(stories.UTC_EVENTS):
        x0 = MARGIN + i * (col_w + 10)
        pen.text((x0, y), t, font=font("sans_bold", 15), fill=pal["accent"])
        pen.text((x0 + 52, y + 2), f"#{n:02d}",
                 font=font("sans_bold", 11), fill=pal["muted"])
        for j, line in enumerate(wrap(pen, event, font("sans", 10), col_w - 4)[:2]):
            pen.text((x0, y + 16 + j * 11), line, font=font("sans", 10),
                     fill=pal["ink"])
    return y + 16 + 22


def list_band(img, pen, pal, y, h):
    pen.text((MARGIN, y), "ALSO TODAY — STORIES 14–50",
             font=font("sans_bold", 12), fill=pal["accent"])
    y += 16
    chart_w = 260
    chart_box = (MARGIN, y, MARGIN + chart_w, y + h - 16)
    soft_shadow(img, chart_box)
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle(chart_box, 8, fill=pal["card"])
    draw_markets_chart(img, pen, pal,
                       (chart_box[0] + 10, chart_box[1] + 8,
                        chart_box[2] - 10, chart_box[3] - 8))
    # sourced list, 37 items in 3 columns, one line each
    items = stories.STORIES[13:]
    lx0 = MARGIN + chart_w + 10
    cols = 3
    per_col = (len(items) + cols - 1) // cols
    col_w = (PAGE - MARGIN - lx0 - (cols - 1) * 12) // cols
    row_h = (h - 16) // per_col
    f_num = font("sans_bold", 10)
    f_txt = font("sans", 9)
    drawn = []
    for c in range(cols):
        x0 = lx0 + c * (col_w + 12)
        for r, item in enumerate(items[c * per_col:(c + 1) * per_col]):
            n, _hd, _f, _lo, _la, src, _rg, _fd, _st, short, _b = item
            ry = y + r * row_h
            pen.text((x0, ry), f"{n:02d}", font=f_num, fill=pal["accent"])
            num_w = pen.textlength("00 ", font=f_num)
            short_src = src.split(" / ")[0]
            text = fit(pen, f"{short} — {short_src}", f_txt, col_w - num_w - 2)
            pen.text((x0 + num_w, ry), text, font=f_txt, fill=pal["ink"])
            drawn.append(n)
    return y + h - 16, drawn


def date_check(pen, pal, y, h):
    pen.text((MARGIN, y), "DATE CHECK — THESE ARE NOT 26 NOVEMBER",
             font=font("sans_bold", 12), fill=pal["accent"])
    y += 14
    cols = 2
    per_col = 4
    col_w = (PAGE - 2 * MARGIN - 20) // 2
    f_txt = font("sans", 10)
    f_dt = font("sans_bold", 10)
    for c in range(cols):
        x0 = MARGIN + c * (col_w + 20)
        for r, (what, when) in enumerate(
                stories.DATE_CHECK[c * per_col:(c + 1) * per_col]):
            ry = y + r * 11
            pen.text((x0, ry), "× ", font=f_dt, fill=pal["accent"])
            txt = fit(pen, f"{what} — {when}", f_txt, col_w - 14)
            pen.text((x0 + 14, ry), txt, font=f_txt, fill=pal["ink"])
    return y + 4 * 11


def legend_footer(pen, pal, y, h):
    parts = []
    for k, v in stories.STATUS_MEANING.items():
        parts.append(f"{k} = {v}")
    line1 = "HOW SURE:  " + "  ·  ".join(parts[:3])
    line2 = " " * 10 + "  ·  ".join(parts[3:])
    f = font("sans", 10)
    pen.text((MARGIN, y), line1, font=f, fill=pal["foot_ink"])
    pen.text((MARGIN, y + 12), line2, font=f, fill=pal["foot_ink"])
    pen.text((MARGIN, y + h - 13),
             "Sources are named on each story. Scenes are drawn illustrations, "
             "not photographs.",
             font=font("sans_bold", 11), fill=pal["foot_ink"])
    return y + h


def render(variant):
    pal, layout = VARIANTS[variant]
    img = Image.new("RGB", (PAGE, PAGE), pal["paper"])
    pen = ImageDraw.Draw(img)
    polygons = polygons_with_boxes()

    y = masthead(img, pen, pal, 56)
    y = region_fields(pen, pal, y + 2)
    y = kpi_strip(img, pen, pal, y + 2, 62)
    y, card_nums = scenes_band(img, pen, pal, y + 2, 370, layout)
    y = utc_strip(pen, pal, y + 2, 42)
    # map band
    pen.text((MARGIN, y), "WHERE IT HAPPENED — 13 PLACES ON THE MAP",
             font=font("sans_bold", 12), fill=pal["accent"])
    y += 16
    map_box = (MARGIN, y, PAGE - MARGIN, y + 134)
    soft_shadow(img, map_box)
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle(map_box, 8, fill=pal["card"],
                          outline=pal["line"], width=1)
    draw_map_section(img, pen, pal,
                     (map_box[0] + 6, map_box[1] + 4,
                      map_box[2] - 6, map_box[3] - 4), polygons)
    y = map_box[3] + 4
    y, list_nums = list_band(img, pen, pal, y, 176)
    y = date_check(pen, pal, y + 4, 56)
    # footer band
    pen.rectangle([0, 980, PAGE, PAGE], fill=pal["foot"])
    legend_footer(pen, pal, 984, 40)

    # ---- machine asserts (browser-visual-qa discipline) ----
    drawn = sorted(card_nums + list_nums)
    assert drawn == list(range(1, 51)), (
        f"story numbers drawn as text: {drawn}, expected 01-50")
    assert len(stories.PIN_NUMBERS) == 13, "map must carry exactly 13 pins"
    assert len(stories.KPI) == 5, "KPI strip must have 5 cards"
    assert len(stories.UTC_EVENTS) == 5, "UTC strip must have 5 events"
    assert len(stories.DATE_CHECK) == 8, "DATE CHECK must have 8 items"
    assert len(stories.MARKETS_CHART) == 3, "markets chart must have 3 bars"

    grain(img, SEED + sum(variant.encode()))
    return img


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "paper2"
    if variant not in VARIANTS:
        raise SystemExit(f"unknown variant {variant}; "
                         f"choose from {sorted(VARIANTS)}")
    img = render(variant)
    out = HERE / "variants" / f"{variant}-entry.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out, optimize=True)
    print(f"{variant}: {out} {out.stat().st_size} bytes "
          f"{img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
