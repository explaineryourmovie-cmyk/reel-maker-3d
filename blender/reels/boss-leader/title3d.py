"""Giant stone words that stand in the sky of the scene, behind the people: cracked marble, fire light from behind, each word slams in on its own beat, at the end they burst.
    stone(path, t, [(text, height of the letters in picture widths, middle x, middle y (0-1), slam time)], out=None or the time they burst, depth=30)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/Cinzel.ttf')
def _word(txt, px, seed):
    """colour and alpha of one word: bevelled, worn, with cracks"""
    f = ImageFont.truetype(F, px); f.set_variation_by_axes([900]); b = f.getbbox(txt); pad = px // 3; w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); d.text((pad - b[0], pad - b[1]), txt, font=f, fill=255, stroke_width=max(1, px // 60), stroke_fill=255); r = random.Random(seed); g = np.random.default_rng(seed)
    cr = Image.new('L', (w, h), 0); dc = ImageDraw.Draw(cr)
    def crack(x, y, a, n, wd):
        for _ in range(n):
            a += r.uniform(-.7, .7); l = px * r.uniform(.05, .12); x2, y2 = x + l * math.cos(a), y + l * math.sin(a); dc.line((x, y, x2, y2), fill=255, width=max(1, int(wd))); x, y = x2, y2; wd *= .86
            if r.random() < .28 and n > 3: crack(x, y, a + r.choice((-1, 1)) * r.uniform(.6, 1.2), n // 2, wd * .7)
    for _ in range(max(4, int(w / px * 2.6))): crack(r.uniform(pad, w - pad), r.choice((pad, h - pad, r.uniform(pad, h - pad))), r.uniform(0, 6.3), r.randint(5, 10), px / 34)
    for _ in range(int(w / px * 5)):      # broken edges
        x, y = r.uniform(0, w), r.uniform(0, h); q = px * r.uniform(.015, .05)
        if 40 < np.asarray(m.crop((int(x - q * 2), int(y - q * 2), int(x + q * 2) + 1, int(y + q * 2) + 1))).mean() < 170: ImageDraw.Draw(m).polygon([(x + q * r.uniform(.6, 1.5) * math.cos(a), y + q * r.uniform(.6, 1.5) * math.sin(a)) for a in np.linspace(0, 6.28, 7)[:-1]], fill=0)
    M = np.asarray(m, np.float32) / 255; C = np.asarray(cr, np.float32) / 255; H = np.asarray(m.filter(ImageFilter.GaussianBlur(px / 26)), np.float32) / 255 - .55 * np.asarray(cr.filter(ImageFilter.GaussianBlur(px / 110)), np.float32) / 255; gy, gx = np.gradient(H); k = px / 9.; li = np.clip(.5 + k * (-gy * .9 - gx * .35) * .55, 0, 1.25)      # light from above left
    no = sum(np.asarray(Image.fromarray((g.random((max(2, h // s), max(2, w // s))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 * a for s, a in ((max(2, px // 3), .5), (max(2, px // 10), .3), (max(1, px // 40), .2))); st = (.62 + .52 * li + .30 * (no - .5)); top = np.linspace(1.06, .80, h)[:, None]; A = (st * top)[..., None] * np.array((1., .965, .90), np.float32); A = A * (1 - .88 * np.clip(C * 1.1, 0, 1))[..., None] + np.array((.55, .10, .02), np.float32) * (C * .55)[..., None]      # embers glow in the cracks
    return np.clip(A, 0, 1.15), M
_C = {}
def stone(path, t, L, out=None, depth=30., glow=(255, 120, 44)):
    L = [q for q in L if t >= q[4] - .07]
    if not L: return
    im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.zf.npy'); z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.NEAREST)); free = np.asarray(Image.fromarray(((z > depth) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 1400)), np.float32) / 255
    col = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32); last = max(q[4] for q in L); fl = sum(math.exp(-max(0, t - q[4]) * 9) for q in L if t >= q[4])
    for i, (tx, sz, cx, cy, t0) in enumerate(L):
        key = (tx, int(sz * W)); A, M = _C.get(key) or _C.setdefault(key, _word(tx, int(sz * W), 7 + len(tx)))
        u = min(1., max(0., (t - t0 + .07) / .07)); s = 1 + 1.5 * (1 - u) ** 1.5 + .05 * math.exp(-max(0, t - t0) * 14) * math.cos((t - t0) * 60) + .030 * max(0, t - t0); a_ = .25 + .75 * u; h, w = M.shape; w2, h2 = max(2, int(w * s)), max(2, int(h * s)); a8 = Image.fromarray((np.dstack([np.clip(A, 0, 1), M]) * 255).astype(np.uint8), 'RGBA').resize((w2, h2), Image.BICUBIC); jx = sum(.006 * W * math.exp(-max(0, t - q[4]) * 10) * math.sin((t - q[4]) * 90 + i) for q in L if t >= q[4])
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ox, oy = int(cx * W - w2 / 2 + jx), int(cy * H - h2 / 2 - jx * .6)
        if out is None or t < out: lay.alpha_composite(a8, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
        else:      # they burst
            e = t - out; r = random.Random(31 + i); n = 26; P = [(r.uniform(0, w2), r.uniform(0, h2)) for _ in range(n)]; Y, X = np.mgrid[0:h2, 0:w2]; D = np.stack([(X - x) ** 2 + (Y - y) ** 2 for x, y in P]); lb = D.argmin(0); R = np.asarray(a8)
            for j, (x, y) in enumerate(P):
                B = R * (lb == j)[..., None]; ys, xs = np.nonzero(B[..., 3])
                if len(ys) < 20: continue
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; pc = Image.fromarray(B[y0:y1, x0:x1].astype(np.uint8), 'RGBA').rotate(r.uniform(-500, 500) * e, expand=True, resample=Image.BICUBIC); g_ = 1 + 3.2 * e; pc = pc.resize((max(1, int(pc.width * g_)), max(1, int(pc.height * g_)))); vx, vy = (x - w2 / 2) / W * 5 + r.uniform(-.5, .5), (y - h2 / 2) / W * 5 + r.uniform(-.8, .2); qx, qy = int(ox + (x0 + x1) / 2 + vx * W * e - pc.width / 2), int(oy + (y0 + y1) / 2 + vy * W * e + 1.5 * W * e * e - pc.height / 2)
                if qx < W and qy < H and qx + pc.width > 0 and qy + pc.height > 0: lay.alpha_composite(pc, (max(0, qx), max(0, qy)), (max(0, -qx), max(0, -qy)))
        R = np.asarray(lay, np.float32) / 255; a = R[..., 3] * a_; col = col * (1 - a[..., None]) + R[..., :3] * a[..., None]; al = al * (1 - a) + a
    o = np.asarray(im, np.float32) / 255; sm = Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4)); bl = lambda q: np.asarray(sm.filter(ImageFilter.GaussianBlur(W / 4 * q)).resize((W, H), Image.BICUBIC), np.float32) / 255
    gl = np.array(glow, np.float32) / 255; sh = bl(.012); o = o * ((1 - .66 * np.clip(bl(.035) * 1.2, 0, 1) * free) * (1 - .80 * np.clip(sh * 2.0, 0, 1) * free))[..., None]      # the sky gets dark behind them, so they read
    # rays out of the letters
    c0 = (.5 * W / 4, .30 * H / 4); ry = np.zeros((H // 4, W // 4), np.float32); n = 14
    for i in range(n): z_ = 1 + .05 * i; ww, hh = W // 4 / z_, H // 4 / z_; x0, y0 = c0[0] * (1 - 1 / z_), c0[1] * (1 - 1 / z_); ry += np.asarray(sm.transform(sm.size, Image.EXTENT, (x0, y0, x0 + ww, y0 + hh), Image.BILINEAR), np.float32) / 255 * (1 - i / n)
    ry = np.asarray(Image.fromarray(np.clip(ry / n * 300, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; o = o + (gl * (.50 + .9 * fl))[None, None] * ((ry + .55 * bl(.02)) * free)[..., None]
    m = (al * free)[..., None]; o = o * (1 - m) + (col * (1 + .25 * fl)) * free[..., None]; Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(path)
