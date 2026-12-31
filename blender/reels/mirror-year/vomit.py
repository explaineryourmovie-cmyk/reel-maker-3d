"""HE THROWS UP (31 Dec, Anisagi: "when he vomit, it should actually sound and look like he does, no glitch"): t = 730 + seconds, pictures 9700+ (30 a second), 2.6 s.
0 comes in, grabs the basin, the camera swings low beside him | .62 the belly pulls in, head up | .84 first heave: the stream hits the basin | 1.36 gasps | 1.56 second, shorter | 1.95 a thread, he hangs there while the camera moves back | 2.6 = exactly the first picture of the old mirror scene (inner 12.35)"""
import draft as DR
from draft import *
import low as LW, cutclock as CC
from macro import *
LEN = 78 / 30; H1, E1, H2, E2 = .84, 1.36, 1.58, 1.90
def flow(s):
    """how much comes out at second s (0..1)"""
    return float(np.interp(s, [H1 - .02, H1 + .05, H1 + .28, E1 - .02, E1 + .05], [0, 1, .9, .35, 0]) + np.interp(s, [H2 - .02, H2 + .04, H2 + .18, E2], [0, .75, .5, 0]))
def s_vomit(c, cam):
    U = DR.s_bath(c, cam); D_ = LW.SK; h, SY, SZ = D_['h'], D_['SY'], D_['SZ']; r = np.random.default_rng(3)
    key = light('AREA', (-1.7, -.5, 2.0), (0, .62, 1.15), 0, (.80, .95, .86), .5, c)
    m = vmat('vom', .16, 0., .25, 160, .8); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .7
    NT, NS = 14, 64; ST = Live('vst', c, NT * NS, grid(NS, NT), m, 77); ND = 150; u, v = np.meshgrid(np.linspace(0, np.pi, 6), np.arange(8) / 8 * 2 * np.pi, indexing='ij'); BS = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3); DR_ = Live('vdr', c, ND * 48, [tuple(k * 48 + q for q in f) for k in range(ND) for f in grid(6, 8)], m, 999); X = r.random((ND, 8))
    NR = 9; PU = Live('vpu', c, NR * 28, grid(NR, 28), m, 79); up = V((0, 0, 1))
    C1, C2 = np.array([.36, .25, .075]), np.array([.20, .16, .05])
    bend = P(lean=60, nk=38, nth=22, nkn=44, fth=-4, fkn=26); low_ = P(lean=50, nk=22, nth=24, nkn=46, fth=-2, fkn=28); wind = P(lean=43, nk=4, nth=20, nkn=36, fth=-2, fkn=20); heave = P(lean=55, nk=12, nth=30, nkn=58, fth=2, fkn=38)
    def pose_(s):
        a = e(s, .56, .80) * (1 - e(s, H1 - .05, H1 + .09)); a2 = .55 * e(s, E1, H2 - .06) * (1 - e(s, H2 - .05, H2 + .07)); b = e(s, H1 - .05, H1 + .09) * (1 - e(s, E1 - .05, E1 + .16)); b2 = .8 * e(s, H2 - .05, H2 + .07) * (1 - e(s, E2 - .04, E2 + .22))
        p = mix(bend, low_, e(s, .40, .62) * (1 - e(s, 2.0, 2.5))); p = mix(p, wind, a + a2); p = mix(p, heave, b + b2); w = flow(s); return add(p, lean=1.3 * math.sin(2 * math.pi * 11 * s) * min(1, w * 1.3), nk=1.6 * math.sin(2 * math.pi * 11 * s + 1) * min(1, w * 1.3)), a + a2 + b + b2
    def body(s):
        p, k = pose_(s); G = {'n': V((.265, SY - .06, SZ + .05)), 'f': V((-.265, SY - .06, SZ + .05))}; J = h.pose(p, (0, .06), math.pi / 2, bulk=1.12); hp, nk_ = V(J['hip']), V(J['neck']); k = e(s, .50, .72) * (1 - e(s, 2.05, 2.5))   # the near hand lets go and presses on the belly: we see the mouth and the basin
        belly = hp.lerp(nk_, .34) + V((-.13, .17, -.06)); G['f'] = G['f'].lerp(belly, k) + V((-.10, -.10, -.02)) * math.sin(math.pi * k) * (k < 1); h.pose(p, (0, .06), math.pi / 2, bulk=1.12, nh=G['n'], fh=G['f']); J = h.J; hd = V(J['head']); ax = (hd - V(J['neck'])).normalized(); f = V((0, 1, 0)); f = (f - ax * f.dot(ax)).normalized(); R_ = h.R if hasattr(h, 'R') else .13
        return hd + f * R_ * .96 - ax * R_ * .12, (f * .78 - ax * .22 - up * .22).normalized()
    MO = {}
    def mouth(s):
        q = round(s * 60)
        if q not in MO: MO[q] = body(q / 60)
        return MO[q]
    ZB = SZ - .10
    def upd(t, a):
        s = t - 730; r0 = U(710 + (s if s < .5 else mix(.5, 15.02 - CC.BATH, e(s, .5, LEN))), 0)
        L0, T0, F0 = r0['cam']
        if s >= .46:   # his own body from here on; the first half second is the recorded run
            Lh, Th, Fh = r0['cam']; src = [mouth(max(0, s - q)) for q in np.linspace(0, .42, NS)]; now = body(s)
        else: src = None
        # the stream: every ring left the mouth a little earlier than the one before
        P_, col = np.zeros((NS, NT, 3)) + [0, 0, -40], np.zeros((NS, NT, 3)) + C1; hit = None
        if src is not None and (flow(s) > 0 or flow(s - .30) > 0):
            src[0] = now; C_, W_ = [], []
            for (p0, d0), q in zip(src, np.linspace(0, .42, NS)):
                w = flow(s - q); x = np.array(p0) + np.array(d0) * (1.15 * q * (.6 + .4 * w)) + np.array([0, 0, -4.9 * q * q]); C_.append(x); W_.append(w)
            C_ = np.array(C_); W_ = np.array(W_); below = np.nonzero(C_[:, 2] < ZB)[0]; k1 = below[0] if len(below) else NS - 1
            if k1 < NS - 1: C_[k1:] = C_[k1]
            if W_[k1] > .05 and len(below): hit = C_[k1]
            on = W_ > .02; ph_ = np.arange(NT) / NT * 2 * np.pi; Tn = np.gradient(C_, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9; s1 = np.array([1., 0, 0]); s2 = np.cross(Tn, s1); s2 /= np.linalg.norm(s2, axis=1)[:, None] + 1e-9; tq = np.linspace(0, .42, NS)
            lum = .8 + .35 * np.sin((s - tq)[:, None] * 95 + 2 * np.sin(ph_)[None] + 1.3) * np.sin(ph_[None] * 2 + (s - tq)[:, None] * 41) + .22 * np.sin(ph_[None] * 3 - (s - tq)[:, None] * 63); R_ = (.038 * np.sqrt(np.clip(W_, 0, 1)) * (1 + .5 * tq / .42))[:, None] * lum
            if not on.all():   # an end that pinches off instead of a cut tube
                R_ = R_ * np.clip(W_ / .12, 0, 1)[:, None]
            P_ = C_[:, None] + (np.cos(ph_)[None, :, None] * s1 * 1.25 + np.sin(ph_)[None, :, None] * s2[:, None]) * R_[..., None]; g = .5 + .5 * np.sin((s - tq)[:, None] * 60 + ph_[None] * 2); col = C1 * g[..., None] + C2 * (1 - g[..., None])
        elif src is not None and s > E2:   # one thread of spit, longer and thinner, then it lets go
            p0 = np.array(now[0]); L = .05 + .22 * e(s, E2, 2.35); q = np.linspace(0, 1, NS); fall = 4.9 * max(0, s - 2.36) ** 2; C_ = p0 + np.stack([.006 * np.sin(q * 3 + s * 7), 0 * q, -q * L - fall], -1); R_ = (.0042 * (1 - .55 * q) + .0065 * np.exp(-((q - .95) / .05) ** 2)) * np.minimum(1, np.minimum(q, 1.001 - q) * 30); ph_ = np.arange(NT) / NT * 2 * np.pi
            if C_[0, 2] - ZB > 0: C_[:, 2] = np.maximum(C_[:, 2], ZB); P_ = C_[:, None] + np.stack([np.cos(ph_), np.sin(ph_), 0 * ph_], -1)[None] * R_[:, None, None]; col = np.zeros((NS, NT, 3)) + [.55, .50, .30]
        ST.set(P_, col)
        # drops: some fly beside the stream, some jump out of the basin where it hits
        D0, sz = np.zeros((ND, 3)) + [0, 0, -40.], .0022 + .0080 * X[:, 0] ** 2.5
        for k in range(ND):
            t0 = (H1 + .02 + (E1 - H1) * X[k, 1]) if k % 5 < 3 else (H2 + .02 + (E2 - H2) * X[k, 1]); q = s - t0
            if q <= 0 or s < .5: continue
            p0, d0 = mouth(t0); p0, d0 = np.array(p0), np.array(d0)
            if k % 2: x = p0 + (d0 * (.8 + .7 * X[k, 2]) + (X[k, 3:6] - .5) * [.9, .6, .5]) * q + np.array([0, 0, -4.9 * q * q])
            else:
                q -= .24
                if q <= 0: continue
                x = np.array([(X[k, 3] - .5) * .10, SY + .02 + (X[k, 4] - .5) * .12, ZB]) + np.array([(X[k, 5] - .5) * 1.1, (X[k, 6] - .5) * .9, .6 + 1.5 * X[k, 7]]) * q + np.array([0, 0, -4.9 * q * q])
            if x[2] > ZB - .02: D0[k] = x
        if src is not None: body(s)   # the look-ups above moved him: put him back to NOW
        DR_.set(BS[None] * sz[:, None, None] * [1, 1, 1.35] + D0[:, None], np.broadcast_to(C1 * 1.1, (ND * 48, 3)))
        # what lies in the basin rises and trembles
        lv = e(s, H1 + .22, E1 + .25) * .75 + e(s, H2 + .2, E2 + .3) * .25; rr = np.linspace(0, 1, NR)[:, None]; an = (np.arange(28) / 28 * 2 * np.pi)[None]; wob = .004 * np.sin(rr * 16 - s * 40) * min(1, flow(s - .2) + .1); R1 = .02 + .175 * lv ** .5; z = SZ - .150 + .085 * lv + wob - (.03 if lv < .01 else 0); PU.set(np.stack([rr * R1 * np.cos(an) * (1 + .07 * np.sin(3 * an)), SY + rr * R1 * np.sin(an), z + 0 * an], -1), np.zeros((NR, 28, 3)) + C1 * .8 + (C2 - C1) * .5 * np.sin(rr * 9 + 3 * an)[..., None] ** 2)
        # camera: with him through the door, swings in low beside his face, then slowly back to where the mirror scene starts
        A = (V((-1.50, .02, 1.34)), V((.02, .68, 1.16)), 36.5); k_in, k_out = e(s, .14, .80), e(s, 1.84, LEN + .02); W0 = (V(L0), V(T0), F0); q = k_in * (1 - k_out); push = .5 * e(s, H1 - .1, E2); lo, ta = W0[0].lerp(A[0], q), W0[1].lerp(A[1], q); lo = lo.lerp(ta, .10 * push * q); fov = mix(W0[2], A[2], q)
        key.data.energy = 16 * q; jolt = max(0, 1 - abs(s - H1 - .04) / .10) + .6 * max(0, 1 - abs(s - H2 - .04) / .09)
        r0.update(cam=(tuple(lo), tuple(ta), fov), roll=r0.get('roll', 0) * (s < .5) - 2.2 * q * e(s, H1 - .06, H1 + .1), shake=.45 * r0.get('shake', 0) * (s < .75) + .010 * math.sin(60 * s) * jolt); return r0
    return upd
