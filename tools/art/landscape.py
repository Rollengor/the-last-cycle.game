"""A look study: one Springlands view from the game camera, in two styles. Not used by the game.

    blender --background --factory-startup --python tools/art/landscape.py -- painted|detailed OUT.png
"""

import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import render as kit  # noqa: E402

WIDTH, HEIGHT = 1600, 900
# Screen right and "up the screen" along the ground.
RIGHT = Vector((1.0, 1.0, 0.0)).normalized()
AWAY = Vector((-1.0, 1.0, 0.0)).normalized()

PALETTES = {
    "painted": {
        "grass": ("2f5a2c", "4f8a35", "8fb83f"), "dirt": ("6e4a30", "a0744a", "caa36c"),
        "stone": ("585766", "8b8a90", "c6c2b0"), "moss": "79a832", "bark": ("3d2a2a", "7a4e34"),
        "leaf": ("245034", "3f7d38", "73ab3c", "bcd455"), "blossom": ("8e4670", "c9679a", "ef9fc0", "ffd9e6"),
        "blade": ("3f7430", "68a038", "a5c84a"), "water": "1f6f86", "bump": 0.25, "grain": 1.0,
    },
    "detailed": {
        "grass": ("364a26", "58702f", "8c8f45"), "dirt": ("4a3a2b", "7a6046", "a88e6a"),
        "stone": ("55565a", "807f7b", "b3ada0"), "moss": "6c8232", "bark": ("34291f", "6e543c"),
        "leaf": ("284024", "42622a", "6c8a36", "9ea84a"), "blossom": ("8a5262", "b9798a", "dfa9b2", "f6d9da"),
        "blade": ("46592a", "6e7f36", "a8a455"), "water": "2a555a", "bump": 0.8, "grain": 2.6,
    },
}


def path_offset(x, y):
    """Signed distance across the winding path, which runs from the lower left to the upper right."""
    u, v = x * RIGHT.x + y * RIGHT.y, x * AWAY.x + y * AWAY.y
    return v - (1.7 * math.sin(u * 0.36 + 0.5) - 1.0 + 0.16 * u)


def stream_offset(x, y):
    u, v = x * RIGHT.x + y * RIGHT.y, x * AWAY.x + y * AWAY.y
    return u - (5.6 - 0.35 * v + 0.9 * math.sin(v * 0.55))


def smooth(edge0, edge1, value):
    t = min(1.0, max(0.0, (value - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def height(x, y):
    u, v = x * RIGHT.x + y * RIGHT.y, x * AWAY.x + y * AWAY.y
    h = 0.22 * noise.noise(Vector((x * 0.23, y * 0.23, 0.0))) + 0.05 * noise.noise(Vector((x, y, 3.0)))
    # A ledge at the back left.
    h += 1.3 * smooth(3.4, 4.2, v - 0.45 * u + 0.6 * noise.noise(Vector((x * 0.5, y * 0.5, 7.0))))
    h -= 0.5 * smooth(1.35, 0.55, abs(stream_offset(x, y)))
    return h


class Study:
    def __init__(self, style):
        self.colors = PALETTES[style]
        self.rng = random.Random(5)
        self.scene = kit.Scene()

    def paint(self, name, tones, scale, roughness=0.9, attribute=None, under=None):
        """Three tones in broad patches, broken by finer grain; bumps catch the light."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes["Principled BSDF"]
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Specular IOR Level"].default_value = 0.25
        where = nodes.new("ShaderNodeNewGeometry").outputs["Position"]

        def patches(size, detail):
            node = nodes.new("ShaderNodeTexNoise")
            node.inputs["Scale"].default_value = size
            node.inputs["Detail"].default_value = detail
            node.inputs["Distortion"].default_value = 1.2
            links.new(where, node.inputs["Vector"])
            return node.outputs["Fac"]

        def ramp(source, colors, low, high):
            node = nodes.new("ShaderNodeValToRGB")
            elements = node.color_ramp.elements
            elements[0].position, elements[1].position = low, high
            elements[0].color = kit.linear(colors[0])
            elements[1].color = kit.linear(colors[-1])
            if len(colors) == 3:
                elements.new((low + high) / 2.0).color = kit.linear(colors[1])
            links.new(source, node.inputs["Fac"])
            return node.outputs["Color"]

        def blend(factor, a, b, mode="MIX"):
            node = nodes.new("ShaderNodeMix")
            node.data_type, node.blend_type = "RGBA", mode
            if isinstance(factor, float):
                node.inputs[0].default_value = factor
            else:
                links.new(factor, node.inputs[0])
            links.new(a, node.inputs[6])
            links.new(b, node.inputs[7])
            return node.outputs[2]

        grain = self.colors["grain"]
        color = ramp(patches(scale, 2.0), tones, 0.36, 0.66)
        speckle = ramp(patches(scale * 7.0 * grain, 4.0), ("7a7a7a", "ffffff"), 0.35, 0.65)
        color = blend(min(1.0, 0.4 * grain), color, speckle, "MULTIPLY")
        if attribute:
            mask = nodes.new("ShaderNodeAttribute")
            mask.attribute_name = attribute
            ragged = nodes.new("ShaderNodeMath")
            ragged.operation = "ADD"
            links.new(mask.outputs["Fac"], ragged.inputs[0])
            jitter = nodes.new("ShaderNodeMath")
            jitter.operation = "MULTIPLY_ADD"
            links.new(patches(2.6, 5.0), jitter.inputs[0])
            jitter.inputs[1].default_value, jitter.inputs[2].default_value = 2.2, -1.1
            links.new(jitter.outputs[0], ragged.inputs[1])
            edge = ramp(ragged.outputs[0], ("000000", "ffffff"), 0.4, 0.6)
            other = blend(min(1.0, 0.4 * grain), ramp(patches(scale * 1.7, 3.0), under, 0.36, 0.66), speckle, "MULTIPLY")
            color = blend(edge, color, other)
        links.new(color, shader.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = self.colors["bump"]
        bump.inputs["Distance"].default_value = 0.08
        links.new(patches(5.0 * grain, 6.0), bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        return mat

    def put(self, mesh, location, scale=(1.0, 1.0, 1.0), turn=0.0, tilt=0.0):
        """One more copy of a shared mesh."""
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.location, obj.scale = location, scale
        obj.rotation_euler = (tilt, 0.0, turn)
        self.scene.scene.collection.objects.link(obj)
        return obj

    def mesh(self, bm, mat, shade_smooth=False):
        mesh = bpy.data.meshes.new("shape")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        for polygon in mesh.polygons:
            polygon.use_smooth = shade_smooth
        return mesh

    def on_ground(self, x, y, sink=0.0):
        return Vector((x, y, height(x, y) - sink))

    def spot(self):
        """A random point inside the picture."""
        p = RIGHT * self.rng.uniform(-10.5, 10.5) + AWAY * self.rng.uniform(-11.5, 11.5)
        return p.x, p.y

    def terrain(self):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=420, y_segments=420, size=17.0)
        for v in bm.verts:
            v.co.z = height(v.co.x, v.co.y)
        mesh = self.mesh(bm, self.paint("ground", self.colors["grass"], 0.55, attribute="bare", under=self.colors["dirt"]), True)
        values = mesh.attributes.new("bare", "FLOAT", "POINT")
        for i, v in enumerate(mesh.vertices):
            x, y = v.co.x, v.co.y
            bare = max(smooth(1.9, 0.5, abs(path_offset(x, y))), smooth(1.7, 1.0, abs(stream_offset(x, y))))
            steep = smooth(0.25, 0.6, abs(height(x + 0.15, y - 0.15) - height(x - 0.15, y + 0.15)))
            values.data[i].value = max(bare, steep)
        self.put(mesh, (0, 0, 0))

    def rock_mesh(self, seed, mossy):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        offset = Vector((seed * 7.3, seed * 1.9, 0))
        for v in bm.verts:
            facet = noise.voronoi(v.co * 1.5 + offset)[0][0]
            v.co *= 0.75 + 0.45 * facet + 0.12 * noise.noise(v.co * 3.5 + offset)
        mesh = self.mesh(bm, self.stone)
        if mossy:
            mesh.materials.append(self.moss)
            for polygon in mesh.polygons:
                if polygon.normal.z + 0.35 * noise.noise(polygon.center * 3.0) > 0.72:
                    polygon.material_index = 1
        return mesh

    def stones(self):
        self.stone = self.paint("stone", self.colors["stone"], 1.4)
        self.moss = self.paint("moss", (self.colors["grass"][1], self.colors["moss"]), 3.0, 1.0)
        big = [self.rock_mesh(i, True) for i in range(6)]
        small = [self.rock_mesh(i + 10, False) for i in range(4)]
        rng = self.rng
        # Cliff face under the ledge, and boulders along the water.
        for i in range(260):
            x, y = self.spot()
            slope = abs(height(x + 0.25, y - 0.25) - height(x - 0.25, y + 0.25))
            if slope > 0.45 and height(x, y) > 0.2:
                s = rng.uniform(0.3, 0.62)
                self.put(rng.choice(big), self.on_ground(x, y, 0.1), (s, s, s * rng.uniform(1.0, 1.6)), rng.uniform(0, 6.3))
            elif 0.7 < abs(stream_offset(x, y)) < 1.4:
                s = rng.uniform(0.12, 0.4)
                self.put(rng.choice(big), self.on_ground(x, y, s * 0.3), (s, s, s * 0.7), rng.uniform(0, 6.3))
        # Worn paving on the path, and loose pebbles.
        for i in range(5200):
            x, y = self.spot()
            across = abs(path_offset(x, y))
            if abs(stream_offset(x, y)) < 1.0:
                continue
            if across < 0.95 and noise.noise(Vector((x * 0.6, y * 0.6, 5.0))) > -0.05:
                s = rng.uniform(0.13, 0.25)
                self.put(rng.choice(small), self.on_ground(x, y, 0.0), (s, s * 0.8, 0.045), rng.uniform(0, 6.3))
            elif across < 1.7 or rng.random() < 0.04:
                s = rng.uniform(0.02, 0.07)
                self.put(rng.choice(small), self.on_ground(x, y, 0.01), (s, s, s * 0.6), rng.uniform(0, 6.3))
        # A few boulders in the meadow.
        for u, v, s in ((-6.5, -3.5, 0.75), (-5.6, -3.9, 0.35), (2.4, -5.2, 0.55), (-2.0, 2.6, 0.45), (7.9, 2.0, 0.8)):
            p = RIGHT * u + AWAY * v
            self.put(rng.choice(big), self.on_ground(p.x, p.y, s * 0.2), (s, s * 0.9, s * 0.75), rng.uniform(0, 6.3))

    def clump(self, tone, blades, length, width):
        bm = bmesh.new()
        rng = self.rng
        for _ in range(blades):
            a, lean = rng.uniform(0, math.tau), rng.uniform(0.2, 0.75)
            out = Vector((math.cos(a), math.sin(a), 0))
            side = Vector((-out.y, out.x, 0)) * width
            root = out * rng.uniform(0, 0.09)
            tall = length * rng.uniform(0.6, 1.3)
            middle = root + out * tall * lean * 0.45 + Vector((0, 0, tall * 0.7))
            tip = root + out * tall * lean + Vector((0, 0, tall))
            row = [bm.verts.new(p) for p in (root - side, root + side, middle + side * 0.65, middle - side * 0.65, tip)]
            bm.faces.new(row[:4])
            bm.faces.new((row[3], row[2], row[4]))
        return self.mesh(bm, kit.material(tone, mottle=0.15))

    def plants(self):
        rng = self.rng
        tufts = [self.clump(tone, 26, 0.2, 0.011) for tone in self.colors["blade"] for _ in range(2)]
        reeds = [self.clump(self.colors["blade"][1], 16, 0.55, 0.016) for _ in range(2)]
        broad = [self.clump(self.colors["leaf"][i], 11, 0.34, 0.07) for i in (1, 2)]
        for i in range(7000):
            x, y = self.spot()
            bare = abs(path_offset(x, y)) < 1.15 + 0.4 * noise.noise(Vector((x, y, 9.0))) or abs(stream_offset(x, y)) < 0.85
            if bare:
                continue
            thick = noise.noise(Vector((x * 0.45, y * 0.45, 2.0)))
            if thick > -0.12 or rng.random() < 0.15:
                s = 0.7 + max(0.0, thick) * 1.2
                self.put(rng.choice(tufts), self.on_ground(x, y, 0.02), (s, s, s), rng.uniform(0, 6.3))
            if rng.random() < 0.025:
                s = rng.uniform(0.7, 1.3)
                self.put(rng.choice(broad), self.on_ground(x, y), (s, s, s), rng.uniform(0, 6.3))
            if 0.85 < abs(stream_offset(x, y)) < 1.5 and rng.random() < 0.3:
                self.put(rng.choice(reeds), self.on_ground(x, y), turn=rng.uniform(0, 6.3))
        # Flowers grow in drifts.
        petals = [self.flower(c) for c in (self.colors["blossom"][2], self.colors["blossom"][3], "d8b84a")]
        for _ in range(34):
            x, y = self.spot()
            kind = rng.choice(petals)
            for _ in range(rng.randint(5, 16)):
                fx, fy = x + rng.gauss(0, 0.35), y + rng.gauss(0, 0.35)
                if abs(path_offset(fx, fy)) > 1.2 and abs(stream_offset(fx, fy)) > 1.0:
                    s = rng.uniform(0.7, 1.2)
                    self.put(kind, self.on_ground(fx, fy), (s, s, s), rng.uniform(0, 6.3))

    def flower(self, tone):
        bm = bmesh.new()
        for k in range(5):
            a = math.tau * k / 5
            kit._sphere(bm, Vector((math.cos(a) * 0.035, math.sin(a) * 0.035, 0.17)), 0.028, 1, (1.0, 1.0, 0.45))
        return self.mesh(bm, kit.material(tone, mottle=0.05), True)

    def tree(self, u, v, colors, size, seed):
        rng = random.Random(seed)
        base = RIGHT * u + AWAY * v
        ground = self.on_ground(base.x, base.y, 0.05)
        bark = self.paint("bark%d" % seed, self.colors["bark"], 6.0)
        made = []
        points = [Vector((0, 0, 0))]
        for i in range(1, 5):
            points.append(Vector((rng.uniform(-0.22, 0.22) * i * 0.6, rng.uniform(-0.22, 0.22) * i * 0.6, 0.55 * i)))
        for i in range(4):
            made.append(kit.capsule_bm(points[i], points[i + 1], 0.27 - 0.045 * i, 0.27 - 0.045 * (i + 1)))
        for k in range(6):
            a = math.tau * k / 6 + rng.uniform(-0.3, 0.3)
            reach = rng.uniform(0.5, 0.95)
            knee = Vector((math.cos(a) * reach * 0.45, math.sin(a) * reach * 0.45, 0.12))
            made.append(kit.capsule_bm((0, 0, 0.5), knee, 0.15, 0.1))
            made.append(kit.capsule_bm(knee, (math.cos(a) * reach, math.sin(a) * reach, -0.05), 0.1, 0.025))
        crowns = []
        for i in range(5):
            start = points[rng.choice((2, 3, 4))]
            a = math.tau * i / 5 + rng.uniform(-0.4, 0.4)
            end = start + Vector((math.cos(a) * rng.uniform(0.5, 1.1), math.sin(a) * rng.uniform(0.5, 1.1), rng.uniform(0.3, 0.9)))
            made.append(kit.capsule_bm(start, end, 0.09, 0.035))
            crowns.append((end, rng.uniform(0.45, 0.68)))
        crowns.append((points[4] + Vector((0, 0, 0.45)), 0.75))
        for bm in made:
            self.put(self.mesh(bm, bark, True), ground, (size, size, size))
        # Small clumps around each large one break up the round outline.
        for center, radius in list(crowns):
            for _ in range(5):
                way = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))).normalized()
                crowns.append((center + way * radius * 0.95, radius * rng.uniform(0.3, 0.48)))
        for center, radius in crowns:
            kit.leaves(self.scene, ground + center * size, radius * size, int(1300 * radius * size), 0.07, colors, rng, 0.7)

    def ruins(self):
        rng = self.rng
        def block(p, size, turn, tilt=0.0):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Diagonal((*size, 1.0)))
            bmesh.ops.bevel(bm, geom=bm.edges, offset=0.035, segments=2, affect="EDGES")
            bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
            for v in bm.verts:
                v.co += Vector((noise.noise(v.co * 4 + p), noise.noise(v.co * 4 - p), noise.noise(v.co * 5 + p * 2))) * 0.035
            self.put(self.mesh(bm, self.stone), p, turn=turn, tilt=tilt)

        def column(u, v, drums, lean):
            p = RIGHT * u + AWAY * v
            base = self.on_ground(p.x, p.y, 0.05)
            block(base + Vector((0, 0, 0.14)), (0.82, 0.82, 0.28), math.pi / 4)
            for i in range(drums):
                block(base + Vector((lean * i * 0.03, 0, 0.53 + i * 0.5)), (0.5, 0.5, 0.48), math.pi / 4 + rng.uniform(-0.12, 0.12))
            if drums > 3:
                block(base + Vector((0, 0, 0.42 + drums * 0.5)), (0.7, 0.7, 0.22), math.pi / 4)

        column(-3.7, 1.7, 4, 0.0)
        column(-1.5, 2.3, 2, 1.0)
        # Low broken wall and fallen blocks.
        for i in range(9):
            p = RIGHT * (0.0 + i * 0.52) + AWAY * (2.9 + i * 0.05)
            for level in range(max(1, int(3 - abs(i - 2) * 0.6 + rng.random()))):
                block(self.on_ground(p.x, p.y) + Vector((0, 0, 0.16 + level * 0.31)), (0.5, 0.36, 0.3),
                      math.pi / 4 + rng.uniform(-0.08, 0.08))
        for _ in range(10):
            p = RIGHT * rng.uniform(-3.5, 3.5) + AWAY * rng.uniform(1.4, 2.4)
            block(self.on_ground(p.x, p.y, 0.05), (rng.uniform(0.25, 0.5), 0.3, 0.24), rng.uniform(0, 3.1), rng.uniform(-0.3, 0.3))

    def water(self):
        mat = bpy.data.materials.new("water")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        shader = nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = kit.linear(self.colors["water"])
        shader.inputs["Roughness"].default_value = 0.08
        shader.inputs["Alpha"].default_value = 0.82
        ripples = nodes.new("ShaderNodeTexNoise")
        ripples.inputs["Scale"].default_value = 3.0
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], ripples.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.12
        links.new(ripples.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        # A ribbon that follows the stream bed.
        bm = bmesh.new()
        rows = []
        for i in range(121):
            v = -15.0 + i * 0.25
            u = 5.6 - 0.35 * v + 0.9 * math.sin(v * 0.55)
            row = []
            for side in (-1.15, 1.15):
                p = RIGHT * (u + side) + AWAY * v
                middle = RIGHT * u + AWAY * v
                row.append(bm.verts.new((p.x, p.y, height(middle.x, middle.y) + 0.24)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            bm.faces.new((a[0], a[1], b[1], b[0]))
        self.put(self.mesh(bm, mat, True), (0, 0, 0))

    def light(self, style):
        scene = self.scene.scene
        key, fill = bpy.data.objects["key"], bpy.data.objects["rim"]
        towards = -0.75 * RIGHT + 0.15 * -AWAY + Vector((0, 0, 0.62 if style == "painted" else 0.5))
        key.rotation_euler = towards.normalized().to_track_quat("Z", "Y").to_euler()
        sky = scene.world.node_tree.nodes["Background"]
        if style == "painted":
            key.data.color, key.data.energy, key.data.angle = (1.0, 0.86, 0.62), 4.6, math.radians(6)
            fill.data.color, fill.data.energy = (0.45, 0.65, 1.0), 2.0
            sky.inputs["Color"].default_value = (0.3, 0.48, 0.9, 1.0)
            sky.inputs["Strength"].default_value = 0.65
        else:
            key.data.color, key.data.energy, key.data.angle = (1.0, 0.85, 0.65), 7.0, math.radians(2)
            fill.data.color, fill.data.energy = (0.55, 0.72, 0.95), 2.0
            sky.inputs["Color"].default_value = (0.45, 0.55, 0.75, 1.0)
            sky.inputs["Strength"].default_value = 0.75


def main():
    style, out = sys.argv[sys.argv.index("--") + 1:][:2]
    study = Study(style)
    study.terrain()
    study.stones()
    study.water()
    study.ruins()
    study.plants()
    leaf, blossom = study.colors["leaf"], study.colors["blossom"]
    for u, v, colors, size, seed in ((-7.6, 1.2, leaf, 1.15, 1), (-4.6, 7.2, blossom, 1.0, 2), (2.0, 7.0, leaf, 1.1, 3),
                                     (7.4, 6.0, blossom, 0.9, 4), (-8.3, -7.4, leaf, 0.95, 5), (8.4, -6.6, leaf, 1.0, 6),
                                     (-0.8, 9.8, leaf, 1.2, 7)):
        study.tree(u, v, colors, size, seed)
    study.light(style)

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
