"""THE THROW (31 Dec, Anisagi: "him throwing the bottle could be seen in better way"): t = 600 + seconds, pictures 8000+.
We sit behind the lamp and look at him. 0 he strangles the bottle | .35 whole body winds up | .84 lets go | it turns slowly, beer trailing, right at us | 1.38 bursts on the lamp: glass and beer catch the last light | 1.66 dark"""
import draft as DR
from draft import *
import low as LW
from macro import *
REL, HIT_, DARK, END_ = 1.06, 1.38, 1.60, 1.9   # 31 Dec, 2nd version: seen from the SIDE like the teaser (from behind the lamp the bottle hid in front of his head: 'so glitch')
def s_throw(c, cam):
    s_den(c, cam, 'light'); D_ = dict(LW.SK); h, fl, zi, cg, fp, ph, G1, G2 = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph', 'G1', 'G2')); S1, S2 = D_['lamp']; [q(AWAY) for q in (fl, zi, cg)]; fp.data.energy = 0; fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and 10 < o.data.energy < 20][0]
    [setattr(o, 'hide_render', True) for o in c.objects if o.name.startswith('spare')]; f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); sd = V((f.y, -f.x, 0)); H0 = V((-.98, .66, .55)); LA = V((.06, -.42, .60)); _b = {o.name for o in c.all_objects}; HB = grp(c, lambda: beer(c, (0, 0, 0), 1.35, 'green', .55, seed=40)); HBN = {o.name for o in c.all_objects} - _b; KEY = light('AREA', (-.2, -3.0, 2.0), (-.6, .3, .9), 9, (1, .80, .55), 1.0, c)
    FLASH = light('POINT', LA + V((0, 0, .10)), None, 0, (1, .78, .45), .03, c); BACK_ = light('AREA', (-1.9, 1.2, 2.3), (-.6, .4, .9), 7, (.42, .56, .95), .6, c); r = np.random.default_rng(6); N = 330; NG = 340
    gm = bpy.data.materials.new('shg'); gm.use_nodes = True; b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.03, .22, .07, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Specular IOR Level'].default_value = 1.; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Emission Color'].default_value = (.05, .30, .08, 1); b.inputs['Emission Strength'].default_value = .07
    bm = bpy.data.materials.new('bee'); bm.use_nodes = True; b = bm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.75, .36, .05, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Specular IOR Level'].default_value = 1.; b.inputs['Emission Color'].default_value = (.8, .36, .05, 1); b.inputs['Emission Strength'].default_value = .35
    q = r.random((NG, 5)); a = np.sort(q[:, :4] * .8 + np.arange(4) * 1.57, 1); sh = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * (.35 + .9 * r.random((NG, 4, 1))); sz = .006 + .040 * r.random(NG) ** 3.6; SHV = np.concatenate([sh, sh * .92 + [0, 0, .16]], 1) * sz[:, None, None]; GF = [t_ for k in range(NG) for t_ in ([k * 8 + i for i in (3, 2, 1, 0)], [k * 8 + i for i in (4, 5, 6, 7)], *([k * 8 + i, k * 8 + (i + 1) % 4, k * 8 + 4 + (i + 1) % 4, k * 8 + 4 + i] for i in range(4)))]; GL = Live('shg', c, NG * 8, GF, gm, 999, False)
    u, v = np.meshgrid(np.linspace(0, np.pi, 7), np.arange(8) / 8 * 2 * np.pi, indexing='ij'); BS = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3); BE = Live('bee', c, N * 56, [(k * 56 + a_, k * 56 + b_, k * 56 + c_, k * 56 + d_) for k in range(N) for a_, b_, c_, d_ in grid(7, 8)], bm, 999); rs = .0016 + .0085 * r.random(N) ** 3; X = r.random((N, 8)); GX = r.random((NG, 8)); AX = r.normal(size=(NG, 3)); AX /= np.linalg.norm(AX, axis=1)[:, None]
    SHD = [o for o in c.all_objects if o.type == 'MESH' and any(m and m.name.split('.')[0] in ('shade3', 'trimr', 'bulbk') for m in o.data.materials)]; print('shade parts', len(SHD), flush=True)
    vd = np.array([.10, -.95, .30]); vd /= np.linalg.norm(vd)   # towards us
    def spray(X, sp): d = np.stack([X[:, 0] - .5, X[:, 1] - .5, X[:, 2] - .42], -1); d /= np.linalg.norm(d, axis=1)[:, None]; return (d + vd * (.2 + .7 * X[:, 3:4])) * (sp * (.35 + 1.1 * X[:, 4:5] ** 1.6))
    vG, vB = spray(GX, 2.5), spray(X, 2.1); sit = P(lean=40, nk=30, nth=84, nkn=80, fth=78, fkn=68); wind = P(lean=8, nk=-14, nth=78, nkn=84, fth=62, fkn=74); hurl = P(lean=40, nk=2, nth=74, nkn=78, fth=60, fkn=74); after_ = P(lean=56, nk=26, nth=78, nkn=80, fth=66, fkn=74)
    slow = lambda t: float(np.interp(t, [0, HIT_, HIT_ + .10, 9], [0, 0, .105, 3.0]))   # the burst opens slowly
    def body_(t): p = mix(sit, wind, e(t, .36, .86)); p = mix(p, hurl, e(t, .90, 1.08)); p = mix(p, after_, e(t, 1.10, 1.60)); return add(p, lean=1.0 * math.sin(38 * t) * (1 - e(t, .1, .4)))
    def hand(t, hd, kn):   # hand path in metres round the head: lap, behind the head, out, down
        L_ = kn + f * .13 + up * .30 + sd * .16; A = hd - f * .20 + up * .24 + sd * .22; B = hd + f * .34 + up * .20 + sd * .16; C_ = hd + f * .34 - up * .34 + sd * .12; D__ = hd + f * .20 - up * .50 + sd * .14; mid = hd + f * .16 + up * .02 + sd * .30
        k = e(t, .36, .84); q = (L_.lerp(mid, k)).lerp(mid.lerp(A, k), k); q = q.lerp(B, e(t, .92, REL)); q = q.lerp(C_, e(t, REL - .03, REL + .10)); return q.lerp(D__, e(t, REL + .12, 1.6))
    def rot(t): return float(np.interp(t, [0, .36, .62, .90, REL], [10, 2, -70, -150, -235])) * D
    pR = []
    for o in c.all_objects:   # its shadow over the lamp made the whole room blink just before the hit
        if o.name in HBN: o.visible_shadow = False
    [setattr(o, 'hide_render', True) for q in (G1, G2) for o in q.objs]; h.hand['n'].hide_render = h.hand['f'].hide_render = False
    def pose_(t): p = body_(t); rz = H0.z + .07 * e(t, .84, 1.06) * (1 - e(t, 1.15, 1.6)); rt = (H0.x + .10 * e(t, .86, 1.1), H0.y - .07 * e(t, .86, 1.1)); kw = dict(rz=rz, bulk=1.1, breath=0); h.pose(p, rt, YAW, **kw); hd = V(h.J['head']); g = hand(t, hd, V(h.J['nk'])); fh = V(h.J['fk']) + V((-.03, .02, .08)); h.pose(p, rt, YAW, nh=g, fh=fh, **kw); return V(h.J['nh']), hd
    PR, _ = pose_(REL)
    def upd(t, a):
        t = t - 600; g, hd = pose_(t); th = rot(t); ax = (Matrix.Rotation(th, 3, sd) @ up).normalized(); hold = t < REL
        pt = lambda s_: PR.lerp(LA + V((.0, -.03, .15)), s_) + up * .20 * math.sin(math.pi * s_) * .45
        if hold: M = Matrix.Rotation(th, 3, sd); HB(g - M @ V((0, 0, .245)), tuple(M.to_euler()))
        elif t < HIT_: s_ = (t - REL) / (HIT_ - REL); w = th - 5.2 * s_; M = Matrix.Rotation(w, 3, (sd + up * .25).normalized()); HB(pt(s_) - M @ V((0, 0, .17)), tuple(M.to_euler()))
        else: HB(AWAY)
        # beer: 0-119 flies out of the neck on the way, the rest at the burst
        s0 = slow(t); BP = np.zeros((N, 3)) + [0, 0, -50.]
        for k in range(120):
            tk = REL - .16 + (HIT_ - REL + .16) * X[k, 5]; ag = t - tk
            if ag > 0:
                if tk < REL: src = V(PR) - f * .25 * (REL - tk) / .16 + up * .1
                else: s_ = (tk - REL) / (HIT_ - REL); w = rot(REL) - 5.2 * s_; src = pt(s_) + Matrix.Rotation(w, 3, (sd + up * .25).normalized()) @ V((0, 0, .17))
                BP[k] = np.array(src) + (X[k, :3] - .5) * .9 * ag + np.array(f) * .55 * ag + [0, 0, .25 * ag - 1.1 * ag * ag]
        if t >= HIT_: BP[120:] = np.array(LA) + [.05, -.05, .13] + vB[120:] * s0 + np.array([0, 0, -1.6]) * s0 * s0; GP = np.array(LA) + [.05, -.05, .13] + vG * s0 + np.array([0, 0, -1.6]) * s0 * s0
        else: GP = np.zeros((NG, 3)) + [0, 0, -50.]
        BE.set((BS[None] * rs[:, None, None] * np.array([1, 1, 1.25]) + BP[:, None]), np.zeros((N * 56, 3))); an = (GX[:, 5] * 6 + (GX[:, 6] * 26 + 4) * s0)[:, None, None]; K = AX[:, None]; GV = SHV * np.cos(an) + np.cross(np.broadcast_to(K, SHV.shape), SHV) * np.sin(an) + K * (SHV * K).sum(-1, keepdims=True) * (1 - np.cos(an)); GL.set(GV + GP[:, None], np.zeros((NG * 8, 3)))
        # the lamp: steady, one flash, two gasps, dead
        lk = 1. if t < HIT_ else (2.2 if t < HIT_ + .05 else max(0., 1.25 * math.exp(-(t - HIT_ - .05) * 9) - .12)); S1.data.energy = 70 * lk; S2.data.energy = 6 * lk; strength('bulbk', 9 * lk); strength('shade3', .95 * lk); FLASH.data.energy = 9 * max(0, 1 - (t - HIT_) / .16) if t >= HIT_ else 0; fill.data.energy = 26 + 10 * e(t, HIT_ + .05, DARK); KEY.data.energy = 26 * min(1, lk)
        kn_ = Matrix.Translation(LA + V((0, 0, .08)) + V((.34, -.30, .20)) * s0 * 2.2 - V((0, 0, 2.2)) * s0 * s0) @ Matrix.Rotation(-5.5 * s0, 4, (sd + up * .4).normalized()) @ Matrix.Translation(-LA - V((0, 0, .08)))
        for o in SHD: o.matrix_world = kn_ if t >= HIT_ else Matrix.Identity(4)
        ph(PH_[0], PH_[1])
        z_ = e(t, .1, 1.35); C0 = V((-.55, -4.6, 1.14)).lerp(V((-.46, -4.3, 1.10)), z_); T_ = V((-.58, .1, .98)).lerp(V((-.48, .05, .93)), z_); fov = 37.5 - 1.5 * z_
        return dict(cam=(tuple(C0), tuple(T_), fov), roll=0, shake=.030 * math.sin(70 * t) * math.exp(-max(0, t - HIT_) * 9) * (t > HIT_), air=dict(halos=[], sat=.96, top=.7, gain=1.18, blur=.3, focus=30), figs=dict(hero=h), after=lambda p_: fin(p_, t))
    PH_ = ((.20, -.36, .385), (0, 75 * D, .2))
    def fin(path_, t):
        im = Image.open(path_).convert('RGB'); W1, H1 = im.size; bpy.context.view_layer.update(); x, y = stick_stage.proj(LA + V((.05, -.05, .13))); 
        if t >= HIT_: im = sparks(im, (x * W1, y * H1), t - HIT_ + .02, W1 * .5, 90, 5, life=(.15, .5), spread=(-6.2, 0), grav=.9)
        im.save(path_)
    return upd
