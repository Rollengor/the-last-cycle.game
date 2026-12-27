"""The plan of the test map: water, paths, bridges and what stands where.

    python3 tools/art/map_plan.py

writes LAYOUT into world/prototype.gd, one character per square metre, for collision
and for placing things. tools/art/map.py draws the same plan, so run it afterwards.
Positions are game ground metres. Rivers and paths run on past the edge of the map.
"""

import math
import pathlib
import re

WIDTH, HEIGHT = 34, 38

# Points, half width, depth. The last one is a dry chasm.
RIVERS = (
    (((19, -20), (18.2, -4), (17.7, 4), (18, 9.8), (18.6, 13), (17.6, 17), (18.2, 20.5), (17.4, 23), (19.5, 25.6),
      (23, 26.4), (28, 25.6), (36, 27), (58, 29)), 1.15, 1.5),
    (((58, 14), (36, 18.6), (30, 18), (25, 15.2), (21.5, 14), (18.6, 13.2)), 0.8, 1.3),
    (((-26, 24.5), (-3, 23.2), (2, 23.4), (5.2, 22.4)), 1.3, 2.6),
)
# Points and half width.
PATHS = (
    (((12, -18), (14, 1), (13.6, 8), (13.7, 13.5), (13, 19), (13.8, 23), (13.2, 27), (12.5, 30.5), (11, 34), (8, 40), (2, 56)), 0.9),
    (((13.6, 10), (16, 10), (20, 10), (23, 8.6), (25.8, 6.6)), 0.9),
    (((20, 10), (25, 11.2), (29, 13), (30, 16), (30, 20.5), (29, 22.6), (26.6, 23), (26, 24), (26, 28), (23, 30),
      (16, 30.6), (12.5, 30.5)), 0.85),
    (((12.5, 30.5), (7, 29.4), (3, 30.6), (-4, 32), (-20, 33)), 0.8),
)
# First and last tile of each bridge, and the axis it runs along.
BRIDGES = (((16, 9), (20, 10), "x", "stone"), ((29, 16), (30, 20), "y", "wood"), ((25, 23), (26, 28), "y", "wood"))
# Waterfalls on the main river: centre and half width.
FALLS = (((17.85, 3.0), 1.0), ((17.9, 18.8), 1.0))

# What stands on the map. A tile holds one thing.
THINGS = {
    "S": [(12, 30)], "E": [(11, 27)], "M": [(6, 31)], "t": [(10, 32)], "L": [(15, 28)], "Z": [(8, 28)],
    "P": [(13, 13)],
    "w": [(12, 6), (22, 6), (5, 13), (19, 17), (10, 19), (22, 17), (27, 10), (32, 22)],
    "x": [(8, 19)], "m": [(6, 3), (3, 9), (23, 29), (24, 31), (21, 31), (22, 31), (25, 29)],
    "s": [(21, 16), (22, 21), (22, 29), (23, 28)], "r": [(23, 6), (7, 21)],
    "n": [(6, 12), (32, 9), (6, 36), (23, 36)],
    # Ruined chapel in the north east.
    "A": [(26, 3)], "U": [(26, 5)],
    "W": [(23, 2), (24, 2), (28, 2), (29, 3), (22, 4), (22, 5), (30, 5), (30, 6),
          # Old walls of the clearing to the north west.
          (5, 4), (6, 4), (7, 4), (5, 5), (5, 6), (6, 19), (7, 19), (7, 18)],
    "H": [(x + dx, y + dy) for x, y in ((2, 27), (19, 27), (2, 34), (21, 34)) for dx in (0, 1) for dy in (0, 1)],
    "G": [(29, 31), (31, 31), (33, 31), (28, 33), (30, 33), (32, 33), (29, 35), (31, 35)],
    "I": [(15, 8), (22, 7), (11, 29), (15, 31), (28, 15), (24, 28)],
    "O": [(4, 29), (21, 29), (9, 33), (23, 3)],
    "F": [(27, 30), (28, 30), (29, 30), (31, 30), (32, 30), (15, 33), (16, 33), (17, 33), (3, 17), (4, 17)],
    "f": [(21, 2), (21, 3), (21, 4), (27, 31), (27, 32), (27, 34), (27, 35), (15, 21), (15, 22)],
    "R": [(12, 3), (3, 10), (22, 9), (10, 17), (9, 22), (31, 12), (24, 18), (32, 4), (3, 20), (1, 14)],
    "B": [(6, 2), (23, 2 + 10), (2, 7), (24, 13), (11, 11), (22, 11), (2, 21), (32, 28), (6, 33), (7, 34),
          (10, 25), (21, 21), (33, 34), (27, 15)],
    "T": [(8, 2), (4, 2), (9, 8), (3, 5), (9, 15), (2, 15), (5, 18), (20, 4), (21, 17), (24, 20), (31, 8),
          (33, 22), (9, 29 + 7), (14, 36), (19, 33), (25, 33), (33, 28), (4, 26), (16, 26), (20, 23), (22, 2 - 1)],
    "Y": [(10, 3), (11, 22), (23, 17), (29, 8), (33, 12), (26, 34), (6, 26), (15, 3), (3, 13), (33, 37)],
}
# Characters that nothing walks through.
SOLID = "TYRWHAUGIFfO"


def distance(points, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


def bridge_tiles():
    return {(x, y) for first, last, _, _ in BRIDGES for x in range(first[0], last[0] + 1) for y in range(first[1], last[1] + 1)}


def edge_tree(x, y):
    """The wood around the map, with gaps and dead trunks."""
    if not (x == 0 or y == 0 or x == WIDTH - 1 or y == HEIGHT - 1):
        return "."
    pick = (x * 7 + y * 13) % 11
    return {0: "T", 4: "T", 6: "Y", 8: "R", 2: "B"}.get(pick, ".")


def layout():
    bridges = bridge_tiles()
    grid = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            cx, cy = x + 0.5, y + 0.5
            c = edge_tree(x, y)
            if any(distance(points, cx, cy) < wide - 0.3 for points, wide in PATHS):
                c = ","
            for n, (points, wide, _) in enumerate(RIVERS):
                if distance(points, cx, cy) < wide + 0.15:
                    c = "^" if n == 2 else "~"
            if (x, y) in bridges:
                c = "="
            row.append(c)
        grid.append(row)
    for char, places in THINGS.items():
        for x, y in places:
            assert grid[y][x] not in "~^=", "%s at %d,%d stands in water or on a bridge" % (char, x, y)
            assert grid[y][x] in ".,TYRB", "two things at %d,%d" % (x, y)
            grid[y][x] = char
    return ["".join(row) for row in grid]


def main():
    path = pathlib.Path(__file__).resolve().parents[2] / "world/prototype.gd"
    source = path.read_text()
    block = "const LAYOUT: Array[String] = [\n" + "".join('\t"%s",\n' % row for row in layout()) + "]"
    path.write_text(re.sub(r"const LAYOUT: Array\[String\] = \[\n.*?\n\]", lambda _: block, source, flags=re.S))
    print("\n".join(layout()))


if __name__ == "__main__":
    main()
