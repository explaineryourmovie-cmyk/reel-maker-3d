"""ADVANCE from 22.9 s to the end, story v5. All beats are beats of the REEL: 41.35 the bows turn to the boy, 43.6 his father sees it (both charge.py shot5), 44.4 the race against the arrows, 48 everything lands, 52 their king rides up, 54 YOUR KING IS DEAD., 56 the kid cries and puts the crown on (charge.py shot6), 63 HE SAID ADVANCE!, 68 he is smashed back to the flag (69), 70 dark under the crown, 71.5 the clang, 72.8 STAY BEHIND ME, SON., 76 the cut, 78 his father turns and kneels (80), 82 pushes the crown up, 83.5 I'M FINE, SON., 86.3 the hand falls, 89.2 the crown slides down, 94.4 end = one picture before second 0.
setup(locals of s_field) gives act(t, n) -> what upd needs, and paint(p, t, o)"""
import types
from charge import *
import charge as C8
CUTS = ((44.4, 9), (52, 10), (56, 8), (66, 10), (75, 11), (78, 13)); STOP = B(94.4); FX, SX, SZ = .27, .34, .92      # (from this beat on, which light and set: number of the picture in scene.py)
def pic(t): return next((n for k, n in reversed(CUTS) if t >= B(k) - 1e-4), None)
ex = lambda s, k: math.exp(-s * k) if s >= 0 else 0.
KN = dict(nth=84, nkn=86, fth=-4, fkn=94)
def setup(q):
    N = types.SimpleNamespace(**q); king, boy, fk = N.king, N.boy, N.fk
    def hide(*o): [setattr(x, 'hide_render', True) for x in o]
    def seen(*o): [setattr(x, 'hide_render', False) for x in o]
    def forest(t, seed, n, x0, x1, y0, y1, gap=None, T0=None, T1=None, sp=13):
        """arrows in the ground. With T0, T1 they are still in the air first and come down between those two moments"""
        r = random.Random(seed)
        for i, o in enumerate(N.stuck):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); d = V((.80 + r.uniform(-.12, .12), 0, .72 + r.uniform(-.1, .1))); u = r.random(); o.hide_render = i >= n or bool(gap and gap(x, y)); s = 0 if T0 is None else max(0, T0 + (T1 - T0) * u - t); aim(o, V((x, y, -.10)) + d * sp * s, d, 1.12 + .5 * min(1, s))
    red = dict(near=6., reach=16., top=.92, warm=(196, 58, 34), cool=(84, 20, 20), embers=26, rays=.10, bloom=.12)
    blkm = bpy.data.materials.get('fightblk'); runs_ = [Limb(4, blkm, N.c, 999) for _ in range(4)]; bead = [new(ball(), blkm, N.c, 999) for _ in range(5)]; kit = [q.o for q in runs_] + bead; hide(*kit); C8.EXTRA[:] = kit; T8 = N.fight8.tools
    def kids(J, yaw, t, up, cry=1.): return T8.kidcrown(J, yaw, t, up, cry)
    def dusk(o, rd):
        """how far the white dust of the battle has turned into the red of the danger, 0 to 1"""
        o['red'] = rd; h = o['hz']; k0 = o['kw']; o['hz'] = dict(h, warm=mix((250, 226, 178), h['warm'], rd), cool=mix((228, 206, 170), h['cool'], rd), near=mix(9., h['near'], rd), reach=mix(30., h['reach'], rd)); o['kw'] = {k: mix(v, k0[k], rd) for k, v in dict(key=1.8, fr=60, kick=0).items()}
    def nine(t, o):
        """the volley is for the boy. One whistle, his father throws himself in between, and ALL of it comes down in one blow. Then only the kid: black drops on his helmet, and his father slides out of the picture"""
        hide(*N.fly); bx = -.52; HT = B(48); s0 = t - HT; J_ = ex(s0, 4.5); ov = ss(s0 / .12); cl = t >= B(49.5); sl = K(t, (B(50.3), 0), (B(51.5), 1, 'i')); tr_ = 1.3 * math.sin(t * 47) * (s0 > .3) * (1 - sl); in_ = K(t, (B(46.6), 0), (B(47.8), 1)); kn = K(t, (B(50.2), 0), (B(50.9), 1, 'i')); up = 0; fear = 1.2 * math.sin(t * 31) * (1 - up)
        Bp = mix(P(lean=-13 + fear, nk=-34, nth=22, fth=-16, nkn=12, fkn=8), P(lean=-6 + fear, nk=-20 + 14 * (1 - up), nth=8, fth=-8, nkn=3, fkn=3), in_); Bp['lean'] -= 15 * J_; Bp['nkn'] += 34 * J_; Bp['fkn'] += 30 * J_; J0 = boy.pose(Bp, (bx, .0), 0, breath=0, nh=(bx + .16, -.17, .60), fh=(bx - .215, .10, .66)); N.boyly(J0, 0, t, lift=.02 + .10 * up + .16 * (1 - in_)); HM = N.bh.matrix_world; Q3 = HM.to_3x3()
        a_ = -.34; n_ = (Q3 @ V((math.cos(a_), math.sin(a_), .25))).normalized(); f_ = (Q3 @ V((-.42, 0, .90))).normalized(); f_ = (f_ - n_ * f_.dot(n_)).normalized(); hp = HM @ V((.172 * math.cos(a_), .172 * math.sin(a_), -.004)) + n_ * .034 - f_ * .045
        x = K(t, (B(44.4), 9.2), (B(47.45), 1.15, 'l'), (B(47.92), .27, 'o')); y = 0; yaw = PI; arr = K(t, (B(47.45), 0), (B(47.85), 1)); p = mix(P(**run(2 * PI * (t - B(44.4)) / BT2 * 1.35, 31, 1.2)), P(lean=33, nk=22, nth=34, nkn=48, fth=-6, fkn=40), arr); p['nk'] += 9 * ex(t - B(46.5), 6); p['lean'] -= 16 * ex(t - B(46.5), 7); p = mix(p, P(lean=40, nk=34, **KN), kn); p['lean'] += tr_ + 34 * sl; x += .30 * sl; p['lean'] += 24 * J_ + 9 * ov * (1 - kn); p['nk'] += 30 * J_ - 6 * ov; x -= .17 * J_ + .05 * ov
        held = t > B(47.7) and sl < .22; sx = mix(1, -1, yaw / PI); J = king.pose(p, (x, y), yaw, nh=hp - f_ * .10 if held else None, fh=(x + .34 * sx, y + .26 * -sx, .98 - .30 * kn) if t > B(47.6) else None, breath=0); N.kingly(J, yaw, (mix(.95, .16, arr), .05, mix(.32, .10, arr) + .12 * J_), t); seen(N.sword); N.hold(N.sword, J['fh'], (.05, .02, -1) if t > B(47.6) else (-.8, .1, -.3)); t > B(47.6) and head_turn(king, PI + .30 * (1 - kn))
        g_ = N.grips['n']; g_.fine(False)
        if held: seen(*g_.objs); g_.lay(hp, f_, n_, J['nh'], spread=.07, thumb=-1); king.hand['n'].matrix_world = Matrix.Translation(J['nh']) @ Matrix.Scale(0, 4)
        else: hide(*g_.objs)
        if True:
            N.inback(J, 1, 5)
            for i in range(5):
                q = -s0 + .012 * i
                if s0 < 0 and i > 0: hide(N.drip[i].o); N.back5[i].hide_render = q > .34; N.back5[i].matrix_world = Matrix.Translation(V((.80, -.05, .62)) * 15 * q) @ N.back5[i].matrix_world
            bk = J['neck'].lerp(J['hip'], .35) + V((.10, -.12, 0)); o['ink'] = [(HT, bk, (.95, -.15, .55), 1.7, .6), (HT + .02, bk + V((0, 0, .15)), (.3, -.2, 1.), 1.2, .5)]
        N.beltcrown(J0, (.02, -.165, -.02), (.10, .05, .3)); N.flag.put((bx - .22, .12, .0), (bx - .30, .20, 3.9), (-1, .2, 0), t); forest(t, 3, 48, -2.6, 3.2, .5, 9., lambda x, y: abs(x + .1) < .85 and y < 1.6, B(47.72), B(48.06), sp=15.)
        o['caps'] = []
        for i, q in enumerate(runs_):   # from his chest onto the helmet, one run after the other
            u = K(t, (B(49.55 + .42 * i), 0), (B(50.5 + .42 * i), 1, 'l')); az = (-.95, -1.5, -.55, -1.25)[i]; q.o.hide_render = u <= 0 or not cl; bead[i].hide_render = q.o.hide_render; L_ = [HM @ V((.178 * math.cos(e) * math.cos(az), .178 * math.cos(e) * math.sin(az), .008 + .172 * math.sin(e))) for e in [mix(1.25, 1.25 - (1.2, .85, .95, 1.1)[i] * u, w) for w in (0, .33, .66, 1)]]; q.put(L_, .0125 - .0015 * i); bead[i].matrix_world = Matrix.Translation(L_[-1]) @ Matrix.Scale(.019, 4)
        dq = (t - B(49.5)) / BT2 / .42; fr_ = dq % 1; bead[4].hide_render = not (cl and dq < 4.2); bead[4].matrix_world = Matrix.Translation(HM.translation + V((.02, -.12, .19 + .55 * (1 - fr_ * fr_)))) @ Matrix.Diagonal((.013, .013, .024, 1))
        w0 = K(t, (B(45), 0), (B(47.7), 1)); ca, ta = ((-.36, -2.35 + .55 * K(t, (B(49.5), 0), (B(52), 1)), 1.12), (-.36 - .10 * sl, 0, 1.16 - .05 * sl)) if cl else [mix(a, b, w0) for a, b in (((1.25, -2.9, .42), (.55, -4.1, .55)), ((-.42, 0, 1.42), (.02, 0, 1.22)))]
        k_ = max(0, s0); o.update(cam=((ca[0], ca[1] + (0 if cl else .55 * ss(k_ / .5)), ca[2]), ta, (40 if cl else 46) - 9 * ex(s0, 6) * (not cl)), flip=0 <= s0 < .032, lens=HT if not cl else None, shake=.13 * ex(s0, 7) * math.cos(s0 * 90), roll=0 if cl else -3 * w0 * (s0 < 0) + 7 * ex(s0, 5) * math.cos(k_ * 14), hz=red, kw=dict(key=2.4, fr=210, kick=20), blur=dict(focus=6., blur=1.2), light=((-.28, -1.9, 1.35), 30), mb=7 if B(45.6) < t < B(47.1) or -.09 < s0 < .03 else 0)
        o['sm'] = [(.05, .76, .5, .05, 6., (120, 34, 28), .6), (.95, .72, .5, .05, 8., (130, 38, 30), .6)]
        rd = K(t, (B(44.5), 0), (B(47.3), 1)); o['red'] = rd; o['smk'] = 1
        if s0 < 0:   # the race: the arrows are behind him, over him, then all three meet
            r = random.Random(12); tf = -s0; da = V((.93, 0, .36)).normalized()
            for i, q in enumerate(N.fly[:90]): q.hide_render = False; aim(q, V((r.uniform(-1.5, 2.6), r.uniform(-.5, 5.), 0)) + da * (10.5 * tf + r.uniform(0, 1.6)), da, 1.25)
            T8.mob(t, x - 2, -1.2, y=(6., 15.), n=26, foe=17, seed=31)
            for i, (k, y_) in enumerate(((45.5, -.06), (46.5, .22))):
                xh = K(B(k), (B(44.4), 9.2), (B(47.45), 1.15, 'l')) - .62; q = t - B(k); m, h = N.men[i], N.hel[i]
                if q < 0: hh = V((xh + .30, -.14, 1.62)); T8.man(m, h, xh + .5 * q, y_, 0, P(lean=8, nk=-4, nth=38, nkn=24, fth=-32, fkn=12), nh=hh, fh=hh + V((-.05, .12, -.06))); T8.blade(i, hh, 2.0 if q < -.12 else mix(2.0, -.3, (q + .12) / .12))
                else: T8.fallen(m, h, xh, y_, 0, q, 1.2, 3.4 + i, vy=2.2)
            o['ink'] += [(B(46.5), V((K(B(46.5), (B(44.4), 9.2), (B(47.45), 1.15, 'l')) - .1, -.16, 1.25)), (.8, -.2, .7), 1.1, .5)]
            w9 = K(t, (B(46.7), 0), (B(47.7), 1)); ca, ta = mix((x - .50, -4.7, .72), (.55, -4.1, .55), w9), mix((x - .60, 0, 1.36), (.02, 0, 1.22), w9)
            o.update(cam=(ca, ta, 47), roll=2.6 * math.sin((t - B(44.4)) * 6.4), shake=.05 * sum(ex(t - B(k), 11) for k in (45.5, 46.5)) * math.cos(t * 90) + .010 * math.sin(t * 61), mb=7)
        else: T8.wind()
        dusk(o, rd)
    def foeking(t, x, step=0., rs=0., dw=0., back=0., ride=0., fy=0., up=0., pt=0.):
        """their king, turned to us from the right: step = where he is in a step (radians) while he walks, rs = sword up, dw = sword down"""
        sg = math.sin; w = min(1, abs(step)); q = mix(P(lean=3, nk=8, nth=26 * sg(step) * w, nkn=6 + 26 * max(0, math.cos(step)) * w, fth=-26 * sg(step) * w, fkn=6 + 26 * max(0, -math.cos(step)) * w), P(lean=-9, nk=26, nth=20, nkn=14, fth=-22, fkn=10), rs); q['lean'] += 34 * dw - 16 * back; q = mix(q, P(lean=2, nk=6, nth=78, nkn=72, fth=66, fkn=66), min(1, ride * 1.5)); yf = mix(.05, .95, ride) + fy; rz = None if ride <= 0 else mix(1.02, 2.02, ride) + .35 * math.sin(PI * ride) * (ride < 1) + .05 * math.sin(t * 22) * ride
        hs = V((x - .24, yf - .21, .92 + 1.0 * ride)).lerp(V((x + .06, -.10, 2.36)), rs) + V((-.55, 0, -1.05)) * dw + V((-.42, 0, .50)) * pt + V((0, fy * rs, up * rs)); F = fk.pose(q, (x, yf), PI, rz=rz, nh=tuple(hs), fh=tuple(hs + V((.06, .18, .10))) if rs > .5 else (x + .20, yf + .19, .95 + ride), breath=0); N.fcl.put(F, PI, (.42, .1, .10), t, L=1.5, sc=1.24, open_=80)
        N.hold(N.fsw, F['nh'], V((-.55, -.05, -.80)).lerp(V((.62, -.02, .78)), rs).lerp(V((-.93, -.02, .05)), max(dw, pt)).normalized()); seen(N.fsw, N.fcr); h_ = (F['head'] - F['neck']).normalized(); N.fcr.matrix_world = Matrix.Translation(F['head'] + h_ * .125) @ V((0, 0, 1)).rotation_difference(h_).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4); return F
    smoke = lambda: [(.05, .78, .5, .045, 7., (150, 40, 30), .6), (.95, .76, .5, .045, 9., (150, 44, 32), .6)]
    near_ = lambda x, w: math.exp(-(x / w) ** 2)
    REDK = dict(kw=dict(key=3., fr=330, kick=30), hz=dict(red, near=7., reach=15., warm=(232, 84, 44), cool=(110, 24, 22), embers=40, rays=.25, bloom=.2))
    def ten(t, o):
        """from the mud: the father lies there with the arrows in him, the flag beside him. Their king rides up, gets off, and stands over him, tall as a tower"""
        hide(*N.fly, N.big, N.sword); gx = K(t, (B(51.6), 8.), (B(52.9), 2.35, 'o')); of = K(t, (B(52.85), 0), (B(53.55), 1)); wk = K(t, (B(53.4), 0), (B(54), 1)); rr = near_(t - B(52.75), .13) * .5; h = T8.hrs; h.hide_render = False; h.data = T8.gal[int(t * 30) % 16 if t < B(52.6) else 3]; h.matrix_world = Matrix.Translation((mix(4.6, 2.75, K(t, (B(51.6), 0), (B(53), 1, 'o'))), 3.4, .05)) @ Matrix.Rotation(PI, 4, 'Z') @ Matrix.Scale(1.10, 4) @ Matrix.Translation((-.62, 0, .1)) @ Matrix.Rotation(-.55 * rr, 4, 'Y') @ Matrix.Translation((.62, 0, -.1))
        wk = K(t, (B(51.9), 0), (B(53.7), 1, 'o')); pt = K(t, (B(54.1), 0), (B(54.5), 1, 'o')); fl = K(t, (B(54.35), 0), (B(54.6), 1, 'o')); foeking(t, mix(2.35, .98, wk) - .10 * pt, 1. * math.sin(wk * 3 * PI) * (wk < 1), pt=pt)
        J = king.pose(P(lean=78, nk=16, nth=6, nkn=10, fth=-4, fkn=24), (.50, -.42), PI, rz=.20, nh=(-.54, -.74, .07), fh=(-.42, .02, .07), breath=0); N.kingly(J, PI, (.05, .02, -.1), t); N.kcl.put(J, PI, (.05, .02, -.05), t, L=1.05, sc=1.05, open_=98); N.inback(J, 1, 5); hide(N.sword); N.spat.put(V((0, 0, -30)), V((0, 0, -30.5)), 4, .01)
        bx = -.76; B_ = boy.pose(P(lean=-7 + 2.0 * math.sin(t * 39) - 15 * fl, nk=6 - 22 * wk - 8 * fl, nth=12 + 18 * fl, nkn=12 + 14 * fl, fth=-14 - 12 * fl, fkn=10 + 14 * fl), (bx - .08 * fl, .25), 0, breath=0, nh=(bx + .12, .02, .52), fh=(bx - .16, .42, .72)); N.boyly(B_, 0, t, lift=.06 + .12 * wk); N.beltcrown(B_, (.02, -.165, .0), (.10, .05, .3)); N.flag.put((bx - .22, .46, .0), (bx - .30, .50, 3.9), (-1, .2, 0), t); forest(t, 5, 40, -3., 3.6, .9, 10., lambda x, y: abs(x) < 1.6 and y < 1.5)
        u = K(t, (B(52), 0), (B(56), 1, 'l')); o['caps'] = pop('"YOUR KING', (.5, .075), 1.9, t, B(54), B(56)) + pop('IS DEAD."', (.5, .135), 2.2, t, B(54.5), B(56))
        o.update(REDK, cam=((-.72 + .20 * u, -5.0 + .75 * u, .30), (.09, 0, 1.25 - .02 * u), 52), roll=-3 + 5 * u, shake=sum(.030 * ex(t - B(k), 12) * math.cos((t - B(k)) * 80) for k in (52.75, 53.55, 54, 54.5)), blur=dict(focus=6., blur=1.), light=((-1.2, -2.8, 1.5), 26), sm=smoke())
    def smash(t, o):
        """he runs at him with everything he has, one hand on the crown. One blow"""
        ah = .40 * (1 - ss((t - B(66.8)) / (B(68.3) - B(66.8)))); hide(*N.fly, N.big, N.sword); N.show(king, False); hide(*[N.kcl.o, N.tab.o, N.fur_.o]); s = t - B(69); s = min(0., s) + max(0., s - .067); hd = 0 <= t - B(69) < .067; low_ = t >= B(70.1); nr_ = K(t, (B(68.5), 0), (B(69), 1)); w = ss(s / .05); x = mix(-1.8, 2.6, K(t, (B(66), 0), (B(69), 1, 'l'))) if s < 0 else 2.6 - 3.5 * min(1, s / .42) ** .85 - .12 * ss((s - .42) / .2); z = max(.15, .56 + 1.75 * s - 5.6 * s * s) if s >= 0 else None; ph = 2 * PI * (t - B(68)) / BT2 * 1.5
        foeking(t, mix(7.6, 3.5, K(t, (B(66), 0), (B(68.9), 1, 'l'))), 1. * math.sin((t - B(66)) * 9) * (s < -.1), K(t, (B(66), .55), (B(68.6), 1)), K(t, (B(68.7), 0), (B(69), .82, 'i'), (B(69.4), 1))) if not low_ else foeking(t, K(t, (B(70.1), .75), (B(70.85), -.12, 'o')), 1. * math.sin((t - B(70.1)) * 11) * (t < B(70.8)), K(t, (B(70.1), .55), (B(70.7), 1)), K(t, (B(71.05), 0), (B(71.5), .8, 'i')), fy=.35)
        p = P(**T8.run(ph, 26)) if s < 0 else mix(P(lean=16, nk=20, nth=40, nkn=30, fth=20, fkn=30), P(lean=-84, nk=-10, nth=70, nkn=60, fth=36, fkn=30), min(1, s / .30)); p = P(lean=46, nk=-26, nth=52, nkn=30, fth=34, fkn=14) if hd else p; J = boy.pose(p, (x, 0), 0, rz=z, breath=0); f = V((1, 0, 0)); g = J['neck'] + V((.24, .10, -.12)); top = J['head'] + V((.10, -.10, .06))
        J = boy.pose(p, (x, 0), 0, rz=z, breath=0, nh=tuple(top) if s < .04 else tuple(J['neck'] + V((.10, -.25, .10))), fh=tuple(J['neck'] + V((.30, .16, .02))) if s < .04 else tuple(g)); N.boyly(J, 0, t); kids(J, 0, t, 1 - .15 * w - .85 * K(t, (B(70.3), 0), (B(70.85), 1, 'i')), .8); q = max(0, s); cl_ = ss((s - .36) / .42); N.flag.put((-1.25, .50, .0), (-1.33, .54, 3.9), (-1, .2, 0), t); N.show(king, True); JK = king.pose(P(lean=78, nk=16, nth=6, nkn=10, fth=-4, fkn=24), (.62, 1.0), PI, rz=.20, nh=(-.42, .72, .07), fh=(-.30, 1.44, .07), breath=0); N.kingly(JK, PI, (.05, .02, -.1), t); N.kcl.put(JK, PI, (.05, .02, -.05), t, L=1.05, sc=1.05, open_=98); N.inback(JK, 1, 5); low_ and (N.show(king, False), hide(N.kcl.o, N.tab.o, N.fur_.o, *N.back5, *[d.o for d in N.drip])); hide(N.sword); T8.clash(t, B(66.5), .9); N.bpool.hide_render = False; N.bpool.matrix_world = Matrix.Translation((-.45, -.05, .05)) @ Matrix.Diagonal((.62, .30, .006, 1)); forest(t, 5, 35, -3., 3.4, 1.6, 10.); N.spat.put(V((0, 0, -30)), V((0, 0, -30.5)), 4, .01)
        o['dust'] = [(B(66.5), V((.9, 2.2, .3)), 1.5), (B(66.7), V((1.5, 3.4, .5)), 1.8), (B(69), V((2.6, -.1, .7)), 1.0), (B(69) + .42, V((-.9, .55, .05)), .55)] if not low_ else []; o.update(REDK, cam=((mix(x + .55 + ah - .30 * nr_, mix(x + .25, -.85, ss((s - .2) / .26)), w), -3.6 + .2 * w + .35 * cl_, .55 - .05 * cl_), (mix(x + .65 + ah - .38 * nr_, mix(x + .27, -.88, ss((s - .2) / .26)), w), 0, 1.05 - .22 * ss(s / .4) - .30 * cl_), 48 - 9 * ex(s, 7) + 14 * (1 - ss((t - B(66.9)) / (B(68.6) - B(66.9))))), roll=-3 + 8 * ex(s, 5) * math.cos(q * 14), shake=.12 * ex(s, 8) * math.cos(s * 92) + .06 * ex(t - B(66.5), 8) * math.cos((t - B(66.5)) * 88), blur=dict(focus=6., blur=1.), light=((x - .3, -2.6 + .7 * cl_, 1.5), 52 + 26 * cl_), sm=smoke(), mb=0)
        o['glow'] = (V((x + .25, -.30, 1.05)), ex(t - B(69), 14) * .6)
        if low_: u = K(t, (B(70.1), 0), (B(71.3), 1, 'l')); o.update(cam=((-2.35, -1.62 + .12 * u, .20), (-1.10 - .06 * u, .12, .84), 55 - 3 * u), roll=-6 + 3 * u, shake=.012 * math.sin(t * 60), light=((-2.0, -1.5, 1.0), 60), blur=dict(focus=1.8, blur=.4))
        dusk(o, K(t, (B(66), 0), (B(68.8), 1)))
    def under(t, o):
        """what he sees from the ground: the crown over his eyes, a slit of light under its rim, feet, a blade coming down. The clang. He tips his head up: a back full of arrows"""
        hide(*N.fly, N.big); HT = B(71.5); s = t - HT; N.show(boy, False); hide(N.bh, N.tie.o, N.crown); N.flag.put((-.55, 1.02, .0), (-.63, 1.06, 3.9), (-1, .2, 0), t); q = K(t, (HT + .1, 0), (B(72.6), 1)); foeking(t, mix(1.25, 3.1, q), 0, K(t, (B(70), .6), (B(70.9), 1)) * (1 - .6 * q), K(t, (B(71.2), 0), (HT, .75, 'i'), (HT + .2, .70), (B(72.4), 0)), ex(s, 5), fy=-.34, up=.26)
        sw = 1.8 * math.sin(t * 2.6) + 1.1 * math.sin(t * 13); dn = K(t, (B(72.2), 0), (B(73.2), 1)); kx = K(t, (HT - .16, -1.1), (HT - .02, .15, 'o')); p = mix(P(lean=6, nk=-12, nth=34, nkn=34, fth=-34, fkn=22), P(lean=9 + sw, nk=16, nth=16, nkn=16, fth=-18, fkn=12), dn); p['lean'] -= 10 * ex(s, 7)
        J = king.pose(p, (kx, .0), 0, breath=0, nh=V((kx + .22, -.34, 2.02)).lerp(V((kx + .20, -.44, .86)), dn), fh=V((kx + .22, .30, 2.00)).lerp(V((kx + .05, .42, .90)), dn)); N.kingly(J, 0, (-.10, .30, .05), t); N.kcl.put(J, 0, (-.10, .34, .06), t, L=.92, sc=1.0, open_=70); N.inback(J, -1, 5, 1.); seen(N.sword); N.hold(N.sword, J['nh'], V((.10, .95, .22)).lerp(V((.35, -.12, -.93)), dn), view=(1, 0, 0) if dn < .5 else (0, 1, 0))
        if t < HT - .30: N.show(king, False); hide(N.sword, *N.back5, *[d.o for d in N.drip], N.kcl.o, N.tab.o, N.fur_.o)
        forest(t, 5, 35, -1., 5., -3., 3., lambda x, y: abs(y) < .8); up = K(t, (HT - .11, .35), (HT + .03, .85, 'o'), (B(72.7), 1)); T8.melee(t, (5., 11., -4.5, 5.), 34); N.spat.put(V((0, 0, -30)), V((0, 0, -30.5)), 4, .01)
        o['caps'] = pop('"STAY BEHIND ME,', (.5, .062), 1.55, t, B(72.6), B(75)) + pop('SON."', (.5, .116), 1.55, t, B(73.5), B(75)); o['sparks'] = (V((kx + .26, -.36, 2.10)), s); o['glow'] = (V((kx + .26, -.36, 2.10)), ex(s, 7) * (s >= 0))
        o.update(REDK, cam=((-2.75 + .55 * K(t, (B(72.6), 0), (B(75.4), 1, 'l')), -.62, mix(.62, .50, up)), (.3, .02, mix(.40, 1.38, up)), 50), roll=3 * (1 - up) + 5 * ex(s, 6) * math.cos(max(0, s) * 15), shake=.07 * ex(s, 9) * math.cos(s * 90), blur=dict(focus=3.2, blur=.8), light=((-1.6, -1.9, 1.9), 34 + 40 * (1 - up)), sm=smoke(), mb=0)
    def eleven(t, o):
        """one empty beat, only the blade shines, then the cut. Everybody is black. His head flies with the crown, as our king's crown did in second 0"""
        hide(*N.fly, N.sword); o['dt'] = -10 * BT2; HT = B(66); s = t - HT; g = K(t, (B(65.6), 0), (HT, 1, 'i')); sl = 0 if s < 0 else min(s, .13) + max(0, s - .13) * .26; fall = K(t, (B(67.1), 0), (B(68.4), 1, 'i')); fx = 1.10; fy_ = PI + .80; ff = V((math.cos(fy_), math.sin(fy_), 0)); fs = V((-ff.y, ff.x, 0)); F = fk.pose(mix(P(lean=-7, nk=0, nth=16, nkn=10, fth=-18, fkn=10), P(lean=-50, nk=0, nth=60, nkn=80, fth=20, fkn=60), fall), (fx + .25 * fall, .05), fy_, rz=None if fall == 0 else mix(.86, .30, fall), nh=(fx + .50, -.16, 1.34 - .9 * fall), fh=(fx - .30, -.42, 1.16 - .8 * fall), breath=0); N.fcl.put(F, fy_, (.40, .1, .10), t, L=1.45, sc=1.24, open_=80); seen(N.fsw, N.fcr); N.hold(N.fsw, V((1.72, -.12, 1.16 - .9 * fall)), (.10, 0, -.99))
        N_ = F['neck']; tl = Matrix.Rotation(.22, 4, 'Y'); [setattr(q, 'matrix_world', Matrix.Translation(N_ + fs * .125 * k + V((0, 0, -.135))) @ Matrix.Rotation(fy_, 4, 'Z') @ Matrix.Diagonal((.125, .135, .125, 1))) for q, k in zip(N.shp, (-1, 1))]
        kx = .0; SH = V((kx + .16, -.12, 1.46)); an = kd((0, -128), (1, -8), (1.6, 40), (3, 74))(g if s < 0 else 1 + min(2, s / .10)); a_ = an * PI / 180; sd_ = V((math.cos(a_), 0, math.sin(a_)))
        if s < 0:
            hide(*N.stump); fk.neck.o.hide_render = False; h_ = (F['head'] - N_).normalized(); N.fcr.matrix_world = Matrix.Translation(F['head'] + h_ * .125) @ V((0, 0, 1)).rotation_difference(h_).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4)
        else:
            seen(*N.stump); fk.neck.o.hide_render = True; H0 = N_ + V((0, 0, .30)); v = V((-.55, -.30, 4.5)); HF = H0 + v * sl - V((0, 0, 5.4 * sl * sl)); sp_ = Matrix.Translation(HF) @ Euler((.10 + 1.2 * sl, .42 + 5.5 * sl, 0)).to_matrix().to_4x4(); N.stump[0].matrix_world = Matrix.Translation(N_ + V((0, 0, .02))) @ tl; fk.head.matrix_world = sp_ @ Matrix.Scale(.215, 4); N.fcr.matrix_world = sp_ @ Matrix.Translation((0, 0, .150)) @ Matrix.Scale(1.36, 4); N.stump[1].matrix_world = sp_ @ Matrix.Translation((0, 0, -.225)) @ Matrix.Rotation(PI, 4, 'X') @ Matrix.Scale(1.15, 4); o['ink'] = [(HT, N_ + V((0, -.10, .10)), (.35, -.1, 1.), 1.9, .5), (HT + .20, N_ + V((0, -.10, .08)), (.1, -.1, 1.), 1.1, .5)]
        ch = F['neck'].lerp(F['hip'], .36) + ff * .10; d_ = V((-.93, -.22, -.24)).normalized(); hide(N.big); up = K(t, (B(65.4), 0), (HT, 1)); J = king.pose(mix(P(lean=26, nk=-8, nth=70, nkn=74, fth=-36, fkn=30), P(lean=6, nk=-24, nth=52, nkn=46, fth=-40, fkn=10), up), (kx, 0), 0, nh=SH + sd_ * .50, fh=SH + sd_ * .38 + V((0, .1, 0)), breath=0); N.kingly(J, 0, (-.35, .08, .10), t); N.kcl.put(J, 0, (-.12, .08, .06), t, L=.80, sc=1.0, open_=98); N.inback(J, -1, 5); N.hold(N.cut, J['nh'], sd_)
        bx = -1.0; B_ = boy.pose(P(lean=2, nk=-14, nth=84, nkn=86, fth=-4, fkn=94), (bx, .0), 0, breath=0, nh=(bx + .22, -.12, .52), fh=(bx + .22, .02, .68)); N.boyly(B_, 0, t); kids(B_, 0, t, .6, 0.); hide(N.tie.o); N.flag.put((bx + .23, -.05, .0), (bx + .16, .0, 5.2), (-1, .2, 0), t); N.spat.put(V((0, 0, -30)), V((0, 0, -30.5)), 4, .01); forest(t, 5, 23, -3., 3.4, 2.6, 10.)
        if .02 < g and s < 0: o['sls'] = [SH, 1.02, 1.44, an - 44 * min(1, g * 2), an, (255, 240, 214), .5]
        if 0 <= s < .32: a0 = -46 - 60 * (s < .03); o['sls'] = [SH, 1.02, 1.44, a0, mix(-20, 40, min(1, (s + .05) / .08)), (255, 240, 214), 1 - max(0, s - .06) / .26]
        b_ = t - B(65.5); o['ltn'] = ((.40, -.02), (.27, .56), 4) if 0 <= b_ < .16 or 0 <= s < .20 else None; T8.melee(t, (-4., 5., 9., 15.), 36, 9); w = K(t, (B(65.4), 0), (HT, 1, 'i')); o.update(cam=((.60, mix(-4.95, -5.25, K(t, (HT - .1, 0), (HT + .25, 1, 'o'))) + .35 * K(t, (B(66.6), 0), (B(68.5), 1)), .50), (.62, 0, mix(1.38, 1.72, w)), 45 - 5 * ex(s, 6)), roll=-5 * w * (s < 0) + 6 * ex(s, 5) * math.cos(max(0, s) * 13), shake=.10 * ex(s, 9) * math.cos(s * 92) + .02 * ex(b_, 9) * math.cos(b_ * 80), hz=dict(red, near=8., reach=18., top=.90, warm=(210, 62, 36), cool=(96, 20, 20), rays=.12, bloom=.15), kw=dict(key=.4, fr=3, kick=0), blur=dict(focus=9e3, blur=0), light=((0, 0, 3), 0), sm=[(.5, .79, .9, .04, 8., (120, 30, 26), .6)], mb=0, flip=0 <= s < .032, lens=HT)
    kd = lambda *ks: lambda x: K(x, *ks)
    def dead(kx, ky, t, free=0., nod=0.):
        """on his feet, one hand on the planted sword. free = how high the boy lifts the other hand"""
        hs = V((kx + .50, ky - .03, .90)); fh = V((kx + .16, ky - .30, .80)).lerp(V((kx + .52, ky - .52, .98)), free); J = king.pose(P(lean=31, nk=50 + nod, nth=20, nkn=30, fth=-12, fkn=16), (kx, ky), 0, nh=fh, fh=hs + V((0, .02, 0)), breath=0); N.kingly(J, 0, (-.55, .05, .05), t); head_turn(king, 2.5); N.face.hide_render = True; N.kcl.put(J, 0, (-.22, .05, .04), t, L=1.05, sc=1.05, open_=98); seen(N.sword); N.hold(N.sword, hs, (.02, 0, -1)); N.inback(J, -1, 5); return J
    def last(t, o):
        """the lie of every father. He turns the arrows away from the kid before he goes down on his knees, pushes the crown up as he pushed the helmet up in second 2; then the hand falls, and nobody lifts the crown any more"""
        hide(*N.fly, N.big, N.tie.o); o['mirror'] = True; hx, bx = -.80, .20; tu = K(t, (B(78.1), 0), (B(79.2), 1)); HK = B(80); kn = K(t, (B(79.3), 0), (HK, 1, 'i')); s = t - HK; PU = K(t, (B(81.7), 0), (B(83.2), 1)); fall = K(t, (B(86.3), 0), (B(87), 1, 'i')); dead_ = K(t, (B(86.2), 0), (B(87.3), 1)); down = K(t, (B(90.2), 0), (B(90.8), 1, 'i')); fo = K(t, (B(87.1), 0), (B(88), 1, 'i')); hx += FX * fo; ask = K(t, (B(87.1), 0), (B(88.0), 1)); tug = ask * math.sin((t - B(89)) * 2 * PI / BT2 * 1.5) * K(t, (B(89), 0), (B(89.1), 1), (B(90), 1), (B(90.3), 0)); red_ = 1 - K(t, (B(78), 0), (B(80.2), 1)); o['red'] = red_; sob = math.sin(t * 27) * (.6 + .4 * math.sin(t * 5)); near_ = K(t, (B(86.6), 0), (B(88), 1)); bk = K(t, (B(90.3), 0), (B(93.6), 1))
        by = PI + .30; fb = V((math.cos(by), math.sin(by), 0)); Bp = P(lean=4 + .9 * sob, nk=14 - 26 * PU * (1 - down) + 1.6 * sob + 8 * down, nth=6, fth=-6, nkn=5, fkn=5); Bp['lean'] += -13 * fo + 10 * ex(t - B(88), 6) * -1 + 3 * tug; Bp['nk'] += 14 * fo; B_ = boy.pose(Bp, (bx, -.02), by, breath=0, nh=(bx - .10, -.20, .50), fh=(bx - .02, .20, .50)); gr = K(t, (B(82.9), 0), (B(83.8), 1), (B(90), 1)); fa = K(t, (B(86.3), 0), (B(87), 1, 'i')); gp = (B_['head'] + fb * .36 + V((0, -.15, .03))).lerp(V((bx - .34, -.24, .74)), fa)
        if gr > 0: B_ = boy.pose(Bp, (bx, -.02), by, breath=0, nh=tuple(V((bx - .10, -.20, .50)).lerp(gp, gr)), fh=tuple(V((bx - .02, .20, .50)).lerp(gp + V((0, .10, -.05)), gr)))      # he holds on to his father's arm, and it slips out of his hands
        if ask > 0: sh_ = V((hx + SX, -.17, SZ)); B_ = boy.pose(Bp, (bx, -.02), by, breath=0, nh=tuple(gp.lerp(sh_ + V((.03 * tug, 0, 0)), ask)), fh=tuple((gp + V((0, .10, -.05))).lerp(sh_ + V((.03 * tug, .32, 0)), ask)))      # he shakes him by the shoulders. No answer
        N.boyly(B_, by, t); rim = kids(B_, by, t, PU * (1 - down), 1. - .6 * down); a_ = .75; CM = N.crown.matrix_world; Q3 = CM.to_3x3().normalized()
        o_ = (Q3 @ V((math.cos(a_), math.sin(a_), 0))).normalized(); dv = -(Q3 @ V((0, 0, 1))).normalized(); f_ = (-o_ * .80 - dv * .42).normalized(); n_ = (dv - f_ * dv.dot(f_)).normalized(); pl = CM @ V((.150 * math.cos(a_), .150 * math.sin(a_), 0)) + o_ * .050 + dv * .040; re = K(t, (B(80.5), 0), (B(81.6), 1)); hold_ = re >= 1 and fall <= 0
        yaw = PI * (1 - tu) + .0; sway = 1.6 * math.sin(t * 2.7) * (1 - dead_); p = mix(P(lean=10 + sway, nk=18, nth=16, nkn=14, fth=-16, fkn=12), P(lean=17 + sway, nk=2, nth=44, nkn=130, fth=36, fkn=122), kn); p['lean'] += 8 * ex(s, 7); p = mix(p, P(lean=31, nk=46, nth=48, nkn=136, fth=40, fkn=128), dead_); p['lean'] += 19 * fo + 1.6 * tug + 4 * ex(t - B(88), 7) * (t > B(88)); p['nk'] += -20 * fo + 5 * tug
        rest = V((hx + .30, -.26, .52)); wr = pl - f_ * .10; hand = rest.lerp(wr, re) if fall <= 0 else wr.lerp(V((hx + .34, -.24, .16)), fall) + V((0, 0, .05 * math.exp(-max(0, t - B(87)) * 7) * abs(math.sin((t - B(87)) * 16)))) * (fall >= 1); J = king.pose(p, (hx, .17 * fo), yaw, breath=0, nh=tuple(hand) if tu > .7 else None, fh=(hx + .16 * math.cos(yaw), .30, .40) if tu > .7 else None); N.kingly(J, yaw, (-.25, .06, .05), t); N.kcl.put(J, yaw, (-.20 if tu > .5 else .2, .05, .04), t, L=1.0, sc=1.05, open_=98); N.inback(J, 1 if math.cos(yaw) < 0 else -1, 5); hide(N.sword); dead_ > 0 and head_turn(king, 1.5 * dead_)      # else the run of blood on the bowed head becomes a smile
        g_ = N.grips['n']; g_.fine(True)
        if hold_ or (0 < fall): q_ = V(J['nh']) + f_ * .10 if fall > 0 else pl; seen(*g_.objs); g_.lay(q_, f_, n_, J['nh'], spread=.07, thumb=-1); king.hand['n'].matrix_world = Matrix.Translation(J['nh']) @ Matrix.Scale(0, 4)
        else: hide(*g_.objs)
        if t > B(93.8): d_ = V((-.985, -.10, .17)).normalized(); seen(N.big); aim(N.big, CM.translation + d_ * (-.10 + 4.2 * (STOP - t)), d_, 1.3)      # the arrow of second 0 is already on its way
        N.flag.put((.62, 1.3, 0), (.66, 1.32, 3.6), (1, .1, 0), t, droop=.34); T8.flee(t, B(77.4)); o['dust'] = [(HK, V((hx + .15, -.1, .06)), 1.1)]; o['caps'] = pop('"I\'M FINE,', (.5, .080), 1.55, t, B(83.6), B(86.2)) + pop('SON."', (.5, .140), 1.55, t, B(84.7), B(86.2))
        w = K(t, (B(79.8), 0), (B(81.6), 1)); ca = mix((-.30, -5.6, .95), (-.12, -4.15 + .45 * K(t, (B(81.6), 0), (B(86), 1, 'l')), 1.02), w); ta = mix((-.30, 0, 1.12), (-.14, 0, .97), w); ca = mix(mix(ca, (-.02, -3.65, .92), near_), (-.04, -4.75, .52), bk); ta = mix(mix(ta, (-.02, 0, .90), near_), (-.04, 0, 1.04), bk)      # both of them stay in the picture to the end, then we step back and see who kneels
        warm, cool = (tuple(mix(a_, b_, red_) for a_, b_ in zip(p_, q_)) for p_, q_ in (((240, 156, 100), (210, 62, 36)), ((50, 70, 102), (96, 20, 20))))
        o.update(cam=(ca, ta, mix(41, 35, w)), roll=2 * ex(s, 6), shake=.05 * ex(s, 9) * math.cos(s * 85) + .012 * ex(t - B(87), 10) * math.cos((t - B(87)) * 80) + .02 * ex(t - B(88), 9) * math.cos((t - B(88)) * 80), hz=dict(near=mix(7., 13., bk), reach=mix(12., 34., bk), top=.92, warm=warm, cool=cool, embers=14, rays=.25, bloom=.18), kw=dict(key=mix(3.4, 5., bk), fr=mix(250, 640, bk), kick=0), blur=dict(focus=mix(mix(4.6, 3.45, near_), 5.8, bk), blur=mix(1.2, .5, bk)), light=((-.10, -2.3, 1.5), 13), sm=[])
    def act(t, n):
        o = dict(shake=0, caps=[], roll=0, slash=[], hits=[], flash=0, ink=[], cam=None, sls=None, ltn=None, visor=0, lens=None, flip=False, mb=0, light=None, dust=[], dt=0, hz=red, sm=[]); hide(*kit); T8.hidekid()
        if n == 11: eleven(t - 10 * BT2, o)
        else: next(f for k, f in ((78, last), (71.3, under), (66, smash), (52, ten), (0, nine)) if t >= B(k) - 1e-4)(t, o)
        return o
    def paint(p, t, o):
        t += o['dt']
        for h, P_, sz in o['dust']:
            if t >= h: [H.dust(p, V(P_) + V((i * .30, 0, 0)), t - h, sz, (i * .8, 0, 1), (.42, .26, .22), T=.8, seed=i + 5) for i in (-2, -1, 0, 1, 2)]
        for h, P_, d, w, m in o['ink']: H.ink(p, P_, t - h, d, w, seed=int(h * 10) % 97, z=o.get('z'), m_=m)
        if o['lens']: H.inklens(p, (t - o['lens'] - .03) / .5, seed=9)
        if o.get('sparks') and o['sparks'][1] >= 0: sparks(p, *o['sparks'])
        if o.get('glow') and o['glow'][1] > .03 and t >= B(69): glow(p, *o['glow'])
        if o['flip']: H.flip(p)
        if o.get('mirror'): afterglow(p, o.get('z'), 1 - o.get('red', 0))
        rain(p, t, wet(t) * (0 if o['flip'] else 1)); a_ = 1 - wet(t)
        if t >= B(52) and not o['ltn'] and a_ > .3: ashfall(p, t, (a_ - .3) / .7)
        if o['visor'] > 0: visor(p, o['visor'], o.get('gold'))
        if o.get('mirror'):
            from PIL import Image, ImageOps; ImageOps.mirror(Image.open(p).convert('RGB')).save(p)
    return act, paint
def glow(path, P_, k):
    """the light two blades throw when they meet: warm, round, gone in a moment"""
    import numpy as np
    from PIL import Image
    from stick_stage import proj
    im = np.asarray(Image.open(path).convert('RGB'), np.float32); H_, W_ = im.shape[:2]; q = proj(V(P_)); Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32); d = np.hypot(X - q[0] * W_, Y - q[1] * H_) / W_; g = k * (.95 * np.exp(-(d / .07) ** 2) + .55 * np.exp(-d / .22)); im = im + (g[..., None] * np.array((255, 206, 140), np.float32)) * (.35 + .65 * im / 255 + .4 * np.exp(-(d / .10) ** 2)[..., None]); Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(path)
def afterglow(path, z, k):
    """the last light over the edge of the land: it fades up into the blue instead of ending like a cut strip"""
    if z is None or k <= .02: return
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(path).convert('RGB'); a = np.asarray(im, np.float32); H_, W_ = a.shape[:2]; z = np.asarray(Image.fromarray(z.astype(np.float32)).resize((W_, H_), Image.NEAREST)); sky = z > 900; far = (z > 25) & ~sky; Y = np.arange(H_, dtype=np.float32)[:, None]; e = np.where(far.any(0), far.argmax(0), 0).astype(np.float32); ok = e > 0
    if ok.sum() < W_ * .2: return
    e = np.interp(np.arange(W_), np.where(ok)[0], e[ok]); e = np.convolve(np.pad(e, 40, mode='edge'), np.ones(81) / 81, 'valid'); c = np.stack([a[np.clip(e.astype(int) + 8, 0, H_ - 1), np.arange(W_), i] for i in range(3)], -1); c = np.stack([np.convolve(np.pad(c[:, i], 60, mode='edge'), np.ones(121) / 121, 'valid') for i in range(3)], -1); up = np.clip((e[None] - Y) / H_, 0, 1); w = np.where(sky, np.exp(-(up / .10) ** 1.25) * .96, 0) * k; w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255 * sky
    Image.fromarray(np.clip(a * (1 - w[..., None]) + c[None] * w[..., None], 0, 255).astype(np.uint8)).save(path)
def ashfall(path, t, a=1.):
    """ash comes down after the great volley: slow grey flakes in three depths, the near ones large and soft"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W_, H_ = im.size; r = random.Random(77)
    for n_, sz, v, bl, al in ((46, .0016, .035, 0, .50), (20, .0034, .075, .0012, .46), (6, .011, .16, .006, .34)):
        m = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(m)
        for i in range(n_):
            x0, y0, ph, q = r.random(), r.random(), r.uniform(0, 6.3), r.uniform(.6, 1.4); y = (y0 + v * q * t) % 1.06 - .03; x = (x0 + .02 * math.sin(t * 1.3 * q + ph) + .018 * t * q) % 1.04 - .02; w = sz * q * W_ * 1.8; h = w * (.45 + .35 * math.sin(t * 2.2 * q + ph)); d.ellipse((x * W_ - w, y * H_ - h, x * W_ + w, y * H_ + h), fill=int(255 * al * a))
        if bl: m = m.filter(ImageFilter.GaussianBlur(bl * W_))
        im.paste((196, 188, 184), (0, 0), m)
    im.save(path)
def visor(path, u, gold=False):
    """from inside the boy's helmet: the rim comes down over the picture, u 0 = free, 1 = all covered. A lit edge and a strip of light below stay, so it never looks like a broken video"""
    import numpy as np
    from PIL import Image, ImageFilter
    im = np.asarray(Image.open(path).convert('RGB'), np.float32); H_, W_ = im.shape[:2]; Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32); X = X / W_ * 2 - 1; Y /= H_; e = u * 1.12 - .10 * X * X - .02; d = Y - e; w = .006; m = np.clip(-d / w + .5, 0, 1); rim = np.exp(-((d + .012) / .007) ** 2) * (.75 - .5 * abs(X)); g = .035 + .10 * np.clip(1 + (d / .35), 0, 1) ** 2 * (1 - .6 * X * X); c = np.stack([g * 1.0, g * .92, g * .86], -1) * 255 + rim[..., None] * np.array((230, 164, 50) if gold else (150, 132, 112), np.float32); sh = 1 - .35 * np.exp(-np.maximum(0, d) / .05); Image.fromarray(np.clip(im * sh[..., None] * (1 - m[..., None]) + c * m[..., None], 0, 255).astype(np.uint8)).save(path)
