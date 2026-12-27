"""Pickups, base pads, crosshair, environment tiles, tileset and arena floor."""
import math
import os
import random

from PIL import Image, ImageDraw

from art_common import IMG_DIR, OUT, circle, new, poly, rrect, save

TILE = 64
COLS, ROWS = 40, 25
ARENA_W, ARENA_H = COLS * TILE, ROWS * TILE
BLUE_POS = (4 * TILE + 32, ARENA_H - (12 * TILE + 32))   # image coords of blue base
RED_POS = (35 * TILE + 32, ARENA_H - (12 * TILE + 32))


# ---------------------------------------------------------------- pickups
def item_medkit():
    img = new(44, 44)
    d = ImageDraw.Draw(img)
    d.ellipse((6, 34, 38, 42), fill=(0, 0, 0, 80))
    rrect(d, (7, 13, 37, 35), 4, (236, 238, 234, 255))
    rrect(d, (16, 8, 28, 15), 3, (178, 182, 178, 255))
    d.rectangle((19, 17, 25, 31), fill=(220, 56, 50, 255))
    d.rectangle((14, 22, 30, 27), fill=(220, 56, 50, 255))
    rrect(d, (10, 15, 34, 18), 1, (250, 250, 246, 255), outline=(250, 250, 246, 255), width=1)
    d.rectangle((20, 32, 24, 33), fill=(140, 144, 140, 255))
    return img


def item_ammo():
    img = new(44, 44)
    d = ImageDraw.Draw(img)
    d.ellipse((6, 34, 38, 42), fill=(0, 0, 0, 80))
    for x in (12, 19, 26):
        rrect(d, (x, 9, x + 5, 20), 1, (214, 180, 84, 255))
        rrect(d, (x, 6, x + 5, 11), 2, (238, 214, 130, 255))
    rrect(d, (8, 15, 36, 36), 3, (96, 112, 64, 255))
    rrect(d, (8, 15, 36, 21), 2, (124, 142, 84, 255))
    rrect(d, (10, 25, 34, 31), 1, (52, 62, 36, 255), outline=(52, 62, 36, 255), width=1)
    d.rectangle((13, 27, 25, 29), fill=(230, 214, 130, 255))
    d.rectangle((14, 23, 18, 24), fill=(200, 204, 208, 255))
    return img


def item_grenade():
    img = new(44, 44)
    d = ImageDraw.Draw(img)
    d.ellipse((6, 34, 38, 42), fill=(0, 0, 0, 80))
    for cx, cy in ((17, 25), (29, 23)):
        circle(d, cx, cy, 7, (88, 104, 66, 255))
        d.ellipse((cx - 4, cy - 5, cx + 1, cy), fill=(122, 140, 92, 255))
        d.line((cx - 6, cy + 3, cx + 6, cy + 3), fill=(56, 68, 42, 255), width=2)
        rrect(d, (cx - 2, cy - 11, cx + 2, cy - 7), 1, (150, 158, 168, 255), width=1)
        d.ellipse((cx - 8, cy - 13, cx - 2, cy - 7), outline=(220, 186, 90, 255), width=2)
    return img


def item_armor():
    img = new(44, 44)
    d = ImageDraw.Draw(img)
    d.ellipse((6, 34, 38, 42), fill=(0, 0, 0, 80))
    rrect(d, (12, 7, 17, 15), 2, (60, 72, 50, 255))
    rrect(d, (27, 7, 32, 15), 2, (60, 72, 50, 255))
    rrect(d, (10, 12, 34, 37), 6, (74, 88, 60, 255))
    rrect(d, (14, 16, 30, 30), 3, (94, 110, 76, 255))
    d.line((12, 21, 32, 21), fill=(44, 54, 36, 255), width=2)
    d.line((12, 28, 32, 28), fill=(44, 54, 36, 255), width=2)
    d.rectangle((20, 20, 24, 24), fill=(190, 198, 160, 255))
    return img


def item_helmet():
    img = new(44, 44)
    d = ImageDraw.Draw(img)
    d.ellipse((6, 34, 38, 42), fill=(0, 0, 0, 80))
    d.pieslice((7, 8, 37, 38), 180, 360, fill=(88, 104, 66, 255), outline=OUT, width=2)
    rrect(d, (5, 22, 39, 30), 3, (72, 86, 54, 255))
    d.arc((11, 12, 31, 30), 200, 320, fill=(130, 148, 98, 255), width=2)
    d.line((24, 30, 26, 37), fill=(48, 54, 38, 255), width=2)
    d.rectangle((22, 18, 28, 24), fill=(60, 70, 46, 255), outline=OUT, width=1)
    return img


# ---------------------------------------------------------------- base pad
def base_pad(rgb):
    img = new(176, 176)
    d = ImageDraw.Draw(img)
    r, g, b = rgb
    d.ellipse((6, 6, 170, 170), fill=(r, g, b, 50))
    d.ellipse((6, 6, 170, 170), outline=(r, g, b, 235), width=6)
    d.ellipse((20, 20, 156, 156), outline=(255, 255, 255, 120), width=2)
    for i in range(12):
        a = i * math.pi / 6
        x0, y0 = 88 + 72 * math.cos(a), 88 + 72 * math.sin(a)
        x1, y1 = 88 + 80 * math.cos(a), 88 + 80 * math.sin(a)
        d.line((x0, y0, x1, y1), fill=(255, 255, 255, 190), width=3)
    rrect(d, (68, 46, 108, 130), 10, (r, g, b, 170), outline=(255, 255, 255, 235), width=3)
    poly(d, [(80, 66), (98, 88), (80, 110), (88, 110), (106, 88), (88, 66)], (255, 255, 255, 235), outline=None, width=0)
    return img


def crosshair():
    img = new(28, 28)
    d = ImageDraw.Draw(img)
    for seg in ((14, 2, 14, 9), (14, 19, 14, 26), (2, 14, 9, 14), (19, 14, 26, 14)):
        d.line(seg, fill=(16, 18, 22, 255), width=5)
    for seg in ((14, 2, 14, 9), (14, 19, 14, 26), (2, 14, 9, 14), (19, 14, 26, 14)):
        d.line(seg, fill=(130, 255, 180, 255), width=2)
    circle(d, 14, 14, 1, (130, 255, 180, 255), outline=(16, 18, 22, 255), width=1)
    return img


# ---------------------------------------------------------------- tiles
def make_floor(seed, drain=False):
    rng = random.Random(seed)
    img = Image.new("RGBA", (TILE, TILE), (72, 76, 82, 255))
    d = ImageDraw.Draw(img)
    for _ in range(150):
        x, y = rng.randint(2, 61), rng.randint(2, 61)
        v = rng.randint(-11, 11)
        d.point((x, y), fill=(72 + v, 76 + v, 82 + v, 255))
        if rng.random() < 0.35:
            d.rectangle((x, y, x + rng.randint(1, 2), y + 1), fill=(72 + v, 76 + v, 82 + v, 255))
    for _ in range(2):
        x, y = rng.randint(6, 50), rng.randint(6, 50)
        pts = [(x, y)]
        for _ in range(4):
            x += rng.randint(-11, 12)
            y += rng.randint(-8, 9)
            pts.append((max(2, min(61, x)), max(2, min(61, y))))
        d.line(pts, fill=(50, 54, 60, 255), width=1)
    if drain:
        rrect(d, (21, 21, 43, 43), 3, (58, 62, 68, 255))
        for y in range(25, 40, 4):
            d.line((25, y, 39, y), fill=(30, 32, 36, 255), width=2)
    d.rectangle((0, 0, 63, 63), outline=(54, 58, 64, 255), width=1)
    d.line((1, 1, 62, 1), fill=(88, 92, 98, 255), width=1)
    d.line((1, 1, 1, 62), fill=(84, 88, 94, 255), width=1)
    return img


def make_wall():
    img = new(TILE, TILE)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 63, 63), fill=(26, 28, 34, 255))
    d.rectangle((2, 2, 61, 61), fill=(84, 90, 100, 255))
    d.rectangle((2, 2, 61, 61), outline=(122, 128, 138, 255), width=2)
    d.rectangle((7, 7, 56, 56), fill=(98, 104, 114, 255))
    d.line((7, 7, 56, 7), fill=(136, 142, 152, 255), width=2)
    d.line((7, 7, 7, 56), fill=(128, 134, 144, 255), width=2)
    d.line((7, 56, 56, 56), fill=(64, 68, 78, 255), width=3)
    d.line((56, 7, 56, 56), fill=(68, 72, 82, 255), width=3)
    d.line((32, 8, 32, 55), fill=(80, 86, 96, 255), width=1)
    d.line((8, 32, 55, 32), fill=(80, 86, 96, 255), width=1)
    rng = random.Random(11)
    for _ in range(70):
        x, y = rng.randint(10, 53), rng.randint(10, 53)
        v = rng.randint(-12, 12)
        d.point((x, y), fill=(98 + v, 104 + v, 114 + v, 255))
    for bx, by in ((12, 12), (51, 12), (12, 51), (51, 51)):
        circle(d, bx, by, 2, (58, 62, 72, 255), outline=(140, 146, 156, 255), width=1)
    # small hazard marker (yellow / black corner)
    for i in range(3):
        d.line((44 + i * 4, 58, 48 + i * 4, 54), fill=(216, 172, 52, 255), width=2)
    return img


def make_crate():
    img = new(TILE, TILE)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 63, 63), fill=(26, 20, 14, 255))
    d.rectangle((2, 2, 61, 61), fill=(124, 92, 54, 255))
    for x in (20, 41):
        d.line((x, 4, x, 59), fill=(96, 68, 38, 255), width=2)
    rng = random.Random(5)
    for _ in range(26):
        x, y = rng.randint(6, 52), rng.randint(6, 56)
        d.line((x, y, x + rng.randint(4, 9), y), fill=(112, 80, 44, 255), width=1)
    d.rectangle((2, 2, 61, 61), outline=(92, 64, 34, 255), width=5)
    d.rectangle((5, 5, 58, 58), outline=(160, 124, 78, 255), width=1)
    for box in ((3, 3, 15, 15), (48, 3, 60, 15), (3, 48, 15, 60), (48, 48, 60, 60)):
        rrect(d, box, 2, (118, 122, 128, 255), width=2)
        circle(d, (box[0] + box[2]) // 2, (box[1] + box[3]) // 2, 1, (44, 46, 52, 255), width=0)
    rrect(d, (23, 24, 40, 39), 3, (96, 112, 64, 255), outline=(58, 70, 40, 255), width=2)
    d.rectangle((27, 30, 36, 33), fill=(224, 212, 150, 255))
    return img


def make_tileset(floor_a, floor_b, wall, crate):
    img = new(TILE * 4, TILE)
    for i, t in enumerate((floor_a, floor_b, wall, crate)):
        img.paste(t, (i * TILE, 0))
    return img


def build_arena():
    fa = make_floor(1)
    fc = make_floor(3)
    fb = make_floor(2)
    fd = make_floor(4, drain=True)
    rng = random.Random(42)
    variants = [fa, fa, fc, fc, fc, fd]
    img = Image.new("RGBA", (ARENA_W, ARENA_H), (40, 42, 46, 255))
    for r in range(ROWS):
        for c in range(COLS):
            img.paste(rng.choice(variants), (c * TILE, r * TILE))

    ov = Image.new("RGBA", (ARENA_W, ARENA_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # worn central lanes
    d.rectangle((0, 800 - 66, ARENA_W, 800 + 66), fill=(255, 255, 255, 14))
    d.rectangle((1280 - 66, 0, 1280 + 66, ARENA_H), fill=(255, 255, 255, 10))
    # base zones
    for (x, y), col in ((BLUE_POS, (70, 150, 255)), (RED_POS, (242, 84, 64))):
        d.ellipse((x - 104, y - 104, x + 104, y + 104), fill=col + (52,), outline=col + (210,), width=6)
        d.ellipse((x - 82, y - 82, x + 82, y + 82), outline=(255, 255, 255, 90), width=2)
    # center emblem ring
    cx, cy = ARENA_W // 2, ARENA_H // 2
    d.ellipse((cx - 200, cy - 200, cx + 200, cy + 200), outline=(255, 255, 255, 34), width=10)
    d.ellipse((cx - 160, cy - 160, cx + 160, cy + 160), outline=(255, 255, 255, 20), width=4)
    # soft vignette
    for i in range(10):
        a = 44 - i * 4
        d.rectangle((i * 12, i * 12, ARENA_W - 1 - i * 12, ARENA_H - 1 - i * 12), outline=(0, 0, 0, a), width=12)
    return Image.alpha_composite(img, ov)


def generate():
    made = []
    items = {
        "item_medkit.png": item_medkit(),
        "item_ammo.png": item_ammo(),
        "item_grenade.png": item_grenade(),
        "item_armor.png": item_armor(),
        "item_helmet.png": item_helmet(),
        "base_blue.png": base_pad((70, 150, 255)),
        "base_red.png": base_pad((242, 84, 64)),
        "crosshair.png": crosshair(),
    }
    fa, fb = make_floor(1), make_floor(2, drain=True)
    wall, crate = make_wall(), make_crate()
    tiles = {
        "tile_floor.png": fa,
        "tile_floor_2.png": fb,
        "tile_wall.png": wall,
        "tile_crate.png": crate,
        "tileset.png": make_tileset(fa, fb, wall, crate),
        "arena_floor.png": build_arena(),
    }
    for name, img in list(items.items()) + list(tiles.items()):
        made.append(save(img, name))
    return made
