"""Turns the plans in zones/ into what the game and the renderer need.

    python3 tools/art/zone_plan.py [ZONE ...]

writes data/zones/ZONE.tres: one character per square metre, for collision and for placing things,
and everything else about the zone. tools/art/map.py draws the same plan, so run it afterwards.
Positions are game ground metres. Rivers and paths run on past the edge of the map.
"""

import importlib
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PIECE = (1024, 800)  # Ground picture size in world pixels; must match world/zone.gd.
# How far the camera can see from the hero, in world pixels, on the widest phones, and how close it goes to the edge.
VIEW = (1560, 720)
CAMERA_EDGE = 5

# Used when a plan leaves something out.
DEFAULTS = {
    "RIVERS": (), "DRY": (), "PATHS": (), "BRIDGES": (), "FALLS": (), "THINGS": {}, "SAFE": (0, 0, 0, 0),
    "PLACES": {}, "EXITS": (), "RETREAT": "", "RESPAWN": 90.0,
    "WOODS": (), "SEED": 1, "CHAPELS": (), "KEEPS": (), "BOULDERS": (), "FINDS": {},
}
# Characters that nothing walks through.
SOLID = "TNYRWHAUGIFfOQiCVcKk~^"
# Trees keep this many tiles from anything solid, so that enemies can pass between them.
SPACING = 3


def distance(points, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - dx * t, y - ay - dy * t))
    return best


class Plan:
    def __init__(self, zone):
        module = importlib.import_module("zones." + zone)
        self.id = zone
        self.ART = "res://assets/zones/%s/" % zone
        for name, value in {**DEFAULTS, **vars(module)}.items():
            if name.isupper():
                setattr(self, name, value)
        if not hasattr(self, "ORIGIN"):
            self.ORIGIN, self.PIECES = self.picture()

    def picture(self):
        """The part of the screen plane that the camera can ever show."""
        near = CAMERA_EDGE
        left = (near - (self.HEIGHT - near)) * 64 - VIEW[0]
        right = ((self.WIDTH - near) - near) * 64 + VIEW[0]
        top = near * 2 * 32 - VIEW[1]
        bottom = (self.WIDTH + self.HEIGHT - near * 2) * 32 + VIEW[1]
        return (left, top), (math.ceil((right - left) / PIECE[0]), math.ceil((bottom - top) / PIECE[1]))

    def bridge_tiles(self):
        return {(x, y) for first, last, _, _ in self.BRIDGES
                for x in range(first[0], last[0] + 1) for y in range(first[1], last[1] + 1)}

    def edge(self, x, y):
        """The wood around the map, with gaps and dead trunks."""
        if not (x == 0 or y == 0 or x == self.WIDTH - 1 or y == self.HEIGHT - 1):
            return "."
        pick = (x * 7 + y * 13) % 11
        if self.WOODS:
            return {0: "N", 2: "B", 3: "N", 5: "T", 6: "Y", 8: "R", 9: "T"}.get(pick, ".")
        return {0: "T", 4: "T", 6: "Y", 8: "R", 2: "B"}.get(pick, ".")

    def grow(self, grid):
        """Scatters the woods: ((x, y, radius, share of the possible places, characters), ...)."""
        rng = random.Random(self.SEED)
        free = [(x, y) for y in range(2, self.HEIGHT - 2) for x in range(2, self.WIDTH - 2)]
        rng.shuffle(free)
        for x, y in free:
            wood = next((w for w in self.WOODS if math.hypot(x + 0.5 - w[0], y + 0.5 - w[1]) < w[2]), None)
            if (wood is None or grid[y][x] != "." or rng.random() > wood[3]
                    or min((distance(points, x + 0.5, y + 0.5) - w for points, w in self.PATHS), default=9) < 0.7):
                continue
            near = [grid[ny][nx] for ny in range(max(0, y - SPACING + 1), min(self.HEIGHT, y + SPACING))
                    for nx in range(max(0, x - SPACING + 1), min(self.WIDTH, x + SPACING))]
            if not any(c not in ".,B" for c in near):
                grid[y][x] = rng.choice(wood[4])

    def layout(self):
        bridges = self.bridge_tiles()
        grid = []
        for y in range(self.HEIGHT):
            row = []
            for x in range(self.WIDTH):
                cx, cy = x + 0.5, y + 0.5
                c = self.edge(x, y)
                if any(distance(points, cx, cy) < wide - 0.3 for points, wide in self.PATHS):
                    c = ","
                for n, (points, wide, _) in enumerate(self.RIVERS):
                    if distance(points, cx, cy) < wide + 0.15:
                        c = "^" if n in self.DRY else "~"
                if (x, y) in bridges:
                    c = "="
                row.append(c)
            grid.append(row)
        for char, places in self.THINGS.items():
            for x, y in places:
                assert grid[y][x] not in "~^=" or char == "K", "%s: %s at %d,%d stands in water or on a bridge" % (self.id, char, x, y)
                assert grid[y][x] in ".,TNYRB=", "%s: two things at %d,%d (%s and %s)" % (self.id, x, y, grid[y][x], char)
                grid[y][x] = char
        self.grow(grid)
        return ["".join(row) for row in grid]

    def reachable(self, open_barriers):
        """Tiles that can be walked to from the start."""
        grid = self.layout()
        start = next((x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "S")
        solid = SOLID.replace("K", "") if open_barriers else SOLID
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (0 <= nx < self.WIDTH and 0 <= ny < self.HEIGHT and (nx, ny) not in seen and grid[ny][nx] not in solid):
                    seen.add((nx, ny))
                    todo.append((nx, ny))
        return seen

    def problems(self):
        grid, now, later = self.layout(), self.reachable(False), self.reachable(True)
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c in ".,=~^BTNYRWHFf":
                    continue
                beside = {(x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
                if not beside & later:
                    yield "%s at %d,%d cannot be reached" % (c, x, y)
                elif not beside & now:
                    yield "%s at %d,%d is behind roots" % (c, x, y)

    def resource(self):
        lines = ['[gd_resource type="Resource" script_class="ZoneData" format=3]', "",
                 '[ext_resource type="Script" path="res://world/zone_data.gd" id="main"]',
                 '[ext_resource type="Script" path="res://world/zone_exit.gd" id="exit"]', ""]
        for i, (area, zone, arrival, quest) in enumerate(self.EXITS):
            lines += ['[sub_resource type="Resource" id="exit%d"]' % i, 'script = ExtResource("exit")',
                      "area = Rect2(%g, %g, %g, %g)" % tuple(area), 'zone = &"%s"' % zone,
                      "arrival = Vector2(%g, %g)" % tuple(arrival), 'quest = &"%s"' % quest, ""]
        lines += [
            "[resource]", 'script = ExtResource("main")', 'id = &"%s"' % self.id, 'name_key = "%s"' % self.NAME_KEY,
            "layout = PackedStringArray(%s)" % ", ".join('"%s"' % row for row in self.layout()),
            'art = "%s"' % self.ART, "ground_origin = Vector2(%g, %g)" % tuple(self.ORIGIN),
            "ground_pieces = Vector2i(%d, %d)" % tuple(self.PIECES), "safe_area = Rect2(%g, %g, %g, %g)" % tuple(self.SAFE),
            "places = Dictionary[StringName, Vector3]({%s})" % ", ".join(
                '&"%s": Vector3(%g, %g, %g)' % (name, *place) for name, place in self.PLACES.items()),
            'exits = Array[ExtResource("exit")]([%s])' % ", ".join('SubResource("exit%d")' % i for i in range(len(self.EXITS))),
            "finds = Dictionary[Vector2i, StringName]({%s})" % ", ".join(
                'Vector2i(%d, %d): &"%s"' % (*cell, name) for cell, name in self.FINDS.items()),
            'retreat = &"%s"' % self.RETREAT, "respawn = %.1f" % self.RESPAWN,
        ]
        return "\n".join(lines) + "\n"


def names():
    return sorted(path.stem for path in (HERE / "zones").glob("*.py"))


def main():
    for zone in sys.argv[1:] or names():
        plan = Plan(zone)
        (HERE.parents[1] / "data/zones" / (zone + ".tres")).write_text(plan.resource())
        print("%s: %d x %d metres, %d x %d pictures" % (zone, plan.WIDTH, plan.HEIGHT, *plan.PIECES))
        print("\n".join(plan.layout()))
        for problem in plan.problems():
            print("  " + problem)


if __name__ == "__main__":
    main()
