import math, json, zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageChops

F = 112
OX, OY = 16, 10                      # offset of the 80px design inside the frame
OUT = (20,15,20,255)
CLOAK, LEATHER, SKIN = (52,88,62), (104,70,46), (196,146,112)
STEEL, GOLD, WOOD, BOOT = (150,156,168), (196,156,66), (132,92,56), (64,44,34)

def tone(c,d=0): return tuple(max(0,min(255,v+d)) for v in c)+(255,)

def part(img, color, shapes, depth=2):
    m = Image.new('L',(F,F)); d = ImageDraw.Draw(m)
    for kind, pts in shapes:
        (d.polygon if kind=='p' else d.ellipse)(pts, fill=255)
    img.paste(Image.new('RGBA',(F,F),OUT), (0,0), m.filter(ImageFilter.MaxFilter(3)))
    img.paste(Image.new('RGBA',(F,F),tone(color)), (0,0), m)
    img.paste(Image.new('RGBA',(F,F),tone(color,32)), (0,0), ImageChops.subtract(m, ImageChops.offset(m,depth,depth)))
    img.paste(Image.new('RGBA',(F,F),tone(color,-30)), (0,0), ImageChops.subtract(m, ImageChops.offset(m,-depth-1,-depth-1)))

def lines(img, color, *segs, width=1):
    d = ImageDraw.Draw(img)
    for s in segs: d.line(s, fill=color, width=width)

# Rest pose values; every animation frame overrides some of them
REST = dict(hand=(20,45), blade=0, shield=(61,50), twist=0, bob=0, lean=0,
            footL=0, footR=0, flow=0, spread=0, sway=0)

def draw(**kw):
    p = dict(REST); p.update(kw)
    img = Image.new('RGBA',(F,F))
    c, s = math.cos(math.radians(p['twist'])), math.sin(math.radians(p['twist']))
    def T(x, y, free=False):
        """Design coords -> frame coords, rotated with the torso."""
        dx, dy = x-40, y-38
        if not free: dy += p['lean']
        return (40+dx*c-dy*s+OX+p['sway'], 38+dx*s+dy*c+OY+p['bob'])
    def poly(color, pts, depth=2): part(img, color, [('p',[T(*q) for q in pts])], depth)
    def oval(color, x, y, rx, ry, depth=2):
        cx,cy = T(x,y); part(img, color, [('e',[cx-rx,cy-ry,cx+rx,cy+ry])], depth)
    def seg(color, *s_, width=1): lines(img, color, *[[T(*q) for q in l] for l in s_], width=width)

    # Boots
    for x, step in ((33.5,p['footL']), (46.5,p['footR'])):
        oval(BOOT, x, 52+step-p['bob'], 3.5, 5, 1)
    # Cloak trailing behind, its tips fluttering
    f, w = p['flow'], p['spread']
    poly(CLOAK, [(23-w,35),(27-w,22),(30-w/2+f,12-f/2),(34+f/2,16),(38+f,9+f/2),(43,16),(48+f,11-f/2),
                 (52+w/2,22),(57+w,35),(52,42),(28,42)], 3)
    seg(tone(CLOAK,-46), [(32+f/2,17),(34,34)], [(40+f/2,13),(40,33)], [(48+f/2,17),(46,34)])
    seg(tone(CLOAK,26), [(29,24),(31,36)], [(43+f/2,18),(43,32)])
    # Arms
    hx, hy = p['hand']; sx, sy = p['shield']
    def arm(a, b):
        dx,dy = b[0]-a[0], b[1]-a[1]; n = math.hypot(dx,dy) or 1
        nx,ny = -dy/n*4.2, dx/n*4.2
        poly(LEATHER, [(a[0]+nx,a[1]+ny),(b[0]+nx*.8,b[1]+ny*.8),(b[0]-nx*.8,b[1]-ny*.8),(a[0]-nx,a[1]-ny)])
    arm((28,35), (hx,hy)); arm((52,35), (sx-4,sy-3))
    # Sword: built along its own axis so it can swing freely
    ux, uy = math.sin(math.radians(p['blade'])), math.cos(math.radians(p['blade']))
    def B(l, o=0): return (hx+ux*l - uy*o, hy+uy*l + ux*o)
    poly((182,190,204), [B(3,-2.6),B(23,-2.2),B(29,0),B(23,2.2),B(3,2.6)])
    seg((236,242,250,255), [B(5,1),B(23,1)]); seg((116,122,140,255), [B(5,-1),B(22,-1)])
    poly(GOLD, [B(1,-6.5),B(4,-6.5),B(4,6.5),B(1,6.5)], 1)
    oval(LEATHER, hx, hy, 4.5, 4, 1)
    # Torso and shoulders
    oval(LEATHER, 40, 39, 15, 9, 3)
    for x in (28,52):
        oval(LEATHER, x, 36, 7, 8, 3)
        seg(tone(LEATHER,-44), [(x-4,35),(x+4,35)], [(x-4,39),(x+4,39)])
    # Hood and face
    poly(CLOAK, [(29,31),(34,25),(40,23),(46,25),(51,31),(50,44),(45,49),(35,49),(30,44)], 3)
    poly((30,22,22), [(34,44),(40,41),(46,44),(44,49),(36,49)], 1)
    seg(tone(SKIN), [(37,48),(43,48)], width=2)
    seg(tone(CLOAK,-46), [(40,25),(40,40)])
    # Round shield on the left arm
    oval(STEEL, sx, sy, 10, 11); oval(WOOD, sx, sy, 7, 8)
    seg(tone(WOOD,-44), [(sx-3,sy-7),(sx-3,sy+7)], [(sx+3,sy-7),(sx+3,sy+7)])
    oval(STEEL, sx, sy, 3, 3, 1)
    return img

ANIM = {}
def add(name, frames, fps, loop): ANIM[name] = (frames, fps, loop)

# Idle: slow breathing
add('idle', [draw(), draw(bob=.6, flow=.5), draw(bob=1.2, flow=1, spread=1, shield=(61,50.5)), draw(bob=.6, flow=.5)], 5, True)

# Walk: alternating feet, body sways, cloak flaps
walk = []
for i in range(8):
    a = i/8*2*math.pi; s = math.sin(a)
    walk.append(draw(footL=s*6, footR=-s*6, twist=s*6, sway=s*1.2, bob=-abs(math.cos(a))*1.5,
                     hand=(20,45-s*4), blade=s*6, shield=(61,50+s*3),
                     flow=math.sin(a*2)*3, spread=1+abs(s)*2))
add('walk', walk, 11, True)

# Attack: a horizontal slash in front, sweeping from one side to the other
def hand_at(a, r=19):
    return (40+math.sin(math.radians(a))*r, 39+math.cos(math.radians(a))*r)

def trail(img, a0, a1, alpha):
    layer = Image.new('RGBA',(F,F)); d = ImageDraw.Draw(layer)
    cx, cy = 40+OX, 39+OY
    for r_in, r_out, col, k in ((31,48,(170,215,255),.35), (39,48,(215,238,255),.7), (45,48,(255,255,255),1)):
        pts = []
        steps = 14
        for i in range(steps+1):
            a = math.radians(a0+(a1-a0)*i/steps)
            pts.append((cx+math.sin(a)*r_out, cy+math.cos(a)*r_out))
        for i in range(steps, -1, -1):
            t = i/steps; a = math.radians(a0+(a1-a0)*t)
            r = r_out-(r_out-r_in)*t          # thin at the tail, wide at the blade
            pts.append((cx+math.sin(a)*r, cy+math.cos(a)*r))
        d.polygon(pts, fill=col+(int(alpha*k),))
    layer.alpha_composite(img)
    return layer

def swing(a, lag=None, alpha=200, **kw):
    body = draw(hand=hand_at(a), blade=a, **kw)
    return body if lag is None else trail(body, lag, a, alpha)

add('attack', [
    swing(-78, twist=8, shield=(62,48)),
    swing(-118, twist=20, shield=(58,54), lean=-1, spread=2),           # wind-up
    swing(-60, lag=-115, twist=8, shield=(61,49), lean=2, flow=2),
    swing(0, lag=-105, twist=-4, shield=(63,44), lean=4, flow=3, spread=3),
    swing(62, lag=-70, twist=-16, shield=(63,40), lean=3, flow=2, spread=3),
    swing(108, lag=5, alpha=170, twist=-22, shield=(62,38), lean=2, spread=2),
    swing(112, lag=75, alpha=80, twist=-18, shield=(62,40), lean=1, spread=1),
    draw(hand=(28,54), blade=30, twist=-5, shield=(61,47)),
], 16, False)

# Block: shield swings to the front, sparks on impact
def sparks(img, k):
    d = ImageDraw.Draw(img); cx, cy = 42+OX, 63+OY
    for i, a in enumerate((-80,-45,-10,25,60,95)):
        ux, uy = math.sin(math.radians(a)), math.cos(math.radians(a))
        r0, r1 = 6+k*4, 12+k*5+(i%2)*3
        d.line([cx+ux*r0, cy+uy*r0, cx+ux*r1, cy+uy*r1], fill=(255,236,150,255-k*90), width=2 if k==0 else 1)
    return img

guard = dict(hand=(18,40), blade=-25, twist=4)
add('block', [
    draw(shield=(55,55), twist=2),
    draw(shield=(45,57), lean=1, **guard),
    sparks(draw(shield=(43,54), lean=-3, spread=2, flow=-2, **guard), 0),
    sparks(draw(shield=(44,55), lean=-1, spread=1, **guard), 1),
    draw(shield=(45,57), lean=0, **guard),
], 12, False)

# Death: stagger, drop the gear, collapse under the cloak
def fallen(t):
    """The hero falls forward: boots at the top, head towards the bottom."""
    img = Image.new('RGBA',(F,F)); d = ImageDraw.Draw(img)
    cx, cy = 56, 50
    # Blood pool growing under the body
    if t > 0:
        for grow, col in ((2,(70,6,12,255)), (0,(118,14,20,255))):
            d.ellipse([cx-17*t-grow, cy+6-11*t-grow, cx+17*t+grow, cy+6+13*t+grow], fill=col)
    # Sword and shield slide away from the body
    a = math.radians(-35-65*t)
    hx, hy = cx-19-7*t, cy+9+6*t
    ux, uy = math.sin(a), math.cos(a)
    def B(l,o=0): return (hx+ux*l-uy*o, hy+uy*l+ux*o)
    part(img, (182,190,204), [('p',[B(3,-2.6),B(23,-2.2),B(29,0),B(23,2.2),B(3,2.6)])])
    part(img, GOLD, [('p',[B(1,-6.5),B(4,-6.5),B(4,6.5),B(1,6.5)])], 1)
    part(img, LEATHER, [('p',[B(-6,-1.6),B(1,-1.6),B(1,1.6),B(-6,1.6)])], 1)
    sx, sy = cx+23+8*t, cy+10+6*t
    part(img, STEEL, [('e',[sx-10,sy-9,sx+10,sy+9])]); part(img, WOOD, [('e',[sx-7,sy-6,sx+7,sy+6])])
    part(img, STEEL, [('e',[sx-3,sy-3,sx+3,sy+3])], 1)
    # Legs
    for side in (-1,1):
        x = cx+side*(6+3*t)
        part(img, LEATHER, [('p',[(cx+side*2,cy-10),(cx+side*9,cy-10),(x+4,cy-24-3*t),(x-4,cy-24-3*t)])])
        part(img, BOOT, [('e',[x-4,cy-31-3*t,x+4,cy-21-3*t])], 1)
    # Arms flung forward
    for side in (-1,1):
        ex, ey = cx+side*(18+3*t), cy+12+5*t
        part(img, LEATHER, [('p',[(cx+side*9,cy-2),(cx+side*13,cy+4),(ex,ey+3),(ex+side*3,ey-3)])])
        part(img, SKIN, [('e',[ex-3,ey-3,ex+3,ey+3])], 1)
    # Hood, then the cloak covering the back
    part(img, CLOAK, [('e',[cx-9,cy+7+3*t,cx+9,cy+24+3*t])], 3)
    w = 13+5*t
    part(img, CLOAK, [('p',[(cx-9,cy+9),(cx-w,cy-4),(cx-w+2,cy-17),(cx-7,cy-12),(cx-2,cy-19),(cx+4,cy-13),
                             (cx+w-3,cy-18),(cx+w,cy-3),(cx+9,cy+9),(cx,cy+13)])], 3)
    lines(img, tone(CLOAK,-46), [(cx-4,cy+7),(cx-w+4,cy-12)], [(cx,cy+8),(cx-1,cy-13)], [(cx+4,cy+7),(cx+w-4,cy-12)])
    return img

hurt = draw(lean=-4, twist=-10, spread=2, shield=(64,46), hand=(17,41), blade=-30)
red = Image.new('RGBA',(F,F),(230,50,40,255)); red.putalpha(hurt.getchannel('A'))
add('death', [
    Image.blend(hurt, red, .6),
    draw(lean=-6, twist=12, spread=3, flow=-3, shield=(68,52), hand=(14,47), blade=-55, footL=3),
    draw(lean=3, bob=3, twist=-8, spread=5, shield=(70,58), hand=(16,55), blade=-70, footL=4, footR=3),
    fallen(0), fallen(.4), fallen(.75), fallen(1),
], 9, False)

# Export
def shadow_of(sp, dx=5, dy=7):
    m = sp.getchannel('A').point(lambda v: 255 if v > 200 else 0)
    core = Image.new('L',(F,F)); core.paste(m,(dx,dy))
    a = ImageChops.lighter(core.point(lambda v: v*130//255), core.filter(ImageFilter.MaxFilter(5)).point(lambda v: v*60//255))
    out = Image.new('RGBA',(F,F),(8,7,10,0)); out.putalpha(a); return out

cols = max(len(v[0]) for v in ANIM.values())
plain = Image.new('RGBA',(cols*F, len(ANIM)*F)); shadow = plain.copy()
meta = {"frameWidth":F, "frameHeight":F, "anchor":[56,48], "animations":{}}
for row,(name,(frames,fps,loop)) in enumerate(ANIM.items()):
    for i,fr in enumerate(frames):
        plain.alpha_composite(fr,(i*F,row*F)); shadow.alpha_composite(shadow_of(fr),(i*F,row*F))
    meta["animations"][name] = {"row":row,"frames":len(frames),"fps":fps,"loop":loop}
sheet = shadow.copy(); sheet.alpha_composite(plain)
sheet.save('hero_sheet.png'); plain.save('hero_noshadow.png'); shadow.save('hero_shadow.png')
json.dump(meta, open('hero_sheet.json','w'), indent=2)

bg = Image.open('../pixel/camp_hd.png').convert('RGBA').crop((890,300,1050,430))
def shot(fr):
    im = bg.copy(); x, y = 24, 12
    im.alpha_composite(shadow_of(fr),(x,y)); im.alpha_composite(fr,(x,y))
    return im.resize((960,780), Image.NEAREST).convert('RGB')
seq, dur = [], []
for name, times, pause in (('idle',2,0),('walk',3,0),('idle',1,0),('attack',1,350),('attack',1,500),('block',1,600),('death',1,1600)):
    frames, fps, _ = ANIM[name]
    for _ in range(times):
        for fr in frames: seq.append(shot(fr)); dur.append(int(1000/fps))
    if pause: dur[-1] = pause
seq[0].save('hero_demo.gif', save_all=True, append_images=seq[1:], duration=dur, loop=0)

prev = Image.new('RGBA', sheet.size, (96,88,78,255)); prev.alpha_composite(sheet)
prev.resize((sheet.width*2, sheet.height*2), Image.NEAREST).save('sheet_preview.png')
with zipfile.ZipFile('hero_sprite.zip','w') as z:
    for f in ('hero_sheet.png','hero_noshadow.png','hero_shadow.png','hero_sheet.json'): z.write(f)
    for name,(frames,_,_) in ANIM.items():
        for i,fr in enumerate(frames):
            fr.save('f.png'); z.write('f.png', f'frames/{name}_{i:02d}.png')
