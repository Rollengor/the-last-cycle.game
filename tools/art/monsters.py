"""The other creatures of Springlands, built like the wolf in characters.py.

    blender --background --factory-startup --python tools/art/monsters.py -- WHAT OUT_DIR

WHAT is sample (a few frames of each, to judge the models) or the name of one creature.
"""

import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import characters as c  # noqa: E402
from progress import Progress  # noqa: E402

add, mix, surface = c.add, c.mix, c.surface
ANIMATIONS = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "hit": 3, "death": 6}


def motion(i, frames, anim):
    """What all creatures share: where in the cycle, the swing of a step, and how far they have fallen."""
    t, end = i / frames, i / max(1.0, frames - 1)
    step = {"walk": 0.6, "run": 1.0}.get(anim, 0.0) * math.sin(math.tau * t)
    bob = {"idle": 0.014, "walk": 0.025, "run": 0.05}.get(anim, 0.0) * abs(math.sin(math.tau * t))
    flinch = [-0.12, -0.08, -0.03][i] if anim == "hit" else 0.0
    return t, step, bob, flinch, end if anim == "death" else 0.0


def mushroom(scene, yaw, i, frames, anim):
    f = c.Figure(scene, yaw)
    t, step, bob, flinch, fall = motion(i, frames, anim)
    squash, puff = 0.0, 0.0
    if anim == "attack":  # Crouches, swells and bursts.
        squash = [0.08, 0.2, -0.14, -0.08, 0.03, 0.0][i]
        puff = [0.0, 0.1, 1.0, 0.7, 0.25, 0.0][i]
    stem, gill, cap, spot = (surface("cbbd9a", "skin"), surface("8a6a50", "leather"), surface("b8542c", "leather"),
                             surface("efe0a8", "skin", 0.35))
    low = 1.0 - fall * 0.62
    body = (flinch, 0, (0.45 - squash * 0.4 + bob) * low)
    neck = (flinch * 1.4, 0, (0.78 - squash + bob) * low)
    f.limb("stem", stem, (0, 0, 0.14), body, 0.2, 0.19 + squash * 0.3)
    f.limb("stem", stem, body, neck, 0.19 + squash * 0.3, 0.14)
    for side in (-1.0, 1.0):
        foot = (step * side * 0.16, side * 0.15, 0.07 + max(0.0, step * side) * 0.08)
        f.limb("leg%d" % side, stem, (0, side * 0.11, 0.28 * low), foot, 0.1, 0.085)
        hand = add(body, (0.1 - step * side * 0.12 + puff * 0.1, side * (0.34 + puff * 0.1), -0.12 + puff * 0.2))
        f.limb("arm%d" % side, stem, add(body, (0.02, side * 0.15, 0.08)), hand, 0.065, 0.04)
        for k in (-1.0, 0.0, 1.0):
            f.solid(gill, hand, add(hand, (0.07, k * 0.045, -0.04)), 0.022, 0.006)
    # A heavy cap with gills underneath and pale warts.
    top = add(neck, (-0.03, 0, 0.09 - squash * 0.2))
    wide = 0.46 + squash * 0.35 - fall * 0.04
    f.shell(cap, top, wide, wide, 0.3 - squash * 0.3, 0.0)
    f.shell(gill, add(top, (0, 0, 0.005)), wide * 0.94, wide * 0.94, 0.05, -1.0)
    rng = random.Random(8)
    for _ in range(14):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.85
        p = add(top, (math.cos(a) * r * wide, math.sin(a) * r * wide, math.sqrt(1.0 - r * r) * (0.3 - squash * 0.3)))
        s = rng.uniform(0.022, 0.05)
        f.solid(spot, p, add(p, (0, 0, 0.008)), s, s * 0.7)
    for side in (-1.0, 1.0):
        f.solid(surface("17121a", "leather"), add(neck, (0.14, side * 0.07, -0.08)), add(neck, (0.145, side * 0.07, -0.085)), 0.035, 0.035)
        f.solid(surface("ffcf4a", "skin", 3.0), add(neck, (0.172, side * 0.07, -0.08)), add(neck, (0.174, side * 0.07, -0.081)), 0.013, 0.013)
    for k in range(int(puff * 40)):  # Spores flung out.
        a, r = k * 2.4, 0.35 + puff * 0.5 * (0.4 + (k % 5) / 5.0)
        p = (math.cos(a) * r, math.sin(a) * r, 0.25 + (k % 7) * 0.09)
        f.solid(surface("e8d24a", "skin", 2.0), p, p, 0.018, 0.018)
    f.flush()


def spider(scene, yaw, i, frames, anim):
    f = c.Figure(scene, yaw)
    t, step, bob, flinch, fall = motion(i, frames, anim)
    rear_up, spit = 0.0, 0.0
    if anim == "attack":
        rear_up = [0.08, 0.2, 0.06, 0.02, 0.0, 0.0][i]
        spit = [0.0, 0.0, 1.0, 0.6, 0.0, 0.0][i]
    hide, dark, mark = surface("3d3a47", "fur"), surface("1c1a22", "leather"), surface("9be04a", "metal", 1.0)
    low = 1.0 - fall * 0.65
    body = (flinch + 0.08, 0, (0.34 + bob) * low + rear_up * 0.6)
    tail = (flinch - 0.34, 0, (0.42 + bob) * low)
    f.limb("abdomen", hide, add(tail, (0.06, 0, 0)), add(tail, (-0.14, 0, 0.02)), 0.24, 0.19)
    f.strands(hide, add(tail, (0.06, 0, 0)), add(tail, (-0.14, 0, 0.02)), 0.245, 0.195, 260, 0.06, (-1, 0, 0), 31, 0.008, 0.4)
    for k in range(3):
        p = add(tail, (-0.12 + k * 0.1, 0, 0.215 - k * 0.0))
        f.solid(mark, p, add(p, (0.03, 0, 0.012)), 0.04 - k * 0.006, 0.01)
    f.limb("thorax", dark, body, add(body, (0.16, 0, 0.0)), 0.16, 0.13)
    head = add(body, (0.3, 0, -0.01 + rear_up * 0.3))
    f.limb("head", hide, add(body, (0.18, 0, 0)), head, 0.11, 0.085)
    for y, z, r in ((-0.04, 0.05, 0.028), (0.04, 0.05, 0.028), (-0.08, 0.035, 0.017), (0.08, 0.035, 0.017)):
        f.solid(surface("ff4a2a", "skin", 2.6), add(head, (0.07, y, z)), add(head, (0.072, y, z)), r, r)
    for side in (-1.0, 1.0):
        fang = add(head, (0.12, side * 0.05, -0.05))
        f.solid(dark, add(head, (0.06, side * 0.05, -0.03)), fang, 0.032, 0.02)
        f.solid(surface("e8e2cc", "skin"), fang, add(fang, (0.02, -side * 0.015, -0.08)), 0.017, 0.003)
    # Eight jointed legs, stepping in alternate fours.
    for side in (-1.0, 1.0):
        for n, (reach, out) in enumerate(((0.52, 0.34), (0.22, 0.56), (-0.14, 0.57), (-0.48, 0.4))):
            phase = 1.0 if (n + (side > 0)) % 2 else -1.0
            lift = max(0.0, step * phase) * 0.14
            foot = (reach + step * phase * 0.13, side * (out + 0.18) * (1.0 - fall * 0.35), 0.02 + lift)
            root = add(body, (0.12 - n * 0.09, side * 0.11, -0.02))
            if anim == "attack" and n == 0:
                foot = add(foot, (0.1 * rear_up * 4, 0, rear_up * 1.6))
            knee = mix(root, foot, 0.45)
            knee = (knee[0], knee[1], (0.62 + lift) * low + rear_up * (0.5 if n < 2 else 0.0))
            name = "leg%d_%d" % (side, n)
            f.limb(name, hide, root, knee, 0.05, 0.034)
            f.limb(name, dark, knee, foot, 0.034, 0.012)
    if spit > 0.0:
        web = surface("eef3f4", "skin", 1.0)
        for k in range(14):
            p = add(head, (0.18 + k * 0.026 * spit, math.sin(k * 2.1) * 0.05, -0.04 + math.cos(k * 1.7) * 0.04))
            f.solid(web, p, p, 0.02, 0.02)
    f.flush()


def golem(scene, yaw, i, frames, anim):
    f = c.Figure(scene, yaw)
    t, step, bob, flinch, fall = motion(i, frames, anim)
    lift, lean = 0.0, 0.0
    if anim == "attack":  # Both fists up, then into the ground.
        lift = [0.55, 1.0, 0.1, -0.05, 0.0, 0.0][i]
        lean = [-0.08, -0.14, 0.3, 0.3, 0.14, 0.04][i]
    bark, root, moss = surface("6b4c30", "wood"), surface("4a3524", "wood"), surface("5d7a2c", "fur")
    heart = surface("9fe070", "metal", 2.2)
    low = 1.0 - fall * 0.55
    hip = (flinch - 0.02, 0, (0.55 + bob) * low)
    chest = (flinch + lean * 0.6, 0, (1.0 + bob) * low)
    head = add(chest, (0.16 + lean * 0.4, 0, 0.22 * low))
    f.limb("trunk", bark, hip, chest, 0.2, 0.34)
    rng = random.Random(5)
    for k in range(22):  # Twisted roots wound over the trunk.
        a, b = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        low_end = add(hip, (math.cos(a) * 0.2, math.sin(a) * 0.2, rng.uniform(-0.05, 0.1)))
        high_end = add(chest, (math.cos(b) * 0.31, math.sin(b) * 0.33, rng.uniform(-0.1, 0.18)))
        f.solid(root, low_end, mix(low_end, high_end, 0.55), 0.04, 0.035)
        f.solid(root, mix(low_end, high_end, 0.55), high_end, 0.035, 0.028)
    f.solid(heart, add(chest, (0.3, 0, -0.04)), add(chest, (0.31, 0, -0.08)), 0.075, 0.055)
    f.limb("head", bark, add(head, (-0.02, 0, -0.02)), add(head, (0.04, 0, 0.02)), 0.14, 0.12)
    for side in (-1.0, 1.0):
        f.solid(heart, add(head, (0.15, side * 0.05, 0.02)), add(head, (0.155, side * 0.05, 0.02)), 0.025, 0.025)
        horn = add(head, (-0.06, side * 0.1, 0.1))
        f.solid(root, horn, add(horn, (-0.08, side * 0.12, 0.2)), 0.04, 0.012)
        f.solid(root, add(horn, (-0.05, side * 0.07, 0.12)), add(horn, (0.02, side * 0.14, 0.2)), 0.022, 0.006)
        shoulder = add(chest, (0, side * 0.34, 0.1))
        f.limb("moss%d" % side, moss, shoulder, add(shoulder, (-0.08, side * 0.04, 0.05)), 0.17, 0.12)
        hand = (flinch + 0.14 - step * side * 0.2 + max(0.0, lean) * 1.5 - max(0.0, lift) * 0.15, side * (0.55 - lift * 0.2),
                max(0.14, (0.4 + lift * 1.15) * low - max(0.0, lean) * 0.55))
        elbow = add(mix(shoulder, hand, 0.5), (-0.08, side * 0.1, 0.0))
        f.limb("arm%d" % side, bark, shoulder, elbow, 0.14, 0.11)
        f.limb("arm%d" % side, bark, elbow, hand, 0.12, 0.17)
        for k in (-1.0, 0.0, 1.0):
            f.solid(root, hand, add(hand, (0.16, k * 0.09, -0.11)), 0.055, 0.015)
        foot = (step * side * 0.2, side * 0.22, 0.09 + max(0.0, step * side) * 0.12)
        f.limb("leg%d" % side, bark, add(hip, (0, side * 0.14, 0)), foot, 0.14, 0.12)
        for k in (-1.0, 0.4, 1.0):
            f.solid(root, foot, (foot[0] + 0.17 * k, foot[1] + side * 0.12, 0.02), 0.06, 0.012)
    f.flush()


def thornhart(scene, yaw, i, frames, anim):
    f = c.Figure(scene, yaw, size=c.SIZE * 0.95)
    t, step, bob, flinch, fall = motion(i, frames, anim)
    duck, gather = 0.0, 0.0
    if anim == "attack":  # Head down, then a lunge.
        duck = [0.2, 0.38, 0.34, 0.3, 0.14, 0.04][i]
        gather = [-0.06, -0.14, 0.14, 0.14, 0.04, 0.0][i]
    coat, pale, dark = surface("5a5246", "fur"), surface("b9ab8c", "fur"), surface("231c17", "leather")
    horn, crystal = surface("d8cba6", "wood"), surface("5fe8c8", "metal", 1.6)
    low = 1.0 - fall * 0.6
    height = (0.86 + bob) * low
    rear = (-0.42 + gather + flinch, 0, height - 0.02)
    front = (0.24 + gather + flinch, 0, height + 0.05 - duck * 0.15)
    neck = (front[0] + 0.2, 0, front[2] + 0.34 * low - duck * 0.75)
    head = (neck[0] + 0.19, 0, neck[2] + 0.08 - duck * 0.2 - fall * 0.1)
    for n, (a, b, ra, rb) in enumerate(((rear, front, 0.2, 0.27), (front, neck, 0.2, 0.1), (neck, head, 0.1, 0.085))):
        f.limb("body", coat, a, b, ra, rb)
        f.strands(coat, a, b, ra, rb, 300, 0.07, (-1, 0, -0.5), 110 + n, 0.009, 0.3)
    mane = (add(front, (0.06, 0, -0.06)), add(neck, (0.02, 0, -0.07)))
    f.limb("mane", pale, mane[0], mane[1], 0.16, 0.08)
    f.strands(pale, mane[0], mane[1], 0.17, 0.09, 320, 0.14, (-0.2, 0, -1), 120, 0.01, 0.3)
    f.limb("muzzle", coat, head, add(head, (0.19, 0, -0.08)), 0.08, 0.042)
    f.solid(dark, add(head, (0.21, 0, -0.085)), add(head, (0.22, 0, -0.09)), 0.038, 0.032)
    for side in (-1.0, 1.0):
        f.solid(crystal, add(head, (0.07, side * 0.07, 0.015)), add(head, (0.075, side * 0.07, 0.014)), 0.022, 0.022)
        f.solid(coat, add(head, (-0.02, side * 0.07, 0.05)), add(head, (-0.08, side * 0.19, 0.09)), 0.035, 0.006)
        # Antlers: a beam that sweeps up and out, with tines and crystals growing from it.
        beam = [add(head, (x, side * y, z)) for x, y, z in
                ((-0.01, 0.05, 0.08), (-0.1, 0.2, 0.28), (-0.12, 0.36, 0.42), (0.0, 0.45, 0.55), (0.14, 0.45, 0.68))]
        for n, (a, b) in enumerate(zip(beam, beam[1:])):
            f.solid(horn, a, b, 0.045 - n * 0.007, 0.038 - n * 0.007)
        for n, tip in ((1, (0.2, 0.02, 0.16)), (2, (0.06, 0.04, 0.26)), (3, (-0.14, 0.04, 0.17))):
            f.solid(horn, beam[n], add(beam[n], (tip[0], side * tip[1], tip[2])), 0.026, 0.004)
        for n, size in ((2, 1.0), (3, 0.8), (4, 0.7)):
            f.solid(crystal, beam[n], add(beam[n], (-0.03, side * 0.05, 0.16 * size)), 0.04 * size, 0.004, False)
    for k, size in enumerate((0.7, 1.0, 1.2, 0.8)):  # Crystals along the back.
        base = add(mix(rear, front, 0.1 + k * 0.27), (0, 0, 0.2 + k * 0.02))
        f.solid(crystal, base, add(base, (-0.1 * size, 0.01, 0.2 * size)), 0.06 * size, 0.004, False)
        for side in (-1.0, 1.0):
            f.solid(crystal, add(base, (0, side * 0.06, -0.02)), add(base, (-0.08 * size, side * 0.13 * size, 0.08 * size)),
                    0.03 * size, 0.003, False)
    for side in (-1.0, 1.0):
        fy = side * 0.19
        for front_leg, base in ((True, front), (False, rear)):
            swing = step * side * (1 if front_leg else -1)
            hoof = (base[0] + 0.03 + swing * 0.22 + (gather if front_leg else -gather), fy, 0.05 + max(0.0, swing) * 0.16)
            top = add(base, (0, side * 0.15, -0.02))
            joint = add(mix(top, hoof, 0.55), (-0.05 if front_leg else -0.16, 0, 0))
            name = "leg%d%d" % (front_leg, side)
            f.limb(name, coat, top, joint, 0.11 if not front_leg else 0.095, 0.045)
            f.limb(name, pale, joint, hoof, 0.045, 0.032)
            f.solid(dark, add(hoof, (0.0, 0, 0.01)), add(hoof, (0.045, 0, -0.025)), 0.042, 0.048)
    f.solid(pale, add(rear, (-0.2, 0, 0.06)), add(rear, (-0.33, 0, 0.12)), 0.07, 0.025)
    f.flush()


CREATURES = {"mushroom": mushroom, "spider": spider, "golem": golem, "thornhart": thornhart}


def sample(scene, out):
    for name, pose in CREATURES.items():
        for row, anim, i in ((1, "idle", 0), (0, "walk", 2), (2, "attack", 1), (1, "attack", 2), (6, "idle", 0), (1, "death", 5)):
            c.frame(scene, out, name, pose, anim, ANIMATIONS[anim], row, i)


def main():
    what, out = sys.argv[sys.argv.index("--") + 1:][:2]
    scene = c.make_scene()
    if what == "sample":
        sample(scene, out)
        return
    progress = Progress(what, 8 * sum(ANIMATIONS.values()))
    c.sheets(scene, out, what, ANIMATIONS, CREATURES[what], progress)


if __name__ == "__main__":
    main()
