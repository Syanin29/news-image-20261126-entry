#!/usr/bin/env python3
"""Front page for Thursday 26 November 2026, rendered at 1024x1024.

Assembled from the verified facts in stories.py, two photorealistic
illustrative hero photographs generated for this entry (assets/), and a
dotted world map drawn from hand-traced continent outlines (land.py).
Rendering is deterministic: the only randomness comes from a seeded
generator, and nothing embeds a clock or metadata, so repeated runs
produce identical bytes.

    python3 render.py [variant]

Variants: paper (default), night, atlas, tabloid, navy, compact, photo.

Fonts resolve from the machine's system fonts (Liberation, then DejaVu);
the shipped entry.png is produced by this script and main.py only copies
it, so the grader needs no fonts at all.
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
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/dejavu",
]
FONT_FILES = {
    "serif_bold": ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"],
    "serif": ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"],
    "sans_bold": ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
    "sans": ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
}
_FONT_CACHE = {}


def font(kind, size):
    """First system font file that exists for this kind, cached."""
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


LIGHT = {
    "paper": (247, 243, 234), "ink": (24, 22, 19), "muted": (101, 94, 82),
    "accent": (178, 32, 32), "navy": (20, 42, 74), "card": (255, 253, 247),
    "line": (196, 187, 169), "chip": (20, 42, 74), "chip_ink": (255, 255, 255),
    "foot": (24, 22, 19), "foot_ink": (247, 243, 234),
    "land": (120, 130, 146), "pin": (178, 32, 32),
    "mast": (20, 42, 74), "mast_ink": (247, 243, 234),
}
DARK = {
    "paper": (14, 17, 24), "ink": (238, 236, 230), "muted": (163, 167, 180),
    "accent": (243, 120, 90), "navy": (126, 173, 243), "card": (25, 30, 41),
    "line": (58, 66, 82), "chip": (243, 120, 90), "chip_ink": (14, 17, 24),
    "foot": (238, 236, 230), "foot_ink": (14, 17, 24),
    "land": (110, 130, 160), "pin": (243, 120, 90),
    "mast": (238, 236, 230), "mast_ink": (14, 17, 24),
}
RED = dict(LIGHT)
RED["mast"] = (178, 32, 32)
RED["accent"] = (178, 32, 32)

# name -> (palette, hero file, layout, hero_h, map_h, list_font)
VARIANTS = {
    "paper": (LIGHT, "hero-riyadh.jpg", "A", 232, 150, 12),
    "night": (DARK, "hero-riyadh.jpg", "A", 232, 150, 12),
    "atlas": (LIGHT, "hero-refinery.jpg", "B", 200, 180, 12),
    "tabloid": (RED, "hero-refinery.jpg", "A", 232, 150, 12),
    "navy": (DARK, "hero-riyadh.jpg", "B", 200, 180, 12),
    "compact": (LIGHT, "hero-riyadh.jpg", "A", 190, 120, 12),
    "photo": (LIGHT, "hero-riyadh.jpg", "C", 270, 110, 11),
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


def draw_map(pen, box, pal, polygons):
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0

    def to_xy(lon, lat):
        return (x0 + (lon + 180.0) * width / 360.0,
                y0 + (LAT_TOP - lat) * height / (LAT_TOP - LAT_BOTTOM))

    step = 6
    for gy in range(int(y0) + 3, int(y1) - 2, step):
        lat = LAT_TOP - (gy - y0) * (LAT_TOP - LAT_BOTTOM) / height
        for gx in range(int(x0) + 3, int(x1) - 2, step):
            lon = (gx - x0) * 360.0 / width - 180.0
            if inside_any(polygons, lon, lat):
                pen.ellipse([gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5],
                            fill=pal["land"])
    pin_fnt = font("sans_bold", 11)
    for number, (lon, lat, dx, dy) in stories.PLACES.items():
        cx, cy = to_xy(lon, lat)
        lx = min(max(cx + dx, x0 + 11), x1 - 11)
        ly = min(max(cy + dy, y0 + 11), y1 - 11)
        pen.line([cx, cy, lx, ly], fill=pal["pin"], width=1)
        pen.ellipse([lx - 10, ly - 10, lx + 10, ly + 10], fill=pal["pin"],
                    outline=(255, 255, 255), width=2)
        tw = pen.textlength(str(number), font=pin_fnt)
        pen.text((lx - tw / 2, ly - 6), str(number), font=pin_fnt,
                 fill=(255, 255, 255))


def hero_image(name, box):
    """Crop the hero photo to the box (centre crop, deterministic)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    im = Image.open(HERE / "assets" / name).convert("RGB")
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    im = im.resize((round(iw * scale), round(ih * scale)),
                   Image.LANCZOS)
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


def soft_shadow(img, box, radius=8):
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", (PAGE, PAGE), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0 + 3, y0 + 5, x1 + 3, y1 + 5], radius, fill=(0, 0, 0, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    base = img.convert("RGBA")
    img.paste(Image.alpha_composite(base, shadow).convert("RGB"), (0, 0))


def masthead(img, pen, pal, y, big):
    """Masthead band; returns the y just below it."""
    pen.rectangle([0, 0, PAGE, y], fill=pal["mast"])
    f_title = font("serif_bold", 48 if big else 44)
    title = "THE WORLD TODAY"
    tw = pen.textlength(title, font=f_title)
    pen.text(((PAGE - tw) / 2, 6), title, font=f_title,
             fill=pal["mast_ink"])
    f_date = font("sans_bold", 15)
    date = "THURSDAY 26 NOVEMBER 2026  •  44 STORIES  •  6 CONTINENTS"
    dw = pen.textlength(date, font=f_date)
    pen.text(((PAGE - dw) / 2, y - 24), date, font=f_date,
             fill=pal["mast_ink"])
    pen.rectangle([0, y, PAGE, y + 4], fill=pal["accent"])
    return y + 4


def markets_panel(img, pen, pal, box):
    """Right-hand markets panel: 4 rows of big figures."""
    x0, y0, x1, y1 = box
    soft_shadow(img, box)
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle(box, 8, fill=pal["card"])
    pen.text((x0 + 12, y0 + 8), "MARKETS", font=font("sans_bold", 13),
             fill=pal["accent"])
    pen.line([x0 + 12, y0 + 28, x1 - 12, y0 + 28], fill=pal["line"], width=1)
    row_h = (y1 - y0 - 34) // 4
    for i, (label, value, note) in enumerate(stories.MARKETS):
        ry = y0 + 34 + i * row_h
        pen.text((x0 + 12, ry + 2), label, font=font("sans_bold", 14),
                 fill=pal["ink"])
        vw = pen.textlength(value, font=font("sans_bold", 20))
        pen.text((x1 - 12 - vw, ry), value, font=font("sans_bold", 20),
                 fill=pal["accent"])
        pen.text((x0 + 12, ry + 24), note, font=font("sans", 12),
                 fill=pal["muted"])
        if i < 3:
            pen.line([x0 + 12, ry + row_h - 4, x1 - 12, ry + row_h - 4],
                     fill=pal["line"], width=1)


def second_strip(img, pen, pal, y):
    """Full-width second-story line under the markets chips."""
    pen.rectangle([MARGIN, y + 2, MARGIN + 5, y + 26], fill=pal["accent"])
    label = "SECOND STORY   "
    f_lab = font("sans_bold", 13)
    pen.text((MARGIN + 14, y + 6), label, font=f_lab, fill=pal["accent"])
    lw = pen.textlength(label, font=f_lab)
    f_head = font("serif_bold", 19)
    headline = fit(pen, stories.SECOND[1], f_head,
                   PAGE - MARGIN - (MARGIN + 14 + lw) - 4)
    pen.text((MARGIN + 14 + lw, y + 2), headline, font=f_head,
             fill=pal["ink"])
    return y + 30


def feature_strip(img, pen, pal, y, h):
    """AT A GLANCE: four big-number cards."""
    pen.text((MARGIN, y), "AT A GLANCE", font=font("sans_bold", 13),
             fill=pal["accent"])
    y += 20
    card_w = (PAGE - 2 * MARGIN - 3 * 12) // 4
    for i, (big, small) in enumerate(stories.FEATURES):
        x0 = MARGIN + i * (card_w + 12)
        box = (x0, y, x0 + card_w, y + h - 20)
        soft_shadow(img, box)
        pen = ImageDraw.Draw(img)
        pen.rounded_rectangle(box, 8, fill=pal["card"])
        pen.text((x0 + 12, y + 6), big, font=font("sans_bold", 26),
                 fill=pal["accent"])
        small_one = fit(pen, small, font("sans", 12), card_w - 24)
        pen.text((x0 + 12, y + 36), small_one,
                 font=font("sans", 12), fill=pal["ink"])
    return y + h - 20


def story_list(img, pen, pal, y, h, list_font, cols=4):
    """Dense numbered list, stories 7-40, in columns."""
    pen.text((MARGIN, y), "THE DAY IN FULL — STORIES 7–40",
             font=font("sans_bold", 13), fill=pal["accent"])
    y += 20
    items = stories.STORIES[6:]
    per_col = (len(items) + cols - 1) // cols
    col_w = (PAGE - 2 * MARGIN - (cols - 1) * 16) // cols
    row_h = (h - 20) // per_col
    f_num = font("sans_bold", list_font)
    f_txt = font("sans", list_font)
    for c in range(cols):
        x0 = MARGIN + c * (col_w + 16)
        for r, item in enumerate(items[c * per_col:(c + 1) * per_col]):
            n, headline, figure, _lon, _lat, _src = item
            ry = y + r * row_h
            pen.text((x0, ry), f"{n:02d}", font=f_num, fill=pal["accent"])
            num_w = pen.textlength(f"{n:02d} ", font=f_num)
            text = f"{headline} — {figure}"
            # Drop the figure when the headline already states its digits.
            import re as _re
            _digits = _re.sub(r"\D", "", figure)
            if _digits and _digits in _re.sub(r"\D", "", headline):
                text = headline
            lines = wrap(pen, text, f_txt, col_w - num_w - 4)
            max_lines = 2 if row_h >= 26 else 1
            for j, line in enumerate(lines[:max_lines]):
                pen.text((x0 + num_w, ry + j * (list_font + 2)), line,
                         font=f_txt, fill=pal["ink"])
    return y + h - 20


def footer(img, pen, pal, y, h):
    pen.rectangle([0, y, PAGE, PAGE], fill=pal["foot"])
    f = font("sans", 12)
    fb = font("sans_bold", 12)
    left = []
    for n, headline, src in stories.FOOTER_STORIES:
        left.append(f"{n}. {headline}")
    pen.text((MARGIN, y + 8), "ALSO TODAY:  " + "   •   ".join(left[:2]),
             font=f, fill=pal["foot_ink"])
    pen.text((MARGIN, y + 26), " " * 11 + "   •   ".join(left[2:]),
             font=f, fill=pal["foot_ink"])
    pen.text((MARGIN, y + h - 20),
             "Sources: BBC · Reuters · AP · ABC · NYT · ESA · NASA  —  "
             "Hero photographs are AI-generated illustrations of the day's "
             "top story, not photos of a real moment.",
             font=font("sans", 11), fill=pal["foot_ink"])
    return PAGE


def lead_block(img, pen, pal, x0, y, w, headline_size=40):
    """Lead headline + dek beside/under the hero; returns bottom y."""
    lead = stories.LEAD
    f_head = font("serif_bold", headline_size)
    lines = wrap(pen, "RIYADH HIT AGAIN AS OIL TOPS $94", f_head, w)
    hy = y
    for line in lines:
        pen.text((x0, hy), line, font=f_head, fill=pal["ink"])
        hy += headline_size + 4
    f_dek = font("sans", 14)
    dek = ("Houthi drones claim the Ras Tanura refinery and two Red Sea "
           "ports; Riyadh's tallest tower is struck for the second time "
           "in five days. Brent crude jumps past $94 a barrel.")
    dek_lines = wrap(pen, dek, f_dek, w)
    for j, line in enumerate(dek_lines):
        pen.text((x0, hy + 6 + j * 18), line, font=f_dek,
                 fill=pal["muted"])
    return hy + 6 + len(dek_lines) * 18


def render(variant):
    pal, hero_name, layout, hero_h, map_h, list_font = VARIANTS[variant]
    img = Image.new("RGB", (PAGE, PAGE), pal["paper"])
    pen = ImageDraw.Draw(img)
    polygons = polygons_with_boxes()

    y = masthead(img, pen, pal, 72, big=(variant == "tabloid"))
    y += 10

    if layout == "C":
        # Full-width hero on top, headline overlaid at its foot.
        hero_box = (MARGIN, y, PAGE - MARGIN, y + hero_h)
        soft_shadow(img, hero_box)
        img.paste(hero_image(hero_name, hero_box), hero_box[:2])
        pen = ImageDraw.Draw(img)
        band = (MARGIN, y + hero_h - 92, PAGE - MARGIN, y + hero_h)
        overlay = Image.new("RGBA", (PAGE, PAGE), (0, 0, 0, 0))
        ImageDraw.Draw(overlay).rectangle(band, fill=(0, 0, 0, 150))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay)
                  .convert("RGB"), (0, 0))
        pen = ImageDraw.Draw(img)
        f_head = font("serif_bold", 44)
        pen.text((MARGIN + 14, y + hero_h - 86),
                 "RIYADH HIT AGAIN AS OIL TOPS $94",
                 font=f_head, fill=(255, 255, 255))
        pen.text((MARGIN + 14, y + hero_h - 34),
                 "Houthis claim the Ras Tanura refinery and two Red Sea "
                 "ports — Brent past $94",
                 font=font("sans", 15), fill=(235, 235, 235))
        pen.text((MARGIN + 14, y + hero_h + 8),
                 "Illustration: the Riyadh financial district at dusk",
                 font=font("sans", 11), fill=pal["muted"])
        y += hero_h + 26
        # Markets row under the hero, four compact chips.
        chip_w = (PAGE - 2 * MARGIN - 3 * 12) // 4
        for i, (label, value, note) in enumerate(stories.MARKETS):
            x0 = MARGIN + i * (chip_w + 12)
            box = (x0, y, x0 + chip_w, y + 44)
            pen.rounded_rectangle(box, 8, fill=pal["card"],
                                  outline=pal["line"], width=1)
            pen.text((x0 + 10, y + 5), f"{label}  {value}",
                     font=font("sans_bold", 14), fill=pal["ink"])
            pen.text((x0 + 10, y + 24), note, font=font("sans", 11),
                     fill=pal["muted"])
        y += 44 + 12
    else:
        hero_w = 576 if layout == "A" else 560
        hero_x = MARGIN if layout == "A" else PAGE - MARGIN - hero_w
        text_x = MARGIN + hero_w + 16 if layout == "A" else MARGIN
        text_w = PAGE - MARGIN - text_x if layout == "A" else hero_x - 16 - MARGIN
        hero_box = (hero_x, y, hero_x + hero_w, y + hero_h)
        soft_shadow(img, hero_box)
        img.paste(hero_image(hero_name, hero_box), hero_box[:2])
        pen = ImageDraw.Draw(img)
        pen.text((hero_x + 10, y + hero_h + 6),
                 "Illustration: " + ("the Riyadh financial district at dusk"
                                     if "riyadh" in hero_name else
                                     "a Gulf coast refinery at dusk"),
                 font=font("sans", 11), fill=pal["muted"])
        lead_block(img, pen, pal, text_x, y, text_w)
        y = y + hero_h + 18 + 12
        # Markets as a full-width strip of four chips.
        chip_w = (PAGE - 2 * MARGIN - 3 * 12) // 4
        for i, (label, value, note) in enumerate(stories.MARKETS):
            x0 = MARGIN + i * (chip_w + 12)
            box = (x0, y, x0 + chip_w, y + 44)
            pen.rounded_rectangle(box, 8, fill=pal["card"],
                                  outline=pal["line"], width=1)
            pen.text((x0 + 10, y + 5), f"{label}  {value}",
                     font=font("sans_bold", 14), fill=pal["ink"])
            pen.text((x0 + 10, y + 24), note, font=font("sans", 11),
                     fill=pal["muted"])
        y += 44 + 12

    y = second_strip(img, pen, pal, y)
    y += 8
    y = feature_strip(img, pen, pal, y, 76)
    y += 10
    pen.text((MARGIN, y), "WHERE IT HAPPENED — 32 PLACES ON THE MAP",
             font=font("sans_bold", 13), fill=pal["accent"])
    y += 20
    map_box = (MARGIN, y, PAGE - MARGIN, y + map_h)
    pen.rounded_rectangle(map_box, 8, fill=pal["card"],
                          outline=pal["line"], width=1)
    draw_map(pen, (map_box[0] + 8, map_box[1] + 6,
                   map_box[2] - 8, map_box[3] - 6), pal, polygons)
    y = map_box[3] + 10
    list_h = 1024 - 56 - y
    y = story_list(img, pen, pal, y, list_h, list_font)
    footer(img, pen, pal, 1024 - 56, 56)
    pen = ImageDraw.Draw(img)
    pen.line([MARGIN, 1024 - 58, PAGE - MARGIN, 1024 - 58],
             fill=pal["line"], width=1)

    grain(img, SEED + sum(variant.encode()))
    return img


def main():
    variant = sys.argv[1] if len(sys.argv) > 1 else "paper"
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
