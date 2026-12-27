"""Scales the rendered frames down and packs them into the sheets the game loads.

    python3 tools/art/assemble.py FRAMES_DIR ART_DIR
"""

import collections
import pathlib
import re
import sys

from PIL import Image, ImageDraw, ImageFilter

SUPER = 2


def shrink(path, size=None):
    image = Image.open(path).convert("RGBA")
    size = size or (image.width // SUPER, image.height // SUPER)
    # Premultiplied, so that transparent pixels do not darken the edges.
    small = image.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    return small.filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=2))


def main():
    frames, art = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sheets = collections.defaultdict(dict)
    for path in (frames / "people").glob("*.png"):
        name, row, column = re.fullmatch(r"(.+)\.(\d)\.(\d+)", path.stem).groups()
        sheets[name][(int(column), int(row))] = path
    for name, cells in sheets.items():
        character = name.split("_")[0]
        folder = art / (character if character in ("hero", "wolf") else "npc")
        folder.mkdir(parents=True, exist_ok=True)
        columns = 1 + max(column for column, _ in cells)
        sheet = Image.new("RGBA", (columns * 192, 8 * 192))
        for (column, row), path in cells.items():
            sheet.paste(shrink(path), (column * 192, row * 192))
        sheet.save(folder / (name + ".png"), optimize=True)

    world = art / "world"
    world.mkdir(parents=True, exist_ok=True)
    for path in (frames / "world").glob("*.png"):
        if not path.stem.startswith("ground"):
            shrink(path).save(world / path.name, optimize=True)
    # Ground tiles are cut to the diamond, a little generously so that no seams show.
    mask = Image.new("L", (128 * 4, 64 * 4), 0)
    ImageDraw.Draw(mask).polygon([(252, 0), (260, 0), (512, 126), (512, 130), (260, 256), (252, 256), (0, 130), (0, 126)], fill=255)
    mask = mask.resize((128, 64), Image.LANCZOS)
    atlas = Image.new("RGBA", (128 * 5, 64))
    for i in range(5):
        tile = shrink(frames / "world" / ("ground%d.png" % i), (128, 64)).convert("RGB").convert("RGBA")
        tile.putalpha(mask)
        atlas.paste(tile, (i * 128, 0))
    atlas.save(world / "ground.png", optimize=True)
    print("%d sheets written to %s" % (len(sheets), art))


main()
