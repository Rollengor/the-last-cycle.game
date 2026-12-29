"""The mushroom creature, seen from straight above: a rotting cap tipped back, and just clear of its front edge
the foot of the stem with a pair of eyes. It has no limbs and moves by hopping.

    python3 tools/pixel/mushroom_model.py [--preview DIR]

One drawing facing down the screen, which the game turns to where the creature faces.
"""
import math
import pathlib
import random
import sys

from PIL import Image

from model import (BRISTLE, CHILDREN, CAP, IDENTITY, IRIS, MOSS, SNOUT, STALK, TUSK, add, apply, matmul, mesh, rot, run, fluff, smooth, solid, sub,
                   tube)

CAP_AT = (0, -2, 26)          # the middle of the cap's rim: over the stem, as seen from above
SCALE = .9
SPORE_REACH = 80             # pixels: the reach of spore_cloud.tres

# ---------------------------------------------------------------- the stem and its eyes
def stem(reach=23.0, width=1.0):
    """Registers the stem: hidden under the cap but for its foot, where the eyes are, at reach."""
    at = [(0, -12, 12), (0, -7, 12), (0, 4, 12), (0, reach - 8, 11), (0, reach, 10), (0, reach + 5, 8)]
    round_ = [(2.5, 2.5), (8, 7), (10, 9), (16, 10), (14.5, 8), (7, 4)]
    solid("stem", STALK, tube(at, [(w * width, h) for w, h in round_], sides=11, seed=1, jitter=.07))


for s, side in ((-1, "l"), (1, "r")):
    solid("socket_" + side, BRISTLE, tube([(s * 1.8, 0, 0), (s * 11.6, -2.8, -.3)], [(4, 1.4), (3.8, 1.4)], sides=6))
    solid("eye_" + side, IRIS, mesh((3.9, 1.6, 1.1), 40, cuts=0, rough=0), tag="eye")
# root threads trailing from the foot
for k, (x, y, bend) in enumerate([(-13, 16, -5), (13, 17, 5), (-6, 26, -2), (7, 26, 3)]):
    solid("thread%d" % k, BRISTLE, tube([(x * .7, y - 2, 6), (x + bend * .5, y + 2, 3), (x + bend, y + 3, 1)],
                                        [(1.6, 1.4), (1.0, .9), (.2, .2)], sides=4))


# ---------------------------------------------------------------- the cap
WARTS = [(-8, 4, 20.5, 3.8), (7, -6, 20.8, 3.2), (6, 10, 18.5, 2.4), (-6, -12, 17.5, 2.7), (15, 3, 14.5, 2.3),
         (-16, -3, 13.5, 2.2), (-1, 17, 12.5, 1.8), (10, -15, 12, 1.9), (0, 0, 23.6, 1.7)]


def cap(swell=1.0, flat=1.0):
    """Registers the cap around its own middle: swell widens it, flat below 1 lets it sag."""
    w, h = 23 * swell, flat
    solid("cap", CAP, tube([(0, 0, -3 * h), (0, 0, 2 * h), (0, 0, 11 * h), (0, 0, 19 * h), (0, 0, 23 * h)],
                           [(w * .84, w * .82), (w, w * .98), (w * .85, w * .83), (w * .55, w * .54), (w * .18, w * .18)],
                           sides=24, seed=5, jitter=.015))
    CHILDREN["cap"] = []
    # pale warts scattered over the dome
    for k, (x, y, z, size) in enumerate(WARTS):
        solid("wart%d" % k, TUSK, mesh((size, size * .9, size * .55), 50 + k, cuts=8, rough=.12), parent="cap",
              offset=(x * swell, y * swell, z * flat))
    # the pale gills, whose edges show all round the rim and face up when the cap rolls over
    for k in range(32):
        a = math.tau * k / 32
        solid("gill%d" % k, STALK, tube([(math.cos(a) * 5, math.sin(a) * 5, -3.6),
                                         (math.cos(a) * 25.4 * swell, math.sin(a) * 24.8 * swell, -1.5)],
                                        [(.5, .5), (1.5, .9)], sides=4), parent="cap")


# ---------------------------------------------------------------- poses
def pose(shift=0.0, turn=0.0, swell=1.0, flat=1.0, length=1.0, width=1.0, size=0.0, tip=-.08):
    """shift leans it forward, length and width squash and stretch the stem, tip tilts the cap (negative
    lowers its front), size brings it nearer the eye above, for the top of a hop."""
    grow = 1 + size
    cap(swell * grow, flat)
    # the eyes stay just clear of the cap's front edge, however it swells
    eye_y = CAP_AT[1] * grow + 22.5 * swell * grow + 5.5 + (length - 1) * 7
    stem(eye_y, width * grow)
    lean = rot((0, 0, 1), turn)
    flat_ = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    out = {"stem": ((0, shift, 0), lean),
           "cap": ((CAP_AT[0], CAP_AT[1] * grow + shift, CAP_AT[2]), matmul(lean, rot((1, 0, 0), tip)))}
    eye_y += shift
    for s, side in ((-1, "l"), (1, "r")):
        out["socket_" + side] = ((0, eye_y + 1.2, 22), flat_)
        out["eye_" + side] = ((s * 6.8 * grow, eye_y, 23), rot((0, 0, 1), -s * .3))
    for k in range(4):
        out["thread%d" % k] = ((0, shift + eye_y - shift - 20, 0), lean)
    return out


def idle(i):
    breath = (0, .3, .7, 1.0, .6, .2)[i]
    return pose(swell=1 + .04 * breath, length=1 - .06 * breath, width=1 + .03 * breath, flat=1 - .05 * breath)


# one hop: gather, spring, sail, land
HOP = {"lift": (0, 4, 14, 22, 23, 14, 5, 0),
       "length": (.72, 1.2, 1.12, 1.0, .98, 1.08, 1.16, .66),
       "width": (1.18, .86, .92, 1.0, 1.0, .95, .9, 1.24),
       "swell": (1.1, .94, .98, 1.02, 1.04, 1.0, .96, 1.16),
       "flat": (.8, 1.15, 1.05, 1.0, .95, 1.05, 1.1, .7),
       "tip": (-.08, -.02, -.05, -.08, -.11, -.13, -.14, -.05)}


def walk(i):
    return pose(length=HOP["length"][i], width=HOP["width"][i], swell=HOP["swell"][i], flat=HOP["flat"][i],
                tip=HOP["tip"][i], size=HOP["lift"][i] / 190)


def attack(i):
    """Six frames as the game times them: two to wind up, two to burst, two to recover."""
    keys = [
        pose(shift=-2, swell=1.1, flat=.95, length=.86, width=1.08),
        pose(shift=-3, swell=1.26, flat=1.2, length=.66, width=1.2, tip=-.01),
        pose(shift=2, swell=1.18, flat=.55, length=1.15, width=.95, tip=-.15),
        pose(shift=1, swell=1.1, flat=.62, length=1.08, tip=-.13),
        pose(swell=.93, flat=.85, length=.92, width=1.05),
        pose(),
    ]
    return keys[i]


DEATH_FRAMES = 8


def death(i):
    """The stem gives way, and the cap rolls off backwards, gills up."""
    p = (0, .08, .2, .45, .75, 1.0, .96, 1.0)[i]
    out = pose(length=1 - .25 * p, width=1 + .2 * p)
    over = smooth((p - .1) / .9)
    out["cap"] = ((15 * over, CAP_AT[1] - 26 * over, 26 - 18 * over + math.sin(over * math.pi) * 14),
                  matmul(rot((0, 0, 1), .6 * over), rot((1, 0, 0), -.08 * (1 - over) + math.pi * over)))
    out["stem"] = (out["stem"][0], rot((0, 0, 1), -.35 * over))
    return out


def shut(placed):
    """Its eyes closed: only the dark sockets are left."""
    return {name: at for name, at in placed.items() if not name.startswith("eye")}


def cloud(radius, count, size, turn=0.0):
    rng = random.Random(count * 7 + int(radius))
    out = []
    for k in range(count):
        a = math.tau * (k + turn) / count + rng.uniform(-.12, .12)
        r = radius * rng.uniform(.88, 1.04) / SCALE      # the cloud keeps its size: it matches the warning
        out.append(((math.cos(a) * r, math.sin(a) * r, 2), size * rng.uniform(.75, 1.2) / SCALE))
    return out


CLOUD_SIZE, CLOUD_FRAMES = 148, 8
CLOUD_REACH = 62             # pixels: the reach of the patch in mushroom_creature.tres


def haze(radius, strength):
    """A soft round puff, in a few steps of thinning so that it stays pixel art."""
    r = int(radius)
    puff = Image.new("RGBA", (r * 2 + 1, r * 2 + 1))
    px = puff.load()
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            near = max(0.0, 1 - math.hypot(x, y) / (r + .5))
            px[x + r, y + r] = (214, 221, 226, round(min(1.0, near * 1.6) * 6) * strength // 6)
    return puff


def death_cloud():
    """The patch of spores it leaves behind, as a loop: the frames side by side."""
    sheet = Image.new("RGBA", (CLOUD_SIZE * CLOUD_FRAMES, CLOUD_SIZE))
    for i in range(CLOUD_FRAMES):
        turn = math.tau * i / CLOUD_FRAMES
        frame = Image.new("RGBA", (CLOUD_SIZE, CLOUD_SIZE))
        rng = random.Random(21)

        def place(picture, away, angle, wander):
            phase = rng.uniform(0, math.tau)
            x = CLOUD_SIZE / 2 + math.cos(angle) * away + math.cos(turn + phase) * wander
            y = CLOUD_SIZE / 2 + math.sin(angle) * away + math.sin(turn + phase) * wander
            frame.alpha_composite(picture, (int(x) - picture.width // 2, int(y) - picture.height // 2))

        for count, away, radius in ((1, 0, 28), (6, 21, 23), (11, 41, 19)):
            for k in range(count):
                swell = 1 + .12 * math.sin(turn + k * 2.1 + away)
                place(haze(radius * swell * rng.uniform(.85, 1.1), 84), away,
                      math.tau * k / count + rng.uniform(-.2, .2), 3.5)
        for k in range(34):
            seed = Image.new("RGBA", (13, 13))
            fluff(seed, 6, 6, random.Random(k))
            place(seed, CLOUD_REACH * .95 * math.sqrt((k + .5) / 34), k * 2.4, 4)
        sheet.paste(frame, (i * CLOUD_SIZE, 0))
    return sheet


def scene(anim, i):
    extra = {"eyes": 1.0, "glow": 1.0, "dust": [], "flash": 0.0, "dust_style": "fluff", "lift": 0,
             "casts": {"stem"}}
    if anim == "idle":
        placed = idle(i)
        extra["dust"] = [((-20 + i * 2, -22 - i * 3, 34), 1.8), ((22, -6 - i * 4, 30), 1.5)]
    elif anim == "walk":
        placed = walk(i)
        extra["lift"] = HOP["lift"][i]
        if i == 7:       # a puff of spores where it lands
            extra["dust"] = cloud(30, 10, 3.5)
    elif anim == "attack":
        placed = attack(i)
        if i < 2:        # spores gather under the swelling cap
            extra["dust"] = cloud(34 - i * 4, 10 + i * 4, 3 + i, i * .5)
        elif i == 2:     # and burst out to the edge of the warning
            extra["dust"] = cloud(56, 22, 7.5) + cloud(36, 14, 6, .5)
        elif i == 3:
            extra["dust"] = cloud(SPORE_REACH - 9, 34, 7) + cloud(58, 22, 6, .5)
        elif i == 4:
            extra["dust"] = cloud(SPORE_REACH - 2, 30, 4, .3)
    elif anim == "hit":
        placed = pose(shift=(-7, -3)[i], swell=(1.14, 1.05)[i], length=(.75, .9)[i], width=(1.16, 1.06)[i])
        extra["flash"] = (.5, 0.0)[i]
        if i == 0:
            placed = shut(placed)
    else:
        placed = death(i)
        if i >= 3:       # the cap has come off and lies with a shadow of its own
            extra.update(casts={"stem", "cap"}, spread=.8)
        if i >= 2:
            placed = shut(placed)
        extra["flash"] = .35 if i == 0 else 0.0
        if 2 <= i <= 6:
            extra["dust"] = cloud(20 + (i - 2) * 11, 18, 6.5 - (i - 2) * 1.2, i * .3)
    return placed, extra


ANIMATIONS = {       # name: (frames, fps, loop)
    "idle": (6, 5, True),
    "walk": (8, 11, True),
    "attack": (6, 12, False),
    "hit": (2, 12, False),
    "death": (DEATH_FRAMES, 9, False),
}
TIMING = {"attack": [400, 400, 80, 90, 300, 300], "hit": [120, 400], "death": [100] * 7 + [1200]}
PICKS = [("walk", 0), ("walk", 3), ("attack", 1), ("attack", 2), ("attack", 3), ("hit", 0), ("death", 3),
         ("death", 7)]

if __name__ == "__main__":
    run(sys.argv[1:], "mushroom", scene, ANIMATIONS, TIMING, PICKS, frame=184, origin=(92, 92), contact=8,
        directions=1, elevation=math.pi / 2, scale=SCALE, shadow=.8)
    args = sys.argv[1:]
    out = pathlib.Path(args[args.index("--preview") + 1]) if "--preview" in args else \
        pathlib.Path(__file__).resolve().parents[2] / "assets/topdown/mushroom"
    death_cloud().save(out / "spore_cloud.png")
