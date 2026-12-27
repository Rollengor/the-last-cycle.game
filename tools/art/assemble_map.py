"""Trims the rendered ground pieces and copies the objects into assets/pilot/.

    python3 tools/art/assemble_map.py RENDER_DIR PILOT_DIR [ZONE]

The ground goes to the zone's own folder; the sprites are shared by all zones.
"""

import pathlib
import sys

from PIL import Image

import ravine_finish
import zone_plan

BLEED = 12  # Texture pixels: BLEED * SCALE of tools/art/map.py.


def main():
    render, pilot = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    plan = zone_plan.Plan(sys.argv[3] if len(sys.argv) > 3 else "test_valley")
    ground = pilot.parents[1] / plan.ART.removeprefix("res://")
    ground.mkdir(parents=True, exist_ok=True)
    (pilot / "world").mkdir(parents=True, exist_ok=True)
    pieces = list((render / "ground").glob("ground_*.png"))
    for path in pieces:
        image = Image.open(path).convert("RGB")
        image = ravine_finish.paint(image)
        image = image.crop((BLEED, BLEED, image.width - BLEED, image.height - BLEED))
        image.save(ground / (path.stem + ".webp"), quality=92, method=6)
    for path in (render / "props").glob("*.png"):
        image = Image.open(path).convert("RGBA")
        painted = ravine_finish.paint(image.convert("RGB"))
        painted.putalpha(image.getchannel("A"))
        painted.save(pilot / "world" / path.name, optimize=True)
    print("%d ground pieces written to %s" % (len(pieces), ground))


main()
