"""Picture effects of the grab, painted after the render: bars that close one step per heartbeat and are ripped open by the grab, two manga impact frames, a few speed lines. No glass (the person: no cracking in the pull)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
BAR = (7, 8, 13)
def lines(im, c, k, seed, col=(255, 255, 255), n=90, inner=.3, wide=1.0):
    """speed lines that run to the point c, k = strength"""
    W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); rn = random.Random(seed); cx, cy = c[0] * W, c[1] * H; R = 1.4 * H
    for i in range(n): a = 2 * math.pi * (i + rn.random()) / n; r0 = W * inner * rn.uniform(.8, 2.1); w = rn.uniform(.0015, .009) * wide; d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + R * math.cos(a - w), cy + R * math.sin(a - w)), (cx + R * math.cos(a + w), cy + R * math.sin(a + w))], fill=int(255 * k * rn.uniform(.35, 1)))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W / 1080))); return im
def manga(im, c, dark, lit, th, seed):
    W, H = im.size; g = im.convert('L').filter(ImageFilter.GaussianBlur(W / 700)).point(lambda v: 255 if v > th else 0); o = Image.new('RGB', (W, H), dark); o.paste(lit, (0, 0), g); return lines(o, c, 1, seed, lit, 110, .3, 2.0)
def shut(r):
    """0 open .. 1 shut. A step on every heartbeat with a small overshoot, a creep in between so it never parks"""
    k = p = 0.
    for q, v in ((-4, .2), (-3, .42), (-2, .62), (-1, .82)):
        if r >= q: x = (r - q) / .22; k = p + (v - p) * (1 - math.exp(-x * 3.2) * math.cos(x * 2.4)) + .03 * min(1, r - q); p = v + .03
    if r > -.3: e = min(1, (r + .3) / .26); k += (1 - k) * e * e
    return min(1, k)
def apply(path, r, c, W_):
    f = int(round(r * .508 * 30 + 1e-6))
    if not -4.05 < r < 1.2: return
    im = Image.open(path).convert('RGB'); W, H = im.size
    if r < -.001 or f <= 2:
        k = shut(r) if r < -.001 else (.55, .12, .0)[f]; mid = .5 + (min(.62, max(.38, c[1])) - .5) * max(0, min(1, (r + 2) / 1.0)); s = .004
        if f == 0 and r >= -.001: im = lines(manga(im, c, (10, 9, 20), (255, 248, 238), 74, 2), c, 1, 5, (255, 248, 238), 60, .22, 1.4)
        if f == 1: im = manga(im, c, (255, 248, 238), (12, 9, 24), 90, 3)
        if k > 0: d = ImageDraw.Draw(im); d.rectangle((0, -1, W, H * (mid - s) * k), fill=BAR); d.rectangle((0, H * (1 - (1 - mid - s) * k), W, H), fill=BAR)
    if 2 <= f <= 8: im = lines(im, c, .6 * (1 - (f - 2) / 7), 10 + f // 2, (225, 232, 255), 60, .42, 1.0)
    im.save(path)
