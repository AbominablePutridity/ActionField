-- Weapon table for ActionField. Every weapon has a real-world prototype.
-- fire_rate = seconds between shots, pellets = bullets per shot, bullet_speed =
-- px/s, mag_size = rounds per magazine, reload_time = seconds (key R).
--
-- Spread (same rules for the player and the bots):
--   total_spread = base_spread + hold_spread (+ move bonus while running)
--   base_spread          base cone width, degrees
--   hold_spread_per_shot degrees added to hold_spread per shot while the
--                        trigger is held (automatic weapons)
--   max_spread           cap of the TOTAL cone (base + hold), degrees
--   recover_rate         degrees per second the hold spread cools down when
--                        the trigger is released or during a pause
--   recoil_kick          pushes the shooter back by that many pixels per shot
-- The shot goes out at aim_angle + random(-total_spread/2, +total_spread/2).
--
-- falloff_start / falloff_end / falloff_min: bullet damage multiplier goes
-- linearly from 1 at falloff_start px to falloff_min at falloff_end px.
--
-- knockback: push speed in px/s given to the victim on a hit (before the unit
-- and weapon multipliers); it decays in a short slide, see damage_fx.lua.
--
-- Sniper (charge = true): holding the trigger narrows the cone from
-- charge_start_spread to charge_min_spread in charge_perfect seconds; holding
-- longer widens it again up to charge_max_spread after charge_over seconds.
local M = {}

-- Global shooting tuning, kept in one place for balance.
M.tuning = {
  move_speed_threshold = 60,   -- px/s: move spread bonus starts above this speed
  move_speed_full = 195,       -- px/s: speed at which the bonus is at 100%
  move_spread_bonus = 10.0,    -- degrees added to the total cone at full speed
  hit_pad = 5,                 -- extra hit radius of a unit in raycast_units, px
  crosshair_min = 0.7,         -- crosshair scale at zero spread
  crosshair_per_deg = 0.07,    -- crosshair scale growth per degree of spread
  crosshair_max_deg = 52,      -- spread above this does not grow the crosshair
}

M.order = {
  "knife", "pistol", "dual", "rifle", "smg",
  "shotgun", "sniper", "revolver", "machinegun", "grenade",
}

M.weapons = {
  knife = {
    name = "Knife", slot = 1, sprite = "weapon_knife", kind = "melee", auto = false,
    damage = 55, fire_rate = 0.55, base_spread = 0, hold_spread_per_shot = 0,
    max_spread = 0, recover_rate = 0, recoil_kick = 0, knockback = 260,
    pellets = 1, bullet_speed = 0, mag_size = 0, reload_time = 0, reserve_max = 0, range = 92,
    muzzle_x = 65, muzzle_y = -4,
  },
  pistol = {
    name = "Glock 17", slot = 2, sprite = "weapon_pistol", kind = "bullet", auto = false,
    damage = 24, fire_rate = 0.16, base_spread = 1.8, hold_spread_per_shot = 1.4,
    max_spread = 9.8, recover_rate = 12, recoil_kick = 2.5, knockback = 95,
    pellets = 1, bullet_speed = 2600, mag_size = 17, reload_time = 1.4, reserve_max = 68,
    muzzle_x = 57, muzzle_y = -4, bullet_scale = 0.9,
  },
  dual = {
    name = "Dual M9", slot = 3, sprite = "weapon_dual", kind = "bullet", auto = false,
    damage = 20, fire_rate = 0.14, base_spread = 3.5, hold_spread_per_shot = 1.2,
    max_spread = 12.5, recover_rate = 12, recoil_kick = 2.0, knockback = 70,
    pellets = 2, ammo_per_shot = 2, bullet_speed = 2600, mag_size = 30, reload_time = 2.0,
    reserve_max = 90, muzzle_x = 50, muzzle_y = -4, bullet_scale = 0.85,
  },
  -- AK-47: measured rate (~8.7 shots/s), the most accurate start, a strong
  -- bloom that hits the ceiling in 8 shots, and a heavy kick.
  rifle = {
    name = "AK-47", slot = 4, sprite = "weapon_rifle", kind = "bullet", auto = true,
    damage = 28, fire_rate = 0.115, base_spread = 3.0, hold_spread_per_shot = 3.2,
    max_spread = 28.0, recover_rate = 12.0, recoil_kick = 9.0, knockback = 115,
    pellets = 1, bullet_speed = 3000, mag_size = 30, reload_time = 1.9, reserve_max = 120,
    muzzle_x = 75, muzzle_y = -4, bullet_scale = 1.0,
  },
  -- MP5: very fast rate (~18 shots/s), medium start, blows up to the ceiling
  -- in 9 shots, the fastest recovery, and damage drops with distance.
  smg = {
    name = "MP5", slot = 5, sprite = "weapon_smg", kind = "bullet", auto = true,
    damage = 17, fire_rate = 0.055, base_spread = 6.5, hold_spread_per_shot = 2.6,
    max_spread = 30.0, recover_rate = 22.0, recoil_kick = 3.5, knockback = 70,
    pellets = 1, bullet_speed = 2800, mag_size = 30, reload_time = 1.6, reserve_max = 120,
    muzzle_x = 66, muzzle_y = -4, bullet_scale = 0.85,
    falloff_start = 260, falloff_end = 600, falloff_min = 0.55,
  },
  shotgun = {
    name = "Remington 870", slot = 6, sprite = "weapon_shotgun", kind = "bullet", auto = false,
    damage = 13, fire_rate = 0.85, base_spread = 11, hold_spread_per_shot = 5.0,
    max_spread = 23, recover_rate = 8, recoil_kick = 15, knockback = 55,
    pellets = 8, bullet_speed = 2200, mag_size = 6, reload_time = 2.3, reserve_max = 30,
    muzzle_x = 77, muzzle_y = -4, bullet_scale = 0.8,
  },
  sniper = {
    name = "AWP", slot = 7, sprite = "weapon_sniper", kind = "bullet", auto = false,
    damage = 420, fire_rate = 1.9, base_spread = 0.15, hold_spread_per_shot = 3.0,
    max_spread = 6.15, recover_rate = 3, recoil_kick = 18, knockback = 620,
    pellets = 1, bullet_speed = 5200, mag_size = 5, reload_time = 2.6, reserve_max = 25,
    muzzle_x = 80, muzzle_y = -4, bullet_scale = 1.6,
    charge = true, charge_start_spread = 16, charge_min_spread = 0.15,
    charge_max_spread = 11, charge_perfect = 1.1, charge_over = 1.4,
  },
  revolver = {
    name = "Colt Python", slot = 8, sprite = "weapon_revolver", kind = "bullet", auto = false,
    damage = 58, fire_rate = 0.48, base_spread = 1.4, hold_spread_per_shot = 3.4,
    max_spread = 14.4, recover_rate = 7, recoil_kick = 10, knockback = 210,
    pellets = 1, bullet_speed = 3400, mag_size = 6, reload_time = 1.9, reserve_max = 36,
    muzzle_x = 54, muzzle_y = -4, bullet_scale = 1.15,
  },
  -- M249: heavy rate (~10.5 shots/s), inaccurate from the first shot, opens to
  -- the widest ceiling in 21 shots, the slowest recovery and the strongest kick.
  machinegun = {
    name = "M249", slot = 9, sprite = "weapon_machinegun", kind = "bullet", auto = true,
    damage = 24, fire_rate = 0.095, base_spread = 9.5, hold_spread_per_shot = 1.6,
    max_spread = 42.0, recover_rate = 7.0, recoil_kick = 10.0, knockback = 105,
    pellets = 1, bullet_speed = 3200, mag_size = 100, reload_time = 3.6, reserve_max = 300,
    muzzle_x = 81, muzzle_y = -4, bullet_scale = 1.1,
  },
  grenade = {
    name = "M67 Grenade", slot = 10, sprite = "weapon_grenade", kind = "grenade", auto = false,
    damage = 110, fire_rate = 0.9, base_spread = 0, hold_spread_per_shot = 0,
    max_spread = 0, recover_rate = 10, recoil_kick = 1.5, knockback = 430,
    pellets = 1, bullet_speed = 900, mag_size = 1, reload_time = 0.6, reserve_max = 4,
    muzzle_x = 24, muzzle_y = -4, fuse = 1.7, blast_radius = 150,
  },
}

return M
