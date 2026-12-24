"""Real flashbacks (person, 24 Dec: not swiping pictures, 'like fading burning memories'): one full-screen memory at a time, soft like something remembered.
It fades up out of the dark and comes into focus, a hole burns into it, and the next one is already behind the hole. The last one carries both pains (the kiss and her NO.), burns in from the edges, holds its breath, and his fist goes through it.
F = Flash(folder); F.back(q, W, H) = the picture behind him as uint8 array; F.paint(path, q, far) lays it behind everybody (goes into pre); F.embers(path, q) sparks in front (post)
burn(A, B, b, c, H/W) = picture A burns away from point c and shows B, b = seconds since the match."""
import math, os, random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
W0, H0 = 540, 960; BEAT = .508
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
_g = np.random.default_rng(3); _N = [_g.random((c * 3, c * 3)).astype(np.float32) for c in (4, 9, 19, 40)]
_Y, _X = np.mgrid[0:H0, 0:W0].astype(np.float32); _X = (_X + .5) / W0; _Y = (_Y + .5) / W0; ASP = H0 / W0
def noise(i, u, v):
    a = _N[i]; c = len(a); f = c / 3.; x, y = u * f, v * f; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); p, q = x - x0, y - y0; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q); x0 %= c; y0 %= c; x1, y1 = (x0 + 1) % c, (y0 + 1) % c
    return ((a[y0, x0] * (1 - p) + a[y0, x1] * p) * (1 - q) + (a[y1, x0] * (1 - p) + a[y1, x1] * p) * q) * 2 - 1
FR = .45 * noise(0, _X, _Y) + .42 * noise(1, _X, _Y) + .30 * noise(2, _X, _Y) + .16 * noise(3, _X, _Y)
def fire(A, B, D, heat=1.):
    """D > 0 = A is still there, 0 = the glowing edge, < 0 = B. A turns brown and black before the edge comes"""
    live = sm(D / .010 + .5)[..., None]; ash = sm(1 - D / .15) * (D > -.02); hot = np.clip(np.exp(-np.abs(D - .010) / .017) * 1.45 * heat, 0, 1)[..., None]; wide = (np.exp(-np.abs(D) / .11) * .42 * heat)[..., None]
    A = A * (1 - .90 * ash)[..., None] + np.array((74, 26, 8.)) * (ash * (1 - ash) * 2.4)[..., None]; M = A * live + B * (1 - live); M = M + np.array((235, 92, 24.)) * wide * (1 - M / 300); return M * (1 - hot) + (np.array((255, 104, 18.)) * (1 - hot ** 3) + np.array((255, 228, 140.)) * hot ** 3) * hot
def burn(A, B, b, c, speed=2.3): return fire(A, B, np.hypot(_X - c[0], _Y - c[1] * ASP) + .34 * FR - (speed * b * (1 + 1.6 * b) - .10)) if b > 0 else A
def small(im): return np.asarray(im.convert('RGB').resize((W0, H0), Image.LANCZOS), np.float32)
class Flash:
    # q the memory lights up, picture, point where the hole that ends it starts (x, y in picture parts)
    PLAN = ((60.40, 0, (.86, .50)), (61.55, 3, (.22, .30)), (62.38, 9, None)); HUSH = 63.25; HIT = 63.75
    def __init__(s, folder):
        L = lambda k: [small(Image.open(os.path.join(folder, 'm%d_%02d.jpg' % (k, j + 1)))) for j in range(8)]; s.m = {0: L(0), 3: L(3)}; no = L(1)
        # kiss and NO. become one memory: her answer hangs over the two of them
        out = []
        for j in range(8):
            k = Image.fromarray(s.m[0][j].astype(np.uint8)); k = np.asarray(k.transform((W0, H0), Image.AFFINE, (.93, 0, .02 * W0, 0, .93, -.155 * H0), Image.BICUBIC), np.float32); n = np.asarray(Image.fromarray(no[j].astype(np.uint8)).transform((W0, H0), Image.AFFINE, (1.22, 0, -.09 * W0, 0, 1.22, -.11 * H0), Image.BICUBIC), np.float32); w = sm((.40 - _Y / ASP + .02 * FR) / .10)[..., None]
            txt = sm((n.min(2) - 150) / 60)[..., None] * (_Y / ASP < .42)[..., None]; dark = n * .62; out.append((k * (1 - w) + dark * w) * (1 - txt) + np.array((255, 250, 240.)) * txt)
        s.m[9] = out
    def mem(s, k, q, q0, still=99.):
        a = (q - q0) * BEAT; p = min(a, still) * (13 if k != 3 else 8); P = s.m[k]; p = min(p, 6.999); i = int(p); f = sm((p - i)); M = P[i] * (1 - f) + P[i + 1] * f
        beat = math.exp(-((q * 1.) % 1.) * 5); z = (1.06 if k == 3 else 1.0) + (.09 if k != 9 else .05) * a + .014 * beat; im = Image.fromarray(np.clip(M, 0, 255).astype(np.uint8)); y0 = H0 * (.42 if k != 9 else .40); im = im.transform((W0, H0), Image.AFFINE, (1 / z, 0, W0 / 2 * (1 - 1 / z), 0, 1 / z, y0 * (1 - 1 / z) + (H0 * ((.17 if k == 3 else 0.) + .15 * a) if k != 9 else 0)), Image.BICUBIC)
        c_ = 1 - ((.17 if k == 3 else 0.) + .15 * a) if k != 9 else 9.; im = Image.fromarray(np.clip(np.asarray(im, np.float32) * sm((c_ * 1.02 - _Y / ASP) / .20)[..., None], 0, 255).astype(np.uint8)) if k != 9 else im   # the lower end goes dark, never a cut edge
        g = min(1., a / .17); g = g * g * (3 - 2 * g); blur = 11 * (1 - g); im = im.filter(ImageFilter.GaussianBlur(blur)) if blur > .4 else im; M = np.asarray(im, np.float32); q4 = im.resize((W0 // 4, H0 // 4)); soft = np.asarray(q4.filter(ImageFilter.GaussianBlur(3)).resize((W0, H0), Image.BICUBIC), np.float32); glow = np.asarray(q4.filter(ImageFilter.GaussianBlur(9)).resize((W0, H0), Image.BICUBIC), np.float32)
        r = np.hypot((_X - .5) / .62, (_Y / ASP - .42) / .62); e = sm((r - .55) / .5)[..., None]; M = M * (1 - e) + soft * e; M = 255 - (255 - M) * (255 - glow * .34) / 255   # soft at the rim, light bleeds: remembered, not filmed
        l = M.mean(2, keepdims=True); M = (l + (M - l) * .88) * np.array((1.06, .97, .84)); M = M * (1 - .62 * sm((r - .62) / .62))[..., None]; return M * (g * (1 + .55 * math.exp(-a * 9) * g))
    def back(s, q):
        B = np.zeros((H0, W0, 3), np.float32) + np.array((7, 5, 8.)); T = s.PLAN; i = max([k for k in range(len(T)) if q >= T[k][0]] or [0]); M = s.mem(T[i][1], q, T[i][0], (s.HUSH - T[i][0]) * BEAT) if q >= T[i][0] else B
        if i == len(T) - 1:
            c = min(q, s.HUSH) - T[i][0]; h = K1(q, s.HUSH - .25, s.HUSH + .1); ed = np.minimum(np.minimum(_X, 1 - _X), np.minimum(_Y, ASP - _Y) * .9); D = ed + .16 * FR + .015 * noise(2, _X, _Y + .5 * q * (1 - h)) - (.015 + .07 * min(1, c / .9)); M = fire(M * (1 - .30 * h), B, D, .55 + .45 * sm(c / .5) - .35 * h)
        if i and (q - T[i][0]) * BEAT < .62:
            A = s.mem(T[i - 1][1], q, T[i - 1][0]); M = burn(A, M, (q - T[i][0]) * BEAT + .012, T[i - 1][2])
        return np.clip(M, 0, 255).astype(np.uint8)
    def full(s, q, W, H):
        im = Image.fromarray(s.back(q)).resize((W, H), Image.BICUBIC); n = np.random.default_rng(int(q * 1000)).normal(0, 3.2, (H, W, 1)); return Image.fromarray(np.clip(np.asarray(im, np.float32) + n, 0, 255).astype(np.uint8))
    def paint(s, path, q, far=(5.2, 6.6)):
        """behind everybody; the floor melts into it between the two depths of far. Its light falls on him: he gets the colour and the brightness of the picture round him, and it bleeds a little over his edges"""
        im = Image.open(path).convert('RGB'); W, H = im.size; zp = path + '.zf.npy'; z = np.load(zp if os.path.exists(zp) else path + '.z.npy'); m = Image.fromarray((np.clip((z - far[0]) / (far[1] - far[0]), 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR); B = s.full(q, W, H); q4 = B.resize((W // 8, H // 8)); up = lambda a: np.asarray(a.resize((W, H), Image.BICUBIC), np.float32)
        lo = up(q4.filter(ImageFilter.GaussianBlur(W / 80))); M = np.asarray(m, np.float32)[..., None] / 255; band = up(m.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(W / 4 * .012)))[..., None] / 255 * (1 - M); F_ = np.asarray(im, np.float32); F_ = F_ * (.52 + .60 * (lo * .55 + lo.mean(2, keepdims=True) * .45) / 150) + lo * band * .55
        Image.fromarray(np.clip(F_ * (1 - M) + np.asarray(B, np.float32) * M, 0, 255).astype(np.uint8)).save(path)
        if os.path.exists(zp): os.remove(zp)
    def embers(s, path, q, n=70, slow=True):
        """sparks off the burning edges, they rise; in the hush they almost stand still"""
        im = Image.open(path).convert('RGB'); W, H = im.size; L = Image.new('RGB', (W, H)); d = ImageDraw.Draw(L); rn = random.Random(8); T = (min(q, s.HUSH) + max(0, q - s.HUSH) * .12) * BEAT + 1.7 * min(q, 62.55) * BEAT if slow else q * BEAT; ln = .022 * (2.6 if slow and q < 62.55 else 1); k = min(1, max(0, (q - 60.6) / .6))
        for i in range(n):
            x0, sp, ph, w, z = rn.random(), rn.uniform(.25, .9), rn.random(), rn.uniform(.5, 3), rn.uniform(.5, 1.6); y = 1.05 - ((T * sp + ph) % 1.15); pt = lambda t: ((x0 + .03 * math.sin(w * t * 3 + i)) * W, (y - sp * (t - T)) * H); f = (.55 + .45 * math.sin(T * 17 * w + i)) * k; r = W * .0019 * z
            a, b = pt(T - ln), pt(T); d.line([a, b], fill=(int(255 * f), int(120 * f), int(34 * f)), width=max(1, int(r * 1.6))); d.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=(int(255 * f), int(190 * f), int(90 * f)))
        a = np.asarray(im, np.float32); g = np.asarray(L.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(W / 320)).resize((W, H)), np.float32); Image.fromarray(np.clip(a + np.asarray(L, np.float32) + g * 1.6, 0, 255).astype(np.uint8)).save(path)
def K1(q, a, b): x = max(0., min(1., (q - a) / (b - a))); return x * x * (3 - 2 * x)
if __name__ == '__main__':   # python flash.py OUT.jpg : the pictures alone, without him
    import sys; F = Flash(os.path.dirname(os.path.abspath(__file__))); Q = [60.5, 60.6, 60.75, 61.1, 61.4, 61.5, 61.6, 61.7, 61.85, 62.2, 62.4, 62.5, 62.6, 62.8, 63.1, 63.5]; S = Image.new('RGB', (8 * 230, 2 * 409))
    for i, q in enumerate(Q): S.paste(F.full(q, 540, 960).resize((230, 409)), (i % 8 * 230, i // 8 * 409))
    S.save(sys.argv[1])
