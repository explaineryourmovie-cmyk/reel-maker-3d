"""The angry half of the grind (r 16 to 26), anime style. Replaces that part of grind.py.
Why it hits: every punch starts in the feet. The follow-through of one punch is the wind-up of the next, so his whole body whips left and right on the kick. On the beat: fist sinks in, bag folds and flies, dad is shoved back, the camera is thrown into its next angle by that same hit.
Why he hits: the kiss, her NO, the trampled sign. Each memory slams in as a manga panel and is smashed by a punch."""
import grind as G0
from grind import *
from animefx import *
from memfx import Smoke, tidy
os.environ['ZFULL'] = '1'
HIT = [(16, 'n', 1.3), (17, 'f', 1.1), (18, 'n', 1.2), (19, 'f', 1.15), (20, 'n', 1.2), (21, 'f', 1.1), (21.5, 'n', 1.05), (22, 'f', 1.2), (22.5, 'n', 1.1), (23, 'f', 1.3)]
def warp(q):
    """after the last hit time almost stands still while everything flies, then it runs on into his fist"""
    if q < 25: return q
    if q < 25.27: return 25 + (q - 25) * .15   # fist stays in the bag while the picture flashes
    m = 25.04 + .40 * (1 - math.exp(-4 * (min(q, 26.7) - 25.27))); return m if q < 26.7 else m + (26 - m) * (q - 26.7) / 1.3
SG = {'n': 1, 'f': -1}; ZH = {'n': 1.24, 'f': 1.29}
GAP = [b[0] - a[0] for a, b in zip(HIT, HIT[1:])] + [1.0]
def last(r): return max([i for i, h in enumerate(HIT) if h[0] <= r + 1e-6], default=-1)
def swing(r):
    """bag: kicked away by each hit and back in place exactly when the next one lands, so the punch meets it coming"""
    i = last(r)
    if r > UP: t = (r - UP) * BEAT; return .85 * math.sin(4.2 * t) * math.exp(-1.0 * t), max(0., 1.9 * t - 4.6 * t * t)
    if i < 0: return 0., 0.
    h, k, f = HIT[i]; g = GAP[i]; u = (r - h) / g; return f * (.42 if g > .7 else .26) * math.sin(PI * min(1, u ** .8)) * (1 if u < 1 else 0), 0.
def B_(r): a, j = swing(r); return Matrix.Translation(PIV + V((0, 0, j))) @ Euler((0, -a, 0)).to_matrix().to_4x4()
def fold(r):
    """how deep the bag is folded round the fist, in metres"""
    i = last(r); q = HIT[i] if i >= 0 else (0, 'n', 0); q = (UP, 'n', 1.7) if r >= UP else q; n = (r - q[0]) * BEAT; return q[2] * K(n, (0., .06), (.034, .15, 'o'), (.10, .10), (.20, -.045), (.30, .02), (.40, 0.)), (1.02 if r >= UP else ZH[q[1]])
def tw(r):
    """twist of the body, + = right shoulder in front"""
    ks = [(14.8, .3)]
    for (h, k, f), g in zip(HIT, [1.] + GAP):
        s = SG[k]; L = .20 if g > .7 else .17; ks += [(h - 2 * L, -s * 1.12 * ks_amp(g)), (h - L * .7, -s * 1.25 * ks_amp(g)), (h, s * .62, 'i'), (h + .12, s * .95 * ks_amp(g), 'o'), (h + .30 * g, s * 1.02 * ks_amp(g))]
    ks += [(23.95, 1.05), (24.80, 1.28), (25.0, .15, 'i'), (25.12, -.45, 'o'), (26, -.36)]; return K(r, *sorted(ks, key=lambda q: q[0]))
def ks_amp(g): return 1. if g > .7 else .82
def body(r):
    """lean, drop, lunge"""
    ln = [(14.8, 8.)]; dz = [(14.8, 0.)]; fx = [(14.8, 0.)]
    for (h, k, f), g in zip(HIT, [1.] + GAP):
        L = .20 if g > .7 else .17; a = ks_amp(g); ln += [(h - L, 1. - 5 * a), (h, 21. * f, 'i'), (h + .12, 25. * f, 'o')]; dz += [(h - L, -.15 * a), (h, -.035, 'i'), (h + .12, -.05)]; fx += [(h - L, -.16 * a), (h, .12 * f, 'i'), (h + .12, .19 * f, 'o')]
    ln += [(24.0, 26.), (24.80, 34.), (25., 6., 'i'), (25.14, -14., 'o'), (26, -8.)]; dz += [(24.0, -.19), (24.80, -.25), (25., -.02, 'i'), (25.14, .035, 'o')]; fx += [(24.0, -.08), (24.80, -.13), (25., .06, 'i'), (25.2, .02)]
    return K(r, *ln), K(r, *dz), K(r, *fx)
def fist_at(r, k, hx, z0, yaw):
    c, s_ = math.cos(yaw), math.sin(yaw); loc = lambda x, y, z: V((hx + x * c - y * s_, x * s_ + y * c, z0 + z)); s = -1 if k == 'n' else 1; g = loc(.25, s * .105, .53); p = g; m = [(i, h) for i, h in enumerate(HIT) if h[1] == k]
    for i, (h, _, f) in m:
        gb = 1. if i == 0 else GAP[i - 1]; ga = GAP[i]; L = .20 if gb > .7 else .17; n = r - h
        if not -.80 * gb < n < .75 * ga: continue
        W = loc(-.30, s * .30, .34); T = loc(.58, -s * .10, .50); y = s * .045; C = lambda q: B_(q) @ V((-BR - .072 + fold(q)[0] * .9, y, ZH[k] - PIV.z))
        if n < -L: p = g.lerp(W, ss((n + .80 * gb) / (.80 * gb - L - .05)))
        elif n < 0: w = (n + L) / L; e = w ** 2.3; C0 = PIV + V((-BR - .072, y, ZH[k] - PIV.z)); p = W.lerp(C0, e) + V((0, s * .16 * math.sin(PI * e), .03 * math.sin(PI * e)))
        elif n < .10 * ga: p = C(r)
        elif n < .50 * ga: p = C(h + .10 * ga).lerp(T, 1 - (1 - (n - .10 * ga) / (.40 * ga)) ** 3)
        else: p = T.lerp(g, ss((n - .50 * ga) / (.25 * ga)))
    if k == 'f' and r > 23.3: p = p.lerp(loc(.20, .20, .40), K(r, (23.3, 0.), (23.8, 1.)))
    if k == 'n' and r > 23.35:   # the last one: from the ground up
        lo = loc(-.20, -.20, .06); C0 = PIV + V((-BR + .02, -.03, 1.02 - PIV.z)); top = V((-.32, -.09, 1.93))
        if r < 24.80: p = p.lerp(lo, ss((r - 23.35) / .55))
        elif r < 25: w = ((r - 24.80) / .20) ** 2.2; p = lo.lerp(C0, w) + V((-.02, -.10 * math.sin(PI * w), -.10 * math.sin(PI * w)))
        else: p = (C0 + V((.05, 0, .62 * K(r, (25., 0.), (25.16, 1., 'o'))))).lerp(top, K(r, (25.05, 0.), (25.42, 1., 's')))
        if r > 25.42: p = top + V((0, 0, .006 * math.sin((r - 25.45) * 9)))
    return p
def pose_h(h, r):
    ln, dz, fx = body(r); yaw = tw(r); up = K(r, (24.9, 0.), (25.12, 1., 'o'))
    ff = foot(r, -.50, .15, [(23.4, 23.75, -.44, 0)], 1, .20); nf = foot(r, -1.12, -.15, [(23.65, 24.0, -.92, 0)], 1, -.45); sh_ = K(r, (24., 0.), (24.8, 1.), (24.86, 0.)) * .006 * math.sin(r * 95); hx = (ff[0].x + nf[0].x) / 2 + .02 + fx + sh_; hz = .80 + dz + .05 * up
    heel = 12 + 34 * max(0, yaw) + 18 * up; nf = (nf[0] + V((.03 * heel / 30, 0, .13 * math.sin(heel * D) * .55)), nf[1] + .75 * max(0, yaw), max(nf[2], heel)); hl = 14 * max(0, -yaw); ff = (ff[0] + V((0, 0, .13 * math.sin(hl * D) * .4)), ff[1] + .4 * min(0, yaw), max(ff[2], hl))
    z0 = hz; nh, fh = fist_at(r, 'n', hx, z0, yaw), fist_at(r, 'f', hx, z0, yaw); hy = -.11 * math.sin(yaw); hz = hipz(hx, hy, yaw * .4, dict(n=nf, f=ff), hz, 1); p = P(lean=ln, nk=-.55 * ln + 4 - 10 * up); J = h.pose(p, (hx, hy), yaw, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=.4); return refoot(h, J, dict(n=nf, f=ff), yaw * .4)
def pose_d(d, r):
    """dad holds the bag with his whole weight and is shoved back by every hit"""
    sc = 1.06; a, _ = swing(min(r, UP)); i = last(r); off = K(r, (24.99, 0.), (25.10, 1., 'o')); ob = K(r, (24.99, 0.), (25.40, 1., 'o')); cheer = K(r, (25.30, 0.), (25.6, 1.)); sk = lf = 0.
    if 0 <= i and r < UP: n = (r - HIT[i][0]) / GAP[i]; f = HIT[i][2] * (1 if GAP[i] > .7 else .6); sk = .27 * f * K(n, (0, 0.), (.22, 1., 'o'), (.45, 1.), (.90, 0.)); lf = .05 * f * math.sin(PI * max(0, min(1, (n - .45) / .45)))
    ff = foot(r, .60, .19, [(25.02, 25.34, 1.22, 0)], sc, PI - .15); nf = foot(r, 1.18, -.15, [(24.98, 25.24, 1.84, 0)], sc, PI + .35); ff = (ff[0] + V((sk, 0, lf)), ff[1], ff[2] + 200 * lf); nf = (nf[0] + V((sk * .8, 0, 0)), nf[1], max(nf[2], 9))
    hx = .86 + .34 * a + sk + .62 * ob; hy = .02; hz = .84 - .10 * abs(a) - .05 * ob; p = P(lean=20 - 50 * a - 38 * ob + 24 * cheer, nk=-8 + 26 * a - 6 * cheer); hold = lambda y, z: B_(min(r, UP)) @ V((BR + .06 + .4 * fold(r)[0], y, z - PIV.z)); nh, fh = hold(-.12, 1.32), hold(.12, 1.06)
    if off: hd = V((hx, hy, hz)); e = .5 + .5 * math.sin((r - 25.3) * 3 * PI); nh = nh.lerp(hd + V((-.30, -.26 + .05 * cheer, .62 + .34 * cheer - .02 * e)), off); fh = fh.lerp(hd + V((-.24, .28, .55 + .40 * cheer)), off)
    yaw = PI; hz = hipz(hx, hy, yaw, dict(n=nf, f=ff), hz, sc); J = d.pose(p, (hx, hy), yaw, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=.3); return refoot(d, J, dict(n=nf, f=ff), yaw)
# ---------- camera: a real cut to a new angle on the beat, inside a shot it keeps creeping, every hit throws it ----------
#        from   azimuth dist  height   look at            lens roll  creep
SHOT = [(15.0, 178., 1.70, -.12, (-.26, .0, 1.28), 52., -7., .12), (17.0, 172., 3.10, -.62, (-.12, .0, 1.20), 52., -5., .03), (18.0, 122., 2.35, -.40, (-.48, .0, 1.48), 54., 9., .06), (19.0, 238., 2.55, -.10, (-.30, .0, 1.18), 52., -8., .04), (20.0, 168., 2.65, -.45, (-.35, .0, 1.46), 54., 7., .06),
        (21.0, 126., 2.20, -.50, (-.48, .0, 1.22), 56., -8., .05), (21.5, 240., 2.35, -.35, (-.32, .0, 1.20), 54., 8., .05), (22.0, 176., 2.80, -.60, (-.25, .0, 1.46), 54., -7., .05), (23.0, 172., 3.05, -.62, (-.10, .0, 1.20), 52., 5., .03), (24.0, 160., 2.35, -.42, (-.66, .0, .86), 50., -6., .30), (24.5, 208., 1.10, .02, (-.78, .0, .18), 52., 7., .20), (24.8, 174., 2.95, -.62, (-.20, .0, 1.16), 54., -4., .0)]
def shot_i(q): return max(j for j, s in enumerate(SHOT) if s[0] <= q + 1e-6)
def cam_f(q, J):
    r = warp(q); i = shot_i(q); s = SHOT[i]; n = q - s[0]; az, ds, zc, tg, fv, ro = s[1] + 5 * n * (1 if i % 2 else -1), s[2] * (1 - s[7] * n), s[3], V(s[4]), s[5], s[6]; j = last(r)
    if i not in (0, 9, 10, 11): tg = tg + V(((V(J['hip']).x + .72) * .2, 0, 0))
    if i == 0: w = K(q, (16.06, 0.), (16.30, 1., 'o')); ds += (3.0 - ds) * w; az += 26 * w; tg = tg.lerp(V((-.10, 0, 1.26)), w); zc -= .36 * w   # thrown back by the first hit, he stays in the picture
    if j >= 0 and r < UP: ds *= 1 - .12 * HIT[j][2] * math.exp(-(r - HIT[j][0]) * 7)
    if q >= UP: w = K(q, (25.2, 0.), (25.6, 1., 'o')); ds += (4.7 - ds) * w - .42 * max(0, q - 25.35); tg = tg.lerp(V((.34, 0, 1.24)), w); fv, zc = 54., -.62 - .16 * w
    ph = az * D; lo = tg + V((math.sin(ph) * ds, -math.cos(ph) * ds, zc)); lo.z = max(.16, lo.z)
    if q > 26.1:   # into his bloody fist, same last picture as before: the bedroom starts on it
        ph2 = Sp(r, (24.5, 193.), (25, 197.), (26, 207.)) * D; d2 = math.exp(Sp(r, (24.6, math.log(3.9)), (25.1, math.log(3.95)), (25.5, math.log(2.1)), (26, math.log(.50)))); z2 = Sp(r, (24, -.42), (25, -.38), (25.5, -.30), (26, -.10)); t2 = V(J['nh']) + V((0, 0, .05)); l2 = t2 + V((math.sin(ph2) * d2, -math.cos(ph2) * d2, z2)); l2.z = max(.32, l2.z); w = K(q, (26.1, 0.), (27.3, 1.)); lo, tg = lo.lerp(l2, w), tg.lerp(t2, w); fv += (40 - fv) * w; ro *= 1 - w
    return lo, tg, fv, ro
def pj(P_, q):
    lo, tg, fv, _ = q; f = (tg - lo).normalized(); rt = f.cross(V((0, 0, 1))).normalized(); up = rt.cross(f); d = V(P_) - lo; z = max(.2, d.dot(f)); h = 2 * z * math.tan(fv * D / 2); return .5 + d.dot(rt) / (h * .5625), .5 - d.dot(up) / h
def s_fury(c, cam):
    G0.UP = UP; CV.clear(); world((0, 0, 0), 0); sk = sky_world(); Y = yard(c); put = make_bag(c); bag_o = max(put.objs, key=lambda o: o.dimensions.z * o.dimensions.x * (1 if o.dimensions.x > .3 else 0)); me_ = bag_o.data; n_v = len(me_.vertices); co0 = np.empty(n_v * 3, np.float32); me_.vertices.foreach_get('co', co0); co0 = co0.reshape(-1, 3); M0 = np.array(Matrix.Translation(PIV).inverted() @ bag_o.matrix_world); wz = (co0 @ M0[:3, :3].T + M0[:3, 3])[:, 2] + PIV.z; ix = np.linalg.inv(M0[:3, :3])[:, 0]
    he = Actor('hero', c, **HEROK); dad = Actor('dad', c, **DADK); bothsides(he, None); bothsides(dad, None); wr = {(f, k): Tape(c) for f in ('h', 'd') for k in 'nf'}
    bl = {k: Blood(c, wr[('h', k)].i, .0885) for k in 'nf'}; bm = mat('bloodw', (.33, .012, .016), .02, .35); kn_ = [new(ball(), bm, c, 999) for _ in range(12)]
    gr = Grip('hg', c, MATS['heroB'], wrap=MATS['tapeA']); gr.fine(True)
    for f in (he, dad): [setattr(f.hand[k], 'hide_render', True) for k in 'nf']
    for k, m in MATS.items():
        if k.startswith(('heroB', 'herotee', 'heroslv', 'herosh', 'dadB', 'dadtee', 'dadslv', 'dadsh', 'dadcap')): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .45; q['Specular IOR Level'].default_value = .4
    porch = light('SPOT', tuple(Y['LP'] - V((0, .04, .06))), (.3, .6, .3), 0, (1, .68, .36), .05, c, 150, .6); win = light('AREA', tuple(Y['WIN'] - V((0, .12, 0))), (1.5, 1, .3), 0, (1, .7, .4), .9, c)
    sun = light('SUN', (0, 0, 9), None, 0, (1, .58, .26), .0, c); sun.data.angle = .012; sun.rotation_euler = (-SUND).to_track_quat('-Z', 'Y').to_euler(); bounce = light('AREA', (-.6, 5.6, 2.6), (0, 0, 1), 0, (1, .66, .42), 4.5, c)
    for L_ in (win, bounce, porch): L_.visible_glossy = False
    em = lambda m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e_p, e_l = em(Y['porch']), em(Y['lane']); SK = dict(lo=((.085, .10, .17), (.56, .64, .80), (1.0, .44, .22)), hi=((.020, .028, .062), (.28, .38, .60), (.13, .16, .36)), cl=((.11, .12, .18), (.70, .76, .88), (.86, .33, .27)), gl=((0, 0, 0), (0, 0, 0), (1.0, .62, .32)))
    ds_ = '../dad-calling-fury/'; PN = [(Smoke(os.path.join(HERE, ds_, f), x, y, ta, sd), a0, a1) for f, x, y, ta, sd, a0, a1 in (('mem_kiss.jpg', .54, .27, .46, 1, 18, 19), ('mem_no2.jpg', .36, .28, .48, 2, 20, 21), ('mem_sign.jpg', .52, .25, .37, 3, 22, 23))]
    def upd(t, a):
        q = rr(t); r = warp(q); tick(t + 3); n1, s1 = .30 * k_day(r), k_sun(r); cv = k_cover(r)   # it stays night until the low sun comes: one lamp, then one sun
        for o in CV: o.default_value = cv
        for o in Y['caps']: o.scale.z = max(.02, cv ** 1.4); o.hide_render = cv < .06
        for k, (A_, B0, C_) in SK.items(): sk['col'][k].default_value = (*lerp(lerp(A_, B0, n1), C_, s1), 1)
        sk['cloud'].default_value = .8 - .15 * s1; sk['glow'].default_value = .55 * s1; sk['amb'].default_value = .62 - .30 * s1; sk['see'].default_value = .80 - .22 * s1
        porch.data.energy = 1500 * (1 - .75 * n1) * (1 - s1); e_p.default_value = 8 * (1 - .4 * n1) * (1 - s1) + .1; win.data.energy = 26 * (1 - .5 * n1) * (1 - s1); e_l.default_value = 9 * (1 - n1) + .05; sun.data.energy = 13 * s1; bounce.data.energy = 16 * s1
        an, ju = swing(r); put(PIV + V((0, 0, ju)), (0, -an, 0)); dp, zh = fold(r); w_ = dp * np.exp(-((wz - zh) / .27) ** 2); co = co0 + (w_[:, None] * ix[None]).astype(np.float32); me_.vertices.foreach_set('co', co.ravel()); me_.update()
        J = pose_h(he, r); Jd = pose_d(dad, r)
        for f, j, sc in (('h', J, 1.0), ('d', Jd, 1.06)): [wr[(f, k)].put(j[k + 'h'], j[k + 'e'], sc, -1 if (k == 'n') == (f == 'h') else 1) for k in 'nf']
        [bl[k].put(J[k + 'h'], J[k + 'e'], K(r, (15.5, .4), (18, .6), (23, 1.))) for k in 'nf']
        cl = r >= UP + .28; q_ = wr[('h', 'n')]; gr.fine(r > 25.55)
        for o in gr.objs: o.hide_render = not cl
        for o in [q_.p] + q_.w + q_.th.t + q_.th.b: o.hide_render = cl
        if cl: hn, F_d = V(J['nh']), (V(J['nh']) - V(J['ne'])).normalized(); vw = V((-.42, .90, -.05)); sd = (vw - F_d * F_d.dot(vw)).normalized(); sd = Matrix.Rotation(205 * D, 3, F_d) @ sd; ax = sd.cross(F_d); ax = ax if ax.x < 0 else -ax; C_ = hn + F_d * .035 - sd * .035; gr.wrap(C_, ax, sd, F_d, .021, hn - F_d * .05, 1, tip=F_d)
        for o in kn_: o.hide_render = not cl
        q1 = cam_f(q, J); J0 = {k: V(v) for k, v in J.items()}; qp = q - 1 / 30 / BEAT; q0 = cam_f(qp, J) if qp > 15.4 and shot_i(qp) == shot_i(q) else q1; lo, tg, fv, ro = q1; ds = (tg - lo).length
        if cl:
            for o in kn_: o.matrix_world = Matrix.Translation((0, 0, -9))
            S.view_layers[0].update(); dg_ = bpy.context.evaluated_depsgraph_get()
            for j_, o in enumerate(kn_):
                p_ = C_ + ax * ((j_ % 4 - 1.5) * .041 + (0, .008, -.007)[j_ // 4]) + (sd * math.cos(62 * D) + F_d * math.sin(62 * D)) * .0414 + V((0, 0, .008 - .006 * (j_ % 2) + (0, -.007, .009)[j_ // 4])); d_ = (p_ - lo).normalized(); hit, p_, n_, *_ = S.ray_cast(dg_, p_ - d_ * .16, d_, distance=.3); o.hide_render = not hit
                if hit: y_ = n_.cross(ax).normalized(); o.matrix_world = Matrix.Translation(p_) @ Matrix((y_.cross(n_), y_, n_)).transposed().to_4x4() @ Matrix.Diagonal(((.0052, .0072, .0030)[j_ // 4] * (1 + .25 * (j_ % 3 - 1)), (.0090, .0040, .0034)[j_ // 4] * (1.1 - .3 * (j_ % 2)), .0016, 1))
        al = HIT + [(UP, 'n', 2.0)]; sh = sum(.024 * f * math.sin((r - h) * BEAT * 15 * 2 * PI + .6) * math.exp(-(r - h) * BEAT * 13) for h, _, f in al if 0 <= r - h < 1); kf = k_fall(r); pre = []; post = []
        lit = lambda p: tuple(lerp((.34, .40, .52), (.62, .68, .80), n1))
        if kf > .02: pre.append(lambda p: flakes(p, t + 3, lo, int(2100 * kf), lit))
        if s1 > .2: pre.append(lambda p: flakes(p, t + 3, lo, int(260 * s1), lambda q: (1, .74, .4), seed=9, vf=.10, size=.0032, box_=(-3, 3, -3.5, 3, 3.0), gold=1.))
        pre.append(lambda p: fog(p, t, ds + .9, lerp((.13, .17, .27), (.40, .20, .12), s1), .62, low=1.5))
        for pn, a0, a1 in PN:   # the memory: smoke that comes out of one punch and is torn by the next
            ct = lambda h: (lambda k: V(J[k + 'h']) + (V(J[k + 'h']) - V(J[k + 'e'])).normalized() * .07)(next(k_ for h_, k_, _ in HIT if h_ == h))
            pre.append(lambda p, pn=pn, a0=a0, a1=a1, ct=ct: pn.paint(p, (r - a0) * BEAT, (a1 - a0) * BEAT, proj(ct(a0)), proj(ct(a1)), ds + .75))
        pre.append(tidy)
        A, B1 = pj(lo + (tg - lo).normalized() * 6, q0), pj(lo + (tg - lo).normalized() * 6, q1); pre.append(lambda p: whip(p, B1[0] - A[0], B1[1] - A[1], math.tan(q0[2] * D / 2) / math.tan(fv * D / 2) * (tg - q0[0]).length / ds, ds + 1.1))
        c_ = lerp((.46, .50, .60), (.62, .40, .24), s1); g_ = tuple(int(255 * v) for v in c_)
        for P1, h1, k1 in ((V((1.22 - .3, .19, .03)), 25.02, .9), (V((1.84 - .3, -.15, .03)), 25.02, .8)):   # feet: the stamp, dad dragged back
            ag = (r - h1) * BEAT
            if 0 <= ag < .8: post.append(lambda p, P1=P1, ag=ag, k1=k1: dust(p, P1, ag, .55 * k1, (-.5, .3, .35), c_, seed=int(P1.x * 10) + 30)); k1 == 1. and ag < .42 and post.append(lambda p, P1=P1, ag=ag: ring(p, P1, ag, .8, g_, R=1.3))
        for i, (h, k, f) in enumerate(al):
            n = r - h; ag = n * BEAT; fi = int(round((q - h) * BEAT * 30)); P0 = PIV + V((-BR - .03, (-1 if k == 'n' else 1) * .045, (ZH[k] if h < UP else 1.02) - PIV.z)); fl = 4 if h == UP else 2 if h in (16, 18, 20, 22, 23) else 0
            if -.16 < n < .08: post.append(lambda p, h=h, k=k, n=n: smear(p, [fist_q(q_, k) for q_ in np.linspace(max(h - .16, r - .13), min(r, h + .02), 9)], (238, 205, 150), .085, 1 if n <= .001 else .5))
            if -.21 < n < .04: post.append(lambda p, h=h, k=k, f=f, i=i: rip(p, [fist_q(max(h - .21, r - .15 + .15 * q / 7), k) for q in range(8)], .11, 1.15, seed=i + 1))
            if 0 <= ag < .8 and (r < UP or h == UP): post.append(lambda p, ag=ag, f=f, i=i, P0=P0: dust(p, P0, ag, .26 * f, (.75, .35, .5), c_, seed=i + 3)); ag < .5 and post.append(lambda p, ag=ag, f=f, i=i, P0=P0: drops(p, P0, ag, .3 + .3 * f, (-.8, 0, .6), seed=i + 11))
            if 0 <= ag < .42: post.append(lambda p, ag=ag, f=f: ring(p, (-.55, 0, .03), ag, .5 * f, g_))
            if 0 <= fi <= 5:
                Pf = V(J[k + 'h']) + (V(J[k + 'h']) - V(J[k + 'e'])).normalized() * .07   # the burst sits on the knuckles, wherever the fist is now
                if fi < fl: pre.append(keepz); post.append(lambda p, i=i, Pf=Pf, fi=fi: manga2(p, proj(Pf), ds + 1.3, seed=i + fi, flip=fi % 2, rad=.10 + .13 * fi))
                else: post.append(lambda p, i=i, fi=fi, f=f, Pf=Pf, fl=fl: (splat(p, proj(Pf), fi - fl, f * 2.2 / ds, i), burst_lines(p, proj(Pf), .75 * f * (1 - fi / 6), 20 * i + fi // 2)))
        def fist_q(q, k): yw = tw(q); fx = body(q)[2]; return fist_at(q, k, V(J['hip']).x + fx - body(r)[2], V(J['hip']).z, yw)
        look_ = (tg - lo).normalized(); hl = []
        if SUND.dot(look_) > .4 and s1 > .05: SP_ = lo + SUND * 40; hl += [(SP_, .13, (1, .78, .5), .55 * s1), (SP_, .55, (1, .42, .18), .12 * s1)]
        return dict(sub=shot_i(q), cam=(tuple(lo), tuple(tg), fv), roll=ro, shake=sh, pre=pre, post=post, air=dict(halos=hl, focus=ds + 2.4, blur=1.3, top=.80, sat=1.06 + .08 * s1, gain=1.12), figs=dict(hero=he, dad=dad))
    return upd
