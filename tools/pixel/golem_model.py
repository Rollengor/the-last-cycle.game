"""The golem: faceted stones posed in 3D. It is the reference model for the game's creatures.

    python3 tools/pixel/golem_model.py [--preview DIR]

One drawing facing down the screen, which the game turns to where the golem faces. Writes the sheets and
golem.json into assets/topdown/golem, or into DIR together with preview GIFs.
"""
import math
import random
import sys

from model import (CORE, DARK, IDENTITY, IRIS, MOSS, ROCKS, STONE, add, apply, blend, child, cross, dot,
                   extent, hash_, lerp, matmul, rock, rot, run, scatter, smooth, sub, unit)

# ---------------------------------------------------------------- parts
def build():
    rock("hips", DARK, (17, 13, 10), 3)
    rock("belly", STONE, (19, 15, 12), 4)
    rock("chest", STONE, (30, 22, 20), 5, front=True, cuts=10)
    rock("hump", DARK, (24, 19, 15), 6)
    rock("head", STONE, (13, 12, 11), 7, front=True, cuts=6, rough=.1)
    for s, side in ((-1, "l"), (1, "r")):
        rock("shoulder_" + side, STONE, (18, 16, 15), 11 + s, cuts=10, rough=.22)
        rock("upper_" + side, DARK, (8, 8, 11), 14 + s)
        rock("fore_" + side, STONE, (10, 10, 15), 17 + s)
        rock("fist_" + side, STONE, (15, 15, 13), 20 + s, cuts=7)
        rock("thigh_" + side, DARK, (9, 9, 9), 23 + s)
        rock("foot_" + side, STONE, (12, 14, 9), 26 + s, cuts=6)
        # narrow burning slits, slanted down toward the middle
        child("head", "eye_" + side, IRIS, (s * 5.6, 12.6, -.4), (3.8, 1.2, 1.5), 50 + s, "eye", cuts=0, rough=0)
    # a heavy overhanging brow and a jaw like a wedge
    child("head", "brow", DARK, (0, 9.5, 7.4), (14.5, 7.0, 3.6), 53, cuts=5, rough=.1)
    child("head", "jaw", DARK, (0, 7, -9.5), (10, 8, 5), 30)
    for k, (x, z, wide, tall) in enumerate([(1.5, -8, 1.5, 4), (-1.5, -12.5, 1.6, 3.6), (1, -16.5, 1.3, 3.2)]):
        child("chest", "core%d" % k, CORE, (x, 21, z), (wide, 1.6, tall), 31 + k, "core", cuts=3, rough=.35)
    # two slabs of chest around the glowing crack
    child("chest", "pec_l", STONE, (-14, 17.5, 4), (11.5, 5, 9), 40, cuts=5, rough=.3)
    child("chest", "pec_r", STONE, (15, 17.5, 5), (10.5, 5, 8), 41, cuts=5, rough=.3)
    # moss: low, ragged clumps where the stone faces the sky
    clumps = {"shoulder_l": [(-5, -3, 9, 7), (3, 2, 6, 6), (-9, 5, 4, 4), (5, -7, 4, 3)],
              "shoulder_r": [(5, -6, 6, 5), (10, -1, 3, 3)],
              "hump": [(1, -4, 9, 6), (-9, -2, 5, 5), (11, -6, 4, 4)]}
    for n, (host, spots) in enumerate(clumps.items()):
        top = max(v[2] for v in extent(ROCKS[host][1]))
        for k, (x, y, wide, deep) in enumerate(spots):
            child(host, "moss_%s%d" % (host, k), MOSS, (x, y, top - .7), (wide, deep, 1.6), 60 + n * 6 + k,
                  cuts=9, rough=.3)


# what the body crumbles into: (the part it comes from, radii), from one great slab down to grit
PIECES = [
    ("chest", (21, 15, 11)), ("chest", (7, 9, 6)), ("chest", (4, 3, 3)),
    ("hump", (13, 16, 10)), ("hump", (5, 4, 4)),
    ("shoulder_l", (16, 12, 13)), ("shoulder_r", (9, 11, 8)), ("shoulder_r", (3, 4, 2.5)),
    ("fist_l", (12, 13, 10)), ("fist_r", (8, 7, 9)),
    ("fore_l", (6, 6, 11)), ("fore_r", (4, 5, 4)),
    ("head", (11, 10, 9)), ("belly", (10, 7, 6)), ("hips", (5, 5, 3.5)),
    ("foot_l", (9, 11, 6)), ("foot_r", (3, 3, 2)), ("thigh_l", (2.4, 2.2, 1.8)),
]
for i, (source, radii) in enumerate(PIECES):
    rock("piece%d" % i, DARK if source in ("hump", "hips", "thigh_l") else STONE, radii, 140 + i,
         cuts=5 if max(radii) < 6 else 7, rough=.24)
build()
child("piece0", "moss_piece0", MOSS, (-6, 2, 10), (7, 5, 1.6), 171, cuts=9, rough=.3)
child("piece5", "moss_piece5", MOSS, (2, -3, 12), (6, 5, 1.6), 172, cuts=9, rough=.3)


# ---------------------------------------------------------------- poses
def pose(bob=0.0, lean=0.0, sway=0.0, fists=None, feet=None, head=(0, 0, 0), crouch=0.0):
    """name -> (position, rotation) of every loose rock, in the golem's own space (+y is forward)."""
    fists = fists or ((-42, 13, 17), (42, 13, 17))
    feet = feet or ((-15, 2, 8), (15, 2, 8))
    pivot = (0, 0, 24)
    turn = matmul(rot((1, 0, 0), -lean), rot((0, 1, 0), sway))

    def torso(p):
        return add(add(pivot, apply(turn, sub(p, pivot))), (0, 0, bob - crouch))

    out = {
        "hips": ((0, 0, 23 + bob * .5 - crouch * .6), IDENTITY),
        "belly": (torso((0, 2, 32)), turn),
        "chest": (torso((0, 2, 47)), turn),
        "hump": (torso((0, -13, 57)), turn),
        "head": (add(torso((0, 21, 68)), head), matmul(turn, rot((1, 0, 0), lean * .6))),
    }
    for i, (s, side) in enumerate(((-1, "l"), (1, "r"))):
        shoulder = torso((s * 32, -1, 56))
        fist = add(fists[i], (0, 0, 0))
        out_side = (s * 7, -3, 0)
        elbow = add(lerp(shoulder, fist, .48), out_side)
        down = unit(sub(elbow, fist))
        axis = cross((0, 0, 1), down)
        along = rot(axis, math.acos(max(-1, min(1, down[2])))) if dot(axis, axis) > 1e-6 else IDENTITY
        out["shoulder_" + side] = (shoulder, turn)
        out["upper_" + side] = (lerp(shoulder, elbow, .7), along)
        out["fore_" + side] = (lerp(elbow, fist, .45), along)
        out["fist_" + side] = (fist, along)
        foot = feet[i]
        out["thigh_" + side] = (lerp((s * 11, 0, 21 - crouch * .5), add(foot, (0, 0, 4)), .5), IDENTITY)
        out["foot_" + side] = (foot, rot((0, 0, 1), -s * .15))
    return out


def rubble():
    """The same rocks tumbled into a heap."""
    rng = random.Random(9)
    names = sorted(pose(), key=lambda n: -max(math.dist(v, (0, 0, 0)) for v in extent(ROCKS[n][1])))
    spots = [(0, -3, 11), (-22, 3, 9), (21, -6, 10), (3, 17, 9), (-9, -20, 9), (13, 12, 23), (-15, 8, 22),
             (6, -13, 23), (-31, -12, 7), (32, 9, 7), (-27, 19, 7), (20, 24, 6), (-2, 2, 30), (34, -17, 6),
             (-4, 29, 6), (-37, 6, 6), (14, -26, 6), (-20, -26, 6), (1, 8, 34)]
    out = {}
    for name, spot in zip(names, spots):
        turn = matmul(rot((0, 0, 1), rng.uniform(0, 6.3)), rot((1, .3, 0), rng.uniform(-.7, .7)))
        out[name] = (spot, turn)
    # the head rests face down on top, so that nothing looks out of the heap
    out["head"] = ((-3, 4, 27), matmul(rot((0, 0, 1), .5), rot((1, 0, 0), -1.9)))
    return out


def walk(i, n=8):
    t = 2 * math.pi * i / n
    swing = math.sin(t)
    feet = tuple((s * 15, 2 + s * swing * 17, 8 + max(0.0, s * math.cos(t)) * 11) for s in (-1, 1))
    fists = tuple((s * 42, 13 - s * swing * 22, 18 + max(0.0, -s * swing) * 12) for s in (-1, 1))
    return dict(pose(bob=abs(math.cos(t)) * 3.5 - 1.5, lean=.07, sway=swing * .07, fists=fists, feet=feet))


def idle(i):
    breath = (0, .7, 1.8, 2.2, 1.4, .4)[i]
    fists = tuple((s * (42 + breath * .4), 13, 17 + breath * .7) for s in (-1, 1))
    return pose(bob=breath, fists=fists)


def attack(i):
    """Six frames as the game times them: two to wind up, two to strike, two to recover."""
    wide = ((-13, 4, 8), (13, 4, 8))
    brace = ((-20, 3, 8), (20, 3, 8))

    def fists(x, y, z):
        return ((-x, y, z), (x, y, z))

    keys = [
        pose(bob=1, lean=-.06, fists=fists(41, 18, 46), feet=brace),
        pose(bob=5, lean=-.24, fists=fists(20, 4, 108), feet=brace, head=(0, 2, -2)),
        pose(lean=.42, crouch=10, fists=fists(19, 54, 12), feet=brace, head=(0, 1, 3)),
        pose(lean=.46, crouch=12, fists=fists(20, 55, 11), feet=brace, head=(0, 1, 2)),
        pose(lean=.2, crouch=6, fists=fists(28, 42, 14), feet=brace),
        pose(lean=.06, crouch=2, fists=fists(39, 14, 17), feet=wide),
    ]
    return keys[i]


# ---------------------------------------------------------------- a frame's scene
def scene(anim, i):
    """What one frame holds: rock placements, the face, the glow and the dust."""
    extra = {"eyes": 1.0, "glow": 1.0, "dust": [], "flash": 0.0, "even": True}
    if anim == "idle":
        placed = idle(i)
    elif anim in ("walk", "run"):
        placed = walk(i)
    elif anim == "attack":
        placed = attack(i)
        if i in (2, 3, 4):
            r = {2: 24, 3: 38, 4: 48}[i]
            size = {2: 9, 3: 7, 4: 4}[i]
            extra["dust"] = [((math.cos(a) * r * 1.15, 52 + math.sin(a) * r * .7, 3), size * (1 + .3 * (k % 2)))
                             for k, a in enumerate(j * math.tau / 11 for j in range(11))]
    elif anim == "rise":
        placed, extra = rise(i, extra)
    else:
        placed, extra = death(i, extra)
    return placed, extra


RISE_FRAMES = 14
DEATH_FRAMES = 12
DEATH_RADIUS = 56


def rise(i, extra):
    heap, stand = rubble(), pose()
    order = {"foot_l": 0, "foot_r": 0, "thigh_l": 1, "thigh_r": 1, "hips": 2, "belly": 3, "chest": 4, "hump": 5,
             "shoulder_l": 6, "shoulder_r": 6, "upper_l": 7, "upper_r": 7, "fore_l": 7.5, "fore_r": 7.5,
             "fist_l": 8, "fist_r": 8, "head": 9}
    placed = {}
    for name, (goal, goal_turn) in stand.items():
        start, start_turn = heap[name]
        # frames 0 and 1 show the heap, 2 stirs it, then each rock flies to its place in turn
        t = smooth((i - 2 - order[name] * .62) / 2.8)
        spot = lerp(start, goal, t)
        spot = add(spot, (0, 0, math.sin(t * math.pi) * 14))
        if 2 <= i <= 5 and t < .5:
            shake = ((hash_(name) + i) % 3 - 1) * 2.2
            spot = add(spot, (shake, 0, (i - 1) * (1 + hash_(name) % 3) * (1 - 2 * t)))
        placed[name] = (spot, blend(start_turn, goal_turn, t))
    extra["eyes"] = 0.0 if i < 11 else 1.0
    extra["glow"] = 0.0 if i < 2 else min(1.0, (i - 1) / 5)
    if i == 11:      # awake: a short roar with the fists up
        placed = pose(bob=3, lean=-.12, fists=((-46, 12, 52), (46, 12, 52)))
    if i == 12:
        placed = pose(bob=4, lean=-.16, fists=((-48, 10, 62), (48, 10, 62)))
    if i == 13:
        placed = pose()
    if 3 <= i <= 9:
        extra["dust"] = [((math.cos(a) * 38, math.sin(a) * 28, 2), 3.5 + (k + i) % 3)
                         for k, a in enumerate(j * math.tau / 9 + i * .4 for j in range(9))]
    return placed, extra


# loose heaps where the pieces tend to end up: lopsided on purpose, so that no circle shows
HEAPS = [(-33, 8), (-5, -18), (9, 10), (38, -4), (17, 27), (-16, 25)]


def death(i, extra):
    stand = pose()
    if i >= 2:       # the body breaks apart as it bursts
        whole = stand
        stand = {}
        for k, (source, _) in enumerate(PIECES):
            spot, turn = whole[source]
            stand["piece%d" % k] = (add(spot, (((k % 3) - 1) * 5, ((k % 2) * 2 - 1) * 3, ((k % 4) - 1.5) * 3)), turn)
    rests = scatter(list(stand), HEAPS, DEATH_RADIUS) if i >= 2 else {n: (v[0][0], v[0][1]) for n, v in stand.items()}
    rng = random.Random(21)
    placed = {}
    for name, (spot, turn) in stand.items():
        axis = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.6, .6))
        final = matmul(rot((0, 0, 1), rng.uniform(0, math.tau)), rot((1, .4, 0), rng.uniform(-.6, .6)))
        low = -min(apply(final, v)[2] for v in extent(ROCKS[name][1]))
        pace, height = rng.uniform(.8, 1.3), rng.uniform(6, 34)
        # two frames of shaking, then each piece flies at its own pace, falls and settles
        t = min(1.0, max(0.0, (i - 1) / 6.5 * pace))
        if i >= 9:
            t = 1.0
        out = 1 - (1 - t) ** 2
        land = rests[name]
        x, y = spot[0] + (land[0] - spot[0]) * out, spot[1] + (land[1] - spot[1]) * out
        z = spot[2] + (low - spot[2]) * t * t + math.sin(t * math.pi) * height
        if i < 2:
            x += (hash_(name) % 3 - 1) * 1.6 * (i + 1)
            z += (hash_(name) % 2) * 2 * i
        if t >= 1:
            turned = final
        else:
            turned = blend(matmul(rot(axis, out * 4), turn), final, max(0.0, t * 2 - 1))
        placed[name] = ((x, y, z), turned)
    extra["eyes"] = 1.0 if i < 1 else 0.0
    extra["glow"] = max(0.0, 1 - i / 6)
    extra["flash"] = .3 if i == 1 else 0.0
    if 5 <= i <= 9:
        puffs = random.Random(31)
        size = 9 - (i - 5) * 1.7
        for _ in range(12):
            angle, reach = puffs.uniform(0, math.tau), DEATH_RADIUS * math.sqrt(puffs.random()) * (.7 + (i - 5) * .1)
            extra["dust"].append(((math.cos(angle) * reach, math.sin(angle) * reach, 2),
                                  size * puffs.uniform(.6, 1.2)))
    return placed, extra


ANIMATIONS = {       # name: (frames, fps, loop)
    "rise": (RISE_FRAMES, 9, False),
    "idle": (6, 5, True),
    "walk": (8, 9, True),
    "attack": (6, 12, False),
    "death": (DEATH_FRAMES, 10, False),
}
# how long each frame stays in the preview, in milliseconds
TIMING = {"attack": [420, 520, 80, 160, 300, 400], "rise": [700, 300, 250] + [110] * 8 + [180, 420, 700],
          "death": [90, 120] + [90] * 9 + [1200]}


# eight key moments for the preview
PICKS = [("rise", 0), ("rise", 8), ("idle", 0), ("walk", 2), ("attack", 1), ("attack", 2), ("death", 4),
         ("death", 11)]

if __name__ == "__main__":
    # one drawing, facing the viewer, which the game turns: the camera stays tilted, which gives it its volume
    run(sys.argv[1:], "golem", scene, ANIMATIONS, TIMING, PICKS, frame=192, origin=(96, 124), directions=1)
