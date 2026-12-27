"""The Blender kit shared by the art scripts: the scene and its camera, matte materials, shapes,
leaf clumps and the cottage.

Geometry follows docs/ASSET_SPEC.md: 2:1 isometric, 128x64 px per square metre of ground.
"""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

PPM = 64.0 * math.sqrt(2.0)  # Pixels per metre across the screen.
SUPER = 2  # Rendered this many times larger, then scaled down.
FRAME = 192  # Size of one character frame, and where its feet are.
ANCHOR = (96.0, 153.6)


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
