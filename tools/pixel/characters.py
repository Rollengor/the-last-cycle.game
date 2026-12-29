"""Draws the hero, the Root Golem and the Forest Spider seen from above.

    python3 tools/pixel/characters.py

Every direction is drawn anew from the same pose, so the light always falls from the top left.
Body coordinates are (forward, right) in art pixels. Writes NAME_ANIMATION.png (a row per direction,
clockwise from east; a column per frame) and NAME.json to assets/topdown/.
"""

import json
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from common import OUT_DIR, OUTLINE, shadow_of


class Body:
    """One frame of one character, turned to face `angle`."""

    def __init__(self, size, angle):
        self.size = size
        self.img = Image.new("RGBA", (size, size))
        self.c, self.s = math.cos(angle), math.sin(angle)

    def at(self, f, r):
        return (self.size / 2 + f * self.c - r * self.s, self.size / 2 + f * self.s + r * self.c)

    def poly(self, color, points, outline=True, rim=1):
        mask = Image.new("L", self.img.size)
        ImageDraw.Draw(mask).polygon([self.at(*p) for p in points], fill=255)
        if outline:
            self.img.paste(OUTLINE, (0, 0), mask.filter(ImageFilter.MaxFilter(3)))
        self.img.paste(color + (255,), (0, 0), mask)
        if rim:
            for offset, change in (((rim, rim), 34), ((-rim, -rim), -30)):
                edge = ImageChops.subtract(mask, ImageChops.offset(mask, *offset))
                self.img.paste(tuple(max(0, min(255, v + change)) for v in color) + (255,), (0, 0), edge)

    def oval(self, color, f, r, long, wide, **kw):
        self.poly(color, [(f + math.cos(i * math.tau / 20) * long, r + math.sin(i * math.tau / 20) * wide) for i in range(20)], **kw)

    def rock(self, color, f, r, long, wide, seed, **kw):
        g = random.Random(seed)
        points = []
        for i in range(8):
            k = g.uniform(.78, 1.15)
            points.append((f + math.cos(i * math.tau / 8) * long * k, r + math.sin(i * math.tau / 8) * wide * k))
        self.poly(color, points, **kw)

    def limb(self, color, a, b, width, **kw):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly(color, [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], **kw)

    def line(self, color, a, b, width=1):
        ImageDraw.Draw(self.img).line([self.at(*a), self.at(*b)], fill=color, width=width)

    def dot(self, color, f, r):
        x, y = self.at(f, r)
        ImageDraw.Draw(self.img).point((round(x), round(y)), fill=color)


# ---------- hero ----------
CLOAK, LEATHER, DARK, SKIN = (66, 100, 66), (128, 88, 54), (62, 44, 34), (206, 156, 118)
STEEL, GOLD, WOOD = (172, 180, 192), (198, 160, 70), (146, 102, 62)


def hero(body, pose):
    stride, lean = pose.get("stride", 0), pose.get("lean", 0)
    narrow, flare = pose.get("narrow", 1.0), pose.get("flare", 0)
    for side, shift in ((1, stride), (-1, -stride)):
        body.oval(DARK, 1 + shift, 3.5 * side * narrow, 3.6, 2.4)
    tail = 13 + flare
    body.poly(CLOAK, [(lean - 1, -7 * narrow), (lean - 1, 7 * narrow), (lean - 9, 8 * narrow), (lean - tail, 4 * narrow),
                      (lean - tail + 3, 1), (lean - tail - 1, -3 * narrow), (lean - 9, -8 * narrow)])
    body.line((40, 66, 44, 255), (lean - 3, 2), (lean - tail + 2, 2))
    body.line((92, 130, 84, 255), (lean - 4, -3), (lean - tail + 3, -4))
    right, left = pose.get("right", (4, 8)), pose.get("left", (4, -8))
    for side, hand in ((1, right), (-1, left)):
        body.limb(LEATHER, (lean, 6 * side * narrow), hand, 4.2)
    body.oval(LEATHER, lean, 0, 5, 7 * narrow)
    for side in (1, -1):
        body.oval((142, 100, 62), lean, 6.5 * side * narrow, 3.8, 3.4)
    # Sword in the right hand.
    angle = math.radians(pose.get("sword", 12))
    reach = pose.get("reach", 15)
    ux, uy = math.cos(angle), math.sin(angle)
    tip = (right[0] + ux * reach, right[1] + uy * reach)
    body.limb(STEEL, (right[0] + ux * 2, right[1] + uy * 2), tip, 2.6)
    body.line((240, 245, 252, 255), (right[0] + ux * 3, right[1] + uy * 3), tip)
    body.limb(GOLD, (right[0] + ux * 2 - uy * 3.5, right[1] + uy * 2 + ux * 3.5),
              (right[0] + ux * 2 + uy * 3.5, right[1] + uy * 2 - ux * 3.5), 2, rim=0)
    body.oval(DARK, right[0], right[1], 2.4, 2.4)
    # Shield on the left arm.
    body.oval(STEEL, left[0] + 1, left[1] - 1, 4.6, 5.6)
    body.oval(WOOD, left[0] + 1, left[1] - 1, 3.2, 4.2, outline=False)
    body.oval(STEEL, left[0] + 1, left[1] - 1, 1.4, 1.4)
    # Hood and face.
    head = lean + pose.get("nod", 1)
    body.oval(CLOAK, head, 0, 5.4, 5.2, rim=2)
    body.oval((34, 26, 26), head + 3, 0, 2.2, 3.2, outline=False, rim=0)
    body.line(SKIN + (255,), (head + 4, -1.5), (head + 4, 1.5))
    body.line((40, 66, 44, 255), (head - 4, 0), (head + 1, 0))


def swing(body, start, end, color=(236, 244, 255), radius=21):
    """The bright arc a blade leaves behind, in degrees from straight ahead."""
    layer = Image.new("RGBA", body.img.size)
    d = ImageDraw.Draw(layer)
    steps = 18
    for i in range(steps):
        a, b = math.radians(start + (end - start) * i / steps), math.radians(start + (end - start) * (i + 1) / steps)
        points = [body.at(math.cos(t) * k, math.sin(t) * k) for t, k in ((a, radius), (b, radius), (b, radius - 5), (a, radius - 5))]
        d.polygon(points, fill=color + (int(30 + 190 * (i + 1) / steps),))
    body.img.alpha_composite(layer)


def orb(body, f, radius, color):
    x, y = body.at(f, 0)
    d = ImageDraw.Draw(body.img)
    for k, c in ((1.0, color), (.6, (255, 214, 120)), (.3, (255, 250, 220))):
        d.ellipse([x - radius * k, y - radius * k, x + radius * k, y + radius * k], fill=c + (255,))


def hand_for(angle, far=8):
    a = math.radians(max(-80, min(110, angle)) * .7 + 25)
    return (math.cos(a) * far, math.sin(a) * far)


def walk_pose(t, big):
    wave = math.sin(t * math.tau)
    return {"stride": wave * (6 if big else 4), "lean": 2 if big else 0, "flare": (3 if big else 1) + abs(wave),
            "right": (4 - wave * 2, 8), "left": (4 + wave * 2, -8), "sword": 16 + wave * 5}


def swing_frames(angles, reach, trail_color):
    frames = []
    for i, angle in enumerate(angles):
        pose = {"sword": angle, "right": hand_for(angle), "reach": reach, "lean": (-1, -2, 2, 3, 2, 1)[i],
                "stride": (1, 2, 4, 4, 3, 1)[i], "left": (3, -8)}
        if i in (2, 3):
            pose["trail"] = (angles[i - 1], angle, trail_color, reach + 7)
        frames.append(pose)
    return frames


HERO = {
    "idle": (5, True, [{"lean": k, "right": (4 + k, 8), "left": (4 + k, -8), "sword": 14, "flare": k} for k in (0, .5, 1, .5)]),
    "walk": (9, True, [walk_pose(i / 8, False) for i in range(8)]),
    "run": (13, True, [walk_pose(i / 8, True) for i in range(8)]),
    "attack": (0, False, swing_frames((95, 125, 30, -45, -80, -35), 15, (236, 244, 255))),
    "heavy": (0, False, swing_frames((140, 165, 20, -60, -110, -55), 18, (255, 214, 130))),
    "skill": (0, False, [{"right": (7 + k, 4), "left": (7 + k, -4), "sword": 100, "lean": lean, "glow": glow} for k, lean, glow in
                         ((0, -1, 2), (1, -2, 4), (4, 2, 6), (4, 2, 4), (2, 1, 2), (0, 0, 0))]),
    "interact": (12, False, [{"lean": k, "nod": 2, "right": (5 + k * 2, 5), "sword": 60} for k in (1, 2, 3, 1)]),
    "dodge": (17, False, [{"lean": 3, "narrow": n, "flare": f, "stride": s, "right": (2, 6), "left": (2, -6), "sword": 150}
                          for n, f, s in ((.9, 2, 3), (.7, 7, 5), (.65, 10, 3), (.75, 7, -3), (.9, 3, -1))]),
    "hit": (14, False, [{"lean": -3, "sword": 50, "red": .6}, {"lean": -2, "sword": 40, "red": .25}, {"lean": -1, "sword": 25}]),
    "death": (10, False, [{"lean": -2 - i * 1.4, "nod": 1 + i, "flare": i * 1.5, "narrow": 1 + i * .04, "stride": 2 + i,
                           "right": (3, 8 + i), "left": (3, -8 - i), "sword": 40 + i * 14, "red": .5 if i == 0 else 0,
                           "dim": 1 - i * .07} for i in range(6)]),
}


def draw_hero(body, pose):
    hero(body, pose)
    if "trail" in pose:
        swing(body, pose["trail"][0], pose["trail"][1], pose["trail"][2], pose["trail"][3])
    if pose.get("glow"):
        orb(body, 15, pose["glow"], (240, 120, 46))


# ---------- root golem ----------
STONE, MOSS, ROOT, CRYSTAL = (112, 102, 88), (94, 112, 54), (96, 68, 42), (86, 222, 214)


def golem(body, pose):
    stride, apart = pose.get("stride", 0), pose.get("apart", 0)
    for side, shift in ((1, stride), (-1, -stride)):
        body.rock((84, 76, 66), shift - 2, 8 * side, 7, 5.5, 3 + side)
    fists = [f + 7 for f in pose.get("fists", (6, 6))]
    big = pose.get("big", 1.0)
    for i, side in enumerate((1, -1)):
        hand = (fists[i], side * (17 - pose.get("close", 0) + apart))
        elbow = ((fists[i] - 2) * .35, side * (18 + apart))
        body.limb(ROOT, (-2, side * 9), elbow, 6)
        body.limb(ROOT, elbow, hand, 5)
        body.rock((126, 114, 98), hand[0], hand[1], 7.5 * big, 6.5 * big, 11 + i, rim=2)
    body.rock(STONE, -3, 0, 11, 12 + apart * .4, 21, rim=2)
    for side in (1, -1):
        body.rock((128, 118, 100), -3, side * (11 + apart), 8.5, 7, 31 + side, rim=2)
    for f, r, k in ((-6, -10, 3.4), (-7, 6, 2.6), (-2, 13, 2.2), (-8, -2, 2.0)):
        body.rock(MOSS, f, r + apart * (1 if r > 0 else -1), k, k, int(k * 10), outline=False)
    body.line(ROOT + (255,), (-9, -8), (2, -4), 2)
    body.line(ROOT + (255,), (-8, 9), (1, 3), 2)
    body.rock((146, 134, 112), 11 + pose.get("lean", 0), 0, 6, 5, 41, rim=2)
    glow = pose.get("core", 1.0)
    shine = tuple(int(c * glow + 40 * (1 - glow)) for c in CRYSTAL)
    body.poly(shine, [(3, 0), (-1, 4), (-6, 0), (-1, -4)])
    body.dot((230, 255, 250, 255), 0, -1)
    for side in (-2, 2):
        body.line(shine + (255,), (14 + pose.get("lean", 0), side), (15 + pose.get("lean", 0), side))


def slam(body, size):
    """Cracks and flying stones where the fists land."""
    d = ImageDraw.Draw(body.img)
    g = random.Random(5)
    for i in range(14):
        a = g.uniform(-1.3, 1.3)
        inner, outer = 14, 14 + size * g.uniform(.6, 1.2)
        d.line([body.at(12 + math.cos(a) * 4, math.sin(a) * inner), body.at(12 + math.cos(a) * size, math.sin(a) * outer)],
               fill=(46, 36, 28, 255), width=1)
        x, y = body.at(14 + math.cos(a) * size * 1.3, math.sin(a) * outer * 1.1)
        d.rectangle([x, y, x + 1, y + 1], fill=(170, 156, 128, 255))


def golem_walk(t):
    wave = math.sin(t * math.tau)
    return {"stride": wave * 5, "fists": (6 - wave * 6, 6 + wave * 6), "lean": abs(wave)}


GOLEM = {
    "idle": (5, True, [{"apart": k * .5, "core": .75 + k * .25} for k in (0, .5, 1, .5)]),
    "walk": (8, True, [golem_walk(i / 8) for i in range(8)]),
    "run": (11, True, [golem_walk(i / 8) for i in range(8)]),
    "attack": (0, False, [{"fists": (f, f), "big": b, "close": c, "lean": l, "slam": s} for f, b, c, l, s in
                          ((0, 1.1, 2, -1, 0), (-5, 1.3, 4, -3, 0), (17, 1.15, 9, 4, 9), (19, 1.05, 9, 4, 15),
                           (14, 1.0, 6, 2, 0), (9, 1.0, 2, 0, 0))]),
    "hit": (14, False, [{"lean": -3, "apart": 2, "red": .5}, {"lean": -2, "apart": 1, "red": .2}, {"lean": -1}]),
    "death": (10, False, [{"apart": i * 2.6, "fists": (6 + i * 2, 6 - i * 2), "stride": i, "lean": i * 1.5,
                           "core": max(0, 1 - i * .25), "dim": 1 - i * .06} for i in range(6)]),
}


def draw_golem(body, pose):
    golem(body, pose)
    if pose.get("slam"):
        slam(body, pose["slam"])


# ---------- forest spider ----------
HIDE, LEG, MARK = (70, 52, 66), (92, 68, 78), (190, 52, 46)
LEGS = (((4, 4), (13, 10), (17, 14)), ((2, 5), (6, 15), (7, 21)), ((0, 5), (-6, 15), (-9, 20)), ((-2, 4), (-12, 10), (-18, 13)))


def spider(body, pose):
    t, curl, rear = pose.get("t", 0), pose.get("curl", 0), pose.get("rear", 0)
    for side in (1, -1):
        for i, (hip, knee, foot) in enumerate(LEGS):
            phase = math.sin((t + (i % 2) * .5 + (0 if side > 0 else .25)) * math.tau) * pose.get("step", 0)
            k = (knee[0] + phase * .5, knee[1] * (1 - curl * .35))
            f = (foot[0] + phase, foot[1] * (1 - curl * .65))
            if i == 0 and rear:
                k, f = (knee[0] + rear * 2, knee[1] - rear * 3), (foot[0] + rear * 4, foot[1] - rear * 8)
            h, k, f = [(p[0], p[1] * side) for p in (hip, k, f)]
            body.limb(LEG, h, k, 2.8, rim=0)
            body.limb(HIDE, k, f, 1.8, rim=0)
            body.dot((150, 110, 116, 255), k[0], k[1])
    lunge = pose.get("lunge", 0)
    for side in (1, -1):
        body.limb(HIDE, (7 + lunge, 2 * side), (11 + lunge + rear, 3 * side), 2.4)
        body.line((226, 218, 190, 255), (11 + lunge + rear, 3 * side), (13 + lunge + rear, 1 * side))
    body.oval(HIDE, 3 + lunge, 0, 5.5, 5, rim=2)
    body.oval((62, 44, 58), -7 + lunge * .5, 0, 8.5, 7.5, rim=2)
    body.poly(MARK, [(-3, 0), (-7, 3), (-8, 0), (-7, -3)], outline=False, rim=0)
    body.poly(MARK, [(-9, 0), (-13, 2), (-13, -2)], outline=False, rim=0)
    for side in (-2, 2):
        body.dot((255, 90, 70, 255), 7 + lunge, side)


def splat(body, size):
    d = ImageDraw.Draw(body.img)
    g = random.Random(9)
    for _ in range(int(size * 4)):
        x, y = body.at(g.gauss(-3, size), g.gauss(0, size))
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(104, 22, 28, 255))


SPIDER = {
    "idle": (5, True, [{"t": 0, "rear": k * .15} for k in (0, 1, 0, 0)]),
    "walk": (10, True, [{"t": i / 8, "step": 3} for i in range(8)]),
    "run": (15, True, [{"t": i / 8, "step": 4} for i in range(8)]),
    "attack": (0, False, [{"rear": r, "lunge": l} for r, l in ((.5, -1), (1, -3), (.6, 3), (.3, 4), (.2, 2), (0, 0))]),
    "hit": (14, False, [{"curl": .3, "lunge": -3, "red": .6}, {"curl": .2, "lunge": -2, "red": .25}, {"lunge": -1}]),
    "death": (10, False, [{"curl": i / 5, "splat": i * .9, "dim": 1 - i * .08} for i in range(6)]),
}


def draw_spider(body, pose):
    if pose.get("splat"):
        splat(body, pose["splat"])
    spider(body, pose)


def finish(body, pose):
    img = body.img
    alpha = img.getchannel("A")
    if pose.get("red"):
        img = Image.blend(img, Image.new("RGBA", img.size, (206, 54, 40, 255)), pose["red"])
    if pose.get("dim", 1) < 1:
        img = ImageEnhance.Brightness(img).enhance(pose["dim"])
    img.putalpha(alpha)
    out = shadow_of(img, 3, 4, 125)
    out.alpha_composite(img)
    return out


def build(name, size, directions, animations, draw):
    meta = {"frame": size, "directions": directions, "animations": {}}
    for animation, (fps, loop, poses) in animations.items():
        sheet = Image.new("RGBA", (size * len(poses), size * directions))
        for row in range(directions):
            for column, pose in enumerate(poses):
                body = Body(size, math.tau * row / directions)
                draw(body, pose)
                sheet.paste(finish(body, pose), (column * size, row * size))
        sheet.save(OUT_DIR / ("%s_%s.png" % (name, animation)))
        meta["animations"][animation] = {"fps": fps, "loop": loop}
    (OUT_DIR / (name + ".json")).write_text(json.dumps(meta, indent=1))
    print(name, len(animations), "animations,", directions, "directions")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build("hero", 64, 16, HERO, draw_hero)
    build("golem", 96, 8, GOLEM, draw_golem)
    build("spider", 64, 8, SPIDER, draw_spider)
