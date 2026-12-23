"""Picture effects of the grab, painted after the render: closing bars, the bars breaking, two manga impact frames, speed lines, water line on the lens. Pillow and numpy only."""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import shatter
E = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x)))
def lines(im, c, k, seed, col=(255, 255, 255), n=90, inner=.3, wide=1.0):
    """manga speed lines that run to the point c. k = strength, inner = radius that stays free (share of the width)"""
    if k <= 0: return im
    W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); rn = random.Random(seed); cx, cy = c[0] * W, c[1] * H; R = 1.4 * H
    for i in range(n):
        a = 2 * math.pi * (i + rn.random()) / n; r0 = W * inner * rn.uniform(.8, 2.1); w = rn.uniform(.0015, .009) * wide; d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + R * math.cos(a - w), cy + R * math.sin(a - w)), (cx + R * math.cos(a + w), cy + R * math.sin(a + w))], fill=int(255 * min(1, k) * rn.uniform(.35, 1)))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W / 1080 * 1.0))); return im
def manga(im, c, a, b, th, seed):
    """impact frame: the picture in two tones, ink splinters around the hit"""
    W, H = im.size; g = im.convert('L').filter(ImageFilter.GaussianBlur(W / 700)); g = g.point(lambda v: 255 if v > th else 0); o = Image.new('RGB', (W, H), a); o.paste(b, (0, 0), g); return lines(o, c, 1, seed, b, 120, .26, 2.2)
def apply(path, r, t, asset, c, c2, under):
    f = int(round(r * .508 * 30 + 1e-6))   # frames since the drop
    if not (-4.2 < r < 2.6): return
    im = Image.open(path).convert('RGB'); W, H = im.size; u = W / 1080
    if r < -.001:
        ks = [(-4, .17), (-3, .4), (-2, .66), (-1, .9)]; k = 0; p = 0
        for q, v in ks:
            if r >= q: x = (r - q) / .22; e = 1 - math.exp(-x * 3.2) * math.cos(x * 2.4); k = p + (v - p) * e
            if r >= q: p = v
        k = k + (1 - k) * E((r + .3) / .24) if r > -.3 else k; mid = min(.62, max(.38, c[1])) if r > -1.6 else .5
        mid = .5 + (mid - .5) * E((r + 1.6) / .6); im.save(path); shatter.lids(path, k, mid, .012)
        if os.environ.get('GLASS_OUT'): j = Image.open(path).convert('RGB'); j.save(asset + '/glass.jpg', quality=94); json.dump(dict(c=[c[0], c[1]], unit=.55, seed=4), open(asset + '/glass.json', 'w'))
        return
    if f == 0: im = lines(im, c, .9, 1, (255, 244, 214), 110, .2, 1.6)
    if f == 1: im = manga(im, c, (12, 10, 26), (255, 250, 240), 70, 2)
    if f == 2: im = manga(im, c, (255, 246, 232), (14, 10, 30), 84, 3)
    if f >= 3 and r < .95: im = lines(im, c, .85 * (1 - E((r - .55) / .4)) if r > .2 else .8, 10 + f // 2, (214, 232, 255) if f % 4 < 2 else (255, 226, 200), 80, .3, 1.2)
    if .95 <= r < 1.5: im = lines(im, c, .5 * (1 - (r - .95) / .55), 40 + f // 2, (255, 255, 255), 60, .42, 1.1)
    if 1.98 <= r < 2.35: im = lines(im, (.5, .8), .4 * (1 - (r - 1.98) / .37), 60 + f // 2, (255, 255, 255), 60, .45, 1.1)
    im.save(path)
    if r < 1.3: shatter.lids_burst(path, asset, r * .508, .06, .62)
def waterline(path, other, under, z, t):
    """path = this side of the surface, other = the far side. z = height of the lens -1..1. Above the line you see the street, below it the water"""
    A, B = Image.open(path).convert('RGB'), Image.open(other).convert('RGB'); up, dn = (B, A) if under else (A, B); W, H = A.size; x = np.arange(W) / W; y0 = (.5 + .72 * z) * H; y = y0 + H * (.018 * np.sin(x * 7 + t * 21) + .009 * np.sin(x * 17 - t * 33)); yy = np.arange(H)[:, None]; d = (yy - y[None]) / H
    dnb = np.asarray(dn, np.float32); upb = np.asarray(up, np.float32); m = np.clip(d * 260 + .5, 0, 1)[..., None]; sh = (np.exp(-np.maximum(d, 0) * 34) * (d > 0) * .035 * W).astype(int); xs = np.clip(np.arange(W)[None] + sh, 0, W - 1); dnb = dnb[yy, xs]
    o = upb * (1 - m) + dnb * m; e = np.exp(-(d / .006) ** 2)[..., None]; e2 = np.exp(-((d - .016) / .012) ** 2)[..., None]; o = o * (1 - .55 * e2) + np.array((190, 215, 255), np.float32) * e * .75; Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(path)
