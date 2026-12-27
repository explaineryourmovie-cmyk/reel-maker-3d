"""What makes a punch feel heavy (2026-12-23, the person: "punches cut the air", "dust when he punches the bag", "blood on his hands"). All painted after the render from world points, so every frame can render alone.
rip(path, pts, rad, k)        the fist tears through the air: pts = its last places in the world (old -> now). Bent background, thin streaks, a bow wave in front of the knuckles. Only while it is really fast
dust(path, p, age, k, d, col) dust knocked out of a bag or a canvas: soft clouds that roll out along d, slow down and hang, plus grains that fall. age in seconds since the hit
drops(path, p, age, k, d)     a few drops of blood or sweat on ballistic paths
Blood(c).put(hand, elbow, amount)  red coming through the tape on the knuckles, grows with amount 0..1. Small on purpose"""
import math, random
from stickfig import *
from stick_stage import proj, S
V = Vector
def _px(p, W, H): x, y = proj(p); return x * W, y * H
def _unit(p, W, H):
    """pixels per metre at p"""
    M = S.camera.matrix_world.normalized().inverted() @ V(p); return S.camera.data.lens / 24 * H / max(.2, -M.z)
def _far(p, m=.7): return -(S.camera.matrix_world.normalized().inverted() @ V(p)).z > m   # nothing painted closer to the lens than this: one drop there covers the whole picture
def _front(p): return (S.camera.matrix_world.normalized().inverted() @ V(p)).z < -.25
def rip(path, pts, rad, k=1.0, col=(255, 252, 244), seed=1):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    pts = [V(p) for p in pts]
    if k <= 0 or not all(map(_front, pts)): return
    im = Image.open(path).convert('RGB'); W, H = im.size; u = W / 1080; P = [_px(p, W, H) for p in pts]; R = rad * _unit(pts[-1], W, H); L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    if L[-1] < R * .8: return
    k *= min(1, L[-1] / (R * 2.2)); rn = random.Random(seed); x0, x1 = min(p[0] for p in P) - 2.5 * R, max(p[0] for p in P) + 2.5 * R; y0, y1 = min(p[1] for p in P) - 2.5 * R, max(p[1] for p in P) + 2.5 * R; x0, y0, x1, y1 = [int(v) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 - x0 < 8 or y1 - y0 < 8: return
    def at_(s):   # point and direction at length s from the fist backwards
        s = max(0, L[-1] - s); i = max(0, min(len(L) - 2, next((j for j in range(len(L) - 1) if L[j + 1] >= s), len(L) - 2))); w = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); a, b = P[i], P[i + 1]; n = max(1e-6, math.hypot(b[0] - a[0], b[1] - a[1])); return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, (b[0] - a[0]) / n, (b[1] - a[1]) / n
    # bent air along the way
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i in range(16): q = i / 15; X, Y, _, _ = at_(L[-1] * q); r_ = R * (1.25 - .8 * q); d.ellipse((X - r_, Y - r_, X + r_, Y + r_), fill=int(255 * (1 - q) ** .7))
    m = np.asarray(m.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(R * .22)), np.float32) / 255; X, Y, dx, dy = at_(R); yy, xx = np.mgrid[y0:y1, x0:x1]; c = -(xx - X) * dy + (yy - Y) * dx; bend = np.sin(c / max(R, 1) * 5.2) * R * .20 * k * m; pull = R * .30 * k * m; a = np.asarray(im, np.float32); ix = np.clip(xx + dx * pull - dy * bend, 0, W - 1).astype(int); iy = np.clip(yy + dy * pull + dx * bend, 0, H - 1).astype(int); a = a.copy(); a[y0:y1, x0:x1] = a[iy, ix]
    # streaks and bow wave
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for i in range(13):
        o = rn.uniform(-1.05, 1.05); s0 = R * rn.uniform(.25, 1.1); s1 = s0 + (L[-1] - s0) * rn.uniform(.45, 1.); w = rn.uniform(.8, 3.4) * u * (1.4 - abs(o)); br = int(255 * rn.uniform(.45, .95)); q = []
        for j in range(12): e = j / 11; X, Y, dx, dy = at_(s0 + max(0, s1 - s0) * e); of = o * R * (1 - .35 * e); q.append((X - dy * of, Y + dx * of, dx, dy, w * math.sin(math.pi * min(1, e * .85 + .12))))
        d.polygon([(x - v * z, y + g * z) for x, y, g, v, z in q] + [(x + v * z, y - g * z) for x, y, g, v, z in q[::-1]], fill=br)
    X, Y, dx, dy = at_(0); an = math.atan2(dy, dx)
    for j, (e, w, b) in enumerate(((1.28, 5.5, 235), (1.55, 2.6, 130))): Q = [(X + math.cos(an + t) * R * e * (1 - .16 * abs(t)), Y + math.sin(an + t) * R * e * (1 - .16 * abs(t)), t) for t in [(-1.15 + 2.3 * i / 22) for i in range(23)]]; d.polygon([(x + math.cos(an + t) * w * u * math.cos(t * 1.36), y + math.sin(an + t) * w * u * math.cos(t * 1.36)) for x, y, t in Q] + [(x, y) for x, y, t in Q[::-1]], fill=b)
    l = np.asarray(lay.filter(ImageFilter.GaussianBlur(.9 * u)), np.float32) / 255; g = np.asarray(lay.filter(ImageFilter.GaussianBlur(7 * u)), np.float32) / 255; l = np.clip(l * .75 + g * .35, 0, 1)[..., None] * min(1, k) * .8; a = a + (np.array(col, np.float32) - a) * l; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def dust(path, p, age, k=1.0, d=(0, 0, 1), col=(1, .84, .62), T=1.0, spread=.75, seed=3, grains=1.0):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    p, d = V(p), V(d).normalized()
    if not 0 <= age < T or not _front(p): return
    im = Image.open(path).convert('RGB'); W, H = im.size; w, h = W // 3, H // 3; rn = random.Random(seed); A = np.zeros((h, w), np.float32); f = 1 - age / T; G_ = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(G_); u = W / 1080
    for i in range(int(26 * min(1.6, .5 + k))):
        q = (d + V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(.15, .8))) * spread).normalized(); v = rn.uniform(.5, 2.4) * (.6 + .5 * k); e = (1 - math.exp(-6.5 * age)) / 6.5; c = p + q * (.03 + v * e) + V((.05 * age, 0, .10 * age))
        if not _far(c): continue
        R = (.035 + .16 * (1 - math.exp(-4 * age)) * rn.uniform(.5, 1.2)) * _unit(c, w, h) * (.75 + .3 * k); x, y = _px(c, w, h); al = rn.uniform(.10, .30) * f ** 1.6 * min(1.3, k) * min(1, .35 + age * 14); x0, x1, y0, y1 = [int(v_) for v_ in (max(0, x - 2.4 * R), min(w, x + 2.4 * R + 1), max(0, y - 2.4 * R), min(h, y + 2.4 * R + 1))]
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; A[y0:y1, x0:x1] = 1 - (1 - A[y0:y1, x0:x1]) * (1 - al * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (R * R)))
    rg = np.random.default_rng(seed); cell = max(14, .11 * _unit(p, w, h)); n = 0   # lumps as big as the clouds, two soft sizes: one hard grid showed as square blotches near the lens
    for sz, am in ((cell * 2.2, .65), (cell, .35)): g_ = rg.random((int(h / sz) + 4, int(w / sz) + 4)); n = n + am * np.asarray(Image.fromarray((g_ * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sz * .45)), np.float32) / 255
    A = np.clip(A * (.72 + .56 * n), 0, .8)
    for i in range(int(90 * k * grains)):
        q = (d + V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(.2, .8))) * spread * 1.2).normalized(); v = rn.uniform(.8, 4.6); e = (1 - math.exp(-4 * age)) / 4; c = p + q * (.02 + v * e) - V((0, 0, 2.6 * age * age))
        if not _far(c): continue
        x, y = _px(c, W, H); R = max(.7 * u, rn.uniform(.0014, .0045) * _unit(c, W, H)); dr.ellipse((x - R, y - R, x + R, y + R), fill=int(255 * rn.uniform(.4, 1) * f ** 1.3))
    A = np.asarray(Image.fromarray((A * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; g = np.asarray(G_.filter(ImageFilter.GaussianBlur(.7 * u)), np.float32) / 255; A = np.clip(A + g * .8, 0, .92)[..., None]; a = np.asarray(im, np.float32); a = a + (np.array(col, np.float32) * 255 - a) * A; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def drops(path, p, age, k=1.0, d=(0, 0, 1), col=(118, 6, 10), T=.6, seed=5):
    from PIL import Image, ImageDraw
    p, d = V(p), V(d).normalized()
    if not 0 <= age < T or not _front(p): return
    im = Image.open(path).convert('RGB'); W, H = im.size; o = Image.new('L', (W * 1, H * 1), 0); dr = ImageDraw.Draw(o); rn = random.Random(seed)
    for i in range(int(12 * k)):
        q = (d + V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(.5, .7))) * .7).normalized(); v = rn.uniform(.8, 3.0); c = lambda t: p + q * v * t - V((0, 0, 4.9 * t * t))
        if not _far(c(age)) or not _far(c(max(0, age - .010))): continue
        a, b = _px(c(age), W, H), _px(c(max(0, age - .010)), W, H); R = max(1, rn.uniform(.002, .0062) * _unit(c(age), W, H) * (1 - .4 * age / T)); dr.line((*a, *b), fill=255, width=max(1, int(R * 1.5))); dr.ellipse((a[0] - R, a[1] - R, a[0] + R, a[1] + R), fill=255)
    im.paste(col, (0, 0), o); im.save(path)
def ink(path, p, age, d=(1, 0, .5), k=1.0, seed=2, z=None, col=(9, 5, 7), T=.75, m_=.55):
    """black blood, thick as ink: a sheet that tears into threads and drops along the blow d, falls, and stays on the ground as wet patches. One soft mask is cut hard, so near drops melt together like a liquid. z = depth picture (.zf.npy), so people in front cover it"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    p, d = V(p), V(d).normalized()
    if age < 0 or not _front(p): return
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.new('L', (W, H), 0); g = Image.new('L', (W, H), 0); D, G_ = ImageDraw.Draw(m), ImageDraw.Draw(g); rn = random.Random(seed); s0 = d.cross(V((0, 1, 0))); s0 = s0.normalized() if s0.length > .1 else V((1, 0, 0)); cam = S.camera.matrix_world.translation; far = (p - cam).length; a_ = age + .035
    for i in range(int(46 * k)):
        big = i < 13 * k; f = rn.gauss(0, .34 if big else .62); q = (d + s0 * f + V((0, rn.gauss(0, .22), 0))).normalized(); v = rn.uniform(2.2, 5.4) * (.75 + .3 * k) * (1.1 - .4 * abs(f)); r = (rn.uniform(.020, .046) if big else rn.uniform(.006, .020)) * (.8 + .25 * k); c = lambda t: p + q * v * (1 - math.exp(-2.2 * max(0, t))) / 2.2 - V((0, 0, 4.4 * max(0, t) ** 2)); tl = next((j * .02 for j in range(60) if c(j * .02).z < .03), 1.2)
        if a_ < tl:
            if a_ > T: continue
            ln = (.075 if big else .03) * max(.25, 1 - a_ / T); fd = min(1, (T - a_) / (.35 * T)); Q = [c(a_ - ln * j / 6) for j in range(7)]
            if not all(map(_far, Q)): continue
            for j, o in enumerate(Q): x, y = _px(o, W, H); R = max(.8, r * (1 - .72 * j / 6) * _unit(o, W, H) * (.45 + .55 * fd)); D.ellipse((x - R, y - R, x + R, y + R), fill=255)
        else:
            o = c(tl); o.z = .02
            if _far(o): x, y = _px(o, W, H); R = r * 2.3 * _unit(o, W, H) * min(1, .4 + (a_ - tl) * 8); G_.ellipse((x - R * 1.5, y - R * .34, x + R * 1.5, y + R * .34), fill=255)
    b = max(1., W / 420); cut = lambda q: np.clip((np.asarray(q.filter(ImageFilter.GaussianBlur(b)), np.float32) / 255 - .34) * 5, 0, 1); A, GA = cut(m), cut(g)
    if z is not None:
        z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); A = A * (z > far - m_); GA = GA * (z > far - 1.4)
    A = np.maximum(A, GA * .95); sh = int(max(1, W / 360)); hi = np.clip(A - np.roll(np.roll(A, sh, 0), sh, 1), 0, 1)[..., None]; a = np.asarray(im, np.float32); a = a + (np.array(col, np.float32) - a) * A[..., None]; a = a + (np.array((168, 160, 160), np.float32) - a) * hi * .42; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def inklens(path, u, seed=4, col=(8, 4, 6)):
    """the biggest blow: black drops on the glass, u 0..1 = they hit, run down and are gone. Only round the border, the middle stays free for the hero"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    if not 0 <= u < 1: return
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.new('L', (W, H), 0); D = ImageDraw.Draw(m); rn = random.Random(seed); f = 1 - max(0, u - .35) / .65
    for i in range(34):
        an = rn.uniform(0, 2 * math.pi); e = rn.uniform(.80, 1.25); x, y = W * (.5 + .52 * e * math.cos(an)), H * (.46 + .50 * e * math.sin(an)); R = W * rn.choice((.016, .024, .035, .06, .085)) * min(1, .5 + u * 9) * f ** .6; run = H * .10 * u * rn.random()
        for j in range(5): q = j / 4; r = R * (1 - .7 * q); D.ellipse((x - r, y + run * q - r, x + r, y + run * q + r), fill=255)
        for j in range(5): b = an + rn.uniform(-1.2, 1.2); l = R * rn.uniform(.55, .95); r = R * rn.uniform(.35, .7); D.ellipse((x + math.cos(b) * l - r, y + math.sin(b) * l - r, x + math.cos(b) * l + r, y + math.sin(b) * l + r), fill=255)
        for j in range(7): b = an + rn.uniform(-.7, .7); l = R * rn.uniform(1.2, 2.9); r = R * rn.uniform(.10, .24); D.ellipse((x + math.cos(b) * l - r, y + math.sin(b) * l - r, x + math.cos(b) * l + r, y + math.sin(b) * l + r), fill=255)
    A = np.clip((np.asarray(m.filter(ImageFilter.GaussianBlur(W / 130)), np.float32) / 255 - .38) * 4, 0, 1); sh = int(max(1, W / 200)); hi = np.clip(A - np.roll(np.roll(A, sh, 0), sh, 1), 0, 1)[..., None]; a = np.asarray(im, np.float32); a = a + (np.array(col, np.float32) - a) * A[..., None] * .96 * min(1, f * 2); a += hi * 22 * f; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def flip(path):
    """one single picture, black and white turned round: the shock of the hardest blow. Never two in a row"""
    from PIL import Image, ImageOps
    im = Image.open(path).convert('L'); im = ImageOps.autocontrast(im, cutoff=4).point(lambda v: 255 - max(0, min(255, int((v - 96) * 2.6)))); Image.merge('RGB', (im, im, im)).save(path)
def ghost_rope(path, a, b, rad, col, al):
    """a straight rope between the lens and the scene, al = 0..1 see-through, painted over the finished drawing. A half see-through rope in 3D gives noisy outlines (each ray either hits it or not). Things closer than the rope cover it. For the scene's pre list"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    if al < .02: return
    M = S.camera.matrix_world.normalized().inverted(); a, b = V(a), V(b); im = Image.open(path).convert('RGB'); W, H = im.size; P = []
    for i in range(121):
        q = a.lerp(b, i / 120); d = -(M @ q).z
        if d > .12: x, y = _px(q, W, H); P.append((x * 2, y * 2, rad * _unit(q, W, H) * 2, d))
    if len(P) < 2 or all(not -H < y < 3 * H for _, y, _, _ in P): return
    def strip(u0, u1): m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).polygon([(x, y + r * u0) for x, y, r, _ in P] + [(x, y + r * u1) for x, y, r, _ in P[::-1]], fill=255); return np.asarray(m.resize((W, H), Image.BOX), np.float32)[..., None] / 255
    z = np.load(path + '.z.npy'); xs = np.linspace(0, W * 2, z.shape[1]); o = np.argsort([p[0] for p in P]); dz = np.interp(xs, np.array([p[0] for p in P])[o], np.array([p[3] for p in P])[o]); vis = np.asarray(Image.fromarray(((z > dz[None] * .98) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    A = np.asarray(im, np.float32); c = np.array(col, np.float32); body, top, low = strip(-1, 1), strip(-.75, -.1), strip(.35, 1); C = c * (1 + .18 * top - .32 * low); A = A + (np.clip(C, 0, 255) - A) * body * vis * al; Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(path)
class Blood:
    """red soaking through the tape: a few flat wet spots across the knuckles, no outline, so it stays small and never looks like gore"""
    SP = [(.0, .040, 1.), (.012, .010, .9), (-.010, -.020, .75), (.028, .030, .6), (-.030, .018, .55), (.006, -.046, .5)]
    def __init__(s, c, idx, rad=.081): m = mat('bloodw', (.33, .012, .016), .02, .35); s.o = [new(ball(), m, c, idx) for _ in s.SP]; s.r = rad
    def put(s, hand, elbow, amt, sc=1.0):
        h, e = V(hand), V(elbow); d = (h - e).normalized(); x = V((0, 0, 1)).cross(d); x = x.normalized() if x.length > .1 else V((0, 1, 0)); u = d.cross(x)
        for i, (o, (a, b, g)) in enumerate(zip(s.o, s.SP)):
            q = max(0, min(1, amt * 1.5 - i * .1)) * g; o.hide_render = q < .03; n = (d * .072 + x * a * 1.25 + u * b).normalized(); y = n.cross(u).normalized(); M = Matrix((y, n.cross(y), n)).transposed().to_4x4(); o.matrix_world = Matrix.Translation(h + n * s.r * sc * .985) @ M @ Matrix.Diagonal((.026 * q * sc + 1e-4, .021 * q * sc + 1e-4, .0045 * sc, 1))
