"""Willowbrook on its painted map: the tents of the camp east of the river, the bridge, the smithy
west of it, and the wolves' clearing in the north-east. The road south leads to the Old Forest."""

from painted import SHARED_BLOCKED, SHARED_BUSHES, SHARED_CROWNS, box, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_WILLOWBROOK"
PAINTED = True
WAYSTONE = (33.5, 18.3)
MUSIC = "town"
BIRDS = True

BLOCKED = SHARED_BLOCKED + SHARED_BUSHES + [
    # Posts where the road crosses the stream, and the rails of the bridge.
    box(423, 128, 434, 175), box(464, 132, 475, 177), box(573, 463, 775, 481), box(573, 539, 775, 556),
    # The smithy: its walls, open to the east, the furnace and the furniture.
    box(310, 397, 469, 408), box(310, 659, 469, 670), box(310, 397, 320, 670), box(459, 397, 469, 495),
    box(459, 546, 469, 670), box(290, 479, 369, 546), box(412, 492, 432, 534), box(383, 408, 454, 440),
    box(321, 408, 368, 456), box(323, 567, 348, 622), box(428, 564, 457, 622), box(370, 633, 437, 659), box(320, 628, 358, 658),
    box(345, 356, 436, 390),
    # The orchard.
    oval(161, 558, 14), oval(191, 563, 14), oval(224, 571, 14), oval(151, 592, 14), oval(186, 600, 14), oval(221, 607, 14),
    oval(278, 618, 16, 20), oval(178, 428, 12), oval(110, 498, 9),
    # The camp: tents, fire, logs, barrel, crates, woodpile and cart.
    oval(849, 396, 38), oval(970, 390, 38), oval(1035, 496, 38), oval(871, 626, 38), oval(993, 607, 38),
    oval(914, 505, 22), box(866, 476, 888, 506), box(928, 458, 958, 486), box(929, 520, 959, 548),
    box(878, 527, 910, 554), oval(832, 557, 18), box(1200, 522, 1220, 545), box(1160, 587, 1180, 608),
    oval(1150, 563, 20), box(1206, 530, 1262, 600),
    # The store on the island.
    oval(830, 64, 28),
]
WATER = [
    # The northern stream, west and east of the road.
    [(280, -10), (310, -10), (326, 44), (352, 60), (368, 94), (388, 118), (424, 132), (422, 166), (394, 146), (370, 138),
     (354, 118), (340, 90), (300, 56)],
    [(474, 146), (500, 150), (522, 164), (566, 162), (600, 190), (570, 198), (522, 186), (498, 176), (470, 170)],
    # The river north of the bridge.
    [(558, -10), (650, -10), (640, 40), (632, 100), (650, 150), (680, 190), (700, 208), (700, 270), (682, 300), (674, 374),
     (700, 420), (722, 436), (728, 462), (608, 462), (606, 430), (590, 378), (590, 350), (610, 310), (626, 270),
     (615, 240), (600, 210), (566, 180), (562, 140), (558, 100), (568, 60)],
    # The pond and the stream round the island.
    [(700, 208), (722, 200), (756, 178), (790, 160), (830, 165), (862, 176), (892, 162), (904, 148), (929, 148), (908, 168),
     (882, 190), (858, 218), (838, 234), (800, 232), (766, 222), (736, 240), (700, 270)],
    # The stream east of the island, above the crossing.
    [(920, 108), (916, 116), (931, 116), (932, 92), (958, 72), (956, 58), (936, 68), (925, 40), (930, -10), (900, -10),
     (894, 56), (904, 88)],
    # The river south of the bridge.
    [(622, 558), (728, 558), (746, 590), (746, 620), (770, 660), (786, 700), (778, 766), (698, 766), (688, 716),
     (676, 678), (648, 640), (630, 592)],
]
CROWNS = SHARED_CROWNS + [
    (30, 378, 34, 30), (585, 690, 38, 36), (1102, 408, 36, 34), (1164, 434, 16, 15), (1096, 614, 36, 34),
]
# Nature's Grasp grows a bridge to the island here, in metres: x, y, width, height.
ROOTS = [(37, 4.85, 2.25, 1.3)]
HEALED_BY = "defeated_ancient_root"
PEACEFUL = True
# Where flowers come up once the region heals, besides the crowns.
BLOOMS = [(790, 110, 40), (650, 330, 26), (540, 330, 30), (760, 330, 30), (990, 210, 34), (440, 250, 26),
          (260, 470, 30), (80, 570, 30), (900, 700, 36), (1210, 620, 34), (560, 500, 22), (1120, 280, 30)]

# Fires: centre and reach of the light.
LIGHTS = [(340, 510, 52), (914, 505, 62)]

# Each thing goes on the open tile nearest to this one.
THINGS = {
    "S": [(34, 21)],
    "E": [(40, 19)], "M": [(37, 23)], "L": [(36, 19)], "Z": [(43, 23)], "t": [(17, 21)],
    # Wolves in the northern clearing, mushrooms along the western and southern edges.
    "w": [(44, 6), (47, 8), (49, 5), (43, 9), (51, 10)],
    "u": [(4, 8), (6, 24), (10, 27), (50, 29), (52, 17), (23, 4)],
    "n": [(3, 17), (11, 10), (33, 13), (46, 29)], "r": [(7, 5), (53, 17)],
    "m": [(6, 28), (13, 27), (37, 29), (50, 14), (33, 9), (15, 6)], "s": [(52, 7), (38, 8)],
    "C": [(33, 4)],
}
SAFE = (11, 15, 34, 14)
FINDS = {(33, 4): "grove_chest"}
PLACES = {"wolf_clearing": (46, 7, 4.5)}
# The road south leaves the bottom of the picture; the road east, past the tents, opens once the
# Root is at rest.
EXITS = (
    ((18.5, 29.8, 3, 1.2), "old_forest", (18.5, 2.5), "the_first_seal"),
    ((54.8, 19.6, 1.2, 2.2), "crimson_ford", (42.5, 2.6), "", "defeated_ancient_root"),
)
