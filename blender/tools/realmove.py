"""Real recorded people move our stickman (31 Dec 2026, Anisagi: "the walk was kind of outdated, it felt bad"). Hand-made walk cycles never have the small things: hips that tilt, shoulders that turn against them, a knee that gives, arms that come late.
    m = Move('startjog', a=.3, b=1.9, speed=1.0)     # a..b = seconds of the recording, speed > 1 = faster
    J, yaw = m.at(u, P0=(x, y), yaw=1.2)             # u = seconds since a. Starts at P0 and goes along yaw; the standing foot is locked to the floor, so nothing slides
    J = drunk(J, yaw, lean=14, roll=5, head=18)      # bends the recorded body
    h.pose(P(), None, yaw, joints=J)                 # stickfig draws exactly these joints
turn = f(distance) adds a bend to the way. m.steps = seconds (u) at which a foot lands: put the sounds there.
Recordings: mocap.cs.cmu.edu (free for any use; created with funding from NSF EIA-0196217), from huggingface.co/datasets/codepawl/cmu-mocap-glb; tools/moves/*.npz = 18 joints at 60 a second."""
import os, math, numpy as np
from mathutils import Vector as V_
HERE = os.path.dirname(os.path.abspath(__file__)); up = np.array([0, 0, 1.])
LEN = dict(lk=.42, lf=.39, lt=.13, rk=.42, rf=.39, rt=.13, le=.28, lh=.27, re=.28, rh=.27); PAR = dict(lk='lp', lf='lk', lt='lf', rk='rp', rf='rk', rt='rf', le='ls', lh='le', re='rs', rh='re')
def smooth(x, s):
    if s <= 0: return x
    r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); y = np.concatenate([np.repeat(x[:1], r, 0), x, np.repeat(x[-1:], r, 0)]); return np.stack([np.convolve(y[:, i], k, 'valid') for i in range(y.shape[1])], 1)
class Move:
    def __init__(s, name, a=0., b=None, speed=1., turn=None, sc=1., soft=1.2, wide=.055):
        d = np.load(HERE + '/moves/%s.npz' % name); K = list(d['keys']); X = d['X'].astype(float); X = smooth(X.reshape(len(X), -1), soft).reshape(X.shape); fps = float(d['fps']); i0 = int(a * fps); i1 = len(X) if b is None else min(len(X), int(b * fps) + 1); X = X[i0:i1]; q = {k: X[:, K.index(k)] for k in K}; n = len(X); s.n, s.fps, s.speed, s.sc = n, fps, speed, sc
        go = q['hip'][-1] - q['hip'][0]; w = math.atan2(go[1], go[0]); c, z = math.cos(-w), math.sin(-w); R = np.array([[c, -z, 0], [z, c, 0], [0, 0, 1]]); q = {k: v @ R.T for k, v in q.items()}   # way = +x
        U = lambda v: v / np.maximum(np.linalg.norm(v, axis=1)[:, None], 1e-6); J = dict(hip=np.zeros((n, 3))); mp = (q['lp'] + q['rp']) / 2; ms = (q['ls'] + q['rs']) / 2; tor = U(q['neck'] - mp); J['neck'] = tor * .52; J['head'] = J['neck'] + U(q['head'] - q['neck'] + up * .02) * .2
        hx, sx = U(q['lp'] - q['rp']), U(q['ls'] - q['rs']); J['lp'], J['rp'] = hx * wide, -hx * wide; J['ls'], J['rs'] = J['neck'] - tor * .06 + sx * .10, J['neck'] - tor * .06 - sx * .10
        for k, p in PAR.items(): J[k] = J[p] + U(q[k] - q[p]) * LEN[k]
        s.J = {k: v * sc for k, v in J.items()}; hh = q['hip'][:, 2] / np.median(q['hip'][:, 2]) ; s.C = np.stack([np.minimum(q[f + 'f'][:, 2], q[f + 't'][:, 2] + .03) for f in 'lr'], 1)
        # where the hips go: the foot that carries him stays where it is; between two feet he flies on at the same speed
        lo = np.stack([np.minimum(s.J[f + 'f'][:, 2], s.J[f + 't'][:, 2]) for f in 'lr'], 1); real = np.stack([np.hypot(*np.gradient(q[f + 't'][:, :2], axis=0).T) * fps for f in 'lr'], 1); hs = np.gradient(q['hip'][:, :2], axis=0) * fps
        T = np.stack([s.J[f + 't'][:, :2] for f in 'lr'], 1); v = -np.gradient(T, axis=0) * fps; wt = np.exp(-(real / .45) ** 2); own = .25 * np.ones((n, 1)); k_ = np.median(np.linalg.norm(s.J['lk'] - s.J['lp'], axis=1)) / np.median(np.linalg.norm(q['lk'] - q['lp'], axis=1)); vel = (v * wt[..., None]).sum(1) + hs * k_ * own * .12; vel = vel / (wt.sum(1)[:, None] + own * .12); vel = smooth(vel, 1.0); s.wt = wt
        P = np.concatenate([np.zeros((1, 2)), np.cumsum((vel[1:] + vel[:-1]) / 2 / fps, 0)]); z0 = -(lo.min(1)); air_ = (q['hip'][:, 2] - np.minimum(q['lt'][:, 2], q['rt'][:, 2])); fl = np.minimum(q['lt'][:, 2], q['rt'][:, 2]); fl = np.maximum(0, fl - np.percentile(fl, 35) - .01) * k_; s.z = smooth((z0 + fl)[:, None], 1.5)[:, 0] + .058 * sc; s.P = P; s.dist = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); s.dur = (n - 1) / fps / speed; s.turn = turn
        on = wt > .5; s.steps = sorted((i / fps / speed, 'lr'[f]) for f in (0, 1) for i in range(1, n) if on[i, f] and not on[max(0, i - 6):i, f].any())
        if turn:   # bend the way: heading grows with the distance
            hd = np.array([turn(x) for x in s.dist]); dP = np.diff(P, axis=0); c, z = np.cos(hd[:-1]), np.sin(hd[:-1]); s.P = np.concatenate([np.zeros((1, 2)), np.cumsum(np.stack([dP[:, 0] * c - dP[:, 1] * z, dP[:, 0] * z + dP[:, 1] * c], 1), 0)]); s.hd = hd
        else: s.hd = np.zeros(n)
    def at(s, u, P0=(0, 0), yaw=0.):
        f = max(0., min(s.n - 1.001, u * s.fps * s.speed)); i = int(f); w = f - i; g = lambda a: a[i] * (1 - w) + a[i + 1] * w; h = float(g(s.hd)) + yaw; c, z = math.cos(h), math.sin(h); R = np.array([[c, -z, 0], [z, c, 0], [0, 0, 1]]); p = g(s.P); c, z = math.cos(yaw), math.sin(yaw); O = np.array([P0[0] + p[0] * c - p[1] * z, P0[1] + p[0] * z + p[1] * c, g(s.z)]); return {k: R @ g(v) + O for k, v in s.J.items()}, h
def rot(v, ax, a): ax = ax / np.linalg.norm(ax); return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + ax * (ax @ v) * (1 - math.cos(a))
UPPER = ('neck', 'head', 'ls', 'rs', 'le', 're', 'lh', 'rh')
def drunk(J, yaw, lean=0., roll=0., head=0.):
    """bend everything above the hips: lean forward, roll to his left (+), head down. degrees"""
    f = np.array([math.cos(yaw), math.sin(yaw), 0]); l = np.array([-f[1], f[0], 0]); J = dict(J); h = J['hip']
    for k in UPPER: J[k] = h + rot(rot(J[k] - h, l, math.radians(lean)), f, -math.radians(roll))
    J['head'] = J['neck'] + rot(J['head'] - J['neck'], l, math.radians(head)); return J
def arm(J, side, target, k=1., sc=1.):
    """the hand goes to a place in the room, the elbow follows (k 0-1 = how far)"""
    J = dict(J); a, b = .28 * sc, .27 * sc; S = J[side + 's']; T = J[side + 'h'] * (1 - k) + np.array(target, float) * k; d = T - S; L = min(np.linalg.norm(d), (a + b) * .998); u = d / max(1e-6, np.linalg.norm(d)); x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(0, a * a - x * x)); o = J[side + 'e'] - S - np.array([0, 0, .25]) * k; o = o - u * (o @ u); o /= max(1e-6, np.linalg.norm(o)); J[side + 'e'] = S + u * x + o * y; J[side + 'h'] = S + u * L; return J
def blend(A, B, k): return {q: A[q] * (1 - k) + B[q] * k for q in A}
def fig(J, yaw, sc=1.):
    """left / right -> near / far as stickfig wants them, bones back to their right length after a blend"""
    J = {k: np.array(v, float) for k, v in J.items()}
    for k, p in PAR.items(): d = J[k] - J[p]; J[k + '_'] = J[p + '_' if p + '_' in J else p] + d / max(1e-6, np.linalg.norm(d)) * LEN[k] * sc
    m = {'n': 'r', 'f': 'l'} if math.cos(yaw) >= -1e-9 else {'n': 'l', 'f': 'r'}; o = {k: V_(J[k]) for k in ('hip', 'neck', 'head')}
    for a, b in m.items(): o.update({a + 'p': V_(J[b + 'p']), a + 'k': V_(J[b + 'k_']), a + 'f': V_(J[b + 'f_']), a + 't': V_(J[b + 't_']), a + 's': V_(J[b + 's']), a + 'e': V_(J[b + 'e_']), a + 'h': V_(J[b + 'h_'])})
    return o
