-- Weapon inventory logic: switching, ammo, reloading, cooldown, spread.
-- The player script and the bot scripts both use these functions; a bot passes
-- its own spread table { hold_spread = 0, hold_time = 0 } as `inv`.
local data = require("scripts.weapon_data")

local M = {}

function M.new_inventory(start, owned)
  owned = owned or nil
  local inv = {
    current = start or "pistol",
    ammo = {},
    reserve = {},
    owned = {},
    reloading = false,
    reload_end = 0,
    next_shot = 0,
    hold_spread = 0,
    hold_time = 0,
  }
  if owned then
    for _, name in ipairs(owned) do inv.owned[name] = true end
  else
    for name, _ in pairs(data.weapons) do inv.owned[name] = true end
  end
  if not inv.owned[inv.current] then
    for name, _ in pairs(inv.owned) do inv.current = name; break end
  end
  for name, w in pairs(data.weapons) do
    if inv.owned[name] then
      inv.ammo[name] = w.mag_size
      inv.reserve[name] = w.reserve_max
    else
      inv.ammo[name] = 0
      inv.reserve[name] = 0
    end
  end
  return inv
end

function M.current(inv)
  return data.weapons[inv.current]
end

function M.ammo_per_shot(w)
  return w.ammo_per_shot or 1
end

function M.reset_recoil(inv)
  inv.hold_spread = 0
  inv.hold_time = 0
  inv.recoil = nil
  inv.recoil_time = nil
end

function M.set_weapon(inv, name)
  if not data.weapons[name] then return false end
  if not (inv.owned and inv.owned[name]) then return false end
  if inv.current == name then return false end
  inv.current = name
  inv.reloading = false
  M.reset_recoil(inv)
  return true
end

-- dir = 1 -> next weapon (mouse wheel down), dir = -1 -> previous.
function M.cycle(inv, dir)
  local owned_list = {}
  for _, name in ipairs(data.order) do
    if inv.owned and inv.owned[name] then owned_list[#owned_list+1] = name end
  end
  if #owned_list == 0 then return inv.current end
  local idx = 1
  for i = 1, #owned_list do
    if owned_list[i] == inv.current then idx = i; break end
  end
  idx = ((idx - 1 + dir) % #owned_list) + 1
  inv.current = owned_list[idx]
  inv.reloading = false
  M.reset_recoil(inv)
  return inv.current
end

function M.set_slot(inv, slot)
  for _, name in ipairs(data.order) do
    if data.weapons[name].slot == slot and (not inv.owned or inv.owned[name]) then
      return M.set_weapon(inv, name), name
    end
  end
  return false, nil
end

function M.can_reload(inv)
  local w = M.current(inv)
  if w.mag_size <= 0 then return false end
  if inv.reloading then return false end
  return inv.ammo[inv.current] < w.mag_size and inv.reserve[inv.current] > 0
end

function M.start_reload(inv, now)
  if not M.can_reload(inv) then return false end
  inv.reloading = true
  inv.reload_end = now + M.current(inv).reload_time
  M.reset_recoil(inv)
  return true
end

function M.update(inv, now)
  if inv.reloading and now >= inv.reload_end then
    local name = inv.current
    local w = data.weapons[name]
    local need = w.mag_size - inv.ammo[name]
    local take = math.min(need, inv.reserve[name])
    inv.ammo[name] = inv.ammo[name] + take
    inv.reserve[name] = inv.reserve[name] - take
    inv.reloading = false
  end
end

function M.can_shoot(inv, now)
  if inv.reloading then return false end
  if now < inv.next_shot then return false end
  local w = M.current(inv)
  if w.mag_size > 0 and inv.ammo[inv.current] < M.ammo_per_shot(w) then
    return false
  end
  return true
end

-- Consumes ammo and returns the firing weapon definition.
function M.consume_shot(inv, now)
  local w = M.current(inv)
  if w.mag_size > 0 then
    inv.ammo[inv.current] = inv.ammo[inv.current] - M.ammo_per_shot(w)
  end
  inv.next_shot = now + w.fire_rate
  return w
end

function M.refill_ammo(inv)
  for name, w in pairs(data.weapons) do
    if not inv.owned or inv.owned[name] then
      inv.reserve[name] = w.reserve_max
    end
  end
end

function M.add_grenades(inv, count)
  local w = data.weapons.grenade
  if not (inv.owned and inv.owned.grenade) then return end
  inv.reserve.grenade = math.min(w.reserve_max, inv.reserve.grenade + count)
  inv.ammo.grenade = w.mag_size
end

function M.muzzle_position(pos, angle, w)
  local ox = w.muzzle_x or 30
  local oy = w.muzzle_y or -4
  local c, s = math.cos(angle), math.sin(angle)
  local tx = pos.x + ox * c - oy * s
  local ty = pos.y + ox * s + oy * c
  local dx, dy = tx - pos.x, ty - pos.y
  local len = math.sqrt(dx * dx + dy * dy)
  if len > 0.01 then
    -- do not let the muzzle poke through a wall when standing next to it
    local hits = physics.raycast(vmath.vector3(pos.x, pos.y, 0), vmath.vector3(tx, ty, 0), { hash("walls") })
    if hits and #hits > 0 then
      local t = math.max(0, hits[1].fraction * len - 8)
      return vmath.vector3(pos.x + dx / len * t, pos.y + dy / len * t, 0)
    end
  end
  return vmath.vector3(tx, ty, 0)
end

-- ------------------------------------------------------------------- spread
-- hold_spread grows with every shot while the trigger is held and cools down
-- at recover_rate deg/s when the trigger is released or paused.
function M.update_hold(inv, w, now, held)
  local cur = inv.hold_spread or 0
  local dt = now - (inv.hold_time or now)
  if not held and cur > 0 and dt > 0 then
    cur = math.max(0, cur - (w.recover_rate or 0) * dt)
  end
  inv.hold_spread = cur
  inv.hold_time = now
  return cur
end

-- Adds one shot of hold spread, capped so base + hold <= max_spread.
function M.add_hold_spread(inv, w, now)
  local cur = M.update_hold(inv, w, now, true)
  local cap = math.max(0, (w.max_spread or 0) - (w.base_spread or 0))
  inv.hold_spread = math.min(cap, cur + (w.hold_spread_per_shot or 0))
  inv.hold_time = now
  return inv.hold_spread
end

-- Extra cone width (degrees) from movement; 0 below the speed threshold,
-- full move_spread_bonus at move_speed_full.
function M.move_bonus(w, speed)
  local t = data.tuning
  if not speed or speed <= t.move_speed_threshold then return 0 end
  local span = math.max(1, t.move_speed_full - t.move_speed_threshold)
  local k = math.min(1, (speed - t.move_speed_threshold) / span)
  return t.move_spread_bonus * k
end

-- Total cone width (degrees): base_spread + hold_spread + move bonus.
-- held = the trigger is held now (automatic fire); speed = shooter speed px/s.
function M.current_spread(inv, w, now, held, speed)
  local hold = M.update_hold(inv, w, now, held)
  local total = (w.base_spread or 0) + hold
  if w.kind == "bullet" then total = total + M.move_bonus(w, speed) end
  return total
end

-- Sniper cone width (degrees) for a trigger held for `held` seconds:
-- narrows to charge_min_spread at charge_perfect, then widens again.
function M.sniper_spread(w, held)
  local s0 = w.charge_start_spread or 16
  local s1 = w.charge_min_spread or 0.15
  local s2 = w.charge_max_spread or 10
  local t1 = w.charge_perfect or 1.1
  local t2 = w.charge_over or 1.4
  if held <= 0 then return s0 end
  if held <= t1 then
    local k = 1 - held / t1
    return s1 + (s0 - s1) * k * k
  end
  local k = math.min(1, (held - t1) / t2)
  return s1 + (s2 - s1) * k * k
end

function M.random_spread(angle, spread_deg)
  if not spread_deg or spread_deg <= 0 then return angle end
  local half = math.rad(spread_deg) * 0.5
  return angle + (math.random() * 2 - 1) * half
end

return M
