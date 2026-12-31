"""Stand-ins for the enemies of the Silverlands, until their models are made at the end. Each is one
drawing facing down, which the game turns. One sprite pixel is one world pixel."""

from autumn import C, blank, complete, disc, dying, shape, stick
from characters import write

COAT, MANE, ICE, PALE = (84, 104, 138), (56, 72, 104), (96, 168, 216), (188, 226, 246)
SPIRIT, IRON, TRIM, DARK = (110, 150, 214), (92, 102, 122), (150, 190, 220), (30, 36, 54)
PELT, SNOUT, GLOW = (214, 208, 190), (170, 160, 142), (140, 240, 255)


def wolf(step=0, head=0):
    img, _ = blank()
    for side in (-1, 1):
        disc(img, MANE, side * 10, -8 + side * step, 5, 7)
        disc(img, MANE, side * 10, 9 - side * step, 5, 7)
    shape(img, MANE, [(-4, -16), (4, -16), (0, -30)])
    disc(img, COAT, 0, -2, 11, 17)
    for y in (-10, -3, 4):
        shape(img, ICE, [(-4, y), (4, y), (0, y - 9)], 1)
    disc(img, COAT, 0, 17 + head, 9, 9)
    for side in (-1, 1):
        shape(img, MANE, [(side * 4, 11 + head), (side * 10, 8 + head), (side * 9, 16 + head)], 1)
        disc(img, GLOW, side * 3, 20 + head, 1.5, width=1)
    disc(img, DARK, 0, 26 + head, 3, width=1)
    return img


def spirit(sway=0, cast=0):
    img, _ = blank()
    shape(img, SPIRIT, [(-12, 2), (12, 2), (7 + sway, -16), (2 + sway, -9), (sway * 2, -26), (-3 + sway, -9), (-8 + sway, -16)])
    disc(img, SPIRIT, 0, 3, 14, 13)
    disc(img, PALE, 0, 6, 9, 8)
    for side in (-1, 1):
        disc(img, DARK, side * 4, 8, 2, width=1)
        disc(img, ICE, side * (18 - cast), 4 + cast, 5)
    if cast > 4:
        shape(img, PALE, [(-4, 18), (0, 30), (4, 18)], 1)
    return img


def knight(step=0, swing=0):
    img, d = blank()
    for side in (-1, 1):
        disc(img, DARK, side * 9, 2 + side * step, 6, 8)
    disc(img, IRON, 0, -2, 19, 13, 3)
    disc(img, IRON, 0, 1, 11, width=3)
    shape(img, ICE, [(-3, -6), (3, -6), (0, -20)], 1)
    disc(img, DARK, 0, 7, 7, 3, 1)
    # The shield before it, and the sword that turns about the right hand.
    shape(img, TRIM, [(-23, 8), (-3, 14), (-6, 22), (-20, 19)], 2)
    x, y = 21 - swing * 22, 8 + (1 - abs(swing)) * 8
    stick(d, DARK, (18, 0), (x, y + 4), 5)
    stick(d, PALE, (x, y + 4), (x + swing * 6, y + 26), 5)
    return img


def icicle(shake=0, fall=0):
    img, _ = blank()
    size = 1.0 + fall * 0.35
    for x, y, r in ((-9, 3, 8), (8, -5, 7), (3, 11, 6)):
        r *= size
        shape(img, ICE, [(x - r + shake, y), (x + shake, y - r), (x + r + shake, y), (x + shake, y + r)])
        disc(img, PALE, x + shake - 1, y - 1, r * 0.35, width=1)
    return img


def bear(step=0, head=0, paw=0):
    img, _ = blank()
    for side in (-1, 1):
        disc(img, SNOUT, side * 21, -20 + side * step, 10, 12)
        disc(img, SNOUT, side * (22 - paw), 16 - side * step + paw, 11, 12)
    disc(img, PELT, 0, -6, 27, 32, 3)
    disc(img, PELT, 0, -16, 16, 14)
    disc(img, PELT, 0, 27 + head, 16, 15, 3)
    for side in (-1, 1):
        disc(img, SNOUT, side * 13, 19 + head, 5)
        disc(img, DARK, side * 6, 30 + head, 2, width=1)
    disc(img, SNOUT, 0, 38 + head, 8, 7)
    disc(img, DARK, 0, 43 + head, 3, width=1)
    return img


def king(cast=0, swing=0, lean=0):
    img, d = blank()
    # A long cloak of rime, spikes about its hem.
    for k in range(-4, 5):
        shape(img, ICE, [(k * 9 - 5, -22), (k * 9 + 5, -22), (k * 11, -46 + abs(k) * 3)], 1)
    shape(img, COAT, [(-32, -30), (32, -30), (38, 8), (22, 22), (-22, 22), (-38, 8)], 3)
    disc(img, IRON, 0, -4, 27, 21, 3)
    for side in (-1, 1):
        shape(img, PALE, [(side * 18, -12), (side * 40, -20), (side * 30, 4)], 2)
    disc(img, PALE, 0, 10 + lean, 16, width=3)
    for k in (-2, -1, 0, 1, 2):
        shape(img, GLOW, [(k * 8 - 4, 2 + lean), (k * 8 + 4, 2 + lean), (k * 11, -20 + lean + abs(k) * 4)], 1)
    for side in (-1, 1):
        disc(img, DARK, side * 6, 16 + lean, 3, width=1)
        disc(img, SPIRIT, side * (30 - cast), 10 + cast, 8)
    # The lance, turned about the right hand.
    x, y = 36 - swing * 36, 34 - abs(swing) * 12
    stick(d, DARK, (30 - cast, -12), (x, y), 7)
    shape(img, GLOW, [(x - 7, y - 3), (x + swing * 8, y + 26), (x + 7, y - 3)], 2)
    return img


def main():
    write("frost_wolf", complete({"idle": (4, True, [wolf(head=h) for h in (0, 1, 2, 1)]), "walk": (12, True, [wolf(s) for s in (-4, 0, 4, 0)]),
                                  "attack": (12, False, [wolf(head=-3), wolf(head=-6), wolf(4, 3), wolf(-4, 5), wolf(3, 2), wolf()]),
                                  "death": (10, False, dying(wolf(head=5)))}), directions=1, rotate=True)
    write("snow_spirit", complete({"idle": (5, True, [spirit(s) for s in (-3, 0, 3, 0)]), "walk": (8, True, [spirit(s) for s in (-4, 0, 4, 0)]),
                                   "attack": (10, False, [spirit(0, 2), spirit(2, 6), spirit(-2, 9), spirit(0, 11), spirit(1, 6), spirit()]),
                                   "death": (10, False, dying(spirit(5)))}), directions=1, rotate=True)
    write("frozen_knight", complete({"idle": (3, True, [knight(s) for s in (0, 0, 1, 1)]), "walk": (7, True, [knight(s) for s in (-4, 0, 4, 0)]),
                                     "attack": (12, False, [knight(0, -.7), knight(0, -1), knight(0, 0), knight(0, 1), knight(0, .8), knight(0, .3)]),
                                     "death": (8, False, dying(knight(3, 1)))}), directions=1, rotate=True)
    write("icicle_trap", {"idle": (3, True, [icicle()]), "rise": (8, False, [icicle(s) for s in (0, -2, 2, -3, 3)]),
                          "attack": (12, False, [icicle(-2), icicle(2), icicle(-2), icicle(0, 1), icicle(0, 2), icicle(0, 2)]),
                          "death": (10, False, dying(icicle(0, 2)))}, directions=1, rotate=True)
    write("ice_king", {"idle": (3, True, [king(cast=c) for c in (0, 1, 2, 1)]),
                       "attack": (12, False, [king(4, -.5, -2), king(8, -1, -4), king(10, 0, 2), king(6, 1, 6), king(3, .7, 3), king(0, .2)]),
                       "death": (8, False, dying(king(swing=1, lean=8)))}, directions=1, rotate=True)
    write("white_bear", complete({"idle": (3, True, [bear(head=h) for h in (0, 1, 2, 1)]), "walk": (9, True, [bear(s) for s in (-5, 0, 5, 0)]),
                                  "attack": (12, False, [bear(head=-4), bear(head=-7, paw=4), bear(5, 3, 8), bear(-5, 4, 12), bear(3, 2, 6), bear()]),
                                  "death": (8, False, dying(bear(head=6)))}), directions=1, rotate=True)


if __name__ == "__main__":
    main()
