"""Scales the rendered frames down and packs them into the sheets the game loads.

    python3 tools/art/assemble.py FRAMES_DIR ART_DIR
"""

import collections
import pathlib
import re
import sys

from PIL import Image, ImageEnhance, ImageFilter

SUPER = 2
NPCS = ("edward", "mira", "bran", "lina", "tom")


def shrink(path):
    image = Image.open(path).convert("RGBA")
    size = (image.width // SUPER, image.height // SUPER)
    # Premultiplied, so that transparent pixels do not darken the edges.
    small = image.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    return painted(small)


def painted(image):
    """The finish of the map, gentler, so that small figures keep their features."""
    alpha = image.getchannel("A")
    color = image.convert("RGB")
    color = Image.blend(color, color.filter(ImageFilter.MedianFilter(3)), 0.5)
    color = color.filter(ImageFilter.UnsharpMask(radius=0.8, percent=80, threshold=2))
    color = ImageEnhance.Color(color).enhance(0.92).point(lambda v: int(10 + v * 0.96))
    color.putalpha(alpha)
    return color


def main():
    frames, art = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sheets = collections.defaultdict(dict)
    for path in (frames / "people").glob("*.png"):
        name, row, column = re.fullmatch(r"(.+)\.(\d)\.(\d+)", path.stem).groups()
        sheets[name][(int(column), int(row))] = path
    for name, cells in sheets.items():
        character = name.split("_")[0]
        folder = art / ("npc" if character in NPCS else character)
        folder.mkdir(parents=True, exist_ok=True)
        columns = 1 + max(column for column, _ in cells)
        sheet = Image.new("RGBA", (columns * 192, 8 * 192))
        for (column, row), path in cells.items():
            sheet.paste(shrink(path), (column * 192, row * 192))
        sheet.save(folder / (name + ".png"), optimize=True)

    portrait = frames / "people" / "portrait" / "hero.png"
    if portrait.exists():
        (art / "hero").mkdir(parents=True, exist_ok=True)
        shrink(portrait).save(art / "hero" / "portrait.png", optimize=True)
    print("%d sheets written to %s" % (len(sheets), art))


main()
