"""Draws the trial screen: a river bank with a bridge, a path, trees, rocks and a camp.

    python3 tools/pixel/terrain.py

Textures, the bridge, the tent, crowns and boulders are cut from the style reference; the shape of the
land, the banks, the path and where everything stands are drawn here. Writes ground.png, the standing
things and trial.json (positions and collision, in art pixels) to assets/topdown/.
"""

import json
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from common import METRE, OUT_DIR, OUTLINE, SHADOW, reference, shadow_of, to_palette

W, H = 40 * METRE, 24 * METRE
rng = random.Random(11)
REF = reference()
SRC = REF.convert("RGBA")

# Boxes in the reference that hold one material each.
TEXTURES = {
    "grass": [(372, 40, 396, 60), (428, 138, 458, 158), (432, 228, 458, 250), (446, 248, 466, 270), (600, 336, 630, 352)],
    "dirt": [(508, 196, 532, 214), (520, 214, 544, 236), (526, 298, 546, 314), (506, 150, 534, 168)],
    "water": [(346, 96, 376, 128), (352, 130, 386, 158), (340, 286, 366, 306)],
}
RIVER = [(372, -30), (344, 80), (384, 178), (392, 262), (366, 340), (322, 440), (352, 610)]
RIVER_HALF = 42
PATHS = [
    ([(-20, 300), (120, 272), (230, 286), (330, 262), (455, 262), (560, 246), (650, 292), (760, 262), (980, 226)], 19),
    ([(585, 262), (640, 190), (700, 140), (770, 118)], 13),
    ([(650, 292), (672, 370), (700, 396)], 14),
]
# The reference bridge and where it lands.
BRIDGE_BOX = (334, 160, 455, 219)
BRIDGE_AT = (330, 232)


def noise(cell):
    small = Image.new("L", (W // cell + 2, H // cell + 2))
    small.putdata([rng.randrange(256) for _ in range(small.width * small.height)])
    return small.resize((small.width * cell, small.height * cell), Image.BILINEAR).crop((0, 0, W, H))


def ragged(mask, blur, amount, cell=7):
    """Breaks the straight edge of a mask."""
    soft = mask.filter(ImageFilter.GaussianBlur(blur))
    rough = ImageChops.add(soft, noise(cell).point(lambda v: int((v - 128) * amount) + 128), 1.0, -128)
    return rough.point(lambda v: 255 if v > 128 else 0)


def quilt(name):
    """A field of one material, patched together from the reference."""
    patches = [SRC.crop(box) for box in TEXTURES[name]]
    field = Image.new("RGBA", (W, H))
    mean = patches[0].resize((1, 1), Image.BOX).getpixel((0, 0))
    field.paste(mean, (0, 0, W, H))
    for y in range(-12, H, 10):
        for x in range(-12, W, 12):
            patch = rng.choice(patches)
            if rng.random() < .5:
                patch = patch.transpose(Image.FLIP_LEFT_RIGHT)
            mask = Image.new("L", patch.size)
            ImageDraw.Draw(mask).ellipse([1, 1, patch.width - 2, patch.height - 2], fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(3))
            field.paste(patch, (x + rng.randint(-5, 5), y + rng.randint(-5, 5)), mask)
    return field


def stroke(points, half):
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    d.line(points, fill=255, width=half * 2, joint="curve")
    for x, y in points:
        d.ellipse([x - half, y - half, x + half, y + half], fill=255)
    return mask


def cut(box, shape=None, outline=True, wobble=0.0):
    """A thing cut out of the reference. shape: a polygon in reference pixels, else an ellipse."""
    part = SRC.crop(box)
    mask = Image.new("L", part.size)
    d = ImageDraw.Draw(mask)
    if shape:
        d.polygon([(x - box[0], y - box[1]) for x, y in shape], fill=255)
    else:
        cx, cy = part.width / 2, part.height / 2
        points = []
        for i in range(28):
            a, k = math.tau * i / 28, 1 - rng.random() * wobble
            points.append((cx + math.cos(a) * (cx - 2) * k, cy + math.sin(a) * (cy - 2) * k))
        d.polygon(points, fill=255)
    pad = Image.new("RGBA", (part.width + 4, part.height + 4))
    m = Image.new("L", pad.size)
    m.paste(mask, (2, 2))
    if outline:
        pad.paste(OUTLINE, (0, 0), m.filter(ImageFilter.MaxFilter(3)))
    body = Image.new("RGBA", pad.size)
    body.paste(part, (2, 2))
    pad.paste(body, (0, 0), m)
    return pad


def lit(sprite):
    """A light rim above and to the left, a dark one below and to the right."""
    alpha = sprite.getchannel("A")
    out = sprite.copy()
    for offset, factor in (((2, 2), 1.3), ((-2, -2), .7)):
        rim = ImageChops.subtract(alpha, ImageChops.offset(alpha, *offset))
        out.paste(ImageEnhance.Brightness(sprite).enhance(factor), (0, 0), rim)
    out.putalpha(alpha)
    return out


def put(base, sprite, x, y, shadow=None):
    """Draws a sprite centred on x, y, over its shadow."""
    at = (int(x - sprite.width / 2), int(y - sprite.height / 2))
    if shadow:
        big = Image.new("RGBA", (sprite.width + 24, sprite.height + 24))
        big.paste(sprite, (0, 0))
        base.alpha_composite(shadow_of(big, *shadow), at) if at[0] >= 0 and at[1] >= 0 else \
            base.paste(SHADOW + (255,), at, shadow_of(big, *shadow).getchannel("A"))
    layer = Image.new("RGBA", base.size)
    layer.paste(sprite, at)
    base.alpha_composite(layer)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    grass, dirt, water = quilt("grass"), quilt("dirt"), quilt("water")
    # Lighter and darker stretches of grass, so that the field is not even.
    tone = noise(90).point(lambda v: max(0, v - 120) * 3)
    grass = Image.composite(ImageEnhance.Brightness(grass).enhance(1.14), grass, tone)
    tone = noise(60).point(lambda v: max(0, v - 130) * 3)
    base = Image.composite(ImageEnhance.Brightness(grass).enhance(.74), grass, tone)

    bare = noise(46).point(lambda v: 255 if v > 190 else 0)
    base.paste(dirt, (0, 0), ragged(bare, 7, 2.2, 3))

    path = Image.new("L", (W, H))
    for points, half in PATHS:
        path = ImageChops.lighter(path, stroke(points, half))
    d = ImageDraw.Draw(path)
    d.ellipse([632, 340, 790, 450], fill=255)
    fringe = ragged(path, 5, 1.3, 4)
    base.paste(ImageEnhance.Brightness(dirt).enhance(.82), (0, 0), ImageChops.subtract(ragged(path.filter(ImageFilter.MaxFilter(9)), 6, 1.6, 3), fringe))
    base.paste(ImageEnhance.Brightness(dirt).enhance(1.22), (0, 0), fringe)
    # Ruts along the path.
    d = ImageDraw.Draw(base)
    for points, half in PATHS:
        for side in (-.35, .4):
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                length = math.hypot(bx - ax, by - ay)
                nx, ny = -(by - ay) / length, (bx - ax) / length
                for i in range(int(length / 7)):
                    if rng.random() < .55:
                        t = i * 7 / length
                        x = ax + (bx - ax) * t + nx * half * side + rng.randint(-1, 1)
                        y = ay + (by - ay) * t + ny * half * side + rng.randint(-1, 1)
                        x2, y2 = x + (bx - ax) / length * 6, y + (by - ay) / length * 6
                        d.line([(x, y), (x2, y2)], fill=(48, 38, 28, 255))
                        d.line([(x, y + 1), (x2, y2 + 1)], fill=(108, 88, 62, 255))

    river = ragged(stroke(RIVER, RIVER_HALF), 6, 1.4, 9)
    bank = ragged(stroke(RIVER, RIVER_HALF + 9), 6, 1.8, 6)
    base.paste(ImageEnhance.Brightness(dirt).enhance(.55), (0, 0), ImageChops.subtract(bank, river))
    base.paste(water, (0, 0), river)
    # Shade under the banks, deeper towards the upper one, which the light does not reach.
    edge = ImageChops.subtract(river, ImageChops.offset(river, 6, 7))
    base.paste((10, 20, 26, 255), (0, 0), edge.point(lambda v: v * 150 // 255))
    edge = ImageChops.subtract(river, ImageChops.offset(river, -2, -2))
    base.paste((120, 140, 132, 255), (0, 0), ImageChops.multiply(edge, noise(5).point(lambda v: 255 if v > 140 else 0)))

    stones = [lit(cut(box, wobble=.25)) for box in ((443, 77, 461, 91), (454, 78, 474, 92), (466, 141, 480, 153), (388, 332, 404, 350))]
    boulders = [lit(cut(box, wobble=.18)) for box in ((503, 332, 537, 356), (548, 16, 576, 46), (527, 42, 551, 68), (640, 18, 672, 52))]
    # Stones along both banks.
    for (ax, ay), (bx, by) in zip(RIVER, RIVER[1:]):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / length, (bx - ax) / length
        for side in (-1, 1):
            step = 0.0
            while step < length:
                t = step / length
                stone = rng.choice(stones)
                if rng.random() < .45:
                    stone = stone.resize((stone.width * 2 // 3, stone.height * 2 // 3), Image.NEAREST)
                off = side * (RIVER_HALF + rng.randint(-2, 5))
                x, y = ax + (bx - ax) * t + nx * off, ay + (by - ay) * t + ny * off
                if rng.random() < .8:
                    put(base, stone, x, y, (2, 3, 110))
                step += rng.randint(9, 18)
        for _ in range(int(length / 26)):
            t, off = rng.random(), rng.uniform(-.55, .55) * RIVER_HALF
            x, y = ax + (bx - ax) * t + nx * off, ay + (by - ay) * t + ny * off
            if rng.random() < .35:
                d = ImageDraw.Draw(base)
                d.arc([x - 9, y - 4, x + 9, y + 9], 200, 340, fill=(88, 112, 112, 255))

    # Cobbles where the path meets the bridge.
    cobble = SRC.crop((552, 96, 586, 128))
    for x, y in ((312, 262), (290, 270), (468, 262), (492, 258), (268, 280)):
        mask = Image.new("L", cobble.size)
        for _ in range(7):
            cx, cy = rng.randint(6, 28), rng.randint(6, 26)
            ImageDraw.Draw(mask).ellipse([cx - 6, cy - 5, cx + 6, cy + 5], fill=255)
        layer = Image.new("RGBA", base.size)
        layer.paste(cobble, (x - 17, y - 16), ragged_small(mask))
        base.alpha_composite(layer)

    tufts(base, river, path)
    bushes(base, river, path)

    # Small things that lie flat.
    for box, x, y in (((452, 236, 512, 274), 612, 436), ((612, 292, 646, 316), 540, 130), ((418, 58, 470, 82), 170, 150)):
        piece = cut(box, outline=False, wobble=.3)
        piece.putalpha(piece.getchannel("A").filter(ImageFilter.GaussianBlur(1)))
        put(base, piece, x, y)

    bridge = cut(BRIDGE_BOX, outline=True, shape=[
        (335, 161), (452, 161), (454, 217), (437, 217), (424, 208), (366, 206), (352, 217), (335, 217)])
    big = Image.new("RGBA", (bridge.width + 20, bridge.height + 20))
    big.paste(bridge, (0, 0))
    layer = Image.new("RGBA", base.size)
    layer.paste(shadow_of(big, 5, 9), (BRIDGE_AT[0] - 2, BRIDGE_AT[1] - 2))
    base.alpha_composite(layer)
    layer = Image.new("RGBA", base.size)
    layer.paste(bridge, (BRIDGE_AT[0] - 2, BRIDGE_AT[1] - 2))
    base.alpha_composite(layer)

    rock_mask = cliff(base)
    things, solids = [], []

    def stand(name, sprite, x, y, radius, kind="prop", shadow=(5, 7, 120), lift=0):
        pad = Image.new("RGBA", (sprite.width + 16, sprite.height + 16))
        pad.paste(sprite, (8, 8))
        # The shadow belongs to the ground; the thing itself is sorted with the people.
        put(base, shadow_of(pad, shadow[0], shadow[1] + lift, shadow[2]), x, y)
        to_palette(sprite, REF).save(OUT_DIR / (name + ".png"))
        things.append({"art": name, "x": x, "y": y - lift, "kind": kind})
        if radius:
            solids.append({"x": x, "y": y, "r": radius})

    crowns = [lit(cut(box, wobble=.22)) for box in ((425, 276, 488, 334), (462, 327, 516, 372), (438, 6, 492, 62))]
    crowns = [c.resize((int(c.width * 1.15), int(c.height * 1.15)), Image.NEAREST) for c in crowns]
    for i, crown in enumerate(crowns):
        to_palette(crown, REF).save(OUT_DIR / ("tree_%d.png" % i))
    # Trees: the trunk blocks, the crown is drawn above everyone.
    for x, y, i in ((34, 34, 0), (96, 18, 1), (160, 52, 2), (246, 26, 0), (44, 128, 2), (20, 210, 1),
                    (64, 440, 0), (140, 486, 2), (38, 540, 1), (222, 532, 0), (262, 420, 1), (188, 120, 1),
                    (470, 40, 2), (540, 22, 0), (452, 520, 1), (530, 548, 2), (622, 540, 0), (868, 420, 2),
                    (930, 500, 0), (840, 536, 1), (934, 340, 1), (500, 110, 1), (226, 352, 2)):
        put(base, shadow_of(pad_of(crowns[i]), 9, 14, 120), x + 4, y + 4)
        things.append({"art": "tree_%d" % i, "x": x, "y": y, "kind": "tree"})
        solids.append({"x": x, "y": y, "r": 9})

    for x, y, k in ((600, 70, 1), (700, 80, 3), (862, 120, 2), (936, 172, 0), (296, 214, 0), (474, 340, 0), (130, 352, 0)):
        stand("rock_%d" % k, boulders[k], x, y, 12)

    tent = cut((80, 210, 140, 270), shape=[(84, 232), (108, 213), (137, 243), (135, 248), (112, 268), (82, 237)])
    stand("tent", tent, 776, 366, 20)
    stand("chest", cut((133, 262, 162, 286), shape=[(135, 264), (160, 270), (158, 284), (133, 278)]), 744, 426, 10)
    fire = cut((551, 263, 580, 291), outline=False)
    stand("campfire", fire, 700, 388, 11, kind="fire", shadow=(1, 2, 90))

    to_palette(base, REF).convert("RGB").save(OUT_DIR / "ground.png")

    # Water stops walking, except across the bridge; its walls stop walking too.
    bx, by = BRIDGE_AT
    blocked = ragged(stroke(RIVER, RIVER_HALF - 2), 2, .4, 9)
    d = ImageDraw.Draw(blocked)
    d.rectangle([bx, by + 9, bx + 119, by + 47], fill=0)
    cell = 8
    blocked = ImageChops.lighter(blocked, rock_mask)
    cells = []
    for y in range(0, H, cell):
        row = "".join("#" if blocked.crop((x, y, x + cell, y + cell)).resize((1, 1), Image.BOX).getpixel((0, 0)) > 127 else "."
                      for x in range(0, W, cell))
        cells.append(row)
    walls = [[bx, by, 119, 9], [bx, by + 47, 119, 9]]
    (OUT_DIR / "trial.json").write_text(json.dumps({
        "size": [W, H], "cell": cell, "water": cells, "walls": walls, "solids": solids, "things": things,
        "start": [210, 290], "golems": [[640, 250], [820, 170]], "spiders": [[590, 420], [860, 300], [560, 140]],
    }))
    print("ground %dx%d, %d standing things" % (W, H, len(things)))


def pad_of(sprite):
    pad = Image.new("RGBA", (sprite.width + 24, sprite.height + 24))
    pad.paste(sprite, (12, 12))
    return pad


def ragged_small(mask):
    rough = Image.new("L", mask.size)
    rough.putdata([min(255, max(0, v + rng.randint(-90, 90))) for v in mask.filter(ImageFilter.GaussianBlur(3)).getdata()])
    return rough.point(lambda v: 255 if v > 128 else 0)


def bushes(base, river, path):
    """Low clumps cut from the foliage of the reference, and tall grass at the water."""
    leaves = [lit(cut(box, wobble=.45)) for box in ((440, 292, 462, 314), (478, 340, 498, 360), (452, 16, 476, 38))]
    wet, worn = river.load(), path.load()
    placed = 0
    while placed < 90:
        x, y = rng.randrange(16, W - 16), rng.randrange(16, H - 16)
        if wet[x, y] or worn[x, y]:
            continue
        for i in range(rng.randint(1, 3)):
            leaf = rng.choice(leaves)
            k = rng.uniform(.45, .85)
            leaf = leaf.resize((int(leaf.width * k), int(leaf.height * k)), Image.NEAREST)
            put(base, leaf, x + i * 9 - 8, y + rng.randint(-5, 5), (3, 5, 110))
        placed += 1
    d = ImageDraw.Draw(base)
    placed = 0
    while placed < 40:
        x, y = rng.randrange(14, W - 14), rng.randrange(14, H - 6)
        if wet[x, y] or not any(wet[x + k, y] for k in (-12, 12)):
            continue
        for _ in range(9):
            bx, lean = x + rng.randint(-5, 5), rng.randint(-3, 3)
            d.line([(bx, y), (bx + lean, y - rng.randint(5, 11))], fill=rng.choice(((92, 90, 48, 255), (116, 104, 58, 255), (52, 56, 30, 255))))
        placed += 1


def cliff(base):
    """A rock face filling the top right corner: a mass of boulders on dark ground, with its own shadow."""
    edge = [(560, -10), (600, 52), (668, 66), (712, 58), (770, 84), (836, 78), (866, 128), (912, 158), (975, 170), (975, -10)]
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(edge, fill=255)
    mask = ragged(mask, 5, 1.5, 6)
    moved = Image.new("L", (W, H))
    moved.paste(mask, (8, 16))
    base.paste(SHADOW + (255,), (0, 0), moved.point(lambda v: v * 150 // 255))
    base.paste((38, 34, 32, 255), (0, 0), mask)
    rocks = [lit(cut(box, wobble=.2)) for box in ((548, 16, 576, 46), (527, 42, 551, 68), (503, 332, 537, 356))]
    inside = mask.load()
    points = [(x + rng.randint(-7, 7), y + rng.randint(-5, 5)) for y in range(0, 180, 17) for x in range(560, 975, 20)]
    for x, y in points:
        if 0 <= x < W and 0 <= y < H and inside[x, y]:
            rock = rng.choice(rocks)
            k = rng.choice((.7, 1.0, 1.0, 1.35, 1.7))
            rock = rock.resize((int(rock.width * k), int(rock.height * k)), Image.NEAREST)
            put(base, rock, x, y, (4, 6, 130))
    return mask


def tufts(base, river, path):
    """Grass blades, pebbles and flowers, which give the ground its grain."""
    d = ImageDraw.Draw(base)
    wet, worn = river.load(), path.load()
    for _ in range(3600):
        x, y = rng.randrange(2, W - 2), rng.randrange(5, H - 2)
        if wet[x, y]:
            continue
        if worn[x, y]:
            if rng.random() < .12:
                d.point((x, y), fill=(126, 112, 90, 255))
                d.point((x + 1, y + 1), fill=(34, 27, 22, 255))
        elif rng.random() < .35:
            light = rng.choice(((116, 112, 58, 255), (98, 100, 50, 255), (138, 126, 68, 255)))
            for k in (-2, 0, 2):
                d.line([(x + k, y), (x + k + k // 2, y - rng.randint(2, 4))], fill=light)
            d.line([(x - 1, y + 1), (x + 3, y + 1)], fill=(30, 32, 20, 255))
        elif rng.random() < .04:
            d.point((x, y), fill=rng.choice(((196, 188, 150, 255), (170, 120, 90, 255))))


if __name__ == "__main__":
    main()
