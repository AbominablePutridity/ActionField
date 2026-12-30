-- Single-player "Labyrinth / Waves" mode helpers: scoring, save, loot ladder,
-- node picking, fog of war and visibility. The run itself is driven by
-- scripts/wave_manager.script.
local world = require("scripts.world")
local map_data = require("scripts.map_data")
local weapon_data = require("scripts.weapon_data")

local M = {}

M.TOTAL_WAVES = 15
M.WAVE_TIME = 360.0          -- 6 minutes per wave
M.MAX_CORPSES = 35           -- hard FIFO corpse limit
M.KNIFE_STUN = 10.0          -- stun seconds on a thrown-knife hit
M.KNIFE_COOLDOWN = 15.0      -- seconds to recover the knife
M.PLAYER_VIEW_RADIUS = 1680  -- exactly 2x the largest enemy view_range (840)
M.SAVE_FILE = "labyrinth_save"

-- Cumulative loot ladder (each wave adds the next entry; repeats when exhausted).
M.LOOT_LADDER = {
  "pistol", "revolver", "smg", "rifle", "machinegun", "sniper", "grenade",
  "shotgun", "dual",
}

-- Weapon names enemies may spawn with (AI supports bullet weapons).
M.ENEMY_WEAPONS = {
  "pistol", "revolver", "smg", "rifle", "shotgun", "machinegun", "sniper", "dual",
}

function M.load_save()
  local data = sys.load(M.SAVE_FILE) or {}
  world.best_score = tonumber(data.best) or 0
  world.last_score = tonumber(data.last) or 0
end

function M.save_run()
  local data = { best = world.best_score or 0, last = world.last_score or 0 }
  sys.save(M.SAVE_FILE, data)
end

-- Wave n loot: cumulative ladder, length n; after the ladder ends it repeats
-- from the top on top of the existing pool.
function M.loot_for_wave(n)
  local out = {}
  local count = n
  for i = 1, count do
    local name = M.LOOT_LADDER[((i - 1) % #M.LOOT_LADDER) + 1]
    out[#out + 1] = name
  end
  return out
end

-- Pick `count` distinct free labyrinth nodes (cell centres). `exclude` is a
-- list of world positions already occupied (player, ammo box, spawns...).
function M.pick_free_nodes(count, exclude)
  local nodes = map_data.labyrinth_nodes or {}
  local eps = map_data.labyrinth_endpoints or {}
  local pool = {}
  local ex = exclude or {}
  local function blocked(p)
    for _, q in ipairs(ex) do
      if q and math.abs(q.x - p.x) < 8 and math.abs(q.y - p.y) < 8 then return true end
    end
    return false
  end
  for _, p in ipairs(nodes) do
    if not blocked(p) then pool[#pool + 1] = p end
  end
  -- prefer dead-end endpoints first, then the rest of the cells
  local ordered = {}
  for _, p in ipairs(eps) do
    if not blocked(p) then ordered[#ordered + 1] = p end
  end
  local seen = {}
  for _, p in ipairs(ordered) do seen[p.x .. "," .. p.y] = true end
  for _, p in ipairs(pool) do
    if not seen[p.x .. "," .. p.y] then ordered[#ordered + 1] = p end
  end
  local out = {}
  local n = math.min(count, #ordered)
  for i = 1, n do
    local idx = math.random(#ordered)
    out[#out + 1] = ordered[idx]
    table.remove(ordered, idx)
  end
  return out
end

-- Creates one fog sprite per grid cell; visibility is updated separately.
function M.create_fog(ctx)
  ctx.fog = {}
  for row = 1, map_data.ROWS do
    for col = 1, map_data.COLS do
      local p = map_data.tile_to_world(col - 1, row - 1)
      local id = factory.create("#fog_factory", vmath.vector3(p.x, p.y, 50), nil, nil)
      if id then
        ctx.spawned[#ctx.spawned + 1] = id
        ctx.fog[#ctx.fog + 1] = { id = id, pos = p, a = -1 }
      end
    end
  end
end

local function is_visible(pu, p, radius)
  local dx, dy = p.x - pu.pos.x, p.y - pu.pos.y
  if dx * dx + dy * dy > radius * radius then return false end
  return world.line_of_sight(pu.pos, p)
end

-- Updates fog tiles and hides/shows out-of-sight weapon pickups. Throttled to
-- ~5 times per second to keep it cheap.
function M.update_visibility(ctx, now, force)
  if not force and now < (ctx.fog_at or 0) then return end
  ctx.fog_at = now + 0.2
  local pu = world.get_player()
  local radius = M.PLAYER_VIEW_RADIUS
  for _, it in pairs(world.items) do
    if it.kind == "weapon" then
      local vis = true
      if pu and pu.alive then
        vis = is_visible(pu, it.pos, radius)
      end
      if it._vis ~= vis then
        it._vis = vis
        msg.post(it.url, "set_visible", { v = vis })
      end
    end
  end
end

return M
