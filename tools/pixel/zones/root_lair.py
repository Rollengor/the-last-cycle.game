"""The lair of the Ancient Root on its painted map: the road comes down between the cliffs into a
round clearing with the old runes, where the Root stands."""

from painted import oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_ROOT_LAIR"
PAINTED = True
MUSIC = "forest"
BIRDS = True

# Everything outside the clearing, in a western and an eastern half that meet below it, and the
# fallen stones inside it.
BLOCKED = [
    [(-10, -10), (424, -10), (420, 40), (406, 100), (380, 130), (346, 145), (310, 146), (252, 166), (250, 210), (262, 244),
     (270, 290), (246, 334), (218, 352), (262, 368), (282, 384), (276, 404), (286, 450), (302, 482), (316, 530),
     (330, 550), (322, 580), (286, 620), (270, 632), (350, 650), (426, 644), (500, 654), (552, 688), (600, 722),
     (672, 708), (672, 766), (-10, 766)],
    [(464, -10), (466, 40), (480, 90), (500, 130), (524, 170), (562, 166), (600, 148), (660, 132), (720, 134), (788, 154),
     (872, 150), (912, 166), (944, 168), (956, 192), (966, 232), (998, 254), (996, 300), (998, 334), (1040, 370),
     (1030, 420), (1046, 456), (1042, 528), (1032, 598), (996, 650), (898, 650), (822, 690), (672, 708), (672, 766),
     (1354, 766), (1354, -10)],
    oval(296, 240, 24, 18), oval(433, 262, 14, 28), oval(898, 243, 16, 28), oval(440, 535, 26, 22),
    oval(903, 541, 28, 22), oval(936, 483, 14, 24),
]
WATER = []
CROWNS = []
LIGHTS = []

HEALED_BY = "defeated_ancient_root"
# The bare trees, the dark stains of the corruption, and the grass round the runes.
BLOOMS = [(850, 55, 44), (1040, 40, 40), (210, 160, 40), (230, 640, 40), (560, 690, 40), (1090, 630, 40),
          (1220, 465, 46), (710, 250, 40), (505, 430, 36), (830, 495, 40), (320, 280, 40), (980, 330, 36),
          (370, 600, 34), (900, 590, 34), (672, 380, 46)]

THINGS = {"S": [(18, 3)], "D": [(28, 16)]}
PLACES = {"root_heart": (28.0, 16.0, 6.5)}
EXITS = (((17, 0, 3, 1.2), "old_forest", (19.8, 28.5), ""),)
