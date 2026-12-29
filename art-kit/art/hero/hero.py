from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

F = 80
OUT = (20,15,20,255)

def tone(c, d): return tuple(max(0,min(255,v+d)) for v in c)+(255,)

def part(img, color, shapes, depth=2):
    """Draw one body part: outline, lit top-left rim, shaded bottom-right rim."""
    m = Image.new('L',(F,F)); d = ImageDraw.Draw(m)
    for kind, pts in shapes:
        (d.polygon if kind=='p' else d.ellipse)(pts, fill=255)
    img.paste(Image.new('RGBA',(F,F),OUT), (0,0), m.filter(ImageFilter.MaxFilter(3)))
    img.paste(Image.new('RGBA',(F,F),tone(color,0)), (0,0), m)
    hi = ImageChops.subtract(m, ImageChops.offset(m, depth, depth))
    lo = ImageChops.subtract(m, ImageChops.offset(m, -depth-1, -depth-1))
    img.paste(Image.new('RGBA',(F,F),tone(color,32)), (0,0), hi)
    img.paste(Image.new('RGBA',(F,F),tone(color,-30)), (0,0), lo)

def lines(img, color, *segs, width=1):
    d = ImageDraw.Draw(img)
    for s in segs: d.line(s, fill=color, width=width)

STEEL, GOLD, LEATHER, SKIN = (150,156,168), (196,156,66), (104,70,46), (196,146,112)

def sword(img):
    # Held in the hero's right hand (screen left), pointing forward
    part(img, (182,190,204), [('p',[(18,49),(23,49),(22,69),(20,74),(18,69)])])
    lines(img, (236,242,250,255), [(19,50),(19,69)])
    lines(img, (116,122,140,255), [(21,50),(21,68)])
    part(img, GOLD, [('p',[(14,46),(27,46),(27,49),(14,49)])], 1)

def shield_round(img, face, rim):
    part(img, rim, [('e',[51,39,71,61])])
    part(img, face, [('e',[54,42,68,58])])
    lines(img, tone(face,-44), [(58,43),(58,57)], [(64,43),(64,57)])
    part(img, STEEL, [('e',[58,47,64,53])], 1)

def shield_heater(img, face, rim):
    part(img, rim, [('p',[(52,40),(70,40),(70,52),(61,64),(52,52)])])
    part(img, face, [('p',[(55,43),(67,43),(67,51),(61,59),(55,51)])])
    lines(img, tone(GOLD,0), [(61,44),(61,57)], [(56,48),(66,48)], width=2)

def hero(kind):
    img = Image.new('RGBA',(F,F))
    cloak = {'ranger':(52,88,62), 'knight':(128,36,40), 'wanderer':(52,66,108)}[kind]
    armor = {'ranger':LEATHER, 'knight':STEEL, 'wanderer':(84,78,86)}[kind]
    # Boots peek out in front
    part(img, (64,44,34), [('e',[30,47,37,57])], 1); part(img, (64,44,34), [('e',[43,47,50,57])], 1)
    # Cloak trails behind (up the screen)
    part(img, cloak, [('p',[(23,35),(27,22),(30,12),(34,16),(38,9),(43,16),(48,11),(52,22),(57,35),(52,42),(28,42)])], 3)
    lines(img, tone(cloak,-46), [(32,17),(34,34)], [(40,13),(40,33)], [(48,17),(46,34)])
    lines(img, tone(cloak,26), [(29,24),(31,36)], [(43,18),(43,32)])
    # Arms
    part(img, armor, [('p',[(22,34),(30,36),(24,48),(17,45)])])
    part(img, armor, [('p',[(58,34),(50,36),(55,49),(62,45)])])
    sword(img)
    part(img, LEATHER, [('e',[16,41,25,49])], 1)          # sword glove
    # Torso and shoulders
    part(img, armor, [('e',[25,30,55,48])], 3)
    for x in (21,45):
        part(img, armor, [('e',[x,28,x+14,44])], 3)
        if kind=='knight':
            lines(img, tone(GOLD,0), [(x+3,41),(x+11,41)], width=2)
        if kind=='ranger':
            lines(img, tone(armor,-44), [(x+3,35),(x+11,35)], [(x+3,39),(x+11,39)])
    if kind=='wanderer':
        part(img, (168,150,120), [('e',[20,27,36,42])], 2)   # fur mantle
        for x,y in ((23,31),(27,29),(31,33),(25,37),(30,39)):
            lines(img, (112,96,76,255), [(x,y),(x+1,y+3)])
    # Head
    if kind=='ranger':
        part(img, cloak, [('p',[(29,31),(34,25),(40,23),(46,25),(51,31),(50,44),(45,49),(35,49),(30,44)])], 3)
        part(img, (30,22,22), [('p',[(34,44),(40,41),(46,44),(44,49),(36,49)])], 1)
        lines(img, tone(SKIN,0), [(37,48),(43,48)], width=2)
        lines(img, tone(cloak,-46), [(40,25),(40,40)])
    elif kind=='knight':
        part(img, STEEL, [('e',[30,27,50,49])], 4)
        lines(img, tone(GOLD,0), [(40,28),(40,48)], width=2)
        lines(img, OUT, [(33,46),(38,46)], [(43,46),(47,46)])
        part(img, (170,44,44), [('p',[(38,30),(40,14),(45,19),(43,32),(40,38)])], 2)   # plume
    else:
        part(img, (146,88,44), [('e',[30,27,50,48])], 3)
        part(img, SKIN, [('p',[(35,45),(45,45),(43,50),(37,50)])], 1)
        lines(img, (96,52,28,255), [(40,29),(36,38),(35,45)], [(41,29),(46,37),(46,44)], [(40,29),(41,44)])
        lines(img, (190,126,66,255), [(35,32),(32,40)], [(43,30),(47,35)])
    # Shield on the hero's left arm (screen right)
    if kind=='knight': shield_heater(img, (128,36,40), STEEL)
    elif kind=='ranger': shield_round(img, (132,92,56), STEEL)
    else: shield_round(img, (52,66,108), LEATHER)
    return img

def with_shadow(sp, dx=5, dy=7):
    m = sp.getchannel('A')
    core = Image.new('L',(F,F)); core.paste(m,(dx,dy))
    a = ImageChops.lighter(core.point(lambda v: v*130//255), core.filter(ImageFilter.MaxFilter(5)).point(lambda v: v*60//255))
    out = Image.new('RGBA',(F,F),(8,7,10,0)); out.putalpha(a); out.alpha_composite(sp)
    return out

heroes = [hero(k) for k in ('ranger','knight','wanderer')]
for k,h in zip(('ranger','knight','wanderer'), heroes): with_shadow(h).save(f'hero_{k}.png')

# Presentation: the three variants side by side, enlarged
S = 6
board = Image.new('RGBA',(F*3*S, F*S+50),(62,56,52,255))
d = ImageDraw.Draw(board)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
for i,(h,label) in enumerate(zip(heroes, ('1. Слідопит','2. Лицар','3. Мандрівник'))):
    board.alpha_composite(with_shadow(h).resize((F*S,F*S), Image.NEAREST), (i*F*S,0))
    d.text((i*F*S+F*S//2, F*S+18), label, font=font, fill=(240,230,210,255), anchor='mm')
board.save('hero_variants.png')

bg = Image.open('../pixel/camp_hd.png').convert('RGBA')
for i,h in enumerate(heroes): bg.alpha_composite(with_shadow(h), (880+i*75, 320))
golem = Image.open('../pixel/golem_sheet.png').crop((0,128,128,256))
bg.alpha_composite(golem, (710,310))
bg.crop((660,260,1140,500)).resize((1440,720), Image.NEAREST).save('hero_on_map.png')
