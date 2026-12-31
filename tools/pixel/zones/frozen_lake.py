"""The frozen lake west of Frosthaven, and the ruins on its southern shore. The ice bears the hero;
open water rings the islet, and a crevasse cuts off the old road north."""

from painted import box, line, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_FROZEN_LAKE"
PAINTED = True
RETREAT = "frosthaven"
MUSIC = "forest"
HEALED_BY = "defeated_ice_king"
HEAL_ART = "sprout"
BLOOMS = [(760, 560, 30), (900, 600, 35), (1130, 420, 40), (300, 620, 40), (200, 450, 30)]

BLOCKED = (
    # The rocks of the islet and those along the shore.
    [oval(575, 288, 45, 30), oval(212, 280, 35, 30), oval(250, 298, 16), oval(232, 435, 20), oval(548, 445, 32, 26),
     oval(497, 442, 16), oval(517, 488, 15), oval(468, 583, 16), [(505, 636), (574, 596), (590, 630), (526, 672)]]
    # The ruins: what stands of their walls, and the stumps of their pillars.
    + line([(700, 480), (778, 480)]) + line([(652, 510), (652, 578)]) + line([(855, 480), (980, 480)]) + line([(976, 480), (976, 560)])
    + line([(652, 606), (652, 688)]) + line([(648, 686), (820, 686)]) + line([(856, 686), (980, 686)]) + line([(978, 606), (978, 688)])
    + [oval(728, 550, 13), oval(902, 550, 13), oval(728, 618, 13), oval(902, 618, 13)]
    # Rocks, ridges and woods around.
    + [[(-10, -10), (330, -10), (330, 40), (270, 70), (240, 110), (190, 140), (142, 165), (125, 215), (110, 250), (60, 275), (-10, 290)],
       [(-10, 500), (40, 520), (100, 590), (95, 650), (140, 690), (220, 722), (270, 766), (-10, 766)],
       [(1082, -10), (1354, -10), (1354, 275), (1290, 272), (1235, 235), (1200, 185), (1142, 140), (1096, 95), (1082, 50)],
       [(1354, 505), (1290, 540), (1230, 590), (1180, 600), (1140, 640), (1090, 670), (1050, 720), (1030, 766), (1354, 766)]]
    + line([(910, 108), (950, 150), (952, 232), (1000, 292), (1058, 332)], 10)
    + [oval(505, 28, 40, 38), oval(615, 45, 40, 38), oval(390, 715, 42, 40), oval(575, 722, 42, 40),
       oval(840, 222, 40, 38), oval(1015, 178, 44, 42), oval(1125, 262, 44, 42), oval(1190, 458, 40, 40),
       oval(1182, 185, 30, 24), oval(1040, 315, 20, 14), oval(968, 285, 12), oval(845, 290, 24, 18), oval(1040, 430, 30, 20),
       oval(65, 518, 28), oval(115, 697, 24), oval(285, 695, 28), oval(318, 732, 26, 18), oval(1115, 645, 34, 30),
       oval(1192, 548, 22), oval(1235, 518, 15), oval(1285, 462, 30, 22)]
)
# Open water drawn onto the picture: nothing walks over it until Frost Step.
HOLES = [
    # Round the islet, in two halves.
    [(470, 300), (490, 245), (530, 218), (580, 212), (630, 228), (668, 262), (676, 300), (648, 300), (640, 272), (615, 250),
     (578, 240), (540, 244), (510, 265), (500, 300)],
    [(470, 292), (500, 292), (512, 362), (545, 390), (585, 394), (625, 378), (648, 292), (676, 292), (668, 374), (636, 412),
     (588, 426), (535, 420), (490, 382)],
    # Holes in the ice.
    [(300, 470), (326, 455), (362, 462), (372, 484), (348, 502), (310, 496)],
    [(292, 196), (316, 184), (340, 192), (336, 212), (306, 216)],
    # The crevasse across the old road.
    [(644, -10), (668, -10), (680, 58), (726, 98), (800, 112), (868, 100), (930, 108), (992, 82), (1096, 78), (1096, 100),
     (996, 104), (934, 132), (870, 122), (798, 138), (714, 122), (658, 70)],
]

# Wolves in two packs, one on the ice and one by the north road; spirits over the lake; knights
# keeping the ruins; icicles where the ways narrow, and the bear at the far end of the lake.
THINGS = {
    "S": [(52, 16)],
    "v": [(11, 17), (13, 20), (9, 20), (36, 8), (39, 11), (34, 11)],
    "e": [(16, 10), (18, 21), (27, 17), (44, 9)],
    "l": [(31, 23), (37, 23), (35, 26), (44, 22)],
    "b": [(34, 19), (30, 27), (12, 8), (22, 24), (31, 7), (40, 27)],
    "P": [(8, 12)],
    # Three pieces of the tablet, Liv's doll, and what was left lying.
    "!": [(29, 26), (39, 22), (30, 22)], "?": [(17, 6)],
    "C": [(34, 23), (10, 8), (23, 14), (35, 1)], "j": [(46, 22), (39, 26), (39, 2)], "i": [(34, 26)],
}
FINDS = {(34, 23): "lake_ruins_chest", (10, 8): "lake_shore_chest", (46, 22): "page_lake", (39, 26): "page_hall",
         (34, 26): "inscription_gate",
         (23, 14): "islet_chest", (35, 1): "north_chest", (39, 2): "page_north"}
# What Frost Step reaches: the islet, and the pocket beyond the crevasse.
LEAPS = [((24.5, 18.5), (24.5, 15.5)), ((37.5, 6.5), (37.5, 2.5))]
EXITS = (((54.8, 14.6, 1.2, 2.4), "frosthaven", (2.6, 17.0), ""),)
