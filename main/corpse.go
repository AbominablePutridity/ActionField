components {
  id: "corpse"
  component: "/scripts/corpse.script"
}
embedded_components {
  id: "sprite"
  type: "sprite"
  data: "tile_set: \"/assets/main.atlas\"\ndefault_animation: \"enemy_runner_dead\"\nmaterial: \"/builtins/materials/sprite.material\"\nblend_mode: BLEND_MODE_ALPHA\n"
}
