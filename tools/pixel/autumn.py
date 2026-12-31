"""Stand-ins for the enemies of Crimsonlands, until their models are made at the end. Each is one
drawing facing down, which the game turns. One sprite pixel is one world pixel."""

from PIL import Image, ImageDraw

from characters import CANVAS, write
from hero import part

C = CANVAS // 2
BLACK, FEATHER, BEAK = (52, 46, 60), (78, 70, 92), (214, 150, 50)
STRAW, SACK, WOOD, RAG = (196, 160, 80), (170, 140, 100), (110, 78, 50), (120, 64, 52)
ORANGE, STEM, GLOW = (208, 112, 34), (90, 110, 44), (255, 222, 90)
ROBE, STEEL = (70, 56, 46), (170, 176, 186)
WICKER, HORN, EMBER = (140, 100, 54), (216, 204, 170), (230, 90, 40)


def blank():
    img = Image.new("RGBA", (CANVAS, CANVAS))
    return img, ImageDraw.Draw(img)


def disc(img, color, x, y, rx, ry=None, width=2):
    ry = rx if ry is None else ry
    part(img, color, [("e", [C + x - rx, C + y - ry, C + x + rx, C + y + ry])], width)


def shape(img, color, points, width=2):
    part(img, color, [("p", [(C + x, C + y) for x, y in points])], width)


def stick(d, color, a, b, width=4):
    d.line([(C + a[0], C + a[1]), (C + b[0], C + b[1])], fill=(24, 17, 16, 255), width=width + 3)
    d.line([(C + a[0], C + a[1]), (C + b[0], C + b[1])], fill=color + (255,), width=width)


def shrunk(frame, share):
    size = max(8, int(CANVAS * share))
    out = Image.new("RGBA", (CANVAS, CANVAS))
    out.paste(frame.resize((size, size), Image.NEAREST), ((CANVAS - size) // 2, (CANVAS - size) // 2))
    return out


def dying(frame):
    return [shrunk(frame, 1.0 - 0.14 * i) for i in range(5)]


def complete(animations):
    """The run is the walk, faster, and a hit is the first frame of the death."""
    fps, loop, frames = animations["walk"]
    animations["run"] = (fps * 3 // 2, loop, frames)
    animations["hit"] = (10, False, animations["death"][2][:1])
    return animations


def crow(flap, reach=0):
    img, _ = blank()
    for side in (-1, 1):
        shape(img, FEATHER, [(side * 6, -2), (side * 24, -10 + flap), (side * 20, 2 + flap), (side * 5, 7)])
    shape(img, BLACK, [(-6, -8), (0, -18), (6, -8)])
    disc(img, BLACK, 0, -1, 8, 11)
    disc(img, BLACK, 0, 10 + reach, 6)
    shape(img, BEAK, [(-3, 14 + reach), (3, 14 + reach), (0, 22 + reach)], 1)
    return img


def strawman(arm=0, lean=0, sway=0):
    img, d = blank()
    # A post with a cross-bar, so that asleep it is only a scarecrow.
    stick(d, WOOD, (-24, 2 - arm), (24, 2 + arm))
    for side in (-1, 1):
        for k in range(3):
            stick(d, STRAW, (side * 22, 2 + side * arm), (side * (28 + k), -3 + k * 5 + side * arm), 2)
    shape(img, RAG, [(-12 + sway, -8), (12 + sway, -8), (9, 14 + lean), (-9, 14 + lean)])
    disc(img, SACK, 0, 2 + lean, 10)
    disc(img, STRAW, sway, 4 + lean, 5, width=1)
    return img


def pumpkin(squash=0, lit=0):
    img, _ = blank()
    for x in (-8, 8, 0):
        disc(img, ORANGE, x, 0, 10, 14 - squash)
    disc(img, STEM, 0, -13 + squash, 4, width=1)
    if lit:
        for x in (-6, 6):
            disc(img, GLOW, x, 5, 2 + lit * 0.5, width=1)
        disc(img, GLOW, 0, 10, 3 + lit, 1 + lit * 0.5, width=1)
    return img


def reaper(swing=0, step=0):
    img, d = blank()
    for side in (-1, 1):
        disc(img, WOOD, side * 9, 6 + side * step, 6)
    disc(img, ROBE, 0, -3, 19, 16)
    disc(img, STRAW, 0, 3, 12)
    disc(img, SACK, 0, 4, 6, width=1)
    # The scythe turns about the right hand: -1 drawn back, 1 swung through.
    x, y = 22 - swing * 22, 6 + (1 - abs(swing)) * 8 + abs(swing) * 2
    stick(d, WOOD, (16, -6), (x, y + 12))
    shape(img, STEEL, [(x - 2, y + 10), (x + 14, y + 6), (x + 22, y - 8), (x + 10, y + 2)], 1)
    disc(img, SACK, 17, -4, 5, width=1)
    return img


def bull(step=0, head=0):
    img, d = blank()
    for side in (-1, 1):
        for y, way in ((-20, 1), (16, -1)):
            disc(img, WOOD, side * 18, y + side * way * step, 7, 9)
    disc(img, WICKER, 0, -5, 22, 30, 3)
    for y in range(-26, 20, 9):
        d.line([(C - 18, C + y), (C + 18, C + y + 6)], fill=(74, 50, 28, 255), width=2)
        d.line([(C - 18, C + y + 6), (C + 18, C + y)], fill=(176, 134, 76, 255), width=1)
    disc(img, EMBER, 0, -6, 7, width=1)
    disc(img, WICKER, 0, 25 + head, 13, 12, 3)
    for side in (-1, 1):
        shape(img, HORN, [(side * 10, 22 + head), (side * 26, 22 + head), (side * 22, 38 + head), (side * 18, 28 + head)])
        disc(img, GLOW, side * 5, 30 + head, 2, width=1)
    return img


def king(swing=0, sway=0, lean=0):
    img, d = blank()
    # A ragged cloak, straw at its hem.
    for k in range(-4, 5):
        stick(d, STRAW, (k * 7, -14), (k * 10 + sway, -40 + abs(k) * 3), 3)
    shape(img, RAG, [(-28 - sway, -30), (28 - sway, -30), (34, 6), (20, 20), (-20, 20), (-34, 6)], 3)
    stick(d, WOOD, (-44, 2), (-20, -2), 6)
    for k in range(3):
        stick(d, STRAW, (-42, 2), (-52, -6 + k * 8), 3)
    disc(img, ROBE, 0, -4, 24, 20, 3)
    disc(img, SACK, 0, 10 + lean, 17, width=3)
    # The crown of dry stalks and iron.
    for k in (-2, -1, 0, 1, 2):
        shape(img, GLOW, [(k * 8 - 4, 1 + lean), (k * 8 + 4, 1 + lean), (k * 11, -14 + lean + abs(k) * 3)], 1)
    for side in (-1, 1):
        disc(img, EMBER, side * 7, 15 + lean, 3, width=1)
    x, y = 38 - swing * 40, 12 + (1 - abs(swing)) * 12
    stick(d, WOOD, (26, -10), (x, y + 18), 6)
    shape(img, STEEL, [(x - 4, y + 16), (x + 18, y + 10), (x + 20, y - 22), (x + 10, y - 2)], 2)
    disc(img, SACK, 28, -6, 8, width=2)
    return img


def post(sway=0):
    """One of the song posts that armour the King."""
    img, d = blank()
    disc(img, WOOD, 0, 0, 12, width=3)
    disc(img, SACK, 0, 0, 5, width=1)
    for side in (-1, 1):
        stick(d, RAG, (side * 9, 0), (side * 22, side * sway + 6), 4)
        stick(d, STRAW, (0, side * 9), (side * sway, side * 22), 3)
    return img


def main():
    write("scarecrow_king", {"idle": (3, True, [king(sway=s) for s in (0, 2, 3, 2)]),
                             "attack": (12, False, [king(-.6, 0, -2), king(-1, 0, -4), king(0, 2, 3), king(1, 4, 6), king(.8, 2, 4), king(.3)]),
                             "death": (8, False, dying(king(1, 4, 8)))}, directions=1, rotate=True)
    write("king_post", {"idle": (3, True, [post(s) for s in (0, 2, 4, 2)]), "death": (10, False, dying(post(6)))}, directions=1, rotate=True)
    write("crow", complete({"idle": (5, True, [crow(f) for f in (0, 3, 6, 3)]), "walk": (12, True, [crow(f) for f in (-4, 3, 9, 3)]),
                   "attack": (12, False, [crow(8, -2), crow(11, -4), crow(-4, 2), crow(-6, 5), crow(0, 3), crow(4, 0)]),
                   "death": (10, False, dying(crow(10)))}), directions=1, rotate=True)
    write("strawman", complete({"idle": (3, True, [strawman(sway=s) for s in (0, 1, 2, 1)]),
                       "walk": (8, True, [strawman(a, 1, s) for a, s in ((3, -2), (0, 0), (-3, 2), (0, 0))]),
                       "attack": (12, False, [strawman(-6, -2), strawman(-10, -3), strawman(4, 5), strawman(10, 7), strawman(6, 3), strawman()]),
                       "rise": (7, False, [strawman(), strawman(0, 0, 3), strawman(5, 0, -3), strawman(-5, 1, 2)]),
                       "death": (10, False, dying(strawman(8, 6)))}), directions=1, rotate=True)
    write("pumpkin", complete({"idle": (3, True, [pumpkin(s) for s in (0, 1, 2, 1)]), "walk": (10, True, [pumpkin(s) for s in (0, 3, 0, -2)]),
                      "attack": (8, False, [pumpkin(2, 1), pumpkin(0, 2), pumpkin(-2, 3), pumpkin(-4, 5), pumpkin(-6, 6), pumpkin(-6, 6)]),
                      "death": (10, False, dying(pumpkin(6, 3)))}), directions=1, rotate=True)
    write("reaper", complete({"idle": (3, True, [reaper(step=s) for s in (0, 0, 1, 1)]), "walk": (7, True, [reaper(step=s) for s in (-4, 0, 4, 0)]),
                     "attack": (12, False, [reaper(-.7), reaper(-1), reaper(0), reaper(1), reaper(.8), reaper(.3)]),
                     "death": (8, False, dying(reaper(1)))}), directions=1, rotate=True)
    write("wicker_bull", complete({"idle": (3, True, [bull(head=h) for h in (0, 1, 2, 1)]), "walk": (10, True, [bull(s) for s in (-4, 0, 4, 0)]),
                          "attack": (12, False, [bull(head=-4), bull(head=-7), bull(4, 4), bull(-4, 5), bull(4, 3), bull()]),
                          "death": (8, False, dying(bull(head=6)))}), directions=1, rotate=True)


if __name__ == "__main__":
    main()
