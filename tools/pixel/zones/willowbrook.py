"""Willowbrook on the painted map: the walled camp, the river and its bridge, the graveyard in the
south-west, the ruined keep in the north and the quarry beyond the bridge."""

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_WILLOWBROOK"
PAINTED = True

# Each thing goes on the open tile nearest to this one. The townspeople stand where the picture
# already has figures.
THINGS = {
    "S": [(19, 15)],
    "E": [(18, 13)], "M": [(16, 17)], "L": [(20, 13)], "Z": [(19, 18)], "t": [(15, 14)],
    # Wolves east of the river, mushrooms among the tombs and the southern trees.
    "w": [(30, 25), (33, 23), (36, 26), (34, 28), (30, 20)],
    "u": [(6, 24), (9, 26), (40, 24), (44, 26), (26, 27), (42, 5)],
    "n": [(3, 16), (10, 6), (32, 18), (38, 22)], "r": [(5, 9), (47, 28)],
    "m": [(5, 27), (11, 23), (36, 29), (48, 22), (28, 5), (15, 4)], "s": [(50, 14), (35, 8)],
    "C": [(50, 26)], "j": [(30, 4)], "i": [(33, 3)],
}
SAFE = (9, 7, 16, 17)
FINDS = {(50, 26): "grove_chest", (30, 4): "page_chapel", (33, 3): "inscription_chapel"}
PLACES = {"wolf_clearing": (32, 25, 4.5), "old_chapel": (32, 4, 3.0)}
# The north road leaves the top of the picture.
EXITS = (((2.5, 0, 3, 1.2), "old_forest", (27, 47.6), "the_first_seal"),)
