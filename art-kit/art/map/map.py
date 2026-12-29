from PIL import Image, ImageDraw, ImageFilter
import math, random, json, zipfile

W, H, T = 1024, 576, 32
rng = random.Random(11)
OUT = (34,27,36,255)

def layer(): return Image.new('RGBA',(W,H))
def shade(c, d): return tuple(max(0,min(255,v+d)) for v in c[:3])+(255,)

ground, shadows, objects, canopy = layer(), layer(), layer(), layer()
g, sh, ob = ImageDraw.Draw(ground), ImageDraw.Draw(shadows), ImageDraw.Draw(objects)
solid = []          # collision rectangles

# ---------- water ----------
g.rectangle([0,0,W,H], fill=(62,88,106,255))
for _ in range(2600):
    x,y = rng.randrange(W), rng.randrange(H); l = rng.randint(3,12)
    g.line([x,y,x+l,y], fill=rng.choice([(72,101,119),(54,77,96),(92,122,137)]))

# ---------- island ----------
L,Tp,R,B = 56,32,968,536
for grow,col in ((16,(96,128,142)),(10,(140,168,176)),(6,(70,62,66)),(3,(120,108,100))):
    for x in range(L, R+1, 8):
        for y in (Tp,B):
            r = grow+rng.randint(0,4); g.ellipse([x-r,y-r,x+r,y+r], fill=col+(255,))
    for y in range(Tp, B+1, 8):
        for x in (L,R):
            r = grow+rng.randint(0,4); g.ellipse([x-r,y-r,x+r,y+r], fill=col+(255,))
    g.rectangle([L,Tp,R,B], fill=col+(255,))

# ---------- paving ----------
def paving(x0,y0,x1,y1,size,base,var=9):
    g.rectangle([x0,y0,x1,y1], fill=shade(base,-34))
    for y in range(y0,y1,size):
        for x in range(x0,x1,size):
            c = shade(base, rng.randint(-var,var))
            xe,ye = min(x+size-2,x1), min(y+size-2,y1)
            g.rectangle([x,y,xe,ye], fill=c)
            g.line([x,y,xe,y], fill=shade(c,14)); g.line([x,y,x,ye], fill=shade(c,8))
            for _ in range(size//4):
                g.point((rng.randint(x,xe), rng.randint(y,ye)), fill=shade(c,rng.choice((-22,-12,12))))
paving(L,Tp,R,B,16,(176,173,162))

def cracks(n):
    for _ in range(n):
        x,y = rng.randrange(L+10,R-10), rng.randrange(Tp+10,B-10); pts=[(x,y)]
        for _ in range(rng.randint(3,7)):
            x += rng.randint(-6,6); y += rng.randint(2,6); pts.append((x,y))
        g.line(pts, fill=(120,116,110,255))
cracks(60)
def tuft(x,y,n=10):
    for _ in range(n):
        px,py = x+rng.randint(-8,8), y+rng.randint(-5,5)
        c = rng.choice([(88,116,48),(112,140,54),(66,90,40)])
        g.line([px,py,px+rng.randint(-1,1),py-rng.randint(1,3)], fill=c+(255,))
for _ in range(190): tuft(rng.randrange(L,R), rng.randrange(Tp,B), rng.randint(3,9))
for _ in range(240):
    x,y = rng.randrange(L,R), rng.randrange(Tp,B); s = rng.choice((1,1,2,3))
    g.ellipse([x-s,y-s,x+s,y+s], fill=(150,144,134,255), outline=(98,92,90,255))

def drop(x0,y0,x1,y1,dx=10,dy=12):
    sh.polygon([(x0,y0),(x1,y0),(x1+dx,y0+dy),(x1+dx,y1+dy),(x0+dx,y1+dy),(x0,y1)], fill=(24,18,34,95))

# ---------- walls ----------
def wall(x0,y0,x1,y1):
    drop(x0,y0,x1,y1,6,8)
    ob.rectangle([x0-1,y0-1,x1+1,y1+1], fill=OUT)
    horiz = (x1-x0) >= (y1-y0)
    for i in range(0, max(x1-x0,y1-y0), 12):
        c = shade((150,138,120), rng.randint(-14,14))
        r = [x0+i,y0,min(x1,x0+i+10),y1] if horiz else [x0,y0+i,x1,min(y1,y0+i+10)]
        ob.rectangle(r, fill=c); ob.line([r[0],r[1],r[2],r[1]], fill=shade(c,34))
        ob.line([r[0],r[3],r[2],r[3]], fill=shade(c,-30))
    solid.append([x0,y0,x1-x0,y1-y0])

def room(x0,y0,x1,y1,floor,size,doors=()):
    """Roofless room; doors = list of (side, offset, width)."""
    paving(x0,y0,x1,y1,size,floor)
    for side,(ax,ay,bx,by) in dict(n=(x0,y0,x1,y0+8), s=(x0,y1-8,x1,y1),
                                   w=(x0,y0,x0+8,y1), e=(x1-8,y0,x1,y1)).items():
        gaps = sorted((o,w) for s,o,w in doors if s==side)
        horiz = side in 'ns'; start = ax if horiz else ay; end = bx if horiz else by
        for o,w in gaps+[(end,0)]:
            stop = min(end, (ax if horiz else ay)+o) if w else end
            if stop-start > 3:
                wall(start,ay,stop,by) if horiz else wall(ax,start,bx,stop)
            start = stop+w

# ---------- roofs ----------
def roof(x0,y0,x1,y1,base,style='plank'):
    drop(x0,y0,x1,y1,14,18)
    ob.rectangle([x0-2,y0-2,x1+2,y1+2], fill=OUT)
    w,h = x1-x0, y1-y0
    if style=='barrel':          # rounded roof, ribs across
        for x in range(x0,x1+1):
            k = math.sin(math.pi*(x-x0)/w)
            ob.line([x,y0,x,y1], fill=shade(base, int(k*55-28-(x-x0)/w*18)))
        for y in range(y0+9,y1,13):
            ob.line([x0,y,x1,y], fill=shade(base,-44)); ob.line([x0,y+1,x1,y+1], fill=shade(base,24))
    else:                        # two slopes with a ridge
        mid = x0+w//2
        for y in range(y0,y1,7):
            off = rng.randint(0,9)
            for a,b,light in ((x0,mid,16),(mid,x1,-20)):
                c = shade(base, light+rng.randint(-7,7))
                ob.rectangle([a,y,b,min(y+6,y1)], fill=c)
                ob.line([a,y,b,y], fill=shade(c,18)); ob.line([a,min(y+6,y1),b,min(y+6,y1)], fill=shade(c,-34))
                if style=='plank':
                    for x in range(a+off,b,17): ob.line([x,y,x,min(y+6,y1)], fill=shade(c,-28))
                else:
                    for x in range(a+off,b,8): ob.line([x,y+3,x,min(y+6,y1)], fill=shade(c,-28))
        ob.rectangle([mid-3,y0,mid+3,y1], fill=shade(base,30), outline=OUT)
    ob.rectangle([x0,y0,x1,y0+3], fill=shade(base,-34)); ob.rectangle([x0,y1-3,x1,y1], fill=shade(base,-46))
    for _ in range(w*h//500):    # moss and wear
        x,y = rng.randint(x0+2,x1-4), rng.randint(y1-14 if rng.random()<.6 else y0+2, y1-4)
        ob.rectangle([x,y,x+rng.randint(1,3),y+1], fill=rng.choice([(96,118,60),(70,92,46),shade(base,-30)]))
    solid.append([x0,y0,w,h])

# ---------- props ----------
def box(x,y,s=18,base=(150,108,66)):
    drop(x,y,x+s,y+s,5,6); ob.rectangle([x,y,x+s,y+s], fill=shade(base,0), outline=OUT)
    ob.rectangle([x+3,y+3,x+s-3,y+s-3], outline=shade(base,-40))
    ob.line([x+3,y+s-3,x+s-3,y+3], fill=shade(base,-40), width=2); ob.line([x+1,y+1,x+s-1,y+1], fill=shade(base,36))
    solid.append([x,y,s,s])
def barrel(x,y,r=9):
    sh.ellipse([x-r+5,y-r+6,x+r+5,y+r+6], fill=(24,18,34,95))
    ob.ellipse([x-r,y-r,x+r,y+r], fill=(116,80,52,255), outline=OUT)
    ob.ellipse([x-r+3,y-r+3,x+r-3,y+r-3], fill=(152,110,68,255), outline=(70,62,66,255))
    ob.line([x-r+4,y,x+r-4,y], fill=(112,78,50,255)); solid.append([x-r,y-r,2*r,2*r])
def table(x,y,w,h):
    drop(x,y,x+w,y+h,6,7); ob.rectangle([x,y,x+w,y+h], fill=(132,94,60,255), outline=OUT)
    for i in range(y+5,y+h,6): ob.line([x+1,i,x+w-1,i], fill=(100,70,48,255))
    ob.line([x+1,y+1,x+w-1,y+1], fill=(180,138,92,255)); solid.append([x,y,w,h])
def sigil(x,y,r):
    for k,c in ((1,(92,78,62)),(.86,(170,148,104)),(.62,(112,96,72)),(.3,(186,164,116))):
        g.ellipse([x-r*k,y-r*k,x+r*k,y+r*k], fill=c+(255,), outline=(70,58,50,255))
    for i in range(8):
        a = i*math.pi/4
        g.line([x+math.cos(a)*r*.3,y+math.sin(a)*r*.3,x+math.cos(a)*r*.84,y+math.sin(a)*r*.84], fill=(66,54,46,255), width=2)
    g.ellipse([x-4,y-4,x+4,y+4], fill=(70,200,205,255))
def rubble(x,y,n=9):
    for _ in range(n):
        px,py = x+rng.randint(-14,14), y+rng.randint(-10,10); s = rng.randint(3,7)
        pts = [(px-s,py),(px-s//2,py-s+1),(px+s,py-s//2),(px+s-1,py+s//2),(px,py+s-1)]
        sh.polygon([(a+3,b+4) for a,b in pts], fill=(24,18,34,95))
        ob.polygon(pts, fill=shade((142,136,128),rng.randint(-20,16)), outline=OUT)
        ob.line([pts[0],pts[1],pts[2]], fill=(196,190,178,255))

# ---------- layout ----------
# north-west: walled garden hall
room(120,48,344,216,(160,146,122),24, [('s',96,44),('e',60,36)])
sigil(232,132,30)
for p in ((134,62),(134,84),(156,62)): box(*p)
barrel(322,68); barrel(322,90); tuft(140,195,60); tuft(320,200,60)
roof(64,40,116,132,(146,108,76),'barrel')
roof(264,40,330,94,(112,112,120),'tile')
# north: long house and hall
roof(540,44,640,124,(124,122,132),'barrel')
paving(652,56,720,148,12,(156,128,104))
roof(588,150,736,238,(98,112,136),'tile')
# north-east: tavern
room(776,48,944,200,(150,118,88),14, [('s',64,40),('w',96,36)])
table(836,104,48,32)
for x,y in ((848,88),(872,88),(848,150),(872,150),(818,120),(902,120)): barrel(x,y,8)
box(794,66,22); box(820,66,18); box(908,168,20)
room(808,208,944,304,(168,160,146),20, [('w',36,32),('s',56,30)])
table(880,224,44,20); barrel(830,284); box(912,276,16)
# centre: twin roofed building
roof(372,226,448,296,(128,96,80),'plank'); roof(456,226,530,296,(128,96,80),'plank')
# south-west: cells
room(64,344,152,520,(150,134,116),12, [('e',40,30),('e',118,30)])
wall(72,424,144,432); table(84,360,40,18); box(122,398,16); table(80,446,22,50)
room(152,456,292,520,(130,112,122),18, [('n',54,32)])
for x in (170,206,246): box(x,488,14,(124,92,76))
# south-east: ruins
room(664,400,808,504,(158,152,138),16, [('n',60,48),('w',30,34),('e',26,44)])
for y in (414,444,474): barrel(684,y,8)
rubble(780,500,12)
# courtyard details
room(492,372,560,428,(120,110,106),14, [('s',20,28)])
sigil(276,438,20); rubble(456,424,14); rubble(318,262,5); rubble(616,318,4)
table(188,296,34,26); table(188,328,34,26)
ob.ellipse([780,306,826,350], fill=(188,184,172,255), outline=OUT)
for _ in range(22):
    x,y = 803+rng.randint(-13,13), 328+rng.randint(-12,12)
    ob.ellipse([x-4,y-4,x+4,y+4], fill=shade((156,108,62),rng.randint(-24,20)), outline=OUT)
solid.append([780,306,46,44])
box(838,320,26); box(862,338,22); barrel(850,362)
table(516,486,52,20)

# ---------- foliage ----------
GREENS = [(36,56,34),(54,80,36),(76,108,42),(102,136,48),(134,164,58),(172,194,80)]
def foliage(img, x, y, r):
    d = ImageDraw.Draw(img)
    clumps = [(x,y,r*.72)]
    for i in range(int(r/3.2)+6):
        a = i*2.39996; q = math.sqrt((i+1)/(int(r/3.2)+7))*r*.74
        clumps.append((x+math.cos(a)*q, y+math.sin(a)*q, r*rng.uniform(.26,.38)))
    for cx,cy,cr in clumps:
        d.ellipse([cx-cr-2,cy-cr-2,cx+cr+2,cy+cr+2], fill=GREENS[0]+(255,))
    for cx,cy,cr in sorted(clumps, key=lambda c:(c[1], c[0])):
        d.ellipse([cx-cr,cy-cr,cx+cr,cy+cr], fill=GREENS[1]+(255,))
        d.ellipse([cx-cr*.95,cy-cr*.95,cx+cr*.6,cy+cr*.6], fill=GREENS[2]+(255,))
        for _ in range(int(cr*cr*.32)):      # individual leaves
            a = rng.uniform(0,6.283); q = math.sqrt(rng.random())*cr
            dx,dy = math.cos(a)*q, math.sin(a)*q
            light = -(dx+dy)/(cr*1.4) - (cx-x+cy-y)/(r*3)
            i = max(1,min(5, round(2.7+light*2.2+rng.uniform(-.6,.6))))
            px,py = int(cx+dx), int(cy+dy)
            d.line([px,py,px+2,py+1], fill=GREENS[i]+(255,)); d.point((px+1,py-1), fill=GREENS[i]+(255,))

def tree(x,y,r):
    sh.ellipse([x-r+14,y-r+18,x+r+14,y+r+18], fill=(24,18,34,100))
    foliage(canopy, x, y, r)
    solid.append([x-8,y-8,16,16])       # only the trunk blocks movement
def bush(x,y,r):
    sh.ellipse([x-r+6,y-r+8,x+r+6,y+r+8], fill=(24,18,34,95))
    foliage(objects, x, y, r); solid.append([x-r//2,y-r//2,r,r])

for t in ((420,52,76),(462,104,40),(378,86,34),(62,196,42),(96,262,34),(920,62,42),
          (380,500,70),(784,478,66),(912,446,58),(866,500,36),(268,332,42),(428,388,38)):
    tree(*t)
for b in ((140,132,26),(80,304,20),(156,262,17),(352,128,16),(500,132,24),(744,48,20),
          (370,342,24),(482,346,24),(576,350,27),(666,346,23),(230,390,18),(157,362,25),
          (516,274,19),(366,268,17),(800,272,28),(778,370,17),(932,328,27),(584,490,17),
          (656,490,15),(286,200,16),(180,442,20),(694,394,16),(570,388,16)):
    bush(*b)

# ---------- export ----------
base = ground.copy(); base.alpha_composite(shadows); base.alpha_composite(objects)
full = base.copy(); full.alpha_composite(canopy)
base.save('map_base.png'); canopy.save('map_canopy.png'); full.save('map_full.png')
json.dump({"width":W,"height":H,"tile":T,"collision":solid,
           "water_border":[L,Tp,R-L,B-Tp]}, open('map_collision.json','w'))

# Scale check with the monster sprites
demo = base.copy()
golem = Image.open('../golem/golem_sheet.png').crop((0,96,96,192))
spider = Image.open('../spider/spider_sheet.png').crop((0,96,96,192))
demo.alpha_composite(golem,(596,262)); demo.alpha_composite(spider,(190,210))
demo.alpha_composite(canopy)
demo.resize((W*2,H*2), Image.NEAREST).save('map_with_monsters.png')
with zipfile.ZipFile('map_pack.zip','w') as z:
    for f in ('map_full.png','map_base.png','map_canopy.png','map_collision.json'): z.write(f)
