"""Pixelates the painted camp map and writes what the game needs to walk it.

    python3 tools/pixel/camp_map.py [--check FILE]

The picture is used whole, only reduced to 64 colors. Everything below is traced over it by hand, in
its pixels: what blocks the way, the crowns that cover whoever walks under them, and the fires.
Writes ground.png and trial.json to assets/topdown/. --check also draws the tracing over the map and
lists which places can be reached.
"""

import json
import math
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[1] / "assets/topdown"
# The game shows each picture pixel as this many world pixels.
SCALE = 2
# Radius of whoever walks, in picture pixels.
BODY = 8
START = (505, 381)


def pixelate(src):
    im = src.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.UnsharpMask(radius=1, percent=90, threshold=2))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.1)
    out = im.quantize(colors=64, method=Image.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE).convert("RGB")
    # Fire is too small a part of the picture to get colors of its own: give it eight.
    r, _, b = im.split()
    mask = ImageChops.multiply(r.point(lambda v: 255 if v > 150 else 0),
                               ImageChops.subtract(r, b).point(lambda v: 255 if v > 75 else 0))
    hot = [p for p, m in zip(im.getdata(), mask.getdata()) if m]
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


def camp_wall():
    """The walkway round the camp, open at the gate to the east, in two halves so neither is a closed loop."""
    def arc(rx, ry, a, b):
        return [(round(415 + math.cos(math.radians(t)) * rx), round(381 + math.sin(math.radians(t)) * ry)) for t in range(a, b + 1, 10)]
    return [arc(162, 166, a, b) + arc(126, 126, a, b)[::-1] for a, b in ((10, 180), (180, 350))]


BLOCKED = camp_wall() + [
    # Wall platforms and gate posts.
    box(236, 350, 292, 414), box(385, 201, 443, 258), box(385, 503, 446, 560), box(538, 345, 580, 358), box(538, 404, 580, 417),
    # Inside the camp: forge, tools, tents, chest and the painted figures.
    [(312, 290), (327, 276), (350, 290), (368, 312), (352, 336), (330, 340), (313, 318)],
    oval(311, 330, 9), oval(304, 344, 11), oval(372, 338, 12), box(325, 350, 364, 368), box(381, 292, 403, 320), box(355, 262, 392, 284),
    [(445, 298), (465, 278), (510, 312), (488, 343), (466, 335), (446, 320)],
    [(309, 438), (338, 410), (376, 447), (346, 478)],
    [(436, 455), (482, 428), (506, 462), (462, 492)],
    box(370, 474, 406, 498), oval(441, 358, 9), oval(445, 414, 9), oval(520, 345, 7), oval(519, 430, 7),
    # The river above and below the bridge, and the bridge's walls.
    [(455, -10), (450, 60), (458, 110), (485, 150), (510, 185), (545, 210), (570, 235), (583, 260), (592, 300), (612, 349),
     (736, 349), (730, 320), (725, 290), (712, 268), (698, 250), (675, 235), (650, 215), (620, 190), (600, 160), (575, 130),
     (553, 100), (536, 75), (540, 40), (550, -10)],
    [(628, 415), (722, 415), (728, 445), (736, 470), (728, 492), (720, 505), (700, 525), (690, 545), (678, 575), (663, 600),
     (642, 625), (618, 640), (590, 650), (560, 662), (548, 678), (540, 692), (525, 722), (505, 766), (360, 766), (382, 720),
     (405, 690), (430, 660), (448, 635), (462, 610), (492, 590), (520, 575), (545, 560), (562, 538), (592, 505), (615, 470),
     (625, 440)],
    box(619, 348, 767, 359), box(619, 404, 767, 415),
    # Cliffs, the tunnel and the dark beyond.
    [(1003, -10), (1354, -10), (1354, 258), (1130, 255), (1082, 236), (1076, 200), (1122, 195), (1150, 170), (1150, 130),
     (1162, 80), (1130, 45), (1080, 35), (1050, 60), (1045, 100), (1010, 112), (1000, 70)],
    [(882, 135), (960, 140), (1012, 152), (1045, 190), (1076, 200), (1082, 236), (1130, 255), (1114, 262), (1108, 300),
     (1078, 300), (1070, 335), (1055, 340), (1040, 322), (1010, 300), (1004, 268), (1000, 240), (996, 205), (975, 190),
     (955, 195), (940, 215), (915, 195), (882, 185)],
    [(1040, 320), (1080, 300), (1110, 302), (1110, 362), (1096, 362), (1130, 385), (1150, 405), (1142, 430), (1115, 440),
     (1095, 430), (1085, 405), (1062, 390), (1048, 362)],
    [(1185, 452), (1215, 436), (1260, 440), (1286, 425), (1300, 400), (1290, 360), (1296, 330), (1312, 300), (1300, 260),
     (1354, 260), (1354, 490), (1290, 482), (1240, 480), (1200, 492), (1178, 506), (1166, 482)],
    # The quarry's scaffolds, carts, crane and stone pile.
    box(1132, 205, 1208, 248), box(1086, 283, 1110, 366), box(1246, 255, 1310, 330), box(1152, 258, 1174, 278),
    box(1194, 254, 1218, 272), box(1244, 288, 1270, 304), oval(1208, 414, 18, 14), [(1238, 350), (1262, 368), (1278, 398), (1268, 430), (1240, 425), (1238, 395)],
    # Cave mound, lean-to and the campfire.
    oval(964, 378, 24, 18), box(955, 437, 1000, 476), oval(905, 489, 12),
    # The ruined keep.
    oval(652, 62, 36, 40), box(698, 36, 750, 50), box(748, 44, 798, 60), box(792, 17, 880, 32), box(866, 28, 882, 138),
    box(792, 124, 868, 138), box(792, 30, 803, 76), box(792, 112, 803, 126), box(694, 62, 708, 135), box(708, 126, 740, 140),
    # The graveyard: fences, tombs and slabs.
    box(23, 450, 34, 735), box(34, 450, 90, 469), box(124, 450, 196, 469), box(186, 469, 198, 500), box(188, 545, 200, 588),
    box(30, 720, 318, 735), box(306, 690, 318, 720), box(306, 626, 317, 666),
    box(22, 537, 93, 596), [(46, 690), (88, 650), (126, 678), (84, 720)],
    box(143, 525, 180, 548), [(178, 615), (200, 598), (213, 610), (190, 634)], box(48, 616, 85, 640), box(269, 622, 287, 655),
    box(149, 683, 173, 715), box(214, 683, 234, 718), box(258, 683, 279, 718), box(152, 577, 188, 598),
    # Thick woods and brambles.
    [(-10, -10), (55, -10), (60, 40), (80, 80), (95, 115), (118, 140), (122, 165), (95, 182), (60, 205), (76, 245), (78, 265),
     (40, 285), (-10, 290)],
    [(130, -10), (420, -10), (414, 28), (360, 38), (342, 58), (305, 45), (285, 28), (250, 50), (215, 55), (190, 32), (150, 28)],
    [(575, -10), (642, -10), (640, 45), (626, 72), (600, 68), (586, 40)],
    [(714, -10), (800, -10), (795, 24), (760, 32), (720, 28)],
    [(1048, 522), (1148, 526), (1164, 575), (1136, 590), (1106, 592), (1100, 640), (1062, 658), (1042, 622), (1040, 560)],
    [(940, 540), (975, 508), (1045, 520), (1040, 600), (1000, 640), (960, 615)],
    [(1280, 505), (1354, 500), (1354, 766), (1285, 766), (1282, 700), (1315, 665), (1292, 612), (1318, 560)],
    [(985, 712), (1060, 700), (1140, 715), (1165, 766), (985, 766)], box(1180, 722, 1290, 766), box(-10, 738, 110, 766),
    # Boulders, logs and the camps of the east.
    oval(137, 25, 9), oval(141, 53, 7), oval(58, 333, 11), oval(160, 278, 10), oval(272, 210, 11), oval(408, 608, 13),
    oval(842, 556, 9), [(1116, 592), (1162, 590), (1160, 632), (1122, 635)], box(1252, 552, 1296, 590), box(1256, 652, 1296, 698),
    [(862, 715), (900, 690), (906, 700), (872, 728)],
]

# Lone trees: centre and radii of the crown. The trunk below blocks the way.
CROWNS = [
    (55, 170, 32, 31), (220, 165, 40, 38), (298, 147, 28, 28), (207, 228, 38, 30), (42, 298, 27, 26), (183, 311, 20, 18),
    (253, 122, 17, 33), (775, 195, 30, 27), (836, 165, 30, 28), (650, 148, 20, 32), (716, 163, 19, 34), (758, 135, 17, 32),
    (602, 42, 17, 34), (210, 522, 27, 24), (242, 584, 37, 34), (305, 600, 28, 29), (770, 527, 31, 28), (730, 604, 38, 33),
    (813, 578, 29, 26), (868, 596, 23, 21), (1043, 400, 28, 26), (1022, 508, 24, 26), (975, 565, 30, 29), (1012, 568, 30, 29),
    (1305, 508, 34, 28), (1092, 724, 24, 34), (1300, 710, 34, 34),
]
# Fires: centre and reach of the light.
LIGHTS = [(347, 312, 48), (910, 218, 42), (982, 283, 42), (905, 487, 58)]
# Places that must be open to walk to from the camp.
PLACES = {
    "west road": (20, 390), "north road": (80, 30), "graveyard": (110, 600), "keep yard": (760, 100), "bridge": (690, 381),
    "tunnel paving": (940, 260), "quarry": (1170, 350), "campfire": (880, 500),
    "south swamp": (800, 690), "east camp": (1210, 640),
}


def blocked_mask(size):
    mask = Image.new("L", size)
    d = ImageDraw.Draw(mask)
    for shape in BLOCKED:
        d.polygon(shape, fill=255)
    for x, y, rx, _ in CROWNS:
        d.ellipse([x - 8, y - 3, x + 8, y + 13], fill=255)
    return mask


def reachable(mask):
    """Every place the walker's centre can get to from the start."""
    wide = mask.filter(ImageFilter.MaxFilter(BODY * 2 - 1)).load()
    w, h = mask.size
    seen, todo = {START}, [START]
    while todo:
        x, y = todo.pop()
        for nx, ny in ((x + 2, y), (x - 2, y), (x, y + 2), (x, y - 2)):
            nx, ny = min(max(nx, 1), w - 2), min(max(ny, 1), h - 2)
            if (nx, ny) not in seen and not wide[nx, ny]:
                seen.add((nx, ny))
                todo.append((nx, ny))
    return seen


def check(picture, path):
    mask = blocked_mask(picture.size)
    seen = reachable(mask)
    over = picture.convert("RGBA")
    over.paste((255, 40, 40, 255), (0, 0), mask.point(lambda v: v * 110 // 255))
    d = ImageDraw.Draw(over, "RGBA")
    for x, y in seen:
        d.point((x, y), fill=(90, 255, 120, 200))
    for x, y, rx, ry in CROWNS:
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=(255, 255, 80, 255))
    over.save(path)
    for name, (x, y) in PLACES.items():
        near = any(abs(x - sx) <= 14 and abs(y - sy) <= 14 for sx, sy in seen)
        print("%-15s %s" % (name, "reached" if near else "NOT REACHED"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    picture = pixelate(Image.open(HERE / "source/map.jpg").convert("RGB"))
    picture.save(OUT / "ground.png")
    (OUT / "trial.json").write_text(json.dumps({
        "size": list(picture.size), "scale": SCALE, "start": list(START), "blocked": BLOCKED,
        "trunks": [[x, y + 5] for x, y, _, _ in CROWNS], "crowns": CROWNS, "lights": LIGHTS,
    }))
    print("%dx%d, %d shapes, %d crowns" % (*picture.size, len(BLOCKED), len(CROWNS)))
    if "--check" in sys.argv:
        check(picture, sys.argv[sys.argv.index("--check") + 1])


if __name__ == "__main__":
    main()
