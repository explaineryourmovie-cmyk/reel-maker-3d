"""Fog that is lit by the lamps of the scene (2026-12-24, person: "glowing without reason", wants dark, real shadows, fog, limelight, cinematic).
Glow is never painted round a lamp by hand: the mist between camera and picture is stepped through in 3D and every lamp lights it from where it really stands. People in a beam throw their shadow through it.

pre=[mist.grab]                      # before air() eats the depth file
post=[lambda p: mist.paint(p, t, lamps, bodies)]   # first in post, before rain and hits
lamps  = [source(pos, rgb, k)]  bare bulb, neon tube, window, screen      [source(pos, rgb, k, to=aim, ang=30)]  spot, headlight, limelight
bodies = [(a, b, radius)]     capsules that block light (head: a == b)
Mist(density, low, tint): density per metre, low = (height, extra) thicker mist near the ground, tint = colour of far mist without any lamp (linear light, keep it nearly black)"""
import numpy as np, os, math
from PIL import Image
from mathutils import Vector as V
def source(p, rgb, k, to=None, ang=30, soft=.35, reach=9., core=.10): return dict(p=V(p), c=np.array(rgb, np.float32), k=k, d=None if to is None else (V(to) - V(p)).normalized(), a=ang * math.pi / 360, s=soft, r=reach, q=core)
class Mist:
    def __init__(s, density=.05, low=(0., .0), tint=(.010, .015, .028), far=15., n=18, seed=3, base=0.):
        s.den, s.low, s.tint, s.far, s.n, s.base, s.z = density, low, np.array(tint, np.float32), far, n, base, None
        os.environ['ZFULL'] = '1'; r = np.random.default_rng(seed); f = np.zeros((256, 256), np.float32)
        for k, w in ((4, .5), (8, .28), (17, .15), (37, .07)):   # a picture of mist that repeats without a seam
            q = np.tile(r.random((k, k)), (3, 3)).astype(np.float32); f += w * np.asarray(Image.fromarray(q).resize((768, 768), Image.BICUBIC))[256:512, 256:512]
        s.tex = (f - f.min()) / (f.max() - f.min())
    def grab(s, path): s.z = np.load(path + '.zf.npy').astype(np.float32); os.remove(path + '.zf.npy')
    def noise(s, P, t):
        u = (P[..., 0] * 26 + P[..., 1] * 15 - t * 9) % 256; w = (P[..., 2] * 34 + P[..., 1] * 9 + t * 3) % 256; i, j = u.astype(np.int32), w.astype(np.int32); a, b = u - i, w - j; T = s.tex; i1, j1 = (i + 1) % 256, (j + 1) % 256; i %= 256; j %= 256
        return (T[j, i] * (1 - a) + T[j, i1] * a) * (1 - b) + (T[j1, i] * (1 - a) + T[j1, i1] * a) * b
    def paint(s, path, t, lamps, bodies=(), k=1.):
        import bpy
        S = bpy.context.scene; cam = S.camera; im = Image.open(path).convert('RGB'); W, H = im.size; w, h = max(8, W // 8), max(8, H // 8); M = np.array(cam.matrix_world, np.float32); T = 12 / cam.data.lens; A = W / H
        xs = (np.arange(w) + .5) / w * 2 - 1; ys = 1 - (np.arange(h) + .5) / h * 2; X, Y = np.meshgrid(xs * T * A, ys * T); D = np.stack([X, Y, -np.ones_like(X)], -1).astype(np.float32) @ M[:3, :3].T; L_ = np.linalg.norm(D, axis=-1); O = M[:3, 3]   # D per metre of depth
        e = s.far * (np.arange(s.n + 1) / s.n) ** 1.6; add = np.zeros((h, w, 3), np.float32); tr = np.ones((h, w), np.float32); slices = [(add.copy(), tr.copy())]; jit = np.random.default_rng(7).random((h, w)).astype(np.float32) * .0 + .5
        for i in range(s.n):
            z = e[i] + (e[i + 1] - e[i]) * jit; P = O + D * z[..., None]; ds = (e[i + 1] - e[i]) * L_; den = s.den * (.35 + 1.3 * s.noise(P, t))
            if s.low[1]: den = den + s.low[1] * np.exp(-np.maximum(0, P[..., 2] - s.base) / max(.05, s.low[0])) * (.3 + 1.4 * s.noise(P * 1.7, t * 1.3))
            lit = np.zeros((h, w, 3), np.float32) + s.tint
            for q in lamps:
                if q['k'] <= .001: continue
                R = P - np.array(q['p'], np.float32); d2 = (R * R).sum(-1); d = np.sqrt(d2) + 1e-4; g = q['k'] / (d2 + q['q']) * np.clip(1 - d / q['r'], 0, 1)
                if q['d'] is not None: c = np.arccos(np.clip((R @ np.array(q['d'], np.float32)) / d, -1, 1)); g = g * np.clip((q['a'] - c) / (q['a'] * q['s'] + 1e-4), 0, 1) ** 1.5
                if g.max() < .01: continue
                for a, b, rad in bodies:   # shadow through the mist: does the way from the lamp to this bit of air pass the body?
                    pa, pb = np.array(a, np.float32), np.array(b, np.float32)
                    for f in ((.5,) if (pa == pb).all() else (0., .34, .67, 1.)):
                        c = pa * (1 - f) + pb * f - np.array(q['p'], np.float32); m = np.clip((R @ c) / d2, 0, 1); dist = np.linalg.norm(R * m[..., None] - c, axis=-1); g = g * np.where(m < .97, np.clip((dist - rad * .8) / (rad * .5), 0, 1), 1)
                lit += g[..., None] * q['c']
            a = 1 - np.exp(-den * ds); add = add + lit * (tr * a)[..., None]; tr = tr * (1 - a); slices.append((add, tr))
        up = lambda m: np.asarray(Image.fromarray(m).resize((W, H), Image.BICUBIC), np.float32); z = np.clip(s.z, 0, s.far - 1e-3); z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); idx = np.clip(np.searchsorted(e, z, 'right') - 1, 0, s.n - 1); fr = (z - e[idx]) / (e[idx + 1] - e[idx])
        A_ = np.zeros((H, W, 3), np.float32); T_ = np.zeros((H, W), np.float32); used = set(np.unique(idx).tolist())
        for i in range(s.n + 1):
            w_ = np.where(idx == i, 1 - fr, 0) + np.where(idx == i - 1, fr, 0)
            if not w_.any(): continue
            T_ += up(slices[i][1]) * w_
            for c in range(3): A_[..., c] += up(slices[i][0][..., c]) * w_
        a = np.asarray(im, np.float32) / 255; lin = a * a * T_[..., None] + np.maximum(A_, 0) * k; lin = lin / (1 + np.maximum(0, lin - .75) * .6); out = np.sqrt(np.clip(lin, 0, 1)) * 255   # light adds up in real light, not in screen values
        out += (np.random.default_rng(int(t * 1000)).random((H, W, 1)) - .5) * 2.2; Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(path)
def capsules(J, f=1.):
    """bodies of one figure from its joints J"""
    J = {k: V(q) for k, q in J.items() if k in ('head', 'neck', 'hip', 'nk', 'fk', 'na', 'fa', 'nh', 'fh', 'ne', 'fe')}; o = [(J['head'], J['head'], .17 * f), (J['neck'], J['hip'], .15 * f)]
    for a, b in (('hip', 'nk'), ('hip', 'fk')): 
        if b in J: o.append((J[a], J[b], .08 * f))
    return o
