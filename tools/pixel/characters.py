"""Draws the sheets of enemies and townspeople, the things lying in the world and the portrait.

    python3 tools/pixel/characters.py

The spider and the golem are the art kit's. The wolf, the mushroom, the Thornhart and the townspeople
are stand-ins until each of them is drawn properly. Every creature is drawn facing down the screen
and turned. A sheet is NAME_ANIMATION.png (a row per direction, clockwise from east; a column per
frame) with NAME.json beside the set.
"""

import json
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

import hero
from hero import part, tone

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/topdown"
KIT = ROOT / "art-kit/assets/characters"
CANVAS = 128
DIRECTIONS = 8


def shadowed(body):
    solid = body.getchannel("A").point(lambda v: 255 if v > 200 else 0)
    core = Image.new("L", body.size)
    core.paste(solid, (5, 7))
    halo = core.filter(ImageFilter.MaxFilter(5)).point(lambda v: v * 65 // 255)
    alpha = Image.composite(core.point(lambda v: v * 140 // 255), halo, core)
    out = Image.new("RGBA", body.size, (8, 7, 10, 0))
    out.putalpha(alpha)
    out.alpha_composite(body)
    return out


def write(name, animations, directions=DIRECTIONS):
    """animations: name -> (fps, loop, frames), the frames square and facing down, anchor in the middle."""
    folder = OUT / name
    folder.mkdir(parents=True, exist_ok=True)
    angles = [360 * row / directions - 90 for row in range(directions)] if directions > 1 else [0]
    turned = {key: [hero.turns(f, angles) for f in frames] for key, (_, _, frames) in animations.items()}
    reach = 0
    for columns in turned.values():
        for column in columns:
            for img in column:
                x0, y0, x1, y1 = img.getbbox()
                c = img.width // 2
                reach = max(reach, c - x0, x1 - c, c - y0, y1 - c)
    size = (reach + 9) * 2
    meta = {"frame": size, "directions": directions, "animations": {}}
    for key, (fps, loop, frames) in animations.items():
        sheet = Image.new("RGBA", (size * len(frames), size * directions))
        for column, views in enumerate(turned[key]):
            for row, img in enumerate(views):
                edge = (img.width - size) // 2
                sheet.paste(shadowed(img.crop((edge, edge, edge + size, edge + size))), (column * size, row * size))
        sheet.save(folder / ("%s_%s.png" % (name.split("/")[-1], key)))
        meta["animations"][key] = {"fps": fps, "loop": loop}
    (folder / (name.split("/")[-1] + ".json")).write_text(json.dumps(meta, indent=1))
    print(name, size, "px")


def squared(img, anchor):
    out = Image.new("RGBA", (CANVAS, CANVAS))
    out.paste(img, (CANVAS // 2 - anchor[0], CANVAS // 2 - anchor[1]))
    return out


def creature(name, stills, walk, attack, death):
    """The six animations the game asks of an enemy."""
    write(name, {"idle": (5, True, stills), "walk": (9, True, walk), "run": (13, True, walk),
                 "attack": (12, False, attack), "hit": (12, False, [death[0]]), "death": (9, False, death)})


def from_kit(name):
    meta = json.loads((KIT / ("%s_sheet.json" % name)).read_text())
    sheet = Image.open(KIT / ("%s_noshadow.png" % name)).convert("RGBA")
    w, h = meta["frameWidth"], meta["frameHeight"]

    def frames(animation):
        info = meta["animations"][animation]
        return [squared(sheet.crop((i * w, info["row"] * h, (i + 1) * w, (info["row"] + 1) * h)), meta["anchor"])
                for i in range(info["frames"])]

    attack = frames("attack")
    # Six frames for the game: two of warning, the blow (the kit's frame 4) in the third and fourth.
    picked = [attack[min(i, len(attack) - 1)] for i in (0, 2, 4, 5, 6, len(attack) - 1)]
    creature(name, frames("idle"), frames("walk"), picked, frames("death"))


# ---------- stand-ins ----------
def beast(name, hide, mane, scale, antlers=False):
    """A four-legged animal seen from above, head toward the bottom."""
    def pose(step=0.0, lunge=0.0, fall=0.0):
        img = Image.new("RGBA", (CANVAS, CANVAS))
        c = CANVAS // 2

        def at(x, y):
            return (c + x * scale, c + (y + lunge) * scale)

        def oval(color, x, y, rx, ry, depth=3):
            (px, py) = at(x, y)
            part(img, color, [("e", [px - rx * scale, py - ry * scale, px + rx * scale, py + ry * scale])], depth)

        for side, along, phase in ((-1, -9, 1), (1, -9, -1), (-1, 8, -1), (1, 8, 1)):
            oval(tone(hide, -30)[:3], side * (8 + 5 * fall), along + step * phase * 4, 3, 5, 1)
        part(img, mane, [("p", [at(-3, -16), at(3, -16), at(1 + 8 * fall, -30), at(-1 + 8 * fall, -30)])], 2)
        oval(hide, 0, -5, 9 - 2 * fall, 14, 4)
        oval(mane, 0, 6, 10, 9, 4)
        oval(hide, 0, 16, 7, 7, 3)
        part(img, hide, [("p", [at(-4, 19), at(4, 19), at(0, 28)])], 2)
        for side in (-1, 1):
            part(img, mane, [("p", [at(side * 7, 10), at(side * 3, 14), at(side * 9, 18)])], 1)
            if antlers:
                for tip in ((18, 4), (20, 16), (13, 26)):
                    ImageDraw.Draw(img).line([at(side * 5, 15), at(side * 11, tip[1] - 2), at(side * tip[0], tip[1])],
                                             fill=(214, 196, 150, 255), width=max(2, int(2 * scale)))
        if not fall:
            d = ImageDraw.Draw(img)
            for side in (-1, 1):
                d.point([at(side * 3, 18), at(side * 2, 18)], fill=(255, 200, 70, 255))
        return img

    creature(name, [pose(), pose(0.2), pose(0.35), pose(0.2)], [pose(math.sin(i / 6 * math.tau)) for i in range(6)],
             [pose(lunge=l) for l in (-3, -6, 7, 10, 4, 0)], [pose(fall=f, step=f) for f in (0.2, 0.5, 0.8, 1.0)])


def mushroom():
    def pose(squash=0.0, lunge=0.0, fall=0.0, step=0.0):
        img = Image.new("RGBA", (CANVAS, CANVAS))
        c = CANVAS // 2
        for side in (-1, 1):
            part(img, (150, 132, 108), [("e", [c + side * 9 - 5, c + 8 + side * step * 4, c + side * 9 + 5, c + 20 + side * step * 4])], 1)
        r = 19 + squash + 4 * fall
        y = c - 2 + lunge
        part(img, (150, 56, 44), [("e", [c - r, y - r, c + r, y + r])], 5)
        for dx, dy, s in ((-8, -7, 4), (7, -9, 3), (9, 5, 4), (-6, 8, 3), (0, -1, 2)):
            part(img, (222, 206, 176), [("e", [c + dx - s, y + dy - s, c + dx + s, y + dy + s])], 1)
        if not fall:
            d = ImageDraw.Draw(img)
            for side in (-1, 1):
                d.rectangle([c + side * 6 - 1, y + r - 2, c + side * 6 + 1, y + r], fill=(255, 220, 90, 255))
        return img

    creature("mushroom", [pose(), pose(1), pose(2), pose(1)], [pose(step=math.sin(i / 6 * math.tau)) for i in range(6)],
             [pose(s, l) for s, l in ((2, -2), (4, -4), (-1, 6), (-1, 8), (1, 3), (0, 0))],
             [pose(fall=f) for f in (0.2, 0.5, 0.8, 1.0)])


def townsfolk():
    for name, cloak, body in (("bran", (96, 70, 54), (110, 84, 60)), ("edward", (70, 72, 112), (92, 84, 96)),
                              ("lina", (140, 82, 96), (128, 104, 78)), ("mira", (104, 116, 62), (120, 92, 70)),
                              ("tom", (146, 112, 54), (100, 80, 62))):
        colors = {"cloak": cloak, "body": body, "boot": hero.BOOT, "trim": None}
        frames = []
        for bob in (0, .6, 1.2, .6):
            pose = hero.standing(colors, hero.pose(bob=bob, hand=(24, 46), shield=(56, 46)))
            img = pose["under"]
            img.alpha_composite(pose["over"])
            frames.append(squared(img, hero.ANCHOR))
        write("npc/" + name, {"idle": (4, True, frames)}, directions=1)


def things():
    folder = OUT / "world"
    folder.mkdir(parents=True, exist_ok=True)

    def save(name, draw):
        img = Image.new("RGBA", (32, 32))
        draw(img, ImageDraw.Draw(img))
        img.save(folder / (name + ".png"))

    def shard(img, d):
        part(img, (176, 196, 216), [("p", [(9, 24), (20, 5), (24, 10), (15, 27)])])

    def spores(img, d):
        for x, y, r in ((10, 19, 6), (21, 21, 5), (17, 11, 4)):
            part(img, (150, 110, 170), [("e", [x - r, y - r, x + r, y + r])])

    def web(img, d):
        for end in ((2, 4), (30, 6), (28, 28), (4, 26), (16, 1)):
            d.line([(16, 16), end], fill=(214, 214, 220, 220))
        for r in (6, 11):
            d.ellipse([16 - r, 16 - r, 16 + r, 16 + r], outline=(214, 214, 220, 190))

    def branch(img, d):
        part(img, (128, 96, 62), [("p", [(4, 24), (25, 7), (28, 10), (8, 27)])])
        part(img, (128, 96, 62), [("p", [(14, 16), (8, 8), (11, 7), (17, 14)])])

    def root(img, d):
        for points in ([(16, 8), (6, 26)], [(16, 8), (17, 28)], [(16, 8), (27, 23)]):
            d.line(points, fill=(20, 15, 20, 255), width=6)
            d.line(points, fill=(134, 100, 74, 255), width=4)

    def chest(opened):
        def draw(img, d):
            part(img, (128, 90, 54), [("p", [(5, 11), (27, 11), (27, 26), (5, 26)])], 3)
            if opened:
                part(img, (40, 28, 24), [("p", [(8, 13), (24, 13), (24, 20), (8, 20)])], 1)
            else:
                d.line([(6, 17), (26, 17)], fill=tone(hero.GOLD), width=2)
                part(img, hero.GOLD, [("p", [(14, 15), (18, 15), (18, 21), (14, 21)])], 1)
        return draw

    def journal(img, d):
        part(img, (222, 208, 170), [("p", [(9, 7), (23, 9), (21, 26), (7, 24)])])
        for y in (12, 16, 20):
            d.line([(11, y), (20, y + 1)], fill=(100, 80, 60, 255))

    def stone(img, d):
        part(img, (130, 128, 122), [("p", [(8, 28), (8, 9), (16, 3), (24, 9), (24, 28)])], 3)
        for y in (13, 18, 23):
            d.line([(11, y), (21, y)], fill=(120, 200, 230, 255))

    for name, draw in (("shard", shard), ("spores", spores), ("web", web), ("branch", branch), ("root", root),
                       ("chest0", chest(False)), ("chest1", chest(True)), ("journal", journal), ("stone", stone)):
        save(name, draw)


def portrait():
    pose = hero.standing(hero.ARMORS["ranger"], hero.pose())
    img = pose["under"]
    img.alpha_composite(pose["over"])
    img.crop((32, 12, 80, 60)).resize((192, 192), Image.NEAREST).save(OUT / "hero/portrait.png")


def main():
    from_kit("spider")
    from_kit("golem")
    beast("wolf", (96, 92, 96), (66, 62, 70), 1.0)
    beast("thornhart", (120, 86, 58), (72, 92, 56), 1.55, antlers=True)
    mushroom()
    townsfolk()
    things()
    portrait()


if __name__ == "__main__":
    main()
