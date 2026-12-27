"""Themed environment art: arena floors and wall tiles for the factory, desert and maya maps."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

import design_maps
from art_common import new, save

TILE = 64
COLS, ROWS = design_maps.COLS, design_maps.ROWS
ARENA_W, ARENA_H = COLS * TILE, ROWS * TILE


# ------------------------------------------------------------------ tile helpers
def _grain(d, rng, n, base, amp):
    for _ in range(n):
        x, y = rng.randrange(TILE), rng.randrange(TILE)
        v = rng.randint(-amp, amp)
        d.point((x, y), fill=(base[0] + v, base[1] + v, base[2] + v, 255))


def _tile(base):
    img = Image.new("RGBA", (TILE, TILE), base + (255,))
    return img, ImageDraw.Draw(img)


def _crack(d, rng, col, width=1):
    x, y = rng.randint(4, 58), rng.randint(4, 58)
    pts = [(x, y)]
    for _ in range(rng.randint(3, 6)):
        x += rng.randint(-12, 12)
        y += rng.randint(-12, 12)
        pts.append((max(1, min(62, x)), max(1, min(62, y))))
    d.line(pts, fill=col, width=width)


def asphalt(rng):
    img, d = _tile((50, 52, 58))
    _grain(d, rng, 170, (50, 52, 58), 10)
    if rng.random() < 0.30:
        px, py = rng.randint(6, 38), rng.randint(6, 38)
        d.rectangle((px, py, px + rng.randint(10, 20), py + rng.randint(6, 14)),
                    fill=(44, 46, 52, 255))
    if rng.random() < 0.35:
        _crack(d, rng, (34, 36, 40, 255))
    if rng.random() < 0.12:
        cx, cy = rng.randint(14, 50), rng.randint(14, 50)
        d.ellipse((cx - 9, cy - 6, cx + 9, cy + 6), fill=(38, 40, 46, 255))
        d.ellipse((cx - 4, cy - 3, cx + 3, cy + 2), fill=(58, 62, 70, 255))
    return img


def concrete(rng):
    img, d = _tile((104, 106, 102))
    _grain(d, rng, 130, (104, 106, 102), 7)
    d.line((0, 63, 63, 63), fill=(84, 86, 82, 255), width=1)
    d.line((63, 0, 63, 63), fill=(84, 86, 82, 255), width=1)
    d.line((0, 0, 62, 0), fill=(122, 124, 118, 255), width=1)
    d.line((0, 0, 0, 62), fill=(120, 122, 116, 255), width=1)
    if rng.random() < 0.25:
        cx, cy = rng.randint(12, 52), rng.randint(12, 52)
        r = rng.randint(5, 11)
        d.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 0.6), fill=(92, 94, 90, 255))
    if rng.random() < 0.20:
        _crack(d, rng, (82, 84, 80, 255))
    return img


def sand(rng):
    img, d = _tile((198, 172, 116))
    _grain(d, rng, 160, (198, 172, 116), 8)
    for _ in range(rng.randint(1, 2)):
        y0 = rng.randint(8, 56)
        ph = rng.random() * 6.0
        pts = []
        for x in range(0, 65, 6):
            pts.append((x, y0 + math.sin(x / 9.0 + ph) * 3.0 + (x / 64.0) * rng.uniform(-2, 2)))
        d.line(pts, fill=(184, 156, 100, 255), width=1)
    for _ in range(rng.randint(0, 3)):
        x, y = rng.randrange(4, 60), rng.randrange(4, 60)
        d.ellipse((x, y, x + 2, y + 1), fill=(156, 134, 92, 255))
    return img


def cobble(rng):
    img, d = _tile((146, 120, 82))
    _grain(d, rng, 60, (146, 120, 82), 6)
    for row in range(4):
        y0 = row * 16
        off = 11 if row % 2 else 0
        for k in range(-1, 4):
            x0 = off + k * 22
            v = rng.randint(-9, 9)
            col = (176 + v, 148 + v, 102 + v, 255)
            r0 = (max(0, x0 + 1), y0 + 1)
            r1 = (min(63, x0 + 20), y0 + 15)
            if r1[0] > r0[0] and r1[1] > r0[1]:
                d.rectangle((r0[0], r0[1], r1[0], r1[1]), fill=col)
                d.line((r0[0], r0[1], r1[0], r0[1]), fill=(196 + v, 168 + v, 120 + v, 255), width=1)
    if rng.random() < 0.2:
        _crack(d, rng, (112, 90, 60, 255))
    for _ in range(rng.randint(0, 4)):
        x, y = rng.randrange(60), rng.randrange(60)
        d.point((x, y), fill=(204, 178, 122, 255))
    return img


def grass(rng):
    img, d = _tile((72, 106, 52))
    _grain(d, rng, 130, (72, 106, 52), 10)
    for _ in range(rng.randint(1, 2)):
        cx, cy = rng.randint(10, 54), rng.randint(10, 54)
        r = rng.randint(6, 12)
        d.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 0.6), fill=(62, 94, 46, 255))
    for _ in range(rng.randint(6, 11)):
        x, y = rng.randrange(4, 60), rng.randrange(4, 60)
        d.line((x, y, x + rng.randint(-2, 2), y - rng.randint(2, 4)), fill=(94, 132, 64, 255), width=1)
    if rng.random() < 0.08:
        x, y = rng.randrange(6, 58), rng.randrange(6, 58)
        d.point((x, y), fill=(228, 218, 140, 255))
        d.point((x + 1, y), fill=(228, 218, 140, 255))
    return img


def slab(rng):
    img, d = _tile((96, 98, 92))
    for qx in (0, 32):
        for qy in (0, 32):
            v = rng.randint(-8, 8)
            d.rectangle((qx + 2, qy + 2, qx + 30, qy + 30), fill=(122 + v, 124 + v, 118 + v, 255))
            d.line((qx + 2, qy + 2, qx + 30, qy + 2), fill=(146 + v, 148 + v, 140 + v, 255), width=1)
            d.line((qx + 2, qy + 29, qx + 30, qy + 29), fill=(98 + v, 100 + v, 94 + v, 255), width=1)
    _grain(d, rng, 70, (124, 126, 120), 6)
    if rng.random() < 0.55:
        col = (74, 100, 58, 255)
        d.line((31, 2, 31, 20), fill=col, width=2)
        d.line((2, 31, 24, 31), fill=col, width=2)
        d.point((31, 26), fill=col)
        d.point((28, 31), fill=col)
    if rng.random() < 0.25:
        _crack(d, rng, (88, 90, 84, 255))
    return img


def ramp(rng):
    img, d = _tile((108, 110, 104))
    for y in range(0, 64, 8):
        v = rng.randint(-6, 6)
        d.rectangle((0, y, 63, y + 7), fill=(118 + v, 120 + v, 114 + v, 255))
        d.line((0, y, 63, y), fill=(146 + v, 148 + v, 140 + v, 255), width=1)
        d.line((0, y + 7, 63, y + 7), fill=(84 + v, 86 + v, 80 + v, 255), width=1)
    _grain(d, rng, 40, (118, 120, 114), 6)
    if rng.random() < 0.4:
        d.line((2, 4, 12, 4), fill=(74, 100, 58, 255), width=2)
        d.line((50, 60, 62, 60), fill=(74, 100, 58, 255), width=2)
    return img


def hall(rng):
    img, d = _tile((80, 84, 80))
    _grain(d, rng, 90, (80, 84, 80), 7)
    d.rectangle((4, 4, 59, 59), outline=(62, 66, 62, 255), width=2)
    d.rectangle((8, 8, 55, 55), outline=(100, 104, 98, 255), width=1)
    cy = 32
    d.line((14, cy, 50, cy), fill=(96, 100, 94, 255), width=2)
    d.line((cy, 14, cy, 50), fill=(96, 100, 94, 255), width=2)
    d.rectangle((26, 26, 38, 38), outline=(110, 114, 106, 255), width=2)
    if rng.random() < 0.45:
        col = (64, 88, 54, 255)
        d.line((4, 6, 4, 16), fill=col, width=2)
        d.line((58, 48, 58, 60), fill=col, width=2)
        d.point((12, 58), fill=col)
    return img


TILE_PAINTERS = {
    "asphalt": asphalt, "interior": concrete, "sand": sand, "cobble": cobble,
    "grass": grass, "slab": slab, "ramp": ramp, "hall": hall,
}
THEME_BASE = {"factory": "asphalt", "desert": "sand", "maya": "grass"}
FLOOR_SEED = {"factory": 1024, "desert": 2048, "maya": 3072}


# ------------------------------------------------------------------ floors
def _puddles(img, zones):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for (c0, c1, r0, r1, _) in zones:
        if _ != "puddle":
            continue
        x0, y0 = c0 * TILE + 8, r0 * TILE + 8
        x1, y1 = (c1 + 1) * TILE - 8, (r1 + 1) * TILE - 8
        d.ellipse((x0, y0, x1, y1), fill=(52, 88, 104, 165), outline=(44, 70, 80, 200), width=3)
        w, h = x1 - x0, y1 - y0
        d.ellipse((x0 + w * 0.14, y0 + h * 0.16, x0 + w * 0.45, y0 + h * 0.44), fill=(92, 134, 150, 120))
        d.arc((x0 + w * 0.45, y0 + h * 0.45, x0 + w * 0.86, y0 + h * 0.86), 20, 120,
              fill=(120, 160, 170, 130), width=2)
        d.ellipse((x0 + w * 0.28, y0 + h * 0.34, x0 + w * 0.36, y0 + h * 0.42), fill=(150, 190, 196, 120))
    return Image.alpha_composite(img, ov)


def _dashes(d, y, x0, x1, dash=26, gap=26, col=(216, 192, 96, 170), w=5):
    x = x0
    while x < x1:
        d.rectangle((x, y - 2, min(x1, x + dash), y + 2), fill=col)
        x += dash + gap


def _big_letter(d, text, cx, cy, size, col):
    try:
        font = ImageFont.load_default(size=size)
        d.text((cx, cy), text, font=font, fill=col, anchor="mm")
    except Exception:
        w, h = size // 2, size // 2
        d.rectangle((cx - w, cy - h, cx + w, cy + h), outline=col, width=6)
        d.line((cx - w, cy + h, cx + w, cy - h), fill=col, width=6)


def _overlay_theme(theme, grid, zones, rng):
    """Painted markings, shadows and vignette on top of the floor tiles."""
    ov = Image.new("RGBA", (ARENA_W, ARENA_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    if theme == "factory":
        # road markings on the top and bottom streets
        for row in (2, 22):
            _dashes(d, row * TILE + 32, TILE + 20, ARENA_W - TILE - 20)
        # hazard stripe around the workshop interior
        x0, y0 = 8 * TILE, 4 * TILE
        x1, y1 = 32 * TILE, 20 * TILE
        for i in range(0, 14):
            off = i * 24
            d.polygon([(x0 + off - 10, y0 + 8), (x0 + off + 2, y0 + 8),
                       (x0 + off - 4, y0 + 22), (x0 + off - 16, y0 + 22)], fill=(214, 172, 54, 170))
        _big_letter(d, "A", 13 * TILE + 32, 12 * TILE + 20, 150, (222, 222, 214, 110))
        _big_letter(d, "B", 26 * TILE + 32, 12 * TILE + 20, 150, (222, 222, 214, 110))
    elif theme == "desert":
        # tire tracks through the streets
        for off in (-15, 15):
            pts = []
            for x in range(20, ARENA_W - 20, 32):
                pts.append((x, 12 * TILE + off + math.sin(x / 130.0) * 6))
            d.line(pts, fill=(132, 104, 66, 70), width=7)
        for row in (6, 19):
            for off in (-12, 12):
                d.line((40, row * TILE + off, ARENA_W - 40, row * TILE + off),
                       fill=(132, 104, 66, 45), width=6)
    elif theme == "maya":
        # sandy paths around the stone slabs
        for (c0, c1, r0, r1, kind) in zones:
            if kind == "puddle":
                _puddles(Image.new("RGBA", (4, 4)), [])
        # flower dots near the pyramid corners
        for _ in range(90):
            x, y = rng.randrange(30, ARENA_W - 30), rng.randrange(30, ARENA_H - 30)
            c, r = x // TILE, y // TILE
            if grid[r][c] in design_maps.WALKABLE and (c < 11 or c > 28):
                d.ellipse((x, y, x + 3, y + 3), fill=(232, 222, 150, 190))
                d.point((x + 1, y + 1), fill=(250, 180, 90, 200))

    # soft drop shadows under every wall / crate / car
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] in "#ck":
                x, y = c * TILE, r * TILE
                d.rectangle((x + 6, y + 56, x + 62, y + 72), fill=(0, 0, 0, 72))
                d.rectangle((x + 56, y + 6, x + 72, y + 64), fill=(0, 0, 0, 42))

    # vignette
    for i in range(10):
        a = 44 - i * 4
        d.rectangle((i * 12, i * 12, ARENA_W - 1 - i * 12, ARENA_H - 1 - i * 12),
                    outline=(0, 0, 0, a), width=12)
    return ov


def build_floor(theme):
    spec = design_maps.MAPS[theme]
    grid = design_maps.full_grid(spec["half"])
    zones = spec["zones"]
    rng = random.Random(FLOOR_SEED[theme])
    img = Image.new("RGBA", (ARENA_W, ARENA_H), (30, 30, 30, 255))

    zone_kind = {}
    for (c0, c1, r0, r1, kind) in zones:
        for r in range(max(0, r0), min(ROWS - 1, r1) + 1):
            for c in range(max(0, c0), min(COLS - 1, c1) + 1):
                if kind != "puddle":
                    zone_kind[(c, r)] = kind

    base_painter = TILE_PAINTERS[THEME_BASE[theme]]
    variants = {}
    for r in range(ROWS):
        for c in range(COLS):
            kind = zone_kind.get((c, r))
            painter = TILE_PAINTERS[kind] if kind else base_painter
            if kind == "puddle" or (kind is None and theme == "maya"):
                painter = grass if theme == "maya" else base_painter
            pool = variants.setdefault(painter, [painter(rng) for _ in range(6)])
            img.paste(rng.choice(pool), (c * TILE, r * TILE))

    img = Image.alpha_composite(img, _overlay_theme(theme, grid, zones, rng))
    if theme == "maya":
        img = _puddles(img, zones)
        # puddles sit above the shadows a little lighter; add shore reflection on top
    return img


# ------------------------------------------------------------------ wall tiles
def wall_factory():
    img, d = _tile((24, 26, 30))
    d.rectangle((2, 2, 61, 61), fill=(82, 90, 100, 255))
    d.rectangle((2, 2, 61, 61), outline=(124, 132, 142, 255), width=2)
    for x in range(8, 58, 6):
        d.line((x, 8, x, 48), fill=(66, 74, 84, 255), width=2)
        d.line((x + 2, 8, x + 2, 48), fill=(106, 114, 124, 255), width=1)
    d.rectangle((2, 2, 61, 7), fill=(70, 78, 88, 255))
    d.rectangle((2, 2, 61, 7), outline=(128, 136, 146, 255), width=1)
    for bx in (8, 20, 32, 44, 56):
        d.ellipse((bx - 2, 6, bx + 2, 10), fill=(44, 50, 58, 255), outline=(150, 156, 166, 255))
    # hazard band
    d.rectangle((2, 48, 61, 58), fill=(40, 42, 46, 255))
    for i in range(0, 64, 12):
        d.polygon([(2 + i, 58), (8 + i, 58), (16 + i, 48), (10 + i, 48)], fill=(216, 172, 52, 255))
    d.rectangle((2, 48, 61, 58), outline=(24, 26, 30, 255), width=1)
    for rx in (14, 38, 50):
        d.line((rx, 12, rx, 28), fill=(128, 84, 50, 255), width=2)
    d.line((2, 61, 61, 61), fill=(16, 18, 22, 255), width=2)
    return img


def crate_factory():
    img, d = _tile((18, 22, 28))
    d.rectangle((2, 2, 61, 61), fill=(52, 86, 132, 255))
    d.rectangle((2, 2, 61, 61), outline=(98, 132, 178, 255), width=2)
    d.rectangle((2, 2, 61, 9), fill=(40, 70, 110, 255))
    d.rectangle((2, 54, 61, 61), fill=(40, 70, 110, 255))
    for x in (10, 22, 32, 42, 54):
        d.line((x, 10, x, 53), fill=(36, 62, 100, 255), width=2)
        d.line((x + 2, 10, x + 2, 53), fill=(72, 106, 152, 255), width=1)
    for bx, by in ((6, 13), (58, 13), (6, 50), (58, 50)):
        d.rectangle((bx - 3, by - 3, bx + 3, by + 3), fill=(124, 128, 134, 255))
        d.point((bx, by), fill=(48, 52, 58, 255))
    d.rectangle((23, 22, 41, 38), fill=(232, 230, 220, 255))
    d.line((26, 26, 38, 26), fill=(60, 62, 66, 255), width=2)
    d.line((26, 31, 36, 31), fill=(60, 62, 66, 255), width=2)
    d.rectangle((26, 34, 34, 36), fill=(196, 70, 60, 255))
    for i in range(0, 64, 10):
        d.polygon([(8 + i, 54), (13 + i, 54), (16 + i, 46), (11 + i, 46)], fill=(216, 172, 52, 255))
    return img


def wall_desert():
    rng = random.Random(77)
    img, d = _tile((128, 96, 60))
    for row in range(4):
        y0 = row * 16
        off = 12 if row % 2 else 0
        for k in range(-1, 4):
            x0 = off + k * 24
            v = rng.randint(-10, 10)
            x_a, x_b = max(0, x0 + 1), min(63, x0 + 22)
            if x_b > x_a:
                d.rectangle((x_a, y0 + 1, x_b, y0 + 14), fill=(198 + v, 160 + v, 106 + v, 255))
                d.line((x_a, y0 + 1, x_b, y0 + 1), fill=(224 + v, 188 + v, 132 + v, 255), width=1)
                d.line((x_a, y0 + 14, x_b, y0 + 14), fill=(156 + v, 122 + v, 78 + v, 255), width=1)
    d.rectangle((0, 0, 63, 63), outline=(112, 84, 52, 255), width=2)
    # wooden beam
    d.rectangle((2, 4, 61, 10), fill=(122, 86, 50, 255))
    d.line((2, 4, 61, 4), fill=(156, 116, 72, 255), width=1)
    d.line((2, 10, 61, 10), fill=(88, 60, 34, 255), width=1)
    _crack(d, rng, (132, 100, 62, 255))
    for _ in range(14):
        x, y = rng.randint(6, 58), rng.randint(40, 61)
        d.point((x, y), fill=(214, 184, 128, 255))
    return img


def crate_desert():
    rng = random.Random(31)
    img, d = _tile((104, 98, 86))
    d.polygon([(8, 4), (55, 4), (60, 60), (3, 60)], fill=(164, 158, 144, 255))
    d.rectangle((6, 2, 57, 8), fill=(184, 178, 162, 255))
    d.rectangle((6, 2, 57, 8), outline=(120, 114, 102, 255), width=1)
    d.line((3, 60, 60, 60), fill=(84, 78, 68, 255), width=3)
    d.rectangle((4, 44, 60, 55), fill=(212, 206, 190, 255))
    for i in range(0, 64, 12):
        d.polygon([(6 + i, 55), (12 + i, 55), (17 + i, 44), (11 + i, 44)], fill=(196, 70, 58, 255))
    _crack(d, rng, (118, 112, 100, 255))
    for _ in range(18):
        x, y = rng.randint(8, 54), rng.randint(10, 42)
        d.point((x, y), fill=(140, 134, 120, 255))
    # rebar
    d.line((16, 8, 12, 1), fill=(74, 58, 48, 255), width=2)
    d.line((46, 8, 50, 2), fill=(74, 58, 48, 255), width=2)
    return img


def car_desert():
    rng = random.Random(53)
    img, d = _tile((198, 172, 116))
    _grain(d, rng, 30, (198, 172, 116), 8)
    # wheels
    for (x0, y0, x1, y1) in ((10, 8, 22, 14), (40, 8, 53, 14), (10, 50, 22, 56), (40, 50, 53, 56)):
        d.rounded_rectangle((x0, y0, x1, y1), 2, fill=(34, 34, 38, 255))
    # body
    d.ellipse((12, 46, 52, 58), fill=(120, 96, 62, 255))
    d.rounded_rectangle((3, 12, 61, 52), 10, fill=(152, 76, 48, 255), outline=(92, 44, 30, 255), width=2)
    d.rounded_rectangle((17, 15, 47, 49), 6, fill=(132, 64, 42, 255), outline=(88, 42, 30, 255), width=1)
    # windshield and rear window (broken)
    d.polygon([(47, 17), (59, 22), (59, 42), (47, 47)], fill=(72, 96, 106, 255), outline=(44, 56, 62, 255))
    d.polygon([(17, 19), (6, 24), (6, 40), (17, 45)], fill=(64, 86, 96, 255), outline=(44, 56, 62, 255))
    d.line((49, 20, 57, 34), fill=(178, 204, 210, 255), width=1)
    d.line((52, 30, 50, 42), fill=(178, 204, 210, 255), width=1)
    d.line((9, 28, 15, 36), fill=(40, 52, 58, 255), width=1)
    # rust and dents
    for _ in range(7):
        x, y = rng.randint(20, 46), rng.randint(18, 46)
        r = rng.randint(2, 4)
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(102, 56, 36, 255))
    # open hood gap
    d.line((30, 13, 30, 49), fill=(96, 46, 32, 255), width=1)
    d.rectangle((24, 28, 40, 34), fill=(166, 154, 132, 255), outline=(92, 44, 30, 255))
    return img


def wall_maya():
    rng = random.Random(91)
    img, d = _tile((50, 62, 48))
    for row in range(2):
        for col in range(2):
            v = rng.randint(-8, 8)
            x0, y0 = col * 32, row * 32
            d.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 30), fill=(118 + v, 132 + v, 116 + v, 255))
            d.rectangle((x0 + 2, y0 + 2, x0 + 30, y0 + 30), outline=(78, 90, 78, 255), width=2)
            d.line((x0 + 4, y0 + 4, x0 + 28, y0 + 4), fill=(148 + v, 160 + v, 142 + v, 255), width=1)
            d.line((x0 + 4, y0 + 28, x0 + 28, y0 + 28), fill=(96 + v, 108 + v, 94 + v, 255), width=1)
    # carved glyphs
    for (gx, gy) in ((11, 11), (43, 11), (11, 43), (43, 43)):
        d.rectangle((gx - 4, gy - 4, gx + 4, gy + 4), outline=(72, 86, 72, 255), width=2)
        d.point((gx, gy), fill=(72, 86, 72, 255))
        d.line((gx - 6, gy, gx - 4, gy), fill=(72, 86, 72, 255))
        d.line((gx + 4, gy, gx + 6, gy), fill=(72, 86, 72, 255))
    # moss
    for _ in range(10):
        x, y = rng.randint(2, 58), rng.randint(2, 58)
        d.line((x, y, x + rng.randint(2, 5), y + rng.randint(0, 2)), fill=(70, 100, 56, 255), width=2)
    return img


def crate_maya():
    rng = random.Random(17)
    img, d = _tile((48, 60, 46))
    d.rectangle((5, 5, 58, 58), fill=(108, 120, 106, 255))
    d.rectangle((5, 5, 58, 58), outline=(66, 78, 66, 255), width=3)
    d.rectangle((11, 11, 52, 52), outline=(84, 98, 84, 255), width=2)
    d.rectangle((11, 11, 52, 11), fill=(148, 160, 142, 255))
    d.ellipse((24, 24, 40, 40), outline=(62, 76, 62, 255), width=3)
    d.line((32, 28, 32, 36), fill=(62, 76, 62, 255), width=2)
    d.line((28, 32, 36, 32), fill=(62, 76, 62, 255), width=2)
    for _ in range(8):
        x, y = rng.randint(6, 56), rng.randint(6, 56)
        d.line((x, y, x + rng.randint(3, 6), y + rng.randint(-2, 2)), fill=(74, 104, 54, 255), width=2)
    return img


def preview_floors(floors):
    w, h = 800, 500
    sheet = Image.new("RGB", (w, h * 3), (20, 20, 22))
    for i, theme in enumerate(design_maps.ORDER):
        im = floors[theme].convert("RGB").resize((w, h), Image.LANCZOS)
        sheet.paste(im, (0, i * h))
    out = os.path.join(os.environ.get("TEMP", "/tmp"), "af_maps_preview.png")
    sheet.save(out)
    print("maps preview:", out)


def generate():
    made = []
    floors = {}
    for theme in design_maps.ORDER:
        floors[theme] = build_floor(theme)
        made.append(save(floors[theme], "arena_floor_%s.png" % theme))
    preview_floors(floors)
    tiles = {
        "tile_factory_wall.png": wall_factory(),
        "tile_factory_crate.png": crate_factory(),
        "tile_desert_wall.png": wall_desert(),
        "tile_desert_crate.png": crate_desert(),
        "tile_desert_car.png": car_desert(),
        "tile_maya_wall.png": wall_maya(),
        "tile_maya_crate.png": crate_maya(),
    }
    for name, img in tiles.items():
        made.append(save(img, name))
    return made
