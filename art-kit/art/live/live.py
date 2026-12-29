import math, random, json, shutil, subprocess, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FPS, N = 12, 144                      # 12 second seamless loop
bg = Image.open('../pixel/camp_hd.png').convert('RGBA')
W, H = bg.size

# ---------- flame sprite (8-frame loop) ----------
def flame_frames(w, h, seed):
    rng = random.Random(seed); ph = [rng.uniform(0,6.283) for _ in range(6)]
    out = []
    for f in range(8):
        a = f/8*2*math.pi
        img = Image.new('RGBA',(w,h)); px = img.load()
        base = h-3
        for y in range(h):
            for x in range(w):
                t = (base-y)/(h*.82)          # 0 at the bottom, 1 at the tip
                if t < -.12 or t > 1.15: continue
                sway = (math.sin(a+t*5+ph[0])*.16 + math.sin(2*a+t*9+ph[1])*.09)*max(t,0)*w
                half = w*.36*max(0,1-max(t,0))**.75*(1+.22*math.sin(2*a+t*11+ph[2]))
                if t < 0: half = w*.3*(1+t*5)
                tongue = 1 + .28*math.sin(a*1+x*.9+ph[3]) + .16*math.sin(a*3+x*1.7+ph[4])
                if half <= 0 or t > tongue: continue
                d = abs(x-(w-1)/2-sway)/half
                if d > 1: continue
                heat = (1-d*.75)*(1-max(t,0)*.72)
                col = (255,246,190) if heat>.78 else (255,196,62) if heat>.55 else (242,122,28) if heat>.32 else (178,52,18)
                px[x,y] = col+(255 if heat>.2 else 190,)
        out.append(img)
    return out

FIRES = [  # name, centre of the flame base, size, phase, glow radius
    ('torch_top',    (1141,116), (18,30), 0, 46),
    ('torch_bottom', (1255,216), (18,30), 3, 46),
    ('campfire',     (1131,554), (28,34), 5, 72),
]
flames = {n: flame_frames(*size, seed=i+2) for i,(n,_,size,_,_) in enumerate(FIRES)}
FORGE = (231,267)

# ---------- additive light ----------
def add_glow(arr, x, y, radius, color, strength):
    x0,x1 = max(0,x-radius), min(W,x+radius); y0,y1 = max(0,y-radius), min(H,y+radius)
    yy,xx = np.mgrid[y0:y1, x0:x1]
    k = np.clip(1-np.hypot(xx-x,(yy-y)*1.15)/radius, 0, 1)**1.7
    k = np.floor(k*9)/9*strength
    arr[y0:y1,x0:x1,:3] += k[...,None]*np.array(color, np.float32)

def flicker(i, phase):
    a = i/N*2*math.pi
    return .72 + .16*math.sin(a*19+phase) + .12*math.sin(a*31+phase*2.3)

# ---------- water shimmer ----------
rgb = np.array(bg)[...,:3].astype(int)
river = Image.new('L',(W,H))
ImageDraw.Draw(river).polygon([(455,0),(600,0),(640,60),(725,135),(790,190),(800,260),(830,322),(690,322),(700,250),
    (660,200),(560,120),(470,45)], fill=255)
ImageDraw.Draw(river).polygon([(722,442),(850,442),(862,520),(800,585),(760,640),(690,690),(600,756),(470,756),
    (560,690),(640,630),(700,560),(720,500)], fill=255)
water = (np.array(river)>0) & (rgb[...,2] >= rgb[...,0]-4) & (rgb.sum(axis=2) < 250)
rng = random.Random(8)
ys, xs = np.nonzero(water)
RIPPLES = [(int(xs[j]), int(ys[j]), rng.randrange(36), rng.randint(5,11)) for j in (rng.randrange(len(xs)) for _ in range(230))]

def ripples(i):
    layer = Image.new('RGBA',(W,H)); d = ImageDraw.Draw(layer)
    for x,y,ph,l in RIPPLES:
        t = ((i+ph)%36)/36
        yy, xx = int(y+t*14), int(x+t*3)
        if yy+3 < H and xx+l < W and water[yy,xx] and water[yy,min(W-1,xx+l)]:
            a = int(110*math.sin(math.pi*t))
            d.line([xx,yy,xx+l//2,yy+2,xx+l,yy+1], fill=(150,192,200,a))
    return layer

# ---------- smoke and embers ----------
def particles(i):
    layer = Image.new('RGBA',(W,H))
    for sx,sy,count,life,rise,size in ((193,209,9,48,62,9), (1131,526,6,48,55,7)):
        for k in range(count):
            t = ((i + k*life/count) % life)/life
            x = sx + t*22 + math.sin(t*7+k)*5; y = sy - t*rise; r = 2+t*size
            puff = Image.new('RGBA',(W,H)); ImageDraw.Draw(puff).ellipse([x-r,y-r,x+r,y+r], fill=(160,155,150,int(95*(1-t))))
            layer.alpha_composite(puff)
    d = ImageDraw.Draw(layer)
    for j,(sx,sy) in enumerate([f[1] for f in FIRES]+[FORGE]):
        for k in range(7):
            life = 24; t = ((i+k*7+j*5)%life)/life
            r = random.Random(j*31+k)
            x = sx + r.uniform(-8,8) + math.sin(t*9+k)*4 + t*r.uniform(-10,14); y = sy - 8 - t*r.uniform(22,46)
            if t < .85:
                s = 1 if t < .4 else 0
                d.rectangle([x,y,x+s,y+s], fill=(255,int(220-150*t),60,int(255*(1-t))))
    return layer

# ---------- birds ----------
class Scaled:
    def __init__(self, d, k): self.d, self.k = d, k
    def _s(self, v):
        if isinstance(v, list): return [self._s(p) for p in v]
        if isinstance(v, tuple): return tuple(c*self.k for c in v)
        return v*self.k
    def polygon(self, xy, **kw): self.d.polygon(self._s(xy), **kw)
    def line(self, xy, **kw): self.d.line(self._s(xy), **kw)
    def ellipse(self, xy, **kw): self.d.ellipse(self._s(xy), **kw)

def bird_frames():
    out = []
    for lift in (1.0, .45, -.1, -.6, -.1, .45):
        img = Image.new('RGBA',(48,48)); d = Scaled(ImageDraw.Draw(img), 1.5)
        span = 14-abs(lift)*4; tip = -lift*7
        for s in (-1,1):   # wings, seen from above, bird flies to the right
            d.polygon([(19,16),(17,16+s*4),(13+tip,16+s*span),(11+tip*.6,16+s*(span-2)),(13,16+s*3),(13,16)],
                      fill=(34,30,34,255), outline=(14,12,16,255))
            d.line([(17,16+s*3),(13+tip,16+s*(span-1))], fill=(84,76,80,255))
        d.ellipse([9,14,22,18], fill=(46,40,44,255), outline=(14,12,16,255))
        d.polygon([(10,16),(4,13),(6,16),(4,19)], fill=(28,24,28,255))
        d.ellipse([20,14,25,18], fill=(52,46,50,255), outline=(14,12,16,255))
        d.line([(25,16),(27,16)], fill=(196,150,70,255))
        out.append(img)
    return out
BIRDS = bird_frames()
FLOCKS = [  # start frame, duration, start, end, offsets of birds in the flock
    (8, 62, (-60,170), (1420,40), [(0,0),(-34,22),(-30,-24),(-66,6)]),
    (82, 56, (1400,520), (-90,330), [(0,0),(38,26),(70,-8)]),
]

def birds(i, shadows):
    layer = Image.new('RGBA',(W,H))
    for start, dur, a, b, offs in FLOCKS:
        if not start <= i < start+dur: continue
        t = (i-start)/(dur-1)
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        for n,(ox,oy) in enumerate(offs):
            x = a[0]+(b[0]-a[0])*t+ox; y = a[1]+(b[1]-a[1])*t+oy+math.sin(t*9+n)*7
            fr = BIRDS[(i+n*2)%6].rotate(-ang, resample=Image.NEAREST)
            if shadows:    # high above the ground, so the shadow is far away and faint
                sh = Image.new('RGBA',(48,48),(5,5,8,0)); sh.putalpha(fr.getchannel('A').point(lambda v: v*85//255))
                layer.paste(sh, (int(x+38),int(y+62)), sh)
            else:
                layer.paste(fr, (int(x-24),int(y-24)), fr)
    return layer

# ---------- compose ----------
def frame(i):
    im = bg.copy()
    im.alpha_composite(ripples(i))
    im.alpha_composite(birds(i, True))
    arr = np.array(im).astype(np.float32)
    for name,(x,y),_,ph,radius in FIRES:
        add_glow(arr, x, y-6, radius, (120,62,14), flicker(i,ph)*.75)
    add_glow(arr, *FORGE, 62, (150,50,6), flicker(i,1.7)*.8)
    add_glow(arr, FORGE[0], FORGE[1], 17, (110,80,20), flicker(i,4.1))
    im = Image.fromarray(arr.clip(0,255).astype(np.uint8), 'RGBA')
    for name,(x,y),(w,h),ph,_ in FIRES:
        im.alpha_composite(flames[name][(i*1+ph)%8], (x-w//2, y-h+3))
    im.alpha_composite(particles(i))
    im.alpha_composite(birds(i, False))
    return im

shutil.rmtree('frames', ignore_errors=True)
import os; os.mkdir('frames')
for i in range(N): frame(i).convert('RGB').save(f'frames/{i:03d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i','frames/%03d.png','-c:v','libx264',
                '-crf','16','-pix_fmt','yuv420p','camp_live.mp4'], check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i','frames/%03d.png','-vf',
    'scale=896:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none',
    '-loop','0','camp_live.gif'], check=True)

# ---------- assets for the game engine ----------
def strip(frames, path):
    w,h = frames[0].size; s = Image.new('RGBA',(w*len(frames),h))
    for i,f in enumerate(frames): s.paste(f,(i*w,0))
    s.save(path)
meta = {"map":"camp_hd.png","fps":12,"fires":[],"forge":{"position":list(FORGE),"glowRadius":62},
        "birds":{"file":"bird.png","frame":[48,48],"frames":6,"facing":"right","intervalSeconds":[6,20],"flockSize":[1,4]}}
for name,pos,(w,h),ph,radius in FIRES:
    strip(flames[name], f'{name}.png')
    meta["fires"].append({"file":f'{name}.png',"frame":[w,h],"frames":8,"base":list(pos),"glowRadius":radius})
strip(BIRDS,'bird.png')
json.dump(meta, open('camp_fx.json','w'), indent=2)
with zipfile.ZipFile('camp_fx.zip','w') as z:
    for f in [f'{n}.png' for n in flames]+['bird.png','camp_fx.json']: z.write(f)
    z.write('../pixel/camp_hd.png','camp_hd.png')

# check sheet: close-ups of the fires plus a frame with birds
check = Image.new('RGB',(1344,756+300))
check.paste(frame(36).convert('RGB'),(0,0))
for k,box in enumerate(((1100,70,1180,145),(1095,505,1170,580),(195,230,270,305))):
    check.paste(frame(5).crop(box).resize((300,300), Image.NEAREST).convert('RGB'), (k*320,756))
check.save('check.png')
