"""The Old Forest on its painted map: the road from Willowbrook comes in at the top, the missing
hunter's camp lies west of the ford, the ruins of the old chapel east of it, and the road south
leads to the Root's lair."""

from painted import SHARED_BLOCKED, SHARED_BUSHES, SHARED_CROWNS, box, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_OLD_FOREST"
PAINTED = True
MUSIC = "forest"
BIRDS = True
RETREAT = "willowbrook"

BLOCKED = SHARED_BLOCKED + SHARED_BUSHES + [
    # The hunter's camp: tent, fire, pack and logs.
    oval(198, 547, 50, 48), oval(320, 521, 22), box(287, 571, 327, 600), box(338, 552, 382, 588), oval(727, 90, 17),
    # The ruins: walls with gaps to the north, east and south, pillars and rubble.
    box(832, 378, 904, 401), box(962, 378, 1127, 401), box(832, 378, 859, 624), box(1100, 378, 1126, 476),
    box(1101, 538, 1122, 624), box(832, 600, 904, 624), box(1000, 601, 1127, 624), oval(924, 611, 14),
    oval(1035, 459, 14), oval(1035, 560, 14), box(1062, 409, 1094, 442), oval(1050, 578, 18),
]
WATER = [
    # The northern stream, west and east of the road.
    [(280, -10), (310, -10), (326, 44), (352, 60), (368, 94), (388, 118), (430, 134), (428, 166), (394, 146), (370, 138),
     (354, 118), (340, 90), (300, 56)],
    [(468, 148), (500, 150), (522, 164), (560, 162), (590, 196), (566, 196), (522, 186), (498, 176), (464, 170)],
    # The river north of the ford.
    [(560, -10), (650, -10), (665, 50), (668, 120), (690, 160), (720, 195), (746, 216), (746, 236), (720, 256), (700, 292),
     (690, 340), (700, 390), (720, 440), (752, 468), (622, 468), (610, 440), (596, 380), (590, 280), (576, 200),
     (562, 140), (548, 60)],
    # And south of it.
    [(616, 556), (758, 556), (742, 600), (760, 650), (772, 700), (776, 766), (668, 766), (656, 700), (640, 660), (620, 600)],
]
CROWNS = SHARED_CROWNS + [
    (30, 378, 34, 30), (435, 424, 26, 26), (408, 638, 38, 36), (582, 690, 38, 36), (1164, 433, 16, 15),
]
LIGHTS = [(320, 521, 48)]

HEALED_BY = "defeated_ancient_root"
BLOOMS = [(150, 90, 30), (640, 330, 26), (250, 450, 30), (560, 300, 30), (980, 500, 40), (900, 420, 24),
          (860, 610, 24), (1180, 130, 34), (80, 640, 30), (480, 700, 34), (1240, 440, 28), (780, 90, 26)]

THINGS = {
    "S": [(18, 3)],
    "h": [(12, 20)],
    # The shards of Bran's blade and what the chapel's keepers wrote.
    "x": [(38, 18), (44, 19), (39, 23)], "i": [(44, 17), (37, 23)], "j": [(6, 29), (41, 21), (43, 23)],
    # The spiders' thickets under the cliffs.
    "s": [(4, 11), (10, 9), (7, 16), (12, 4), (17, 13)],
    "p": [(5, 10), (11, 11), (3, 6), (12, 13), (16, 16), (47, 14), (52, 17)],
    # The clearing of the Thornhart.
    "X": [(47, 6)], "C": [(53, 3), (2, 11)],
    "u": [(31, 6), (34, 14), (32, 27), (4, 26), (10, 27), (52, 25), (31, 18)],
    "g": [(35, 4), (41, 9), (41, 20), (33, 24)],
    "w": [(50, 23), (13, 28), (22, 17)],
    "m": [(22, 27), (33, 29), (7, 27), (47, 28), (29, 12)], "r": [(30, 3), (39, 5), (53, 12), (5, 18)],
    "n": [(36, 27), (14, 14), (30, 22)],
}
FINDS = {
    (53, 3): "glade_chest", (2, 11): "hollow_chest", (6, 29): "page_grove", (41, 21): "page_ruins",
    (43, 23): "page_chapel", (44, 17): "inscription_ruins", (37, 23): "inscription_chapel",
}
# Nothing hunts the hero at the hunter's fire.
SAFE = (7, 18, 10, 7)
PLACES = {"hunter_camp": (11.0, 22.0, 4.0), "old_ruins": (41.0, 21.0, 4.0),
          "root_gate": (20.0, 28.5, 3.0)}
EXITS = (
    ((17, 0, 3, 1.2), "willowbrook", (19.8, 28.5), ""),
    ((18.5, 29.8, 3, 1.2), "root_lair", (18.5, 2.8), "the_first_seal"),
)
