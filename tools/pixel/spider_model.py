"""The forest spider, seen from straight above: eight jointed legs, a marked abdomen, fangs and four eyes.

    python3 tools/pixel/spider_model.py [--preview DIR]

One drawing facing down the screen, which the game turns to where the spider faces.
"""
import math
import sys

from model import (BRISTLE, CHITIN, IDENTITY, IRIS, LIMB, MARK, ROCKS, TUSK, WEB, add, apply, lerp, matmul, mesh, rot, run,
                   smooth, solid, sub, tube, unit)

# ---------------------------------------------------------------- the body
solid("thorax", CHITIN, tube([(0, -5, 11), (0, 0, 12), (0, 8, 12), (0, 14, 11), (0, 18, 9)],
                             [(3.5, 4), (7.5, 6.5), (8.5, 7), (7, 5.5), (4, 3)], sides=9, seed=1, jitter=.08))
solid("abdomen", CHITIN, tube([(0, -3, 12), (0, -9, 15), (0, -19, 17), (0, -29, 15), (0, -35, 12)],
                              [(3.5, 4), (9.5, 9), (12.5, 11), (9.5, 8.5), (3, 3)], sides=11, seed=2, jitter=.09))
# the red blaze down its back and two bars across it
solid("blaze", MARK, tube([(0, -9, 24), (0, -15, 27), (0, -20, 28.6), (0, -25, 27), (0, -32, 20)],
                          [(.6, .6), (4.5, 1.4), (1.6, 1.4), (4, 1.4), (.6, .6)], sides=6), parent="abdomen")
# a dark groove that parts the head from the back, and a ridge over the eyes
solid("groove", BRISTLE, tube([(0, -3, 18.2), (0, 3, 19.4), (0, 8.5, 19.8)], [(.6, .6), (2.2, 1.0), (.6, .6)], sides=5),
      parent="thorax")
for s, side in ((-1, "l"), (1, "r")):
    solid("ridge_" + side, BRISTLE, tube([(s * 1, 11.5, 19.5), (s * 5, 9.5, 19.3), (s * 8, 7, 17)],
                                         [(1.2, 1.0), (1.5, 1.1), (.6, .6)], sides=5), parent="thorax")
    for k, (y, out, z) in enumerate([(-15, 10.5, 24.5), (-25, 9.5, 22.5)]):
        solid("bar%d_%s" % (k, side), MARK, tube([(s * 2, y, z + 2.6), (s * out, y - 3, z - .5)], [(1.8, 1.2), (.6, .6)],
                                                 sides=5), parent="abdomen")
    for k, (y, out) in enumerate([(-11, 11), (-20, 14.5), (-28, 11)]):
        solid("hair%d_%s" % (k, side), BRISTLE, tube([(s * out, y, 17), (s * (out + 4), y - 3.5, 18)],
                                                     [(1.6, 1.2), (.2, .2)], sides=4), parent="abdomen")
    # four small burning eyes
    for k, (x, y, z, size) in enumerate([(2.6, 14.5, 17.4, 1.5), (6.0, 11.5, 17.8, 1.15)]):
        solid("eye%d_%s" % (k, side), IRIS, mesh((size, size * .9, 1.2), 30 + k, cuts=0, rough=0), parent="thorax",
              offset=(s * x, y, z), tag="eye")
    solid("spinner_" + side, BRISTLE, tube([(s * 2.5, -33, 12), (s * 3.5, -39, 11)], [(1.8, 1.8), (.4, .4)], sides=5),
          parent="abdomen")


# ---------------------------------------------------------------- limbs, rebuilt for every pose
HIPS = [(5, 14), (8, 7), (8, 1), (5, -5)]              # front to back, on the right side
FEET = [(19, 38), (41, 13), (41, -8), (22, -38)]
BENDS = [(6, -1), (1.5, 6), (1.5, -6), (6, 1)]         # where the knee stands out from the straight line


def leg(name, hip, knee, foot, seed):
    """Registers the three pieces of a leg between its joints and returns their names."""
    ankle = lerp(knee, foot, .68)
    # thin where it leaves the body and at every joint, full between them: each leg stands on its own
    solid(name + "_thigh", LIMB, tube([hip, lerp(hip, knee, .28), lerp(hip, knee, .65), knee],
                                      [(1.3, 1.3), (2.0, 2.0), (4.3, 4.3), (2.4, 2.4)], sides=8, seed=seed, jitter=.06))
    solid(name + "_knee", BRISTLE, tube([lerp(knee, hip, .07), add(knee, (0, 0, 1.2)), lerp(knee, ankle, .09)],
                                        [(2.2, 2.2), (3.0, 3.0), (2.2, 2.2)], sides=6))
    solid(name + "_shin", LIMB, tube([knee, lerp(knee, ankle, .4), ankle], [(2.2, 2.2), (3.6, 3.6), (1.7, 1.7)],
                                     sides=8, seed=seed + 1, jitter=.06))
    solid(name + "_tip", BRISTLE, tube([ankle, foot], [(2.1, 2.1), (.5, .5)], sides=5))
    return [name + "_thigh", name + "_knee", name + "_shin", name + "_tip"]


def fangs(out, spread, push):
    for s, side in ((-1, "l"), (1, "r")):
        solid("fang_" + side, TUSK, tube([(s * 3.5, 16 + push, 10), (s * (5.5 + spread), 22 + push, 9),
                                          (s * (2.0 + spread), 26 + push, 5)], [(2.6, 2.6), (1.8, 1.8), (.3, .3)],
                                         sides=6))
        solid("palp_" + side, CHITIN, tube([(s * 7, 14 + push, 10), (s * (11 + spread), 20 + push, 9),
                                            (s * (9 + spread), 26 + push, 5)], [(2.4, 2.4), (2.0, 2.0), (.8, .8)],
                                           sides=6, seed=4))
        for name in ("fang_" + side, "palp_" + side):
            out[name] = ((0, 0, 0), IDENTITY)


def pose(shift=0.0, turn=0.0, wag=0.0, swell=0.0, spread=0.0, strides=((0, 0),) * 8, web=0.0):
    """shift moves the body forward over its feet; strides are (sideways, forward) for each foot, left
    legs first; web is how far a spit has flown."""
    out = {}
    lean = rot((0, 0, 1), turn)
    body = (0, shift, 0)
    out["thorax"] = (body, lean)
    out["abdomen"] = (add(body, (0, -swell, 0)), matmul(lean, rot((0, 0, 1), wag)))
    fangs(out, spread, shift)
    for i, (s, side) in enumerate(((-1, "l"), (1, "r"))):
        for k in range(4):
            dx, dy = strides[i * 4 + k]
            hip = (s * HIPS[k][0], HIPS[k][1] + shift, 10)
            foot = (s * (FEET[k][0] + dx), FEET[k][1] + dy, 1.5)
            middle = lerp(hip, foot, .46)
            knee = (middle[0] + s * BENDS[k][0], middle[1] + BENDS[k][1], (22, 14)[k % 2])
            for name in leg("leg%d%s" % (k, side), hip, knee, foot, 10 + k * 3 + i):
                out[name] = ((0, 0, 0), IDENTITY)
    if web:
        for n, angle in enumerate((-.45, -.2, 0, .22, .48)):
            start = (math.sin(angle) * web * 8, 24 + shift + math.cos(angle) * web * 6, 8)
            end = (math.sin(angle) * web * 18, 27 + shift + math.cos(angle) * web * 15, 7)
            solid("strand%d" % n, WEB, tube([start, lerp(start, end, .6), end], [(.5, .5), (.9, .9), (1.7, 1.7)],
                                            sides=5))
            out["strand%d" % n] = ((0, 0, 0), IDENTITY)
    return out


def steps(t, reach):
    """Legs alternate in two sets of four: a foot swings forward, drawn in a little, then pushes back."""
    feet = []
    for i in range(2):
        for k in range(4):
            phase = t + math.pi * ((i + k) % 2)
            lift = max(0.0, math.cos(phase))
            feet.append((-4.5 * lift, reach * math.sin(phase)))
    return tuple(feet)


def idle(i):
    breath = (0, .5, 1.0, 1.2, .7, .2)[i]
    twitch = [(0, 0)] * 8
    if i in (2, 3):
        twitch[0], twitch[4] = (-2, -3), (1, 2)
    return pose(swell=breath, spread=(0, 0, .8, 1.4, .6, 0)[i], strides=tuple(twitch), wag=(0, .02, .04, .02, -.02, 0)[i])


def walk(i, n, reach):
    t = math.tau * i / n
    return pose(turn=math.sin(t) * .05, wag=-math.sin(t) * .12, strides=steps(t, reach))


def attack(i):
    """Six frames as the game times them: two to wind up, two to spit, two to recover."""
    def legs(front, second, back):
        half = [front, second, back, back]
        return tuple(half) * 2

    keys = [
        # front legs rise and part, the body draws back
        pose(shift=-3, spread=2, strides=legs((6, 2), (1, 2), (1, 0))),
        pose(shift=-7, swell=2.5, spread=4, strides=legs((11, 7), (3, 4), (2, 0))),
        # and it throws itself forward, spitting
        pose(shift=5, spread=3, strides=legs((-5, 7), (0, 2), (1, -3)), web=.55),
        pose(shift=6, spread=2, strides=legs((-4, 6), (0, 2), (1, -3)), web=1.15),
        pose(shift=1, spread=1, strides=legs((0, 2), (0, 1), (0, 0))),
        pose(),
    ]
    return keys[i]


def curl(p, twitch=0.0):
    """Rolled onto its back, the legs folding in over the belly."""
    out = {}
    over = rot((0, 1, 0), math.pi * smooth(p * 1.4))
    pivot = (0, -6, 12)
    for name in ("thorax", "abdomen"):
        out[name] = (add(pivot, apply(over, sub((0, 0, 0), pivot))), over)
    fangs(out, -1.5 * p, -2 * p)
    for i, (s, side) in enumerate(((-1, "l"), (1, "r"))):
        for k in range(4):
            hx, hy = HIPS[k]
            hip = (s * hx, hy, 10)
            open_foot = (s * FEET[k][0], FEET[k][1], 1.5)
            open_knee = (s * (FEET[k][0] * .55 + BENDS[k][0]), (hy + FEET[k][1]) * .5 + BENDS[k][1], (22, 14)[k % 2])
            shut_knee = (s * (21 - k % 2 * 2), hy * 2.1 - 4, 24)
            shut_foot = (s * (3 + k % 2 * 4), hy * 1.2 - 3 + twitch * (-1) ** k, 30)
            knee = lerp(open_knee, shut_knee, smooth(p))
            foot = lerp(open_foot, shut_foot, smooth(p * 1.1))
            for name in leg("leg%d%s" % (k, side), hip, knee, foot, 10 + k * 3 + i):
                out[name] = ((0, 0, 0), IDENTITY)
    return out


# the pale belly with its own red mark, seen once it lies on its back
solid("belly", MARK, tube([(0, -12, 6.2), (0, -19, 5.4), (0, -27, 6.6)], [(1.5, 1), (4.5, 1.2), (1.5, 1)], sides=6),
      parent="abdomen")

DEATH_FRAMES = 8


def scene(anim, i):
    extra = {"eyes": 1.0, "glow": 1.0, "dust": [], "flash": 0.0}
    if anim == "idle":
        placed = idle(i)
    elif anim == "walk":
        placed = walk(i, 8, 6)
    elif anim == "run":
        placed = walk(i, 6, 8.5)
    elif anim == "attack":
        placed = attack(i)
    elif anim == "hit":
        half = ((4, 3), (3, 1), (3, -1), (4, -3))
        placed = pose(shift=(-6, -3)[i], spread=(3, 1)[i], strides=half + half)
        extra.update(eyes=(0.0, 1.0)[i], flash=(.5, 0.0)[i])
    else:
        placed = curl((0, .12, .35, .6, .85, 1.0, .96, 1.0)[i], twitch=(0, 0, 0, 0, 0, 2, -1.5, 0)[i])
        extra["eyes"] = 1.0 if i < 2 else 0.0
        extra["flash"] = .35 if i == 0 else 0.0
        if i in (2, 3, 4):
            extra["dust"] = [((x, y, 2), 5 - (i - 2) * 1.5) for x, y in ((-20, -8), (19, -20), (12, 14), (-13, 20))]
    return placed, extra


ANIMATIONS = {       # name: (frames, fps, loop)
    "idle": (6, 5, True),
    "walk": (8, 10, True),
    "run": (6, 14, True),
    "attack": (6, 12, False),
    "hit": (2, 12, False),
    "death": (DEATH_FRAMES, 10, False),
}
TIMING = {"attack": [320, 330, 60, 80, 220, 230], "hit": [120, 400], "death": [90] * 7 + [1200]}
PICKS = [("idle", 0), ("walk", 2), ("attack", 1), ("attack", 2), ("attack", 3), ("hit", 0), ("death", 3),
         ("death", 7)]

if __name__ == "__main__":
    run(sys.argv[1:], "spider", scene, ANIMATIONS, TIMING, PICKS, frame=108, origin=(54, 54), contact=8,
        directions=1, elevation=math.pi / 2, scale=.8, shadow=.8)
