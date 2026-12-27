"""Trims the rendered ground pieces and copies the objects into assets/pilot/.

    python3 tools/art/assemble_map.py RENDER_DIR PILOT_DIR
"""

import pathlib
import shutil
import sys

from PIL import Image

BLEED = 8  # Must match tools/art/map.py.


def main():
    render, pilot = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    (pilot / "map").mkdir(parents=True, exist_ok=True)
    (pilot / "world").mkdir(parents=True, exist_ok=True)
    pieces = list((render / "ground").glob("ground_*.png"))
    for path in pieces:
        image = Image.open(path).convert("RGB")
        image = image.crop((BLEED, BLEED, image.width - BLEED, image.height - BLEED))
        image.save(pilot / "map" / (path.stem + ".webp"), quality=92, method=6)
    for path in (render / "props").glob("*.png"):
        shutil.copy(path, pilot / "world" / path.name)
    print("%d ground pieces written to %s" % (len(pieces), pilot / "map"))


main()
