"""MARRY ME? - the animated reel (28 s, 840 frames). Sets and props live in sets.py, look and character in blender/tools.
render: python3 scene.py --frames A B --spp 12 --rs 2 --out DIR   stills: --times 0.5,3.9   gates: --dump dump.json --frames 0 839
Every hit, cut and footfall sits on beats.json. Slow-mo = Ramps (acting time `a`), captions and music stay on real time `t`."""
import sys, os, math, json, random, bisect
import sets
from sets import *
from stickfig import _me, MATS
from edit_fx import Ramps, swing, punch
from mathutils import Matrix
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
B = json.load(open(os.path.join(HERE, 'beats.json')))['beats']; FPS = 30; DUR = 28.0
CUT = [0, 2.02, 4.017, 7.477, 10.449, 13.932, 15.906, 18.39, 20.364, 22.338, 24.799]
RAMPS = [(4.3, 5.503, .28, 5.75), (12.12, 12.934, .3, 13.2), (24.95, 25.681, .3, 25.95)]; HITS = [5.991, 11.935, 13.421, 14.42, 15.395, 17.392, 19.876, 21.362, 25.681]; SWING = 17.392
act = Ramps(RAMPS, DUR + 1)
def bph(t):
    i = min(max(bisect.bisect_right(B, t) - 1, 0), len(B) - 2); return i + (t - B[i]) / (B[i + 1] - B[i])
# ---------- timing helpers ----------
def ss(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
EA = {'s': ss, 'i': lambda x: x * x, 'o': lambda x: 1 - (1 - x) ** 3, 'b': lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, 'l': lambda x: x}   # b = overshoot and settle
def mix(a, b, k):
    if isinstance(a, dict): return {q: mix(a[q], b[q], k) for q in a}
    if isinstance(a, (tuple, list)): return tuple(mix(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k
def K(t, *ks):
    """keys (time, value[, ease into this key])"""
    if t <= ks[0][0]: return ks[0][1]
    for p, q in zip(ks, ks[1:]):
        if t < q[0]: return mix(p[1], q[1], EA[q[2] if len(q) > 2 else 's']((t - p[0]) / (q[0] - p[0])))
    return ks[-1][1]
def kick(t, hits, amp=.03, f=17, d=9): return sum(amp * math.sin((t - h) * f * 2 * math.pi) * math.exp(-(t - h) * d) for h in hits if 0 <= t - h < .6)
def osc(t, f, a, ph=0): return a * math.sin(2 * math.pi * (f * t + ph))
def add(p, **k): p = dict(p); [p.__setitem__(q, p[q] + v) for q, v in k.items()]; return p
def pop(txt, pos, k, t, t0, t1=99):   # caption pops in 3 frames, never fades slowly
    return [(txt, pos, k * K(t, (t0, .72), (t0 + .1, 1.1), (t0 + .2, 1.0)))] if t0 <= t < t1 else []
def group(c, fn, pivot):
    """make props, return put(p, rot) that moves them as one rigid object"""
    old = set(c.objects); fn(); bpy.context.view_layer.update(); P0 = Matrix.Translation(V(pivot)).inverted(); L = [(o, P0 @ o.matrix_world) for o in c.objects if o not in old]
    def put(p, rot=(0, 0, 0)):
        from mathutils import Euler
        M = Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4()
        for o, m in L: o.matrix_world = M @ m
    put.objs = [o for o, _ in L]; return put
def conf(c, n, t0, zone, seed, src):
    """confetti: burst up from src, then flutter down. Runs on acting time so slow-mo hangs it in the air"""
    old = set(c.objects); confetti(c, n, (0, 1, 0, 1, 0, 1), seed); O = [o for o in c.objects if o not in old]; r = random.Random(seed); at0 = act(t0)
    D_ = [(src[i % len(src)], V((r.uniform(-3.4, 3.4), r.uniform(-1.8, .5), r.uniform(3.0, 6.6))), r.uniform(.55, 1.0), r.uniform(0, 6), [r.uniform(-7, 7) for _ in range(3)]) for i in range(n)]
    def put(a):
        s = a - at0
        for o, (p, v, vt, ph, w) in zip(O, D_):
            if s < 0: o.location = (0, 0, -5); continue
            k = 3.2; e = (1 - math.exp(-k * s)) / k; z = p[2] + v.z * e - vt * (s - e); q = V(p) + V((v.x * e + .07 * math.sin(3 * s + ph), v.y * e, 0)); o.location = (q.x, min(q.y, 1.45), max(.01, z)); f = 1 if z > .01 else 0
            o.rotation_euler = [ph + w[j] * s for j in range(3)] if f else (math.pi / 2, 0, ph)
    return put
# ---------- gaits: planted feet, one step per beat ----------
RK, RT, RN = [0, .12, .25, .5, .62, .75, .87, 1.0], [30, 12, -8, -44, -28, 40, 62, 30], [12, 38, 26, 40, 108, 116, 58, 12]
WK, WT, WN = [0, .12, .3, .5, .62, .78, .9, 1.0], [24, 16, 1, -20, -12, 16, 28, 24], [3, 13, 5, 12, 46, 54, 22, 3]
def cyc(u, xs, ys):
    u %= 1.0; n = len(xs) - 1; i = next(j for j in range(n) if xs[j] <= u <= xs[j + 1]); w = (u - xs[i]) / (xs[i + 1] - xs[i])
    sl = lambda j: (ys[(j + 1) % n] - ys[(j - 1) % n]) / ((xs[(j + 1) % n] - xs[(j - 1) % n]) % 1 or 1); h = xs[i + 1] - xs[i]
    return (2 * w ** 3 - 3 * w * w + 1) * ys[i] + (w ** 3 - 2 * w * w + w) * h * sl(i) + (3 * w * w - 2 * w ** 3) * ys[i + 1] + (w ** 3 - w * w) * h * sl((i + 1) % n)
def leg(ph, run):
    a, b = (cyc(ph, RK, RT), cyc(ph, RK, RN)) if run else (cyc(ph, WK, WT), cyc(ph, WK, WN)); a, b = a * D, b * D
    return .42 * math.sin(a) + .39 * math.sin(a - b), .42 * math.cos(a) + .39 * math.cos(a - b)
def gait(u, run=True, sc=1.0):
    """u = steps since the first strike (integer = foot lands). returns pose, forward distance, hip height"""
    vs = .44 if run else 1.0; n = math.floor(u); v = u - n; st = (leg(0, run)[0] - leg(vs / 2, run)[0]); e = .02; vel = (leg((vs - e) / 2, run)[0] - leg(vs / 2, run)[0]) / e if run else 0
    x = n * (st + vel * (1 - vs)); h0, h1 = leg(0, run)[1], leg(vs / 2, run)[1]
    if v <= vs: x += leg(0, run)[0] - leg(v / 2, run)[0]; z = leg(v / 2, run)[1]
    else: w = (v - vs) / (1 - vs); x += st + vel * (v - vs); z = h1 + (h0 - h1) * w + .085 * 4 * w * (1 - w)
    p = P(lean=14 if run else 3, nk=-9 if run else -2)
    for s, o in (('n', 0), ('f', .5)):
        q = u / 2 + o; p[s + 'th'], p[s + 'kn'] = (cyc(q, RK, RT), cyc(q, RK, RN)) if run else (cyc(q, WK, WT), cyc(q, WK, WN)); p[s + 'sh'] = -cyc(q, RK, RT) * 1.05 + 6 if run else -p[s + 'th'] * .8; p[s + 'el'] = 82 if run else 14
    return p, x * sc, z * sc + .058 * sc
STEP_W = gait(1, False)[1]
# ---------- shots: each builds its set once and returns upd(t, a) -> dict(cam=(loc, tgt, fov), caps, air, figs, shake, flash, fade) ----------
KEYL = dict(sat=1.2)
def s_club(c, cam):
    world((.1, .03, .09), .6); club(c); g, r = girl(c), rival(c); x, y = .05, -.2; ph = group(c, lambda: box((0, 0, 0), (.1, .02, .18), mat('ph', (.6, .8, 1), 5), c), (0, 0, 0)); L = light('POINT', (x - .4, y - .4, 1.45), None, 4, (.55, .75, 1), .05, c); neon = MATS['neon'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def upd(t, a):
        sw = osc(t, .55, .6); q = K(t, (1.3, 0.), (1.72, 1., 's')); tap = .008 * abs(math.sin(t * 24)) if t < 1.05 else 0   # phone hand drops behind his neck once the lie is sent
        r.pose(P(lean=6 + 1.6 * sw, nk=12 + osc(t, .9, 3), nth=4, nkn=6, fth=-10, fkn=8), (x - .18 + .012 * sw, y), 0, nh=(x + .2, y - .12, 1.0 + .05 * ss(t - .6)), fh=(x + .22, y + .06, 1.18))
        nh = mix((x - .33, y - .2, 1.34 + tap), (x - .24, y - .16, 1.22), q); g.sway = .1 * sw
        g.pose(P(lean=4 + 1.6 * sw, nk=-14 + osc(t, .9, 4, .3), nth=-8, nkn=K(t, (0, 58.), (.9, 78.), (1.5, 66.), (2.1, 88.)), fth=2, fkn=4), (x + .17 + .012 * sw, y), math.pi, nh=nh, fh=(x - .16, y + .1, 1.5))
        H = g.J['nh']; ph(H + V((-.03, -.06, .08)), (0, (-14 - 60 * q) * D, 0)); L.location = H + V((-.07, -.2, .11)); L.data.energy = 4 * (1 - .8 * q); fl = 1 + .1 * math.sin(t * 47) * (math.sin(t * 5) > .6); neon.default_value = 7 * fl
        n = 1 if t < 1.022 else 2
        return dict(cam=((0, -8.6, 1.6), (0, 0, 1.38), K(t, (0, 30.5), (2.1, 27.5, 'l')) * punch(t, [1.022], .025)), caps=[('CHAT0', dict(n=n, typing=t if .28 < t < 1.022 else None), 1)],
                    air=dict(halos=[((0, 1.5, 2.36), .75, (1, .08, .5), .42 * fl), (H + V((-.03, -.1, .08)), .13, (.5, .75, 1), .5 * (1 - q)), ((0, .6, .1), .8, (.9, .05, .3), .14)], blur=1.6, focus=8.9, sat=1.2), figs=dict(gf=g, riv=r))
    return upd
def party(c, y=1.0): banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
KN = P(lean=2, nk=0, nth=84, nkn=84, fth=-8, fkn=88); CR0 = P(lean=20, nk=-18, nth=95, nkn=125, fth=70, fkn=120); CR1 = P(lean=20, nk=-16, nth=95, nkn=125, fth=70, fkn=120, nsh=30, nel=135, fsh=20, fel=60); UP1 = P(lean=16, nk=-12, nth=92, nkn=120, fth=66, fkn=115, nsh=150, nel=20, fsh=20, fel=50)
def couple(g, r, x, y, a, z=None):
    s = osc(a, .8, 1); r.pose(P(lean=5 + 2 * s, nk=12, nth=6 * s, nkn=6 + 5 * s, fth=-5 * s, fkn=6), (x - .17, y), 0, nh=(x + .17, y - .1, 1.05), fh=(x + .2, y + .06, 1.2)); g.sway = .1 * s
    g.pose(P(lean=4 + 2 * s, nk=-14, nth=-8 + 6 * s, nkn=20, fth=6 * s), (x + .17, y), math.pi, nh=(x - .1, y - .12, 1.45), fh=(x - .16, y + .1, 1.5))
def s_dark(c, cam):
    world((.05, .08, .2), .55); sd = room(c, **LIVE, door=0, window=((.16, .28, .62), 1.2), hall_e=3); party(c); h, f0, f1, g, r = hero(c), friend(c, 0), friend(c, 1), girl(c), rival(c)
    rg = group(c, lambda: ring(c, (0, 0, 0), 1.45), (0, 0, 0)); ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.0), (0, 0, 0)); cl = light('POINT', (-.8, -.5, 1.35), None, 34, (1, .58, .25), .1, c); light('AREA', (-2.5, -4, 4), (0, 0, 1), 60, (.45, .6, 1), 2, c); light('POINT', (.1, -.95, 1.35), None, 9, (.9, .95, 1), .05, c); light('SPOT', (0, -3, 3.2), (0, 1.5, 2.65), 60, (1, .7, .5), .3, c, 60); hl = light('AREA', (.5, 2.6, 1.6), (.4, -1, .4), 0, (1, .75, .42), .9, c)
    def upd(t, a):
        q = K(t, (2.05, 0.), (2.531, 1., 'b')); br = osc(t, .7, 1)
        h.pose(add(KN, lean=K(t, (2.02, 12.), (2.55, 0., 'b'), (3.5, 0.), (3.75, -4.)) + br * .8, nk=K(t, (2.02, 18.), (2.5, 0.))), (-.42, -.55), 0, nh=mix((-.12, -.68, .78), (.08, -.65, 1.0), q), fh=mix((-.1, -.45, .76), (.04, -.45, .96), q)); rg(h.J['nh'] + V((.05, .05, .06)), (0, (1 - q) * 20 * D, 0))
        f0.pose(add(CR0, lean=br * 1.5, nk=K(t, (2.6, 0.), (2.9, 14.), (3.5, 6.))), (-1.3, -.1), 0, nh=(-.93, -.25, .8 + .01 * br), fh=(-.91, .05, .8 + .01 * br)); ck(f0.J['nh'] + V((.07, .15, .04)))
        f1.pose(add(CR1, lean=-br * 1.5 + K(t, (3.3, 0.), (3.55, -8., 'b'))), (1.38, .35), math.pi, nh=(1.16, .12, .98 + .012 * br))   # finger on the lips
        d = K(t, (3.529, 0.), (3.62, .1, 'o'), (3.98, .92, 's')); sd(d); hl.data.energy = 170 * ss(d * 1.4); vis = t > 3.5; couple(g, r, .5, K(t, (3.5, 2.3), (4.05, 1.3)) if vis else 9, a)
        cl.data.energy = 34 * (1 + .1 * math.sin(t * 31) * math.sin(t * 13)); sh = 1 - .8 * math.exp(-((t - 3.25) / .16) ** 2)   # their shadow crosses the light under the door
        return dict(cam=((0, -8.6, 1.75), mix((0, 0, 1.42), (.14, 0, 1.38), ss((t - 2.1) / 1.8)), K(t, (2.02, 36.), (4.02, 33.5, 'l'))), caps=pop("SHH! SHE'S COMING!", (.5, .13), 1.3, t, 2.05, 3.62),
                    air=dict(halos=[((-.86, -.3, 1.15), .34, (1, .5, .16), .42), (h.J['nh'] + V((.05, 0, .2)), .1, (1, .85, .5), .4 * q), ((-.95, 1.6, 1.7), .28, (.3, .42, 1), .2), ((.5, 1.3, .06), .22, (1, .7, .35), .3 * sh), ((.5, 1.5, 1.2), .5, (1, .75, .4), .42 * ss(d * 1.4))], sat=1.2), figs=dict(hero=h, fr0=f0, fr1=f1, **(dict(gf=g, riv=r) if vis else {})))
    return upd
def s_caught(c, cam):
    world((.5, .4, .3), .5); room(c, **LIVE, door=1, window=((.05, .09, .25), 1)); party(c); h, f0, f1, g, r = hero(c), friend(c, 0), friend(c, 1), girl(c), rival(c); rg = group(c, lambda: ring(c, (0, 0, 0), 1.45), (0, 0, 0)); ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.0), (0, 0, 0))
    k1 = light('AREA', (0, -1.5, 3.3), (0, 0, 0), 130, (1, .86, .66), 1.6, c); k2 = light('AREA', (-2, -6, 3), (0, 0, 1), 130, (1, .9, .8), 2, c); cf = conf(c, 150, 4.0, None, 3, [(-1.3, .1, 1.0), (1.35, .1, 1.1)])
    def upd(t, a):
        cf(a); up = K(t, (4.0, 0.), (4.2, 1., 'b'), (5.991, 1.), (6.6, 0.)); sad = K(t, (5.503, 0.), (6.5, 1.)); br = osc(a, .7, 1); dr = K(t, (5.45, 0.), (5.75, 1., 'i'))
        h.pose(add(KN, lean=K(t, (4.0, -3.), (4.3, 2., 'b'), (5.4, -2.), (6.1, 6.), (7.3, 16.)) + br * .5, nk=K(t, (4.9, 0.), (5.5, -8.), (6.2, 14.), (7.3, 30.))), (-.42, -.55), 0, nh=mix((.08, -.65, 1.0), (-.12, -.7, .62), sad), fh=mix((.04, -.45, .96), (-.05, -.42, .66), sad))
        t0, zf = 5.503, .035
        if t < t0: rg(h.J['nh'] + V((.05, .05, .06)))   # the ring box slips on the end of the slow-mo and lands on the next beat
        else:
            s = min(1, (t - t0) / (5.991 - t0)); w = t - 5.991; bz = 0 if w < 0 else .13 * abs(math.sin(min(w, .5) / .25 * math.pi)) * (1 if w < .25 else .3) * (w < .5); rg((.13 + .16 * s + .12 * ss(w / .5), -.6 - .25 * s, 1.0 + (zf - 1.0) * s * s + bz), (0, (-200 * s) * D * (1 - 0) + (200 * D if s >= 1 else 0), 0))
        f0.pose(add(CR0, lean=-10 * up + 6 * sad, nk=10 * sad + 8 * up), (-1.3, -.1), 0, nh=(-.93, -.25, .8 + .16 * up - .08 * sad), fh=(-.91, .05, .8 + .16 * up - .08 * sad)); ck(f0.J['nh'] + V((.07, .15, .04)))
        f1.pose(mix(CR1, UP1, up) if t < 6.7 else add(CR1, nk=14), (1.38, .35), math.pi)
        q = K(t, (4.55, 0.), (5.503, 1.), (5.75, 1.25, 'o')); x = .5; ty = K(t, (4.9, 0.), (5.503, .75), (5.8, 1., 'o'))   # she breaks the kiss and covers her mouth, he turns around
        r.pose(P(lean=5 - 9 * q, nk=12 - 16 * q, nth=3, nkn=5, fth=-6, fkn=6), (x - .17 - .07 * q, 1.05), -math.pi * ty, nh=mix((x + .17, .95, 1.05), (x - .3, .86, .84), q), fh=mix((x + .2, 1.11, 1.2), (x - .2, 1.15, .84), q))
        g.sway = .25 * (q - .5) * math.exp(-max(0, t - 5.5) * 4); g.pose(P(lean=4 - 13 * q, nk=-14 + 12 * q, nth=-8 + 14 * q, nkn=20 - 10 * q, fth=-10 * q), (x + .17 + .12 * q, 1.05 - .06 * q), math.pi, nh=mix((x - .1, .93, 1.45), (x + .24, .84, 1.38), q), fh=mix((x - .16, 1.15, 1.5), (x + .2, 1.06, 1.36), q))
        m = 1 - .5 * ss((t - 6.2) / 1.2); k1.data.energy = 130 * m; k2.data.energy = 130 * m
        return dict(cam=((0, -8.6, 1.75), mix((.1, 0, 1.38), (-.06, 0, 1.24), ss((t - 5.4) / 1.4)), K(t, (4.017, 34.), (4.2, 37., 'o'), (5.45, 36.), (5.991, 35.), (7.5, 33., 'l')) * punch(t, [5.991], .05)), caps=pop('SURPRI...', (.5, .125), 1.7, t, 4.03, 5.5), shake=kick(t, [5.991], .035),
                    air=dict(halos=[((.5, 1.5, 1.3), .5, (1, .85, .6), .3 * m)], top=.5, gain=.88, sat=1.25 - .45 * ss((t - 5.9) / 1.2), flash=K(t, (4.017, .8), (4.15, 0., 'o'))), figs=dict(hero=h, fr0=f0, fr1=f1, gf=g, riv=r))
    return upd
DROPA = {0: ((-1.25, .55, .02), (90 * D, 0, .4)), 1: ((-.72, 1.46, 2.2), (0, 35 * D, 0)), 2: ((-.5, 1.46, 2.0), (0, 70 * D, 0)), 3: ((.1, .3, .02), (90 * D, 0, -.5)), 4: ((-.4, 1.46, 1.65), (0, 85 * D, 0))}
WS = [(-1.45, 1.6, 2.4), (-.45, 1.6, 2.4), (.95, -1.5, 0), (-.55, -1.5, 0)]
def setcard(cd, p, r): o, t, _, _ = cd; o.location = p; o.rotation_euler = r; t.rotation_euler = (math.pi / 2 + r[0], r[1], r[2]); t.location = V(p) + o.rotation_euler.to_matrix() @ V((0, -.014, 0))
def dangle(cards, t, amp=5):
    for i in (1, 2, 4): _, _, p, r = cards[i]; w = osc(t, .45, amp * D, i * .2); setcard(cards[i], V(p) + V((.12 * w, 0, 0)), (r[0], r[1] + w, r[2]))
def s_night(c, cam):
    world((.07, .1, .26), .7); room(c, **LIVE, door=0, hall_e=.6, window=((.2, .34, .8), 1.3)); cards = banner(c, 'MARRY ME?', BC, drop=DROPA); seat(c, -.72, -.1); h = hero(c); m = mat('ph', (.6, .8, 1), 6); ph = group(c, lambda: box((0, 0, 0), (.1, .02, .17), m, c), (0, 0, 0)); L = light('POINT', (.28, -.5, 1.0), None, 13, (.5, .72, 1), .05, c); em = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    [bottle(c, x, y, l, a) for x, y, l, a in ((.72, -.5, 0, 0), (.9, -.2, 1, .5))]; ring(c, (.45, -.9, .035), 1.3); light('AREA', (-3, -5, 4), (0, 0, .8), 150, (.5, .62, 1), 2, c); light('SPOT', (-1.0, 4.4, 4.2), (.2, -.9, 0), 2300, (.5, .68, 1), .08, c, 45)
    def upd(t, a):
        dangle(cards, t); on = K(t, (7.4, .35), (7.93, .35), (7.99, 1.), (9.40, 1.), (9.5, 0.)); br = osc(t, .42, 1); q = K(t, (9.3, 0.), (9.75, 1., 's')); sob = osc(t, 2.1, 1.6) * ss((t - 9.6) / .3)
        h.pose(P(lean=K(t, (7.47, 26.), (8.2, 30.), (9.3, 29.), (9.9, 37.)) + br * 1.4 + sob, nk=K(t, (7.47, 24.), (7.99, 20.), (8.6, 34.), (9.9, 46.)), **SIT), (-.42, -.15), 0, rz=.6, nh=mix((.16, -.3, .8 + .01 * br), (.14, -.36, .52), q), fh=mix((.14, .05, .74), (.17, -.02, 1.12), q))
        ph(h.J['nh'] + V((.08, -.02, .06)), (0, (-20 + 70 * q) * D, 0)); em.default_value = 6 * on; L.data.energy = 13 * on; L.location = h.J['nh'] + V((.12, -.2, .2))
        return dict(cam=((0, -8.6, 1.6), (-.1, 0, 1.47), K(t, (7.477, 35.), (10.45, 33., 'l'))), caps=[('CHAT', dict(dy=K(t, (7.93, -330.), (8.09, 12., 'o'), (8.18, 0.))), 1)] if t > 7.93 else [],
                    air=dict(shafts=[(WS, (.35, .5, 1), .2)], halos=[(h.J['nh'] + V((.08, 0, .06)), .24, (.45, .7, 1), .5 * on), ((-.95, 1.6, 1.7), .3, (.3, .45, 1), .18)], sat=1.2), figs=dict(hero=h))
    return upd
def s_pull(c, cam):   # morning, the hand, the drop: one place, one shot
    world((.5, .52, .66), .75); room(c, **LIVE, door=0, window=((1, .93, .8), 5)); cards = banner(c, 'MARRY ME?', BC, drop=DROPA); seat(c, -.95, -.1); h, f = hero(c), friend(c, 0); [bottle(c, x, y, l, a) for x, y, l, a in ((1.05, .3, 1, .5), (1.2, -.6, 0, 0))]
    light('SPOT', (-1.6, 4.6, 4.6), (.1, -.9, 0), 7000, (1, .84, .6), .08, c, 45); light('AREA', (2, -6, 3.5), (0, 0, 1), 420, (.92, .92, 1), 2.5, c); ml = light('SPOT', (.55, .2, 3.3), (.6, .9, 2.4), 0, (1, .85, .6), .1, c, 90)
    r = random.Random(5); FALL = {i: (r.uniform(.1, .75), r.uniform(-1.6, -.9), r.uniform(-5, 5), r.uniform(-4, 4)) for i in (1, 2, 4, 8)}
    UPN = P(lean=-2, nk=-14, nsh=-6, nel=12, fsh=6, fel=14); ad = act(11.935)
    def upd(t, a):
        if t < 11.935: dangle(cards, t, 3)
        else:   # MARRY and the ? let go on the drop and fall in slow-mo, ME stays
            s = a - ad
            for i, (vx, vy, w1, w2) in FALL.items():
                _, _, p, r0 = cards[i]; z = p[2] + .9 * s - 4.2 * s * s; tf = (.9 + math.sqrt(.81 + 16.8 * p[2])) / 8.4; k = min(s, tf); q = V((p[0] + vx * k, p[1] + vy * k, max(z, .02) if s < tf else .02)); g = ss((s - tf + .12) / .12)
                setcard(cards[i], q, mix((r0[0] + w1 * k, r0[1] + w2 * k, r0[2]), (-90 * D, 0, vx), g))
        wk = min(2, max(0, (t - 10.449) / (11.36 - 10.449) * 2)); wp, wx, _ = gait(wk, False, .98); fx = .52 + (gait(2, False, .98)[1] - wx); qq = K(t, (11.25, 0.), (11.42, 1.)); fp = mix(wp, P(lean=20, nk=-6, nth=16, nkn=10, fth=-16, fkn=6), qq)
        pl = K(t, (11.935, 0.), (12.62, 1., 'b')); reach = K(t, (11.05, 0.), (11.45, 1., 'b')); lift = K(t, (11.3, 0.), (11.8, 1.)); let = K(t, (12.95, 0.), (13.25, 1.)); slap = K(t, (13.1, 0.), (13.421, 1., 'i'))
        gp = mix((-.11, -.36, 1.12), (.12, -.42, 1.2), pl); hx = mix(-.68, -.3, pl); lp = K(t, (11.9, 0.), (12.5, 1.))
        hp = mix(P(lean=K(t, (10.4, 34.), (11.2, 30.), (11.7, 8.)), nk=K(t, (10.4, 40.), (10.95, 30.), (11.35, -14., 'b')), **SIT), UPN, min(1.06, pl)); hp['lean'] += 16 * math.sin(math.pi * lp) + kick(t, [13.421], 5, 3, 6)
        rz = mix(.6, .87, pl) if t < 13.0 else None; hh = mix((-.3, -.38, .62), gp, lift); hh = mix(hh, (hx + .04, -.34, .74), let)
        h.pose(hp, (hx, -.2), 0, rz=rz, nh=hh, fh=mix((-.45, .05, .62), (hx - .02, .06, .74), pl)); fp = mix(fp, P(lean=-4, nk=2, nth=20, nkn=8, fth=-20, fkn=10), pl * (1 - let)); fp = mix(fp, P(lean=4, nk=-6), let)
        fh = mix((fx - .2, -.4, .8), gp, reach) if t < 12.95 else mix(gp, mix((.12, -.42, 1.62), (-.18, -.34, 1.36), slap), let); f.pose(fp, (fx + .02 * pl - .2 * let, -.25), math.pi, nh=fh, fh=(fx + .1 - .15 * let, 0, .82))
        ml.data.energy = 110 * let
        return dict(cam=((0, -8.6, 1.75), K(t, (10.449, (0, 0, 1.42)), (11.9, (-.06, 0, 1.36)), (12.05, (-.02, 0, 1.5), 'o'), (12.95, (.02, 0, 1.55)), (13.9, (.22, 0, 1.72))), K(t, (10.449, 36.), (11.9, 33.5, 'l'), (12.0, 36.5, 'o'), (12.95, 36.), (13.93, 33.5)) * punch(t, [11.935, 13.421], .06)),
                    caps=pop('GET UP, BRO.', (.6, .13), 1.3, t, 11.05, 11.935), shake=kick(t, [11.935, 13.421], .03), air=dict(shafts=[(WS, (1, .86, .62), .4)], halos=[((-.95, 1.6, 1.7), .34, (1, .9, .72), .25), ((.72, 1.45, 2.65), .24, (1, .3, .25), .5 * let)], top=.6, gain=.95), figs=dict(hero=h, fr0=f))
    return upd
def s_gym(c, cam):
    world((.1, .12, .2), .5); gym(c); h = hero(c, far=(.93, .92, .90))
    def bar():
        along(new(tube(), mat('steel', (.7, .72, .78)), c, nid()), (-1.0, 0, 0), (1.0, 0, 0), .02)
        for sg in (-1, 1):
            for x, rr in ((.72, .27), (.82, .27), (.91, .19)): along(new(tube(), mat('pl%d' % int(rr * 100), (.45, .03, .03) if rr > .2 else (.08, .08, .1)), c, nid()), (sg * x, 0, 0), (sg * (x + .07), 0, 0), rr)
    bp = group(c, bar, (0, 0, 0)); light('SPOT', (0, -1.2, 5.2), (0, -.3, 0), 1100, (1, .92, .8), .12, c, 42); light('AREA', (-3, -5, 3), (0, 0, 1), 80, (.65, .75, 1), 2, c); light('SPOT', (0, -.6, 3.6), (0, 1.6, 2.7), 60, (1, .7, .4), .2, c, 80)
    along(new(lathe('lampd', [(0, 1), (.4, .75), (1, .12)]), mat('lsh', (.05, .05, .06)), c, nid()), (0, -.3, 3.62), (0, -.3, 3.82), .34); along(new(tube(), mat('bulb', (1, .95, .85), 9), c, 999), (0, -.3, 3.6), (0, -.3, 3.63), .29)
    def upd(t, a):
        z = K(t, (13.932, 1.31), (14.1, 1.25), (14.42, 1.82, 'b'), (14.6, 1.80), (14.95, 1.30), (15.08, 1.24), (15.395, 1.82, 'b'), (15.95, 1.80)); dip = K(t, (13.932, 6.), (14.1, 24.), (14.3, 0., 'o'), (14.7, 2.), (14.95, 10.), (15.08, 26.), (15.28, 0., 'o')); rat = kick(t, [14.42, 15.395], .02, 11, 7); tr = osc(t, 9, .004) * (z > 1.7)
        h.pose(P(nth=8 + dip * .5, nkn=dip, fth=8 + dip * .5, fkn=dip, nk=K(t, (13.93, 6.), (14.4, -6.), (15., 6.), (15.4, -8.))), (tr, -.3), -math.pi / 2, bulk=1.12, nh=(-.33, -.4, z), fh=(.33, -.4, z)); bp((tr, -.42, z + .01), (0, rat, 0))
        return dict(cam=((0, -8.6, 1.75), (0, 0, 1.42), K(t, (13.932, 36.5), (15.9, 34., 'l')) * punch(t, [14.42, 15.395], .06)), caps=pop('DAY 90', (.5, .155), 1.4, t, 13.95), shake=kick(t, [14.42, 15.395], .028),
                    air=dict(shafts=[([(-.28, -.3, 3.6), (.28, -.3, 3.6), (1.35, -.3, 0), (-1.35, -.3, 0)], (1, .92, .78), .26)], halos=[((0, -.3, 3.6), .24, (1, .92, .75), .6)], top=0), figs=dict(hero=h))
    return upd
def s_rain(c, cam):
    world((.08, .11, .24), .7); street(c, 17, (-1.15, 2.9, 6.95, 11.0)); h = hero(c); light('AREA', (-3, -5, 4), (0, 0, 1), 170, (.6, .72, 1), 2, c); kl = light('AREA', (0, -4, 4), (0, 0, 1), 120, (.7, .78, 1), 2, c)
    along(new(tube(), mat('fgp', (.01, .01, .02), rough=1), c, 5), (0, 0, 0), (0, 0, 1), .1); pole = c.objects[-1]
    u0 = math.floor(bph(15.906) + .5); un = lambda t: bph(t) - u0 - ss((bph(t) - (bph(SWING) - 2)) / 2)   # the slow-mo costs exactly one beat, so his foot still lands on the hit
    X = lambda t: gait(un(t), True)[1] - .5; dm = mat('drop', (.7, .78, 1), .6); O = [new(ball(), dm, c, 999) for _ in range(26)]; r = random.Random(9); DV = [(r.uniform(-1.6, 2.2), r.uniform(-.8, .5), r.uniform(1.0, 2.6), r.uniform(.008, .02)) for _ in O]
    XH = X(SWING); pole.matrix_world = Matrix.Translation((XH + 1.25, -4.6, 0)) @ Matrix.Diagonal((.06, .06, 4, 1))
    def upd(t, a):
        u = un(t); p, x, z = gait(u, True); x -= .5; h.pose(p, (x, -.4), 0, rz=z, bulk=1.12); n = math.floor(u); lo, hi = 15.4, t
        for _ in range(18): m = (lo + hi) / 2; lo, hi = (m, hi) if un(m) < n else (lo, m)
        s = max(0, t - lo); big = 1.5 if abs(lo - SWING) < .05 else 1.0; sx = X(lo) + leg(0, True)[0]
        for o, (vx, vy, vz, rd) in zip(O, DV): zz = vz * big * s - 4.9 * s * s; at(o, (sx + vx * big * .7 * s, -.45 + vy * s, zz if zz > 0 and s > 0 else -3), rd * (1.3 if big > 1 else 1))
        lag = swing(t, SWING + .1, .12, .55, 1.25); cx = gait(1, True)[1] * u - .3 - lag * .95; kl.location.x = x
        return dict(cam=((cx - .35 * lag, -8.6, 1.6), (cx, 0, 1.38), K(t, (15.906, 36.5), (17.392, 34., 's'), (18.0, 36.5, 's'), (18.4, 36.)) * punch(t, [SWING], .05)), roll=2.2 * lag, caps=[('RAIN', act(t) if t < 16.4 else t - ss((bph(t) - (bph(SWING) - 2)) / 2) * .49 + 1e-3, 1)] + pop('DAY 240', (.5, .10), 1.4, t, 15.93), shake=kick(t, [SWING], .025),
                    air=dict(shafts=[([(q + .3, 1.1, 2.93), (q + .6, 1.1, 2.93), (q + 1.5, .5, 0), (q - .6, .5, 0)], (1, .72, .42), .3) for q in (-1.15, 2.9, 6.95)], halos=[((q + .45, 1.1, 2.93), .2, (1, .75, .45), .75) for q in (-1.15, 2.9, 6.95)] + [((cx, 8.9, .9), .95, (1, .25, .42), .3)], focus=9.0, blur=.9, top=.55, sat=1.15), figs=dict(hero=h))
    return upd
def s_night_shift(c, cam):
    world((.2, .24, .3), .5); store(c, (-5.15, -3.45, -1.75, -.05, 1.65)); h, f = hero(c), friend(c, 0, False); two = group(c, lambda: (crate(c, (0, 0, 0), .46), crate(c, (.01, 0, .355), .4, .12)), (0, 0, 0)); crate(c, (.72, -.1, .58), .42); crate(c, (.72, -.1, .19), .46)
    ks = light('SPOT', (0, -.8, 4.2), (0, -.2, 0), 800, (.85, .95, 1), .2, c, 65); light('AREA', (-3, -5, 3), (0, 0, 1), 90, (.7, .82, 1), 2, c); xe = .12; n = 3
    def upd(t, a):
        u = min(n, max(0, bph(t) - bph(18.39))); p, x, _ = gait(u, False); x = xe - gait(n, False)[1] + x; q = K(t, (19.36, 0.), (19.5, 1.)); d = K(t, (19.45, 0.), (19.62, -.25), (19.876, 1., 'i')); w = K(t, (19.95, 0.), (20.2, 1., 'b'))
        p = mix(p, P(lean=8, nk=0, nth=22, nkn=14, fth=-20, fkn=10), q); p['lean'] = mix(-7 + osc(u, .5, 1.2), 10, max(0, d)) - 14 * w; p['nk'] = 6 - 14 * w; cr = V((x + .5, -.36, 1.13 + .012 * math.sin(u * 2 * math.pi))); cr = V(mix(tuple(cr), (.72, -.1, .985), max(0, d))) + V((0, 0, .1 * max(0, -d)))
        hz = cr.z - .2; h.pose(p, (x, -.4), 0, bulk=1.15, nh=mix((cr.x - .02, cr.y - .24, hz), (x + .1, -.52, .92), w), fh=mix((cr.x, cr.y + .16, hz), (x + .12, -.3, 1.45), w)); two(cr, (0, (2 * math.sin(u * math.pi) * (1 - q)) * D, 0))
        s = kick(t, [19.876], 6, 2.5, 7); f.pose(P(lean=K(t, (18.39, 24.), (19.2, 10.), (19.876, 14.), (20.3, 2.)) + s, nk=K(t, (18.39, 4.), (19.1, -12.)), nth=20, nkn=26, fth=-14, fkn=10), (1.22, .1), math.pi, nh=(.94, -.22, K(t, (18.39, .74), (19.4, .74), (19.7, 1.0), (20.2, 1.0))), fh=(.94, .12, K(t, (18.39, .74), (19.4, .74), (19.7, 1.0))))
        cx = K(t, (18.39, -1.0), (19.876, 0., 's')); ks.location.x = cx * .6
        return dict(cam=((cx, -8.6, 1.75), (cx + .05, 0, 1.42), K(t, (18.39, 36.), (20.36, 34., 'l')) * punch(t, [19.876], .06)), caps=pop('NIGHT SHIFT', (.5, .09), 1.3, t, 18.42), shake=kick(t, [19.876], .03),
                    air=dict(shafts=[([(cx * .6 - .35, -.3, 4.2), (cx * .6 + .35, -.3, 4.2), (cx * .6 + 1.5, -.3, 0), (cx * .6 - 1.5, -.3, 0)], (.7, .88, 1), .24)], halos=[((0, .95, 3.12), .2, (1, .1, .08), .35)], blur=1.4, focus=9.0, top=.45), figs=dict(hero=h, fr0=f))
    return upd
def s_truck(c, cam):   # match cut: the same M E, then pull out to what they are painted on
    world((.75, .55, .5), .6); yard(c); h, f = hero(c), friend(c, 0, False); light('AREA', (-3.5, -4, 3), (0, 0, 1), 280, (1, .86, .72), 1.5, c); crate(c, (-1.05, -.2, .19), .46)
    def upd(t, a):
        q = K(t, (20.52, 0.), (21.05, 1.04, 's'), (21.3, 1.0)); sl = K(t, (21.05, 0.), (21.362, 1., 'i')); k = kick(t, [21.362], 7, 2.6, 6); br = osc(t, .5, 1)
        h.pose(P(lean=-3 + k + br, nk=-14 + K(t, (21.5, 0.), (21.8, 10.)), nsh=-8, nel=12, fsh=8, fel=14), (.62, -.5), math.pi, bulk=1.2, nh=(.6, -.68, .95), fh=(.66, -.3, .95))
        f.pose(P(lean=2 + 6 * sl, nk=-8, nsh=30, nel=20), (1.24, -.3), math.pi, nh=mix((1.0, -.5, 1.66), (.76, -.45, 1.4), sl))
        return dict(cam=((mix(-.48, 0, q), -8.6, mix(1.86, 1.6, q)), mix((-.48, .67, 1.86), (0, 0, 1.55), q), mix(13.5, 45, q) * punch(t, [21.362], .035) - .9 * ss((t - 21.3) / 1.1)), caps=pop('DAY 900', (.5, .12), 1.4, t, 20.95), shake=kick(t, [21.362], .018),
                    air=dict(halos=[((-.2, 3.2, 3.3), .9, (1, .62, .25), .22 * max(0, min(1, q))), ((-1.6, -.8, .42), .14, (1, .75, .35), .6), ((1.6, -.8, .42), .14, (1, .75, .35), .6)], top=0, focus=11.5, blur=.7, sat=1.18), figs=dict(hero=h, fr0=f))
    return upd
def s_door(c, cam):
    m = front(c); h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); pm = mat('ph', (.6, .8, 1), 6); ph = group(c, lambda: box((0, 0, 0), (.1, .02, .18), pm, c), (0, 0, 0)); L = light('POINT', (.16, -.35, 1.42), None, 5, (.5, .72, 1), .05, c); em = pm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def upd(t, a):
        on = K(t, (22.3, .15), (22.8, .15), (22.86, 1.), (24.12, 1.), (24.2, 0.)); q = K(t, (22.4, 0.), (22.8, 1., 's'), (24.05, 1.), (24.35, 0.)); lk = K(t, (23.847, 0.), (24.0, 1., 'b')); kb = K(t, (24.25, 0.), (24.62, 1.)); br = osc(t, .5, 1)
        h.pose(P(lean=K(t, (22.4, 1.), (22.9, 4.), (23.85, 3.), (23.98, -5., 'b'), (24.6, 4.)) + .7 * br, nk=mix(mix(8, 28, q), -6, lk), nth=5 + 8 * kb, nkn=4 + 4 * kb, fth=-6 - 6 * kb, fkn=4 + 4 * kb), (-.3 + .05 * kb, -.1), 0, bulk=1.22, nh=mix((-.14, -.3, .8), (.08, -.28, 1.12), q), fh=mix((-.2, .1, .76), (.2, .55, 1.03), kb))
        ph(h.J['nh'] + V((.04, -.08, .08)), (0, (-18 + 60 * (1 - q)) * D, 0)); em.default_value = 6 * on; L.data.energy = 5 * on; L.location = h.J['nh'] + V((.08, -.07, .3)); fl = 1 - .75 * sum(math.exp(-((t - w) / .07) ** 2) for w in (23.55, 23.72, 24.5))   # feet shuffle behind the door
        caps = ([('CHAT2', dict(dy=K(t, (22.80, -420.), (22.95, 12., 'o'), (23.04, 0.), (24.1, 0.), (24.35, -480., 'i'))), 1)] if 22.8 < t < 24.35 else []) + pop("shh! he's coming!", (.70, .285), .95, t, 23.80)
        return dict(cam=((0, -8.6, 1.75), mix((0, 0, 1.42), (.16, 0, 1.36), ss((t - 23.6) / 1.2)), K(t, (22.338, 36.), (23.8, 34.), (24.8, 33., 's'))), caps=caps, air=dict(halos=[((-.02, .9, 1.95), .34, (1, .68, .35), .6), (h.J['nh'] + V((.04, 0, .08)), .15, (.5, .75, 1), .5 * on), ((.75, .95, .05), .35, (1, .55, .2), .35 * fl)], sat=1.18, top=.6), figs=dict(hero=h))
    return upd
def s_home(c, cam):
    world((.6, .5, .38), .55); room(c, wall=(.5, .4, .34), floor=(.33, .17, .1), trim=(.85, .82, .76), door=1, window=((.06, .1, .28), 1), hall=(.05, .08, .2), hall_e=1); banner(c, 'HAPPY B-DAY DAD', [(.95, .55, .08), (.1, .5, .6), (.85, .15, .3)], w=.2, sag=.12); balloon(c, -1.45, .9, 2.1, (.95, .55, .08)); balloon(c, -1.2, 1.1, 1.95, (.1, .5, .6)); balloon(c, 1.5, 1.1, 2.1, (.85, .15, .3))
    h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); k = Fig('kid', c, sc=.58, tee=(.08, .35, .75), shorts=(.05, .06, .12), shoes=(.1, .5, .6), hat=(.85, .15, .3)); w = Fig('wife', c, sc=.95, tee=(.1, .45, .4), skirt=(.85, .8, .7), hair=(.75, .45, .12)); f0, f1 = friend(c, 0), friend(c, 1)
    ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.1), (0, 0, 0)); FL = [o for o in ck.objs if o.data.materials[0].name.startswith('flame')]; k1 = light('AREA', (0, -1.5, 3.3), (0, 0, 0), 120, (1, .84, .6), 1.6, c); k2 = light('AREA', (-2, -6, 3), (0, 0, 1), 115, (1, .9, .78), 2, c); cf = conf(c, 150, 24.78, None, 8, [(-1.25, .5, 1.7), (1.4, .4, 1.7)]); wl = S.world.node_tree.nodes['Background'].inputs[1]
    HUG = P(lean=22, nk=8, nth=62, nkn=95, fth=20, fkn=85); FLN = P(lean=-12, nk=-10, nth=-14, nkn=8, fth=14, fkn=6)
    def upd(t, a):
        cf(a); up = K(t, (24.75, 0.), (24.97, 1., 'b')); br = osc(a, 1.0, 1); bob = osc(t, 2.03, .5) + .5; q = K(t, (25.15, 0.), (25.68, 1., 's')); sq = K(t, (25.681, 0.), (25.95, 1., 'b')); off = t >= 27.539; m = K(t, (27.5, 1.), (27.62, .16)); m2 = K(t, (27.2, 1.), (27.5, .6)) * m
        u = K(t, (24.85, 0.), (25.62, 3.4, 'l')); kp, kx, kz = gait(u, True, .58); kx = -.62 + min(kx, .72); arr = K(t, (25.55, 0.), (25.70, 1.))
        h.pose(mix(mix(P(lean=4), FLN, up), HUG, q), (mix(.62, .52, q), mix(.35, -.2, q)), math.pi, bulk=1.22, nh=mix(mix((.36, .1, .95), (.34, .12, 1.72), up), (mix(.12, .16, sq), -.32, .72), q), fh=mix(mix((.38, .5, .95), (.36, .5, 1.66), up), (mix(.12, .16, sq), 0, .8), q))
        k.pose(mix(kp, P(lean=12, nk=-10, nth=30 + 6 * br, nkn=20, fth=-30, fkn=30), arr), (mix(kx, .1 + .03 * sq, arr), -.35), 0, rz=kz + (.05 * math.sin(math.pi * arr)) if arr < 1 else None, nh=mix((kx + .3, -.5, .95), (.5, -.5, .8), arr), fh=mix((kx + .3, -.2, .98), (.55, -.1, .85), arr))
        wx = K(t, (26.1, 0.), (26.9, 1.)); bl = K(t, (27.0, 0.), (27.3, -.3), (27.5, 1., 'i')); w.sway = .05 * br; w.pose(P(lean=3 + 7 * max(0, bl) - 4 * max(0, -bl) + br, nk=8 * max(0, bl), nth=6 * math.sin(wx * math.pi), fth=-6 * math.sin(wx * math.pi), nsh=60, nel=30), (-.62 + .06 * wx, .25), 0, nh=(-.25 + .06 * wx, .1, 1.0 + .03 * up), fh=(-.25 + .06 * wx, .35, 1.0 + .03 * up)); ck((-.2 + .06 * wx, .2, 1.04 + .03 * up))
        for i, o in enumerate(FL): o.location.z = -5 if off else o.location.z + .006 * math.sin(t * 25 + i)
        jy = up * (.04 * bob); A = 150 * up; f0.pose(P(nsh=15 + A + 8 * br, nel=10, fsh=10 + A * .93 - 8 * br, fel=20), (-1.25, .6), 0, rz=None); f1.pose(P(nsh=10 + A - 8 * br, nel=15, fsh=20 + A + 6 * br, fel=5), (1.42, .5), math.pi)
        k1.data.energy = 120 * m2; k2.data.energy = 115 * m2; wl.default_value = .55 * m2
        return dict(cam=((0, -8.6, 1.75), mix((.05, 0, 1.42), (.08, 0, 1.3), ss((t - 25.7) / 1.8)), K(t, (24.799, 32.5), (24.98, 36.5, 'o'), (25.68, 35.), (27.9, 33., 'l')) * punch(t, [25.681], .05)), caps=pop('SURPRISE!', (.5, .125), 1.9, t, 24.82, 26.7),
                    air=dict(halos=[((-.2 + .06 * wx, .1, 1.35), .22, (1, .7, .3), 0 if off else .4 + .25 * (1 - m2))], top=.55, gain=.85, fade=K(t, (27.62, 1.), (27.93, 0.))), shake=kick(t, [25.681], .02), figs=dict(hero=h, kid=k, wife=w, fr0=f0, fr1=f1))
    return upd
SHOTS = [('club', s_club), ('flat dark', s_dark), ('flat lit', s_caught), ('flat night', s_night), ('flat morning', s_pull), ('gym', s_gym), ('street', s_rain), ('warehouse', s_night_shift), ('yard', s_truck), ('front door', s_door), ('new home', s_home)]
# ---------- frame loop ----------
cur = [None, None]
def shot_at(t): return max(i for i, c in enumerate(CUT) if t >= c - .017)
def frame(t, rs, spp, draw=None):
    i = shot_at(t)
    if cur[0] != i:
        for b in (_me, MATS): b.clear()
        cam = setup(540, 960, rs, spp); c = coll('b'); cur[:] = [i, (SHOTS[i][1](c, cam), cam)]
    upd, cam = cur[1]; tp = max(CUT[i], t - 1 / FPS); r0 = upd(tp, act(tp)); J0 = {k: {j: V(v) for j, v in f.J.items()} for k, f in r0['figs'].items()}; c0 = r0['cam']
    r = upd(t, act(t)); loc, tgt, fov = r['cam']; dc = V(tgt) - V(c0[1]); figs = r['figs']; sm = False
    if t > tp:   # smear + hair drag from the velocity relative to the camera
        for k, f in figs.items():
            if k in J0: f.sm = V(f.J['head']) - J0[k]['head'] - dc; f.sm = f.sm if f.sm.length < .5 and i != 6 else None; sm = True   # no smear in the rain run: there the CAMERA moves, and a flat head reads as a glitch
        if sm: upd(t, act(t))
        for f in figs.values(): f.sm = None
    sh = r.get('shake', 0); L = V(loc) + V((sh * .5, 0, sh)); look(cam, L, V(tgt) + V((sh * .5, 0, sh)), fov, r.get('roll', 0))
    whip = (tgt[0] - c0[1][0] - (figs['hero'].J['hip'].x - J0['hero']['hip'].x if i == 6 and t > tp else 0)) * 1080 / (2 * 8.6 * math.tan(fov * D / 2) * .5625) if i == 6 else 0
    if draw:
        shoot(draw, ink=9 if rs > 1 else 5, inkz=9); air(draw, **{**r['air'], 'whip': whip}); finish(draw, r['caps'], '')
    return i, r, loc, tgt, fov
def capbox(caps):
    from PIL import ImageFont
    out = []
    for txt, pos, k in caps:
        if txt == 'RAIN': continue
        if txt.startswith('CHAT'):
            n = {'CHAT0': 2, 'CHAT': 1, 'CHAT2': 1}[txt]; y0 = {'CHAT0': .06, 'CHAT': .055, 'CHAT2': .10}[txt]
            if not (pos or {}).get('dy', 0) < -5: out.append([txt, .12, y0, .88, y0 + (155 + 115 * n) / 1920])
            continue
        w = ImageFont.truetype(FONT, int(50 * k)).getlength(txt) / 1080; x = min(max(pos[0] - w / 2, 40 / 1080), 1 - 40 / 1080 - w); out.append([txt, x, pos[1], x + w, pos[1] + 62 * k / 1920])
    return out
if __name__ == '__main__':
    if '--frames' in sys.argv: i = sys.argv.index('--frames'); FR = range(int(sys.argv[i + 1]), int(sys.argv[i + 2]) + 1)
    if '--times' in sys.argv: FR = [int(round(float(x) * FPS)) for x in arg('--times').split(',')]
    rs, spp, out = int(arg('--rs', 2)), int(arg('--spp', 12)), arg('--out', '.'); os.makedirs(out, exist_ok=True); step = int(os.environ.get('FRAME_STEP') or 1)
    if '--dump' in sys.argv:
        Dm = []
        for f in FR:
            i, r, loc, tgt, fov = frame(f / FPS, 1, 1); Dm.append(dict(t=f / FPS, cam=[loc[0], loc[1], loc[2]], tgt=list(tgt), lens=12 / math.tan(fov * D / 2), set=SHOTS[i][0], caps=capbox(r['caps']), figs={k: {j: list(v) for j, v in g.J.items()} for k, g in r['figs'].items()}))
        json.dump(Dm, open(arg('--dump'), 'w')); sys.exit()
    for f in FR:
        if f % step == 0: frame(f / FPS, rs, spp, os.path.join(out, 'f%05d.png' % f)); print('frame', f, flush=True)
