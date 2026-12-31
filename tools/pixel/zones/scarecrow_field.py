"""The Scarecrow King's field: a trampled ring roped off in the middle of the corn, with one road
coming in from the east."""

from painted import box, oval

WIDTH, HEIGHT = 56, 31
NAME_KEY = "ZONE_SCARECROW_FIELD"
PAINTED = True
RETREAT = "crimson_ford"
MUSIC = "forest"
BIRDS = True

# The corn round the ring and the road, in a northern and a southern half, then what lies about.
BLOCKED = [
    [(-10, -10), (1354, -10), (1354, 343), (1050, 345), (1000, 338), (975, 285), (903, 168), (797, 102), (668, 80),
     (550, 97), (432, 168), (364, 285), (355, 370), (-10, 370)],
    [(-10, 370), (355, 370), (358, 400), (432, 553), (545, 628), (668, 648), (800, 622), (905, 552), (977, 425),
     (1040, 438), (1354, 435), (1354, 766), (-10, 766)],
    oval(565, 165, 52, 30), box(472, 180, 517, 222), oval(762, 155, 40, 25), box(797, 146, 835, 188), oval(885, 245, 32, 38),
    box(899, 253, 934, 290), oval(918, 303, 32, 26), oval(415, 308, 22, 26), oval(450, 243, 22, 28), oval(425, 455, 22, 28),
    oval(445, 510, 30, 24), oval(478, 548, 16, 22), box(478, 570, 535, 618), oval(575, 615, 42, 30), oval(765, 615, 55, 28),
    oval(857, 570, 22, 30), oval(920, 490, 32, 40), oval(905, 455, 20, 25),
]
WATER = []
CROWNS = []
LIGHTS = []

HEALED_BY = "defeated_scarecrow_king"
HEAL_ART = "sprout"
BLOOMS = [(660, 370, 130), (520, 250, 50), (800, 260, 50), (540, 500, 50), (790, 490, 50), (1150, 390, 30)]

# The King waits in the middle of the ring.
THINGS = {"d": [(27, 14)], "S": [(53, 16)], "j": [(48, 16)], "i": [(39, 18)]}
FINDS = {(48, 16): "page_road", (39, 18): "inscription_ring"}
EXITS = (((54.8, 14.5, 1.2, 3), "crimson_ford", (2.6, 20.6), ""),)
