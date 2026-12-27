"""Renders the test map in the detailed style: the ground in large pieces, and the things that
stand on it as separate sprites. The layout is read from world/prototype.gd.

    blender --background --factory-startup --python tools/art/map.py -- ground|props OUT_DIR
"""

import math
import pathlib
import random
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import landscape as land  # noqa: E402
import render as kit  # noqa: E402
from progress import Progress  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
LAYOUT = re.findall(r'^\t"(.+)",$', (ROOT / "world/prototype.gd").read_text().split("const LAYOUT")[1].split("\n]")[0], re.M)
MAP_W, MAP_H = len(LAYOUT[0]), len(LAYOUT)

# Screen area covered by ground pieces; must match world/prototype.gd.
ORIGIN = (-2880, -192)
PIECE = (1024, 800)
PIECES = (5, 3)
BLEED = 8  # Rendered past each edge and cut off, so that pieces join.

# The things on the map are flat ground; heights in the study do not apply.
land.height = lambda x, y: 0.0


def tile(gx, gy):
    """The layout character under a point in game ground metres. Forest outside the map."""
    x, y = math.floor(gx), math.floor(gy)
    return LAYOUT[y][x] if 0 <= x < MAP_W and 0 <= y < MAP_H else "T"


def is_path(c):
    return c in ",PSEtMLZ"


def share(gx, gy, test, radius):
    """How much of the surroundings passes the test, with a ragged outline."""
    gx += 0.16 * noise.noise(Vector((gx * 1.7, gy * 1.7, 0.0)))
    gy += 0.16 * noise.noise(Vector((gx * 1.7, gy * 1.7, 5.0)))
    offsets = (-radius, 0.0, radius)
    return sum(test(tile(gx + dx, gy + dy)) for dx in offsets for dy in offsets) / 9.0


def wetness(gx, gy):
    return share(gx, gy, lambda c: c == "~", 0.2)


def bridge_cells():
    def water(x, ys):
        return any(0 <= y < MAP_H and LAYOUT[y][x] == "~" for y in ys)

    return [(x, y) for y in range(MAP_H) for x in range(MAP_W)
            if is_path(LAYOUT[y][x]) and water(x, (y - 1, y - 2)) and water(x, (y + 1, y + 2))]


def screen(gx, gy):
    return (gx - gy) * 64.0, (gx + gy) * 32.0


def on_picture(gx, gy, margin=96.0):
    sx, sy = screen(gx, gy)
    return (ORIGIN[0] - margin < sx < ORIGIN[0] + PIECE[0] * PIECES[0] + margin
            and ORIGIN[1] - margin < sy < ORIGIN[1] + PIECE[1] * PIECES[1] + margin)


def b(gx, gy, z=0.0):
    """Game ground to Blender."""
    return Vector((gx, -gy, z))


# --- models ----------------------------------------------------------------

class Models:
    """Each model is built once at the origin, joined into one object, and copied where needed."""

    def __init__(self, study):
        self.study = study

    def build(self, make):
        before = set(bpy.data.objects)
        make()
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

    def block(self, position, size, turn=0.0, mat=None):
        """A worn stone block."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Diagonal((*size, 1.0)))
        bmesh.ops.bevel(bm, geom=bm.edges, offset=0.03, segments=2, affect="EDGES")
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
        for v in bm.verts:
            v.co += Vector((noise.noise(v.co * 4 + position), noise.noise(v.co * 4 - position),
                            noise.noise(v.co * 5 + position * 2))) * 0.03
        self.study.put(self.study.mesh(bm, mat or self.study.stone), position, turn=turn)


def make_models(study):
    colors = study.colors
    study.stone = study.paint("stone", colors["stone"], 1.4)
    study.moss = study.paint("moss", (colors["grass"][1], colors["moss"]), 3.0, 1.0)
    models = Models(study)
    made = {}

    for i, seed in enumerate((1, 3, 7)):
        made["tree_a%d" % i] = models.build(lambda: study.tree(0, 0, colors["leaf"], 0.74, seed))
    for i, seed in enumerate((2, 4)):
        made["tree_b%d" % i] = models.build(lambda: study.tree(0, 0, colors["blossom"], 0.7, seed))

    rng = random.Random(9)
    for i in range(2):
        def rock(i=i):
            big = study.rock_mesh(i + 1, True)
            study.put(big, (0, 0, 0.22), (0.44, 0.42, 0.38), rng.uniform(0, 6.3))
            small = study.rock_mesh(i + 20, False)
            study.put(small, (0.3, -0.22, 0.07), (0.16, 0.15, 0.13), rng.uniform(0, 6.3))
            study.put(small, (-0.32, 0.18, 0.05), (0.12, 0.13, 0.1), rng.uniform(0, 6.3))
        made["rock%d" % i] = models.build(rock)

    def bush():
        for center, radius in (((0, 0, 0.22), 0.3), ((0.22, -0.12, 0.15), 0.2), ((-0.2, 0.15, 0.17), 0.23)):
            kit.leaves(study.scene, center, radius, int(1500 * radius), 0.055, colors["leaf"], rng)
    made["bush0"] = models.build(bush)

    for i in range(2):
        def wall():
            models.block(Vector((0, 0, 0.36)), (0.86, 0.86, 0.72))
            for row in range(3):
                z = 0.13 + row * 0.25
                for k in range(3):
                    at = -0.33 + k * 0.33 + (0.04 if row % 2 else -0.03)
                    models.block(Vector((at, -0.42, z)), (0.31, 0.17, 0.235))
                    models.block(Vector((0.42, at, z)), (0.17, 0.31, 0.235))
            for x in (-0.25, 0.25):
                for y in (-0.25, 0.25):
                    models.block(Vector((x, y, 0.8 + rng.uniform(-0.06, 0.08))), (0.48, 0.48, 0.16))
            for _ in range(5):
                patch = study.rock_mesh(30, False).copy()
                patch.materials.clear()
                patch.materials.append(study.moss)
                study.put(patch, (rng.uniform(-0.35, 0.4), rng.uniform(-0.4, 0.35), 0.9), (0.13, 0.11, 0.04), rng.uniform(0, 6.3))
        made["wall%d" % i] = models.build(wall)

    # The cottage from the pilot set, with the same grain as everything else.
    plain = kit.material

    def grainy(color, roughness=0.85, mottle=0.15, scale=7.0, glow=0.0):
        mat = plain(color, roughness, mottle * 2.0, scale, glow)
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        if "Bump" not in nodes:
            fine = nodes.new("ShaderNodeTexNoise")
            fine.inputs["Scale"].default_value = 24.0
            fine.inputs["Detail"].default_value = 5.0
            links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], fine.inputs["Vector"])
            bump = nodes.new("ShaderNodeBump", )
            bump.name = "Bump"
            bump.inputs["Strength"].default_value = 0.8
            bump.inputs["Distance"].default_value = 0.05
            links.new(fine.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], nodes["Principled BSDF"].inputs["Normal"])
        return mat

    kit.material = grainy
    made["house0"] = models.build(lambda: kit.house(study.scene, 6))
    kit.material = plain
    return models, made


# --- ground ----------------------------------------------------------------

def ground(study, out):
    colors, rng = study.colors, study.rng
    models, made = make_models(study)

    step = 0.1
    west, east, north, south = -27.0, 54.0, -22.0, 59.0
    columns, rows = int((east - west) / step), int((south - north) / step)
    vertices, bare, faces = [], [], []
    for j in range(rows + 1):
        gy = north + j * step
        for i in range(columns + 1):
            gx = west + i * step
            near = -1.0 <= gx <= MAP_W + 1.0 and -1.0 <= gy <= MAP_H + 1.0
            wet = land.smooth(0.25, 0.75, wetness(gx, gy)) if near else 0.0
            lumps = 0.035 * noise.noise(Vector((gx * 0.9, gy * 0.9, 2.0))) * (1.0 - wet)
            vertices.append(b(gx, gy, lumps - 0.34 * wet))
            path = land.smooth(0.2, 0.8, share(gx, gy, is_path, 0.3)) if near else 0.0
            bare.append(max(path, land.smooth(0.0, 0.5, wet)))
    for j in range(rows):
        for i in range(columns):
            a = j * (columns + 1) + i
            faces.append((a, a + columns + 1, a + columns + 2, a + 1))
    mesh = bpy.data.meshes.new("ground")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(study.paint("ground", colors["grass"], 0.55, attribute="bare", under=colors["dirt"]))
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.attributes.new("bare", "FLOAT", "POINT").data.foreach_set("value", bare)
    study.put(mesh, (0, 0, 0))

    # Water lies under the whole map and shows where the ground dips.
    water = bpy.data.materials.new("water")
    water.use_nodes = True
    nodes, links = water.node_tree.nodes, water.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = kit.linear(colors["water"])
    shader.inputs["Roughness"].default_value = 0.08
    ripples = nodes.new("ShaderNodeTexNoise")
    ripples.inputs["Scale"].default_value = 3.0
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], ripples.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.inputs["Distance"].default_value = 0.12
    links.new(ripples.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(b(x, y, -0.13)) for x, y in ((west, north), (west, south), (east, south), (east, north))])
    study.put(study.mesh(bm, water), (0, 0, 0))

    # Planks where the path crosses the water.
    wood = study.paint("wood", colors["bark"], 9.0)
    for x, y in bridge_cells():
        for k in range(5):
            models.block(b(x + 0.1 + k * 0.2, y + 0.5, 0.0), (0.18, 1.04, 0.07), rng.uniform(-0.04, 0.04), wood)

    pebbles = [study.rock_mesh(i + 10, False) for i in range(4)]
    tufts = [study.clump(tone, 22, 0.13, 0.01) for tone in colors["blade"] for _ in range(2)]
    reeds = [study.clump(colors["blade"][1], 14, 0.45, 0.015) for _ in range(2)]
    broad = [study.clump(colors["leaf"][i], 10, 0.24, 0.06) for i in (1, 2)]
    petals = [study.flower(c) for c in (colors["blossom"][2], colors["blossom"][3], "d8b84a")]

    def anywhere():
        while True:
            gx, gy = rng.uniform(west, east), rng.uniform(north, south)
            if on_picture(gx, gy):
                return gx, gy

    area = PIECE[0] * PIECES[0] * PIECE[1] * PIECES[1] / 4096.0
    for _ in range(int(area * 13)):
        gx, gy = anywhere()
        path, wet = share(gx, gy, is_path, 0.45), wetness(gx, gy)
        if wet > 0.0:
            if wet < 0.45:
                s = rng.uniform(0.6, 1.0)
                if rng.random() < 0.35:
                    study.put(rng.choice(reeds), b(gx, gy, -0.08), (s, s, s), rng.uniform(0, 6.3))
                elif rng.random() < 0.3:
                    study.put(rng.choice(pebbles), b(gx, gy, -0.04), (s * 0.14, s * 0.12, s * 0.09), rng.uniform(0, 6.3))
            continue
        if path > 0.05:
            if path > 0.6 and rng.random() < 0.5 and noise.noise(Vector((gx * 0.6, gy * 0.6, 5.0))) > -0.1:
                s = rng.uniform(0.12, 0.22)
                study.put(rng.choice(pebbles), b(gx, gy, 0.0), (s, s * 0.8, 0.035), rng.uniform(0, 6.3))
            elif rng.random() < 0.35:
                s = rng.uniform(0.015, 0.05)
                study.put(rng.choice(pebbles), b(gx, gy, 0.0), (s, s, s * 0.6), rng.uniform(0, 6.3))
            continue
        thick = noise.noise(Vector((gx * 0.45, gy * 0.45, 2.0)))
        if thick > -0.05 or rng.random() < 0.12:
            s = 0.7 + max(0.0, thick)
            study.put(rng.choice(tufts), b(gx, gy, -0.01), (s, s, s), rng.uniform(0, 6.3))
        if rng.random() < 0.012:
            s = rng.uniform(0.7, 1.2)
            study.put(rng.choice(broad), b(gx, gy), (s, s, s), rng.uniform(0, 6.3))
    for _ in range(int(area / 14)):
        gx, gy = anywhere()
        kind = rng.choice(petals)
        for _ in range(rng.randint(4, 11)):
            fx, fy = gx + rng.gauss(0, 0.3), gy + rng.gauss(0, 0.3)
            if share(fx, fy, is_path, 0.45) == 0.0 and wetness(fx, fy) == 0.0:
                s = rng.uniform(0.6, 1.0)
                study.put(kind, b(fx, fy, -0.02), (s, s, s), rng.uniform(0, 6.3))

    # Shadows of the things that the game draws as sprites.
    for y, line in enumerate(LAYOUT):
        for x, c in enumerate(line):
            names = {"T": [tree_variant(x, y)], "R": ["rock%d" % ((x + y) % 2)], "B": ["bush0"],
                     "W": ["wall%d" % ((x + y) % 2)], "H": ["house0"]}.get(c)
            if names:
                models.place(made[names[0]], b(x + 0.5, y + 0.5), seen=False)

    # Forest beyond the edge. Kept further back where the crowns would lean over the map.
    trees = [made[name] for name in made if name.startswith("tree")]
    y = north
    while y < south:
        x = west
        while x < east:
            gx, gy = x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5)
            behind = gx < -0.6 or gy < -0.6
            front = gx > MAP_W + 2.8 or gy > MAP_H + 2.8
            beside = not (-0.6 <= gx <= MAP_W + 2.8 and -0.6 <= gy <= MAP_H + 2.8)
            if on_picture(gx, gy, 200.0) and beside and (behind or front):
                models.place(rng.choice(trees), b(gx, gy), rng.uniform(0.85, 1.15), rng.uniform(-0.5, 0.5))
            x += 1.5
        y += 1.5

    study.light("detailed")
    scene = study.scene
    camera = scene.camera
    home = camera.location.copy()
    r = scene.scene.render
    r.engine = "CYCLES"
    r.film_transparent = False
    scene.scene.cycles.samples = 28
    scene.scene.cycles.use_denoising = True
    r.use_persistent_data = True
    width, height = PIECE[0] + 2 * BLEED, PIECE[1] + 2 * BLEED
    progress = Progress("ground", PIECES[0] * PIECES[1])
    for j in range(PIECES[1]):
        for i in range(PIECES[0]):
            sx = ORIGIN[0] + (i + 0.5) * PIECE[0]
            sy = ORIGIN[1] + (j + 0.5) * PIECE[1]
            gx, gy = (sx / 64.0 + sy / 32.0) / 2.0, (sy / 32.0 - sx / 64.0) / 2.0
            camera.location = home + b(gx, gy)
            scene.frame(width, height, (width / 2.0, height / 2.0))
            r.resolution_x, r.resolution_y = width, height
            scene.render("%s/ground_%d_%d.png" % (out, i, j))
            progress.step()


def tree_variant(x, y):
    """Matches _build_objects in world/prototype.gd."""
    return "tree_a%d" % ((x + y * 2) % 3) if (x * 3 + y * 5) % 4 != 0 else "tree_b%d" % (x % 2)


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
    study.light("detailed")
    scene = study.scene
    r = scene.scene.render
    r.engine = "CYCLES"
    r.film_transparent = True
    scene.scene.cycles.samples = 48
    scene.scene.cycles.use_denoising = True
    # Name to width, height, and the row where the ground position lands.
    sizes = {"tree": (300, 340, 292.0), "rock": (130, 110, 78.0), "bush": (110, 100, 76.0), "wall": (128, 152, 120.0),
             "house": (150, 224, 192.0), "spores": (80, 80, 68.0), "web": (80, 80, 68.0), "root": (80, 80, 68.0),
             "shard": (80, 80, 68.0), "branch": (80, 80, 68.0)}
    progress = Progress("props", len(made))
    for name, model in made.items():
        width, height, anchor = sizes[name.rstrip("0123456789").removesuffix("_a").removesuffix("_b")]
        copy = models.place(model, Vector((0, 0, 0)))
        scene.frame(width, height, (width / 2.0, anchor))
        r.resolution_x, r.resolution_y = width, height
        scene.render("%s/%s.png" % (out, name))
        bpy.data.objects.remove(copy)
        progress.step()


def main():
    what, out = sys.argv[sys.argv.index("--") + 1:][:2]
    study = land.Study("detailed")
    {"ground": ground, "props": props}[what](study, out)


main()
