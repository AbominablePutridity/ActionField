-- Economy helpers: money, weapon prices, ownership and buying.
-- Money is stored in world.stats[name].money. Weapons are owned per inventory.
local world = require("scripts.world")
local weapon_data = require("scripts.weapon_data")
local weapon_system = require("scripts.weapon_system")

local M = {}

-- Prices in dollars. Pistol round weapons are free; others cost money.
M.prices = {
  knife = 0,
  pistol = 0,
  dual = 150,
  rifle = 900,
  smg = 500,
  shotgun = 400,
  sniper = 1600,
  revolver = 200,
  machinegun = 2000,
  grenade = 100,
}

-- True for weapons carried in the secondary (pistol) slot.
local function is_sidearm(name)
  return name == "pistol" or name == "revolver" or name == "dual"
end

local function is_grenade(name)
  return name == "grenade"
end

function M.price(name)
  return M.prices[name] or 0
end

function M.get_money(name)
  local s = world.stats[name]
  if not s then return 0 end
  if s.money == nil then s.money = 100 end
  return s.money
end

function M.set_money(name, amount)
  local s = world.stats[name]
  if not s then return end
  s.money = amount
end

function M.add_money(name, amount)
  M.set_money(name, M.get_money(name) + (amount or 0))
end

-- Small cash grant handed out at the start of every round so that later
-- rounds become weapon rounds instead of staying pistol rounds.
function M.round_bonus(round)
  return 800 + 100 * math.max(0, (round or 1) - 1)
end

-- Returns a list of weapon names that can be bought as primaries.
function M.primary_weapons()
  local out = {}
  for _, name in ipairs(weapon_data.order) do
    if not is_sidearm(name) and not is_grenade(name) and name ~= "knife" then
      out[#out + 1] = name
    end
  end
  return out
end

-- Build a fresh inventory for a loadout.
function M.new_inventory(primary, sidearm, has_grenade)
  sidearm = sidearm or "pistol"
  local owned = { knife = true, [sidearm] = true }
  if primary then owned[primary] = true end
  if has_grenade then owned.grenade = true end
  local list = {}
  for name, _ in pairs(owned) do list[#list + 1] = name end
  local inv = weapon_system.new_inventory(primary or sidearm, list)
  -- current weapon: primary if owned, else sidearm
  inv.current = (primary and owned[primary]) and primary or sidearm
  return inv
end

-- Bot preferences: class-appropriate primaries. A random factor on top of
-- these weights makes every bot (allies and enemies) pick a different gun
-- from the affordable pool instead of everyone buying the same one.
local BOT_PREF = {
  runner = { smg = 4.0, shotgun = 3.0, rifle = 1.2, sniper = 0.4, machinegun = 0.2 },
  shooter = { rifle = 4.0, sniper = 1.6, shotgun = 1.4, smg = 1.0, machinegun = 0.5 },
  tank = { machinegun = 4.0, shotgun = 2.6, rifle = 2.0, smg = 0.8, sniper = 0.3 },
}

-- Auto-buy for a bot at round start. Returns the chosen primary name.
function M.bot_buy(name, round, unit_type)
  local money = M.get_money(name)
  -- pistol round: no primary
  if round == 1 then
    M.set_money(name, money)
    return nil, false
  end
  local affordable = {}
  for _, wname in ipairs(M.primary_weapons()) do
    if M.price(wname) <= money then
      affordable[#affordable + 1] = wname
    end
  end
  local primary = nil
  if #affordable > 0 then
    local prefs = BOT_PREF[unit_type] or {}
    local total = 0
    local weights = {}
    for i, wname in ipairs(affordable) do
      local w = (prefs[wname] or 0.6) * (0.35 + math.random() * 0.65)
      weights[i] = w
      total = total + w
    end
    local roll = math.random() * total
    local acc = 0
    primary = affordable[#affordable]
    for i, wname in ipairs(affordable) do
      acc = acc + weights[i]
      if roll <= acc then primary = wname; break end
    end
  end
  local has_grenade = false
  if primary then money = money - M.price(primary) end
  -- optional grenade if affordable
  if money >= M.price("grenade") then
    has_grenade = true
    money = money - M.price("grenade")
  end
  M.set_money(name, money)
  return primary, has_grenade
end

-- Try to buy a weapon for a player. Returns success, message.
function M.buy(inv, name, money_name)
  local money = M.get_money(money_name)
  local price = M.price(name)
  if price > money then
    return false, "not enough money"
  end
  -- first pistol round: automatic weapons cannot be bought
  local round = (world and world.match and world.match.round) or 1
  local wdef = weapon_data.weapons[name]
  if round == 1 and wdef and wdef.auto and name ~= "grenade" then
    return false, "pistol round: auto locked"
  end
  if name == "grenade" then
    if inv.owned and inv.owned.grenade then
      -- allow topping up grenades
    end
    inv.owned = inv.owned or {}
    inv.owned.grenade = true
    weapon_system.add_grenades(inv, 1)
    M.set_money(money_name, money - price)
    return true, "bought grenade"
  end
  if is_sidearm(name) then
    -- replace sidearm: remove old sidearm ownership? keep pistol? We replace.
    inv.owned = inv.owned or {}
    -- remove previous sidearm
    for w, _ in pairs(inv.owned) do
      if is_sidearm(w) then inv.owned[w] = nil end
    end
    inv.owned[name] = true
    -- reset ammo for new weapon
    local w = weapon_data.weapons[name]
    inv.ammo[name] = w.mag_size
    inv.reserve[name] = w.reserve_max
    inv.current = name
    inv.reloading = false
    inv.next_shot = 0
    weapon_system.reset_recoil(inv)
    M.set_money(money_name, money - price)
    return true, "bought " .. name
  end
  if name == "knife" then
    return false, "already owned"
  end
  -- primary
  inv.owned = inv.owned or {}
  -- remove previous primary
  for w, _ in pairs(inv.owned) do
    if (not is_sidearm(w)) and w ~= "knife" and w ~= "grenade" then
      inv.owned[w] = nil
    end
  end
  inv.owned[name] = true
  local w = weapon_data.weapons[name]
  inv.ammo[name] = w.mag_size
  inv.reserve[name] = w.reserve_max
  inv.current = name
  inv.reloading = false
  inv.next_shot = 0
  weapon_system.reset_recoil(inv)
  M.set_money(money_name, money - price)
  return true, "bought " .. name
end

return M