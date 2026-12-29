"""The boar, seen from straight above: a heavy head with tusks, a ridged back, legs showing at the sides.

One drawing facing down the screen, which the game turns to where the boar faces.

    python3 tools/pixel/boar_model.py [--preview DIR]
"""
import math
import random
import sys

from model import (BRISTLE, HIDE, HOOF, IRIS, ROCKS, SNOUT, TUSK, add, apply, extent, matmul, rock, rot, run, solid,
                   sub, tube)

# ---------------------------------------------------------------- parts
# the trunk, rump to shoulders: the hump over the forelegs is the highest point
solid("body", HIDE, tube([(0, -23, 20), (0, -19, 21), (0, -10, 21), (0, 0, 22), (0, 9, 24), (0, 16, 22)],
                         [(7, 6), (13, 11), (14, 11.5), (14, 12), (16, 14.5), (10.5, 10)], seed=1, jitter=.11))
# haunches and shoulders stand out of the trunk
for s, side in ((-1, "l"), (1, "r")):
    solid("haunch_" + side, HIDE, tube([(s * 9, -21, 19), (s * 11, -15, 20), (s * 9, -7, 20)], [(3, 4), (5.5, 9), (2, 4)],
                                       sides=7, seed=11 + s, jitter=.1), parent="body")
    solid("blade_" + side, HIDE, tube([(s * 9, 2, 22), (s * 12, 9, 23), (s * 9, 16, 20)], [(3, 5), (5.5, 10), (2, 4)],
                                      sides=7, seed=13 + s, jitter=.1), parent="body")
# a dark ruff that parts the head from the shoulders
solid("ruff", BRISTLE, tube([(0, 12, 22), (0, 16, 21.5), (0, 20, 21)], [(12, 11.5), (13, 12), (8, 9)], sides=11, seed=4,
                            jitter=.14), parent="body")
# a ridge of bristles along the back
solid("mane", BRISTLE, tube([(0, -15, 31), (0, -4, 33.5), (0, 7, 38), (0, 14, 34), (0, 18, 30)],
                            [(1.5, 1), (3.5, 2.5), (6, 4), (5, 3.5), (2, 1.5)], sides=7, seed=2, jitter=.18),
      parent="body")
for k, (y, z, tall) in enumerate([(-9, 33, 4), (-2, 35, 5), (4, 39, 6), (10, 40, 7), (15, 35, 5)]):
    solid("spike%d" % k, BRISTLE, tube([(0, y, z - 1), (0, y - 3, z + tall)], [(2.6, 2.2), (.3, .3)], sides=5),
          parent="body")

# head: origin at the neck, the snout reaching forward and down
solid("head", HIDE, tube([(0, -5, 1), (0, 2, 1), (0, 9, -2), (0, 16, -4.5)],
                         [(9.5, 10), (12.5, 10), (8.5, 7), (5.6, 4.8)], sides=9, seed=3, jitter=.03))
solid("snout", SNOUT, tube([(0, 15.5, -4.4), (0, 19, -5)], [(5.6, 5), (5.9, 5.2)], sides=9), parent="head")
for s, side in ((-1, "l"), (1, "r")):
    solid("nostril_" + side, HOOF, tube([(s * 2.3, 19, -4.6), (s * 2.3, 20, -4.7)], [(1.4, 1.6), (1.2, 1.4)], sides=6),
          parent="head")
    # tusks curl out from the jaw and up past the snout
    solid("tusk_" + side, TUSK, tube([(s * 4.5, 11, -6), (s * 10, 14.5, -6), (s * 12.5, 18.5, -3), (s * 11, 22, 1)],
                                     [(2.4, 2.4), (2.1, 2.1), (1.5, 1.5), (.3, .3)], sides=6), parent="head")
    solid("ear_" + side, HIDE, tube([(s * 8, 1, 7), (s * 15, -1, 12), (s * 20, -5, 14)],
                                       [(5.2, 3), (4.2, 2.2), (.3, .3)], sides=6, seed=5), parent="head")
    solid("earin_" + side, SNOUT, tube([(s * 10, 2.6, 9.5), (s * 16, -.5, 13.5)], [(2.4, 1.0), (.3, .3)], sides=5),
          parent="head")
    # small burning eyes under a heavy ridge
    rock("eye_%s_shape" % side, IRIS, (2.5, 1.0, 1.25), 40, cuts=0, rough=0)
    solid("eye_" + side, IRIS, ROCKS.pop("eye_%s_shape" % side)[1], parent="head", offset=(s * 5.6, 11.4, 3.4),
          tag="eye")
    solid("brow_" + side, BRISTLE, tube([(s * 2.5, 7.2, 6), (s * 7, 6.4, 6.3), (s * 10, 3, 5.5)],
                                        [(2.0, 1.4), (2.6, 1.7), (1.0, .8)], sides=6), parent="head")

# legs: origin at the joint inside the trunk
LEGS = [("fl", -1, 9), ("fr", 1, 9), ("bl", -1, -15), ("br", 1, -15)]
for leg, s, y in LEGS:
    solid("leg_" + leg, HIDE, tube([(0, 0, 2), (s * 4, .5, -5), (s * 5.5, 0, -11)], [(5.5, 6), (4.2, 4.4), (3, 3.2)],
                                   sides=7, seed=7))
    solid("hoof_" + leg, HOOF, tube([(s * 5.5, .3, -10.5), (s * 6, 1.6, -15)], [(3, 3.2), (3.6, 4)], sides=7),
          parent="leg_" + leg)

solid("tail", BRISTLE, tube([(0, 0, 0), (0, -6, 1), (1.5, -10, 0), (3.5, -12.5, -1)], [(2.2, 2.2), (1.5, 1.5), (1.1, 1.1), (1, 1)],
                            sides=6))
solid("tuft", BRISTLE, tube([(3, -12, -1), (5.5, -14.5, -1), (7.5, -17, -2)], [(1.2, 1.2), (2.6, 2.4), (.3, .3)],
                            sides=6, seed=9, jitter=.2), parent="tail")


# ---------------------------------------------------------------- poses
def pose(bob=0.0, pitch=0.0, head=0.0, turn=0.0, reach=0.0, legs=(0, 0, 0, 0), lifts=(0, 0, 0, 0), tail=0.0,
         sway=0.0):
    """pitch raises the front of the trunk, head raises the snout, legs swing the feet forward."""
    pivot = (0, -3, 20)
    lean = matmul(rot((1, 0, 0), pitch), rot((0, 0, 1), sway))

    def on_body(p):
        return add(add(pivot, apply(lean, sub(p, pivot))), (0, 0, bob))

    out = {"body": (on_body((0, 0, 0)), lean),
           "head": (on_body((0, 23 + reach, 20)), matmul(lean, matmul(rot((0, 0, 1), turn), rot((1, 0, 0), head)))),
           "tail": (on_body((0, -22, 23)), matmul(lean, rot((0, 0, 1), tail)))}
    for k, (leg, s, y) in enumerate(LEGS):
        joint = on_body((s * 12.5, y, 16))
        out["leg_" + leg] = ((joint[0], joint[1], joint[2] + lifts[k]), rot((1, 0, 0), legs[k]))
    return out


def idle(i):
    breath = (0, .4, 1.0, 1.3, .8, .2)[i]
    return pose(bob=breath * .7, head=(-.04, -.08, -.1, -.06, 0, -.02)[i], tail=(0, .25, .4, .1, -.3, -.2)[i])


def walk(i):
    t = math.tau * i / 8
    swing, lift = math.sin(t), math.cos(t)
    # diagonal pairs step together
    phase = (1, -1, -1, 1)
    return pose(bob=abs(math.cos(t)) * 1.4 - .5, head=-.08 + .06 * math.sin(2 * t), sway=swing * .05,
                legs=tuple(.42 * swing * p for p in phase), lifts=tuple(max(0.0, lift * p) * 3.5 for p in phase),
                tail=swing * .3)


def gallop(i):
    """Forelegs together, then hind legs together, with the body rocking between them."""
    t = math.tau * i / 6
    fore, hind = math.sin(t), math.sin(t + 2.1)
    return pose(bob=abs(math.sin(t)) * 4, pitch=.12 * math.cos(t), head=-.2 - .06 * math.cos(t),
                legs=(.8 * fore, .8 * fore, .8 * hind, .8 * hind),
                lifts=(max(0, math.cos(t)) * 4,) * 2 + (max(0, math.cos(t + 2.1)) * 4,) * 2, tail=.4 * fore)


def attack(i):
    """Six frames as the game times them: two to wind up, two to charge, two to recover."""
    keys = [
        # rears back on its haunches, head low, a forehoof pawing
        pose(bob=-1, pitch=-.05, head=-.3, reach=-2, legs=(.55, .1, .25, .25), lifts=(3, 0, 0, 0), tail=.5),
        pose(bob=-3, pitch=-.1, head=-.45, reach=-4, legs=(-.35, .3, .45, .45), tail=-.5),
        # the charge: stretched flat out, tusks first
        pose(bob=3, pitch=-.06, head=-.34, reach=5, legs=(.95, .85, -.9, -.95), lifts=(3, 3, 3, 3)),
        # and the toss of the tusks upward
        pose(bob=4, pitch=.14, head=.34, reach=6, turn=.35, legs=(.5, .6, -.6, -.5), lifts=(2, 2, 1, 1)),
        pose(bob=0, pitch=-.02, head=0, reach=1, turn=-.15, legs=(.45, .35, .1, .2)),
        pose(head=-.08),
    ]
    return keys[i]


def fall(placed, roll, flat):
    """Tips the whole animal over onto its side and rests it on the ground."""
    tip = rot((0, 1, 0), roll)
    pivot = (0, 0, 16)
    out = {name: (add(pivot, apply(tip, sub(at, pivot))), matmul(tip, turn)) for name, (at, turn) in placed.items()}
    lowest = min(apply(turn, v)[2] + at[2] for name, (at, turn) in out.items() for v in extent(ROCKS[name][1]))
    drop = -lowest * flat
    shift = -apply(tip, (0, 0, 8))[0] * .8      # it stays over the spot where it stood
    return {name: ((at[0] + shift, at[1], at[2] + drop), turn) for name, (at, turn) in out.items()}


DEATH_FRAMES = 8


def death(i):
    staggers = [
        pose(bob=1, pitch=.14, head=.45, reach=-2, legs=(.3, .2, -.1, -.2)),
        pose(bob=-1, pitch=.08, head=.3, legs=(.5, -.3, .2, -.3)),
        pose(bob=-4, head=-.2, legs=(.7, .5, -.5, -.6)),
    ]
    if i < 3:
        return fall(staggers[i], (0, .1, .4)[i], (0, .3, .6)[i])
    limp = pose(head=(-.05, -.15, -.25, -.25, -.25)[i - 3], legs=(.8, .35, -.35, -.8), tail=.5)
    roll = (.95, 1.55, 1.4, 1.48, 1.48)[i - 3]
    return fall(limp, roll, 1.0)


def dust(points, size):
    return [((x, y, 2), size * (1 + .25 * (k % 3))) for k, (x, y) in enumerate(points)]


def scene(anim, i):
    extra = {"eyes": 1.0, "glow": 1.0, "dust": [], "flash": 0.0}
    if anim == "idle":
        placed = idle(i)
    elif anim == "walk":
        placed = walk(i)
    elif anim == "run":
        placed = gallop(i)
        extra["dust"] = dust([(-9, -24 - i % 3 * 3), (9, -27 + i % 2 * 4)], 2.5)
    elif anim == "attack":
        placed = attack(i)
        if i < 2:
            extra["dust"] = dust([(-11, 2 - i * 5), (-14, -6 - i * 5)], 2.5 + i)
        elif i < 4:
            extra["dust"] = dust([(-10, -28), (9, -32), (0, -40), (-6, -48 + i * 2), (8, -45)], 4.5 - (i - 2))
        elif i == 4:
            extra["dust"] = dust([(-13, 12), (13, 10), (-12, -26), (11, -30)], 3)
    elif anim == "hit":
        placed = pose(bob=(1.5, .5)[i], pitch=(.12, .05)[i], head=(.4, .18)[i], reach=(-5, -2)[i])
        extra.update(eyes=(0.0, 1.0)[i], flash=(.5, 0.0)[i])
    else:
        placed = death(i)
        extra["eyes"] = 1.0 if i < 2 else 0.0
        extra["flash"] = .35 if i == 0 else 0.0
        if i in (4, 5, 6):
            rng = random.Random(3)
            extra["dust"] = dust([(rng.uniform(-6, 26), rng.uniform(-30, 26)) for _ in range(9)], 5.5 - (i - 4) * 1.6)
    return placed, extra


ANIMATIONS = {       # name: (frames, fps, loop)
    "idle": (6, 5, True),
    "walk": (8, 9, True),
    "run": (6, 13, True),
    "attack": (6, 12, False),
    "hit": (2, 12, False),
    "death": (DEATH_FRAMES, 9, False),
}
TIMING = {"attack": [300, 300, 140, 140, 270, 280], "hit": [120, 400], "death": [100] * 7 + [1200]}
PICKS = [("idle", 0), ("walk", 2), ("run", 1), ("attack", 1), ("attack", 2), ("attack", 3), ("death", 2),
         ("death", 7)]

if __name__ == "__main__":
    run(sys.argv[1:], "boar", scene, ANIMATIONS, TIMING, PICKS, frame=120, origin=(60, 56), contact=6, directions=1, elevation=math.pi / 2)
