components {
  id: "enemy"
  component: "/scripts/enemy.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"enemy_runner_walk\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
}
embedded_components {
  id: "weapon_sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"weapon_rifle\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
  position {
    x: 28.0
    y: -4.0
    z: 0.1
  }
}
embedded_components {
  id: "collisionobject"
  type: "collisionobject"
  data: "collision_shape: \"\"\ntype: COLLISION_OBJECT_TYPE_DYNAMIC\nmass: 1.0\nfriction: 0.0\nrestitution: 0.0\ngroup: \"enemy\"\nmask: \"walls\"\nembedded_collision_shape {\n  shapes {\n    shape_type: TYPE_SPHERE\n    position {\n      x: 0.0\n      y: 0.0\n      z: 0.0\n    }\n    rotation {\n      x: 0.0\n      y: 0.0\n      z: 0.0\n      w: 1.0\n    }\n    index: 0\n    count: 1\n  }\n  data: 20.0\n}\nlinear_damping: 0.0\nangular_damping: 0.0\nlocked_rotation: true\n"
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
  id: "corpse_factory"
  type: "factory"
  data: "prototype: \"/main/corpse.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "label_factory"
  type: "factory"
  data: "prototype: \"/main/label.go\"\nload_dynamically: false\n"
}
