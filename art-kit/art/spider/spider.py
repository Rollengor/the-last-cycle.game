from PIL import Image, ImageDraw, ImageChops
import math, random, json, zipfile

F = 96
CX, CY = 48, 46
OUT = (14,10,18,255)
BODY = [(24,19,28),(38,30,42),(54,43,56),(74,59,72),(100,82,94),(134,114,122)]
MARK = [(110,22,30),(170,34,38),(224,70,52)]
BLOOD = [(70,6,12,255),(108,10,18,255),(150,18,26,255),(196,52,52,255)]

# Right side legs: hip, knee, foot relative to the anchor (front legs point down)
LEGS_R = [((5,8),(17,20),(14,34)), ((7,5),(24,10),(31,21)),
          ((7,1),(25,-6),(33,1)),  ((5,-2),(19,-19),(24,-31))]
LEGS = [[(s*x,y) for x,y in leg] for s in (-1,1) for leg in LEGS_R]   # 0-3 left, 4-7 right

def mix(a,b,t): return a+(b-a)*t

def new(): return Image.new('RGBA',(F,F))

def blob(img, cx, cy, rx, ry, pal=BODY, seed=1):
    """Shaded, outlined ellipse lit from the top-left with short hairs."""
    g = random.Random(seed)
    grain = {}
    for y in range(int(cy-ry)-2, int(cy+ry)+3):
        for x in range(int(cx-rx)-2, int(cx+rx)+3):
            if not (0<=x<F and 0<=y<F): continue
            u,v = (x-cx)/rx, (y-cy)/ry
            d = math.hypot(u,v)
            n = grain.setdefault((x-int(cx), y-int(cy)), random.Random((x-int(cx))*131+(y-int(cy))*17+seed).random())
            if d <= 1:
                lv = 2.1 - (u+v)*1.5 + (1-d*d)*.8 + (n-.5)*1.3
                img.putpixel((x,y), pal[max(0,min(len(pal)-1,round(lv)))]+(255,))
            elif d <= 1+1.3/min(rx,ry):
                img.putpixel((x,y), OUT)

def limb(d, pts, widths, light=4):
    for (a,b),w in zip(zip(pts,pts[1:]), widths):
        d.line([a,b], fill=OUT, width=w+2)
        d.ellipse([b[0]-(w+1)/2,b[1]-(w+1)/2,b[0]+(w+1)/2,b[1]+(w+1)/2], fill=OUT)
    for (a,b),w in zip(zip(pts,pts[1:]), widths):
        d.line([a,b], fill=BODY[2]+(255,), width=w)
        d.line([(a[0]-.5,a[1]-1),(b[0]-.5,b[1]-1)], fill=BODY[light]+(255,), width=1)
    for p in pts[1:-1]:   # joints
        d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2], fill=BODY[3]+(255,), outline=OUT)
        d.point((p[0]-1,p[1]-1), fill=MARK[1]+(255,))

def spider(scale=1.0, offs=None, dx=0, dy=0, ang=0, fang=0.0, rear=0.0, eyes=1.0, legs=range(8)):
    """offs: per-leg (knee_dx, knee_dy, foot_dx, foot_dy)."""
    img = new(); d = ImageDraw.Draw(img)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(x,y):
        x, y = x*scale, y*scale
        return (round(CX+dx+x*c-y*s), round(CY+dy+x*s+y*c))
    for i in legs:
        hip, knee, foot = LEGS[i]
        o = offs[i] if offs else (0,0,0,0)
        front = i%4==0
        k = (knee[0]+o[0], knee[1]+o[1]); f = (foot[0]+o[2], foot[1]+o[3])
        w = 3
        if front and rear:       # raised front legs look bigger and pull inward
            side = -1 if i<4 else 1
            k = (mix(k[0], side*19, rear), mix(k[1], 12, rear))
            f = (mix(f[0], side*25, rear), mix(f[1], 25, rear))
            w = 3 + round(rear*2)
        limb(d, [P(*hip), P(*k), P(*f)], [max(1,round(w*scale)), max(1,round((w-1)*scale))])
    # Pedipalps and fangs
    for side in (-1,1):
        limb(d, [P(side*3,12), P(side*7,17), P(side*(5+fang),21)], [2,2])
        limb(d, [P(side*2.5,13), P(side*(3+fang*2.5),18)], [3])
        tip = [P(side*(3+fang*2.5),19), P(side*(2+fang*3),22), P(side*(.8+fang*1.5),23.5)]
        d.line(tip, fill=OUT, width=3); d.line(tip, fill=(232,224,196,255), width=1)
    r = lambda v: max(1.2, v*scale)
    blob(img, *P(0,7), r(8), r(8.5), seed=3)        # cephalothorax
    blob(img, *P(0,-10), r(12), r(14), seed=9)      # abdomen
    d = ImageDraw.Draw(img)
    if scale > .7:    # red hourglass marking
        d.polygon([P(-5,-19),P(5,-19),P(0,-12)], fill=MARK[1]+(255,), outline=MARK[0]+(255,))
        d.polygon([P(0,-11),P(5,-3),P(-5,-3)], fill=MARK[1]+(255,), outline=MARK[0]+(255,))
        d.line([P(-3,-18),P(0,-14)], fill=MARK[2]+(255,))
    if eyes > 0:      # only the glint of the eyes is visible from above
        col = (255,60,50,255) if eyes > .5 else (120,30,34,255)
        for ex,ey in ((-2,13),(2,13),(-5,11),(5,11)):
            x,y = P(ex,ey)
            d.rectangle([x-(abs(ex)<3),y,x,y+(abs(ex)<3)], fill=col)
    return img

def hole(r):
    img = new(); d = ImageDraw.Draw(img)
    if r < 1: return img
    for k,col in ((1.25,(74,58,46,255)),(1.08,(40,30,28,255)),(.92,(8,6,10,255)),(.6,(0,0,0,255))):
        d.ellipse([CX-r*k,CY-r*k*.75,CX+r*k,CY+r*k*.75], fill=col)
    g = random.Random(4)
    for i in range(14):
        a = i*6.283/14+g.uniform(-.2,.2); q = g.uniform(1.25,1.55)
        x,y = CX+math.cos(a)*r*q, CY+math.sin(a)*r*q*.75
        d.rectangle([x,y,x+g.choice((1,2)),y+1], fill=(98,80,62,255), outline=(30,22,22,255))
    return img

def clip_to_hole(sp, r):
    m = Image.new('L',(F,F)); ImageDraw.Draw(m).ellipse([CX-r*.92,CY-r*.69,CX+r*.92,CY+r*.69], fill=255)
    out = new(); out.paste(sp, (0,0), ImageChops.multiply(m, sp.getchannel('A')))
    return out

def stack(*layers):
    img = new()
    for l in layers: img.alpha_composite(l)
    return img

ANIM = {}

# 1. Spawn: a hole opens, the spider crawls out, the hole closes
sp = [hole(6), hole(14)]
peek = [None]*8
def legs_off(a): return [(0,0,0,0) if i not in a else (0,3,0,6) for i in range(8)]
sp.append(stack(hole(19), clip_to_hole(spider(.45, dy=-2), 19)))
sp.append(stack(hole(21), clip_to_hole(spider(.65, legs_off((0,4)), dy=1), 21)))
# Front legs grab the rim before the body is out
sp.append(stack(hole(21), spider(.75, legs_off((0,4)), dy=2)))
sp.append(stack(hole(18), spider(.9, legs_off((1,6)), dy=-1)))
sp.append(stack(hole(11), spider()))
sp.append(stack(hole(5), spider()))
sp.append(spider())
ANIM['spawn'] = (sp, 9, False)

# 2. Idle: stands completely still
ANIM['idle'] = ([spider()], 1, True)

# 3. Walk: alternating tetrapod gait
walk = []
for n in range(8):
    offs = []
    for i in range(8):
        group = (i%4 + (i>=4)) % 2
        ph = n/8*6.283 + group*math.pi
        step, lift = math.sin(ph)*5, max(0, math.cos(ph))
        side = -1 if i<4 else 1
        offs.append((-side*lift*1.5, step*.5, -side*lift*3, step))
    walk.append(spider(offs=offs, dx=round(math.sin(n/8*6.283)), ang=math.sin(n/8*6.283)*3))
ANIM['walk'] = (walk, 12, True)

# 4. Attack: rear up, lunge, bite
def bite_fx(k):
    img = new(); d = ImageDraw.Draw(img)
    if k < 2:
        for off in (-8,0,8):
            d.arc([32+off*.3,58+off*.5,64+off*.3,82+off*.5], 25+k*15, 155-k*15, fill=(255,240,220,255-k*90), width=2)
    g = random.Random(8)
    for i in range(16):
        a = g.uniform(.15,2.99); dist = g.uniform(5,12)+k*5
        x,y = 48+math.cos(a)*dist, 70+math.sin(a)*dist*.7
        s = 2 if i%3==0 and k<2 else 1
        d.rectangle([x,y,x+(s-1),y+(s-1)], fill=(130,230,70,255-k*55))
    return img

ANIM['attack'] = ([
    spider(dy=-2, fang=.3),
    spider(dy=-5, rear=.5, fang=.7),
    spider(dy=-7, rear=1, fang=1),
    spider(dy=3, rear=.6, fang=1.2),
    stack(spider(dy=10, fang=1.2, rear=.2), bite_fx(0)),
    stack(spider(dy=10, fang=0), bite_fx(1)),
    stack(spider(dy=5), bite_fx(2)),
    spider(dy=1),
], 14, False)

# 5. Death: legs torn off, body in a pool of blood
def pool(t):
    img = new(); d = ImageDraw.Draw(img)
    if t <= 0: return img
    g = random.Random(12)
    spots = [(0,1,28,23)] + [(math.cos(i*.9)*24, math.sin(i*.9)*19, g.uniform(5,10), g.uniform(4,8)) for i in range(7)]
    for grow,col in ((1.5,BLOOD[0]),(0,BLOOD[1]),(-3,BLOOD[2])):
        for x,y,rx,ry in spots:
            a,b = rx*t+grow, ry*t+grow*.8
            if a>0 and b>0: d.ellipse([CX+x*t-a,CY+y*t-b,CX+x*t+a,CY+y*t+b], fill=col)
    for i in range(22):
        a = g.uniform(0,6.283); q = g.uniform(24,40)*min(1,t*1.4)
        x,y = CX+math.cos(a)*q, CY+math.sin(a)*q*.85; s = g.choice((0,1,1,2))
        d.ellipse([x-s,y-s,x+s,y+s], fill=BLOOD[1])
    d.arc([CX-14*t,CY-11*t,CX+4*t,CY+5*t], 190, 260, fill=BLOOD[3], width=1)
    return img

TORN = (0,2,5,7)                     # legs that get ripped off
FLY = {0:(-13,9,70), 2:(-9,-4,-55), 5:(10,5,-80), 7:(9,-6,115)}

def severed(t):
    img = new(); d = ImageDraw.Draw(img)
    for i in TORN:
        hip,knee,foot = LEGS[i]
        fx,fy,rot = FLY[i]
        mx,my = (hip[0]+knee[0]+foot[0])/3, (hip[1]+knee[1]+foot[1])/3
        a = math.radians(rot*t); c,s = math.cos(a), math.sin(a)
        def P(p):
            x,y = p[0]-mx, p[1]-my
            return (round(min(F-4,max(3,CX+mx+fx*t+x*c-y*s))),
                    round(min(F-4,max(3,CY+my+fy*t+x*s+y*c-math.sin(math.pi*t)*8))))
        limb(d, [P(hip),P(knee),P(foot)], [3,2])
        x,y = P(hip)
        d.ellipse([x-2,y-2,x+2,y+2], fill=BLOOD[2], outline=BLOOD[0])
    return img

# Curled posture of the legs that stay attached
CURL = [(0,0,0,0)]*8
for i,o in {1:(2,4,19,-3), 3:(-1,6,-11,13), 4:(-3,-4,-10,-19), 6:(-4,1,-21,-5)}.items(): CURL[i] = o

def corpse(t, eyes):
    offs = [tuple(v*t for v in o) for o in CURL]
    img = spider(offs=offs, ang=14*t, eyes=eyes, legs=[i for i in range(8) if i not in TORN])
    d = ImageDraw.Draw(img)
    if t > .4:       # wound on the abdomen
        d.polygon([(45,31),(50,35),(48,38),(54,42),(52,44),(46,39),(47,36)], fill=BLOOD[2], outline=BLOOD[0])
        d.line([(47,34),(50,39)], fill=BLOOD[3])
    return img

def burst(k):
    img = new(); d = ImageDraw.Draw(img); g = random.Random(31)
    for i in range(26):
        a = g.uniform(0,6.283); q = g.uniform(6,16)+k*9
        x,y = CX+math.cos(a)*q, CY+math.sin(a)*q*.8; s = g.choice((1,1,2,3))-k
        if s>0: d.ellipse([x-s/2,y-s/2,x+s/2+1,y+s/2+1], fill=BLOOD[2], outline=BLOOD[0])
    return img

flash = spider(dy=-3, rear=.4, fang=1)
white = new(); white.paste((255,230,225,255), (0,0), flash.getchannel('A'))
death = [Image.blend(flash, white, .7),
         stack(pool(.15), severed(.2), corpse(.15,1), burst(0)),
         stack(pool(.35), severed(.55), corpse(.4,1), burst(1)),
         stack(pool(.55), severed(.85), corpse(.65,.4), burst(2)),
         stack(pool(.7), severed(1), corpse(.85,.4)),
         stack(pool(.82), severed(1), corpse(1,0)),
         stack(pool(.92), severed(1), corpse(1,0)),
         stack(pool(1), severed(1), corpse(1,0))]
ANIM['death'] = (death, 10, False)

cols = max(len(v[0]) for v in ANIM.values())
sheet = Image.new('RGBA', (cols*F, len(ANIM)*F))
meta = {"frameWidth":F, "frameHeight":F, "anchor":[CX,CY], "animations":{}}
for row,(name,(frames,fps,loop)) in enumerate(ANIM.items()):
    for i,fr in enumerate(frames): sheet.alpha_composite(fr,(i*F,row*F))
    meta["animations"][name] = {"row":row,"frames":len(frames),"fps":fps,"loop":loop}
sheet.save('spider_sheet.png')
json.dump(meta, open('spider_sheet.json','w'), indent=2)

def on_bg(fr):
    bg = Image.new('RGBA',(F,F),(112,100,92,255)); bg.alpha_composite(fr)
    return bg.convert('RGB').resize((F*4,F*4), Image.NEAREST)

seq,dur = [],[]
def play(name, times=1, hold=None):
    frames,fps,_ = ANIM[name]
    for _ in range(times):
        for fr in frames: seq.append(on_bg(fr)); dur.append(hold or int(1000/fps))
play('spawn'); play('idle', hold=900); play('walk',3); play('idle', hold=500); play('attack'); play('idle', hold=600); play('death')
dur[-1] = 1800
seq[0].save('spider_demo.gif', save_all=True, append_images=seq[1:], duration=dur, loop=0)
prev = Image.new('RGBA', sheet.size, (112,100,92,255)); prev.alpha_composite(sheet)
prev.resize((sheet.width*2, sheet.height*2), Image.NEAREST).save('sheet_preview.png')
with zipfile.ZipFile('spider_sprite.zip','w') as z:
    z.write('spider_sheet.png'); z.write('spider_sheet.json')
    for name,(frames,_,_) in ANIM.items():
        for i,fr in enumerate(frames):
            fr.save('f.png'); z.write('f.png', f'frames/{name}_{i:02d}.png')
