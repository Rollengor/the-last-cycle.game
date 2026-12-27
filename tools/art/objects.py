"""The things that Springlands adds to the valley: more trees, and what stands in its zones.
Used by map.py. The older models stay in map.py, unchanged.
"""

import math
import random

import bmesh
from mathutils import Matrix, Vector

import render as kit

LEAF_DARK = ("22402c", "33553a", "4c6e42", "6a8a4e")
LEAF_PALE = ("66803a", "8aa046", "aebc55", "c9cf72")
LEAF_BROAD = ("3a5228", "54702e", "748c38", "98a748")


def build(study, models):
    rng = random.Random(17)

    def add(bm, color, glow=0.0, roughness=0.85, mottle=0.2, scale=12.0, smooth=True):
        study.scene.add(bm, kit.material(color, roughness, mottle, scale, glow), smooth)

    def stick(a, c, ra, rc, color, glow=0.0):
        add(kit.capsule_bm(a, c, ra, rc), color, glow)

    def box(center, size, color, turn=0.0, tilt=0.0, glow=0.0):
        rot = Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
        add(kit.box_bm(center, size, rot), color, glow, smooth=False)

    def cards(points, tones, size):
        """Loose leaves: flat diamonds turned every way, lighter on top."""
        clumps = [bmesh.new() for _ in tones]
        for center, radius, count, squash in points:
            for _ in range(count):
                way = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
                p = Vector(center) + Vector((way.x, way.y, way.z * squash)) * radius * rng.uniform(0.25, 1.1)
                light = way.z * 0.7 + rng.uniform(-0.5, 0.5)
                bm = clumps[min(len(tones) - 1, max(0, int((light + 0.8) / 1.6 * len(tones))))]
                turn = Matrix.Rotation(rng.uniform(0, math.tau), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.7, 0.7), 3, "X")
                s = size * rng.uniform(0.7, 1.3)
                corners = ((-s, 0, 0), (0, -s * 0.55, 0), (s, 0, 0), (0, s * 0.55, 0))
                bm.faces.new([bm.verts.new(p + turn @ Vector(c)) for c in corners])
        for bm, tone in zip(clumps, tones):
            add(bm, tone, mottle=0.12, smooth=False)

    def spruce(height, spread, tones):
        stick((0, 0, 0), (0, 0, height * 0.9), 0.14, 0.02, "3a2d22")
        tiers = int(height / 0.27)
        clumps = []
        for i in range(tiers):
            f = i / (tiers - 1)
            z = 0.55 + f * (height - 0.65)
            wide = spread * (1.0 - f) ** 0.85 + 0.12
            for k in range(7):
                a = math.tau * k / 7 + i * 0.9 + rng.uniform(-0.2, 0.2)
                tip = (math.cos(a) * wide, math.sin(a) * wide, z - 0.18)
                stick((0, 0, z + 0.05), tip, 0.035, 0.008, "3a2d22")
                for t in (0.45, 0.75, 1.0):
                    at = (tip[0] * t, tip[1] * t, z + 0.05 - 0.23 * t)
                    clumps.append((at, 0.11 + wide * 0.16, 34, 0.35))
        clumps.append(((0, 0, height), 0.13, 90, 1.4))
        cards(clumps, tones, 0.05)

    def birch():
        points = [(0, 0, 0), (0.05, -0.03, 0.9), (-0.04, 0.03, 1.7), (0.05, 0.0, 2.5), (0.0, 0.0, 3.0)]
        for k, (a, c) in enumerate(zip(points, points[1:])):
            stick(a, c, 0.12 - k * 0.022, 0.1 - k * 0.022, "d8d5c8")
            for _ in range(6):
                t = rng.random()
                p = Vector(a).lerp(Vector(c), t)
                turn = rng.uniform(0, math.tau)
                r = 0.12 - k * 0.022
                box(p + Vector((math.cos(turn) * r, math.sin(turn) * r, 0)), (0.07, 0.07, 0.025), "3b3833", turn)
        clumps = []
        for k in range(16):
            a, z = rng.uniform(0, math.tau), rng.uniform(1.5, 3.2)
            out = rng.uniform(0.25, 0.75) * (1.2 - abs(z - 2.3) / 2.0)
            tip = (math.cos(a) * out, math.sin(a) * out, z)
            stick((0, 0, z - 0.45), tip, 0.028, 0.006, "8a857a")
            clumps.append((tip, rng.uniform(0.18, 0.3), 110, 0.8))
        cards(clumps, LEAF_PALE, 0.045)

    def oak():
        stick((0, 0, 0), (0.05, 0, 1.0), 0.27, 0.19, "4a3a2b")
        for k in range(5):
            a = math.tau * k / 5
            stick((0, 0, 0.35), (math.cos(a) * 0.62, math.sin(a) * 0.62, -0.02), 0.12, 0.02, "4a3a2b")
        clumps = [((0.0, 0.0, 2.55), 0.62, 520, 0.7)]
        for k in range(7):
            a = math.tau * k / 7 + rng.uniform(-0.3, 0.3)
            tip = (math.cos(a) * 0.95, math.sin(a) * 0.95, rng.uniform(1.65, 2.3))
            knee = (tip[0] * 0.45, tip[1] * 0.45, 1.5)
            stick((0.05, 0, 0.95), knee, 0.12, 0.07, "4a3a2b")
            stick(knee, tip, 0.07, 0.025, "4a3a2b")
            clumps.append((tip, rng.uniform(0.42, 0.55), 330, 0.7))
        cards(clumps, LEAF_BROAD, 0.065)

    def well():
        for row in range(3):
            for k in range(11):
                a = math.tau * (k + row * 0.5) / 11
                box((math.cos(a) * 0.4, math.sin(a) * 0.4, 0.11 + row * 0.19), (0.19, 0.25, 0.18),
                    rng.choice(("8b877c", "7d7a72", "97938a")), a)
        add(kit.capsule_bm((0, 0, 0.3), (0, 0, 0.3), 0.3, 0.3), "1f3f46", roughness=0.2)
        for side in (-1.0, 1.0):
            box((side * 0.44, 0, 0.75), (0.09, 0.09, 1.3), "5d3f28")
        stick((-0.44, 0, 1.12), (0.44, 0, 1.12), 0.035, 0.035, "664c32")
        for side in (-1.0, 1.0):
            for k in range(4):
                f = (k + 0.5) / 4
                box((0, side * 0.34 * (1 - f), 1.38 + 0.3 * f), (1.14, 0.13, 0.04),
                    rng.choice(("5e6468", "545a5f", "687074")), 0.0, -side * math.atan2(0.3, 0.34))
        stick((0.05, 0, 1.12), (0.05, 0, 0.82), 0.008, 0.008, "a89878")
        box((0.05, 0, 0.74), (0.17, 0.17, 0.17), "6e4a2c")

    def tent():
        ridge = ((-0.55, 0, 1.15), (0.55, 0, 1.15))
        for side in (-1.0, 1.0):
            bm = bmesh.new()
            points = [ridge[0], ridge[1], (0.62, side * 0.72, 0.02), (-0.62, side * 0.72, 0.02)]
            bm.faces.new([bm.verts.new(p) for p in points])
            add(bm, "a89468" if side < 0 else "96845c", mottle=0.22, scale=5.0, smooth=False)
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((-0.55, -0.7, 0.02), (-0.55, 0.7, 0.02), (-0.55, 0, 1.12))])
        add(bm, "5a4c36", smooth=False)
        for x in (-0.6, 0.6):
            stick((x, 0, 0), (x, 0, 1.28), 0.03, 0.025, "5d3f28")
            for side in (-1.0, 1.0):
                stick((x, 0, 1.2), (x * 1.35, side * 0.85, 0.02), 0.008, 0.008, "c9bda0")
        stick(*ridge, 0.035, 0.035, "5d3f28")
        box((0.62, -0.3, 0.06), (0.3, 0.34, 0.11), "7a3d33", 0.3)

    def campfire():
        for k in range(9):
            a = math.tau * k / 9
            add(kit.capsule_bm((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.04), (math.cos(a + 0.2) * 0.3, math.sin(a + 0.2) * 0.3, 0.04),
                               0.07, 0.06), rng.choice(("7d7a72", "625f58")), smooth=False)
        add(kit.capsule_bm((0, 0, 0.02), (0, 0, 0.02), 0.2, 0.2), "2c2723")
        for k in range(4):
            a = math.tau * k / 4 + 0.4
            stick((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.04), (0, 0, 0.17), 0.045, 0.035, "33241a")
        for x, y, z, r in ((0, 0, 0.14, 0.09), (0.06, -0.04, 0.1, 0.06), (-0.05, 0.05, 0.11, 0.055)):
            stick((x, y, z), (x * 0.4, y * 0.4, z + r * 2.4), r, 0.008, "ff7a22", 3.2)
            stick((x, y, z), (x, y, z + r), r * 0.6, 0.008, "ffd45a", 4.0)

    def crystal(variant):
        r = random.Random(40 + variant)
        for k in range(6):
            a = math.tau * k / 6 + r.uniform(-0.3, 0.3)
            out = 0.0 if k == 0 else r.uniform(0.14, 0.26)
            tall = 1.05 if k == 0 else r.uniform(0.28, 0.66)
            base = Vector((math.cos(a) * out, math.sin(a) * out, 0))
            lean = Vector((math.cos(a) * out * 0.9, math.sin(a) * out * 0.9, tall))
            bm = bmesh.new()
            wide = 0.05 + tall * 0.1
            rings = []
            for at, w in ((base, wide), (base + lean * 0.72, wide * 0.85)):
                rings.append([bm.verts.new(at + Vector((math.cos(math.tau * i / 5) * w, math.sin(math.tau * i / 5) * w, 0))) for i in range(5)])
            tip = bm.verts.new(base + lean)
            for i in range(5):
                bm.faces.new((rings[0][i], rings[0][(i + 1) % 5], rings[1][(i + 1) % 5], rings[1][i]))
                bm.faces.new((rings[1][i], rings[1][(i + 1) % 5], tip))
            add(bm, r.choice(("7b3a96", "8e44ad", "a14fc4")), glow=0.45, roughness=0.15, mottle=0.3, scale=9.0, smooth=False)
        for _ in range(7):
            x, y = r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3)
            add(kit.capsule_bm((x, y, 0.02), (x + 0.04, y, 0.03), 0.07, 0.04), "3a2b3e", smooth=False)

    def roots():
        """A knot of thick roots filling one tile."""
        r = random.Random(12)
        for k in range(11):
            start = Vector((r.uniform(-0.55, 0.55), r.uniform(-0.55, 0.55), -0.05))
            end = Vector((-start.x + r.uniform(-0.25, 0.25), -start.y + r.uniform(-0.25, 0.25), -0.05))
            top = (start + end) / 2 + Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), r.uniform(0.35, 0.85)))
            path = [start, start.lerp(top, 0.6) + Vector((0, 0, 0.12)), top, end.lerp(top, 0.55) + Vector((0, 0, 0.1)), end]
            w = r.uniform(0.07, 0.12)
            color = r.choice(("5c4330", "4c372a", "6b4c30"))
            for i, (a, c) in enumerate(zip(path, path[1:])):
                stick(a, c, w * (1 - i * 0.12), w * (1 - (i + 1) * 0.12), color)
            if k % 3 == 0:
                stick(top, top + Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0.3)), 0.03, 0.004, color)
        cards([((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0.3, 0.75)), 0.14, 45, 0.7) for _ in range(5)],
              ("5a7a30", "7fae3e"), 0.04)

    def chest(opened):
        box((0, 0, 0.17), (0.62, 0.42, 0.3), "7a5532")
        for x in (-0.25, 0.25):
            box((x, 0, 0.17), (0.06, 0.45, 0.33), "8f7b45")
        if opened:
            box((0, 0, 0.3), (0.54, 0.34, 0.06), "1f1710")
            for _ in range(26):
                p = (rng.uniform(-0.2, 0.2), rng.uniform(-0.11, 0.11), rng.uniform(0.32, 0.36))
                add(kit.capsule_bm(p, p, 0.035, 0.035), "f0c84a", glow=0.6, roughness=0.3)
            box((0, 0.3, 0.46), (0.62, 0.1, 0.34), "6b4a2c", tilt=-0.25)
        else:
            stick((-0.29, 0, 0.32), (0.29, 0, 0.32), 0.17, 0.17, "8a6238")
            for x in (-0.25, 0.25):
                stick((x - 0.025, 0, 0.32), (x + 0.025, 0, 0.32), 0.19, 0.19, "8f7b45")
            box((0, -0.22, 0.28), (0.11, 0.05, 0.13), "d8b64a", glow=0.35)

    def journal():
        box((0, 0, 0.04), (0.3, 0.38, 0.06), "6e3c2e", 0.5)
        box((0.012, 0, 0.075), (0.26, 0.34, 0.035), "e8dcb8", 0.5, glow=0.25)
        box((0.14, -0.2, 0.02), (0.2, 0.25, 0.008), "e8dcb8", -0.35, glow=0.2)
        for k in range(5):
            stick((-0.07, -0.08 + k * 0.045, 0.097), (0.07, -0.01 + k * 0.045, 0.097), 0.006, 0.006, "54463a")

    def inscription():
        box((0, 0, 0.06), (0.74, 0.34, 0.12), "625f58")
        box((0, 0, 0.56), (0.56, 0.17, 0.92), "8b877c", tilt=0.04)
        box((0, 0.0, 1.05), (0.4, 0.16, 0.1), "7d7a72", tilt=0.04)
        for row in range(5):
            x = -0.19
            while x < 0.17:
                w = rng.uniform(0.035, 0.09)
                box((x + w / 2, -0.095 + row * 0.006, 0.86 - row * 0.13), (w, 0.012, 0.035), "7fe3c8", glow=1.1)
                x += w + 0.03
        cards([((-0.25, -0.1, 0.2), 0.14, 80, 0.8), ((0.24, -0.08, 0.14), 0.1, 50, 0.8)], ("4a6a2a", "6d8c36"), 0.035)

    made = {}
    for name, make in (
            ("tree_c0", lambda: spruce(3.5, 0.95, LEAF_DARK)), ("tree_c1", lambda: spruce(2.7, 0.8, LEAF_DARK)),
            ("tree_c2", birch), ("tree_c3", oak), ("well0", well), ("tent0", tent), ("fire0", campfire),
            ("crystal0", lambda: crystal(0)), ("crystal1", lambda: crystal(1)), ("roots0", roots),
            ("chest0", lambda: chest(False)), ("chest1", lambda: chest(True)), ("journal0", journal),
            ("stone0", inscription)):
        made[name] = models.build(make)
    return made


# Name to width, height, and the row where the ground position lands. Must match DROPS in world/zone.gd.
SIZES = {"well": (130, 150, 112.0), "tent": (200, 170, 128.0), "fire": (80, 100, 70.0), "crystal": (100, 150, 120.0),
         "roots": (190, 150, 110.0), "chest": (90, 80, 58.0), "journal": (60, 60, 45.0), "stone": (100, 140, 112.0)}
