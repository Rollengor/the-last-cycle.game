"""Renders a zone in the muted valley style: the ground in large pieces, and the things that
stand on it as separate sprites, which all zones share. The plan comes from zone_plan.py.

    blender --background --factory-startup --python tools/art/map.py -- ground|props OUT_DIR [ZONE [I,J ...]]

"props" renders only the sprites that assets/pilot/world/ does not have yet. To redraw one, delete it first.

The valley tools in ravine.py work in any flat coordinates; here they are game ground metres.
"""

import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import objects  # noqa: E402
import zone_plan  # noqa: E402
import ravine  # noqa: E402
import render as kit  # noqa: E402
from progress import Progress  # noqa: E402

land = ravine.land
smooth = land.smooth

plan = zone_plan.Plan((sys.argv[sys.argv.index("--") + 1:] + ["test_valley"])[2])
# Screen area covered by ground pieces, in world pixels.
ORIGIN, PIECES, PIECE = plan.ORIGIN, plan.PIECES, zone_plan.PIECE
SCALE = 0.75  # Texture pixels per world pixel; must match world/zone.gd.
BLEED = 16  # World pixels rendered past each edge and cut off, so that pieces join.


def b(gx, gy, z=0.0):
    """Game ground to Blender."""
    return Vector((gx, -gy, z))


ravine.at = b
ravine.RIVERS = plan.RIVERS
ravine.PATHS = plan.PATHS
ravine.DRY = plan.DRY
ravine.BOULDERS = plan.BOULDERS
land.height = lambda x, y: 0.0

# Screen right, as a ground direction.
ACROSS = (math.sqrt(0.5), -math.sqrt(0.5))


def screen(gx, gy):
    return (gx - gy) * 64.0, (gx + gy) * 32.0


def on_picture(gx, gy, margin=96.0):
    sx, sy = screen(gx, gy)
    return (ORIGIN[0] - margin < sx < ORIGIN[0] + PIECE[0] * PIECES[0] + margin
            and ORIGIN[1] - margin < sy < ORIGIN[1] + PIECE[1] * PIECES[1] + margin)


def ground_bounds():
    xs, ys = (ORIGIN[0], ORIGIN[0] + PIECE[0] * PIECES[0]), (ORIGIN[1], ORIGIN[1] + PIECE[1] * PIECES[1])
    corners = [((x / 64.0 + y / 32.0) / 2.0, (y / 32.0 - x / 64.0) / 2.0) for x in xs for y in ys]
    return (min(c[0] for c in corners), max(c[0] for c in corners), min(c[1] for c in corners), max(c[1] for c in corners))


def inside(gx, gy, margin=0.0):
    return -margin <= gx <= plan.WIDTH + margin and -margin <= gy <= plan.HEIGHT + margin


LAYOUT = plan.layout()


def tile(gx, gy):
    x, y = math.floor(gx), math.floor(gy)
    return LAYOUT[y][x] if 0 <= x < plan.WIDTH and 0 <= y < plan.HEIGHT else "."


# --- models ----------------------------------------------------------------

class Models:
    """Each model is built once at the origin, joined into one object, and copied where needed."""

    def __init__(self, study):
        self.study = study

    def build(self, make):
        before = set(bpy.data.objects)
        make()
        made = [o for o in bpy.data.objects if o not in before]
        lamps = [o for o in made if o.type == "LIGHT"]
        for lamp in lamps:
            bpy.data.objects.remove(lamp)
        made = [o for o in bpy.data.objects if o not in before]
        bpy.ops.object.select_all(action="DESELECT")
        for obj in made:
            obj.data = obj.data.copy()  # Shared meshes cannot have their transforms applied.
            obj.select_set(True)
        bpy.context.view_layer.objects.active = made[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(made) > 1:
            bpy.ops.object.join()
        model = bpy.context.view_layer.objects.active
        self.study.scene.parts = []
        self.study.scene.scene.collection.objects.unlink(model)
        return model

    def place(self, model, position, size=1.0, turn=0.0, seen=True):
        obj = model.copy()
        obj.location, obj.scale, obj.rotation_euler = position, (size,) * 3, (0, 0, turn)
        obj.visible_camera = seen  # Unseen copies still cast their shadows.
        self.study.scene.scene.collection.objects.link(obj)
        return obj


# Cottage colours to quieter ones: slate roofs and weathered plaster.
QUIET = {"b4533c": "5e6468", "a34834": "545a5f", "bd6043": "687074", "97412f": "4b5156", "6d2f24": "3a3f43",
         "e2d0a8": "b9ae92"}


def make_models(study):
    study.setup()
    models = Models(study)
    made = {}
    for i, seed in enumerate((3, 8, 12)):
        made["tree_a%d" % i] = models.build(lambda: study.tree(0, 0, 0.9, seed, True))
    for i, seed in enumerate((21, 23)):
        made["tree_b%d" % i] = models.build(lambda: study.tree(0, 0, 0.75, seed, False))

    rng = random.Random(9)
    for i in range(2):
        def rock(i=i):
            study.put(study.rock_mesh(i + 1, True), (0, 0, 0.2), (0.46, 0.43, 0.38), rng.uniform(0, 6.3))
            small = study.rock_mesh(i + 20, False)
            study.put(small, (0.3, -0.22, 0.07), (0.16, 0.15, 0.13), rng.uniform(0, 6.3))
            study.put(small, (-0.32, 0.18, 0.05), (0.12, 0.13, 0.1), rng.uniform(0, 6.3))
        made["rock%d" % i] = models.build(rock)

    def bush():
        study.bush(0, 0, 5)
        for center, radius in (((0.05, -0.05, 0.22), 0.2), ((-0.16, 0.1, 0.16), 0.15)):
            kit.leaves(study.scene, center, radius, int(900 * radius), 0.045, study.colors["leaf"][:3], rng)
    made["bush0"] = models.build(bush)

    for i in range(2):
        def wall():
            for row in range(3):
                for k in range(2):
                    at = -0.23 + k * 0.46 + (0.06 if row % 2 else -0.06)
                    study.block(b(at, 0.23, 0.14 + row * 0.28), (0.45, 0.45, 0.27))
                    study.block(b(at, -0.23, 0.14 + row * 0.28), (0.45, 0.45, 0.27))
            for k in range(3):
                study.block(b(rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0.9 + rng.uniform(0, 0.1)),
                            (0.4, 0.4, 0.2), rng.uniform(-0.3, 0.3))
        made["wall%d" % i] = models.build(wall)

    plain = kit.material

    def quiet(color, roughness=0.85, mottle=0.15, scale=7.0, glow=0.0):
        return plain(QUIET.get(color, color), roughness, mottle * 2.0, scale, glow * 0.6)

    kit.material = quiet
    made["house0"] = models.build(lambda: kit.house(study.scene, 6))
    kit.material = plain

    def arch():
        # Spans screen left to right, so that the whole of it sorts as one thing.
        for side in (-1.0, 1.0):
            x, y = side * 0.95 * ACROSS[0], side * 0.95 * ACROSS[1]
            for level in range(5):
                study.block(b(x, y, 0.2 + level * 0.36), (0.42, 0.42, 0.35), ravine.turn_of(*ACROSS))
            study.block(b(x, y, 2.02), (0.56, 0.54, 0.16), ravine.turn_of(*ACROSS))
        study.arch(0, 0, ACROSS[0], ACROSS[1], 0.95, 2.1, 0.36, 0.4)
        study.ivy(b(-0.6, 0.6, 2.3))
        study.ivy(b(0.5, -0.5, 2.7))
    made["arch0"] = models.build(arch)

    def altar():
        turn = ravine.turn_of(*ACROSS)
        study.block(b(0, 0, 0.12), (1.1, 0.66, 0.24), turn)
        study.block(b(0, 0, 0.42), (0.8, 0.45, 0.4), turn)
        study.block(b(0, 0, 0.69), (1.04, 0.6, 0.14), turn)
    made["altar0"] = models.build(altar)

    for i in range(2):
        def grave(i=i):
            turn = ravine.turn_of(1, 0)
            if i:
                study.block(b(0, 0, 0.45), (0.14, 0.13, 0.9), turn, tilt=0.07)
                study.block(b(0, 0, 0.62), (0.5, 0.13, 0.14), turn, tilt=0.07)
            else:
                study.block(b(0, 0, 0.3), (0.46, 0.15, 0.62), turn, tilt=-0.08)
                study.block(b(0, 0, 0.64), (0.32, 0.14, 0.14), turn, tilt=-0.08)
        made["grave%d" % i] = models.build(grave)

    made["lantern0"] = models.build(lambda: study.lantern(0, 0))
    made["fence0"] = models.build(lambda: study.fence((-0.5, 0.0), (0.5, 0.0)))
    made["fence1"] = models.build(lambda: study.fence((0.0, -0.5), (0.0, 0.5)))
    made["barrel0"] = models.build(lambda: study.barrel(0, 0))
    made.update(objects.build(study, models))
    return models, made


def prop_names(c, x, y):
    """Matches _build_objects in world/zone.gd."""
    return {"N": "tree_c%d" % ((x * 3 + y) % 4), "Q": "well0", "V": "tent0", "k": "fire0", "c": "crystal%d" % (x % 2),
            "K": "roots0", "C": "chest0", "j": "journal0", "i": "stone0",
            "T": "tree_a%d" % ((x + y * 2) % 3), "Y": "tree_b%d" % (x % 2), "R": "rock%d" % ((x + y) % 2), "B": "bush0",
            "W": "wall%d" % ((x + y) % 2), "H": "house0", "A": "arch0", "U": "altar0", "G": "grave%d" % (x // 2 % 2),
            "I": "lantern0", "F": "fence0", "f": "fence1", "O": "barrel0"}.get(c)


# --- ground ----------------------------------------------------------------

class Valley(ravine.Ravine):
    def land_mesh(self):
        cell = 0.11
        west, east, north, south = ground_bounds()
        columns, rows = int((east - west) / cell) + 1, int((south - north) / cell) + 1
        made, verts, levels, bare, faces, steep = {}, [], [], [], [], []

        def corner(i, j):
            if (i, j) not in made:
                u, v = west + i * cell, north + j * cell
                h = ravine.height(u, v)
                made[i, j] = len(verts)
                verts.append(b(u, v, h))
                levels.append(h)
                edge = ravine.path_distance(u, v) + 0.45 * noise.noise(Vector((u * 1.3, v * 1.3, 4.0)))
                patch = smooth(0.32, 0.55, noise.noise(Vector((u * 0.33, v * 0.33, 11.0))))
                bare.append(max(smooth(0.45, -0.1, edge), patch * 0.8))
            return made[i, j]

        for j in range(rows):
            for i in range(columns):
                if not on_picture(west + i * cell, north + j * cell, 160.0):
                    continue
                ids = (corner(i, j), corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j))
                faces.append(ids)
                heights = [levels[k] for k in ids]
                steep.append(max(heights) - min(heights) > 0.1 or max(heights) < -0.5)
        mesh = bpy.data.meshes.new("ground")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(self.paint("ground", self.colors["grass"], 0.6, attribute="bare", under=self.colors["dirt"]))
        mesh.materials.append(self.paint("cliff", ("34352f", "55564d", "75736a"), 1.1))
        for polygon, is_steep in zip(mesh.polygons, steep):
            polygon.material_index = 1 if is_steep else 0
            polygon.use_smooth = True
        mesh.attributes.new("bare", "FLOAT", "POINT").data.foreach_set("value", bare)
        self.put(mesh, (0, 0, 0))

    def water_sheet(self):
        wet = [river for n, river in enumerate(plan.RIVERS) if n not in plan.DRY]
        if not wet:
            return
        mat = self.water_material()
        cell, made = 0.14, {}
        west, _, north, _ = ground_bounds()
        bm = bmesh.new()

        def corner(i, j):
            if (i, j) not in made:
                u, v = west + i * cell, north + j * cell
                depth = min(wet, key=lambda river: ravine.polyline(river[0], u, v)[0] - river[1])[2]
                made[i, j] = bm.verts.new(b(u, v, -depth + 0.5))
            return made[i, j]

        _, east, _, south = ground_bounds()
        for j in range(int((south - north) / cell)):
            for i in range(int((east - west) / cell)):
                u, v = west + i * cell, north + j * cell
                if on_picture(u, v, 160.0) and min(zone_plan.distance(p, u, v) - w for p, w, _ in wet) < 0.6:
                    bm.faces.new((corner(i, j), corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j)))
        self.put(self.mesh(bm, mat, True), (0, 0, 0))

    def falls(self, x, y, wide):
        """A ledge across the river, which flows towards +y, with water pouring over it."""
        rng = self.rng
        top, bottom = -0.35, -1.0
        ledge = [self.crag_mesh(i + 60, False) for i in range(3)]
        for k in range(int(wide * 2 / 0.3) + 1):
            self.put(rng.choice(ledge), b(x - wide + k * 0.3, y - 0.25, top - 0.3), (0.3, 0.3, 0.26), rng.uniform(0, 6.3))
        water, white = bmesh.new(), bmesh.new()
        for bm, count, width in ((water, 46, 0.09), (white, 90, 0.024)):
            for _ in range(count):
                at, lean = x + rng.uniform(-wide, wide) * 0.85, rng.uniform(-0.06, 0.06)
                path = [b(at, y - 0.05, top), b(at + lean, y + 0.12, top - 0.18),
                        b(at + lean * 2, y + 0.22, (top + bottom) / 2), b(at + lean * 3, y + 0.34, bottom)]
                side = Vector((1.0, 0.0, 0.0))
                rows = [[bm.verts.new(p + side * s * width * rng.uniform(0.6, 1.3)) for s in (-1.0, 1.0)] for p in path]
                for first, second in zip(rows, rows[1:]):
                    bm.faces.new((first[0], first[1], second[1], second[0]))
        self.put(self.mesh(water, kit.material("5f8f92", roughness=0.15, mottle=0.2), True), (0, 0, 0))
        self.put(self.mesh(white, kit.material("e4efee", mottle=0.1, glow=0.15), True), (0, 0, 0))
        self.foam(x, y + 0.5, bottom + 0.04, wide * 1.1, 0.45, 420)

    def setts(self):
        rng = self.rng
        slabs = [self.slab_mesh(i, self.stones_light[i % 3]) for i in range(9)]
        pebbles = [self.rock_mesh(i + 80, False) for i in range(4)]
        bridges = plan.bridge_tiles()
        step = 0.34
        west, east, north, south = ground_bounds()
        for row in range(int((south - north) / step)):
            v = north + row * step
            for column in range(int((east - west) / step)):
                u = west + column * step + (row % 2) * step / 2
                d = ravine.path_distance(u, v)
                if d > 0.5 or ravine.water_distance(u, v) < 0.2 or not on_picture(u, v) or (math.floor(u), math.floor(v)) in bridges:
                    continue
                worn = noise.noise(Vector((u * 0.55, v * 0.55, 8.0)))
                if d < -0.18 and worn > -0.22:
                    s = step * rng.uniform(0.46, 0.6)
                    self.put(rng.choice(slabs), b(u + rng.uniform(-0.05, 0.05), v + rng.uniform(-0.05, 0.05)),
                             (s, s * rng.uniform(0.8, 1.0), rng.uniform(0.3, 0.55)), rng.uniform(0, 6.3))
                elif rng.random() < 0.55:
                    s = rng.uniform(0.025, 0.08)
                    self.put(rng.choice(pebbles), b(u + rng.uniform(-0.2, 0.2), v + rng.uniform(-0.2, 0.2)), (s, s, s * 0.6), rng.uniform(0, 6.3))

    def growth(self):
        rng = self.rng
        tufts = [self.clump(tone, 24, 0.19, 0.01) for tone in self.colors["blade"] for _ in range(2)]
        tall = [self.clump(self.colors["blade"][i], 20, 0.45, 0.012) for i in (1, 2)]
        dry = self.clump("8f7a45", 22, 0.3, 0.01)
        white = self.flower("dcd9c6")
        west, east, north, south = ground_bounds()
        area = PIECE[0] * PIECES[0] * PIECE[1] * PIECES[1] / 8192.0  # Square metres in the picture.

        def anywhere():
            while True:
                u, v = rng.uniform(west, east), rng.uniform(north, south)
                if on_picture(u, v):
                    return u, v

        for _ in range(int(area * 14)):
            u, v = anywhere()
            edge = ravine.water_distance(u, v)
            if (edge < 0.25 or math.floor(u) * 1000 + math.floor(v) in self.paved
                    or ravine.path_distance(u, v) < 0.3 * noise.noise(Vector((u, v, 9.0))) + 0.05):
                continue
            thick = noise.noise(Vector((u * 0.5, v * 0.5, 2.0)))
            if thick > -0.18 or rng.random() < 0.12:
                s = 0.65 + max(0.0, thick) * 1.1
                self.put(rng.choice(tufts), b(u, v), (s, s, s), rng.uniform(0, 6.3))
            if edge < 0.6 and rng.random() < 0.12:
                self.put(rng.choice(tall), b(u, v), turn=rng.uniform(0, 6.3))
            if rng.random() < 0.01:
                self.put(dry, b(u, v), turn=rng.uniform(0, 6.3))
        for _ in range(int(area / 19)):
            u, v = anywhere()
            for _ in range(rng.randint(6, 18)):
                fu, fv = u + rng.gauss(0, 0.32), v + rng.gauss(0, 0.32)
                if ravine.water_distance(fu, fv) > 0.3 and ravine.path_distance(fu, fv) > 0.25:
                    s = rng.uniform(0.4, 0.75)
                    self.put(white, b(fu, fv), (s, s, s), rng.uniform(0, 6.3))

    def chapel(self, cx, cy):
        """The broken floor of a ruined chapel, with rubble."""
        rng = self.rng
        floor = [self.slab_mesh(i + 30, self.stones_light[i % 3], 0.05) for i in range(5)]
        for i in range(-7, 8):
            for j in range(-6, 7):
                x, y = i * 0.45 + (j % 2) * 0.2 + rng.uniform(-0.08, 0.08), j * 0.45 + rng.uniform(-0.08, 0.08)
                if (x / 3.2) ** 4 + (y / 2.6) ** 4 > 1.0 + rng.uniform(-0.35, 0.2) or rng.random() < 0.07:
                    continue
                size = rng.uniform(0.22, 0.31)
                self.put(rng.choice(floor), b(cx + x, cy + y, rng.uniform(0.0, 0.02)), (size, size, 1.0), rng.uniform(0, 6.3))
        self.paved |= {x * 1000 + y for x in range(int(cx) - 2, int(cx) + 3) for y in range(int(cy) - 1, int(cy) + 3)}
        for _ in range(50):
            u, v = cx + rng.uniform(-4.0, 4.0), cy + rng.uniform(-3.2, 3.2)
            if abs(u - cx) > 2.2 or abs(v - cy) > 1.6:
                self.block(b(u, v, 0.06), (rng.uniform(0.1, 0.34), rng.uniform(0.1, 0.22), 0.12), rng.uniform(0, 3.1),
                           tilt=rng.uniform(-0.4, 0.4))

    def bridge(self, first, last, axis, kind):
        rng = self.rng
        along = (1.0, 0.0) if axis == "x" else (0.0, 1.0)
        side = (0.0, 1.0) if axis == "x" else (1.0, 0.0)
        cu, cv = (first[0] + last[0] + 1) / 2.0, (first[1] + last[1] + 1) / 2.0
        length = (last[0] - first[0] + 1) if axis == "x" else (last[1] - first[1] + 1)
        turn = ravine.turn_of(*along)

        def at(t, across, z):
            return b(cu + along[0] * t + side[0] * across, cv + along[1] * t + side[1] * across, z)

        if kind == "wood":
            for k in range(int(length / 0.22)):
                self.block(at(-length / 2 + 0.11 + k * 0.22, rng.uniform(-0.03, 0.03), 0.06),
                           (0.2, 2.0 + rng.uniform(-0.08, 0.08), 0.08), turn + rng.uniform(-0.03, 0.03), self.wood)
            for edge in (-1.0, 1.0):
                self.block(at(0, edge * 1.08, 0.5), (length, 0.09, 0.09), turn, self.wood)
                self.block(at(0, edge * 0.85, -0.12), (length, 0.14, 0.18), turn, self.wood)
                for k in range(int(length / 1.2) + 1):
                    t = -length / 2 + k * length / int(length / 1.2)
                    self.block(at(t, edge * 1.1, 0.26), (0.13, 0.13, 0.64), turn, self.wood)
            return
        slabs = [self.slab_mesh(i + 50, self.stones_light[i % 3], 0.07) for i in range(4)]
        for k in range(int(length / 0.25)):
            t = -length / 2 + 0.12 + k * 0.25
            for n in range(7):
                shift = -0.86 + n * 0.29 + (k % 2) * 0.07
                self.put(rng.choice(slabs), at(t, shift, 0.01), (0.165, 0.165, 0.8), rng.uniform(0, 6.3))
            for edge in (-1.0, 1.0):
                self.block(at(t, edge * 1.14, 0.14), (0.27, 0.26, 0.28), turn)
                if k % 5 == 0:
                    self.block(at(t, edge * 1.14, 0.38), (0.34, 0.34, 0.24), turn)
                if abs(t) > 1.25:  # Masonry down to the water, open under the arch.
                    for level in range(5):
                        self.block(at(t, edge * 1.14, -0.15 - level * 0.28), (0.27, 0.3, 0.28), turn)
        for edge in (-1.0, 1.0):
            self.arch(cu + side[0] * edge * 1.14, cv + side[1] * edge * 1.14, along[0], along[1], 1.2, -1.15, 0.36, 0.34)

    def gatehouse(self, x, y):
        """A keep beyond the northern corner, facing the camera."""
        dx, dy = ACROSS
        turn = ravine.turn_of(dx, dy)

        def at(along):
            return x + dx * along, y + dy * along

        self.wall(at(-4.2), at(-1.2), 8, True)
        self.wall(at(1.2), at(4.4), 8, True)
        for side in (-1.0, 1.0):
            px, py = at(side * 1.15)
            for level in range(10):
                self.block(b(px + 0.2, py + 0.2, 0.16 + level * 0.3), (0.85, 0.85, 0.29), turn)
            self.block(b(px + 0.2, py + 0.2, 3.2), (1.05, 1.05, 0.22), turn)
        self.arch(x + 0.3, y + 0.3, dx, dy, 0.65, 1.2, 0.3, 0.5)
        for k in range(-1, 2):
            self.block(b(x + dx * k * 0.36 + 0.1, y + dy * k * 0.36 + 0.1, 0.8), (0.34, 0.12, 1.55), turn, self.wood)
        self.block(b(x, y, 2.45), (1.5, 0.6, 0.8), turn)

    def wilds(self, models, made):
        """Trees, rocks and bushes beyond the edge of the map."""
        rng = self.rng
        kinds = ["tree_a0", "tree_a1", "tree_a2", "tree_a0", "tree_a1", "tree_b0", "tree_b1", "rock0", "rock1", "bush0", "bush0"]
        if plan.WOODS:
            kinds = ["tree_a0", "tree_a1", "tree_a2", "tree_c0", "tree_c0", "tree_c1", "tree_c2", "tree_c3", "tree_b0",
                     "rock0", "rock1", "bush0"]
        west, east, north, south = ground_bounds()
        y = north
        while y < south:
            x = west
            while x < east:
                gx, gy = x + rng.uniform(-0.7, 0.7), y + rng.uniform(-0.7, 0.7)
                front = gx > plan.WIDTH or gy > plan.HEIGHT
                clear = not inside(gx, gy, 2.5 if front else 0.6)
                keep = plan.KEEPS and -9.0 < gx + gy < 0.0 and abs(gx - gy) < 14.0
                if (on_picture(gx, gy, 200.0) and clear and not keep and ravine.water_distance(gx, gy) > 0.8
                        and ravine.path_distance(gx, gy) > 0.8 and rng.random() < 0.8):
                    models.place(made[rng.choice(kinds)], b(gx, gy), rng.uniform(0.85, 1.2), rng.uniform(-0.6, 0.6))
                x += 3.3
            y += 3.3


def ground(study, out):
    models, made = make_models(study)
    study.paved = set()
    for spot in plan.CHAPELS:
        study.chapel(*spot)
    study.land_mesh()
    study.cliffs()
    study.water_sheet()
    for (x, y), wide in plan.FALLS:
        study.falls(x, y, wide)
    study.mist()
    study.setts()
    study.growth()
    for spec in plan.BRIDGES:
        study.bridge(*spec)
    for spot in plan.KEEPS:
        study.gatehouse(*spot)

    # Shadows of the things that the game draws as sprites.
    for y, line in enumerate(LAYOUT):
        for x, c in enumerate(line):
            name = prop_names(c, x, y)
            # What can disappear during the game casts no baked shadow.
            if name and c not in "cK":
                models.place(made[name], b(x + 0.5, y + 0.5), seen=False)
    study.wilds(models, made)

    study.light()
    scene = study.scene
    camera = scene.camera
    home = camera.location.copy()
    r = scene.scene.render
    r.engine = "CYCLES"
    r.film_transparent = False
    scene.scene.cycles.samples = 32
    scene.scene.cycles.use_denoising = True
    r.use_persistent_data = True
    width, height = PIECE[0] + 2 * BLEED, PIECE[1] + 2 * BLEED
    pieces = [(i, j) for j in range(PIECES[1]) for i in range(PIECES[0])]
    wanted = sys.argv[sys.argv.index("--") + 4:]  # "i,j" to try a few pieces first.
    if wanted:
        pieces = [tuple(int(n) for n in piece.split(",")) for piece in wanted]
    progress = Progress("ground_" + plan.id, len(pieces))
    for i, j in pieces:
        sx = ORIGIN[0] + (i + 0.5) * PIECE[0]
        sy = ORIGIN[1] + (j + 0.5) * PIECE[1]
        gx, gy = (sx / 64.0 + sy / 32.0) / 2.0, (sy / 32.0 - sx / 64.0) / 2.0
        camera.location = home + b(gx, gy)
        scene.frame(width, height, (width / 2.0, height / 2.0))
        r.resolution_x, r.resolution_y = int(width * SCALE), int(height * SCALE)
        scene.render("%s/ground_%d_%d.png" % (out, i, j))
        progress.step()


# --- sprites ---------------------------------------------------------------

def gather_models(study, models):
    """Small things that can be picked up."""
    rng = random.Random(4)

    def paint(color, glow=0.0, roughness=0.7):
        return kit.material(color, roughness, 0.3, 30.0, glow)

    def part(a, c, ra, rc, mat):
        study.scene.add(kit.capsule_bm(a, c, ra, rc), mat)

    def spores():
        for x, y, size in ((-0.12, 0.02, 1.0), (0.1, -0.1, 1.25), (0.14, 0.14, 0.8), (-0.02, -0.18, 0.6)):
            part((x, y, 0), (x, y, 0.16 * size), 0.035 * size, 0.028 * size, paint("d9cbab"))
            bm = bmesh.new()
            kit._sphere(bm, Vector((x, y, 0.17 * size)), 0.11 * size, 3, (1.0, 1.0, 0.55))
            study.scene.add(bm, paint("d2733a", 0.25))
            for _ in range(6):
                a, d = rng.uniform(0, 6.3), rng.uniform(0.02, 0.08) * size
                p = (x + math.cos(a) * d, y + math.sin(a) * d, 0.17 * size + 0.052 * size)
                part(p, p, 0.012, 0.012, paint("ffe9b0", 0.6))

    def web():
        thread = paint("dfe6ea", 0.3)
        middle = Vector((0, 0, 0.28))
        across, up = Vector((0.707, 0.707, 0)), Vector((0, 0, 1))
        spokes = [middle + (across * math.cos(a) + up * math.sin(a)) * 0.32 for a in (math.tau * k / 8 for k in range(8))]
        for end in spokes:
            part(middle, end, 0.006, 0.006, thread)
        for ring in (0.33, 0.62, 0.9):
            points = [middle.lerp(end, ring) for end in spokes]
            for p, q in zip(points, points[1:] + points[:1]):
                part(p, q, 0.005, 0.005, thread)
        part(middle, middle + Vector((0.02, -0.02, 0.01)), 0.075, 0.06, paint("7fae3e", 0.8))

    def root():
        bark = paint("6b4c30")
        for x, y, z in ((-0.34, 0.1, 0), (-0.1, -0.32, 0), (0.34, -0.06, 0), (0.18, 0.3, 0)):
            knee = (x * 0.55, y * 0.55, 0.13)
            part((0, 0, 0.14), knee, 0.075, 0.055, bark)
            part(knee, (x, y, z), 0.055, 0.015, bark)
        part((0, 0, 0.1), (0, 0, 0.2), 0.12, 0.09, bark)
        part((0, -0.03, 0.27), (0, -0.03, 0.27), 0.06, 0.06, paint("9fe070", 2.0))

    def shard():
        steel = kit.material("d5dee6", 0.25, 0.1, 9.0, 0.25)
        part((-0.14, -0.05, 0.02), (0.02, 0.0, 0.2), 0.04, 0.06, steel)
        part((0.02, 0.0, 0.2), (0.1, 0.03, 0.42), 0.06, 0.004, steel)
        for x, y in ((0.18, -0.1), (-0.2, 0.14), (0.06, 0.2)):
            part((x, y, 0.02), (x + 0.05, y, 0.05), 0.03, 0.006, steel)
        for k in range(10):
            a = math.tau * k / 10
            p = (math.cos(a) * 0.26, math.sin(a) * 0.26, 0.04 + 0.03 * (k % 3))
            part(p, p, 0.012, 0.012, paint("ffe488", 3.0))

    def branch():
        wood = paint("8d6b48")
        part((-0.36, -0.1, 0.05), (0.05, 0.02, 0.07), 0.05, 0.045, wood)
        part((0.05, 0.02, 0.07), (0.38, 0.0, 0.05), 0.045, 0.022, wood)
        part((-0.08, -0.02, 0.07), (0.02, 0.2, 0.16), 0.032, 0.014, wood)
        for p in ((0.02, 0.22, 0.17), (0.39, 0.02, 0.07), (0.2, 0.06, 0.1)):
            kit.leaves(study.scene, p, 0.06, 40, 0.04, ("4f8a30", "7fae3e", "b0d860"), rng)

    return {name: models.build(make) for name, make in
            (("spores", spores), ("web", web), ("root", root), ("shard", shard), ("branch", branch))}


def props(study, out):
    models, made = make_models(study)
    made.update(gather_models(study, models))
    study.light()
    scene = study.scene
    r = scene.scene.render
    r.engine = "CYCLES"
    r.film_transparent = True
    scene.scene.cycles.samples = 48
    scene.scene.cycles.use_denoising = True
    # Name to width, height, and the row where the ground position lands.
    sizes = {**objects.SIZES, "tree": (380, 360, 312.0), "rock": (130, 110, 78.0), "bush": (110, 100, 76.0), "wall": (128, 152, 120.0),
             "house": (150, 224, 192.0), "arch": (220, 290, 250.0), "altar": (130, 120, 88.0), "grave": (80, 100, 78.0),
             "lantern": (110, 190, 166.0), "fence": (110, 100, 70.0), "barrel": (64, 90, 70.0),
             "spores": (80, 80, 68.0), "web": (80, 80, 68.0), "root": (80, 80, 68.0), "shard": (80, 80, 68.0),
             "branch": (80, 80, 68.0)}
    have = pathlib.Path(__file__).resolve().parents[2] / "assets/pilot/world"
    made = {name: model for name, model in made.items() if not (have / (name + ".png")).exists()}
    progress = Progress("props", len(made))
    for name, model in made.items():
        width, height, anchor = sizes[name.split("_")[0].rstrip("0123456789")]
        copy = models.place(model, Vector((0, 0, 0)))
        scene.frame(width, height, (width / 2.0, anchor))
        r.resolution_x, r.resolution_y = width, height
        scene.render("%s/%s.png" % (out, name))
        bpy.data.objects.remove(copy)
        progress.step()


def main():
    what, out = sys.argv[sys.argv.index("--") + 1:][:2]
    study = Valley("muted")
    study.paved = set()
    {"ground": ground, "props": props}[what](study, out)


main()
