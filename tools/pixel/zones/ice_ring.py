"""The Ice King's ring: a round of old pillars about a frozen pool, walled by cliffs, with one way
in from the south."""

from painted import box

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_ICE_RING"
PAINTED = True
RETREAT = "frosthaven"
MUSIC = "forest"
HEALED_BY = "defeated_ice_king"
HEAL_ART = "sprout"
BLOOMS = [(330, 300, 40), (770, 320, 40), (400, 560, 35), (700, 540, 45), (550, 200, 35), (550, 660, 30)]

# The cliffs and all behind them, in a western and an eastern half, then the pillars.
BLOCKED = [
    [(-10, -10), (560, -10), (560, 60), (440, 72), (380, 98), (300, 138), (248, 178), (208, 222), (188, 288), (150, 338),
     (140, 420), (170, 480), (208, 558), (268, 590), (330, 640), (420, 682), (470, 692), (515, 712), (520, 766), (-10, 766)],
    [(560, -10), (1354, -10), (1354, 766), (600, 766), (600, 712), (660, 700), (720, 690), (772, 642), (822, 612), (882, 580),
     (925, 520), (920, 450), (952, 392), (925, 340), (920, 270), (890, 200), (830, 148), (780, 108), (700, 68), (620, 62),
     (560, 60)],
] + [box(x - 30, y - 30, x + 30, y + 30) for x, y in (
    (390, 122), (551, 80), (714, 122), (272, 235), (831, 235), (232, 380), (873, 380), (270, 525), (831, 525), (392, 640),
    (711, 640))]

THINGS = {"S": [(23, 28)], "i": [(26, 26)], "+": [(23, 16)]}
FINDS = {(26, 26): "inscription_still"}
EXITS = (((21.8, 29.8, 3, 1.2), "frosthaven", (28.2, 2.8), ""),)
