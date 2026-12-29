import json, os, zipfile
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

def frames_without_effects(folder, script, cut, stubs, rename=()):
    """Re-run a sprite script with ground effects disabled to get body-only frames for shadows."""
    src = open(f'{folder}/{script}').read().split(cut)[0]
    if script == 'spider.py': rename = ('hole','pool','burst','bite_fx','clip_to_hole')
    for name in rename:
        src = src.replace(f'def {name}(', f'def _{name}(')
    src = src.replace('ANIM = {}', stubs + '\nANIM = {}')
    old = os.getcwd(); os.chdir(folder)
    env = {}; exec(compile(src, script, 'exec'), env); os.chdir(old)
    return env['ANIM']

def scale2x(a):
    p = np.pad(a, 1, mode='edge')
    E = p[1:-1,1:-1]; B = p[:-2,1:-1]; H = p[2:,1:-1]; D = p[1:-1,:-2]; F = p[1:-1,2:]
    out = np.repeat(np.repeat(E, 2, 0), 2, 1)
    edge = (B != H) & (D != F)
    for (oy,ox,u,v) in ((0,0,D,B),(0,1,F,B),(1,0,D,H),(1,1,F,H)):
        m = edge & (u == v)
        out[oy::2, ox::2][m] = u[m]
    return out

def resize(frame, size):
    """RotSprite-style scaling: keeps pixel-art outlines cleaner than plain nearest."""
    a = np.ascontiguousarray(np.array(frame)).view(np.uint32)[...,0]
    for _ in range(3): a = scale2x(a)
    big = Image.fromarray(np.ascontiguousarray(a[...,None]).view(np.uint8), 'RGBA')
    return big.resize((size,size), Image.NEAREST)

def grade(img):
    """Warm and dim the sprite to match the map, leaving glowing pixels bright."""
    a = np.array(img).astype(np.float32)
    r,g,b = a[...,0], a[...,1], a[...,2]
    glow = ((g > 150) & (b > 150) & (r < 210)) | ((r > 200) & (g < 90))
    mul = np.where(glow[...,None], 1.0, np.array((.88,.83,.74), np.float32))
    a[...,:3] *= mul
    return Image.fromarray(a.clip(0,255).astype(np.uint8), 'RGBA')

def shadow_of(body, size, dx, dy):
    m = body.getchannel('A').point(lambda v: 255 if v > 200 else 0)
    core = Image.new('L', (size,size)); core.paste(m, (dx,dy))
    soft = core.filter(ImageFilter.MaxFilter(5))
    alpha = np.maximum(np.array(core)//255*140, np.array(soft)//255*65).astype(np.uint8)
    out = Image.new('RGBA', (size,size), (8,7,10,0)); out.putalpha(Image.fromarray(alpha))
    return out

def build(name, folder, script, cut, stubs, rename, size, offset):
    body = frames_without_effects(folder, script, cut, stubs, rename)
    meta = json.load(open(f'{folder}/{name}_sheet.json'))
    sheet = Image.open(f'{folder}/{name}_sheet.png').convert('RGBA')
    f = meta['frameWidth']; k = size / f
    cols, rows = sheet.width//f, sheet.height//f
    plain = Image.new('RGBA', (cols*size, rows*size)); shadows = plain.copy()
    for anim, info in meta['animations'].items():
        for i in range(info['frames']):
            y = info['row']
            fr = grade(resize(sheet.crop((i*f, y*f, (i+1)*f, (y+1)*f)), size))
            sh = shadow_of(resize(body[anim][0][i], size), size, *offset)
            plain.alpha_composite(fr, (i*size, y*size)); shadows.alpha_composite(sh, (i*size, y*size))
    combined = shadows.copy(); combined.alpha_composite(plain)
    combined.save(f'{name}_sheet.png'); plain.save(f'{name}_noshadow.png'); shadows.save(f'{name}_shadow.png')
    meta.update(frameWidth=size, frameHeight=size, anchor=[round(v*k) for v in meta['anchor']])
    json.dump(meta, open(f'{name}_sheet.json','w'), indent=2)
    return combined, meta

golem, gm = build('golem', '../golem', 'sprite.py', '# Export', 'overlay = crater = lambda *a, **k: None', (), 128, (8,10))
stubs = "hole = pool = burst = bite_fx = lambda *a, **k: new()\nclip_to_hole = lambda *a, **k: new()"
spider, sm = build('spider', '../spider', 'spider.py', 'cols = max', stubs, (), 80, (5,7))

bg = Image.open('camp_hd.png').convert('RGBA')
def cell(sheet, size, row, i): return sheet.crop((i*size, row*size, (i+1)*size, (row+1)*size))

still = bg.copy()
still.alpha_composite(cell(golem,128,1,0), (710,310))
still.alpha_composite(cell(spider,80,1,0), (1005,350))
still.save('camp_with_monsters.png')
still.crop((620,260,1160,500)).resize((1620,720), Image.NEAREST).save('monsters_closeup.png')

seq = []
for i in range(16):
    im = bg.copy()
    im.alpha_composite(cell(golem,128,2,i%8), (710,310))
    im.alpha_composite(cell(spider,80,2,i%8), (1005,350))
    seq.append(im.crop((620,260,1160,500)).resize((1080,480), Image.NEAREST).convert('RGB'))
seq[0].save('monsters_walk.gif', save_all=True, append_images=seq[1:], duration=95, loop=0)

with zipfile.ZipFile('monsters_fitted.zip','w') as z:
    for n in ('golem','spider'):
        for suf in ('_sheet.png','_noshadow.png','_shadow.png','_sheet.json'): z.write(n+suf)
