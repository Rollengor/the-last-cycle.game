"""Stand-ins for the enemies of the Ashlands, until their models are made at the end. Each is one drawing
facing down, which the game turns. One sprite pixel is one world pixel."""

from math import cos, sin, tau

from autumn import blank, complete, disc, dying, shape, stick
from characters import write
from sun import save_world

ASH, CHAR, DARK = (128, 118, 112), (74, 62, 60), (34, 26, 28)
EMBER, FLAME, HOT = (226, 92, 30), (250, 160, 40), (255, 236, 170)
GLASS, EDGE = (62, 50, 78), (128, 108, 160)
DRAKE, BELLY = (140, 52, 36), (210, 120, 50)


def hound(step=0, head=0, paw=0):
    img, d = blank()
    stick(d, CHAR, (0, -14), (-6 + step, -30), 5)
    for side in (-1, 1):
        disc(img, CHAR, side * 9, -9 + side * step, 5, 6)
        disc(img, CHAR, side * (9 + paw // 2), 8 - side * step + paw, 5, 6)
    disc(img, ASH, 0, -2, 9, 16)
    for y in (-10, -3, 4):
        disc(img, EMBER, 0, y, 2, width=1)
    disc(img, ASH, 0, 16 + head, 8, 9)
    disc(img, CHAR, 0, 24 + head, 4, 5)
    for side in (-1, 1):
        shape(img, CHAR, [(side * 4, 10 + head), (side * 11, 5 + head), (side * 8, 16 + head)], 1)
        disc(img, FLAME, side * 3, 18 + head, 1.5, width=1)
    return img


def spirit(sway=0, glow=0):
    img, _ = blank()
    shape(img, EMBER, [(-10, 0), (10, 0), (3 + sway, -18), (sway * 2, -28), (-4 + sway, -14)])
    disc(img, EMBER, 0, 0, 13)
    disc(img, FLAME, sway // 2, 2, 8 + glow // 3, width=1)
    disc(img, HOT, 0, 4, 3 + glow, width=1)
    for side in (-1, 1):
        disc(img, CHAR, side * 17, -2 + side * sway, 4)
        disc(img, DARK, side * 4, 7, 1.5, width=1)
    return img


def husk(step=0, arm=0):
    img, d = blank()
    for side in (-1, 1):
        stick(d, CHAR, (side * 10, -4), (side * 22, 8 + side * step + arm), 6)
        disc(img, DARK, side * 22, 10 + side * step + arm, 6)
    disc(img, CHAR, 0, -4, 16, 15, 3)
    for a, b in (((-9, -10), (-2, -4)), ((-2, -4), (6, -9)), ((-2, -4), (0, 5))):
        stick(d, EMBER, a, b, 2)
    disc(img, ASH, 0, 10, 9, 8)
    for side in (-1, 1):
        disc(img, FLAME, side * 3, 13, 1.5, width=1)
    return img


def guard(step=0, arm=0, lean=0):
    img, d = blank()
    for side in (-1, 1):
        disc(img, DARK, side * 11, -14 + side * step, 7, 8)
        shape(img, GLASS, [(side * 12, -12), (side * 30, -6), (side * 26, 8), (side * 14, 4)], 3)
    disc(img, GLASS, 0, -2, 17, 14, 3)
    disc(img, EDGE, 0, 6 + lean, 9, 8)
    disc(img, DARK, 0, 9 + lean, 5, 3, width=1)
    # The blade in the right hand and the slab of a shield before it.
    stick(d, EDGE, (24, 0), (24 - arm, 28 + arm // 2), 5)
    shape(img, GLASS, [(-26, 12), (-4, 16 + lean), (-6, 24 + lean), (-27, 20)], 3)
    return img


def drake(step=0, head=0, glow=0):
    img, d = blank()
    stick(d, DRAKE, (0, -26), (14 + step, -52), 9)
    for side in (-1, 1):
        for y, s in ((-20, step), (10, -step)):
            stick(d, DRAKE, (side * 14, y), (side * 30, y + 6 + side * s), 8)
        shape(img, CHAR, [(side * 10, -16), (side * 34, -30), (side * 26, -6), (side * 30, 4), (side * 12, 2)], 2)
    disc(img, DRAKE, 0, -6, 18, 28, 3)
    for y in (-24, -14, -4, 6):
        shape(img, BELLY, [(-5, y), (5, y), (0, y - 10)], 1)
    disc(img, DRAKE, 0, 26 + head, 13, 14, 3)
    for side in (-1, 1):
        shape(img, DARK, [(side * 8, 20 + head), (side * 20, 10 + head), (side * 13, 27 + head)], 1)
        disc(img, HOT, side * 5, 31 + head, 2, width=1)
    if glow:
        disc(img, HOT, 0, 40 + head, 3 + glow, width=1)
    return img


def aurex(flare=0, arm=0, turn=0):
    img, d = blank()
    for k in range(10):
        a = tau * k / 10 + turn
        shape(img, FLAME, [(cos(a - 0.25) * 26, sin(a - 0.25) * 26), (cos(a) * (42 + flare), sin(a) * (42 + flare)),
                           (cos(a + 0.25) * 26, sin(a + 0.25) * 26)], 1)
    disc(img, EMBER, 0, 0, 30, 28, 3)
    for side in (-1, 1):
        stick(d, CHAR, (side * 18, -2), (side * (34 - arm // 2), 14 + arm), 9)
        disc(img, HOT, side * (34 - arm // 2), 16 + arm, 7)
    disc(img, CHAR, 0, -4, 18, 17, 3)
    disc(img, FLAME, 0, 2, 11 + flare // 2)
    disc(img, HOT, 0, 4, 6 + flare // 2, width=1)
    for side in (-1, 1):
        shape(img, HOT, [(side * 8, -16), (side * 18, -34), (side * 3, -20)], 1)
        disc(img, DARK, side * 5, 9, 2.5, width=1)
    return img


def ember_shot():
    from PIL import Image
    from hero import part
    img = Image.new("RGBA", (20, 20))
    part(img, EMBER, [("e", [2, 2, 17, 17])])
    part(img, HOT, [("e", [6, 6, 13, 13])], 1)
    save_world("ember_shot", img)


def lying():
    """A living splinter of the Tree and Ilva's lantern."""
    from PIL import Image
    from hero import part
    img = Image.new("RGBA", (32, 32))
    part(img, (150, 104, 56), [("p", [(8, 27), (13, 12), (19, 4), (22, 8), (18, 18), (14, 28)])])
    part(img, (252, 208, 90), [("p", [(14, 20), (18, 9), (19, 12), (16, 21)])], 0)
    part(img, (118, 190, 86), [("e", [19, 12, 27, 18])], 1)
    save_world("splinter", img)
    img = Image.new("RGBA", (32, 32))
    part(img, (90, 74, 60), [("p", [(13, 3), (19, 3), (21, 8), (11, 8)])])
    part(img, (255, 214, 110), [("p", [(10, 8), (22, 8), (24, 24), (8, 24)])])
    part(img, (255, 244, 200), [("e", [13, 12, 19, 21])], 0)
    part(img, (90, 74, 60), [("p", [(7, 24), (25, 24), (23, 29), (9, 29)])])
    save_world("lantern", img)


def main():
    lying()
    ember_shot()
    write("aurex", {"idle": (5, True, [aurex(f, turn=t * 0.16) for t, f in enumerate((0, 2, 4, 2))]),
                    "attack": (12, False, [aurex(-2, -6), aurex(3, -12), aurex(8, 8), aurex(10, 14), aurex(5, 6), aurex(0, 0)]),
                    "death": (8, False, dying(aurex(2, 8)))}, directions=1, rotate=True)
    write("ash_hound", complete({"idle": (4, True, [hound(head=h) for h in (0, 1, 2, 1)]),
                                 "walk": (13, True, [hound(s) for s in (-5, 0, 5, 0)]),
                                 "attack": (12, False, [hound(head=-3), hound(head=-6), hound(4, 3, 6), hound(-4, 5, 11),
                                                        hound(3, 2, 7), hound()]),
                                 "death": (10, False, dying(hound(head=5)))}), directions=1, rotate=True)
    write("ember_spirit", complete({"idle": (8, True, [spirit(s) for s in (-3, 0, 3, 0)]),
                                    "walk": (9, True, [spirit(s) for s in (-4, 0, 4, 0)]),
                                    "attack": (10, False, [spirit(0, 2), spirit(0, 5), spirit(0, 8), spirit(2, 9), spirit(-2, 3),
                                                           spirit()]),
                                    "death": (10, False, dying(spirit(5)))}), directions=1, rotate=True)
    write("cinder_husk", complete({"idle": (3, True, [husk(s) for s in (0, 1, 2, 1)]),
                                   "walk": (7, True, [husk(s) for s in (-5, 0, 5, 0)]),
                                   "attack": (10, False, [husk(arm=-6), husk(arm=-12), husk(arm=8), husk(arm=16), husk(arm=8),
                                                          husk()]),
                                   "death": (10, False, dying(husk(arm=10)))}), directions=1, rotate=True)
    write("obsidian_guard", complete({"idle": (3, True, [guard(lean=s) for s in (0, 1, 1, 0)]),
                                      "walk": (7, True, [guard(s) for s in (-4, 0, 4, 0)]),
                                      "attack": (10, False, [guard(arm=-10, lean=-2), guard(arm=-16, lean=-4), guard(arm=20, lean=5),
                                                             guard(arm=40, lean=7), guard(arm=30, lean=3), guard()]),
                                      "death": (9, False, dying(guard(lean=6)))}), directions=1, rotate=True)
    write("cinder_drake", complete({"idle": (3, True, [drake(head=h) for h in (0, 1, 2, 1)]),
                                    "walk": (9, True, [drake(s) for s in (-5, 0, 5, 0)]),
                                    "attack": (12, False, [drake(head=-4, glow=2), drake(head=-6, glow=5), drake(4, 4, 8),
                                                           drake(-4, 6, 6), drake(3, 3, 3), drake()]),
                                    "death": (8, False, dying(drake(head=6)))}), directions=1, rotate=True)


if __name__ == "__main__":
    main()
