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

-- Auto-buy for a bot at round start. Returns the chosen primary name.
function M.bot_buy(name, round)
  local money = M.get_money(name)
  -- pistol round: no primary
  if round == 1 then
    M.set_money(name, money)
    return nil, false
  end
  -- choose the most expensive affordable primary
  local best, best_price = nil, -1
  for _, wname in ipairs(M.primary_weapons()) do
    local p = M.price(wname)
    if p <= money and p > best_price then
      best, best_price = wname, p
    end
  end
  local primary = best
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
  M.set_money(money_name, money - price)
  return true, "bought " .. name
end

return M