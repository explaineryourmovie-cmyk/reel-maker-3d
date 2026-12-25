"""Reel engine (2026-12-22): every stickfig reel runs on this, so timing, walking, captions, camera safety and the gate dump are the same everywhere.
A reel folder holds plan.json (times, captions rules, ramps, swings, hits, sets), beats.json, gates.json, audio.wav and scene.py:
    from reelkit import *
    def s_room(c, cam):              # builds the set once
        ... h = Actor('hero', c, **HERO)
        def upd(t, a): h.pose(...); return dict(cam=(loc, tgt, fov), caps=pop('TEXT', (.5, .12), 1.4, t, 1.0), figs=dict(hero=h))
        return upd
    if __name__ == '__main__': Reel(__file__, {'bedroom': s_room, ...}).main()
t = real time (music, captions, camera), a = acting time (slow-mo applied). r = beats since the shot began comes from R.beat(t).
upd may also return: air (see stick_stage.air), pre=[fn(path)] (runs while the depth picture still exists, wetkit.Storm needs it), post=[fn(path)], shake, roll, flash, held=[(prop name, figure name, 'n' or 'f', world pos)] so the gates can see the prop is in the hand.
Built in, nothing to remember: breathing, planted feet via gait(), smear only while the camera is still, captions drawn last and always fitted,
cuts, ramps, swings and the edit look (EditFX.from_plan) read from plan.json (so the plan the gates check is the reel that renders)."""
import sys, os, math, json, random, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stickfig
from stickfig import _me, MATS
from propkit import *
from captions import capbox, finish
from edit_fx import Ramps, swing, punch, stepz, EditFX
from mathutils import Matrix
FPS = 30; NOW = dict(t=0.0, act=lambda t: t, breath=True)
HERO = dict(tee=OR, shorts=(.025, .025, .035), shoes=(.8, .05, .04), emit=.16)   # his one signature colour in every scene
class Actor(Fig):
    """Fig that never freezes: slow breathing on real time, a different phase per name. breath=0 for a dead stop on purpose"""
    def pose(s, p, *a, breath=.55, **k):
        q = dict(p); w = 2 * math.pi * (.37 * NOW['t'] + sum(map(ord, s.name)) % 17 / 17); q['lean'] += breath * math.sin(w); q['nk'] += breath * .8 * math.sin(w * 1.31 + 1); return super().pose(q, *a, **k)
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
def conf(c, n, t0, zone, seed, src, at0=None):
    """confetti: burst up from src, then flutter down. Runs on acting time so slow-mo hangs it in the air"""
    old = set(c.objects); confetti(c, n, (0, 1, 0, 1, 0, 1), seed); O = [o for o in c.objects if o not in old]; r = random.Random(seed); at0 = NOW['act'](t0) if at0 is None else at0
    D_ = [(src[i % len(src)], V((r.uniform(-3.4, 3.4), r.uniform(-1.8, .5), r.uniform(3.0, 6.6))), r.uniform(.55, 1.0), r.uniform(0, 6), [r.uniform(-7, 7) for _ in range(3)]) for i in range(n)]
    def put(a):
        s = a - at0
        for o, (p, v, vt, ph, w) in zip(O, D_):
            if s < 0: o.location = (0, 0, -5); continue
            k = 3.2; e = (1 - math.exp(-k * s)) / k; z = p[2] + v.z * e - vt * (s - e); q = V(p) + V((v.x * e + .07 * math.sin(3 * s + ph), v.y * e, 0)); o.location = (q.x, min(q.y, 1.45), max(.01, z)); f = 1 if z > .01 else 0
            o.rotation_euler = [ph + w[j] * s for j in range(3)] if f else (math.pi / 2, 0, ph)
    return put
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
def slide(r, a, b=99, d=420): return K(r, (a, -d), (a + .3, 14., 'o'), (a + .5, 0.), (b, 0.), (b + .5, -d - 160., 'i'))
def close(d, loc, tgt, fov, **k):
    """cut-in to a detail inside the same shot: return close(dict(...), loc, tgt, fov) for those beats, and list the window under closeups in plan.json"""
    d['cam'] = (loc, tgt, fov); d['sub'] = k.pop('sub', 1); d.update(k); return d
def glide(d, r, keys, loc, tgt, fov):
    """NO HARD CUTS (2026-12-23): the camera travels from the shot in d into a detail and back out, inside one place. keys = beats (leaves, arrives, leaves again, is back); use (-9, -8, ..) to start on the detail and (.., 98, 99) to stay.
    The detail runs to the middle at an even zoom speed, so it never swims. Use close() only when a jump is the joke. Give the move at least .6 beat"""
    a, b, c, e = keys; w = K(r, (a, 0.), (b, 1.), (c, 1.), (e, 0.))
    if w <= 0: return d
    l0, t0, f0 = d['cam']; f = math.exp(mix(math.log(f0), math.log(fov), w)); k = (f0 - f) / (f0 - fov) if abs(f0 - fov) > .5 else w
    d['cam'] = (mix(tuple(l0), tuple(loc), k), mix(tuple(t0), tuple(tgt), k), f); d['travel'] = 1; return d
def onpic(p, cam):
    """where point p sits in the picture of cam = (loc, target, fov): x, y from 0 (left, top) to 1, distance; None behind the camera"""
    from mathutils import Vector as V
    l, t = V(cam[0]), V(cam[1]); f = (t - l).normalized(); r = f.cross(V((0, 0, 1))).normalized(); u = r.cross(f); d = V(p) - l; z = d.dot(f); h = 2 * math.tan(cam[2] * D / 2); return (.5 + d.dot(r) / z / h * 16 / 9, .5 - d.dot(u) / z / h, z) if z > .15 else None
def subs(pts, t, step=7., top=16, open_=.5):
    """how many sub-pictures (mb) a picture needs: pts(t) = places on the picture (onpic) of everything that moves. The fastest one may jump `step` pixels between two copies, then they melt together; still pictures get 0 and cost nothing extra"""
    a, b = pts(max(0, t - open_ / 2 / FPS)), pts(t + open_ / 2 / FPS); m = max([math.hypot((p[0] - q[0]) * 1080, (p[1] - q[1]) * 1920) for p, q in zip(a, b) if p and q and any(-.05 < o[0] < 1.05 and -.05 < o[1] < 1.05 for o in (p, q))], default=0); n = math.ceil(m / step) + 1; return 0 if m < 5 else max(3, min(top, n))
def camblur(path, c0, c1, y=-.3, shutter=.5):
    """shutter blur of a travelling camera, from the camera of the frame before (c0) and of this one (c1). y = depth of what we look at"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert('RGB'); W, H = im.size; p = (c1[1][0], y, c1[1][2]); A, B = scr(p, *c0), scr(p, *c1); g = math.tan(c1[2] * D / 2) / math.tan(c0[2] * D / 2)
    m = max(math.hypot((A[0] - B[0] + (g - 1) * (x - B[0])) * W, (A[1] - B[1] + (g - 1) * (z - B[1])) * H) for x in (0, 1) for z in (0, 1)) * shutter; n = min(28, int(m / (5 * W / 1080)))
    if n < 2: return
    acc = np.zeros((H, W, 3), np.float32)
    for i in range(n): f = ((i + .5) / n - .5) * shutter; q = 1 - f + f * g; acc += np.asarray(im.transform((W, H), Image.AFFINE, (q, 0, f * (A[0] - g * B[0]) * W, 0, q, f * (A[1] - g * B[1]) * H), Image.BICUBIC), np.float32)
    Image.fromarray(np.clip(acc / n, 0, 255).astype(np.uint8)).save(path)
def carry(pic, k, a=(.5, .5), b=(.5, .5), zoom=1.0):
    """soft hand-over between two places: the last picture of the old one (pic, saved with CARRY=frame:name.jpg) melts into the new one while the thing at a (old picture) travels and grows into the thing at b (new picture).
    k = 0..1 since the cut (8 to 12 frames). returns a function for the scene's post list. Pick two things with the same shape: her plate, his head"""
    def fn(path):
        import numpy as np
        from PIL import Image
        if not 0 <= k < 1 or not os.path.exists(pic): return
        im = Image.open(path).convert('RGB'); W, H = im.size; e = ss(.08 + .92 * k); p = mix(a, b, e)
        def put(src, c, z):   # the point c of src lands on p, z times bigger; mirrored outside
            P = W // 3; q = Image.fromarray(np.pad(np.asarray(src), ((P, P), (P, P), (0, 0)), 'reflect')); return q.transform((W, H), Image.AFFINE, (1 / z, 0, c[0] * W + P - p[0] * W / z, 0, 1 / z, c[1] * H + P - p[1] * H / z), Image.BICUBIC)
        old = Image.open(pic).convert('RGB').resize((W, H), Image.LANCZOS); Image.blend(put(old, a, zoom ** e), put(im, b, zoom ** (e - 1)), e).save(path)
    return fn
def freehand(f, a, k, nh, fh):
    """pose f with args a = (pose, root, yaw, kwargs). k = 0 hands on nh/fh, 1 = free swinging arms, between = blend. Never switch the hands off in one frame, that is a jump"""
    p, root, yaw, kw = a
    if k <= 0: return f.pose(p, root, yaw, nh=nh, fh=fh, **kw)
    J = f.pose(p, root, yaw, **kw)
    return J if k >= 1 else f.pose(p, root, yaw, nh=mix(tuple(nh), tuple(J['nh']), k), fh=mix(tuple(fh), tuple(J['fh']), k), **kw)
def scr(p, loc, tgt, fov): h = 2 * (p[1] - loc[1]) * math.tan(fov * D / 2); return .5 + (p[0] - tgt[0]) / (h * .5625), .5 - (p[2] - tgt[2]) / h
def setcard(cd, p, r): o, t, _, _ = cd; o.location = p; o.rotation_euler = r; t.rotation_euler = (math.pi / 2 + r[0], r[1], r[2]); t.location = V(p) + o.rotation_euler.to_matrix() @ V((0, -.014, 0))
def dangle(cards, t, amp=5):
    for i in (1, 2, 4): _, _, p, r = cards[i]; w = osc(t, .45, amp * D, i * .2); setcard(cards[i], V(p) + V((.12 * w, 0, 0)), (r[0], r[1] + w, r[2]))
def wa(y=100, **q): return [('WA', dict(dict(y=y, name='Girlfriend', heart=True, status='online', msgs=[]), **q), 1)]
def Sp(r, *ks):
    """camera path through keys (r, value) without ever stopping at one: K() eases to a halt on every key, that is what reads as a jerky camera"""
    if isinstance(ks[0][1], tuple): return tuple(Sp(r, *[(q[0], q[1][i]) for q in ks]) for i in range(len(ks[0][1])))
    X, Y_ = [q[0] for q in ks], [q[1] for q in ks]; n = len(X)
    if r <= X[0]: return Y_[0]
    if r >= X[-1]: return Y_[-1]
    dl = [(Y_[i + 1] - Y_[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]; tn = [dl[0]] + [0 if dl[i - 1] * dl[i] <= 0 else 3 * (X[i + 1] - X[i - 1]) / ((2 * X[i + 1] - X[i] - X[i - 1]) / dl[i - 1] + (X[i + 1] + X[i] - 2 * X[i - 1]) / dl[i]) for i in range(1, n - 1)] + [dl[-1]]
    i = max(j for j in range(n - 1) if r >= X[j]); h = X[i + 1] - X[i]; w = (r - X[i]) / h
    return (2 * w ** 3 - 3 * w * w + 1) * Y_[i] + (w ** 3 - 2 * w * w + w) * h * tn[i] + (3 * w * w - 2 * w ** 3) * Y_[i + 1] + (w ** 3 - w * w) * h * tn[i + 1]
class Reel:
    def __init__(s, file, shots, max_smear=.5):
        s.dir = os.path.dirname(os.path.abspath(file)); s.plan = json.load(open(os.path.join(s.dir, 'plan.json'))); s.B = json.load(open(os.path.join(s.dir, s.plan['beats'])))['beats']; s.shots = shots; s.sm = max_smear; DETAIL['amount'] = float(os.environ.get('DETAIL', s.plan.get('detail', 1))); DETAIL['seed'] = s.plan.get('detail_seed', 1)
        s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; miss = [q[2] for q in s.sets if q[2] not in shots]; s.dur = s.plan['dur']
        if miss: sys.exit('plan.json names sets that scene.py does not build: %s' % miss)
        s.act = Ramps([tuple(r) for r in s.plan.get('ramps', [])], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, s.B); s.fx.dir = s.dir if hasattr(s, 'dir') else '.'
    def bi(s, t): B = s.B; i = min(max(bisect.bisect_right(B, t) - 1, 0), len(B) - 2); return i + (t - B[i]) / (B[i + 1] - B[i])   # time -> beat number
    def bt(s, b): B = s.B; i = min(max(int(math.floor(b)), 0), len(B) - 2); return B[i] + (b - i) * (B[i + 1] - B[i])              # beat number -> time
    def shot(s, t): return max(i for i, c in enumerate(s.cut) if t >= c - .017)
    def beat(s, t): return s.bi(t) - s.bi(s.cut[s.shot(t)])   # beats since this shot began
    def at(s, t, n): return s.bt(s.bi(s.cut[s.shot(t)]) + n)   # time of beat n of the shot that is on screen at t, so nothing moves when the song changes
    def steps(s, t, b0, hit=None):
        """running steps since beat b0, one per beat. The slow-mo before `hit` costs exactly one beat, so every foot still lands on the music"""
        u = s.bi(t) - b0; return max(0, u) if hit is None else max(0, u - ss((s.bi(t) - s.bi(hit) + 2) / 2))
    def upd(s, t): NOW['t'] = t; return s.fn(t, s.act(t))
    def frame(s, t, rs=2, spp=12, draw=None):
        i = s.shot(t)
        if s.cur != i:
            for b in (_me, MATS): b.clear()
            stickfig._id[0], stickfig._fid[0] = 100, 1000   # ink ids restart per set, so they never run into each other
            s.cam = setup(540, 960, rs, spp); s.fn = s.shots[s.sets[i][2]](coll('b'), s.cam); s.cur = i
        tp = max(s.cut[i], t - 1 / FPS); r0 = s.upd(tp)
        if r0.get('sub') != s.upd(t).get('sub'): tp = t   # first frame of a cut-in: no smear or whip across it
        r0 = s.upd(tp); J0 = {k: {j: V(v) for j, v in f.J.items()} for k, f in r0['figs'].items()}; c0 = r0['cam']; r = s.upd(t); loc, tgt, fov = r['cam']; dc = V(tgt) - V(c0[1]); figs = r['figs']
        if t > tp and dc.length < .02:   # smear only when the character moves and the camera does not: a flat head during a whip reads as a glitch
            for k, f in figs.items():
                if k in J0: v = V(f.J['head']) - J0[k]['head']; f.sm = v if v.length < s.sm else None
            s.upd(t)
            for f in figs.values(): f.sm = None
        sh = r.get('shake', 0); d = V((sh * .5, 0, sh)); look(s.cam, V(loc) + d, V(tgt) + d, fov, r.get('roll', 0))
        if draw:
            whip = 0; big = None
            if r.get('soft') and rs > 1: R_ = stickfig.bpy.context.scene; big = (R_['W'], R_['H']); R_['W'], R_['H'] = 540, 960; R_.render.resolution_x, R_.render.resolution_y = 540, 960; rs = 1   # soft=True: this picture lies blurred behind a phone, a small render looks the same and costs a fifth
            if 'hero' in figs and 'hero' in J0 and dc.length > .02: whip = (dc.x - (figs['hero'].J['hip'].x - J0['hero']['hip'].x)) * 1080 / (2 * abs(loc[1] - tgt[1]) * math.tan(fov * D / 2) * .5625)
            m_ = r.get('whip_max', 1e4); whip = max(-m_, min(m_, whip))   # a runner the camera keeps up with: the street streaks, he stays sharp
            s.blur(draw, t, r['mb'], 9 if rs > 1 else 5) if r.get('mb', 0) > 1 else shoot(draw, ink=9 if rs > 1 else 5, inkz=9); [q(draw) for q in r.get('pre', [])]; air(draw, **{**r.get('air', {}), 'whip': whip, 'flash': r.get('flash', r.get('air', {}).get('flash', 0))}); r.get('travel') and tp < t and camblur(draw, c0, r['cam']); [q(draw) for q in r.get('post', [])]; s.keep(draw, t); s.fx.apply(draw, t)
            if big: from PIL import Image; Image.open(draw).convert('RGB').resize(big, Image.LANCZOS).save(draw); R_['W'], R_['H'] = big; R_.render.resolution_x, R_.render.resolution_y = big
            finish(draw, r.get('caps', []))
        return i, r
    def blur(s, draw, t, n, ink, open_=.5):
        """mb=n: real motion blur for a crash: n pictures inside the time the shutter is open (half a frame), added up as light. Together they take the samples of one picture and a little more.
        The middle ones count most, so there is one clear shape with soft ends, not a stack of equal copies (they looked like a row of balloons). Take n from subs(): too few and the copies show"""
        import numpy as np
        from PIL import Image
        S_ = stickfig.bpy.context.scene; keep = S_.cycles.samples; S_.cycles.samples = max(2, round(keep * 1.4 / n)); L = 0; wt = lambda u: .35 + .65 * math.cos(math.pi * u * FPS / open_) ** 2; tot = sum(wt((k / (n - 1) - .5) * open_ / FPS) for k in range(n))
        for u in sorted([(k / (n - 1) - .5) * open_ / FPS for k in range(n)], key=lambda q: -abs(q)):   # the middle one last: its depth and its poses stay
            q = s.upd(max(0, t + u)); look(s.cam, *q['cam'], q.get('roll', 0)); shoot(draw, ink=ink, inkz=9); L = L + (np.asarray(Image.open(draw).convert('RGB'), np.float32) / 255) ** 2.2 * (wt(u) / tot)
        S_.cycles.samples = keep; Image.fromarray((np.clip(L, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(draw)
    def keep(s, draw, t):   # CARRY="1291:hug.jpg,.." saves these pictures for carry(), before the edit look and the captions
        for q in filter(None, os.environ.get('CARRY', '').split(',')):
            f, n = q.split(':')
            if int(f) == int(round(t * FPS)): from PIL import Image; Image.open(draw).convert('RGB').save(os.path.join(s.dir, n), quality=94)
    def dump(s, frames):
        out = []
        for f in frames:
            t = f / FPS; i, r = s.frame(t, 1, 1); loc, tgt, fov = r['cam']
            out.append(dict(t=t, cam=list(loc), tgt=list(tgt), lens=12 / math.tan(fov * D / 2), set=s.sets[i][2], sub=r.get('sub', 0), caps=capbox(r.get('caps', [])), flash=r.get('flash', r.get('air', {}).get('flash', 0)), figs={k: {j: list(v) for j, v in g.J.items()} for k, g in r['figs'].items()}, held=[[a, b, c, list(p)] for a, b, c, p in r.get('held', [])], stray=[[k + ' ' + n, d] for k, g in r['figs'].items() if hasattr(g, 'stray') for n, d in g.stray()], miss=[[k, h, round(d, 3)] for k, g in r['figs'].items() for h, d in getattr(g, 'miss', {}).items() if d > .05]))
        return out
    def main(s):
        av = sys.argv; arg = lambda k, d=None: av[av.index(k) + 1] if k in av else d; N = int(round(s.dur * FPS))
        if '--times' in av: FR = [int(round(float(x) * FPS)) for x in arg('--times').split(',')]
        elif '--frames' in av: i = av.index('--frames'); FR = range(int(av[i + 1]), min(int(av[i + 2]), N - 1) + 1)
        else: FR = range(N)
        if '--dump' in av: json.dump(s.dump(FR), open(arg('--dump'), 'w')); return
        out = arg('--out', '.'); os.makedirs(out, exist_ok=True); step = int(os.environ.get('FRAME_STEP') or 1); keep = {int(x) for x in (os.environ.get('FRAME_KEEP') or '').split(',') if x}
        for f in FR:
            if f % step == 0 or f in keep: s.frame(f / FPS, int(arg('--rs', 2)), int(arg('--spp', 12)), os.path.join(out, 'f%05d.png' % f)); print('frame', f, flush=True)
