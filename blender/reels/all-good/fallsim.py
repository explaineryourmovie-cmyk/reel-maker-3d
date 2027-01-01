"""python3 fallsim.py: how a body really falls off a bike. A ragdoll of joints and bones (gravity, contact, wet-road friction, a little bounce, arms that try to catch him) is thrown
off the saddle; run() throws many at once with different speeds and turns, the one we picked is BEST, kept in fall.npz: joints per 1/240 s, 0 = the first picture, last = he lies still in the pose scene.py goes on from."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); N = 'hip neck head ns fs ne fe nh fh np fp nk fk nf ff'.split(); I = {k: i for i, k in enumerate(N)}; g = 9.81
W = 1 / np.array([8, 7, 5, 5, 5, 1.6, 1.6, 1.1, 1.1, 5, 5, 4, 4, 2.2, 2.2], np.float64); RAD = np.array([.15, .14, .158, .10, .10, .055, .055, .06, .06, .115, .115, .065, .065, .065, .065]); MU = np.array([.27, .27, .20, .27, .27, .25, .25, .27, .27, .27, .27, .25, .25, .32, .32])   # cloth on a wet road
D_ = lambda a, b: float(np.linalg.norm(np.array(a) - np.array(b)))
REST = dict(hip=(0, 0, 0), neck=(0, 0, .52), ns=(0, -.0805, .46), fs=(0, .0805, .46), np=(0, -.0525, 0), fp=(0, .0525, 0))   # x = to the front, y = to the far side, z = up along the spine
CORE = list(REST); BONES = [(I[a], I[b], D_(REST[a], REST[b])) for i, a in enumerate(CORE) for b in CORE[i + 1:]] + [(I[a], I[b], d) for a, b, d in (('neck', 'head', .20), ('ns', 'ne', .28), ('fs', 'fe', .28), ('ne', 'nh', .27), ('fe', 'fh', .27), ('np', 'nk', .42), ('fp', 'fk', .42), ('nk', 'nf', .39), ('fk', 'ff', .39))]
MIN = [(I[a], I[b], d) for a, b, d in (('hip', 'head', .665), ('ns', 'nh', .20), ('fs', 'fh', .20), ('np', 'nf', .27), ('fp', 'ff', .27), ('nk', 'fk', .13), ('nf', 'ff', .13), ('hip', 'nh', .26), ('hip', 'fh', .26), ('head', 'nh', .20), ('head', 'fh', .20), ('head', 'ne', .20), ('head', 'fe', .20))]
def unit(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def rot(ax, a):
    ax = unit(np.asarray(ax, float)); K = np.zeros(ax.shape[:-1] + (3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -ax[..., 2], ax[..., 1], ax[..., 2], -ax[..., 0], -ax[..., 1], ax[..., 0]; a = np.asarray(a)[..., None, None]; return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)
# leaving the saddle: hands just torn off the bars, legs still astride. Body frame: front, far side, up the spine
START = dict(REST, head=(.07, 0, .70), ne=(.20, -.16, .52), nh=(.44, -.20, .60), fe=(.21, .17, .54), fh=(.45, .24, .66), nk=(.36, -.20, -.10), nf=(.20, -.26, -.45), fk=(.30, .22, -.24), ff=(-.02, .30, -.44))
def frame(P): sd = unit(P[:, I['fs']] - P[:, I['ns']] + P[:, I['fp']] - P[:, I['np']]); up = unit(P[:, I['neck']] - P[:, I['hip']]); sd = unit(sd - up * (sd * up).sum(-1, keepdims=True)); return np.cross(sd, up), sd, up
def run(q, end, T=2.0, dt=1 / 960., it=7, keep=4):
    """q: dict of arrays, one value per try. end: the lying pose (joints), his muscles pull towards it while he slides out"""
    B = len(q['v']); f0 = np.stack([np.cos(q['dir']), np.sin(q['dir']), 0 * q['dir']], -1); s0 = np.stack([-f0[:, 1], f0[:, 0], 0 * q['dir']], -1); up = np.tile([0., 0, 1], (B, 1)); R0 = np.stack([f0, s0, up], -1); R0 = rot(up, q['yaw0']) @ rot(f0, -q['roll0']) @ rot(s0, q['pitch0']) @ R0
    P = np.stack([np.array(START[k], float) for k in N]); P = np.einsum('bij,nj->bni', R0, P); P[:, :, 2] += q['z0'][:, None]; c = P[:, [0, 1]].mean(1, keepdims=True); om = s0 * q['wp'][:, None] - f0 * q['wr'][:, None] + up * q['wy'][:, None]
    V = (f0 * q['v'][:, None] + up * q['vz'][:, None])[:, None] + np.cross(om[:, None], P - c); Q = P - V * dt; out = [P.copy()]; hit = np.full((B, 15), 9.); E = np.array([end[k] for k in N]); eh = E[I['hip']]; w_ = W[None, :, None]; vmax = np.zeros((B, 15))
    for n in range(int(T / dt)):
        t = n * dt; V = (P - Q) / dt; V[:, :, 2] -= g * dt; V *= 1 - .06 * dt; X, Y, Z = frame(P)
        air = (hit[:, [0, 1, 3, 4, 9, 10]].min(1) > t)[:, None]   # until he lands the hands go out in front of him and the knees come up a little
        for k, sg in (('n', -1), ('f', 1)):
            tg = P[:, I['neck']] + X * .34 + Y * sg * .20 + Z * .30; V[:, I[k + 'h']] += np.where(air, 70., 10.) * (tg - P[:, I[k + 'h']]) * dt * 6; tg = P[:, I[k + 'p']] + X * .20 + Y * sg * .14 - Z * .30; V[:, I[k + 'k']] += np.where(air, 26., 4.) * (tg - P[:, I[k + 'k']]) * dt * 5
        m = np.clip((t - 1.0) / .7, 0, 1) ** 2
        if m > 0:   # sliding out: he goes limp into the pose he lies in, turned to where he slides
            a = unit((P[:, I['neck']] - P[:, I['hip']]) * [1, 1, 0]); b = unit((E[I['neck']] - eh) * [1, 1, 0]); c_, s_ = (a * b).sum(-1), b[0] * a[:, 1] - b[1] * a[:, 0]; Rz = np.zeros((B, 3, 3)); Rz[:, 0, 0], Rz[:, 0, 1], Rz[:, 1, 0], Rz[:, 1, 1], Rz[:, 2, 2] = c_, -s_, s_, c_, 1
            tg = np.einsum('bij,nj->bni', Rz, (E - eh) * [1, 1, 1]) + P[:, I['hip']][:, None] * [1, 1, 0] + [0, 0, eh[2]]; V += (tg - P) * m * 90 * dt - (V - V.mean(1, keepdims=True)) * m * 6 * dt
        vz = V[:, :, 2].copy(); Q = P.copy(); P = P + V * dt; pen = np.zeros((B, 15))
        for _ in range(it):
            for i, j, d in BONES: e = P[:, j] - P[:, i]; L = np.sqrt((e * e).sum(-1, keepdims=True)) + 1e-12; k = (L - d) / L / (W[i] + W[j]); P[:, i] += e * k * W[i]; P[:, j] -= e * k * W[j]
            for i, j, d in MIN: e = P[:, j] - P[:, i]; L = np.sqrt((e * e).sum(-1, keepdims=True)) + 1e-12; k = np.minimum(0, L - d) / L / (W[i] + W[j]) * .5; P[:, i] += e * k * W[i]; P[:, j] -= e * k * W[j]
            X, Y, Z = frame(P)
            for k, sg in (('n', -1), ('f', 1)):   # knees bend back, elbows bend back, a thigh does not go behind the hip, legs do not cross
                a, b, c_ = I[k + 'p'], I[k + 'k'], I[k + 'f']; e = ((P[:, b] - (P[:, a] + P[:, c_]) / 2) * X).sum(-1, keepdims=True); c1 = np.minimum(0, e - .02) * X * .3; P[:, b] -= c1; P[:, c_] += c1
                a, b, c_ = I[k + 's'], I[k + 'e'], I[k + 'h']; e = ((P[:, b] - (P[:, a] + P[:, c_]) / 2) * X).sum(-1, keepdims=True); c1 = np.maximum(0, e + .02) * X * .3; P[:, b] -= c1; P[:, c_] += c1
                e = ((P[:, I[k + 'k']] - P[:, I[k + 'p']]) * X).sum(-1, keepdims=True); P[:, I[k + 'k']] -= np.minimum(0, e + .16) * X * .5; e = ((P[:, I[k + 'k']] - P[:, I['hip']]) * Y).sum(-1, keepdims=True) * sg; P[:, I[k + 'k']] += (np.maximum(0, .05 - e) - np.maximum(0, e - .30)) * sg * Y * .5
                e = ((P[:, I[k + 'e']] - P[:, I[k + 's']]) * X).sum(-1, keepdims=True); P[:, I[k + 'e']] -= np.minimum(0, e + .17) * X * .5
            p = np.maximum(0, RAD - P[:, :, 2]); P[:, :, 2] += p; pen += p
        on = pen > 1e-7; new = on & (hit > 8); hit[new] = t; vmax[new] = -vz[new]
        d = (P - Q)[:, :, :2]; L = np.sqrt((d * d).sum(-1)) + 1e-12; P[:, :, :2] -= d * (np.minimum(1, MU * np.minimum(pen, .012) * 1.0 / L) * on)[..., None]
        bo = on & (vz < -.9); Q[:, :, 2] = np.where(bo, P[:, :, 2] - np.minimum(.26 * -vz, 1.5) * dt, Q[:, :, 2])
        if (n + 1) % keep == 0: out.append(P.copy())
    return np.stack(out, 1), hit, vmax
# the pose scene.py goes on from (he lies on his chest, head to the right) and the throw that was picked out of about 6000
LIE = {"hip": [-0.52, -0.1, 0.155], "neck": [-0.1103, -0.4201, 0.1652], "head": [0.0473, -0.5432, 0.1686], "ns": [-0.2071, -0.4466, 0.1641], "ne": [-0.26, -0.71, 0.09], "nh": [-0.0181, -0.822, 0.06], "np": [-0.5523, -0.1414, 0.155], "nk": [-0.8827, 0.1167, 0.1296], "nf": [-1.1899, 0.3568, 0.1401], "fs": [-0.108, -0.3197, 0.1641], "fe": [0.09, -0.16, 0.09], "fh": [0.2808, -0.4719, 0.06], "fp": [-0.4877, -0.0586, 0.155], "fk": [-0.8186, 0.1999, 0.1492], "ff": [-1.1198, 0.4352, 0.2269]}
BEST = {"v": 5.12743, "dir": -0.33343, "vz": -0.52616, "z0": 0.84831, "pitch0": 0.60062, "roll0": 0.24252, "yaw0": 0.25679, "wp": 8.17136, "wr": 1.54679, "wy": 2.99078}
def aligned(P):   # turned and shifted so that the last picture is the lying pose
    E = np.array([LIE[k] for k in N]); a, b = P[-1, 1, :2] - P[-1, 0, :2], E[1, :2] - E[0, :2]; th = np.arctan2(b[1], b[0]) - np.arctan2(a[1], a[0]); c, s = np.cos(th), np.sin(th); return (P - P[-1, 0] * [1, 1, 0]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T + E[0] * [1, 1, 0]
def legs(J, sub=4):
    """The legs once more, hung on the body of the picked throw. In the first version a thigh swung up over the belly and one foot flew past the head: drawn as round tubes that looked like balloons on top of each other (person, 25 Dec).
    Now real joints: a thigh goes at most 16 degrees back, 3 to 13 out, the knee bends one way only, both legs stay together, trail behind him, fly up when he dives and slap down after the hip. Returns joints + per picture near / far: thigh, out, knee in degrees"""
    dt = 1 / (240. * sub); n = len(J); out = J.copy(); C, S = lambda a: np.cos(np.radians(a)), lambda a: np.sin(np.radians(a)); TH, SH = .42, .39; ky = lambda t, k: float(np.interp(t, [a for a, _ in k], [b for _, b in k])); log = []
    WANT = dict(n=(((0, 74), (.10, 46), (.22, 18), (.34, 2), (.46, 0), (.56, 0), (.75, 2), (1.2, 10), (1.6, 11)), ((0, 16), (.2, 7), (.5, 5), (.7, 8), (1.6, 5)), ((0, 95), (.10, 84), (.22, 58), (.34, 46), (.46, 40), (.54, 62), (.72, 26), (1.0, 30), (1.6, 12))),
                f=(((0, 51), (.10, 22), (.22, 0), (.34, -9), (.46, -10), (.56, -8), (.75, 0), (1.2, 10), (1.6, 14)), ((0, 20), (.2, 8), (.5, 6), (.7, 9), (1.6, 5)), ((0, 102), (.10, 76), (.22, 40), (.34, 26), (.46, 24), (.54, 48), (.72, 20), (1.0, 24), (1.6, 22))))   # what his muscles want: thigh, out, knee
    def thigh(X, Y, Z, sg, fl, ab): u = X * S(fl) * C(ab) + Y * sg * S(ab) - Z * C(fl) * C(ab); y = Y - u * (Y @ u); y /= np.linalg.norm(y); F = np.cross(y, -u); return u, y, F if F @ X > 0 or abs(F @ X) < .2 else -F
    st = {q: [J[0, I[q + 'k']].copy(), J[0, I[q + 'f']].copy(), (J[1, I[q + 'k']] - J[0, I[q + 'k']]) * 240, (J[1, I[q + 'f']] - J[0, I[q + 'f']]) * 240, None] for q in 'nf'}
    for m in range((n - 1) * sub + 1):
        t = m * dt; i = min(n - 1.001, m / sub); k = int(i); P = J[k] * (1 - (i - k)) + J[k + 1] * (i - k); X, Y, Z = (a[0] for a in frame(P[None])); w_ = ky(t, ((0, 26), (.30, 17), (.46, 13), (.50, 8), (.75, 8), (1.1, 12), (1.7, 24))); hi, wide = ky(t, ((0, 82), (.15, 82), (.45, 12), (1.0, 14), (1.3, 22))), ky(t, ((0, 22), (.15, 22), (.40, 12), (.50, 8), (1.0, 9), (1.4, 13))); row = []   # w_ = how tense he is. hi, wide = how far a thigh may go: after the landing it stays in line with him (a thigh that pointed at us looked like a ball stuck to his shirt)
        for q, sg in (('n', -1), ('f', 1)):
            K_, F_, vk, vf, old = st[q]; H = P[I[q + 'p']]; a, b, c = (ky(t, k_) for k_ in WANT[q]); u, y, F = thigh(X, Y, Z, sg, a, b); T = (H + u * TH, H + u * TH + (u * C(c) - F * S(c)) * SH); old = old or T; v = []
            for p, v0, k_ in ((K_, vk, 0), (F_, vf, 1)): a = w_ * w_ * (T[k_] - p) + 1.5 * w_ * ((T[k_] - old[k_]) / dt - v0); a[2] -= g * .8; v.append(v0 + a * dt)
            Kn, Fn = K_ + v[0] * dt, F_ + v[1] * dt
            for _ in range(6):
                u = unit(Kn - H); fl = np.clip(np.degrees(np.arctan2(u @ X, -(u @ Z))), -16, hi); ab = np.clip(np.degrees(np.arcsin(np.clip((u @ Y) * sg, -1, 1))), 3, wide); u, y, F = thigh(X, Y, Z, sg, fl, ab); Kn = H + u * TH
                w = unit(Fn - Kn); kn = np.degrees(np.arctan2(-(w @ F), w @ u)); kn = np.clip(kn if kn > -120 else 135, 5, 118); la = np.clip(w @ y, -.10, .10); Fn = Kn + ((u * C(kn) - F * S(kn)) * np.sqrt(1 - la * la) + y * la) * SH; Kn[2], Fn[2] = max(Kn[2], .068), max(Fn[2], .066)
            vk, vf = (Kn - K_) / dt, (Fn - F_) / dt
            for v, p, mu in ((vk, Kn, 2.2), (vf, Fn, 2.6)):
                if p[2] < .070: v[:2] *= 1 - mu * dt; v[2] = max(v[2], -.22 * v[2])
                v *= min(1, 13. / max(1e-6, np.linalg.norm(v)))
            st[q] = [Kn, Fn, vk, vf, T]; row += [fl, ab, kn]
        if m % sub == 0:
            log.append(row)
            for q in 'nf': out[m // sub, I[q + 'k']], out[m // sub, I[q + 'f']] = st[q][0], st[q][1]
    return out, np.array(log)
if __name__ == '__main__':   # the body stays the one kept in fall.npz (the throw is chaotic: BEST with rounded numbers lands 3 cm beside it); "new" throws him again
    P = aligned(run({k: np.array([v]) for k, v in BEST.items()}, LIE)[0][0]) if 'new' in sys.argv else np.load(HERE + '/fall.npz')['J'].astype(float); P = legs(P)[0]; np.savez_compressed(HERE + '/fall.npz', J=P.astype(np.float32), names=np.array(N), fps=240); print('fall.npz', P.shape)
