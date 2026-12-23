"""MARRY ME? v2 - the animated reel (45.5 s, 1364 frames; v4 2026-12-22 = furnished sets, s_drop, stepped mirror zooms). Sets and props live in sets.py, look and character in blender/tools.
render: python3 scene.py --frames A B --spp 12 --rs 2 --out DIR   stills: --times 0.5,3.9   gates: --dump dump.json --frames 0 839
Every hit, cut and footfall sits on beats.json. Slow-mo = Ramps (acting time `a`), captions and music stay on real time `t`."""
import sys, os, math, json, random, bisect
import sets
from sets import *
import stickfig
from stickfig import _me, MATS
from edit_fx import Ramps, swing, punch, EditFX
from mathutils import Matrix
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
NB = json.load(open(os.path.join(HERE, 'beats.json')))['beats']; B = json.load(open(os.path.join(HERE, 'beats_v1.json')))['beats']; FPS = 30; DUR = 28.0
# v1 shots (28 s cut) keep their own clock: old(fn, k) plays them so that new beat n = v1 beat n + k. New shots count beats: r = beats since the shot began
CUTB = [0, 6, 10, 14, 24, 29, 36, 42, 48, 53, 59, 62, 64, 67, 77]
LOOP = NB[53] - NB[45]; NB2 = NB[:54] + [x - LOOP for x in NB[62:]]; G = [NB]   # NB2 = the grid without the loop
def bi(t, L=None): L = L or G[0]; i = min(max(bisect.bisect_right(L, t) - 1, 0), len(L) - 2); return i + (t - L[i]) / (L[i + 1] - L[i])
def bt(b, L=None): L = L or G[0]; i = min(max(int(math.floor(b)), 0), len(L) - 2); return L[i] + (b - i) * (L[i + 1] - L[i])
CUT = [bt(b) if b else 0 for b in CUTB]
RAMPS = [(4.3, 5.503, .28, 5.75), (12.12, 12.934, .3, 13.2), (24.95, 25.681, .3, 25.95)]; HITS = [5.991, 11.935, 13.421, 14.42, 15.395, 17.392, 19.876, 21.362, 25.681]; SWING = 17.392
act = Ramps(RAMPS, DUR + 1)
def bph(t):
    i = min(max(bisect.bisect_right(B, t) - 1, 0), len(B) - 2); return i + (t - B[i]) / (B[i + 1] - B[i])
# ---------- timing helpers ----------
def ss(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
EA = {'q': lambda x: x ** 3 * (x * (6 * x - 15) + 10), 's': ss, 'i': lambda x: x * x, 'o': lambda x: 1 - (1 - x) ** 3, 'b': lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, 'l': lambda x: x}   # b = overshoot and settle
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
def conf(c, n, t0, zone, seed, src, at0=None):
    """confetti: burst up from src, then flutter down. Runs on acting time so slow-mo hangs it in the air"""
    old = set(c.objects); confetti(c, n, (0, 1, 0, 1, 0, 1), seed); O = [o for o in c.objects if o not in old]; r = random.Random(seed); at0 = act(t0) if at0 is None else at0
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
def party(c, y=1.0): banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
KN = P(lean=2, nk=0, nth=84, nkn=84, fth=-8, fkn=88); CR0 = P(lean=20, nk=-18, nth=95, nkn=125, fth=70, fkn=120); CR1 = P(lean=20, nk=-16, nth=95, nkn=125, fth=70, fkn=120, nsh=30, nel=135, fsh=20, fel=60); UP1 = P(lean=16, nk=-12, nth=92, nkn=120, fth=66, fkn=115, nsh=150, nel=20, fsh=20, fel=50)
def couple(g, r, x, y, a, z=None, wk=0., u=0.):   # wk 1 = really stepping while they move (she walks him in backwards), u = steps
    s = osc(a, .8, 1); gg = gait(u, False)[0]; r.pose(mix(P(lean=5 + 2 * s, nk=12, nth=6 * s, nkn=6 + 5 * s, fth=-5 * s, fkn=6), P(lean=5, nk=12, nth=-.8 * gg['nth'], fth=-.8 * gg['fth'], nkn=6 + .3 * gg['nkn'], fkn=6 + .3 * gg['fkn']), wk), (x - .17, y), 0, nh=(x + .17, y - .1, 1.05), fh=(x + .2, y + .06, 1.2)); g.sway = .1 * s
    g.pose(mix(P(lean=4 + 2 * s, nk=-14, nth=-8 + 6 * s, nkn=20, fth=6 * s), add(gg, lean=4, nk=-14), wk), (x + .17, y), math.pi, nh=(x - .1, y - .12, 1.45), fh=(x - .16, y + .1, 1.5))
def s_dark(c, cam):
    world((.05, .08, .2), .55); sd = room(c, **LIVE, door=0, window=((.16, .28, .62), 1.2), hall_e=3); party(c); h, f0, f1, g, r = hero(c), friend(c, 0), friend(c, 1), girl(c), rival(c)
    rg = group(c, lambda: ring(c, (0, 0, 0), 1.45), (0, 0, 0)); ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.0), (0, 0, 0)); cl = light('POINT', (-.8, -.5, 1.35), None, 34, (1, .58, .25), .1, c); light('AREA', (-2.5, -4, 4), (0, 0, 1), 60, (.45, .6, 1), 2, c); light('POINT', (.1, -.95, 1.35), None, 9, (.9, .95, 1), .05, c); light('SPOT', (0, -3, 3.2), (0, 1.5, 2.65), 60, (1, .7, .5), .3, c, 60); hl = light('AREA', (.5, 2.6, 1.6), (.4, -1, .4), 0, (1, .75, .42), .9, c)
    def upd(t, a):
        q = K(t, (2.05, 0.), (2.531, 1., 'b')); br = osc(t, .7, 1)
        h.pose(add(KN, lean=K(t, (2.02, 12.), (2.55, 0., 'b'), (3.5, 0.), (3.75, -4.)) + br * .8, nk=K(t, (2.02, 18.), (2.5, 0.))), (-.42, -.55), 0, nh=mix((-.12, -.68, .78), (.08, -.65, 1.0), q), fh=mix((-.1, -.45, .76), (.04, -.45, .96), q)); rg(h.J['nh'] + V((.05, .05, .06)), (0, (1 - q) * 20 * D, 0))
        f0.pose(add(CR0, lean=br * 1.5, nk=K(t, (2.6, 0.), (2.9, 14.), (3.5, 6.))), (-1.3, -.1), 0, nh=(-.93, -.25, .8 + .01 * br), fh=(-.91, .05, .8 + .01 * br)); ck(f0.J['nh'] + V((.07, .15, .04)))
        f1.pose(add(CR1, lean=-br * 1.5 + K(t, (3.3, 0.), (3.55, -8., 'b'))), (1.38, .35), math.pi, nh=(1.16, .12, .98 + .012 * br))   # finger on the lips
        d = K(t, (3.529, 0.), (3.62, .1, 'o'), (3.98, .92, 's')); sd(d); hl.data.energy = 170 * ss(d * 1.4); vis = t > 3.5; couple(g, r, .5, K(t, (3.5, 1.8), (4.05, 1.3)) if vis else 9, a, wk=K(t, (3.5, 1.), (3.9, 1.), (4.05, 0.)), u=K(t, (3.5, 0.), (4.05, 1.)))
        cl.data.energy = 34 * (1 + .1 * math.sin(t * 31) * math.sin(t * 13)); sh = 1 - .8 * math.exp(-((t - 3.25) / .16) ** 2)   # their shadow crosses the light under the door
        return dict(cam=((0, -8.6, 1.75), mix((0, 0, 1.42), (.14, 0, 1.38), ss((t - 2.1) / 1.8)), K(t, (2.02, 36.), (4.02, 33.5, 'l'))), caps=pop("SHH! SHE'S COMING!", (.5, .13), 1.3, t, 2.05, 3.62),
                    air=dict(halos=[((-.86, -.3, 1.15), .34, (1, .5, .16), .42), (h.J['nh'] + V((.05, 0, .2)), .1, (1, .85, .5), .4 * q), ((-.95, 1.6, 1.7), .28, (.3, .42, 1), .2), ((.5, 1.3, .06), .22, (1, .7, .35), .3 * sh), ((.5, 1.5, 1.2), .5, (1, .75, .4), .42 * ss(d * 1.4))], sat=1.2), figs=dict(hero=h, fr0=f0, fr1=f1, **(dict(gf=g, riv=r) if vis else {})))
    return upd
def late(fn):
    def make(c, cam):
        def on(f, *x):
            G[0] = NB2
            try: return f(*x)
            finally: G[0] = NB
        u = on(fn, c, cam); return lambda t, a: on(u, t - LOOP, act(t - LOOP))
    return make
def old(fn, k):
    def make(c, cam):
        u = fn(c, cam)
        def upd(t, a): o = bt(bi(t) + k, B); return u(o, act(o))
        return upd
    return make
def close(d, loc, tgt, fov, **k): d['cam'] = (loc, tgt, fov); d['sub'] = 1; d.update(k); return d   # cut-in to a detail inside the same shot
def freehand(f, a, k, nh, fh):
    """pose f with args a; k = 0 hands on nh/fh, 1 = free swinging arms, in between a blend (never switch IK off in one frame)"""
    p, root, yaw, kw = a
    if k <= 0: return f.pose(p, root, yaw, nh=nh, fh=fh, **kw)
    J = f.pose(p, root, yaw, **kw)
    return J if k >= 1 else f.pose(p, root, yaw, nh=mix(tuple(nh), tuple(J['nh']), k), fh=mix(tuple(fh), tuple(J['fh']), k), **kw)
def wa(y=100, **q): return [('WA', dict(dict(y=y, name='Girlfriend', heart=True, status='online'), **q), 1)]
def slide(r, a, b=99, d=420): return K(r, (a, -d), (a + .3, 14., 'o'), (a + .5, 0.), (b, 0.), (b + .5, -d - 160., 'i'))
def scr(p, loc, tgt, fov): h = 2 * (p[1] - loc[1]) * math.tan(fov * D / 2); return .5 + (p[0] - tgt[0]) / (h * .5625), .5 - (p[2] - tgt[2]) / h
def phone(c, e=6): m = mat('ph', (.6, .8, 1), e); g = group(c, lambda: box((0, 0, 0), (.042, .1, .19), m, c), (0, 0, 0)); return g, m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], light('POINT', (0, 0, -5), None, 0, (.5, .72, 1), .05, c)
def s_hook(c, cam):   # ONE thing: he texts her, alone in the phone light; the lights come on and show the surprise only after her answer
    world((.3, .25, .3), .5); bg = S.world.node_tree.nodes['Background'].inputs[1]; room(c, **LIVE, door=0, window=((.16, .2, .5), 1.1)); b0 = set(c.objects); party(c); PT = [o for o in c.objects if o not in b0]; h = hero(c); ph, em, L = phone(c); rg = group(c, lambda: ring(c, (0, 0, 0), 1.45), (0, 0, 0)); a1 = light('AREA', (-2, -5, 3.6), (0, 0, 1), 190, (1, .78, .55), 2, c); a2 = light('SPOT', (.2, -.6, 3.9), (0, 1.5, 2.5), 90, (1, .72, .5), .3, c, 80); light('SPOT', (.9, -4.2, 2.6), (-.1, -.3, 1.2), 330, (.72, .82, 1), .5, c, 26)
    T0 = "I'm working late tonight"
    def upd(t, a):
        r = bi(t); yes = K(r, (2.85, 0.), (3.4, 1., 'b'), (4.0, 0.)); q = K(r, (4.0, 0.), (4.8, 1., 's')); on_ = K(r, (3.95, 0.), (4.35, 1., 's')); m = .2 + .8 * on_; br = osc(t, .5, 1); hop = .06 * math.sin(math.pi * max(0, min(1, (r - 3.05) / .7))); tap = .012 * abs(math.sin(t * 22)) * (r < 1.2)
        h.pose(P(lean=3 + br * .6 - 5 * yes, nk=K(r, (0, 24.), (2.9, 26.), (3.3, 4., 'b'), (4.0, 6.), (4.8, 20.)), nth=3 + 10 * yes, nkn=5 + 22 * yes * ss(hop / .035), fth=-5 - 6 * yes, fkn=5 + 20 * yes * ss(hop / .035)), (-.12, -.3), 0, rz=.868 + hop, nh=mix((.24, -.46, 1.2), (.1, -.5, .84), q), fh=mix(mix((.21, -.12, 1.17 + tap), (.02, .05, 1.78), yes), (.3, -.1, 1.12), q))
        H = h.J['nh']; ph(H + V((.05, .02, .1)), (0, (-24 - 40 * q) * D, 0)); on = 1 - q; em.default_value = 6 * on; L.data.energy = 7 * on; L.location = H + V((.0, -.2, .24)); rg(h.J['fh'] + V((.09, .0, .08)) if q > .05 else (0, 0, -5))
        for o in PT: o.hide_render = r < 4.0   # nothing but him until the lights come on
        a1.data.energy = 190 * m; a2.data.energy = 90 * on_; bg.default_value = .5 * m
        n = int(K(r, (-.35, 0.), (1.0, len(T0), 'l'))); M = ([(T0, 1, '21:47', 1 if r < 1.75 else 2, True)] if r >= 1.15 else []) + ([('Ok babe. Going to sleep', 0, '21:48', 0, True)] if r >= 2.7 else [])
        return dict(cam=((0, -8.6, 2.0), (0, 0, K(r, (0, 1.62), (3.8, 1.66), (5.1, 2.05, 's'))), K(r, (0, 28.5), (3.8, 27.2, 'l'), (5.1, 36.2, 's'))), caps=wa(y=100, dy=K(r, (-.12, 230.), (.42, -10., 'o'), (.62, 0.)), msgs=M, an=[K(r, (1.15, 0.), (1.55, 1., 'b')), K(r, (2.7, 0.), (3.1, 1., 'b'))], body=268, bar=(T0[:n] + ('|' if math.sin(t * 20) > -.3 else '')) if r < 1.15 else '', typing=t if 1.9 < r < 2.7 else None), air=dict(halos=[(H + V((.05, 0, .1)), .2, (.5, .75, 1), .55 * on), (h.J['fh'] + V((.09, 0, .2)), .12, (1, .85, .5), .5 * q), ((0, 1.5, 2.6), .6, (1, .5, .3), .12 * on_)], sat=1.2, top=.7), figs=dict(hero=h))
    return upd
def s_club(c, cam):   # then ONE thing: where she really is
    world((.1, .03, .09), .6); club(c); g, r_ = girl(c), rival(c); x, y = .05, -.2; ph, em, L = phone(c, 5); neon = MATS['neon'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; X2 = gait(2, False, .95)[1]
    def upd(t, a):
        r = bi(t) - 6; w = min(2, max(0, r)); wp, wx, _ = gait(w, False, .95); q = K(r, (1.75, 0.), (2.25, 1., 's')); sw = osc(t, .55, .6); gx = x + .175 + (X2 - wx); pk = K(r, (.55, 0.), (1.1, 1.))
        r_.pose(mix(P(lean=-2, nk=-4), P(lean=6 + 1.6 * sw, nk=12 + osc(t, .9, 3), nth=4, nkn=6, fth=-10, fkn=8), q), (x - .185, y), 0, nh=mix((x + .28, y - .2, K(r, (0, .95), (.8, 1.22))), (x + .2, y - .12, 1.02), q), fh=mix((x + .26, y + .2, K(r, (0, .95), (.9, 1.3))), (x + .22, y + .06, 1.18), q))
        g.sway = .25 * (1 - q) + .1 * sw; kk = K(r, (2.2, 20.), (2.9, 80., 'b')) + 6 * sw
        g.pose(mix(wp, P(lean=4 + 1.6 * sw, nk=-14 + osc(t, .9, 4, .3), nth=-8, nkn=kk, fth=2, fkn=4), q), (gx + .012 * sw, y), math.pi, nh=mix(mix((gx - .3, y - .18, 1.2), (gx - .05, y - .2, .82), pk), (x - .22, y - .16, 1.36), q), fh=mix((gx - .12, y + .1, .85), (x - .16, y + .1, 1.5), q))
        on = 1 - pk; H = g.J['nh']; ph(H + V((-.05, .02, .1)) if on > .03 else (0, 0, -5), (0, 24 * D, 0)); em.default_value = 5 * on; L.data.energy = 4 * on; L.location = H + V((-.1, -.2, .2)); fl = 1 + .1 * math.sin(t * 47) * (math.sin(t * 5) > .6); neon.default_value = 7 * fl
        return dict(cam=((0, -8.6, 1.6), (0, 0, 1.45), K(r, (0, 34.), (2.2, 32.5), (4, 28.5, 'l')) * punch(t, [bt(8)], .03)), caps=pop('"GOING TO SLEEP"', (.5, .13), 1.45, t, bt(6.15)), air=dict(halos=[((0, 1.5, 2.36), .75, (1, .08, .5), .42 * fl), (H + V((-.04, -.1, .08)), .13, (.5, .75, 1), .45 * on), ((0, .6, .1), .8, (.9, .05, .3), .14)], blur=1.6, focus=8.9, sat=1.2), figs=dict(gf=g, riv=r_))
    return upd
CR = Ramps([(bt(14.6), bt(17), .28, bt(17.6))], 50)
def s_caught(c, cam):   # they see each other: she freezes, pushes him off, "babe, it's a mistake", the ring drops
    world((.5, .4, .3), .5); room(c, **LIVE, door=1, window=((.05, .09, .25), 1)); party(c); h, f0, f1, g, rv = hero(c), friend(c, 0), friend(c, 1), girl(c), rival(c); rg = group(c, lambda: ring(c, (0, 0, 0), 1.45), (0, 0, 0)); ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.0), (0, 0, 0)); wl = S.world.node_tree.nodes['Background'].inputs[1]
    k1 = light('AREA', (0, -1.5, 3.3), (0, 0, 0), 130, (1, .86, .66), 1.6, c); k2 = light('AREA', (-2, -6, 3), (0, 0, 1), 130, (1, .9, .8), 2, c); cf = conf(c, 150, 0, None, 3, [(-1.3, .1, 1.0), (1.35, .1, 1.1)], CR(bt(13.96))); sb = lambda q: bt(14 + q); W0, W2 = gait(0, False, .95)[1], gait(2, False, .95)[1]
    def upd(t, a):
        r = bi(t) - 14; ca = CR(t); cf(ca); br = osc(ca, .7, 1); up = K(r, (0, 0.), (.4, 1., 'b'), (3.4, 1.), (4.4, 0.)); sad = K(r, (6.95, 0.), (8.6, 1.)); hurt = K(r, (1.6, 0.), (2.8, 1.))
        h.pose(add(KN, lean=K(r, (0, -3.), (.5, 2., 'b'), (1.6, 0.), (2.8, -7.), (7, -5.), (8.4, 7.), (10, 17.)) + br * .5, nk=K(r, (1.4, 0.), (2.2, -8.), (7, -5.), (8.2, 14.), (10, 32.))), (-.42, -.55), 0, nh=mix(mix((.08, -.65, 1.0), (.03, -.67, .93), hurt), (-.12, -.7, .62), sad), fh=mix((.04, -.45, .96), (-.05, -.42, .66), sad))
        if r < 7: rg(h.J['nh'] + V((.05, .05, .06)))
        else: s = min(1, (r - 7)); w = (r - 8) * .49; bz = 0 if w < 0 else .13 * abs(math.sin(min(w, .5) / .25 * math.pi)) * (1 if w < .25 else .3) * (w < .5); rg((.08 + .06 * s + .08 * ss(w / .5), -.62 - .27 * s, max(.99 + (.035 - .99) * s * s, .035 + .24 * abs(math.sin(math.pi * s))) + bz), (0, -360 * s * D, 0))
        f0.pose(add(CR0, lean=-10 * up + 6 * sad, nk=10 * sad + 8 * up), (-1.3, -.1), 0, nh=(-.93, -.25, .8 + .16 * up - .08 * sad), fh=(-.91, .05, .8 + .16 * up - .08 * sad)); ck(f0.J['nh'] + V((.07, .15, .04))); f1.pose(mix(CR1, UP1, max(0, up)), (1.38, .35), math.pi)
        see = K(r, (1.0, 0.), (1.7, 1.)); push = K(r, (3.0, 0.), (3.35, 1., 'o')); ty = K(r, (1.6, 0.), (2.9, 1.)); bk = K(r, (3.05, 0.), (3.9, 1., 'o')); u = max(0, min(2, r - 4)); wk = u if 0 < u < 2 else 0; gp, gx_, _ = gait(u, False, .95); gone = K(r, (4.0, 0.), (4.6, 1.)); cry = K(r, (6.3, 0.), (7.0, 1.))
        # he: turns to the room, gets pushed back into the doorway, hands up
        rv.pose(P(lean=5 - 9 * see - 8 * push * (1 - bk) , nk=12 - 16 * see, nth=3 + 12 * push * (1 - bk), nkn=5 + 12 * push * (1 - bk), fth=-6, fkn=6), (.33 + .34 * bk, 1.05 + .42 * bk), -math.pi * ty, nh=mix(mix((.67, .95, 1.05), (.2, .86, .84), see), (.42 + .1 * bk, 1.1, 1.18), bk), fh=mix(mix((.7, 1.11, 1.2), (.3, 1.15, .84), see), (.5 + .12 * bk, 1.4, 1.14), bk))
        # she: breaks the kiss, freezes, pushes him off, two steps to the hero with her hand out, then covers her face
        x0 = .67 + .09 * see * (1 - gone); x1 = x0 - (gx_ - W0) * .24; y1 = mix(1.05, -.12, ss(u / 2)); base = mix(P(lean=4 - 12 * see + 14 * push * (1 - gone), nk=-14 + 14 * see, nth=-8 + 14 * see, nkn=20 - 12 * see, fth=-8 * see), gp, gone if u < 2 else 1); reach = K(r, (4.4, 0.), (5.2, 1., 'b')); base = add(base, lean=7 * reach - 5 * cry, nk=16 * cry + 3 * osc(t, 1.6, 1) * reach)
        nh = mix(mix((.4, .93, 1.45), (x1 - .16, y1 - .16, 1.34), see), (.42, 1.0, 1.22), push * (1 - gone)); nh = mix(nh, (x1 - .36, y1 - .14, 1.24 + .03 * osc(t, 1.6, 1)), reach); nh = mix(nh, (x1 - .13, y1 - .18, 1.5), cry); fh = mix(mix((.34, 1.15, 1.5), (x1 - .13, y1 + .1, 1.32), see), (.44, 1.14, 1.2), push * (1 - gone)); fh = mix(fh, (x1 - .2, y1 + .12, 1.0), reach); fh = mix(fh, (x1 - .11, y1 + .1, 1.52), cry)
        g.sway = .2 * (reach - .5) * math.exp(-max(0, r - 5.2)) + .12 * push * (1 - gone); g.pose(base, (x1, y1), math.pi + .7 * math.sin(math.pi * u / 2), nh=nh, fh=fh)
        m = 1 - .5 * ss((r - 8.1) / 1.6); k1.data.energy = 130 * m; k2.data.energy = 130 * m; wl.default_value = .5 * (.55 + .45 * m)
        d = dict(cam=((0, -8.6, 1.75), mix((.1, 0, 1.42), (.02, 0, 1.3), ss((r - 7) / 2)), K(r, (0, 34.), (.4, 37., 'o'), (3, 36.), (5.5, 34.5), (8, 35.), (10, 33., 'l')) * punch(t, [sb(3.1), sb(8)], .045)), shake=kick(t, [sb(8)], .035), caps=pop('SURPRI...', (.5, .125), 1.7, t, sb(.03), sb(2.9)) + pop("BABE, IT'S A MISTAKE", (.5, .125), 1.3, t, sb(4.2), sb(7.35)),
                    air=dict(halos=[((.5, 1.5, 1.3), .5, (1, .85, .6), .3 * m)], top=.5, gain=.88, sat=1.25 - .5 * ss((r - 7.9) / 1.6), flash=K(r, (0, .8), (.27, 0., 'o'))), figs=dict(hero=h, fr0=f0, fr1=f1, gf=g, riv=rv))
        if r >= 7.35: close(d, (.2, -8.6, .62), (.2, -.8, .2), K(r, (7.35, 9.6), (10, 8.6, 'l')) * punch(t, [sb(8)], .05), caps=[])   # the ring hits the floor
        return d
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
        ph(h.J['nh'] + V((.05, .03, .1 - .06 * q)), (0, (-24 + 70 * q) * D, 0)); em.default_value = 6 * on; L.data.energy = 13 * on; L.location = h.J['nh'] + V((.12, -.2, .2))
        return dict(cam=((0, -8.6, 1.6), (-.1, 0, 1.47), K(t, (7.477, 35.), (10.45, 33., 'l'))), caps=[('CHAT', dict(dy=K(t, (7.93, -330.), (8.09, 12., 'o'), (8.18, 0.))), 1)] if t > 7.93 else [],
                    air=dict(shafts=[(WS, (.35, .5, 1), .2)], halos=[(h.J['nh'] + V((.08, 0, .06)), .24, (.45, .7, 1), .5 * on), ((-.95, 1.6, 1.7), .3, (.3, .45, 1), .18)], sat=1.2), figs=dict(hero=h))
    return upd
def s_drop(c, cam):   # v4: he sits in his own hell (dark, red, embers), one hand reaches in, and the pull lands exactly on the drop: light, air, everything flies
    world((.05, .06, .16), .5); bg = S.world.node_tree.nodes['Background']; room(c, **LIVE, door=0, window=((1, .93, .8), 5)); cards = banner(c, 'MARRY ME?', BC, drop=DROPA); seat(c, -.95, -.1); h, f = hero(c), friend(c, 0); [bottle(c, x, y, l, a) for x, y, l, a in ((1.05, .3, 1, .5), (1.2, -.6, 0, 0))]
    key = light('SPOT', (-1.6, 4.6, 4.6), (.1, -.9, 0), 7000, (1, .84, .6), .08, c, 45); fill = light('AREA', (2, -6, 3.5), (0, 0, 1), 420, (.92, .92, 1), 2.5, c); ml = light('SPOT', (.55, .2, 3.3), (.6, .9, 2.4), 0, (1, .85, .6), .1, c, 90)
    red = light('POINT', (-.35, -.9, .12), None, 0, (1, .09, .03), .25, c); rim = light('SPOT', (2.4, -1.2, 2.6), (-.2, -.2, 1.1), 0, (1, .78, .5), .2, c, 40); sky = MATS['sky'].node_tree.nodes['Principled BSDF'].inputs
    rd = random.Random(5); FALL = {i: (rd.uniform(-1.6, 1.8), rd.uniform(-2.6, -1.2), rd.uniform(1.2, 2.3), rd.uniform(-7, 7), rd.uniform(-5, 5)) for i in (1, 2, 4, 8)}
    em = mat('ember', (.9, .2, .03), 1.6, ecol=(1, .3, .05)); EMB = [(new(ball(), em, c, 999), rd.uniform(-1.5, 1.1), rd.uniform(-1.3, .6), rd.uniform(0, 2.6), rd.uniform(.35, .8), rd.uniform(.01, .024), rd.uniform(0, 6)) for _ in range(60)]; hall_ = MATS['hall'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    UPN = P(lean=-2, nk=-14, nsh=-6, nel=12, fsh=6, fel=14); AIR = P(lean=26, nk=-30, nth=-30, nkn=46, fth=16, fkn=66); T3 = bt(32)
    def upd(t, a):
        r = bi(t) - 29; lit = r >= 3 - 1e-3; s = max(0, t - T3); flare = math.exp(-s * 3.2) if lit else 0; bd = ss(r / 2.6); beat = math.exp(-(r % 1) * 5)
        clk = K(r, (3, 0.), (3.22, .16, 'o'), (3.8, .27, 'l'), (4.05, .4, 'i'), (5.3, 1.05, 'l'))   # the air stands still for half a beat after the bang
        if not lit: dangle(cards, t, 3)
        else:
            for i, (vx, vy, vz, w1, w2) in FALL.items():
                _, _, p, r0 = cards[i]; k = clk; tf = (vz + math.sqrt(vz * vz + 16.8 * p[2])) / 8.4; k = min(k, tf); q = V((p[0] + vx * k, p[1] + vy * k, max(p[2] + vz * k - 4.2 * k * k, .02))); g = ss((clk - tf + .12) / .12); setcard(cards[i], q, mix((r0[0] + w1 * k, r0[1] + w2 * k, r0[2]), (-90 * D, 0, vx), g))
        for o, x, y, z0, v, rad, ph in EMB:
            t0 = min(t, T3) - bt(29); z = (z0 + v * t0) % 2.7; x_ = x + .06 * math.sin(2 * t0 + ph); g = clk / .16; ex, ez = x_ + .35, z - 1.0; n = math.hypot(ex, ez) + .15
            at(o, (x_ + ex / n * 1.5 * g ** .7, y - .5 * g, z + ez / n * 1.7 * g ** .7) if lit else (x_, y, z), rad * (bd if not lit else max(.0, 1.5 - .33 * g) + .0001))
        # light: cold and dying before, red heat from below on every beat, then the morning breaks in
        key.data.energy = 7000 * (1 + .9 * flare) if lit else 260; key.data.color = (1, .84, .6) if lit else (.4, .5, 1); fill.data.energy = 420 * (1 + .5 * flare) if lit else 34; fill.data.color = (.92, .92, 1) if lit else (.45, .55, 1); red.data.energy = 0 if lit else (40 + 75 * beat) * bd + 8; hall_.default_value = 6 if lit else .7; rim.data.energy = 0 if lit else 150 * K(r, (.2, 0.), (1.6, 1.))
        bg.inputs[0].default_value = (.5, .52, .66, 1) if lit else (.05, .06, .16, 1); bg.inputs[1].default_value = .75 if lit else .42; sky['Emission Strength'].default_value = 5 + 6 * flare if lit else .5; sky['Emission Color'].default_value = (1, .93, .8, 1) if lit else (.16, .22, .6, 1)
        # acting
        y = K(r, (2.94, 0.), (3.0, .1, 'i'), (3.27, 1., 's')); y2 = K(r, (3, 0.), (3.5, 1., 's')); ld = K(r, (3.74, 0.), (4.0, 1., 'i')); sq = math.exp(-(r - 4) * 5) * (r >= 4); let = K(r, (5.0, 0.), (5.45, 1.)); slap = K(r, (5.45, 0.), (6, 1., 'i')); reach = K(r, (1.35, 0.), (1.95, 1., 'b')); lift = K(r, (1.95, 0.), (2.5, 1.)); br = osc(t, .8, 1); tr = .006 * math.sin(t * 55) * (2.5 < r < 3)
        wk = min(2, max(0, r)); wp, wx, _ = gait(wk, False, .98); fx = .52 + (gait(2, False, .98)[1] - wx); hx = mix(-.68, -.3, y); hop = .24 * y * (1 - ld) + .03 * math.sin(math.pi * max(0, min(1, (r - 3.2) / .55)))
        gp = mix(mix((0, -.38, 1.1 + tr), (.16, -.42, 1.4), y), (.12, -.42, 1.2), ld); sit = P(lean=K(r, (0, 38.), (1.9, 36.), (2.5, 22.), (3, 18.)) + br, nk=K(r, (0, 46.), (1.4, 44.), (2.0, 8., 'b')), **SIT)
        hp = mix(mix(sit, AIR, y), UPN, ld); hp['nth'] += 24 * sq; hp['nkn'] += 46 * sq; hp['fth'] += 18 * sq; hp['fkn'] += 40 * sq; hp['lean'] += 14 * sq + kick(t, [bt(35)], 5, 3, 6); hp['nk'] += K(r, (3.9, 0.), (4.05, 34., 'o'), (4.5, 30.), (4.8, 0., 'b')) + br * .6
        rest = (-.3, -.38, .62); hh = mix(mix(rest, gp, lift), (hx + .04, -.34, .74), let); fh_ = mix(mix((-.45, .05, .62), (hx - .32, .1, 1.5), y2), (hx - .02, .06, .74), ld)
        h.pose(hp, (hx, -.2), 0, rz=mix(mix(.6, .868, y), .868, ld) + hop - .075 * sq, nh=hh, fh=fh_)
        qq = K(r, (1.7, 0.), (2.0, 1.)); fp = mix(wp, P(lean=20, nk=-6, nth=16, nkn=10, fth=-16, fkn=6), qq); fp = mix(fp, P(lean=-15, nk=6, nth=16, nkn=10, fth=-16, fkn=6), y * (1 - let)); fp = mix(fp, P(lean=4, nk=-6, nth=16, nkn=10, fth=-16, fkn=6), let)
        fh = mix(mix((fx - .2, -.4, .8), (gp[0] + .02 + .13 * (1 - lift), gp[1], gp[2] - .08 * (1 - lift)), reach), mix((.12, -.42, 1.62), (-.18, -.34, 1.36), slap), let); f.pose(fp, (fx, -.25), math.pi, nh=fh, fh=mix((fx + .1, 0, .82), (fx + .34, .05, 1.15), y * (1 - ld)))
        ml.data.energy = 110 * let
        if r < 3: cm = ((0, -8.6, 1.75), mix((.06, 0, 1.42), (-.14, 0, 1.22), ss(r / 2)), K(r, (0, 36.), (2, 29., 's')) * (1 - .012 * beat))
        else: cm = ((0, -8.6, 1.75), K(r, (3, (.0, 0, 1.28)), (3.3, (-.02, 0, 1.44), 'o'), (5, (0, 0, 1.5)), (7, (.2, 0, 1.68))), K(r, (3, 13.), (3.16, 41., 'o'), (3.45, 37.5), (4, 34.5, 'l'), (5, 36.), (7, 32.5)) * punch(t, [bt(35)], .08))
        d = dict(cam=cm, roll=K(r, (3, -13.), (3.3, 5., 'o'), (3.9, 2.), (4.0, 0.)) if lit else -1.6 * bd, caps=pop('GET UP, BRO.', (.5, .13), 1.4, t, bt(30.2), T3 - .034), shake=kick(t, [T3], .075, 19, 6) + kick(t, [bt(33), bt(35)], .035),
                 air=dict(shafts=[(WS, (1, .86, .62), .4 + .5 * flare)] if lit else [], halos=[((-.95, 1.6, 1.7), .34 + .6 * flare, (1, .9, .72), .25 + .4 * flare), ((.72, 1.45, 2.65), .24, (1, .3, .25), .5 * let)] if lit else [((-.4, -.6, .1), .95, (1, .13, .04), (.4 + .35 * beat) * bd), ((-.95, 1.6, 1.7), .3, (.3, .4, 1), .15)],
                          top=.6, sat=1.25 if lit else .8, gain=.95 if lit else .92 * K(r, (2.8, 1.), (2.97, .1, 's')), flash=(.62 if s < .02 else .3 if s < .05 else .1 if s < .085 else 0.) if lit else 0.), figs=dict(hero=h, fr0=f))
        if 2 <= r < 3: g = V(gp); close(d, (g.x + .02, -8.6, g.z + .1), (g.x + .02, 0, g.z + .02 * (r - 2)), K(r, (2, 8.6), (2.5, 7.8, 's'), (3, 6.6, 'i')) * (1 - .02 * beat), roll=-2 - 2 * (r - 2))   # only the two hands
        if 4 <= r < 5: q = h.J['head']; close(d, (q.x + .1, -8.6, 1.6), (q.x + .1, 0, 1.42), K(r, (4, 15.), (4.22, 11.5, 'o'), (5, 10.6, 'l')), sub=2, roll=K(r, (4, 5.), (4.3, 0., 'o')))   # he comes up for air
        return d
    return upd
def s_alone(c, cam):
    u = s_night(c, cam)
    def upd(t, a):
        r = bi(t) - 24; o = K(r, (0, 7.6), (3.5, 9.3, 'l'), (5, 10.4, 'l')); d = u(o, o); (l, g, f) = d['cam']; d['cam'] = ((l[0], l[1], 2.05), (g[0], g[1], 1.98), K(r, (0, 36.), (5, 34., 'l'))); z = K(r, (.5, 0.), (1.6, 1.)); d['cam'] = mix(((.45, -8.6, .62), (.45, -.9, .2), 8.8), d['cam'], z)   # same ring, same spot: hours later
        d['caps'] = wa(msgs=[("I'm so sorry", 0, '02:14', 0, False)] + ([('Please talk to me', 0, '02:14', 0, False)] if r > 2.5 else []), an=[1, K(r, (2.5, 0.), (2.9, 1., 'b'))], typing=t if 1.9 < r <= 2.5 else None, body=268, dy=slide(r, 1.25)) if r > 1.25 else []; return d
    return upd
MIR = [(-.4, 1.86), (.42, 1.94), (-.42, 1.66), (.42, 1.54), (-.4, 1.34), (.34, 1.22)]
def stepz(r, L):   # zoom in steps: one snap per beat with a small overshoot, then a slow creep so it never parks
    i = max(0, min(int(r), len(L) - 1)); f = r - i; p = L[max(0, i - 1)]; return (L[i] + (p - L[i]) * math.exp(-f * 11) * math.cos(f * 8)) * (1 - .022 * f)
def s_mirror(c, cam, two=False):   # the camera is the mirror: steam, he wipes it, looks himself in the eye
    world((.12, .2, .2), .5); T = mat('tile', (.2, .36, .35), rough=.6); G = mat('grout', (.13, .25, .25)); box((0, 1.2, 2), (7, .1, 5), T, c, idx=1); [box((0, 1.14, z * .32), (7, .01, .014), G, c, idx=1) for z in range(2, 12)]; [box((x * .32, 1.14, 2), (.014, .01, 5), G, c, idx=1) for x in range(-7, 8)]
    box((0, -.95, .9), (4, .5, .07), mat('sink', (.72, .78, .76), rough=.4), c); box((0, -.8, .4), (4, .3, .95), mat('sinkb', (.06, .1, .11)), c); box((1.05, 1.1, 1.25), (.55, .06, 1.4), mat('towel', (.6, .55, .45)), c); box((.62, -.95, 1.03), (.1, .1, .2), mat('cup', (.15, .3, .4)), c); [along(new(tube(), mat('br%d' % k, q), c, nid()), (.6 + .04 * k, -.95, 1.05), (.6 + .09 * k, -.97, 1.27), .012) for k, q in enumerate(((.8, .1, .1), (.9, .75, .2)))]
    F = mat('mfr', (.015, .02, .025)); y = -2.0; [box(p, s, F, c, idx=2) for p, s in (((-1.75, y, 1.5), (1.6, .05, 5)), ((1.75, y, 1.5), (1.6, .05, 5)), ((0, y, 3.3), (4, .05, 1.2)), ((0, y, -.12), (4, .05, 1.2)))]; box((0, y - .05, 2.86), (1.0, .05, .07), mat('tubel', (.85, 1, .97), 7), c, idx=999)
    h = hero(c, far=(.93, .92, .90)); light('AREA', (0, -2.2, 3.0), (0, -.2, 1.3), 70, (.78, 1, .95), .8, c); light('SPOT', (0, .2, 3.8), (0, -.4, 1), 260, (.7, 1, .93), .3, c, 60)
    if two:   # days later, same mirror: clean glass, straight back, the two letters he kept
        for k, ch in enumerate('ME'):
            box((-.15 + .3 * k, y - .06, 2.0), (.25, .01, .3), mat('mc%d' % k, BC[k], .06), c); q_ = text(ch, (-.15 + .3 * k, y - .08, 2.0), .21, mat('mw', (1, .97, .93), .6), c, FONT); q_.pass_index = 999
        light('AREA', (1.5, -5, 3), (0, 0, 1.4), 90, (1, .9, .75), 1.2, c)
        def upd2(t, a):
            r = bi(t) - 64; up = K(r, (.1, 0.), (.9, 1., 'b')); fx = K(r, (1.1, 0.), (1.6, 1.), (2.5, 1.), (2.9, .6)); tug = .03 * math.sin(math.pi * max(0, min(1, (r - 1.7) / .5))); br = osc(t, .5, 1); nod = 7 * math.sin(math.pi * max(0, min(1, (r - 2.3) / .6)))
            h.pose(P(lean=mix(14, -2, up) + br * .6, nk=mix(30, -4, up) + nod, nth=4, nkn=3, fth=4, fkn=3), (0, -.3), -math.pi / 2, bulk=1.27, nh=mix((-.36, -.8, .98), (-.12, -.62, 1.33 - tug), fx), fh=mix((.36, -.8, .98), (.12, -.62, 1.33 - tug), fx))
            return dict(cam=((0, -8.6, 1.6), (0, 0, 1.5), stepz(r, [22, 19.5, 16.5])), caps=pop('DAY 700', (.5, .10), 1.4, t, bt(64.1)), air=dict(halos=[((0, y, 2.86), .4, (1, .97, .85), .2)], sat=1.2, top=.7, focus=9.0), figs=dict(hero=h))
        return upd2
    def upd(t, a):
        r = bi(t) - 36 if not two else 9.; sk = max(0, min(4.999, (r - .5) * 2)); w = (int(sk) + ss((sk % 1) * 1.3)) / 5 if r < 3 else 1.; hd = K(r, (.2, 0.), (.5, 1.), (3.0, 1.), (3.45, 0.)); i = min(int(w * 5), 4); f = w * 5 - i; mx, mz = mix(MIR[i], MIR[i + 1], f); br = osc(t, .45, 1); lk = K(r, (3.45, 0.), (4.0, 1., 'i')); gr = K(r, (5, 0.), (5.6, 1.))
        h.pose(P(lean=16 + br - 3 * lk + 2 * gr, nk=mix(36, -10, lk) + (-14 * hd * (1 - lk)), nth=6, nkn=4, fth=6, fkn=4), (0, -.3), -math.pi / 2, bulk=1.04, nh=mix((-.33, -.82, .98), (mx * .8, -.86, mz * .86 + .12), hd), fh=(.33, -.82, .98))
        ZL = [30, 28, 25.5, 23, 15.5, 11.5]; tight = K(r, (3.95, 0.), (4.12, 1., 'o'), (5.45, 1.), (5.95, 0., 'q')); cm = ((0, -8.6, 1.6), (0, 0, mix(K(r, (0, 1.5), (6, 1.42, 'l')), h.J['head'].z - .03, .8 * tight)), stepz(r, ZL) if r < 5.45 else K(r, (5.45, stepz(5.45, ZL)), (6, 20.5, 'q')))   # one harder zoom on every beat, then back out for the match cut into the gym
        a0 = scr((-.95, y, 2.7), *cm); a1 = scr((.95, y, .48), *cm)
        return dict(cam=cm, caps=[('FOG', dict(rect=(a0[0], a0[1], a1[0], a1[1]), path=[scr((px, y, pz), *cm) for px, pz in MIR], n=w), K(r, (0, .88), (2.7, .8), (4, .35), (6, .12)))], air=dict(halos=[((0, y, 2.86), .45, (.7, 1, .93), .4)], sat=1.1, top=.75, focus=9.0), figs=dict(hero=h))
    return upd
def s_gym(c, cam):   # same hands, same spot: the sink becomes the bar
    world((.1, .12, .2), .5); gym(c); h = hero(c, far=(.93, .92, .90)); xr = gait(-1, True)[1]
    def bar():
        along(new(tube(), mat('steel', (.7, .72, .78)), c, nid()), (-1.0, 0, 0), (1.0, 0, 0), .02)
        for sg in (-1, 1):
            for x, rr in ((.72, .27), (.82, .27), (.91, .19)): along(new(tube(), mat('pl%d' % int(rr * 100), (.45, .03, .03) if rr > .2 else (.08, .08, .1)), c, nid()), (sg * x, 0, 0), (sg * (x + .07), 0, 0), rr)
    bp = group(c, bar, (0, 0, 0)); sp = light('SPOT', (0, -1.2, 5.2), (0, -.3, 0), 1100, (1, .92, .8), .12, c, 50); light('AREA', (-3, -5, 3), (0, 0, 1), 80, (.65, .75, 1), 2, c); light('SPOT', (0, -.6, 3.6), (0, 1.6, 2.7), 60, (1, .7, .4), .2, c, 80)
    along(new(lathe('lampd', [(0, 1), (.4, .75), (1, .12)]), mat('lsh', (.05, .05, .06)), c, nid()), (0, -.3, 3.62), (0, -.3, 3.82), .34); along(new(tube(), mat('bulb', (1, .95, .85), 9), c, 999), (0, -.3, 3.6), (0, -.3, 3.63), .29); H2, H4 = bt(44), bt(46)
    def upd(t, a):
        r = bi(t) - 42; z = K(r, (0, .97), (.55, .9), (1.0, 1.36, 'o'), (1.5, 1.25), (2, 1.82, 'b'), (2.4, 1.80), (3.0, 1.30), (3.35, 1.24), (4, 1.82, 'b'), (4.35, 1.80)); dip = K(r, (0, 4.), (.55, 26.), (1.0, 6., 'o'), (1.5, 26.), (1.85, 0., 'o'), (2.5, 2.), (3.0, 10.), (3.35, 26.), (3.8, 0., 'o')); rat = kick(t, [H2, H4], .02, 11, 7); tr = osc(t, 9, .004) * (z > 1.7); ln = K(r, (0, 15.), (.55, 24.), (1.0, 2.))
        go = K(r, (4.4, 0.), (5.0, 1.)); u = max(-1, r - 6); rp, rx, rz_ = gait(u, True); rx -= xr; yw = -math.pi / 2 * (1 - go); p = mix(P(lean=ln, nth=8 + dip * .5 + ln, nkn=dip, fth=8 + dip * .5 + ln, fkn=dip, nk=K(r, (0, -10.), (.55, -6.), (1, 6.), (2, -6.), (3, 6.), (4, -8.))), rp, go); hy = .3 if r < 4.4 else .3
        up = lambda s: (s * .33, -.4 - .3 * ss(1 - r) * (r < 1), z); freehand(h, (p, (tr + rx * go, -.3), yw, dict(rz=None if go < .02 else mix(.868, rz_, go), bulk=1.12)), K(r, (4.4, 0.), (4.95, 1.)), up(-1), up(1))
        s = max(0, t - bt(46.4)); zb = z + .01 - 4.9 * s * s; tf = math.sqrt((1.81 - .27) / 4.9); zb = zb if s < tf else .27 + .16 * abs(math.sin((s - tf) * 9)) * math.exp(-(s - tf) * 6); bp((tr, -.42 - .3 * ss(1 - r) * (r < 1) - .25 * min(1, s * 3), zb), (0, rat, 0)); cx = (tr + rx * go + .2) * K(r, (4.7, 0.), (6, 1.)); fallhit = bt(46.4) + tf
        return dict(cam=((cx, -8.6, 1.75), (cx, 0, 1.42), K(r, (0, 21.), (1.3, 36.5), (4, 35.), (6, 36.5)) * punch(t, [H2, H4], .06)), caps=pop('DAY 90', (.5, .155), 1.4, t, bt(42.8)), shake=kick(t, [H2, H4], .028) + kick(t, [fallhit], .02),
                    air=dict(shafts=[([(-.28, -.3, 3.6), (.28, -.3, 3.6), (1.35, -.3, 0), (-1.35, -.3, 0)], (1, .92, .78), .26)], halos=[((0, -.3, 3.6), .24, (1, .92, .75), .6)], top=0), figs=dict(hero=h))
    return upd
def s_rain(c, cam):
    world((.08, .11, .24), .7); street(c, 17, (-1.15, 2.9, 6.95, 11.0)); h = hero(c); light('AREA', (-3, -5, 4), (0, 0, 1), 170, (.6, .72, 1), 2, c); kl = light('AREA', (0, -4, 4), (0, 0, 1), 120, (.7, .78, 1), 2, c)
    u0 = math.floor(bph(15.906) + .5); un = lambda t: bph(t) - u0 - ss((bph(t) - (bph(SWING) - 2)) / 2)   # the slow-mo costs exactly one beat, so his foot still lands on the hit
    X = lambda t: gait(un(t), True)[1] - .5; dm = mat('drop', (.7, .78, 1), .6); O = [new(ball(), dm, c, 999) for _ in range(26)]; r = random.Random(9); DV = [(r.uniform(-1.6, 2.2), r.uniform(-.8, .5), r.uniform(1.0, 2.6), r.uniform(.008, .02)) for _ in O]
    XH = X(SWING)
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
        u = min(n, max(0, bph(t) - bph(18.39))); p, x, _ = gait(u, False); x = xe - gait(n, False)[1] + x; q = K(t, (19.7, 0.), (19.9, 1.)); d = K(t, (19.45, 0.), (19.62, -.25), (19.876, 1., 'i')); w = K(t, (19.95, 0.), (20.32, 1., 's'))
        p = mix(p, P(lean=8, nk=0, nth=22, nkn=14, fth=-20, fkn=10), q); p['lean'] = mix(-7 + osc(u, .5, 1.2), 10, max(0, d)) - 14 * w; p['nk'] = 6 - 14 * w; cr = V((x + .5, -.36, 1.13 + .012 * math.sin(u * 2 * math.pi))); cr = V(mix(tuple(cr), (.72, -.1, .985), max(0, d))) + V((0, 0, .1 * max(0, -d)))
        hz = cr.z - .2; h.pose(p, (x, -.4), 0, bulk=1.15, nh=mix((cr.x - .02, cr.y - .24, hz), (x + .1, -.52, .92), w), fh=mix((cr.x, cr.y + .16, hz), (x + .12 + .035 * math.sin(a * 7) * w, -.3, 1.45), w)); two(cr, (0, (2 * math.sin(u * math.pi) * (1 - q)) * D, 0))
        s = kick(t, [19.876], 6, 2.5, 7); f.pose(P(lean=K(t, (18.39, 24.), (19.2, 10.), (19.876, 14.), (20.3, 2.)) + s, nk=K(t, (18.39, 4.), (19.1, -12.)), nth=20, nkn=26, fth=-14, fkn=10), (1.22, .1), math.pi, nh=(.94, -.22, K(t, (18.39, .74), (19.4, .74), (19.7, 1.0), (20.2, 1.0))), fh=(.94, .12, K(t, (18.39, .74), (19.4, .74), (19.7, 1.0))))
        cx = K(t, (18.39, -1.71), (19.876, 0., 's')); ks.location.x = cx * .6
        return dict(cam=((cx, -8.6, 1.75), (cx + .05, 0, 1.42), (K(t, (18.39, 36.), (20.36, 34., 'l'))) * punch(t, [19.876], .06)), caps=pop('NIGHT SHIFT', (.5, .09), 1.3, t, 18.42), shake=kick(t, [19.876], .03),
                    air=dict(shafts=[([(cx * .6 - .35, -.3, 4.2), (cx * .6 + .35, -.3, 4.2), (cx * .6 + 1.5, -.3, 0), (cx * .6 - 1.5, -.3, 0)], (.7, .88, 1), .24)], halos=[((0, .95, 3.12), .2, (1, .1, .08), .35)], blur=1.4, focus=9.0, top=.45), figs=dict(hero=h, fr0=f))
    return upd
def s_truck(c, cam):   # last box in, he pulls the side door shut, and the door says whose truck it is
    world((.75, .55, .5), .6); yard(c); h, f = hero(c), friend(c, 0, False); light('AREA', (-3.5, -4, 3), (0, 0, 1), 280, (1, .86, .72), 1.5, c); X0, y0 = -.45, .44
    L = [o for o in c.objects if getattr(o.data, 'materials', None) and o.data.materials[0].name.split('.')[0] in ('kM', 'kE', 'cardt', 'ink')]; bpy.context.view_layer.update(); L = [(o, o.matrix_world.copy()) for o in L]; pn = box((X0, .70, 1.56), (1.94, .03, 1.7), mat('panel', (.95, .92, .86), .05), c); dk = box((X0, .685, 1.56), (1.86, .02, 1.6), mat('dark', (.035, .025, .04)), c); ins = []
    for x, z in ((.18, .95), (.18, 1.32), (-.24, .95), (.2, 1.69), (-.24, 1.32)): b0 = set(c.objects); box((x, .66, z), (.4, .05, .355), mat('crate', (.5, .3, .13), .02, .9), c); box((x, .632, z), (.07, .01, .357), mat('tape', (.75, .6, .38), .02), c); ins += [o for o in c.objects if o not in b0]
    cr = group(c, lambda: (box((0, 0, 0), (.4, .3, .355), mat('crate', (.5, .3, .13)), c), box((0, -.151, 0), (.07, .004, .357), mat('tape', (.75, .6, .38)), c)), (0, 0, 0)); n0 = gait(0, False)[1]; G3 = gait(3, False)[1]; hit = bt(65); shk = bt(68)
    def upd(t, a):
        r = bi(t) - 59; pq = K(r, (.5, 0.), (1.6, 1.)); off = K(r, (3.0, -1.95), (5.7, -.12), (6.0, 0., 'i')); xe = X0 + .94 + off; shut = r >= 6; yy = .665 if shut else y0
        for o, m in L: o.matrix_world = Matrix.Translation((off, yy - .69, 0)) @ m
        pn.location = (X0 + off, yy + .03, 1.56); [setattr(o, 'hide_render', shut) for o in ins + cr.objs + [dk]]
        cp = mix((-.12, -.12, 1.1), (-.66, .66, .95), 0) if False else mix((-.42, -.05, 1.12), (-.66, .62, .95), pq); cr(cp); ts = K(r, (1.7, 0.), (2.7, 1.)); u = max(0, min(3, r - 3)); gp, gx, _ = gait(u, False); wl = mix(-.95, xe + .26, ts)
        k = kick(t, [hit], 5, 2.6, 6) + kick(t, [shk], 4, 2.6, 6); st = K(r, (6.2, 0.), (6.8, 1.)); sh = K(r, (8.4, 0.), (9, 1., 'i')); hxx = mix(wl, .5, K(r, (6.2, 0.), (7.4, 1.)))
        p = mix(P(lean=8 * (1 - ts) + 6 * ts, nk=-2, nth=8, fth=-8, nkn=6, fkn=6), gp, K(r, (2.7, 0.), (3.1, 1.), (5.75, 1.), (6.15, 0.))); p = mix(p, P(lean=-3 + k, nk=-10, nsh=-6, nel=12, nth=5, fth=-5), st)
        h.pose(p, (hxx, mix(.08, -.1, st)), 0, bulk=1.2, nh=mix(mix((cp[0] + .02, cp[1] - .17, cp[2] - .16), (hxx + .05, -.05, .85), ts) if r < 6.2 else mix((hxx + .05, -.05, .85), (hxx + .02, -.2, .84), st), (hxx + .5, -.16, 1.14 + .03 * math.sin(math.pi * 3 * max(0, r - 9))), sh) if r < 6.2 or sh > 0 else mix((hxx + .05, -.05, .85), (hxx + .02, -.2, .84), st), fh=mix(mix((cp[0], cp[1] + .1, cp[2] - .15), (xe - .02, .42, 1.28), ts), (hxx - .02, .1, .84), st))
        fu = max(0, min(2, r - 6.6)); fp, fx, _ = gait(fu, False, .98); fxx = 1.42 + (gait(2, False, .98)[1] - fx); f.pose(mix(P(lean=2 + 3 * sh + k, nk=-6), fp, K(r, (6.6, 0.), (6.85, 1.), (8.4, 1.), (8.75, 0.))), (fxx, -.08), math.pi, nh=mix((fxx - .06, -.25, .85), (1.02, -.16, 1.14 + .03 * math.sin(math.pi * 3 * max(0, r - 9))), sh), fh=(fxx, .1, .84))
        d = dict(cam=((K(r, (0, -.25), (6, .12)) * (1 - ss((r - 6.4) / 2)), -8.6, 1.6), (K(r, (0, -.25), (6, .12)) * (1 - ss((r - 6.4) / 2)), 0, K(r, (0, 1.42), (6, 1.5), (8.6, 1.55))), K(r, (0, 34.), (6, 32., 's'), (6.4, 32.), (8.8, 45., 's'), (10, 44.)) * punch(t, [hit, shk], .045)), caps=pop('DAY 900', (.5, .12), 1.4, t, bt(65.3)), shake=kick(t, [hit], .03) + kick(t, [shk], .012),
                    air=dict(halos=[((-.2, 3.2, 3.3), .9, (1, .62, .25), .2), ((-1.6, -.8, .42), .14, (1, .75, .35), .6), ((1.6, -.8, .42), .14, (1, .75, .35), .6)] + ([((-.48, .6, 1.86), .4, (1, .4, .3), .4 * math.exp(-(t - hit) * 3))] if shut else []), top=0, focus=11.5, blur=.7, sat=1.18), figs=dict(hero=h, **(dict(fr0=f) if r > 6 else {})))
        if r >= 8.7: close(d, (.82, -8.6, 1.32), (.82, 0, 1.24), K(r, (8.7, 11.6), (10, 10.4, 'l')) * punch(t, [shk], .06), caps=[])   # the deal, close
        return d
    return upd
def s_home(c, cam):   # started by s_enter, which walks him in
    world((.6, .5, .38), .55); room(c, wall=(.5, .4, .34), floor=(.33, .17, .1), trim=(.85, .82, .76), door=0, window=((.06, .1, .28), 1), hall=(.05, .08, .2), hall_e=1, seed=2); banner(c, 'HAPPY B-DAY DAD', [(.95, .55, .08), (.1, .5, .6), (.85, .15, .3)], w=.2, sag=.12); balloon(c, -1.45, .9, 2.1, (.95, .55, .08)); balloon(c, -1.2, 1.1, 1.95, (.1, .5, .6)); balloon(c, 1.5, 1.1, 2.1, (.85, .15, .3))
    h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); k = Fig('kid', c, sc=.58, tee=(.08, .35, .75), shorts=(.05, .06, .12), shoes=(.1, .5, .6), hat=(.85, .15, .3)); w = Fig('wife', c, sc=.95, tee=(.1, .45, .4), skirt=(.85, .8, .7), hair=(.75, .45, .12)); f0, f1 = friend(c, 0), friend(c, 1)
    ck = group(c, lambda: cake(c, (0, 0, 0), True, 1.1), (0, 0, 0)); FL = [o for o in ck.objs if o.data.materials[0].name.startswith('flame')]; k1 = light('AREA', (0, -1.5, 3.3), (0, 0, 0), 120, (1, .84, .6), 1.6, c); k2 = light('AREA', (-2, -6, 3), (0, 0, 1), 115, (1, .9, .78), 2, c); cf = conf(c, 150, 24.78, None, 8, [(-1.25, .5, 1.7), (1.4, .4, 1.7)]); wl = S.world.node_tree.nodes['Background'].inputs[1]
    HUG = P(lean=22, nk=8, nth=62, nkn=95, fth=20, fkn=85); FLN = P(lean=-12, nk=-10, nth=-14, nkn=8, fth=14, fkn=6)
    def upd(t, a):
        cf(a); up = K(t, (24.75, 0.), (24.97, 1., 'b')); br = osc(a, 1.0, 1); bob = osc(t, 2.03, .5) + .5; q = K(t, (25.15, 0.), (25.68, 1., 's')); sq = K(t, (25.681, 0.), (25.95, 1., 'b')); off = t >= 27.539; m = K(t, (27.5, 1.), (27.62, .16)); m2 = K(t, (27.2, 1.), (27.5, .6)) * m
        u = K(t, (24.85, 0.), (25.62, 3.4, 'l')); kp, kx, kz = gait(u, True, .58); kx = -.62 + min(kx, .72); arr = K(t, (25.55, 0.), (25.70, 1.))
        h.pose(mix(mix(P(lean=4), FLN, up), HUG, q), (mix(.3, .52, q), mix(0, -.2, q)), math.pi / 2 * (1 + ss((t - 24.86) / .28)), bulk=1.22, nh=mix(mix((.2, .1, .85), (.08, -.12, 1.74), up), (mix(.12, .16, sq), -.32, .72), q), fh=mix(mix((.44, .1, .85), (.14, .22, 1.7), up), (mix(.12, .16, sq), 0, .8), q))
        k.pose(mix(kp, P(lean=12, nk=-10, nth=30 + 6 * br, nkn=20, fth=-30, fkn=30), arr), (mix(kx, .1 + .03 * sq, arr), -.35), 0, rz=kz + (.05 * math.sin(math.pi * arr)) if arr < 1 else None, nh=mix((kx + .3, -.5, .95), (.5, -.5, .8), arr), fh=mix((kx + .3, -.2, .98), (.55, -.1, .85), arr))
        wx = K(t, (26.1, 0.), (26.9, 1.)); bl = K(t, (27.0, 0.), (27.3, -.3), (27.5, 1., 'i')); w.sway = .05 * br; w.pose(P(lean=3 + 7 * max(0, bl) - 4 * max(0, -bl) + br, nk=8 * max(0, bl), nth=6 * math.sin(wx * math.pi), fth=-6 * math.sin(wx * math.pi), nsh=60, nel=30), (-.62 + .06 * wx, .25), 0, nh=(-.25 + .06 * wx, .1, 1.0 + .03 * up), fh=(-.25 + .06 * wx, .35, 1.0 + .03 * up)); ck((-.2 + .06 * wx, .2, 1.04 + .03 * up))
        for i, o in enumerate(FL): o.location.z = -5 if off else o.location.z + .006 * math.sin(t * 25 + i)
        jy = up * (.04 * bob); A = 150 * up; f0.pose(P(nsh=15 + A + 8 * br, nel=10, fsh=10 + A * .93 - 8 * br, fel=20), (-1.25, .6), 0, rz=None); f1.pose(P(nsh=10 + A - 8 * br, nel=15, fsh=20 + A + 6 * br, fel=5), (1.42, .5), math.pi)
        k1.data.energy = 120 * m2; k2.data.energy = 115 * m2; wl.default_value = .55 * m2
        return dict(cam=((0, -8.6, 1.75), mix((.05, 0, 1.42), (.08, 0, 1.3), ss((t - 25.7) / 1.8)), K(t, (24.799, 32.5), (24.98, 36.5, 'o'), (25.68, 35.), (27.9, 33., 'l')) * punch(t, [25.681], .05)), caps=pop('SURPRISE!', (.5, .125), 1.9, t, 24.82, 26.7),
                    air=dict(halos=[((-.2 + .06 * wx, .1, 1.35), .22, (1, .7, .3), 0 if off else .4 + .25 * (1 - m2))], top=.55, gain=.85, fade=K(t, (27.62, 1.), (27.93, 0.))), shake=kick(t, [25.681], .02), figs=dict(hero=h, kid=k, wife=w, fr0=f0, fr1=f1))
    return upd
EX = V((-.75, -12.5, 0))   # the street side of the wall stands 12.5 m in front of the living room: one camera move goes through the door
def s_enter(c, cam):
    hu = s_home(c, cam); inn = list(c.objects); IL = [o for o in inn if o.type == 'LIGHT']; bg = S.world.node_tree.nodes['Background']; col1 = tuple(bg.inputs[0].default_value)
    W = mat('ext', (.12, .15, .24)); T = mat('t2', (.6, .55, .5)); b0 = set(c.objects); y = 1.0
    [box(p, s, W, c, idx=1) for p, s in (((-1.375, y + .1, 1.8), (3.25, .1, 4)), ((2.625, y + .1, 1.8), (2.75, .1, 4)), ((.75, y + .1, 3.0), (1.0, .1, 1.6)))]; box((0, -2.4, -.05), (7, 7.2, .1), mat('por', (.1, .11, .16)), c, idx=3); box((0, 3.4, -.06), (7, 4.4, .1), mat('hallf', (.05, .035, .03)), c, idx=3)
    [box((x, y - .02, 1.14), (.1, .12, 2.34), T, c) for x in (.2, 1.3)]; box((.75, y - .02, 2.3), (1.2, .12, .1), T, c); box((.75, y - .3, .03), (1.2, .6, .06), mat('mat', (.25, .2, .15)), c); box((-.95, y, 1.65), (1.0, .06, 1.1), mat('dw', (.02, .03, .06)), c); [box((x, y - .02, 1.65), (.07, .1, 1.2), T, c) for x in (-1.48, -.42, -.95)]; [box((-.95, y - .02, z), (1.13, .1, .07), T, c) for z in (1.07, 2.23)]
    box((-.02, y - .12, 1.95), (.13, .13, .24), mat('lamp', (1, .75, .4), 7), c); l1 = light('POINT', (-.02, y - .45, 1.9), None, 32, (1, .72, .4), .08, c); l2 = light('AREA', (-3, -5, 4), (0, 0, 1), 95, (.5, .62, 1), 2, c); bpy.context.view_layer.update()
    for o in [o for o in c.objects if o not in b0]: o.matrix_world = Matrix.Translation(EX) @ o.matrix_world
    dr = group(c, lambda: (box((-.5, 0, 1.1), (1.0, .06, 2.2), mat('d2', (.3, .05, .04)), c), at(new(ball(), mat('knob', (.9, .65, .2), .2), c, nid()), (-.89, -.07, 1.02), .045)), (0, 0, 0)); hl = light('SPOT', EX + V((-3, -6, 1.2)), EX + V((0, 1, 1.2)), 0, (1, .93, .8), .2, c, 50); fill = light('AREA', (0, -6, 3), (0, 0, 1), 0, (.45, .55, 1), 1.5, c)
    h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); ph, em, L = phone(c); G2 = gait(2, False)[1]; hide = lambda f: f.pose(P(), (0, 60), 0)
    def upd(t, a):
        r = bi(t) - 69; o = bt(bi(t) - 27, B); lit = r >= 8; d = hu(max(o, 24.74) if not lit else o, act(max(o, 24.74) if not lit else o)); cy = K(r, (6.5, -21.1), (8.7, -8.6, 'q')); cx = K(r, (4.5, -.75), (7.2, 0.)); e = 1 - ss((r - 7.6) / .35)
        l1.data.energy = 32 * e; l2.data.energy = 95 * e; hl.data.energy = 1500 * math.sin(math.pi * max(0, min(1, (r + .3) / 2.0))) ; hl.rotation_euler = (V((K(r, (0, -2.6), (1.7, 2.8, 'l')), 1, 1.3)) - V((-3, -6, 1.2))).to_track_quat('-Z', 'Y').to_euler(); od = K(r, (6.15, 0.), (7.1, 1.75, 's')); dr(EX + V((1.25, 1.0, 0)), (0, 0, -od))
        if lit: hide(h); ph((0, 0, -5)); L.data.energy = 0; fill.data.energy = 0; bg.inputs[0].default_value = col1; hh = d['figs']['hero']
        else:
            for f in d['figs'].values(): f.pose(P(nth=70, nkn=120, fth=70, fkn=120, lean=18), (f.J['hip'].x, f.J['hip'].y), 0 if f.J['hip'].x < 0 else math.pi) if f.name != 'hero' else hide(f)
            for q in IL: q.data.energy = 0
            bg.inputs[0].default_value = (.05, .07, .17, 1); bg.inputs[1].default_value = mix(.16, .7, e); fill.location.y = cy; fill.data.energy = 26 * ss((r - 7.0) / .6)
            u = max(0, min(2, r)); wp, wx, _ = gait(u, False); q = K(r, (1.7, 0.), (2.2, 1., 's'), (5.0, 1.), (5.4, 0.)); lk = K(r, (4.0, 0.), (4.35, 1., 'b')); kb = K(r, (5.45, 0.), (6.0, 1.)); tn = K(r, (6.2, 0.), (7.0, 1.)); on = K(r, (1.7, .1), (2.0, 1.), (5.1, 1.), (5.3, 0.)); br = osc(t, .5, 1)
            p = mix(wp if 0 < u < 2 else P(), P(lean=mix(4, -4, lk) + .7 * br, nk=mix(28, -8, lk), nth=5, nkn=4, fth=-6, fkn=4), K(r, (1.8, 0.), (2.1, 1.))); s1 = gait(max(0, min(1, (r - 5.2) / .9)), False); p = mix(p, s1[0], math.sin(math.pi * max(0, min(1, (r - 5.2) / .9)))); go = K(r, (6.9, 0.), (7.2, 1.)); p = mix(p, gait(r * 1.0, False)[0], go)
            hx = -.3 - (G2 - wx) + K(r, (5.2, 0.), (6.1, .25)); hy = -.1 + K(r, (5.2, 0.), (6.1, .28)); hx, hy = mix(hx, .75, tn), mix(hy, .35, tn); cy72 = K(7.2, (6.5, -21.1), (8.7, -8.6, 'q')); wy = hy + EX.y if r < 7.2 else cy + K(r, (7.2, .35 + EX.y - cy72), (8.0, 8.6, 's')); wx_ = mix(hx + EX.x, .3, ss((r - 7.2) / .8))
            kn = V((1.25, 1.0, 0)) + V((-.89 * math.cos(od), .89 * math.sin(od) - .07, 1.02)) + EX; N_ = lambda a_, b_, z_: (wx_ + a_ * math.cos(tn * math.pi / 2) - b_ * math.sin(tn * math.pi / 2), wy + a_ * math.sin(tn * math.pi / 2) + b_ * math.cos(tn * math.pi / 2), z_)
            freehand(h, (p, (wx_, wy), tn * math.pi / 2, dict(bulk=1.22)), K(r, (6.5, 0.), (7.15, 1.)), mix(N_(.1, -.2, .84), N_(.38, -.18, 1.12), q), mix(N_(-.05, .2, .8), tuple(kn), kb))
            H = h.J['nh']; ph(H + V((.05, .02, .1)) if on > .05 else (0, 0, -5), (0, -24 * D, 0)); em.default_value = 6 * on; L.data.energy = 5 * on; L.location = H + V((.08, -.07, .3)); hh = h
        far_ = min(1, max(0, (r - 7.2) / 1.0)); tz = 1.42 if not lit else d['cam'][1][2]; tg = (cx if not lit else mix(cx, d['cam'][1][0], ss((r - 8) / .6)), cy + 8.6, tz); fv = 36. if r < 8 else mix(36., d['cam'][2], ss((r - 8.0) / .7)); caps = pop('4 YEARS LATER', (.5, .125), 1.4, t, bt(69.1), bt(71)) if r < 2 else []
        if 2 <= r < 6.3: caps = wa(y=100, name='My ex', heart=False, col=(110, 116, 130), status='online' if r < 3.3 else 'blocked', msgs=[('I miss you', 0, '21:47', 0, False)] + ([('You blocked this contact', 2, '', 0, False)] if r >= 3.3 else []), an=[1, K(r, (3.3, 0.), (3.65, 1., 'b'))], body=218, dy=slide(r, 2.0, 5.75, 560))
        if 4.05 <= r < 7: caps = caps + pop("shh! dad's home!", (.66, .335), 1.05, t, bt(73.05))
        hal = [] if r > 7.9 else [(EX + V((-.02, .9, 1.95)), .34, (1, .68, .35), .6 * e), (EX + V((.75, .95, .05)), .35, (1, .55, .2), .3 * e * (r < 6.3))]; air_ = d['air'] if lit else dict(halos=hal, sat=1.18, top=.6, focus=9.2 if r < 7 else 40.)
        return dict(cam=((cx, cy, 1.75), tg, fv), caps=caps if not lit else d['caps'], air=air_, shake=d.get('shake', 0) if lit else 0, figs=d['figs'] if lit else dict(hero=h))
    return upd
def feet(fn):   # rain run with a cut-in on the shoes hitting the water in slow motion
    def make(c, cam):
        u = fn(c, cam)
        def upd(t, a):
            d = u(t, a); r = bi(t) - 48
            if 1. <= r < 2.: J = d['figs']['hero'].J; x = J['hip'].x + .05; close(d, (x, -8.6, .7), (x, 0, .5), 11.5, roll=0)
            return d
        return upd
    return make
def arm(c, name='jar', tee=OR):   # one arm reaching into a close-up
    m = mat('hnd', (.93, .92, .90), .1); L = Limb(2, m, c, nid()); sl = Limb(2, mat('slvc', tuple(x * .55 for x in tee)), c, fid()); hb = new(ball(), m, c, fid()); L.t[0].pass_index = L.b[0].pass_index = L.b[1].pass_index = fid()
    def put(h, s): h, s = V(h), V(s); L.put([s, h], .075); sl.put([s, s.lerp(h, .4)], .1); at(hb, h, .11)
    return put
def s_jar(c, cam):   # what the night shifts are for: every beat another day of money
    world((.16, .1, .08), .5); box((0, 1.2, 1.5), (6, .1, 4), mat('jw', (.1, .11, .17)), c, idx=1); box((0, -.2, -.06), (5, 1.8, .12), mat('jt', (.3, .15, .07), rough=.5), c); light('SPOT', (-.9, -1.8, 2.8), (0, -.2, .4), 260, (1, .8, .5), .35, c, 55); light('AREA', (2, -4, 2), (0, 0, .5), 40, (.5, .65, 1), 1.5, c)
    GL = mat('gl', (.42, .56, .62), .05, .3); new_ = lambda prof, m, p, sx, sy, sz: (lambda o: setattr(o, 'matrix_world', Matrix.Translation(p) @ Matrix.Diagonal((sx, sy, sz, 1))) or o)(new(lathe('jr%d' % len(prof), prof), m, c, fid()))
    box((0, .12, .56), (.98, .04, 1.1), GL, c, idx=fid()); new_([(0, 1), (.5, 1), (1, 1)], mat('rim', (.75, .82, .85), .1, .3), (0, -.1, 1.1), .52, .3, .07); [along(new(tube(), mat('gs', (.8, .9, .95), .3), c, nid()), (sx * .43, -.36, .3), (sx * .43, -.36, .95), .012) for sx in (-1, 1)]
    lb = box((0, -.42, .5), (.66, .02, .26), mat('lbl', (.93, .9, .82), .1), c); q = text('MY TRUCK', (0, -.44, .5), .125, mat('ink', (.05, .04, .05)), c, FONT); q.pass_index = 999
    g1, g2 = mat('bill', (.12, .42, .2), .05), mat('bill2', (.55, .78, .5), .05); rd = random.Random(4); N = [5, 10, 16]; BL = []
    def bill(): box((0, 0, 0), (.44, .02, .2), g1, c, idx=fid()); box((0, -.013, 0), (.14, .004, .14), g2, c, idx=999)
    for i in range(N[-1]): BL.append((group(c, bill, (0, 0, 0)), (rd.uniform(-.2, .2), -.05 - .015 * (i % 5), .14 + .055 * i), rd.uniform(-.5, .5)))
    fb = group(c, bill, (0, 0, 0)); a_ = arm(c); CO = [new(lathe('coin', [(0, 1), (1, 1)]), mat('coin', (.95, .65, .12), .2, .3), c, nid()) for _ in range(9)]
    for i, o in enumerate(CO): o.matrix_world = Matrix.Translation((-.36 + .09 * i, -.28 - .01 * (i % 3), .06 + .03 * (i % 2))) @ Matrix.Rotation(math.pi / 2 + .3 * (i % 2), 4, 'X') @ Matrix.Diagonal((.06, .06, .02, 1))
    H = [bt(59.5), bt(60.5), bt(61.5)]
    def upd(t, a):
        r = bi(t) - 59; j = min(2, int(r)); f = r - j; n = (N[j - 1] if j else 1) if f < .5 else N[j]; dn = K(f, (0, 0.), (.35, 1., 'o'), (.6, 1.), (.95, 0., 'i')); hz = 1.32 + .55 * (1 - dn); hx = .08 + .2 * (1 - dn); a_((hx, -.12, hz), (hx + .75, -.2, hz + .75)); dp = max(0, (f - .4) / .15)
        fb((hx - .06, -.1, hz - .16) if f < .4 else (.02, -.1, 1.14 - .5 * min(1, dp)) if dp < 1 else (0, 0, -5), (0, .5 - .4 * dn, 0))
        for i, (g_, p_, w_) in enumerate(BL): e = 1 if i < (N[j - 1] if j else 1) else K(f, (.5, .7), (.62, 1.12), (.75, 1.)); g_((p_[0], p_[1], p_[2] * e) if i < n else (0, 0, -5), (0, w_, 0))
        return dict(cam=((0, -8.6, 1.35), (.03, 0, .82), K(r, (0, 14.5), (3, 13., 'l')) * punch(t, H, .035)), shake=kick(t, H, .012), caps=pop('DAY 500', (.3, .10), 1.4, t, bt(59.05)), air=dict(halos=[((-.5, -.2, 1.6), .5, (1, .75, .4), .22)], sat=1.2, top=.6, focus=8.7), figs={})
    return upd
def s_alarm(c, cam):   # 05:30, one slam, he is up
    world((.06, .08, .2), .6); box((0, 1.2, 1.5), (6, .1, 4), mat('aw', (.1, .12, .26)), c, idx=1); box((0, -.1, -.08), (3.2, 1.2, .16), mat('at', (.2, .11, .07), rough=.6), c); light('AREA', (-3, -4, 3), (0, 0, .4), 60, (.45, .6, 1), 1.5, c); rl = light('POINT', (0, -.9, .5), None, 14, (1, .12, .06), .1, c); sun = light('SPOT', (3, -3, 2.6), (0, 0, .4), 0, (1, .75, .45), .3, c, 60)
    rm = mat('ared', (1, .06, .04), 5); em = rm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def clk(): box((0, 0, .27), (1.0, .4, .5), mat('ck', (.05, .05, .07), rough=.4), c, idx=fid()); box((0, -.21, .27), (.86, .02, .36), mat('cs', (.015, .01, .012)), c); q = text('05:30', (0, -.24, .27), .29, rm, c, FONT); q.pass_index = 999; box((0, 0, .56), (.42, .2, .08), mat('cb', (.7, .1, .08)), c)
    ck = group(c, clk, (0, 0, 0)); a_ = arm(c); hit = bt(63)
    def upd(t, a):
        r = bi(t) - 62; rg_ = (r < 1) * 1.; w = rg_ * math.sin(t * 95) * .05; s = max(0, t - hit); ck((rg_ * .02 * math.sin(t * 70), 0, .05 * rg_ * abs(math.sin(t * 40)) + .05 * abs(math.sin(s * 22)) * math.exp(-s * 9) * (s > 0)), (0, w + .06 * math.exp(-s * 8) * (s > 0), 0))
        dn = K(r, (.45, 0.), (1.0, 1., 'i'), (1.45, 1.), (1.95, 0., 'i')); a_((mix(.75, .03, dn), -.12, mix(1.65, .7, dn)), (mix(1.55, 1.0, dn), -.3, mix(2.2, 1.55, dn))); bl = 1 if r > 1 else .55 + .45 * (math.sin(t * 26) > 0); em.default_value = 6 * bl; rl.data.energy = 14 * bl; sun.data.energy = 260 * K(r, (1.1, 0.), (1.9, 1.))
        return dict(cam=((0, -8.6, 1.1), (.05, 0, .62), K(r, (0, 12.5), (1, 11.5, 'l'), (2, 12.2)) * punch(t, [hit], .08)), shake=kick(t, [hit], .03), caps=[], air=dict(halos=[((0, -.2, .27), .5, (1, .15, .08), .4 * bl)], sat=1.25, top=.6, focus=8.7), figs={})
    return upd
SHOTS = [('flat evening', s_hook), ('club', s_club), ('flat dark', old(s_dark, -6)), ('flat lit', s_caught), ('flat night', s_alone), ('flat morning', s_drop), ('bathroom', s_mirror), ('gym', s_gym), ('street', feet(old(s_rain, -16))), ('warehouse', old(s_night_shift, -16)), ('jar', s_jar), ('alarm', s_alarm), ('bathroom 2', lambda c, cam: s_mirror(c, cam, True)), ('yard', late(s_truck)), ('new home', late(s_enter))]
FX = EditFX(cuts={bt(36): ('zoom', .8), bt(42): ('zoom', .22), bt(48): ('whip', .22), bt(53): ('whip', .22), bt(59): ('zoom', .9), bt(62): ('spin', .9), bt(64): ('zoom', .7), bt(67): ('whip', .8)},
    hits={bt(32): 2., bt(33): .8, bt(35): (1., 2.5), bt(37): (.5, 2.), bt(38): (.6, -2.5), bt(39): (.7, 3.), bt(40): (1.2, -4.), bt(41): (1., 3.), bt(65): (.7, -2.5), bt(66): (.9, 3.), bt(44): .6, bt(46): .6, bt(51): .7, bt(63): 1., bt(73): .9, bt(76): .7}, pulse=(bt(36), bt(72), .022, NB), bursts={bt(32): 1., bt(40): .45})   # the edit gets wild only after the drop, the story part stays calm
# ---------- frame loop ----------
cur = [None, None]
def shot_at(t): return max(i for i, c in enumerate(CUT) if t >= c - .017)
def frame(t, rs, spp, draw=None):
    i = shot_at(t)
    if cur[0] != i:
        for b in (_me, MATS): b.clear()
        stickfig._id[0], stickfig._fid[0] = 100, 1000   # ink ids restart per set
        cam = setup(540, 960, rs, spp); c = coll('b'); cur[:] = [i, (SHOTS[i][1](c, cam), cam)]
    upd, cam = cur[1]; tp = max(CUT[i], t - 1 / FPS); r0 = upd(tp, act(tp)); jump = r0.get('sub') != upd(t, act(t)).get('sub'); r0 = upd(t if jump else tp, act(t if jump else tp)); J0 = {k: {j: V(v) for j, v in f.J.items()} for k, f in r0['figs'].items()}; c0 = r0['cam']
    r = upd(t, act(t)); loc, tgt, fov = r['cam']; dc = V(tgt) - V(c0[1]); figs = r['figs']; sm = False
    if t > tp:   # smear + hair drag from the velocity relative to the camera
        for k, f in figs.items():
            if k in J0: f.sm = V(f.J['head']) - J0[k]['head'] - dc; f.sm = f.sm if f.sm.length < .5 and SHOTS[i][0] not in ('street', 'new home', 'flat night') else None; sm = True   # no smear in the rain run: there the CAMERA moves, and a flat head reads as a glitch
        if sm: upd(t, act(t))
        for f in figs.values(): f.sm = None
    sh = r.get('shake', 0); L = V(loc) + V((sh * .5, 0, sh)); look(cam, L, V(tgt) + V((sh * .5, 0, sh)), fov, r.get('roll', 0))
    whip = (tgt[0] - c0[1][0] - (figs['hero'].J['hip'].x - J0['hero']['hip'].x if t > tp else 0)) * 1080 / (2 * 8.6 * math.tan(fov * D / 2) * .5625) if SHOTS[i][0] == 'street' else 0
    if draw:
        shoot(draw, ink=9 if rs > 1 else 5, inkz=9); air(draw, **{**r['air'], 'whip': whip}); steam(draw, r['caps']); FX.apply(draw, t); finish(draw, [q for q in r['caps'] if q[0] != 'FOG'], '')
    return i, r, loc, tgt, fov
def steam(path, caps):   # steam belongs to the mirror, so it is painted before the edit look and moves with the picture
    from PIL import Image
    for txt, pos, k in caps:
        if txt == 'FOG': im = Image.open(path).convert('RGB'); sets.fog(im, pos, k); im.save(path)
def capbox(caps):
    from PIL import ImageFont
    out = []
    for txt, pos, k in caps:
        if txt in ('RAIN', 'FOG'): continue
        if txt == 'WA':
            if pos.get('dy', 0) > -5: y0 = pos['y'] + pos.get('dy', 0); pos = {**pos, 'msgs': pos['msgs'] or [('typing', 1)]}; out += ['WA ' + m_[0] for m_ in pos['msgs'][:-1]]; out.append(['WA ' + pos['msgs'][-1][0], .11, y0 / 1920, .89, (y0 + 170 + max(pos.get('body', 0), 134 * len(pos['msgs'])) + (112 if pos.get('bar') is not None else 0)) / 1920])
            continue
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
