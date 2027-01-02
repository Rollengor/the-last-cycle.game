"""Frosthaven on its painted map: houses round the fire where four roads meet, the smithy in the
south-east. The road south leads back to the fields, west to the frozen lake, north to the King, and
east, once the winter is over, to Sunhaven."""

from painted import box, line, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_FROSTHAVEN"
PAINTED = True
WAYSTONE = (25, 25)
MUSIC = "frost"

BLOCKED = (
    # The north-western house and its pen.
    [box(455, 60, 582, 215), box(568, 95, 610, 158), box(425, 105, 456, 170), oval(420, 112, 12)]
    + line([(315, 90), (455, 90)]) + line([(315, 90), (315, 176)]) + line([(315, 176), (388, 176)]) + line([(418, 176), (455, 176)])
    # The western house, its barrels and cart.
    + [box(204, 192, 365, 328), box(305, 312, 345, 337), [(415, 280), (432, 290), (385, 355), (362, 348)], oval(430, 322, 22, 14),
       box(178, 228, 205, 295)]
    # The north-eastern house and the sledges beside it.
    + [box(762, 90, 915, 212), box(785, 65, 843, 92), box(912, 120, 935, 170), oval(972, 150, 18, 38), oval(1018, 165, 30, 24)]
    # The eastern house.
    + [box(962, 196, 1130, 372), box(1128, 268, 1160, 340), oval(976, 343, 14)]
    # The two southern houses, with their crates and the sledge between them.
    + [box(148, 444, 318, 595), box(316, 508, 336, 555), box(236, 595, 300, 625), box(254, 448, 300, 468),
       [(430, 435), (446, 446), (398, 515), (378, 500)],
       [(362, 585), (468, 480), (562, 562), (548, 600), (492, 695), (420, 650), (405, 672), (368, 632)], box(525, 580, 565, 620)]
    # The smithy: its roof, the walls of its yard and what stands in it.
    + [box(860, 440, 985, 565), box(985, 465, 1012, 535), box(830, 510, 862, 548), box(778, 548, 862, 562), box(778, 562, 790, 690),
       box(778, 678, 1000, 692), box(988, 562, 1000, 690), box(792, 562, 848, 582), oval(862, 620, 24, 12), box(932, 590, 988, 645),
       box(790, 628, 815, 678), box(826, 655, 882, 678), box(905, 662, 946, 678), oval(766, 658, 12), box(908, 692, 992, 718),
       box(828, 695, 892, 716)]
    # A sledge and sacks in the east.
    + [[(1076, 405), (1172, 422), (1165, 466), (1100, 450), (1066, 432)], box(1056, 456, 1134, 540)]
    # The fire and the logs round it.
    + [oval(672, 385, 48, 45)]
    + line([(592, 332), (642, 302)]) + line([(702, 302), (750, 332)]) + line([(580, 356), (581, 408)])
    + line([(762, 356), (763, 408)]) + line([(594, 433), (642, 464)]) + line([(702, 464), (750, 434)])
    # Fences.
    + line([(0, 328), (112, 328)]) + line([(0, 460), (112, 460)]) + line([(738, -10), (738, 108)])
    + line([(602, 650), (602, 766)]) + line([(740, 685), (740, 766)])
    # The rocks and woods in the four corners.
    + [[(-10, -10), (215, -10), (215, 55), (262, 80), (240, 125), (185, 140), (150, 165), (132, 210), (135, 245), (100, 258),
        (60, 278), (-10, 292)],
       [(1082, -10), (1354, -10), (1354, 275), (1290, 275), (1240, 240), (1205, 190), (1150, 150), (1100, 120), (1082, 60)],
       [(-10, 520), (50, 532), (100, 590), (92, 640), (150, 692), (230, 740), (250, 766), (-10, 766)],
       [(1354, 490), (1290, 505), (1260, 550), (1200, 575), (1150, 600), (1120, 640), (1062, 680), (1040, 720), (1048, 766),
        (1354, 766)],
       oval(245, 25, 42, 38), oval(975, 25, 50, 40), oval(385, 42, 42, 18), oval(1045, 75, 34, 28), oval(1180, 185, 30, 24), oval(1155, 130, 14),
       oval(65, 518, 28), oval(285, 696, 28), oval(292, 748, 30, 18), oval(1112, 645, 34, 30), oval(1192, 550, 22),
       oval(1235, 518, 15), oval(1284, 462, 30, 22)]
)

# Fires: centre and reach of the light.
LIGHTS = [(672, 385, 80), (958, 622, 55)]

# Ingrid by the fire, Torvald in his yard, Sigrun by the pen, Eirik on the west road, Liv by the
# north-eastern house.
HEALED_BY = "defeated_ice_king"
HEAL_ART = "sprout"
BLOOMS = [(300, 300, 40), (480, 420, 35), (820, 380, 40), (640, 560, 30), (950, 300, 40), (420, 640, 35)]

THINGS = {
    "S": [(28, 27)],
    "8": [(31, 19)], "9": [(31, 25)], "0": [(19, 10)], "@": [(11, 15)], "&": [(37, 12)],
    "j": [(46, 16)],
}
FINDS = {(46, 16): "page_frosthaven"}
# The whole town is safe.
SAFE = (0, 0, 56, 31)
EXITS = (
    ((26.5, 29.8, 3.5, 1.2), "crimson_fields", (43.0, 2.8), ""),
    ((0, 15.9, 1.2, 2.2), "frozen_lake", (53.0, 15.8), ""),
    ((26.5, 0, 3.5, 1.2), "ice_ring", (23.3, 28.0), ""),
    ((54.8, 15.0, 1.2, 2.4), "sunhaven", (3.0, 16.2), "", "defeated_ice_king"),
)
