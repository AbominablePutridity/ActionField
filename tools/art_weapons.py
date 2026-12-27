"""Weapon sprites (real-world prototypes), projectiles and hit effects.
All weapon images share the same 72x40 canvas, barrel pointing right.
"""
import math

from PIL import ImageDraw

from art_common import OUT, circle, new, poly, rrect

W, H = 72, 40

STEEL = (120, 126, 136, 255)
STEEL_HI = (186, 192, 202, 255)
DARK = (48, 50, 58, 255)
DARK_HI = (96, 100, 110, 255)
WOOD = (148, 90, 46, 255)
WOOD_DK = (104, 62, 30, 255)
WOOD_HI = (178, 116, 64, 255)
OLIVE = (88, 104, 64, 255)
GREEN_DK = (54, 66, 40, 255)
GOLD = (220, 186, 90, 255)


def _c():
    img = new(W, H)
    return img, ImageDraw.Draw(img)


def w_knife():
    """M9 bayonet."""
    img, d = _c()
    rrect(d, (12, 15, 34, 25), 4, DARK)
    for x in (18, 23, 28):
        d.line((x, 17, x, 23), fill=(84, 88, 96, 255), width=1)
    rrect(d, (34, 12, 38, 28), 2, DARK_HI)
    poly(d, [(38, 14), (58, 11), (67, 20), (58, 29), (38, 26)], (190, 198, 208, 255))
    poly(d, [(40, 15), (56, 13), (62, 17), (40, 19)], (230, 236, 244, 255), outline=None, width=0)
    d.line((42, 21, 56, 21), fill=(124, 132, 142, 255), width=1)
    return img


def w_pistol():
    """Glock 17 style 9mm pistol."""
    img, d = _c()
    poly(d, [(24, 21), (36, 21), (33, 37), (19, 37)], (52, 54, 62, 255))
    for i in range(3):
        d.line((23 - i, 26 + i * 4, 33 - i, 26 + i * 4), fill=(86, 90, 98, 255), width=1)
    rrect(d, (23, 11, 61, 21), 3, (66, 70, 78, 255))
    rrect(d, (25, 12, 59, 14), 1, (116, 122, 132, 255), outline=(116, 122, 132, 255), width=1)
    rrect(d, (34, 15, 43, 18), 1, (34, 36, 42, 255), outline=(34, 36, 42, 255), width=1)
    d.line((52, 16, 52, 20), fill=(40, 42, 48, 255), width=1)
    rrect(d, (58, 14, 63, 19), 1, (26, 28, 32, 255), width=1)
    rrect(d, (55, 9, 58, 12), 1, (40, 42, 48, 255), width=1)
    d.arc((26, 21, 38, 29), 0, 180, fill=(96, 100, 110, 255), width=2)
    return img


def _small_pistol(d, ox, oy):
    poly(d, [(ox + 27, oy + 1), (ox + 36, oy + 1), (ox + 34, oy + 11), (ox + 24, oy + 11)], (70, 72, 80, 255))
    rrect(d, (ox + 26, oy - 5, ox + 54, oy + 2), 2, (70, 74, 84, 255))
    rrect(d, (ox + 28, oy - 4, ox + 52, oy - 2), 1, (126, 132, 144, 255), outline=(126, 132, 144, 255), width=1)
    rrect(d, (ox + 50, oy - 3, ox + 55, oy + 1), 1, (28, 30, 34, 255), width=1)
    d.arc((ox + 29, oy + 2, ox + 38, oy + 8), 0, 160, fill=(110, 114, 124, 255), width=1)


def w_dual():
    """Two Beretta M9 pistols (akimbo)."""
    img, d = _c()
    _small_pistol(d, 0, 10)
    _small_pistol(d, 5, 27)
    return img


def w_rifle():
    """AK-47 style assault rifle."""
    img, d = _c()
    poly(d, [(6, 15), (25, 14), (25, 25), (12, 28), (5, 24)], WOOD)
    d.line((10, 18, 22, 17), fill=WOOD_HI, width=1)
    rrect(d, (24, 13, 49, 23), 2, (66, 70, 78, 255))
    rrect(d, (26, 14, 47, 16), 1, (118, 124, 134, 255), outline=(118, 124, 134, 255), width=1)
    rrect(d, (28, 10, 33, 13), 1, (44, 46, 52, 255), width=1)
    rrect(d, (49, 14, 59, 23), 2, WOOD)
    d.line((52, 16, 56, 16), fill=WOOD_HI, width=1)
    rrect(d, (56, 12, 66, 15), 1, (70, 74, 82, 255), width=1)
    rrect(d, (59, 17, 68, 21), 1, (78, 82, 90, 255), width=1)
    rrect(d, (65, 10, 68, 17), 1, (40, 42, 48, 255), width=1)
    poly(d, [(35, 23), (44, 23), (48, 34), (40, 37)], (158, 94, 50, 255))
    d.line((39, 26, 42, 34), fill=(112, 64, 32, 255), width=1)
    poly(d, [(26, 23), (33, 23), (31, 32), (24, 32)], (72, 50, 32, 255))
    return img


def w_smg():
    """MP5 style submachine gun."""
    img, d = _c()
    rrect(d, (11, 15, 25, 25), 2, (44, 46, 52, 255))
    d.line((14, 18, 22, 18), fill=(84, 88, 96, 255), width=1)
    rrect(d, (24, 12, 57, 22), 3, (54, 56, 64, 255))
    rrect(d, (26, 13, 55, 15), 1, (102, 106, 116, 255), outline=(102, 106, 116, 255), width=1)
    rrect(d, (44, 15, 57, 24), 3, (42, 44, 50, 255))
    rrect(d, (57, 17, 64, 20), 1, (74, 78, 86, 255), width=1)
    rrect(d, (62, 16, 65, 21), 1, (30, 32, 36, 255), width=1)
    rrect(d, (28, 9, 38, 12), 1, (36, 38, 44, 255), width=1)
    rrect(d, (53, 9, 56, 13), 1, (36, 38, 44, 255), width=1)
    poly(d, [(38, 22), (44, 22), (46, 36), (40, 37)], (40, 42, 48, 255))
    d.line((41, 25, 42, 34), fill=(78, 82, 90, 255), width=1)
    rrect(d, (48, 23, 52, 30), 1, (36, 38, 44, 255), width=1)
    return img


def w_shotgun():
    """Remington 870 pump-action shotgun."""
    img, d = _c()
    poly(d, [(4, 15), (22, 14), (24, 25), (12, 29), (3, 25)], WOOD)
    d.line((8, 18, 19, 17), fill=WOOD_HI, width=1)
    rrect(d, (22, 13, 40, 23), 2, (70, 74, 82, 255))
    rrect(d, (24, 14, 38, 16), 1, (120, 126, 136, 255), outline=(120, 126, 136, 255), width=1)
    rrect(d, (28, 17, 36, 20), 1, (32, 34, 40, 255), outline=(32, 34, 40, 255), width=1)
    rrect(d, (40, 14, 69, 19), 2, (82, 86, 94, 255))
    d.line((42, 15, 66, 15), fill=(150, 156, 166, 255), width=1)
    rrect(d, (40, 19, 62, 22), 1, (62, 66, 74, 255), width=1)
    rrect(d, (44, 21, 57, 27), 2, WOOD)
    for x in (47, 50, 53):
        d.line((x, 23, x, 26), fill=WOOD_DK, width=1)
    circle(d, 66, 12, 1, GOLD, width=0)
    return img


def w_sniper():
    """AWP style bolt-action sniper rifle."""
    img, d = _c()
    poly(d, [(4, 13), (30, 12), (34, 26), (14, 29), (3, 25)], OLIVE)
    rrect(d, (13, 10, 27, 14), 2, GREEN_DK)
    d.ellipse((22, 20, 31, 28), fill=(30, 36, 26, 255))
    rrect(d, (28, 13, 46, 23), 2, (70, 82, 62, 255))
    rrect(d, (46, 16, 72, 20), 2, (88, 94, 98, 255))
    rrect(d, (66, 14, 72, 22), 2, (44, 46, 50, 255))
    d.line((69, 16, 69, 20), fill=(120, 124, 130, 255), width=1)
    rrect(d, (25, 6, 52, 11), 2, (38, 40, 46, 255))
    rrect(d, (27, 7, 34, 9), 1, (110, 190, 220, 255), outline=(110, 190, 220, 255), width=1)
    rrect(d, (48, 7, 51, 9), 1, (176, 226, 240, 255), outline=(176, 226, 240, 255), width=1)
    rrect(d, (32, 11, 36, 14), 1, (52, 54, 60, 255), width=1)
    rrect(d, (43, 11, 47, 14), 1, (52, 54, 60, 255), width=1)
    rrect(d, (37, 3, 41, 6), 1, (52, 54, 60, 255), width=1)
    d.line((40, 20, 47, 25), fill=(160, 166, 174, 255), width=2)
    circle(d, 47, 25, 2, (180, 186, 194, 255), width=1)
    return img


def w_revolver():
    """Colt Python style .357 revolver."""
    img, d = _c()
    poly(d, [(25, 23), (36, 23), (32, 37), (20, 35)], (126, 76, 42, 255))
    for i in range(4):
        d.line((24 + i * 2, 27 + i, 28 + i * 2, 30 + i), fill=(84, 48, 24, 255), width=1)
    rrect(d, (26, 14, 43, 24), 2, (138, 146, 158, 255))
    rrect(d, (28, 15, 41, 17), 1, (206, 212, 220, 255), outline=(206, 212, 220, 255), width=1)
    rrect(d, (32, 11, 44, 27), 3, (116, 124, 138, 255))
    for x in (35, 38, 41):
        d.line((x, 13, x, 25), fill=(74, 80, 92, 255), width=1)
    rrect(d, (33, 12, 37, 13), 1, (176, 184, 196, 255), outline=(176, 184, 196, 255), width=1)
    rrect(d, (43, 15, 61, 21), 2, (152, 160, 172, 255))
    d.line((44, 16, 59, 16), fill=(212, 218, 226, 255), width=1)
    d.line((44, 13, 60, 13), fill=(138, 146, 158, 255), width=2)
    rrect(d, (57, 10, 60, 13), 1, (50, 52, 58, 255), width=1)
    d.arc((29, 24, 39, 31), 0, 180, fill=(120, 126, 136, 255), width=2)
    return img


def w_machinegun():
    """M249 SAW style light machine gun."""
    img, d = _c()
    poly(d, [(2, 14), (16, 13), (18, 25), (8, 30), (2, 27)], (62, 66, 54, 255))
    d.line((5, 19, 13, 17), fill=(98, 104, 84, 255), width=1)
    rrect(d, (15, 10, 50, 25), 2, (66, 70, 62, 255))
    rrect(d, (17, 11, 48, 14), 1, (114, 120, 104, 255), outline=(114, 120, 104, 255), width=1)
    rrect(d, (27, 4, 44, 8), 2, (44, 46, 42, 255))
    rrect(d, (30, 8, 33, 11), 1, (44, 46, 42, 255), width=1)
    rrect(d, (39, 8, 42, 11), 1, (44, 46, 42, 255), width=1)
    rrect(d, (50, 12, 62, 25), 2, (56, 60, 54, 255))
    for x in (53, 57, 60):
        d.line((x, 15, x, 22), fill=(28, 30, 26, 255), width=1)
    rrect(d, (50, 16, 70, 21), 1, (78, 82, 76, 255))
    rrect(d, (66, 13, 71, 24), 2, (42, 44, 40, 255))
    rrect(d, (28, 24, 45, 37), 3, (88, 100, 64, 255))
    for x in range(31, 43, 3):
        rrect(d, (x, 25, x + 2, 28), 1, GOLD, outline=OUT, width=1)
    d.line((63, 22, 58, 32), fill=(44, 46, 42, 255), width=2)
    d.line((67, 22, 68, 33), fill=(44, 46, 42, 255), width=2)
    poly(d, [(18, 25), (26, 25), (24, 34), (17, 33)], (44, 46, 42, 255))
    return img


def w_grenade():
    """M67 fragmentation grenade (held / ready)."""
    img, d = _c()
    rrect(d, (37, 15, 42, 25), 2, (62, 68, 54, 255))
    circle(d, 49, 20, 9, (88, 104, 66, 255))
    d.ellipse((43, 14, 51, 20), fill=(120, 138, 90, 255))
    d.line((43, 24, 55, 24), fill=(58, 70, 42, 255), width=2)
    poly(d, [(30, 16), (38, 15), (38, 19), (31, 21)], (150, 158, 168, 255))
    d.ellipse((27, 10, 35, 18), outline=GOLD, width=2)
    return img


WEAPON_BUILDERS = {
    "weapon_knife": w_knife,
    "weapon_pistol": w_pistol,
    "weapon_dual": w_dual,
    "weapon_rifle": w_rifle,
    "weapon_smg": w_smg,
    "weapon_shotgun": w_shotgun,
    "weapon_sniper": w_sniper,
    "weapon_revolver": w_revolver,
    "weapon_machinegun": w_machinegun,
    "weapon_grenade": w_grenade,
}


def _star(cx, cy, n, r_out, r_in, rot=0.0):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def fx_bullet():
    img = new(24, 8)
    d = ImageDraw.Draw(img)
    rrect(d, (1, 2, 22, 6), 2, (255, 222, 110, 255), outline=(130, 70, 16, 255), width=1)
    d.rectangle((8, 3, 20, 5), fill=(255, 252, 224, 255))
    d.line((2, 4, 6, 4), fill=(255, 160, 50, 255), width=2)
    return img


def fx_muzzle(frame):
    img = new(36, 36)
    d = ImageDraw.Draw(img)
    if frame == 1:
        poly(d, _star(18, 18, 8, 17, 6, 0.2), (255, 150, 30, 255), outline=(170, 64, 8, 255), width=2)
        poly(d, _star(18, 18, 8, 11, 4, 0.55), (255, 214, 80, 255), outline=None, width=0)
        circle(d, 18, 18, 5, (255, 252, 220, 255), width=0)
    else:
        poly(d, _star(18, 18, 8, 13, 5, 0.6), (255, 170, 40, 235), outline=(170, 74, 12, 235), width=2)
        poly(d, _star(18, 18, 8, 8, 3, 0.15), (255, 226, 120, 230), outline=None, width=0)
        circle(d, 18, 18, 3, (255, 250, 220, 235), width=0)
    return img


def fx_spark(frame):
    img = new(24, 24)
    d = ImageDraw.Draw(img)

    def ray(ang, r0, r1, core, halo, w=2):
        cx = cy = 12
        x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        d.line((x0, y0, x1, y1), fill=halo, width=w + 2)
        d.line((x0, y0, x1, y1), fill=core, width=w)

    if frame == 1:
        for i in range(4):
            ray(i * math.pi / 2 + 0.15, 3, 10, (255, 238, 160, 255), (188, 96, 20, 255))
        circle(d, 12, 12, 4, (255, 252, 232, 255), width=1)
    elif frame == 2:
        for i in range(8):
            ray(i * math.pi / 4 + 0.3, 2, 11, (255, 208, 100, 255), (170, 80, 16, 255))
        circle(d, 12, 12, 3, (255, 244, 200, 255), width=1)
    else:
        for i in range(8):
            a = i * math.pi / 4 + 0.6
            x, y = 12 + 8 * math.cos(a), 12 + 8 * math.sin(a)
            circle(d, x, y, 2, (255, 214, 120, 225), outline=(160, 80, 20, 200), width=1)
        circle(d, 12, 12, 2, (255, 240, 190, 160), outline=(160, 80, 20, 130), width=1)
    return img


def fx_explosion(frame):
    img = new(56, 56)
    d = ImageDraw.Draw(img)
    if frame == 1:
        poly(d, _star(28, 28, 12, 26, 12, 0.1), (255, 205, 80, 255), outline=(200, 90, 20, 255), width=2)
        circle(d, 28, 28, 11, (255, 250, 220, 255), width=0)
    elif frame == 2:
        circle(d, 28, 28, 24, (255, 132, 36, 240), outline=(180, 70, 16, 255), width=2)
        poly(d, _star(28, 28, 10, 21, 10, 0.3), (255, 186, 60, 255), outline=None, width=0)
        circle(d, 28, 28, 10, (255, 240, 190, 255), width=0)
    elif frame == 3:
        circle(d, 28, 28, 21, (120, 60, 30, 200), outline=(60, 30, 16, 210), width=3)
        circle(d, 28, 28, 15, (70, 44, 34, 170), width=0)
        for a in (0.4, 2.1, 3.6, 5.2):
            circle(d, 28 + 17 * math.cos(a), 28 + 17 * math.sin(a), 3, (255, 130, 40, 200), width=0)
    else:
        circle(d, 28, 28, 17, (90, 90, 96, 150), outline=(50, 50, 56, 120), width=3)
        circle(d, 28, 28, 10, (120, 120, 126, 110), width=0)
        for a in (0.8, 2.6, 4.4):
            circle(d, 28 + 14 * math.cos(a), 28 + 14 * math.sin(a), 4, (110, 110, 116, 100), width=0)
    return img


def fx_grenade():
    img = new(18, 18)
    d = ImageDraw.Draw(img)
    circle(d, 9, 9, 7, (88, 104, 66, 255))
    d.ellipse((5, 4, 10, 9), fill=(120, 138, 90, 255))
    d.line((4, 12, 14, 12), fill=(58, 70, 42, 255), width=2)
    rrect(d, (7, 0, 11, 3), 1, (60, 64, 58, 255), width=1)
    return img


# The soldier holds the weapon at local (28, -4) from its center. Every weapon
# sprite is 128x40 and the gun art is pasted at the offset that puts its grip
# into the hands and its barrel in front of the body (no overlap with the model).
WEAPON_CANVAS_W = 128
WEAPON_SHIFT = {
    "weapon_knife": 34, "weapon_pistol": 30, "weapon_dual": 26, "weapon_rifle": 43,
    "weapon_smg": 37, "weapon_grenade": 7, "weapon_shotgun": 44, "weapon_sniper": 44,
    "weapon_revolver": 29, "weapon_machinegun": 46,
}


def layout_weapon(name, img):
    shift = WEAPON_SHIFT.get(name)
    if shift is None:
        return img
    out = new(WEAPON_CANVAS_W, H)
    out.alpha_composite(img, (shift, 0))
    return out


def generate():
    made = []
    for name, builder in WEAPON_BUILDERS.items():
        made.append((name + ".png", layout_weapon(name, builder())))
    made.append(("bullet.png", fx_bullet()))
    made.append(("muzzle_flash_1.png", fx_muzzle(1)))
    made.append(("muzzle_flash_2.png", fx_muzzle(2)))
    for i in range(1, 4):
        made.append(("hit_spark_%d.png" % i, fx_spark(i)))
    for i in range(1, 5):
        made.append(("explosion_%d.png" % i, fx_explosion(i)))
    made.append(("grenade.png", fx_grenade()))
    return made
