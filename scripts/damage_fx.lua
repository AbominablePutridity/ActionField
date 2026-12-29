-- Shared damage feedback for the player and the bots:
--  * wound stages (sprite variants per unit type, safe fallback to the base
--    animation when a wounded frame is missing);
--  * knockback tuning (a short impulse in the hit direction, applied through
--    world.move_unit so walls and covers stop it);
--  * death variants (top-down fall animations) with an explicit check that an
--    animation exists in the atlas; a missing name falls back to the lying
--    <prefix>_dead frame, never to a standing idle / walk animation.
local M = {}

M.MAX_WOUND_STAGE = 2        -- 1 = light wound, 2 = heavy wound; the next hit is death
M.KNOCK_DAMPING = 12.0       -- 1/s: knockback speed decays exponentially
M.KNOCK_STOP = 8.0           -- px/s: lower knockback speeds are dropped
M.PLAYER_KNOCK_RESIST = 1.0  -- player mass multiplier for knockback
M.PLAYER_REF_HIT = 25        -- damage of a typical hit, used for the player hit estimate

-- Death variants (see tools/art_damage.py and assets/main.atlas):
--   knees_fall       kneel, tip over, prone
--   knock_back_fly   body thrown ~2 m back along the hit direction, then prone
--   side_fall        roll onto the side, then prone
--   crawl_collapse   all fours, short crawl away, collapse prone
M.DEATH_VARIANTS = { "knees_fall", "knock_back_fly", "side_fall", "crawl_collapse" }
M.DEAD_SUFFIX = "dead"
M.KNOCK_DISTANCE = 128       -- 2 tiles = ~2 m; applied through world.move_unit
M.KNOCK_TIME = 0.45          -- seconds of the throw move (ease-out)
M.KNOCK_FULL = 620           -- knockback (px/s) at which the throw weight is at its maximum

-- Death diagnostics. Set to true (or call damage_fx.set_debug_death(true)) to
-- print the picked variant, the atlas animation name, the anim_exists result
-- and every play_flipbook call for bots and the player.
M.DEBUG_DEATH = false

M.PREFIXES = {
  "player",
  "enemy_runner", "enemy_tank", "enemy_shooter",
  "ally_runner", "ally_tank", "ally_shooter",
}

-- Wounded variants of the normal animations. A missing entry (or a missing
-- stage) means "use the base animation": the visual never breaks.
local WOUND_ANIMS = {
  player_idle = { "player_idle_w1", "player_idle_w2" },
  player_walk = { "player_walk_w1", "player_walk_w2" },
  player_shoot = { "player_shoot_w1", "player_shoot_w2" },
  enemy_runner_walk = { "enemy_runner_walk_w1", "enemy_runner_walk_w2" },
  enemy_tank_walk = { "enemy_tank_walk_w1", "enemy_tank_walk_w2" },
  enemy_shooter_walk = { "enemy_shooter_walk_w1", "enemy_shooter_walk_w2" },
  ally_runner_walk = { "ally_runner_walk_w1", "ally_runner_walk_w2" },
  ally_tank_walk = { "ally_tank_walk_w1", "ally_tank_walk_w2" },
  ally_shooter_walk = { "ally_shooter_walk_w1", "ally_shooter_walk_w2" },
}

-- Every animation name this module may play. The tools/check_atlas.py script
-- verifies that assets/main.atlas contains all of them after a regeneration.
local KNOWN = {}
local KNOWN_HASH = {}
local KNOWN_LIST = {}
local function know(name)
  if KNOWN[name] then return end
  KNOWN[name] = true
  local h = hash(name)
  KNOWN_HASH[h] = name
  KNOWN_LIST[#KNOWN_LIST + 1] = { h = h, name = name }
end
for _, prefix in ipairs(M.PREFIXES) do
  know(prefix .. "_" .. M.DEAD_SUFFIX)
  for _, variant in ipairs(M.DEATH_VARIANTS) do
    know(prefix .. "_" .. variant)
  end
end
for _, list in pairs(WOUND_ANIMS) do
  for _, name in ipairs(list) do know(name) end
end

-- Atlas animation name from a hashed property; nil when it is not in the atlas.
function M.anim_name(value)
  if type(value) == "string" then
    return KNOWN[value] and value or nil
  end
  if value == nil then return nil end
  local name = KNOWN_HASH[value]
  if name then return name end
  -- fallback: compare hashes with == (works even if a table lookup by a
  -- hash userdata from a script property would fail)
  for i = 1, #KNOWN_LIST do
    if KNOWN_LIST[i].h == value then return KNOWN_LIST[i].name end
  end
  return nil
end

function M.set_debug_death(on)
  M.DEBUG_DEATH = (on and true or false)
  print("[death] debug logging " .. (M.DEBUG_DEATH and "ON" or "OFF"))
end

-- Diagnostics: chosen variant + final animation name + anim_exists result.
function M.log_death_choice(who, prefix, variant, anim, exists)
  if not M.DEBUG_DEATH then return end
  local line = string.format("[death] %s (%s): variant=%s anim=%s anim_exists=%s",
    tostring(who), tostring(prefix), tostring(variant), tostring(anim), tostring(exists))
  print(line)
end

-- Diagnostics: a play_flipbook call was made for a death animation.
function M.log_death_play(who, anim)
  if not M.DEBUG_DEATH then return end
  local line = string.format("[death] %s play_flipbook %s", tostring(who), tostring(anim))
  print(line)
end

-- True when the animation name (string or hash) is a generated atlas animation.
function M.anim_exists(name)
  return M.anim_name(name) ~= nil
end

-- Wound stage from HP and the estimated number of typical hits before death:
-- 0 = healthy, 1..MAX_WOUND_STAGE after lost HP passes whole "hits".
function M.wound_stage(hp, max_hp, hits_to_kill, stages)
  stages = stages or M.MAX_WOUND_STAGE
  if not hp or not max_hp or max_hp <= 0 then return 0 end
  if hp <= 0 then return stages end
  local hits = math.max(1, hits_to_kill or 1)
  local per_hit = max_hp / hits
  local lost = max_hp - hp
  if lost <= 0 then return 0 end
  local stage = math.ceil(lost / per_hit - 0.0001)
  if stage < 1 then stage = 1 end
  if stage > stages then stage = stages end
  return stage
end

-- Player hits-to-kill estimate: armor and helmet add effective HP, so the
-- number of hits before death grows and the wounds progress slower.
function M.player_hits_to_kill(max_hp, armor, helmet)
  local effective = (max_hp or 100) + (armor or 0) + ((helmet and (max_hp or 100) * 0.25) or 0)
  return math.max(3, math.ceil(effective / M.PLAYER_REF_HIT))
end

function M.player_stage(hp, max_hp, armor, helmet)
  hp = math.max(0, hp or 0)
  max_hp = max_hp or 100
  armor = armor or 0
  local helm_max = helmet and max_hp * 0.25 or 0
  local helm_left = helmet and hp * 0.25 or 0
  local effective = max_hp + armor + helm_max
  local left = hp + armor + helm_left
  return M.wound_stage(left, effective, M.player_hits_to_kill(max_hp, armor, helmet))
end

-- Animation name for a base animation at a given wound stage (fallback = base).
function M.anim_for(base, stage)
  if not base or not stage or stage <= 0 then return base end
  local list = WOUND_ANIMS[base]
  if not list then return base end
  return list[math.min(stage, #list)] or base
end

-- Sprite prefix: "player", "enemy_runner", "ally_tank", ...
function M.unit_prefix(team_name, type_name)
  if type_name == "player" or (team_name == "blue" and type_name == "player") then
    return "player"
  end
  local team = (team_name == "red") and "enemy_" or "ally_"
  return team .. (type_name or "runner")
end

-- Lying frame for a prefix. When a death variant is given, use that
-- variant's own lying pose so corpses do not all end in one shared frame.
function M.dead_anim(prefix, variant)
  prefix = prefix or "enemy_runner"
  if variant then
    local vname = prefix .. "_" .. tostring(variant) .. "_dead"
    if M.anim_exists(vname) then return vname end
  end
  local name = prefix .. "_" .. M.DEAD_SUFFIX
  if M.anim_exists(name) then return name end
  return "enemy_runner_dead"
end

-- Fall animation for a prefix + variant; a missing variant falls back to the
-- lying frame (the caller then never plays a standing animation).
function M.fall_anim(prefix, variant)
  prefix = prefix or "enemy_runner"
  local name = prefix .. "_" .. tostring(variant or "")
  if M.anim_exists(name) then return name end
  print(string.format("[damage_fx] fall animation '%s' is missing in the atlas; using %s",
    tostring(name), M.dead_anim(prefix)))
  return M.dead_anim(prefix)
end

-- Variant choice at death: weighted random over ALL four variants. No
-- variant is ever blocked by a threshold: a strong hit only makes the throw
-- more likely (soft weight), and a hit from the side only raises the weight
-- of the side fall. Every weight is > 0, so every variant can be picked.
function M.pick_death_variant(knock, dir_x, dir_y, facing)
  local has_dir = dir_x ~= nil and dir_y ~= nil and (dir_x * dir_x + dir_y * dir_y) > 0.0001
  local hit = has_dir and math.atan2(dir_y, dir_x) or (facing or 0)
  local side = has_dir and math.abs(math.sin(hit - (facing or hit))) or 0
  local k = math.max(0, math.min(1, (knock or 0) / M.KNOCK_FULL))
  local w = {
    knees_fall = 1.0,
    knock_back_fly = 0.7 + 2.0 * k,          -- strong hit: up to 2.7
    side_fall = 0.8 + 1.4 * side,            -- hit from the side: up to 2.2
    crawl_collapse = 1.2 - 0.3 * k,          -- light hits: 1.2
  }
  local total = 0
  for _, v in ipairs(M.DEATH_VARIANTS) do total = total + w[v] end
  local r = math.random() * total
  local acc = 0
  local variant = M.DEATH_VARIANTS[#M.DEATH_VARIANTS]
  for _, v in ipairs(M.DEATH_VARIANTS) do
    acc = acc + w[v]
    if r <= acc then
      variant = v
      break
    end
  end
  if M.DEBUG_DEATH then
    print(string.format("[death] pick: knock=%.0f k=%.2f side=%.2f roll=%.3f/%0.2f -> %s",
      knock or 0, k, side, r, total, variant))
  end
  return variant
end

-- Sprite / corpse rotation for a variant: the poses are drawn facing +X.
--   knees_fall / crawl_collapse / knock_back_fly: along the hit direction
--   side_fall: across the hit direction (falls onto its side)
function M.death_rotation(variant, dir_x, dir_y, facing)
  local has_dir = dir_x ~= nil and dir_y ~= nil and (dir_x * dir_x + dir_y * dir_y) > 0.0001
  local hit = has_dir and math.atan2(dir_y, dir_x) or (facing or 0)
  if variant == "side_fall" then
    local cross = (facing or 0) - hit
    local s = (math.sin(cross) >= 0) and 1 or -1
    return hit + s * math.pi * 0.5
  elseif variant == "crawl_collapse" then
    return hit + (math.random() - 0.5) * 0.7
  end
  return hit
end

-- Adds a knockback impulse to a unit's velocity fields (kb_vx, kb_vy).
function M.add_knock(unit, dir_x, dir_y, knock, resist)
  if not unit or not knock or knock <= 0 or not dir_x or not dir_y then return end
  local k = knock * (resist or 1.0)
  unit.kb_vx = (unit.kb_vx or 0) + dir_x * k
  unit.kb_vy = (unit.kb_vy or 0) + dir_y * k
end

-- Exponential decay of the knockback speed for a frame of length dt.
function M.decay_knock(unit, dt)
  local k = math.exp(-M.KNOCK_DAMPING * dt)
  unit.kb_vx = (unit.kb_vx or 0) * k
  unit.kb_vy = (unit.kb_vy or 0) * k
  if math.abs(unit.kb_vx) < M.KNOCK_STOP then unit.kb_vx = 0 end
  if math.abs(unit.kb_vy) < M.KNOCK_STOP then unit.kb_vy = 0 end
end

return M
