"""firework sky that moves: sky(t) -> picture. Shells = (x, y, radius, colour, sparks, second it bursts) on a w x h picture"""
import math, numpy as np
def make(SHELL, w=360, h=640, seed=7, glow=1.):
    rng = np.random.default_rng(seed); PT = [(lambda d: d / np.linalg.norm(d, axis=1)[:, None])(rng.normal(size=(q[4], 3))) for q in SHELL]; SPD = [q[2] * rng.uniform(.8, 1.05, q[4]) for q in SHELL]; fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    def sky(t):
        a = np.zeros((h, w, 3)); sm = np.zeros((h, w, 3)); yy, xx = np.mgrid[0:h, 0:w]
        for (x0, y0, R, col, n, ts), d, sp in zip(SHELL, PT, SPD):
            u1 = (t - ts) / 1.3; col = np.array(col)
            if u1 <= 0: continue
            for u in np.linspace(max(0, u1 - .28), u1, 60):
                e = 1 - (1 - min(1, u * 1.15)) ** 3; x = x0 + d[:, 0] * sp * e; y = y0 + d[:, 1] * sp * e + R * .22 * u * u; k = (.25 + .75 * (u - u1 + .28) / .28) * max(0, 1.15 - u1); i, j = x.astype(int), y.astype(int); ok = (i >= 0) & (i < w) & (j >= 0) & (j < h); np.add.at(a, (j[ok], i[ok]), col * k * .9)
            r2 = ((xx - x0) ** 2 + (yy - y0) ** 2) / R ** 2; sm += (np.exp(-r2 * 1.5) * .22 * max(0, 1 - .5 * u1))[..., None] * col + (np.exp(-r2 * 9) * 1.0 * max(0, 1 - u1 * 6))[..., None]
        bl = lambda s: np.stack([np.fft.irfft2(np.fft.rfft2(a[..., k]) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), s=(h, w)) for k in range(3)], -1).clip(0)
        o = bl(.7) * 1.6 + bl(3) * 2 + bl(14) * 2.6 * glow + sm * glow + np.array((.012, .016, .04)); return ((1 - np.exp(-o)) ** (1 / 1.8) * 255).clip(0, 255).astype(np.uint8)
    return sky
