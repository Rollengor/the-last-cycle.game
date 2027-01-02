"""Stand-ins for the enemies of Emeraldlands, until their models are made at the end. Each is one
drawing facing down, which the game turns. One sprite pixel is one world pixel."""

from autumn import blank, complete, disc, dying, shape, stick
from characters import write

HIDE, SPOT, EYE, DARK = (150, 104, 62), (82, 52, 34), (120, 230, 140), (36, 26, 20)
LEAF, PETAL, SEED, HOT = (74, 128, 58), (240, 190, 36), (104, 66, 30), (255, 246, 190)
BRONZE, VERDIGRIS, HORN = (150, 100, 44), (64, 132, 112), (96, 70, 40)
ROBE, SASH, GOLD = (232, 226, 206), (44, 112, 148), (250, 204, 60)
LION, MANE, TIP = (216, 156, 58), (156, 84, 30), (255, 206, 92)


def panther(step=0, head=0, paw=0):
    img, d = blank()
    stick(d, HIDE, (0, -16), (10 + step, -34), 5)
    for side in (-1, 1):
        disc(img, SPOT, side * 10, -9 + side * step, 5, 7)
        disc(img, SPOT, side * (10 + paw // 2), 9 - side * step + paw, 5, 7)
    disc(img, HIDE, 0, -2, 9, 18)
    for x, y in ((-3, -10), (4, -4), (-4, 4), (3, -15)):
        disc(img, SPOT, x, y, 2, width=1)
    disc(img, HIDE, 0, 18 + head, 8, 8)
    for side in (-1, 1):
        shape(img, SPOT, [(side * 3, 12 + head), (side * 9, 9 + head), (side * 8, 17 + head)], 1)
        disc(img, EYE, side * 3, 21 + head, 1.5, width=1)
    return img


def sunflower(sway=0, glow=0):
    img, _ = blank()
    for side in (-1, 1):
        shape(img, LEAF, [(side * 6, -4), (side * 24, -14 + sway), (side * 20, 2 + sway)])
    shape(img, LEAF, [(-6, -8), (6, -8), (sway, -24)])
    for k in range(10):
        from math import cos, sin, tau
        a = tau * k / 10 + sway * 0.04
        disc(img, PETAL, round(cos(a) * 14), round(sin(a) * 14), 6, width=1)
    disc(img, SEED, 0, 0, 11)
    if glow:
        disc(img, HOT, 0, 4, 3 + glow, width=1)
    return img


def scarab(step=0, lean=0):
    img, d = blank()
    for side in (-1, 1):
        for k, y in enumerate((-12, 0, 12)):
            stick(d, DARK, (side * 14, y), (side * 25, y + (step if (k + side) % 2 else -step)), 3)
    disc(img, BRONZE, 0, -4, 18, 20, 3)
    stick(d, VERDIGRIS, (0, -22), (0, 10), 3)
    disc(img, VERDIGRIS, 0, 14 + lean, 16, 8, 3)
    disc(img, HORN, 0, 22 + lean, 7, 6)
    for side in (-1, 1):
        shape(img, HORN, [(side * 4, 24 + lean), (side * 13, 34 + lean), (side * 2, 29 + lean)], 1)
    return img


def bearer(sway=0, raise_=0):
    img, d = blank()
    shape(img, ROBE, [(-13, 8), (13, 8), (10 + sway, -20), (-10 + sway, -20)])
    shape(img, SASH, [(-3, 6), (3, 6), (2 + sway, -18), (-2 + sway, -18)], 1)
    disc(img, ROBE, 0, 3, 15, 10)
    disc(img, SASH, 0, 5, 8, 8)
    stick(d, DARK, (17, -2), (17, 16 + raise_), 4)
    disc(img, GOLD, 17, 20 + raise_, 7)
    disc(img, HOT, 17, 20 + raise_, 3, width=1)
    return img


def lion(step=0, head=0, paw=0):
    img, d = blank()
    stick(d, LION, (0, -30), (-16 - step, -50), 7)
    disc(img, MANE, -16 - step, -50, 7)
    for side in (-1, 1):
        disc(img, MANE, side * 20, -20 + side * step, 9, 11)
        disc(img, LION, side * (21 - paw), 14 - side * step + paw, 11, 12)
    disc(img, LION, 0, -8, 22, 30, 3)
    for k in range(12):
        from math import cos, sin, tau
        a = tau * k / 12
        disc(img, MANE, round(cos(a) * 20), round(22 + head + sin(a) * 18), 9, width=1)
    disc(img, TIP, 0, 22 + head, 20, 18)
    disc(img, LION, 0, 27 + head, 13, 12)
    for side in (-1, 1):
        disc(img, DARK, side * 5, 30 + head, 2, width=1)
    disc(img, DARK, 0, 37 + head, 4, 3, width=1)
    return img


def main():
    write("sand_panther", complete({"idle": (4, True, [panther(head=h) for h in (0, 1, 2, 1)]),
                                    "walk": (12, True, [panther(s) for s in (-5, 0, 5, 0)]),
                                    "attack": (12, False, [panther(head=-3), panther(head=-6), panther(4, 3, 6), panther(-4, 5, 12),
                                                           panther(3, 2, 8), panther()]),
                                    "death": (10, False, dying(panther(head=5)))}), directions=1, rotate=True)
    still = [sunflower(s) for s in (-2, 0, 2, 0)]
    write("sunflower", complete({"idle": (4, True, still), "walk": (4, True, still),
                                 "attack": (10, False, [sunflower(0, 2), sunflower(0, 6), sunflower(0, 9), sunflower(1, 11),
                                                        sunflower(-1, 4), sunflower()]),
                                 "death": (10, False, dying(sunflower(4)))}), directions=1, rotate=True)
    write("bronze_scarab", complete({"idle": (3, True, [scarab(s) for s in (0, 0, 1, 1)]),
                                     "walk": (10, True, [scarab(s) for s in (-4, 0, 4, 0)]),
                                     "attack": (12, False, [scarab(lean=-4), scarab(lean=-6), scarab(5, 5), scarab(-5, 6), scarab(2, 2),
                                                            scarab()]),
                                     "death": (10, False, dying(scarab(6)))}), directions=1, rotate=True)
    write("light_bearer", complete({"idle": (3, True, [bearer(s) for s in (-1, 0, 1, 0)]),
                                    "walk": (8, True, [bearer(s) for s in (-3, 0, 3, 0)]),
                                    "attack": (10, False, [bearer(0, -4), bearer(0, -8), bearer(0, 6), bearer(0, 10), bearer(0, 4),
                                                           bearer()]),
                                    "death": (10, False, dying(bearer(5)))}), directions=1, rotate=True)
    write("golden_lion", complete({"idle": (3, True, [lion(head=h) for h in (0, 1, 2, 1)]),
                                   "walk": (9, True, [lion(s) for s in (-5, 0, 5, 0)]),
                                   "attack": (12, False, [lion(head=-4), lion(head=-7, paw=4), lion(5, 3, 8), lion(-5, 4, 12),
                                                          lion(3, 2, 6), lion()]),
                                   "death": (8, False, dying(lion(head=6)))}), directions=1, rotate=True)


if __name__ == "__main__":
    main()
