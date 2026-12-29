"""The Thornhart, seen from straight above: a great ashen stag with a mantle of thorns and a wide crown of
bone antlers that crystal has grown through.

    python3 tools/pixel/thornhart_model.py [--preview DIR]

One drawing facing down the screen, which the game turns to where the stag faces.
"""
import math
import random
import sys

from model import (BRISTLE, CRYSTAL, HOOF, HORN, IRIS, PELT, SNOUT, TUSK, add, apply, matmul, mesh, rot, run, smooth,
                   solid, sub, tube)

REACH = 92                   # pixels: how far the dust of the sweep is thrown, for antler_sweep.tres
SHARDS = [(155, 222, 208), (205, 243, 230), (76, 170, 162)]


def horn(name, points, widths, seed=0):
    """A length of antler with some body to it: dark bone, a paler ridge riding its top, a pale point."""
    solid(name, HORN, tube(points, [(w, w) for w in widths], sides=10, seed=seed, jitter=.08), parent="head")
    ridge = [(x, y, z + w * .75) for (x, y, z), w in zip(points, widths)]
    solid(name + "_ridge", TUSK, tube(ridge, [(w * .42, w * .5) for w in widths], sides=7), parent="head")


def spike(name, parent, base, tip, wide, material, sides=5):
    solid(name, material, tube([base, tip], [(wide, wide), (.3, .3)], sides=sides), parent=parent)


# ---------------------------------------------------------------- trunk
solid("body", PELT, tube([(0, -33, 24), (0, -28, 25), (0, -18, 25), (0, -6, 24), (0, 6, 27), (0, 15, 26)],
                         [(4, 5), (10, 10), (11.5, 11), (11, 10), (17, 13), (11, 9)], sides=11, seed=1, jitter=.09))
for s, side in ((-1, "l"), (1, "r")):
    solid("haunch_" + side, PELT, tube([(s * 6, -30, 25), (s * 8, -22, 27), (s * 6.5, -13, 26)],
                                       [(2.5, 4), (4.5, 8), (2, 4)], sides=7, seed=11 + s, jitter=.1), parent="body")
# the mantle: a collar of dark bramble over the shoulders, bristling with pale thorns
solid("mantle", BRISTLE, tube([(0, -2, 30), (0, 4, 34), (0, 11, 33), (0, 17, 29)],
                              [(8, 5), (17, 8), (15, 8), (8, 6)], sides=13, seed=4, jitter=.2), parent="body")
for k, (x, y, dx, dy) in enumerate([(14, 1, 10, -7), (16, 7, 12, -2), (13, 13, 9, 3), (8, -1, 4, -10),
                                    (6, 8, 3, -9)]):
    for s, side in ((-1, "l"), (1, "r")):
        spike("thorn%d%s" % (k, side), "body", (s * x, y, 37), (s * (x + dx), y + dy, 42), 2.4, TUSK, sides=4)
for k, (y, z, tall) in enumerate([(-27, 34, 6), (-19, 35, 7), (-11, 34, 7), (-3, 42, 9)]):
    spike("ridge%d" % k, "body", (0, y, z), (0, y - tall, z + 3), 3.2, BRISTLE)
    spike("rump_shard%d" % k, "body", (2.5 - 5 * (k % 2), y + 2, z), (7 - 14 * (k % 2), y - 5, z + 5), 2.2, CRYSTAL)

# ---------------------------------------------------------------- head, with its origin at the neck
solid("head", PELT, tube([(0, -7, 0), (0, 2, 2), (0, 11, 1), (0, 19, -1), (0, 27, -3)],
                         [(8, 8), (8, 8), (10, 8), (6, 6), (3.6, 4)], sides=9, seed=3, jitter=.04))
solid("muzzle", SNOUT, tube([(0, 23, -2), (0, 29, -3)], [(4.4, 4.4), (3.6, 3.4)], sides=7), parent="head")
solid("blaze", TUSK, tube([(0, -1, 10), (0, 3, 10.5), (0, 9, 9.5)], [(.8, .8), (2.4, 1.2), (.6, .6)], sides=5),
      parent="head")
for s, side in ((-1, "l"), (1, "r")):
    solid("ear_" + side, PELT, tube([(s * 7, 3, 5), (s * 14, 3, 7), (s * 19, 0, 7)], [(3.4, 2), (3.2, 1.6), (.3, .3)],
                                    sides=6, seed=5), parent="head")
    solid("socket_" + side, BRISTLE, tube([(s * 2.8, 16, 10), (s * 9, 11, 9)], [(2.8, 1.2), (2.4, 1.2)], sides=6),
          parent="head")
    solid("eye_" + side, IRIS, mesh((2.6, 1.3, 1.1), 40, cuts=0, rough=0), parent="head",
          offset=(s * 6.2, 13.4, 11.6), tag="eye")

    # the antler: one heavy beam out, forward and in again, with tines standing off it
    beam = [(s * 4, 4, 9), (s * 17, -4, 18), (s * 32, -2, 22), (s * 42, 10, 24), (s * 42, 23, 23), (s * 34, 34, 21)]
    horn("beam_" + side, beam, (5.2, 4.8, 4.3, 3.7, 2.7, .6), seed=21)
    for k, (base, mid, tip) in enumerate([((17, -4, 18), (20, -14, 22), (17, -23, 24)),
                                          ((32, -2, 22), (42, -9, 25), (47, -18, 26)),
                                          ((42, 10, 24), (52, 9, 26), (59, 3, 27)),
                                          ((41, 23, 23), (48, 29, 24), (50, 39, 25)),
                                          ((26, -3, 21), (27, 8, 25), (23, 17, 27))]):
        horn("tine%d%s" % (k, side), [(s * x, y, z) for x, y, z in (base, mid, tip)], (3.4, 2.6, .5))
    solid("burr_" + side, HORN, mesh((5.4, 4.6, 4), 70, cuts=12, rough=.3), parent="head", offset=(s * 7, 2, 12))
    # crystal breaking out of the bone
    for k, (at, to, wide) in enumerate([((31, -1, 27), (32, -15, 32), 4), ((31, -1, 27), (39, 7, 31), 3.2),
                                        ((42, 13, 28), (52, 17, 33), 3.8), ((41, 21, 28), (33, 18, 33), 3),
                                        ((16, -3, 23), (10, -13, 28), 3.2)]):
        solid("crystal%d%s" % (k, side), CRYSTAL,
              tube([(s * at[0], at[1], at[2]), (s * (at[0] + to[0]) / 2, (at[1] + to[1]) / 2, (at[2] + to[2]) / 2),
                    (s * to[0], to[1], to[2])], [(1.2, 1.2), (wide, wide), (.3, .3)], sides=4), parent="head")

# ---------------------------------------------------------------- legs: thin at the body, full below it
LEGS = [("fl", -1, 6), ("fr", 1, 6), ("bl", -1, -24), ("br", 1, -24)]
for leg, s, y in LEGS:
    front = 1 if y > 0 else -1
    solid("leg_" + leg, PELT, tube([(0, 0, 0), (s * 4, front * 3, -3), (s * 6.5, front * 7, -7)],
                                   [(3.4, 4), (5.4, 5.4), (2.8, 3)], sides=7, seed=7))
    solid("shin_" + leg, BRISTLE, tube([(s * 6.5, front * 7, -7), (s * 7.5, front * 13, -12), (s * 8, front * 17, -16)],
                                       [(3, 3), (2.6, 2.6), (2.2, 2.2)], sides=6), parent="leg_" + leg)
    solid("hoof_" + leg, HOOF, tube([(s * 8, front * 16.5, -16), (s * 8.5, front * 22, -18)], [(3.4, 3), (2.6, 2.4)],
                                    sides=6), parent="leg_" + leg)

solid("tail", SNOUT, tube([(0, 0, 0), (0, -6, 1), (0, -11, 0)], [(3, 3), (4, 3), (.3, .3)], sides=7))


# ---------------------------------------------------------------- poses
def pose(bob=0.0, head=0.0, turn=0.0, reach=0.0, legs=(0, 0, 0, 0), splay=0.0, sway=0.0, tail=0.0, nod=0.0):
    """turn swings the head and its antlers, legs step the feet forward, splay throws them out."""
    lean = rot((0, 0, 1), sway)
    pivot = (0, -8, 0)

    def on_body(p):
        return add(add(pivot, apply(lean, sub(p, pivot))), (0, 0, bob))

    out = {"body": (on_body((0, 0, 0)), lean),
           "head": (on_body((apply(rot((0, 0, 1), turn), (0, 11, 0))[0] * .8, 17 + reach, 33 + nod)),
                    matmul(lean, matmul(rot((0, 0, 1), turn), rot((1, 0, 0), head)))),
           "tail": (on_body((0, -33, 28)), matmul(lean, rot((0, 0, 1), tail)))}
    for k, (leg, s, y) in enumerate(LEGS):
        front = 1 if y > 0 else -1
        joint = on_body((s * 7, y, 20))
        spread = -s * front * splay
        out["leg_" + leg] = ((joint[0], joint[1] + legs[k] * 9, joint[2]),
                             matmul(rot((0, 0, 1), spread), rot((1, 0, 0), legs[k] * .5)))
    return out


def idle(i):
    breath = (0, .4, 1.0, 1.3, .8, .2)[i]
    return pose(bob=breath, reach=breath * .8, head=(-.02, -.05, -.07, -.04, 0, -.01)[i],
                turn=(0, .03, .05, .02, -.03, -.02)[i], tail=(0, .2, .35, .1, -.25, -.15)[i])


def walk(i):
    t = math.tau * i / 8
    swing = math.sin(t)
    phase = (1, -1, -1, 1)          # diagonal pairs step together
    return pose(bob=abs(math.cos(t)) * 1.5 - .5, sway=swing * .05, turn=-swing * .06,
                legs=tuple(.55 * swing * p for p in phase), tail=swing * .3)


def gallop(i):
    t = math.tau * i / 6
    fore, hind = math.sin(t), math.sin(t + 2.1)
    return pose(bob=abs(math.sin(t)) * 4, head=-.15, reach=3 + 2 * fore, legs=(fore, fore, hind, hind), tail=.4 * fore)


def charge(i):
    """Two frames to lower the crown, two to drive it forward, two to recover."""
    keys = [
        pose(bob=-1, head=-.25, reach=-5, legs=(.35, -.1, .2, .2)),
        pose(bob=-3, head=-.45, reach=-9, legs=(-.3, .45, .4, .4), splay=.2),
        pose(bob=3, head=-.3, reach=10, legs=(1.0, .9, -.9, -1.0)),
        pose(bob=4, head=-.1, reach=12, legs=(.6, .8, -.7, -.6)),
        pose(head=.1, reach=2, legs=(.4, .3, .1, .2)),
        pose(),
    ]
    return keys[i]


def sweep(i):
    """The head draws back to one side, scythes across the front and returns."""
    keys = [
        pose(bob=-1, turn=-.55, sway=.1, reach=-2, splay=.15),
        pose(bob=-2, turn=-1.0, sway=.18, head=-.2, reach=-3, splay=.3),
        pose(bob=1, turn=.25, sway=-.08, head=-.25, reach=8, splay=.3),
        pose(bob=1, turn=1.05, sway=-.2, head=-.15, reach=5, splay=.2),
        pose(turn=.5, sway=-.08, reach=2),
        pose(),
    ]
    return keys[i]


DEATH_FRAMES = 8


def death(i):
    """The legs give way outward, and the weight of the crown drags the head down to one side."""
    p = smooth((0, .05, .2, .45, .75, 1.0, .97, 1.0)[i])
    return pose(bob=-18 * p + (3, 1, 0, 0, 0, 0, 0, 0)[i], head=(.35, .2, -.1, -.2, -.3, -.3, -.3, -.3)[i],
                turn=1.15 * p, sway=-.4 * p, reach=-6 * p, splay=.8 * p, legs=(.5 * p, .2 * p, -.4 * p, -.6 * p))


def arc(start, end, count, radius, size, seed):
    """Dust thrown along an arc in front; angles in degrees, 90 straight ahead."""
    rng = random.Random(seed)
    out = []
    for k in range(count):
        a = math.radians(start + (end - start) * k / max(1, count - 1) + rng.uniform(-3, 3))
        r = radius * rng.uniform(.86, 1.04)
        out.append(((math.cos(a) * r, math.sin(a) * r, 2), size * rng.uniform(.7, 1.15)))
    return out


def puffs(points, size):
    return [((x, y, 2), size * (1 + .25 * (k % 3))) for k, (x, y) in enumerate(points)]


def scene(anim, i):
    extra = {"eyes": 1.0, "glow": 1.0, "dust": [], "flash": 0.0}
    if anim == "idle":
        placed = idle(i)
    elif anim == "walk":
        placed = walk(i)
    elif anim == "run":
        placed = gallop(i)
        extra["dust"] = puffs([(-12, -40 - i % 3 * 4), (12, -44 + i % 2 * 5)], 3)
    elif anim == "attack":
        placed = charge(i)
        if i < 2:
            extra["dust"] = puffs([(-20, 16 - i * 7), (-23, 2 - i * 6)], 3 + i)
        elif i < 4:
            extra["dust"] = puffs([(-14, -40), (13, -46), (0, -57), (-8, -68 + i * 2), (10, -63)], 6 - (i - 2))
    elif anim == "heavy":
        placed = sweep(i)
        if i == 2:          # angles run from its right (30) across to its left (150)
            extra["dust"] = arc(165, 75, 13, REACH - 8, 5.5, 4)
        elif i == 3:
            extra["dust"] = arc(165, 15, 22, REACH - 4, 5.5, 5) + arc(120, 20, 10, REACH - 22, 4, 6)
        elif i == 4:
            extra["dust"] = arc(100, 15, 9, REACH, 3.5, 7)
    elif anim == "hit":
        placed = pose(bob=(1.5, .5)[i], head=(.4, .18)[i], reach=(-7, -3)[i], splay=(.3, .1)[i])
        extra.update(eyes=(0.0, 1.0)[i], flash=(.5, 0.0)[i])
    else:
        placed = death(i)
        extra["eyes"] = 1.0 if i < 3 else 0.0
        extra["flash"] = .35 if i == 0 else 0.0
        if i in (4, 5, 6):          # splinters of crystal as the crown strikes the ground
            rng = random.Random(3)
            extra["dust"] = puffs([(rng.uniform(-10, 62), rng.uniform(-5, 55)) for _ in range(10)], 5.5 - (i - 4) * 1.6)
            extra["dust_colours"] = SHARDS
    return placed, extra


ANIMATIONS = {       # name: (frames, fps, loop)
    "idle": (6, 5, True),
    "walk": (8, 8, True),
    "run": (6, 12, True),
    "attack": (6, 12, False),
    "heavy": (6, 12, False),
    "hit": (2, 12, False),
    "death": (DEATH_FRAMES, 8, False),
}
TIMING = {"attack": [420, 420, 270, 270, 400, 400], "heavy": [300, 300, 80, 90, 300, 300], "hit": [120, 400],
          "death": [110] * 7 + [1400]}
PICKS = [("idle", 0), ("walk", 2), ("run", 1), ("attack", 1), ("attack", 2), ("heavy", 1), ("heavy", 3),
         ("death", 7)]

if __name__ == "__main__":
    run(sys.argv[1:], "thornhart", scene, ANIMATIONS, TIMING, PICKS, frame=228, origin=(114, 114), contact=8,
        directions=1, elevation=math.pi / 2)
