components {
  id: "manager"
  component: "/scripts/wave_manager.script"
}
embedded_components {
  id: "fog_factory"
  type: "factory"
  data: "prototype: \"/main/fog.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "floor_factory"
  type: "factory"
  data: "prototype: \"/main/floor.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "crosshair_factory"
  type: "factory"
  data: "prototype: \"/main/crosshair.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "base_factory"
  type: "factory"
  data: "prototype: \"/main/base.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "wall_factory"
  type: "factory"
  data: "prototype: \"/main/wall.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "pickup_factory"
  type: "factory"
  data: "prototype: \"/main/pickup.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "player_factory"
  type: "factory"
  data: "prototype: \"/main/player.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "enemy_factory"
  type: "factory"
  data: "prototype: \"/main/enemy.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "blood_factory"
  type: "factory"
  data: "prototype: \"/main/blood.go\"\nload_dynamically: false\n"
}
embedded_components {
  id: "debug_label_factory"
  type: "factory"
  data: "prototype: \"/main/label.go\"\nload_dynamically: false\n"
}
