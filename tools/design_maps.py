"""Designs the three themed ActionField maps (vertical orientation)."""
import os
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS, ROWS = 25, 40
HALF_ROWS = 20
MIRROR = {"S": "X", "X": "S", "C": "Y", "Y": "C"}


def mirror_char(ch):
    return MIRROR.get(ch, ch)


def mirror_row(line):
    return "".join(mirror_char(ch) for ch in line)


def new_half():
    """20x25 top half: outer border walls, open interior."""
    g = [["."] * COLS for _ in range(HALF_ROWS)]
    for c in range(COLS):
        g[0][c] = "#"
    for r in range(HALF_ROWS):
        g[r][0] = "#"
        g[r][COLS - 1] = "#"
    return g


def fill(g, r1, r2, c1, c2, ch="#"):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            if 0 < r < HALF_ROWS - 1 and 0 < c < COLS - 1:
                g[r][c] = ch


def put(g, r, c, ch):
    if 0 < r < HALF_ROWS - 1 and 0 < c < COLS - 1:
        g[r][c] = ch


def rows(g):
    return ["".join(r) for r in g]


def make_factory():
    g = new_half()
    # base, spawns, pickups (top half; mirrored to the red side)
    put(g, 3, 12, "C")
    for r, c in ((2, 4), (2, 10), (2, 15), (5, 4), (5, 19), (7, 4), (7, 20), (3, 7), (3, 17)):
        put(g, r, c, "S")
    put(g, 4, 10, "m"); put(g, 4, 2, "a"); put(g, 4, 22, "g")
    put(g, 3, 9, "v"); put(g, 3, 15, "h")
    # belt A (rows 6..9): 5 passages, 2 cells wide or more
    fill(g, 6, 9, 3, 4); fill(g, 6, 9, 7, 9)
    fill(g, 6, 9, 14, 16); fill(g, 6, 9, 20, 21)
    # belt B (rows 12..15): shifted blocks create forks and turns
    fill(g, 12, 15, 3, 4); fill(g, 13, 15, 7, 9)
    fill(g, 12, 14, 15, 17); fill(g, 12, 15, 20, 21)
    # belt C (rows 17..18): short blocks near the centre
    fill(g, 17, 18, 7, 8); fill(g, 17, 18, 15, 16)
    # extra pillars and end blocks create more forks
    fill(g, 10, 11, 5, 6); fill(g, 10, 11, 17, 18)
    fill(g, 19, 19, 5, 6); fill(g, 19, 19, 17, 18)
    # covers along the lanes (c = half, k = corner car)
    for r, c, ch in (
        (4, 4, "c"), (4, 20, "c"),
        (5, 3, "k"), (5, 21, "k"), (5, 11, "c"), (5, 14, "c"),
        (10, 4, "c"), (10, 10, "c"), (10, 15, "c"), (10, 20, "c"),
        (11, 2, "k"), (11, 22, "k"), (11, 7, "c"), (11, 17, "c"),
        (16, 4, "c"), (16, 8, "c"), (16, 16, "c"), (16, 20, "c"),
        (16, 2, "k"), (16, 22, "k"),
        (18, 10, "c"), (18, 14, "c"),
        (19, 10, "c"),
    ):
        put(g, r, c, ch)
    return rows(g)


def make_desert():
    g = new_half()
    put(g, 3, 12, "C")
    for r, c in ((2, 6), (2, 9), (2, 16), (2, 19), (4, 3), (4, 12), (4, 21)):
        put(g, r, c, "S")
    put(g, 4, 9, "m"); put(g, 4, 15, "k"); put(g, 3, 7, "g")
    put(g, 3, 18, "a"); put(g, 5, 2, "v"); put(g, 5, 22, "h")
    # belt A
    fill(g, 6, 7, 4, 5); fill(g, 7, 9, 8, 10)
    fill(g, 6, 8, 14, 16); fill(g, 6, 7, 19, 20)
    # belt B
    fill(g, 12, 15, 3, 5); fill(g, 13, 15, 9, 11)
    fill(g, 12, 14, 15, 17); fill(g, 12, 15, 20, 21)
    # belt C
    fill(g, 17, 18, 6, 8); fill(g, 17, 18, 16, 18)
    for r, c, ch in (
        (4, 3, "c"), (4, 21, "c"),
        (5, 4, "k"), (5, 20, "k"), (5, 10, "c"), (5, 15, "c"),
        (5, 6, "k"), (5, 18, "k"),
        (10, 4, "c"), (10, 9, "c"), (10, 16, "c"), (10, 20, "c"),
        (11, 2, "k"), (11, 22, "k"), (11, 7, "k"), (11, 17, "k"),
        (16, 5, "c"), (16, 9, "c"), (16, 15, "c"), (16, 19, "c"),
        (16, 2, "k"), (16, 22, "k"),
        (18, 4, "c"), (18, 10, "c"), (18, 14, "c"), (18, 20, "c"),
        (19, 10, "c"),
    ):
        put(g, r, c, ch)
    return rows(g)


def make_maya():
    g = new_half()
    put(g, 3, 12, "C")
    for r, c in ((2, 5), (2, 9), (2, 15), (2, 19), (5, 4), (5, 12), (5, 20)):
        put(g, r, c, "S")
    put(g, 4, 8, "m"); put(g, 4, 16, "c"); put(g, 3, 6, "a")
    put(g, 3, 18, "g"); put(g, 5, 2, "v"); put(g, 5, 22, "h")
    # belt A: vertical strips
    fill(g, 6, 9, 3, 5); fill(g, 6, 9, 8, 10)
    fill(g, 6, 9, 15, 17); fill(g, 6, 9, 20, 21)
    # belt B: tight corridors
    fill(g, 12, 15, 4, 7); fill(g, 13, 15, 10, 11)
    fill(g, 12, 14, 14, 16); fill(g, 12, 15, 19, 21)
    # belt C
    fill(g, 17, 18, 3, 5); fill(g, 17, 18, 19, 21)
    # extra pillars in the open bands
    fill(g, 10, 11, 10, 11); fill(g, 10, 11, 14, 15)
    fill(g, 19, 19, 7, 8); fill(g, 19, 19, 15, 16)
    for r, c, ch in (
        (4, 4, "c"), (4, 20, "c"),
        (5, 5, "k"), (5, 19, "k"), (5, 11, "c"), (5, 14, "c"),
        (10, 4, "c"), (10, 9, "c"), (10, 15, "c"), (10, 20, "c"),
        (11, 2, "k"), (11, 22, "k"), (11, 7, "k"), (11, 17, "k"),
        (16, 5, "c"), (16, 9, "c"), (16, 15, "c"),
        (16, 2, "k"), (16, 22, "k"),
        (18, 4, "c"), (18, 10, "c"), (18, 14, "c"), (18, 20, "c"),
        (19, 10, "c"),
    ):
        put(g, r, c, ch)
    return rows(g)


FACTORY_ZONES = []
DESERT_ZONES = []
MAYA_ZONES = []

MAPS = {
    "factory": {"title": "FACTORY", "half": make_factory(), "zones": FACTORY_ZONES},
    "desert": {"title": "DESERT", "half": make_desert(), "zones": DESERT_ZONES},
    "maya": {"title": "MAYA", "half": make_maya(), "zones": MAYA_ZONES},
}
ORDER = ["factory", "desert", "maya"]
WALKABLE = set(".SXCYmagvh")


def full_grid(top_half):
    rows_ = list(top_half)
    for line in reversed(top_half):
        rows_.append(mirror_row(line))
    if len(rows_) != ROWS:
        raise ValueError("rows %d" % len(rows_))
    for r in rows_:
        if len(r) != COLS:
            raise ValueError("cols %d" % len(r))
    return rows_


def validate(key):
    spec = MAPS[key]
    grid = full_grid(spec["half"])
    ok = True
    walk = set()
    marks = {}
    for r in range(ROWS):
        for c in range(COLS):
            ch = grid[r][c]
            if ch in WALKABLE:
                walk.add((c, r))
            if ch in "SXCYmagvh":
                marks.setdefault(ch, []).append((c, r))
    for ch in "SXCY":
        if ch not in marks:
            print("  [%s] MISSING %s" % (key, ch)); ok = False
    for ch, cells in marks.items():
        if ch in "CY" and len(cells) != 1:
            print("  [%s] %s x%d" % (key, ch, len(cells))); ok = False
    starts = marks.get("S", [])
    if not starts:
        print("  [%s] no S" % key); return False, grid
    start = starts[0]
    seen = {start}
    q = deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nc, nr = c + dc, r + dr
            if 0 <= nc < COLS and 0 <= nr < ROWS and (nc, nr) in walk and (nc, nr) not in seen:
                seen.add((nc, nr)); q.append((nc, nr))
    points = [(c, r) for ch in "SXCYmagvh" for (c, r) in marks.get(ch, [])]
    for p in points:
        if p not in seen:
            print("  [%s] UNREACHABLE %s at %s" % (key, grid[p[1]][p[0]], p)); ok = False
    for p in sorted(walk - seen):
        print("  [%s] isolated %s" % (key, p)); ok = False
    for r in range(ROWS):
        for c in range(COLS):
            a = grid[r][c]; b = grid[ROWS - 1 - r][c]
            if MIRROR.get(a, a) != b:
                print("  [%s] asym %d %d" % (key, r, c)); ok = False
    counts = {ch: len(marks.get(ch, [])) for ch in "SXCYmagvh"}
    walls = sum(1 for row in grid for ch in row if ch == "#")
    covers = sum(1 for row in grid for ch in row if ch in "ck")
    print("  [%s] walkable=%d walls=%d covers=%d markers=%s -> %s" % (
        key, len(walk), walls, covers, counts, "OK" if ok else "FAIL"))
    return ok, grid


def write_lua(grids):
    path = os.path.join(ROOT, "scripts", "maps.lua")
    lines = ["-- Generated by tools/design_maps.py. Do not edit by hand.", "return {", "  order = {"]
    for key in ORDER:
        lines.append('    "%s",' % key)
    lines += ["  },", "  maps = {"]
    for key in ORDER:
        lines += ['    %s = {' % key, '      title = "%s",' % MAPS[key]["title"], "      grid = {"]
        for row in grids[key]:
            lines.append('        "%s",' % row)
        lines += ["      },", "    },"]
    lines += ["  },", "}", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print("wrote", path)


def main():
    ok = True
    grids = {}
    for key in ORDER:
        good, grid = validate(key); ok = ok and good; grids[key] = grid
    if not ok:
        raise SystemExit("map validation FAILED")
    write_lua(grids)


if __name__ == "__main__":
    main()
