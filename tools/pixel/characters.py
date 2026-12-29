"""Draws the sheets of the townspeople, the things lying in the world and the portrait.

    python3 tools/pixel/characters.py

golem_model.py draws the golem, boar_model.py the boar, spider_model.py the spider and mushroom_model.py
the mushroom, and thornhart_model.py the Thornhart. The townspeople are stand-ins until each of them is
drawn properly. A sheet is NAME_ANIMATION.png (a row per direction, clockwise from east; a column per
frame) with NAME.json beside the set.
"""

import json
import pathlib

from PIL import Image, ImageDraw, ImageFilter

import hero
from hero import part, tone

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/topdown"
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


# ---------- stand-ins ----------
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
    townsfolk()
    things()
    portrait()


if __name__ == "__main__":
    main()
