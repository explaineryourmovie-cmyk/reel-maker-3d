"""THE OPENING, full quality (31 Dec), one shot, no cut: t = 500 + seconds, pictures 7000+ at 30 a second.
0 flint, the flame fills the screen | .35 the cigarette catches, he pulls, the paper burns back | .65-1.8 the camera flies out: only his flame lights the wrecked room, huge moving shadow | 1.62 lid shut, dark, the lamp flickers on | 1.95 back in: the ash bends | 2.80 breaks, falls | 3.74 bursts on his phone, the screen lights up: dad (on the beat)"""
import draft as DR
from draft import *
import low as LW, macro as MC
from macro import *
from hook import pic_lock
SNAP, BRK, LAND, RING = 1.62, 2.98, 3.735, 3.797
CUT1, CUT2 = 2.28, 3.292   # 31 Dec, 2nd version: no more diving and swinging camera ('worse than the teaser'): calm pull back | cut: close on the ash, it breaks | cut: the phone, the ash lands
def s_open(c, cam):
    br = LW.beer; LW.beer = lambda c_, q=(0, 0, 0), *a_, **k_: None if abs(q[0] + .30) < .02 and q[2] < .01 else br(c_, q, *a_, **k_); s_den(c, cam, 'light'); LW.beer = br; D_ = dict(LW.SK); h, fl, zi, cg, fp, ph, G1, G2 = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph', 'G1', 'G2')); S1, S2 = D_['lamp']; fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and 10 < o.data.energy < 20][0]
    ph(AWAY); fl(AWAY); zi(AWAY); cg(AWAY); ZP = zippo(c, metal, gloss, Batch, grp); CG = Cig(c); FK = Flecks(c, 900); f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); sd = V((f.y, -f.x, 0)); H0 = V((-.98, .66, .55)); base = P(lean=44, nk=42, nth=84, nkn=80, fth=78, fkn=68)
    LK_ = [pic_lock(0), pic_lock(1)]; PB = gloss('phb2', (.02, .02, .025), .2); PS = 1.35; PO = grp(c, lambda: (rbox((0, 0, 0), (.082 * PS, .011, .165 * PS), PB, c, r=.012), card(c, (0, -.0072, 0), .074 * PS, .152 * PS, LK_[0], idx=970))); PC = [o for o in c.all_objects if o.pass_index == 970][0]; PL = light('POINT', AWAY, None, 0, (.62, .78, 1), .06, c); PU = light('AREA', AWAY, None, 0, (.6, .75, 1), .15, c); RL = light('POINT', AWAY, None, 0, (1, .50, .17), .035, c); EL = light('POINT', AWAY, None, 0, (1, .36, .08), .004, c); RIM = light('AREA', (.75, 1.35, 1.35), (-.35, .2, .75), 0, (.42, .56, .95), .5, c)
    SH_ = [m for m in bpy.data.materials if m.name.split('.')[0] == 'shade3' and m.users]; SH3 = lambda k: [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', (.26 * k, .17 * k, .09 * k, 1)) for m in SH_]   # his old lamp stays a dark shape while only the flame burns
    LX = bpy.data.collections.new('nolamp'); [LX.objects.link(o) for o in list(c.all_objects) if o.type == 'MESH' and any(m and m.name.split('.')[0] in ('shade3', 'trimr', 'lbase', 'bulbk') for m in o.data.materials)]
    for co in LX.collection_objects: co.light_linking.link_state = 'EXCLUDE'
    for L_ in (RL, fp): L_.light_linking.receiver_collection = LX
    def body_(t): pull = e(t, .38, .60) * (1 - e(t, 1.35, 1.7)); ex = e(t, 1.75, 2.1) * (1 - e(t, 2.5, 3.0)); return add(base, lean=-3.5 * pull + 3 * ex + .8 * math.sin(1.7 * t), nk=-7 * pull + 6 * ex)
    def mouth(): hd = h.J['head']; g_ = (f * .70 - up * .68).normalized(); return hd + g_ * .150 - up * .035, (f * .95 - up * .30).normalized()
    kw = dict(rz=H0.z, bulk=1.1, breath=0); h.pose(body_(BRK), (H0.x, H0.y), YAW, **kw); m0, cd0 = mouth(); T0 = m0 + cd0 * TIP; EDG = .1165; CM = m0 + cd0 * .134 - up * .004; PP = V((CM.x + .010, CM.y - .02, .020)); GL_ = PP.z + .0085; r_ = np.random.default_rng(12); FR = FK.r; n = FK.n
    # flecks: 0-39 dust that lifts off while he smokes, 40-139 shed in the fall, the rest = what the piece breaks into
    S_ = np.where(np.arange(n) < 140, .0006 + .0016 * FR[:, 0] ** 2, .0007 + .0042 * FR[:, 0] ** 3.6); X0 = np.stack([(FR[:, 1] - .5) * .034, (FR[:, 2] - .5) * .022, FR[:, 3] * .016], -1); AX = FR[:, 4:7] - .5 + 1e-3; sp = 9 * (FR[:, 7] - .5)
    def edge(t): return float(np.interp(t, [0, .45, .75, 1.4, 1.8, 2.8, 9], [.1498, .1490, .1440, .1285, .1235, EDG, EDG - .003]))
    def upd(t, a):
        t = t - 500; ln = e(t, RING + .10, RING + .8); p = add(body_(t), nk=9 * ln, lean=2.5 * ln); h.pose(p, (H0.x, H0.y), YAW, **kw); mo, cd = mouth(); tip = mo + cd * TIP; off = 1 - e(t, -.12, .36); ed = edge(t); hotp = mo + cd * ed
        F = tip + f * .008 - up * .022 + (f * .085 - up * .040) * off + V((.0012 * math.sin(31 * t), 0, .0009 * math.sin(23 * t))); aw = e(t, .95, 1.5); F = F + (f * .050 - up * .035) * aw; dn = e(t, SNAP + .02, SNAP + .75); F = F + (-f * .25 - up * .235 - sd * .03) * dn; on = t < SNAP; C = F - up * .150 + f * .006
        rest = h.J['nk'] + V((-.13, -.03, .075)); h.pose(p, (H0.x, H0.y), YAW, nh=rest, fh=C - sd * .05 - up * .07 + f * .07, **kw); G1.lay(h.J['nh'] + V((.045, -.01, -.012)), (1, -.45, -.35), (.2, -.35, 1), h.J['nh'], .10, .5); G2.wrap(C, up, f * .75 - sd * .45, sd * .8 + f * .3, .018, h.J['fh'], 1, up); wick = F - up * .002; ZP(F - up * .0215, (0, 0, YAW))
        lit = e(t, .30, .50); pull = e(t, .38, .55) * (1 - e(t, 1.35, 1.75)); heat = pull * (.88 + .12 * math.sin(37 * t)) + .12 + .05 * math.sin(6 * t)
        # cigarette and ash
        CG.frame(mo, cd, sd); q = t - BRK; u = max(0., min(1., q / (LAND - BRK))); bend = .25 * e(t, 1.5, 2.5) + 1.0 * e(t, 2.45, BRK) ** 1.6 + .9 * max(0, q) ; mv = None
        cz = mix(CM.z, GL_ + .011, u ** 1.8); cen = np.array([CM.x + .010 * u + .006 * u * math.sin(5 * u), CM.y - .02 * u, cz]); fw = np.array([f.x, f.y, 0.]); axr = V((-f.y, f.x, .35)).normalized(); Ro = np.array(Matrix.Rotation(1.15 * u + .5 * u * u, 3, axr)); c0 = np.array(CM)
        gone = t >= LAND; dt = t - LAND
        if q > 0: mv = lambda P_: ((P_ - c0) @ Ro.T) + cen
        CG.paint(ed, heat, lit, bend=min(bend, 1.5), move=mv, show=not gone, dim=.45 if t < .75 else 1)
        cp = np.zeros((n, 3)) + np.array([0, 0, -50.]); an = np.zeros(n) + FR[:, 8] * 6; hot = np.zeros(n)
        k = np.arange(40); t0 = .55 + 2.6 * FR[k, 8]; ag = np.clip(t - t0, 0, 1.6); cp[k] = np.where(((ag > 0) & (ag < 1.5))[:, None], np.array(hotp) + X0[k] * .5 + np.stack([.02 * np.sin(5 * ag + k) * ag + .03 * ag, .01 * np.cos(4 * ag + k), .055 * ag + .012 * np.sin(6 * ag + 2 * k)], -1), cp[k]); hot[k] = np.clip(1 - ag * 3, 0, 1) * .5; an[k] += 7 * ag
        if q > 0:
            k = np.arange(40, 140); t0 = (LAND - BRK) * .85 * FR[k, 8] ** 1.4; ag = q - t0; zz = CM.z - (CM.z - GL_) * np.clip(t0 / (LAND - BRK), 0, 1) ** 1.8; v0 = 1.8 * (CM.z - GL_) * np.clip(t0 / (LAND - BRK), .001, 1) ** .8 / (LAND - BRK); fz = zz - (v0 * .30 * (1 - np.exp(-ag * 3)) + (.10 + .22 * FR[k, 9]) * ag); pos = np.stack([CM.x + X0[k, 0] * .7 + .012 * np.sin(6 * ag + k) * np.clip(ag * 2, 0, 1), CM.y - abs(X0[k, 1]) * .9 - .02 * u + .010 * np.cos(5 * ag + 2 * k) * np.clip(ag * 2, 0, 1), np.maximum(fz, GL_ + .0004)], -1); cp[k] = np.where((ag > 0)[:, None], pos, cp[k]); an[k] += sp[k] * np.minimum(ag, 2) * (fz > GL_)
        if gone:
            k = np.arange(140, n); L0 = (Ro @ (np.stack([X0[k, 0] * f.x - X0[k, 1] * f.y, X0[k, 0] * f.y + X0[k, 1] * f.x, X0[k, 2]], -1)).T).T; big = S_[k] > .0022; th = np.arctan2(L0[:, 1], L0[:, 0]) + (FR[k, 9] - .5) * 1.8; v = (.004 + .050 * FR[k, 8] ** 2.2) * np.where(big, .42, 1); go_ = 1 - np.exp(-dt * 8); hop = (.004 + .030 * FR[k, 5] ** 3) * np.where(big, .3, 1); tf = .10 + .16 * FR[k, 6]; z = GL_ + .0006 + S_[k] * .25 + hop * np.clip(np.sin(np.pi * np.clip(dt / tf, 0, 1)), 0, 1) + L0[:, 2] * np.clip(1 - dt * 14, 0, 1); cp[k] = np.stack([cen[0] + L0[:, 0] * .8 + np.cos(th) * v * go_, cen[1] + L0[:, 1] * .8 + np.sin(th) * v * go_ * np.where(np.sin(th) > 0, .42, 1), z], -1); an[k] = an[k] * 0 + sp[k] * np.clip(dt / tf, 0, 1) * .8; hot[k] = np.where((FR[k, 4] > .86) & (S_[k] < .0028), .7 * math.exp(-dt * 2.6), 0)
        AXu = AX.copy(); 
        if gone: AXu[140:] = np.array([0, 0, 1.]) + (FR[140:, 4:7] - .5) * .35
        FK.set(cp, S_, AXu, an, hot=hot)
        # light: the flame is the only lamp in the room until the lid shuts
        out = e(t, .70, 1.30); fk = 1 + .12 * math.sin(33 * t) + .09 * math.sin(19 * t + 1) + .05 * math.sin(51 * t); pw = min(1, (t + .10) / .16) * (1 + 1.1 * math.exp(-((t - .10) / .13) ** 2)) * (1 - e(t, SNAP - .06, SNAP)) if on else 0; fp.location = F + up * (.045 + .03 * out) + f * .012 - V((0, .012 + .05 * out, 0)); fp.data.energy = (.42 + 8.5 * out) * pw * fk; fp.data.shadow_soft_size = .010 + .012 * out
        RL.location = F + V((.16, -.62, .10)) + V((.010 * math.sin(23 * t), 0, .012 * math.sin(31 * t))); RL.data.energy = 46 * out ** 1.3 * pw * fk
        EL.location = hotp + f * .004 - V((0, .022, 0)) + up * .012; EL.data.energy = .020 * heat * lit * (1 - .6 * (q > 0)); lk = e(t, SNAP + .10, SNAP + .16) * (.3 if SNAP + .20 < t < SNAP + .25 else 1); lk = lk * (.42 if t < CUT1 - 1e-3 else 1); S1.data.energy = 58 * lk; S2.data.energy = 4.4 * lk; strength('bulbk', 9 * lk); strength('shade3', .95 * lk + .004); SH3(.16 + .84 * e(t, SNAP + .08, SNAP + .16)); fill.data.energy = 5 + 9 * out + 40 * e(t, SNAP, 2.4); RIM.data.energy = 1.2 + 6 * e(t, 1.0, 2.4)
        # phone
        ringing = t >= RING; PC.data.materials[0] = LK_[1 if ringing else 0]; bz = RING < t < RING + .56; buz = .0011 * math.sin(2 * math.pi * 23 * t) * bz; PO(PP + V((buz + .006, .062, 0)), (-math.pi / 2, 0, -.10 + buz * 3)); ll = e(t, RING - .01, RING + .10); PL.location = PP + V((.10, -.05, .16)); PL.data.energy = .16 * ll; PU.location = PP + V((0, .06, .03)); PU.rotation_euler = (math.pi, 0, 0); PU.data.energy = 5 * ll
        # one camera
        mac = (V((F.x + .125, F.y - .62, F.z + .035)), F + up * (.040 + .012 * off), 14.6 - .8 * e(t, 0, .7)); W0 = (V((-.30, -5.0, 1.22)), V((-.50, 0, 1.02)), 35.); W2 = (V((-.26, -4.55, 1.16)), V((-.48, 0, .98)), 34.); hb = mo + cd * .135; In = (hb + V((.10, -.60, .055)), hb + V((-.004, 0, -.010)), 11.5); pa = V(tuple(cen)); fa = (pa + V((.05, -.46, .20)), pa, 17.); La = (PP + V((.0, -.10, .60)), PP + V((0, .040, 0)), 27.); Lb = (PP + V((.010, .010, .40)), PP + V((.010, .088, 0)), 25.)
        def go(x, y, k, kt=None): kt = k if kt is None else kt; return (x[0].lerp(y[0], k), x[1].lerp(y[1], kt), math.exp(mix(math.log(x[2]), math.log(y[2]), k)))
        mv_ = go(mac, W0, e(t, .60, 1.85) ** 1.25, e(t, .60, 1.65)); mv_ = go(mv_, W2, e(t, 1.55, 2.6))
        if CUT1 - 1e-3 <= t < CUT2 - 1e-3: k_ = (t - CUT1) / (CUT2 - CUT1); hb = m0 + cd0 * .118; mv_ = (hb + V((.09, -.62, .045)), hb + V((.004, 0, -.030)), 15.5 - 1.6 * k_)
        if t >= 2.62:   # 31 Dec, 3rd version (Anisagi: 'feels like a cut'): ONE move. The piece stays in the middle, we push in until its embers fill the picture (on the beat, 3.29), come round above it and pull back: it lands on his phone
            pa_ = V(tuple(cen)) if t < LAND else V((cen[0], cen[1], GL_)); w_ = e(t, 2.62, 2.98); kd = e(t, 2.95, 3.72); dA, dB = (V((.086, -.62, .075)), V((.03, -.222, .60))); dn_ = dA.normalized().lerp(dB.normalized(), kd).normalized(); ls = lambda z: math.log(z)
            D_1 = ls(.63) + (ls(.150) - ls(.63)) * e(t, 2.70, 3.292); D_2 = ls(.150) + (ls(.50) - ls(.150)) * e(t, 3.292, 3.98); d_ = math.exp(D_1 if t < 3.292 else D_2); f0 = 15.5 - 1.6 * min(1, (t - CUT1) / (CUT2 - CUT1)); fv = mix(f0, 25., e(t, 2.95, 3.9)); hb = m0 + cd0 * .118; tA = hb + V((.004, 0, -.030)); tB = PP + V((0, .052, 0)); tg_ = tA.lerp(pa_, e(t, 2.62, 3.0)).lerp(tB, e(t, 3.45, 3.98)); mv_ = (tg_ + dn_ * d_, tg_, fv)
            if t > 3.98: mv_ = go(mv_, Lb, 1 - math.exp(-(t - 3.98) * 1.0))
        nearc = t < 1.0 or CUT1 - 1e-3 <= t < 3.55; ex = [(mo + f * (.10 + .45 * q_) - up * (.02 - .16 * q_) + sd * .02, .035 + .16 * q_, (.60, .62, .68), .34 * math.sin(math.pi * min(1, q_)) ** .7 * e(t, 1.8, 2.0) * (1 - e(t, 2.4, 2.75))) for j in range(6) for q_ in [min(1, max(0, (t - 1.8 - .10 * j) / 1.0))] if 0 < q_ < 1]
        def after(path_):
            im = Image.open(path_).convert('RGB'); W1, H1 = im.size; bpy.context.view_layer.update(); px = lambda v: (lambda q: (q[0] * W1, q[1] * H1))(stick_stage.proj(v)); b0, b1 = px(wick), px(wick + up * .100); hp = math.hypot(b1[0] - b0[0], b1[1] - b0[1]); tp = px(hotp); s1 = px(hotp + up * .1); hs = math.hypot(s1[0] - tp[0], s1[1] - tp[1])
            if lit > .1 and u <= 0: im = smoke(im, tp, t, .95 * e(t, .5, .9) * (1 - e(t, 1.15, 1.5) * .35), hs, warm=.75 * (1 - e(t, SNAP - .1, SNAP + .1)))
            elif 0 < u < 1: q0 = px(pa); im = smoke(im, tp, t, .8 * (1 - e(q, .1, .4)), hs); im = smoke(im, q0, t * 1.3, .42 * (1 - e(q, .30, .62)), hs * .55, wind=-.05, seed=2.)
            if on and os.environ.get('MY_FLJ'): open(os.environ['MY_FLJ'], 'a').write('%.4f %.5f %.5f %.5f %.4f\n' % (t, b0[0] / W1, b0[1] / W1, hp * (.96 + .62 * math.exp(-((t - .09) / .13) ** 2)) * min(1, (t + .14) / .16) / W1, -.30 * pull * (1 - aw)))
            if on: im = flame(im, b0, hp * (.96 + .62 * math.exp(-((t - .09) / .13) ** 2)) * min(1, (t + .14) / .16), t, min(1, .8 + t * 3) * (1 - .8 * e(t, SNAP - .08, SNAP)), -.30 * pull * (1 - aw))
            im = sparks(im, b0, t + .045, hp, 90, 4)
            if .33 < t < 1.3: im = sparks(im, tp, t - .33, hs * .55, 26, 9, life=(.2, .6), grav=.3); im = sparks(im, tp, t - .62, hs * .5, 18, 11, life=(.2, .5), grav=.2)
            if t >= LAND: P0 = px(V((cen[0], cen[1], GL_))); P1 = px(V((cen[0] + .1, cen[1], GL_))); R_ = math.hypot(P1[0] - P0[0], P1[1] - P0[1]); im = puff(im, P0, dt + .02, R_ * .42, .55); im = sparks(im, P0, dt + .01, R_ * .55, 16, 21, life=(.15, .5), spread=(-6.2, 0), grav=0)
            im.save(path_)
        return dict(cam=(tuple(mv_[0]), tuple(mv_[1]), mv_[2]), roll=0, shake=.0016 * math.sin(60 * t) * math.exp(-max(0, t - LAND) * 8) * (t > LAND), air=dict(halos=ex, sat=1.0 if nearc else .94, top=.6, gain=1.18, blur=2.6 if nearc else .3, focus=.95 if nearc else 30), figs=dict(hero=h), after=after)
    return upd
