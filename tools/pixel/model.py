"""Models creatures from faceted stones in code and renders them into pixel art sheets.

A creature is a script beside this one (golem_model.py is the reference): it registers its parts with
rock() and child(), says in scene(animation, frame) where they are, and calls run(). The light comes
from straight above and from the camera, never from one side, and the contact shadow spreads evenly
around the body. Creatures are seen from straight above, facing down, and the game turns the one drawing
(directions=1, elevation=90 degrees); the golem, drawn before that rule, has 8 rows and a tilted camera.
The rules of the look are in .claude/skills/creature-model/SKILL.md.

The scene returns (placed, extra): placed is part name -> (position, rotation), and extra holds
"eyes" and "glow" (0 hides them), "flash" (0 to 1), "dust" (a list of (position, radius)) and, for
anything other than grit, "dust_colours".

A creature that leaves the ground also gives "lift", the pixels it is drawn above its shadow. Its sheets
then have two rows, the body and the shadow apart, and NAME.json lists the lift of every frame: the
shadow stays on the ground, narrower and fainter the higher the body is.

"even" spreads the shadow from the drawn outline, the same on every side, instead of from where the parts
stand: a drawing made with the camera tilted needs it, because the game turns it, shadow and all.

"casts" names the parts that throw a shadow (all of them when it is absent), "spread" below 1 draws that
shadow tighter, and "dust_style": "fluff" draws the dust as dandelion seeds.
"""
import json
import math
import multiprocessing
import pathlib
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

FRAME = 192                  # pixels, square; each creature sets its own through run()
CONTACT = 16                 # parts lower than this press a dark shadow under themselves
SHADOW = 1.0                 # how strong the shadow is, against the golem's
ORIGIN = (96, 124)           # where the ground point under the creature lands in a frame
SS = 3                       # samples per pixel, each way
ELEVATION = math.radians(48)
SE, CE = math.sin(ELEVATION), math.cos(ELEVATION)
VIEW = (0.0, CE, SE)         # toward the camera
DIRECTIONS = 8
SHEETS = pathlib.Path(__file__).resolve().parents[2] / "assets/topdown"

# ---------------------------------------------------------------- vectors
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def lerp(a, b, t): return add(a, mul(sub(b, a), t))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def apply(m, v): return (dot(m[0], v), dot(m[1], v), dot(m[2], v))


def matmul(a, b):
    cols = list(zip(*b))
    return tuple(tuple(dot(row, c) for c in cols) for row in a)


def rot(axis, angle):
    x, y, z = unit(axis)
    c, s = math.cos(angle), math.sin(angle)
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y),
            (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- meshes
def clip(faces, n, d):
    """Cuts a convex solid by a plane, keeping dot(n, p) <= d."""
    out, rim = [], []
    for face in faces:
        kept = []
        for i, a in enumerate(face):
            b = face[(i + 1) % len(face)]
            da, db = dot(n, a) - d, dot(n, b) - d
            if da <= 0:
                kept.append(a)
            if da * db < 0:
                cut = lerp(a, b, da / (da - db))
                kept.append(cut)
                rim.append(cut)
        if len(kept) >= 3:
            out.append(kept)
    unique = []
    for q in rim:
        if all(math.dist(q, o) > 1e-6 for o in unique):
            unique.append(q)
    if len(unique) >= 3:
        middle = mul(tuple(map(sum, zip(*unique))), 1 / len(unique))
        u = unit(sub(unique[0], middle))
        v = cross(n, u)
        unique.sort(key=lambda q: math.atan2(dot(sub(q, middle), v), dot(sub(q, middle), u)))
        out.append(unique)
    return out


def mesh(radii, seed, cuts=9, rough=.16, front=False):
    """A weathered stone: a block with tilted sides and bevelled edges and corners. Every face is flat.
    With front, the side that faces forward stays upright, to carry the eyes or the core."""
    rng = random.Random(seed)
    x, y, z = radii
    big = 2 * max(radii)
    corners = [(i, j, k) for i in (-big, big) for j in (-big, big) for k in (-big, big)]
    faces = []
    for axis in range(3):
        for side in (-big, big):
            face = [c for c in corners if c[axis] == side]
            u, v = [a for a in range(3) if a != axis]
            face.sort(key=lambda c: math.atan2(c[v], c[u]))
            normal = cross(sub(face[1], face[0]), sub(face[2], face[0]))
            faces.append(face if normal[axis] * side > 0 else face[::-1])
    for axis in range(3):
        for side in (-1, 1):
            flat = front and axis == 1 and side == 1
            n = [0 if flat else rng.uniform(-rough, rough) for _ in range(3)]
            n[axis] = side
            n = unit(n)
            faces = clip(faces, n, abs(n[axis]) * radii[axis])
    if cuts:       # a bevel along every edge and corner takes the squareness off
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    used = abs(i) + abs(j) + abs(k)
                    if used < 2:
                        continue
                    n = unit(tuple(side / radius * rng.uniform(.8, 1.25) for side, radius in zip((i, j, k), radii)))
                    reach = abs(n[0]) * x + abs(n[1]) * y + abs(n[2]) * z
                    faces = clip(faces, n, reach * (rng.uniform(.79, .84) if used == 2 else rng.uniform(.72, .80)))
        for axis in range(3):
            for side in (-1, 1):
                for other in ((axis + 1) % 3, (axis + 2) % 3):
                    for way in (-1, 1):
                        n = [0.0, 0.0, 0.0]
                        n[axis], n[other] = side / radii[axis], way * .42 / radii[other]
                        n = unit(n)
                        if front and n[1] > .7:
                            continue
                        reach = abs(n[0]) * x + abs(n[1]) * y + abs(n[2]) * z
                        faces = clip(faces, n, reach * rng.uniform(.89, .94))
    done = 0
    while done < cuts:
        n = unit((rng.choice((-1, 1)) * rng.uniform(.2, 1), rng.choice((-1, 1)) * rng.uniform(.2, 1),
                  rng.choice((-1, 1)) * rng.uniform(.0, 1)))
        if front and n[1] > .5:
            continue
        reach = abs(n[0]) * x + abs(n[1]) * y + abs(n[2]) * z
        faces = clip(faces, n, reach * rng.uniform(.81, .92))
        done += 1
    out = []
    for face in faces:
        normal = (0.0, 0.0, 0.0)
        for i in range(1, len(face) - 1):
            normal = add(normal, cross(sub(face[i], face[0]), sub(face[i + 1], face[0])))
        if dot(normal, normal) > 1e-8:
            out.append((face, unit(normal)))
    return out


def tube(spine, radii, sides=10, seed=0, jitter=.0):
    """A faceted body along a line of points, for flesh, horns and limbs: at each point a ring with a
    half width and a half height. Faces are flat, like the stones'; both ends are closed."""
    rng = random.Random(seed)
    rings = []
    for i, (at, (wide, high)) in enumerate(zip(spine, radii)):
        along = unit(sub(spine[min(i + 1, len(spine) - 1)], spine[max(i - 1, 0)]))
        across = cross(along, (0, 0, 1))
        across = unit(across) if dot(across, across) > 1e-6 else (1.0, 0.0, 0.0)
        up = cross(across, along)
        ring = []
        for k in range(sides):
            a = math.tau * (k + .5) / sides
            grow = 1 + rng.uniform(-jitter, jitter)
            ring.append(add(at, add(mul(across, math.cos(a) * wide * grow), mul(up, math.sin(a) * high * grow))))
        rings.append(ring)
    faces = []
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        inside = lerp(spine[i], spine[i + 1], .5)
        faces += [([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], inside) for k in range(sides)]
    faces += [(rings[0], spine[1]), (rings[-1], spine[-2])]
    out = []
    for face, inside in faces:
        normal = (0.0, 0.0, 0.0)
        for i in range(1, len(face) - 1):
            normal = add(normal, cross(sub(face[i], face[0]), sub(face[i + 1], face[0])))
        if dot(normal, normal) < 1e-8:
            continue
        middle = mul(tuple(map(sum, zip(*face))), 1 / len(face))
        if dot(normal, sub(middle, inside)) < 0:
            face, normal = face[::-1], mul(normal, -1)
        out.append((face, unit(normal)))
    return out


def extent(shape):
    return [v for face, _ in shape for v in face]


# ---------------------------------------------------------------- materials and parts
STONE, DARK, MOSS, CORE, IRIS, HIDE, BRISTLE, SNOUT, TUSK, HOOF, CHITIN, MARK, WEB, LIMB, CAP, STALK, PELT, CRYSTAL, HORN = range(19)
RAMPS = {
    STONE: ["1d1c23", "2b2a32", "3c3a42", "504d53", "666266", "7e7979", "97918d", "b0a9a0"],
    DARK: ["18171e", "23222a", "302e37", "403d45", "524e54", "656064", "7a7475", "8f8886"],
    MOSS: ["121f20", "192c27", "233b2c", "2e4a30", "3b5a33", "4a6a37", "5b7b3c", "6f8c44"],
    IRIS: ["8a3c0c", "b25a0e", "d67e12", "ee9c18", "ffb624", "ffcc3c", "ffe066", "fff09a"],
    CORE: ["7a2a10", "a8430f", "d6660f", "f28c14", "ffb224", "ffd142", "ffe97a", "fff8c4"],
    HIDE: ["1a1417", "281e20", "392b29", "4b3932", "5e483c", "725948", "876c56", "9d8268"],
    BRISTLE: ["100d12", "19151a", "241d21", "302628", "3d3031", "4b3c3a", "5a4944", "6b5850"],
    SNOUT: ["241519", "361f23", "4a2c2f", "603b3c", "774c4a", "8d605a", "a2746b", "b68a7e"],
    TUSK: ["4a3f36", "665847", "83735b", "a08f70", "bbaa87", "d2c29f", "e5d8b8", "f3ead0"],
    HOOF: ["0e0c10", "151217", "1e1a1f", "282327", "332d30", "40383a", "4e4546", "5e5453"],
    CHITIN: ["0e0d13", "16141d", "201c28", "2b2634", "383141", "473e4e", "584d5c", "6c5f6c"],
    LIMB: ["141119", "201c28", "2e2938", "3e3849", "51495a", "665c6c", "7d7280", "958995"],
    CAP: ["16080b", "270c11", "3a1218", "501a1d", "662322", "7c2d27", "92392e", "a84a38"],
    STALK: ["1f1c1a", "302b25", "433c32", "575042", "6c6451", "817961", "968e73", "aca388"],
    PELT: ["17141a", "221e26", "302b34", "413b44", "544e55", "696267", "807878", "978e8a"],
    CRYSTAL: ["12343a", "1b4f55", "266d70", "358c8a", "4caaa2", "6fc6ba", "9bded0", "cdf3e6"],
    HORN: ["241a17", "362822", "4b382d", "634a39", "7c5f47", "967758", "af916c", "c6aa82"],
    MARK: ["2e1012", "4a1716", "6a211a", "8a2e1e", "a84224", "c25c2c", "d67c3c", "e8a054"],
    WEB: ["6a6a78", "85858f", "a0a0a8", "babcc0", "d0d2d4", "e2e4e4", "f0f0ee", "fbfbf8"],
}
# how much a material is speckled: in patches of two pixels, and pixel by pixel
TEXTURE = {MOSS: (.30, .14), HIDE: (.12, .10), BRISTLE: (.20, .16), CHITIN: (.10, .08), LIMB: (.08, .06), CAP: (.07, .05), STALK: (.08, .08),
           PELT: (.14, .12), HORN: (.14, .12)}
EMISSIVE = {CORE, IRIS}

ROCKS = {}      # name -> (material, mesh)
CHILDREN = {}   # parent -> [(name, offset, tag)]


def rock(name, material, radii, seed, **kw):
    ROCKS[name] = (material, mesh(radii, seed, **kw))


def solid(name, material, shape, parent=None, offset=(0, 0, 0), tag=""):
    """Registers a shape made with tube(), loose or fixed to a parent."""
    ROCKS[name] = (material, shape)
    if parent:
        CHILDREN.setdefault(parent, []).append((name, offset, tag))


def child(parent, name, material, offset, radii, seed, tag="", **kw):
    rock(name, material, radii, seed, **kw)
    CHILDREN.setdefault(parent, []).append((name, offset, tag))


def hash_(text):
    return sum(ord(c) * (n + 3) for n, c in enumerate(text))


def blend(a, b, t):
    """Between two rotations, kept square."""
    if t <= 0:
        return a
    if t >= 1:
        return b
    m = [lerp(a[i], b[i], t) for i in range(3)]
    x = unit(m[0])
    y = unit(sub(m[1], mul(x, dot(m[1], x))))
    return (x, y, cross(x, y))


def footprint(name):
    return max(math.hypot(v[0], v[1]) for v in extent(ROCKS[name][1]))


def scatter(names, heaps, radius):
    """Where each piece of a fallen body comes to rest: around one of the heaps, inside the radius, big ones
    first, barely overlapping. Lopsided heaps keep any circle from showing."""
    rng = random.Random(8)
    spots = {}
    for n, name in enumerate(sorted(names, key=lambda n: -footprint(n))):
        size = footprint(name)
        best, best_gap = None, -1e9
        for _ in range(40):
            centre = heaps[n % len(heaps)]
            at = (centre[0] + rng.gauss(0, 11), centre[1] + rng.gauss(0, 9))
            if math.hypot(*at) > radius:
                continue
            gap = min((math.dist(at, o) - (size + other) * .72 for o, other in spots.values()), default=1.0)
            if gap > best_gap:
                best, best_gap = at, gap
            if gap > rng.uniform(-2, 6):
                break
        spots[name] = (best or centre, size)
    return {name: at for name, (at, _) in spots.items()}


# ---------------------------------------------------------------- rendering
def render(job):
    global FRAME, ORIGIN, SE, CE, VIEW, SHADOW
    scene, FRAME, ORIGIN, contact_below, directions, elevation, scale, SHADOW, anim, i, row = job
    SE, CE = math.sin(elevation), math.cos(elevation)
    VIEW = (0.0, CE, SE)
    placed, extra = scene(anim, i)
    extra["dust"] = [(mul(at, scale), radius * scale) for at, radius in extra["dust"]]
    # a single row faces down the screen and is turned by the game
    yaw = rot((0, 0, 1), math.tau * row / directions - math.pi / 2) if directions > 1 else IDENTITY
    size = FRAME * SS
    depth = [-1e9] * (size * size)
    mat = [-1] * (size * size)
    lum = [0.0] * (size * size)
    part = [0] * (size * size)
    shadow = Image.new("L", (FRAME, FRAME))
    pen = ImageDraw.Draw(shadow)
    contact = Image.new("L", (FRAME, FRAME))
    press = ImageDraw.Draw(contact)

    bodies = []      # name, material, world centre, rotation, group
    for group, (name, (spot, turn)) in enumerate(placed.items()):
        bodies.append((name, spot, turn, group))
        for sub_name, offset, tag in CHILDREN.get(name, []):
            if (tag == "eye" and extra["eyes"] <= 0) or (tag == "core" and extra["glow"] <= 0):
                continue
            own = turn
            if tag == "eye":
                own = matmul(turn, rot((0, 1, 0), .32 if sub_name.endswith("l") else -.32))
            bodies.append((sub_name, add(spot, apply(turn, offset)), own, group))

    for name, spot, turn, group in bodies:
        material, shape = ROCKS[name]
        full = matmul(yaw, turn)
        centre = apply(yaw, spot)
        grain = random.Random(hash_(name))
        tone = grain.uniform(-.04, .03) if material in (STONE, DARK) else 0.0
        rough = {STONE: .035, DARK: .035, MOSS: .08}.get(material, 0.0)
        ground, lowest = [], 1e9
        for face, normal in shape:
            n = apply(full, normal)
            # sky above, a fill from the camera and a little bounce from the ground: nothing from a side
            shade = (.19 + .45 * max(0.0, n[2]) + .30 * max(0.0, dot(n, VIEW)) + .08 * (n[2] * .5 + .5)
                     + .07 * max(0.0, -n[2]) + tone + grain.uniform(-rough, rough))
            points = []
            for v in face:
                w = mul(add(apply(full, v), centre), scale)
                lowest = min(lowest, w[2])
                points.append(((ORIGIN[0] + w[0]) * SS, (ORIGIN[1] + w[1] * SE - w[2] * CE) * SS,
                               w[1] * CE + w[2] * SE))
                ground.append((ORIGIN[0] + w[0], ORIGIN[1] + w[1] * SE))
            for k in range(1, len(points) - 1):
                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = points[0], points[k], points[k + 1]
                area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                if area <= 1e-9:       # facing away
                    continue
                left = max(0, int(min(x0, x1, x2)))
                right = min(size - 1, int(max(x0, x1, x2)) + 1)
                top = max(0, int(min(y0, y1, y2)))
                bottom = min(size - 1, int(max(y0, y1, y2)) + 1)
                for py in range(top, bottom + 1):
                    fy = py + .5
                    base = py * size
                    for px in range(left, right + 1):
                        fx = px + .5
                        u = ((x1 - fx) * (y2 - fy) - (x2 - fx) * (y1 - fy)) / area
                        if u < -1e-6:
                            continue
                        v = ((x2 - fx) * (y0 - fy) - (x0 - fx) * (y2 - fy)) / area
                        if v < -1e-6 or u + v > 1.000001:
                            continue
                        z = u * z0 + v * z1 + (1 - u - v) * z2
                        at = base + px
                        if z > depth[at]:
                            depth[at] = z
                            mat[at] = material
                            lum[at] = shade
                            part[at] = group
        if material not in (CORE, IRIS, WEB) and name in extra.get("casts", (name,)):   # light and thread cast none
            spread = extra.get("spread", 1.0)
            if spread != 1.0:
                mx, my = (sum(c) / len(ground) for c in zip(*ground))
                ground = [(mx + (x - mx) * spread, my + (y - my) * spread) for x, y in ground]
            weight = int(255 * max(.25, 1 - max(0.0, lowest) / 90))
            pen.polygon(hull(ground), fill=weight)
            if lowest < contact_below:
                press.polygon(hull(ground), fill=255)

    return (anim, i, row), compose(depth, mat, lum, part, shadow, contact, extra, yaw)


def hull(points):
    points = sorted(points)

    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                    - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return half(points) + half(points[::-1])


def compose(depth, mat, lum, part, shadow, contact, extra, yaw):
    """Samples to pixels: occlusion, palette ramps, edges between rocks, outline, shadow and dust."""
    size = FRAME * SS
    cells = {}
    for y in range(FRAME):
        for x in range(FRAME):
            found = {}
            for dy in range(SS):
                base = (y * SS + dy) * size + x * SS
                for at in range(base, base + SS):
                    if mat[at] >= 0:
                        found.setdefault(mat[at], []).append(at)
            total = sum(len(v) for v in found.values())
            if total * 2 < SS * SS:
                continue
            material = max(found, key=lambda m: len(found[m]) * (1.8 if m == IRIS else 1))
            samples = found[material]
            front = max(samples, key=lambda a: depth[a])
            # the commonest face, not an average, so that edges stay hard
            shades = [lum[a] for a in samples]
            cells[x, y] = (material, max(set(shades), key=shades.count), depth[front], part[front])

    around = [(int(round(math.cos(k * math.tau / 8) * r)), int(round(math.sin(k * math.tau / 8) * r)))
              for r in (3, 7) for k in range(8)]
    body = Image.new("RGBA", (FRAME, FRAME))
    px = body.load()
    for (x, y), (material, light, z, group) in cells.items():
        if material not in EMISSIVE:
            hidden = 0.0
            for dx, dy in around:
                other = cells.get((x + dx, y + dy))
                if other:
                    rise_ = other[2] - z
                    if 2 < rise_ < 26:
                        hidden += min(1.0, rise_ / 9)
            light *= 1 - .42 * hidden / len(around)
            # an edge where another rock passes in front, and a lit ridge where two faces meet
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                other = cells.get((x + dx, y + dy))
                if other and other[3] != group and other[2] - z > 4:
                    light *= .66
                    break
            else:
                below = cells.get((x, y + 1))
                if below and below[3] == group and below[1] < cells[x, y][1] - .07:
                    light += .09
                if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1))):
                    light *= .80       # the rim takes a darker shade of its own colour, not a black line
            if material in TEXTURE:
                patch, grain = TEXTURE[material]
                light += (speck(x // 2, y // 2) - .5) * patch + (speck(x, y) - .5) * grain
        ramp = RAMPS[material]
        step = max(0, min(7, int((light - .10) / .86 * 8)))
        if material == CORE:
            step = int(2 + 4 * extra["glow"])
        elif material == IRIS:
            step = 5
        px[x, y] = rgb(ramp[step]) + (255,)

    # warm light spilling from the core onto the stones around it
    core = [p for p, c in cells.items() if c[0] == CORE]
    if core and extra["glow"] > 0:
        mx = sum(p[0] for p in core) / len(core)
        my = sum(p[1] for p in core) / len(core)
        for (x, y), c in cells.items():
            d = math.hypot(x - mx, y - my)
            if c[0] in (STONE, DARK) and d < 11:
                k = (1 - d / 11) * .35 * extra["glow"]
                r, g, b, a = px[x, y]
                px[x, y] = (int(r + (255 - r) * k), int(g + (150 - g) * k), int(b + (40 - b) * k), a)

    if extra["flash"]:
        white = Image.new("RGBA", body.size, (255, 238, 222, 255))
        white.putalpha(body.getchannel("A"))
        body = Image.blend(body, white, extra["flash"])

    edged = body

    # a light shadow that spreads the same way on every side
    if extra.get("even"):
        shadow = contact = body.getchannel("A")
    spread = extra.get("spread", 1.0)
    widen = ImageFilter.MaxFilter(7 if spread == 1.0 else 5)
    soft = shadow.filter(widen).filter(ImageFilter.GaussianBlur(4.5 * spread))
    dark = contact.filter(widen).filter(ImageFilter.GaussianBlur(2.2 * spread))
    soft = ImageChops.add(soft.point(lambda v: v * 115 // 255), dark.point(lambda v: v * 90 // 255))
    soft = soft.point(lambda v: round(min(176, (v + 8) // 16 * 16) * SHADOW))
    out = Image.new("RGBA", body.size, (6, 4, 10, 0))
    out.putalpha(soft)
    ground_shadow = None
    if "lift" in extra:
        high = extra["lift"]
        ground_shadow = shrink(soft, max(.35, 1 - high / 40), max(.2, 1 - high / 30))
        soft = Image.new("L", body.size)
        out = Image.new("RGBA", body.size, (6, 4, 10, 0))
    out.alpha_composite(edged)

    if extra["dust"]:
        behind, ahead = Image.new("RGBA", body.size), Image.new("RGBA", body.size)
        for (at, radius) in extra["dust"]:
            w = apply(yaw, at)
            x, y = ORIGIN[0] + w[0], ORIGIN[1] + w[1] * SE - w[2] * CE
            layer = ImageDraw.Draw(ahead if w[1] > 0 else behind)
            grit = random.Random(int(at[0] * 31 + at[1] * 17))
            if extra.get("dust_style") == "fluff":
                for k in range(max(1, int(radius / 2.4))):
                    a, d = grit.uniform(0, math.tau), grit.random() ** .7 * radius * 1.5
                    fluff(ahead if w[1] > 0 else behind, int(x + math.cos(a) * d), int(y + math.sin(a) * d * .6), grit)
                continue
            for k in range(int(radius * radius * .9)):
                a, d = grit.uniform(0, math.tau), grit.random() ** .7 * radius * 1.3
                gx, gy = int(x + math.cos(a) * d), int(y + math.sin(a) * d * .6 - grit.random() * radius * .5)
                big = grit.random() < .12
                colour = grit.choice(extra.get("dust_colours", [(128, 117, 106), (158, 146, 130), (185, 172, 152)]))
                layer.rectangle((gx, gy, gx + big, gy + big), fill=colour + (grit.choice((110, 170, 230)),))
        base = Image.new("RGBA", body.size, (6, 4, 10, 0))
        base.putalpha(soft)
        base.alpha_composite(behind)
        base.alpha_composite(edged)
        base.alpha_composite(ahead)
        out = base
    if ground_shadow is None:
        return out.tobytes()
    below = Image.new("RGBA", body.size, (6, 4, 10, 0))
    below.putalpha(ground_shadow)
    return out.tobytes() + below.tobytes()


def fluff(layer, x, y, grit):
    """A dandelion seed, faint: see-through at the heart and fading to nothing at the tips of its rays."""
    reach = grit.choice((3, 4, 4, 5))
    stamp = Image.new("RGBA", (reach * 2 + 1, reach * 2 + 1))
    px = stamp.load()
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            near = max(0.0, 1 - math.hypot(dx, dy) / (reach + .5))
            ray = dx == 0 or dy == 0 or abs(dx) == abs(dy)     # the fine hairs stand out of the haze
            px[dx + reach, dy + reach] = (222, 227, 230, round(near * (165 if ray else 95)))
    layer.alpha_composite(stamp, (x - reach, y - reach))


def shrink(alpha, width, strength):
    """The shadow drawn narrower about the ground point and fainter, for a body that is in the air."""
    wide, tall = round(FRAME * width), round(FRAME * width)
    small = alpha.resize((wide, tall), Image.BILINEAR).point(lambda v: round(v * strength))
    out = Image.new("L", alpha.size)
    out.paste(small, (round(ORIGIN[0] * (1 - width)), round(ORIGIN[1] * (1 - width))))
    return out


def speck(x, y):
    """A fixed scatter of numbers from 0 to 1."""
    return ((x * 374761393 + y * 668265263) ^ (x * y * 1274126177)) % 1009 / 1009


def rgb(text):
    return tuple(int(text[k:k + 2], 16) for k in (0, 2, 4))


# ---------------------------------------------------------------- output
def run(args, name, scene, animations, timing, picks, frame, origin, contact=CONTACT, directions=DIRECTIONS,
        elevation=ELEVATION, scale=1.0, shadow=1.0):
    """Renders every frame and writes the sheets and NAME.json into assets/topdown/NAME, or, after
    --preview DIR, into DIR with GIFs.

    animations: name -> (frames, fps, loop). timing: preview milliseconds per frame, where they differ
    from the fps. picks: eight (animation, frame) for the preview of key moments. contact: lower it for a
    creature that stands on legs, or its whole body blots the ground.
    """
    previews = args[:1] == ["--preview"]
    out = pathlib.Path(args[1]) if previews else SHEETS / name
    out.mkdir(parents=True, exist_ok=True)
    keys = [(a, i, row) for a, (n, _, _) in animations.items() for i in range(n) for row in range(directions)]
    with multiprocessing.Pool() as pool:
        made = pool.map(render, [(scene, frame, origin, contact, directions, elevation, scale, shadow) + key for key in keys], chunksize=2)
    frames = {k: Image.frombytes("RGBA", (frame, frame), v[:frame * frame * 4]) for k, v in made}
    shadows = {k: Image.frombytes("RGBA", (frame, frame), v[frame * frame * 4:]) for k, v in made
               if len(v) > frame * frame * 4}
    lifts = {a: [scene(a, i)[1]["lift"] for i in range(n)] for a, (n, _, _) in animations.items()} if shadows else {}
    meta = {"frame": frame, "directions": directions, "animations": {}}
    if directions == 1:
        meta["rotate"] = True
    for animation, (n, fps, loop) in animations.items():
        sheet = Image.new("RGBA", (frame * n, frame * (directions + bool(shadows))))
        for i in range(n):
            for row in range(directions):
                sheet.paste(frames[animation, i, row], (i * frame, row * frame))
            if shadows:
                sheet.paste(shadows[animation, i, 0], (i * frame, directions * frame))
        sheet.save(out / ("%s_%s.png" % (name, animation)))
        meta["animations"][animation] = {"fps": fps, "loop": loop}
    if shadows:
        meta["shadow"] = True
        meta["lift"] = lifts
    (out / (name + ".json")).write_text(json.dumps(meta, indent=1))
    if previews:
        global FRAME
        FRAME = frame
        preview(out, frames, animations, timing, picks,
                {(a, i): (shadows[a, i, 0], lifts[a][i]) for (a, i, row) in shadows})


GROUND = (104, 128, 82, 255)


def on_ground(img, scale):
    base = Image.new("RGBA", img.size, GROUND)
    base.alpha_composite(img)
    return base.resize((img.width * scale, img.height * scale), Image.NEAREST).convert("RGB")


def gif(path, pictures, durations):
    pictures[0].save(path, save_all=True, append_images=pictures[1:], duration=durations, loop=0, disposal=2)


def preview(out, frames, animations, timing, picks, hops):
    def standing(name, i, row, picture):
        """Puts a picture that hops over its shadow, which is not turned."""
        if (name, i) not in hops:
            return picture
        shadow, lift = hops[name, i]
        whole = shadow.copy()
        whole.alpha_composite(picture.crop((0, lift, FRAME, FRAME)), (0, 0))
        return whole

    everything, times = [], []
    for name, (n, fps, loop) in animations.items():
        durations = timing.get(name, [int(1000 / fps)] * n)
        single = (name, 0, 1) not in frames and (name, 0, 0) in frames
        front = [on_ground(standing(name, i, 0, frames[name, i, 0 if single else 2]), 4) for i in range(n)]
        gif(out / ("preview_%s.gif" % name), front, durations)
        wheel = []
        for i in range(n):
            grid = Image.new("RGBA", (FRAME * 4, FRAME * 2))
            for k, row in enumerate((2, 1, 0, 7, 6, 5, 4, 3)):
                # one drawing is turned here the way the game turns it
                picture = frames[name, i, 0].rotate(90 - row * 45, Image.NEAREST) if single else frames[name, i, row]
                grid.paste(standing(name, i, row, picture), ((k % 4) * FRAME, (k // 4) * FRAME))
            wheel.append(on_ground(grid, 2))
        gif(out / ("preview_%s_8dir.gif" % name), wheel, durations)
        repeat = 3 if loop else 1
        everything += front * repeat
        times += durations * repeat
    gif(out / "preview_all.gif", everything, times)
    # the key moments side by side
    sheet = Image.new("RGBA", (FRAME * 4, FRAME * 2))
    for k, (name, i) in enumerate(picks):
        sheet.paste(standing(name, i, 0, frames[name, i, 2 if (name, i, 2) in frames else 0]), ((k % 4) * FRAME, (k // 4) * FRAME))
    on_ground(sheet, 2).save(out / "preview_keys.png")
