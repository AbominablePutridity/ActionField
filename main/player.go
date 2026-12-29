components {
  id: "player"
  component: "/scripts/player.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"player_idle\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
}
embedded_components {
  id: "weapon_sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"weapon_pistol\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
  position {
    x: 28.0
    y: -4.0
    z: 0.1
  }
}
embedded_components {
  id: "collisionobject"
  type: "collisionobject"
  data: "collision_shape: \"\"\ntype: COLLISION_OBJECT_TYPE_DYNAMIC\nmass: 1.0\nfriction: 0.0\nrestitution: 0.0\ngroup: \"player\"\nmask: \"walls\"\nembedded_collision_shape {\n  shapes {\n    shape_type: TYPE_SPHERE\n    position {\n      x: 0.0\n      y: 0.0\n      z: 0.0\n    }\n    rotation {\n      x: 0.0\n      y: 0.0\n      z: 0.0\n      w: 1.0\n    }\n    index: 0\n    count: 1\n  }\n  data: 20.0\n}\nlinear_damping: 0.0\nangular_damping: 0.0\nlocked_rotation: true\n"
}
embedded_components {
  id: "bullet_factory"
  type: "factory"
  data: "prototype: \"/main/bullet.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "fx_factory"
  type: "factory"
  data: "prototype: \"/main/fx.go\"\nload_dynamically: false\n"
}

embedded_components {
  id: "label_marker"
  type: "label"
  data: "text: \"O\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 48.0 y: 48.0 z: 0.0 }\ncolor { x: 0.2 y: 1.0 z: 1.0 w: 0.5 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: 0.0
    z: -0.5
  }
}
