"""GET UP! 0:07.6-0:12.8, second build (Anisagi 28 Dec: the punches look weak, show sweat and blood, hands in blood, trained to death; no black screen before the drop). Frames of the reel, 12 a beat.
power  228-275  dad's gloves: a full punch on every beat, from the feet; the sack folds round the fist and is thrown at the camera
blood  276-311  another night: bare taped hands, soaked red, a hit on every half beat, every one leaves a print on the giant's picture
death  312-347  the last wild one folds the sack, then he hangs on it, legs shaking, blood and sweat run off him; face to face with the giant he shoves him away
ride   348-383  the sack swings back at him, dad's glove goes: the camera rides behind it into the paper (377); tear() of part2_join.py lays the ring open behind it
python train2.py OUT draft|full i/n|i/nc [frames]"""
import train as t1
from train import *
from warkit import battered
SX = .32; TOP = RH + 3.12; ZC = RH + 1.47; HERE = os.path.dirname(os.path.abspath(__file__))
H1 = [(228, 1), (240, -1), (252, 1), (264, -1)]; H2 = [(276 + 6 * i, 1 if i % 2 == 0 else -1) for i in range(6)]; H3 = [(312, 1)]; ALL = H1 + H2 + H3
RIDE = [(346, -1.), (359, -.167), (365, -.10), (377, -.012), (384, 0.)]
def sim(hits, f0, f1, k, w2, dmp, a0=0., v0=0.):
    a, v, A = a0, v0, {}
    H = dict(hits)
    for i in range((f1 - f0) * 8 + 8):
        f = f0 + i / 8; d = 1 / 240
        if i % 8 == 0: A[int(f)] = a
        if i % 8 == 0 and int(f) in H: v = max(v, 0) * .3 + k
        v += (-w2 * a - dmp * v) * d; a += v * d
    return A
S1 = sim(H1, 222, 280, 1.30, 26., 2.6); S2 = sim(H2, 270, 316, .42, 40., 5., .02); S3 = sim(H3, 306, 340, 1.5, 20., 4.2, .06)
def sway(f):
    def g(A, f): i = int(math.floor(f)); u = f - i; return A[i] + (A.get(i + 1, A[i]) - A[i]) * u
    if f < 276: return g(S1, max(222, f))
    if f < 312: return g(S2, f)
    if f < 318: return g(S3, f)
    if f < 348: return K(f, (318, g(S3, 318)), (324, .085), (336, .075), (338, .06), (348, .34))
    return K(f, (346, .30), (352, .36), (377, -.125, 'l'), (384, -.10))
def fold(f):
    """how deep he is in the sack, metres: there on the frame of the hit, slow to leave"""
    k = 0.
    for h, s in ALL + [(377, 1)]:
        if h <= f < h + 14: k = max(k, {**{q: .085 for q, _ in H1}, 312: .11}.get(h, .05) * K(f - h, (0, .75), (1, 1.), (3, .9), (13, 0.)))
    if 322 <= f < 340: k = max(k, .035)
    return k
def axis(f, z):
    """middle line of the sack at height z: it swings, and it folds round the fist while its ends lag behind"""
    a = sway(f); L = TOP - z; q = fold(f); last = max([h for h, _ in ALL if h <= f] or [0]); lag = .10 * math.exp(-(f - last) * .20) * (f - last > 0) * (1 if f < 276 or 312 <= f < 330 else .4); return V((SX + L * math.sin(a) + 1.5 * q * math.exp(-((z - ZC) / .20) ** 2) - lag * max(0., (ZC - z) / .5) ** 1.5, .03, TOP - L * math.cos(a)))
def skin_at(f, z=ZC, y=0.): c = axis(f, z); return V((c.x - .235 + .9 * fold(f) * .35, c.y + y, z))
def splat(seed, r=.055):
    """a print of a bloody fist: ragged, with two runs going down"""
    rn = random.Random(seed); P_ = []; dr = [rn.uniform(-2.0, -1.1) for _ in range(2)]
    for i in range(64):
        a = i / 64 * 2 * PI - PI; q = r * (1 + .16 * math.sin(3 * a + seed) + .12 * math.sin(7 * a + 2 * seed) + rn.uniform(-.025, .025)); u, v = q * math.cos(a), q * math.sin(a)
        for d in dr:
            if abs(a - d) < .10: v -= .045 * (1 - abs(a - d) / .10) + .015 * (seed % 3)
        P_.append((u, v))
    return P_
class Sack:
    """a sack that can fold: rebuilt every frame from axis(), with the giant's poster and the blood prints lying on the leather"""
    NZ, NA = 44, 40
    def __init__(s, c, prints=0, pa=-22.):
        s.m = cloth('sackm', (.20, .13, .075)); s.tp = mat('tapeb', (.42, .36, .28)); s.pa = pa * D + PI; s.o = s.mesh(c, 'sack', s.NZ, s.NA, s.m, 66)
        s.tb = [s.mesh(c, 'sackt%d' % i, 3, s.NA, s.tp, 66) for i in (0, 1)]; from PIL import Image as I_; s.po = s.mesh(c, 'poster', 16, 12, st.picture('posterg', I_.open(HERE + '/assets/poster_giant.jpg'), .75, .02), 62, uv=True, closed=False)
        ir = metal('iron', (.07, .075, .09), .35, .1); s.ch = Limb(8, ir, c, 6); bl = gloss('bloodp', (.075, .0015, .002), .16, .4); s.sp = []
        for i in range(prints): me = bpy.data.meshes.new('pr%d' % i); q = splat(i * 7 + 3, .024 + .016 * ((i * 5) % 3) / 2); me.from_pydata([(0, 0, 0)] + [(0, 0, 0)] * 64 + [(0, 0, 0)] * 64, [], [(0, 65 + j, 65 + (j + 1) % 64) for j in range(64)] + [(65 + j, 1 + j, 1 + (j + 1) % 64, 65 + (j + 1) % 64) for j in range(64)]); me.materials.append(bl); o = bpy.data.objects.new('pr%d' % i, me); o.pass_index = 62; c.objects.link(o); s.sp.append((o, q))
    def mesh(s, c, n, nz, na, m, idx, uv=False, closed=True):
        W = na if closed else na + 1; vs = [(0, 0, 0)] * ((nz + 1) * W); fs = [(j * W + i, j * W + (i + 1) % W, (j + 1) * W + (i + 1) % W, (j + 1) * W + i) for j in range(nz) for i in range(na)]
        if closed and nz > 10: fs += [tuple(range(W))[::-1], tuple(nz * W + i for i in range(W))]
        me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs)
        if uv: U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % W) / na, (l.vertex_index // W) / nz)) for l in me.loops]
        me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(n, me); o.pass_index = idx; c.objects.link(o); return o
    def at(s, f, z, a, out=0.):
        ax_ = axis(f, z); q = fold(f); z0, z1 = RH + .93, RH + 2.05; e = min(1., max(0., (z - z0) / .07), max(0., (z1 - z) / .07)); r = .23 * (.72 + .28 * math.sqrt(max(0., 1 - (1 - e) ** 2))) + out; d = max(0., -math.cos(a)); r -= .95 * q * math.exp(-((z - ZC) / .105) ** 2) * d ** 5; r += .30 * q * (math.exp(-((z - ZC - .24) / .11) ** 2) + math.exp(-((z - ZC + .24) / .11) ** 2)) * d ** 2
        r += .006 * math.sin(z * 37 + 3 * math.sin(a * 2)) * math.exp(-((z - ZC) / .30) ** 2) * min(1., .12 + q / .05); return ax_ + V((r * math.cos(a), r * math.sin(a), 0))
    def put(s, f, shown=99):
        w = lambda o, P_: (o.data.vertices.foreach_set('co', [k for p in P_ for k in p]), o.data.update()); z0, z1 = RH + .93, RH + 2.05
        w(s.o, [s.at(f, z0 + (z1 - z0) * j / s.NZ, i / s.NA * 2 * PI) for j in range(s.NZ + 1) for i in range(s.NA)])
        for o, (a, b) in zip(s.tb, ((RH + 1.00, RH + 1.055), (RH + 1.92, RH + 1.975))): w(o, [s.at(f, a + (b - a) * j / 3, i / s.NA * 2 * PI, .004) for j in range(4) for i in range(s.NA)])
        hw = .185 / .235; w(s.po, [s.at(f, ZC - .30 + .56 * j / 16, s.pa - hw + 2 * hw * i / 12, .007) for j in range(17) for i in range(13)]); t = axis(f, z1); s.ch.put([V((SX, .03, TOP + .2)).lerp(t, i / 7) for i in range(8)], .013)
        rn = random.Random(5)
        for i, (o, q) in enumerate(s.sp):
            on = i < shown; o.hide_render = not on; ca, cz = s.pa + rn.uniform(-.55, .30), ZC + rn.uniform(-.10, .13)
            if on: w(o, [s.at(f, cz, ca, .014)] + [s.at(f, cz + v, ca + u / .235, .0085) for u, v in q] + [s.at(f, cz + v * .8, ca + u * .8 / .235, .014) for u, v in q])
def stance(f, hits, clos=False):
    """every hit from the feet: he sinks and winds up until the fist is far behind him, then hips, shoulders, arm, all in 4 frames, and he goes on through the sack"""
    n = 5 if clos else 7; P0 = [h for h, _ in hits]; near = min(hits, key=lambda h: abs(f - h[0] - 1)); tw = [(hits[0][0] - 9, 40. * hits[0][1])]
    if hits[0][0] in (228, 276, 312): tw = [(hits[0][0] - 6, -70. * hits[0][1])]
    A = 46. if clos else 74.
    for h, s in hits: g = 2.5 if clos else 4.; tw += [(h - g, -A * s, 'o'), (h, .82 * A * s, 'i'), (h + (1. if clos else 2.5), A * s, 'o')]
    dn = nx = 0.
    prv = [h for h, _ in hits if h <= f]; nxt = [h for h, _ in hits if h > f]; since = f - prv[-1] if prv else 9.; to = nxt[0] - f if nxt else 99.
    coil = K(to, (0., 0.), (3.5, 1.), (7., .7), (12., 0.)) if nxt else 0.; hit = K(since, (0., 1.), (3., .9), (9., 0.)) if prv else 0.; k = .45 if clos else 1.
    sk = skin_at(f); reach = .83 if not clos else .62; x = min(sk.x - reach, -.24) - .20 * coil * k + .06 * hit * k; b = dict(x=x, y=-.10, z=.78 - .13 * coil * k + .02 * hit, lean=13 + 5 * coil + 17 * hit * k, nk=-6 - 14 * hit * k + 6 * coil, tw=K(f, *tw), ntoe=-30 * hit, nf=(x - .36 + .04 * coil, 0.), ff=(-.50, .0))
    xh = [(h, min(skin_at(h).x - reach, -.24) + .06 * k) for h, _ in hits]; g = 2.5 if clos else 5.      # he steps into every one: front foot with the fist, back foot after it
    if clos: b['ff'], b['nf'] = (-.46, 0.), (-.96, 0.)
    else:
        kf, kn, lf, ln = [(xh[0][0] - 1, xh[0][1] + .22)], [(xh[0][0] - 1, xh[0][1] - .30)], 0., 0.
        for h, v in xh[1:]: kf += [(h - g, kf[-1][1]), (h - 1, v + .22)]; kn += [(h - 1, kn[-1][1]), (h + 4, v - .30)]; lf += math.sin(PI * K(f, (h - g, 0., 'l'), (h - 1, 1., 'l'))); ln += math.sin(PI * K(f, (h - 1, 0., 'l'), (h + 4, 1., 'l')))
        b['ff'], b['nf'] = (K(f, *kf), .06 * lf), (K(f, *kn), .05 * ln)
    _, nk, hd = tor(b, 1, 1.); T_ = b['tw'] * D
    for q, sg in (('nh', 1), ('fh', -1)):
        mine = [h for h, s in hits if s == sg]; sh = nk + V((-.09 * math.sin(T_) * -sg * 1., -.10 * sg * abs(math.cos(T_)) - .0, -.06)); guard = hd + V((.23, -.14 * sg, -.15)); back = sh + V((-.40 if not clos else -.20, -.16 * sg, -.24 if not clos else -.08))
        p = [h for h in mine if h <= f]; nx = [h for h in mine if h > f]; tn = nx[0] - f if nx else 99.; sp = f - p[-1] if p else 99.; go = 3. if not clos else 2.2; per = 24 if not clos else 12
        C = skin_at(f, ZC + (.05 if sg > 0 else -.02), -.045 * sg) + V((-.055 if clos else -.13, 0, 0)); cb = K(tn, (go, 1.), (go + (4.5 if not clos else 3.), 0.)); rest = guard.lerp(back, cb)
        if tn <= go: u = K(tn, (0., 1.), (go, 0.)) ** 1.5; w = 4 * u * (1 - u); h_ = back.lerp(C, u) + V((0, -.08 * sg * w, -.04 * w))
        elif sp < (9 if not clos else 5): u = K(sp, (2.5 if not clos else 1., 1.), (9. if not clos else 5., 0.)); h_ = rest.lerp(C, u)
        else: h_ = rest
        b[q] = h_
    return b
def hang(f):
    """he has nothing left: he falls against the sack, his head beside the giant's, the arms slide down, the knees shake; then he shoves him away"""
    q = lambda *k: K(f, *k); s0 = stance(min(f, 318), H3); u = q((316, 0.), (322, 1.)); br = math.sin((f - 318) * .62) * q((318, 0.), (324, 1.)) * q((334, 1.), (338, 0.)); kn = .010 * math.sin(f * 2.7) * q((320, 0.), (325, 1.)); sh = q((335, 0.), (340, 1., 'i')); sk = skin_at(f, RH + 1.55); e = dict(x=sk.x - .43 - .16 * sh, y=-.10, z=.735 + .010 * br + kn, lean=19 + 1.5 * br + 3 * sh, nk=6 - 14 * sh + 2 * br, tw=-14 + 14 * sh)
    e['nf'], e['ff'] = (e['x'] - .34, 0.), (s0['ff'][0], 0.); e['ntoe'] = -20.; b = {}
    for k in ('x', 'y', 'z', 'lean', 'nk', 'tw', 'ntoe'): b[k] = s0[k] + (e[k] - s0[k]) * u
    b['nf'] = (min(s0['nf'][0] + (e['nf'][0] - s0['nf'][0]) * u, s0['nf'][0] + 9), .03 * math.sin(PI * u)); b['ff'] = (s0['ff'][0], 0.); _, nk, hd = tor(b, 1, 1.)
    sl = q((322, 0.), (334, 1.)); up = q((334, 0.), (337, 1.)); fr = skin_at(f, RH + 1.30)
    N_ = V((sk.x + .06, -.25, RH + 1.56 - .20 * sl)); F_ = V((sk.x + .06, .30, RH + 1.62 - .10 * sl)); pn = V((fr.x - .085, -.16, RH + 1.20)); pf = V((fr.x - .085, .16, RH + 1.20)); far = nk + V((.47, -.10, -.02)); farf = nk + V((.47, .14, 0))
    if f > 340: pn, pf = pn.lerp(far, q((340, 0.), (342, 1.))), pf.lerp(farf, q((340, 0.), (342, 1.)))
    b['nh'] = V(s0['nh']).lerp(N_.lerp(pn, up) + V((.06, -.17, -.05)) * (4 * up * (1 - up)) ** .5, u); b['fh'] = V(s0['fh']).lerp(F_.lerp(pf, up), u); return b
def state(f):
    if f < 276: return stance(f, H1)
    if f < 312: return stance(f, H2, True)
    if f < 348: return stance(f, H3) if f <= 316 else hang(f)
    h = pu.state(warp(RIDE, f))[0]; h.pop('C', None); return h
def ridecam(F):
    """right behind dad's glove, the giant's face in front of it. The same words for the cellar (to 383) and the ring (from 374)"""
    g = V(pu.state(min(0., warp(RIDE, F)))[0]['nh']); u = K(F, (362, 0.), (384, 1.)); jit = .006 * u; tg = V((.10, .02, RH + 1.66)); lo = g + V((-.58 + .06 * u, -.56 + .06 * u, .20 + .06 * u)); return lo + V((0, jit * math.sin(F * 2.3), jit * math.cos(F * 3.1))), tg, 74 - 20 * u, -14 + 10 * u
class Cell:
    air = dict(focus=60, blur=0, top=.9, sat=1.12, gain=1.25); hits = H1; gl = True; soak = 0.; blood = 0.; prints = 0; vest = (.62, .15, .012); pa = 30.
    def __init__(s, c):
        S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; q = cellar(c); s.lamps = [o for o in c.objects if o.type == 'LIGHT']; s.h = Man(c, 'son', SON); REC.clear(); f0 = {H1[0][0]: 228, 276: 276, 312: 313}.get(s.hits[0][0], 348) if s.hits else 350; s.wr = [Wrap(c), Wrap(c)]; Jh = s.pose(f0)[0]; dirty(c, 'son', SON, 1.5, .25 + .55 * s.blood); leather(c, 'glson', RED_GLOVE)
        dress_man(c, 'son', s.h, Jh, s.vest, (.030, .030, .042), (.70, .66, .58), (0, 0, 0), True, 0., 1., 1., .55 * s.blood, gloss('sonunder', mul(s.vest, .55), .8, .05), True); s.cd = Cloth(1., 1., 1., True); vm = next(m for m in bpy.data.materials if m.name.startswith('sonvest'))
        for m in bpy.data.materials:      # soaked: darker, and it shines
            if m.name.startswith(('sonvest', 'sonslv')) and s.soak: b = m.node_tree.nodes['Principled BSDF'].inputs; b['Coat Weight'].default_value = .5 * s.soak; b['Coat Roughness'].default_value = .22; b['Sheen Weight'].default_value = 0.
        tb = battered('tapeblood', (.80, .60, .36), dirt=.25, blood=.62, mudc=(.05, .01, .01), rough=.35, obj_=True) if s.blood else None; bw = gloss('bloodw2', (.12, .002, .004), .12, .3)
        if tb:
            for w in s.wr: w.p.data.materials[0] = tb; [o.data.materials.__setitem__(0, bw if k == 2 else tb) for k, o in enumerate(w.b)]
        for w in s.wr: [setattr(o, 'hide_render', s.gl) for o in w.objs]
        for g in s.h.g.values(): [setattr(o, 'hide_render', not s.gl) for o in g.objs]
        s.kn = [[new(ball(), bw, c, s.wr[i].p.pass_index) for _ in range(4)] for i in (0, 1)] if tb else []; s.cap = [new(ball(), vm, c, s.h.a.trunk.o.pass_index) for _ in 'nf']; s.sack = Sack(c, s.prints, s.pa); rn = random.Random(8); s.runs = [[Limb(6, bw, c, 999) for _ in range(3)] for _ in 'nf'] if s.blood else []
        s.dr = [new(ball(), bw, c, 999) for _ in range(12)] if s.blood else []; s.fl = []
        if s.blood:      # the floor under him has seen it for weeks
            for i in range(26): o = new(ball(), bw, c, 999); q_ = rn.uniform(.008, .034); o.matrix_world = Matrix.Translation((rn.gauss(-.25, .30), rn.gauss(-.12, .24), RH + .001)) @ Matrix.Diagonal((q_ * rn.uniform(.8, 1.5), q_, .0022, 1))
        s.m = None
        if s.hits is H1 or s.hits is H3: s.m = mom(c, True); s.m.pose(P(lean=3, nk=10 + 14 * (s.hits is H3), nth=2, nkn=2, fth=-2, fkn=2), (3.62, .92), PI - .1, nh=(3.50, .66, RH + .86), fh=(3.52, 1.18, RH + .86), rz=RH + .80)
        mi = fogfx.Mist(density=.12, low=(1.0, .10), tint=(.008, .010, .018), far=9., n=getattr(s, 'slices', 16), seed=4, base=RH); L = [fogfx.source((-.15, -.25, RH + 3.1), (1, .84, .62), 1.5, to=(-.3, 0, RH), ang=60)] + [fogfx.source(a, (.40, .58, 1), .75, to=t, ang=34) for a, t in q] + [fogfx.source((4.0, 1.02, RH + 1.5), (.7, .82, 1), 1.0, to=(0, .1, RH + .6), ang=60)]; s.A = dict(pre=[mi.grab], post=[lambda p: mi.paint(p, NOW['t'], L, ())])
    def pose(s, f):
        b = state(f); p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **pu.legs((b['x'], b['z']), b['nf'], b['ff'], .002, 1.))
        if b.get('ntoe'): p['ntoe'] = b['ntoe']
        J = s.h.pose(p, (b['x'], b['y']), .002, rz=RH + b['z'], nh=tuple(b['nh']), fh=tuple(b['fh'])); [w.put(J[k + 'h'], J[k + 'e'], 1.08) for w, k in zip(s.wr, 'nf')]; return (J,)
    def frame(s, f):
        J0 = s.pose(max(f - 1, s.f0)); P0 = {k: V(v) for k, v in J0[0].items() if hasattr(v, '__len__') and len(v) == 3}; J = s.pose(f)[0]; s.cd.put(J, P0, .8, .01 * math.sin(f * .8)); [at(o, V(J[k + 's']) + V((-.008, 0, 0)), .066) for o, k in zip(s.cap, 'nf')]; s.sack.put(f, s.shown(f))
        for L, k in zip(s.runs, 'nf'):      # blood runs from the tape down to the elbow
            h, e = V(J[k + 'h']), V(J[k + 'e']); d = (e - h).normalized(); sd = d.cross(V((0, 0, 1))).normalized(); up = sd.cross(d)
            for i, l in enumerate(L): a = -.9 + .75 * i + (PI if k == 'f' else 0); n = sd * math.cos(a) + up * math.sin(a); n = -n if n.y > 0 else n; le = (.12, .20, .15)[i]; l.put([h + d * (.13 + le * j / 5) + n * (.0465 - .0005 * j) + up * .010 * math.sin(j * 1.7 + i) for j in range(6)], .0052)
        for ks, k, sg in zip(s.kn, 'nf', (1, -1)):      # split knuckles
            h, e = V(J[k + 'h']), V(J[k + 'e']); d = (h - e).normalized(); sd = d.cross(V((0, 0, 1))).normalized(); up = sd.cross(d)
            for i, o in enumerate(ks): at(o, h + (d * .80 + up * (.42 - .28 * i) + sd * .22 * sg).normalized() * .068, .026 - .003 * (i % 2))
        if s.dr:
            rn = random.Random(3)
            for i, o in enumerate(s.dr): per = rn.uniform(9, 15); ph = rn.uniform(0, 15); u = ((f + ph) % per) / 30; src = V(J['nh' if i % 3 else 'fh']) + V((rn.uniform(-.04, .05), rn.uniform(-.05, .02), -.07)); z = src.z - 4.9 * u * u * 1.6; at(o, V((src.x, src.y, z)) if z > RH else V((0, 0, -30)), rn.uniform(.007, .013))
        return s.cam(f)
    def shown(s, f): return s.prints
    def shake(s, f, k): last = max([h for h, _ in s.hits if h <= f] or [0]); e = k * math.exp(-(f - last) * .34) if last else 0; return V((e * math.sin(f * 2.4), 0, e * math.cos(f * 2.9))), math.exp(-(f - last) * .40) if last else 0.
    def gain(s, f): return 1.25 + .20 * s.shake(f, 0)[1]
    def finish(s, f, p, zp):
        far_(p, zp, *s.far); [q(p) for q in s.A['post']]; grade(p, 1.24, 1.10, .44); it = []; J = state(f); hd = tor(J, 1, 1.)[2]
        for h, sg in s.hits:
            d = f - h
            if 0 <= d < 13: C = skin_at(h) + V((-.02, -.10 * sg - .05, .02)); T = .012 + d / 30 * .60; w = 1.0 + .9 * s.soak; spray([(C, (-1., -.5, .5), int(260 * w), 7., .45, 0), (V(tor(state(h), 1, 1.)[2]) + V((0, 0, .08)), (.35, -.1, .7), int(230 * w), 5., .55, 0)] + ([(C, (-.8, -.5, .4), int(150 * s.blood), 6., .42, 1)] if s.blood else []), T, seed=h)(p)
        t1.HIT, t1.DT = t1.HIT, t1.DT; nx = [(h, sg) for h, sg in s.hits if 0 <= h - f <= (2 if s.gl else 1)]
        if nx and s.smear: q = 'nh' if nx[0][1] > 0 else 'fh'; ax.smear(p, [V(state(max(s.f0, f - 1.3 + 1.3 * k / 12))[q]) for k in range(13)], (196, 14, 20) if s.gl else (150, 20, 16), .075, .55)
        s.sweat(p, f, hd)
    def sweat(s, p, f, hd):
        """it runs off him all the time, not only on the hits"""
        if s.soak <= 0: return
        for j in range(4):
            u = ((f + j * 2.6) % 10) / 30
            spray([(hd + V((.02, -.12, -.10)), (.2, -.2, -.3), int(16 * s.soak), .9, .8, 0), (V(state(f)['nh']) + V((0, 0, -.04)), (0, 0, -1), 5, .4, .6, 0)], .02 + u, seed=int((f + j * 2.6) // 10) * 5 + j, mist=0.)(p)
class Power(Cell):
    hits = H1; far = (4.6, 6.2, .006, .25); smear = False; f0 = 228; soak = .35
    def cam(s, f):
        q = lambda *k: K(f, *k); sh, h = s.shake(f, .060); u = q((228, 0.), (275, 1.)); a = (-104 + 62 * u) * D; r = 3.05 - .15 * u; return V((-.05, 0, 0)) + V((r * math.cos(a), r * math.sin(a), RH + .42 + .16 * u)), V((-.05 + .06 * u, 0, RH + 1.27)) + sh, 60 - 7 * h, -9 + 15 * u
class Blood(Cell):
    pa = 40.; hits = H2; gl = False; soak = .8; blood = .8; prints = 9; vest = (.46, .100, .008); far = (2.6, 3.8, .012, .30); smear = False; f0 = 276
    def shown(s, f): return 3 + sum(h <= f for h, _ in H2)
    def cam(s, f): q = lambda *k: K(f, *k); sh, h = s.shake(f, .030); u = q((276, 0.), (311, 1.)); X = sum(skin_at(f + i).x for i in range(-4, 5) if 270 <= f + i < 312) / max(1, sum(270 <= f + i < 312 for i in range(-4, 5))); return V((X - .30 + .10 * u, -1.90 + .25 * u, RH + 1.44 + .06 * u)), V((X - .12, -.05, RH + 1.46)) + sh, 42 - 4 * u - 4 * h, 8 - 14 * u
class Death(Cell):
    hits = H3; gl = False; soak = 1.; blood = 1.; prints = 12; vest = (.36, .075, .007); far = (4.4, 6.0, .007, .30); smear = False; f0 = 312
    def cam(s, f): q = lambda *k: K(f, *k); sh, h = s.shake(f, .070); u = q((314, 0.), (338, 1.)); w = q((336, 0.), (347, 1.)); return V((-1.15 + .55 * u - .5 * w, -2.55 + .75 * u - .5 * w, RH + .52 + .55 * u - .25 * w)), V((.0 + .02 * u, -.05, RH + 1.24 + .22 * u - .10 * w)) + sh, 56 - 8 * h - 8 * u + 6 * w, 10 - 13 * u
class Ride(Cell):
    slices = 56      # the camera flies: with 16 slices the tip of the light cone jumps from slice to slice
    pa = 34.; hits = []; gl = True; soak = 1.; blood = .55; prints = 5; vest = (.40, .085, .008); far = (4.4, 6.0, .007, .30); smear = False; f0 = 346
    def cam(s, f):
        lo, tg, fv, ro = ridecam(f); w = K(f, (356, 0.), (366, 1.)); u = K(f, (348, 0.), (360, 1.)); return V((-1.35 - .15 * u, -2.75 + .30 * u, RH + .52)).lerp(lo, w), V((-.52, 0, RH + 1.32)).lerp(tg, w), 58 + (fv - 58) * w, -8 + (ro + 8) * w
hk.SHOTS = SHOTS = dict(power=(Power, 228, 276), blood=(Blood, 276, 312), death=(Death, 312, 348), ride=(Ride, 348, 384)); hk.END = 384
if __name__ == '__main__': hk.main()
