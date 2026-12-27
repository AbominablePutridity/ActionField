"""Dev helper: builds the arena grid from wall rectangles, mirrors it,
marks spawns/bases/items, checks reachability and prints the Lua grid.
Run: python tools/design_map.py
"""
from collections import deque

COLS, ROWS = 40, 25

# rectangles (c0, c1, r0, r1), rows 0 = top
WALLS = [
    (3, 7, 3, 5),      # block A
    (5, 6, 6, 6),      # block A extension
    (11, 12, 4, 5),    # pillar B
    (11, 12, 8, 10),   # lane wall D
    (19, 20, 11, 13),  # center block
    (15, 17, 3, 3),    # top mid cover
]
CRATES = [(8, 10), (8, 14), (15, 9), (24, 9), (15, 15), (24, 15), (9, 2), (19, 2)]

SPAWNS_BLUE = [(2, 10), (2, 14), (6, 9), (6, 15)]
SPAWNS_RED = [(37, 10), (37, 14), (33, 9), (33, 15)]
BASE_BLUE = (4, 12)
BASE_RED = (35, 12)
ITEMS = {
    'm': [(9, 12), (30, 12)],
    'a': [(14, 6), (25, 6), (14, 18), (25, 18)],
    'g': [(9, 3), (30, 3), (9, 21), (30, 21)],
    'v': [(19, 6), (20, 18)],
    'h': [(20, 6), (19, 18)],
}


def mirror_rect(r):
    c0, c1, r0, r1 = r
    return {
        (c0, c1, r0, r1),
        (COLS - 1 - c1, COLS - 1 - c0, r0, r1),
        (c0, c1, ROWS - 1 - r1, ROWS - 1 - r0),
        (COLS - 1 - c1, COLS - 1 - c0, ROWS - 1 - r1, ROWS - 1 - r0),
    }


def mirror_cell(c, r):
    return {(c, r), (COLS - 1 - c, r), (c, ROWS - 1 - r), (COLS - 1 - c, ROWS - 1 - r)}


def build():
    grid = [['.' for _ in range(COLS)] for _ in range(ROWS)]
    wall_cells, crate_cells = set(), set()
    for w in WALLS:
        for m in mirror_rect(w):
            for c in range(m[0], m[1] + 1):
                for r in range(m[2], m[3] + 1):
                    wall_cells.add((c, r))
    for cc in CRATES:
        for m in mirror_cell(*cc):
            crate_cells.add(m)
    crate_cells -= wall_cells
    for c in range(COLS):
        wall_cells.add((c, 0)); wall_cells.add((c, ROWS - 1))
    for r in range(ROWS):
        wall_cells.add((0, r)); wall_cells.add((COLS - 1, r))
    for c, r in wall_cells:
        grid[r][c] = '#'
    for c, r in crate_cells:
        grid[r][c] = 'c'
    for c, r in SPAWNS_BLUE:
        grid[r][c] = 'S'
    for c, r in SPAWNS_RED:
        grid[r][c] = 'X'
    grid[BASE_BLUE[1]][BASE_BLUE[0]] = 'C'
    grid[BASE_RED[1]][BASE_RED[0]] = 'Y'
    for ch, cells in ITEMS.items():
        for c, r in cells:
            grid[r][c] = ch
    return grid


def main():
    grid = build()
    print('rows with markers:')
    for r, row in enumerate(grid):
        print('  "%s",' % ''.join(row))
    # checks
    ok = True
    markers = {}
    walk = set()
    for r in range(ROWS):
        if len(grid[r]) != COLS:
            print('BAD WIDTH row', r, len(grid[r]))
            ok = False
        for c in range(COLS):
            ch = grid[r][c]
            if ch in '.SXCYmagvh':
                walk.add((c, r))
            if ch in 'SXCYmagvh':
                if ch in markers:
                    print('DUP marker', ch, markers[ch], (c, r))
                markers[ch] = (c, r)
    for c, r in SPAWNS_BLUE + SPAWNS_RED + [BASE_BLUE, BASE_RED]:
        for ch, cells in ITEMS.items():
            pass
    # flood fill from first blue spawn
    start = SPAWNS_BLUE[0]
    seen = {start}
    q = deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nc, nr = c + dc, r + dr
            if 0 <= nc < COLS and 0 <= nr < ROWS and (nc, nr) in walk and (nc, nr) not in seen:
                seen.add((nc, nr))
                q.append((nc, nr))
    points = list(SPAWNS_BLUE) + list(SPAWNS_RED) + [BASE_BLUE, BASE_RED]
    for cells in ITEMS.values():
        points += cells
    for p in points:
        if p not in seen:
            print('UNREACHABLE', p, grid[p[1]][p[0]])
            ok = False
    unreachable = walk - seen
    print('walkable:', len(walk), 'unreachable floor tiles:', len(unreachable))
    print('RESULT:', 'OK' if ok else 'FAIL')


if __name__ == '__main__':
    main()
