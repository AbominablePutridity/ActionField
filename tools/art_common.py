"""Shared drawing helpers for the ActionField asset generator (Pillow)."""
import math
import os
import random

from PIL import Image, ImageDraw

OUT = (20, 22, 28, 255)          # dark outline used on all sprites
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "assets", "images")

# Palette pairs: the same soldier is drawn for the red and the blue team.
TEAMS = {
    "blue": dict(
        uniform=(44, 60, 86, 255), armor=(50, 86, 138, 255), armor_hi=(86, 134, 194, 255),
        accent=(70, 150, 255, 255), lens=(150, 235, 255, 255), pack=(52, 58, 48, 255),
        pouch=(138, 114, 72, 255), boot=(28, 32, 38, 255), glove=(30, 30, 36, 255),
        helm=(62, 102, 162, 255), helm_hi=(100, 146, 204, 255), dark=(28, 34, 44, 255),
    ),
    "red": dict(
        uniform=(86, 48, 46, 255), armor=(140, 48, 48, 255), armor_hi=(188, 76, 64, 255),
        accent=(242, 84, 64, 255), lens=(255, 205, 120, 255), pack=(58, 50, 44, 255),
        pouch=(138, 114, 72, 255), boot=(34, 26, 26, 255), glove=(32, 26, 26, 255),
        helm=(156, 54, 48, 255), helm_hi=(204, 88, 72, 255), dark=(46, 28, 28, 255),
    ),
}

# kind -> silhouette / gear parameters
KINDS = {
    "player":  dict(torso_half=11, pad=(10, 20), head_r=10, pack=8,  pouches=2, hood=False, big_filter=False, pad_armor=True),
    "runner":  dict(torso_half=9,  pad=(13, 20), head_r=9,  pack=7,  pouches=1, hood=True,  big_filter=False, pad_armor=False),
    "shooter": dict(torso_half=11, pad=(11, 20), head_r=10, pack=10, pouches=2, hood=False, big_filter=False, pad_armor=True),
    "tank":    dict(torso_half=15, pad=(7, 21),  head_r=12, pack=12, pouches=3, hood=False, big_filter=True,  pad_armor=True),
}


def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rrect(d, box, radius, fill, outline=OUT, width=2):
    box = tuple(int(round(v)) for v in box)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def circle(d, cx, cy, r, fill, outline=OUT, width=2):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline, width=width)


def poly(d, pts, fill, outline=OUT, width=2):
    d.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=fill)
    if outline is not None and width > 0:
        closed = [(int(round(x)), int(round(y))) for x, y in pts]
        closed.append(closed[0])
        d.line(closed, fill=outline, width=width, joint="curve")


def save(img, name):
    os.makedirs(IMG_DIR, exist_ok=True)
    path = os.path.join(IMG_DIR, name)
    img.save(path, "PNG")
    return path


def save_fx(img, name):
    os.makedirs(IMG_DIR, exist_ok=True)
    path = os.path.join(IMG_DIR, name)
    img.save(path, "PNG")
    return path
