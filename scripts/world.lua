-- Shared game state. game.project has [script] shared_state = 1, so every
-- script gets the same module instance and can see all units / pickups / bases.
local map_data = require("scripts.map_data")

local M = {}

M.manager_url = nil
M.units = {}                 -- [id] = {id, url, team, kind, is_player, alive, pos, radius}
M.next_unit_id = 0           -- never reset, so old finals cannot remove new units
M.items = {}                 -- [url string] = {url, kind, pos, active}
M.bases = {}                 -- [team] = base position
M.central_cp = nil          -- world position of the central capture point
M.bullets = {}               -- [go id] = {team, pos, dir, speed, alive}
M.kill_feed = {}             -- list of {text, time}
M.unit_names = {}           -- [unit id] = name (kept after death for kill attribution)
M.stats = {}                -- persistent totals: [name] = {team, kills, deaths}
M.round_stats = {}            -- current round: [name] = {kills, deaths}
M.claims = {}                 -- [team][unit_id] = {cover={x,y}, peek={x,y}, investigate={x,y}}
M.corpses = {}                -- FIFO of corpse urls (limit MAX_CORPSES, cleared on round start)
M.MAX_CORPSES = 35
M.base_state = {
  blue = { progress = 0, contested = false },
  red = { progress = 0, contested = false },
  neutral = { progress = 0, contested = false, team = nil },
}
-- Base alarm signals: [base] = {base, pos, team (initiator), priority, progress, updated_at}
M.alarms = {}
M.mouse = { x = 640, y = 360, world = vmath.vector3(1280, 800, 0) }
M.mouse_sensitivity = 1.0
M.menu_open = true
M.mode = 'labyrinth'
M.score = 0
M.best_score = 0
M.last_score = 0
M.player_view_radius = 1680
M.lab = { state = 'menu', wave = 0, total_waves = 15, time_left = 0, score = 0, best = 0, last = 0, result = '' }
M.debug_bots = false       -- F4 debug overlay: routes, covers, LOS, states (off by default)
M.range_mode = false       -- F5 shooting range: 3 target bots + stats log
M.range_stats = nil        -- { shots = n, hits = n } player accuracy in range mode
M.final_victory = false
M.player_inventory = nil
M.buy_open = false
M.buy_until = 0
M.menu_settings = { map = "factory", bots = 20, allies = 3, sensitivity = 1.0, rounds = 3 }
M.cam_pos = vmath.vector3(1280, 800, 0)
M.match = {
  running = true, winner = nil, reason = "", time = 0,
  wave = 0, red_reserve = 0, blue_reserve = 0, message = "",
  round = 1, max_rounds = 5, blue_score = 0, red_score = 0, final = false,
}
M.hud = {
  hp = 100, max_hp = 100, armor = 0, helmet = false, alive = true,
  weapon = "Glock 17", ammo = 0, mag = 0, reserve = 0,
  reloading = false, reload_frac = 0,
  spread = 2, charging = false, charge = 0, charge_perfect = false,
}

-- Clears units, pickups, bases and bullets (used when a map is loaded).
function M.clear_dynamic()
  M.units = {}
  M.items = {}
  M.bases = {}
  M.central_cp = nil
  M.bullets = {}
  M.kill_feed = {}
  M.round_stats = {}
  M.claims = {}
  M.base_state = {
    blue = { progress = 0, contested = false },
    red = { progress = 0, contested = false },
    neutral = { progress = 0, contested = false, team = nil },
  }
  M.alarms = {}
  M.clear_corpses()
end

-- ------------------------------------------------------------ corpses
-- Ring buffer of light corpse objects: the oldest body is removed when the
-- limit is exceeded, and every body is deleted when a round (re)starts.
function M.add_corpse(url)
  if not url then return end
  M.corpses[#M.corpses + 1] = url
  while #M.corpses > M.MAX_CORPSES do
    local old = table.remove(M.corpses, 1)
    if old then pcall(go.delete, old) end
  end
end

function M.remove_corpse(url)
  if not url then return end
  for i = #M.corpses, 1, -1 do
    if M.corpses[i] == url then table.remove(M.corpses, i) end
  end
end

function M.clear_corpses()
  local list = M.corpses
  M.corpses = {}
  for _, url in ipairs(list) do
    pcall(go.delete, url)
  end
end

-- ------------------------------------------------------------ base alarms
-- A base raises an alarm while the enemy team captures it. The signal holds
-- the base point, the initiating team and a priority (1..3, grows with
-- capture progress). Bots of the defending team read it via M.get_alarm.
function M.raise_alarm(base, initiator, pos, progress)
  if not base or not initiator or not pos then return end
  local a = M.alarms[base]
  if not a then
    a = { base = base, pos = vmath.vector3(pos.x, pos.y, 0), team = initiator }
    M.alarms[base] = a
    print(string.format("[alarm] %s base is being captured by %s at %.0f,%.0f",
      tostring(base), tostring(initiator), pos.x, pos.y))
  end
  a.team = initiator
  a.progress = progress or 0
  a.priority = 1 + math.floor((progress or 0) * 2)
  a.updated_at = (M.match and M.match.time) or 0
end

function M.clear_alarm(base)
  if base and M.alarms[base] then M.alarms[base] = nil end
end

-- Alarm that `team` should answer: its own base (or the neutral point) is
-- being captured by the other team. Returns the alarm or nil.
function M.get_alarm(team)
  local other = (team == "blue") and "red" or "blue"
  local a = M.alarms[team]
  if a and a.team == other then return a end
  local n = M.alarms.neutral
  if n and n.team == other then return n end
  return nil
end

function M.reset()
  M.clear_dynamic()
  M.match = {
    running = true, winner = nil, reason = "", time = 0,
    wave = 0, red_reserve = 0, blue_reserve = 0, message = "",
  }
end


function M.add_unit(unit)
  M.next_unit_id = M.next_unit_id + 1
  unit.id = M.next_unit_id
  M.units[unit.id] = unit
  if unit.name then M.unit_names[unit.id] = unit.name end
  return unit.id
end

function M.remove_unit(id)
  M.units[id] = nil
end

-- ------------------------------------------------------------ team claims
-- Bots reserve cover spots, peek spots and investigate points for their team,
-- so that allies spread instead of crowding on one spot.
local function team_claims(team)
  local t = M.claims[team]
  if not t then
    t = {}
    M.claims[team] = t
  end
  return t
end

function M.set_claim(team, id, kind, pos)
  if not team or not id or not kind then return end
  local t = team_claims(team)
  local c = t[id]
  if not c then
    if not pos then return end
    c = {}
    t[id] = c
  end
  if pos then
    c[kind] = { x = pos.x, y = pos.y }
  else
    c[kind] = nil
    if next(c) == nil then t[id] = nil end
  end
end

function M.clear_claims(team, id)
  local t = M.claims[team]
  if t then t[id] = nil end
end

-- Number of other bots of the team whose `kind` claim is within `radius`.
function M.claim_count(team, self_id, kind, x, y, radius)
  local t = M.claims[team]
  if not t then return 0 end
  local r2 = radius * radius
  local n = 0
  for id, c in pairs(t) do
    if id ~= self_id then
      local p = c[kind]
      if p then
        local dx, dy = p.x - x, p.y - y
        if dx * dx + dy * dy <= r2 then n = n + 1 end
      end
    end
  end
  return n
end

function M.add_score(points)
  M.score = (M.score or 0) + (points or 0)
  if M.lab then M.lab.score = M.score end
  return M.score
end

function M.get_player()
  for _, u in pairs(M.units) do
    if u.is_player then return u end
  end
  return nil
end

function M.count_alive(team)
  local n = 0
  for _, u in pairs(M.units) do
    if u.alive and u.team == team then n = n + 1 end
  end
  return n
end

function M.count_near(team, pos, radius)
  local n, r2 = 0, radius * radius
  for _, u in pairs(M.units) do
    if u.alive and u.team == team then
      local dx, dy = u.pos.x - pos.x, u.pos.y - pos.y
      if dx * dx + dy * dy <= r2 then n = n + 1 end
    end
  end
  return n
end

-- Shortest signed difference between two angles (radians).
function M.angle_diff(a, b)
  local d = a - b
  while d > math.pi do d = d - 2 * math.pi end
  while d < -math.pi do d = d + 2 * math.pi end
  return d
end

-- True when no wall blocks the straight line a -> b.
-- Grid-based check (does not depend on the physics engine): samples the
-- segment and returns false as soon as a wall tile is crossed.
function M.line_of_sight(a, b)
  local dx = b.x - a.x
  local dy = b.y - a.y
  local dist = math.sqrt(dx * dx + dy * dy)
  -- fast path: same tile and not a wall
  local c1, r1 = map_data.cell_of(a.x, a.y)
  local c2, r2 = map_data.cell_of(b.x, b.y)
  if c1 == c2 and r1 == r2 then
    local wc = map_data.wall_cells[r1]
    if not (wc and wc[c1]) then return true end
    return false
  end
  local steps = math.ceil(dist / (map_data.TILE * 0.5))
  if steps < 1 then steps = 1 end
  for i = 0, steps do
    local t = i / steps
    local x = a.x + dx * t
    local y = a.y + dy * t
    local col, row = map_data.cell_of(x, y)
    local wc = map_data.wall_cells[row]
    if wc and wc[col] then
      return false
    end
  end
  return true
end

-- Segment from -> from + dir * max_dist against living units of the other team.
-- Returns unit, distance along the ray, hit point.
function M.raycast_units(from, dir, max_dist, team, pad)
  local best, best_t, best_point = nil, nil, nil
  pad = pad or 4
  for _, u in pairs(M.units) do
    if u.alive and u.team ~= team then
      local tx = u.pos.x - from.x
      local ty = u.pos.y - from.y
      local proj = tx * dir.x + ty * dir.y
      local rr = u.radius + pad
      if proj >= -rr and proj <= max_dist + rr then
        local cx = from.x + dir.x * proj
        local cy = from.y + dir.y * proj
        local dx = u.pos.x - cx
        local dy = u.pos.y - cy
        local d2 = dx * dx + dy * dy
        if d2 <= rr * rr then
          local back = math.sqrt(math.max(0, rr * rr - d2))
          local t = math.max(0, proj - back)
          if t <= max_dist and (best_t == nil or t < best_t) then
            best, best_t = u, t
            best_point = vmath.vector3(from.x + dir.x * t, from.y + dir.y * t, 0)
          end
        end
      end
    end
  end
  return best, best_t, best_point
end

-- Area damage with linear falloff (grenades).
function M.damage_area(center, radius, damage, team, shooter, weapon, knock)
  for _, u in pairs(M.units) do
    if u.alive and u.team ~= team then
      local dx, dy = u.pos.x - center.x, u.pos.y - center.y
      local dist = math.sqrt(dx * dx + dy * dy)
      if dist <= radius + u.radius then
        local falloff = 1 - math.min(1, dist / (radius + u.radius)) * 0.65
        -- knockback pushes the victim away from the explosion centre
        local nx, ny = 0, 0
        if dist > 0.001 then nx, ny = dx / dist, dy / dist end
        msg.post(u.url, "take_damage", { amount = damage * falloff, from = center, shooter = shooter, weapon = weapon,
          dir_x = nx, dir_y = ny, knock = (knock or 0) * falloff })
      end
    end
  end
end

-- ------------------------------------------------------------------ movement
local T = map_data.TILE
local HALF = T / 2

-- True when a circle at (x, y) overlaps a wall / crate / car tile. Only the
-- 3 x 3 grid cells around the point are checked through map_data.wall_cells.
local function circle_hits_wall(x, y, r)
  local col, row = map_data.cell_of(x, y)
  local rows = map_data.wall_cells
  for dr = -1, 1 do
    local wr = rows[row + dr]
    if wr then
      for dc = -1, 1 do
        if wr[col + dc] then
          local wx = (col + dc - 1) * T + HALF
          local wy = (map_data.ROWS - (row + dr)) * T + HALF
          local dx, dy = x - wx, y - wy
          if math.abs(dx) < HALF + r and math.abs(dy) < HALF + r then
            local cx = math.max(-HALF, math.min(HALF, dx))
            local cy = math.max(-HALF, math.min(HALF, dy))
            local ex, ey = dx - cx, dy - cy
            if ex * ex + ey * ey < r * r then
              return true
            end
          end
        end
      end
    end
  end
  return false
end

function M.circle_blocked(x, y, r)
  return circle_hits_wall(x, y, r)
end

-- Moves a unit by (dx, dy). Each axis is resolved separately, so the unit
-- slides along a wall instead of stopping dead.
function M.move_unit(pos, dx, dy, radius)
  local x, y = pos.x, pos.y
  if dx ~= 0 and not circle_hits_wall(x + dx, y, radius) then
    x = x + dx
  end
  if dy ~= 0 and not circle_hits_wall(x, y + dy, radius) then
    y = y + dy
  end
  return vmath.vector3(x, y, pos.z)
end

-- Random walkable tile center, at least min_dist away from `from` when possible.
function M.random_floor_point(from, min_dist)
  local cells = map_data.floor_cells
  if #cells == 0 then return nil end
  local fallback = nil
  for _ = 1, 24 do
    local p = cells[math.random(#cells)]
    if not from then return p end
    local dx, dy = p.x - from.x, p.y - from.y
    if dx * dx + dy * dy >= min_dist * min_dist then return p end
    fallback = fallback or p
  end
  return fallback
end

function M.nearest_floor_point(x, y)
  local col, row = map_data.cell_of(x, y)
  -- prefer the tile containing (x,y) if it is walkable
  if map_data.walkable[row] and map_data.walkable[row][col] then
    return map_data.tile_to_world(col - 1, row - 1)
  end
  -- otherwise search a small neighbourhood for the nearest walkable tile
  local best, bd = nil, math.huge
  for dr = -2, 2 do
    for dc = -2, 2 do
      local r, c = row + dr, col + dc
      if r >= 1 and r <= map_data.ROWS and c >= 1 and c <= map_data.COLS then
        if map_data.walkable[r] and map_data.walkable[r][c] then
          local p = map_data.tile_to_world(c - 1, r - 1)
          local d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y)
          if d < bd then best, bd = p, d end
        end
      end
    end
  end
  if not best then
    -- fallback: scan all floor cells
    local cells = map_data.floor_cells
    for _, p in ipairs(cells) do
      local d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y)
      if d < bd then best, bd = p, d end
    end
  end
  return best
end

-- ------------------------------------------------------------------ bot helpers
local SIDES = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }

-- Cover point: a free spot right next to a cover tile that hides `from_pos`
-- from `threat` (the cover blocks the line of sight). Cover types: full has
-- priority, half is acceptable, corner is acceptable with a penalty. A BFS
-- path must reach the cover and (when possible) not cross the enemy's LOS.
-- Returns the position and the cover type, or nil.
function M.find_cover(from_pos, threat, max_dist, radius, opts)
  opts = opts or {}
  local require_path = opts.require_path ~= false
  local avoid_los = opts.avoid_los ~= false
  local team, self_id = opts.team, opts.self_id
  local shoot_range = opts.shoot_range
  local claim_r = opts.claim_radius or 70
  local PRIORITY = { full = 1.0, half = 1.2, corner = 1.45 }
  local candidates = {}
  local off = HALF + radius + 6
  local max_d2 = max_dist * max_dist
  local claimed_candidates = 0
  -- the peek point lies within 62 px of the cover: keep the cover at least
  -- that much closer to the threat so the bot can shoot from the peek spot
  local max_cover_d2 = shoot_range and (shoot_range - 20 - 62) ^ 2 or nil
  for _, w in ipairs(map_data.covers or map_data.walls) do
    local ctype = w.cover_type or "full"
    local priority = PRIORITY[ctype] or 1.2
    for _, s in ipairs(SIDES) do
      local px = w.pos.x + s[1] * off
      local py = w.pos.y + s[2] * off
      local ex, ey = px - from_pos.x, py - from_pos.y
      local d2 = ex * ex + ey * ey
      if d2 < max_d2 then
        local tx, ty = px - threat.x, py - threat.y
        local d2t = tx * tx + ty * ty
        local range_ok = (not max_cover_d2) or d2t <= max_cover_d2
        if range_ok and d2t > 130 * 130 and not circle_hits_wall(px, py, radius + 2) then
          local p = vmath.vector3(px, py, 0)
          if not M.line_of_sight(p, threat) then
            local penalty = priority
            if ctype == "corner" and w.open_side then
              -- corner: less useful when the open side faces the threat
              local sx, sy = 0, 0
              if w.open_side == "N" then sy = 1
              elseif w.open_side == "S" then sy = -1
              elseif w.open_side == "W" then sx = -1
              else sx = 1 end
              local ox = w.pos.x + sx * map_data.TILE - px
              local oy = w.pos.y + sy * map_data.TILE - py
              local od = math.sqrt(ox * ox + oy * oy)
              local tdx, tdy = threat.x - px, threat.y - py
              local tl = math.sqrt(tdx * tdx + tdy * tdy)
              if od > 0 and tl > 0 then
                local dot = (ox * tdx + oy * tdy) / (od * tl)
                if dot > 0.3 then penalty = penalty + 0.5 end
              end
            end
            local shared = 0
            if team then
              shared = M.claim_count(team, self_id, "cover", px, py, claim_r)
            end
            if shared > 0 then claimed_candidates = claimed_candidates + 1 end
            -- claimed spots cost more; a small random jitter spreads bots
            local score = d2 * penalty * penalty * (1 + 1.6 * shared)
            score = score * (0.87 + math.random() * 0.26)
            candidates[#candidates + 1] = { pos = p, score = score, ctype = ctype, shared = shared }
          end
        end
      end
    end
  end
  if #candidates == 0 then return nil end
  table.sort(candidates, function(a, b) return a.score < b.score end)
  local fallback = nil
  local checked = 0
  local tries = 0
  for _, c in ipairs(candidates) do
    tries = tries + 1
    if tries > 40 or checked >= 12 then break end
    local peek_ok = true
    if shoot_range then
      local peek = M.find_peek(c.pos, threat, radius)
      if not peek then
        peek_ok = false
      else
        local pdx, pdy = peek.x - threat.x, peek.y - threat.y
        peek_ok = (pdx * pdx + pdy * pdy) <= (shoot_range - 20) ^ 2
      end
    end
    if peek_ok then
      local meta = { shared = c.shared, claimed_candidates = claimed_candidates }
      if not require_path then
        return c.pos, c.ctype, meta
      end
      checked = checked + 1
      local path = map_data.find_path(from_pos.x, from_pos.y, c.pos.x, c.pos.y)
      if path ~= nil then
        if not avoid_los then return c.pos, c.ctype, meta end
        local crosses = false
        for _, wp in ipairs(path) do
          if M.line_of_sight(threat, wp) then crosses = true; break end
        end
        if not crosses then return c.pos, c.ctype, meta end
        fallback = fallback or { pos = c.pos, ctype = c.ctype, meta = meta }
      end
    end
  end
  if fallback then return fallback.pos, fallback.ctype, fallback.meta end
  return nil
end

-- Spot near a cover point from which the bot can see the threat (peek out).
-- opts: team, self_id (spread from claimed peek spots), claim_radius,
-- shoot_range (peek spot must be within shoot_range - 20 of the threat).
function M.find_peek(cover, threat, radius, opts)
  opts = opts or {}
  local team, self_id = opts.team, opts.self_id
  local claim_r = opts.claim_radius or 60
  local shoot_range = opts.shoot_range
  local max_d2 = shoot_range and (shoot_range - 20) ^ 2 or nil
  local dx, dy = threat.x - cover.x, threat.y - cover.y
  local d = math.sqrt(dx * dx + dy * dy)
  if d < 1 then return nil end
  local ux, uy = dx / d, dy / d
  local cands = {}
  for i = 0, 11 do
    local a = i * math.pi / 6
    cands[#cands + 1] = { cover.x + math.cos(a) * 62, cover.y + math.sin(a) * 62 }
    cands[#cands + 1] = { cover.x + math.cos(a) * 50, cover.y + math.sin(a) * 50 }
  end
  cands[#cands + 1] = { cover.x + ux * 56, cover.y + uy * 56 }
  cands[#cands + 1] = { cover.x + ux * 70, cover.y + uy * 70 }
  cands[#cands + 1] = { cover.x - uy * 62 + ux * 24, cover.y + ux * 62 + uy * 24 }
  cands[#cands + 1] = { cover.x + uy * 62 + ux * 24, cover.y - ux * 62 + uy * 24 }
  local best, best_score, best_shared = nil, nil, 0
  for _, c in ipairs(cands) do
    if c[1] > 40 and c[1] < map_data.WIDTH - 40 and c[2] > 40 and c[2] < map_data.HEIGHT - 40 then
      local ex, ey = c[1] - threat.x, c[2] - threat.y
      local td2 = ex * ex + ey * ey
      local range_ok = (not max_d2) or td2 <= max_d2
      if range_ok and td2 > 110 * 110 and not circle_hits_wall(c[1], c[2], radius + 1) then
        local d2 = (c[1] - cover.x) * (c[1] - cover.x) + (c[2] - cover.y) * (c[2] - cover.y)
        local p = vmath.vector3(c[1], c[2], 0)
        if M.line_of_sight(p, threat) then
          local shared = 0
          if team then
            shared = M.claim_count(team, self_id, "peek", c[1], c[2], claim_r)
          end
          local score = (d2 + 1) * (1 + 1.5 * shared) * (0.87 + math.random() * 0.26)
          if not best_score or score < best_score then
            best, best_score, best_shared = p, score, shared
          end
        end
      end
    end
  end
  return best, best_shared
end

-- Spread point for "go and check the last seen spot": a walkable spot 80-150 px
-- from the last seen position, away from points picked by other allies.
function M.pick_investigate_point(center, radius, team, self_id, opts)
  opts = opts or {}
  local min_d = opts.min_dist or 80
  local max_d = opts.max_dist or 150
  local claim_r = opts.claim_radius or 80
  radius = radius or 18
  local min_d2, max_d2 = min_d * min_d, max_d * max_d
  local margin = radius + 4
  local best, best_score, best_shared = nil, nil, 0
  for _, p in ipairs(map_data.floor_cells) do
    if p.x > margin and p.x < map_data.WIDTH - margin and p.y > margin and p.y < map_data.HEIGHT - margin then
      local dx, dy = p.x - center.x, p.y - center.y
      local d2 = dx * dx + dy * dy
      if d2 >= min_d2 and d2 <= max_d2 and not circle_hits_wall(p.x, p.y, radius) then
        local shared = 0
        if team then
          shared = M.claim_count(team, self_id, "investigate", p.x, p.y, claim_r)
        end
        local score = shared * 1000 + math.random() * 400
        if not best_score or score < best_score then
          best, best_score, best_shared = p, score, shared
        end
      end
    end
  end
  if not best then
    best = M.nearest_floor_point(center.x, center.y)
    if not best then return nil, 0, 0 end
    if team then
      best_shared = M.claim_count(team, self_id, "investigate", best.x, best.y, claim_r)
    end
  end
  local dx, dy = best.x - center.x, best.y - center.y
  return vmath.vector3(best.x, best.y, 0), best_shared, math.sqrt(dx * dx + dy * dy)
end

-- Dodge direction for an enemy bullet that is about to hit the unit.
-- Lead time and padding are short: the bot reacts only when the bullet is close
-- (a bullet at 1200 px/s is seen about 0.21 s before impact).
-- Returns dx, dy (normalised) or nil, nil.
local DODGE_LEAD = 0.18
local DODGE_PAD = 40
function M.dodge_dir(pos, team, radius)
  local dx, dy = 0, 0
  local found = false
  for _, b in pairs(M.bullets) do
    if b.alive and b.team ~= team then
      local bx, by = b.pos.x - pos.x, b.pos.y - pos.y
      local d2 = bx * bx + by * by
      local maxd = b.speed * DODGE_LEAD + DODGE_PAD
      if d2 <= maxd * maxd then
        local rx, ry = -bx, -by
        local ahead = rx * b.dir.x + ry * b.dir.y
        if ahead > 0 and ahead < b.speed * DODGE_LEAD + DODGE_PAD then
          local perp = rx * (-b.dir.y) + ry * b.dir.x
          if math.abs(perp) < radius + 22 then
            local s = (perp >= 0) and 1 or -1
            if math.abs(perp) < 1 then s = (b.dir.x >= 0) and 1 or -1 end
            dx = dx + (-b.dir.y) * s
            dy = dy + b.dir.x * s
            found = true
          end
        end
      end
    end
  end
  if not found then return nil, nil end
  local len = math.sqrt(dx * dx + dy * dy)
  if len < 0.001 then return nil, nil end
  return dx / len, dy / len
end

return M
