"""GPU frames next to the same frames from GitHub: python3 compare.py <gpu dir> <cpu dir> <shift> <out dir>   (gpu frame f = cpu frame f - shift)"""
import glob, json, os, sys
import numpy as np
from PIL import Image

gpu, cpu, shift, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
rows = []
for p in sorted(glob.glob(gpu + '/f?????.png')):
    f = int(os.path.basename(p)[1:6])
    q = '%s/f%05d.png' % (cpu, f - shift)
    if not os.path.exists(q):
        continue
    a, b = (np.asarray(Image.open(x).convert('RGB'), np.int16) for x in (p, q))
    d = np.abs(a - b)
    rows.append(dict(frame=f, mean=round(float(d.mean()), 3), over16=round(float((d.max(2) > 16).mean() * 100), 3), bright=round(float(a.mean() - b.mean()), 3)))
if not rows:
    raise SystemExit('no matching frames')
worst = sorted(rows, key=lambda r: -r['mean'])
json.dump(dict(frames=len(rows), mean=round(sum(r['mean'] for r in rows) / len(rows), 3), worst=worst[:5]), open(out + '/compare.json', 'w'), indent=1)
print(open(out + '/compare.json').read())
pick = sorted({rows[len(rows) * k // 4]['frame'] for k in range(4)} | {worst[0]['frame']})
for f in pick:
    im = [Image.open(x).convert('RGB') for x in ('%s/f%05d.png' % (cpu, f - shift), '%s/f%05d.png' % (gpu, f))]
    s = Image.new('RGB', (im[0].width * 2 + 20, im[0].height), 'white')
    s.paste(im[0], (0, 0))
    s.paste(im[1], (im[0].width + 20, 0))
    s.save('%s/github_left_gpu_right_%05d.jpg' % (out, f), quality=92)
