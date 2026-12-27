"""The lair of the Ancient Root: a short approach, then a round clearing over a chasm."""

WIDTH, HEIGHT = 30, 29
NAME_KEY = "ZONE_ROOT_LAIR"

# The chasm behind the Root, and around the clearing.
RIVERS = ((((-20, 13), (0, 10), (4, 6), (9, 2.4), (15, 1.2), (21, 2.4), (26, 6), (30, 10), (50, 13)), 1.4, 2.8),)
DRY = (0,)
PATHS = ((((15, 50), (15, 28), (14.5, 22), (15, 17), (15, 13)), 1.1),)


THINGS = {
    "S": [(15, 25)], "D": [(15, 7)],
    # Dead trees close the clearing, with a gap to the south where the path comes in.
    "Y": [(24, 14), (23, 17), (21, 19), (18, 21), (5, 14), (6, 17), (8, 19), (11, 21)],
    "R": [(25, 12), (22, 20), (4, 12), (7, 21), (19, 23), (10, 23)],
    "c": [(24, 9), (5, 9), (20, 21), (9, 22), (12, 25), (18, 26)],
    "I": [(13, 22), (17, 22)],
}
PLACES = {"root_heart": (15.0, 12.0, 6.5)}
EXITS = (((13, 27.8, 4, 1.2), "old_forest", (23.8, 2.8), ""),)
WOODS = ((15.0, 11.0, 10.5, 0.0, "T"), (15.0, 15.0, 30.0, 0.6, "YYNR"))
SEED = 2
