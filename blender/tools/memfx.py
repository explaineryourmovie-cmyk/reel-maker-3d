"""A memory that belongs to the scene (person, 24 Dec: 'fluid instead of a box'). No frame, no card:
the picture grows as smoke out of the place where the fist lands, hangs in the air BEHIND the people (real depth), breathes, and the next punch sets it on fire: a glowing edge eats it from the fist outwards, black ash and sparks fly up.
m = Smoke(file, y=.36, z=.66)     m.paint(path, sec, dur, c0, c1, far)   goes into pre, after fog and before air
sec = seconds since the punch that opened it, dur = seconds until the punch that tears it, c0 / c1 = those two contact points in picture parts, far = everything beyond this many metres is behind it.
Set os.environ['ZFULL'] = '1' in the reel, else the edges round the people get stairs."""
import math, os
import numpy as np
def _sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
class Smoke:
    def __init__(s, file, x=.5, y=.36, tall=.60, seed=1, k=.94):
        """x, y = where the middle of the picture hangs, tall = its height in parts of the frame, k = how solid"""
        from PIL import Image, ImageFilter
        s.im = np.asarray(Image.open(file).convert('RGB').filter(ImageFilter.GaussianBlur(1)), np.float32); s.x, s.y, s.tall, s.k = x, y, tall, k; g = np.random.default_rng(seed); s.n = [g.random((c * 3, c * 3)).astype(np.float32) for c in (4, 9, 19, 40)]
    def _noise(s, i, u, v):
        """smooth tiling noise -1..1 at u, v (in frame widths)"""
        a = s.n[i]; c = len(a); f = c / 3.; x, y = u * f, v * f; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); p, q = x - x0, y - y0; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q); x0 %= c; y0 %= c; x1, y1 = (x0 + 1) % c, (y0 + 1) % c
        return ((a[y0, x0] * (1 - p) + a[y0, x1] * p) * (1 - q) + (a[y1, x0] * (1 - p) + a[y1, x1] * p) * q) * 2 - 1
    def paint(s, path, sec, dur, c0, c1, far, out=.50):
        from PIL import Image
        if not 0 <= sec < dur + out: return
        full = Image.open(path).convert('RGB'); W, H = full.size; w, h = W // 2, H // 2; A = H / W; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = (X + .5) / w; Y = (Y + .5) / w   # both in frame widths
        zp = path + '.zf.npy'; z = np.load(zp if os.path.exists(zp) else path + '.z.npy'); bh = Image.fromarray(((z > far) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        n1 = s._noise(0, X - .05 * sec, Y + .16 * sec); n2 = s._noise(1, X + .04 * sec, Y + .30 * sec); n3 = s._noise(2, X, Y + .45 * sec); n4 = s._noise(3, X + .05 * sec, Y + .6 * sec)
        b = max(0., sec - dur); g = min(1., sec / .30); g = 1 - (1 - g) ** 3; cx0, cy0, cx1, cy1 = c0[0], c0[1] * A, c1[0], c1[1] * A
        flow = .20 * (1 - g) ** 1.5 + .010 + .10 * b; px, py = X + flow * (n1 * .7 + n2 * .5), Y + flow * (n2 * .7 - n1 * .5 + .3 * n3)
        if b: d1 = np.hypot(X - cx1, Y - cy1) + 1e-3; push = .30 * (1 - math.exp(-b * 9)) * np.exp(-d1 * 1.1); px = cx1 + (px - cx1) / (1 + push); py = cy1 + (py - cy1) / (1 + push)   # the punch drives the smoke away from the fist
        ih, iw = s.im.shape[:2]; ta = s.tall * A * (1.10 - .08 * min(1, sec / max(dur, .1))); sc = ih / ta; u = (px - s.x) * sc + iw / 2; v = (py - s.y * A) * sc + ih / 2; ui, vi = np.clip(u, 0, iw - 2), np.clip(v, 0, ih - 2); x0, y0 = ui.astype(int), vi.astype(int); p, q = (ui - x0)[..., None], (vi - y0)[..., None]; a = s.im; M = (a[y0, x0] * (1 - p) + a[y0, x0 + 1] * p) * (1 - q) + (a[y0 + 1, x0] * (1 - p) + a[y0 + 1, x0 + 1] * p) * q
        ed = np.minimum(np.minimum(u, iw - u) / iw * 1.6, np.minimum(v, ih - v) / ih) * 5.; fr = .45 * n1 + .42 * n2 + .32 * n3 + .20 * n4   # torn, uneven edge: never a straight line
        d0 = np.hypot(X - cx0, Y - cy0); m = _sm(ed + fr * .75 - .05) * _sm((g * 2.3 - d0) / .35 + fr * .9)
        fire = None
        if b: D_ = d1 + .30 * fr + .10 * n4 - (2.5 * b + .02); live = _sm(D_ / .012 + .5); ember = np.exp(-np.abs(D_ - .014) / .021) * m; ash = np.clip(1 - D_ / .13, 0, 1) * (D_ > -.02); fire = (live, ember, ash)
        e = np.clip(m * (1 - m) * 4, 0, 1); M = M * (.86 + .10 * n2[..., None]) + e[..., None] * 26; al = np.clip(m * s.k * (.93 + .12 * n3), 0, 1)
        if fire:   # the picture turns brown and black before the edge reaches it, the edge itself glows
            live, ember, ash = fire; M = M * (1 - .88 * _sm(ash))[..., None] + np.array((60, 22, 8)) * (_sm(ash) * (1 - _sm(ash)) * 2.2)[..., None]; hot = np.clip(ember * 1.5, 0, 1)[..., None]; M = M * (1 - hot) + (np.array((255, 104, 18)) * (1 - hot ** 3) + np.array((255, 226, 130)) * hot ** 3) * hot; al = np.clip(al * live + np.clip(ember * 1.6, 0, 1), 0, 1); wide = np.exp(-np.abs(D_) / .10) * m * .30; al = np.maximum(al, wide * (1 - live)); M = np.where((live < .5)[..., None] & (hot < .3), np.array((235, 92, 24.)), M)
        M = Image.fromarray(np.clip(M, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); al = Image.fromarray((al * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); al = Image.fromarray((np.asarray(al, np.uint16) * np.asarray(bh, np.uint16) // 255).astype(np.uint8)); full = Image.composite(M, full, al)
        if b: s._sparks(full, b, c1, W, H, np.asarray(bh))
        full.save(path)
    def _sparks(s, im, b, c, W, H, bh):
        """embers that leave the burning edge and rise"""
        import random
        from PIL import ImageDraw
        rn = random.Random(5); d = ImageDraw.Draw(im)
        for i in range(90):
            a = rn.uniform(0, 2 * math.pi); rr = rn.uniform(.05, 1.1); t0 = rr / 2.5; q = b - t0; life = rn.uniform(.25, .6); vx, vy = rn.uniform(-.25, .25), rn.uniform(-.9, -.25)
            if not 0 <= q < life: continue
            P = [((c[0] + rr * math.cos(a) + vx * k + .02 * math.sin(k * 14 + i)) * W, c[1] * H + (rr * math.sin(a) + vy * k) * W) for k in (max(0, q - .035), q)]; x, y = P[1]
            if not (0 <= x < W and 0 <= y < H * .62) or not bh[int(y), int(x)]: continue
            f = 1 - q / life; d.line(P, fill=(255, int(120 + 110 * f), int(30 + 90 * f * f)), width=max(1, int(W * .0042 * (.4 + f) * rn.uniform(.6, 1.3))))
def tidy(path):
    """last in pre: the full depth picture is large, never leave it on the disk"""
    if os.path.exists(path + '.zf.npy'): os.remove(path + '.zf.npy')
