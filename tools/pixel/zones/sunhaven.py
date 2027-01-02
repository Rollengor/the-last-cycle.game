"""Sunhaven on its painted map: flat-roofed houses round the great sundial where the roads meet,
the smithy in the south-west. The road west leads back to Frosthaven, north to the sunken gardens,
east to the Sun Court,
and south, once the Colossus rests, to the Last Refuge."""

from painted import box, line, oval, sun_corners

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_SUNHAVEN"
PAINTED = True
WAYSTONE = (21, 19)
MUSIC = "sun"
HEALED_BY = "defeated_solar_colossus"
HEAL_ART = "sprout"
RAIN = True
BLOOMS = [(300, 440, 40), (480, 120, 35), (880, 300, 35), (1220, 360, 40), (100, 440, 35), (640, 640, 30), (840, 400, 30)]

BLOCKED = (
    sun_corners()
    # The two north-western houses, with their stairs, awnings and jars.
    + [box(235, 192, 400, 325), box(261, 161, 352, 192), box(256, 322, 318, 348), box(400, 220, 452, 295), box(408, 292, 434, 326),
       box(445, 56, 585, 182), box(424, 80, 445, 128), box(586, 92, 620, 152), box(517, 165, 574, 210), box(578, 155, 610, 200)]
    # The two north-eastern houses and the cart between them.
    + [box(761, 52, 910, 182), box(910, 72, 940, 182), box(726, 90, 761, 150), box(738, 168, 792, 204), box(834, 161, 905, 210),
       [(977, 112), (1002, 95), (1050, 122), (1072, 158), (1030, 156), (985, 140)],
       box(952, 190, 1110, 315), box(992, 178, 1037, 200), box(908, 225, 955, 295), box(930, 290, 977, 333),
       box(1037, 310, 1087, 336), box(1104, 288, 1128, 322)]
    # The smithy: its house, the walls of the yard and what stands in it.
    + [box(211, 467, 320, 620), box(204, 539, 241, 585), box(247, 447, 292, 468), box(320, 474, 455, 489), box(442, 474, 456, 540),
       box(456, 478, 478, 530), box(324, 492, 356, 523), box(376, 492, 430, 517), box(320, 537, 347, 594), oval(383, 568, 10, 20),
       box(240, 625, 320, 668), box(288, 618, 303, 700), box(289, 686, 445, 702), box(305, 655, 345, 688), box(387, 663, 434, 686),
       box(420, 598, 443, 652), box(442, 578, 456, 596), box(334, 435, 405, 468)]
    # The house beside the smithy and the one below the well.
    + [box(442, 593, 583, 706), box(511, 555, 578, 593), box(582, 578, 616, 698),
       box(762, 598, 930, 713), box(771, 568, 901, 598), box(724, 588, 762, 716), box(932, 650, 955, 703)]
    # The well, the south-eastern house and its cart.
    + [oval(890, 509, 46, 44), box(994, 455, 1135, 578), box(1003, 424, 1115, 456), box(966, 470, 996, 527), box(973, 438, 1000, 468),
       box(972, 543, 992, 566), box(1017, 573, 1116, 608), [(962, 660), (985, 632), (1030, 615), (1042, 650), (1000, 675)]]
    # The trunks of the palms and the thorn trees.
    + [oval(126, 298, 10), oval(362, 145, 10), oval(80, 548, 12), oval(111, 540, 10), oval(1145, 172, 12), oval(1187, 305, 10),
       oval(1220, 525, 10)]
    # The stone benches round the sundial, and its needle.
    + line([(564, 308), (602, 272)], 9) + line([(742, 272), (780, 308)], 9) + line([(564, 450), (600, 484)], 9)
    + line([(742, 484), (780, 450)], 9) + [oval(678, 372, 14)]
)

# The forge: centre and reach of the light.
LIGHTS = [(333, 565, 55)]

# Samira by the sundial, Idris in the smithy yard, Nura by the well, Yusuf under the north-western
# palm, Zaid by the north road.
THINGS = {
    "S": [(28, 19)],
    "(": [(31, 13)], ")": [(15, 24)], "<": [(35, 21)], ">": [(9, 13)], "{": [(25, 8)],
    "j": [(46, 9)],
}
FINDS = {(46, 9): "page_sunhaven"}
# The whole town is safe.
SAFE = (0, 0, 56, 31)
EXITS = (
    ((26.4, 29.8, 3.4, 1.2), "last_refuge", (28.1, 2.8), "", "defeated_solar_colossus"),
    ((0, 15.0, 1.2, 2.4), "frosthaven", (53.0, 16.4), ""),
    ((26.6, 0, 3.0, 1.2), "sun_gardens", (28.4, 28.0), ""),
    ((54.8, 15.0, 1.2, 2.4), "sun_court", (3.0, 16.4), "the_unsetting_sun"),
)
