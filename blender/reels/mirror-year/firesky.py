"""big anime fireworks (31 Dec, Anisagi's references): hundreds of fine sparks round a small white core, near and far layers, one or two warm colours, trails that sink like willow, soft glow in the air. Never white blobs.
sky(shells, t, w, h) -> float picture 0..1. shell = dict(x, y (0..1), r (radius in widths), t0, kind 'peony' | 'willow' | 'chrys', col, col2, n, far 0..1 (far = smaller sparks, softer))"""
import numpy as np, scipy.ndimage as N
GOLD, RED, PINK, ORG, WHT = (1., .70, .30), (1., .16, .14), (1., .34, .42), (1., .42, .12), (1., .90, .72)
def _splat(a, x, y, c):
    h, w = a.shape[:2]; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j
    for di, dj, k in ((0, 0, (1 - u) * (1 - v)), (1, 0, u * (1 - v)), (0, 1, (1 - u) * v), (1, 1, u * v)):
        ii, jj = i + di, j + dj; ok = (ii >= 0) & (ii < w) & (jj >= 0) & (jj < h); f = jj[ok] * w + ii[ok]
        for q in range(3): a[..., q] += np.bincount(f, (c[ok, q] * k[ok]), minlength=w * h).reshape(h, w)
def light(shells, t):
    """how strongly, and in which colour, the sky lights the people now"""
    o = np.zeros(3)
    for s in shells:
        a = t - s['t0']
        if a > 0: o += np.array(s['col']) * (1.0 * np.exp(-a * 2.2) + .7 * np.exp(-a * 14)) * (s['r'] / .5) ** 1.3 * (1 - .6 * s.get('far', 0))
    return o
def sky(shells, t, w=1080, h=1920, base=(.010, .010, .030)):
    near, far = np.zeros((h, w, 3)), np.zeros((h, w, 3)); core = np.zeros((h // 4, w // 4, 3)); yy, xx = np.mgrid[0:h // 4, 0:w // 4] * 4.
    for k, s in enumerate(shells):
        a = t - s['t0']; L = 2.6 if s.get('kind') == 'willow' else 1.9
        if a > -.45 and a <= 0:   # the rocket climbing
            q = np.linspace(0, .16, 40); u = np.clip(1 + (a - q) / .45, 0, 1); y0 = (s['y'] + (1.05 - s['y']) * (1 - u) ** 2) * h; _splat(far, s['x'] * w + 5 * np.sin(u * 9 + k), y0, np.array(GOLD)[None] * (1.4 * (1 - q / .16) * u)[:, None])
        if not 0 < a < L: continue
        r = np.random.default_rng(100 + k); n = s.get('n', 700); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; sp = r.uniform(.90, 1.06, n) if s.get('kind') != 'chrys' else r.uniform(.35, 1.05, n); m = r.random(n) < .30; sp[m] *= r.uniform(.35, .75, m.sum())
        kd = 4.2 if s.get('kind') != 'willow' else 3.0; R = s['r'] * w; TR = {'peony': .16, 'chrys': .30, 'willow': .62}[s.get('kind', 'peony')]; M = (200 if w > 700 else 70) if s.get('kind') == 'willow' else 26; tau = np.linspace(0, 1, M)[None] ** 1.2 * TR * min(1, a / .25 + .15); ta = np.clip(a - tau, 0, None); g = (1 - np.exp(-kd * ta)); dr = .085 * R * ta ** 2 * (2.6 if s.get('kind') == 'willow' else 1.2)
        X = s['x'] * w + d[:, :1] * sp[:, None] * R * g; Y = s['y'] * h + d[:, 1:2] * sp[:, None] * R * g + dr; life = np.clip(1.12 - a / (L * r.uniform(.72, 1.0, n)), 0, 1) ** .8; tw = 1 - .75 * np.clip((a - .55 * L) / .4, 0, 1) * (np.sin(r.uniform(25, 60, n) * a + r.uniform(0, 6, n)) > .1); hd = (1 - tau / TR.__float__() * .92) ** 1.6
        c1, c2 = np.array(s['col']), np.array(s.get('col2', s['col'])); mixr = np.clip(sp * g[:, 0] * 1.05, 0, 1)[:, None]; col = c2 * (1 - mixr) + c1 * mixr; hot = np.exp(-a * 5); col = col * (1 - hot * .6) + np.array(WHT) * hot * .6; C = col[:, None] * (life * tw)[:, None, None] * hd[..., None] * (1.5 if s.get('kind') != 'willow' else .72 * 64 / M) * min(1., .30 + a * 3.2) * (w / 1080) ** .4; C = np.broadcast_to(C, X.shape + (3,)).reshape(-1, 3)
        _splat(far if s.get('far', 0) > .4 else near, X.ravel(), Y.ravel(), C)
        q2 = ((xx - s['x'] * w) ** 2 + (yy - s['y'] * h - .04 * R * a) ** 2) / R ** 2; core += (np.exp(-q2 * 420 / (1 + 18 * a)) * 3.2 * np.exp(-a * 5.5))[..., None] * np.array(WHT) + (np.exp(-q2 * 1.7) * .20 * np.exp(-a * 1.5))[..., None] * c1
    S = w / 1080; near = N.gaussian_filter(near, (.75 * S + .2, .75 * S + .2, 0)); far = N.gaussian_filter(far, (1.5 * S, 1.5 * S, 0)) * 1.7; al = near + far; sm = al[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3)); bl = N.gaussian_filter(sm, (2.2 * S, 2.2 * S, 0)) * .9 + N.gaussian_filter(sm, (9 * S, 9 * S, 0)) * .9 + N.gaussian_filter(sm, (34 * S, 34 * S, 0)) * .9 + core
    up = np.stack([N.zoom(bl[..., q], (h / bl.shape[0], w / bl.shape[1]), order=1) for q in range(3)], -1); st = np.random.default_rng(3).random((h, w)) > .99985; o = al * 2.4 + up * 1.15 + np.array(base) * (1 + .8 * np.linspace(0, 1, h)[:, None, None]) + N.gaussian_filter(st.astype(float), .8 * S + .2)[..., None] * .5
    return 1 - np.exp(-o * 1.25)
B_ = 60 / 118.69
END = [dict(x=.30, y=.25, r=.42, t0=0, kind='peony', col=RED, col2=GOLD, n=900), dict(x=.82, y=.34, r=.30, t0=B_ * 1, kind='chrys', col=ORG, col2=GOLD, n=700), dict(x=.10, y=.45, r=.22, t0=B_ * 1.5, kind='peony', col=PINK, col2=GOLD, n=420, far=.7), dict(x=.62, y=.16, r=.36, t0=B_ * 2, kind='peony', col=PINK, col2=RED, n=800), dict(x=.92, y=.52, r=.18, t0=B_ * 2.5, kind='peony', col=GOLD, n=360, far=.8), dict(x=.22, y=.36, r=.28, t0=B_ * 3, kind='chrys', col=GOLD, col2=ORG, n=600), dict(x=.78, y=.20, r=.24, t0=B_ * 3.5, kind='peony', col=RED, col2=GOLD, n=420, far=.6),
       dict(x=.50, y=.30, r=.66, t0=B_ * 4, kind='willow', col=GOLD, col2=WHT, n=1500), dict(x=.12, y=.22, r=.26, t0=B_ * 4.5, kind='peony', col=RED, col2=PINK, n=420, far=.6), dict(x=.88, y=.42, r=.24, t0=B_ * 5, kind='peony', col=RED, col2=GOLD, n=420, far=.6)]
WIN_ = [dict(x=.30, y=.42, r=.40, t0=-.12, kind='peony', col=RED, col2=GOLD, n=420), dict(x=.76, y=.36, r=.34, t0=.38, kind='chrys', col=ORG, col2=GOLD, n=380), dict(x=.45, y=.60, r=.30, t0=.75, kind='peony', col=PINK, col2=GOLD, n=300), dict(x=.70, y=.55, r=.46, t0=1.12, kind='willow', col=GOLD, col2=WHT, n=420)]
if __name__ == '__main__':
    from PIL import Image; import time; T0 = time.time(); S = [sky(END, t, 540, 960) for t in (.12, .6, 1.3, 1.9, 2.15, 2.6, 3.0)] + [np.pad(sky(WIN_, t, 540, 500), ((0, 460), (0, 0), (0, 0))) for t in (.3, 1.4)]; print(time.time() - T0); Image.fromarray((np.concatenate(S, 1) * 255).astype(np.uint8)).resize((2430, 480)).save('/tmp/fs.png')
