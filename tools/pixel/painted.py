"""Painted pictures used as the ground of a zone (source/ZONE.jpg), and the helpers for tracing over
them by hand, in their pixels. The picture is used whole, only reduced to 64 colors.

SHARED_* is what the camp and the forest pictures have in common: the northern half of both.
"""

import math
import pathlib
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
# Picture pixels to a metre of ground.
PER_METRE = 24


def pixelate(src):
    im = src.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.UnsharpMask(radius=1, percent=90, threshold=2))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.1)
    out = im.quantize(colors=64, method=Image.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE).convert("RGB")
    # Fire is too small a part of the picture to get colors of its own: give it eight.
    r, _, b = im.split()
    mask = ImageChops.multiply(r.point(lambda v: 255 if v > 150 else 0),
                               ImageChops.subtract(r, b).point(lambda v: 255 if v > 75 else 0))
    hot = [p for p, m in zip(im.getdata(), mask.getdata()) if m]
    if hot:
        strip = Image.new("RGB", (len(hot), 1))
        strip.putdata(hot)
        fire = strip.quantize(colors=8, method=Image.MEDIANCUT)
        out.paste(im.quantize(palette=fire, dither=Image.Dither.NONE).convert("RGB"), (0, 0), mask)
    return out


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def oval(x, y, rx, ry=None, points=12):
    ry = ry or rx
    return [(round(x + math.cos(math.tau * i / points) * rx), round(y + math.sin(math.tau * i / points) * ry)) for i in range(points)]


def line(points, half=7):
    """A wall or fence along the points, as one shape to a stretch."""
    shapes = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        # A little past both ends, so that stretches meet without a gap.
        a, b = (ax - ux * half, ay - uy * half), (bx + ux * half, by + uy * half)
        shapes.append([(round(x - uy * s), round(y + ux * s)) for (x, y), s in ((a, half), (b, half), (b, -half), (a, -half))])
    return shapes


def tint(image, factors):
    """Darkens and warms a picture, all but its fire."""
    r, _, b = image.split()
    fire = ImageChops.multiply(r.point(lambda v: 255 if v > 150 else 0),
                               ImageChops.subtract(r, b).point(lambda v: 255 if v > 75 else 0))
    toned = Image.merge("RGB", [band.point(lambda v, f=f: round(v * f)) for band, f in zip(image.split(), factors)])
    image.paste(toned, (0, 0), ImageChops.invert(fire))


def picture(zone, part=None):
    source = Image.open(HERE / "source" / (zone + ".jpg")).convert("RGB")
    return pixelate(source.crop(part) if part else source)


def floor(image, x0, y0, x1, y1):
    """The boards of a floor, for what lies under a roof."""
    d = ImageDraw.Draw(image)
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(46, 34, 26))
    for x in range(x0 + 4, x1 - 4, 9):
        d.rectangle([x, y0 + 4, x + 6, y1 - 5], fill=(92, 66, 44))
        d.line([(x + 1, y0 + 4 + (x * 7) % (y1 - y0 - 12)), (x + 5, y0 + 4 + (x * 7) % (y1 - y0 - 12))], fill=(46, 34, 26))


def jagged(shape, rng):
    """The same outline broken into short, uneven stretches, as ice breaks."""
    points = []
    for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
        steps = max(1, int(math.hypot(bx - ax, by - ay) // 13))
        points.append((ax, ay))
        for i in range(1, steps):
            t = i / steps
            points.append((ax + (bx - ax) * t + rng.randint(-4, 4), ay + (by - ay) * t + rng.randint(-4, 4)))
    return points


def holes(image, shapes):
    """Open water in ice, and crevasses: dark water with a broken white rim and a shadow under its
    northern edges. Shapes that overlap become one."""
    mask = Image.new("L", image.size)
    d = ImageDraw.Draw(mask)
    rng = random.Random(5)
    for shape in shapes:
        d.polygon(jagged(shape, rng), fill=255)
    image.paste((140, 184, 204), (0, 0), mask.filter(ImageFilter.MaxFilter(11)))
    image.paste((236, 246, 250), (0, 0), mask.filter(ImageFilter.MaxFilter(5)))
    image.paste((34, 68, 98), (0, 0), mask)
    image.paste((14, 32, 54), (0, 0), ImageChops.subtract(mask, ImageChops.offset(mask, 0, 9)))


SHARED_BLOCKED = [
    # Cliffs beside the northern stream and road.
    [(372, -10), (408, -10), (406, 38), (386, 68), (362, 82), (346, 64), (362, 40)],
    [(346, 96), (362, 118), (352, 148), (322, 164), (286, 172), (300, 148), (332, 128)],
    [(486, -10), (500, -10), (498, 38), (508, 52), (540, 58), (556, 44), (556, 68), (532, 88), (496, 86), (480, 62), (482, 28)],
    # The western ledge.
    [(-10, 312), (40, 314), (76, 286), (130, 276), (170, 264), (184, 236), (232, 214), (238, 228), (216, 246), (206, 270),
     (196, 294), (170, 306), (112, 308), (92, 320), (66, 346), (40, 362), (-10, 362)],
    # The eastern cliffs.
    [(946, -10), (966, -10), (976, 40), (986, 90), (1006, 114), (1020, 152), (1050, 174), (1070, 182), (1036, 192),
     (1010, 176), (994, 150), (976, 130), (966, 104), (954, 64), (944, 38)],
    [(1102, 242), (1132, 250), (1160, 260), (1178, 290), (1182, 310), (1212, 320), (1250, 312), (1286, 326), (1306, 346),
     (1354, 350), (1354, 386), (1290, 386), (1268, 364), (1240, 348), (1182, 346), (1164, 310), (1154, 276), (1120, 260)],
    # Boulders.
    oval(226, 107, 18), oval(258, 93, 8), oval(153, 228, 20), oval(92, 364, 24, 20), oval(775, 326, 27, 24),
    oval(977, 83, 12), oval(1248, 188, 17), oval(1272, 284, 14),
]
SHARED_CROWNS = [
    # Lone trees and bushes: centre and radii of the crown. The trunk below blocks the way.
    (30, 16, 42, 34), (108, 88, 64, 62), (214, 32, 52, 46), (14, 102, 24, 24), (24, 204, 42, 54), (74, 256, 22, 20),
    (312, 74, 21, 19), (324, 176, 23, 20), (228, 268, 30, 26), (311, 324, 42, 40), (508, 201, 22, 19), (534, 268, 36, 34),
    (246, 396, 38, 34),
    (735, 22, 42, 34), (848, 12, 36, 30), (1103, 34, 60, 48), (1248, 84, 66, 64), (1336, 22, 36, 34), (1318, 220, 52, 52),
    (952, 275, 40, 38), (1048, 318, 42, 40), (1127, 275, 23, 22), (822, 258, 22, 18), (855, 256, 22, 18),
    # The southern edge.
    (24, 586, 34, 40), (75, 688, 60, 56), (172, 740, 48, 38), (292, 728, 42, 40), (1317, 532, 52, 52),
    (1270, 678, 68, 62), (1056, 704, 44, 40), (954, 740, 36, 32), (1160, 742, 40, 34),
]
SHARED_BUSHES = [
    # Berry bushes and small rocks in the south-west and the east.
    oval(50, 498, 22), oval(77, 527, 22), oval(196, 652, 20), oval(236, 668, 22), oval(350, 703, 10),
    oval(1157, 663, 20, 14), oval(1183, 633, 10), oval(987, 696, 13, 9), oval(1267, 488, 9),
]


def sun_corners():
    """The cliffs in the four corners that the town and the gardens of Emeraldlands share."""
    return [
        [(-10, -10), (200, -10), (130, 45), (95, 95), (45, 150), (-10, 175)],
        oval(147, 86, 56, 40),
        [(-10, 610), (45, 618), (90, 655), (125, 688), (180, 698), (215, 766), (-10, 766)],
        [(1140, -10), (1354, -10), (1354, 172), (1272, 160), (1238, 105), (1185, 62), (1160, 35)],
        [(1065, 766), (1110, 705), (1150, 692), (1205, 688), (1250, 650), (1272, 622), (1354, 606), (1354, 766)],
    ]
