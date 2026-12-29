"""Shared by the pixel art generators: the style reference, its 64 colors and the outline."""

import pathlib

from PIL import Image, ImageEnhance, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
OUT_DIR = HERE.parents[1] / "assets/topdown"
# Art pixels per ground metre. The game draws each art pixel as 2x2 world pixels.
METRE = 24
OUTLINE = (20, 15, 20, 255)
SHADOW = (8, 7, 10)


def reference():
    """The painted camp, pixelated exactly like the approved sample: 672x378 in 64 colors."""
    src = Image.open(HERE / "source/camp.jpg").convert("RGB")
    size = (src.width // 2, round(src.height * (src.width // 2) / src.width))
    im = src.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1, percent=140, threshold=2))
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.1)
    return im.quantize(colors=64, method=Image.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)


def to_palette(im, ref):
    """Maps an image to the reference's colors, keeping its alpha."""
    alpha = im.getchannel("A") if im.mode == "RGBA" else None
    result = im.convert("RGB").quantize(palette=ref, dither=Image.Dither.NONE).convert("RGBA")
    if alpha is not None:
        result.putalpha(alpha)
    return result


def shadow_of(sprite, dx, dy, strength=120):
    """A flat shadow of the sprite's shape, moved down and right."""
    mask = sprite.getchannel("A").point(lambda v: strength if v > 128 else 0)
    moved = Image.new("L", sprite.size)
    moved.paste(mask, (dx, dy))
    out = Image.new("RGBA", sprite.size, SHADOW + (0,))
    out.putalpha(moved)
    return out
