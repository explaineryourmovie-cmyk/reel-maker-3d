"""Movement at a glance, without rendering (2026-12-25): every frame of a dump as a small stick drawing with the real camera.
python3 scene.py --frames 1074 1112 --dump x.json      (some seconds, no picture is rendered)
python3 strip.py x.json strip.jpg [every nth frame] [columns] [beat length] [second of beat 0]     red dots = things that must lie in a hand"""
import json, math, sys
from PIL import Image, ImageDraw
W, H = 200, 356
def project(p, fr):
    """world point -> pixel and pixels per metre there"""
    f = [b - a for a, b in zip(fr['cam'], fr['tgt'])]; n = math.sqrt(sum(q * q for q in f)); f = [q / n for q in f]; r = [f[1], -f[0], 0]; n = math.hypot(*r[:2]); r = [q / n for q in r]; u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [a - b for a, b in zip(p, fr['cam'])]; dot = lambda a: sum(x * y for x, y in zip(a, d)); k = fr['lens'] / 12 / max(.05, dot(f)) * H / 2; return W / 2 + dot(r) * k, H / 2 - dot(u) * k, k
def picture(fr, label=''):
    im = Image.new('RGB', (W, H), (214, 216, 222)); d = ImageDraw.Draw(im); P = lambda p: project(p, fr)
    for i in range(-8, 9): a, b = P((i * .5, -1, 0)), P((i * .5, 1.3, 0)); d.line(a[:2] + b[:2], fill=(190, 192, 200))
    for n, (name, J) in enumerate(sorted(fr['figs'].items(), key=lambda q: q[0] == 'hero')):
        shirt = (235, 130, 30) if name == 'hero' else ((200, 190, 20), (90, 150, 210), (190, 90, 150))[n % 3]; far, near = (120, 120, 130), (40, 40, 60)
        def limb(ks, w, c): q = [P(J[k]) for k in ks if k in J]; len(q) > 1 and d.line([v[:2] for v in q], fill=c, width=max(1, int(w * q[0][2])), joint='curve')
        limb(('fp', 'fk', 'ff', 'ft'), .07, far); limb(('fs', 'fe', 'fh'), .06, far); limb(('hip', 'neck'), .20, shirt); limb(('neck', 'head'), .05, near); limb(('np', 'nk', 'nf', 'nt'), .08, near); limb(('ns', 'ne', 'nh'), .065, near); x, y, k = P(J['head']); r = .155 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 250), outline=(20, 20, 20), width=2)
    for q in fr.get('held') or []: x, y, _ = P(q[3]); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(220, 30, 60))
    d.text((4, 4), label, fill=(200, 0, 0)); return im
def sheet(D, out, step=1, cols=10, beat=None, zero=0.):
    F = D[::step]; S = Image.new('RGB', (W * min(cols, len(F)), H * ((len(F) + cols - 1) // cols)), (235, 235, 238))
    for i, fr in enumerate(F): S.paste(picture(fr, '%.2f' % ((fr['t'] - zero) / beat if beat else fr['t'])), (W * (i % cols), H * (i // cols)))
    S.save(out, quality=90); return S.size
if __name__ == '__main__':
    a = sys.argv + [None] * 6; print(sheet(json.load(open(a[1])), a[2], int(a[3] or 1), int(a[4] or 10), float(a[5]) if a[5] else None, float(a[6] or 0)))
