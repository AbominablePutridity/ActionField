components {
  id: "bullet"
  component: "/scripts/bullet.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"bullet\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
}
embedded_components {
  id: "fx_factory"
  type: "factory"
  data: "prototype: \"/main/fx.go\"\nload_dynamically: false\n"
}
