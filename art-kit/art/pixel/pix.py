import sys
from PIL import Image, ImageEnhance, ImageFilter

src = Image.open(sys.argv[1]).convert('RGB')
print(src.size)

def pixelate(width, colors, sharp):
    h = round(src.height * width / src.width)
    im = src.resize((width, h), Image.LANCZOS) if width != src.width else src.filter(ImageFilter.MedianFilter(3))
    im = im.filter(ImageFilter.UnsharpMask(radius=1, percent=sharp, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.1)
    pal = im.quantize(colors=colors, method=Image.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    return pal.convert('RGBA')

# Full-size version: same pixel scale as the monster sprites
big = pixelate(src.width, 64, 90); big.save('camp_hd.png')
# Half-size version: clearly visible pixels
small = pixelate(src.width // 2, 64, 140); small.save('camp_retro.png')
small.resize((small.width * 2, small.height * 2), Image.NEAREST).save('camp_retro_x2.png')

demo = big.copy()
for path, pos in (('../golem/golem_sheet.png', (720, 320)), ('../spider/spider_sheet.png', (1000, 340))):
    demo.alpha_composite(Image.open(path).crop((0, 96, 96, 192)), pos)
demo.save('camp_with_monsters.png')
demo.crop((0, 0, 672, 378)).resize((1344, 756), Image.NEAREST).save('check.png')
