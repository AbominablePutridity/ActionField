components {
  id: "floor"
  component: "/scripts/floor.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"arena_floor_factory\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
}
