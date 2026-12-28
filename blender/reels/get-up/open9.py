"""GET UP! new hook, fourth build (29 Dec, Anisagi: "he just went down in a sec, it should be in slow motion, a crazy hit that actually looks deadly"). open8.py's fight, then the killing punch in slow motion.
Numbered on the reel's own clock t (picture 0 = first picture of the reel). 0-57 = open8's PLAY pictures; T0 58 is new: the boy keeps his arms up; 73 the swing brakes; HIT_T 80 the glove touches; 80-96 it sinks into the head; 96-118 the head goes, the drops hang; 118-138 he falls, limp, faster and faster; LAND_T 146 he hits the canvas at full speed; from T1 166 on = open7's picture t - 32
Real in-between poses, no stretched clip: CL(t) is the fight's clock (open7's), in fractions.
python open9.py OUT draft|full i/n [pictures]"""
import garb, open8
from open8 import *
T0, HIT_T, LAND_T, T1 = 58, 80, 146, 166; SHOWN = PLAY[:T0]; N9 = N7 - 32
_c = [(58, 78.), (66, 94.), (73, 101.), (80, 102.), (96, 102.64), (118, 105.3), (138, 109.5), (146, 114.), (166, 134.)]
def _slopes():
    """smooth monotone curve through the keys (Fritsch-Carlson): time brakes and runs again without a jerk"""
    h = [(b[0] - a[0]) for a, b in zip(_c, _c[1:])]; d = [(b[1] - a[1]) / q for a, b, q in zip(_c, _c[1:], h)]; m = [2.] + [2 * x * y / (x + y) for x, y in zip(d, d[1:])] + [1.]; m[1] = 1.4; return m
_m = _slopes()
def CL(t):
    """picture -> the fight's clock"""
    if t >= T1: return t - 32.
    if t < T0: return float(SHOWN[max(0, int(t))])
    i = max(j for j in range(len(_c) - 1) if _c[j][0] <= t); (a, p), (b, q) = _c[i], _c[i + 1]; h = b - a; u = (t - a) / h; return p * (1 + 2 * u) * (1 - u) ** 2 + h * _m[i] * u * (1 - u) ** 2 + q * u * u * (3 - 2 * u) + h * _m[i + 1] * u * u * (u - 1)
def _far():
    """the hall behind a long lens: everything back there grows with the zoom"""
    s = inspect.getsource(killshot.depth_)
    for a_, b_ in (("q = .125 * u;", "q = .125 * u * rn.uniform(.72, 1.22); jp = rn.random(); Y -= (max(0., math.sin(NOW['tc'] * (5 + 3 * jp) + 40 * jp)) * .16 * u if jp > .45 else 0.);"),
                   ("D.rounded_rectangle((X - q * 1.9, Y + q * 1.05, X + q * 1.9, Y + q * 14), q * 1.3, fill=255)", "D.ellipse((X - q * 2.3, Y + q * .8, X + q * 2.3, Y + q * 7), fill=255); D.rectangle((X - q * 2.2, Y + q * 3.4, X + q * 2.2, Y + q * 16), fill=255)"),
                   ("GaussianBlur(W * (.0022 + .0026 * abs(y - 10) / 6))", "GaussianBlur(W * NOW['zm'] * (.0065 + .004 * abs(y - 10) / 6))"), ("x += rn.uniform(.30, .50)", "x += rn.uniform(.24, .62)"), ("u = W * .92 / (y + 3);", "u = W * .92 / (y + 3) * NOW['zm'];"), ("q * W; R =", "q * W * NOW['zm']; R =")): assert s.count(a_) == 1, a_; s = s.replace(a_, b_)
    exec(s.replace('def depth_', 'def stands9'), killshot.__dict__); return killshot.stands9
stands9 = _far()
_s = hook._s      # with hook.py's fix for drops at the lens
for a_, b_ in (("dt = .003 + .014 * r.random() ** 2", "dt = (.003 + .014 * r.random() ** 2) * NOW['sm']"), ("w = W * K_ / 1080 *", "w = W * K_ / 1080 * NOW['zm'] *")): assert _s.count(a_) == 1, a_; _s = _s.replace(a_, b_)
garb.NOW = NOW; exec(_s.replace('def spray', 'def spray9'), garb.__dict__); spray9 = garb.spray9      # slow time: the drops are round pearls, not streaks
import stickfig as sf_
_p = inspect.getsource(sf_.Fig.pose); _a = "cs = 1 if sd.y >= 0 else -1;"; assert _p.count(_a) == 1; _n = {}; exec(inspect.cleandoc('x\n' + _p)[2:].replace(_a, "cs = getattr(s, 'cs_', 0) or (1 if sd.y >= 0 else -1);").replace('super()', 'super(Fig, s)'), sf_.__dict__, _n); sf_.Fig.pose = _n['pose']
_p = inspect.getsource(p4.Wound.put); _a = "fl = U.cross(F_).dot(S_) > 0"; assert _p.count(_a) == 1; _b = "F_ = (F_ - U * F_.dot(U)).normalized();"; assert _p.count(_b) == 1; _p = _p.replace(_b, _b + " F_ = F_ if getattr(s, 'fl_', None) is None else U.cross((lambda c_: c_ - U * U.dot(c_))(V((math.sin(max(yaw, -.35)), -math.cos(max(yaw, -.35)), 0)))).normalized();"); exec(inspect.cleandoc('x\n' + _p)[2:].replace(_a, "fl = U.cross(F_).dot(S_) > 0 if getattr(s, 'fl_', None) is None else s.fl_"), p4.__dict__, _n); p4.Wound.put = _n['put']
class Slow8(Open8):
    """the kit calls the arm on the camera's side "near" and swaps both arms the moment a body turns past the camera: unseen at full speed, a jump in slow motion. Here every arm stays the same arm until he lies there"""
    keep = False
    def turned(s, d):
        if not s.keep: return d
        p = {({'n': 'f', 'f': 'n'}[k[0]] + k[1:] if k[0] in 'nf' and k[1:] in ('th', 'kn', 'toe', 'sh', 'el', 'roll') else k): v for k, v in d[0].items()}; p['tw'] = -p.get('tw', 0.); return (p, *d[1:4], d[5], d[4])
class Open9:
    air = Open8.air
    gain = staticmethod(lambda t: Open7.gain(CL(t)))
    def __init__(s, c): s.o = Slow8(c); s.A = s.o.A; s.J = s.o.at(54)
    def pose(s, t): return s.at(t)
    def at(s, t):
        """t = picture. The poses of the fight at that moment + what only slow motion shows"""
        c = CL(t); s.sq = (0., V((1, 0, 0)))
        if t < T0 or t >= T1: s.o.keep = False; s.o.d.a.cs_ = 0; s.o.w.fl_ = None; return s.o.at(int(c))
        s.o.keep = c < B1; s.o.d.a.cs_ = 1 if c < B1 else 0; s.o.w.fl_ = False if t < LAND_T else None; J = s.o.at(c); q = lambda *k: K(t, *k); d, g, b = [r.fin if c < B1 else r.last for r in s.o.R]
        # ---------- dad: the glove goes in, the neck gives, then nothing in him holds any more
        def body(t):
            q = lambda *k: K(t, *k); p = dict(d[0]); p['nk'] += q((80, 0.), (95, -9.), (112, -46., 'o'), (126, -44.), (143, 0.)); p['tw'] = p.get('tw', 0.) + q((80, 0.), (96, 6.), (114, 34.), (138, 0.)); p['lean'] += q((84, 0.), (96, -4.), (118, -24.), (126, -20.), (141, 0.)); x = d[1][0] + q((94, 0.), (116, -.12), (144, 0.)); kn = q((110, 0.), (131, 1.), (145, 0.))
            for a_, v_ in (('nth', 34), ('nkn', 66), ('fth', 40), ('fkn', 96)): p[a_] = p.get(a_, 0.) + v_ * kn      # his knees give way first
            return p, (x, d[1][1]), d[2], d[3] + q((94, 0.), (112, .035), (122, 0.)) - .20 * kn
        b_ = body(t); j0 = s.o.R[0].do((*b_, *d[4:])); b_ = (*b_[:3], b_[3] + max(0., RH + .06 - min(V(j0[k]).z for k in ('nf', 'ff', 'nt', 'ft'))) * q((104, 0.), (112, 1.), (138, 1.), (146, 0.))); m = V(s.o.R[0].do((*b_, *d[4:]))['neck']); w = q((94, 0.), (116, 1.), (124, 1.), (142, 0.)); nh, fh = mix(d[4], m + V((.42, -.30, -.12 + .06 * w)), w), mix(d[5], m + V((.50, .22, -.02)), w)      # the head flies, the arms come after it: nobody holds them any more
        Jd = s.o.R[0].do((*b_, nh, fh)); H = V(Jd['head'])
        # ---------- the giant's glove: stays on the head while the head gives way, then the head is faster than the glove
        D = V((.26, -.08, .07)); si = q((80, 0.), (94, 1., 'o'), (103, 0.)); k = q((76, 0.), (81, 1.), (131, 1.), (147, 0.)); T = H + D * (1 - .26 * si)
        if t > 95: T = mix(s.stop(), s.stop() + V((-.17, -.02, -.05)), q((95, 0.), (112, 1., 'o'))) + V((.22, .24, -.30)) * q((112, 0.), (134, 1.))
        Jg = s.o.R[1].do((*g[:4], mix(g[4], T, k), g[5])) if k > 0 else J[1]
        s.sq = (.30 * si, D.normalized())
        # ---------- the boy: arms still up when it lands; they come down slowly, to his own head
        o = V((BX, BY, 0.)); up = q((58, 1.), (90, 1.), (124, 0.)); jog = .035 * abs(math.sin((c - 65) / 9 * PI)) * q((58, 1.), (84, 1.), (92, 0.)); nb, fb = mix(b[4], o + V((.30, .06, 1.86 + jog)), up), mix(b[5], o + V((-.28, .04, 1.88 + jog)), up); pb = dict(b[0]); pb['lean'] += (-5. - 0) * up * q((58, 0.), (74, 1.)); Jb = s.o.R[2].do((pb, b[1], b[2], b[3] + jog, nb, fb)); return Jd, Jg, Jb
    def stop(s):
        """where the glove is on picture 95"""
        if not hasattr(s, 'P95'): s.P95 = V((9, 9, 9)); s.P95 = V(s.at(95)[1]['nh'])
        return s.P95
    def cam(s, t):
        c = CL(t); a = s.o.cam(c)
        if t < T0 or t >= T1: return a
        # in on the head while time stands, down with him, back out before he lands
        q = lambda *k: K(t, *k); H = V(s.J[0]['head']); u = q((74, 0.), (98, 1.), (124, 1.), (149, 0.)); v = q((112, 0.), (144, 1.)); a0 = s.o.cam(min(c, KILL - .01)); lo = mix(mix(a0[0], a[0], v), (-.52, -3.95, 1.62), u); Q = mix(H, V((.10, -.6, 2.2)), .35) + V((.0, 0, -.20)); a1 = a0[1]; v = q((112, 0.), (144, 1.)); base = mix(a1, a[1], v) if c < 114 else a[1]
        tr = .030 * math.exp(-(t - HIT_T) * .22) if t >= HIT_T else 0.; return lo, mix(base, Q, u) + V((tr * math.sin(t * 1.9), 0, tr * math.cos(t * 2.3))), a[2] + (31. - a[2]) * u, a[3] + q((80, 0.), (112, -5.), (142, 0.))
    def frame(s, t):
        c = CL(t); J0 = s.at(t - 1) if t > T0 else s.at(t); J = s.at(t); v = max(.05, c - CL(t - 1)) if t > T0 else 2.; s.J = J; s.o.cd.put(J[0], J0[0], k=.8 / max(.35, min(1., v))); s.o.cg.put(J[1], J0[1]); s.o.w.put(K(c, (KILL - .5, .80), (KILL + 1, 1.))); r = c - SH; s.o.pool.hide_render = r < 63; g = K(r, (63, .12), (130, 1.15, 'o')); s.o.pool.scale = (g, g, 1); s.o.pool.location = (.0, 0, 0); s.o.rope(J[0], c)
        k, D = s.sq; h = s.o.d.a.head
        if k > 0:      # the head is pressed flat where the glove is and swells round it
            L, R_, S_ = h.matrix_world.decompose(); e = R_.inverted() @ D; h.matrix_world = Matrix.Translation(L) @ R_.to_matrix().to_4x4() @ Matrix.Diagonal([S_[i] * (1 + .30 * k - 1.30 * k * e[i] ** 2) for i in range(3)] + [1])
        lo, tg, fv, ro = s.cam(t); NOW['zm'] = math.tan(math.radians(43) / 2) / math.tan(math.radians(fv) / 2); NOW['sm'] = max(.10, min(1., v * .9)); return lo, tg, fv, ro
    def finish(s, t, p, zp):
        c = CL(t); NOW['tc'] = min(c, KILL + 4) / 30; z = np.load(zp) - 1.5; np.save(zp, z); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.18, 1.10, .40); clouds(p, zp, k=.40); stands9(p, zp)
        if KILL - 6 <= c <= KILL: trail(p, zp, [V(s.at(t - i * .4)[1]['nh']) for i in range(1, 12)], K(c, (KILL - 6, .2), (KILL - 3, 1.), (KILL - .6, .6), (KILL, 0.)))
        if t >= HIT_T: H = V(s.at(HIT_T)[0]['head']); E_ = lambda t: K(t, (80, .003), (96, .030), (118, .085), (146, .32), (178, .85)); e = E_(t); c < KILL + 32 and spray9([(H + V((-.02, -.04, .12)), (-.85, -.40, .60), 420, 7.5, .50, 0), (H + V((-.04, -.10, .06)), (-.85, -.55, .32), 230, 6.2, .45, 1), (H + V((.05, 0, .16)), (.2, -.2, 1), 200, 4.5, .60, 0)], e)(p)
        for j in range(7):      # and his head draws a bow of drops behind it
            tj = 97 + 3 * j
            if tj < t < 160: Hj = V(s.at(tj)[0]['head']); spray9([(Hj + V((.02, -.10, .0)), (-.2, -.35, .45), 34, 2.6, .60, 1), (Hj + V((.0, -.08, .10)), (-.1, -.2, .8), 40, 2.8, .60, 0)], E_(t) - E_(tj) + .004, seed=20 + j, mist=.5)(p)
        if LAND_T <= t < LAND_T + 14: F_ = V(s.at(LAND_T)[0]['head']); F_.z = RH + .04; spray9([(F_, (0, -.2, 1.), 260, 4.2, .60, 0), (F_, (-.1, -.3, .8), 90, 3.2, .60, 1)], (t - LAND_T) / 30 * .9 + .006, seed=9)(p)      # the sweat jumps off the canvas where he lands
if __name__ == '__main__':
    hook.SHOTS = dict(open=(Open9, T0, T1)); hook.END = N9; hook.main()
