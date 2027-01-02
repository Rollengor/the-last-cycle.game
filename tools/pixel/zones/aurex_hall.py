"""The seat of Aurex on its painted map: a round floor with the five seals, under the roots of the Tree of
Time. The way south leads back to the wastes."""

from painted import line

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_AUREX_HALL"
PAINTED = True
RETREAT = "last_refuge"
MUSIC = "gardens"
# The gold in the bark of the Tree would otherwise turn the orange of the fire around.
# If the year is let turn, the ash stops and the rain comes.
HEALED_BY = "ending_dawn"
HEAL_ART = "sprout"
RAIN = True
BLOOMS = [(330, 520, 40), (1000, 520, 40), (500, 620, 30), (850, 620, 30)]
# Before the topmost seal, under the roots.
TIME_TREE = (28, 10)
OWN_COLORS = ((420, 0, 930, 290),)

BLOCKED = (
    # All outside the ring, west and east of the way in.
    [[(-10, -10), (500, -10), (500, 95), (420, 112), (360, 145), (300, 200), (250, 260), (226, 330), (222, 400), (235, 470),
      (265, 535), (320, 590), (390, 635), (470, 662), (588, 674), (588, 766), (-10, 766)],
     [(845, -10), (1354, -10), (1354, 766), (764, 766), (764, 674), (878, 662), (955, 635), (1025, 590), (1080, 535),
      (1110, 470), (1122, 400), (1118, 330), (1095, 260), (1045, 200), (985, 145), (925, 112), (845, 95)],
     # The roots of the Tree.
     [(300, -10), (1040, -10), (1040, 150), (900, 200), (860, 250), (820, 265), (790, 285), (760, 250), (740, 200), (700, 150),
      (645, 150), (600, 190), (560, 205), (530, 280), (500, 290), (470, 250), (420, 225), (330, 235), (320, 200)]]
    # The walls beside the way in.
    + line([(566, 672), (566, 766)], 22) + line([(788, 672), (788, 766)], 22)
)
# Aurex stands in the middle of the floor.
THINGS = {"S": [(28, 26)], "ω": [(28, 16)]}
EXITS = (((24.6, 29.8, 6.4, 1.2), "ash_wastes", (27.9, 2.8), ""),)
