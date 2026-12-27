"""Trims the rendered ground pieces and copies the objects into assets/pilot/.

    python3 tools/art/assemble_map.py RENDER_DIR PILOT_DIR
"""

import pathlib
import sys

from PIL import Image

import ravine_finish

BLEED = 12  # Texture pixels: BLEED * SCALE of tools/art/map.py.


def main():
    render, pilot = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    (pilot / "map").mkdir(parents=True, exist_ok=True)
    (pilot / "world").mkdir(parents=True, exist_ok=True)
    pieces = list((render / "ground").glob("ground_*.png"))
    for path in pieces:
        image = Image.open(path).convert("RGB")
        image = ravine_finish.paint(image)
        image = image.crop((BLEED, BLEED, image.width - BLEED, image.height - BLEED))
        image.save(pilot / "map" / (path.stem + ".webp"), quality=92, method=6)
    for path in (render / "props").glob("*.png"):
        image = Image.open(path).convert("RGBA")
        painted = ravine_finish.paint(image.convert("RGB"))
        painted.putalpha(image.getchannel("A"))
        painted.save(pilot / "world" / path.name, optimize=True)
    print("%d ground pieces written to %s" % (len(pieces), pilot / "map"))


main()
