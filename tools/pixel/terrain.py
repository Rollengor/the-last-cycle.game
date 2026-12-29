"""Draws the test location: a palisaded settlement with tents and a forge, beside a river.

    python3 tools/pixel/terrain.py

Textures, the bridge, tents, forge, chest, crowns and rocks are cut from the style reference; the shape
of the land, the banks, the water's flow, the palisade and where everything stands are drawn here.
Writes ground.png, the standing things and trial.json (art pixels) to assets/topdown/.
"""

import json
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from common import OUT_DIR, OUTLINE, SHADOW, reference, shadow_of, to_palette

W, H = 1920, 1152
rng = random.Random(11)
REF = reference()
SRC = REF.convert("RGBA")

# Boxes in the reference that hold one material each.
TEXTURES = {
    "grass": [(744, 80, 792, 120), (856, 276, 916, 316), (864, 456, 916, 500), (892, 496, 932, 540), (1200, 672, 1260, 704)],
    "dirt": [(1016, 392, 1064, 428), (1040, 428, 1088, 472), (1052, 596, 1092, 628), (1012, 300, 1068, 336)],
    "water": [(692, 192, 752, 256), (704, 260, 772, 316), (680, 572, 732, 612)],
}
RIVER = [(1490, -40), (1440, 160), (1510, 340), (1520, 540), (1460, 700), (1420, 900), (1470, 1200)]
RIVER_HALF = 88
CENTRE, RADIUS = (690, 560), (470, 360)
# Gates in the palisade, in degrees clockwise from east, and half their width.
GATES = ((0, 13), (180, 10), (92, 11))
PATHS = [
    ([(700, 560), (960, 540), (1160, 545), (1390, 535)], 52),
    ([(1620, 535), (1700, 520), (1800, 560), (1960, 540)], 46),
    ([(690, 560), (430, 556), (220, 580), (-40, 640)], 40),
    ([(690, 570), (672, 800), (660, 960), (560, 1180)], 36),
    ([(1620, 535), (1690, 340), (1800, 230)], 30),
]
BRIDGE_BOX = (668, 320, 910, 438)
BRIDGE_AT = (1394, 478)


def noise(cell):
    small = Image.new("L", (W // cell + 2, H // cell + 2))
    small.putdata([rng.randrange(256) for _ in range(small.width * small.height)])
    return small.resize((small.width * cell, small.height * cell), Image.BICUBIC).crop((0, 0, W, H))


def ragged(mask, blur, amount, cell=10):
    """Breaks the straight edge of a mask."""
    soft = mask.filter(ImageFilter.GaussianBlur(blur))
    rough = ImageChops.add(soft, noise(cell).point(lambda v: int((v - 128) * amount) + 128), 1.0, -128)
    return rough.point(lambda v: 255 if v > 128 else 0)


def quilt(name):
    """A field of one material, patched together from the reference."""
    patches = [SRC.crop(box) for box in TEXTURES[name]]
    field = Image.new("RGBA", (W, H), patches[0].resize((1, 1), Image.BOX).getpixel((0, 0)))
    for y in range(-24, H, 20):
        for x in range(-24, W, 24):
            patch = rng.choice(patches)
            if rng.random() < .5:
                patch = patch.transpose(Image.FLIP_LEFT_RIGHT)
            mask = Image.new("L", patch.size)
            ImageDraw.Draw(mask).ellipse([2, 2, patch.width - 3, patch.height - 3], fill=255)
            field.paste(patch, (x + rng.randint(-10, 10), y + rng.randint(-10, 10)), mask.filter(ImageFilter.GaussianBlur(4)))
    return field


def stroke(points, half):
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    d.line(points, fill=255, width=int(half * 2), joint="curve")
    for x, y in points:
        d.ellipse([x - half, y - half, x + half, y + half], fill=255)
    return mask


def along(points, step):
    """Points every few pixels along a line, with the unit direction there."""
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        t = 0.0
        while t < length:
            yield ax + ux * t, ay + uy * t, ux, uy
            t += step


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
        for i in range(36):
            a, k = math.tau * i / 36, 1 - rng.random() * wobble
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
    for offset, factor in (((3, 3), 1.28), ((-3, -3), .72)):
        rim = ImageChops.subtract(alpha, ImageChops.offset(alpha, *offset))
        out.paste(ImageEnhance.Brightness(sprite).enhance(factor), (0, 0), rim)
    out.putalpha(alpha)
    return out


def scaled(sprite, k):
    return sprite.resize((max(1, int(sprite.width * k)), max(1, int(sprite.height * k))), Image.NEAREST)


def put(base, sprite, x, y, shadow=None):
    """Draws a sprite centred on x, y, over its shadow."""
    at = (int(x - sprite.width / 2), int(y - sprite.height / 2))
    if shadow:
        big = Image.new("RGBA", (sprite.width + 40, sprite.height + 40))
        big.paste(sprite, (0, 0))
        flat = shadow_of(big, *shadow).getchannel("A")
        base.paste(SHADOW + (255,), at, flat)
    base.paste(sprite, at, sprite.getchannel("A"))


# ---------- the land ----------
def land():
    grass, dirt = quilt("grass"), quilt("dirt")
    base = grass
    # Three shades of grass in broad patches with broken edges.
    for cell, level, bright in ((150, 140, 1.16), (110, 150, .80), (60, 185, 1.28), (70, 180, .66)):
        mask = ragged(noise(cell).point(lambda v: 255 if v > level else 0), 6, 1.5, 7)
        base.paste(ImageEnhance.Brightness(base).enhance(bright), (0, 0), mask)
    bare = ragged(noise(90).point(lambda v: 255 if v > 196 else 0), 14, 2.2, 6)
    base.paste(ImageEnhance.Brightness(dirt).enhance(.92), (0, 0), bare)

    path = Image.new("L", (W, H))
    for points, half in PATHS:
        path = ImageChops.lighter(path, stroke(points, half))
    d = ImageDraw.Draw(path)
    cx, cy = CENTRE
    d.ellipse([cx - RADIUS[0] + 60, cy - RADIUS[1] + 50, cx + RADIUS[0] - 60, cy + RADIUS[1] - 50], fill=255)
    fringe = ragged(path, 12, 1.5, 7)
    around = ragged(path.filter(ImageFilter.MaxFilter(15)), 14, 1.9, 5)
    base.paste(ImageEnhance.Brightness(dirt).enhance(.8), (0, 0), ImageChops.subtract(around, fringe))
    base.paste(ImageEnhance.Brightness(dirt).enhance(1.14), (0, 0), fringe)
    d = ImageDraw.Draw(base)
    for points, half in PATHS:
        for side in (-.4, .42):
            for x, y, ux, uy in along(points, 14):
                if rng.random() < .6:
                    x, y = x - uy * half * side + rng.randint(-2, 2), y + ux * half * side + rng.randint(-2, 2)
                    d.line([(x, y), (x + ux * 12, y + uy * 12)], fill=(48, 38, 28, 255), width=2)
                    d.line([(x, y + 2), (x + ux * 12, y + uy * 12 + 2)], fill=(112, 92, 64, 255))
    return base, path, dirt


def paving(base):
    """Cobbles, drawn stone by stone: thick in the middle of each patch, scattered at its edges."""
    d = ImageDraw.Draw(base)
    patches = [(690, 560, 230, 120), (890, 546, 130, 52), (1330, 537, 100, 50), (1674, 536, 56, 46), (470, 470, 110, 60)]
    for cx, cy, rx, ry in patches:
        for row, y in enumerate(range(cy - ry, cy + ry, 17)):
            x = cx - rx + (row % 2) * 10
            while x < cx + rx:
                wide = rng.randint(13, 26)
                reach = math.hypot((x - cx) / rx, (y - cy) / ry)
                if rng.random() > (reach - .45) * 1.7:
                    px, py = x + rng.randint(-2, 2), y + rng.randint(-4, 4)
                    points = [(px + 3, py), (px + wide - 4, py + rng.randint(-1, 2)), (px + wide - 1, py + 5),
                              (px + wide - 2, py + 12), (px + wide - 6, py + 15), (px + 4, py + 14), (px, py + 9), (px + 1, py + 3)]
                    tone = rng.choice(((92, 82, 68), (102, 92, 76), (80, 72, 60), (110, 98, 80)))
                    d.polygon(points, fill=tone + (255,), outline=(34, 28, 24, 255))
                    d.line([points[7], points[0], points[1]], fill=tuple(v + 30 for v in tone) + (255,), width=2)
                    d.line([points[3], points[4], points[5]], fill=tuple(v - 30 for v in tone) + (255,), width=2)
                    if rng.random() < .18:  # moss in the joint
                        for _ in range(9):
                            mx, my = px + rng.randint(-2, wide), py + rng.randint(11, 17)
                            d.ellipse([mx, my, mx + 3, my + 2], fill=(84, 90, 46, 255))
                x += wide + rng.randint(1, 4)


def rocks_of_reference():
    boxes = ((886, 154, 922, 182), (908, 156, 948, 184), (932, 282, 962, 308), (776, 664, 808, 700),
             (1006, 664, 1074, 712), (1096, 32, 1152, 92), (1054, 84, 1102, 136))
    return [lit(cut(box, wobble=.2)) for box in boxes]


def river(base, dirt, rocks):
    water = quilt("water")
    wet = ragged(stroke(RIVER, RIVER_HALF), 10, 1.5, 14)
    bank = ragged(stroke(RIVER, RIVER_HALF + 34), 12, 2.0, 9)
    base.paste(ImageEnhance.Brightness(dirt).enhance(.52), (0, 0), ImageChops.subtract(bank, wet))
    base.paste(water, (0, 0), wet)
    # The deep middle, and the shade of the bank that the light does not reach.
    deep = stroke(RIVER, RIVER_HALF * .45).filter(ImageFilter.GaussianBlur(18))
    base.paste((12, 26, 34, 255), (0, 0), deep.point(lambda v: v * 110 // 255))
    edge = ImageChops.subtract(wet, ImageChops.offset(wet, 14, 14))
    base.paste((8, 16, 22, 255), (0, 0), edge.point(lambda v: v * 160 // 255))
    # Flowing lines that follow the river.
    flow = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(flow)
    for x, y, ux, uy in along(RIVER, 5):
        if rng.random() < .75:
            off = rng.uniform(-.85, .85) * RIVER_HALF
            px, py = x - uy * off, y + ux * off
            length, bend, phase = rng.randint(14, 44), rng.uniform(2, 6), rng.random() * math.tau
            line = []
            for i in range(0, length, 3):
                wave = math.sin(phase + i * .16) * bend
                line.append((px + ux * i - uy * wave, py + uy * i + ux * wave))
            if len(line) > 1:
                color = rng.choice(((74, 104, 108, 190), (104, 134, 132, 170), (38, 62, 72, 220), (150, 170, 160, 150)))
                d.line(line, fill=color, width=rng.choice((1, 2, 2)), joint="curve")
    flow.putalpha(ImageChops.multiply(flow.getchannel("A"), wet))
    base.alpha_composite(flow)

    # Boulders along both banks, standing in the water's edge.
    d = ImageDraw.Draw(base)
    for side in (-1, 1):
        points = list(along(RIVER, 6))
        i = 0
        while i < len(points):
            x, y, ux, uy = points[i]
            off = side * (RIVER_HALF + rng.randint(-4, 14))
            px, py = x - uy * off, y + ux * off
            rock = scaled(rng.choice(rocks), rng.choice((.45, .6, .75, .9, 1.0, 1.2)))
            r = rock.width / 2
            for _ in range(2):
                start = rng.randint(10, 130)
                d.arc([px - r - 5, py - r * .5, px + r + 5, py + r + 7], start, start + rng.randint(25, 60), fill=(118, 144, 140, 255), width=2)
            put(base, rock, px, py, (5, 7, 135))
            if rng.random() < .35:
                put(base, scaled(rng.choice(rocks), .4), px + rng.randint(-22, 22), py + rng.randint(-18, 18), (3, 4, 120))
            i += max(2, int(rock.width / 7) + rng.randint(-1, 3))
    # A few rocks in the stream, with foam around them.
    for x, y in ((1470, 250), (1545, 390), (1430, 850), (1452, 990), (1400, 770)):
        rock = scaled(rng.choice(rocks), rng.choice((.6, .9)))
        for k in range(7):
            dx, dy = rng.randint(-20, 20), rng.randint(8, 46)
            d.line([(x + dx, y + dy), (x + dx + rng.randint(-3, 3), y + dy + rng.randint(5, 13))],
                   fill=(138 - dy, 166 - dy, 162 - dy, 255), width=2)
        put(base, rock, x, y, (6, 8, 140))
    return wet


def details(base, wet, path, rocks):
    """Grass blades, pebbles, bushes, reeds and straw: the grain of the ground."""
    d = ImageDraw.Draw(base)
    water, worn = wet.load(), path.load()
    for _ in range(26000):
        x, y = rng.randrange(2, W - 2), rng.randrange(10, H - 2)
        if water[x, y]:
            continue
        if worn[x, y]:
            if rng.random() < .07:
                r = rng.choice((1, 1, 2, 3))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(116, 104, 86, 255), outline=(42, 34, 28, 255))
        elif rng.random() < .5:
            light = rng.choice(((122, 118, 60, 255), (100, 104, 52, 255), (146, 132, 72, 255), (76, 84, 40, 255)))
            for k in (-3, 0, 3):
                d.line([(x + k, y), (x + k + k // 2 + rng.randint(-1, 1), y - rng.randint(4, 9))], fill=light)
            d.line([(x - 3, y + 1), (x + 5, y + 1)], fill=(28, 30, 18, 255))
        elif rng.random() < .03:
            d.ellipse([x, y, x + 2, y + 2], fill=rng.choice(((204, 196, 160, 255), (176, 122, 92, 255), (150, 130, 180, 255))))
    leaves = [lit(cut(box, wobble=.45)) for box in ((880, 584, 924, 628), (956, 680, 996, 720), (904, 32, 952, 76))]
    placed = 0
    while placed < 170:
        x, y = rng.randrange(30, W - 30), rng.randrange(30, H - 30)
        cx, cy = (x - CENTRE[0]) / (RADIUS[0] + 20), (y - CENTRE[1]) / (RADIUS[1] + 20)
        if water[x, y] or worn[x, y] or cx * cx + cy * cy < 1:
            continue
        for i in range(rng.randint(1, 4)):
            put(base, scaled(rng.choice(leaves), rng.uniform(.4, .85)), x + i * 17 - 20, y + rng.randint(-12, 12), (5, 8, 120))
        placed += 1
    d = ImageDraw.Draw(base)
    placed = 0
    while placed < 110:
        x, y = rng.randrange(30, W - 30), rng.randrange(30, H - 10)
        if water[x, y] or not any(water[x + k, y] for k in (-26, 26)):
            continue
        for _ in range(11):
            bx, lean = x + rng.randint(-9, 9), rng.randint(-5, 5)
            d.line([(bx, y), (bx + lean, y - rng.randint(9, 22))], width=rng.choice((1, 2)),
                   fill=rng.choice(((98, 96, 50, 255), (128, 112, 62, 255), (56, 60, 32, 255))))
        placed += 1
    # Straw on the settlement's floor.
    for x, y in ((430, 440), (940, 400), (420, 760), (860, 780), (520, 330)):
        for _ in range(230):
            px, py, a = x + rng.gauss(0, 34), y + rng.gauss(0, 22), rng.random() * math.pi
            d.line([(px, py), (px + math.cos(a) * 9, py + math.sin(a) * 9)],
                   fill=rng.choice(((170, 140, 78, 255), (138, 112, 62, 255), (196, 168, 100, 255), (90, 72, 40, 255))))


# ---------- built by code ----------
WOOD = ((74, 52, 34), (100, 72, 46), (126, 94, 60), (150, 116, 76))


def stake(radius, tone):
    """The sharpened top of a palisade post, seen from above: facets that meet at the point."""
    size = radius * 2 + 4
    img = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, size - 1, size - 1], fill=WOOD[0] + (255,), outline=OUTLINE)
    c = size / 2
    point = (c - 2, c - 3)
    for i in range(7):
        a, b = math.tau * i / 7, math.tau * (i + 1) / 7
        light = -(math.cos((a + b) / 2) + math.sin((a + b) / 2)) / 1.42
        color = tuple(max(0, min(255, int(v + light * 38))) for v in WOOD[min(tone + 1, 2)])
        d.polygon([(c + math.cos(a) * (radius - 1), c + math.sin(a) * (radius - 1)),
                   (c + math.cos(b) * (radius - 1), c + math.sin(b) * (radius - 1)), point], fill=color + (255,))
        d.line([(c + math.cos(a) * radius, c + math.sin(a) * radius), point], fill=(52, 36, 24, 255))
    d.ellipse([point[0] - 2, point[1] - 2, point[0] + 1, point[1] + 1], fill=(196, 164, 116, 255))
    return img


def chest():
    img = Image.new("RGBA", (66, 52))
    d = ImageDraw.Draw(img)
    iron, shine = (92, 92, 90, 255), (168, 168, 158, 255)
    d.rounded_rectangle([2, 2, 63, 49], 7, fill=WOOD[1] + (255,), outline=OUTLINE, width=2)
    # The lid, curved toward the light, and the front that shows below it.
    for y, tone in ((5, WOOD[3]), (11, WOOD[2]), (18, WOOD[2]), (25, WOOD[1])):
        d.rectangle([4, y, 61, y + 6], fill=tone + (255,))
        d.line([(4, y + 6), (61, y + 6)], fill=WOOD[0] + (255,))
    d.rectangle([4, 33, 61, 46], fill=WOOD[0] + (255,))
    d.line([(3, 32), (62, 32)], fill=OUTLINE, width=2)
    for x in (9, 51):
        d.rectangle([x, 3, x + 6, 48], fill=iron, outline=OUTLINE)
        d.line([(x + 2, 5), (x + 2, 30)], fill=shine)
        for y in (8, 20, 40):
            d.point((x + 4, y), fill=shine)
    d.rounded_rectangle([27, 27, 39, 42], 2, fill=(206, 164, 70, 255), outline=OUTLINE)
    d.line([(29, 29), (37, 29)], fill=(250, 220, 130, 255))
    d.ellipse([31, 33, 35, 37], fill=OUTLINE)
    d.line([(33, 36), (33, 39)], fill=OUTLINE)
    return img


def weapon_rack():
    img = Image.new("RGBA", (92, 78))
    d = ImageDraw.Draw(img)
    for y in (14, 58):
        d.rounded_rectangle([2, y, 89, y + 9], 3, fill=WOOD[2] + (255,), outline=OUTLINE)
        d.line([(4, y + 2), (87, y + 2)], fill=WOOD[3] + (255,))
    for i, x in enumerate((14, 30, 46, 62, 76)):
        if i % 2 == 0:  # spear
            d.line([(x, 12), (x, 74)], fill=OUTLINE, width=6)
            d.line([(x, 12), (x, 74)], fill=WOOD[3] + (255,), width=3)
            d.polygon([(x - 5, 14), (x, 1), (x + 5, 14), (x, 18)], fill=(178, 182, 186, 255), outline=OUTLINE)
        else:  # sword
            d.polygon([(x - 3, 24), (x - 3, 64), (x, 71), (x + 3, 64), (x + 3, 24)], fill=(170, 176, 186, 255), outline=OUTLINE)
            d.line([(x - 1, 26), (x - 1, 62)], fill=(232, 236, 242, 255))
            d.rectangle([x - 8, 21, x + 8, 25], fill=(190, 150, 68, 255), outline=OUTLINE)
            d.rectangle([x - 2, 8, x + 2, 20], fill=(86, 58, 38, 255), outline=OUTLINE)
    return img


def crate(size):
    img = Image.new("RGBA", (size + 4, size + 4))
    d = ImageDraw.Draw(img)
    d.rectangle([1, 1, size + 2, size + 2], fill=WOOD[2] + (255,), outline=OUTLINE)
    for y in range(7, size, 7):
        d.line([(3, y), (size, y)], fill=WOOD[1] + (255,))
    d.rectangle([3, 3, size, size], outline=WOOD[1] + (255,), width=3)
    d.line([(4, size - 1), (size - 1, 4)], fill=WOOD[1] + (255,), width=4)
    d.line([(2, 2), (size + 1, 2)], fill=WOOD[3] + (255,), width=2)
    d.line([(2, 2), (2, size + 1)], fill=WOOD[3] + (255,), width=2)
    d.line([(2, size + 1), (size + 1, size + 1)], fill=WOOD[0] + (255,), width=2)
    for x in (6, size - 4):
        for y in (6, size - 4):
            d.rectangle([x, y, x + 1, y + 1], fill=(160, 160, 150, 255))
    return img


def woodpile():
    img = Image.new("RGBA", (84, 62))
    d = ImageDraw.Draw(img)
    for row in range(5):
        y, x = 4 + row * 11, 4 + rng.randint(0, 6)
        length = rng.randint(58, 70)
        tone = rng.randrange(1, 3)
        d.rounded_rectangle([x, y, x + length, y + 11], 5, fill=WOOD[tone] + (255,), outline=OUTLINE)
        d.line([(x + 4, y + 3), (x + length - 8, y + 3)], fill=WOOD[3] + (255,))
        d.line([(x + 4, y + 8), (x + length - 8, y + 8)], fill=WOOD[0] + (255,))
        d.ellipse([x + length - 9, y, x + length, y + 11], fill=(176, 142, 96, 255), outline=OUTLINE)
        d.ellipse([x + length - 6, y + 3, x + length - 3, y + 8], outline=WOOD[1] + (255,))
    return img


# ---------- the settlement ----------
def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.png"):
        if old.stem.startswith(("tree_", "rock_")):
            old.unlink()
    base, path, dirt = land()
    paving(base)
    rocks = rocks_of_reference()
    wet = river(base, dirt, rocks)
    details(base, wet, path, rocks)

    bridge = cut(BRIDGE_BOX, shape=[(669, 322), (906, 322), (909, 436), (875, 436), (849, 418), (733, 414), (705, 436), (669, 436)])
    big = Image.new("RGBA", (bridge.width + 40, bridge.height + 40))
    big.paste(bridge, (0, 0))
    at = (BRIDGE_AT[0] - 2, BRIDGE_AT[1] - 2)
    base.paste(SHADOW + (255,), at, shadow_of(big, 10, 18).getchannel("A"))
    base.paste(bridge, at, bridge.getchannel("A"))

    things, solids, saved = [], [], {}

    def stand(name, sprite, x, y, radius=0, kind="prop", shadow=(9, 13, 125)):
        pad = Image.new("RGBA", (sprite.width + 30, sprite.height + 30))
        pad.paste(sprite, (15, 15))
        # The shadow belongs to the ground; the thing itself is sorted with the people.
        cast = shadow_of(pad, shadow[0], shadow[1], shadow[2])
        base.paste(SHADOW + (255,), (int(x - pad.width / 2), int(y - pad.height / 2)), cast.getchannel("A"))
        if name not in saved:
            saved[name] = True
            to_palette(sprite, REF).save(OUT_DIR / (name + ".png"))
        things.append({"art": name, "x": int(x), "y": int(y), "kind": kind})
        if radius:
            solids.append({"x": int(x), "y": int(y), "r": radius})

    # The palisade: posts round the settlement, broken by three gates.
    posts = [stake(r, t) for r, t in ((14, 0), (15, 1), (13, 1))] + [stake(21, 1)]
    for i, post in enumerate(posts):
        post.save(OUT_DIR / ("stake_%d.png" % i))
        saved["stake_%d" % i] = True
    cx, cy = CENTRE
    d = ImageDraw.Draw(base)
    inner = (RADIUS[0] - 17, RADIUS[1] - 17)
    for i in range(0, 3600, 8):
        if any(min((i / 10 - g) % 360, (g - i / 10) % 360) < half for g, half in GATES):
            continue
        a, b = math.radians(i / 10), math.radians(i / 10 + .9)
        line = [(cx + math.cos(t) * inner[0], cy + math.sin(t) * inner[1]) for t in (a, b)]
        d.line(line, fill=OUTLINE, width=13)
        d.line(line, fill=WOOD[1] + (255,), width=9)
        d.line([(x, y - 2) for x, y in line], fill=WOOD[2] + (255,), width=2)
    angle = 0.0
    while angle < 360:
        open_here = any(min((angle - g) % 360, (g - angle) % 360) < half for g, half in GATES)
        a = math.radians(angle)
        x, y = cx + math.cos(a) * RADIUS[0], cy + math.sin(a) * RADIUS[1]
        if not open_here:
            which = rng.randrange(3)
            stand("stake_%d" % which, posts[which], x, y + rng.randint(-3, 3), 12, shadow=(12, 20, 140))
        angle += 21.0 / math.hypot(RADIUS[0] * math.sin(a), RADIUS[1] * math.cos(a)) * 57.3
    for g, half in GATES:
        for side in (-1, 1):
            a = math.radians(g + side * (half + 1))
            stand("stake_3", posts[3], cx + math.cos(a) * RADIUS[0], cy + math.sin(a) * RADIUS[1], 16, shadow=(12, 18, 135))

    tents = {
        "tent_a": ((380, 204, 496, 324), [(429, 206), (465, 223), (494, 256), (445, 312), (437, 322), (408, 308), (406, 285), (383, 272), (381, 254), (408, 230)]),
        "tent_b": ((156, 420, 278, 536), [(215, 422), (276, 490), (219, 534), (190, 508), (157, 467), (190, 442)]),
        "tent_c": ((374, 449, 488, 562), [(453, 451), (486, 510), (470, 520), (418, 558), (409, 560), (376, 500), (398, 487), (426, 468)]),
    }
    for name, x, y, scale in (("tent_a", 930, 340, 1.25), ("tent_b", 450, 720, 1.25), ("tent_c", 900, 730, 1.25)):
        box, shape = tents[name]
        stand(name, scaled(lit(cut(box, shape=shape)), scale), x, y, 56, shadow=(14, 20, 130))

    # The forge and its tools.
    forge = cut((164, 204, 264, 307), shape=[(178, 222), (196, 205), (217, 216), (246, 223), (263, 251), (263, 269), (254, 286),
                                               (228, 301), (214, 306), (189, 290), (165, 262), (168, 251), (180, 240)])
    anvil = cut((245, 282, 288, 328), shape=[(246, 309), (262, 288), (281, 282), (287, 291), (279, 300), (285, 319), (263, 327), (253, 319)])
    bellows = cut((185, 330, 256, 370), shape=[(186, 345), (197, 338), (206, 331), (226, 332), (255, 337), (240, 347), (228, 357), (196, 369), (188, 362)])
    barrel = cut((142, 304, 172, 334))
    stand("forge", scaled(forge, 1.35), 400, 385, 52, shadow=(14, 20, 140))
    stand("anvil", scaled(anvil, 1.3), 506, 448, 18)
    stand("bellows", scaled(bellows, 1.3), 374, 478, 26)
    stand("barrel", scaled(barrel, 1.3), 316, 442, 16)
    stand("barrel", scaled(barrel, 1.3), 332, 482, 16)
    stand("rack", weapon_rack(), 522, 296, 30)
    stand("woodpile", woodpile(), 626, 282, 30)

    stand("chest", chest(), 1030, 650, 28)
    for x, y, size in ((1056, 440, 34), (1086, 462, 28), (1050, 476, 24), (620, 850, 32), (590, 866, 24), (760, 308, 30)):
        stand("crate_%d" % size, crate(size), x, y, size // 2 + 2)
    stand("barrel", scaled(barrel, 1.3), 792, 318, 16)
    stand("barrel", scaled(barrel, 1.3), 982, 660, 16)
    stand("campfire", scaled(cut((1103, 532, 1162, 582), outline=False), 1.1), 690, 660, 24, kind="fire", shadow=(2, 4, 100))
    brazier = cut((1126, 99, 1160, 138))
    for x, y in ((1196, 472), (1196, 620), (1366, 470), (1366, 604)):
        stand("brazier", brazier, x, y, 12, kind="torch")
    stand("leanto", scaled(cut((1178, 462, 1280, 550), wobble=.12), 1.2), 1760, 700, 40)
    stand("net", cut((1094, 418, 1172, 464), wobble=.15), 1700, 790, 24)
    bones = cut((944, 484, 1032, 548), outline=False, wobble=.3)
    bones.putalpha(bones.getchannel("A").filter(ImageFilter.GaussianBlur(1)))
    put(base, bones, 1680, 900)

    # Rocks: a ridge in the north east corner and a few alone.
    ridge = [(1610, -20), (1650, 90), (1760, 120), (1850, 190), (1940, 200), (1940, -20)]
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(ridge, fill=255)
    mask = ragged(mask, 10, 1.6, 10)
    moved = Image.new("L", (W, H))
    moved.paste(mask, (16, 30))
    base.paste(SHADOW + (255,), (0, 0), moved.point(lambda v: v * 150 // 255))
    base.paste((36, 32, 30, 255), (0, 0), mask)
    inside = mask.load()
    for y in range(0, 230, 30):
        for x in range(1610, 1940, 34):
            px, py = x + rng.randint(-12, 12), y + rng.randint(-9, 9)
            if 0 <= px < W and 0 <= py < H and inside[px, py]:
                put(base, scaled(rng.choice(rocks[4:]), rng.choice((.8, 1.0, 1.2, 1.55))), px, py, (7, 11, 140))
    for i, (x, y) in enumerate(((150, 330), (1210, 180), (1240, 900), (1800, 420), (300, 1040))):
        stand("rock_%d" % (i % 3), scaled(rocks[4 + i % 3], 1.15), x, y, 26)

    crowns = [lit(cut(box, wobble=.22)) for box in ((851, 552, 977, 668), (924, 652, 1032, 744), (876, 12, 984, 124))]
    crowns = [scaled(c, 1.15) for c in crowns]
    for i, crown in enumerate(crowns):
        to_palette(crown, REF).save(OUT_DIR / ("tree_%d.png" % i))
    for x, y, i in ((60, 70, 0), (190, 36, 1), (320, 90, 2), (480, 50, 0), (90, 210, 2), (640, 30, 1), (1060, 70, 0),
                    (1180, 40, 2), (1310, 120, 1), (50, 450, 1), (70, 830, 0), (170, 950, 2), (60, 1080, 1),
                    (400, 1100, 0), (840, 1060, 2), (990, 990, 0), (1110, 1100, 1), (1280, 1050, 2), (1250, 260, 0),
                    (1640, 310, 1), (1870, 360, 2), (1840, 880, 0), (1880, 1060, 1), (1700, 1090, 2), (1590, 970, 0),
                    (1210, 800, 1)):
        pad = Image.new("RGBA", (crowns[i].width + 60, crowns[i].height + 60))
        pad.paste(crowns[i], (30, 30))
        cast = shadow_of(pad, 20, 28, 125)
        base.paste(SHADOW + (255,), (x - pad.width // 2, y - pad.height // 2), cast.getchannel("A"))
        things.append({"art": "tree_%d" % i, "x": x, "y": y, "kind": "tree"})
        solids.append({"x": x, "y": y, "r": 18})

    to_palette(base, REF).convert("RGB").save(OUT_DIR / "ground.png")

    # Water and the ridge stop walking; the bridge does not, except at its walls.
    bx, by = BRIDGE_AT
    blocked = ImageChops.lighter(ragged(stroke(RIVER, RIVER_HALF - 4), 4, .4, 14), mask)
    ImageDraw.Draw(blocked).rectangle([bx, by + 20, bx + 240, by + 96], fill=0)
    cell = 16
    small = blocked.resize((W // cell, H // cell), Image.BOX).load()
    cells = ["".join("#" if small[x, y] > 127 else "." for x in range(W // cell)) for y in range(H // cell)]
    (OUT_DIR / "trial.json").write_text(json.dumps({
        "size": [W, H], "cell": cell, "water": cells, "walls": [[bx, by, 240, 20], [bx, by + 96, 240, 20]],
        "solids": solids, "things": things, "forge": [424, 402], "start": [690, 560],
    }))
    print("ground %dx%d, %d standing things" % (W, H, len(things)))


if __name__ == "__main__":
    main()
