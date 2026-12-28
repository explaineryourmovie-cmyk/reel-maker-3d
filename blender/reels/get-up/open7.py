"""GET UP! new hook, second build (28 Dec, Anisagi: "he didn't even try, he didn't fight"). open6.py's one shot with a real fight in front of the death.
0 dad's glove on the boy's head, WATCH ME, SON.; the giant beats his gloves together; 25-36 dad gets up and turns; his hits 41 jab, 50 ribs, 62 the big one: the giant's head flies, he staggers, the boy throws his arms up
74-86 the giant slowly turns his head back; dad steps in again; 102 = KILL the one punch, inside dad's own; 114 dad hits the canvas; from 118 on open6's frame f - 54
python open7.py OUT draft|full i/n [frames]      GU_FINAL=1 = 1080x1920"""
import open6
from open6 import *
KILL = 102; SH = KILL - HIT; N7 = N6 + SH; J1, J2, J3 = 41, 50, 62; B0 = KILL + 1; B1 = SH + 64      # B0-B1: from the blow into open6's fall
def lerp_(a, b, u):
    """a body = (angles, (x, y), yaw, z, near hand, far hand)"""
    if u <= 0: return a
    if u >= 1: return b
    return {k: a[0].get(k, 0) + (b[0].get(k, 0) - a[0].get(k, 0)) * u for k in {**a[0], **b[0]} if isinstance(a[0].get(k, b[0].get(k)), (int, float))}, tuple(p + (q - p) * u for p, q in zip(a[1], b[1])), a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, mix(a[4], b[4], u), mix(a[5], b[5], u)
class Rec:
    """notes what open6 asks a body to do, so that the new moves can start and end exactly there"""
    def __init__(s, m): s.m = m; s.real = m.pose; m.pose = s; s.last = None
    def __call__(s, p, root, yaw=0., **k): s.last = (dict(p), tuple(root)[:2], yaw, k.get('rz', 0.), V(k['nh']), V(k['fh'])); s.kw = {q: v for q, v in k.items() if q not in ('rz', 'nh', 'fh')}; return s.real(p, root, yaw, **k)
    def do(s, b, **k): s.fin = b; return s.real(b[0], b[1], b[2], rz=b[3], nh=tuple(b[4]), fh=tuple(b[5]), **{**s.kw, **k})
class Open7(Open6):
    gain = staticmethod(lambda f: Open6.gain(f - SH))
    def __init__(s, c):
        super().__init__(c); s.old = False; s.R = [Rec(s.d), Rec(s.g), Rec(s.b)]
    def turned(s, d): return d
    def six(s, f): J = Open6.at(s, f); return J, [r.last for r in s.R]
    def at(s, f):
        if f >= B1: return s.six(f - SH)[0]
        if f > J3 + 2 and not hasattr(s, 'C3'): s.at(J3 + 2)      # a machine may start anywhere
        q = lambda *k: K(f, *k); (Jo, (d0, g0, b0)) = s.six(min(f, 22)); (_, (d1, g1, b1)) = s.six(64 if f > KILL - 6 else 22); d1 = s.turned(d1); br = math.sin(f / 30 * 7)
        # ---------- the giant: waits, takes three, turns his head back, kills
        w = q((0, 1.), (20, 1.), (27, 0.)); beat = abs(math.sin((f + 1) / 7 * PI)); r1, r2, r3 = q((J1, 0.), (J1 + 3, 1., 'o'), (J1 + 8, .25)), q((J2, 0.), (J2 + 3, 1., 'o'), (J3 - 2, .35)), q((J3, 0.), (J3 + 5, 1., 'o'), (76, .9), (88, 0.))
        blow = q((KILL - 6, 0.), (KILL, 1., 'i')); aft = q((KILL, 0.), (KILL + 7, 1., 'o')); load = q((82, 0.), (94, 1.), (KILL - 6, 1.), (KILL, 0.))
        gx = q((0, 1.36), (24, 1.24), (J1, 1.20), (J1 + 5, 1.26, 'o'), (J2, 1.22), (J3 - 1, 1.29), (J3 + 2, 1.31, 'l'), (J3 + 9, 1.43, 'o'), (76, 1.45), (84, 1.42), (94, 1.33), (KILL - 5, 1.33), (KILL, 1.35, 'i'), (KILL + 8, 1.10)); gy = q((0, .02), (30, -.30), (KILL, -.42)); stp = q((J3 + 1, 0.), (J3 + 7, 1.), (J3 + 13, 0.)); s2 = q((95, 0.), (KILL, 1.)); s0 = math.sin(PI * q((6, 0.), (20, 1.)))
        gz = q((0, 1.10), (30, 1.08), (J2, 1.06), (J2 + 3, .98, 'o'), (J3, 1.0), (J3 + 5, 1.10, 'o'), (74, 1.08), (94, 1.10), (KILL, .98, 'i'), (KILL + 8, .95)) - .03 * w * beat
        ga = P(lean=q((0, 16.), (28, 26.), (J1, 33.), (J1 + 3, 22., 'o'), (J2, 30.), (J2 + 3, 46., 'o'), (J3, 37.), (J3 + 2, 32., 'l'), (J3 + 8, 0., 'o'), (75, 6.), (86, 18.), (94, 6.), (KILL, 32., 'i'), (KILL + 6, 50., 'o')) + w * 4 * (1 - beat), nk=q((0, 0.), (J1, 2.), (J1 + 3, -24., 'o'), (J2, -2.), (J2 + 3, 16., 'o'), (J3, 4.), (J3 + 2, -26., 'l'), (J3 + 6, -40., 'o'), (72, -30.), (86, 2.), (94, 6.), (KILL, -14., 'i')) + w * 9 * math.sin(f * .45), tw=q((0, 0.), (28, 10.), (J1 + 3, 4.), (J2 - 5, -34.), (J2 + 1, 40.), (J3, 0.), (J3 + 4, 34., 'o'), (80, 20.), (94, -58.), (KILL, 46., 'i'), (KILL + 6, 64., 'o')), **legs((0, gz), (q((0, .20), (J3, .22), (J3 + 7, .10), (94, .20), (KILL, .44)), .10 * s0 + .10 * math.sin(PI * s2)), (q((0, -.24), (J3, -.26), (J3 + 7, -.46), (94, -.34), (KILL, -.52)), .12 * stp), 0., GSC))
        yw = PI + q((0, .30), (30, 0.)); hy = q((J1, 0.), (J1 + 3, 22., 'o'), (J1 + 8, 4.), (J3, 0.), (J3 + 4, 72., 'o'), (75, 62.), (87, 0.))
        G = (ga, (gx, gy), yw, RH + gz, V((gx, gy, 2)), V((gx, gy, 2))); J = s.R[1].do((*G[:4], V((gx - .4, gy - .4, RH + 1.3)), V((gx - .4, gy + .4, RH + 1.3)))); n, h_, gd = V(J['neck']), V(J['hip']), V(J['head'])
        # ---------- dad: up, round, jab, ribs, the big one, breathes, steps in again
        st = q((25, 0.), (37, 1.)); x = q((25, -.04), (37, -.12), (J1, -.10), (J2, -.04), (56, -.18), (J3, -.06, 'i'), (J3 + 6, .02), (76, .0), (90, .0), (KILL, .10), (KILL + 5, -.02, 'o')); y = q((25, -.80), (38, -.62), (KILL, -.62)); sA, sB, sC = [math.sin(PI * q((a, 0.), (b, 1.))) for a, b in ((J1 - 5, J1), (56, J3), (92, KILL))]
        dz = q((25, .60), (37, .84), (J1, .80), (J2 - 3, .60), (J2, .60), (56, .60), (J3, .90, 'i'), (J3 + 6, .88), (78, .84 + .012 * br), (95, .76), (KILL, .82))
        da = P(lean=q((25, 20.), (37, 14.), (J1, 24., 'i'), (J2 - 3, 46.), (J2, 44.), (56, 42.), (J3, 26., 'i'), (J3 + 5, 20., 'o'), (78, 18.), (95, 26.), (KILL, 20.)) + 2 * br * q((66, 0.), (72, 1.), (88, 0.)), nk=q((25, -10.), (J1, -16.), (J2, -26.), (56, -34.), (J3, -20., 'i'), (78, -16.), (KILL, -14.)), tw=q((25, 0.), (36, 20.), (J1, -46., 'i'), (J2 - 4, -56.), (J2, 48., 'i'), (56, -84.), (J3 - 5, -86.), (J3, 58., 'i'), (J3 + 4, 72., 'o'), (78, -10.), (95, -70.), (KILL, -30., 'i')), **legs((0, dz), (q((25, -.10), (37, -.24), (J2, -.30), (J3, -.34), (KILL, -.30)), .05 * sB), (q((25, .16), (37, .20), (J1, .34), (J3, .40), (78, .26), (KILL, .40)), .07 * sA + .08 * sC), 0., 1.))
        J = s.R[0].do((da, (x, y), 0., RH + dz, V((x + .4, y - .3, RH + 1.1)), V((x + .4, y + .3, RH + 1.1)))); m, hd = V(J['neck']), V(J['head'])
        A = gd + V((-.235, -.06, -.02)); Bd = h_.lerp(n, .52) + V((-.25, -.20, 0)); C = gd + V((-.225, -.13, -.09)); gu, gf = m + V((.30, -.17, .06)), m + V((.36, .15, .10))      # where his fists go / his guard
        ns = lambda a, b, c_, d_: q((a, 0.), (b, 1., 'i'), (c_, 1.), (d_, 0.))
        fh = mix(mix(gf, m + V((.12, .20, .02)), q((J1 - 6, 0.), (J1 - 3, 1.), (J1 - 2, 1.), (J1, 0.))), A, ns(J1 - 3, J1, J1 + 1, J1 + 6)); fh = mix(fh, m + V((.24, .18, -.06)), q((J1 + 3, 0.), (J1 + 7, 1.), (74, 1.), (82, 0.)))
        lo_ = m + V((-.36, -.24, -.34)); big_ = m + V((-.46, -.26, -.40)); nh = mix(gu, lo_, q((J2 - 8, 0.), (J2 - 3, 1.), (J2 + 6, 1.), (J2 + 7, 1.))); nh = mix(nh, Bd, ns(J2 - 3, J2, J2 + 2, J2 + 5)); nh = mix(nh, big_, q((J2 + 3, 0.), (57, 1.))); u = q((J3 - 5, 0.), (J3, 1., 'i')); nh = mix(nh, C + V((0, -.10, -.12)) * (4 * u * (1 - u)), u)
        if f > J3 + 2: nh = mix(mix(s.C3, m + V((.52, .02, .12)), q((J3 + 2, 0.), (J3 + 6, 1.))), gu, q((J3 + 7, 0.), (78, 1.)))
        elif f == J3 + 2: s.C3 = V(C)
        nh = mix(nh, m + V((-.34, -.26, -.14)), q((88, 0.), (95, 1.))); nh = mix(nh, m + V((.40, -.24, -.24)), q((KILL - 4, 0.), (KILL, .7, 'i')))      # his fourth punch is on its way when the giant's lands
        D_ = lerp_(d0, (da, (x, y), 0., RH + dz, nh, fh), st) if f <= KILL else None
        if f > KILL:      # the blow turns him round to his boy and throws him down
            u = q((B0, 0.), (B1 - 3, 1.)); hold = (da, (x, y), 0., RH + dz, nh, fh); k = {**hold[0], 'nk': hold[0]['nk'] - 40 * q((KILL + 1, 0.), (KILL + 4, 1., 'o')), 'lean': hold[0]['lean'] - 34 * q((KILL + 1, 0.), (KILL + 6, 1., 'o'))}; v = q((KILL, 0.), (KILL + 4, 1., 'o')); hold = (k, *hold[1:4], mix(nh, m + V((-.10, -.46, -.36)), v), mix(fh, m + V((.02, .46, -.20)), v)); e = q((B0, 0.), (B0 + 8, 1.)); a = lerp_(hold, d1, u); D_ = (a[0], a[1], d1[2] * e, a[3] + .10 * math.sin(PI * u), a[4] + V((0, -.10, .0)) * math.sin(PI * u), a[5] + V((.06, 0, .10)) * math.sin(PI * u))
        Jd = s.R[0].do(D_); H = V(Jd['head'])
        # ---------- the giant's hands
        f_, s_ = V((math.cos(yw), math.sin(yw), 0)), V((0, -1, 0)); g1_, g2_ = n + V((-.36, -.36, -.46)), n + V((-.42, .32, -.40)); c_ = n + V((-.46, -.02, -.26)); dd = .12 + .26 * beat
        nh = mix(g1_, c_ + V((0, -dd, .04 * beat)), w); fh = mix(g2_, c_ + V((0, dd, .04 * beat)), w); up_ = q((J1 + 2, 0.), (J2 - 5, 1.), (J2 + 3, 1.), (J3 - 5, 0.)); sw_ = q((J2 - 5, 0.), (J2 + 1, 1., 'l')); nh = mix(nh, mix(n + V((.02, -.60, .10)), n + V((-.86, -.12, -.06)), sw_) + V((0, -.22, .02)) * math.sin(PI * sw_), up_); open_ = max(r3, .2 * r2); nh = mix(nh, n + V((-.10, -.56, -.34)), open_); fh = mix(fh, n + V((-.16, .50, -.30)), open_)
        bk = n + V((-.10, -.54, .46)); u = q((KILL - 6, 0.), (KILL, 1., 'i')); T = V((hd.x + .26, hd.y - .08, hd.z + .07)); nh = mix(nh, bk, q((82, 0.), (94, 1.))); nh = mix(nh, T + V((.10, -.30, .16)) * (4 * u * (1 - u)), u); nh = mix(nh, T + V((-.46, -.16, -.34)), q((KILL, 0.), (KILL + 6, 1., 'o')))
        G = (ga, (gx, gy), yw, RH + gz, nh, fh)
        if f > KILL + 5: a = (*g1[:2], g1[2] + 2 * PI, *g1[3:]); G = lerp_(G, a, q((KILL + 5, 0.), (B1, 1.)))
        Jg = s.R[1].do(G); s.g.scar(Jg['head'], Jg['neck'], G[2] - hy * PI / 180) if abs(hy) > .5 else None
        # ---------- the boy: looks up; leans in with every hit; arms up; they sink; hands to his head
        c1, c2 = q((24, 0.), (32, 1.)), q((J3 + 1, 0.), (J3 + 6, 1., 'o'), (80, 1.), (92, 0.)); hop = .05 * abs(math.sin((f - J3 - 3) / 9 * PI)) * q((J3 + 2, 0.), (J3 + 5, 1.), (78, 1.), (82, 0.)); jt = sum(4 * math.exp(-(f - a) * .3) for a in (J1, J2, J3) if f >= a); pb = {**b0[0], 'lean': b0[0]['lean'] + q((26, 0.), (36, 7.), (J3, 9.), (J3 + 6, -5., 'o'), (84, -2.), (94, 6.)) - jt * .5, 'nk': b0[0]['nk'] + q((26, 0.), (36, 10.), (J3 + 6, -4.), (94, 8.))}
        o = V((BX, BY, hop)); n1, f1 = o + V((.20, .30, 1.16)), o + V((-.20, .28, 1.16)); fist = V((0, .05, .16)) * sum(math.exp(-abs(f - a) * .4) for a in (J1 + 1, J2 + 1)); nb = mix(mix(b0[4], n1 + fist, c1), o + V((.30, .06, 1.86)), c2); fb = mix(mix(b0[5], f1 + fist, c1), o + V((-.28, .04, 1.88)), c2); B_ = (pb, b0[1], b0[2], b0[3] + hop, nb, fb)
        if f > KILL - 2: h = V(s.R[2].do(B_)['head']); u = q((KILL, 0.), (KILL + 6, 1., 'o')); B_ = (B_[0], *B_[1:4], mix(nb, h + V((.138, -.02, -.01)), u), mix(fb, h + V((-.138, -.02, -.01)), u)); B_ = lerp_(B_, b1, q((KILL + 5, 0.), (B1, 1.)))
        return Jd, Jg, s.R[2].do(B_)
    def cam(s, f):
        if f >= KILL - 8: a = Open6.cam(s, f - SH); return (a[0], a[1] + V((.14 * K(f, (KILL - 8, 1.), (KILL + 10, 0.)), 0, 0)), *a[2:])
        q = lambda *k: K(f, *k); w = lambda *k: vk(f, *k); a, b = Open6.cam(s, 0), Open6.cam(s, KILL - 8 - SH); am = sum(k * math.exp(-(f - t) * .32) for t, k in ((J1, .014), (J2, .018), (J3, .040)) if f >= t); u = q((62, 0.), (KILL - 8, 1.))
        lo = mix(w((0, tuple(a[0])), (30, (-1.02, -4.86, 1.73)), (J3, (-.98, -4.62, 1.70)), (KILL - 8, (-.98, -4.66, 1.70))), b[0], u ** 2); b = (b[0], b[1] + V((.14, 0, 0)), *b[2:]); tg = mix(w((0, tuple(a[1])), (30, (.56, 0, 2.17)), (J2 - 2, (.62, 0, 2.20)), (J3 - 2, (.64, 0, 2.20)), (J3 + 10, (.76, 0, 2.14)), (KILL - 8, (.72, 0, 2.16))), b[1], u ** 2); return lo, tg + V((am * math.sin(f * 2.4), 0, am * math.cos(f * 2.9))), 44. - 6.5 * q((28, 0.), (J2 - 2, 1.), (J3 - 1, 1.), (J3 + 7, 0., 'o')) + (b[2] - 44.) * u, 3.
    def rope(s, J, f): Open6.rope(s, J, f - SH) if f >= KILL + 8 else s.rope0(J, K(f, (24, 1.), (31, 0.)), .05 * math.exp(-(f - 30) * .12) * math.sin((f - 30) * 1.25) if f >= 30 else 0.)
    def rope0(s, J, a, b):
        n, h = V(J['neck']), V(J['hip'])
        for k, L in enumerate(s.rp):
            Q = []
            for i in range(41): x = -XR + 2 * XR * i / 40; m_ = n.lerp(h, .55 if k != 1 else .30); w = max(0., 1 - abs(x - m_.x) / 1.5) ** 1.5; Q.append(V((x, YF, RH + RZ[k] + (max(0., m_.z - RH + .15 - RZ[k]) * w * a if k == 1 else 0.) + b * math.sin(PI * i / 40) * (1 if k else .6))))
            L.put(Q if k < 2 else [q - V((0, 0, 30)) for q in Q], .021)
    def frame(s, f):
        J0 = s.at(f - 1); J = s.at(f); s.cd.put(J[0], J0[0]); s.cg.put(J[1], J0[1]); s.w.put(K(f, (KILL - 1, .80), (KILL + 1, 1.))); r = f - SH; s.pool.hide_render = r < 63; g = K(r, (63, .12), (130, 1.15, 'o')); s.pool.scale = (g, g, 1); s.pool.location = (.0, 0, 0); s.rope(J[0], f); s.J = J; return s.cam(f)
    HITS = ((J1, 150), (J2, 130), (J3, 420))
    def finish(s, f, p, zp):
        NOW['tc'] = min(f, KILL + 4) / 30; z = np.load(zp) - 1.5; np.save(zp, z); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.18, 1.10, .40); clouds(p, zp, k=.40); stands(p, zp)
        for c_, who, hand in ((J3, 0, 'nh'), (KILL, 1, 'nh')):
            if c_ - 6 <= f <= c_: trail(p, zp, [V(s.at(f - i * .35)[who][hand]) for i in range(1, 12)], K(f, (c_ - 6, .2), (c_ - 3, 1.)))
        for c_, n_ in s.HITS:      # sweat, and at the big one blood, off the giant
            if c_ <= f < c_ + 16: H = V(s.at(c_ + 1)[1]['head']); H = H if c_ != J2 else H + V((-.10, 0, -.55)); t = (f - c_) / 30 * .7 + .004; spray([(H + V((-.05, 0, .08)), (.8, -.35, .55), n_, 6., .40, 0)] + ([(H + V((-.08, -.08, 0)), (.6, -.5, .30), 130, 5., .42, 1)] if c_ == J3 else []), t)(p)
        if f >= KILL: H = V(s.at(KILL)[0]['head']); t = (f - KILL) / 30 * K(f, (KILL, .5), (KILL + 8, .8)) + .004; f < KILL + 32 and spray([(H + V((-.05, 0, .12)), (-.9, -.35, .55), 420, 7.5, .40, 0), (H + V((0, -.1, .0)), (-.5, -.7, .10), 170, 5.5, .42, 1), (H + V((.05, 0, .16)), (-.2, -.2, 1), 200, 4.5, .50, 0)], t)(p)
if __name__ == '__main__':
    hook.SHOTS = dict(open=(Open7, 0, N7)); hook.END = N7; hook.main()
