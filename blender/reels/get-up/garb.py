"""Heavy real cloth for fighters (28 Dec): vest, wide boxing shorts with waistband and stripe, short sleeves. A mesh with real folds that lags behind the body, in ADVANCE's battered() cloth (warkit).
dress_man(c, name, man, J, spec, W, ...) once after pose(). For a moving shot keep the returned list and call it again with the new J."""
from look import *
from warkit import battered, gridrest, edgeattr
import numpy as np
class Garb:
    """grid of cloth: put(f) with f(angle array, k array 0 top .. 1 hem) -> points (rows, columns, 3)"""
    def __init__(s, c, m, w, h, idx, n=72, m_=34, thick=.010):
        s.n, s.m = n, m_; me = bpy.data.meshes.new('garb'); me.from_pydata([(0, 0, 0)] * ((n + 1) * (m_ + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m_) for i in range(n)]); me.materials.append(m); me.shade_smooth(); s.o = bpy.data.objects.new('garb', me); c.objects.link(s.o); s.o.pass_index = idx
        u, k = gridrest(s.o, w, h, n, m_); edgeattr(s.o, 1 - k); s.u, s.k = u * 2 * math.pi, k; md = s.o.modifiers.new('t', 'SOLIDIFY'); md.thickness = thick; md.offset = 1
    def put(s, f): s.o.data.vertices.foreach_set('co', np.asarray(f(s.u, s.k), np.float32).ravel()); s.o.data.update()
def frame3(ax, sd=(0, 1, 0)):
    z = V(ax).normalized(); y = V(sd); y = (y - z * y.dot(z)).normalized(); return np.array(y.cross(z)), np.array(y), np.array(z)
def wob(a, k, seed, n=7):
    """folds: sharp ridges, soft valleys, that merge and split on the way down. closed round the body"""
    q = 1.5 * np.sin(k * 3.1 + seed) + .9 * np.sin(2 * a + seed * 1.7 + k * 2.); r = np.sin(n * a + q) + .55 * np.sin((n + 4) * a - 1.4 * q + seed); return 1 - 1.55 * np.abs(r / 1.55) ** .75
PROF = [(1.0, .056), (.96, .094), (.88, .123), (.72, .130), (.30, .121), (.0, .128), (-.17, .140), (-.30, .150)]   # the shirt of stickfig, a finger wider
def vest(G, J, sc, bulk, W, seed=1., low=-.14, amp=1., pull=None):
    hip, nk = np.array(J['hip']), np.array(J['neck']); X, Y, Z = frame3(J['neck'] - J['hip']); L = np.linalg.norm(nk - hip); us = [p[0] for p in PROF][::-1]; rs = [p[1] for p in PROF][::-1]
    def f(a, k):
        u = 1. - (1. - low) * k; r = np.interp(u, us, rs) * sc; e = np.clip((k - .10) / .5, 0, 1); fo = wob(a, k, seed, 6) * (.007 + .024 * k ** 1.5) * sc * amp * e
        d = np.cos(a - 2.4) * .5 + .5; dg = np.sin((k * 17 - a * 2.6) + 1.2 * np.sin(a * 2 + seed)); fo = fo + np.maximum(dg, -.3) ** 1 * .010 * sc * amp * d * np.clip(k * 6, 0, 1) * (1 - .55 * k)   # creases that run to the shoulder that punches
        r = np.maximum(r + fo + .006 * sc, r * 1.02) + (.022 if low < 0 else 0.) * sc * k ** 2.2; P = hip + Z * (u * L)[..., None] + X * (np.cos(a) * r * (.86 + .3 * (bulk - 1)) * 1.06)[..., None] + Y * (np.sin(a) * r * bulk)[..., None]
        return P + np.array(W) * (k ** 2.4)[..., None] * (1 + .35 * np.sin(3 * a + seed))[..., None]
    G.put(f)
def shortleg(G, J, q, sc, bulk, W, seed, down=.80):
    hp, kn = np.array(J[q + 'p']), np.array(J[q + 'k']); hip = np.array(J['hip']); X, Y, Z = frame3(J[q + 'p'] - J[q + 'k']); T = kn - hp
    def f(a, k):
        c0 = hip * .45 + hp * .55; C = c0 + (hp + T * down - c0) * k[..., None]; r = (.094 + .008 * k ** .8) * sc * (1 + .25 * (bulk - 1)); r = r + wob(a, k, seed, 5) * (.005 + .012 * k ** 1.2) * sc
        P = C + X * (np.cos(a) * r * 1.02)[..., None] + Y * (np.sin(a) * r)[..., None]; P = P + np.array(W) * (k ** 1.8)[..., None]; P[..., 2] -= .020 * sc * k ** 2 * np.maximum(0, np.sin(a * 2 + seed)); return P
    G.put(f)
def pelvis(G, J, sc, bulk, u0, u1, r0, seed=0., fold=1., taper=0.):
    hip = np.array(J['hip']); X, Y, Z = frame3(J['neck'] - J['hip'])
    def f(a, k): r = r0 * sc * (1 + .05 * np.sin(k * PI)) * (1 - taper * k ** 2) + wob(a, k, seed, 11) * .004 * sc * fold; return hip + Z * ((u0 + (u1 - u0) * k) * sc)[..., None] + X * (np.cos(a) * r * (.86 + .3 * (bulk - 1)) * 1.12)[..., None] + Y * (np.sin(a) * r * bulk)[..., None]
    G.put(f)
def sleeve(G, J, q, sc, bulk, W, seed, down=.62):
    a0, b0 = np.array(J[q + 's']), np.array(J[q + 'e']); X, Y, Z = frame3(J[q + 's'] - J[q + 'e']); nk = np.array(J['neck'])
    def f(a, k): C = a0 + (nk - a0) * .18 * (1 - k)[..., None] + (b0 - a0) * (k * down)[..., None]; r = (.074 + .012 * k) * sc + wob(a, k, seed, 4) * (.003 + .007 * k) * sc; return C + X * (np.cos(a) * r)[..., None] + Y * (np.sin(a) * r)[..., None] + np.array(W) * (k ** 2)[..., None]
    G.put(f)
def dress_man(c, name, man, J, vestcol, shortcol, bandcol, W=(.1, 0, 0), sleeves=True, rag=.35, bulk=1., seed=1., blood=.25, skin=None, tuck=False):
    """takes the kit's stiff shirt and shorts off and puts real cloth on. W = how far the hems trail (metres)"""
    F, sc = man.a, man.sc; dk = (.035, .028, .026); [setattr(o, 'hide_render', True) for k in 'nf' for L in ([F.slv.get(k), F.sho.get(k)]) if L for o in L.t + L.b]
    if F.pel: F.pel.hide_render = True
    if F.tee: F.tee.data.materials[0] = skin or F.head.data.materials[0]; F.tee.pass_index = F.trunk.o.pass_index; [setattr(v, 'co', (v.co.x * .5, v.co.y * .5, v.co.z)) for v in F.tee.data.vertices if v.co.z < .06]   # the kit's body ends in a wide bell: it pokes through the shorts
    mv = battered(name + 'vest', vestcol, rag=rag, glow=.0, dirt=.18, blood=blood, mudc=dk, rough=.82); ms = battered(name + 'shorts', shortcol, dirt=.10, blood=blood * .6, mudc=dk, rough=.42); mf = battered(name + 'shortsf', mul(shortcol, .42), dirt=.10, blood=blood * .6, mudc=dk, rough=.42); mb = battered(name + 'band', bandcol, dirt=.12, blood=.0, mudc=dk, rough=.5)
    for m in (mv, ms, mf, mb): b = m.node_tree.nodes['Principled BSDF'].inputs; b['Sheen Weight'].default_value = .25; b['Sheen Roughness'].default_value = .4
    iv, ish = F.trunk.o.pass_index, fid()   # vest and body share the ink number: a tear shows skin, not a fat black line
    W = V(W); G1 = Garb(c, mv, .9 * sc, .62 * sc, iv, 132, 60); vest(G1, J, sc, bulk, W * (0. if tuck else 1.), seed, (.060 / .52) if tuck else -.14)
    for i, q in enumerate('nf'): g = Garb(c, ms if q == 'n' else mf, .8 * sc, .3 * sc, ish, 90, 30); shortleg(g, J, q, sc, bulk, W * .55, seed + 2 + i * 1.9)
    g = Garb(c, ms, .8 * sc, .2 * sc, ish, 90, 12); pelvis(g, J, sc, bulk, .045, -.12, .128, seed, .5, .12); g = Garb(c, mb, .8 * sc, .07 * sc, fid(), 120, 8, .014); pelvis(g, J, sc, bulk, .085, .025, (.158 if tuck else .139), seed, .4)
    if sleeves: [sleeve(Garb(c, battered(name + 'slv', vestcol, dirt=.2, blood=blood, mudc=dk, rough=.82), .5 * sc, .2 * sc, iv, 60, 18), J, q, sc, bulk, W * .3, seed + 5 + i) for i, q in enumerate('nf')]
def spray(items, t, seed=5, mist=1.):
    """post: sweat and blood off a hit as thin wet streaks and a cloud of fine mist, light added to the picture. items: (pos, dir, number, speed, spread, blood?)"""
    from PIL import Image, ImageDraw, ImageFilter
    def go(p):
        im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; r = random.Random(seed); K_ = 2; wet = [Image.new('L', (W * K_, H * K_), 0) for _ in range(2)]; red = Image.new('L', (W * K_, H * K_), 0); dw = [ImageDraw.Draw(q) for q in wet]; dr = ImageDraw.Draw(red); g9 = V((0, 0, -9.81)); fog = np.zeros((H // 4, W // 4), np.float32); yy, xx = np.mgrid[0:H // 4, 0:W // 4]
        for pos, d, n, sp, spread, bl in items:
            d = V(d).normalized()
            for i in range(n):
                v = (d + V((r.gauss(0, spread), r.gauss(0, spread), r.gauss(0, spread)))) * sp * r.uniform(.12, 1.2); f = r.random() ** 3; o = V(pos) + V([r.uniform(-.05, .05) for _ in range(3)]); q = lambda s: o + v * s * (1 - .8 * s) + g9 * .5 * s * s; T = t * r.uniform(.5, 1.1); dt = .003 + .014 * r.random() ** 2
                (x0, y0), (x1, y1) = proj(q(T - dt)), proj(q(T)); ax, ay, bx, by = x0 * W * K_, y0 * H * K_, x1 * W * K_, y1 * H * K_; w = W * K_ / 1080 * (.8 + (5.5 if bl else 2.6) * f); D_ = dr if bl else dw[0 if f > .2 else 1]; L_ = math.hypot(bx - ax, by - ay) + 1e-3; nx, ny = -(by - ay) / L_ * w, (bx - ax) / L_ * w; e = w * 1.02
                fl = int(255 * (r.uniform(.6, 1) if bl else r.uniform(.12, .85) * (1 if f > .2 else .8))); D_.polygon([(ax, ay), (bx + nx, by + ny), (bx - nx, by - ny)], fill=fl); D_.ellipse((bx - e, by - e, bx + e, by + e), fill=fl)   # a thin tail that ends in a round wet front, never a pin
                if not bl and i % 3 == 0: X, Y = x1 * W / 4, y1 * H / 4; fog += np.exp(-((xx - X) ** 2 + (yy - Y) ** 2) / (W / 4 * r.uniform(.02, .06)) ** 2) * .045
        z = lambda L, b: np.asarray(L.filter(ImageFilter.GaussianBlur(b * W * K_ / 1080)).resize((W, H), Image.BOX), np.float32)[..., None] / 255
        fg = np.asarray(Image.fromarray(np.clip(fog * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255; add = (z(wet[0], .6) * .62 + z(wet[1], 1.3) * .42) * np.array((.92, .96, 1.)) + np.minimum(fg, .5) * .42 * mist * np.array((1, .96, .90)); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(add, 0, 1))
        R_ = z(red, .7); a = a * (1 - .95 * R_) + R_ * np.array((.36, .008, .014)); s = z(red, .5); hi = np.clip(s - np.roll(s, (max(1, W // 540), max(1, W // 540)), (0, 1)), 0, 1); a = a + hi * .30; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
    return go
