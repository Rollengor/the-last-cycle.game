"""Draws the ground picture of a zone that is planned tile by tile: simple stand-in art, one tile
per metre, seen from above, lit from the top left."""

import random

from PIL import Image, ImageDraw

import zone_plan
from hero import part, tone

PX = 24
GRASS, PATH, WOOD, WATER, CHASM = (70, 82, 46), (128, 112, 84), (122, 90, 58), (44, 78, 92), (20, 18, 26)
STONE, BARK, LEAF, ROOF, CLOTH = (128, 126, 118), (86, 62, 42), (52, 74, 40), (140, 80, 50), (168, 148, 110)


def ground(plan):
    """Returns the picture and, in metres, the crowns that cover the hero and the lights."""
    layout = plan.layout()
    rng = random.Random(plan.SEED)
    w, h = plan.WIDTH * PX, plan.HEIGHT * PX
    img = Image.new("RGBA", (w, h), tone(GRASS))
    d = ImageDraw.Draw(img)
    for _ in range(w * h // 40):
        x, y = rng.randrange(w), rng.randrange(h)
        d.line([(x, y), (x, y - rng.randrange(1, 4))], fill=tone(GRASS, rng.choice((-14, -8, 10, 16))))

    def speckle(x0, y0, color, count, spread):
        for _ in range(count):
            x, y = x0 + rng.randrange(PX), y0 + rng.randrange(PX)
            d.rectangle([x, y, x + rng.randrange(1, 4), y + 1], fill=tone(color, rng.randrange(-spread, spread)))

    under = {",": PATH, "~": WATER, "^": CHASM, "=": WOOD}
    for y, row in enumerate(layout):
        for x, c in enumerate(row):
            if c not in under:
                continue
            x0, y0 = x * PX, y * PX
            d.rectangle([x0, y0, x0 + PX - 1, y0 + PX - 1], fill=tone(under[c]))
            if c == "=":
                for k in range(0, PX, 6):
                    d.line([(x0, y0 + k), (x0 + PX - 1, y0 + k)], fill=tone(WOOD, -40))
            else:
                speckle(x0, y0, under[c], 14, 16)
            # A bank where water or the chasm meets land.
            if c in "~^":
                for dx, dy, edge in ((0, -1, [x0, y0, x0 + PX - 1, y0 + 3]), (0, 1, [x0, y0 + PX - 3, x0 + PX - 1, y0 + PX - 1]),
                                     (-1, 0, [x0, y0, x0 + 2, y0 + PX - 1]), (1, 0, [x0 + PX - 3, y0, x0 + PX - 1, y0 + PX - 1])):
                    if 0 <= x + dx < plan.WIDTH and 0 <= y + dy < plan.HEIGHT and layout[y + dy][x + dx] not in "~^=":
                        d.rectangle(edge, fill=tone(STONE, -50))

    crowns, lights, tall = [], [], []
    for y, row in enumerate(layout):
        for x, c in enumerate(row):
            cx, cy = x * PX + PX // 2, y * PX + PX // 2

            def box(color, x0, y0, x1, y1, depth=2):
                part(img, color, [("p", [(cx + x0, cy + y0), (cx + x1, cy + y0), (cx + x1, cy + y1), (cx + x0, cy + y1)])], depth)

            def oval(color, ox, oy, rx, ry, depth=2):
                part(img, color, [("e", [cx + ox - rx, cy + oy - ry, cx + ox + rx, cy + oy + ry])], depth)

            def shade(rx, ry):
                spot = Image.new("RGBA", img.size)
                ImageDraw.Draw(spot).ellipse([cx - rx + 5, cy - ry + 7, cx + rx + 5, cy + ry + 7], fill=(8, 7, 10, 110))
                img.alpha_composite(spot)

            if c in "TNY":
                tall.append((x, y, c))
            elif c == "R":
                shade(11, 9)
                oval(STONE, 0, 0, 12, 10, 3)
            elif c == "B":
                oval(LEAF, 0, 2, 9, 8, 3)
            elif c == "W":
                box(STONE, -12, -12, 11, 11, 4)
                d = ImageDraw.Draw(img)
                d.line([(cx - 12, cy), (cx + 11, cy)], fill=tone(STONE, -40))
                d.line([(cx, cy - 12), (cx, cy - 1)], fill=tone(STONE, -40))
            elif c == "H":
                box(ROOF, -12, -12, 11, 11, 3)
                for k in (-6, 0, 6):
                    ImageDraw.Draw(img).line([(cx - 10, cy + k), (cx + 9, cy + k)], fill=tone(ROOF, -36))
            elif c == "A":
                for side in (-16, 16):
                    oval(STONE, side, -side, 7, 7, 3)
            elif c == "U":
                box(STONE, -10, -8, 10, 8, 3)
                box((190, 184, 160), -5, -4, 5, 4, 1)
            elif c == "G":
                shade(7, 8)
                box(STONE, -5, -9, 5, 7, 2)
            elif c == "I":
                box(BARK, -2, -8, 2, 6, 1)
                oval((255, 196, 90), 0, -8, 4, 4, 1)
                lights.append((x + 0.5, y + 0.3, 2.0))
            elif c in "Ff":
                if c == "F":
                    box(BARK, -12, -3, 11, 2, 1)
                else:
                    box(BARK, -3, -12, 2, 11, 1)
            elif c == "O":
                shade(8, 8)
                oval(WOOD, 0, 0, 9, 9, 3)
                oval(WOOD, 0, 0, 5, 5, 1)
            elif c == "Q":
                oval(STONE, 0, 0, 13, 13, 4)
                oval(WATER, 0, 0, 7, 7, 1)
            elif c == "V":
                shade(13, 12)
                box(CLOTH, -13, -12, 13, 12, 3)
                ImageDraw.Draw(img).line([(cx - 13, cy), (cx + 13, cy)], fill=tone(CLOTH, -44), width=2)
            elif c == "k":
                oval((60, 50, 44), 0, 0, 9, 8, 2)
                oval((240, 130, 40), 0, -1, 5, 5, 1)
                oval((255, 220, 110), 0, -1, 2, 3, 1)
                lights.append((x + 0.5, y + 0.5, 3.0))
            elif c == "c":
                for ox, oy, s in ((0, 0, 11), (-7, 4, 7), (7, 5, 6)):
                    part(img, (118, 70, 170), [("p", [(cx + ox - s // 2, cy + oy + 4), (cx + ox, cy + oy - s), (cx + ox + s // 2, cy + oy + 4)])], 2)
                lights.append((x + 0.5, y + 0.5, 1.5))
            elif c == "K":
                for k in (-8, 0, 8):
                    ImageDraw.Draw(img).line([(cx - 12, cy + k), (cx - 4, cy + k - 5), (cx + 4, cy + k + 4), (cx + 12, cy + k)],
                                             fill=tone(BARK), width=5)

    # Trees last and from the top down, so that nearer crowns cover farther ones.
    for x, y, c in tall:
        cx, cy = x * PX + PX // 2, y * PX + PX // 2
        spot = Image.new("RGBA", img.size)
        ImageDraw.Draw(spot).ellipse([cx - 12, cy - 6, cx + 26, cy + 20], fill=(8, 7, 10, 110))
        img.alpha_composite(spot)
        part(img, BARK, [("e", [cx - 6, cy - 6, cx + 6, cy + 6])], 2)
        if c == "Y":
            d = ImageDraw.Draw(img)
            for end in ((-18, -20), (14, -24), (-6, -28), (20, -8)):
                d.line([(cx, cy), (cx + end[0], cy + end[1])], fill=tone(BARK, -10), width=3)
            continue
        leaf = tone(LEAF, rng.randrange(-8, 12))[:3]
        for ox, oy, r in ((-9, -10, 13), (10, -8, 12), (0, -19, 14), (0, -7, 11)):
            part(img, leaf, [("e", [cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r])], 4)
        crowns.append((x + 0.5, y + 0.5 - 0.5, 0.95, 0.9))
    return img.convert("RGB"), crowns, lights
