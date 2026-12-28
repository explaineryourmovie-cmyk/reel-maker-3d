"""GET UP! 0:05.6-0:12.4 (28 Dec): mom's line, then the training up to the drop. Frame numbers count from the start of the reel, 12 a beat.
bury   168-227  he has turned round to her, dad's glove already on. Her hands slam on it (172), "Do I have to bury you too?", nothing from him, he pulls the lace tight on beat 18 (216)
train  228-371  the cellar, dad's gloves, the sack with the giant's picture. A hit on every beat, from 300 on every half beat, the camera runs once round him, mom just stands in the door.
                From 348 the big swing = pu.son(), body for body the swing that lands on the giant at 384: at 372 the sack would be hit, there it goes black
python train.py OUT draft|full i/n|i/nc [frames]     python train.py check"""
import hook as hk
from hook import *
from look import Lace
from fight2 import mix
import animefx as ax, fogfx, stickfig
from garb import spray
END = 372; ON = 172; TIE = 216
class Bury(hk.Room):
    air = dict(focus=60, blur=0, top=.9, sat=1.1, gain=1.2)
    def __init__(s, c): super().__init__(c); s.lace = Lace(c); s.h.a.hand['n'].hide_render = True; light('SPOT', (-1.9, -2.4, 2.1), (-1.0, -.6, 1.3), 90, (.50, .68, 1), .3, c, 40)
    def pose(s, f):
        q = lambda *k: K(f, *k); br = math.sin(f / 30 * 2.1); tr = .003 * math.sin(f * 2.1) * q((176, 0.), (184, 1.)); sl = q((ON - 5, 0.), (ON, 1., 'i')); jolt = math.exp(-max(0, f - ON) * .22) * math.sin(max(0, f - ON) * .9) * (f >= ON); ya = q((TIE - 7, 0.), (TIE - 2, -.25), (TIE + 2, 1., 'l'), (TIE + 6, .85)); let = q((TIE, 0.), (TIE + 11, 1.)); sag = q((190, 0.), (214, 1.))
        G_ = V((-.755 + tr, -.80, 1.175 - .035 * jolt - .010 * sag + .05 * ya)); d = V((-.80, -.10, .59)).normalized(); wr = G_ - d * .12
        Jh = s.h.pose(P(lean=9 + .4 * br - 5 * ya, nk=30 + 3 * sag - 8 * ya, tw=8 * ya, **IDLE), (-.28, -.60), PI - .002, nh=tuple(G_), fh=tuple(wr + V((.10, -.03, -.09)) + V((.27, -.10, .06)) * max(0., ya) + V((.02, 0, -.03)) * min(0., ya) * -1)); e = V(Jh['ne']); s.gl[0].put(tuple(G_), tuple(e)); p = V(Jh['fh']); s.lace.put(tuple(G_), tuple(e), pull=(tuple(p + V((0, -.03, 0))), tuple(p + V((0, .01, .01)))))
        a = V((-1.02, -.70, .98)); b = V((-1.02, -.46, .98)); off = V((-.10, .02, -.20)) * let
        Jm = s.m.pose(P(lean=7 + 7 * sl + 4 * sag - 3 * let, nk=6 + 14 * sag + 10 * let, nth=9, nkn=6, fth=-9, fkn=5), (-1.17, -.56), 0, nh=tuple(a.lerp(G_ + V((-.055, -.115, .035)), sl) + off), fh=tuple(b.lerp(G_ + V((-.075, .105, .045)), sl) + off)); return Jh, Jm
    def cam(s, f):
        q = lambda *k: K(f, *k); u = q((174, 0.), (190, 1.)); e = q((190, 0.), (227, 1.)); j = .012 * math.exp(-max(0, f - ON) * .3) * math.sin(f * 2.4) * (f >= ON); t = q((TIE - 2, 0.), (TIE + 3, 1., 'o'))
        return V((-.66 - .16 * u + .10 * e, -2.95 - .75 * u + .35 * e, 1.02 + .26 * u - .05 * e)), V((-.76 + .02 * u, -.6, 1.19 + .16 * u - .02 * e + j)), 30 + 11 * u - 4 * e - 2 * t, -7 + 8 * u - 2 * e
    def finish(s, f, p, zp): far_(p, zp, 3.6, 4.6, .010, .42); super().finish(f, p, zp)
    def frame(s, f): J = s.pose(f); J0 = s.pose(f - 1); s.c1.put(J[0], J0[0], .5, wind=0.); s.pose(f); return s.cam(f)
# ---------- the cellar
HIT = [228 + 12 * i for i in range(6)] + [300 + 6 * i for i in range(8)]; SX, TOP = .32, RH + 3.12; DT = {h: (1 if i % 2 == 0 else -1) for i, h in enumerate(HIT)}
def swing_():
    a = v = b = w = 0.; A = {}
    for i in range(226 * 8, 380 * 8):
        f = i / 8; d = 1 / 240
        if i % 8 == 0 and f in DT: v += .55 * (.34 + .16 * (f - 228) / 120) * (1. if f <= 300 else .62); w += .10 * DT[f]
        k = 1. if f < 346 else 3.; v += (-7.2 * a - 2.4 * k * v) * d; a += v * d; w += (-7.2 * b - 2.0 * k * w) * d; b += w * d
        if i % 8 == 7: A[int(f) + 1] = (a, b)
    return A
SW = swing_()
def swg(f): i = int(math.floor(f)); u = f - i; g = 1 - K(f, (352, 0.), (369, 1.)); a, b = SW.get(i, (0, 0)), SW.get(i + 1, (0, 0)); return (a[0] + (b[0] - a[0]) * u) * g, (a[1] + (b[1] - a[1]) * u) * g
def skin_at(f, z, y=0.): a, b = swg(f); return V((SX + (TOP - z) * math.sin(a) - .23, .03 + y + (TOP - z) * math.sin(b), z))
def stance(f):
    """one hit after the other, right, left, each from the feet: the body turns first, the fist comes out of the turn"""
    ks = [(HIT[0] - 1, 58.)]
    for h in HIT[1:]: g = 5 if h <= 300 else 4; ks += [(h - g, ks[-1][1] * .92), (h, 58. * DT[h], 'i'), (h + 1.5, 62. * DT[h], 'l')]
    p = min((abs(f - h - 1), h) for h in HIT)[1]; k = K(f, (228, 0.), (342, 1.)); hitp = math.exp(-abs(f - p - .5) * .5); a, _ = swg(f)
    h = dict(x=-.76 + .05 * k + .03 * hitp + 1.45 * a, y=-.10, z=.785 - .02 * hitp, lean=17 + 6 * k + 5 * hitp, nk=-10 - 5 * hitp, tw=K(f, *ks), nf=(-1.00 + .16 * k, 0.), ntoe=-14., ff=(-.52 + .14 * k, 0.)); _, n, hd = tor(h, 1, 1.); t = h['tw'] * D
    for q, sg in (('nh', 1), ('fh', -1)):
        rest = hd + V((.24, -.13 * sg, -.12)); prev = [x for x in HIT if DT[x] == sg and x <= f]; nxt = [x for x in HIT if DT[x] == sg and x > f]; u = 0.
        if prev: u = max(u, K(f - prev[-1], (2, 1.), (8, 0.)))
        if nxt: u = max(u, K(nxt[0] - f, (0, 1.), (4.5, 0., 'o')))
        C = skin_at(f, RH + 1.50 + .06 * sg, -.09 * sg) + V((-.145, 0, 0)); bk = rest + V((-.16, -.06 * sg, .0)) * (4 * u * (1 - u)); h[q] = bk.lerp(C, u) if u < 1 else C
    return h
tor = pu.tor
WN = [(346, -1.), (362, -.167), (372, 0.)]
def state(f):
    if f <= 342: return stance(f)
    b = pu.state(warp(WN, f))[0]; b.pop('C', None); w = K(f, (343, 0.), (352, 1.))
    if w >= 1: return b
    a = stance(f); o = {}
    for k in ('x', 'y', 'z', 'lean', 'nk', 'tw'): o[k] = a[k] + (b[k] - a[k]) * w
    for k in ('nh', 'fh'): o[k] = V(a[k]).lerp(V(b[k]), w)
    for k in ('nf', 'ff'): o[k] = (a[k][0] + (b[k][0] - a[k][0]) * w, b[k][1] * w + .05 * math.sin(PI * w) * (k == 'nf')); 
    o['ntoe'] = a['ntoe'] * (1 - w) + b.get('ntoe', 0) * w; return o
def cellar(c):
    world((.10, .14, .26), .16); R_, H = 4.1, RH + 3.35
    def conc(n, col, sc, ro): g = G(n, col, ro, .35); p = g.pos(True); a = g.noise(p, sc, 5); st_ = g.noise(g.scale(p, (5., 5., .35)), 1.2, 3); g.set('Base Color', g.mix(g.ramp(g.add(g.mul(a, .6), g.mul(st_, .5)), .38, .74), tuple(x * .28 for x in col), tuple(x * 1.35 for x in col))); g.b.inputs['Normal'].links or g.T.links.new(g.bump(g.noise(p, 26., 4), .35, .01), g.b.inputs['Normal']); return g
    wl = conc('cellw', (.17, .16, .165), 1.3, .85); fl = conc('cellf', (.13, .125, .13), 1.0, .5); p = fl.pos(True); w = fl.ramp(fl.noise(p, .9, 3), .47, .56); fl.set('Roughness', fl.add(.55, fl.mul(w, -.50)))
    b = Batch(c, 4); b.box((0, 0, RH - .05), (2 * R_, 2 * R_, .1), fl.m); b.done(); b = Batch(c, 5); [b.box((x, y, RH + 1.7), s_, wl.m) for x, y, s_ in ((R_ + .1, 0, (.2, 2 * R_ + .4, 3.5)), (-R_ - .1, 0, (.2, 2 * R_ + .4, 3.5)), (0, R_ + .1, (2 * R_, .2, 3.5)), (0, -R_ - .1, (2 * R_, .2, 3.5)))]; b.box((0, 0, H + .05), (2 * R_, 2 * R_, .1), wl.m); b.done()
    ir = metal('iron', (.07, .075, .09), .35, .1); wd = wood('beamc', (.13, .075, .045), 1, True, .6, .9); b = Batch(c, 6); [b.box((x, 0, H - .10), (.18, 2 * R_, .20), wd) for x in (-2.6, -1.1, .32, 1.9)]; [b.tube((s_ * 3.95, y, RH + .0), (s_ * 3.95, y, H), .055, ir, 10) for s_, y in ((-1, 2.6), (1, -2.4), (-1, -1.9))]; [b.tube((-R_, y, RH + 2.75), (R_, y, RH + 2.75), .045, ir, 10) for y in (3.95, -3.95)]; b.done()
    gl_ = mat('wing', (.42, .60, 1.), 5.5); b = Batch(c, 7); q = []
    for x, y in ((-2.0, R_), (1.3, R_), (-1.6, -R_), (1.7, -R_), (-R_, -.9), (-R_, 1.5)):
        sx = abs(y) == R_; s_ = 1 if (y if sx else x) > 0 else -1; P_ = V((x, y - .02 * s_, RH + 2.35)) if sx else V((x - .02 * s_, y, RH + 2.35)); b.box(tuple(P_), (1.0, .03, .46) if sx else (.03, 1.0, .46), gl_); inn = V((0, -.05 * s_, 0)) if sx else V((-.05 * s_, 0, 0)); [b.tube(tuple(P_ + inn + (V((k, 0, -.25)) if sx else V((0, k, -.25)))), tuple(P_ + inn + (V((k, 0, .25)) if sx else V((0, k, .25)))), .017, ir, 8) for k in (-.33, 0, .33)]
        d = V((0, -s_, 0)) if sx else V((-s_, 0, 0)); src = P_ + d * .12; q.append((tuple(src), tuple(V((x * .35, y * .15, RH + .4)))))
    b.done(); [light('SPOT', a, t, 330, (.42, .60, 1), .25, c, 58) for a, t in q]
    dg = mat('doorg', (.62, .76, 1.), .85); b = Batch(c, 8); b.box((R_ - .01, 1.02, RH + 1.05), (.03, 1.04, 2.1), dg); [b.box((R_ - .05, 1.02 + k * .57, RH + 1.08), (.12, .12, 2.2), wd) for k in (-1, 1)]; b.box((R_ - .05, 1.02, RH + 2.18), (.12, 1.28, .13), wd); b.done(); light('SPOT', (R_ - .25, 1.02, RH + 1.9), (0, .1, RH + .3), 420, (.80, .88, 1), .3, c, 60)
    light('SPOT', (-.15, -.25, RH + 3.15), (-.30, 0, RH), 1500, (1, .84, .62), .05, c, 78, .6); light('SPOT', (.5, -3.2, RH + 1.2), (-.3, 0, RH + 1.2), 60, (.85, .90, 1), .8, c, 60); b = Batch(c, 9); b.tube((-.15, -.25, RH + 3.22), (-.15, -.25, H), .010, ir, 6); b.blob((-.15, -.25, RH + 3.19), (.05, .05, .06), mat('bulb', (1, .84, .6), 14), 12); b.done(); return q
class Train:
    air = dict(focus=60, blur=0, top=.9, sat=1.1, gain=1.25)
    def __init__(s, c):
        S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; q = cellar(c); s.h = Man(c, 'son', SON); REC.clear(); s.Jh = s.pose(230)[0]; dirty(c, 'son', SON, 1.4, 0.); leather(c, 'glson', RED_GLOVE); dress_man(c, 'son', s.h, s.Jh, (.62, .15, .012), (.030, .030, .042), (.70, .66, .58), (0, 0, 0), True, 0., 1., 1., 0., gloss('sonunder', (.40, .085, .007), .8, .05), True); s.cd = Cloth(1., 1., 1., True); cm = next(m for m in bpy.data.materials if m.name.startswith('sonvest')); s.cap = [new(ball(), cm, c, s.h.a.trunk.o.pass_index) for _ in 'nf']      # the shirt reaches over the shoulder when the arm goes forward
        old = set(c.objects); st.bag_(c, 0, 0, 0); bpy.context.view_layer.update(); T_ = Matrix.Rotation(-58 * D, 4, 'Z') @ Matrix.Translation((0, .30, 0)); s.bag = [(o, T_ @ o.matrix_world) for o in c.objects if o not in old]; [setattr(o, 'pass_index', 66) for o, _ in s.bag if o.pass_index != 62]
        s.m = mom(c, True); s.m.pose(P(lean=3, nk=10, nth=2, nkn=2, fth=-2, fkn=2), (3.62, .92), PI - .1, rz=None) if False else s.m.pose(P(lean=3, nk=10, nth=2, nkn=2, fth=-2, fkn=2), (3.62, .92), PI - .1, nh=(3.50, .66, RH + .86), fh=(3.52, 1.18, RH + .86), rz=RH + .80)
        mi = fogfx.Mist(density=.16, low=(1.0, .10), tint=(.008, .010, .018), far=9., n=16, seed=4, base=RH); L = [fogfx.source((-.15, -.25, RH + 3.1), (1, .84, .62), 1.5, to=(-.3, 0, RH), ang=60)] + [fogfx.source(a, (.40, .58, 1), .75, to=t, ang=34) for a, t in q] + [fogfx.source((4.0, 1.02, RH + 1.5), (.7, .82, 1), 1.0, to=(0, .1, RH + .6), ang=60)]; s.A = dict(pre=[mi.grab], post=[lambda p: mi.paint(p, NOW['t'], L, ())])
    def pose(s, f):
        b = state(f); p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **pu.legs((b['x'], b['z']), b['nf'], b['ff'], .002, 1.)); 
        if b.get('ntoe'): p['ntoe'] = b['ntoe']
        return (s.h.pose(p, (b['x'], b['y']), .002, rz=RH + b['z'], nh=tuple(b['nh']), fh=tuple(b['fh'])),)
    def cam(s, f):
        q = lambda *k: K(f, *k); th = K(f, (228, -82.), (252, -122., 'l'), (276, -186., 'l'), (304, -262., 'l'), (322, -322., 'l'), (333, -392., 'l'), (350, -462.)); th += 0; r = q((228, 2.60), (276, 2.75), (300, 2.95), (322, 2.80), (350, 2.7), (371, 2.35)); z = q((228, RH + .75), (262, RH + 1.55), (300, RH + 1.0), (326, RH + 2.05), (350, RH + .55), (371, RH + .50)); C = V((-.16, 0, 0)); a = th * D; last = max([h for h in HIT if h <= f] or [0]); hit = math.exp(-(f - last) * .42); w = K(f, (344, 0.), (356, 1.))
        lo = C + V((r * math.cos(a), r * math.sin(a), z)); tg = V((-.12, 0, RH + 1.34)); lo2 = V((-1.25, -3.05, RH + .50)); tg2 = V((-.62, 0, RH + 1.30)); st_ = K(f, (363, 0.), (371, 1., 'i')); lo2 = lo2.lerp(V((-1.42, -2.45, RH + .52)), st_); tg2 = tg2.lerp(V((-.02, 0, RH + 1.50)), st_); am = .030 * hit * (1 + (f - 228) / 120)
        return lo.lerp(lo2, w), (tg.lerp(tg2, w) + V((am * math.sin(f * 2.4), 0, am * math.cos(f * 2.9)))), 58 - 5 * hit * (1 - w) - 2 * w, (9 * math.sin(a * .5 + .5)) * (1 - w) - 9 * w
    def gain(s, f): last = max([h for h in HIT if h <= f] or [0]); return 1.22 + .22 * math.exp(-(f - last) * .5)
    def frame(s, f):
        J0 = s.pose(f - 1); P0 = {k: V(v) for k, v in J0[0].items() if hasattr(v, '__len__') and len(v) == 3}; J = s.pose(f); s.cd.put(J[0], P0, .8, .01 * math.sin(f * .8)); [at(o, V(J[0][k + 's']) + V((-.008, 0, 0)), .066) for o, k in zip(s.cap, 'nf')]; a, b = swg(f); M = Matrix.Translation((SX, .03, TOP)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Rotation(b, 4, 'X')
        for o, m in s.bag: o.matrix_world = M @ m
        return s.cam(f)
    def clear(s, f, q):
        """the painted stroke lies on top of the picture: only when his head and body are not between the lens and the fist"""
        L = V(s.cam(f)[0]); H = V(state(f)[q]); b = state(f); hip, n, hd = tor(b, 1, 1.); d = H - L; return all((P_ - (L + d * max(0., min(1., (P_ - L).dot(d) / d.length_squared)))).length > r_ or (P_ - L).length > d.length + .1 for P_, r_ in ((hd, .30), (n, .24), (hip, .24))) and not (skin_at(f, H.z) - L).length < d.length - .1
    def finish(s, f, p, zp):
        far_(p, zp, 4.4, 6.0, .006, .25); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.08, .42); last = max([h for h in HIT if h <= f] or [0]); d = f - last
        q = 'nh' if DT[last] > 0 else 'fh'; C = V(stance(last)[q]) + V((.15, 0, 0)); L = V(s.cam(f)[0]); e = V((C.x - L.x, C.y - L.y, 0)); w = V((SX - L.x, .03 - L.y, 0)); hid = w.length < e.length + .1 and (w - e * (w.dot(e) / e.length_squared)).length < .25      # the sack stands before the hit
        if d < 11 and not hid: spray([(C, (-1., -.15 * DT[last], .55), int(170 + 130 * (last - 228) / 120), 6., .42, 0), (C, (-.2, 0, 1), 90, 4., .55, 0)], .012 + d / 30 * .55)(p)
        nx = [h for h in HIT if 0 <= h - f <= 2]
        if nx and s.clear(f, 'nh' if DT[nx[0]] > 0 else 'fh'): q = 'nh' if DT[nx[0]] > 0 else 'fh'; ax.smear(p, [V(state(f - 1.2 + 1.2 * k / 12)[q]) for k in range(13)], (196, 14, 20), .075, .5)
        elif f >= 369: ax.smear(p, [V(state(f - 1.3 + 1.3 * k / 12)['nh']) for k in range(13)], (196, 14, 20), .075, .6)
hk.SHOTS = SHOTS = dict(bury=(Bury, 168, 228), train=(Train, 228, END)); hk.END = END
def check():
    setup(54, 96, 1, 1); bad = 0; vec = lambda J: {k: V(v) for k, v in J.items() if hasattr(v, '__len__') and len(v) == 3}
    for n, (C, a, b) in SHOTS.items():
        o = C(coll('k' + n)); prev = None
        for f in range(a, b):
            r = [vec(J) for J in o.pose(f)]; out = []
            for i, X in enumerate(r):
                sc = 1. if i == 0 else .94
                for q in 'nf':
                    for j, Y in enumerate(r): d = (Y['head'] - X[q + 'h']).length - .155 - .07; d < 0 and out.append('HAND %d%s in head %d %.2f' % (i, q, j, d))
                    if n == 'train': z = X[q + 'h'].z; k = skin_at(f, z); d = k.x - X[q + 'h'].x - .11; d < 0 and out.append('HAND %s in sack %.2f' % (q, d)); f in DT and (DT[f] > 0) == (q == 'n') and out.append('contact gap %.3f' % (k.x - X[q + 'h'].x - .15))
                if n == 'train': d = min(skin_at(f, X['head'].z).x - X['head'].x - .155, 9); d < 0 and out.append('HEAD in sack %.2f' % d)
                if prev: lim = .42 if n == 'train' else .16; out += ['POP %d%s %.2f' % (i, k, (X[k] - prev[i][k]).length) for k in X if (X[k] - prev[i][k]).length > (lim if k in ('nh', 'fh', 'ne', 'fe') else .14)]
            if len(r) == 2: d = (r[0]['head'] - r[1]['head']).length - .31; d < .03 and out.append('HEADS %.2f' % d)
            prev = r; bad += len([q for q in out if 'contact' not in q]); out and print(f, '; '.join(out))
    print('findings', bad)
if __name__ == '__main__': check() if sys.argv[1] == 'check' else hk.main()
