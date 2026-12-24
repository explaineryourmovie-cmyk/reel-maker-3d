"""The cardboard sign as a real sheet: 19 x 13 points, gravity, air (a sheet falls edge first and glides on its flat side), bending like thin card, the floor and his body.
He holds it with both hands, lets go of one side when he sees the kiss (beat 4.9), it hangs and trails behind him while he runs, on beat 8 it is knocked out of his hand.
python3 bake_sign.py  ->  sign.npz (one shape per frame, hall coordinates). Run it again after every change of hero() in moves.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
import numpy as np
from moves import *
GR = .10
W, HH, NX, NY = 1.16, 1.16 * 2 / 3, 19, 13; UR, UL, VB = .40, -.34, -HH / 2 + .035   # where his hands are on the card
STATE = []; I8 = int(tr0(8.0) * 30) - 1
def joints():
    import stick_stage
    c = bpy.data.collections.new('x'); f = Fig('hero', c, **HERO); out = []
    for i in range(-1, N0 + 3): r = rt0(i / 30); d = hero(r); out.append((lambda J: [tuple(J[k]) for k in ('nh', 'fh', 'head', 'neck', 'hip', 'nk', 'fk', 'ns', 'fs')])(f.pose(P(lean=d['lean'], nk=d['nk'], **legs3(d['hip'], d['F'], d['yaw'], 1.0, d['T'])), (d['hip'].x, d['hip'].y), d['yaw'], rz=d['hip'].z, nh=tuple(d['nh']), fh=tuple(d['fh']))))
    return np.array(out)
def bake(J, imp=(-.20, -1.75, 2.61), spin=(-3.68, 1.36, -6.39), sub=20, stiff=.08, start=None, last=N0):
    u = np.linspace(-W / 2, W / 2, NX); v = np.linspace(-HH / 2, HH / 2, NY); U, V_ = np.meshgrid(u, v); P0 = np.stack([U, U * 0, V_], -1); dx, dz = u[1] - u[0], v[1] - v[0]; dt = 1 / 30 / sub
    ju = lambda t: (lambda x: (lambda i, w: J[i] * (1 - w) + J[i + 1] * w)(int(x), x - int(x)))(t * 30 + 1)
    j0 = ju(0); nh, fh = j0[0], j0[1]; X = P0 + (nh * .46 + fh * .54) - np.array([.03, .0, VB]) + np.array([0, -.03, 0]); Q = X.copy(); out = []; i0 = 0
    if start: i0, X, Q = start[0], start[1].copy(), start[2].copy()
    w = np.ones((NY, NX)); hold = lambda uu: (np.abs(U - uu) < .07) & (np.abs(V_ - VB) < GR); hR, hL = hold(UR), hold(UL)
    def dist(a, b, L, k=1.0):
        d = b - a; l = np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9; c = d * (1 - L / l) * .5 * k; return c
    F = []; diag = math.hypot(dx, dz)
    pairs = []   # (slice a, slice b, rest length), coloured so that no point is moved twice at once
    for o in (0, 1): pairs.append((np.s_[:, o:-1:2], np.s_[:, o + 1::2], dx)); pairs.append((np.s_[o:-1:2, :], np.s_[o + 1::2, :], dz)); pairs.append((np.s_[o:-1:2, :-1], np.s_[o + 1::2, 1:], diag)); pairs.append((np.s_[o:-1:2, 1:], np.s_[o + 1::2, :-1], diag))
    for i in range(i0, last + 1):
        if i == I8 and not start: STATE[:] = [i, X.copy(), Q.copy()]
        out.append(X.copy())
        for s in range(sub):
            t = i / 30 + (s + 1) * dt; r = rt0(t); j = ju(t); vel = (X - Q) / dt
            if 0 <= r - 8.0 < dt / BEAT:   # the guard's arm hits it
                vel = vel * .2 + np.array(imp); c_ = X.reshape(-1, 3).mean(0); vel = vel + np.cross(np.array(spin), X - c_)
            gx = np.gradient(X, axis=1); gz = np.gradient(X, axis=0); n = np.cross(gx, gz); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
            gust = np.array([.25 * math.sin(t * 5.1), .3 * math.sin(t * 3.7 + 1), 0]); rel = vel - gust; vn = (rel * n).sum(-1, keepdims=True); acc = np.array([0, 0, -9.81]) - 1.35 * np.abs(vn) * vn * n - .10 * rel
            lift = np.linalg.norm(rel, axis=-1, keepdims=True); tang = rel - vn * n; acc = acc - .55 * vn * np.linalg.norm(tang, axis=-1, keepdims=True) * n   # air under a tilted card pushes it sideways: that is the flutter
            vel = vel + acc * dt; Q = X; X = X + vel * dt
            pins = []
            if r < 8.0: pins.append((hR, j[0], UR))
            if r < 4.65: pins.append((hL, j[1], UL))
            if len(pins) == 2: ex = j[0] - j[1]; ex /= np.linalg.norm(ex)
            for it in range(5):
                for a, b, L in pairs: c = dist(X[a], X[b], L); X[a] += c; X[b] -= c
                for q in (1, 2, 4):   # bending: a point wants to lie in the middle of its neighbours
                    k = stiff * (1 if q > 1 else .7)
                    for ax in (1, 0):
                        A = [slice(None)] * 2; B = [slice(None)] * 2; C = [slice(None)] * 2; A[ax] = slice(0, -2 * q); B[ax] = slice(q, -q); C[ax] = slice(2 * q, None); A, B, C = map(tuple, (A, B, C)); d = X[B] - (X[A] + X[C]) / 2; D3 = np.zeros_like(X); D3[B] -= d * .5; D3[A] += d * .25; D3[C] += d * .25; X += D3 * k * .5
                for m, h, uu in pins:
                    if len(pins) == 2: up_ = np.array([0, .10, 1.]); ey = up_ - ex * up_.dot(ex); ey /= np.linalg.norm(ey); X[m] = h + np.array([0, -.03, 0]) + (U[m] - uu)[:, None] * ex + (V_[m] - VB)[:, None] * ey
                    else:   # one hand: his fingers hold a corner, the card turns around it. The grip itself turns slowly
                        g = X[m]; X[m] = g + (h + np.array([0, -.03, 0]) - g.mean(0))
                if it % 2 == 0:
                    for p, R in ((j[2], .185), ((j[3] + j[4]) / 2, .19), (j[4], .17), (j[5], .10), (j[6], .10), (j[7], .10)):
                        if r > 8.05: break
                        d = X - p; l = np.linalg.norm(d, axis=-1, keepdims=True); X = np.where(l < R, p + d / (l + 1e-9) * R, X)
                lo = X[..., 2] < .012
                if lo.any(): X[lo, 2] = .012; fr = .5; X[lo, :2] += (Q[lo, :2] - X[lo, :2]) * fr
            vmax = 14 * dt; d = X - Q; l = np.linalg.norm(d, axis=-1, keepdims=True); X = Q + d * np.minimum(1, vmax / (l + 1e-9))
            if r > 12: Q = X - (X - Q) * .97
    return np.array(out, np.float32)
def normal(X): n = np.cross(X[-1, 6, -1] - X[-1, 6, 0], X[-1, -1, 9] - X[-1, 0, 9]); return n / np.linalg.norm(n)
if __name__ == '__main__':
    J = joints(); X = bake(J); np.savez_compressed(os.path.join(HERE, 'sign.npz'), X=X.astype(np.float32)); print('middle at the end', X[-1].reshape(-1, 3).mean(0), 'face up', normal(X)[2])
    for i in range(0, N0, 12): q = X[i]; n = np.cross(q[6, -1] - q[6, 0], q[-1, 9] - q[0, 9]); n /= np.linalg.norm(n); print(i, round(rt0(i / 30), 2), q.reshape(-1, 3).mean(0).round(2), 'front', n.round(2), 'bend', round(float(np.linalg.norm(q[6, 9] - (q[6, 0] + q[6, -1]) / 2)), 3), round(float(np.linalg.norm(q[6, 9] - (q[0, 9] + q[-1, 9]) / 2)), 3))
