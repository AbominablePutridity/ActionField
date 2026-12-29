"""Damage feedback sprites: wounded variants and top-down death animations.

Run with a Python that has Pillow:
  python tools/art_damage.py
Writes PNG files into assets/images and rewrites the generated animations in
assets/main.atlas (base animations are kept as they are).

Art notes:
  * all sprites are top-down, the character faces +X (right), 64x64;
  * wound stages 0/1/2 use small dark nicks and spots on the body only, no
    big bright "bubbles"; stage 2 is also slightly darker and paler;
  * death animations are real top-down poses drawn from scratch:
      <prefix>_knees_fall         kneel -> tip over -> prone
      <prefix>_knock_back_fly     body thrown back, limbs stretched, tumble
      <prefix>_side_fall          roll onto the side -> prone
      <prefix>_crawl_collapse     all fours -> short crawl -> collapse
      <prefix>_dead               final lying body (single frame)
    The last frame of every fall animation is the same image as <prefix>_dead.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageEnhance  # noqa: E402

from art_common import IMG_DIR, KINDS, OUT, ROOT, TEAMS, new  # noqa: E402

ATLAS = os.path.join(ROOT, "assets", "main.atlas")
SIZE = 64
CENTER = (32, 32)

# prefix -> (team, kind, base frame images, fps)
SPECS = [
    ("player", "blue", "player", ["player_walk_%d" % i for i in range(1, 5)], 10),
    ("enemy_runner", "red", "runner", ["enemy_runner_%d" % i for i in range(1, 5)], 12),
    ("enemy_tank", "red", "tank", ["enemy_tank_%d" % i for i in range(1, 5)], 6),
    ("enemy_shooter", "red", "shooter", ["enemy_shooter_%d" % i for i in range(1, 5)], 8),
    ("ally_runner", "blue", "runner", ["ally_runner_%d" % i for i in range(1, 5)], 12),
    ("ally_tank", "blue", "tank", ["ally_tank_%d" % i for i in range(1, 5)], 6),
    ("ally_shooter", "blue", "shooter", ["ally_shooter_%d" % i for i in range(1, 5)], 8),
]

# Animation ids this script owns. Everything else in the atlas is left alone.
DEATH_ANIMS = ("knees_fall", "knock_back_fly", "side_fall", "crawl_collapse", "dead",
               "knees_fall_dead", "knock_back_fly_dead", "side_fall_dead", "crawl_collapse_dead")
WOUND_SUFFIXES = ("walk_w1", "walk_w2", "idle_w1", "idle_w2", "shoot_w1", "shoot_w2")
OLD_ANIMS = ("fall",)
GENERATED_IDS = set()
for _prefix, _team, _kind, _frames, _fps in SPECS:
    for _s in WOUND_SUFFIXES + OLD_ANIMS + DEATH_ANIMS:
        GENERATED_IDS.add("%s_%s" % (_prefix, _s))

BLOOD_EDGE = (74, 12, 14, 255)
BLOOD = (98, 16, 16, 255)
NICK_DARK = (58, 16, 18, 170)
NICK = (84, 20, 20, 190)


# ------------------------------------------------------------------ helpers
def load(name):
    return Image.open(os.path.join(IMG_DIR, name + ".png")).convert("RGBA")


def save(img, name):
    os.makedirs(IMG_DIR, exist_ok=True)
    img.save(os.path.join(IMG_DIR, name + ".png"), "PNG")


def rotated(img, angle, dx=0.0, dy=0.0):
    """Rotate a 64x64 frame around its centre (counter-clockwise, degrees)."""
    canvas = new(SIZE, SIZE)
    body = img.rotate(angle, resample=Image.BICUBIC, center=CENTER)
    canvas.alpha_composite(body, (int(round(dx)), int(round(dy))))
    return canvas


def soft_shadow(img, cx, cy, rx, ry):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(0, 0, 0, 64))


def blood_pool(img, cx, cy, rx, ry, alpha):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(alpha)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(BLOOD_EDGE[0], BLOOD_EDGE[1], BLOOD_EDGE[2], a))
    d.ellipse((cx - rx * 0.62, cy - ry * 0.62, cx + rx * 0.62, cy + ry * 0.62),
              fill=(BLOOD[0], BLOOD[1], BLOOD[2], min(220, a + 24)))
    img.alpha_composite(layer)


def limb(d, p0, p1, w, fill):
    """A rounded limb segment with a dark outline."""
    r = w / 2.0
    d.line([p0, p1], fill=OUT, width=int(w + 4))
    for p in (p0, p1):
        d.ellipse((p[0] - r - 2, p[1] - r - 2, p[0] + r + 2, p[1] + r + 2), fill=OUT)
    d.line([p0, p1], fill=fill, width=int(w))
    for p in (p0, p1):
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def glove(d, x, y, col, r=3.3):
    d.ellipse((x - r - 1.4, y - r - 1.4, x + r + 1.4, y + r + 1.4), fill=OUT)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col["glove"])


def boot(d, x, y, col, r=4.0):
    d.ellipse((x - r - 1.4, y - r - 1.4, x + r + 1.4, y + r + 1.4), fill=OUT)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col["boot"])


def torso(d, x0, y0, x1, y1, col, k, pouches_y=None):
    d.rounded_rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), radius=8, fill=OUT)
    d.rounded_rectangle((x0, y0, x1, y1), radius=6, fill=col["armor"])
    # chest plate highlight along the spine side
    d.rounded_rectangle((x0 + 3, y0 + 2, x1 - 3, y0 + 6), radius=2, fill=col["armor_hi"])
    # centre strap
    xm = (x0 + x1) // 2
    d.line((xm - 2, y0 + 2, xm - 2, y1 - 2), fill=col["dark"], width=2)
    rows = pouches_y if pouches_y is not None else [(y0 + y1) // 2]
    for py in rows:
        d.rounded_rectangle((x0 + 4, py - 4, x0 + 12, py + 3), radius=2, fill=col["pouch"], outline=OUT, width=1)


def backpack(d, x0, y0, x1, y1, col):
    d.rounded_rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), radius=5, fill=OUT)
    d.rounded_rectangle((x0, y0, x1, y1), radius=4, fill=col["pack"])
    d.line((x0 + 3, y0 + 4, x0 + 3, y1 - 4), fill=col["dark"], width=2)


def shoulder(d, x0, y0, x1, y1, col, k):
    fill = col["armor_hi"] if k["pad_armor"] else col["armor"]
    d.rounded_rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), radius=5, fill=OUT)
    d.rounded_rectangle((x0, y0, x1, y1), radius=4, fill=fill)
    d.rounded_rectangle((x0 + 3, y0 + 2, x0 + 6, y1 - 2), radius=1, fill=col["accent"])


def head_down(d, cx, cy, r, col, k, tilt=0.0):
    """Helmet seen from above (face down, no visor)."""
    d.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), fill=OUT)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(col["uniform"] if k["hood"] else col["helm"]))
    hi = col["armor"] if k["hood"] else col["helm_hi"]
    d.ellipse((cx - r + 3, cy - r + 2, cx + r - 5, cy - 1), fill=hi)
    # team stripe across the helmet, slightly turned by `tilt`
    ca, sa = math.cos(tilt), math.sin(tilt)
    x0, y0 = cx - ca * (r - 3), cy - sa * (r - 3)
    x1, y1 = cx + ca * (r - 3), cy + sa * (r - 3)
    d.line((x0, y0, x1, y1), fill=OUT, width=4)
    d.line((x0, y0, x1, y1), fill=col["accent"], width=2)


# ------------------------------------------------------------------ wound
def wound(img, stage, seed):
    """Small dark nicks / spots on the body only. Stage 2 is a bit darker."""
    out = img.copy()
    if stage >= 2:
        out = ImageEnhance.Brightness(out).enhance(0.92)
        out = ImageEnhance.Color(out).enhance(0.86)
    d = ImageDraw.Draw(out)
    # candidate spots around the torso and shoulders; keep only opaque pixels
    cands = [(28, 22), (35, 41), (42, 26), (24, 38), (37, 36), (30, 28), (45, 34), (22, 28)]
    start = seed % len(cands)
    placed = 0
    want = 1 if stage <= 1 else 3
    for i in range(len(cands)):
        if placed >= want:
            break
        x, y = cands[(start + i * 3) % len(cands)]
        if out.getpixel((x, y))[3] < 200:
            continue
        r = 1 if placed == 0 else (2 if (seed + i) % 2 else 1)
        d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=NICK_DARK)
        if placed == 0:
            # a short scratch next to the spot
            d.line((x - 3, y + 2, x + 2, y - 2), fill=NICK, width=1)
        placed += 1
    return out


# ------------------------------------------------------------------ death poses
def pose_prone(col, k, arms_forward=False, spread=0.0, blood=150):
    """Face-down body: head to the right, legs and arms stretched out."""
    img = new(SIZE, SIZE)
    soft_shadow(img, 32, 33, 20 + spread, 11 + spread * 0.3)
    blood_pool(img, 30, 33, 16, 11 + spread * 0.4, blood)
    d = ImageDraw.Draw(img)

    # legs (slightly apart)
    l1 = (25, 27 - spread * 0.6)
    l2 = (25, 39 + spread * 0.6)
    limb(d, l1, (12, 25 - spread), 7, col["uniform"])
    limb(d, l2, (12, 41 + spread), 7, col["uniform"])
    boot(d, 11, 25 - spread, col)
    boot(d, 11, 41 + spread, col)

    # backpack and torso
    backpack(d, 16, 26, 26, 39, col)
    torso(d, 22, 22, 44, 43, col, k, pouches_y=[34])
    shoulder(d, 37, 17, 45, 23, col, k)
    shoulder(d, 37, 41, 45, 47, col, k)

    # arms
    if arms_forward:
        limb(d, (41, 20), (53, 22), 6, col["uniform"])
        limb(d, (41, 44), (53, 42), 6, col["uniform"])
        glove(d, 55, 22, col)
        glove(d, 55, 42, col)
    else:
        limb(d, (42, 20), (52, 11 - spread * 0.5), 6, col["uniform"])
        limb(d, (42, 44), (52, 53 + spread * 0.5), 6, col["uniform"])
        glove(d, 53, 10 - spread * 0.5, col)
        glove(d, 53, 54 + spread * 0.5, col)

    head_down(d, 49, 32, max(7, k["head_r"] - 2), col, k, tilt=0.5)
    return img


def pose_side(col, k, blood=140):
    """Body lying on its side: head to the right, legs bent, one arm across."""
    img = new(SIZE, SIZE)
    soft_shadow(img, 31, 33, 20, 12)
    blood_pool(img, 30, 34, 15, 10, blood)
    d = ImageDraw.Draw(img)

    limb(d, (24, 37), (12, 41), 7, col["uniform"])
    limb(d, (24, 30), (15, 23), 7, col["uniform"])
    boot(d, 11, 42, col)
    boot(d, 14, 22, col)

    backpack(d, 15, 27, 25, 38, col)
    torso(d, 21, 24, 42, 42, col, k, pouches_y=[35])
    shoulder(d, 36, 19, 45, 25, col, k)

    # upper arm laid across the chest, lower arm on the ground
    limb(d, (39, 25), (48, 21), 6, col["uniform"])
    glove(d, 50, 20, col)
    limb(d, (40, 41), (48, 47), 6, col["uniform"])
    glove(d, 49, 48, col)
    head_down(d, 47, 30, max(7, k["head_r"] - 2), col, k, tilt=-0.4)
    return img


def pose_kneel(col, k, crawl=0.0, arms=(0.0, 0.0)):
    """On knees / on all fours; crawl != 0 moves the hands and knees a little."""
    img = new(SIZE, SIZE)
    soft_shadow(img, 33, 33, 17, 12)
    d = ImageDraw.Draw(img)

    # folded legs with boots behind the body
    limb(d, (26, 27), (18 - crawl, 25 + crawl * 2), 8, col["uniform"])
    limb(d, (26, 38), (18 + crawl, 40 - crawl * 2), 8, col["uniform"])
    boot(d, 16 - crawl, 24 + crawl * 2, col, 4.2)
    boot(d, 16 + crawl, 41 - crawl * 2, col, 4.2)

    backpack(d, 18, 26, 27, 39, col)
    torso(d, 23, 23, 41, 42, col, k, pouches_y=[33])
    shoulder(d, 35, 18, 43, 24, col, k)
    shoulder(d, 35, 41, 43, 47, col, k)

    # arms reaching to the ground in front
    hx1, hy1 = 52 + arms[0], 19 + arms[1]
    hx2, hy2 = 52 + arms[1] * 0.5, 45 + arms[0]
    limb(d, (40, 21), (hx1 - 2, hy1 + 2), 6, col["uniform"])
    limb(d, (40, 44), (hx2 - 2, hy2 - 2), 6, col["uniform"])
    glove(d, hx1, hy1, col)
    glove(d, hx2, hy2, col)
    head_down(d, 45, 32, max(7, k["head_r"] - 2), col, k, tilt=0.8)
    return img


def pose_fly(col, k):
    """Body thrown back in the air: stretched along X, arms forward, legs back."""
    img = new(SIZE, SIZE)
    d = ImageDraw.Draw(img)
    # legs straight back
    limb(d, (24, 28), (9, 26), 7, col["uniform"])
    limb(d, (24, 38), (9, 40), 7, col["uniform"])
    boot(d, 8, 26, col)
    boot(d, 8, 40, col)
    backpack(d, 15, 26, 25, 39, col)
    torso(d, 21, 23, 41, 42, col, k, pouches_y=[33])
    shoulder(d, 35, 18, 43, 24, col, k)
    shoulder(d, 35, 41, 43, 47, col, k)
    # arms stretched forward above the head
    limb(d, (39, 22), (54, 24), 6, col["uniform"])
    limb(d, (39, 43), (54, 41), 6, col["uniform"])
    glove(d, 56, 24, col)
    glove(d, 56, 41, col)
    head_down(d, 46, 32, max(7, k["head_r"] - 2), col, k, tilt=0.2)
    return img


def death_frames(prefix, team, kind):
    """Returns {variant: [frames...]} and the final dead frame (last of prone)."""
    col = TEAMS[team]
    k = KINDS[kind]
    dead = pose_prone(col, k, arms_forward=False, spread=1.5, blood=185)
    dead = rotated(dead, 0)

    # --- knees_fall: kneel -> tip forward -> prone
    kneel = pose_kneel(col, k)
    prone_fwd = pose_prone(col, k, arms_forward=True, spread=0.5, blood=140)
    knees = [
        kneel,
        rotated(kneel, -18, 2, 0),
        rotated(prone_fwd, -32, 2, -1),
        dead,
    ]

    # --- knock_back_fly: stretched body tumbling in the air, then prone
    fly = pose_fly(col, k)
    spread = pose_prone(col, k, arms_forward=True, spread=3.0, blood=150)
    knock = [
        rotated(fly, -14, 0, 0),
        rotated(fly, 22, 0, 0),
        rotated(fly, 58, 0, 0),
        rotated(spread, 8, 1, 1),
    ]

    # --- side_fall: tip over to the side, roll to prone
    side = pose_side(col, k)
    side_fall = [
        rotated(kneel, 30, 0, 1),
        rotated(side, 26, 1, 0),
        rotated(side, 6, 0, 0),
        dead,
    ]

    # --- crawl_collapse: all fours -> short crawl (4 different frames) -> collapse
    crawl = [
        pose_kneel(col, k, crawl=2.0, arms=(3.0, -1.0)),
        pose_kneel(col, k, crawl=-2.0, arms=(-1.0, 2.0)),
        pose_kneel(col, k, crawl=3.0, arms=(4.0, 0.5)),
        pose_kneel(col, k, crawl=-1.0, arms=(0.0, 1.0)),
        rotated(pose_kneel(col, k, crawl=1.0, arms=(3.0, 1.0)), -30, 3, 1),
        dead,
    ]

    dead_variants = {
        "knees_fall": pose_prone(col, k, arms_forward=True, spread=0.6, blood=160),
        "knock_back_fly": pose_prone(col, k, arms_forward=True, spread=3.0, blood=150),
        "side_fall": pose_side(col, k, blood=160),
        "crawl_collapse": pose_prone(col, k, arms_forward=False, spread=0.0, blood=170),
    }
    return {
        "knees_fall": (knees, 9),
        "knock_back_fly": (knock, 12),
        "side_fall": (side_fall, 9),
        "crawl_collapse": (crawl, 8),
    }, dead, dead_variants


# ------------------------------------------------------------------ atlas
def strip_generated(text):
    """Removes animation blocks owned by this script from the atlas text."""
    pattern = re.compile(r"\n?animations \{\n(?:.*?\n)*?\}\n?", re.M)

    def repl(m):
        block = m.group(0)
        mid = re.search(r'id: "([^"]+)"', block)
        if mid and mid.group(1) in GENERATED_IDS:
            return "\n"
        return block

    text = pattern.sub(repl, text)
    # collapse runs of blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.rstrip() + "\n"


def append_animations(text, anims):
    for anim_id, images, fps, playback in anims:
        if ('id: "%s"' % anim_id) in text:
            continue
        lines = ["animations {", '  id: "%s"' % anim_id]
        for name in images:
            lines += ["  images {", '    image: "/assets/images/%s.png"' % name, "  }"]
        lines += ["  fps: %d" % fps, "  playback: %s" % playback, "}", ""]
        text = text.rstrip() + "\n\n" + "\n".join(lines)
    return text


def generate():
    anims = []
    for prefix, team, kind, walk_frames, walk_fps in SPECS:
        # --- wounded walk frames
        for stage in (1, 2):
            names = []
            for i, frame in enumerate(walk_frames):
                name = "%s_w%d" % (frame, stage)
                save(wound(load(frame), stage, sum(ord(c) for c in frame) + stage + i), name)
                names.append(name)
            anims.append(("%s_walk_w%d" % (prefix, stage), names, walk_fps, "PLAYBACK_LOOP_FORWARD"))

        # --- wounded idle frames
        idle_frame = "player_idle" if prefix == "player" else "%s_1" % prefix
        for stage in (1, 2):
            name = "%s_w%d" % (idle_frame, stage)
            save(wound(load(idle_frame), stage, sum(ord(c) for c in idle_frame) + stage), name)
            anims.append(("%s_idle_w%d" % (prefix, stage), [name], 1, "PLAYBACK_LOOP_FORWARD"))

        # --- death animations
        frames_by_variant, dead, dead_variants = death_frames(prefix, team, kind)
        dead_name = "%s_dead_1" % prefix
        save(dead, dead_name)
        for variant, img in dead_variants.items():
            vname = "%s_%s_dead_1" % (prefix, variant)
            save(img, vname)
            anims.append(("%s_%s_dead" % (prefix, variant), [vname], 1, "PLAYBACK_LOOP_FORWARD"))
        for variant, (frames, fps) in frames_by_variant.items():
            names = []
            for i, img in enumerate(frames, start=1):
                name = "%s_%s_%d" % (prefix, variant, i)
                save(img, name)
                names.append(name)
            anims.append(("%s_%s" % (prefix, variant), names, fps, "PLAYBACK_ONCE_FORWARD"))
        anims.append(("%s_dead" % prefix, [dead_name], 1, "PLAYBACK_LOOP_FORWARD"))

    # player shoot frames also get wounded variants
    for stage in (1, 2):
        names = []
        for frame in ("player_shoot_1", "player_shoot_2"):
            name = "%s_w%d" % (frame, stage)
            save(wound(load(frame), stage, sum(ord(c) for c in frame) + stage), name)
            names.append(name)
        anims.append(("player_shoot_w%d" % stage, names, 14, "PLAYBACK_ONCE_FORWARD"))

    with open(ATLAS, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    text = strip_generated(text)
    text = append_animations(text, anims)
    with open(ATLAS, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)

    # remove stale standing-fallback frames from the old generator
    for prefix, _team, _kind, _frames, _fps in SPECS:
        for i in range(1, 6):
            stale = os.path.join(IMG_DIR, "%s_fall_%d.png" % (prefix, i))
            if os.path.exists(stale):
                os.remove(stale)

    written = [a[0] for a in anims]
    print("damage sprites written:", len(written), "animations")
    print("death animations:", ", ".join(a for a in written if any(a.endswith("_" + d) for d in DEATH_ANIMS)))


if __name__ == "__main__":
    generate()
