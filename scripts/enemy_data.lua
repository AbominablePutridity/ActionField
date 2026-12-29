-- Configuration of the three AI unit classes. Every bot is a full team soldier:
-- it carries a weapon from weapon_data.lua, has a view cone (fov in degrees,
-- view_range in pixels), plays from cover, counter-strafes and dodges bullets.
--   runner  - fast scout with an SMG, light HP
--   tank    - slow heavy gunner with a machine gun
--   shooter - standard rifleman
--
-- Balance values are tuned so a player with any weapon can win fights:
-- slow reaction, small view of incoming bullets, cooldown between dodges,
-- long bursts with pauses so the shared hold spread builds up. HP and weapon
-- damage are unchanged.
-- Bots use the same weapon spread config as the player; only AI values
-- (reaction, burst length, aim tolerance, damage scale) live here.
local M = {}

M.types = {
  runner = {
    hp = 62, speed = 175, radius = 18, scale = 0.95,
    hits_to_kill = 4, knockback_resist = 1.0,
    weapon = "smg", dmg_scale = 0.45,
    view_range = 720, fov = 130, turn_speed = 8.5,
    reaction = 0.30, burst_min = 8, burst_max = 16, keep_distance = 260,
    shoot_range = 380, muzzle_x = 34, muzzle_y = -3,
  },
  tank = {
    hp = 240, speed = 76, radius = 26, scale = 1.28,
    hits_to_kill = 8, knockback_resist = 0.35,
    weapon = "machinegun", dmg_scale = 0.42,
    view_range = 760, fov = 110, turn_speed = 5.0,
    reaction = 0.45, burst_min = 15, burst_max = 35, keep_distance = 340,
    shoot_range = 450, muzzle_x = 44, muzzle_y = -4,
  },
  shooter = {
    hp = 86, speed = 98, radius = 19, scale = 1.0,
    hits_to_kill = 5, knockback_resist = 0.8,
    weapon = "rifle", dmg_scale = 0.50,
    view_range = 840, fov = 120, turn_speed = 7.0,
    reaction = 0.35, burst_min = 5, burst_max = 12, keep_distance = 330,
    shoot_range = 500, muzzle_x = 44, muzzle_y = -4,
  },
}

return M
