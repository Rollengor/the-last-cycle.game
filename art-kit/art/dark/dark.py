import math, random, json, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 2                                   # layout is authored at half resolution
W, H = 1344*S, 768*S
rng = random.Random(23); nrng = np.random.default_rng(23)
OUT = (18,15,18,255)

def noise(cell):
    a = nrng.random((H//cell+2, W//cell+2)).astype(np.float32)
    return np.asarray(Image.fromarray(a, 'F').resize(((W//cell+2)*cell,(H//cell+2)*cell), Image.BILINEAR))[:H,:W]
n_big, n_mid, n_small = noise(96), noise(24), noise(4)
bayer = np.tile(np.array([[0,2],[3,1]], np.float32)/4-.375, (H//2,W//2))

def ramp(field, colors):
    cols = np.array(colors, np.uint8)
    idx = np.clip((field*len(cols) + bayer*.9).astype(int), 0, len(cols)-1)
    return cols[idx]

def img_from(rgb, mask=None):
    im = Image.fromarray(rgb, 'RGB').convert('RGBA')
    if mask is not None: im.putalpha(mask)
    return im

# ---------- terrain ----------
grass = ramp(n_big*.45+n_mid*.35+n_small*.2, [(34,44,28),(41,52,31),(49,60,34),(58,68,37),(68,76,40)])
base = img_from(grass)

def P(pts): return [(x*S, y*S) for x,y in pts]

def wobble(pts, step=10, amp=4):
    out = []
    for (x0,y0),(x1,y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1-x0,y1-y0)/step))
        for i in range(n):
            t = i/n
            out.append((x0+(x1-x0)*t+rng.uniform(-amp,amp), y0+(y1-y0)*t+rng.uniform(-amp,amp)))
    out.append(pts[-1]); return out

def stroke(d, pts, width):
    d.line(P(pts), fill=255, width=int(width*S), joint='curve')
    for x,y in pts:
        r = width/2
        d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S], fill=255)

def ragged(mask, amount=60):
    a = np.asarray(mask.filter(ImageFilter.GaussianBlur(7)), np.float32)
    a += (noise(8)-.5)*amount*2
    return Image.fromarray(np.where(a>128,255,0).astype(np.uint8), 'L')

def paint(mask, colors, field):
    base.paste(img_from(ramp(field, colors)), (0,0), mask)

# Dirt paths and clearings
dirt = Image.new('L',(W,H)); d = ImageDraw.Draw(dirt)
paths = [
 [(0,60),(70,40),(130,90),(200,75),(300,110),(380,130),(470,190),(490,260),(560,290)],
 [(130,90),(100,170),(70,240)], [(300,110),(270,30),(300,0)],
 [(380,130),(350,230),(280,270),(170,300),(150,350),(140,440),(150,520),(155,620)],
 [(490,260),(420,290),(340,330),(300,380),(350,470),(390,520),(470,520),(560,490),(620,440),(660,390),(668,360)],
 [(470,190),(520,90),(470,0)], [(777,268),(830,272),(930,265),(985,225),(1040,190),(1075,150)],
 [(930,265),(960,330),(1030,350),(1100,400),(1180,450),(1200,520),(1130,590),(1060,610),(1040,680),(960,720),(880,768)],
 [(1180,450),(1290,470),(1344,440)], [(1075,150),(1140,100),(1190,50)], [(985,225),(940,160),(900,100)],
 [(0,370),(70,390),(150,350)], [(470,520),(520,600),(560,690),(640,768)]]
for p in paths: stroke(d, wobble(p, 18, 5), rng.randint(15,21))
for x,y,rx,ry in ((668,270,128,128),(92,310,86,68),(1240,230,105,110),(1050,185,62,45),(1030,350,75,48),
                  (1055,600,80,60),(1240,470,75,70),(780,690,105,75),(155,630,130,115),(500,420,100,95),(925,75,100,65),(1265,690,75,50)):
    d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S], fill=255)
dirt = ragged(dirt, 55)
paint(dirt, [(52,41,31),(62,49,36),(72,58,42),(84,69,49),(96,80,56)], n_mid*.4+n_small*.35+n_big*.25)

# Grass tufts, pebbles and litter
bd = ImageDraw.Draw(base)
dm = np.asarray(dirt)
for _ in range(16000):
    x,y = rng.randrange(4,W-4), rng.randrange(8,H-4)
    if dm[y,x]:
        if rng.random()<.22:
            r = rng.choice((1,2,2,3)); bd.ellipse([x-r,y-r,x+r,y+r], fill=(100,92,80), outline=(40,34,30))
    else:
        c = rng.choice([(74,88,44),(88,100,50),(30,40,24),(60,74,36),(100,96,52)])
        for k in (-2,0,2): bd.line([x+k,y,x+k*2,y-rng.randint(3,8)], fill=c)

# ---------- water ----------
river = Image.new('L',(W,H)); d = ImageDraw.Draw(river)
def flow(pts, w):
    pts = wobble(pts, 22, 4); stroke(d, pts, w); return pts
flows = [flow([(735,0),(745,50),(800,100),(830,160),(875,215),(880,275),(860,335),(800,385),(770,430),(765,470)],48),
         flow([(765,470),(730,520),(680,545),(655,585),(700,625),(790,640),(880,650),(930,700),(900,768)],62),
         flow([(350,160),(300,190),(310,250),(250,310),(235,380),(190,425),(100,450),(40,490),(0,485)],30)]
river = ragged(river, 45)
bank = river.filter(ImageFilter.MaxFilter(15))
paint(bank, [(36,32,28),(46,40,33),(56,49,39)], n_small)
paint(river, [(18,32,40),(22,40,50),(27,48,59),(34,58,68)], n_mid*.7+n_big*.3)
bd = ImageDraw.Draw(base)
for pts in flows:
    for x,y in pts:
        for _ in range(5):
            px,py = (x+rng.uniform(-19,19))*S, (y+rng.uniform(-10,10))*S
            if 0<=px<W and 0<=py<H and river.getpixel((int(px),int(py))):
                bd.arc([px-10,py-4,px+10,py+8], 200, 320, fill=rng.choice([(56,86,96),(78,108,114),(40,66,78)]))

# Swamp pools
swamp = Image.new('L',(W,H)); d = ImageDraw.Draw(swamp)
for x,y,rx,ry in ((330,590,45,28),(400,660,62,45),(470,720,55,30),(540,610,48,26),(345,690,35,26),
                  (860,520,55,30),(930,545,75,34),(1030,490,45,32),(900,480,35,18),(590,640,32,20)):
    d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S], fill=255)
swamp = ragged(swamp, 90)
paint(swamp.filter(ImageFilter.MaxFilter(11)), [(38,44,26),(48,54,30)], n_small)
paint(swamp, [(20,36,32),(27,46,38),(35,58,44),(48,72,46)], n_mid*.8+n_small*.2)

water_block = ImageChops.lighter(river, swamp)
solid = Image.new('L',(W,H)); so = ImageDraw.Draw(solid)

# ---------- layers ----------
objs = Image.new('RGBA',(W,H)); shad = Image.new('RGBA',(W,H)); top = Image.new('RGBA',(W,H))
o, sh = ImageDraw.Draw(objs), ImageDraw.Draw(shad)
SH = (6,6,12,120)
def tone(c,v): return tuple(max(0,min(255,k+v)) for k in c[:3])+(255,)
def block(pts): so.polygon(P(pts), fill=255)
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def poly(pts, col, dr=None, edge=OUT): (dr or o).polygon(P(pts), fill=col, outline=edge)
def line(pts, col, w=1, dr=None): (dr or o).line(P(pts), fill=col, width=max(1,int(w*S)))
def oval(x,y,rx,ry,col,edge=OUT, dr=None): (dr or o).ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S], fill=col, outline=edge)
def cast(pts, dx=8, dy=10): sh.polygon(P([(x+dx,y+dy) for x,y in pts]), fill=SH)

def rock(x,y,r,col=(94,94,96), collide=True):
    n = rng.randint(6,8)
    pts = [(x+math.cos(i*6.283/n)*r*rng.uniform(.75,1.15), y+math.sin(i*6.283/n)*r*.85*rng.uniform(.75,1.15)) for i in range(n)]
    cast(pts, r*.4, r*.5); v = rng.randint(-14,10)
    poly(pts, tone(col,v))
    c = (x-r*.25, y-r*.3)
    for i in range(n):
        a,b = pts[i], pts[(i+1)%n]
        light = -((a[0]+b[0])/2-x + (a[1]+b[1])/2-y)/(r*1.5)
        poly([a,b,c], tone(col, v+int(light*34)), edge=None)
    line(pts+[pts[0]], OUT, .5)
    if collide and r>5: block(pts)

# Wood helpers
WOOD = (88,62,42)
def planks(x0,y0,x1,y1, vertical=True, col=WOOD):
    cast(rect(x0,y0,x1,y1),5,6); poly(rect(x0,y0,x1,y1), tone(col,-20))
    step = 6
    for i in np.arange((x0 if vertical else y0)+1, (x1 if vertical else y1)-1, step):
        c = tone(col, rng.randint(-10,16))
        r = rect(i,y0+1,min(i+step-1.5,x1-1),y1-1) if vertical else rect(x0+1,i,x1-1,min(i+step-1.5,y1-1))
        poly(r, c, edge=None); line([r[0],r[1]] if not vertical else [r[0],r[3]], tone(c,26), .5)

# ---------- bridges ----------
def stone_bridge(x0,y0,x1,y1):
    cast(rect(x0,y0,x1,y1),6,20); poly(rect(x0,y0,x1,y1), (98,94,86,255))
    for j,y in enumerate(np.arange(y0+6,y1-6,9)):
        for x in np.arange(x0+(j%2)*7, x1-6, 14):
            poly(rect(max(x0,x),y,min(x1,x+13),y+8), tone((112,106,96),rng.randint(-14,12)), edge=(60,56,52,255))
    for y in (y0,y1-6):
        for x in np.arange(x0,x1-4,13): poly(rect(x,y,x+12,y+6), tone((130,126,116),rng.randint(-10,10)))
        for x in (x0,x1-9): poly(rect(x,y-2,x+10,y+8), (148,144,132,255))
        block(rect(x0,y,x1,y+6))
    water_block.paste(0, (x0*S,(y0+6)*S,x1*S,(y1-6)*S))
stone_bridge(822,248,928,292)

def plank_bridge(cx,cy,length,width,ang):
    a = math.radians(ang); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0])
    q = lambda s,t: (cx+u[0]*s+v[0]*t, cy+u[1]*s+v[1]*t)
    cast([q(-length/2,-width/2),q(length/2,-width/2),q(length/2,width/2),q(-length/2,width/2)],4,9)
    for s in np.arange(-length/2, length/2, 6):
        j = rng.uniform(-2,2)
        poly([q(s,-width/2+j),q(s+5,-width/2+j),q(s+5,width/2+j),q(s,width/2+j)], tone(WOOD,rng.randint(-8,20)))
    for t in (-width/2+2,width/2-2): line([q(-length/2,t),q(length/2,t)], (52,36,26,255), 2)
    ImageDraw.Draw(water_block).polygon(P([q(-length/2,-width/2),q(length/2,-width/2),q(length/2,width/2),q(-length/2,width/2)]), fill=0)
for b in ((247,375,54,24,20),(136,443,48,20,68),(442,606,46,24,30),(522,657,66,24,8),(551,624,26,22,-35),
          (474,693,52,22,-32),(1000,632,60,26,-25)):
    plank_bridge(*b)

# ---------- central stockade ----------
CXr,CYr = 668,270
def arc_pt(r,a): return (CXr+math.cos(a)*r, CYr+math.sin(a)*r)
for i in range(64):
    a0,a1 = i*6.283/64, (i+1)*6.283/64
    if i in (63,0): continue                                   # east gate
    q = [arc_pt(122,a0),arc_pt(122,a1),arc_pt(96,a1),arc_pt(96,a0)]
    cast(q,6,8); poly(q, tone(WOOD, rng.randint(-6,16) - int(10*math.cos(a0-.8))))
    line([arc_pt(104,a0),arc_pt(104,a1)], (48,34,26,255), .5)
    poly([arc_pt(127,a0+.012),arc_pt(127,a1-.012),arc_pt(118,a1-.012),arc_pt(118,a0+.012)], tone((126,118,104),rng.randint(-12,10)))
    block(q)
oval(CXr,CYr,96,96,None,(30,24,20,255))
for x0,y0,x1,y1,vert in ((651,144,697,190,False),(652,354,698,396,False),(546,248,588,292,True)):
    planks(x0,y0,x1,y1,vert); block(rect(x0,y0,x1,y1))
    for x,y in ((x0,y0),(x1,y0),(x0,y1),(x1,y1)): oval(x,y,4,4,(120,112,100,255))
for _ in range(90):    # paving inside the camp
    x,y = CXr+rng.gauss(0,30), CYr+rng.gauss(0,30)
    if math.hypot(x-CXr,y-CYr)<80: poly(rect(x,y,x+rng.randint(6,11),y+rng.randint(5,9)), tone((90,84,74),rng.randint(-10,10)), edge=(56,48,40,255))

def tent(x,y,size,ang=25,col=(158,140,108)):
    a = math.radians(ang); c,s = math.cos(a), math.sin(a)
    q = lambda u,v: (x+u*c-v*s, y+u*s+v*c)
    l,w = size, size*.8
    cast([q(-l,-w),q(l,-w),q(l,w),q(-l,w)],7,9)
    poly([q(-l,-w),q(l,-w),q(l,0),q(-l,0)], tone(col,8))
    poly([q(-l,0),q(l,0),q(l,w),q(-l,w)], tone(col,-34))
    for u in (-l*.5,0,l*.5):
        line([q(u,-w),q(u,0)], tone(col,-12), .5); line([q(u,0),q(u,w)], tone(col,-52), .5)
    line([q(-l-3,0),q(l+3,0)], (62,44,30,255), 2)
    poly([q(l,-w*.45),q(l,w*.45),q(l-size*.45,0)], (30,22,20,255))
    block([q(-l,-w),q(l,-w),q(l,w),q(-l,w)])
tent(719,219,24,30,(172,160,132)); tent(622,314,24,48,(172,160,132)); tent(716,324,24,-32,(172,160,132))

fires = []
def campfire(x,y,r=8):
    for i in range(9): rock(x+math.cos(i*.7)*r*1.5, y+math.sin(i*.7)*r*1.3, r*.42, collide=False)
    for a in (.5,2.2): line([(x-math.cos(a)*r,y-math.sin(a)*r),(x+math.cos(a)*r,y+math.sin(a)*r)], (60,38,24,255), 2.5)
    for k,c in ((.9,(196,70,24)),(.62,(240,140,34)),(.32,(255,224,120))):
        poly([(x-r*k,y+r*.3),(x-r*k*.3,y-r*k*1.3),(x,y-r*.2),(x+r*k*.4,y-r*k*1.6),(x+r*k,y+r*.3),(x,y+r*k*.8)], c+(255,), edge=None)
    fires.append((x,y,r))
# Forge, crates and people
cast(rect(603,196,638,232)); poly([(601,205),(616,192),(640,210),(634,232),(606,232)], (70,68,72,255))
oval(626,221,11,9,(34,20,18,255)); oval(627,222,7,6,(232,92,30,255),None); oval(628,223,3,3,(255,210,100,255),None)
poly(rect(604,197,617,207),(46,44,48,255)); fires.append((627,222,9)); block(rect(601,192,640,232))
def crate(x,y,s=11):
    cast(rect(x,y,x+s,y+s),3,4); poly(rect(x,y,x+s,y+s), tone((104,74,46),rng.randint(-10,10)))
    line([(x+1,y+s-1),(x+s-1,y+1)], (62,42,28,255), 1); block(rect(x,y,x+s,y+s))
def barrel(x,y,r=6):
    oval(x+3,y+4,r,r,SH,None,sh); oval(x,y,r,r,(96,66,42,255)); oval(x,y,r*.6,r*.6,(128,92,58,255),(58,42,30,255))
for c in ((648,208),(655,222),(640,334),(596,246)): crate(*c)
for c in ((598,232),(610,250),(662,232)): barrel(*c)
planks(612,246,636,258,False)
def person(x,y,col):
    oval(x+3,y+5,7,6,SH,None,sh); oval(x,y+1,7,6,tone(col,-10)); oval(x,y-3,4.5,4.5,(176,132,100,255)); oval(x,y-5,5,3.5,tone(col,22))
for p in ((693,254,(70,84,110)),(696,293,(92,60,50)),(750,243,(120,110,96)),(749,303,(88,70,100))): person(*p)

# ---------- witch yard with palisade ----------
def stake(x,y,r=4.5):
    oval(x+3,y+5,r,r,SH,None,sh); oval(x,y,r,r*1.15,tone(WOOD,rng.randint(-8,10))); oval(x-1,y-1.5,r*.5,r*.5,(150,116,80,255),None)
    so.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S], fill=255)
for i in range(62):
    a = i*6.283/62
    if not (i<5 or i>58): stake(95+math.cos(a)*92, 310+math.sin(a)*73)
def house(x0,y0,x1,y1,roofc,vert=False):
    cast(rect(x0,y0,x1,y1),12,14); poly(rect(x0-2,y0-2,x1+2,y1+2), OUT)
    mid = (x0+x1)/2 if vert else (y0+y1)/2
    halves = ((rect(x0,y0,mid,y1),12),(rect(mid,y0,x1,y1),-16)) if vert else ((rect(x0,y0,x1,mid),12),(rect(x0,mid,x1,y1),-16))
    for r,l in halves: poly(r, tone(roofc,l))
    for i in np.arange((y0 if not vert else x0)+4, (y1 if not vert else x1), 5):
        line([(x0,i),(x1,i)] if not vert else [(i,y0),(i,y1)], tone(roofc,-30), .5)
    for _ in range(int((x1-x0)*(y1-y0)/14)):
        x,y = rng.uniform(x0+1,x1-2), rng.uniform(y0+1,y1-2)
        line([(x,y),(x+rng.uniform(-1,2),y+2)], tone(roofc,rng.randint(-36,28)), .5)
    line([(x0,mid),(x1,mid)] if not vert else [(mid,y0),(mid,y1)], (58,40,28,255), 3)
    block(rect(x0,y0,x1,y1))
house(40,258,96,300,(78,88,46))
campfire(84,341); barrel(48,326,9); oval(48,326,6,6,(60,120,84,255))
for c in ((160,296),(170,318),(126,366)): barrel(*c)
for c in ((110,314),(140,306)): crate(*c)
for x,y in ((106,264),(121,268),(118,345)): poly(rect(x,y,x+12,y+14),(128,90,70,255))

def tower(x,y,s=14):
    cast(rect(x-s,y-s,x+s,y+s+16),12,16)
    for dx in (-s,s-3): planks(x+dx,y,x+dx+4,y+s+14)
    planks(x-s,y-s,x+s,y+s,False)
    for a,b in (((x-s,y-s),(x+s,y-s)),((x-s,y+s),(x+s,y+s)),((x-s,y-s),(x-s,y+s)),((x+s,y-s),(x+s,y+s))):
        line([a,b],(56,38,26,255),2)
    block(rect(x-s,y-s,x+s,y+s+14))
tower(55,132,13); tower(403,565); tower(615,560); tower(213,441,11)

# ---------- graveyards ----------
def fence(x0,y0,x1,y1):
    if math.hypot(x1-x0,y1-y0)<2: return
    n = int(math.hypot(x1-x0,y1-y0)/9)
    line([(x0,y0),(x1,y1)], (70,68,70,255), 2)
    for i in range(n+1):
        x,y = x0+(x1-x0)*i/n, y0+(y1-y0)*i/n
        cast(rect(x-2,y-2,x+2,y+3),3,5); poly(rect(x-2,y-5,x+2,y+2), tone((104,102,98),rng.randint(-12,8)))
    block([(x0-2,y0-2),(x1+2,y0-2),(x1+2,y1+2),(x0-2,y1+2)])
def grave(x,y):
    if rng.random()<.3:
        cast(rect(x-6,y-11,x+6,y+11),3,4); poly(rect(x-6,y-11,x+6,y+11), tone((88,94,90),rng.randint(-10,10)))
        line([(x,y-7),(x,y+7)],(52,56,54,255),1); line([(x-3,y-3),(x+3,y-3)],(52,56,54,255),1)
    else:
        poly(rect(x-6,y+1,x+6,y+14), (50,40,32,255), edge=None)
        cast(rect(x-6,y-9,x+6,y+2),4,5)
        poly([(x-6,y+2),(x-6,y-6),(x-3,y-10),(x+3,y-10),(x+6,y-6),(x+6,y+2)], tone((112,114,108),rng.randint(-20,10)))
        line([(x-4,y-7),(x+4,y-7)],(150,152,142,255),.5)
    block(rect(x-6,y-8,x+6,y+4))
def crypt(x0,y0,x1,y1):
    house(x0,y0,x1,y1,(92,102,102),True)
    m=(x0+x1)/2; poly([(m-7,y1),(m-7,y1-11),(m,y1-17),(m+7,y1-11),(m+7,y1)], (24,20,24,255))
# south-west cemetery
for f in ((20,518,140,518),(172,518,280,518),(20,518,20,748),(280,518,280,748),(20,748,128,748),(182,748,280,748)): fence(*f)
for y in (556,582,608,658,686,718):
    for x in (44,70,96,122,186,212,238,262):
        if y<600 and (x<96 and y<600 or x>225): continue
        grave(x+rng.uniform(-2,2), y)
crypt(31,548,83,603); crypt(230,520,266,575)
def seal(x,y,r):
    for k,c in ((1,(80,78,72)),(.75,(108,104,94)),(.45,(70,68,64)),(.2,(120,116,104))): oval(x,y,r*k,r*k,c+(255,))
    for i in range(8): line([(x,y),(x+math.cos(i*.785)*r,y+math.sin(i*.785)*r*1)], (52,50,48,255), .5)
for _ in range(110):
    if rng.random()<.5: x,y = 154+rng.gauss(0,5), rng.uniform(560,675)
    else: x,y = rng.uniform(60,250), 632+rng.gauss(0,5)
    poly(rect(x,y,x+9,y+7), tone((92,90,82),rng.randint(-12,10)), edge=(50,46,40,255))
seal(155,632,20)
poly(rect(137,676,173,718),(128,124,112,255))
for i in range(6): poly(rect(142,681+i*6,168,687+i*6), tone((70,66,62),-i*10))
block(rect(137,676,173,718))
# central cemetery
for f in ((397,320,438,320),(466,320,515,320),(397,320,397,515),(515,320,515,385),(397,515,480,515),(512,515,603,515),(603,450,603,515),(515,420,603,450)): fence(*f)
for x,y in ((418,343),(490,380),(505,403),(424,441),(470,405),(491,492),(515,436),(538,497),(568,494),(595,490),(458,470)): grave(x,y)
crypt(391,381,440,415)
house(412,470,462,502,(84,94,98),True)

# ---------- ruins in the north ----------
def wall(x0,y0,x1,y1,h=14,col=(116,114,108)):
    n = max(1,int(math.hypot(x1-x0,y1-y0)/11))
    cast([(x0-5,y0-5),(x1+5,y0-5),(x1+5,y1+5),(x0-5,y1+5)],6,h)
    for i in range(n+1):
        x,y = x0+(x1-x0)*i/n, y0+(y1-y0)*i/n; c = tone(col,rng.randint(-14,12))
        poly(rect(x-6,y,x+6,y+h*.7), tone(c,-38)); poly(rect(x-6,y-7,x+6,y+4), c); line([(x-5,y-6),(x+5,y-6)], tone(c,30), .5)
    block([(x0-6,y0-6),(x1+6,y0-6),(x1+6,y1+8),(x0-6,y1+8)])
def flagstones(x0,y0,x1,y1,col=(96,92,82), gaps=.08):
    for j,y in enumerate(range(y0,y1,11)):
        for x in range(x0+(j%2)*7,x1,15):
            if rng.random()>gaps: poly(rect(x,y,x+13,y+9), tone(col,rng.randint(-14,10)), edge=(48,44,40,255))
flagstones(850,30,1000,112)
for w in ((850,32,900,32),(915,30,948,42),(948,20,1000,20),(1000,20,1000,95),(935,42,935,70),(915,95,940,95),(968,95,1000,95),(848,75,905,75)): wall(*w)
oval(858,52,30,28,(112,110,104,255)); oval(858,48,22,20,(62,58,54,255)); oval(858,48,9,8,(90,86,78,255))
block(rect(828,24,888,80)); wall(832,70,884,76,18)
for x,y in ((968,28),(935,52)): planks(x,y,x+14,y+12)

# ---------- shrine at the south ----------
flagstones(695,640,865,768,(92,94,82),.25)
def pillar(x,y,h=28,w=8):
    oval(x+9,y+10,w+2,w,SH,None,sh)
    poly(rect(x-w,y-h,x+w,y), (100,104,94,255)); poly(rect(x-w,y-h,x-w*.2,y), (132,136,122,255), edge=None)
    oval(x,y-h,w,w*.7,(146,150,134,255)); oval(x,y,w+2,w*.6,(84,88,78,255)); poly(rect(x-w,y-7,x+w,y),(100,104,94,255),edge=None)
    so.ellipse([(x-w)*S,(y-w)*S,(x+w)*S,(y+w)*S], fill=255)
for x,d_ in ((712,1),(852,-1)):
    for x2,y2,h in ((x-d_*14,672,30),(x-d_*6,652,42),(x+d_*4,632,30)): pillar(x2,y2,h,7)
    line([(x-d_*6,612),(x+d_*4,602),(x+d_*16,608)], (132,136,122,255), 6)
for x,y in ((750,678),(810,672),(748,740),(816,742)): pillar(x,y,20,6)
seal(780,702,22)
for f in ((695,648,735,648),(825,648,868,648)): wall(*f,h=8,col=(104,108,96))

# ---------- cliffs, caves and mine ----------
def cliff(area, n, r=(11,22)):
    xs,ys = zip(*area); m = Image.new('L',(W,H)); ImageDraw.Draw(m).polygon(P(area), fill=255)
    base.paste(Image.new('RGBA',(W,H),(52,52,56,255)), (0,0), m)
    so.polygon(P(area), fill=255)
    pts=[]
    while len(pts)<n:
        x,y = rng.uniform(min(xs),max(xs)), rng.uniform(min(ys),max(ys))
        if m.getpixel((min(W-1,int(x*S)),min(H-1,int(y*S)))): pts.append((x,y))
    for x,y in sorted(pts, key=lambda p:p[1]): rock(x,y,rng.uniform(*r), collide=False)
cliff([(1010,95),(1070,75),(1120,30),(1125,0),(1344,0),(1344,130),(1250,125),(1185,95),(1150,130),(1130,180),(1175,245),(1140,260),(1105,215),(1110,150),(1070,115),(1040,150),(1000,145)], 380)
cliff([(1220,130),(1344,110),(1344,350),(1225,345),(1230,310),(1300,290),(1310,180)], 110)
cliff([(1110,545),(1150,520),(1165,590),(1215,640),(1200,700),(1110,768),(1065,768),(1140,680),(1150,620)], 120)
cliff([(1200,560),(1260,575),(1344,590),(1344,768),(1225,768),(1215,730),(1330,700),(1310,640),(1225,620)], 130)
dark = [(1125,0),(1344,0),(1344,108),(1290,95),(1230,100),(1212,62),(1150,30)]
poly(dark, (8,8,10,255), edge=None); block(dark)
def cave(x,y,w=20,h=26):
    for i in range(9):
        a = math.pi+i*math.pi/8; rock(x+math.cos(a)*w*1.15, y+math.sin(a)*h*1.1, 8, (112,110,108))
    poly([(x-w,y),(x-w,y-h*.55),(x-w*.55,y-h),(x+w*.55,y-h),(x+w,y-h*.55),(x+w,y)], (6,5,8,255))
    for i in range(3): line([(x-w+4+i*3,y-2-i*3),(x+w-4-i*3,y-2-i*3)], (30-i*8,26-i*7,28-i*7,255), 1)
cave(1074,162); cave(1185,75,18,30); cave(1288,172,16,24); cave(1270,635,15,20)
def hole(x,y,r):
    oval(x,y,r*1.4,r,(66,52,38,255)); oval(x,y+1,r,r*.7,(8,6,8,255)); so.ellipse([(x-r)*S,(y-r*.7)*S,(x+r)*S,(y+r*.7)*S], fill=255)
for h_ in ((553,558,17),(345,484,12),(1055,385,13),(1072,270,14),(1255,685,16)): hole(*h_)
flagstones(1000,150,1090,215,(112,108,96),.3); seal(1032,182,19)
for x,y in ((1031,157),(1081,198)):
    poly(rect(x-4,y,x+4,y+14),(86,82,78,255)); campfire(x,y-1,5)
for x,y,w,h in ((1192,148,48,24),(1152,202,20,50),(1293,185,26,48),(1270,128,36,18)): planks(x,y,x+w,y+h); block(rect(x,y,x+w,y+h))
for x,y in ((1208,186),(1236,190),(1262,214),(1285,232),(1200,215)):
    poly(rect(x-10,y-6,x+10,y+6),(50,46,46,255)); oval(x-4,y-3,4,3,(104,100,96,255)); oval(x+4,y-4,4,3,(128,108,74,255))
    for wx in (-7,7): oval(x+wx,y+7,3,3,(30,26,26,255))
line([(1240,290),(1275,235)],(96,68,44,255),5); line([(1275,235),(1305,262)],(96,68,44,255),4); line([(1305,262),(1305,285)],(40,34,30,255),1)
planks(1232,286,1258,300,False); crate(1299,285,12); block(rect(1232,240,1300,300))

# ---------- camps, boats, debris ----------
for t in ((1071,322,18,35),(996,565,18,20),(1069,553,17,-30),(1102,620,17,10),(1193,430,14,40),(1292,405,17,35),
          (1288,480,16,-35),(343,718,19,25),(1240,520,13,0)):
    tent(*t[:4], col=(122,100,70))
for f in ((1027,347,11),(1050,590,9),(786,30,0)):
    if f[2]: campfire(*f)
def boat(x,y,ang,l=28,w=11):
    a=math.radians(ang); c,s=math.cos(a),math.sin(a); q=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    hull=[q(-l,-w*.6),q(l*.4,-w),q(l,0),q(l*.4,w),q(-l,w*.6)]
    cast(hull,4,7); poly(hull,(94,64,42,255)); poly([q(u*.8,v*.62) for u,v in ((-l,-w*.6),(l*.4,-w),(l,0),(l*.4,w),(-l,w*.6))],(48,32,24,255))
    for u in (-l*.4,l*.15): line([q(u,-w*.6),q(u,w*.6)],(126,90,58,255),2.5)
    block(hull)
boat(950,698,18); boat(1052,697,-70)
def log(x0,y0,x1,y1,w=7):
    cast([(x0,y0-w/2),(x1,y1-w/2),(x1,y1+w/2),(x0,y0+w/2)],4,5)
    line([(x0,y0),(x1,y1)],OUT,w+1.5); line([(x0,y0),(x1,y1)],(86,62,42,255),w); line([(x0,y0-w*.25),(x1,y1-w*.25)],(122,92,62,255),1)
    oval(x1,y1,w*.55,w*.55,(150,118,82,255))
for l_ in ((1008,520,1062,486),(165,386,196,382),(814,510,822,478),(352,362,372,352),(940,160,984,162)): log(*l_)
def bones(x,y):
    for _ in range(4):
        a=rng.uniform(0,3.14); px,py=x+rng.uniform(-10,10),y+rng.uniform(-7,7)
        line([(px,py),(px+math.cos(a)*8,py+math.sin(a)*8)],(172,164,140,255),1)
    oval(x,y,4,3.5,(188,180,156,255)); oval(x-1,y,1,1,OUT,None); oval(x+2,y,1,1,OUT,None)
for b in ((250,40),(190,185),(955,300),(1000,345),(1240,500),(1275,420),(1115,655),(1225,690),(410,730),(600,720),(840,545),(1255,445),(90,75)): bones(*b)
for x,y,c in ((280,55,(128,82,66)),(960,330,(108,56,44)),(1243,497,(170,160,140)),(1275,422,(112,60,48)),(195,183,(128,88,72))):
    oval(x,y,11,6,tone(c,0)); oval(x+10,y-3,4,4,tone(c,12))
    for dx in (-6,0,6): line([(x+dx,y+3),(x+dx-2,y+11)],tone(c,-20),1.5)
for x,y in ((487,560),(577,722),(1003,300)):       # nests
    for i in range(70):
        a=rng.uniform(0,6.283); r=rng.uniform(8,19)
        line([(x+math.cos(a)*r,y+math.sin(a)*r*.7),(x+math.cos(a+.9)*r,y+math.sin(a+.9)*r*.7)], tone((92,68,44),rng.randint(-24,24)), 1)

# Rocks along every bank
rm = river.load()
for pts, half in zip(flows,(26,33,17)):
    for (x,y),(x2,y2) in zip(pts,pts[1:]):
        L_ = math.hypot(x2-x,y2-y) or 1; nx,ny = -(y2-y)/L_, (x2-x)/L_
        for side in (-1,1):
            if rng.random()<.6:
                px,py = x+nx*side*half, y+ny*side*half
                on_bridge = (815<px<935 and 238<py<302) or any(math.hypot(px-a,py-b)<32 for a,b in ((247,375),(136,443),(1000,632)))
                if 0<px<1344 and 0<py<768 and not on_bridge: rock(px,py,rng.uniform(3,8),(82,84,84))
for _ in range(80):
    x,y = rng.uniform(0,1344), rng.uniform(0,768)
    if not dirt.getpixel((int(x*S),int(y*S))) and not water_block.getpixel((int(x*S),int(y*S))): rock(x,y,rng.uniform(4,9))
for _ in range(260):      # reeds
    x,y = rng.choice(((330,590),(400,660),(470,720),(540,610),(860,520),(930,545),(1030,490),(345,690)))
    a = rng.uniform(0,6.283); x+=math.cos(a)*rng.uniform(30,62); y+=math.sin(a)*rng.uniform(22,42)
    for k in (-2,0,2): line([(x+k,y),(x+k*1.8,y-rng.uniform(6,13))], rng.choice([(104,110,52,255),(128,116,64,255),(78,92,44,255)]), .5)
for x,y in [(rng.uniform(320,560), rng.uniform(580,740)) for _ in range(40)]:
    if swamp.getpixel((int(x*S),int(y*S))): oval(x,y,4,3,(62,92,48,255),(30,46,28,255))

# ---------- vegetation ----------
def leaves(x,y,r,pal):
    d = ImageDraw.Draw(top); x,y,r = x*S,y*S,r*S
    clumps=[(x,y,r*.7)]
    for i in range(int(r/7)+6):
        a=i*2.39996; q=math.sqrt((i+1)/(int(r/7)+7))*r*.75
        clumps.append((x+math.cos(a)*q, y+math.sin(a)*q, r*rng.uniform(.26,.4)))
    for cx,cy,cr in clumps: d.ellipse([cx-cr-2,cy-cr-2,cx+cr+2,cy+cr+2], fill=OUT)
    for cx,cy,cr in sorted(clumps,key=lambda c:(c[1],c[0])):
        d.ellipse([cx-cr,cy-cr,cx+cr,cy+cr], fill=pal[1])
        for _ in range(int(cr*cr*.22)):
            a=rng.uniform(0,6.283); q=math.sqrt(rng.random())*cr; dx,dy=math.cos(a)*q, math.sin(a)*q
            light = -(dx+dy)/(cr*1.4) - (cx-x+cy-y)/(r*2.6)
            i=max(0,min(4,round(1.8+light*1.9+rng.uniform(-.6,.6))))
            px,py=int(cx+dx),int(cy+dy); d.line([px,py,px+3,py+2], fill=pal[i], width=2)
OAK = [(24,34,20,255),(40,52,26,255),(58,70,32,255),(78,88,38,255),(100,106,46,255)]
OLIVE = [(34,36,18,255),(56,56,26,255),(78,74,32,255),(98,90,38,255),(120,108,46,255)]
PINE = [(14,30,24,255),(22,44,32,255),(32,60,40,255),(46,78,48,255),(66,96,56,255)]
def oak(x,y,r):
    oval(x+r*.5,y+r*.65,r,r*.85,SH,None,sh); leaves(x,y,r,OLIVE if rng.random()<.3 else OAK)
    so.ellipse([(x-6)*S,(y-6)*S,(x+6)*S,(y+6)*S], fill=255)
def pine(x,y,r):
    oval(x+r*.6,y+r*.8,r*.8,r*.8,SH,None,sh); d=ImageDraw.Draw(top)
    for k in range(4):
        rr = r*(1-k*.21); oy = y-k*r*.24; n=11
        pts=[(x+math.cos(i*math.pi/n+k*.3)*rr*(1 if i%2==0 else .55)*rng.uniform(.9,1.1),
              oy+math.sin(i*math.pi/n+k*.3)*rr*(1 if i%2==0 else .55)*rng.uniform(.9,1.1)) for i in range(2*n)]
        d.polygon(P(pts), fill=PINE[k], outline=OUT)
        for i in range(0,2*n,2):
            a,b = pts[i]; d.line(P([(x,oy),(a*.8+x*.2,b*.8+oy*.2)]), fill=PINE[min(4,k+(2 if a+b<x+oy else 0))], width=2)
    so.ellipse([(x-5)*S,(y-5)*S,(x+5)*S,(y+5)*S], fill=255)
def deadtree(x,y,r=34):
    def branch(x0,y0,a,l,w):
        x1,y1 = x0+math.cos(a)*l, y0+math.sin(a)*l
        line([(x0+8,y0+10),(x1+8,y1+10)], SH, w, sh)
        line([(x0,y0),(x1,y1)], OUT, w+1); line([(x0,y0),(x1,y1)], (74,58,46,255), w)
        if w>1:
            for k in (-1,1): branch(x1,y1,a+k*rng.uniform(.3,.9), l*.72, w-1)
    for i in range(5): branch(x,y,i*1.257+rng.uniform(-.3,.3), r*.45, 3.5)
    oval(x,y,5,5,(92,72,54,255)); so.ellipse([(x-6)*S,(y-6)*S,(x+6)*S,(y+6)*S], fill=255)
for t in ((408,310,40),(205,505,34),(100,515,34),(510,515,38),(385,440,30),(812,505,22),(1040,30,26),(20,742,24),(590,455,24)): deadtree(*t)
for x,y,r in ((15,15,32),(55,8,26),(8,80,30),(48,118,24),(152,110,30),(180,128,34),(215,112,28),(160,140,26),(140,135,30),
              (235,250,34),(215,268,24),(270,205,20),(535,115,32),(570,128,26),(520,165,24),(590,100,22),(355,340,20),
              (292,430,30),(283,415,22),(312,515,28),(382,522,24),(528,370,22),(550,412,26),(598,424,22),(933,138,22),(975,118,24),
              (930,372,26),(905,424,30),(958,414,22),(1000,426,20),(1045,430,22),(1098,410,32),(1110,285,26),(1280,350,26),(1305,360,20),
              (1090,190,16),(1075,250,18),(1330,500,38),(1300,530,30),(1125,515,28),(35,385,26),(12,350,20),(645,45,18),(310,30,22),(115,60,18)):
    oak(x,y,r)
for x,y in ((120,12),(215,20),(360,25),(402,40),(385,75),(428,72),(450,95),(395,190),(420,180),(375,200),(440,45),(590,20),(620,35),
            (560,45),(855,100),(890,120),(925,110),(1038,75),(1045,100),(1010,120),(1165,520),(1155,545),(1180,500),(12,240),(14,270),(400,15),(690,15),(20,200)):
    pine(x+rng.uniform(-3,3), y, rng.uniform(19,27))
for _ in range(230):      # undergrowth, denser near the edges
    x,y = rng.uniform(0,1344), rng.uniform(0,768); p=(int(x*S),int(y*S))
    if not dirt.getpixel(p) and not water_block.getpixel(p) and not solid.getpixel(p): leaves(x,y,rng.uniform(6,12), rng.choice((OAK,OLIVE,PINE)))
for x,y in ((165,100),(330,105),(1150,380),(1120,370),(40,60)):
    for _ in range(60):
        px,py=x+rng.uniform(-35,35), y+rng.uniform(-22,22); a=rng.uniform(0,6.283)
        line([(px,py),(px+math.cos(a)*14,py+math.sin(a)*14)], tone((70,52,38),rng.randint(-20,20)), 1)

# ---------- lighting and export ----------
glow = np.zeros((H,W,3), np.float32)
yy,xx = np.mgrid[0:H,0:W].astype(np.float32)
for x,y,r in fires:
    R = r*11*S; dist = np.hypot(xx-x*S, yy-y*S)
    k = np.floor(np.clip(1-dist/R,0,1)**1.6*8)/8      # banded for a pixel look
    glow += k[...,None]*np.array((120,66,20), np.float32)
vx, vy = (xx/W-.5)*2, (yy/H-.5)*2
vignette = (1 - np.clip(vx*vx+vy*vy-.45,0,1)*.32)[...,None]
def grade(layer):
    a = np.asarray(layer, np.float32)
    rgb = a[...,:3]*np.array((.90,.92,.95),np.float32)*vignette
    rgb = rgb*(1+glow/110) + glow*.18
    return Image.fromarray(np.dstack((np.clip(rgb,0,255), a[...,3])).astype(np.uint8),'RGBA')

ground = base.copy(); ground.alpha_composite(shad); ground.alpha_composite(objs)
ground = grade(ground); canopy = grade(top)
full = ground.copy(); full.alpha_composite(canopy)
ground.save('location_base.png'); canopy.save('location_canopy.png'); full.save('location_full.png')

T = 32
blocked = np.asarray(ImageChops.lighter(water_block, solid), np.float32)/255
grid = (blocked.reshape(H//T,T,W//T,T).mean(axis=(1,3)) > .4).astype(int)
json.dump({"tile":T,"cols":W//T,"rows":H//T,"grid":grid.tolist()}, open('location_collision.json','w'))
full.resize((W//2,H//2), Image.LANCZOS).save('location_preview.png')

demo = ground.copy()
for path,pos in (('../golem/golem_sheet.png',(1010,480)),('../spider/spider_sheet.png',(850,760))):
    demo.alpha_composite(Image.open(path).crop((0,96,96,192)), pos)
demo.alpha_composite(canopy); demo.crop((320,240,1600,960)).resize((2560,1440), Image.NEAREST).save('location_closeup.png')
with zipfile.ZipFile('location_pack.zip','w') as z:
    for f in ('location_full.png','location_base.png','location_canopy.png','location_collision.json'): z.write(f)
