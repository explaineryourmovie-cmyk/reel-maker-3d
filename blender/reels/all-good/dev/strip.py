import sys
from PIL import Image, ImageDraw
# strip.py out.jpg cols width dir f f f ...
out, cols, w, d = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fs = []
for a in sys.argv[5:]:
    if '-' in a:
        p = a.split(':'); st = int(p[1]) if len(p) > 1 else 1
        x, y = p[0].split('-'); fs += list(range(int(x), int(y) + 1, st))
    else: fs.append(int(a))
ims = []
for f in fs:
    im = Image.open(f'{d}/f{f:05d}.png').convert('RGB'); h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((4, 4), str(f), fill=(255, 255, 0)); ims.append(im)
h = ims[0].height; rows = -(-len(ims) // cols)
S = Image.new('RGB', (cols * w, rows * h))
for i, im in enumerate(ims): S.paste(im, (i % cols * w, i // cols * h))
S.save(out, quality=88)
