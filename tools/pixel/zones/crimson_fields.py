"""The fields and orchards of Crimson Ford: the village road comes in from the east, a bridge
crosses the creek to the ruined farm, and the orchard lies to the north. A knot of roots by the
creek makes a second way over."""

from painted import box, line, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_CRIMSON_FIELDS"
PAINTED = True
RETREAT = "crimson_ford"
MUSIC = "fields"
BIRDS = True

BLOCKED = (
    # Stone walls and fences.
    line([(290, -10), (300, 30), (320, 70), (350, 130), (375, 172), (400, 200), (435, 240), (472, 280)])
    + line([(375, 172), (310, 210), (240, 243)]) + line([(0, 295), (95, 298), (150, 280), (185, 262)])
    + line([(510, 303), (543, 345), (575, 372), (597, 378), (645, 396)])
    + line([(145, 352), (295, 352)]) + line([(367, 354), (485, 354)]) + line([(148, 352), (149, 468)])
    + line([(149, 522), (149, 638)]) + line([(150, 630), (285, 634)]) + line([(485, 354), (482, 445)])
    + line([(483, 535), (482, 596), (398, 598)]) + line([(0, 390), (95, 388)])
    + line([(1084, -10), (1094, 65), (1072, 130), (1056, 165)]) + line([(1037, 195), (1022, 250), (1018, 262)])
    + line([(1018, 262), (1028, 296), (1055, 325), (1097, 340), (1154, 326)]) + line([(1210, 318), (1265, 307), (1354, 298)])
    + line([(807, 528), (842, 513), (897, 493), (932, 498), (962, 528), (977, 593)])
    + line([(1159, 430), (1112, 443), (1082, 468), (1067, 508), (1072, 548), (1084, 588)])
    + line([(1209, 425), (1272, 410), (1354, 403)]) + line([(1087, 588), (1102, 633), (1117, 688), (1132, 766)])
    + line([(989, 638), (1007, 688), (1022, 766)]) + line([(672, 588), (712, 568), (750, 550)])
) + [
    # What is left of the farmhouse.
    # The roofed room, whose doorway on the east only Echo Sight finds.
    box(202, 405, 216, 552), box(202, 405, 300, 418), box(202, 540, 300, 552), box(290, 405, 300, 440), box(290, 520, 300, 552),
    box(372, 410, 428, 470), box(372, 500, 428, 552), box(298, 408, 330, 418), box(288, 542, 328, 552),
    # Carts, bales, barrels and bushes.
    oval(324, 237, 24, 18), oval(380, 198, 14), oval(397, 224, 18), oval(422, 250, 18), oval(95, 578, 26, 22),
    box(168, 660, 240, 710), box(545, 488, 590, 528), oval(952, 500, 30, 20), box(880, 536, 934, 585),
    box(1208, 122, 1262, 170), oval(762, 398, 24, 20), oval(717, 528, 18), oval(445, 723, 24, 20),
]
# The creek, open at the bridge and narrowed to nothing where the roots can span it.
WATER = [
    [(857, -10), (912, -10), (897, 50), (872, 100), (867, 150), (878, 174), (829, 174), (822, 150), (827, 100), (842, 45)],
    [(839, 205), (890, 205), (897, 250), (872, 280), (837, 320), (797, 350), (757, 378), (735, 405), (725, 450), (648, 428),
     (660, 410), (672, 378), (702, 350), (747, 320), (802, 290), (842, 250), (847, 205)],
    [(645, 468), (718, 486), (690, 505), (672, 513), (610, 568), (590, 618), (550, 648), (500, 673), (450, 688), (410, 703),
     (380, 728), (350, 766), (250, 766), (280, 723), (320, 703), (350, 668), (390, 648), (450, 633), (500, 608),
     (550, 578), (590, 528), (650, 488)],
]
CROWNS = [(x, y, 30, 28) for x, y in (
    # The orchard.
    (375, 50), (430, 15), (530, 20), (640, 20), (478, 65), (585, 70), (423, 110), (528, 118), (632, 125), (470, 168),
    (580, 168), (525, 212), (632, 218), (580, 265), (630, 320), (740, 30), (695, 75), (795, 78), (742, 125), (692, 172),
    (790, 180), (742, 230), (692, 270))] + [
    (932, 108, 50, 45), (882, 320, 45, 40), (972, 30, 28, 28), (1292, 30, 60, 55), (1172, 20, 50, 40), (1322, 200, 45, 55),
    (867, 723, 55, 45), (757, 738, 45, 35), (20, 593, 35, 45), (55, 718, 55, 40),
]
# Nature's Grasp grows a bridge over the creek here, in metres: x, y, width, height.
ROOTS = [(34, 7.25, 3.2, 1.3)]
# The doorway, in metres, and the roof over the room behind it, in picture pixels.
ECHOES = [(11.9, 18.3, 0.8, 3.4)]
ROOFS = [(202, 405, 300, 552)]
HEALED_BY = "defeated_scarecrow_king"
HEAL_ART = "sprout"
# Where new shoots come up once the region heals: the stubble and the bare verges.
BLOOMS = [(1180, 130, 60), (1180, 240, 45), (850, 620, 70), (760, 690, 50), (940, 660, 45), (60, 470, 45),
          (60, 560, 35), (340, 680, 40), (560, 330, 22), (1000, 420, 30), (700, 560, 35), (380, 300, 30)]

# Crows in flocks over the stubble, strawmen among plain scarecrows, pumpkins about the farm and
# the orchard, reapers in the standing wheat, and the bull in the south-eastern field.
THINGS = {
    "S": [(53, 15)],
    "a": [(48, 4), (51, 6), (47, 7), (33, 27), (36, 28), (31, 29), (6, 5), (9, 7)],
    "q": [(30, 26), (39, 28), (4, 8), (50, 24)], "o": [(34, 24), (42, 26), (28, 29), (10, 3), (53, 21), (47, 26)],
    "y": [(16, 18), (9, 24), (14, 25), (21, 9), (28, 11)],
    "z": [(11, 9), (4, 20), (44, 22)], "J": [(48, 28)],
    # Verses of the melody in three far corners; Nell's ribbon at the farm.
    "6": [(3, 6), (26, 28), (49, 9)], "7": [(14, 16)],
    "C": [(38, 12), (19, 18), (10, 19)], "j": [(52, 28), (10, 21)], "i": [(14, 25)],
}
FINDS = {(38, 12): "orchard_chest", (19, 18): "farm_chest", (10, 19): "cellar_chest", (10, 21): "page_ada", (52, 28): "page_fields", (14, 25): "inscription_farm"}
# The road north, over the top of the picture, opens once the Scarecrow King is at rest.
EXITS = (
    ((54.8, 14, 1.2, 2.5), "crimson_ford", (2.6, 8.6), ""),
    ((41.5, 0, 2.8, 1.2), "frosthaven", (28.2, 28.0), "", "defeated_scarecrow_king"),
)
