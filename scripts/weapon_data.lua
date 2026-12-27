-- Weapon table for ActionField. Every weapon has a real-world prototype.
-- fire_rate = seconds between shots, spread_angle = base spread in degrees,
-- pellets = bullets per shot, bullet_speed = px/s, mag_size = rounds per
-- magazine, reload_time = seconds (key R).
-- Recoil: each shot adds recoil_spread degrees (capped at recoil_max), the
-- extra spread cools down at recoil_recover deg/s, and recoil_kick pushes the
-- shooter back by that many pixels (player and bots alike).
-- Sniper (charge = true): holding the trigger narrows the cone from
-- charge_start_spread to charge_min_spread in charge_perfect seconds; holding
-- longer widens it again up to charge_max_spread after charge_over seconds.
local M = {}

M.order = {
  "knife", "pistol", "dual", "rifle", "smg",
  "shotgun", "sniper", "revolver", "machinegun", "grenade",
}

M.weapons = {
  knife = {
    name = "Knife", slot = 1, sprite = "weapon_knife", kind = "melee", auto = false,
    damage = 55, fire_rate = 0.55, spread_angle = 0, pellets = 1, bullet_speed = 0,
    mag_size = 0, reload_time = 0, reserve_max = 0, range = 92,
    muzzle_x = 65, muzzle_y = -4,
    recoil_spread = 0, recoil_max = 0, recoil_recover = 0, recoil_kick = 0,
  },
  pistol = {
    name = "Glock 17", slot = 2, sprite = "weapon_pistol", kind = "bullet", auto = false,
    damage = 24, fire_rate = 0.16, spread_angle = 1.8, pellets = 1, bullet_speed = 1300,
    mag_size = 17, reload_time = 1.4, reserve_max = 68,
    muzzle_x = 57, muzzle_y = -4, bullet_scale = 0.9,
    recoil_spread = 1.4, recoil_max = 8, recoil_recover = 12, recoil_kick = 2.5,
  },
  dual = {
    name = "Dual M9", slot = 3, sprite = "weapon_dual", kind = "bullet", auto = false,
    damage = 20, fire_rate = 0.14, spread_angle = 3.5, pellets = 2, ammo_per_shot = 2,
    bullet_speed = 1300, mag_size = 30, reload_time = 2.0, reserve_max = 90,
    muzzle_x = 50, muzzle_y = -4, bullet_scale = 0.85,
    recoil_spread = 1.2, recoil_max = 9, recoil_recover = 12, recoil_kick = 2.0,
  },
  rifle = {
    name = "AK-47", slot = 4, sprite = "weapon_rifle", kind = "bullet", auto = true,
    damage = 28, fire_rate = 0.095, spread_angle = 3.0, pellets = 1, bullet_speed = 1500,
    mag_size = 30, reload_time = 1.9, reserve_max = 120,
    muzzle_x = 75, muzzle_y = -4, bullet_scale = 1.0,
    recoil_spread = 1.6, recoil_max = 14, recoil_recover = 11, recoil_kick = 6.5,
  },
  smg = {
    name = "MP5", slot = 5, sprite = "weapon_smg", kind = "bullet", auto = true,
    damage = 17, fire_rate = 0.07, spread_angle = 4.5, pellets = 1, bullet_speed = 1400,
    mag_size = 30, reload_time = 1.6, reserve_max = 120,
    muzzle_x = 66, muzzle_y = -4, bullet_scale = 0.85,
    recoil_spread = 1.35, recoil_max = 13, recoil_recover = 13, recoil_kick = 3.5,
  },
  shotgun = {
    name = "Remington 870", slot = 6, sprite = "weapon_shotgun", kind = "bullet", auto = false,
    damage = 13, fire_rate = 0.85, spread_angle = 11, pellets = 8, bullet_speed = 1100,
    mag_size = 6, reload_time = 2.3, reserve_max = 30,
    muzzle_x = 77, muzzle_y = -4, bullet_scale = 0.8,
    recoil_spread = 5.0, recoil_max = 12, recoil_recover = 8, recoil_kick = 15,
  },
  sniper = {
    name = "AWP", slot = 7, sprite = "weapon_sniper", kind = "bullet", auto = false,
    damage = 420, fire_rate = 1.9, spread_angle = 0.15, pellets = 1, bullet_speed = 2600,
    mag_size = 5, reload_time = 2.6, reserve_max = 25,
    muzzle_x = 80, muzzle_y = -4, bullet_scale = 1.6,
    recoil_spread = 3.0, recoil_max = 6, recoil_recover = 3, recoil_kick = 18,
    charge = true, charge_start_spread = 16, charge_min_spread = 0.15,
    charge_max_spread = 11, charge_perfect = 1.1, charge_over = 1.4,
  },
  revolver = {
    name = "Colt Python", slot = 8, sprite = "weapon_revolver", kind = "bullet", auto = false,
    damage = 58, fire_rate = 0.48, spread_angle = 1.4, pellets = 1, bullet_speed = 1700,
    mag_size = 6, reload_time = 1.9, reserve_max = 36,
    muzzle_x = 54, muzzle_y = -4, bullet_scale = 1.15,
    recoil_spread = 3.4, recoil_max = 13, recoil_recover = 7, recoil_kick = 10,
  },
  machinegun = {
    name = "M249", slot = 9, sprite = "weapon_machinegun", kind = "bullet", auto = true,
    damage = 24, fire_rate = 0.075, spread_angle = 5.0, pellets = 1, bullet_speed = 1600,
    mag_size = 100, reload_time = 3.6, reserve_max = 300,
    muzzle_x = 81, muzzle_y = -4, bullet_scale = 1.1,
    recoil_spread = 1.15, recoil_max = 16, recoil_recover = 10, recoil_kick = 5.5,
  },
  grenade = {
    name = "M67 Grenade", slot = 10, sprite = "weapon_grenade", kind = "grenade", auto = false,
    damage = 110, fire_rate = 0.9, spread_angle = 0, pellets = 1, bullet_speed = 620,
    mag_size = 1, reload_time = 0.6, reserve_max = 4,
    muzzle_x = 24, muzzle_y = -4, fuse = 1.7, blast_radius = 150,
    recoil_spread = 0, recoil_max = 0, recoil_recover = 10, recoil_kick = 1.5,
  },
}

return M
