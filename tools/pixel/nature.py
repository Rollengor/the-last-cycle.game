"""What grows with Nature's Grasp and after a region heals: the knot of roots, the root bridge it
becomes, and clusters of blossom. One sprite pixel is one world pixel."""

import math
import pathlib
import random

from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets/topdown/world"
EDGE, DARK, BARK, LIGHT, LEAF, SHOOT = (38, 24, 16), (72, 46, 28), (112, 76, 44), (158, 114, 66), (78, 122, 52), (150, 190, 82)


def root(d, points, width):
    """A root along the points, thinning towards its end, with a hard dark edge."""
    steps = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = int(math.hypot(bx - ax, by - ay)) + 1
        steps += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    for grow, color, lift in ((1.5, EDGE, 0), (0.0, DARK, 0), (-1.5, BARK, 1), (-3.5, LIGHT, 2)):
        for i, (x, y) in enumerate(steps):
            r = width * (1.0 - 0.45 * i / len(steps)) + grow
            if r > 0:
                d.ellipse([x - r, y - r - lift, x + r, y + r - lift], fill=color)


def wave(x0, x1, y, amplitude, phase):
    return [(x, y + math.sin(x / 17.0 + phase) * amplitude) for x in range(x0, x1 + 1, 8)]


def bridge():
    im = Image.new("RGBA", (128, 68))
    d = ImageDraw.Draw(im)
    for y, amplitude, phase, width in ((14, 3, 0.4, 7), (34, 4, 2.0, 8), (52, 3, 4.1, 7), (24, 7, 3.0, 5), (44, 7, 0.0, 5)):
        root(d, wave(8, 122, y, amplitude, phase), width)
    # Rootlets over the edges, and new shoots.
    rng = random.Random(3)
    for x in range(20, 112, 18):
        for y, way in ((10, -1), (56, 1)):
            root(d, [(x, y), (x + rng.randint(-7, 7), y + way * rng.randint(6, 9))], 3)
    for _ in range(26):
        x, y = rng.randint(14, 114), rng.randint(10, 56)
        d.rectangle([x, y, x + 3, y + 1], fill=LEAF)
        d.rectangle([x + 1, y - 1, x + 2, y - 1], fill=SHOOT)
    return im


def knot():
    im = Image.new("RGBA", (56, 56))
    d = ImageDraw.Draw(im)
    rng = random.Random(11)
    for i in range(9):
        a = math.tau * i / 9 + rng.random() * 0.5
        mid = (28 + math.cos(a + 1.1) * 14, 28 + math.sin(a + 1.1) * 12)
        root(d, [(28 + math.cos(a) * 24, 28 + math.sin(a) * 21), mid, (28 + math.cos(a + 2.3) * 7, 28 + math.sin(a + 2.3) * 6)], 4)
    # A bud that waits for a hand.
    d.ellipse([22, 21, 33, 32], fill=EDGE)
    d.ellipse([23, 22, 32, 31], fill=LEAF)
    d.ellipse([25, 23, 29, 27], fill=SHOOT)
    return im


def blossom(seed, petal, shade):
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    for _ in range(6):
        x, y = rng.randint(3, 19), rng.randint(3, 19)
        d.rectangle([x - 1, y, x + 2, y + 1], fill=shade)
        d.rectangle([x, y - 1, x + 1, y + 2], fill=shade)
        d.rectangle([x, y - 1, x + 1, y], fill=petal)
        d.rectangle([x - 1, y, x - 1, y], fill=petal)
        d.point((x, y + 1), fill=(232, 196, 90))
    return im


def sprout(seed, leaf, tip):
    """New shoots in a tuft, for a harvest that has been let go."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    for _ in range(5):
        x, y = rng.randint(4, 18), rng.randint(8, 20)
        d.line([(x, y), (x - 3, y - 5)], fill=leaf, width=2)
        d.line([(x, y), (x + 3, y - 6)], fill=leaf, width=2)
        d.rectangle([x + 2, y - 7, x + 3, y - 6], fill=tip)
    return im


def echo_veil():
    """Fallen beams across a doorway, with the pale shimmer of what is remembered."""
    im = Image.new("RGBA", (38, 166))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ((8, 4, 24, 70), (28, 30, 10, 118), (12, 92, 26, 162), (6, 60, 30, 74), (8, 126, 30, 112)):
        for width, color in ((11, EDGE), (7, DARK), (3, BARK)):
            d.line([(x0, y0), (x1, y1)], fill=color, width=width)
    rng = random.Random(7)
    for _ in range(34):
        x, y = rng.randint(3, 34), rng.randint(3, 162)
        d.line([(x - 2, y), (x + 2, y)], fill=(176, 226, 240, 220))
        d.line([(x, y - 2), (x, y + 2)], fill=(176, 226, 240, 220))
        d.point((x, y), fill=(255, 255, 255, 255))
    return im


def straw_shot():
    """A twist of straw, thrown point first to the east."""
    im = Image.new("RGBA", (30, 16))
    d = ImageDraw.Draw(im)
    for y in (3, 8, 13):
        d.line([(2, y), (22, 8)], fill=EDGE, width=4)
        d.line([(3, y), (22, 8)], fill=(214, 178, 88), width=2)
    d.polygon([(18, 3), (29, 8), (18, 13)], fill=EDGE)
    d.polygon([(20, 6), (26, 8), (20, 10)], fill=(240, 130, 60))
    return im


def ice_shot():
    """A shard of ice, point first to the east, dark enough to be seen on snow."""
    im = Image.new("RGBA", (28, 14))
    d = ImageDraw.Draw(im)
    d.polygon([(1, 7), (10, 2), (27, 7), (10, 12)], fill=(20, 40, 76))
    d.polygon([(4, 7), (11, 4), (23, 7), (11, 10)], fill=(92, 160, 214))
    d.line([(8, 6), (20, 6)], fill=(226, 246, 255))
    return im


def frost_mark():
    """A rime star on the ground where a gap can be stepped over."""
    im = Image.new("RGBA", (40, 40))
    d = ImageDraw.Draw(im)
    for color, width in (((24, 52, 96, 255), 6), ((150, 226, 255, 255), 2)):
        for dx, dy in ((14, 0), (7, 12), (-7, 12)):
            d.line([(20 - dx, 20 - dy), (20 + dx, 20 + dy)], fill=color, width=width)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bridge().save(OUT / "root_bridge.png")
    knot().save(OUT / "root_knot.png")
    blossom(1, (250, 214, 224), (214, 130, 156)).save(OUT / "blossom0.png")
    blossom(2, (255, 250, 238), (206, 196, 176)).save(OUT / "blossom1.png")
    blossom(5, (244, 172, 196), (178, 92, 128)).save(OUT / "blossom2.png")
    sprout(1, (108, 150, 58), (178, 206, 100)).save(OUT / "sprout0.png")
    sprout(4, (132, 164, 62), (214, 220, 130)).save(OUT / "sprout1.png")
    sprout(9, (88, 132, 60), (244, 240, 214)).save(OUT / "sprout2.png")
    frost_mark().save(OUT / "frost_mark.png")
    ice_shot().save(OUT / "ice_shot.png")
    echo_veil().save(OUT / "echo_veil.png")
    straw_shot().save(OUT / "straw_shot.png")


if __name__ == "__main__":
    main()
