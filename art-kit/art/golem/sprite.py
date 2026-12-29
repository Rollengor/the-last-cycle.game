from PIL import Image, ImageDraw
import math, random, json, zipfile

F = 96                      # frame size
CX, CY = 48.0, 42.0         # golem anchor inside a frame
PAL = [(48,42,52),(68,62,70),(90,84,87),(114,107,104),(140,132,122),(168,159,142),(198,188,165)]
OUT = (26,21,32)
MOSS = [(58,92,48),(84,122,56),(128,164,66)]

rng = random.Random(7)
ROCKS = {}
def add(name, x, y, rx, ry, a, z):
    ROCKS[name] = dict(x=x, y=y, rx=rx, ry=ry, a=a, z=z, w=[rng.uniform(.88,1.1) for _ in range(9)])

# Base pose, offsets from the anchor (golem faces down the screen)
for s, n in ((-1,'L'), (1,'R')):
    add('heel'+n,   s*8,   -17, 4,4,0, 0)
    add('sh'+n,     s*18.5,-4, 10,11,-s*20, 2)
    add('arm'+n,    s*22.5, 7, 7,8,-s*10, 3)
    add('blade'+n,  s*9.5, -9, 6,5,s*30, 3.2)
    add('fist'+n,   s*19.5,17, 8,8,s*15, 4)
    for i,dx in enumerate((-4,0,4)):
        add('kn%s%d'%(n,i), s*(19.5-dx*s*-1*0), 23, 2.3,3,0, 5)
        ROCKS['kn%s%d'%(n,i)].update(x=s*19.5+dx, y=23-abs(dx)/3)
add('torso', 0,-3, 18,15,0, 1)
add('head',  0, 6,  8,8,0, 6)
add('brow',  0,11,  6,3,0, 7)

# Heap pose: where every rock lies while the golem sleeps
pile = random.Random(21)
HEAP = {}
for n,r in ROCKS.items():
    ang = pile.uniform(0, 6.283); d = pile.uniform(0, 1)**.7
    k = .65 if n=='torso' else .85 if r['rx']>6 else 1.25
    HEAP[n] = dict(x=math.cos(ang)*d*21, y=5+math.sin(ang)*d*14, rx=r['rx']*k, ry=r['ry']*k,
                   a=pile.uniform(-180,180), z=pile.uniform(0,7), w=r['w'])

# Death pose: chaotic scatter
boom = random.Random(5)
DEAD = {}
for i,(n,r) in enumerate(ROCKS.items()):
    ang = i*2.39996 + boom.uniform(-.3,.3); d = boom.uniform(12,36)
    k = .45 if n=='torso' else .65 if r['rx']>6 else .9
    DEAD[n] = dict(x=math.cos(ang)*d, y=3+math.sin(ang)*d*.85, rx=r['rx']*k, ry=r['ry']*k,
                   a=boom.uniform(-180,180), z=boom.uniform(0,7), w=r['w'])

def lerp(a,b,t): return a+(b-a)*t
def smooth(t): return t*t*(3-2*t)

def blend(a, b, t, lift=0):
    out = {}
    for n in ROCKS:
        p, q = a[n], b[n]
        r = {k: lerp(p[k], q[k], t) for k in ('x','y','rx','ry','a','z')}
        r['y'] -= lift*math.sin(math.pi*t)
        r['w'] = p['w']
        out[n] = r
    return out

def pose(lean=0, bob=0, sway=0, armL=0, armR=0, raise_=0, spread=0, crouch=0):
    """Return a standing pose with body rotation, arm swing and overhead raise."""
    p = {n: dict(r) for n,r in ROCKS.items()}
    for n,r in p.items():
        side = 'L' if ('armL' in n or 'fistL' in n or 'knL' in n or 'shL' in n) else \
               'R' if ('armR' in n or 'fistR' in n or 'knR' in n or 'shR' in n) else None
        if side:
            s = -1 if side=='L' else 1
            sw = armL if side=='L' else armR
            k = .35 if n.startswith('sh') else .7 if n.startswith('arm') else 1
            r['y'] += sw*k
            r['x'] += s*spread*k
            # Raised arms get closer to the camera: bigger and pulled back
            r['y'] -= raise_*18*k
            r['x'] -= s*raise_*5*k
            g = 1 + raise_*.35*k
            r['rx'] *= g; r['ry'] *= g
            r['z'] += 5*(raise_ > .3)
            if n.startswith('kn'):
                fx = s*19.5
                r['x'] += (ROCKS[n]['x']-fx)*(g-1)
        if n in ('head','brow'):
            r['y'] += crouch
        if n.startswith('heel'):
            s = -1 if n.endswith('L') else 1
            r['y'] -= s*lean*.35
    c, s_ = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    for r in p.values():
        x,y = r['x'], r['y']
        r['x'], r['y'] = x*c - y*s_ + sway, x*s_ + y*c + bob
        r['a'] += lean
    return p

def noise(*k):
    return random.Random(hash(k) & 0xffffffff).random()

def draw_rocks(img, p):
    ids, val = {}, {}
    order = sorted(p, key=lambda n: p[n]['z'])
    for idx,n in enumerate(order):
        r = p[n]; cx, cy = CX+r['x'], CY+r['y']
        ca, sa = math.cos(math.radians(r['a'])), math.sin(math.radians(r['a']))
        R = int(max(r['rx'],r['ry'])*1.2)+2
        for y in range(int(cy)-R, int(cy)+R+1):
            for x in range(int(cx)-R, int(cx)+R+1):
                if not (0<=x<F and 0<=y<F): continue
                dx,dy = x-cx, y-cy
                lx,ly = dx*ca+dy*sa, -dx*sa+dy*ca
                u,v = lx/r['rx'], ly/r['ry']
                t = (math.atan2(v,u)/(2*math.pi))%1*9; k=int(t); f=t-k
                edge = r['w'][k%9]*(1-f)+r['w'][(k+1)%9]*f
                d = math.hypot(u,v)/edge
                if d <= 1:
                    light = -(dx/r['rx']+dy/r['ry'])*.55
                    # Grain is tied to local rock coordinates, so it moves with the rock
                    g = noise(n, round(lx), round(ly))
                    ids[x,y] = idx
                    val[x,y] = (2.5 + light*2.4 + (1-d*d) + (g-.5)*.7, n, lx, ly)
    for (x,y),i in ids.items():
        nb = [ids.get(q) for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))]
        v,n,lx,ly = val[x,y]
        if None in nb or any(j>i for j in nb):
            img.putpixel((x,y), OUT+(255,)); continue
        c = PAL[max(0,min(6,round(v)))]
        # Moss patches and cracks, also in local coordinates
        for rock_name, mx, my, mr in (('shL',-3,-4,5), ('bladeR',1,-1,4), ('armR',0,-4,3)):
            if n==rock_name:
                d = math.hypot(lx-mx, ly-my)
                g = noise('moss', n, round(lx), round(ly))
                if d<=mr and g > d/(mr+1): c = MOSS[int(g*97)%3]
        if n in ('torso','fistR','armL','shR') and abs(lx - ly*.6 - 3 - (round(ly)%3==0)) < .6 and -5<ly<3:
            c = OUT
        img.putpixel((x,y), c+(255,))

def crystal(img, x, y, rx, ry, glow=1.0):
    cols = [(200,255,250),(70,215,220),(30,130,155)]
    if glow < .66: cols = [(70,215,220),(30,130,155),(35,78,98)]
    if glow < .25: cols = [(35,78,98),(40,56,76),(40,48,64)]
    for yy in range(int(y-ry)-2, int(y+ry)+3):
        for xx in range(int(x-rx)-2, int(x+rx)+3):
            if not (0<=xx<F and 0<=yy<F): continue
            d = abs(xx-x)/rx + abs(yy-y)/ry
            if d<=1: img.putpixel((xx,yy), cols[0 if d<.35 else 1 if d<.7 else 2]+(255,))
            elif d<=1.35: img.putpixel((xx,yy), OUT+(255,))

def features(img, p, rune=1.0, eyes=1.0):
    t, h = p['torso'], p['head']
    a = math.radians(t['a'])
    if rune > 0:
        crystal(img, CX+t['x']+6*math.sin(a), CY+t['y']-6*math.cos(a), 4.5, 5.5, rune)
    if eyes > 0:
        a = math.radians(h['a'])
        for s in (-1,1):
            ex = CX+h['x'] + s*4*math.cos(a) - 7*math.sin(a)
            ey = CY+h['y'] + s*4*math.sin(a) + 7*math.cos(a)
            for dx in (0,1):
                px, py = int(ex-.5)+dx, int(ey)
                if eyes > .6: img.putpixel((px,py),(255,245,170,255))
                img.putpixel((px,py+1), ((70,215,220) if eyes>.3 else (35,100,120))+(255,))

def pebble(d, x, y, s, col=4):
    d.rectangle([x-s-1,y-s,x+s+1,y+s], fill=OUT+(255,))
    d.rectangle([x-s,y-s-1,x+s,y+s+1], fill=OUT+(255,))
    d.rectangle([x-s,y-s,x+s,y+s], fill=PAL[col-1]+(255,))
    d.rectangle([x-s,y-s,x,y], fill=PAL[col+1]+(255,))

def dust(d, x, y, r, a):
    if r < 1 or a <= 0: return
    d.ellipse([x-r,y-r,x+r,y+r], fill=(150,132,112,int(a)))
    d.ellipse([x-r*.7,y-r*.8,x+r*.4,y+r*.3], fill=(196,178,152,int(a)))

def crater(img, x, y, r, alpha):
    layer = Image.new('RGBA',(F,F))
    d = ImageDraw.Draw(layer); g = random.Random(int(x*13+y))
    d.ellipse([x-r,y-r*.6,x+r,y+r*.6], fill=(62,48,44,alpha))
    d.ellipse([x-r*.65,y-r*.4,x+r*.65,y+r*.4], fill=(30,22,26,alpha))
    d.arc([x-r,y-r*.6,x+r,y+r*.6], 20, 160, fill=(150,126,104,alpha))
    for i in range(7):
        a = i*6.283/7 + g.uniform(-.3,.3)
        pts = [(x+math.cos(a)*r*.8, y+math.sin(a)*r*.48)]
        for k in (1.3,1.8):
            a2 = a+g.uniform(-.25,.25)
            pts.append((x+math.cos(a2)*r*k, y+math.sin(a2)*r*k*.6))
        d.line(pts, fill=(30,22,26,alpha), width=1)
    img.alpha_composite(layer)

def overlay(img, fn):
    layer = Image.new('RGBA',(F,F)); fn(ImageDraw.Draw(layer)); img.alpha_composite(layer)

def frame(p, rune=1.0, eyes=1.0, under=None, over=None):
    img = Image.new('RGBA',(F,F))
    if under: under(img)
    draw_rocks(img, p); features(img, p, rune, eyes)
    if over: overlay(img, over)
    return img

def ring(n, x, y, radius, fn):
    for i in range(n):
        a = i*6.283/n + .3
        fn(i, x+math.cos(a)*radius, y+math.sin(a)*radius*.65)

ANIM = {}

# 1. Spawn: heap -> golem
spawn = [frame(HEAP, 0, 0)]
spawn.append(frame(HEAP, .2, 0))
shake = {n: dict(r, x=r['x']+(noise('s',n)-.5)*4, y=r['y']+(noise('t',n)-.5)*3) for n,r in HEAP.items()}
spawn.append(frame(shake, .5, 0, over=lambda d: ring(8,48,52,22, lambda i,x,y: dust(d,x,y,3,130))))
for i,t in enumerate((.2,.45,.72,.92)):
    spawn.append(frame(blend(HEAP, ROCKS, smooth(t), lift=8), .5+t*.5, 0 if t<.7 else .5,
        over=lambda d,t=t: ring(9,48,54,20+t*18, lambda j,x,y: dust(d,x,y,4*(1-t)+1,150*(1-t*.7)))))
spawn.append(frame(pose(), 1, 1))
ANIM['spawn'] = (spawn, 8, False)

# 2. Idle breathing
ANIM['idle'] = ([frame(pose(bob=b, spread=s), r, 1) for b,s,r in
                 ((0,0,1),(0,.6,1),(1,1,.6),(0,.6,.6))], 4, True)

# 3. Walk: rock the body left and right, swing arms in turn
walk = []
for i in range(8):
    ph = i/8*6.283; s = math.sin(ph)
    foot = -1 if s>0 else 1
    def puff(d, foot=foot, i=i):
        if i%4==2: dust(d, 48-foot*16, 24, 3, 130); dust(d, 48-foot*20, 27, 2, 110)
    walk.append(frame(pose(lean=s*11, sway=s*2, bob=abs(math.cos(ph))*1.5, armL=s*5, armR=-s*5), 1, 1, over=puff))
ANIM['walk'] = (walk, 10, True)

# 4. Attack: raise arms, slam the ground
IX, IY = 48, 70
def holes(alpha, size=1.0):
    def f(img):
        for sx in (-18,18): crater(img, IX+sx, IY-4, 11*size, alpha)
        crater(img, IX, IY+9, 7*size, alpha)
    return f

def impact(k, top=True):
    def f(d):
        if top and k==0:
            for sx in (-18,18):
                x,y = IX+sx, IY-2
                for a in range(8):
                    a *= .785
                    d.line([x+math.cos(a)*8,y+math.sin(a)*6,x+math.cos(a)*15,y+math.sin(a)*11], fill=(255,245,190,255), width=2)
        r = 14+k*10
        if not top and k<3:
            d.arc([IX-r*1.4,IY-r*.7,IX+r*1.4,IY+r*.7], 0, 360, fill=(255,236,180,230-k*60), width=3-k)
        if not top: ring(12, IX, IY, 16+k*7, lambda i,x,y: dust(d,x,y,5-k,190-k*45))
        if top: ring(9, IX, IY+4-k*(3-k)*3, 14+k*8, lambda i,x,y: pebble(d,int(x),int(y),1 if i%3 else 2) if k<3 or i%2 else None)
    return f

def both(h, fx):
    def f(img): h(img); overlay(img, fx)
    return f

att = [
    frame(pose(crouch=2, armL=-4, armR=-4, spread=2), 1, 1),
    frame(pose(raise_=.45, spread=3, bob=-1), 1, 1),
    frame(pose(raise_=1.0, spread=2, bob=-3, crouch=-2), 1, 1),
    frame(pose(raise_=.5, armL=4, armR=4, bob=1), 1, 1),
    frame(pose(armL=8, armR=8, bob=4, crouch=3), 1, 1, under=both(holes(255), impact(0,False)), over=impact(0)),
    frame(pose(armL=8, armR=8, bob=3, crouch=2), 1, 1, under=both(holes(255), impact(1,False)), over=impact(1)),
    frame(pose(armL=5, armR=5, bob=2), 1, 1, under=both(holes(210), impact(2,False)), over=impact(2)),
    frame(pose(armL=2, armR=2), 1, 1, under=both(holes(120), impact(3,False)), over=impact(3)),
]
ANIM['attack'] = (att, 12, False)

# 5. Death: fall apart into rock piles and crystals
def shards(t, fade=1.0):
    def f(d):
        g = random.Random(99)
        for i in range(11):
            a = i*2.39996+1; dist = g.uniform(8,38)*t
            x = 48+math.cos(a)*dist
            y = 38+math.sin(a)*dist*.85 - math.sin(math.pi*min(t,1))*9
            s = g.choice((3,4,4,5)); k = g.uniform(-2,2)
            pts = [(x+k,y-s-1),(x+s*.75,y),(x-k*.5,y+s),(x-s*.75,y)]
            d.polygon(pts, fill=(70,215,220,255), outline=OUT+(255,))
            d.line([pts[0],(x,y)], fill=(200,255,250,int(255*fade)))
    return f

death = [
    frame(pose(lean=-6, sway=-2), .5, 1),
    frame(pose(lean=8, sway=3, spread=3), 1, .6,
          over=lambda d: d.line([46,27,50,34,45,39,51,46], fill=(170,255,250,255), width=2)),
]
base = pose(spread=4)
for j,t in enumerate((.12,.35,.6,.82,1.0)):
    mix = blend(base, DEAD, 1-(1-t)**2, lift=6)
    sh = shards(t)
    def over(d, t=t, sh=sh, j=j):
        ring(10,48,45,10+t*34, lambda i,x,y: dust(d,x,y,6-j,190-j*40))
        sh(d)
        if j==0: d.ellipse([39,26,57,44], fill=(220,255,250,230))
    death.append(frame(mix, 0, max(0,.5-t), over=over))
death.append(frame(DEAD, 0, 0, over=shards(1.0, .3)))
ANIM['death'] = (death, 10, False)

# 6. Sleep: golem folds back into the initial heap
sleep = [frame(pose(), 1, 1), frame(pose(crouch=-2, spread=-1, bob=1), .7, .5)]
for t in (.25,.5,.75,.92):
    sleep.append(frame(blend(ROCKS, HEAP, smooth(t)), max(.1,1-t), 0,
        over=lambda d,t=t: ring(8,48,54,24, lambda i,x,y: dust(d,x,y,3.5*math.sin(math.pi*t),110))))
sleep.append(frame(HEAP, 0, 0))
ANIM['sleep'] = (sleep, 8, False)

# Export: sheet (one animation per row), metadata, GIF previews
cols = max(len(v[0]) for v in ANIM.values())
sheet = Image.new('RGBA', (cols*F, len(ANIM)*F))
meta = {"frameWidth":F, "frameHeight":F, "anchor":[int(CX),int(CY)], "animations":{}}
for row,(name,(frames,fps,loop)) in enumerate(ANIM.items()):
    for i,fr in enumerate(frames): sheet.alpha_composite(fr, (i*F,row*F))
    meta["animations"][name] = {"row":row, "frames":len(frames), "fps":fps, "loop":loop}
sheet.save('golem_sheet.png')
json.dump(meta, open('golem_sheet.json','w'), indent=2)

def on_bg(fr):
    bg = Image.new('RGBA',(F,F),(58,54,66,255)); bg.alpha_composite(fr)
    return bg.convert('RGB').resize((F*4,F*4), Image.NEAREST)

seq, dur = [], []
for name in ('spawn','idle','walk','walk','attack','idle','sleep','spawn','death'):
    frames,fps,_ = ANIM[name]
    for fr in frames: seq.append(on_bg(fr)); dur.append(int(1000/fps))
dur[-1] = 1500
seq[0].save('golem_demo.gif', save_all=True, append_images=seq[1:], duration=dur, loop=0)

prev = Image.new('RGBA', sheet.size, (58,54,66,255)); prev.alpha_composite(sheet)
prev.resize((sheet.width*2, sheet.height*2), Image.NEAREST).save('sheet_preview.png')
with zipfile.ZipFile('golem_sprite.zip','w') as z:
    z.write('golem_sheet.png'); z.write('golem_sheet.json')
    for name,(frames,_,_) in ANIM.items():
        for i,fr in enumerate(frames):
            fr.save('f.png'); z.write('f.png', f'frames/{name}_{i:02d}.png')
print(meta, sheet.size)
