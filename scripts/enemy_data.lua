-- Configuration of the three AI unit classes. Every bot is a full team soldier:
-- it carries a weapon from weapon_data.lua, has a view cone (fov in degrees,
-- view_range in pixels), plays from cover, counter-strafes and dodges bullets.
--   runner  - fast scout with an SMG, light HP
--   tank    - slow heavy gunner with a machine gun
--   shooter - standard rifleman
local M = {}

M.types = {
  runner = {
    hp = 62, speed = 175, radius = 18, scale = 0.95,
    weapon = "smg", fire_delay = 1.55, dmg_scale = 0.45,
    view_range = 720, fov = 130, turn_speed = 8.5, aim_error = 7.5,
    reaction = 0.12, burst_min = 3, burst_max = 5, keep_distance = 260,
    shoot_range = 470, muzzle_x = 34, muzzle_y = -3,
  },
  tank = {
    hp = 240, speed = 76, radius = 26, scale = 1.28,
    weapon = "machinegun", fire_delay = 1.15, dmg_scale = 0.42,
    view_range = 760, fov = 110, turn_speed = 5.0, aim_error = 8.5,
    reaction = 0.20, burst_min = 5, burst_max = 9, keep_distance = 340,
    shoot_range = 560, muzzle_x = 44, muzzle_y = -4,
  },
  shooter = {
    hp = 86, speed = 98, radius = 19, scale = 1.0,
    weapon = "rifle", fire_delay = 1.45, dmg_scale = 0.50,
    view_range = 840, fov = 120, turn_speed = 7.0, aim_error = 5.5,
    reaction = 0.15, burst_min = 2, burst_max = 4, keep_distance = 330,
    shoot_range = 620, muzzle_x = 44, muzzle_y = -4,
  },
}

return M
