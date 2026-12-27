"""Builds the pilot models in code and renders them to sprites.

    blender --background --factory-startup --python tools/art/render.py -- WHAT OUT_DIR

WHAT is hero, wolf, npc or world. tools/art/build.sh runs all of them and assembles the sheets.
Geometry follows docs/ASSET_SPEC.md: 2:1 isometric, 128x64 px per square metre of ground.
"""

import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

PPM = 64.0 * math.sqrt(2.0)  # Pixels per metre across the screen.
SUPER = 2  # Rendered this many times larger, then scaled down.
FRAME = 192
ANCHOR = (96.0, 153.6)

HERO = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "heavy": 6, "skill": 6, "interact": 4, "dodge": 5, "hit": 3, "death": 6}
WOLF = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "hit": 3, "death": 6}
# Name to clothes, cloak, hair, height, and extras.
NPCS = {
    "edward": ("8a8f9c", "4a4e68", "e8e6e0", 0.95, ("beard",)),
    "mira": ("7b9e5a", "8c5a9c", "b5502f", 0.94, ("long_hair",)),
    "bran": ("6b5a4c", "3f3530", "2b211c", 1.06, ("beard", "apron")),
    "lina": ("b98a4a", "6e4b2c", "d9b45c", 0.96, ("long_hair", "apron")),
    "tom": ("5d7047", "4a5436", "6b4a2c", 1.0, ("hood",)),
}


def linear(hex_color, shade=1.0):
    def channel(i):
        c = min(1.0, int(hex_color[i:i + 2], 16) / 255.0 * shade)
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (channel(0), channel(2), channel(4), 1.0)


_materials = {}


def material(color, roughness=0.85, mottle=0.15, scale=7.0, glow=0.0):
    """A matte surface with uneven patches of lighter and darker colour, like brush strokes."""
    key = (color, roughness, mottle, scale, glow)
    if key in _materials:
        return _materials[key]
    mat = bpy.data.materials.new(color)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Specular IOR Level"].default_value = 0.25
    coords = nodes.new("ShaderNodeNewGeometry")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 2.0
    links.new(coords.outputs["Position"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = linear(color, 1.0 - mottle)
    ramp.color_ramp.elements[1].position = 0.64
    ramp.color_ramp.elements[1].color = linear(color, 1.0 + mottle)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    if glow > 0.0:
        shader.inputs["Emission Color"].default_value = linear(color)
        shader.inputs["Emission Strength"].default_value = glow
    _materials[key] = mat
    return mat


class Scene:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _materials.clear()
        self.scene = bpy.context.scene
        self.parts = []
        r = self.scene.render
        r.engine = "BLENDER_EEVEE"
        r.film_transparent = True
        r.image_settings.file_format = "PNG"
        r.image_settings.color_mode = "RGBA"
        self.scene.eevee.taa_render_samples = 8
        self.scene.view_settings.view_transform = "Standard"

        world = bpy.data.worlds.new("sky")
        self.scene.world = world
        world.use_nodes = True
        background = world.node_tree.nodes["Background"]
        background.inputs["Color"].default_value = (0.55, 0.65, 0.85, 1.0)
        background.inputs["Strength"].default_value = 0.62

        # Screen right and "towards the viewer" on the ground, in Blender axes.
        right = Vector((1.0, 1.0, 0.0)).normalized()
        near = Vector((1.0, -1.0, 0.0)).normalized()
        up = Vector((0.0, 0.0, 1.0))
        self._sun("key", -0.65 * right + 0.3 * near + 0.7 * up, (1.0, 0.93, 0.8), 3.4)
        self._sun("rim", 0.6 * right - 0.65 * near + 0.45 * up, (0.7, 0.83, 1.0), 2.2)

        camera = bpy.data.cameras.new("iso")
        camera.type = "ORTHO"
        self.camera = bpy.data.objects.new("iso", camera)
        self.scene.collection.objects.link(self.camera)
        towards = near * math.cos(math.radians(30)) + up * math.sin(math.radians(30))
        self.camera.location = towards * 30.0
        self.camera.rotation_euler = towards.to_track_quat("Z", "Y").to_euler()
        self.scene.camera = self.camera

    def _sun(self, name, towards, color, energy):
        light = bpy.data.lights.new(name, "SUN")
        light.color = color
        light.energy = energy
        light.angle = math.radians(20)
        obj = bpy.data.objects.new(name, light)
        self.scene.collection.objects.link(obj)
        obj.rotation_euler = towards.normalized().to_track_quat("Z", "Y").to_euler()

    def frame(self, width, height, anchor):
        """Sizes the image so that the ground origin lands on the anchor pixel."""
        longest = max(width, height)
        self.scene.render.resolution_x = width * SUPER
        self.scene.render.resolution_y = height * SUPER
        data = self.camera.data
        data.ortho_scale = longest / PPM
        data.shift_x = (width / 2.0 - anchor[0]) / longest
        data.shift_y = (anchor[1] - height / 2.0) / longest

    def add(self, bm, mat, smooth=True):
        mesh = bpy.data.meshes.new("part")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        if smooth:
            for polygon in mesh.polygons:
                polygon.use_smooth = True
        obj = bpy.data.objects.new("part", mesh)
        self.scene.collection.objects.link(obj)
        self.parts.append(obj)
        return obj

    def clear(self):
        for obj in self.parts:
            mesh = obj.data
            bpy.data.objects.remove(obj)
            bpy.data.meshes.remove(mesh)
        self.parts = []

    def render(self, path):
        self.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)


# --- shapes ----------------------------------------------------------------

def _sphere(bm, center, radius, subdivisions=3, squash=(1.0, 1.0, 1.0)):
    matrix = Matrix.Translation(center) @ Matrix.Diagonal((*squash, 1.0))
    return bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius, matrix=matrix)["verts"]


def capsule_bm(a, b, ra, rb):
    bm = bmesh.new()
    _sphere(bm, Vector(a), ra, 2)
    _sphere(bm, Vector(b), rb, 2)
    hull = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list(set(hull["geom_interior"])), context="VERTS")
    return bm


def box_bm(center, size, turn=None):
    bm = bmesh.new()
    matrix = Matrix.Translation(center) @ (turn or Matrix()) @ Matrix.Diagonal((*size, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=matrix)
    return bm


class Body:
    """Capsules of one colour melt into one smooth surface. Coordinates are
    x forward, y to the character's right, z up, in metres, as in the game."""

    def __init__(self, scene, yaw):
        self.scene = scene
        self.turn = Matrix.Rotation(-yaw, 4, "Z")
        self.groups = {}

    def at(self, p):
        return self.turn @ Vector((p[0], -p[1], p[2]))

    def limb(self, group, mat, a, b, ra, rb):
        entry = self.groups.setdefault(group, (mat, []))
        entry[1].append((self.at(a), self.at(b), ra, rb))

    def solid(self, mat, a, b, ra, rb, smooth=True):
        """A part that keeps its own edges: eyes, blades, straps."""
        self.scene.add(capsule_bm(self.at(a), self.at(b), ra, rb), mat, smooth)

    def flush(self, voxel=0.018):
        for mat, capsules in self.groups.values():
            joined = bmesh.new()
            for a, b, ra, rb in capsules:
                piece = capsule_bm(a, b, ra, rb)
                mesh = bpy.data.meshes.new("piece")
                piece.to_mesh(mesh)
                piece.free()
                joined.from_mesh(mesh)
                bpy.data.meshes.remove(mesh)
            obj = self.scene.add(joined, mat)
            remesh = obj.modifiers.new("remesh", "REMESH")
            remesh.mode = "VOXEL"
            remesh.voxel_size = voxel
            remesh.use_smooth_shade = True
            smooth = obj.modifiers.new("smooth", "SMOOTH")
            smooth.iterations = 3
            smooth.factor = 0.6
        self.groups = {}


def add3(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# --- people ----------------------------------------------------------------

def person(body, i, frames, anim, cloth="3f7f8e", cloak="b5483a", hair="5c3a22", height=1.0, armed=True, extras=()):
    """The poses match tools/make_placeholders.gd, so attack timing stays the same."""
    t = i / frames
    end = i / max(1.0, frames - 1)
    stride = {"walk": 0.2, "run": 0.36}.get(anim, 0.0) * math.sin(math.tau * t)
    bob = {"idle": 0.012, "walk": 0.02, "run": 0.045}.get(anim, 0.0) * math.sin(math.tau * t * (1.0 if anim == "idle" else 2.0))
    lean = {"run": 0.16, "walk": 0.05}.get(anim, 0.0)
    crouch, swing, lift = 0.0, 0.5, 0.0
    off_hand = (0.1 - stride, -0.31, 0.74)
    if anim == "attack":
        swing, lift = [1.7, 2.1, 0.7, -0.7, -1.1, -0.4][i], [0.25, 0.4, 0.2, 0.05, 0.0, 0.0][i]
        lean = [-0.06, -0.1, 0.16, 0.2, 0.14, 0.05][i]
    elif anim == "heavy":
        swing, lift = [2.2, 2.8, 0.9, -1.2, -1.7, -0.8][i], [0.5, 0.75, 0.3, 0.0, 0.0, 0.0][i]
        lean = [-0.1, -0.18, 0.22, 0.3, 0.2, 0.08][i]
    elif anim == "interact":
        off_hand = ([0.3, 0.55, 0.55, 0.3][i], -0.2, [0.8, 0.72, 0.72, 0.8][i])
        lean = [0.06, 0.18, 0.18, 0.06][i]
    elif anim == "skill":
        off_hand = ([0.05, -0.05, 0.6, 0.62, 0.45, 0.25][i], -0.24, [0.95, 1.1, 1.12, 1.12, 1.0, 0.85][i])
        lean = [-0.05, -0.1, 0.12, 0.14, 0.08, 0.02][i]
    elif anim == "dodge":
        crouch = math.sin(math.pi * (0.15 + 0.7 * end)) * 0.36
        lean, stride, swing = 0.42, 0.34, 2.4
    elif anim == "hit":
        lean, crouch = [-0.24, -0.18, -0.08][i], 0.06
    fall = end if anim == "death" else 0.0

    def tip(v):
        if fall == 0.0:
            return v
        angle = fall * fall * 1.45
        return (v[0] * math.cos(angle) - v[2] * math.sin(angle), v[1],
                max(0.09, v[0] * math.sin(angle) + v[2] * math.cos(angle)))

    hip = (0.0, 0.0, (0.76 - crouch + bob) * height)
    chest = (lean, 0.0, (1.17 - crouch * 1.4 + bob) * height)
    head = (lean * 1.45, 0.0, (1.52 - crouch * 1.7 + bob) * height)

    def limb(group, color, a, b, ra, rb):
        body.limb(group, material(color), tip(a), tip(b), ra, rb)

    def solid(color, a, b, ra, rb, **surface):
        body.solid(material(color, **surface), tip(a), tip(b), ra, rb)

    for side in (-1.0, 1.0):
        step = stride * side
        knee = (step * 0.6 + crouch * 0.5, side * 0.11, 0.42 - crouch * 0.4)
        foot = (step, side * 0.12, 0.1 + max(0.0, -step) * 0.35)
        leg = "legs%d" % side
        limb(leg, "4a3b32", add3(hip, (0, side * 0.09, -0.02)), knee, 0.085, 0.068)
        limb(leg, "4a3b32", knee, foot, 0.066, 0.055)
        boot = "boot%d" % side
        limb(boot, "7a4f30", mix(knee, foot, 0.5), foot, 0.072, 0.068)
        limb(boot, "7a4f30", foot, add3(foot, (0.12, 0, -0.035)), 0.066, 0.052)

    # Tunic with a skirt, belt and collar.
    limb("torso", cloth, hip, mix(hip, chest, 0.55), 0.15, 0.135)
    limb("torso", cloth, mix(hip, chest, 0.55), chest, 0.135, 0.175)
    for side in (-1.0, 1.0):
        limb("torso", cloth, add3(chest, (0, side * 0.12, 0.05)), add3(chest, (0, -side * 0.02, 0.07)), 0.1, 0.1)
        limb("torso", cloth, add3(hip, (0.02, side * 0.08, 0.03)), add3(hip, (0.03 + stride * side * 0.3, side * 0.12, -0.14)), 0.11, 0.085)
    solid("4a2f1f", add3(hip, (0.02, -0.075, 0.09)), add3(hip, (0.02, 0.075, 0.09)), 0.14, 0.14)
    solid("d8a94a", add3(hip, (0.16, 0, 0.09)), add3(hip, (0.165, 0, 0.09)), 0.035, 0.035, roughness=0.35)
    if "apron" in extras:
        for side in (-0.06, 0.06):
            limb("apron", "a9784a", add3(chest, (0.13, side * 0.6, -0.1)), add3(hip, (0.14, side, 0.05)), 0.06, 0.08)
            limb("apron", "a9784a", add3(hip, (0.14, side, 0.05)), add3(hip, (0.15, side * 1.4, -0.2)), 0.08, 0.07)

    # Cloak: it trails further back the faster the hero moves.
    if "apron" not in extras:
        trail = 0.2 + abs(stride) * 0.7 + max(0.0, lean) * 0.7
        for side in (-1.0, 0.0, 1.0):
            top = add3(chest, (-0.13, side * 0.11, 0.08))
            middle = add3(hip, (-trail * 0.75 - 0.08, side * 0.15, 0.08))
            bottom = add3(hip, (-trail - 0.1, side * 0.19, -0.32 + abs(stride) * 0.45))
            limb("cloak", cloak, top, middle, 0.075, 0.085)
            limb("cloak", cloak, middle, bottom, 0.085, 0.045)

    # Head, face and hair.
    solid("d99f74", mix(chest, head, 0.45), head, 0.06, 0.06)
    limb("face", "eeba8c", head, add3(head, (0.015, 0, -0.035)), 0.142, 0.115)
    for side in (-1.0, 1.0):
        solid("33241c", add3(head, (0.132, side * 0.052, 0.005)), add3(head, (0.136, side * 0.052, 0.015)), 0.021, 0.021)
    solid("d89a72", add3(head, (0.14, 0, -0.025)), add3(head, (0.15, 0, -0.035)), 0.022, 0.026)
    if "hood" in extras:
        limb("hair", cloak, add3(head, (-0.05, 0, 0.05)), add3(head, (-0.02, 0, 0.11)), 0.17, 0.12)
        limb("hair", cloak, add3(head, (-0.09, 0, 0.02)), add3(chest, (-0.1, 0, 0.12)), 0.13, 0.11)
    else:
        limb("hair", hair, add3(head, (-0.035, 0, 0.055)), add3(head, (0.035, 0, 0.085)), 0.148, 0.105)
        limb("hair", hair, add3(head, (-0.07, 0, 0.03)), add3(head, (-0.085, 0, -0.04)), 0.125, 0.09)
        for side in (-1.0, 1.0):
            limb("hair", hair, add3(head, (-0.02, side * 0.11, 0.06)), add3(head, (-0.04, side * 0.13, -0.02)), 0.07, 0.04)
        if "long_hair" in extras:
            limb("hair", hair, add3(head, (-0.09, 0, -0.03)), add3(chest, (-0.16, 0, 0.05)), 0.12, 0.07)
    if "beard" in extras:
        limb("beard", hair, add3(head, (0.09, -0.04, -0.09)), add3(head, (0.09, 0.04, -0.09)), 0.065, 0.065)
        limb("beard", hair, add3(head, (0.1, 0, -0.1)), add3(head, (0.11, 0, -0.2)), 0.065, 0.03)

    # Arms: a sleeve to the elbow, a bracer, and a hand.
    def arm(name, shoulder, hand, side):
        elbow = add3(mix(shoulder, hand, 0.5), (-0.03, side * 0.07, -0.03))
        limb("sleeve" + name, cloth, shoulder, elbow, 0.078, 0.058)
        limb("bracer" + name, "6e4a2e", elbow, mix(elbow, hand, 0.85), 0.055, 0.046)
        limb("hand" + name, "eeba8c", hand, hand, 0.052, 0.052)

    left = add3(chest, (0.0, -0.2, 0.05))
    arm("l", left, (off_hand[0] + lean, off_hand[1], off_hand[2] - crouch), -1.0)
    shoulder = add3(chest, (0.0, 0.2, 0.05))
    pointing = (math.cos(swing), math.sin(swing), 0.0)
    hand = (shoulder[0] + pointing[0] * 0.33 + stride * 0.4, shoulder[1] + pointing[1] * 0.33, shoulder[2] + lift - 0.3)
    arm("r", shoulder, hand, 1.0)
    # Pauldron on the sword arm.
    if armed:
        solid("8f99a6", add3(shoulder, (0, 0.01, 0.045)), add3(shoulder, (0, 0.045, 0.02)), 0.09, 0.075, roughness=0.4)
        flat = anim in ("attack", "heavy")
        blade = (pointing[0] * 0.62, pointing[1] * 0.62, 0.12 if flat else 0.32)

        def along(f):
            return (hand[0] + blade[0] * f, hand[1] + blade[1] * f, hand[2] + blade[2] * f)

        solid("5a3b26", along(-0.16), along(0.1), 0.028, 0.028)
        solid("d8a94a", along(-0.18), along(-0.17), 0.042, 0.042, roughness=0.35)
        across = (-pointing[1] * 0.11, pointing[0] * 0.11, 0.0)
        root = along(0.13)
        solid("d8a94a", add3(root, across), add3(root, (-across[0], -across[1], 0)), 0.028, 0.028, roughness=0.35)
        solid("dfe7ee", along(0.14), along(0.88), 0.045, 0.028, roughness=0.3, mottle=0.08)
        solid("dfe7ee", along(0.88), along(1.02), 0.028, 0.006, roughness=0.3, mottle=0.08)


# --- wolf ------------------------------------------------------------------

def wolf(body, i, frames, anim):
    t = i / frames
    end = i / max(1.0, frames - 1)
    stride = {"walk": 0.13, "run": 0.28}.get(anim, 0.0) * math.sin(math.tau * t)
    height = 0.53 + {"idle": 0.012, "walk": 0.015, "run": 0.06}.get(anim, 0.0) * math.sin(math.tau * t)
    pitch = {"run": 0.05}.get(anim, 0.0) * math.cos(math.tau * t)
    reach, shift = 0.0, 0.0
    if anim == "attack":
        height = [0.43, 0.35, 0.67, 0.61, 0.43, 0.51][i]
        pitch = [-0.1, -0.14, 0.16, 0.02, -0.08, 0.0][i]
        reach = [0.0, -0.05, 0.3, 0.3, 0.08, 0.0][i]
        shift = [-0.08, -0.16, 0.05, 0.05, 0.0, 0.0][i]
    elif anim == "hit":
        shift, pitch = [-0.16, -0.1, -0.04][i], 0.1
    elif anim == "death":
        height = 0.5 + (0.17 - 0.5) * end
    roll = end * 0.28 if anim == "death" else 0.0
    fur, dark, pale, rot = "6b6474", "453f4f", "9d93a0", "86c23c"
    rear = (-0.34 + shift, roll, height - pitch)
    front = (0.24 + shift, roll, height + 0.06 + pitch)
    head = (front[0] + 0.33 + reach * 0.3, roll, front[2] + 0.17 + pitch * 0.5)

    def limb(group, color, a, b, ra, rb):
        body.limb(group, material(color, scale=13.0, mottle=0.18), a, b, ra, rb)

    def solid(color, a, b, ra, rb, **surface):
        body.solid(material(color, **surface), a, b, ra, rb)

    limb("body", fur, rear, mix(rear, front, 0.5), 0.17, 0.15)
    limb("body", fur, mix(rear, front, 0.5), front, 0.15, 0.23)
    limb("body", fur, front, mix(front, head, 0.7), 0.18, 0.11)
    limb("chest", pale, add3(front, (0.08, 0, -0.07)), add3(head, (-0.08, 0, -0.12)), 0.13, 0.07)
    limb("skull", fur, head, add3(head, (0.06, 0, -0.01)), 0.125, 0.11)
    limb("muzzle", pale, add3(head, (0.08, 0, -0.04)), add3(head, (0.24, 0, -0.075)), 0.075, 0.042)
    solid("1c171c", add3(head, (0.265, 0, -0.06)), add3(head, (0.27, 0, -0.06)), 0.032, 0.032, roughness=0.4)
    if anim == "attack" and i in (2, 3):
        limb("jaw", dark, add3(head, (0.06, 0, -0.1)), add3(head, (0.2, 0, -0.18)), 0.055, 0.028)
        for side in (-1.0, 1.0):
            solid("f4efe0", add3(head, (0.2, side * 0.03, -0.1)), add3(head, (0.2, side * 0.03, -0.14)), 0.016, 0.004)
    for side in (-1.0, 1.0):
        limb("ear%d" % side, dark, add3(head, (-0.04, side * 0.075, 0.08)), add3(head, (-0.09, side * 0.12, 0.25)), 0.052, 0.008)
        solid("ffc93c", add3(head, (0.112, side * 0.062, 0.035)), add3(head, (0.118, side * 0.062, 0.035)), 0.026, 0.026, glow=2.5)
        fy = side * 0.15 + roll * 1.8
        front_foot = (front[0] + stride * side + reach, fy, 0.06 + max(0.0, reach) * 0.9 + max(0.0, stride * side) * 0.25)
        rear_foot = (rear[0] - stride * side - reach * 0.7, fy, 0.06 + max(0.0, reach) * 0.3 + max(0.0, -stride * side) * 0.25)
        for name, top, foot, bend, color in (("f", front, front_foot, -0.05, dark), ("r", rear, rear_foot, -0.14, dark)):
            start = add3(top, (0, side * 0.12, -0.03))
            knee = add3(mix(start, foot, 0.55), (bend, 0, 0))
            group = "leg%s%d" % (name, side)
            limb(group, fur, start, knee, 0.095 if name == "r" else 0.08, 0.045)
            limb(group, color, knee, foot, 0.045, 0.036)
            limb(group, color, foot, add3(foot, (0.08, 0, -0.01)), 0.045, 0.036)
    tail = add3(rear, (-0.3, 0, 0.08 + stride * 0.3))
    limb("tail", fur, add3(rear, (-0.1, 0, 0.05)), tail, 0.075, 0.095)
    limb("tail", dark, tail, add3(tail, (-0.2, stride * 0.2, -0.03)), 0.09, 0.02)
    # Corruption: glowing green growths along the back.
    for place, size in ((0.05, 0.7), (0.32, 1.0), (0.6, 1.25), (0.86, 0.9)):
        base = add3(mix(rear, front, place), (0, 0, 0.13 + 0.05 * place))
        solid(rot, base, add3(base, (-0.1 * size, 0.03, 0.2 * size)), 0.05 * size, 0.008, glow=0.7, roughness=0.3)
        solid(rot, add3(base, (0.04, -0.07, -0.02)), add3(base, (-0.02, -0.14, 0.1 * size)), 0.03 * size, 0.006, glow=0.5)


# --- scenery ---------------------------------------------------------------

def leaves(scene, center, radius, count, size, colors, rng, squash=0.8):
    """A clump of small leaves over a dark core, so that it has no holes."""
    center = Vector(center)
    core = bmesh.new()
    _sphere(core, center, radius * 0.72, 3, (1.0, 1.0, squash))
    scene.add(core, material(colors[0], scale=12.0))
    clumps = [bmesh.new() for _ in colors]
    for _ in range(count):
        direction = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        point = center + Vector((direction.x, direction.y, direction.z * squash)) * radius * rng.uniform(0.82, 1.08)
        # Lighter leaves towards the top and the light.
        light = direction.z * 0.6 - direction.x * 0.25 + rng.uniform(-0.45, 0.45)
        bm = clumps[min(len(colors) - 1, max(0, int((light + 0.7) / 1.4 * len(colors))))]
        turn = direction.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
        matrix = Matrix.Translation(point) @ turn
        s = size * rng.uniform(0.7, 1.3)
        corners = [(-s, 0, 0), (0, -s * 0.55, 0), (s, 0, 0), (0, s * 0.55, 0)]
        bm.faces.new([bm.verts.new(matrix @ Vector(c)) for c in corners])
    for bm, color in zip(clumps, colors):
        scene.add(bm, material(color, mottle=0.12), smooth=False)


def tree(scene, colors, seed):
    rng = random.Random(seed)
    bark = material("6b4c33", scale=14.0, mottle=0.35)
    trunk = [((0, 0, 0.05), (0.02, -0.02, 0.8), 0.15, 0.11), ((0.02, -0.02, 0.8), (-0.03, 0.02, 1.7), 0.11, 0.075)]
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        trunk.append(((0, 0, 0.2), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.02), 0.085, 0.028))
    trunk += [((0, 0, 1.25), (0.4, 0.3, 1.85), 0.065, 0.03), ((0, 0, 1.45), (-0.4, -0.25, 2.0), 0.06, 0.03)]
    for a, b, ra, rb in trunk:
        scene.add(capsule_bm(a, b, ra, rb), bark)
    for center, radius in (((0, 0, 2.3), 0.62), ((0.38, 0.3, 1.95), 0.4), ((-0.42, -0.25, 2.05), 0.42),
                           ((0.2, -0.38, 2.15), 0.38), ((-0.25, 0.35, 2.25), 0.4), ((0.02, 0.02, 2.72), 0.38)):
        leaves(scene, center, radius, int(900 * radius), 0.085, colors, rng)


def bush(scene, seed):
    rng = random.Random(seed)
    for center, radius in (((0, 0, 0.2), 0.3), ((0.2, -0.12, 0.14), 0.2), ((-0.2, 0.14, 0.15), 0.22)):
        leaves(scene, center, radius, int(1100 * radius), 0.06, ("3c6b34", "4f8a40", "6fa84e", "93c262"), rng)


def stone(scene, center, size, rng, color="8a8d90", moss=True):
    bm = bmesh.new()
    verts = _sphere(bm, Vector((0, 0, 0)), 1.0, 2)
    for v in verts:
        v.co *= rng.uniform(0.82, 1.18)
    turn = Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation(center) @ turn @ Matrix.Diagonal((*size, 1.0)))
    scene.add(bm, material(color, scale=7.0, mottle=0.28), smooth=False)
    if moss:
        cap = bmesh.new()
        _sphere(cap, Vector(center) + Vector((0, 0, size[2] * 0.68)), 1.0, 3, (size[0] * 0.62, size[1] * 0.62, size[2] * 0.38))
        scene.add(cap, material("6a8f46", scale=22.0, mottle=0.35))


def rock(scene, seed):
    rng = random.Random(seed)
    stone(scene, (0, 0, 0.24), (0.42, 0.4, 0.36), rng)
    stone(scene, (0.3, -0.18, 0.08), (0.17, 0.15, 0.13), rng, moss=False)
    stone(scene, (-0.3, 0.2, 0.07), (0.13, 0.14, 0.11), rng, moss=False)


def wall(scene, seed):
    """One tile of ruined wall, built from separate blocks."""
    rng = random.Random(seed)
    scene.add(box_bm((0, 0, 0.36), (0.9, 0.9, 0.72)), material("55534b"), smooth=False)
    for row in range(4):
        z = 0.11 + row * 0.21
        for k in range(3):
            for face in (0, 1):
                offset = -0.33 + k * 0.33 + (0.05 if row % 2 else -0.03)
                size = (rng.uniform(0.3, 0.325), 0.14, 0.195)
                shade = rng.choice(("96927f", "87847a", "a09b86"))
                if face == 0:
                    scene.add(box_bm((offset, -0.43, z), size), material(shade), smooth=False)
                else:
                    scene.add(box_bm((0.43, offset, z), (size[1], size[0], size[2])), material(shade), smooth=False)
    for x in (-0.3, 0.02, 0.33):
        for y in (-0.32, 0.0, 0.32):
            scene.add(box_bm((x, y, 0.86 + rng.uniform(-0.04, 0.03)), (0.3, 0.3, 0.1)), material("a9a590"), smooth=False)
    for _ in range(9):
        stone(scene, (rng.uniform(-0.4, 0.45), rng.uniform(-0.45, 0.4), 0.9), (0.09, 0.08, 0.035), rng, "6a8f46", False)


def house(scene, seed):
    """A timber-framed cottage on one tile: the south and east faces are seen."""
    rng = random.Random(seed)
    plaster, timber = material("e2d0a8", mottle=0.12, scale=5.0), material("5d3f28", mottle=0.3, scale=18.0)

    def block(center, size, mat, turn=None):
        scene.add(box_bm(center, size, turn), mat, smooth=False)

    block((0, 0, 0.62), (0.88, 0.88, 1.0), plaster)
    for x in (-0.3, -0.1, 0.1, 0.3):  # Stone footing.
        block((x, -0.45, 0.07), (0.19, 0.06, 0.15), material("8b877c"))
        block((0.45, x, 0.07), (0.06, 0.19, 0.15), material("7d7a72"))
    for x in (-0.44, 0.44):
        for y in (-0.44, 0.44):
            block((x, y, 0.62), (0.07, 0.07, 1.02), timber)
    for z in (0.16, 0.72, 1.12):
        block((0, -0.445, z), (0.9, 0.035, 0.055), timber)
        block((0.445, 0, z), (0.035, 0.9, 0.055), timber)
    block((-0.18, -0.455, 0.42), (0.26, 0.04, 0.54), material("6e4a2c", scale=20.0, mottle=0.3))
    block((-0.1, -0.48, 0.42), (0.035, 0.02, 0.035), material("d8a94a", roughness=0.35))
    for center, size in (((0.22, -0.455, 0.92), (0.2, 0.03, 0.22)), ((0.455, 0.0, 0.5), (0.03, 0.24, 0.24))):
        block(center, size, material("ffd98a", glow=0.55, mottle=0.1))
        across = (size[0] > size[1])
        block(center, (0.02, size[1] + 0.02, size[2]) if across else (size[0] + 0.02, 0.02, size[2]), timber)
        block(center, (size[0] + 0.03, size[1] + 0.02, 0.02), timber)
    # Gable roof with the ridge along x, covered in rows of tiles.
    rise, run, eave = 0.62, 0.6, 1.1
    slope = math.atan2(rise, run)
    for side in (-1.0, 1.0):
        rows = 7
        for row in range(rows):
            f = (row + 0.5) / rows
            y = side * run * (1.0 - f)
            z = eave + rise * f
            for k in range(8):
                x = -0.51 + k * 0.146 + (0.04 if row % 2 else 0.0)
                shade = rng.choice(("b4533c", "a34834", "bd6043", "97412f"))
                block((x, y, z + rng.uniform(-0.006, 0.006)), (0.142, math.hypot(run, rise) / rows * 1.28, 0.035),
                      material(shade), Matrix.Rotation(-side * slope, 4, "X"))
    block((0, 0, eave + rise + 0.02), (1.14, 0.09, 0.07), material("6d2f24"))
    for x in (-0.44, 0.44):  # Gable ends.
        bm = bmesh.new()
        points = [(x, -0.44, 1.1), (x, 0.44, 1.1), (x, 0, 1.1 + rise * 0.82)]
        bm.faces.new([bm.verts.new(p) for p in points])
        scene.add(bm, plaster, smooth=False)
        block((x + (0.012 if x > 0 else -0.012), 0, 1.33), (0.03, 0.05, 0.44), timber)
    block((-0.2, 0.2, 1.62), (0.17, 0.17, 0.5), material("8b877c", scale=25.0, mottle=0.35))
    block((-0.2, 0.2, 1.89), (0.22, 0.22, 0.06), material("6f6b63"))


# --- ground ----------------------------------------------------------------

def ground(scene, kind, seed):
    """One square metre. Everything is repeated on the neighbouring squares, so tiles join."""
    rng = random.Random(seed)
    base = {"grass": "517a3c", "flowers": "517a3c", "path": "94785a", "water": "3f8598"}[kind]
    plane = box_bm((0, 0, -0.05), (3.0, 3.0, 0.1))
    scene.add(plane, material(base, mottle=0.04, scale=2.0, roughness=0.3 if kind == "water" else 0.95), smooth=False)

    def repeated(make):
        for dx in (-1.0, 0.0, 1.0):
            for dy in (-1.0, 0.0, 1.0):
                make(Vector((dx, dy, 0.0)))

    def point():
        return Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.0))

    if kind in ("grass", "flowers"):
        for color in ("4a6e37", "5a8542", "689649", "446632"):
            tufts = [(point(), rng.uniform(0, math.tau), rng.uniform(0.045, 0.095)) for _ in range(60)]
            bm = bmesh.new()

            def make(shift):
                for at, angle, length in tufts:
                    for blade in (-1, 0, 1):
                        a = angle + blade * 0.7
                        root = at + shift + Vector((math.cos(a), math.sin(a), 0)) * 0.012 * blade
                        side = Vector((-math.sin(a), math.cos(a), 0)) * 0.008
                        top = root + Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, length))
                        bm.faces.new([bm.verts.new(root + side), bm.verts.new(root - side), bm.verts.new(top)])

            repeated(make)
            scene.add(bm, material(color, mottle=0.08), smooth=False)
    if kind == "flowers":
        for _ in range(2):
            at, color = point(), rng.choice(("dcc6d2", "d8aec0", "e3c972"))

            def make(shift, at=at, color=color):
                for k in range(5):
                    a = math.tau * k / 5
                    petal = at + shift + Vector((math.cos(a) * 0.028, math.sin(a) * 0.028, 0.07))
                    scene.add(capsule_bm(petal, petal + Vector((0, 0, 0.004)), 0.022, 0.018), material(color, mottle=0.05))
                heart = at + shift + Vector((0, 0, 0.085))
                scene.add(capsule_bm(heart, heart, 0.018, 0.018), material("f2b632"))

            repeated(make)
    if kind == "path":
        for _ in range(42):
            at, size = point(), rng.uniform(0.018, 0.075)
            color = rng.choice(("a28963", "7f6648", "98815e", "8a7c69"))
            squash = rng.uniform(0.25, 0.45)

            def make(shift, at=at, size=size, color=color, squash=squash):
                bm = bmesh.new()
                _sphere(bm, at + shift, size, 2, (1.0, 0.8, squash))
                scene.add(bm, material(color, scale=30.0), smooth=False)

            repeated(make)
    if kind == "water":
        for _ in range(9):
            at, length = point(), rng.uniform(0.06, 0.16)

            def make(shift, at=at, length=length):
                along = Vector((length, length, 0)) * 0.7
                scene.add(capsule_bm(at + shift - along, at + shift + along, 0.003, 0.012), material("a7d8df", mottle=0.05))

            repeated(make)


# --- jobs ------------------------------------------------------------------

def sheets(scene, out, prefix, animations, pose):
    scene.frame(FRAME, FRAME, ANCHOR)
    for anim, count in animations.items():
        for row in range(8):
            for i in range(count):
                scene.clear()
                body = Body(scene, row * math.pi / 4.0 - math.pi / 4.0)
                pose(body, i, count, anim)
                body.flush()
                scene.render("%s/%s_%s.%d.%d.png" % (out, prefix, anim, row, i))


def prop(scene, out, name, width, height, anchor_y, build, *args):
    scene.clear()
    scene.frame(width, height, (width / 2.0, anchor_y))
    build(scene, *args)
    scene.render("%s/%s.png" % (out, name))


def main():
    what, out = sys.argv[sys.argv.index("--") + 1:][:2]
    scene = Scene()
    if what == "hero":
        sheets(scene, out, "hero", HERO, person)
    elif what == "wolf":
        sheets(scene, out, "wolf", WOLF, wolf)
    elif what == "npc":
        for name, (cloth, cloak, hair, height, extras) in NPCS.items():
            sheets(scene, out, name, {"idle": 4},
                   lambda body, i, n, anim: person(body, i, n, anim, cloth, cloak, hair, height, False, extras))
    elif what == "world":
        # The anchor is where the game puts the prop's position: see DROPS in world/prototype.gd.
        prop(scene, out, "tree_a", 190, 270, 244.0, tree, ("38682f", "4c853a", "6aa44a", "93c25c"), 3)
        prop(scene, out, "tree_b", 190, 270, 244.0, tree, ("b9708c", "d892a9", "ecb4c6", "fbdde7"), 8)
        prop(scene, out, "bush", 110, 96, 76.0, bush, 5)
        prop(scene, out, "rock", 130, 100, 72.0, rock, 2)
        prop(scene, out, "wall", 128, 152, 120.0, wall, 4)
        prop(scene, out, "house", 150, 224, 192.0, house, 6)
        for index, kind in enumerate(("grass", "grass", "flowers", "path", "water")):
            scene.clear()
            scene.frame(128, 64, (64.0, 32.0))
            ground(scene, kind, 11 + index)
            scene.render("%s/ground%d.png" % (out, index))


if __name__ == "__main__":
    main()
