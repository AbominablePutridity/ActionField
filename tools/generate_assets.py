"""Generates every PNG sprite for ActionField, assets/main.atlas and the tileset.
Run: python tools/generate_assets.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import art_chars
import art_env
import art_maps
import art_weapons
from art_common import IMG_DIR, ROOT, save

ATLAS = os.path.join(ROOT, "assets", "main.atlas")

SINGLE_IMAGES = [
    "weapon_knife", "weapon_pistol", "weapon_dual", "weapon_rifle", "weapon_smg",
    "weapon_grenade", "weapon_shotgun", "weapon_sniper", "weapon_revolver",
    "weapon_machinegun", "bullet", "grenade",
    "item_medkit", "item_ammo", "item_grenade", "item_armor", "item_helmet",
    "base_blue", "base_red", "crosshair", "tile_wall", "tile_crate", "arena_floor",
    "arena_floor_factory", "arena_floor_desert", "arena_floor_maya",
    "tile_factory_wall", "tile_factory_crate", "tile_desert_wall", "tile_desert_crate",
    "tile_desert_car", "tile_maya_wall", "tile_maya_crate",
]


def _frames(prefix, count):
    return ["%s_%d.png" % (prefix, i) for i in range(1, count + 1)]


ANIMATIONS = [
    ("player_idle", ["player_idle.png"], 1, "PLAYBACK_LOOP_FORWARD"),
    ("player_walk", _frames("player_walk", 4), 10, "PLAYBACK_LOOP_FORWARD"),
    ("player_shoot", _frames("player_shoot", 2), 14, "PLAYBACK_ONCE_FORWARD"),
    ("enemy_runner_walk", _frames("enemy_runner", 4), 12, "PLAYBACK_LOOP_FORWARD"),
    ("enemy_tank_walk", _frames("enemy_tank", 4), 6, "PLAYBACK_LOOP_FORWARD"),
    ("enemy_shooter_walk", _frames("enemy_shooter", 4), 8, "PLAYBACK_LOOP_FORWARD"),
    ("ally_runner_walk", _frames("ally_runner", 4), 12, "PLAYBACK_LOOP_FORWARD"),
    ("ally_tank_walk", _frames("ally_tank", 4), 6, "PLAYBACK_LOOP_FORWARD"),
    ("ally_shooter_walk", _frames("ally_shooter", 4), 8, "PLAYBACK_LOOP_FORWARD"),
    ("muzzle_flash", _frames("muzzle_flash", 2), 24, "PLAYBACK_ONCE_FORWARD"),
    ("hit_spark", _frames("hit_spark", 3), 20, "PLAYBACK_ONCE_FORWARD"),
    ("explosion", _frames("explosion", 4), 14, "PLAYBACK_ONCE_FORWARD"),
]


def write_atlas():
    lines = ["extrude_borders: 2", ""]
    for name in SINGLE_IMAGES:
        lines += ["images {", '  image: "/assets/images/%s.png"' % name, "}", ""]
    for anim_id, files, fps, playback in ANIMATIONS:
        lines += ["animations {", '  id: "%s"' % anim_id]
        for f in files:
            lines += ["  images {", '    image: "/assets/images/%s"' % f, "  }"]
        lines += [
            "  fps: %d" % fps,
            "  playback: %s" % playback,
            "}",
            "",
        ]
    os.makedirs(os.path.dirname(ATLAS), exist_ok=True)
    with open(ATLAS, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def write_tilesource():
    text = (
        'image: "/assets/images/tileset.png"\n'
        "tile_width: 64\n"
        "tile_height: 64\n"
        "tile_margin: 0\n"
        "tile_spacing: 0\n"
        "collision: \"\"\n"
        "material_tag: \"tile\"\n"
        "collision_groups: \"walls\"\n"
        "animations {\n"
        "  id: \"floor\"\n"
        "  start_tile: 1\n"
        "  end_tile: 2\n"
        "  fps: 0\n"
        "  flip_horizontal: 0\n"
        "  flip_vertical: 0\n"
        "}\n"
        "animations {\n"
        "  id: \"wall\"\n"
        "  start_tile: 3\n"
        "  end_tile: 3\n"
        "  fps: 0\n"
        "  flip_horizontal: 0\n"
        "  flip_vertical: 0\n"
        "}\n"
        "animations {\n"
        "  id: \"crate\"\n"
        "  start_tile: 4\n"
        "  end_tile: 4\n"
        "  fps: 0\n"
        "  flip_horizontal: 0\n"
        "  flip_vertical: 0\n"
        "}\n"
        "extrude_borders: 2\n"
        "sprite_trim_mode: SPRITE_TRIM_MODE_OFF\n"
    )
    path = os.path.join(ROOT, "assets", "tileset.tilesource")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


PREVIEW_NAMES = [
    "player_idle.png", "player_walk_1.png", "player_walk_3.png", "player_shoot_1.png",
    "player_shoot_2.png", "enemy_runner_1.png", "enemy_tank_1.png", "enemy_shooter_1.png",
    "ally_runner_1.png", "ally_tank_1.png", "ally_shooter_1.png", "ally_shooter_3.png",
    "weapon_knife.png", "weapon_pistol.png", "weapon_dual.png", "weapon_rifle.png",
    "weapon_smg.png", "weapon_grenade.png", "weapon_shotgun.png", "weapon_sniper.png",
    "weapon_revolver.png", "weapon_machinegun.png", "bullet.png", "muzzle_flash_1.png",
    "muzzle_flash_2.png", "hit_spark_1.png", "hit_spark_2.png", "hit_spark_3.png",
    "explosion_1.png", "explosion_2.png", "explosion_3.png", "explosion_4.png",
    "item_medkit.png", "item_ammo.png", "item_grenade.png", "item_armor.png",
    "item_helmet.png", "base_blue.png", "base_red.png", "crosshair.png",
    "tile_floor.png", "tile_floor_2.png", "tile_wall.png", "tile_crate.png", "grenade.png",
]


def make_previews():
    cols, cell = 8, 140
    rows = (len(PREVIEW_NAMES) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (52, 54, 60, 255))
    for i, name in enumerate(PREVIEW_NAMES):
        im = Image.open(os.path.join(IMG_DIR, name)).convert("RGBA")
        k = 2
        if max(im.size) * k > cell - 8:
            k = (cell - 8) / max(im.size)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
        x = (i % cols) * cell + (cell - im.width) // 2
        y = (i // cols) * cell + (cell - im.height) // 2
        sheet.alpha_composite(im, (x, y))
    out = os.path.join(tempfile.gettempdir(), "actionfield_preview.png")
    sheet.convert("RGB").save(out)
    floor = Image.open(os.path.join(IMG_DIR, "arena_floor.png")).convert("RGB")
    floor = floor.resize((1280, 800), Image.LANCZOS)
    out2 = os.path.join(tempfile.gettempdir(), "actionfield_floor_preview.png")
    floor.save(out2)
    print("preview:", out)
    print("floor preview:", out2)


def main():
    for name, img in art_weapons.generate():
        save(img, name)
    art_chars.generate()
    art_env.generate()
    art_maps.generate()
    write_atlas()
    write_tilesource()
    make_previews()
    files = sorted(f for f in os.listdir(IMG_DIR) if f.endswith(".png"))
    print("generated %d png files in %s" % (len(files), IMG_DIR))
    print("atlas:", ATLAS)


if __name__ == "__main__":
    main()
