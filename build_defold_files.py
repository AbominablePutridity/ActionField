"""Generates Defold .go prototypes and main/main.collection as protobuf text.
Run: python build_defold_files.py
Bob (headless Defold build) validates these files.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(ROOT, "main")


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def n(v):
    return ("%s" % float(v))


def script_comp(id_, path):
    return "components {\n  id: %s\n  component: %s\n}\n" % (q(id_), q(path))


def embedded(id_, type_, data, x=0.0, y=0.0, z=0.0):
    out = ["embedded_components {", "  id: %s" % q(id_), "  type: %s" % q(type_), "  data: %s" % q(data)]
    if x or y or z:
        out += ["  position {", "    x: %s" % n(x), "    y: %s" % n(y), "    z: %s" % n(z), "  }"]
    out.append("}")
    return "\n".join(out) + "\n"


def sprite(anim):
    return ('tile_set: "/assets/main.atlas"\n'
            'default_animation: "%s"\n'
            'material: "/builtins/materials/sprite.material"\n'
            'blend_mode: BLEND_MODE_ALPHA\n' % anim)


def factory(proto):
    return 'prototype: "/main/%s"\nload_dynamically: false\n' % proto


def collision(obj_type, group, masks, shape, radius=None, half=None, locked=False):
    L = ['collision_shape: ""',
         'type: COLLISION_OBJECT_TYPE_%s' % obj_type,
         'mass: %s' % ('1.0' if obj_type == 'DYNAMIC' else '0.0'),
         'friction: 0.0',
         'restitution: 0.0',
         'group: "%s"' % group]
    for m in masks:
        L.append('mask: "%s"' % m)
    L += ['embedded_collision_shape {',
          '  shapes {',
          '    shape_type: TYPE_%s' % shape,
          '    position {',
          '      x: 0.0',
          '      y: 0.0',
          '      z: 0.0',
          '    }',
          '    rotation {',
          '      x: 0.0',
          '      y: 0.0',
          '      z: 0.0',
          '      w: 1.0',
          '    }',
          '    index: 0',
          '    count: %d' % (1 if shape == 'SPHERE' else 3),
          '  }']
    if shape == 'SPHERE':
        L.append('  data: %s' % n(radius))
    else:
        for v in half:
            L.append('  data: %s' % n(v))
    L += ['}',
          'linear_damping: 0.0',
          'angular_damping: 0.0',
          'locked_rotation: %s' % ('true' if locked else 'false')]
    return "\n".join(L) + "\n"


def camera_data():
    return ("aspect_ratio: 1.777778\n"
            "fov: 0.7854\n"
            "near_z: -1000.0\n"
            "far_z: 1000.0\n"
            "auto_aspect_ratio: 0\n"
            "orthographic_projection: 1\n"
            "orthographic_zoom: 1.0\n"
            "orthographic_mode: ORTHO_MODE_FIXED\n")


def label_data(text, size_w, size_h, r, g, b, pivot, line_break=False):
    lb = "true" if line_break else "false"
    return ("text: %s\n"
            "font: \"/builtins/fonts/default.font\"\n"
            "material: \"/builtins/fonts/label-df.material\"\n"
            "size { x: %s y: %s z: 0.0 }\n"
            "color { x: %s y: %s z: %s w: 1.0 }\n"
            "outline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\n"
            "shadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\n"
            "leading: 1.0\n"
            "tracking: 0.0\n"
            "pivot: %s\n"
            "blend_mode: BLEND_MODE_ALPHA\n"
            "line_break: %s\n" % (q(text), n(size_w), n(size_h), n(r), n(g), n(b), pivot, lb))


def write(name, text):
    os.makedirs(MAIN, exist_ok=True)
    with open(os.path.join(MAIN, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build():
    # ---- player.go
    s = script_comp("player", "/scripts/player.script")
    s += embedded("sprite", "sprite", sprite("player_idle"))
    s += embedded("weapon_sprite", "sprite", sprite("weapon_pistol"), 28.0, -4.0, 0.1)
    s += embedded("collisionobject", "collisionobject",
                  collision("DYNAMIC", "player", ["walls"], "SPHERE", radius=20.0, locked=True))
    s += embedded("bullet_factory", "factory", factory("bullet.go"))
    s += embedded("fx_factory", "factory", factory("fx.go"))
    write("player.go", s)

    # ---- enemy.go
    s = script_comp("enemy", "/scripts/enemy.script")
    s += embedded("sprite", "sprite", sprite("enemy_runner_walk"))
    s += embedded("label_name", "label", label_data("", 160, 16, 1.0, 1.0, 1.0, "PIVOT_CENTER"), 0.0, -34.0, 10.0)
    s += embedded("weapon_sprite", "sprite", sprite("weapon_rifle"), 28.0, -4.0, 0.1)
    s += embedded("collisionobject", "collisionobject",
                  collision("DYNAMIC", "enemy", ["walls"], "SPHERE", radius=20.0, locked=True))
    s += embedded("bullet_factory", "factory", factory("bullet.go"))
    s += embedded("fx_factory", "factory", factory("fx.go"))
    s += embedded("corpse_factory", "factory", factory("corpse.go"))
    write("enemy.go", s)

    # ---- corpse.go (light body left on the floor until the round ends)
    s = script_comp("corpse", "/scripts/corpse.script")
    s += embedded("sprite", "sprite", sprite("enemy_runner_dead"))
    write("corpse.go", s)

    # ---- bullet.go
    s = script_comp("bullet", "/scripts/bullet.script")
    s += embedded("sprite", "sprite", sprite("bullet"))
    s += embedded("fx_factory", "factory", factory("fx.go"))
    write("bullet.go", s)

    # ---- fx.go
    s = script_comp("fx", "/scripts/fx.script")
    s += embedded("sprite", "sprite", sprite("muzzle_flash"))
    write("fx.go", s)

    # ---- wall.go
    s = script_comp("wall", "/scripts/wall.script")
    s += embedded("sprite", "sprite", sprite("tile_wall"))
    s += embedded("collisionobject", "collisionobject",
                  collision("STATIC", "walls", ["player", "enemy"], "BOX", half=[32.0, 32.0, 10.0]))
    write("wall.go", s)

    # ---- base.go
    s = script_comp("base", "/scripts/base.script")
    s += embedded("sprite", "sprite", sprite("base_blue"))
    write("base.go", s)

    # ---- pickup.go
    s = script_comp("pickup", "/scripts/pickup.script")
    s += embedded("sprite", "sprite", sprite("item_medkit"))
    write("pickup.go", s)

    # ---- floor.go (background sprite, theme animation is picked in floor.script)
    s = script_comp("floor", "/scripts/floor.script")
    s += embedded("sprite", "sprite", sprite("arena_floor_factory"))
    write("floor.go", s)

    # ---- crosshair.go
    s = script_comp("crosshair", "/scripts/crosshair.script")
    s += embedded("sprite", "sprite", sprite("crosshair"))
    write("crosshair.go", s)

    # ---- manager.go
    s = script_comp("manager", "/scripts/wave_manager.script")
    s += embedded("floor_factory", "factory", factory("floor.go"))
    s += embedded("crosshair_factory", "factory", factory("crosshair.go"))
    s += embedded("base_factory", "factory", factory("base.go"))
    s += embedded("wall_factory", "factory", factory("wall.go"))
    s += embedded("pickup_factory", "factory", factory("pickup.go"))
    s += embedded("player_factory", "factory", factory("player.go"))
    s += embedded("enemy_factory", "factory", factory("enemy.go"))
    s += embedded("blood_factory", "factory", factory("blood.go"))
    s += embedded("debug_label_factory", "factory", factory("label.go"))
    write("manager.go", s)

    # ---- menu.go (in-game menu GUI)
    s = 'components {\n  id: "menu"\n  component: "/main/menu.gui"\n}\n'
    write("menu.go", s)

    # ---- camera.go (camera + HUD labels)
    s = script_comp("camera", "/scripts/camera.script")
    s += embedded("camera_component", "camera", camera_data())
    s += embedded("label_hp", "label", label_data("HP 100/100   ARMOR 0", 760, 24, 0.85, 1.0, 0.85, "PIVOT_W"), -620.0, 336.0, 100.0)
    s += embedded("label_status", "label", label_data("WAVE 0   |   RED LEFT 20   |   BLUE RESERVES 8", 860, 24, 1.0, 0.92, 0.6, "PIVOT_CENTER"), 0.0, 336.0, 100.0)
    s += embedded("label_weapon", "label", label_data("Glock 17   17 / 68", 620, 24, 1.0, 1.0, 1.0, "PIVOT_E"), 620.0, 336.0, 100.0)
    s += embedded("label_banner", "label", label_data("", 1000, 40, 1.0, 0.85, 0.3, "PIVOT_CENTER"), 0.0, 90.0, 100.0)
    s += embedded("label_cap", "label", label_data("BLUE BASE 0%   |   RED BASE 0%", 820, 24, 0.8, 0.9, 1.0, "PIVOT_E"), 620.0, -338.0, 100.0)
    s += embedded("label_hint", "label", label_data("WASD move | LMB shoot | R reload | 1-0 / wheel weapon | F1 Factory  F2 Desert  F3 Maya", 1000, 24, 0.65, 0.68, 0.72, "PIVOT_W"), -620.0, 306.0, 100.0)
    s += embedded("label_killfeed", "label", label_data("", 420, 200, 1.0, 1.0, 1.0, "PIVOT_E", True), 620.0, 120.0, 100.0)
    s += embedded("label_scoreboard", "label", label_data("", 760, 520, 1.0, 1.0, 1.0, "PIVOT_CENTER", True), 0.0, 0.0, 100.0)
    write("camera.go", s)

    # ---- main.collection
    c = ['name: "main"', 'scale_along_z: 0',
         'instances {', '  id: "manager"', '  prototype: "/main/manager.go"', '}',
         'instances {', '  id: "camera"', '  prototype: "/main/camera.go"',
         '  position {', '    x: 1280.0', '    y: 800.0', '    z: 0.0', '  }', '}',
         'instances {', '  id: "menu"', '  prototype: "/main/menu.go"', '}']
    write("main.collection", "\n".join(c) + "\n")


if __name__ == "__main__":
    build()
    print("wrote .go prototypes and main.collection in", MAIN)
