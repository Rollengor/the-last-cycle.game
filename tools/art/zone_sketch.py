"""Draws a labelled sketch of a zone plan, to look at before the long render.

    python3 tools/art/zone_sketch.py OUT_DIR [ZONE ...]
"""

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

import zone_plan

HALF = (20, 10)
GROUND = {"~": "4d8794", "^": "2a2d33", ",": "a89c82", "=": "8b6a47"}
GRASS = "77875a"
# Character to colour, size and height of its mark.
THINGS = {
    "T": ("4d6b35", 9, 22), "N": ("35573f", 8, 30), "Y": ("5b4a3c", 6, 20), "R": ("8d8f8c", 8, 6), "B": ("5f7f3c", 6, 6),
    "W": ("b4b1a4", 9, 14), "A": ("d8d3bf", 9, 24), "U": ("e3ddc8", 9, 9), "G": ("b9b9b4", 4, 9), "I": ("ffd977", 3, 16),
    "F": ("80603f", 8, 6), "f": ("80603f", 8, 6), "O": ("7a5535", 5, 8), "Q": ("6fc3d6", 9, 10), "H": ("6b7f94", 14, 26),
    "V": ("c7a66b", 12, 18), "k": ("ff8a3c", 6, 9), "c": ("c04fd0", 6, 18), "K": ("9b5a2a", 11, 16),
}
MARKS = {
    "S": ("ffffff", "Старт"), "E": ("f0e2a0", "Едвард"), "M": ("f0e2a0", "Міра"), "t": ("f0e2a0", "Бран"),
    "L": ("f0e2a0", "Ліна"), "Z": ("f0e2a0", "Том"), "h": ("f0e2a0", "Зниклий мисливець"), "Q": (None, "Криниця"),
    "w": ("e0402f", None), "u": ("ff9a3c", None), "p": ("9b59d0", None), "g": ("7a3b12", None),
    "X": ("ff2fa0", "Рідкісний: Thornhart"), "D": ("ff1f1f", "Прадавній Корінь"), "C": ("ffd200", "Скриня"),
    "j": ("ffffff", "Щоденник"), "i": ("ffffff", "Напис"), "x": ("cfe8ff", None), "V": (None, "Табір"),
    "U": (None, "Стара каплиця"), "A": (None, "Руїни"),
    "m": ("e8d58a", None), "s": ("e8d58a", None), "r": ("e8d58a", None), "n": ("e8d58a", None),
}
LEGEND = (("e0402f", "вовк"), ("ff9a3c", "грибна істота"), ("9b59d0", "павук"), ("7a3b12", "кореневий ґолем"),
          ("e8d58a", "ресурс для крафту"), ("cfe8ff", "уламок меча"), ("c04fd0", "кристал скверни"), ("9b5a2a", "кореневий завал"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sketch(plan, title, out):
    grid = plan.layout()
    left, top = plan.HEIGHT * HALF[0] + 60, 90
    image = Image.new("RGB", ((plan.WIDTH + plan.HEIGHT) * HALF[0] + 120, (plan.WIDTH + plan.HEIGHT) * HALF[1] + 170), "#1d2118")
    draw = ImageDraw.Draw(image)
    font, big = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 30)

    def at(x, y):
        return left + (x - y) * HALF[0], top + (x + y) * HALF[1]

    sx, sy, sw, sd = plan.SAFE
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            color = GROUND.get(c, GROUND["="] if (x, y) in plan.bridge_tiles() else GRASS)
            if color == GRASS and sx <= x < sx + sw and sy <= y < sy + sd:
                color = "8fa06a"
            draw.polygon([at(x, y), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1)], fill="#" + color)
    for (ex, ey, ew, ed), *_ in plan.EXITS:
        draw.polygon([at(ex, ey), at(ex + ew, ey), at(ex + ew, ey + ed), at(ex, ey + ed)], outline="#ffffff", fill="#e8f4ff")
    labels = []
    for total in range(plan.WIDTH + plan.HEIGHT):
        for y in range(max(0, total - plan.WIDTH + 1), min(plan.HEIGHT, total + 1)):
            x, c = total - y, grid[y][total - y]
            px, py = at(x + 0.5, y + 0.5)
            if c in THINGS:
                color, r, h = THINGS[c]
                draw.ellipse((px - r, py - h - r / 2, px + r, py + r / 2), fill="#" + color, outline="#22261d")
            if c in MARKS:
                color, text = MARKS[c]
                if color:
                    r = 13 if c in "XD" else 7
                    draw.ellipse((px - r, py - r, px + r, py + r), fill="#" + color, outline="#000000", width=2)
                if text:
                    labels.append((px, py, text))
    for (ex, ey, ew, ed), zone, *_ in plan.EXITS:
        px, py = at(ex + ew / 2, ey + ed / 2)
        labels.append((px, py + 14, "→ " + NAMES[zone]))
    for px, py, text in labels:
        draw.text((px, py - 26), text, font=font, fill="#ffffff", anchor="mm", stroke_width=3, stroke_fill="#000000")
    draw.text((20, 14), "%s   %d × %d м" % (title, plan.WIDTH, plan.HEIGHT), font=big, fill="#ffffff")
    x = 20
    for color, text in LEGEND:
        draw.ellipse((x, image.height - 40, x + 16, image.height - 24), fill="#" + color, outline="#ffffff")
        draw.text((x + 24, image.height - 32), text, font=font, fill="#ffffff", anchor="lm")
        x += 44 + draw.textlength(text, font=font)
    image.save(out)


NAMES = {"willowbrook": "Віллоубрук", "old_forest": "Старий ліс", "root_lair": "Лігво Прадавнього Кореня", "test_valley": "Тестова долина"}


def main():
    for zone in sys.argv[2:] or ("willowbrook", "old_forest", "root_lair"):
        sketch(zone_plan.Plan(zone), NAMES[zone], pathlib.Path(sys.argv[1]) / (zone + ".png"))


main()
