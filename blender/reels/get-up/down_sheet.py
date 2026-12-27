"""after down.sh: the fading-boy still (echo and real laid over each other), one sheet of all stills"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, os, sys
D = '/tmp/s/'; a, b = [Image.open(D + k + '_clean.png').convert('RGB') for k in ('echo', 'real')]; A, B = [np.asarray(q, np.float32) for q in (a, b)]
x = np.linspace(0, 1, a.width)[None, :, None]; m = np.clip((x - .30) / .22, 0, 1); m = .35 + .65 * (m * m * (3 - 2 * m)); Image.fromarray((A * (1 - m) + B * m).astype('uint8')).save(D + 'turn.png')
N = [('count', '0:23'), ('nose', '0:24.5'), ('echo', '0:26'), ('turn', '0:30'), ('real', '0:30.5'), ('fist', '0:31.5'), ('knees', '0:37.5'), ('hand', '0:39'), ('hug', '0:41')]
o = Image.new('RGB', (1240, 2230), (16, 16, 20)); d = ImageDraw.Draw(o); f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/MontserratXB.ttf'), 24)
for i, (k, t) in enumerate(N): X, Y = 10 + i % 3 * 410, 10 + i // 3 * 740; o.paste(Image.open(D + k + '.png').convert('RGB').resize((400, 711), Image.LANCZOS), (X, Y)); d.rectangle((X, Y + 677, X + 92, Y + 711), fill=(16, 16, 20)); d.text((X + 6, Y + 681), t, font=f, fill=(255, 230, 190))
o.save(D + 'down_sheet.png')
