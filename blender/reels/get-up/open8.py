"""GET UP! new hook, third build (28 Dec, Anisagi: the giant politely waits while dad talks, "this doesn't make any sense"). The fight never stops. Same clock as open7.py, but it starts at C0 = 14 and 14-45 is new:
14 the giant's fist is on dad's head; 23 his back slams into the ropes in front of his boy, one glove brushes the boy's head; the giant is loading already and comes; 29 dad pushes off, straight back at him, WATCH ME, SON.; 46 he is under the swing = open7
PLAY = the pictures that are shown, in this order (twice the speed where a man would otherwise stand and wait); open8_join.py
python open8.py OUT draft|full i/n [frames]"""
import open7
from open7 import *
C0, C1 = 14, 46; PLAY = [*range(14, 36), *range(36, 47, 2), *range(47, 77), *range(78, 95, 2), *range(95, N7)]
class Open8(Open7):
    def at(s, c):
        if c >= C1: return Open7.at(s, c)
        c = max(c, C0 - 1); q = lambda *k: K(c, *k); Open7.at(s, C1); d1, g1, b1 = [r.fin for r in s.R]; Open6.at(s, 22); b0 = s.R[2].last
        # ---------- dad: hit, thrown into the ropes, off them again, down under the swing
        x, y = q((14, .16), (16, .10, 'l'), (24, -.12, 'l'), (27, -.16, 'o'), (34, -.10), (46, d1[1][0])), q((14, -.66), (16, -.72, 'l'), (24, YF + .22, 'l'), (27, YF + .08, 'o'), (31, YF + .20), (46, d1[1][1])); yw = q((14, 0.), (24, .85), (29, .80), (42, 0.)); dz = q((14, .84), (24, .72), (28, .62), (34, .78), (46, d1[3] - RH))
        st1, st2 = math.sin(PI * q((16, 0.), (23, 1.))), math.sin(PI * q((31, 0.), (39, 1.)))
        p = P(lean=q((14, 4.), (17, -14., 'o'), (24, -26.), (27, -36., 'o'), (32, 8.), (39, 30.), (46, 44.)), nk=q((14, -6.), (17, -44., 'o'), (23, -30.), (26, 24., 'o'), (31, -6.), (46, -24.)), tw=q((14, 0.), (17, -34., 'o'), (26, -20.), (33, 26.), (46, -10.)), **legs((0, dz), (q((14, -.22), (24, .16), (30, .10), (40, -.26)), .10 * st1), (q((14, .20), (24, .40), (31, .34), (39, .42), (46, .34)), .05 * st1 + .12 * st2), 0., 1.))
        f_ = V((math.cos(yw), math.sin(yw), 0)); r_ = V((math.sin(yw), -math.cos(yw), 0)); J = s.R[0].do((p, (x, y), yw, RH + dz, V((x + .4, y - .3, RH + 1.1)), V((x + .4, y + .3, RH + 1.1)))); m, hd = V(J['neck']), V(J['head'])
        Jb = s.R[2].do(b0); H = V(Jb['head']); fling = m + f_ * .30 + r_ * .40 + V((0, 0, .22)); tap = H + V((.10, .05, .15)); gu = m + f_ * .34 + r_ * .17 + V((0, 0, .02))
        nh = mix(mix(m + f_ * .34 + r_ * .16, fling, q((14, 0.), (18, 1., 'o'))), tap, q((19, 0.), (25, 1.))); nh = mix(nh, gu, q((28, 0.), (35, 1.))); fh = mix(mix(m + f_ * .36 - r_ * .15, m + f_ * .16 - r_ * .50 + V((0, 0, .20)), q((14, 0.), (18, 1., 'o'))), m + f_ * .36 - r_ * .15 + V((0, 0, .06)), q((26, 0.), (34, 1.)))
        D_ = lerp_((p, (x, y), yw, RH + dz, nh, fh), d1, q((37, 0.), (46, 1.))); Jd = s.R[0].do(D_)
        # ---------- the giant: through with the blow, loads the next one while he walks in
        gx, gy = q((14, 1.20), (18, 1.10, 'o'), (27, 1.44), (42, g1[1][0] + .02), (46, g1[1][0])), q((14, -.40), (28, -.26), (46, g1[1][1])); gz = q((14, 1.0), (28, 1.08), (46, g1[3] - RH)); w1, w2 = math.sin(PI * q((20, 0.), (28, 1.))), math.sin(PI * q((30, 0.), (40, 1.)))
        ga = P(lean=q((14, 38.), (18, 48., 'o'), (28, 12.), (38, 16.), (46, 12.)), nk=q((14, -14.), (28, 2.), (46, -10.)), tw=q((14, 46.), (18, 62., 'o'), (26, -10.), (36, -48.), (42, -44.), (46, -34.)), **legs((0, gz), (q((14, .40), (20, .40), (28, .02), (30, .02), (40, .24)), .10 * w1 + .13 * w2), (q((14, -.44), (28, -.30), (46, -.28)), 0.), 0., GSC))
        J = s.R[1].do((ga, (gx, gy), PI, RH + gz, V((gx - .4, gy - .4, RH + 1.3)), V((gx - .4, gy + .4, RH + 1.3)))); n = V(J['neck']); h0 = s.hit0(); T = h0 + V((.27, -.07, .06))
        nh = mix(T, T + V((-.52, -.14, -.30)), q((14, 0.), (19, 1., 'o'))); nh = mix(nh, n + V((.0, -.58, .34)), q((21, 0.), (36, 1.))); fh = mix(n + V((.10, .52, -.36)), n + V((-.50, .26, -.20)), q((18, 0.), (30, 1.)))
        Jg = s.R[1].do(lerp_((ga, (gx, gy), PI, RH + gz, nh, fh), g1, q((36, 0.), (46, 1.))))
        # ---------- the boy: thrown back when the ropes come at him, then on his toes
        k = q((21, 0.), (26, 1., 'o'), (36, 0.)); b = ({**b0[0], 'lean': b0[0]['lean'] - 15 * k, 'nk': b0[0]['nk'] + 4 * k}, *b0[1:4], mix(b0[4], V((BX + .24, BY + .16, 1.42)), k), mix(b0[5], V((BX - .24, BY + .14, 1.42)), k)); return Jd, Jg, s.R[2].do(lerp_(b, b1, q((30, 0.), (46, 1.))))
    def hit0(s):
        """his head on the first picture: the one place both bodies agree on"""
        if not hasattr(s, 'H0'): p = P(lean=4., nk=-6., tw=0., **legs((0, .84), (-.22, 0), (.20, 0), 0., 1.)); s.H0 = V(s.R[0].do((p, (.16, -.66), 0., RH + .84, V((.5, -.9, RH + 1.1)), V((.5, -.4, RH + 1.1))))['head'])
        return s.H0
    def cam(s, c):
        a = Open7.cam(s, c)
        if c >= C1: return a
        am = .045 * math.exp(-(c - 14) * .30) + (.030 * math.exp(-(c - 24) * .30) if c >= 24 else 0.); return a[0], a[1] + V((am * math.sin(c * 2.4), 0, am * math.cos(c * 2.9))), a[2] - 2.5 * K(c, (14, 1.), (40, 0.)), a[3]
    def rope(s, J, c):
        if c >= C1: return Open7.rope(s, J, c)
        m = V(J['neck']).lerp(V(J['hip']), .35); push = K(c, (21, 0.), (27, .30, 'o'), (32, 0., 'i')); wob = .06 * math.exp(-(c - 32) * .14) * math.sin((c - 32) * 1.25) if c >= 32 else 0.
        for k, L in enumerate(s.rp):
            Q = []
            for i in range(41): x = -XR + 2 * XR * i / 40; w = max(0., 1 - abs(x - m.x) / 1.6) ** 1.4; Q.append(V((x, YF - push * w + wob * math.sin(PI * i / 40), RH + RZ[k] - .45 * push * w + .4 * wob * math.sin(PI * i / 40))))
            L.put(Q if k < 2 else [q - V((0, 0, 30)) for q in Q], .021)
    HITS = Open7.HITS[1:]      # the jab is gone, so its sweat too
    def finish(s, c, p, zp):
        Open7.finish(s, c, p, zp)
        if c < C1: H = s.hit0(); t = (c - 13) / 30 * .65; c < 34 and spray([(H + V((-.05, 0, .10)), (-.9, -.35, .55), 380, 7., .40, 0), (H + V((0, -.1, .0)), (-.5, -.7, .10), 140, 5.5, .42, 1)], t)(p)
if __name__ == '__main__':
    hook.SHOTS = dict(open=(Open8, 0, N7)); hook.END = N7; hook.main()
