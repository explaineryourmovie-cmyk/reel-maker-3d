"""GET UP! new hook in motion (28 Dec): open5.py's two stills, one shot, no cuts. 182 frames, song beat 2 on the hit (48), a beat = 12 frames.
0 dad's glove rests on the boy's head, WATCH ME, SON.; the giant steps in and pulls far back (peak 36); 34 the boy sees it and points; 48 the hit, 51-60 dad goes down, face first (beat 60)
66-90 his glove crawls out to the boy, 96 it drops; 72 DAD?; 98- the boy shakes it, GET UP!; the giant turns his back and lifts his arms to the crowd; 127-170 the fire starts at the two gloves and eats through to the grown son
python open6.py OUT draft|full i/n [frames]      GU_FINAL=1 = 1080x1920"""
import inspect, hook, killshot, open5
from open5 import *
N6 = 171; HIT = 48
_d = inspect.getsource(killshot.depth_)      # its far stands were rows of bowling pins: uneven people now, some jump, all freeze when dad falls
for a_, b_ in (("q = .125 * u;", "q = .125 * u * rn.uniform(.72, 1.22); jp = rn.random(); Y -= (max(0., math.sin(NOW['tc'] * (5 + 3 * jp) + 40 * jp)) * .16 * u if jp > .45 else 0.);"),
               ("D.rounded_rectangle((X - q * 1.9, Y + q * 1.05, X + q * 1.9, Y + q * 14), q * 1.3, fill=255)", "D.ellipse((X - q * 2.3, Y + q * .8, X + q * 2.3, Y + q * 7), fill=255); D.rectangle((X - q * 2.2, Y + q * 3.4, X + q * 2.2, Y + q * 16), fill=255)"),
               ("GaussianBlur(W * (.0022 + .0026 * abs(y - 10) / 6))", "GaussianBlur(W * (.0065 + .004 * abs(y - 10) / 6))"), ("x += rn.uniform(.30, .50)", "x += rn.uniform(.24, .62)")): assert _d.count(a_) == 1, a_; _d = _d.replace(a_, b_)
exec(_d.replace('def depth_', 'def stands'), killshot.__dict__); stands = killshot.stands; killshot.NOW = NOW
F0 = -PI / 2
def mix(a, b, u): return V(a).lerp(V(b), u)
def vk(f, *k):
    """K for points: (frame, (x, y, z), ease)"""
    return V([K(f, *[(q[0], q[1][i], *q[2:]) for q in k]) for i in range(3)])
class Open6(Open):
    gain = staticmethod(lambda f: K(f, (52, 1.5), (72, 1.26)))
    def at(s, f):
        if f > 53 and not hasattr(s, 'gtop'): s.gtop = V(s.at(53)[0]['head']) + V((.135, .10, .235))      # one place for every machine, whatever picture it starts with
        q = lambda *k: K(f, *k); w = lambda *k: vk(f, *k); br = math.sin(f / 30 * 2.6)
        # ---- the boy: looks up, sees it, points; thrown back by the hit; bends over the edge to the glove, shakes it
        sh = q((97, 0.), (101, 1.), (150, 1.)) * math.sin((f - 98) * PI / 6); by = PI / 2 - q((0, 0.), (62, 0.), (74, .55))
        bl = q((0, 2.), (30, 3.), (38, -4.), (47, -8.), (51, -17., 'o'), (60, -10.), (72, 34.), (96, 38.), (100, 40.)) + 5 * sh; bnk = q((0, -26.), (30, -26.), (37, -34.), (48, -20.), (60, 10.), (74, -16.), (96, 0.), (102, -18.)) - 5 * sh
        L = dict(nth=q((60, 6.), (72, -8.)), nkn=q((60, 6.), (72, 4.)), fth=q((60, -6.), (72, -22.)), fkn=q((60, 6.), (72, 18.))); o = V((BX, BY, 0)); rest = V((.17, .16, 1.22))
        glove = s.dadhand(f); nh = w((0, tuple(o + rest)), (72, tuple(o + rest)), (78, (BX + .06, BY + .40, 1.14))); fh = w((0, tuple(o + V((-.17, .16, 1.22)))), (44, tuple(o + V((-.17, .16, 1.22)))), (49, (BX - .20, BY + .05, 1.78), 'o'), (60, (BX - .16, BY + .16, 1.50)), (74, (BX - .20, BY + .50, 1.09)))
        nh = mix(nh, (BX + .30, BY + .16, 1.80), q((32, 0.), (38, 1., 'o'), (48, 1.), (54, .3), (62, 0.))); g = q((92, 0.), (99, 1.)); nh = mix(nh, glove + V((-.075, -.03, .055)), g); fh = mix(fh, glove + V((-.10, .06, .03)), g)
        u, v = q((46, 0.), (52, 1., 'o'), (64, 1.), (74, 0.)), q((48, 0.), (53, 1., 'o'), (62, 1.), (70, 0.))      # the hit: both hands go to his own head (arms in the air read as cheering)
        if u > 0: h = V(s.b.pose(P(lean=bl, nk=bnk, **L), (BX - .15 * q((58, 0.), (74, 1.)), BY), by, rz=BZH, nh=tuple(nh), fh=tuple(fh), breath=0)['head']); fh = mix(fh, h + V((-.138, -.02, -.01)), u); nh = mix(nh, h + V((.138, -.02, -.01)), v)
        Jb = s.b.pose(P(lean=bl, nk=bnk, **L), (BX - .15 * q((58, 0.), (74, 1.)), BY), by, rz=BZH, nh=tuple(nh), fh=tuple(fh), breath=0); H = V(Jb['head'])
        # ---- dad
        d = s.dad(f, H); Jd = s.d.pose(d['P'], d['root'], d['yaw'], rz=RH + d['z'], nh=tuple(d['nh']), fh=tuple(d['fh']))
        # ---- the giant
        gl = q((0, 6.), (14, 2.), (36, -6.), (44, 26., 'i'), (48, 50.), (53, 58., 'o'), (62, 44.), (84, 4.)) + 1.6 * br * q((60, 0.), (84, 1.)); tw = q((0, -30.), (36, -62.), (48, 50., 'i'), (54, 70., 'o'), (84, 0.)); u = q((36, 0.), (48, 1., 'i')); tn = q((88, 0.), (118, 1.))
        gx, gy = q((0, 1.22), (16, 1.06), (36, 1.12), (48, .94), (62, .94), (88, .70), (118, .60), (140, .58)), q((0, .06), (16, -.12), (36, -.06), (48, -.34), (62, -.32), (88, .10), (118, .95), (140, 1.05)); hz = q((0, 1.10), (36, 1.12), (48, .98), (56, .95), (84, 1.14)); yw = -2.62 - 1.75 * tn
        st = math.sin((f - 88) / 30 * 2 * PI) * .16 * math.sin(PI * tn) if 88 < f < 118 else 0.; up = max(0, math.cos((f - 88) / 30 * 2 * PI)) * .10 * math.sin(PI * tn) if 88 < f < 118 else 0.
        lg = legs((0, hz), (q((0, .16), (12, .34), (48, .40), (84, .20)) + st, max(0., .16 * math.sin(PI * min(1, f / 12))) + up), (q((0, -.44), (48, -.60), (84, -.22)) - st, 0.), 0., GSC)
        gp = P(lean=gl, nk=q((0, 4.), (36, 6.), (48, -16.), (62, -8.), (84, 20.), (100, -4.), (122, -14.)), tw=tw * (1 - tn), **lg); J0 = s.g.pose(gp, (gx, gy), yw, rz=RH + hz, nh=(gx, gy - .5, RH + 1.4), fh=(gx, gy + .5, RH + 1.4)); n = V(J0['neck']); f_ = V((math.cos(yw), math.sin(yw), 0)); s_ = V((0, 0, 1)).cross(f_); s_ = s_ if V(J0['ns']).dot(s_) > n.dot(s_) else -s_
        dh = V(Jd['head']); top = dh + V((.135, .10, .235)); back_ = n + V((.10, -.52, .56)) + V((.012 * math.sin(f * 2.1), 0, .012 * math.sin(f * 1.7))); side = n + f_ * .22 + s_ * .52 + V((0, 0, .02 - .12 * 0))
        if f <= 36: nh = mix(n + f_ * .30 + s_ * .46 + V((0, 0, -.30)), back_, q((0, .35), (30, .97), (36, 1.)))
        elif f <= 48: nh = mix(mix(back_, n + V((-.10, -.50, .66)), u), top, u ** 1.4)
        elif f <= 53: nh = top
        else: nh = mix(s.gtop, n + f_ * .50 + s_ * .10 + V((0, 0, -.62)), q((53, 0.), (62, 1., 'o')))
        if f > 53: nh.y = max(nh.y, K(f, (53, -1.32), (57, -1.04)))      # his fist stays inside the ropes
        lo_ = n + s_ * (.52 + .02 * br) + f_ * .10 + V((0, 0, -.74)); hi = n + s_ * .50 + V((0, 0, .66 + .03 * math.sin(f * .5))); nh = mix(nh, lo_, q((66, 0.), (84, 1.))); nh = mix(nh, hi, q((98, 0.), (113, 1.)))
        fh = mix(n + f_ * .52 - s_ * .28 + V((0, 0, -.16)), n - f_ * .20 - s_ * .60 + V((0, 0, -.42)), q((40, 0.), (49, 1.))); fh = mix(fh, n - s_ * (.52 + .02 * br) + f_ * .10 + V((0, 0, -.74)), q((60, 0.), (84, 1.))); fh = mix(fh, n - s_ * .50 + V((0, 0, .66 + .03 * math.sin(f * .5 + 1))), q((101, 0.), (116, 1.)))
        Jg = s.g.pose(gp, (gx, gy), yw, rz=RH + hz, nh=tuple(nh), fh=tuple(fh)); return Jd, Jg, Jb
    def dadhand(s, f):
        """his glove after the fall: lies by his head, crawls out to the boy, trembles, drops; then the boy shakes it"""
        r = K(f, (64, 0.), (70, .25), (75, .25), (88, 1., 'o')); a = V((-.02, -1.40, RH + .085)); b = V((-.29, -1.55, RH + .24)); p = mix(a, b, r); p.z += .05 * math.sin(PI * min(1., r)) + .006 * math.sin(f * 2.3) * r; dn = K(f, (92, 0.), (96, 1., 'i')); p = mix(p, (-.17, -1.50, RH + .085), dn); p.z += .03 * max(0., math.sin((f - 96) * PI / 5)) if 96 < f < 101 else 0.
        k = K(f, (99, 0.), (103, 1.)) * (.5 + .5 * math.sin((f - 101) * PI / 6)); return p + V((-.05 * k, -.02 * k, .085 * k))
    def dad(s, f, H):
        q = lambda *k: K(f, *k); ta = 1.5 * math.sin(f * .42) * q((0, 1.), (34, 1.), (40, 0.)); hit = q((HIT, 0.), (51, 1., 'o')); c = lambda a: math.cos(a * PI / 180); jolt = 4 * q((99, 0.), (103, 1.)) * math.sin((f - 101) * PI / 6)
        nth = q((51, 6.), (66, -84.)); fth = q((51, 80.), (57, 6., 'l'), (67, -78.)); sn = q((51, -88.), (66, -92.)); sf = q((50, -4.), (55, -76.), (59, -96.)); z = max(q((51, .47), (60, .30), (68, .17)), .45 * max(c(nth), c(fth)) + .03 if f < 66 else 0.) + .02 * max(0., math.sin((f - 60) * PI / 6)) * (60 < f < 66)
        P_ = P(lean=q((0, 45.), (30, 47.), (HIT, 46.), (51, 60., 'o'), (58, 104., 'i'), (62, 90.), (66, 93.)) + .4 * ta, nk=q((0, -8.), (HIT, -6.), (51, 26., 'o'), (57, -6.), (60, 14.), (66, 8.)) + ta + .6 * jolt, nth=nth, nkn=nth - sn, fth=fth, fkn=fth - sf, ntoe=q((0, 30.), (62, 50.)), ftoe=q((0, 0.), (62, 50.)))
        u = q((51, 0.), (62, 1.)); d = dict(P=P_, root=(-.04 + .60 * u, -.80 + .20 * u), yaw=F0 - .80 * u, z=z)
        a = H + V((.030, .012, .146 + .006 * math.sin(f * .42))); fl = q((HIT + 1, 0.), (53, 1., 'o')); fall = mix(vk(f, (HIT, (-.22, -1.62, RH + .72)), (53, (-.10, -1.62, RH + .62)), (60, (-.02, -1.40, RH + .085), 'i')), s.dadhand(f), q((60, 0.), (64, 1.))); d['nh'] = mix(a, fall, fl)
        d['fh'] = vk(f, (0, (.34, -1.34, RH + .50)), (49, (.34, -1.34, RH + .50)), (54, (.50, -1.20, RH + .66), 'o'), (61, (.52, -1.40, RH + .085), 'i')); return d
    def pose(s, f): return s.at(f) if not isinstance(f, str) else Open.pose(s, f)
    def cam(s, f):
        q = lambda *k: K(f, *k); w = lambda *k: vk(f, *k); lo = w((0, (-1.02, -4.95, 1.74)), (40, (-.98, -4.66, 1.72)), (49, (-.92, -4.36, 1.66), 'i'), (62, (-.84, -4.10, 1.66), 'o'), (171, (-.62, -3.66, 1.74), 'l')); tg = w((0, (.56, 0, 2.18)), (40, (.56, 0, 2.20)), (49, (.38, 0, 2.06)), (62, (.14, -.6, 1.80), 'o'), (171, (-.02, -1.0, 1.60), 'l'))
        am = (.050 * math.exp(-(f - 48) * .28) if f >= 48 else 0.) + (.045 * math.exp(-(f - 59) * .35) if f >= 59 else 0.) + (.012 * math.exp(-(f - 96) * .4) if f >= 96 else 0.); return lo, tg + V((am * math.sin(f * 2.4), 0, am * math.cos(f * 2.9))), q((0, 44.), (40, 43.), (49, 42.), (62, 45.), (171, 41.)), 3 - 2 * q((49, 0.), (62, 1.))
    def frame(s, f):
        J0 = s.at(f - 1); J = s.at(f); s.cd.put(J[0], J0[0]); s.cg.put(J[1], J0[1]); s.w.put(K(f, (47, .80), (49, 1.))); s.pool.hide_render = f < 63; g = K(f, (63, .12), (130, 1.15, 'o')); s.pool.scale = (g, g, 1); s.pool.location = (.0, 0, 0); s.rope(J[0], f); s.J = J; return s.cam(f)
    def rope(s, J, f):
        """the ropes ride on his back; he goes down, they snap back and tremble"""
        a = K(f, (53, 1.), (58, 0.)); b = .07 * math.exp(-(f - 58) * .10) * math.sin((f - 58) * 1.25) if f >= 58 else 0.; n, h = V(J['neck']), V(J['hip'])
        for k, L in enumerate(s.rp):
            Q = []
            for i in range(41):
                x = -XR + 2 * XR * i / 40; m_ = n.lerp(h, .30 if k == 1 else .55); w = max(0., 1 - abs(x - m_.x) / 1.5) ** 1.5; z = RZ[k] + (max(0., m_.z - RH + .15 - RZ[k]) * w * a if k == 1 else 0.) + b * math.sin(PI * i / 40) * (1 if k else .6); Q.append(V((x, YF, RH + z)))
            L.put(Q if k < 2 else [q - V((0, 0, 30)) for q in Q], .021)
    def finish(s, f, p, zp):
        NOW['tc'] = min(f, HIT + 4) / 30; z = np.load(zp) - 1.5; np.save(zp, z); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.18, 1.10, .40); clouds(p, zp, k=.40); stands(p, zp)
        if 38 <= f <= HIT: trail(p, zp, [V(s.at(f - i * .35)[1]['nh']) for i in range(1, 12)], K(f, (38, .2), (44, 1.)))
        if f >= HIT: H = s.at(min(f, 50))[0]['head']; H = V(s.at(50)[0]['head']); t = (f - HIT) / 30 * K(f, (HIT, .5), (56, .8)) + .004; f < 80 and spray([(H + V((-.05, 0, .12)), (-.9, -.35, .55), 420, 7.5, .40, 0), (H + V((0, -.1, .0)), (-.5, -.7, .10), 170, 5.5, .42, 1), (H + V((.05, 0, .16)), (-.2, -.2, 1), 200, 4.5, .50, 0)], t)(p)
def trail(p, zp, Q, k):
    """pale smear along the way the fist has really come"""
    im = Image.open(p).convert('RGB'); W, H = im.size; L = Image.new('L', (W, H)); D = ImageDraw.Draw(L)
    for i in range(len(Q) - 1):
        for j in range(6): u = (i + j / 6) / (len(Q) - 1); x, y = proj(tuple(mix(Q[i], Q[i + 1], j / 6))); r = W * .060 * (1 - .6 * u); D.ellipse((x * W - r, y * H - r, x * W + r, y * H + r), fill=int(200 * (1 - u)))
    z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.asarray(L.filter(ImageFilter.GaussianBlur(W * .012)), np.float32) / 255 * (z > 4.2) * k; a = np.asarray(im, np.float32) / 255; a = 1 - (1 - a) * (1 - (m * .55)[..., None] * np.array((.80, .88, 1.))); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
if __name__ == '__main__':
    hook.SHOTS = dict(open=(Open6, 0, N6)); hook.END = N6; hook.main()
