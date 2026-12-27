"""Gives the ravine study its painted finish: softened detail, firmer edges, a muted grade and haze.

    python3 tools/art/ravine_finish.py RENDER.png OUT.png
"""

import sys

from PIL import Image, ImageChops, ImageEnhance, ImageFilter


def paint(image):
    """The painterly treatment of one picture: nothing here depends on where on screen it is."""
    # Small patches of flat colour read as brush strokes; part of the fine grain is kept.
    strokes = image.filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.MedianFilter(3))
    image = Image.blend(image, strokes, 0.65)
    image = image.filter(ImageFilter.UnsharpMask(radius=2.0, percent=90, threshold=2))
    image = ImageEnhance.Color(image).enhance(0.95)
    # Lifted shadows.
    return image.point(lambda v: int(14 + v * 0.945))


def main():
    source, out = sys.argv[1:3]
    image = paint(Image.open(source).convert("RGB"))
    # A pale haze that thickens towards the top.
    haze = Image.new("RGB", image.size, (176, 190, 188))
    ramp = Image.linear_gradient("L").resize(image.size)
    mask = ramp.point(lambda v: int(max(0.0, 1.0 - v / 110.0) * 85))
    image = Image.composite(haze, image, mask)
    # Darker corners draw the eye inwards.
    edge = Image.radial_gradient("L").resize(image.size).point(lambda v: 255 - int(max(0, v - 120) * 0.55))
    image = ImageChops.multiply(image, Image.merge("RGB", (edge, edge, edge)))
    image.save(out)


if __name__ == "__main__":
    main()
