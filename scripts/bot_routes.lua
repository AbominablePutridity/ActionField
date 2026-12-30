-- Patrol routes for bots. Waypoints are given as grid cells (col, row) with
-- 0-based coordinates of the generated map (scripts/maps.lua). Each map has
-- 2 routes per lane for the blue team; red routes are the mirrored routes.
-- Every waypoint must be walkable and BFS-connected to the next waypoint.
local map_data = require("scripts.map_data")

local M = {}
local TILE = 64
local HEIGHT = 40 * TILE

local function P(c, r)
  return vmath.vector3((c + 0.5) * TILE, (r + 0.5) * TILE, 0)
end

-- Blue routes: lane 0 (left), lane 1 (center), lane 2 (right).
local BLUE = {
  factory = {
    { -- lane 0
      { {4,5}, {2,10}, {5,16}, {4,19}, {5,23}, {2,29}, {5,34}, {12,35} },
      { {5,5}, {8,10}, {5,16}, {8,19}, {9,23}, {7,29}, {2,34}, {12,35} },
    },
    { -- lane 1
      { {12,5}, {12,10}, {12,16}, {12,19}, {12,23}, {12,29}, {12,35} },
      { {10,5}, {9,10}, {13,16}, {11,19}, {12,23}, {14,29}, {12,35} },
    },
    { -- lane 2
      { {20,5}, {22,10}, {19,16}, {20,19}, {19,23}, {22,29}, {19,34}, {12,35} },
      { {19,5}, {16,10}, {19,16}, {16,19}, {15,23}, {16,29}, {22,34}, {12,35} },
    },
  },
  desert = {
    { -- lane 0
      { {5,5}, {2,10}, {4,16}, {3,19}, {4,23}, {2,29}, {5,34}, {12,35} },
      { {8,5}, {7,10}, {3,16}, {5,19}, {7,23}, {5,29}, {2,34}, {12,35} },
    },
    { -- lane 1
      { {12,5}, {12,10}, {12,16}, {12,19}, {12,23}, {12,29}, {12,35} },
      { {14,5}, {8,10}, {14,16}, {11,19}, {13,23}, {13,29}, {12,35} },
    },
    { -- lane 2
      { {19,5}, {22,10}, {20,16}, {21,19}, {20,23}, {22,29}, {19,34}, {12,35} },
      { {16,5}, {17,10}, {21,16}, {19,19}, {17,23}, {19,29}, {22,34}, {12,35} },
    },
  },
  maya = {
    { -- lane 0
      { {4,5}, {2,10}, {4,16}, {4,19}, {4,23}, {2,29}, {4,34}, {12,35} },
      { {7,5}, {7,10}, {7,16}, {6,19}, {7,23}, {5,29}, {2,34}, {12,35} },
    },
    { -- lane 1
      { {12,5}, {12,10}, {12,16}, {12,19}, {12,23}, {12,29}, {12,35} },
      { {10,5}, {8,10}, {12,16}, {11,19}, {13,23}, {13,29}, {12,35} },
    },
    { -- lane 2
      { {20,5}, {22,10}, {20,16}, {20,19}, {20,23}, {22,29}, {20,34}, {12,35} },
      { {17,5}, {17,10}, {17,16}, {18,19}, {17,23}, {19,29}, {22,34}, {12,35} },
    },
  },
}

M.routes = {}
for map_key, lanes in pairs(BLUE) do
  local entry = { blue = {}, red = {} }
  for lane = 0, 2 do
    local list = lanes[lane + 1] or {}
    entry.blue[lane] = {}
    entry.red[lane] = {}
    for i, cells in ipairs(list) do
      local blue_pts, red_pts = {}, {}
      for j = 1, #cells do
        local p = cells[j]
        local pt = P(p[1], p[2])
        if not map_data.is_walkable_point(pt.x, pt.y) then
          pt = map_data.nearest_walkable_point(pt.x, pt.y, 128) or pt
        end
        blue_pts[#blue_pts + 1] = pt
      end
      for j = #cells, 1, -1 do
        local p = cells[j]
        local pt = vmath.vector3((p[1] + 0.5) * TILE, HEIGHT - (p[2] + 0.5) * TILE, 0)
        if not map_data.is_walkable_point(pt.x, pt.y) then
          pt = map_data.nearest_walkable_point(pt.x, pt.y, 128) or pt
        end
        red_pts[#red_pts + 1] = pt
      end
      entry.blue[lane][i] = blue_pts
      entry.red[lane][i] = red_pts
    end
  end
  M.routes[map_key] = entry
end

-- Index of the next waypoint in a route, or nil when there is none. Used for
-- local detours without jumping past the end of the route.
function M.next_index(route, idx)
  if type(route) ~= "table" or type(idx) ~= "number" then return nil end
  if idx < 1 or idx >= #route then return nil end
  return idx + 1
end

-- Pick a route for a team and a lane. An optional slot spreads bots across the
-- available route variants so the first waypoints (mid / flank) differ.
function M.pick(map_key, team, lane, slot)
  local entry = M.routes[map_key]
  if not entry then return nil end
  local lanes = entry[team]
  if not lanes then return nil end
  local list = lanes[lane] or lanes[0]
  if not list or #list == 0 then return nil end
  local idx = math.random(#list)
  if slot then
    idx = ((slot - 1) % #list) + 1
  end
  return list[idx]
end

-- Check all routes of the active map: every waypoint is walkable and BFS
-- connects each pair of neighbouring waypoints. Logs errors on failure.
function M.validate(map_key)
  local entry = M.routes[map_key]
  if not entry then
    print("[routes] ERROR: no routes for map " .. tostring(map_key))
    return false
  end
  local ok = true
  for _, team in ipairs({ "blue", "red" }) do
    for lane = 0, 2 do
      local list = entry[team][lane] or {}
      if #list < 2 then
        print(string.format("[routes] ERROR: map %s team %s lane %d has %d routes", map_key, team, lane, #list))
        ok = false
      end
      for i, pts in ipairs(list) do
        if #pts < 2 then
          print(string.format("[routes] ERROR: map %s team %s lane %d route %d is empty", map_key, team, lane, i))
          ok = false
        end
        for j = 1, #pts do
          local p = pts[j]
          if not map_data.is_walkable_point(p.x, p.y) then
            print(string.format("[routes] ERROR: map %s team %s lane %d route %d waypoint %d not walkable (%.0f, %.0f)",
              map_key, team, lane, i, j, p.x, p.y))
            ok = false
          elseif j > 1 then
            local prev = pts[j - 1]
            if not map_data.find_path(prev.x, prev.y, p.x, p.y) then
              print(string.format("[routes] ERROR: map %s team %s lane %d route %d has no BFS path %d -> %d",
                map_key, team, lane, i, j - 1, j))
              ok = false
            end
          end
        end
      end
    end
  end
  if ok then
    print("[routes] validated routes for map " .. tostring(map_key))
  end
  return ok
end

-- Routes for the procedural labyrinth: every lane walks through the cell
-- nodes (the BFS grid connects them). The maze is rebuilt each run, so the
-- routes are regenerated from the fresh node list.
function M.set_labyrinth_routes(nodes)
  local entry = { blue = {}, red = {} }
  local n = #nodes
  for lane = 0, 2 do
    entry.blue[lane] = {}
    entry.red[lane] = {}
    for r = 1, 2 do
      local list = {}
      if n > 0 then
        for k = 1, n do
          local idx = ((k * 7 + lane * 3 + r * 5) % n) + 1
          list[#list + 1] = nodes[idx]
        end
      end
      entry.blue[lane][r] = list
      entry.red[lane][r] = list
    end
  end
  M.routes["labyrinth"] = entry
end

return M
