"""Close-up things with real detail (31 Dec, Anisagi: "real 3D ash", "a lot of craziness and detail"): cigarette that burns back, cracked ash that bends, breaks, falls and bursts, flame, smoke, sparks, lighter.
Everything is worked out per picture in numpy: vertex places and vertex colours, no cartoon outline on the ash (index 999)."""
import math, random, numpy as np, bpy
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from mathutils import Vector as V, Matrix
rn_ = np.random.default_rng(3)
def _tile(q, n=512, s=0): r = np.random.default_rng(100 + q + s); a = np.asarray(Image.fromarray(np.tile((r.random((q, q)) * 255).astype('uint8'), (3, 3))).resize((3 * n, 3 * n), Image.BICUBIC), np.float32)[n:2 * n, n:2 * n] / 255; return a - .5
NZ = [_tile(q) for q in (4, 8, 16, 32, 64)]
def nz(k, x, y):
    a = NZ[k]; n = len(a); x, y = (x % 1) * n, (y % 1) * n; i, j = x.astype(int) % n, y.astype(int) % n; u, v = x - np.floor(x), y - np.floor(y); i1, j1 = (i + 1) % n, (j + 1) % n; return (a[j, i] * (1 - u) + a[j, i1] * u) * (1 - v) + (a[j1, i] * (1 - u) + a[j1, i1] * u) * v
def fbm(x, y, a=0): return sum(nz(k, x + .13 * k, y + .31 * k) * .5 ** (k - a) for k in range(a, 5))
sm = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def cells(x, y, nx, ny, seed=1):
    """cracked plates: x periodic 0..1, y any. returns distance to the crack, a random number and a random tilt for every plate"""
    r = np.random.default_rng(seed); X, Y = x * nx, y * ny; ix, iy = np.floor(X), np.floor(Y); J = r.random((ny * 4 + 8, nx, 4)); d1 = np.full(x.shape, 9.); d2 = d1.copy(); w = np.zeros(x.shape); tl = w.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy; q = J[(cy.astype(int)) % len(J), (cx.astype(int)) % nx]; ax, ay = cx + .15 + .7 * q[..., 0] - X, cy + .15 + .7 * q[..., 1] - Y; d = np.hypot(ax, ay); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); w = np.where(n, q[..., 2], w); tl = np.where(n, (q[..., 3] - .5) * ay - (q[..., 2] - .5) * ax, tl); d1 = np.where(n, d, d1)
    return d2 - d1, w, tl
def vmat(name, rough=.95, emi=1., bump=0., scale=900., spec=.15, trans=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    for a, k in (('Col', 'Base Color'), ('Emi', 'Emission Color')): n = T.nodes.new('ShaderNodeAttribute'); n.attribute_name = a; T.links.new(n.outputs['Color'], b.inputs[k])
    b.inputs['Emission Strength'].default_value = emi
    if bump: nn = T.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = scale; nn.inputs['Detail'].default_value = 5; bp = T.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .0006; T.links.new(nn.outputs[0], bp.inputs['Height']); T.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
class Live:
    """a mesh whose places and colours are set again for every picture"""
    def __init__(s, name, c, nv, faces, m, idx=999, smooth=True):
        s.n = nv; me = bpy.data.meshes.new(name); me.from_pydata(np.zeros((nv, 3)).tolist(), [], faces); me.materials.append(m); s.me = me; s.A = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); s.E = me.attributes.new('Emi', 'FLOAT_COLOR', 'POINT'); s.o = bpy.data.objects.new(name, me); s.o.pass_index = idx; c.objects.link(s.o); me.polygons.foreach_set('use_smooth', [smooth] * len(faces))
    def set(s, P, col, emi=None):
        s.me.vertices.foreach_set('co', np.asarray(P, np.float32).reshape(-1)); C = np.ones((s.n, 4), np.float32); C[:, :3] = np.asarray(col).reshape(-1, 3); s.A.data.foreach_set('color', C.reshape(-1)); C = np.ones((s.n, 4), np.float32); C[:, :3] = 0 if emi is None else np.asarray(emi).reshape(-1, 3); s.E.data.foreach_set('color', C.reshape(-1)); s.me.update(); s.o.data.update_tag()
def grid(nz_, nt, cap=False):
    F = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(nz_ - 1) for j in range(nt)]
    return F
TIP, FIL, R0 = .150, .042, .0130
class Cig:
    """filter end = origin, length .15. burn(edge) = how far the fire has eaten (m from the filter end), ash column from there to TIP"""
    NA, NT, NP = 190, 150, 170
    def __init__(s, c, idx=5):
        s.fil = Live('cf', c, 40 * 72, grid(40, 72), vmat('cfm', .75, 0, .25, 700), idx); s.pap = Live('cp', c, s.NP * 96, grid(s.NP, 96), vmat('cpm', .8, 1, .30, 1300), idx); s.ash = Live('ca', c, s.NA * s.NT, grid(s.NA, s.NT), vmat('cam', 1, 1, .8, 2600, .02)); s.fall = Live('cb', c, s.NA * s.NT, grid(s.NA, s.NT), vmat('cbm', 1, 1, .8, 2600, .02))
        n = 90; r = np.random.default_rng(8); s.T = r.random((n, 6)); s.tob = Live('ct', c, n * 6 * 4, [(k * 24 + i * 4 + j, k * 24 + i * 4 + (j + 1) % 4, k * 24 + (i + 1) * 4 + (j + 1) % 4, k * 24 + (i + 1) * 4 + j) for k in range(n) for i in range(5) for j in range(4)], vmat('ctm', .8, 1, .4, 2200)); s.nt = n
        a, th = np.meshgrid(np.linspace(0, 1, s.NA), np.arange(s.NT) / s.NT, indexing='ij'); s.a, s.th = a, th
    def frame(s, O, d, sd): s.O, s.d = np.array(O), np.array(d); s.U = np.array(sd); s.W = np.cross(s.d, s.U); s.W = -s.W if s.W[2] < 0 else s.W   # W = up side
    def pt(s, x, r, th): return s.O + x[..., None] * s.d + (np.cos(2 * np.pi * th) * r)[..., None] * s.U + (np.sin(2 * np.pi * th) * r)[..., None] * s.W
    def paint(s, edge, heat, lit, bend=0., move=None, show=1, dim=1.):
        """edge = where the paper ends, heat 0..1 = he pulls, lit = the fire has caught; bend = how far the ash hangs; move(P) = the ash has broken off"""
        x, th = np.meshgrid(np.linspace(.0, FIL, 40), np.arange(72) / 72, indexing='ij'); g = .5 + fbm(th * 3, x * 60, 2); sp = (nz(4, th * 2, x * 40) > .27) * 1.; col = np.array([.62, .30, .085]) * (.75 + .5 * g)[..., None]; col = col * (1 - .55 * sp[..., None]) + np.array([.85, .62, .25]) * .55 * sp[..., None]; col[x > FIL - .0022] = (.42, .30, .10); r = np.full(x.shape, R0 + .0004); r[0] = .002; s.fil.set(s.pt(x, r, th), col)
        u, th = np.meshgrid(np.linspace(0, 1, s.NP) ** .75, np.arange(96) / 96, indexing='ij'); ed = edge + (.0034 * fbm(th, th * 0 + edge * 9, 1) + .0011 * np.sin(th * 44)) * (.15 + .85 * lit); x = FIL + (ed - FIL) * u; k = ed - x   # k = distance to the fire
        ch = (np.exp(-k / .0026) + .55 * np.exp(-k / .0085) * (.7 + 1.3 * fbm(th * 2, x * 30, 1))) * lit; wr = fbm(th * 2, x * 14, 1); r = R0 + .00035 * wr - .0012 * np.exp(-k / .003) * lit + .0011 * lit * np.exp(-k / .0012) * (nz(3, th * 2, x * 0 + .3) > 0)
        pc = np.array([.72, .69, .62]) * (.955 + .028 * np.sin(x * 2100))[..., None] * (1 + .14 * wr)[..., None]; seam = np.exp(-((th - .22) / .008) ** 2); pc = pc * (1 - .22 * seam)[..., None]; q = np.clip(ch, 0, 1)[..., None]; br = np.array([.40, .20, .07]); pc = np.where(q < .45, pc * (1 - q / .45) + br * (q / .45), br * (1 - (q - .45) / .55) + np.array([.008, .006, .005]) * ((q - .45) / .55))
        gl = np.exp(-(k / (.0011 + .0010 * heat)) ** 2) * lit * (.35 + 1.0 * heat) * np.clip(1 + 2.2 * fbm(th * 4, x * 90 + .1, 2), .1, 2); s.pap.set(s.pt(x, r, th), pc, gl[..., None] * np.array([5.5, 1.25, .12]))
        # the ash: plates with cracks between them, grey to white, the fire still alive in the cracks near the paper
        L = max(.0012, TIP - edge); a, th = s.a, s.th; z = a * L; xx = edge - .0012 + z; ca, w, tl = cells(th + .02 * fbm(th, xx * 20), xx * 34, 9, 13, 5); cb, w2, tl2 = cells(th, xx * 34, 21, 31, 9); crack = 1 - sm(ca, .02, .16); fine = 1 - sm(cb, .0, .14); n = fbm(th * 2, xx * 34, 1)
        cap0 = np.sqrt(np.clip(1 - np.clip((a - (1 - .0075 / max(L, .0095))) / (.0075 / max(L, .0095)), 0, 1) ** 2, 0, 1)); fx, fy = np.cos(2 * np.pi * th) * cap0, np.sin(2 * np.pi * th) * cap0; ff = sm(1 - cap0, .06, .25); c2, w3, t3 = cells(fx * .4 + .5, fy * .4 + .5, 7, 7, 3); c4, w4, _ = cells(fx * .4 + .5, fy * .4 + .5, 17, 17, 6); crack = crack * (1 - ff) + (1 - sm(c2, .02, .18)) * ff; fine = fine * (1 - ff) + (1 - sm(c4, 0, .14)) * ff; w = w * (1 - ff) + w3 * ff; w2 = w2 * (1 - ff) + w4 * ff; tl = tl * (1 - ff) + t3 * ff; tl2 = tl2 * (1 - ff); n = n * (1 - ff) + fbm(fx * .4 + .5, fy * .4 + .5, 1) * ff   # the round end gets its own flat plates, else all lines meet in one point
        end = 1 - a; cap = np.sqrt(np.clip(1 - np.clip((a - (1 - .0075 / max(L, .0095))) / (.0075 / max(L, .0095)), 0, 1) ** 2, 0, 1)); r = R0 * (.97 - .05 * sm(z, 0, .02)) + .0017 * (w - .5) + .0022 * tl + .0008 * tl2 + .0016 * n - .0023 * crack - .0006 * fine; r = r * np.maximum(cap, .001) * (1 if L > .002 else .9); xx = xx + (1 - cap) * .0060 * nz(1, np.cos(2 * np.pi * th) * r * 22 + .5, np.sin(2 * np.pi * th) * r * 22 + .5) * 1.6
        P = s.pt(xx + .0030 * tl * (a > .5), r, th); dn = np.array([0, 0, -1.]); P = P + dn * (bend * (z / .032) ** 2 * .016)[..., None] - s.d * (bend * (z / .032) ** 2 * .0035)[..., None]
        gr = (.10 + .30 * w + .16 * w2 + .30 * n) * (1 - .82 * crack) * (1 - .45 * fine) + .10 * sm(ca, .25, .6) * w; g = np.clip(gr, .012, .62); col = g[..., None] * np.array([1.0, .965, .92]); near = np.exp(-z / (.0035 + .0055 * heat)); alive = np.clip(.5 + 2.2 * fbm(th * 3, xx * 40 + .4, 1), 0, 1.4)
        e_ = near * (.30 + 1.1 * heat) * alive * (.35 + .65 * (1 - w)) + (crack * .9 + fine * .35) * np.exp(-z / (.010 + .012 * heat)) * (.45 + 1.2 * heat); e_ = e_ * lit; s.em = e_
        hot = np.stack([e_ * 6.0, e_ ** 1.5 * 1.9, e_ ** 2.3 * .38], -1)
        hot = hot * dim; k0 = int(.07 * s.NA); GONE = np.zeros_like(P) + np.array([0, 0, -50.]); full = P; Q2 = GONE
        if move is not None:   # two pieces, each closed with a ragged end
            mid = P[k0].mean(0); rag = (.002 * nz(2, th[k0] * 2, th[k0] * 0 + .4))[:, None] * s.d; Q2 = P.copy(); i = np.arange(k0 + 1); Q2[i] = mid - s.d * .001 + (P[k0] - mid) * (i / k0)[:, None, None] + rag * (i / k0)[:, None, None]; Q2 = move(Q2) if show else GONE; g_, px_, py_ = (i / k0)[:, None], np.cos(2 * np.pi * th[i]) * (i / k0)[:, None], np.sin(2 * np.pi * th[i]) * (i / k0)[:, None]; c5, w5, _ = cells(px_ * .4 + .5, py_ * .4 + .5, 13, 13, 11); al = np.clip(.45 + 2.4 * fbm(px_ * .5 + .5, py_ * .5 + .5, 1), 0, 1.2) * (.25 + .75 * (c5 < .14)) * .75; col = col.copy(); fallhot = hot.copy(); col[i] = (.03 + .16 * w5 * sm(c5, .02, .2))[..., None]; fallhot[i] = np.stack([al * 4.0, al ** 1.5 * 1.0, al ** 2.3 * .14], -1); P = P.copy(); j = np.arange(k0, s.NA); P[j] = mid + s.d * .0012 + (full[k0] - mid) * np.clip(1 - (j - k0) / 14, 0, 1)[:, None, None]
        if lit < .02: P = GONE
        s.fall.set(Q2, col, fallhot if move is not None else hot); s.ash.set(P, col, hot); s.P = P; s.col = col
        # tobacco threads in the open end, they burn away first
        T = s.T; n = s.nt; R = np.sqrt(T[:, 0]) * .0108; A = T[:, 1]; ln = .004 + .006 * T[:, 2]; keep = 1 - lit; u = np.linspace(0, 1, 6); Q = np.zeros((n, 6, 4, 3)); C = np.zeros((n, 6, 4, 3)); Eb = C.copy()
        for i in range(6):
            cen = s.pt(TIP - .008 + ln * 1.5 * u[i] * (keep * .85 + .15), R + .0022 * (T[:, 3] - .5) * u[i] * 2, A + (T[:, 4] - .5) * .12 * u[i] * 3)
            for j in range(4): Q[:, i, j] = cen + (math.cos(j * 1.571) * s.U + math.sin(j * 1.571) * s.W) * (.00075 * (1 - .5 * u[i]))
            C[:, i] = (np.array([.20, .095, .03]) * (.5 + 1.1 * T[:, 5])[:, None])[:, None]
        Eb[:, 3:] = np.array([4., .8, .08]) * min(1, lit * 3) * (1 - lit) * 1.5
        if lit > .98: Q[...] = np.array([0, 0, -50.])
        s.tob.set(Q, C, Eb)
class Flecks:
    """n loose flakes, thin and curled; each one is placed by hand for every picture"""
    def __init__(s, c, n=900, seed=4):
        r = np.random.default_rng(seed); s.n = n; a = np.arange(7) / 7 * 2 * np.pi; s.sh = np.stack([np.cos(a), np.sin(a)], -1)[None] * r.uniform(.45, 1.25, (n, 7, 1)); s.curl = r.uniform(-.55, .55, (n, 1)); s.g = r.uniform(.08, .55, n); s.r = r.random((n, 10)); F = [(k * 16 + i, k * 16 + (i + 1) % 7, k * 16 + 7 + (i + 1) % 7, k * 16 + 7 + i) for k in range(n) for i in range(7)] + [(k * 16 + 14, k * 16 + (i + 1) % 7, k * 16 + i) for k in range(n) for i in range(7)] + [(k * 16 + 15, k * 16 + 7 + i, k * 16 + 7 + (i + 1) % 7) for k in range(n) for i in range(7)]
        s.L = Live('flk', c, n * 16, F, vmat('flkm', 1, 1, .7, 2400, .02), 999, False)
    def set(s, cen, size, ax, ang, thick=.22, hot=None):
        n = s.n; X = np.zeros((n, 16, 3)); X[:, :7, :2] = s.sh; X[:, 7:14, :2] = s.sh * .92; X[:, :7, 2] = s.curl * (s.sh[..., 0] ** 2); X[:, 7:14, 2] = X[:, :7, 2] - thick; X[:, 15, 2] = -thick; X = X * size[:, None, None]; ax = ax / np.linalg.norm(ax, axis=1)[:, None]; k = ax[:, None]; cs, sn = np.cos(ang)[:, None, None], np.sin(ang)[:, None, None]; X = X * cs + np.cross(np.broadcast_to(k, X.shape), X) * sn + k * (X * k).sum(-1, keepdims=True) * (1 - cs); P = X + cen[:, None]
        col = np.repeat((s.g[:, None] * np.array([1, .965, .92]))[:, None], 16, 1); e = np.zeros((n, 16, 3)); 
        if hot is not None: e[:] = (hot[:, None] * np.array([6, 1.3, .12]))[:, None]
        s.L.set(P, col, e)
# ---------------------------------------------------------------- painted on the finished picture
def flame(im, base, H, t, power=1., bend=0., catch=None):
    """fire with a see-through dark heart, blue foot, bright skin, licking tongues that tear off at the top; heat bends the picture above it. base = wick in pixels, H = height in pixels. catch = (x, y, k): the cigarette burns too"""
    if H < 3 or power <= .01: return im
    W_, H_ = im.size
    if H > 60:   # heat shimmer
        a = np.asarray(im); y0, y1 = max(0, int(base[1] - 1.7 * H)), min(H_, int(base[1])); x0, x1 = max(0, int(base[0] - .6 * H)), min(W_, int(base[0] + .6 * H))
        if y1 - y0 > 8 and x1 - x0 > 8:
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); u, v = (xx - base[0]) / H, (base[1] - yy) / H; m = np.exp(-(u / .30) ** 2) * sm(v, .1, .5) * (1 - sm(v, 1.2, 1.7)) * power * H * .022; dx = nz(2, u * .9, v * .9 - 2.2 * t) * m * 2; dy = nz(2, u * .9 + .5, v * .9 - 2.2 * t) * m * 2; j = np.clip(yy + dy, 0, H_ - 1).astype(int); i = np.clip(xx + dx, 0, W_ - 1).astype(int); b = a.copy(); b[y0:y1, x0:x1] = a[j, i]; im = Image.fromarray(b)
    q = max(1, round(H / 900)); w, h = W_ // q + 1, H_ // q + 1; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); T_ = 1.05 + .10 * math.sin(7.1 * t) + .06 * math.sin(16.3 * t + 1); y = (base[1] - yy * q) / H / T_; x = (xx * q - base[0]) / H; yc = np.clip(y, 0, 1.7)
    d1 = nz(0, x * .35 + .3, y * .45 - 1.25 * t) * .26 * yc ** 1.35 + nz(1, x * .5, y * .8 - 2.1 * t) * .12 * yc ** 1.3 + nz(2, x * .9 + .2, y * 1.1 - 3.0 * t) * .035 * yc; x1 = x - d1 - bend * yc ** 1.6 * .9
    hw = .345 * np.sqrt(np.clip(yc + .012, 0, 1)) * np.clip(1.08 - yc, 0, 1) ** .70 + 1e-4; d = np.abs(x1) / hw; ins = np.clip(1 - d, 0, 1)
    tong = nz(1, x1 * 1.6, yc * .5 - 1.9 * t) + .6 * nz(2, x1 * 2.6 + .3, yc * .7 - 2.7 * t) + .35 * nz(3, x1 * 3.2, yc * .9 - 3.4 * t); rip = sm(yc, .45, 1.05); e_ = sm(ins * hw * 5 + (tong * .55 - .18) * rip * hw * 4, .0, .10) * (y > -.02) * (d < 1.02)
    skin = np.exp(-((d - .80) / .20) ** 2); fil = np.clip(.5 + 1.15 * (nz(2, x1 * 2.0, yc * .42 - 1.5 * t) + .45 * nz(3, x1 * 2.2, yc * .30 - 1.8 * t)), 0, 1); core = np.exp(-((yc - .42) / .34) ** 2) * np.clip(1.25 - d ** 1.5, 0, 1); dark = np.exp(-((yc - .075) / .115) ** 2) * np.clip(1.2 - d * .9, 0, 1)
    lum = e_ * (.30 + .26 * skin * (1 - .6 * core) + .86 * core * (.80 + .28 * fil) + .30 * (fil - .4) * (1 - .7 * core)) * (1 - .90 * dark) * (1 - .35 * rip * (1 - np.clip(tong + .5, 0, 1))); lum = np.clip(lum, 0, 1.35); a = np.stack([lum ** .72 * 1.05, lum ** 1.55 * .74, lum ** 3.6 * .40], -1)
    blue = np.exp(-(yc / .12) ** 2) * (np.exp(-((d - .82) / .24) ** 2) + .25 * (d < .9)) * (y > -.03) * (d < 1.5); a += blue[..., None] * np.array([.08, .26, .95])
    L = Image.fromarray((np.clip(a * power, 0, 1) * 255).astype('uint8')).resize((w * q, h * q), Image.BICUBIC).crop((0, 0, W_, H_)); S = L.resize((max(1, W_ // 6), max(1, H_ // 6)), Image.BOX); g = H / 6
    im = ImageChops.screen(im, S.filter(ImageFilter.GaussianBlur(g * .34)).resize((W_, H_), Image.BICUBIC).point(lambda v: min(255, int(v * .75)))); im = ImageChops.screen(im, S.filter(ImageFilter.GaussianBlur(g * .05 + .5)).resize((W_, H_), Image.BICUBIC).point(lambda v: int(v * .38))); return ImageChops.screen(im, L)
def sparks(im, P, age, size, n=60, seed=4, up=1., life=(.25, .75), col=(255, 200, 110), spread=(-2.95, -.2), grav=1.6):
    """burning metal: P in pixels, size = one flame height in pixels. every spark slows down, falls, splits and fades from white to red"""
    if age <= 0 or age > life[1] * 1.6: return im
    W_, H_ = im.size; r = random.Random(seed); d = Image.new('RGB', im.size); D = ImageDraw.Draw(d)
    for k in range(n):
        an = r.uniform(*spread); v = r.uniform(.6, 3.4) * r.random() ** .5; lf = r.uniform(*life); t0 = age - r.random() * .10; tw = r.uniform(0, 6)
        if not 0 < t0 < lf: continue
        pos = lambda s_: (P[0] + size * math.cos(an) * v * (1 - math.exp(-4 * s_)) / 4 * 1.6, P[1] + size * (math.sin(an) * v * up * (1 - math.exp(-4 * s_)) / 4 * 1.6 + grav * s_ * s_ * .5)); f = 1 - t0 / lf; c = tuple(int(q * min(1, f * 1.6) * z) for q, z in zip(col, (1, .35 + .65 * f, .15 + .85 * f))); wd = max(1, round(W_ / 420 * (.6 + r.random())))
        D.line([pos(max(0, t0 - .012 * i)) for i in range(5)], fill=c, width=wd); x, y = pos(t0); D.ellipse((x - wd, y - wd, x + wd, y + wd), fill=tuple(min(255, int(q * 1.3) + 30) for q in c))
        if r.random() < .35 and t0 > lf * .4:
            for j in range(4): b = r.uniform(0, 6.28); l = size * .06 * (t0 / lf); D.line([(x, y), (x + math.cos(b) * l, y + math.sin(b) * l)], fill=tuple(q // 2 for q in c), width=1)
    g = d.filter(ImageFilter.GaussianBlur(W_ / 110)).point(lambda v: min(255, int(v * 2.2))); return ImageChops.screen(ImageChops.screen(im, g), d)
def smoke(im, S, t, k, scale, h=1., wind=0., warm=0., seed=0.):
    """the smoke of a cigarette: a thin sheet that rises straight, then folds and curls. S = pixels of the tip, scale = pixels for 10 cm. warm = lit by fire"""
    if k < .02 or scale < 6: return im
    W_, H_ = im.size; q = 2 if W_ > 700 else 1; m = np.zeros((H_ // q + 1, W_ // q + 1), np.float32); N = 520; M = 46; s = np.linspace(0, 1, N); Y = s * scale * 2.3 * h; rng = np.linspace(-1, 1, M)
    turb = sm(s, .16, .75)
    for j, o in enumerate(rng):
        ph = 2.4 * t; x = scale * ((.012 + .10 * s ** 1.2) * o * (.35 + np.cos(5.2 * s * 1.6 - ph * .9 + seed) * .85) + turb * (.12 * np.sin(6.5 * s - ph + .55 * o + seed) + .07 * np.sin(13.7 * s - 1.7 * ph + 1.3 * o + 2) + .03 * np.sin(29 * s - 2.6 * ph + 2.1 * o)) + wind * s ** 1.5); y = -Y + scale * turb * .05 * np.sin(11 * s - ph * 1.4 + 1.7 * o)
        i = ((S[0] + x) / q); jy = ((S[1] + y) / q); w = (1 - s) ** 1.1 * (.35 + .65 * turb) * (.6 + .4 * np.sin(9 * o + 3 * s - t)) * sm(s, 0, .02); ok = (i >= 0) & (i < m.shape[1] - 1) & (jy >= 0) & (jy < m.shape[0] - 1); np.add.at(m, (jy[ok].astype(int), i[ok].astype(int)), w[ok])
    m = gaussian_filter(m, max(.7, scale / q / 150)) + gaussian_filter(m, max(1.5, scale / q / 36)) * .9; dens = N * M / max(1., scale * 2.3 * h / q * scale * .25 / q); m = 1 - np.exp(-m / (dens * 1.1) * 1.0); c = np.array([.72, .77, .90]) * (1 - warm) + np.array([1., .72, .42]) * warm
    a = Image.fromarray((np.clip(m[..., None] * c * k * .62, 0, 1) * 255).astype('uint8')).resize((m.shape[1] * q, m.shape[0] * q), Image.BICUBIC).crop((0, 0, W_, H_)); return ImageChops.screen(im, a)
def puff(im, P, age, R, k=.5):
    """powder thrown up by the landing. P pixels, R pixels"""
    if age <= 0 or age > .9: return im
    W_, H_ = im.size; r = R * (.35 + 1.0 * (1 - math.exp(-age * 7))); x0, y0, x1, y1 = [int(v) for v in (max(0, P[0] - 2 * r), max(0, P[1] - 2 * r), min(W_, P[0] + 2 * r), min(H_, P[1] + 2 * r))]
    if x1 - x0 < 8 or y1 - y0 < 8: return im
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); u, v = (xx - P[0]) / r, (yy - P[1]) / r; d = np.hypot(u, v); n = fbm(u * .22 / (1 + age) + .2, v * .22 / (1 + age) + .6, 1); a = np.clip(np.exp(-((d - .55) / .42) ** 2) * (.55 + 1.9 * n) + .5 * np.exp(-d * d * 3), 0, 1) * k * (1 - age / .9) ** 1.5; b = np.asarray(im, np.float32).copy(); b[y0:y1, x0:x1] = b[y0:y1, x0:x1] * (1 - a[..., None] * .6) + a[..., None] * np.array([150, 146, 142]) * .8; return Image.fromarray(b.astype('uint8'))
def zippo(c, metal, gloss, Batch, grp):
    """a worn steel lighter, origin = top of the body, wick at (0,0,.019). lid open to the left"""
    st, st2, dk, br, wk = metal('zpA', (.42, .41, .39), .30, .8), metal('zpB', (.62, .58, .50), .24, .35), gloss('zpH', (.010, .010, .012), .7, coat=0), metal('zpC', (.55, .36, .14), .3, .5), gloss('zpW', (.10, .085, .07), 1, coat=0)
    from propkit import MATS
    h_ = bpy.data.materials.new('holeZ'); h_.use_nodes = True; q_ = h_.node_tree.nodes['Principled BSDF']; q_.inputs['Base Color'].default_value = (.004, .004, .005, 1); q_.inputs['Specular IOR Level'].default_value = 0; q_.inputs['Roughness'].default_value = 1; MATS['holeZ'] = h_
    def f():
        b = Batch(c, 6); b.box((0, 0, -.035), (.040, .0155, .064), st, r=.0035); b.box((0, 0, -.0035), (.0405, .016, .0016), dk, r=.0004)
        for k in range(7): b.box((0, -.0079, -.014 - .0062 * k), (.030 - .0012 * abs(k - 3), .0006, .0010), dk, r=.0002)   # engraved lines
        b.box((.0035, 0, .0075), (.0215, .0118, .0165), st2, r=.002); [b.tube((.0035 + (i - 1.5) * .0046, -.00602, .0045 + .0052 * j), (.0035 + (i - 1.5) * .0046, -.00585, .0045 + .0052 * j), .00155, MATS['holeZ'], 14) for i in range(4) for j in range(2)]
        for k in range(22): a = k / 22 * 6.283; b.box((-.0125 + .0052 * math.cos(a), 0, .0125 + .0052 * math.sin(a)), (.0010, .0062, .0012), br, rot=(0, -a, 0), r=.0001)
        b.tube((-.0125, -.0030, .0125), (-.0125, .0030, .0125), .0050, br, 26); b.tube((-.0125, -.0042, .0125), (-.0125, .0042, .0125), .0016, dk, 12); b.path([(.0035, 0, .012), (.0030, .0004, .0165), (.0038, 0, .0195)], .0017, wk, 9)
        b.box((-.0385, 0, .0125), (.0375, .0155, .0275), st, rot=(0, -1.18, 0), r=.0035); b.tube((-.0205, -.0055, -.0010), (-.0205, .0055, -.0010), .0019, st2, 12); b.done()
    return grp(c, f)
