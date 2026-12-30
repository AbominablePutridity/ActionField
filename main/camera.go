components {
  id: "camera"
  component: "/scripts/camera.script"
}
embedded_components {
  id: "camera_component"
  type: "camera"
  data: "aspect_ratio: 1.777778\nfov: 0.7854\nnear_z: -1000.0\nfar_z: 1000.0\nauto_aspect_ratio: 0\northographic_projection: 1\northographic_zoom: 1.0\northographic_mode: ORTHO_MODE_AUTO_FIT\n"
}
embedded_components {
  id: "label_hp"
  type: "label"
  data: "text: \"HP 100/100   ARMOR 0\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 760.0 y: 24.0 z: 0.0 }\ncolor { x: 0.85 y: 1.0 z: 0.85 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_W\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: -620.0
    y: 336.0
    z: 100.0
  }
}
embedded_components {
  id: "label_status"
  type: "label"
  data: "text: \"WAVE 0   |   RED LEFT 20   |   BLUE RESERVES 8\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 860.0 y: 24.0 z: 0.0 }\ncolor { x: 1.0 y: 0.92 z: 0.6 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: 336.0
    z: 100.0
  }
}
embedded_components {
  id: "label_weapon"
  type: "label"
  data: "text: \"Glock 17   17 / 68\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 620.0 y: 24.0 z: 0.0 }\ncolor { x: 1.0 y: 1.0 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_E\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 620.0
    y: 336.0
    z: 100.0
  }
}
embedded_components {
  id: "label_banner"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 1000.0 y: 40.0 z: 0.0 }\ncolor { x: 1.0 y: 0.85 z: 0.3 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: 90.0
    z: 100.0
  }
}
embedded_components {
  id: "label_cap"
  type: "label"
  data: "text: \"BLUE BASE 0%   |   RED BASE 0%\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 820.0 y: 24.0 z: 0.0 }\ncolor { x: 0.8 y: 0.9 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_E\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 620.0
    y: -338.0
    z: 100.0
  }
}
embedded_components {
  id: "label_hint"
  type: "label"
  data: "text: \"WASD move | LMB shoot | R reload | 1-0 / wheel weapon | F1 Factory  F2 Desert  F3 Maya\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 1000.0 y: 24.0 z: 0.0 }\ncolor { x: 0.65 y: 0.68 z: 0.72 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_W\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: -620.0
    y: 306.0
    z: 100.0
  }
}
embedded_components {
  id: "label_killfeed"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 420.0 y: 200.0 z: 0.0 }\ncolor { x: 1.0 y: 1.0 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_E\nblend_mode: BLEND_MODE_ALPHA\nline_break: true\n"
  position {
    x: 620.0
    y: 120.0
    z: 100.0
  }
}
embedded_components {
  id: "label_scoreboard"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 760.0 y: 520.0 z: 0.0 }\ncolor { x: 1.0 y: 1.0 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: true\n"
  position {
    x: 0.0
    y: 0.0
    z: 100.0
  }
}
embedded_components {
  id: "label_buy"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 1100.0 y: 520.0 z: 0.0 }\ncolor { x: 0.9 y: 0.95 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: true\n"
  position {
    x: 0.0
    y: 0.0
    z: 100.0
  }
}
embedded_components {
  id: "label_victory"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 900.0 y: 520.0 z: 0.0 }\ncolor { x: 1.0 y: 0.9 z: 0.3 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: true\n"
  position {
    x: 0.0
    y: 0.0
    z: 100.0
  }
}

embedded_components {
  id: "label_spectator"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 1000.0 y: 30.0 z: 0.0 }\ncolor { x: 1.0 y: 1.0 z: 1.0 w: 1.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: -320.0
    z: 100.0
  }
}

embedded_components {
  id: "label_player_offscreen"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 32.0 y: 32.0 z: 0.0 }\ncolor { x: 0.2 y: 1.0 z: 1.0 w: 0.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: 0.0
    z: 100.0
  }
}
embedded_components {
  id: "label_loot_arrow"
  type: "label"
  data: "text: \"\"\nfont: \"/builtins/fonts/default.font\"\nmaterial: \"/builtins/fonts/label-df.material\"\nsize { x: 32.0 y: 32.0 z: 0.0 }\ncolor { x: 1.0 y: 0.9 z: 0.3 w: 0.0 }\noutline { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nshadow { x: 0.0 y: 0.0 z: 0.0 w: 1.0 }\nleading: 1.0\ntracking: 0.0\npivot: PIVOT_CENTER\nblend_mode: BLEND_MODE_ALPHA\nline_break: false\n"
  position {
    x: 0.0
    y: 0.0
    z: 100.0
  }
}
