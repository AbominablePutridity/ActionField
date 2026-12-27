"""Top-down soldier sprites: player (blue), red enemies, blue allies.
All frames are 64x64, transparent background, dark outline.
Characters face right (+X).
"""
from PIL import ImageDraw

from art_common import KINDS, OUT, TEAMS, circle, new, poly, rrect, save

SIZE = 64
C = 32


def draw_soldier(team, kind, stride=0, recoil=0, bob=0):
    """stride: -1..1 leg phase, recoil: 0..4 px pull-back, bob: -1..1 shoulder sway."""
    col = TEAMS[team]
    k = KINDS[kind]
    img = new(SIZE, SIZE)
    d = ImageDraw.Draw(img)

    # soft shadow under the character
    d.ellipse((13, 15, 53, 51), fill=(0, 0, 0, 70))

    sx = -recoil
    by = bob

    # boots (behind the torso, alternate forward/back with the stride)
    b1 = 27 + stride * 7
    b2 = 27 - stride * 7
    rrect(d, (b1 - 10, 20 + by, b1 + 6, 28 + by), 4, col["boot"])
    rrect(d, (b2 - 10, 36 + by, b2 + 6, 44 + by), 4, col["boot"])
    d.line((b1 - 5, 23 + by, b1 + 1, 23 + by), fill=(70, 74, 82, 255), width=1)

    # backpack behind the torso
    pk = k["pack"]
    x0 = 10 + sx // 2
    rrect(d, (x0, C - pk, x0 + 13, C + pk), 4, col["pack"])
    d.line((x0 + 4, C - pk + 3, x0 + 4, C + pk - 3), fill=col["dark"], width=2)

    # arms reaching to the weapon (swing opposite to the legs)
    swing = -stride * 2
    rrect(d, (25 + sx, 12 + by, 44 + sx + swing, 20 + by), 4, col["uniform"])
    rrect(d, (25 + sx, 44 + by, 44 + sx - swing, 52 + by), 4, col["uniform"])
    # gloves / hands
    rrect(d, (42 + sx + swing, 13 + by, 52 + sx + swing, 21 + by), 3, col["glove"], width=2)
    rrect(d, (42 + sx - swing, 43 + by, 52 + sx - swing, 51 + by), 3, col["glove"], width=2)

    # torso with armored vest
    th = k["torso_half"] + (1 if bob > 0 else 0)
    ty0, ty1 = C - th + by, C + th + by
    rrect(d, (19 + sx, ty0, 45 + sx, ty1), 6, col["armor"])
    # chest plate highlight
    rrect(d, (23 + sx, ty0 + 2, 42 + sx, ty0 + 6), 2, col["armor_hi"], outline=col["armor_hi"], width=1)
    # center strap
    d.line((31 + sx, ty0 + 2, 31 + sx, ty1 - 2), fill=col["dark"], width=2)
    # ammo pouches on the front of the vest
    n = k["pouches"]
    if n == 1:
        ys = [C - 4 + by]
    elif n == 2:
        ys = [ty0 + 4, ty1 - 11]
    else:
        ys = [ty0 + 4, C - 4 + by, ty1 - 11]
    for py in ys:
        rrect(d, (34 + sx, py, 43 + sx, py + 7), 2, col["pouch"])
        d.line((36 + sx, py + 2, 41 + sx, py + 2), fill=(90, 74, 46, 255), width=1)

    # shoulder pads (bigger for tank, light for runner)
    p0, p1 = k["pad"]
    pad_fill = col["armor_hi"] if k["pad_armor"] else col["armor"]
    rrect(d, (23 + sx, p0 + by, 42 + sx, p1 + by), 5, pad_fill)
    rrect(d, (23 + sx, 64 - p1 + by, 42 + sx, 64 - p0 + by), 5, pad_fill)
    # team colour stripe on each shoulder pad
    rrect(d, (34 + sx, p0 + 2 + by, 40 + sx, p1 - 2 + by), 2, col["accent"], outline=col["accent"], width=1)
    rrect(d, (34 + sx, 64 - p1 + 2 + by, 40 + sx, 64 - p0 - 2 + by), 2, col["accent"], outline=col["accent"], width=1)

    # head: helmet (or hood for runner)
    hcx, hcy, r = 37 + sx, C + by, k["head_r"]
    helm = col["uniform"] if k["hood"] else col["helm"]
    helm_hi = col["armor"] if k["hood"] else col["helm_hi"]
    if k["hood"]:
        poly(d, [(hcx - r - 3, hcy), (hcx - r + 2, hcy - r), (hcx + 2, hcy - r + 2),
                 (hcx + 2, hcy + r - 2), (hcx - r + 2, hcy + r)], col["uniform"])
    circle(d, hcx, hcy, r, helm)
    # helmet highlight
    d.ellipse((hcx - r + 3, hcy - r + 3, hcx + r - 7, hcy - 1), fill=helm_hi)
    # team stripe across the helmet
    rrect(d, (hcx - r + 2, hcy - 2, hcx + r - 3, hcy + 2), 1, col["accent"], outline=col["accent"], width=1)

    # gas mask: front snout + filter canister
    fl = 7 if k["big_filter"] else 5
    rrect(d, (hcx + r - 4, hcy - 4, hcx + r + fl, hcy + 4), 2, (42, 46, 50, 255))
    d.line((hcx + r + fl - 2, hcy - 2, hcx + r + fl - 2, hcy + 2), fill=(84, 90, 96, 255), width=1)
    # two glowing mask lenses
    lx = hcx + int(r * 0.45)
    ly = int(r * 0.48)
    circle(d, lx, hcy - ly, 2, col["lens"], width=1)
    circle(d, lx, hcy + ly, 2, col["lens"], width=1)

    return img


def generate():
    made = []
    # player (blue team): idle, 4 walk frames, 2 shoot frames
    made.append(save(draw_soldier("blue", "player"), "player_idle.png"))
    for i, (st, bb) in enumerate([(1, 0), (0, 1), (-1, 0), (0, -1)], start=1):
        made.append(save(draw_soldier("blue", "player", st, 0, bb), "player_walk_%d.png" % i))
    made.append(save(draw_soldier("blue", "player", 0, 2, 0), "player_shoot_1.png"))
    made.append(save(draw_soldier("blue", "player", 0, 4, 0), "player_shoot_2.png"))

    # enemies (red team) and allies (blue team) for the three AI classes
    walk_frames = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for prefix, team in (("enemy", "red"), ("ally", "blue")):
        for kind in ("runner", "tank", "shooter"):
            for i, (st, bb) in enumerate(walk_frames, start=1):
                name = "%s_%s_%d.png" % (prefix, kind, i)
                made.append(save(draw_soldier(team, kind, st, 0, bb), name))

    # icon for the active-window / collection preview (not used by atlas)
    return made


if __name__ == "__main__":
    for p in generate():
        print(p)
