"""GET UP! 0:12.8-0:21.6, second build. Frame 0 = the drop = reel frame 384. The fight of fight2.py on a new clock, plus what Anisagi asked for (28 Dec): a camera trick instead of black before the drop, pain that can be seen.
pre   -10- -1  the ring as it stands behind the paper: same men, same ridecam() as the cellar, so the tear fits to the pixel
slam    0- 35  the camera whips off the glove to the side; his head snaps and rolls straight back: he hardly felt it
ride   36- 71  into the ropes and out, 11 frames shorter
under  72-119, upper 120-167  as before, one beat earlier
kill  168-223  the punch that killed dad. On the hit the hall goes dark, only the ring lamp stays; the canvas under him turns into black water
sea   214-263  he breaks through it: curls up with the pain, hand on the ribs, a cramp, then one limb after the other lets go. Blood goes up, he goes down, the lamp (the only warm thing) gets small, dad comes into the picture
python fight3.py OUT draft|full i/n|i/nc [frames, counted from -10 = 0]"""
import fight2 as f2, train2 as t2
from fight2 import *
import fogfx
OFF = 10; END = 264 + OFF      # hook.main counts from 0
def old(f):
    if f < 36: return warp([(0, 0.), (3, 3.), (8, 8.), (13, 19.), (24, 35.), (31, 43.), (36, 47.999)], f)
    if f < 72: return warp([(36, 48.), (39, 51.), (47, 60.), (54, 70.), (62, 84.), (72, 95.99)], f)
    return f + 24
S0 = f2.slam(0)
def pre(f):
    h = dict(pu.state(min(0., warp(t2.RIDE, f + 384)))[0]); h['hit'] = None; g = dict(S0[1]); br = .004 * math.sin(f * .3); g['lean'] = g['lean'] + br * 100; return h, g
_state = f2.state
def state3(o): return pre(o) if o < 0 else _state(o)
f2.state = state3
class Duel3(Duel):
    def pose(s, a):
        if a >= 0: return super().pose(a)
        f2.state = lambda _: pre(a); J = super().pose(0); f2.state = state3; return J
    def gain(s, F): return s.air.get('gain', 1.) * K(F, (9, .66), (16, 1.))      # right in front of the lens his white head would burn out
    def rope(s, o): return super().rope(max(o, 0))
    def frame(s, F):
        f = F - OFF; o = old(f) if f >= 0 else f; J0 = s.pose(old(f - 1) if f >= 1 else f - 1); J = s.pose(o); s.cloths(o, J, J0); s.rope(o); [setattr(q, 'hide_render', o >= 165) for q in s.right]; [setattr(q, 'hide_render', o >= 96) for L in s.ropes for q in L.t + L.b]; s.kick.data.energy = max([28 * math.exp(-(f - t) * 1.1) for t in (0, 36, 96, 132) if 0 <= f - t < 5] or [0])
        if f >= 11: return s.cam(o)
        a = t2.ridecam(f + 384); w = K(f, (2, 0.), (11, 1.)); b = s.cam(max(o, 0)); k = .07 * math.exp(-max(f, 0) * .3) * (f >= 0); lo = V(a[0]).lerp(V(b[0]), w); lo.y -= .55 * math.sin(PI * w); return lo, V(a[1]).lerp(V(b[1]), w) + V((k * math.sin(f * 2.4), 0, k * math.cos(f * 2.9))), a[2] + (b[2] - a[2]) * w - 10 * math.exp(-max(f, 0) * .5) * (f >= 0) * (1 - w), a[3] + (b[3] - a[3]) * w
    def finish(s, F, p, zp):
        f = F - OFF
        if f < 0: far_(p, zp, 4.2, 6.0); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=.55); return
        super().finish(int(round(old(f))), p, zp)
KT = [(0, -.112), (12, -.098), (20, -.040), (24, 0.), (27, .010), (30, .060), (40, .205), (47, .345), (53, .455), (70, .60)]
class Kill3(Kill):
    T = KT
    def __init__(s, c):
        super().__init__(c); s.li = [(o, o.data.energy) for o in c.objects if o.type == 'LIGHT']; mx = max(e for _, e in s.li if _.data.type == 'SPOT'); s.li = [(o, e) for o, e in s.li if e < mx]
        s.key = light('SPOT', (-1.3, -.9, RH + 4.2), (-1.1, 0, RH + .3), 0, (1, .86, .62), .06, c, 34, .6)      # the ring lamp finds only him
        g = G('seaq', (.004, .012, .018), .13, .5); v = g.pos(True); s.al = g.m.node_tree.nodes['Principled BSDF'].inputs['Alpha']; g.set('Normal', g.bump(g.noise(g.scale(v, (1, 1, 1)), 5., 3), .25, .02)) if False else None; me = bpy.data.meshes.new('seaq'); me.from_pydata([(-4, -4, RH + .006), (4, -4, RH + .006), (4, 4, RH + .006), (-4, 4, RH + .006)], [], [(0, 1, 2, 3)]); me.materials.append(g.m); s.sea = bpy.data.objects.new('seaq', me); s.sea.pass_index = 999; c.objects.link(s.sea)
    def cam(s, F):
        g = F - OFF - 168; hk.Fall.T, k0 = hk.Fall.T, 0; h = max(0., g - 12); m = min(h, 18.); s.T = hk.Fall.T; lo, tg, fv, ro = hk.Fall.cam(s, m); del s.T; cr = K(g, (0, 0.), (12, 1.)); lo = V(lo) + V((.22 * (1 - cr), -.06 * (1 - cr), .05 * (1 - cr)))
        if h > 18: k = K(g, (29, 0.), (53, 1.)); hd = s.body(max(warp(KT, g), 0.))['hd']; lo = lo.lerp(V((-1.60, -2.75, RH + .24)), k); tg = V(tg).lerp(V((hd.x + .52, 0, max(hd.z - .05, RH + .16))), K(g, (29, 0.), (40, .7), (53, 1.))); fv = 56 + 3 * k - 8 * math.exp(-(g - 24) * .22); ro = 7 - 15 * k
        return lo, tg, fv, ro
    def gain(s, F): g = F - OFF - 168; return hk.Fall.gain(s, g - 12) * (1 - .25 * K(g, (26, 0.), (44, 1.)))
    def frame(s, F):
        g = F - OFF - 168; a = warp(KT, g); cam_ = s.cam(F); J0 = s.pose(warp(KT, g - 1) if g > 24 else a - .035); J = s.pose(a); s.cd.put(J[0], J0[0]); s.cg.put(J[1], J0[1]); k = K(g, (25, 0.), (42, 1.)); [setattr(o.data, 'energy', e * (1 - .80 * k)) for o, e in s.li]; s.key.data.energy = 900 * k; w = K(g, (30, 0.), (47, 1.)); s.sea.hide_render = w <= 0; s.al.default_value = .96 * w; return cam_
    def finish(s, F, p, zp):
        g = F - OFF - 168; a = warp(KT, g); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=.45 * (1 - .6 * K(g, (25, 0.), (42, 1.)))); depth_(p, zp); k = K(g, (25, 0.), (50, 1.))
        if a > 0:
            H = s.body(min(a, .06))['hd']; C = H + V((.17, -.05, -.01)); T = min(a, .30) + .004; spray([(H + V((-.08, 0, .10)), (-1, -.15, .75), 560, 9., .40, 0), (H + V((0, 0, .14)), (-.4, -.2, 1), 280, 5.5, .50, 0), (C + V((-.04, -.12, -.03)), (-1, -.25, .30), 260, 6.5, .40, 1)], T)(p)
            hd = V(s.body(a)['hd']); [spray([(hd + V((.10, -.13, -.02)), (.5, -.2, .6), 26, 2.0, .45, 1)], .02 + ((g + 3 * j) % 9) / 30, seed=int((g + 3 * j) // 9) * 3 + j, mist=0.)(p) for j in range(3) if g > 28]      # it keeps running while he falls
        if g >= 50: W_ = V((-1.05, -.05, RH + .02)); spray([(W_ + V((x, -.10, 0)), (sx, -.35, 1.5), 520, 6., .34, 0) for x, sx in ((-.35, -.7), (.05, -.1), (.45, .5))], .008 + (g - 49) * .026, seed=9, mist=1.6)(p)
        if k > 0: im = Image.open(p).convert('RGB'); a_ = np.asarray(im, np.float32) / 255; y = a_.mean(2, keepdims=True); a_ = a_ * (1 - .35 * k) + .35 * k * y * np.array((.62, 1.02, 1.12)); Image.fromarray((np.clip(a_, 0, 1) * 255).astype(np.uint8)).save(p)
# ---------- under water
import drown as dr
HZ = dr.HZ
def sink(f):
    """f = 214..263. in: thrown wide open by the fall. 224-240 he folds round the blow, hand on the ribs, knees up, a cramp. Then the near arm, the legs, the far arm let go"""
    q = lambda *k: K(f, *k); cr = math.exp(-abs(f - 238) * .5) * 1.; z = q((214, 1.55), (222, .92, 'o'), (240, .50), (263, .02, 'l')); b = dict(lean=q((214, -84.), (224, -72.), (236, -44. ), (263, -62.)) + 7 * cr, nk=q((214, -20.), (222, -34.), (234, 34.), (242, 30.), (263, -62.)) + 10 * cr, tw=14, nth=q((214, 98.), (222, 118.), (235, 146.), (243, 138.), (263, 112.)), nkn=q((214, 10.), (224, 40.), (235, 112.), (243, 96.), (263, 16.)), fth=q((214, 104.), (222, 126.), (236, 138.), (248, 130.), (263, 128.)), fkn=q((214, 20.), (224, 50.), (236, 100.), (248, 90.), (263, 58.)), ntoe=70, ftoe=65)
    r = V((.17, 0, HZ - .10 + z)); O = V((.07, 0, HZ + z)); hip, n, hd = pu.tor(dict(x=r.x, y=0., z=r.z - RH, lean=b['lean'], nk=b['nk']), 1, 1.); fr = V((math.cos(b['lean'] * D), 0, -math.sin(b['lean'] * D))); up_ = (n - hip).normalized()
    ribs = hip.lerp(n, .52) + fr * .20 + V((0, -.13, 0)); face = hd + fr * .13 + V((0, .12, 0)) - up_ * .02; w1 = q((220, 0.), (230, 1.)); l1 = q((243, 0.), (260, 1.)); l2 = q((250, 0.), (263, 1.)); fl = V((n.x - .16, -.32, n.z + .50)); ff = V((n.x + .14, .32, n.z + .48))
    nh = fl.lerp(ribs, w1).lerp(O + V((-.24, -.30, .98)) - V((0, 0, .06)), l1); fh = ff.lerp(face, q((222, 0.), (233, 1.))).lerp(O + V((-.98, .30, .46)), l2); return b, r, nh + V((.012 * cr, 0, .02 * cr)), fh
class Sea:
    air = dict(focus=60, blur=0, top=1., sat=1.1, gain=1.25)
    def __init__(s, c):
        s.sm = None; old_ = set(); M0 = dr.Man; keep = []
        def man_(*a, **k): h = M0(*a, **k); keep.append(h); return h
        dr.Man = man_; REC.clear(); [MATS.pop(k) for k in list(MATS) if k.startswith(('son', 'dad', 'gl'))]; s.d = dr.build(c); dr.Man = M0; s.h, s.dad = keep; s.cd = Cloth(1., 1., 5., True) if False else None; s.G = REC[:]; REC.clear(); s.big = [(o, o.data.energy) for o in c.objects if o.type == 'LIGHT']; s.big[0][0].data.color = (1, .86, .62); s.ch = Cloth.__new__(Cloth); s.ch.G, s.ch.a = s.G[:len(s.G) // 2], (1., 1., 5., True)
        for m in bpy.data.materials:
            if m.name.startswith('canvasm'): pass
    def pose(s, f): b, r, nh, fh = sink(f); return (s.h.pose(P(**b), (r.x, 0), 0, rz=r.z, nh=tuple(nh), fh=tuple(fh)),)
    def cam(s, f): u = K(f, (214, 0.), (263, 1.)); b, r, *_ = sink(f); z = r.z + .10; e = K(f, (214, .10), (226, .0), (240, .02), (263, -.42)); return V((.10 + .10 * math.sin(f * .05), -3.25 - .55 * u, z + e + .05)), V((.10 - .10 * u, 0, z + e)), 54 + 2 * u, -8 + 6 * u + 1.2 * math.sin(f * .12)
    def frame(s, F): f = F - OFF; J0 = s.pose(max(214, f - 1)); P0 = {k: V(v) for k, v in J0[0].items() if hasattr(v, '__len__') and len(v) == 3}; s.J = s.pose(f)[0]; s.ch.put(s.J, P0, .8, .02); return s.cam(f)
    def finish(s, F, p, zp): water(p, zp, F - OFF, s.J)
def hist(f, part):
    b, r, nh, fh = sink(max(214, f)); hip, n, hd = pu.tor(dict(x=r.x, y=0., z=r.z - RH, lean=b['lean'], nk=b['nk']), 1, 1.); fr = V((math.cos(b['lean'] * D), 0, -math.sin(b['lean'] * D)))
    return {'nose': hd + fr * .15 + V((0, -.08, 0)), 'ribs': hip.lerp(n, .52) + fr * .15 + V((0, -.12, 0)), 'nh': nh, 'fh': fh, 'head': hd}[part]
def water(p, zp, f, J):
    """dark cold water. The ring lamp above the surface is the only warm thing and gets smaller. Everything here moves: shafts wander, bubbles and blood start where he was and rise while he sinks away from them"""
    from filmburn import _fbm, _cells
    B_ = dr.blur; im = Image.open(p).convert('RGB'); W, H = im.size; a = (np.asarray(im, np.float32) / 255) ** 2.2; z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); u = W / 1080; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / W; hh = yy / H; t = (f - 214) / 30; dn = K(f, (214, 0.), (263, 1.))
    SURF = HZ + 1.75; lx, ly = proj(V((.05, 1.6, SURF + .25))); ly = ly * H / W; ly = max(ly, .055); far = np.clip(z - 3.3, 0, 9)[..., None]; a = a * np.exp(-far * np.array((.42, .33, .28))) * np.exp(-np.clip(hh - .50, 0, 1)[..., None] * np.array((1.6, 1.0, .8)))
    dl = np.hypot(x - lx, y - ly); fogc = np.array((.002, .010, .018)) + np.exp(-(dl / .50) ** 1.3)[..., None] * (np.array((.060, .070, .055)) * (1 - .55 * dn) + np.array((.0, .030, .055))); a = a + fogc * (1 - np.exp(-far * .55)) + fogc * .10; bh = B_(np.clip((z - 4.1) / .5, 0, 1), 1.2 * u)
    an = np.arctan2(x - lx, y - ly + .06); R = np.random.default_rng(6); g0, g1 = [B_(R.random(120).astype(np.float32), 1.) for _ in (0, 1)]; g0 = np.interp(np.arange(120) + 2.2 * math.sin(t * 1.3), np.arange(120), g0); g1 = np.interp(np.arange(120) - 3. * math.sin(t * .9), np.arange(120), g1); q = np.interp(an.ravel(), np.linspace(-1.6, 1.6, 120), (g0 + g1) / 2).reshape(an.shape); q = np.clip((q - .44) / .16, 0, 1); sh = q * np.exp(-(an / .55) ** 2) * np.exp(-dl / .80); wc = np.array((.30, .27, .19)) * (1 - .5 * dn) + np.array((.02, .13, .20)); a += (sh * (.25 + .75 * bh))[..., None] * wc
    n0 = np.roll(_fbm(W, H, 11, 5, 5), (int(26 * t * u * 4), int(40 * t * u * 4)), (0, 1)) - .5; k = 1.25 - .60 * dn; sx = x - lx + n0 * .10; sy = y - ly + n0 * .05; disc = np.exp(-((sx / (.095 * k)) ** 2 + (sy / (.042 * k)) ** 2) ** 1.6); gl = np.exp(-dl / (.10 * k)) * .55 + np.exp(-dl / (.27 * k)) * .26; a += (disc * bh)[..., None] * np.array((1.35, 1.10, .72)) + gl[..., None] * np.array((.95, .70, .38)) * (1 - .25 * dn)
    d1, d2, _ = _cells(W, H, 620, 9); cs = np.roll(B_(np.exp(-(d2 - d1) / .0045), 1.4 * u), (int(34 * math.sin(t * 1.7) * u * 2), int(60 * t * u * 2)), (0, 1)); body = B_(((z > 2.) & (z < 4.4)).astype(np.float32), 1.5 * u) * np.clip(1.15 - hh * 1.1, 0, 1); a *= 1 + (cs * body * 1.2)[..., None] * np.array((1., 1., .9))
    Bd = np.zeros((H, W), np.float32)      # blood: each puff stays where it left him, rises slowly, spreads
    for part, k0, ph in (('nose', 1., 0.), ('ribs', .8, 2.)):
        for j in range(0, 170):
            age = j * .22
            if f - age < 215: break
            s_ = age / 30; P0 = hist(f - age, part) + V((.030 * math.sin(j * .19 + ph) * min(1, s_ * 2) + .10 * s_, 0, .13 * s_ + .16 * s_ * s_)); X, Y = proj(P0); Y *= H / W; w = .0055 + .030 * s_ ** .8; x0, x1, y0, y1 = [int(max(0, v * W)) for v in (X - 3 * w, X + 3 * w, Y - 3 * w, Y + 3 * w)]; Bd[y0:y1, x0:x1] += k0 * np.exp(-((x[y0:y1, x0:x1] - X) ** 2 + (y[y0:y1, x0:x1] - Y) ** 2) / w ** 2) * .16 / (1 + 4 * s_)
    nz = np.roll(_fbm(W, H, 15, 14, 5), int(20 * t * u * 2), 0); Bd = np.clip(np.clip(Bd * (.30 + 1.2 * nz), 0, 1) * 1.6, 0, .93)[..., None]; a = a * (1 - Bd) + Bd * np.array((.20, .004, .007)); a = np.clip(a, 0, 4); a = a / (1 + np.maximum(0, a - .7) * .8); a = np.clip(a, 0, 1) ** (1 / 2.2); add = np.zeros((H, W, 3), np.float32)
    def bub(X, Y, q, k, soft=0.):
        m = int(q * 1.4 + 4 + soft * 3); x0, x1, y0, y1 = int(max(0, X - m)), int(min(W, X + m)), int(max(0, Y - m)), int(min(H, Y + m))
        if x1 <= x0 or y1 <= y0: return
        dx, dy = (xx[y0:y1, x0:x1] - X) / q, (yy[y0:y1, x0:x1] - Y) / q; rr_ = np.hypot(dx, dy); e = max(.10, 1.1 / q) + soft / q; add[y0:y1, x0:x1] += ((np.exp(-((rr_ - .92) / e) ** 2) * (.30 + .55 * np.clip(-dy, 0, 1) + .15 * np.clip(dy, 0, 1)) + np.exp(-(((dx + .38) / .20) ** 2 + ((dy + .42) / .14) ** 2)) * 1.1) * k)[..., None] * np.array((.80, .95, .95))
    r = random.Random(4)
    for i in range(420):      # a burst of air when he breaks through, a second one when the cramp takes his breath, then almost none
        c_ = r.random(); t0 = 214 + 7 * r.random() ** 1.5 if c_ < .55 else r.gauss(238, 2.2) if c_ < .85 else r.uniform(222, 263); part = r.choice(('nose', 'nose', 'nh', 'fh', 'ribs')); s_ = (f - t0) / 30; j1, j2, v, sz, ph = r.gauss(0, .10), r.gauss(0, .10), r.uniform(.45, 1.1), r.random() ** 4, r.uniform(0, 6)
        if c_ >= .55: part, j1, j2 = 'nose', j1 * .35, j2 * .35
        if s_ < 0: continue
        P0 = hist(t0, part) + V((j1 + .03 * math.sin(s_ * 9 + ph), 0, j2 + v * s_))
        if P0.z > SURF: continue
        X, Y = proj(P0); bub(X * W, Y * H, (1.8 + 12 * sz) * u * 1.05, r.uniform(.35, .95))
    for i in range(150): X, Y, q = (r.uniform(0, 1) + .02 * math.sin(t + i)) * W, ((r.uniform(0, 1.3) - t * r.uniform(.10, .22)) % 1.0) * H, r.uniform(.6, 1.9) * u; m = int(q * 3 + 1); x0, x1, y0, y1 = int(max(0, X - m)), int(min(W, X + m)), int(max(0, Y - m)), int(min(H, Y + m)); add[y0:y1, x0:x1] += (np.exp(-((xx[y0:y1, x0:x1] - X) ** 2 + (yy[y0:y1, x0:x1] - Y) ** 2) / q ** 2) * r.uniform(.05, .28))[..., None] * np.array((.7, .9, .95))
    if f < 226: n_ = _fbm(W, H, 21, 9, 5); a = 1 - (1 - a) * (1 - np.clip((n_ - .42) * 2.4 * K(f, (214, 1.), (226, 0.)), 0, .8)[..., None] * np.array((.62, .80, .85)))      # foam
    a = 1 - (1 - a) * (1 - np.clip(add, 0, 1)); g = B_(np.clip(a.max(2) - .72, 0, 1), 16 * u); a = a + g[..., None] * np.array((.55, .50, .40)); v = np.hypot((x - .5) * 1.05, hh - .44); a *= (1.05 - .75 * np.clip((v - .30) / .38, 0, 1) ** 1.3)[..., None]; hb = 1 - .07 * max(math.exp(-((f - q_) / 3.2) ** 2) for q_ in (226, 240, 257)); a = a * hb + np.random.default_rng(f).normal(0, .007, (H, W, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
hk.SHOTS = SHOTS = dict(duel=(Duel3, 0, 168 + OFF), kill=(Kill3, 168 + OFF, 224 + OFF), sea=(Sea, 214 + OFF, END)); hk.END = END
if __name__ == '__main__': hk.main()
