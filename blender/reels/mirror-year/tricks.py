"""edit tricks on finished pictures (no redraw). every function: PIL in, PIL out, any size. Used by story_join.py, cut_join.py; list of beats: EDIT_BEATS.md"""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SM = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def zoom(im, z, cx=.5, cy=.5, rot=0., dx=0., dy=0.):
    """zoom + turn + slide around a point, edges mirrored so nothing black shows"""
    w, h = im.size; a = math.radians(rot); c, s = math.cos(a) / z, math.sin(a) / z; X, Y = cx * w, cy * h; px, py = w // 2, h // 2
    if z < 1.6 or dx or dy or rot: big = Image.fromarray(np.pad(np.asarray(im), ((py, py), (px, px), (0, 0)), 'reflect'))
    else: big, px, py = im, 0, 0
    ox, oy = X + dx * w, Y + dy * h; return big.transform((w, h), Image.AFFINE, (c, s, px + X - c * ox - s * oy, -s, c, py + Y + s * ox - c * oy), Image.BICUBIC)
def split(im, k):
    """red left, blue right, k in frame widths, grows to the edge"""
    if k < .0008: return im
    r, g, b = im.split(); w, h = im.size; f = lambda ch, z: ch.transform((w, h), Image.AFFINE, (1 / z, 0, w / 2 - w / 2 / z, 0, 1 / z, h / 2 - h / 2 / z), Image.BICUBIC); return Image.merge('RGB', (f(r, 1 + 2 * k), g, f(b, 1 + 4 * k)))
def ink(im, inv=False):
    """one picture as black ink on white"""
    g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(im.width / 540))).astype(np.float32); m = np.asarray(im.convert('L').resize((max(1, im.width // 24), max(1, im.height // 24)), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(im.size, Image.BICUBIC)).astype(np.float32)
    k = np.clip((g - np.maximum(m * .95, 38)) / 10, 0, 1); k = 1 - k if inv else k; return Image.fromarray((k[..., None] * np.array([232, 240, 246]) + (1 - k[..., None]) * np.array([8, 9, 13])).astype('uint8'))
def smear(im, dx, dy=0., n=9):
    """motion blur along a direction, in frame widths"""
    w = im.width
    if abs(dx) + abs(dy) < .002: return im
    a = np.zeros((im.height, w, 3), np.float32)
    for i in range(n): u = i / (n - 1) - .5; a += np.asarray(zoom(im, 1.001, dx=dx * u, dy=dy * u * w / im.height))
    return Image.fromarray((a / n + .5).astype('uint8'))
def tunnel(im, k, beat=0.):
    if k < .01: return im
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x - w * .55) / w, (y - h * .60) / h * 1.15); g = a.mean(2, keepdims=True); a = a * (1 - .7 * k) + g * np.array([.92, .98, 1.08]) * .7 * k; e = np.clip((r - (.62 - .20 * k - .05 * beat)) / .30, 0, 1); return Image.fromarray(np.clip(a * (1 - .92 * k * (e * e * (3 - 2 * e)))[..., None], 0, 255).astype('uint8'))
def echo(ims, ks):
    """trails: the older pictures stay as light"""
    o = ims[0]
    for im, k in zip(ims[1:], ks): o = ImageChops.lighter(o, im.point(lambda v: int(v * k)))
    return o
def bloom(im, k, tint=(1, .86, .66)):
    if k < .01: return im
    s = im.resize((im.width // 8, im.height // 8), Image.BOX).filter(ImageFilter.GaussianBlur(im.width / 90)).resize(im.size, Image.BICUBIC); return ImageChops.screen(im, Image.merge('RGB', [c.point(lambda v, t=t: int(v * k * t)) for c, t in zip(s.split(), tint)]))
def poly_mask(size, P, q=2):
    M = Image.new('L', (size[0] * q, size[1] * q), 0); ImageDraw.Draw(M).polygon([(x * q, y * q) for x, y in P], fill=255); return M.resize(size, Image.LANCZOS)
def edge(im, P, w_=.006, col=(214, 238, 246), k=1.):
    q = 2; E = Image.new('L', (im.width * q, im.height * q), 0); ImageDraw.Draw(E).line([(x * q, y * q) for x, y in P + P[:2]], fill=int(235 * k), width=max(2, int(im.width * w_ * q)), joint='curve'); return Image.composite(Image.new('RGB', im.size, col), im, E.resize(im.size, Image.LANCZOS))
def triptych(ims, ts, b, under):
    """three slanted strips slam in from above and below over the picture under, ts = beat of each"""
    w, h = ims[0].size; o = under; sl = .10 * w
    for i, (im, t) in enumerate(zip(ims, ts)):
        u = b - t
        if u < 0: continue
        k = max(0, 1 - u / .22) ** 3; dy = (h * 1.0 * k + h * .02 * math.exp(-u * 9) * math.sin(u * 60)) * (1 if i % 2 else -1); x0, x1 = w * i / 3, w * (i + 1) / 3; P = [(x0 + sl * .5, dy), (x1 + sl * .5, dy), (x1 - sl * .5, h + dy), (x0 - sl * .5, h + dy)]
        if i == 0: P[0], P[3] = (-9, dy), (-9, h + dy)
        if i == 2: P[1], P[2] = (w + 9, dy), (w + 9, h + dy)
        f = zoom(im, 1.03 + .05 * math.exp(-u * 6), dx=(i - 1) / 3, dy=dy / h); o = Image.composite(f, o, poly_mask((w, h), P)); o = edge(o, P, .008)
    return o
def cells(w, h, n=11, seed=4):
    from scipy.spatial import Voronoi
    r = np.random.default_rng(seed); p = r.random((n, 2)) * [w, h]; p = np.concatenate([p, p * [-1, 1], p * [1, -1], [2 * w, 0] - p * [1, -1], [0, 2 * h] - p * [-1, 1]]); V = Voronoi(p); return [[tuple(V.vertices[k]) for k in V.regions[V.point_region[i]]] for i in range(n)]
def shards(ims, k, seed=4):
    """the frame in glass pieces, each shows another moment; k 1 = apart, 0 = one picture again"""
    w, h = ims[0].size; o = Image.new('RGB', (w, h), (8, 10, 14)); r = np.random.default_rng(seed)
    for i, P in enumerate(cells(w, h, 11, seed)):
        cx, cy = np.mean(P, 0); dx, dy = (cx / w - .5) * .26 * k, (cy / h - .5) * .20 * k; ro = r.uniform(-9, 9) * k; Q = []
        for x, y in P: a = math.radians(-ro); X, Y = x - cx, y - cy; Q.append((cx + X * math.cos(a) - Y * math.sin(a) + dx * w, cy + X * math.sin(a) + Y * math.cos(a) + dy * h))
        f = zoom(ims[i % len(ims)], 1 + .10 * k, cx / w, cy / h, rot=ro, dx=dx, dy=dy); o = Image.composite(f, o, poly_mask((w, h), Q)); o = edge(o, Q, .005, k=min(1, k * 3))
    return o
def powercut(im, k):
    """k 1 = lamp on, 0 = only a trace of cold light left"""
    if k > .995: return im
    a = np.asarray(im).astype(np.float32); g = a.mean(2, keepdims=True); return Image.fromarray(np.clip(a * max(0, k) ** 1.4 + g * np.array([.035, .05, .075]) * (1 - k), 0, 255).astype('uint8'))
FLG = {}
def flame_him(im, n, ref):
    """him smoking, seen in the flame: n = picture 7000+, ref = small picture of him. Geometry of the flame: flame_geo.txt (one line a picture: t, wick x, wick y, height in frame widths, bend)"""
    if not FLG: [FLG.__setitem__(int(round((float(q[0])) * 30)) + 7000, [float(z) for z in q]) for q in (l.split() for l in open(HERE + '/flame_geo.txt'))]
    if n not in FLG: return im
    t, bx, by, Hf, bend = FLG[n]; w, h = im.size; Hp = Hf * w; al = SM((Hf - .34) / .30) * SM((t + .02) / .08)
    if al < .02: return im
    fw = Hp * .54; fh = fw * ref.height / ref.width; X, Y = bx * w, by * w - Hp * .60; x0, y0 = int(X - fw / 2), int(Y - fh / 2); W2, H2 = int(fw), int(fh); yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32); u, v = xx / W2, yy / H2
    wv = .030 * np.sin(9 * v + 13 * t) + .016 * np.sin(21 * v + 23 * t) + .010 * np.sin(17 * u - 15 * t); R = np.asarray(ref.convert('L')).astype(np.float32) / 255; sx = np.clip((u + wv) * ref.width, 0, ref.width - 1).astype(int); sy = np.clip((v + .4 * wv) * ref.height, 0, ref.height - 1).astype(int); r = R[sy, sx]
    d = np.hypot((u - .5) / .50, (v - .5) / .52); m = np.clip((1 - d) / .28, 0, 1); a = np.asarray(im).astype(np.float32).copy(); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + W2), min(h, y0 + H2)
    if X1 <= X0 or Y1 <= Y0: return im
    c = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); s = a[Y0:Y1, X0:X1]; hot = np.clip((s[..., 0] - 90) / 90, 0, 1); k = (m[c] * hot * al * .86 * np.clip((.98 - v[c]) / .22, 0, 1))[..., None]; r = r[c][..., None]; dark = s * np.array([.62, .36, .22]); lit = s * .55 + np.array([255, 226, 170]) * .50; a[Y0:Y1, X0:X1] = s * (1 - k) + (dark * (1 - r) + lit * r) * k; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
