"""The sunken gardens north of Sunhaven: broken terraces and canals about the old observatory. The
canals are crossed at three bridges; the strip between the two eastern arms has none."""

from painted import box, line, oval, sun_corners

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_SUN_GARDENS"
PAINTED = True
MUSIC = "gardens"
RETREAT = "sunhaven"
HEALED_BY = "defeated_solar_colossus"
HEAL_ART = "sprout"
RAIN = True
BLOOMS = [(300, 260, 40), (760, 130, 35), (880, 300, 40), (420, 590, 40), (880, 560, 35), (1100, 380, 45), (1240, 460, 40),
          (120, 200, 35), (760, 420, 30)]


def wall(*points):
    return line(list(points), 8)


def canal(*points):
    return line(list(points), 17)


BLOCKED = (
    sun_corners()
    # The ring of the observatory, open at the top, at the bottom and by the steps in the south-east.
    + wall((405, 95), (435, 66), (505, 66)) + wall((540, 64), (577, 63), (630, 90))
    + wall((375, 132), (350, 155), (332, 190), (325, 232)) + wall((322, 275), (332, 320), (352, 355), (378, 380))
    + wall((378, 380), (410, 414), (442, 434), (480, 445)) + wall((545, 444), (570, 433))
    + wall((652, 398), (690, 355), (712, 300), (716, 268)) + wall((716, 232), (708, 190), (690, 160), (668, 128))
    # Its pillars, and the dial in the middle.
    + [oval(x, y, 18) for x, y in ((462, 92), (572, 92), (362, 190), (676, 190), (360, 312), (678, 312), (465, 405), (573, 405))]
    + [oval(520, 250, 30)]
    # The terraces west of it.
    + wall((250, 225), (227, 252), (226, 300), (240, 340), (262, 380), (266, 424), (290, 453), (322, 474))
    + wall((345, 493), (380, 523), (425, 543), (503, 543)) + wall((552, 540), (625, 532), (665, 510))
    # The terraces east of it. The walls stop short of the upper bridge, which runs along one, and
    # of the northern edge, which is the only way to the eastern sand.
    + wall((800, 52), (848, 70), (882, 100), (908, 142), (922, 186), (932, 235))
    + wall((932, 270), (942, 320), (944, 380), (930, 410), (906, 452), (872, 478), (842, 503), (808, 528))
    + wall((942, 55), (977, 80), (998, 130), (1008, 190), (1012, 235))
    + wall((787, 115), (817, 150), (834, 190), (835, 200)) + wall((837, 300), (836, 360), (803, 388), (782, 418), (757, 453))
    # The trunks of the palms and the thorn trees, and the cart.
    + [oval(126, 298, 10), oval(362, 145, 10), oval(80, 548, 12), oval(111, 540, 10), oval(1145, 172, 12), oval(1187, 305, 10),
       oval(1220, 525, 10), oval(950, 138, 10), oval(892, 395, 10),
       [(962, 660), (985, 632), (1030, 615), (1042, 650), (1000, 675)]]
)

# Shots fly over the canals. Each gap between two stretches is a bridge.
WATER = (
    # The western canal, from the edge of the map to beside the road, and the one that crosses it
    # from the observatory.
    canal((-10, 377), (75, 385), (165, 408), (192, 453), (200, 493), (222, 528))
    + canal((292, 580), (322, 604), (362, 630), (410, 645), (450, 650), (550, 641), (610, 641))
    + canal((404, 378), (330, 476), (292, 521)) + canal((228, 592), (210, 614))
    # The upper canal, out of the observatory.
    + canal((662, 251), (798, 251)) + canal((874, 251), (1035, 251))
    # Its western arm, down to beside the road.
    + canal((1028, 250), (1037, 310), (1060, 365), (1058, 418), (1043, 458), (1020, 496))
    + canal((945, 578), (908, 602), (862, 624), (812, 640), (745, 645))
    # Its eastern arm, the arm out to the edge, and the loop that closes the strip between them.
    + canal((1035, 250), (1092, 252), (1117, 280), (1132, 320), (1167, 362), (1212, 377), (1244, 378))
    + canal((1320, 379), (1364, 380))
    # It is parted where the sunken bridge lies.
    + canal((1172, 375), (1150, 428))
    + canal((1137, 512), (1132, 528), (1112, 556), (1097, 573), (1052, 584), (1030, 575))
    + canal((1020, 496), (1045, 535), (1032, 575))
)

# A light bearer in the observatory, among the terraces and in the south-east, each with others to
# shield; panthers on the open sand, sunflowers where a line of sight is long, and the lion alone
# in the south-west.
THINGS = {
    "S": [(28, 27)],
    "$": [(5, 9), (9, 6), (49, 8), (52, 12), (45, 26), (50, 27)],
    "%": [(33, 7), (37, 8), (35, 17), (14, 16)],
    "*": [(18, 10), (24, 10), (22, 19), (9, 16), (26, 21)],
    "-": [(21, 8), (35, 5), (48, 25)],
    ":": [(9, 28)],
    # Idris's wheels on the terraces, the engine's drawing under the dial, Zaid's glass.
    "}": [(33, 20), (14, 20), (50, 14)], "]": [(23, 13)], "[": [(12, 5), (38, 25), (53, 24)],
    "C": [(40, 4), (52, 27), (3, 6), (45, 15), (18, 13)], "j": [(38, 13), (17, 5), (45, 20)], "i": [(25, 8), (5, 4)],
}
FINDS = {(40, 4): "terrace_chest", (52, 27): "canal_chest", (3, 6): "grave_chest", (38, 13): "page_gardens",
         (17, 5): "page_observatory", (45, 15): "pocket_chest", (18, 13): "vault_chest", (45, 20): "page_pocket", (25, 8): "inscription_orrery", (5, 4): "inscription_oren"}
# A second bridge, copied from the one on the upper canal, over the arm that runs to the edge. Without
# it the sand to the north-east is reached only by a strip behind the terraces that nobody sees.
COPIES = (((815, 230, 857, 272), (1261, 358)),)
# Sunburst raises the bridge to the strip between the eastern arms, and moves the slab over the
# vault in the observatory.
SUNWAYS = [((48.9, 19.6), (46.4, 18.4, 2.6, 2.4), "bridge"), ((20.6, 12.9), (16.9, 11.8, 2.6, 2.4), "slab")]
EXITS = (((26.8, 29.8, 3.0, 1.2), "sunhaven", (28.1, 2.8), ""),)
