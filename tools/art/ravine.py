"""A second look study: a muted, painterly valley with cliffs, rivers, paved paths and ruins.
Not used by the game.

    blender --background --factory-startup --python tools/art/ravine.py -- OUT.png
    python3 tools/art/ravine_finish.py OUT.png FINISHED.png

Positions are (u, v): metres to the right of and up the screen along the ground.
The walkable land is all at height 0. Water and chasms are cut below it, so a flat
game map could use this as it is: whatever is lower is simply not walkable.
"""

import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import landscape as land  # noqa: E402
import render as kit  # noqa: E402

WIDTH, HEIGHT = 2560, 1440
RIGHT, AWAY = land.RIGHT, land.AWAY
UP = Vector((0.0, 0.0, 1.0))
smooth = land.smooth

land.PALETTES["muted"] = {
    "grass": ("3f4a2c", "68743c", "9a9c58"), "dirt": ("55432f", "80694a", "a8916a"),
    "stone": ("4d5050", "767771", "a5a294"), "moss": "68763a", "bark": ("2e2620", "62503f"),
    "leaf": ("46582a", "6d8434", "93a63e", "b7bf55"), "blade": ("55632f", "7d8a3c", "aaa95a"),
    "water": "275a62", "bump": 0.7, "grain": 2.2,
}

# Water courses and the chasm: points, half width, depth.
RIVERS = (
    (((0.0, 19.0), (1.6, 13.0), (0.6, 9.0), (3.2, 5.6), (3.4, 2.6), (5.8, 0.2), (6.6, -3.6), (4.6, -6.6), (6.4, -10.0), (5.0, -18.0)), 1.15, 1.5),
    (((17.0, 11.5), (12.0, 7.6), (9.0, 4.8), (7.2, 2.0), (5.8, 0.2)), 0.8, 1.3),
    (((-19.0, -0.5), (-13.0, 1.4), (-9.0, 0.6), (-6.4, 2.4)), 1.5, 2.6),
)
DRY = (2,)  # Indices of the rivers without water.
# Loose big stones: position and size.
BOULDERS = ((-12.5, 6.0, 0.8), (-11.8, 6.5, 0.45), (13.0, -2.0, 0.7), (-3.4, -12.8, 0.55), (15.0, 4.0, 0.9))
# Paths: points and half width.
PATHS = (
    (((-17.0, -8.5), (-10.0, -5.6), (-6.0, -6.4), (-1.6, -5.2), (0.6, -2.0), (-0.4, 1.6), (-2.6, 4.6), (-5.6, 6.6), (-7.0, 10.0), (-9.0, 16.0)), 0.95),
    (((-0.4, 1.6), (1.0, 3.2), (6.0, 6.4), (8.0, 9.4), (13.0, 11.6), (18.0, 14.0)), 0.95),
    (((12.0, -17.0), (11.6, -10.0), (9.2, -6.0), (9.4, -1.6), (11.4, 2.0), (10.4, 5.8), (7.8, 9.0)), 0.55),
    (((-6.0, -6.4), (-2.0, -9.2), (2.4, -10.6), (10.0, -9.4), (11.6, -10.0)), 0.55),
)


def polyline(points, u, v):
    """Distance to a line of points, and how far along it the closest place is."""
    best, along, walked = 1e9, 0.0, 0.0
    for (au, av), (bu, bv) in zip(points, points[1:]):
        du, dv = bu - au, bv - av
        length = math.hypot(du, dv)
        t = max(0.0, min(1.0, ((u - au) * du + (v - av) * dv) / (length * length)))
        d = math.hypot(u - au - du * t, v - av - dv * t)
        if d < best:
            best, along = d, walked + length * t
        walked += length
    return best, along


def ragged(u, v):
    return (u + 0.35 * noise.noise(Vector((u * 0.9, v * 0.9, 1.0))) + 0.12 * noise.noise(Vector((u * 3.0, v * 3.0, 2.0))),
            v + 0.35 * noise.noise(Vector((u * 0.9, v * 0.9, 6.0))) + 0.12 * noise.noise(Vector((u * 3.0, v * 3.0, 7.0))))


def water_distance(u, v):
    """Negative inside a river or the chasm."""
    return min(polyline(points, u, v)[0] - wide for points, wide, _ in RIVERS)


def path_distance(u, v):
    return min(polyline(points, u, v)[0] - wide for points, wide in PATHS)


def height(u, v):
    ru, rv = ragged(u, v)
    low = 0.0
    for points, wide, depth in RIVERS:
        d = polyline(points, ru, rv)[0] - wide
        low = min(low, -depth * smooth(0.3, -0.15, d))
    return low + 0.05 * noise.noise(Vector((u * 0.6, v * 0.6, 0.0)))


def at(u, v, z=0.0):
    return RIGHT * u + AWAY * v + Vector((0.0, 0.0, z))


def turn_of(du, dv):
    """Rotation about z that lays a model's x axis along a direction on the screen ground."""
    d = at(du, dv)
    return math.atan2(d.y, d.x)


class Ravine(land.Study):
    def setup(self):
        c = self.colors
        self.stone = self.paint("stone", c["stone"], 1.4)
        self.stones_light = [self.paint("paving%d" % i, tones, 2.5) for i, tones in enumerate(
            (("6a675c", "8d897a", "aaa592"), ("5f5a4c", "7f7965", "9d957c"), ("73736b", "918f83", "b0ab99")))]
        self.crag = self.paint("crag", ("4a4a44", "727068", "a19c8c"), 1.8)
        self.moss = self.paint("moss", (c["grass"][1], c["moss"]), 3.0, 1.0)
        self.wood = self.paint("wood", ("3f2e1f", "664c32", "8a6b47"), 5.0)
        self.bark = self.paint("bark", c["bark"], 6.0)
        self.iron = kit.material("2b2a28", roughness=0.5)

    # --- ground ------------------------------------------------------------

    def terrain(self):
        cell = 0.07
        us, vs = [-18.0 + i * cell for i in range(515)], [-19.0 + j * cell for j in range(544)]
        verts, levels, bare = [], [], []
        for v in vs:
            for u in us:
                h = height(u, v)
                levels.append(h)
                verts.append(at(u, v, h))
                edge = path_distance(u, v) + 0.45 * noise.noise(Vector((u * 1.3, v * 1.3, 4.0)))
                patch = smooth(0.32, 0.55, noise.noise(Vector((u * 0.33, v * 0.33, 11.0))))
                bare.append(max(smooth(0.45, -0.1, edge), patch * 0.8))
        wide = len(us)
        faces, steep = [], []
        for j in range(len(vs) - 1):
            for i in range(wide - 1):
                ids = (j * wide + i, j * wide + i + 1, (j + 1) * wide + i + 1, (j + 1) * wide + i)
                faces.append(ids)
                heights = [levels[k] for k in ids]
                steep.append(max(heights) - min(heights) > 0.07 or max(heights) < -0.5)
        mesh = bpy.data.meshes.new("ground")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(self.paint("ground", self.colors["grass"], 0.6, attribute="bare", under=self.colors["dirt"]))
        mesh.materials.append(self.paint("cliff", ("34352f", "55564d", "75736a"), 1.1))
        for polygon, is_steep in zip(mesh.polygons, steep):
            polygon.material_index = 1 if is_steep else 0
            polygon.use_smooth = True
        mesh.attributes.new("bare", "FLOAT", "POINT").data.foreach_set("value", bare)
        self.put(mesh, (0, 0, 0))

    def crag_mesh(self, seed, mossy):
        rng = random.Random(seed)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= rng.uniform(0.7, 1.3)
            v.co.z = max(-0.9, min(0.75, v.co.z * 1.4))
        bmesh.ops.bevel(bm, geom=bm.edges, offset=0.05, segments=1, affect="EDGES")
        mesh = self.mesh(bm, self.crag)
        if mossy:
            mesh.materials.append(self.moss)
            for polygon in mesh.polygons:
                if polygon.normal.z > 0.75:
                    polygon.material_index = 1
        return mesh

    def cliffs(self):
        """Stacked boulders along every edge of the water and the chasm."""
        rng = self.rng
        big = [self.crag_mesh(i, True) for i in range(7)]
        bare = [self.crag_mesh(i + 40, False) for i in range(5)]
        for points, wide, depth in RIVERS:
            for (au, av), (bu, bv) in zip(points, points[1:]):
                length = math.hypot(bu - au, bv - av)
                nu, nv = -(bv - av) / length, (bu - au) / length
                for k in range(int(length / 0.3)):
                    t = k * 0.3 / length
                    for side in (-1.0, 1.0):
                        u = au + (bu - au) * t + nu * side * (wide + 0.05)
                        v = av + (bv - av) * t + nv * side * (wide + 0.05)
                        ru, rv = ragged(u, v)
                        u, v = 2 * u - ru, 2 * v - rv
                        if path_distance(u, v) < 0.2 or water_distance(u, v) < -0.45:
                            continue
                        levels = max(1, int(depth / 0.55))
                        for level in range(levels + 1):
                            z = -depth * level / levels - 0.12
                            s = rng.uniform(0.22, 0.5) * (0.75 if level == 0 else 1.0)
                            into = level * 0.06
                            self.put(rng.choice(big if level < 2 else bare),
                                     at(u - nu * side * into + rng.uniform(-0.12, 0.12), v - nv * side * into + rng.uniform(-0.12, 0.12), z),
                                     (s, s * rng.uniform(0.7, 1.1), s * rng.uniform(0.9, 1.5)), rng.uniform(0, 6.3))
        # Stones standing in the water, each with a collar of foam.
        points, wide, depth = next((r for n, r in enumerate(RIVERS) if n not in DRY), ((), 0, 0))
        for i in range(46 if points else 0):
            (au, av), (bu, bv) = points[i % (len(points) - 1)], points[i % (len(points) - 1) + 1]
            t = rng.random()
            u, v = au + (bu - au) * t + rng.uniform(-0.75, 0.75), av + (bv - av) * t + rng.uniform(-0.5, 0.5)
            s = rng.uniform(0.1, 0.3)
            self.put(rng.choice(bare), at(u, v, -depth + 0.5), (s, s, s * 0.75), rng.uniform(0, 6.3))
            self.foam(u, v, -depth + 0.56, s * 1.5, s * 0.8, 70)
        for u, v, s in BOULDERS:
            self.put(rng.choice(big), at(u, v, s * 0.15), (s, s * 0.9, s * 0.75), rng.uniform(0, 6.3))

    def foam(self, u, v, z, ru, rv, count):
        rng = self.rng
        bm = bmesh.new()
        for _ in range(count):
            a, r = rng.uniform(0, math.tau), math.sqrt(rng.random())
            centre = at(u + math.cos(a) * ru * r, v + math.sin(a) * rv * r, z + rng.uniform(0.0, 0.04))
            s = rng.uniform(0.015, 0.045)
            turn = rng.uniform(0, math.tau)
            corners = [centre + Vector((math.cos(turn + k * math.tau / 3) * s, math.sin(turn + k * math.tau / 3) * s * 0.6, 0)) for k in range(3)]
            bm.faces.new([bm.verts.new(p) for p in corners])
        self.put(self.mesh(bm, kit.material("d6e6e4", mottle=0.08, glow=0.12)), (0, 0, 0))

    def water_material(self):
        mat = bpy.data.materials.new("water")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = kit.linear(self.colors["water"])
        shader.inputs["Roughness"].default_value = 0.1
        shader.inputs["Alpha"].default_value = 0.85
        ripples = nodes.new("ShaderNodeTexNoise")
        ripples.inputs["Scale"].default_value = 2.6
        ripples.inputs["Distortion"].default_value = 2.0
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], ripples.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.8
        bump.inputs["Distance"].default_value = 0.14
        links.new(ripples.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        return mat

    def water(self):
        mat = self.water_material()
        bm = bmesh.new()
        cell, made = 0.12, {}

        def corner(i, j):
            if (i, j) not in made:
                u, v = -18.0 + i * cell, -19.0 + j * cell
                depth = min(RIVERS[:2], key=lambda river: polyline(river[0], u, v)[0] - river[1])[2]
                made[i, j] = bm.verts.new(at(u, v, -depth + 0.5))
            return made[i, j]

        for j in range(int(38 / cell)):
            for i in range(int(36 / cell)):
                u, v = -18.0 + i * cell, -19.0 + j * cell
                if min(polyline(points, u, v)[0] - wide for points, wide, _ in RIVERS[:2]) < 0.6:
                    bm.faces.new((corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)))
        self.put(self.mesh(bm, mat, True), (0, 0, 0))

    def waterfall(self, u, v, wide, top, bottom):
        """White streaks falling from a ledge, seen from the front."""
        rng = self.rng
        ledge = [self.rock_mesh(i + 60, False) for i in range(3)]
        for k in range(int(wide * 2 / 0.3) + 1):
            x = u - wide + k * 0.3
            self.put(rng.choice(ledge), at(x, v + 0.25, top - 0.15), (0.3, 0.3, 0.24), rng.uniform(0, 6.3))
        water = bmesh.new()
        white = bmesh.new()
        for bm, count, width in ((water, 46, 0.085), (white, 90, 0.022)):
            for _ in range(count):
                x = u + rng.uniform(-wide, wide) * 0.85
                lean = rng.uniform(-0.06, 0.06)
                path = [at(x, v + 0.05, top), at(x + lean, v - 0.12, top - 0.18),
                        at(x + lean * 2, v - 0.22, (top + bottom) / 2), at(x + lean * 3, v - 0.34, bottom)]
                rows = [[bm.verts.new(p + RIGHT * s * width * rng.uniform(0.6, 1.3)) for s in (-1.0, 1.0)] for p in path]
                for a, b in zip(rows, rows[1:]):
                    bm.faces.new((a[0], a[1], b[1], b[0]))
        self.put(self.mesh(water, kit.material("5f8f92", roughness=0.15, mottle=0.2), True), (0, 0, 0))
        self.put(self.mesh(white, kit.material("e4efee", mottle=0.1, glow=0.15), True), (0, 0, 0))
        self.foam(u, v - 0.45, bottom + 0.04, wide * 1.15, 0.45, 420)

    def mist(self):
        """Haze lying in the chasm."""
        mat = bpy.data.materials.new("mist")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        out = nodes["Material Output"]
        clear = nodes.new("ShaderNodeBsdfTransparent")
        glow = nodes.new("ShaderNodeEmission")
        glow.inputs["Color"].default_value = kit.linear("93a7ac")
        blend = nodes.new("ShaderNodeMixShader")
        puffs = nodes.new("ShaderNodeTexNoise")
        puffs.inputs["Scale"].default_value = 0.8
        puffs.inputs["Detail"].default_value = 4.0
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], puffs.inputs["Vector"])
        amount = nodes.new("ShaderNodeMapRange")
        amount.inputs["From Min"].default_value, amount.inputs["From Max"].default_value = 0.4, 0.75
        amount.inputs["To Max"].default_value = 0.5
        links.new(puffs.outputs["Fac"], amount.inputs["Value"])
        links.new(amount.outputs["Result"], blend.inputs["Fac"])
        links.new(clear.outputs["BSDF"], blend.inputs[1])
        links.new(glow.outputs["Emission"], blend.inputs[2])
        links.new(blend.outputs["Shader"], out.inputs["Surface"])
        for index in DRY:
            points, wide, depth = RIVERS[index]
            for z in (-depth * 0.75, -depth * 0.55, -depth * 0.4):
                bm = bmesh.new()
                rows = []
                for k, (u, v) in enumerate(points):
                    (au, av), (bu, bv) = points[max(0, k - 1)], points[min(len(points) - 1, k + 1)]
                    length = math.hypot(bu - au, bv - av)
                    nu, nv = -(bv - av) / length, (bu - au) / length
                    rows.append([bm.verts.new(at(u + nu * s * (wide + 0.3), v + nv * s * (wide + 0.3), z)) for s in (-1.0, 1.0)])
                for a, b in zip(rows, rows[1:]):
                    bm.faces.new((a[0], a[1], b[1], b[0]))
                self.put(self.mesh(bm, mat), (0, 0, 0))

    # --- paving and plants -------------------------------------------------

    def slab_mesh(self, seed, mat, tall=0.07):
        rng = random.Random(seed)
        bm = bmesh.new()
        corners = []
        for k in range(6):
            a = math.tau * (k + rng.uniform(-0.25, 0.25)) / 6
            r = rng.uniform(0.8, 1.15)
            corners.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0.0)))
        top = bmesh.ops.extrude_face_region(bm, geom=[bm.faces.new(corners)])
        for v in [g for g in top["geom"] if isinstance(g, bmesh.types.BMVert)]:
            v.co.x, v.co.y, v.co.z = v.co.x * 0.86, v.co.y * 0.86, 1.0
        bmesh.ops.scale(bm, verts=bm.verts, vec=(1.0, 1.0, tall))
        return self.mesh(bm, mat)

    def paving(self):
        rng = self.rng
        slabs = [self.slab_mesh(i, self.stones_light[i % 3]) for i in range(9)]
        pebbles = [self.rock_mesh(i + 80, False) for i in range(4)]
        step = 0.34
        for row in range(int(36 / step)):
            v = -18.0 + row * step
            for column in range(int(36 / step)):
                u = -18.0 + column * step + (row % 2) * step / 2
                d = path_distance(u, v)
                if d > 0.5 or water_distance(u, v) < 0.15:
                    continue
                worn = noise.noise(Vector((u * 0.55, v * 0.55, 8.0)))
                if d < -0.18 and worn > -0.22:
                    s = step * rng.uniform(0.46, 0.6)
                    self.put(rng.choice(slabs), at(u + rng.uniform(-0.05, 0.05), v + rng.uniform(-0.05, 0.05), 0.0),
                             (s, s * rng.uniform(0.8, 1.0), rng.uniform(0.4, 0.8)), rng.uniform(0, 6.3))
                elif rng.random() < 0.55:
                    s = rng.uniform(0.025, 0.08)
                    self.put(rng.choice(pebbles), at(u + rng.uniform(-0.2, 0.2), v + rng.uniform(-0.2, 0.2)), (s, s, s * 0.6), rng.uniform(0, 6.3))

    def plants(self):
        rng = self.rng
        tufts = [self.clump(tone, 24, 0.19, 0.01) for tone in self.colors["blade"] for _ in range(2)]
        tall = [self.clump(self.colors["blade"][i], 20, 0.45, 0.012) for i in (1, 2)]
        dry = self.clump("8f7a45", 22, 0.3, 0.01)
        white = self.flower("dcd9c6")
        for _ in range(17000):
            u, v = rng.uniform(-15, 15), rng.uniform(-17, 17)
            if water_distance(u, v) < 0.2 or path_distance(u, v) < 0.3 * noise.noise(Vector((u, v, 9.0))) + 0.05:
                continue
            thick = noise.noise(Vector((u * 0.5, v * 0.5, 2.0)))
            if thick > -0.18 or rng.random() < 0.12:
                s = 0.65 + max(0.0, thick) * 1.1
                self.put(rng.choice(tufts), at(u, v), (s, s, s), rng.uniform(0, 6.3))
            edge = water_distance(u, v)
            if edge < 0.55 and rng.random() < 0.12:
                self.put(rng.choice(tall), at(u, v), turn=rng.uniform(0, 6.3))
            if rng.random() < 0.012:
                self.put(dry, at(u, v), turn=rng.uniform(0, 6.3))
        for _ in range(55):
            u, v = rng.uniform(-14, 14), rng.uniform(-16, 16)
            for _ in range(rng.randint(6, 18)):
                fu, fv = u + rng.gauss(0, 0.32), v + rng.gauss(0, 0.32)
                if water_distance(fu, fv) > 0.25 and path_distance(fu, fv) > 0.25:
                    s = rng.uniform(0.4, 0.75)
                    self.put(white, at(fu, fv), (s, s, s), rng.uniform(0, 6.3))

    def branch(self, start, direction, length, radius, depth, rng, tips):
        """A crooked limb that forks, ending in places for leaves."""
        points = [start]
        way = direction.normalized()
        for _ in range(3):
            way = (way + Vector((rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), rng.uniform(-0.15, 0.4)))).normalized()
            points.append(points[-1] + way * length / 3)
        for k in range(3):
            a = radius * (1.0 - 0.13 * k)
            yield kit.capsule_bm(points[k], points[k + 1], a, a - radius * 0.13)
        if depth == 0:
            tips.append(points[-1])
            return
        for fork in range(rng.randint(2, 3)):
            a = rng.uniform(0, math.tau)
            out = (way * 0.5 + Vector((math.cos(a), math.sin(a), rng.uniform(0.0, 0.7)))).normalized()
            yield from self.branch(points[3 - min(fork, 1)], out, length * rng.uniform(0.6, 0.8), radius * 0.55, depth - 1, rng, tips)

    def tree(self, u, v, size, seed, leafy=True):
        rng = random.Random(seed)
        base = at(u, v, -0.05)
        tips = []
        for bm in self.branch(Vector((0, 0, 0)), Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1.0)),
                              1.5, 0.22, 3 if leafy else 2, rng, tips):
            self.put(self.mesh(bm, self.bark, True), base, (size,) * 3)
        for k in range(5):
            a = math.tau * k / 5 + rng.uniform(-0.3, 0.3)
            root = kit.capsule_bm((0, 0, 0.4), (math.cos(a) * 0.7, math.sin(a) * 0.7, -0.04), 0.13, 0.02)
            self.put(self.mesh(root, self.bark, True), base, (size,) * 3)
        if not leafy:
            return
        tones = self.colors["leaf"]
        clumps = [bmesh.new() for _ in tones]
        for tip in tips:
            if rng.random() < 0.2:
                continue
            radius = rng.uniform(0.22, 0.42)
            for _ in range(int(520 * radius)):
                way = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
                p = base + (tip + Vector((way.x, way.y, way.z * 0.55)) * radius * rng.uniform(0.2, 1.1)) * size
                light = way.z * 0.7 + rng.uniform(-0.5, 0.5)
                bm = clumps[min(len(tones) - 1, max(0, int((light + 0.8) / 1.6 * len(tones))))]
                turn = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.7, 0.7), 3, "X")
                s = 0.055 * rng.uniform(0.7, 1.3)
                corners = ((-s, 0, 0), (0, -s * 0.55, 0), (s, 0, 0), (0, s * 0.55, 0))
                bm.faces.new([bm.verts.new(p + turn @ Vector(c)) for c in corners])
        for bm, tone in zip(clumps, tones):
            self.put(self.mesh(bm, kit.material(tone, mottle=0.12)), (0, 0, 0))

    def bush(self, u, v, seed):
        rng = random.Random(seed)
        tips = []
        for k in range(5):
            out = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.6, 1.4)))
            for bm in self.branch(Vector((0, 0, 0)), out, 0.45, 0.025, 1, rng, tips):
                self.put(self.mesh(bm, self.bark, True), at(u, v))

    # --- things built by people --------------------------------------------

    def block(self, position, size, turn=0.0, mat=None, tilt=0.0, wear=0.025):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Diagonal((*size, 1.0)))
        bmesh.ops.bevel(bm, geom=bm.edges, offset=min(size) * 0.1, segments=2, affect="EDGES")
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
        for v in bm.verts:
            v.co += Vector((noise.noise(v.co * 4 + position), noise.noise(v.co * 4 - position), noise.noise(v.co * 5 + position * 2))) * wear
        self.put(self.mesh(bm, mat or self.stone), position, turn=turn, tilt=tilt)

    def wall(self, a, b, courses, crenels=False, broken=0.0):
        """Coursed stone blocks from a to b."""
        rng = self.rng
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        du, dv = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        turn = turn_of(du, dv)
        count = int(length / 0.46)
        for course in range(courses):
            for k in range(count):
                t = (k + 0.5 + (0.5 if course % 2 else 0.0)) * 0.46
                if t > length or course > courses - 1 - int(broken * 3 * abs(noise.noise(Vector((t, a[0], 0.0))))):
                    continue
                self.block(at(a[0] + du * t, a[1] + dv * t, 0.14 + course * 0.28), (0.45, 0.42, 0.265), turn + rng.uniform(-0.03, 0.03))
        if crenels:
            for k in range(0, count, 2):
                t = (k + 0.5) * 0.46
                self.block(at(a[0] + du * t, a[1] + dv * t, courses * 0.28 + 0.2), (0.42, 0.48, 0.34), turn)
        for k in range(0, count + 1, 5):  # Buttresses.
            t = k * 0.46
            self.block(at(a[0] + du * t + dv * 0.3, a[1] + dv * t - du * 0.3, courses * 0.11), (0.38, 0.34, courses * 0.22), turn)

    def arch(self, u, v, du, dv, span, z, thick, deep):
        """A half ring of wedge stones across the direction (du, dv)."""
        turn = turn_of(du, dv)
        for k in range(13):
            a = math.pi * (k + 0.5) / 13
            x = math.cos(a) * span
            position = at(u + du * x, v + dv * x, z + math.sin(a) * span)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Diagonal((thick, deep, span * math.pi / 13 * 0.94, 1.0)))
            bmesh.ops.bevel(bm, geom=bm.edges, offset=0.025, segments=2, affect="EDGES")
            bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-a, 4, "Y"))
            self.put(self.mesh(bm, self.stone), position)

    def shrine(self, u, v):
        """A broken chapel: flagged floor, steps, an arched doorway and an altar."""
        rng = self.rng
        floor = [self.slab_mesh(i + 30, self.stones_light[i % 3], 0.1) for i in range(5)]
        for i in range(-6, 7):
            for j in range(-5, 6):
                x, y = i * 0.42 + (j % 2) * 0.2 + rng.uniform(-0.08, 0.08), j * 0.44 + rng.uniform(-0.08, 0.08)
                if (x / 2.7) ** 4 + (y / 2.3) ** 4 > 1.0 + rng.uniform(-0.35, 0.2) or rng.random() < 0.07:
                    continue
                size = rng.uniform(0.2, 0.3)
                self.put(rng.choice(floor), at(u + x, v + y, rng.uniform(0.0, 0.03)), (size, size, 1.0), rng.uniform(0, 6.3))
        for step in range(3):
            for k in range(-2, 3):
                self.block(at(u + 1.0 + k * 0.45, v - 2.5 - step * 0.3, 0.2 - step * 0.08), (0.43, 0.34, 0.14), turn_of(1, 0))
        for side in (-1.0, 1.0):
            for level in range(5):
                self.block(at(u + side * 0.95, v + 1.7, 0.2 + level * 0.36), (0.42, 0.42, 0.35), turn_of(1, 0))
            self.block(at(u + side * 0.95, v + 1.7, 2.02), (0.58, 0.56, 0.16), turn_of(1, 0))
        self.arch(u, v + 1.7, 1, 0, 0.95, 2.1, 0.36, 0.4)
        self.wall((u - 2.6, v + 2.0), (u - 1.4, v + 2.0), 5, broken=0.8)
        self.wall((u + 1.4, v + 2.0), (u + 2.6, v + 1.6), 4, broken=0.9)
        self.wall((u - 2.8, v + 1.6), (u - 2.8, v - 1.6), 3, broken=1.0)
        self.wall((u + 2.8, v + 1.2), (u + 2.8, v - 0.6), 2, broken=1.0)
        self.block(at(u, v + 0.3, 0.14), (1.3, 0.75, 0.24), turn_of(1, 0))
        self.block(at(u, v + 0.3, 0.46), (0.95, 0.5, 0.42), turn_of(1, 0))
        self.block(at(u, v + 0.3, 0.74), (1.2, 0.66, 0.14), turn_of(1, 0))
        for _ in range(60):
            self.block(at(u + rng.uniform(-3.6, 3.6), v + rng.uniform(-2.6, 2.8), 0.08),
                       (rng.uniform(0.1, 0.36), rng.uniform(0.1, 0.24), 0.14), rng.uniform(0, 3.1), tilt=rng.uniform(-0.4, 0.4))
        for place in ((u - 1.0, v + 1.7, 2.2), (u + 0.8, v + 1.7, 2.6), (u - 2.6, v + 1.9, 1.3), (u + 2.6, v + 1.6, 1.0)):
            self.ivy(at(*place))

    def ivy(self, top):
        rng = self.rng
        bm = bmesh.new()
        for strand in range(9):
            p = top + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(-0.05, 0.1)))
            for k in range(rng.randint(6, 16)):
                p = p + Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -0.07))
                for _ in range(3):
                    s = rng.uniform(0.035, 0.06)
                    c = p + Vector((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.03, 0.03))) - at(0.0, 0.18)
                    turn = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.uniform(0.4, 1.3), 3, "X")
                    bm.faces.new([bm.verts.new(c + turn @ Vector(q)) for q in ((-s, 0, 0), (0, -s * 0.6, 0), (s, 0, 0), (0, s * 0.6, 0))])
        self.put(self.mesh(bm, kit.material("4f6a2a", mottle=0.2)), (0, 0, 0))

    def keep(self, u, v):
        """The gate house at the far end."""
        self.wall((u - 3.4, v), (u - 1.0, v), 8, True)
        self.wall((u + 1.0, v), (u + 3.6, v), 8, True)
        for side in (-1.0, 1.0):
            for level in range(10):
                self.block(at(u + side * 1.1, v - 0.25, 0.16 + level * 0.3), (0.85, 0.85, 0.29), turn_of(1, 0))
            self.block(at(u + side * 1.1, v - 0.25, 3.2), (1.05, 1.05, 0.22), turn_of(1, 0))
        self.arch(u, v - 0.35, 1, 0, 0.62, 1.2, 0.3, 0.5)
        for k in range(-1, 2):
            self.block(at(u + k * 0.36, v - 0.1, 0.8), (0.34, 0.12, 1.55), turn_of(1, 0), self.wood)
        self.block(at(u, v, 2.45), (1.5, 0.6, 0.8), turn_of(1, 0))

    def stone_bridge(self):
        """Carries the path over the main river."""
        a, b = (1.0, 3.2), (6.0, 6.4)
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        du, dv = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        nu, nv = -dv, du
        turn = turn_of(du, dv)
        middle = 0.47
        cu, cv = a[0] + du * length * middle, a[1] + dv * length * middle
        slabs = [self.slab_mesh(i + 50, self.stones_light[i % 3], 0.1) for i in range(4)]
        rng = self.rng
        for k in range(int(length / 0.25)):
            t = k * 0.25
            rise = 0.22 * max(0.0, 1.0 - ((t - length * middle) / 2.2) ** 2)
            u, v = a[0] + du * t, a[1] + dv * t
            for across in (-0.72, -0.43, -0.14, 0.14, 0.43, 0.72):
                shift = across + (k % 2) * 0.07
                self.put(rng.choice(slabs), at(u + nu * shift, v + nv * shift, rise), (0.165, 0.165, 0.7), rng.uniform(0, 6.3))
            for side in (-1.0, 1.0):
                pu, pv = u + nu * side * 1.05, v + nv * side * 1.05
                self.block(at(pu, pv, rise + 0.16), (0.33, 0.26, 0.3), turn)
                if k % 5 == 0:
                    self.block(at(pu, pv, rise + 0.42), (0.34, 0.34, 0.26), turn)
                if abs(t - length * middle) > 1.25:  # Masonry down to the water, open under the arch.
                    for level in range(5):
                        self.block(at(pu, pv, rise - 0.15 - level * 0.28), (0.34, 0.3, 0.28), turn)
        for side in (-1.0, 1.0):
            self.arch(cu + nu * side * 1.05, cv + nv * side * 1.05, du, dv, 1.2, -1.15, 0.36, 0.34)

    def wooden_bridge(self, u, v, du, dv, length):
        size = math.hypot(du, dv)
        du, dv = du / size, dv / size
        nu, nv = -dv, du
        turn = turn_of(du, dv)
        rng = self.rng
        for k in range(int(length / 0.22)):
            t = -length / 2 + k * 0.22
            self.block(at(u + du * t, v + dv * t, 0.08), (0.2, 1.5 + rng.uniform(-0.08, 0.08), 0.08), turn + rng.uniform(-0.04, 0.04), self.wood)
        for side in (-1.0, 1.0):
            self.block(at(u + nu * side * 0.7, v + nv * side * 0.7, 0.62), (length, 0.09, 0.09), turn, self.wood)
            self.block(at(u + nu * side * 0.6, v + nv * side * 0.6, -0.1), (length, 0.14, 0.18), turn, self.wood)
            for k in range(5):
                t = -length / 2 + k * length / 4
                self.block(at(u + du * t + nu * side * 0.72, v + dv * t + nv * side * 0.72, 0.32), (0.13, 0.13, 0.72), turn, self.wood)

    def fence(self, *points):
        rng = self.rng
        for a, b in zip(points, points[1:]):
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            du, dv = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            count = max(1, int(length / 0.7))
            for k in range(count + 1):
                t = k * length / count
                self.block(at(a[0] + du * t, a[1] + dv * t, 0.3), (0.11, 0.11, 0.66), turn_of(du, dv) + rng.uniform(-0.2, 0.2), self.wood)
            for z in (0.26, 0.5):
                self.block(at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + rng.uniform(-0.03, 0.03)), (length, 0.06, 0.08), turn_of(du, dv), self.wood)

    def lantern(self, u, v):
        self.block(at(u, v, 0.1), (0.3, 0.3, 0.2), turn_of(1, 0))
        self.block(at(u, v, 1.0), (0.09, 0.09, 1.8), 0.0, self.iron, wear=0.004)
        self.block(at(u + 0.18, v, 1.88), (0.44, 0.05, 0.05), turn_of(1, 0), self.iron, wear=0.002)
        lamp = at(u + 0.36, v, 1.66)
        self.block(lamp, (0.17, 0.17, 0.24), 0.3, kit.material("ffb648", glow=4.0, mottle=0.05), wear=0.0)
        self.block(lamp + Vector((0, 0, 0.16)), (0.23, 0.23, 0.07), 0.3, self.iron, wear=0.002)
        light = bpy.data.lights.new("lamp", "POINT")
        light.color, light.energy, light.shadow_soft_size = (1.0, 0.62, 0.25), 22.0, 0.1
        obj = bpy.data.objects.new("lamp", light)
        obj.location = lamp + at(0.0, -0.2)
        self.scene.scene.collection.objects.link(obj)

    def barrel(self, u, v):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.24, radius2=0.24, depth=0.56)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.3], cuts=3)
        for vert in bm.verts:
            swell = 1.0 + 0.16 * (1.0 - (vert.co.z / 0.28) ** 2)
            vert.co.x, vert.co.y = vert.co.x * swell, vert.co.y * swell
        self.put(self.mesh(bm, self.wood), at(u, v, 0.28))
        for z in (0.12, 0.44):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=18, radius1=0.272, radius2=0.272, depth=0.055)
            self.put(self.mesh(bm, self.iron), at(u, v, z))

    def grave(self, u, v, cross=False):
        rng = self.rng
        tilt, turn = rng.uniform(-0.14, 0.14), turn_of(1, 0) + rng.uniform(-0.2, 0.2)
        if cross:
            self.block(at(u, v, 0.45), (0.14, 0.13, 0.9), turn, tilt=tilt)
            self.block(at(u, v, 0.62), (0.5, 0.13, 0.14), turn, tilt=tilt)
        else:
            self.block(at(u, v, 0.3), (0.42, 0.14, 0.62), turn, tilt=tilt)
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.21, radius2=0.21, depth=0.13)
            bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 4, "X"))
            self.put(self.mesh(bm, self.stone), at(u, v, 0.6), turn=turn, tilt=tilt)
        for k in range(3):
            self.block(at(u + rng.uniform(-0.1, 0.1), v - 0.35 - k * 0.28, 0.0), (0.4, 0.26, 0.09), turn)

    def light(self):
        """A soft, slightly hazy day."""
        scene = self.scene.scene
        key, fill = bpy.data.objects["key"], bpy.data.objects["rim"]
        key.rotation_euler = (-0.7 * RIGHT + 0.1 * -AWAY + 0.75 * UP).normalized().to_track_quat("Z", "Y").to_euler()
        key.data.color, key.data.energy, key.data.angle = (1.0, 0.87, 0.64), 5.4, math.radians(9)
        fill.data.color, fill.data.energy = (0.66, 0.76, 0.9), 1.4
        sky = scene.world.node_tree.nodes["Background"]
        sky.inputs["Color"].default_value = (0.55, 0.62, 0.7, 1.0)
        sky.inputs["Strength"].default_value = 0.95


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    study = Ravine("muted")
    study.setup()
    study.terrain()
    study.cliffs()
    study.water()
    study.waterfall(1.5, 11.6, 1.1, 0.0, -1.0)
    study.waterfall(6.3, -2.2, 1.0, -0.45, -1.0)
    study.waterfall(9.2, 4.9, 0.7, 0.0, -0.8)
    study.waterfall(5.4, -12.6, 0.9, -0.35, -1.0)
    study.mist()
    study.paving()
    study.plants()

    study.shrine(-3.9, -0.6)
    study.stone_bridge()
    study.wooden_bridge(10.5, 5.6, -0.3, 1.0, 2.0)
    study.wooden_bridge(5.6, -10.1, 1.0, 0.12, 4.2)
    study.keep(-1.6, 13.4)
    study.wall((-13.6, 8.4), (-8.4, 10.8), 5, True)
    study.wall((-13.6, 8.4), (-13.0, 4.6), 3, broken=1.0)
    study.fence((2.2, -0.8), (3.0, -2.6), (3.4, -4.4))
    study.fence((-9.4, -10.6), (-5.2, -9.4), (-4.4, -7.6))
    study.fence((8.0, 1.8), (8.4, -0.6))
    study.fence((12.0, -3.6), (13.6, -1.4))
    study.fence((-12.0, -10.4), (-10.0, -9.8))
    for u, v in ((-0.9, -3.8), (10.2, -8.0), (5.0, 7.4)):
        study.lantern(u, v)
    for u, v in ((-11.4, 7.8), (-10.8, 7.6), (9.6, 11.6), (1.6, -1.4), (2.1, -1.2)):
        study.barrel(u, v)
    for i, (u, v) in enumerate(((-13.0, -10.6), (-11.8, -11.4), (-10.6, -10.9), (-12.4, -12.6), (-11.0, -12.8), (-9.4, -12.0), (-13.4, -13.0))):
        study.grave(u, v, i % 3 == 2)

    for u, v, size, seed, leafy in ((-12.6, -3.6, 1.05, 3, True), (1.8, -5.4, 1.15, 8, True), (8.6, -13.0, 1.0, 4, True),
                                    (9.0, 0.4, 0.95, 12, True), (12.6, 9.0, 0.9, 6, True), (-8.0, -13.6, 0.8, 9, True),
                                    (13.4, -9.6, 0.9, 15, True), (-10.6, -8.0, 0.75, 21, False), (-9.4, 5.6, 0.6, 22, False),
                                    (12.6, -13.4, 0.8, 23, False), (-12.8, 12.4, 0.9, 24, True)):
        study.tree(u, v, size, seed, leafy)
    rng = random.Random(31)
    placed = 0
    while placed < 34:
        u, v = rng.uniform(-14, 14), rng.uniform(-16, 16)
        if water_distance(u, v) > 0.5 and path_distance(u, v) > 0.6:
            study.bush(u, v, placed)
            placed += 1
    study.light()

    scene = study.scene
    scene.frame(WIDTH, HEIGHT, (WIDTH / 2.0, HEIGHT / 2.0))
    r = scene.scene.render
    r.resolution_x, r.resolution_y = WIDTH, HEIGHT
    r.engine = "CYCLES"
    r.film_transparent = False
    scene.scene.cycles.samples = 40
    scene.scene.cycles.use_denoising = True
    scene.render(out)


if __name__ == "__main__":
    main()
