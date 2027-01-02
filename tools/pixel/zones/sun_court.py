"""The Sun Court east of Sunhaven: eight pillars round a worn dial, walled by cliffs, with one way
in from the west. The low kerb between the pillars is stepped over."""

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_SUN_COURT"
PAINTED = True
MUSIC = "gardens"
RETREAT = "sunhaven"
HEALED_BY = "defeated_solar_colossus"
HEAL_ART = "sprout"
RAIN = True
BLOOMS = [(420, 200, 35), (930, 200, 35), (380, 580, 35), (960, 580, 35), (672, 680, 30)]

# The cliffs and all behind them, north and south of the way in.
BLOCKED = [
    [(-10, -10), (1354, -10), (1354, 400), (1096, 400), (1094, 362), (1066, 320), (1054, 280), (1040, 232), (1002, 210),
     (994, 150), (962, 100), (890, 76), (820, 55), (762, 34), (720, 14), (600, 20), (560, 34), (502, 52), (420, 94), (396, 130),
     (390, 164), (332, 194), (320, 232), (286, 264), (252, 300), (234, 345), (-10, 345)],
    [(-10, 445), (240, 450), (284, 470), (302, 506), (330, 526), (330, 600), (346, 640), (392, 656), (430, 676), (462, 708),
     (540, 722), (610, 748), (800, 744), (850, 702), (900, 676), (950, 650), (980, 620), (1002, 580), (1034, 570),
     (1032, 532), (1048, 500), (1090, 470), (1096, 400), (1354, 400), (1354, 766), (-10, 766)],
]

# The eight pillars: they can fall, so they are not part of the traced walls.
PILLARS = [(x, y, 38) for x, y in ((560, 134), (782, 125), (410, 272), (934, 273), (410, 483), (934, 480), (560, 633), (784, 633))]

# The Colossus stands on the dial in the middle.
THINGS = {"S": [(4, 16)], "i": [(9, 15)], "/": [(28, 15)]}
FINDS = {(9, 15): "inscription_court"}
EXITS = (((0, 14.8, 1.2, 2.8), "sunhaven", (53.0, 16.2), ""),)
