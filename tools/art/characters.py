"""Builds the characters in code and renders them to sprites, in the detailed style of the map.

    blender --background --factory-startup --python tools/art/characters.py -- WHAT OUT_DIR

WHAT is hero, wolf, npc, or sample (a few frames of each, to check the look).
tools/art/build.sh runs all of them and assembles the sheets.

Models are built facing +x in their own space and then turned, so that the grain of
a surface turns with the character and does not crawl over it between frames.
Coordinates are x forward, y to the character's right, z up, in metres, as in the game.
"""

import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import render as kit  # noqa: E402
from progress import Progress  # noqa: E402

FRAME = kit.FRAME
ANCHOR = kit.ANCHOR
SAMPLES = 24
# How large people and animals are drawn against the metres of the game.
SIZE = 0.75

HERO = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "heavy": 6, "skill": 6, "interact": 4, "dodge": 5, "hit": 3, "death": 6}
WOLF = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "hit": 3, "death": 6}
NPCS = ("edward", "mira", "bran", "lina", "tom")


# --- surfaces --------------------------------------------------------------

_materials = {}


def surface(color, kind="cloth", glow=0.0):
    """Uneven colour with fine grain and bumps, as on the ground and the stones of the map."""
    key = (color, kind, glow)
    if key in _materials:
        return _materials[key]
    # tone spread, patch size, grain size, bump, roughness, metallic
    spread, patch, grain, bump, rough, metal = {
        "cloth": (0.28, 7.0, 45.0, 0.55, 0.92, 0.0),
        "leather": (0.34, 11.0, 34.0, 0.8, 0.55, 0.0),
        "metal": (0.3, 9.0, 30.0, 0.25, 0.34, 0.85),
        "wood": (0.34, 14.0, 40.0, 0.7, 0.7, 0.0),
        "skin": (0.08, 9.0, 40.0, 0.2, 0.65, 0.0),
        "hair": (0.38, 22.0, 55.0, 0.6, 0.6, 0.0),
        "fur": (0.36, 9.0, 40.0, 0.7, 0.8, 0.0),
    }[kind]
    mat = bpy.data.materials.new(color)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Specular IOR Level"].default_value = 0.3
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(scale, detail):
        node = nodes.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        links.new(where, node.inputs["Vector"])
        return node.outputs["Fac"]

    def ramp(source, low, high, first, second):
        node = nodes.new("ShaderNodeValToRGB")
        elements = node.color_ramp.elements
        elements[0].position, elements[1].position = low, high
        elements[0].color, elements[1].color = first, second
        links.new(source, node.inputs["Fac"])
        return node.outputs["Color"]

    broad = ramp(noise(patch, 3.0), 0.35, 0.66, kit.linear(color, 1.0 - spread), kit.linear(color, 1.0 + spread * 0.7))
    speckle = ramp(noise(grain, 4.0), 0.36, 0.64, (0.45, 0.45, 0.45, 1.0), (1.0, 1.0, 1.0, 1.0))
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 0.6 if kind != "skin" else 0.15
    links.new(broad, mix.inputs[6])
    links.new(speckle, mix.inputs[7])
    links.new(mix.outputs[2], shader.inputs["Base Color"])
    relief = nodes.new("ShaderNodeBump")
    relief.inputs["Strength"].default_value = bump
    relief.inputs["Distance"].default_value = 0.025
    links.new(noise(grain * 0.6, 5.0), relief.inputs["Height"])
    links.new(relief.outputs["Normal"], shader.inputs["Normal"])
    if glow > 0.0:
        shader.inputs["Emission Color"].default_value = kit.linear(color)
        shader.inputs["Emission Strength"].default_value = glow
    _materials[key] = mat
    return mat


# --- shapes ----------------------------------------------------------------

def at(p):
    return Vector((p[0], -p[1], p[2]))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class Figure:
    """One pose of one character. `tip` bends every point, to lay a falling body down."""

    def __init__(self, scene, yaw, tip=None, size=SIZE):
        self.size = size
        self.scene = scene
        self.yaw = yaw
        self.tip = tip or (lambda v: v)
        self.groups = {}

    def point(self, p):
        return at(self.tip(p))

    def _add(self, bm, mat, smooth=True):
        obj = self.scene.add(bm, mat, smooth)
        obj.rotation_euler.z = -self.yaw
        obj.scale = (self.size,) * 3
        return obj

    def limb(self, group, mat, a, b, ra, rb):
        """Capsules of one group melt into one surface."""
        self.groups.setdefault(group, (mat, []))[1].append((self.point(a), self.point(b), ra, rb))

    def solid(self, mat, a, b, ra, rb, smooth=True):
        self._add(kit.capsule_bm(self.point(a), self.point(b), ra, rb), mat, smooth)

    def flush(self, voxel=0.014):
        for mat, capsules in self.groups.values():
            joined = bmesh.new()
            for a, b, ra, rb in capsules:
                piece = kit.capsule_bm(a, b, ra, rb)
                mesh = bpy.data.meshes.new("piece")
                piece.to_mesh(mesh)
                piece.free()
                joined.from_mesh(mesh)
                bpy.data.meshes.remove(mesh)
            obj = self._add(joined, mat)
            remesh = obj.modifiers.new("remesh", "REMESH")
            remesh.mode = "VOXEL"
            remesh.voxel_size = voxel
            remesh.use_smooth_shade = True
            smooth = obj.modifiers.new("smooth", "SMOOTH")
            smooth.iterations = 2
            smooth.factor = 0.5
        self.groups = {}

    def skirt(self, mat, rings, folds=9, depth=0.14, ragged=0.0, arc=(0.0, 1.0), sides=48):
        """Cloth around the body. Each ring is (centre, half depth, half width); folds grow downwards."""
        bm = bmesh.new()
        rows = []
        for r, (centre, rx, ry) in enumerate(rings):
            down = r / (len(rings) - 1.0)
            row = []
            for k in range(sides + 1):
                a = math.tau * (arc[0] + (arc[1] - arc[0]) * k / sides)
                wave = 1.0 + depth * down * math.sin(a * folds)
                drop = ragged * (0.5 + 0.5 * math.sin(a * 17.0)) if r == len(rings) - 1 else 0.0
                row.append(bm.verts.new(self.point((centre[0] + math.cos(a) * rx * wave,
                                                    centre[1] + math.sin(a) * ry * wave, centre[2] - drop))))
            rows.append(row)
        for upper, lower in zip(rows, rows[1:]):
            for k in range(sides):
                bm.faces.new((upper[k], upper[k + 1], lower[k + 1], lower[k]))
        self._add(bm, mat)

    def drape(self, mat, rows, folds=3.0, depth=0.05, ragged=0.07):
        """A hanging cloth such as a cloak. Each row is (left point, right point)."""
        across = 20
        bm = bmesh.new()
        made = []
        steps = []
        for (l0, r0), (l1, r1) in zip(rows, rows[1:]):
            steps += [(mix(l0, l1, i / 5.0), mix(r0, r1, i / 5.0)) for i in range(5)]
        steps.append(rows[-1])
        for j, (left, right) in enumerate(steps):
            down = j / (len(steps) - 1.0)
            row = []
            for k in range(across + 1):
                f = k / across
                p = mix(left, right, f)
                wave = depth * (0.25 + down) * math.sin(f * math.tau * folds + down * 1.5)
                drop = ragged * (0.5 + 0.5 * math.sin(f * 31.0)) if j == len(steps) - 1 else 0.0
                row.append(bm.verts.new(self.point((p[0] + wave, p[1], p[2] - drop))))
            made.append(row)
        for upper, lower in zip(made, made[1:]):
            for k in range(across):
                bm.faces.new((upper[k], upper[k + 1], lower[k + 1], lower[k]))
        self._add(bm, mat)

    def shell(self, mat, centre, rx, ry, rz, cut=-0.2, smooth=True):
        """The upper part of a ball: shoulder plates, caps, hoods."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context="VERTS")
        c = self.point(centre)
        up = (self.point(add(centre, (0, 0, 0.1))) - c).normalized()
        turn = up.to_track_quat("Z", "Y").to_matrix()
        for v in bm.verts:
            v.co = c + turn @ Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
        self._add(bm, mat, smooth)

    def blade(self, mat, path):
        """A flat blade with a ridge. Path entries are (point, half width, half thickness, across)."""
        bm = bmesh.new()
        rows = []
        for centre, width, thick, side in path:
            face = (-side[1], side[0], 0.0)
            corners = (tuple(side[i] * width for i in range(3)), (0, 0, thick),
                       tuple(-side[i] * width for i in range(3)), (0, 0, -thick))
            if abs(face[0]) + abs(face[1]) < 1e-6:
                corners = ((width, 0, 0), (0, thick, 0), (-width, 0, 0), (0, -thick, 0))
            rows.append([bm.verts.new(self.point(add(centre, c))) for c in corners])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        self._add(bm, mat, False)

    def strands(self, mat, a, b, ra, rb, count, length, flow, seed, width=0.009, lift=0.35, where=None):
        """Hair or fur over a capsule, rooted in the same places on every frame."""
        rng = random.Random(seed)
        a, b, flow = self.point(a), self.point(b), at(flow).normalized()
        axis = b - a
        axis_n = axis.normalized() if axis.length > 1e-4 else Vector((1, 0, 0))
        side = axis_n.orthogonal().normalized()
        other = axis_n.cross(side)
        bm = bmesh.new()
        for _ in range(count):
            t, angle = rng.uniform(-0.15, 1.15), rng.uniform(0, math.tau)
            radial = side * math.cos(angle) + other * math.sin(angle)
            out = (radial + axis_n * (min(0.0, t) + max(0.0, t - 1.0)) * 4.0).normalized()
            s = min(1.0, max(0.0, t))
            root = a + axis * s + out * (ra + (rb - ra) * s) * 0.93
            long = length * rng.uniform(0.6, 1.4)
            if where and not where(out):
                continue
            along = (flow - out * flow.dot(out))
            along = along.normalized() if along.length > 1e-4 else flow
            end = root + (along + out * lift * rng.uniform(0.4, 1.6)).normalized() * long
            across = out.cross(along).normalized() * width
            bm.faces.new([bm.verts.new(p) for p in (root - across, root + across, end)])
        self._add(bm, mat, False)


# --- people ----------------------------------------------------------------

SKIN = "c4916f"

LOOKS = {
    "hero": {"tunic": "2f6673", "trousers": "3f3830", "cloak": "8e2f27", "hair": "4a2f1c", "height": 1.0},
    "edward": {"tunic": "666f82", "trousers": "3a3a44", "cloak": "3c3f5c", "hair": "d8d5cc", "height": 0.95},
    "mira": {"tunic": "5c7a45", "trousers": "4a3b32", "cloak": "70446f", "hair": "93371f", "height": 0.93},
    "bran": {"tunic": "5a4a40", "trousers": "33302e", "cloak": "3f3530", "hair": "1f1814", "height": 1.04},
    "lina": {"tunic": "9a6d34", "trousers": "4e3b2c", "cloak": "6e4b2c", "hair": "b98f42", "height": 0.95},
    "tom": {"tunic": "55683c", "trousers": "463a2a", "cloak": "3d4a2c", "hair": "5a3d22", "height": 1.0},
}


def pose(i, frames, anim):
    """The timing matches tools/make_placeholders.gd, so attack timing stays the same."""
    t = i / frames
    end = i / max(1.0, frames - 1)
    p = {
        "stride": {"walk": 0.22, "run": 0.4}.get(anim, 0.0) * math.sin(math.tau * t),
        "bob": {"idle": 0.01, "walk": 0.02, "run": 0.045}.get(anim, 0.0) * math.sin(math.tau * t * (1.0 if anim == "idle" else 2.0)),
        "lean": {"run": 0.17, "walk": 0.05}.get(anim, 0.0),
        "crouch": 0.0, "swing": 0.55, "lift": 0.0, "fall": end if anim == "death" else 0.0,
    }
    p["off"] = (0.08 - p["stride"] * 0.8, -0.31, 0.86)
    if anim == "attack":
        p["swing"], p["lift"] = [1.7, 2.1, 0.7, -0.7, -1.1, -0.4][i], [0.25, 0.4, 0.2, 0.05, 0.0, 0.0][i]
        p["lean"] = [-0.06, -0.1, 0.16, 0.2, 0.14, 0.05][i]
    elif anim == "heavy":
        p["swing"], p["lift"] = [2.2, 2.8, 0.9, -1.2, -1.7, -0.8][i], [0.5, 0.75, 0.3, 0.0, 0.0, 0.0][i]
        p["lean"] = [-0.1, -0.18, 0.22, 0.3, 0.2, 0.08][i]
    elif anim == "interact":
        p["off"] = ([0.3, 0.55, 0.55, 0.3][i], -0.2, [0.95, 0.88, 0.88, 0.95][i])
        p["lean"] = [0.06, 0.18, 0.18, 0.06][i]
    elif anim == "skill":
        p["off"] = ([0.05, -0.05, 0.6, 0.62, 0.45, 0.25][i], -0.24, [1.1, 1.28, 1.3, 1.3, 1.18, 1.0][i])
        p["lean"] = [-0.05, -0.1, 0.12, 0.14, 0.08, 0.02][i]
    elif anim == "dodge":
        p["crouch"] = math.sin(math.pi * (0.15 + 0.7 * end)) * 0.42
        p["lean"], p["stride"], p["swing"] = 0.45, 0.38, 2.4
    elif anim == "hit":
        p["lean"], p["crouch"] = [-0.24, -0.18, -0.08][i], 0.06
    return p


def falling(fall):
    if fall == 0.0:
        return None
    angle = fall * fall * 1.45

    def tip(v):
        return (v[0] * math.cos(angle) - v[2] * math.sin(angle) + 0.75 * fall * fall, v[1],
                max(0.07, v[0] * math.sin(angle) + v[2] * math.cos(angle)))
    return tip


def person(scene, yaw, i, frames, anim, who="hero", size=SIZE):
    look = LOOKS[who]
    p = pose(i, frames, anim)
    f = Figure(scene, yaw, falling(p["fall"]), size)
    stride, bob, lean, crouch = p["stride"], p["bob"], p["lean"], p["crouch"]
    tall = look["height"]
    broad = 1.16 if who == "bran" else (0.9 if who in ("mira", "lina") else 1.0)

    tunic, cloak = surface(look["tunic"]), surface(look["cloak"])
    trousers, hair = surface(look["trousers"]), surface(look["hair"], "hair")
    skin = surface(SKIN, "skin")
    leather, dark = surface("6f482c", "leather"), surface("3b271a", "leather")
    steel, gold = surface("8d949c", "metal"), surface("b08a3e", "metal")
    linen = surface("b9a98a")

    hip = (0.0, 0.0, (0.9 - crouch + bob) * tall)
    waist = (lean * 0.45, 0.0, hip[2] + 0.13 * tall)
    chest = (lean, 0.0, (1.3 - crouch * 1.3 + bob) * tall)
    neck = (lean * 1.2, 0.0, chest[2] + 0.13 * tall)
    head = (lean * 1.4 + 0.015, 0.0, (1.615 - crouch * 1.55 + bob) * tall)

    # Legs, with tall cuffed boots.
    for side in (-1.0, 1.0):
        step = stride * side
        start = add(hip, (0.0, side * 0.095 * broad, -0.02))
        foot = (step, side * 0.135, 0.085 + max(0.0, -step) * 0.35)
        knee = add(mix(start, foot, 0.5), (0.05 + crouch * 0.45 + abs(step) * 0.15, 0.0, 0.0))
        f.limb("leg%d" % side, trousers, start, knee, 0.095, 0.064)
        f.limb("leg%d" % side, trousers, knee, foot, 0.063, 0.048)
        top = mix(knee, foot, 0.2)
        f.limb("boot%d" % side, leather, top, foot, 0.07, 0.056)
        f.limb("boot%d" % side, leather, foot, add(foot, (0.13, 0.0, -0.035)), 0.058, 0.044)
        f.solid(dark, top, mix(top, foot, 0.12), 0.079, 0.079)  # Cuff.
        f.solid(dark, add(foot, (-0.02, 0.0, -0.055)), add(foot, (0.14, 0.0, -0.058)), 0.03, 0.03)  # Sole.
        f.solid(gold, add(mix(top, foot, 0.62), (0.065, 0.0, 0.0)), add(mix(top, foot, 0.62), (0.067, 0.0, 0.0)), 0.017, 0.017)
        if who == "hero":
            f.shell(steel, add(knee, (0.035, 0.0, -0.005)), 0.065, 0.068, 0.07, -0.1)

    # Torso: a narrow waist and broad shoulders.
    f.limb("torso", tunic, add(hip, (0, 0, 0.02)), waist, 0.14 * broad, 0.122 * broad)
    f.limb("torso", tunic, waist, chest, 0.122 * broad, 0.165 * broad)
    for side in (-1.0, 1.0):
        f.limb("torso", tunic, add(chest, (0, side * 0.13 * broad, 0.045)), add(chest, (0, -side * 0.02, 0.08)), 0.085, 0.095)

    # What hangs below the belt.
    sway = stride * 0.1
    if who == "edward":
        hem = 0.14
        f.skirt(tunic, [(waist, 0.14, 0.17), (add(hip, (0, 0, -0.12)), 0.17, 0.2), ((0.02 + sway, 0, hem), 0.23, 0.27)], 11, 0.12)
        f.skirt(gold, [((0.02 + sway, 0, hem + 0.07), 0.232, 0.272), ((0.02 + sway, 0, hem + 0.02), 0.236, 0.277)], 11, 0.12)
    elif who in ("mira", "lina"):
        hem = 0.3 if who == "mira" else 0.48
        f.skirt(tunic, [(waist, 0.12, 0.14), (add(hip, (0, 0, -0.1)), 0.17, 0.2), ((sway, 0, hem), 0.21, 0.25)], 9, 0.16)
        f.skirt(cloak if who == "mira" else dark, [((sway, 0, hem + 0.05), 0.213, 0.253), ((sway, 0, hem), 0.216, 0.258)], 9, 0.16)
    else:
        hem = hip[2] - 0.27 * tall
        rings = [(waist, 0.13 * broad, 0.15 * broad), (add(hip, (0, 0, -0.02)), 0.16 * broad, 0.19 * broad),
                 ((abs(stride) * 0.04 + crouch * 0.2, 0, hem), 0.175 * broad + abs(stride) * 0.25, 0.21 * broad)]
        f.skirt(tunic, rings, 10, 0.12, 0.025)
        if who == "hero":
            f.skirt(gold, [((rings[2][0][0], 0, hem + 0.035), rings[2][1] + 0.002, rings[2][2] + 0.003),
                           ((rings[2][0][0], 0, hem + 0.005), rings[2][1] + 0.004, rings[2][2] + 0.005)], 10, 0.12)

    # Belt, buckle and pouches.
    belt = add(hip, (lean * 0.2, 0, 0.09))
    f.skirt(dark, [(add(belt, (0, 0, 0.035)), 0.137 * broad, 0.163 * broad), (add(belt, (0, 0, -0.03)), 0.147 * broad, 0.172 * broad)], 1, 0.0)
    f.solid(gold, add(belt, (0.145 * broad, -0.015, 0.0)), add(belt, (0.145 * broad, 0.015, 0.0)), 0.033, 0.033)
    for where, size in (((0.03, 0.17, -0.06), 0.055), ((-0.1, -0.14, -0.05), 0.05)):
        place = add(belt, (where[0], where[1] * broad, where[2]))
        f.solid(leather, place, add(place, (0.0, 0.0, -0.05)), size * 0.85, size)
        f.solid(dark, add(place, (0.0, 0.0, 0.01)), add(place, (0.0, 0.0, 0.02)), size * 0.8, size * 0.7)

    # Over the tunic.
    if who == "hero":
        f.skirt(leather, [(add(chest, (0, 0, 0.07)), 0.145, 0.168), (chest, 0.176, 0.172), (waist, 0.135, 0.14)], 1, 0.0)
        strap = [add(chest, (0.02, 0.15, 0.13)), add(chest, (0.185, 0.02, -0.01)), add(waist, (0.13, -0.12, 0.0))]
        for a, b in zip(strap, strap[1:]):
            f.solid(dark, a, b, 0.028, 0.028)
        for z in (-0.02, -0.11):
            f.solid(gold, add(chest, (0.178, -0.09, z)), add(chest, (0.178, -0.09, z)), 0.016, 0.016)
    elif who in ("bran", "lina"):
        for side in (-0.07, 0.0, 0.07):
            f.limb("apron", leather, add(chest, (0.135 * broad, side * 0.7, -0.02)), add(belt, (0.135 * broad, side, 0.0)), 0.05, 0.062)
        f.drape(leather, [(add(belt, (0.165 * broad, -0.13, 0.0)), add(belt, (0.165 * broad, 0.13, 0.0))),
                          (add(belt, (0.23, -0.16, -0.42)), add(belt, (0.23, 0.16, -0.42)))], 2.0, 0.012, 0.02)
        for side in (-1.0, 1.0):
            f.solid(dark, add(chest, (0.15 * broad, side * 0.07, 0.03)), add(neck, (0.02, side * 0.075, -0.02)), 0.018, 0.018)
    elif who == "mira":
        f.skirt(cloak, [(add(neck, (-0.01, 0, -0.02)), 0.09, 0.1), (add(chest, (0, 0, 0.04)), 0.185, 0.235),
                        (add(chest, (0, 0, -0.09)), 0.2, 0.245)], 7, 0.12, 0.05)
        f.solid(gold, add(chest, (0.18, 0.0, 0.02)), add(chest, (0.185, 0.0, 0.02)), 0.028, 0.028)
        bag = add(hip, (0.08, 0.23, -0.02))
        f.solid(leather, bag, add(bag, (-0.1, 0.0, -0.02)), 0.085, 0.085)
        f.solid(dark, add(bag, (0.0, -0.01, 0.06)), add(chest, (0.05, -0.17, 0.06)), 0.016, 0.016)
        for k in range(5):  # Herbs sticking out of the satchel.
            f.solid(surface("6f8c34"), add(bag, (-0.02 * k, 0.02, 0.05)), add(bag, (-0.03 * k + 0.02, 0.03 + 0.012 * k, 0.15)), 0.014, 0.004)
    elif who == "edward":
        f.skirt(cloak, [(add(neck, (-0.02, 0, -0.02)), 0.1, 0.11), (add(chest, (0, 0, 0.02)), 0.19, 0.25),
                        (add(chest, (-0.02, 0, -0.12)), 0.2, 0.26)], 6, 0.08)
    elif who == "tom":
        for a, b in ((add(chest, (0.02, -0.15, 0.13)), add(chest, (0.175, 0.0, -0.02))), (add(chest, (0.175, 0.0, -0.02)), add(waist, (0.12, 0.12, 0.0)))):
            f.solid(leather, a, b, 0.024, 0.024)

    # Cloak: it trails further back the faster the character moves.
    if who in ("hero", "edward", "tom"):
        trail = 0.16 + abs(stride) * 0.6 + max(0.0, lean) * 0.7
        shoulder = add(neck, (-0.12, 0, -0.03))
        back = add(chest, (-0.21, 0, -0.08))
        middle = add(hip, (-trail * 0.6 - 0.14, 0, -0.04))
        bottom = (hip[0] - trail - 0.12, 0, max(0.1, hip[2] - 0.55 + abs(stride) * 0.4))
        length = [(shoulder, 0.15), (back, 0.23), (middle, 0.25), (bottom, 0.29)]
        f.drape(cloak, [(add(c, (0, -w, 0)), add(c, (0, w, 0))) for c, w in length], 2.5, 0.05)
        for side in (-1.0, 1.0):
            f.solid(cloak, add(neck, (0.02, side * 0.12, -0.02)), add(neck, (-0.12, side * 0.13, -0.02)), 0.045, 0.05)
            f.solid(gold, add(neck, (0.065, side * 0.12, -0.035)), add(neck, (0.075, side * 0.12, -0.035)), 0.027, 0.027)

    # Head and face. Features are few and dark, so that they read at a small size.
    f.solid(skin, mix(chest, head, 0.55), head, 0.058, 0.055)
    f.limb("face", skin, add(head, (-0.005, 0, 0.015)), add(head, (0.008, 0, -0.012)), 0.108, 0.098)
    f.limb("face", skin, add(head, (0.008, 0, -0.012)), add(head, (0.042, 0, -0.082)), 0.092, 0.048)
    brow = surface("3a261a", "hair")
    for side in (-1.0, 1.0):
        f.solid(surface("241a16", "skin"), add(head, (0.1, side * 0.04, 0.008)), add(head, (0.101, side * 0.04, 0.008)), 0.014, 0.014)
        f.solid(brow, add(head, (0.104, side * 0.022, 0.035)), add(head, (0.094, side * 0.065, 0.034)), 0.011, 0.009)
        f.solid(skin, add(head, (-0.012, side * 0.102, 0.0)), add(head, (-0.022, side * 0.11, 0.012)), 0.02, 0.022)
    f.solid(skin, add(head, (0.103, 0, 0.012)), add(head, (0.128, 0, -0.026)), 0.012, 0.018)
    f.solid(surface("7c4438", "skin"), add(head, (0.108, -0.025, -0.056)), add(head, (0.108, 0.025, -0.056)), 0.008, 0.008)

    back_hair = (-0.6, 0.0, -0.8)
    if who == "tom":
        f.shell(cloak, add(head, (-0.022, 0, 0.012)), 0.145, 0.14, 0.15, -0.15)
        f.limb("hood", cloak, add(head, (-0.08, 0, -0.01)), add(neck, (-0.09, 0, -0.02)), 0.095, 0.11)
        f.limb("fringe", hair, add(head, (0.06, -0.05, 0.075)), add(head, (0.06, 0.05, 0.075)), 0.035, 0.035)
        f.skirt(cloak, [(add(neck, (-0.01, 0, 0.01)), 0.09, 0.1), (add(chest, (0, 0, 0.0)), 0.19, 0.24)], 7, 0.1, 0.06)
    else:
        top = (add(head, (-0.005, 0, 0.03)), add(head, (-0.04, 0, 0.015)))
        f.limb("hair", hair, top[0], top[1], 0.11, 0.106)
        f.limb("hair", hair, add(head, (-0.055, 0, 0.0)), add(head, (-0.06, 0, -0.05)), 0.088, 0.07)
        # Strands all over the crown, parted away from the face.
        front = at((1.0, 0.0, -0.25)).normalized()
        f.strands(hair, top[0], top[1], 0.115, 0.11, 700, 0.075, back_hair, 3, 0.009, 0.2,
                  lambda out: out.dot(front) < 0.62)
        for side in (-1.0, 1.0):
            f.limb("hair", hair, add(head, (0.04, side * 0.075, 0.075)), add(head, (-0.04, side * 0.115, -0.015)), 0.035, 0.028)
        if who == "mira":  # A thick braid over the shoulder.
            points = [add(head, (-0.07, 0.07, -0.05)), add(neck, (0.0, 0.135, -0.04)), add(chest, (0.17, 0.11, 0.0)), add(chest, (0.19, 0.09, -0.16))]
            for n, (a, b) in enumerate(zip(points, points[1:])):
                for k in range(3):
                    f.solid(hair, mix(a, b, k / 3.0), mix(a, b, (k + 0.8) / 3.0), 0.042 - n * 0.006, 0.026 - n * 0.003)
        elif who == "lina":  # A tail.
            f.limb("tail", hair, add(head, (-0.11, 0, 0.04)), add(head, (-0.2, 0, -0.06)), 0.06, 0.055)
            f.limb("tail", hair, add(head, (-0.2, 0, -0.06)), add(chest, (-0.21, 0, 0.02)), 0.055, 0.022)
            f.strands(hair, add(head, (-0.2, 0, -0.06)), add(chest, (-0.21, 0, 0.02)), 0.055, 0.02, 160, 0.1, (0, 0, -1), 8, 0.008, 0.2)
    if who in ("bran", "edward"):
        chin = add(head, (0.065, 0, -0.085))
        tip_of = add(head, (0.11, 0, -0.27 if who == "edward" else -0.17))
        wide = 0.052 if who == "edward" else 0.064
        f.limb("beard", hair, add(chin, (0, -0.028, 0)), add(chin, (0, 0.028, 0)), wide, wide)
        f.limb("beard", hair, chin, tip_of, wide, 0.018)
        f.strands(hair, chin, tip_of, wide, 0.02, 320, 0.06, (0.1, 0, -1), 5, 0.008, 0.2)
        f.solid(hair, add(head, (0.11, -0.045, -0.052)), add(head, (0.11, 0.045, -0.052)), 0.018, 0.018)

    # Arms. The left hand is free; the right holds a weapon or rests.
    def arm(name, shoulder, hand, side, bare=False):
        elbow = add(mix(shoulder, hand, 0.5), (-0.045, side * 0.06, -0.02))
        sleeve = skin if bare else (linen if who in ("lina", "tom") else tunic)
        f.limb("upper" + name, tunic, shoulder, mix(shoulder, elbow, 0.5), 0.074 * broad, 0.062 * broad)
        f.limb("sleeve" + name, sleeve, mix(shoulder, elbow, 0.4), elbow, 0.058 * broad, 0.047 * broad)
        f.limb("fore" + name, sleeve, elbow, hand, 0.047 * broad, 0.033)
        if who != "edward":
            f.limb("bracer" + name, leather, mix(elbow, hand, 0.22), mix(elbow, hand, 0.82), 0.053 * broad, 0.042)
            for t in (0.28, 0.76):
                f.solid(dark, mix(elbow, hand, t - 0.04), mix(elbow, hand, t + 0.04), 0.056 * broad - t * 0.014, 0.056 * broad - t * 0.016)
        else:
            f.limb("cuff" + name, tunic, elbow, mix(elbow, hand, 0.8), 0.05, 0.072)
        f.limb("hand" + name, dark if who == "hero" else skin, mix(elbow, hand, 0.95), add(hand, (0.012, 0, -0.012)), 0.038, 0.042)

    wide = 0.205 * broad
    pointing = (math.cos(p["swing"]), math.sin(p["swing"]), 0.0)
    shoulder = add(chest, (0.0, wide, 0.045))
    hand = (shoulder[0] + pointing[0] * 0.34 + stride * 0.45, shoulder[1] + pointing[1] * 0.34, shoulder[2] + p["lift"] * 0.7 - 0.33)
    left = add(chest, (0.0, -wide, 0.045))
    off = (p["off"][0] + lean, p["off"][1] * broad, p["off"][2] * tall - crouch)
    if who == "edward":
        hand = (0.24, 0.3, 0.98)
    elif who != "hero":
        hand = (0.04, 0.3 * broad, 0.82 * tall)
    arm("l", left, off, -1.0, who == "bran")
    arm("r", shoulder, hand, 1.0, who == "bran")

    if who == "hero":
        # Layered plates on the sword arm, a leather pad on the other.
        for k, size in enumerate((0.112, 0.1, 0.088)):
            f.shell(steel, add(shoulder, (-0.005, 0.02 + k * 0.035, 0.035 - k * 0.042)), size, size, size * 0.8, 0.0, False)
        f.shell(leather, add(left, (-0.005, -0.015, 0.03)), 0.095, 0.095, 0.07, 0.0)
        flat = anim in ("attack", "heavy")
        direction = (pointing[0] * 0.64, pointing[1] * 0.64, 0.12 if flat else 0.3)
        side = (-pointing[1], pointing[0], 0.0)

        def along(s):
            return add(hand, (direction[0] * s, direction[1] * s, direction[2] * s))

        f.solid(dark, along(-0.17), along(0.09), 0.023, 0.023)
        f.solid(gold, along(-0.2), along(-0.185), 0.038, 0.038)
        for sign in (-1.0, 1.0):
            f.solid(gold, along(0.11), add(along(0.15), (side[0] * sign * 0.13, side[1] * sign * 0.13, 0.0)), 0.028, 0.017)
        f.blade(surface("c3ccd4", "metal"), [(along(0.12), 0.045, 0.016, side), (along(0.3), 0.038, 0.015, side),
                                             (along(0.78), 0.033, 0.012, side), (along(0.92), 0.002, 0.002, side)])
    elif who == "edward":  # A staff with a cold stone.
        wood = surface("5c432b", "wood")
        low, high = (hand[0] + 0.04, hand[1] + 0.02, 0.04), (hand[0] - 0.02, hand[1], 1.6)
        f.solid(wood, low, high, 0.022, 0.028)
        for a in range(4):
            curl = (math.cos(a * math.pi / 2) * 0.05, math.sin(a * math.pi / 2) * 0.05, 0.1)
            f.solid(wood, high, add(high, curl), 0.022, 0.008)
        f.solid(surface("7fd8e8", "metal", 1.2), add(high, (0, 0, 0.05)), add(high, (0, 0, 0.11)), 0.035, 0.012, False)
    elif who == "bran":  # A smith's hammer in the belt.
        head_at = add(hip, (0.11, 0.24, 0.02))
        f.solid(surface("5c432b", "wood"), head_at, add(head_at, (-0.03, 0.02, -0.33)), 0.024, 0.024)
        f.solid(steel, add(head_at, (-0.08, 0, 0.02)), add(head_at, (0.09, 0, 0.02)), 0.05, 0.05, False)
    elif who == "lina":  # A knife and a roll of hides.
        f.solid(dark, add(hip, (0.06, -0.21, 0.04)), add(hip, (0.02, -0.23, -0.14)), 0.024, 0.014)
        f.solid(gold, add(hip, (0.065, -0.21, 0.06)), add(hip, (0.07, -0.21, 0.11)), 0.018, 0.018)
        f.solid(leather, add(belt, (-0.19, -0.14, -0.01)), add(belt, (-0.19, 0.14, -0.01)), 0.065, 0.065)
    elif who == "tom":  # A bow in the hand and a quiver on the back.
        wood = surface("7a5530", "wood")
        grip = add(off, (0.02, -0.02, 0.0))
        bend = [(-0.16, 0.72), (-0.03, 0.42), (0.03, 0.0), (-0.03, -0.42), (-0.16, -0.72)]
        points = [add(grip, (x, 0, z)) for x, z in bend]
        for n, (a, b) in enumerate(zip(points, points[1:])):
            f.solid(wood, a, b, 0.012 if n == 0 else 0.022, 0.012 if n == 3 else 0.022)
        f.solid(linen, points[0], points[-1], 0.006, 0.006)
        low, high = add(waist, (-0.19, 0.12, -0.02)), add(neck, (-0.2, -0.08, -0.03))
        f.solid(leather, low, high, 0.055, 0.072)
        for k in range(4):
            shaft = add(high, (-0.02 + k * 0.012, -0.02 - k * 0.025, 0.04))
            end = add(shaft, (-0.03, -0.05, 0.14))
            f.solid(wood, shaft, end, 0.008, 0.008)
            f.solid(surface("c9c2b0"), mix(shaft, end, 0.65), end, 0.026, 0.012)
    f.flush()


def pose_sheet(who):
    return lambda scene, yaw, i, frames, anim: person(scene, yaw, i, frames, anim, who)


# --- wolf ------------------------------------------------------------------

def wolf(scene, yaw, i, frames, anim):
    f = Figure(scene, yaw, size=SIZE * 0.9)
    t = i / frames
    end = i / max(1.0, frames - 1)
    stride = {"walk": 0.14, "run": 0.3}.get(anim, 0.0) * math.sin(math.tau * t)
    height = 0.6 + {"idle": 0.012, "walk": 0.015, "run": 0.06}.get(anim, 0.0) * math.sin(math.tau * t)
    pitch = {"run": 0.05}.get(anim, 0.0) * math.cos(math.tau * t)
    reach, shift, gape, drop = 0.0, 0.0, 0.02, 0.0
    if anim == "attack":
        height = [0.49, 0.41, 0.74, 0.68, 0.49, 0.57][i]
        pitch = [-0.1, -0.14, 0.16, 0.02, -0.08, 0.0][i]
        reach = [0.0, -0.05, 0.3, 0.3, 0.08, 0.0][i]
        shift = [-0.08, -0.16, 0.05, 0.05, 0.0, 0.0][i]
        gape = [0.04, 0.06, 0.12, 0.1, 0.02, 0.02][i]
    elif anim == "hit":
        shift, pitch = [-0.16, -0.1, -0.04][i], 0.1
        gape = 0.08
    elif anim == "death":
        height = 0.56 + (0.17 - 0.56) * end
        drop = end
    roll = end * 0.28 if anim == "death" else 0.0

    coat, back, belly = surface("736b86", "fur"), surface("403853", "fur"), surface("b0a4a2", "fur")
    black = surface("17121a", "leather")
    rot = surface("a6e63c", "metal", 1.3)

    rear = (-0.36 + shift, roll, height - pitch - 0.02)
    middle = (-0.06 + shift, roll, height - 0.01)
    front = (0.24 + shift, roll, height + 0.05 + pitch)
    neck = (front[0] + 0.19 + reach * 0.15, roll, front[2] + 0.15 - drop * 0.12)
    head = (front[0] + 0.36 + reach * 0.3, roll, front[2] + 0.19 + pitch * 0.5 - drop * 0.26)

    # A deep chest, a tucked belly and strong haunches.
    body = [(rear, add(rear, (0.14, 0, 0.0)), 0.155, 0.14), (rear, middle, 0.14, 0.115),
            (middle, front, 0.115, 0.205), (front, add(front, (0.07, 0, 0.02)), 0.2, 0.17),
            (front, neck, 0.17, 0.11), (neck, head, 0.11, 0.085)]
    for n, (a, b, ra, rb) in enumerate(body):
        f.limb("body", coat, a, b, ra, rb)
        f.strands(coat, a, b, ra, rb, 260, 0.075, (-1, 0, -0.45), 20 + n, 0.009, 0.3)
        f.strands(back, a, b, ra * 1.02, rb * 1.02, 170, 0.09, (-1, 0, -0.2), 40 + n, 0.009, 0.35,
                  lambda out: out.z > 0.45)
    chest = (add(front, (0.07, 0, -0.08)), add(head, (-0.1, 0, -0.1)))
    f.limb("chest", belly, chest[0], chest[1], 0.125, 0.06)
    f.strands(belly, chest[0], chest[1], 0.13, 0.07, 260, 0.09, (-0.3, 0, -1), 60, 0.009, 0.3, lambda out: out.z < 0.4)

    # Head: broad skull, long muzzle, separate lower jaw.
    f.limb("skull", coat, add(head, (-0.02, 0, 0.01)), add(head, (0.06, 0, 0.0)), 0.115, 0.095)
    f.strands(coat, add(head, (-0.05, 0, 0.0)), add(head, (0.04, 0, 0.0)), 0.118, 0.1, 280, 0.06, (-1, 0, -0.3), 61, 0.008, 0.35)
    for side in (-1.0, 1.0):
        f.limb("skull", coat, add(head, (0.0, side * 0.075, -0.03)), add(head, (-0.05, side * 0.115, -0.07)), 0.05, 0.022)
        f.solid(back, add(head, (0.06, side * 0.07, 0.07)), add(head, (0.135, side * 0.035, 0.05)), 0.028, 0.02)
    f.limb("muzzle", coat, add(head, (0.08, 0, -0.01)), add(head, (0.26, 0, -0.04)), 0.066, 0.036)
    f.limb("lip", belly, add(head, (0.08, 0, -0.04)), add(head, (0.24, 0, -0.058)), 0.052, 0.03)
    f.solid(black, add(head, (0.28, 0, -0.022)), add(head, (0.295, 0, -0.03)), 0.031, 0.027)
    jaw = (add(head, (0.05, 0, -0.085)), add(head, (0.22, 0, -0.085 - gape)))
    f.limb("jaw", back, jaw[0], jaw[1], 0.05, 0.024)
    if gape > 0.05:
        f.solid(surface("6e2028", "skin"), add(head, (0.08, 0, -0.075)), add(head, (0.19, 0, -0.085 - gape * 0.6)), 0.03, 0.018)
        for side in (-1.0, 1.0):
            f.solid(surface("e8e2cc", "skin"), add(head, (0.23, side * 0.028, -0.065)), add(head, (0.235, side * 0.028, -0.115)), 0.013, 0.003, False)
            f.solid(surface("e8e2cc", "skin"), add(jaw[1], (-0.01, side * 0.02, 0.018)), add(jaw[1], (-0.01, side * 0.02, 0.055)), 0.01, 0.003, False)
    for side in (-1.0, 1.0):
        ear = add(head, (-0.035, side * 0.075, 0.075))
        point = add(head, (-0.085, side * 0.115, 0.235))
        f.solid(back, ear, point, 0.052, 0.004, False)
        f.solid(belly, add(ear, (0.025, 0, 0.01)), add(mix(ear, point, 0.6), (0.022, 0, 0)), 0.024, 0.004, False)
        f.solid(surface("ffb429", "skin", 3.0), add(head, (0.108, side * 0.058, 0.028)), add(head, (0.118, side * 0.055, 0.026)), 0.019, 0.017)

    # Legs with three joints, and paws.
    for side in (-1.0, 1.0):
        fy = side * 0.16 + roll * 1.8
        front_paw = (front[0] + 0.04 + stride * side + reach, fy, 0.045 + max(0.0, reach) * 0.9 + max(0.0, stride * side) * 0.25)
        rear_paw = (rear[0] - 0.02 - stride * side - reach * 0.7, fy, 0.045 + max(0.0, reach) * 0.3 + max(0.0, -stride * side) * 0.25)
        top = add(front, (-0.01, side * 0.13, -0.02))
        elbow = add(mix(top, front_paw, 0.38), (-0.09, side * 0.015, 0.0))
        wrist = add(front_paw, (-0.025, 0.0, 0.11))
        name = "fore%d" % side
        f.limb(name, coat, top, elbow, 0.092, 0.05)
        f.limb(name, coat, elbow, wrist, 0.05, 0.031)
        f.limb(name, coat, wrist, front_paw, 0.031, 0.03)
        f.strands(coat, top, elbow, 0.092, 0.052, 130, 0.065, (-0.5, 0, -1), 70 + int(side), 0.008, 0.25)
        hip = add(rear, (0.02, side * 0.12, -0.01))
        stifle = add(mix(hip, rear_paw, 0.36), (0.14, side * 0.02, 0.0))
        hock = add(mix(hip, rear_paw, 0.72), (-0.13, 0.0, 0.0))
        name = "hind%d" % side
        f.limb(name, coat, hip, stifle, 0.115, 0.06)
        f.limb(name, coat, stifle, hock, 0.06, 0.032)
        f.limb(name, coat, hock, rear_paw, 0.032, 0.029)
        f.strands(coat, hip, stifle, 0.117, 0.062, 170, 0.065, (-0.5, 0, -1), 80 + int(side), 0.008, 0.25)
        for paw, group in ((front_paw, "fore%d" % side), (rear_paw, "hind%d" % side)):
            f.limb(group, back, paw, add(paw, (0.07, 0, -0.008)), 0.042, 0.033)
            for claw in (-0.022, 0.022):
                f.solid(black, add(paw, (0.085, claw, -0.014)), add(paw, (0.12, claw, -0.028)), 0.011, 0.003)

    # A heavy brush of a tail.
    root = add(rear, (-0.11, 0, 0.04))
    bend = add(rear, (-0.3, 0, 0.03 + stride * 0.25 - drop * 0.1))
    tip_of = add(bend, (-0.18, stride * 0.2, -0.11 + drop * 0.06))
    for n, (a, b, ra, rb) in enumerate(((root, bend, 0.06, 0.085), (bend, tip_of, 0.085, 0.022))):
        f.limb("tail", coat if n == 0 else back, a, b, ra, rb)
        f.strands(coat if n == 0 else back, a, b, ra, rb, 340, 0.11, (-1, 0, -0.35), 90 + n, 0.009, 0.3)

    # Corruption: glowing crystals along the spine and one shoulder.
    for place, size in ((0.02, 0.5), (0.24, 0.7), (0.5, 0.95), (0.72, 1.05), (0.92, 0.7)):
        base = add(mix(rear, front, place), (0, 0, 0.11 + 0.08 * place))
        f.solid(rot, base, add(base, (-0.11 * size, 0.02, 0.17 * size)), 0.042 * size, 0.004, False)
        for side, lean in ((-1.0, 0.06), (1.0, 0.03)):
            f.solid(rot, add(base, (side * 0.02, side * 0.05, -0.01)), add(base, (-lean, side * 0.12 * size, 0.09 * size)), 0.022 * size, 0.003, False)
    f.flush()


# --- jobs ------------------------------------------------------------------

def make_scene():
    """The light of the valley map: a warm, soft sun from the left and a cool one behind."""
    scene = kit.Scene()
    _materials.clear()
    r = scene.scene.render
    r.engine = "CYCLES"
    r.use_persistent_data = True
    scene.scene.cycles.samples = SAMPLES
    scene.scene.cycles.use_denoising = True
    scene.scene.cycles.seed = 1
    right = Vector((1.0, 1.0, 0.0)).normalized()
    near = Vector((1.0, -1.0, 0.0)).normalized()
    up = Vector((0.0, 0.0, 1.0))
    key, rim = bpy.data.objects["key"], bpy.data.objects["rim"]
    key.rotation_euler = (-0.7 * right + 0.3 * near + 0.6 * up).normalized().to_track_quat("Z", "Y").to_euler()
    rim.rotation_euler = (0.7 * right - 0.55 * near + 0.45 * up).normalized().to_track_quat("Z", "Y").to_euler()
    key.data.color, key.data.energy, key.data.angle = (1.0, 0.87, 0.64), 6.0, math.radians(9)
    rim.data.color, rim.data.energy = (0.62, 0.78, 1.0), 5.0
    sky = scene.scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (0.55, 0.62, 0.7, 1.0)
    sky.inputs["Strength"].default_value = 1.0
    scene.frame(FRAME, FRAME, ANCHOR)
    return scene


def frame(scene, out, prefix, pose_of, anim, count, row, i):
    scene.clear()
    pose_of(scene, row * math.pi / 4.0 - math.pi / 4.0, i, count, anim)
    scene.render("%s/%s_%s.%d.%d.png" % (out, prefix, anim, row, i))


def sheets(scene, out, prefix, animations, pose_of, progress):
    for anim, count in animations.items():
        for row in range(8):
            for i in range(count):
                frame(scene, out, prefix, pose_of, anim, count, row, i)
                progress.step()


def portrait(scene, out):
    """The hero's head and shoulders for the interface, rendered close up."""
    scene.clear()
    person(scene, math.pi / 4.0, 0, 4, "idle", "hero", size=2.0)
    scene.frame(FRAME, FRAME, (FRAME / 2.0, 318.0))
    scene.render("%s/portrait/hero.png" % out)
    scene.frame(FRAME, FRAME, ANCHOR)


def sample(scene, out):
    """Rows 1 to 3 face the camera; row 6 shows the back."""
    for row in (1, 2, 3, 6):
        for name in ("hero",) + NPCS:
            frame(scene, out, name, pose_sheet(name), "idle", 4, row, 0)
    for anim, i in (("run", 2), ("attack", 1), ("attack", 3), ("death", 5)):
        frame(scene, out, "hero", pose_sheet("hero"), anim, HERO[anim], 2, i)
    for row in (0, 1, 2, 4):
        frame(scene, out, "wolf", wolf, "idle", 4, row, 0)
    for anim, i in (("run", 2), ("attack", 2), ("death", 5)):
        frame(scene, out, "wolf", wolf, anim, WOLF[anim], 1, i)


def main():
    what, out = sys.argv[sys.argv.index("--") + 1:][:2]
    scene = make_scene()
    if what == "sample":
        sample(scene, out)
        portrait(scene, out)
        return
    frames = {"hero": sum(HERO.values()), "wolf": sum(WOLF.values()), "npc": 4 * len(NPCS)}
    progress = Progress(what, 8 * frames[what])
    if what == "hero":
        portrait(scene, out)
        sheets(scene, out, "hero", HERO, pose_sheet("hero"), progress)
    elif what == "wolf":
        sheets(scene, out, "wolf", WOLF, wolf, progress)
    elif what == "npc":
        for name in NPCS:
            sheets(scene, out, name, {"idle": 4}, pose_sheet(name), progress)


if __name__ == "__main__":
    main()
