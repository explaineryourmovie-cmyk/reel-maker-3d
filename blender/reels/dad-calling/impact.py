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
    for q, v in ((-4, .12), (-3, .24), (-2, .36), (-1, .52)):
        if r >= q: x = (r - q) / .22; k = p + (v - p) * (1 - math.exp(-x * 3.2) * math.cos(x * 2.4)) + .03 * min(1, r - q); p = v + .03
    if r > -.3: e = min(1, (r + .3) / .26); k += (1 - k) * e * e
    return min(1, k)
def apply(path, r, c, W_):
    """contact: four pictures that flip between black and white while the bars rip open (0), two at the wall (1), one when the heave throws him (3) and when the fist shuts (15); speed lines after each"""
    f = int(round(r * .508 * 30 + 1e-6)); near = [(f - int(round(q * .508 * 30)), n) for q, n in ((1, 2), (3.05, 1), (4, 0), (15.05, 2)) if 0 <= f - int(round(q * .508 * 30)) <= 6]
    if not (-4.05 < r < .7 or near): return
    im = Image.open(path).convert('RGB'); W, H = im.size; INK, PAP = (9, 8, 16), (255, 249, 240)
    if near:
        g, n = near[0]
        if g < n: im = manga(im, c, *((INK, PAP) if g % 2 == 0 else (PAP, INK)), 70, 20 + f)
        else: im = lines(im, c, .5 * (1 - (g - n) / 7), 10 + f // 2, (225, 232, 255), 60, .42, 1.0)
        im.save(path); return
    if r < -.001 or f <= 3:
        k = shut(r) if r < -.001 else (.55, .22, .06, .0)[f]; mid = .5 + (min(.62, max(.38, c[1])) - .5) * max(0, min(1, (r + 2) / 1.0)); s = .004
        if r >= -.001: im = manga(im, c, *((INK, PAP) if f % 2 == 0 else (PAP, INK)), (74, 90, 80, 95)[f], 2 + f)
        if k > 0: d = ImageDraw.Draw(im); d.rectangle((0, -1, W, H * (mid - s) * k), fill=BAR); d.rectangle((0, H * (1 - (1 - mid - s) * k), W, H), fill=BAR)
    if 4 <= f <= 10: im = lines(im, c, .6 * (1 - (f - 4) / 7), 10 + f // 2, (225, 232, 255), 60, .42, 1.0)
    im.save(path)
