"""Turns the art kit's hero, drawn facing down the screen, into sheets for 16 directions.

    python3 tools/pixel/hero.py

The sheet is turned about the hero's anchor, at four times its size so that outlines stay clean, and
the shadow is cast afresh down and to the right. Writes hero_ANIMATION.png (a row per direction,
clockwise from east; a column per frame) and hero.json to assets/topdown/.
"""

import json
import pathlib

from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE / "source/hero"
OUT = HERE.parents[1] / "assets/topdown"
DIRECTIONS = 16
# Wide enough for the sword at any angle, with the anchor in the middle.
SIZE = 128
SHADOW_AT = (5, 7)


def scale2x(im):
    """Doubles pixel art without blurring it, rounding off stairs (the EPX rule)."""
    w, h = im.size
    src = list(im.getdata())
    out = [None] * (w * h * 4)
    for y in range(h):
        for x in range(w):
            e = src[y * w + x]
            b = src[(y - 1) * w + x] if y else e
            t = src[(y + 1) * w + x] if y < h - 1 else e
            d = src[y * w + x - 1] if x else e
            f = src[y * w + x + 1] if x < w - 1 else e
            q = [e, e, e, e]
            if b != t and d != f:
                q = [d if d == b else e, f if b == f else e, d if d == t else e, f if t == f else e]
            at = y * w * 4 + x * 2
            out[at], out[at + 1], out[at + w * 2], out[at + w * 2 + 1] = q
    big = Image.new("RGBA", (w * 2, h * 2))
    big.putdata(out)
    return big


def with_shadow(body):
    solid = body.getchannel("A").point(lambda v: 255 if v > 200 else 0)
    core = Image.new("L", body.size)
    core.paste(solid, SHADOW_AT)
    alpha = Image.merge("L", [core.point(lambda v: v * 140 // 255)])
    halo = core.filter(ImageFilter.MaxFilter(5)).point(lambda v: v * 65 // 255)
    alpha.paste(halo, (0, 0), halo.point(lambda v: 255 if v else 0).convert("1"))
    alpha.paste(core.point(lambda v: v * 140 // 255), (0, 0), core)
    out = Image.new("RGBA", body.size, (8, 7, 10, 0))
    out.putalpha(alpha)
    out.alpha_composite(body)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = json.loads((SOURCE / "hero_sheet.json").read_text())
    frame, anchor = meta["frameWidth"], meta["anchor"]
    sheet = Image.open(SOURCE / "hero_noshadow.png").convert("RGBA")
    result = {"frame": SIZE, "directions": DIRECTIONS, "animations": {}}
    for name, info in meta["animations"].items():
        out = Image.new("RGBA", (SIZE * info["frames"], SIZE * DIRECTIONS))
        for column in range(info["frames"]):
            x, y = column * frame, info["row"] * frame
            pad = Image.new("RGBA", (SIZE, SIZE))
            pad.paste(sheet.crop((x, y, x + frame, y + frame)), (SIZE // 2 - anchor[0], SIZE // 2 - anchor[1]))
            big = scale2x(scale2x(pad))
            for row in range(DIRECTIONS):
                # The source looks down the screen, a quarter turn clockwise from east.
                turn = 360 * row / DIRECTIONS - 90
                turned = big.rotate(-turn, Image.NEAREST).resize((SIZE, SIZE), Image.NEAREST)
                out.paste(with_shadow(turned), (column * SIZE, row * SIZE))
        out.save(OUT / ("hero_%s.png" % name))
        result["animations"][name] = {"fps": info["fps"], "loop": info["loop"]}
        print(name, info["frames"], "frames")
    (OUT / "hero.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
