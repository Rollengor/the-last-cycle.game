"""Turns the plans in zones/ into what the game needs: data/zones/ZONE.tres and the ground picture.

    python3 tools/pixel/zone_plan.py [ZONE ...]

The layout has one character per square metre, for collision and for placing things. A plan is
either drawn from tiles by draw.py, or traced over a painted picture (painted.py). Positions are
game ground metres. Rivers and paths run on past the edge of the map.
"""

import importlib
import math
import pathlib
import random
import sys

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]

# Used when a plan leaves something out.
DEFAULTS = {
    "RIVERS": (), "DRY": (), "PATHS": (), "BRIDGES": (), "FALLS": (), "THINGS": {}, "SAFE": (0, 0, 0, 0),
    "PLACES": {}, "EXITS": (), "RETREAT": "", "RESPAWN": 90.0,
    "WOODS": (), "SEED": 1, "CHAPELS": (), "KEEPS": (), "BOULDERS": (), "FINDS": {}, "PAINTED": False,
    "BLOCKED": [], "WATER": [], "HOLES": [], "CROWNS": [], "LIGHTS": [],
    "ROOTS": [], "ECHOES": [], "LEAPS": [], "SUNWAYS": [], "PILLARS": [], "RAIN": False, "ROOFS": [], "HEAL_ART": "blossom", "HEALED_BY": "", "PEACEFUL": False, "BLOOMS": [],
    "MUSIC": "", "BIRDS": False, "COPIES": (), "WAYSTONE": (0, 0), "TINT": (), "ASH": False, "OWN_COLORS": (), "TIME_TREE": (0, 0),
}
# Characters that nothing walks through.
SOLID = "TNYRWHAUGIFfOQiCVcKko~^#"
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
        for name, value in {**DEFAULTS, **vars(module)}.items():
            if name.isupper():
                setattr(self, name, value)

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

    def painted_layout(self):
        """Blocked tiles from the tracing, with each thing on the open tile nearest to where it was asked for."""
        import painted
        mask = Image.new("L", (self.WIDTH * painted.PER_METRE, self.HEIGHT * painted.PER_METRE))
        d = ImageDraw.Draw(mask)
        for shape in self.BLOCKED + self.WATER + self.HOLES:
            d.polygon(shape, fill=255)
        for x, y, r in self.PILLARS:
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        for x, y, _, _ in self.CROWNS:
            d.ellipse([x - 8, y - 3, x + 8, y + 13], fill=255)
        half = painted.PER_METRE // 2
        grid = [["#" if mask.getpixel((x * painted.PER_METRE + half, y * painted.PER_METRE + half)) else "."
                 for x in range(self.WIDTH)] for y in range(self.HEIGHT)]
        # Tiles under a crossing or a remembered way are closed until it is opened.
        for rx, ry, w, h in self.ROOTS + self.ECHOES + [way for _, way, kind in self.SUNWAYS if kind == "bridge"]:
            for y in range(self.HEIGHT):
                for x in range(self.WIDTH):
                    if rx <= x + 0.5 < rx + w and ry <= y + 0.5 < ry + h:
                        grid[y][x] = "K"
        for char, places in self.THINGS.items():
            for x, y in places:
                free = [(a, b) for b in range(1, self.HEIGHT - 1) for a in range(1, self.WIDTH - 1)
                        if grid[b][a] == "." and all(grid[b + j][a + i] != "#" for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
                a, b = min(free, key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2)
                assert math.hypot(a - x, b - y) < 3, "%s: no room for %s near %d,%d" % (self.id, char, x, y)
                grid[b][a] = char
                if (x, y) in self.FINDS:
                    self.FINDS[(a, b)] = self.FINDS.pop((x, y))
        return ["".join(row) for row in grid]

    def layout(self):
        if self.PAINTED:
            if not hasattr(self, "_painted"):
                self._painted = self.painted_layout()
            return self._painted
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
        leaps = {}
        for a, b in self.LEAPS if open_barriers else ():
            a, b = (int(a[0]), int(a[1])), (int(b[0]), int(b[1]))
            assert grid[a[1]][a[0]] not in SOLID and grid[b[1]][b[0]] not in SOLID, "%s: a leap from or to something solid" % self.id
            leaps.setdefault(a, []).append(b)
            leaps.setdefault(b, []).append(a)
        while todo:
            x, y = todo.pop()
            for nx, ny in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)] + leaps.get((x, y), []):
                if (0 <= nx < self.WIDTH and 0 <= ny < self.HEIGHT and (nx, ny) not in seen and grid[ny][nx] not in solid):
                    seen.add((nx, ny))
                    todo.append((nx, ny))
        return seen

    def problems(self):
        grid, now, later = self.layout(), self.reachable(False), self.reachable(True)
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if c in ".,=~^#BTNYRWHFf":
                    continue
                beside = {(x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
                if not beside & later:
                    yield "%s at %d,%d cannot be reached" % (c, x, y)
                elif not beside & now:
                    yield "%s at %d,%d is behind roots" % (c, x, y)

    def resource(self):
        """The text of the .tres, after drawing the ground."""
        if self.PAINTED:
            import painted
            image = painted.picture(self.id).crop((0, 0, self.WIDTH * painted.PER_METRE, self.HEIGHT * painted.PER_METRE))
            metres = lambda v: round(v / painted.PER_METRE, 2)
            # Parts that get their own colors, where those of the whole picture would not do.
            for box in self.OWN_COLORS:
                image.paste(painted.picture(self.id, box), box[:2])
            if self.TINT:
                painted.tint(image, self.TINT)
            # Pieces of the painting used a second time, such as a bridge where the map needs one more.
            for box, corner in self.COPIES:
                image.paste(image.crop(box), corner)
            walls, water = self.BLOCKED, self.WATER + self.HOLES
            if self.HOLES:
                painted.holes(image, self.HOLES)
            zones = ROOT / "assets/topdown/zones"
            # A roof is kept apart, and a floor takes its place in the ground.
            for i, (x0, y0, x1, y1) in enumerate(self.ROOFS):
                image.crop((x0, y0, x1, y1)).save(zones / ("%s_roof%d.png" % (self.id, i)))
                painted.floor(image, x0, y0, x1, y1)
            crowns = [[metres(v) for v in crown] for crown in self.CROWNS]
            trunks = [(metres(x), metres(y + 5)) for x, y, _, _ in self.CROWNS]
            lights = [(metres(x), metres(y), metres(r)) for x, y, r in self.LIGHTS]
            blooms = [(metres(x), metres(y), metres(r)) for x, y, r in self.BLOOMS]
        else:
            import draw
            image, crowns, lights = draw.ground(self)
            walls, water, trunks, blooms, metres = [], [], [], [], None
        (ROOT / "assets/topdown/zones").mkdir(parents=True, exist_ok=True)
        image.save(ROOT / "assets/topdown/zones" / (self.id + ".png"))
        layout = self.layout()

        def polygons(shapes):
            return "Array[PackedVector2Array]([%s])" % ", ".join(
                "PackedVector2Array(%s)" % ", ".join("%g, %g" % (metres(x), metres(y)) for x, y in shape) for shape in shapes)

        lines = ['[gd_resource type="Resource" script_class="ZoneData" format=3]', "",
                 '[ext_resource type="Script" path="res://world/zone_data.gd" id="main"]',
                 '[ext_resource type="Script" path="res://world/zone_exit.gd" id="exit"]', ""]
        for i, (area, zone, arrival, quest, *flag) in enumerate(self.EXITS):
            lines += ['[sub_resource type="Resource" id="exit%d"]' % i, 'script = ExtResource("exit")',
                      "area = Rect2(%g, %g, %g, %g)" % tuple(area), 'zone = &"%s"' % zone,
                      "arrival = Vector2(%g, %g)" % tuple(arrival), 'quest = &"%s"' % quest,
                      'flag = &"%s"' % (flag[0] if flag else ""), ""]
        lines += [
            "[resource]", 'script = ExtResource("main")', 'id = &"%s"' % self.id, 'name_key = "%s"' % self.NAME_KEY,
            "layout = PackedStringArray(%s)" % ", ".join('"%s"' % row for row in layout),
            'ground = "res://assets/topdown/zones/%s.png"' % self.id,
        ]
        if walls:
            lines += ["walls = " + polygons(walls), "water = " + polygons(water),
                      "trunks = PackedVector2Array(%s)" % ", ".join("%g, %g" % t for t in trunks)]
        lines += [
            "crowns = Array[Vector4]([%s])" % ", ".join("Vector4(%g, %g, %g, %g)" % tuple(c) for c in crowns),
            "lights = Array[Vector3]([%s])" % ", ".join("Vector3(%g, %g, %g)" % tuple(l) for l in lights),
            "roots = Array[Rect2]([%s])" % ", ".join("Rect2(%g, %g, %g, %g)" % tuple(r) for r in self.ROOTS),
            "echoes = Array[Rect2]([%s])" % ", ".join("Rect2(%g, %g, %g, %g)" % tuple(r) for r in self.ECHOES),
            "leaps = Array[Vector4]([%s])" % ", ".join("Vector4(%g, %g, %g, %g)" % (a + b) for a, b in self.LEAPS),
            "roofs = Array[Rect2]([%s])" % ", ".join(
                "Rect2(%g, %g, %g, %g)" % (metres(x0), metres(y0), metres(x1 - x0), metres(y1 - y0)) for x0, y0, x1, y1 in self.ROOFS),
            'heal_art = &"%s"' % self.HEAL_ART,
            "crystals = PackedVector2Array(%s)" % ", ".join("%g, %g" % c for c, _, _ in self.SUNWAYS),
            "sunways = Array[Rect2]([%s])" % ", ".join("Rect2(%g, %g, %g, %g)" % tuple(w) for _, w, _ in self.SUNWAYS),
            "bridges = Array[bool]([%s])" % ", ".join("true" if k == "bridge" else "false" for _, _, k in self.SUNWAYS),
            "pillars = Array[Vector3]([%s])" % ", ".join(
                "Vector3(%g, %g, %g)" % (round(x / 24, 2), round(y / 24, 2), round(r / 24, 2)) for x, y, r in self.PILLARS),
            "waystone = Vector2(%g, %g)" % tuple(self.WAYSTONE),
            "time_tree = Vector2(%g, %g)" % tuple(self.TIME_TREE),
            "rain = %s" % str(self.RAIN).lower(), "ash = %s" % str(self.ASH).lower(),
            'music = &"%s"' % self.MUSIC, "birds = %s" % str(self.BIRDS).lower(),
            'healed_by = &"%s"' % self.HEALED_BY, "peaceful = %s" % str(self.PEACEFUL).lower(),
            "blooms = Array[Vector3]([%s])" % ", ".join("Vector3(%g, %g, %g)" % b for b in blooms),
            "safe_area = Rect2(%g, %g, %g, %g)" % tuple(self.SAFE),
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
        (ROOT / "data/zones" / (zone + ".tres")).write_text(plan.resource())
        print("%s: %d x %d metres" % (zone, plan.WIDTH, plan.HEIGHT))
        for problem in plan.problems():
            print("  " + problem)


if __name__ == "__main__":
    main()
