"""Draws the hero in layers, so that armor, sword and shield can each be changed.

    python3 tools/pixel/hero.py

The drawing is the art kit's ranger (art-kit/art/hero/anim.py), taken apart. He is drawn facing down
the screen and turned into 16 directions at four times his size. Writes to assets/topdown/hero/:

    armor_NAME.png, .json  the body under and over the sword hand, trimmed and packed
    sword_NAME.png         one picture of the sword, turned 64 ways about the grip
    shield_NAME.png        the same for the shield
    fx.png                 sword trails, sparks and blood
    hero.json              per animation, frame and direction: where the hand and shield are

The game puts them together (actors/pixel_sprite.gd) and casts the shadow itself.
"""

import json
import math
import pathlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).resolve().parents[2] / "assets/topdown/hero"
F = 112
OX, OY = 16, 10
ANCHOR = (56, 48)
OUTLINE = (20, 15, 20, 255)
DIRECTIONS = 16
# Frames are turned on a square wide enough for anything, with the anchor in the middle.
SIZE = 128
GEAR_CELL, GEAR_STEPS = 64, 64

STEEL, GOLD, WOOD, SKIN, BOOT = (150, 156, 168), (196, 156, 66), (132, 92, 56), (196, 146, 112), (64, 44, 34)
ARMORS = {
    "ranger": {"cloak": (52, 88, 62), "body": (104, 70, 46), "boot": BOOT, "trim": None},
    "knight": {"cloak": (128, 36, 40), "body": (134, 140, 152), "boot": (78, 80, 90), "trim": GOLD},
}
REST = dict(hand=(20, 45), blade=0, shield=(61, 50), twist=0, bob=0, lean=0, footL=0, footR=0, flow=0, spread=0, sway=0)


# ---------- painting ----------
def tone(c, d=0):
    return tuple(max(0, min(255, v + d)) for v in c) + (255,)


def part(img, color, shapes, depth=2):
    """One piece: outline, a lit rim above and to the left, a shaded one below and to the right."""
    m = Image.new("L", img.size)
    d = ImageDraw.Draw(m)
    for kind, pts in shapes:
        (d.polygon if kind == "p" else d.ellipse)(pts, fill=255)
    img.paste(Image.new("RGBA", img.size, OUTLINE), (0, 0), m.filter(ImageFilter.MaxFilter(3)))
    img.paste(Image.new("RGBA", img.size, tone(color)), (0, 0), m)
    img.paste(Image.new("RGBA", img.size, tone(color, 32)), (0, 0), ImageChops.subtract(m, ImageChops.offset(m, depth, depth)))
    img.paste(Image.new("RGBA", img.size, tone(color, -30)), (0, 0), ImageChops.subtract(m, ImageChops.offset(m, -depth - 1, -depth - 1)))


def lines(img, color, *segs, width=1):
    d = ImageDraw.Draw(img)
    for s in segs:
        d.line(s, fill=color, width=width)


def layer():
    return Image.new("RGBA", (F, F))


# ---------- poses ----------
def standing(colors, p):
    """The body in one pose, in two layers, and where the sword and shield go."""
    under, over = layer(), layer()
    c, s = math.cos(math.radians(p["twist"])), math.sin(math.radians(p["twist"]))

    def T(x, y):
        dx, dy = x - 40, y - 38 + p["lean"]
        return (40 + dx * c - dy * s + OX + p["sway"], 38 + dx * s + dy * c + OY + p["bob"])

    def poly(img, color, pts, depth=2):
        part(img, color, [("p", [T(*q) for q in pts])], depth)

    def oval(img, color, x, y, rx, ry, depth=2):
        cx, cy = T(x, y)
        part(img, color, [("e", [cx - rx, cy - ry, cx + rx, cy + ry])], depth)

    def seg(img, color, *s_, width=1):
        lines(img, color, *[[T(*q) for q in l] for l in s_], width=width)

    cloak, body, trim = colors["cloak"], colors["body"], colors["trim"]
    for x, step in ((33.5, p["footL"]), (46.5, p["footR"])):
        oval(under, colors["boot"], x, 52 + step - p["bob"], 3.5, 5, 1)
    f, w = p["flow"], p["spread"]
    poly(under, cloak, [(23 - w, 35), (27 - w, 22), (30 - w / 2 + f, 12 - f / 2), (34 + f / 2, 16), (38 + f, 9 + f / 2), (43, 16),
                        (48 + f, 11 - f / 2), (52 + w / 2, 22), (57 + w, 35), (52, 42), (28, 42)], 3)
    seg(under, tone(cloak, -46), [(32 + f / 2, 17), (34, 34)], [(40 + f / 2, 13), (40, 33)], [(48 + f / 2, 17), (46, 34)])
    seg(under, tone(cloak, 26), [(29, 24), (31, 36)], [(43 + f / 2, 18), (43, 32)])
    hx, hy = p["hand"]
    sx, sy = p["shield"]

    def arm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * 4.2, dx / n * 4.2
        poly(under, body, [(a[0] + nx, a[1] + ny), (b[0] + nx * .8, b[1] + ny * .8), (b[0] - nx * .8, b[1] - ny * .8), (a[0] - nx, a[1] - ny)])

    arm((28, 35), (hx, hy))
    arm((52, 35), (sx - 4, sy - 3))
    oval(over, body, hx, hy, 4.5, 4, 1)
    oval(over, body, 40, 39, 15, 9, 3)
    for x in (28, 52):
        oval(over, body, x, 36, 7, 8, 3)
        seg(over, tone(body, -44), [(x - 4, 35), (x + 4, 35)], [(x - 4, 39), (x + 4, 39)])
        if trim:
            seg(over, tone(trim), [(x - 4, 42), (x + 4, 42)], width=2)
    poly(over, cloak, [(29, 31), (34, 25), (40, 23), (46, 25), (51, 31), (50, 44), (45, 49), (35, 49), (30, 44)], 3)
    poly(over, (30, 22, 22), [(34, 44), (40, 41), (46, 44), (44, 49), (36, 49)], 1)
    seg(over, tone(SKIN), [(37, 48), (43, 48)], width=2)
    seg(over, tone(trim) if trim else tone(cloak, -46), [(40, 25), (40, 40)], width=2 if trim else 1)

    hand, shield = T(hx, hy), T(sx, sy)
    return {"under": under, "over": over, "sword": (hand[0], hand[1], p["blade"] - p["twist"]),
            "shield": (shield[0], shield[1], -p["twist"]), "below": False}


def pose(**kw):
    p = dict(REST)
    p.update(kw)
    return p


def hand_at(a, r=19):
    return (40 + math.sin(math.radians(a)) * r, 39 + math.cos(math.radians(a)) * r)


def trail(a0, a1, alpha):
    img = layer()
    d = ImageDraw.Draw(img)
    cx, cy = 40 + OX, 39 + OY
    for r_in, r_out, col, k in ((31, 48, (170, 215, 255), .35), (39, 48, (215, 238, 255), .7), (45, 48, (255, 255, 255), 1)):
        # In short pieces: Pillow streaks a long curved polygon with a stray horizontal line.
        edge = []
        for i in range(15):
            t = i / 14
            a = math.radians(a0 + (a1 - a0) * t)
            r = r_out - (r_out - r_in) * t  # thin at the tail, wide at the blade
            edge.append(((cx + math.sin(a) * r_out, cy + math.cos(a) * r_out), (cx + math.sin(a) * r, cy + math.cos(a) * r)))
        for (out_a, in_a), (out_b, in_b) in zip(edge, edge[1:]):
            d.polygon([out_a, out_b, in_b, in_a], fill=col + (int(alpha * k),))
    return img


def sparks(k):
    img = layer()
    d = ImageDraw.Draw(img)
    cx, cy = 42 + OX, 63 + OY
    for i, a in enumerate((-80, -45, -10, 25, 60, 95)):
        ux, uy = math.sin(math.radians(a)), math.cos(math.radians(a))
        r0, r1 = 6 + k * 4, 12 + k * 5 + (i % 2) * 3
        d.line([cx + ux * r0, cy + uy * r0, cx + ux * r1, cy + uy * r1], fill=(255, 236, 150, 255 - k * 90), width=2 if k == 0 else 1)
    return img


def fallen(colors, t):
    """Fallen forward: boots at the top, head toward the bottom, the gear slid away underneath."""
    body_img, blood = layer(), layer()
    d = ImageDraw.Draw(blood)
    cx, cy = ANCHOR[0], 50
    cloak, body = colors["cloak"], colors["body"]
    if t > 0:
        for grow, col in ((2, (70, 6, 12, 255)), (0, (118, 14, 20, 255))):
            d.ellipse([cx - 17 * t - grow, cy + 6 - 11 * t - grow, cx + 17 * t + grow, cy + 6 + 13 * t + grow], fill=col)
    for side in (-1, 1):
        x = cx + side * (6 + 3 * t)
        part(body_img, body, [("p", [(cx + side * 2, cy - 10), (cx + side * 9, cy - 10), (x + 4, cy - 24 - 3 * t), (x - 4, cy - 24 - 3 * t)])])
        part(body_img, colors["boot"], [("e", [x - 4, cy - 31 - 3 * t, x + 4, cy - 21 - 3 * t])], 1)
    for side in (-1, 1):
        ex, ey = cx + side * (18 + 3 * t), cy + 12 + 5 * t
        part(body_img, body, [("p", [(cx + side * 9, cy - 2), (cx + side * 13, cy + 4), (ex, ey + 3), (ex + side * 3, ey - 3)])])
        part(body_img, SKIN, [("e", [ex - 3, ey - 3, ex + 3, ey + 3])], 1)
    part(body_img, cloak, [("e", [cx - 9, cy + 7 + 3 * t, cx + 9, cy + 24 + 3 * t])], 3)
    w = 13 + 5 * t
    part(body_img, cloak, [("p", [(cx - 9, cy + 9), (cx - w, cy - 4), (cx - w + 2, cy - 17), (cx - 7, cy - 12), (cx - 2, cy - 19),
                                  (cx + 4, cy - 13), (cx + w - 3, cy - 18), (cx + w, cy - 3), (cx + 9, cy + 9), (cx, cy + 13)])], 3)
    lines(body_img, tone(cloak, -46), [(cx - 4, cy + 7), (cx - w + 4, cy - 12)], [(cx, cy + 8), (cx - 1, cy - 13)],
          [(cx + 4, cy + 7), (cx + w - 4, cy - 12)])
    return {"under": body_img, "over": layer(), "sword": (cx - 19 - 7 * t, cy + 9 + 6 * t, -35 - 65 * t),
            "shield": (cx + 23 + 8 * t, cy + 10 + 6 * t, 0), "below": True, "fx": blood, "fx_above": False}


def animations(colors):
    """name: (fps, loop, frames). The same poses whatever he wears."""
    def draw(**kw):
        return standing(colors, pose(**kw))

    def swing(a, lag=None, alpha=200, **kw):
        frame = draw(hand=hand_at(a), blade=a, **kw)
        if lag is not None:
            frame["fx"], frame["fx_above"] = trail(lag, a, alpha), False
        return frame

    def spark(frame, k):
        frame["fx"], frame["fx_above"] = sparks(k), True
        return frame

    walk = []
    for i in range(8):
        a = i / 8 * math.tau
        s = math.sin(a)
        walk.append(draw(footL=s * 6, footR=-s * 6, twist=s * 6, sway=s * 1.2, bob=-abs(math.cos(a)) * 1.5, hand=(20, 45 - s * 4),
                         blade=s * 6, shield=(61, 50 + s * 3), flow=math.sin(a * 2) * 3, spread=1 + abs(s) * 2))
    guard = dict(hand=(18, 40), blade=-25, twist=4)
    hurt = draw(lean=-4, twist=-10, spread=2, shield=(64, 46), hand=(17, 41), blade=-30)
    hurt["tint"] = .6
    return {
        "idle": (5, True, [draw(), draw(bob=.6, flow=.5), draw(bob=1.2, flow=1, spread=1, shield=(61, 50.5)), draw(bob=.6, flow=.5)]),
        "walk": (11, True, walk),
        "attack": (16, False, [
            swing(-78, twist=8, shield=(62, 48)),
            swing(-118, twist=20, shield=(58, 54), lean=-1, spread=2),
            swing(-60, lag=-115, twist=8, shield=(61, 49), lean=2, flow=2),
            swing(0, lag=-105, twist=-4, shield=(63, 44), lean=4, flow=3, spread=3),
            swing(62, lag=-70, twist=-16, shield=(63, 40), lean=3, flow=2, spread=3),
            swing(108, lag=5, alpha=170, twist=-22, shield=(62, 38), lean=2, spread=2),
            swing(112, lag=75, alpha=80, twist=-18, shield=(62, 40), lean=1, spread=1),
            draw(hand=(28, 54), blade=30, twist=-5, shield=(61, 47))]),
        "block": (12, False, [
            draw(shield=(55, 55), twist=2),
            draw(shield=(45, 57), lean=1, **guard),
            spark(draw(shield=(43, 54), lean=-3, spread=2, flow=-2, **guard), 0),
            spark(draw(shield=(44, 55), lean=-1, spread=1, **guard), 1),
            draw(shield=(45, 57), lean=0, **guard)]),
        "death": (9, False, [
            hurt,
            draw(lean=-6, twist=12, spread=3, flow=-3, shield=(68, 52), hand=(14, 47), blade=-55, footL=3),
            draw(lean=3, bob=3, twist=-8, spread=5, shield=(70, 58), hand=(16, 55), blade=-70, footL=4, footR=3),
            fallen(colors, 0), fallen(colors, .4), fallen(colors, .75), fallen(colors, 1)]),
    }


# ---------- gear, drawn pointing down the screen with the grip in the middle ----------
def sword(name):
    img = Image.new("RGBA", (GEAR_CELL, GEAR_CELL))
    c = GEAR_CELL // 2

    def B(l, o=0):
        return (c - o, c + l)

    if name == "steel":
        part(img, (182, 190, 204), [("p", [B(3, -2.6), B(23, -2.2), B(29, 0), B(23, 2.2), B(3, 2.6)])])
        lines(img, (236, 242, 250, 255), [B(5, 1), B(23, 1)])
        lines(img, (116, 122, 140, 255), [B(5, -1), B(22, -1)])
        part(img, GOLD, [("p", [B(1, -6.5), B(4, -6.5), B(4, 6.5), B(1, 6.5)])], 1)
    else:  # flame: broad, waved and golden
        part(img, (226, 150, 52), [("p", [B(3, -3), B(9, -5), B(14, -2.5), B(20, -4.5), B(30, 0), B(20, 4.5), B(14, 2.5), B(9, 5), B(3, 3)])])
        lines(img, (255, 236, 160, 255), [B(5, 0), B(27, 0)], width=2)
        part(img, (110, 40, 40), [("p", [B(0, -8), B(4, -6), B(4, 6), B(0, 8), B(2, 0)])], 1)
    return img


def shield(name):
    img = Image.new("RGBA", (GEAR_CELL, GEAR_CELL))
    c = GEAR_CELL // 2
    if name == "round":
        part(img, STEEL, [("e", [c - 10, c - 11, c + 10, c + 11])])
        part(img, WOOD, [("e", [c - 7, c - 8, c + 7, c + 8])])
        lines(img, tone(WOOD, -44), [(c - 3, c - 7), (c - 3, c + 7)], [(c + 3, c - 7), (c + 3, c + 7)])
        part(img, STEEL, [("e", [c - 3, c - 3, c + 3, c + 3])], 1)
    else:  # heater
        part(img, STEEL, [("p", [(c - 11, c - 11), (c + 11, c - 11), (c + 11, c + 2), (c, c + 15), (c - 11, c + 2)])])
        part(img, (52, 66, 128), [("p", [(c - 8, c - 8), (c + 8, c - 8), (c + 8, c + 1), (c, c + 11), (c - 8, c + 1)])])
        lines(img, tone(GOLD), [(c, c - 7), (c, c + 9)], [(c - 7, c - 2), (c + 7, c - 2)], width=2)
    return img


SWORDS, SHIELDS = ("steel", "flame"), ("round", "heater")


# ---------- turning and packing ----------
def scale2x(im):
    """Doubles pixel art without blurring it, rounding off stairs (the EPX rule)."""
    w, h = im.size
    src = list(im.getdata())
    out = [None] * (w * h * 4)
    for y in range(h):
        for x in range(w):
            e = src[y * w + x]
            b = src[(y - 1) * w + x] if y else e
            t = src[(y + 1) * w + x] if y < h - 1 else e
            d = src[y * w + x - 1] if x else e
            f = src[y * w + x + 1] if x < w - 1 else e
            q = [e, e, e, e]
            if b != t and d != f:
                q = [d if d == b else e, f if b == f else e, d if d == t else e, f if t == f else e]
            at = y * w * 4 + x * 2
            out[at], out[at + 1], out[at + w * 2], out[at + w * 2 + 1] = q
    big = Image.new("RGBA", (w * 2, h * 2))
    big.putdata(out)
    return big


def turns(img, angles):
    """The square image turned clockwise by each angle about its middle."""
    big = scale2x(scale2x(img))
    return [big.rotate(-a, Image.NEAREST).resize(img.size, Image.NEAREST) for a in angles]


class Atlas:
    """Trimmed pictures packed in rows."""

    def __init__(self, width=1024):
        self.width, self.x, self.y, self.row = width, 0, 0, 0
        self.placed = []

    def add(self, img):
        """Returns [x, y, width, height, left, top]: the place in the atlas and the offset from the anchor."""
        box = img.getchannel("A").getbbox()
        if box is None:
            return None
        piece = img.crop(box)
        if self.x + piece.width > self.width:
            self.x, self.y, self.row = 0, self.y + self.row + 1, 0
        self.placed.append((piece, self.x, self.y))
        rect = [self.x, self.y, piece.width, piece.height, box[0] - img.width // 2, box[1] - img.height // 2]
        self.x += piece.width + 1
        self.row = max(self.row, piece.height)
        return rect

    def save(self, path):
        out = Image.new("RGBA", (self.width, self.y + self.row))
        for piece, x, y in self.placed:
            out.paste(piece, (x, y))
        out.save(path)


def squared(img):
    out = Image.new("RGBA", (SIZE, SIZE))
    out.paste(img, (SIZE // 2 - ANCHOR[0], SIZE // 2 - ANCHOR[1]))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # The source looks down the screen, a quarter turn clockwise from east.
    angles = [360 * row / DIRECTIONS - 90 for row in range(DIRECTIONS)]
    meta = {"directions": DIRECTIONS, "gear_cell": GEAR_CELL, "gear_steps": GEAR_STEPS, "animations": {}}
    effects = Atlas()
    for armor, colors in ARMORS.items():
        atlas, rects = Atlas(), {}
        for name, (fps, loop, frames) in animations(colors).items():
            turned = [{key: turns(squared(frame[key]), angles) for key in ("under", "over")} for frame in frames]
            rects[name] = [[[atlas.add(t["under"][d]), atlas.add(t["over"][d])] for t in turned] for d in range(DIRECTIONS)]
            if armor != "ranger":
                continue
            # Where the gear goes and the effects do not depend on the armor.
            fx = [turns(squared(frame["fx"]), angles) if "fx" in frame else None for frame in frames]
            rows = []
            for d in range(DIRECTIONS):
                c, s = math.cos(math.radians(angles[d])), math.sin(math.radians(angles[d]))
                row = []
                for i, frame in enumerate(frames):
                    def gear(key):
                        x, y, own = frame[key]
                        dx, dy = x - ANCHOR[0], y - ANCHOR[1]
                        # The gear's own angle turns it from down toward the right, against the clock.
                        step = round((angles[d] - own) / 360 * GEAR_STEPS) % GEAR_STEPS
                        return [round(dx * c - dy * s), round(dx * s + dy * c), step]
                    entry = {"sword": gear("sword"), "shield": gear("shield"), "below": frame["below"]}
                    if fx[i]:
                        entry["fx"], entry["fx_above"] = effects.add(fx[i][d]), frame["fx_above"]
                    if "tint" in frame:
                        entry["tint"] = frame["tint"]
                    row.append(entry)
                rows.append(row)
            meta["animations"][name] = {"fps": fps, "loop": loop, "frames": rows}
        atlas.save(OUT / ("armor_%s.png" % armor))
        (OUT / ("armor_%s.json" % armor)).write_text(json.dumps(rects, separators=(",", ":")))
        print("armor", armor, "atlas", atlas.width, "x", atlas.y + atlas.row)
    for kind, names, draw in (("sword", SWORDS, sword), ("shield", SHIELDS, shield)):
        for name in names:
            sheet = Image.new("RGBA", (GEAR_CELL * 8, GEAR_CELL * (GEAR_STEPS // 8)))
            for i, img in enumerate(turns(draw(name), [360 * k / GEAR_STEPS for k in range(GEAR_STEPS)])):
                sheet.paste(img, (i % 8 * GEAR_CELL, i // 8 * GEAR_CELL))
            sheet.save(OUT / ("%s_%s.png" % (kind, name)))
    effects.save(OUT / "fx.png")
    (OUT / "hero.json").write_text(json.dumps(meta, separators=(",", ":")))


if __name__ == "__main__":
    main()
