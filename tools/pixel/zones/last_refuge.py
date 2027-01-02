"""The Last Refuge on its painted map: what is left of the living, round one fire in the ash. The road
north leads back to Sunhaven, the road east out into the wastes; the other two go nowhere."""

from painted import box, line, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_LAST_REFUGE"
PAINTED = True
WAYSTONE = (23.5, 21)
MUSIC = "refuge"
# The picture reads as snow: warmer and darker, it is ash, and ash still falls.
TINT = (0.88, 0.81, 0.74)
ASH = True
# If the year is let turn, the ash stops and the rain comes.
HEALED_BY = "ending_dawn"
HEAL_ART = "sprout"
RAIN = True
BLOOMS = [(420, 120, 40), (960, 120, 35), (1180, 360, 40), (140, 390, 35), (640, 620, 35), (880, 690, 30)]

BLOCKED = (
    # The cliffs in the four corners.
    [[(-10, -10), (250, -10), (230, 40), (200, 50), (255, 95), (262, 118), (230, 128), (195, 125), (160, 155), (130, 205),
      (100, 245), (45, 270), (45, 290), (-10, 295)],
     [(1040, -10), (1354, -10), (1354, 270), (1290, 275), (1240, 250), (1220, 215), (1210, 180), (1175, 135), (1140, 115),
      (1100, 105), (1060, 60), (1050, 20)],
     [(-10, 525), (50, 520), (85, 560), (100, 600), (105, 640), (130, 665), (170, 690), (190, 720), (210, 766), (-10, 766)],
     [(1354, 495), (1260, 530), (1200, 580), (1150, 600), (1140, 640), (1165, 650), (1230, 615), (1354, 600)],
     [(1354, 605), (1260, 620), (1230, 660), (1180, 690), (1120, 700), (1080, 730), (1060, 766), (1354, 766)]]
    # Low walls.
    + line([(-10, 328), (130, 328), (130, 238)], 9) + line([(-10, 455), (130, 455), (130, 545)], 9)
    + line([(738, -10), (738, 112)], 9) + line([(965, 68), (1045, 68), (1085, 130), (1135, 175)], 9)
    + line([(1147, 628), (1062, 683)], 9) + line([(1008, 766), (1008, 700), (1048, 688)], 9)
    + [oval(222, 103, 30), oval(255, 115, 13), oval(153, 190, 11), oval(40, 275, 22), oval(1180, 185, 28), oval(1155, 125, 12),
       oval(120, 630, 14), oval(205, 710, 18)]
    # The dead tree by the exile's house.
    + [oval(360, 125, 26)]
    # The north-western houses, their carts and barrels.
    + [box(202, 192, 368, 312), box(228, 305, 300, 335), box(308, 315, 348, 338), box(453, 62, 584, 212), box(578, 95, 610, 150),
       box(432, 106, 452, 145), oval(478, 230, 11), [(357, 345), (400, 280), (430, 292), (372, 358)], oval(440, 320, 20)]
    # The north-eastern house, the two carts, the great tent and its barrels.
    + [box(765, 91, 916, 210), box(785, 66, 842, 95), box(915, 120, 935, 182), oval(757, 183, 9),
       [(948, 186), (972, 118), (995, 122), (968, 190)], [(985, 192), (1005, 165), (1040, 135), (1052, 150), (1010, 195)],
       oval(1055, 282, 55, 62), box(1152, 255, 1215, 320), oval(985, 258, 10), oval(988, 320, 10)]
    # The fire and the logs round it.
    + [oval(672, 382, 48)]
    + line([(594, 336), (642, 301)], 8) + line([(703, 303), (750, 335)], 8) + line([(580, 357), (580, 410)], 8)
    + line([(762, 356), (762, 410)], 8) + line([(595, 430), (642, 466)], 8) + line([(703, 465), (750, 434)], 8)
    # The smithy: its house, the walls of the yard and what stands in it.
    + [box(212, 467, 322, 620), box(205, 540, 240, 585), box(247, 448, 290, 468), box(320, 537, 345, 595), oval(340, 505, 18),
       box(376, 494, 430, 515), oval(382, 562, 10, 22), box(240, 620, 290, 668), box(302, 650, 345, 688), box(345, 665, 385, 690),
       box(388, 665, 434, 687), box(420, 598, 445, 652), box(455, 480, 478, 528)]
    + line([(320, 480), (447, 480), (447, 540)], 9) + line([(295, 620), (295, 696), (445, 696)], 9)
    # The house beside the smithy, the well and the houses of the south-east.
    + [box(443, 593, 586, 707), box(508, 556, 576, 593), box(585, 578, 618, 698), oval(886, 510, 44, 42),
       box(995, 455, 1136, 575), box(1003, 425, 1115, 456), box(965, 472, 995, 527), oval(985, 445, 14), oval(982, 555, 12),
       box(1015, 575, 1116, 606), box(758, 598, 932, 715), box(770, 568, 828, 598), box(855, 582, 900, 598),
       box(725, 590, 760, 690), box(930, 650, 955, 702), oval(750, 600, 14),
       [(960, 662), (985, 635), (1032, 615), (1042, 645), (1000, 672)], oval(1218, 462, 38, 42)]
)

# The fire and the forge: centre and reach of the light.
LIGHTS = [(672, 382, 80), (333, 565, 55)]

# Cyrus by his house and the dead tree, Hesta in the smithy yard, Vesper by the well, Taya on the road east.
THINGS = {
    "S": [(28, 20)],
    "α": [(18, 10)], "β": [(17, 23)], "γ": [(34, 22)], "δ": [(44, 15)],
    "j": [(11, 6)], "i": [(17, 7)],
}
FINDS = {(11, 6): "page_refuge", (17, 7): "inscription_refuge"}
# The whole refuge is safe.
SAFE = (0, 0, 56, 31)
EXITS = (
    ((26.4, 0, 3.4, 1.2), "sunhaven", (28.1, 28.0), ""),
    ((54.8, 14.3, 1.2, 2.4), "ash_wastes", (2.8, 16.0), ""),
    # The roads that lead nowhere say so.
    ((0, 14.8, 1.2, 2.4), "", (0, 0), ""),
    ((26.4, 29.8, 3.4, 1.2), "", (0, 0), ""),
)
