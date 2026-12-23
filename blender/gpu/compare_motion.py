"""Is a graphics card scene as good as GitHub's, also in motion? python3 compare_motion.py <github dir> <gpu dir> <shift> <first> <last> <out dir> <name>   (gpu frame f = github frame f - shift)
look = difference per frame; flicker = how much each picture jumps against the frame before and after it, the same number on both sides means no extra noise or flicker.
Writes <name>.json, the worst frame side by side at full size and a side by side clip."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

gh, gpu, shift, first, last, out, name = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
os.makedirs(out, exist_ok=True)
font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../tools/fonts', sorted(os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../tools/fonts')))[0]), 30)
F = [f for f in range(first, last + 1) if os.path.exists(f'{gh}/f{f - shift:05d}.png') and os.path.exists(f'{gpu}/f{f:05d}.png')]
if len(F) < 3:
    raise SystemExit('not enough matching frames: %d' % len(F))
load = lambda f: [Image.open(p).convert('RGB') for p in (f'{gh}/f{f - shift:05d}.png', f'{gpu}/f{f:05d}.png')]


def pair(im, w):
    h = im[0].height * w // im[0].width
    s = Image.new('RGB', (w * 2 + 20, h + 50), 'white')
    d = ImageDraw.Draw(s)
    for i, t in enumerate(('GitHub', 'Kaggle')):
        d.text((i * (w + 20) + 12, 6), t, fill='black', font=font)
        s.paste(im[i].resize((w, h), Image.LANCZOS) if w != im[i].width else im[i], (i * (w + 20), 50))
    return s


ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1100x1010', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}.mp4'], stdin=subprocess.PIPE)
rows, hist, jump = [], [], ([], [])
for f in F:
    im = load(f)
    ff.stdin.write(pair(im, 540).tobytes())
    a = [np.asarray(x, np.int16) for x in im]
    d = np.abs(a[0] - a[1])
    rows.append((round(float(d.mean()), 3), round(float((d.max(2) > 16).mean() * 100), 3), f))
    hist = (hist + [(f, a)])[-3:]
    if len(hist) == 3 and hist[2][0] - hist[0][0] == 2:
        for i in (0, 1):
            jump[i].append(float(np.abs(hist[0][1][i] - 2 * hist[1][1][i] + hist[2][1][i]).mean()) / 2)
ff.stdin.close()
ff.wait()
worst = max(rows)
pair(load(worst[2]), 1080).save(f'{out}/{name}_worst_{worst[2]:05d}.jpg', quality=93)
j = [np.array(x) for x in jump]
rep = dict(name=name, frames=len(F), look_mean=round(float(np.mean([r[0] for r in rows])), 3), pixels_off_percent=round(float(np.mean([r[1] for r in rows])), 3), worst_frame=worst[2], worst_look=worst[0], worst_off_percent=worst[1],
           flicker_github=round(float(j[0].mean()), 3), flicker_kaggle=round(float(j[1].mean()), 3), flicker_worst_extra=round(float((j[1] - j[0]).max()), 3))
print(json.dumps(rep))
json.dump(rep, open(f'{out}/{name}.json', 'w'))
