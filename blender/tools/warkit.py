"""Medieval battle kit (2026-12-26, ADVANCE stills): horse and rider, crown, cloak, helmets, flag, arrows, muddy field, red sky, smoke that is thicker with distance.
Everything is swept tubes in numpy, no downloads. A rider is ONE mesh, a horde shares a few meshes (linked copies), so 300 riders cost almost nothing.
from reelkit import *; from rich import *; from warkit import *
haze(path, ...) goes into pre: it needs the full depth file (ZFULL, set here)."""
import math, os, random
import numpy as np, bpy
from mathutils import Vector as V, Matrix, Euler
from stickfig import *
from stickfig import Limb, _me
from rich import G, mul, cached, sheet
os.environ['ZFULL'] = '1'
# ---------- shapes ----------
def smooth(P, n=5):
    """Catmull-Rom through rows of numbers (points and radii together)"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def sweep(P, side=(0, 1, 0), flat=1., n=5, seg=12):
    """tube through rows (x, y, z, radius); flat < 1 = thinner along side. returns points, faces"""
    R = smooth(P, n) if n > 1 else np.asarray(P, float); C, r = R[:, :3], np.maximum(R[:, 3], .002); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; s = np.array(side, float); vs = []
    for c, t, w in zip(C, T, r):
        a = s - t * s.dot(t); a = a / (np.linalg.norm(a) + 1e-9); b = np.cross(t, a); vs += [c + a * w * flat * math.cos(q) + b * w * math.sin(q) for q in np.arange(seg) * 2 * math.pi / seg]
    m = len(C); F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(m - 1) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range((m - 1) * seg, m * seg))]; return vs, F
def join(parts, name, mats):
    """[(points, faces, material number)] -> one mesh"""
    vs, fs, mi = [], [], []
    for v, f, m in parts: o = len(vs); vs += [tuple(q) for q in v]; fs += [tuple(i + o for i in p) for p in f]; mi += [m] * len(f)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', mi); me.shade_smooth(); return me
def obj(me, c, p=(0, 0, 0), yaw=0., s=1., idx=None): o = bpy.data.objects.new(me.name, me); o.location = p; o.rotation_euler = (0, 0, yaw); o.scale = (s,) * 3; o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
# ---------- horse and rider, looking along +x, hoofs at z = 0 ----------
def walkleg(front, ph, y, seg, duty=.64, A=.30, lift=.17):
    """one leg of a walking horse at the phase ph (0 to 1): the hoof stays on the ground and goes back at an even speed, then swings forward bent. The knee bends forward, the hock backward"""
    ph %= 1.; S, L1, L2, x0, sg = ((.52, 1.16), .54, .575, .60, 1) if front else ((-.47, .96), .455, .50, -.54, -1)
    if ph < duty: hx, hz, tilt = x0 + A * (1 - 2 * ph / duty), 0., 0.
    else: q = (ph - duty) / (1 - duty); e = q * q * (3 - 2 * q); hx, hz, tilt = x0 - A + 2 * A * e, lift * math.sin(math.pi * q) ** 1.2, math.sin(math.pi * min(1, q * 1.35)) * .9
    fx, fz = hx - .06 * math.cos(tilt) - .07 * math.sin(tilt) * .6, hz + .125; dx, dz = fx - S[0], fz - S[1]; d = min(math.hypot(dx, dz), (L1 + L2) * .998); a = math.atan2(dz, dx); b = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))); kx, kz = S[0] + L1 * math.cos(a + sg * b), S[1] + L1 * math.sin(a + sg * b)
    m = lambda p, q, k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k); K_, F_ = (kx, kz), (fx, fz); u = m(S, K_, .45); l = m(K_, F_, .5); toe = (hx - .10 * math.sin(tilt), hz + .03 * math.sin(tilt))
    P = [(.50, 1.30, .160), (*u, .108), (*K_, .078), (*l, .050), (*F_, .058), (*toe, .080)] if front else [(-.58, 1.24, .235), (*S, .160), (*m(S, K_, .62), .098), (*K_, .076), (*l, .050), (*F_, .060), (*toe, .080)]
    return sweep([(x, y, z, r) for x, z, r in P], seg=seg, flat=.85)
WALK = .30 * 2 / .64   # how far the horse gets in one whole round of the walk (times its scale): phase = way / (WALK * scale), then no hoof slides
def horse(pose='stand', seg=12, rear=0., walk=None):
    """parts of a horse, material 0. pose: stand, step, stamp. rear = degrees it goes up on its hind legs. walk = 0 to 1, a moment of a slow four-beat walk"""
    y = .17; P = [sweep([(-.86, 0, 1.30, .10), (-.74, 0, 1.36, .27), (-.45, 0, 1.36, .335), (-.05, 0, 1.27, .325), (.35, 0, 1.27, .345), (.62, 0, 1.33, .30), (.80, 0, 1.40, .15)], seg=seg + 4, flat=.86),
        sweep([(.44, 0, 1.40, .28), (.72, 0, 1.68, .225), (.93, 0, 1.97, .165), (1.03, 0, 2.18, .125), (1.06, 0, 2.27, .06)], seg=seg, flat=.62),
        sweep([(.96, 0, 2.21, .085), (1.08, 0, 2.17, .135), (1.24, 0, 2.02, .118), (1.40, 0, 1.84, .080), (1.50, 0, 1.72, .078), (1.55, 0, 1.655, .045)], seg=seg, flat=.66)]
    P += [sweep([(1.02, q * .065, 2.25, .045), (1.035, q * .078, 2.36, .036), (1.06, q * .08, 2.46, .004)], seg=8, n=3) for q in (-1, 1)]
    P += [sweep([(1.08, 0, 2.31, .05), (.94, 0, 2.27, .10), (.76, 0, 2.02, .12), (.58, 0, 1.76, .10), (.42, 0, 1.62, .03)], seg=8, flat=.3)]   # mane
    P += [sweep([(-.84, 0, 1.52, .05), (-1.02, 0, 1.42, .085), (-1.14, .02, 1.05, .11), (-1.12, .03, .66, .085), (-1.18, .03, .40, .01)], seg=8, flat=.7)]
    F = dict(stand=[(.50, 1.22, .155), (.53, .92, .105), (.53, .70, .078), (.54, .44, .05), (.55, .20, .056), (.60, .08, .062), (.63, 0, .082)], step=[(.50, 1.22, .155), (.72, .98, .10), (.92, .86, .078), (.84, .62, .05), (.74, .46, .056), (.72, .36, .06), (.69, .28, .076)], stamp=[(.50, 1.22, .155), (.66, .95, .10), (.78, .74, .078), (.76, .48, .05), (.72, .26, .056), (.76, .15, .06), (.79, .07, .078)])
    H = [(-.58, 1.24, .235), (-.47, .94, .155), (-.62, .68, .082), (-.66, .58, .07), (-.62, .34, .05), (-.60, .18, .058), (-.55, .08, .062), (-.52, 0, .082)]; H2 = [(x + (.16 if z < .9 else .05), z, r) for x, z, r in H]
    if walk is not None:
        a = .055 * math.sin(4 * math.pi * walk + .6); ca, sa = math.cos(a), math.sin(a)   # the head nods with every step
        P = P[:1] + [([(.5 + (x - .5) * ca - (z - 1.4) * sa, y_, 1.4 + (x - .5) * sa + (z - 1.4) * ca) for x, y_, z in v], f) for v, f in P[1:-1]] + P[-1:]
        P += [walkleg(fr, walk + o_, s * y, seg) for fr, s, o_ in ((False, -1, 0.), (True, -1, .75), (False, 1, .5), (True, 1, .25))]
        return [(v, f, 0) for v, f in P]
    for s, L in ((-1, F[pose]), (1, F['stand']), (-1, H), (1, H2 if pose != 'stand' else H)): P.append(sweep([(x, s * y, z, r) for x, z, r in L], seg=seg, flat=.85))
    if rear:
        a = rear * math.pi / 180; ca, sa = math.cos(a), math.sin(a)
        def up(v): x, y_, z = v; x += .55; z -= .1; k = 1; return np.array((x * ca - z * sa - .55, y_, x * sa + z * ca + .1))
        P = [([up(q) for q in v], f) for v, f in P[:-2]] + P[-2:]
    return [(v, f, 0) for v, f in P]
def rider(lance=True, flag=False, lean=0., crown=False, helm=True, arm=0., seed=1):
    """black knight in the saddle, materials: 0 body, 1 red cloth, 2 iron"""
    r = random.Random(seed); z = 1.60; q = lambda *p, **k: sweep(p, **k); x1 = -.08 + .52 * math.sin(lean); z1 = z + .60 * math.cos(lean); O = []
    O += [(*q((-.08, 0, z, .17), (x1 * .5 - .04, 0, z + .3, .165), (x1, 0, z1 - .06, .19), (x1, 0, z1 + .04, .07), seg=12, flat=1.15), 0), (*q((x1, 0, z1, .07), (x1 + .03, 0, z1 + .14, .06), seg=8), 0)]
    hx, hz = x1 + .05, z1 + .27; a = np.arange(9) * math.pi / 8; O.append((*sweep([(hx, 0, hz - .165 * math.cos(b), max(.004, .165 * math.sin(b))) for b in a], seg=16, n=1), 2 if helm else 0))
    if helm: O.append((*sweep([(hx, 0, hz + .02, .172), (hx, 0, hz + .10, .15), (hx, 0, hz + .19, .07), (hx, 0, hz + .30, .008)], seg=12, n=2), 2))
    for s in (-1, 1):
        O.append((*q((-.05, s * .15, z - .02, .11), (.25, s * .36, z - .22, .09), (.16, s * .40, z - .62, .06), (.30, s * .41, z - .72, .05), seg=8), 0))
        O.append((*(q((x1, s * .2, z1 - .06, .075), (x1 + .10, s * .30, z1 - .34, .058), (x1 + .36, s * .22, z1 - .36, .055), seg=8) if s > 0 or not arm else q((x1, -.2, z1 - .06, .075), (x1 + .30, -.30, z1 - .05, .062), (x1 + .62, -.28, z1 - .02 - arm, .055), (x1 + .70, -.28, z1 - .02 - arm, .07), seg=8)), 0))
    if lance: t = r.uniform(-.06, .06); X = x1 + .36; O.append((*sweep([(X - .05, -.24, z1 - 1.1, .022), (X + t, -.24, z1 + 1.5, .020), (X + t, -.24, z1 + 1.52, .045), (X + t * 1.1, -.24, z1 + 1.80, .004)], n=1, seg=6), 2))
    if lance and flag:
        n = 9; v = []; w = r.uniform(0, 6)
        for i in range(n):
            u = i / (n - 1); h = .30 * (1 - u) + .01; v += [(X + t - u * .95, -.24 + .07 * math.sin(u * 7 + w) * u, z1 + 1.40 - .12 * u + h * k + .04 * math.sin(u * 6 + w)) for k in (.0, -1.)]
        O.append((v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], 1))
    return O
def cape(P0, w=.42, L=1.1, back=.5, seed=0, n=14, m=12, mi=1):
    """a rider's cape blown backwards from the shoulders P0"""
    v = []
    for j in range(m + 1):
        k = j / m
        for i in range(n + 1): u = i / n * 2 - 1; v.append((P0[0] - .10 - back * k ** 1.2 + .05 * math.sin(u * 7 + seed) * k, u * (w * .55 + w * .75 * k), P0[2] - L * k + .10 * math.sin(k * 6 + u * 2 + seed) * k))
    return v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mi
# ---------- things people wear ----------
def crownmesh(m, spikes=7, R=.150, h=.105, tall=.085, jewel=None, name='crown'):
    """ring with points; a ball on every point, a jewel under it"""
    n = spikes * 8; v, f = [], []
    for r in (R, R - .014):
        for i in range(n):
            a = 2 * math.pi * i / n; k = abs(((i / 8) % 1) * 2 - 1); top = h * .55 + tall * (k ** 1.15); q = 1 + .10 * k
            v += [(r * math.cos(a), r * math.sin(a), 0), (r * q * math.cos(a), r * q * math.sin(a), top)]
    N = 2 * n
    for i in range(n):
        j = (i + 1) % n; f += [(2 * i, 2 * j, 2 * j + 1, 2 * i + 1), (N + 2 * i, N + 2 * i + 1, N + 2 * j + 1, N + 2 * j), (2 * i + 1, 2 * j + 1, N + 2 * j + 1, N + 2 * i + 1), (2 * i, N + 2 * i, N + 2 * j, 2 * j)]
    P = [(v, f, 0)]
    for z, w in ((.006, .012), (h * .46, .008)): P.append((*sweep([((R + .002) * math.cos(a), (R + .002) * math.sin(a), z, w) for a in np.arange(41) * 2 * math.pi / 40], side=(0, 0, 1), n=1, seg=6), 0))
    b, bf = [], []
    def blob(p, r, mi): a = np.arange(7) * math.pi / 6; P.append((*sweep([(p[0], p[1], p[2] - r * math.cos(q), max(.0006, r * math.sin(q))) for q in a], n=1, seg=10), mi))
    for i in range(spikes): a = 2 * math.pi * i / spikes; blob((R * 1.10 * math.cos(a), R * 1.10 * math.sin(a), h * .55 + tall + .008), .017, 0); blob(((R + .006) * math.cos(a), (R + .006) * math.sin(a), h * .27), .017, 1)
    return join(P, name, [m, jewel or m])
def on_head(o, J, sc=1., up=.055, k=1., tilt=(0, 0)):
    """crown or helmet sits on the head: up = metres above the middle of the head at size 1"""
    u = (J['head'] - J['neck']).normalized(); q = V((0, 0, 1)).rotation_difference(u).to_matrix().to_4x4(); o.matrix_world = Matrix.Translation(J['head'] + u * up * sc) @ q @ Euler((tilt[0], tilt[1], 0)).to_matrix().to_4x4() @ Matrix.Scale(k * sc, 4)
def helmet(c, m, idx, k=1., nose=False, mail=None):
    """open steel cap with a rim; k > 1 = far too big. Zero = middle of the head"""
    R = .168; P = [sweep([(0, 0, .01, R), (0, 0, .06, R * .97), (0, 0, .11, R * .82), (0, 0, .155, R * .52), (0, 0, .178, .02)], seg=28, n=5), sweep([(R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), .012, .014) for a in np.arange(37) * 2 * math.pi / 36], side=(0, 0, 1), n=1, seg=8)]
    P.append(sweep([(R * math.cos(b) * 1.01, 0, .01 + .172 * math.sin(b), .012) for b in np.arange(13) * math.pi / 12], n=1, seg=8))
    if nose:   # a pointed soldier's helmet: high comb, crossing band, brow band and a nose guard. A round dome with a rim alone is a kitchen bowl
        dome = [(0, 0, .0, R), (0, 0, .06, R * .985), (0, 0, .115, R * .86), (0, 0, .165, R * .60), (0, 0, .205, R * .27), (0, 0, .226, .012)]; at_ = lambda b: (R * math.cos(b) ** .85, .004 + .222 * math.sin(b)); B_ = np.linspace(0, math.pi / 2, 9)
        arch = lambda ax, r_: sweep([((s_ * q[0], 0, q[1]) if ax else (0, s_ * q[0], q[1])) + (r_,) for s_, bs in ((-1, B_), (1, B_[-2::-1])) for q in [at_(b) for b in bs]], n=1, seg=8)
        P = [sweep(dome, seg=28, n=5), arch(1, .021), arch(0, .013), sweep([(R * 1.015 * math.cos(a), R * 1.015 * math.sin(a), z_, .013) for z_ in (.018,) for a in np.arange(37) * 2 * math.pi / 36], side=(0, 0, 1), n=1, seg=8), sweep([(R * 1.02 * math.cos(a), R * 1.02 * math.sin(a), .042, .009) for a in np.arange(37) * 2 * math.pi / 36], side=(0, 0, 1), n=1, seg=8), sweep([(R * 1.03, 0, .05, .020), (R * 1.05, 0, -.03, .021), (R * 1.06, 0, -.105, .027), (R * 1.05, 0, -.125, .012)], n=3, seg=8)]
    P = [(v, f, 0) for v, f in P]
    if mail:   # ring curtain over the back of the head and the neck: our people have no faces, this is what says "his back is towards us"
        n, q = 22, 6; v = [(-r * math.cos(a), r * math.sin(a), z) for j in range(q + 1) for r, z in [(R * (1.0 + .10 * j / q), .02 - .235 * j / q)] for a in np.linspace(-1.75, 1.75, n + 1)]; P.append((v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(q) for i in range(n)], 1))
    o = obj(join(P, 'helmet', [m, mail] if mail else [m]), c, idx=idx); return o
class Cloak:
    """cloth from the shoulders to the ground, blown by the wind. put(J, yaw, wind, t, L): wind = vector in metres at the hem"""
    def __init__(s, c, m, idx=None, n=30, m_=22, fur=None):
        s.n, s.m = n, m_; me = bpy.data.meshes.new('cloak'); me.from_pydata([(0, 0, 0)] * ((n + 1) * (m_ + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m_) for i in range(n)]); me.materials.append(m); me.shade_smooth(); s.o = obj(me, c, idx=fid() if idx is None else idx); md = s.o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .008
        s.fur = Limb(7, fur, c, fid()) if fur else None
    def put(s, J, yaw, wind=(0, 0, 0), t=0., L=1.42, sc=1., open_=105, wide=.34, seed=0, floor=.03):
        n, m = s.n, s.m; f = V((math.cos(yaw), math.sin(yaw), 0)); r = V((f.y, -f.x, 0)); nk = J['neck']; up = (J['neck'] - J['hip']).normalized(); W = V(wind); co = []
        for j in range(m + 1):
            k = j / m; R = (.125 + wide * (1 - (1 - k) ** 1.6)) * sc
            for i in range(n + 1):
                u = i / n * 2 - 1; a = u * open_ * D * (1 - .12 * k); fold = 1 + .13 * k * math.sin(u * 13 + seed + 2.4 * math.sin(k * 2.2 + t)) ; e = min(1, k * 7); d = -f * math.cos(a) + r * math.sin(a)
                p = nk + up * .015 * sc - up * (.075 * math.sin(e * math.pi / 2) + (k * L if k else 0)) * sc * (1 if k < .4 else 1); p = V((nk.x - up.x * (min(k, .36) * L) * sc, nk.y - up.y * (min(k, .36) * L) * sc, p.z)) + d * R * fold * (.62 + .38 * e if e < 1 else 1) + W * (k ** 1.7) + W.normalized() * (.06 * k * math.sin(5 * k + u * 3 + 6 * t + seed)) * (W.length > .01)
                p.z = max(floor + .012 * math.sin(i * 2.1), p.z + .05 * k * k * math.sin(u * 5 + seed)); co += p[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
        if s.fur: s.fur.put([nk + up * .012 * sc + (-f * math.cos(a) + r * math.sin(a)) * .118 * sc - f * .0 - up * .035 * abs(math.sin(a / 2)) ** 3 * sc for a in np.linspace(-2.5, 2.5, 7)], .050 * sc)
class Flag:
    """pole + big cloth with a picture; put(foot, top, wind, t). uv for a picture material"""
    def __init__(s, c, m, pole, w=1.7, h=1.15, n=34, k=22):
        s.w, s.h, s.n, s.k = w, h, n, k; me = bpy.data.meshes.new('flag'); me.from_pydata([(0, 0, 0)] * ((n + 1) * (k + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); U = me.uv_layers.new()
        for l in me.loops: U.data[l.index].uv = ((l.vertex_index % (n + 1)) / n, 1 - (l.vertex_index // (n + 1)) / k)
        me.materials.append(m); me.shade_smooth(); s.o = obj(me, c, idx=fid()); s.p = Limb(2, pole, c, fid()); s.tip = new(ball(), MATS.get('gold', pole), c, fid())
    def put(s, a, b, wind, t=0., droop=.18, amp=.13, r=.024):
        a, b = V(a), V(b); u = (b - a).normalized(); W = V(wind).normalized(); W = (W - u * W.dot(u)).normalized(); N = u.cross(W); co = []; s.p.put([a, b], r); at(s.tip, b + u * .03, r * 2.1)
        for j in range(s.k + 1):
            for i in range(s.n + 1): x = i / s.n; y = j / s.k; q = b - u * (.05 + y * s.h) + W * (x * s.w * (.95 - .04 * math.sin(y * 5))) + N * (amp * x ** .7 * math.sin(7.5 * x + 1.6 * y - 8 * t)) - V((0, 0, 1)) * (droop * x * x + .05 * x * math.sin(6 * x + 2 * y - 8 * t)); co += q[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
def flagpic(torn=True, W=1020, H=690, blue=(24, 62, 178), gold=(255, 196, 40), seed=4):
    """royal blue with a gold crown and border; a torn end (alpha). No small holes: they read as a red smudge"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGBA', (W, H), blue + (255,)); d = ImageDraw.Draw(im); d.rectangle((26, 26, W - 27, H - 27), outline=gold, width=20); cx, cy, w = W * .47, H * .56, W * .19
    p = [(cx - w, cy + .55 * w), (cx - w * 1.16, cy - .62 * w), (cx - w * .55, cy - .02 * w), (cx, cy - .98 * w), (cx + w * .55, cy - .02 * w), (cx + w * 1.16, cy - .62 * w), (cx + w, cy + .55 * w)]; d.polygon(p, fill=gold); d.rectangle((cx - w, cy + .68 * w, cx + w, cy + .90 * w), fill=gold)
    for x, y in (p[1], p[3], p[5]): d.ellipse((x - .13 * w, y - .13 * w, x + .13 * w, y + .13 * w), fill=gold)
    if torn:
        r = random.Random(seed); A = Image.new('L', (W, H), 255); a = ImageDraw.Draw(A); e = [(W + 9, -9)]
        for i in range(17): e.append((W - (r.uniform(4, 30) if i % 2 else r.uniform(50, 150)), H * i / 16))
        a.polygon(e + [(W + 9, H + 9)], fill=0)
        im.putalpha(A)
    return im
def alpha(m):
    """let the picture's alpha cut the cloth"""
    t = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'); m.node_tree.links.new(t.outputs['Alpha'], next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha']); return m
def shieldmesh(m, wood_, iron, R=.36):
    a = np.arange(33) * 2 * math.pi / 32; dome = [(0, 0, .085 * (1 - q * q), max(.002, R * q)) for q in (0, .2, .4, .6, .8, 1.)]; P = [(*sweep(dome, n=1, seg=32), 0), (*sweep([(R * math.cos(b), R * math.sin(b), 0, .022) for b in a], side=(0, 0, 1), n=1, seg=8), 2), (*sweep([(0, 0, .07, .085), (0, 0, .11, .07), (0, 0, .135, .02)], n=3, seg=16), 2)]
    for b in range(2): q = math.pi * b / 2; P.append((*sweep([(R * x * math.cos(q), R * x * math.sin(q), .088 * (1 - x * x) + .006, .024) for x in np.linspace(-.97, .97, 13)], side=(-math.sin(q), math.cos(q), 0), n=1, seg=6), 1))
    return join(P, 'shield', [m, wood_, iron])
def swordmesh(steel, gold, grip, L=.86):
    """hilt at zero, blade along +z"""
    v = []; F = []
    for z, w in ((.10, .036), (L * .85, .030), (L, .002)): v += [(w, 0, z), (0, .008, z), (-w, 0, z), (0, -.008, z)]
    for j in range(2): F += [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for i in range(4)]
    return join([(v, F + [(3, 2, 1, 0)], 0), (*sweep([(-.13, 0, .09, .020), (0, 0, .085, .024), (.13, 0, .09, .020)], n=3, seg=8), 1), (*sweep([(0, 0, -.10, .019), (0, 0, .08, .019)], n=1, seg=8), 2), (*sweep([(0, 0, -.145, .006), (0, 0, -.125, .032), (0, 0, -.10, .02)], n=3, seg=10), 1)], 'sword', [steel, gold, grip])
# ---------- arrows ----------
def arrowmesh(shaft, feather, iron, L=.78, r=.008):
    """point at zero, shaft along +z"""
    P = [(*sweep([(0, 0, .05, r), (0, 0, L, r)], n=1, seg=6), 0), (*sweep([(0, 0, 0, .001), (0, 0, .055, r * 2.6), (0, 0, .07, r)], n=1, seg=6), 2)]
    for a in (0, 2.09, 4.19): x, y = math.cos(a), math.sin(a); w = r * 4.6; P.append(([(0, 0, L - .20), (x * w, y * w, L - .16), (x * w, y * w, L - .02), (0, 0, L - .04)], [(0, 1, 2, 3)], 1))
    return join(P, 'arrow', [shaft, feather, iron])
def aim(o, tip, frm, s=1.): d = V(frm); o.matrix_world = Matrix.Translation(V(tip)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(s, 4)
# ---------- place ----------
def redsky(sun=(.62, .78, .055), low=(1., .43, .10), mid=(.80, .10, .045), hi=(.16, .018, .035), e=1., fill=(.50, .42, .46), fe=.55):
    """the world is the sky: burning at the horizon where the sun sinks, torn dark clouds above. Only the lens and mirrors see it, the bodies get a neutral fill, else blue and white turn to mud"""
    T = bpy.context.scene.world.node_tree; N, L = T.nodes, T.links; N.clear(); g = G.__new__(G); g.T = T; co = g.n('TexCoord').outputs['Generated']; x, y, z = g.sep(co)[:3]
    col = g.mix(g.ramp(z, .0, .26), low, mid); col = g.mix(g.ramp(z, .20, .72), col, hi); s = V(sun).normalized(); dt = g.n('VectorMath', operation='DOT_PRODUCT'); L.new(co, dt.inputs[0]); dt.inputs[1].default_value = s; d = dt.outputs['Value']
    q = g.vec(g.m_('DIVIDE', x, g.add(.16, g.m_('ABSOLUTE', z))), g.m_('DIVIDE', y, g.add(.16, g.m_('ABSOLUTE', z))), g.mul(z, 1.6)); n = g.noise(g.scale(q, (.75, .75, 1.)), 1.0, 7, .58, .7); n2 = g.noise(g.scale(q, (2.1, 2.1, 1.)), 1.0, 5, .6, .4)
    cl = g.mul(g.ramp(g.add(n, g.mul(n2, .25)), .56, .78), .82); lit = g.mix(g.ramp(z, .03, .35), (1., .30, .06), (.30, .025, .03)); col = g.mix(cl, col, g.mix(g.ramp(n2, .35, .7), lit, (.10, .012, .022)))
    col = g.mix(g.ramp(d, .72, 1.02), col, (1., .55, .16)); col = g.mix(g.ramp(d, .9962, .9975), col, (1., .90, .62))
    a, b, m = g.n('Background'), g.n('Background'), g.n('MixShader'); L.new(col, a.inputs[0]); a.inputs[1].default_value = e; b.inputs[0].default_value = (*fill, 1); b.inputs[1].default_value = fe
    lp = g.n('LightPath'); see = g.m_('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']); L.new(see, m.inputs[0]); L.new(b.outputs[0], m.inputs[1]); L.new(a.outputs[0], m.inputs[2]); o = N.new('ShaderNodeOutputWorld'); L.new(m.outputs[0], o.inputs[0])
def rise(y, x=0.): t = max(0., y - 13.); return .15 * t * t / (t + 16.) + .35 * math.sin(x * .16 + y * .11) * min(1, t / 25)   # flat field, then a long hill: the rows behind stand above the rows in front
def field(c, m, X=70, Y0=-14, Y1=230):
    ys = np.concatenate([np.linspace(Y0, 13, 90), 13 + (Y1 - 13) * np.linspace(0, 1, 80)[1:] ** 1.7]); xs = np.sign(np.linspace(-1, 1, 141)) * np.abs(np.linspace(-1, 1, 141)) ** 2.0 * X; R = np.random.default_rng(3); n = len(xs)
    v = [(x, y, rise(y, x) + (.018 * math.sin(x * 5.1 + y * 2.3) * math.sin(y * 4.3 - x) - .012 if y < 14 else 0)) for y in ys for x in xs]; me = bpy.data.meshes.new('field'); me.from_pydata(v, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]); me.materials.append(m); me.shade_smooth(); return obj(me, c, idx=1)
@cached
def mud(name, col=(.085, .050, .036), puddle=.60):
    """trampled earth, lumps, hoof holes, some puddles that carry the red of the sky"""
    g = G(name, col, .8, .3); v = g.pos(True); p = g.ramp(g.noise(v, .62, 4, .55, .5), puddle - .03, puddle + .02); a = g.noise(v, 3.2, 5, .62, .3); b = g.noise(v, 14., 4, .6); q = g.ramp(g.cell(v, 1.9), .10, .30)
    k = g.mix(a, mul(col, .45), mul(col, 1.75)); k = g.mix(g.mul(g.ramp(b, .52, .68), .5), k, mul(col, 2.3)); g.set('Base Color', g.mix(p, k, mul(col, .35))); g.set('Roughness', g.mix(p, (.72,) * 3, (.05,) * 3)); h = g.add(g.mul(g.add(g.mul(a, 1.), g.mul(b, .35)), g.m_('SUBTRACT', 1., p)), g.mul(q, .28)); g.bump(h, .85, .05); g.set('Specular IOR Level', g.mix(p, (.04,) * 3, (.5,) * 3)); return g.m
# ---------- distance ----------
def haze(path, t=0., col=(232, 96, 44), near=6., reach=26., top=.93, smoke=(), seed=5, ground=None):
    """pre: everything sinks into lit dust with distance; the sky itself stays. smoke = [(centre x, centre y, radius x, radius y (0-1), depth in metres, rgb, strength)] soft clouds that stand at a depth: people in front of them stay clear"""
    from PIL import Image, ImageFilter
    f = path + '.zf.npy'; z = np.load(f); os.remove(f); im = Image.open(path).convert('RGB'); W, H = im.size; z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); a = np.asarray(im, np.float32); w, h = W // 4, H // 4; r = np.random.default_rng(seed); N = np.zeros((h, w), np.float32)
    for k, q in ((3, .42), (6, .28), (13, .18), (28, .12)): s = Image.fromarray((r.random((k * 2, k + 2)) * 255).astype(np.uint8)).resize((w + w // 2, h), Image.BICUBIC); o = int((t * 9 * k / 6) % (w // 2)); N += q * np.asarray(s, np.float32)[:, o:o + w] / 255
    N = (N - N.min()) / (N.max() - N.min()); up = lambda m: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; n = up(N); k = np.where(z < 900, top * (1 - np.exp(-np.maximum(0, z - near) / reach)), 0) * (.78 + .30 * n); k = np.clip(k, 0, 1)[..., None]; a = a * (1 - k) + np.array(col, np.float32) * k
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cy, rx, ry, dz, c, s in smoke:
        d = ((xx / w - cx) / rx) ** 2 + ((yy / h - cy) / ry) ** 2; m = up(np.clip(1.25 - d + (N - .5) * 2.1, 0, 1) ** 1.3) * s * np.clip((z - dz) / 1.2, 0, 1); a = a * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None] * (.80 + .34 * n[..., None])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)

# ================= round 2 (2026-12-27, Anisagi: "colour, lighting looks cheap, king doesn't look like he fought, his clothes looking like he came from a party") =================
def _attr(g, name, kind='OBJECT'): n = g.n('Attribute'); n.attribute_name = name; n.attribute_type = kind; return n.outputs
def battered(name, col, kind='cloth', obj_=False, scale=(1, 1, 1), mudc=(.085, .052, .032), rag=0., glow=0., dirt=.5, blood=.3, rough=.9):
    """one material that went through a battle: faded, muddy from the ground up, dried blood, bumps. kind: cloth, steel, mail, skin, fur.
    The marks hang on the body ('rest' on limbs and cloaks, own coordinates on obj_=True), so they never swim. Each object can say more with o['dirt'], o['blood'] (added to the material's own). rag > 0 = torn away at the hem (needs 'edge' 0 at the hem .. 1 at the top); glow = how much sun comes through thin cloth"""
    if name in MATS: return MATS[name]
    g = G(name, col, rough, .35 if kind in ('steel', 'mail') else .12); v = g.scale(g.pos(), scale) if obj_ else _attr(g, 'rest', 'GEOMETRY')[1]
    a, b, d = g.noise(v, 6.5, 5, .62, .4), g.noise(v, 26., 5, .7), g.noise(g.scale(v, (1, 1, 1), (.7, .4, 1.1)), 4.2, 6, .66, .6); Z = g.sep(g.pos(True))[2]; low = g.ramp(Z, .95, .02); D_, B_ = g.add(dirt, _attr(g, 'dirt')[2]), g.add(blood, _attr(g, 'blood')[2])
    c = g.mix(g.ramp(a, .30, .70), mul(col, .55), mul(col, 1.30)); h = g.mul(b, .5); R_ = rough
    if kind == 'cloth': c = g.mix(g.mul(g.ramp(b, .52, .72), .45), c, tuple(.6 * x + .10 for x in col)); h = g.add(h, g.mul(a, .8))
    if kind in ('steel', 'mail'):
        g.set('Metallic', .82); sc = g.scratches(v if not obj_ else g.scale(v, (1.6,) * 3), 4, .016, 1.2); dent = g.ramp(g.cell(v, 9.), .10, .42); h = g.add(g.mul(dent, 1.6), g.add(g.mul(b, .25), g.mul(sc, -.5))); c = g.mix(g.mul(sc, .8), c, mul(col, 2.0)); c = g.mix(g.mul(g.ramp(d, .54, .68), .75), c, (.13, .050, .022)); R_ = g.add(.34, g.mul(a, .28))
        if kind == 'mail':   # rows of rings, every second row shifted half a ring; random cells look like punched leather
            x_, y_, z_ = g.sep(v)[:3]; k_ = 58.; row = g.m_('FLOOR', g.mul(z_, k_)); cc = g.add(g.mul(g.m_('ARCTAN2', y_, x_), 7.), g.mul(g.m_('MODULO', row, 2.), .5)); fx = g.m_('SUBTRACT', g.m_('FRACT', cc), .5); fz = g.m_('SUBTRACT', g.m_('FRACT', g.mul(z_, k_)), .5); e = g.m_('SQRT', g.add(g.mul(fx, fx), g.mul(fz, fz))); ring = g.mul(g.ramp(e, .16, .30), g.ramp(e, .56, .42)); h = g.mul(ring, 2.4); c = g.mix(ring, mul(col, .10), mul(c_, 1.0) if 0 else c)
    m1 = g.mul(g.ramp(g.add(g.add(g.mul(a, .72), g.mul(b, .28)), g.add(g.mul(low, .30), g.mul(D_, .26))), .66, .78), .94); c = g.mix(m1, c, g.mix(b, mul(mudc, .55), mul(mudc, 1.9)))
    veil = g.mul(g.mul(D_, g.ramp(d, .35, .65)), .55); c = g.mix(veil, c, tuple(.35 * x + .65 * y for x, y in zip(col, mudc)))
    m2 = g.mul(g.ramp(g.add(g.add(g.mul(d, .80), g.mul(b, .20)), g.mul(B_, .20)), .640, .685), g.m_('GREATER_THAN', B_, .01)); c = g.mix(m2, c, g.mix(g.ramp(a, .4, .65), (.24, .006, .006), (.085, .006, .005)))
    if kind in ('steel', 'mail'): g.set('Metallic', g.mul(.82, g.m_('SUBTRACT', 1., g.m_('MAXIMUM', m1, m2))))
    g.set('Base Color', c); g.set('Roughness', g.mix(m2, g.mix(m1, (R_,) * 3 if not hasattr(R_, 'links') else R_, (.80,) * 3), (.30,) * 3)); g.bump(g.add(h, g.mul(m1, .9)), .55, .010 if kind != 'mail' else .006)
    if rag or glow:
        out = next(n for n in g.T.nodes if n.type == 'OUTPUT_MATERIAL'); sh = g.b.outputs[0]
        if glow: tr, mx = g.n('BsdfTranslucent'), g.n('MixShader'); g.T.links.new(g.mix(.0, c, (1, 1, 1)), tr.inputs[0]); mx.inputs[0].default_value = glow; g.T.links.new(sh, mx.inputs[1]); g.T.links.new(tr.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
        if rag:   # strips of different length, long slits, a few burnt holes; the cloth is dark along every tear
            E = _attr(g, 'edge', 'GEOMETRY')[2]; X = g.sep(v)[0]; s1 = g.noise(g.vec(g.mul(X, 7.), 0., 0.), 1., 2, .5); s2 = g.noise(g.vec(g.mul(X, 34.), g.mul(E, 3.), 0.), 1., 3, .7); q = g.add(g.mul(g.ramp(s1, .38, .74), rag), g.mul(g.m_('SUBTRACT', s2, .35), rag * .45)); hole = g.mul(g.ramp(d, .70, .715), 1.); keep = g.m_('MULTIPLY', g.m_('GREATER_THAN', E, q), g.m_('LESS_THAN', hole, .5)); bn = g.ramp(g.m_('SUBTRACT', E, q), .10, .0)
            g.set('Base Color', g.mix(g.mul(bn, .8), c, (.018, .012, .012))); tp, mx = g.n('BsdfTransparent'), g.n('MixShader'); g.T.links.new(keep, mx.inputs[0]); g.T.links.new(tp.outputs[0], mx.inputs[1]); g.T.links.new(sh, mx.inputs[2]); sh = mx.outputs[0]
        g.T.links.new(sh, out.inputs[0])
    return g.m
def limbrest(L, seed=0.):
    """where every point of a limb sits on the body (metres along it, angle round it): battered() hangs its marks on this. After every pose"""
    S = L.SEG; n = len(L.o.data.vertices) // S; co = np.empty(n * S * 3, np.float32); L.o.data.vertices.foreach_get('co', co); co = co.reshape(n, S, 3); C = co.mean(1); z = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; a = np.arange(S) * 2 * math.pi / S; w = np.empty((n, S, 3), np.float32); w[..., 0] = np.cos(a) * .06 + seed; w[..., 1] = np.sin(a) * .06 + seed * .37; w[..., 2] = z[:, None]
    q = L.o.data.attributes.get('rest') or L.o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', w.ravel())
def gridrest(o, w, h, n, m):
    """cloak or flag, points row by row: rest = metres on the flat cloth, edge = 0 at the last row .. 1 at the first"""
    u, k = np.meshgrid(np.arange(n + 1) / n, np.arange(m + 1) / m); r = np.stack([u * w, k * 0, k * h], -1).astype(np.float32); o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', r.ravel()); return u, k
def edgeattr(o, e): o.data.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(e, np.float32).ravel())
class Fur:
    """matted fur: a few hundred bent tufts along a path instead of one smooth sausage"""
    def __init__(s, c, m, n=1500, seed=3, r=.046, l=.060):
        s.n = n; s.r, s.l = r, l; R = np.random.default_rng(seed); s.q = R.random((n, 6)); f = []; [f.extend(((4 * i, 4 * i + 1, 4 * i + 3), (4 * i + 1, 4 * i + 2, 4 * i + 3), (4 * i + 2, 4 * i, 4 * i + 3))) for i in range(n)]; me = bpy.data.meshes.new('fur'); me.from_pydata([(0, 0, 0)] * (4 * n), [], f); me.materials.append(m); me.shade_smooth(); s.o = obj(me, c); me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.repeat(s.q[:, :3] * .5, 4, 0).astype(np.float32).ravel()); s.core = Limb(9, m, c, s.o.pass_index); s.core.o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
    def put(s, P, wind=(0, 0, 0), sc=1.):
        P = [V(p) for p in P]; s.core.put(P, s.r * sc * .72); limbrest(s.core); co = []; W = V(wind) * .10; k = len(P) - 1
        for a, b, d, e, g_, h in s.q:
            t = a * k; i = min(k - 1, int(t)); p = P[i].lerp(P[i + 1], t - i); T = (P[i + 1] - P[i]).normalized(); x = T.orthogonal().normalized(); y = T.cross(x); q = 2 * math.pi * b; o = x * math.cos(q) + y * math.sin(q); s_ = T.cross(o); B = p + o * s.r * sc * .86; w = .010 * sc * (.7 + g_); dn = (o + T * (d - .5) * 1.1 + V((0, 0, -1.0)) + W * 4).normalized(); co += (B + s_ * w)[:] + (B - s_ * w)[:] + (B + T * w)[:] + (B + dn * s.l * sc * (.45 + .8 * h))[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
def head_turn(f, yaw):
    """the ball of the head turns with him, so blood and dirt stay on his face"""
    H = f.J['head']; u = (H - f.J['neck']).normalized(); a = V((math.cos(yaw), math.sin(yaw), 0)); a = (a - u * a.dot(u)).normalized(); f.head.matrix_world = Matrix.Translation(H) @ Matrix((a, u.cross(a), u)).transposed().to_4x4() @ Matrix.Scale(.155 * f.sc, 4)
def runs(m, starts, seed=1, R=.972, w=.046):
    """blood that ran down a head (unit ball): starts = [(turn, height, length)] in radians, uneven, fat drop at the end"""
    r = random.Random(seed); P = []
    for az, el, L in starts:
        a0, ph = az, r.uniform(0, 6); rows = []
        for i in range(19): u = i / 18; e = el - L * u; a = a0 + .06 * math.sin(u * 8 + ph) + .05 * u; k = w * (.62 + .30 * math.sin(u * 11 + ph)) * (1 if u < .82 else 1 + .9 * math.sin((u - .82) / .18 * math.pi)) * (1 if u < .99 else .3); rows.append((math.cos(e) * math.cos(a) * R, math.cos(e) * math.sin(a) * R, math.sin(e) * R, k))
        P.append((*sweep(rows, n=2, seg=8), 0))
    return join([([tuple(q) for q in v], f, k) for v, f, k in P], 'runs', [m])
def litter(c, mud_, steel, woodm, cloth_, seed=8, X=9., Y=(-3., 26.), clear=()):
    """what a lost battle leaves behind: clods, broken spears, dead grass, helmets, shields, bodies as heaps further back. Linked copies"""
    r = random.Random(seed); out = []
    def lump(k): q = random.Random(k); a = np.arange(5) * math.pi / 4; v, f = sweep([(0, 0, -math.cos(b), max(.01, math.sin(b))) for b in a], n=2, seg=10); return join([([tuple(x * q.uniform(.6, 1.15) for x in p) for p in v], f, 0)], 'clod', [mud_])
    cl = [lump(i) for i in range(5)]; gr = []
    for k in range(4):
        q = random.Random(k); v, f = [], []
        for i in range(9): a = q.uniform(0, 6.3); l = q.uniform(.10, .26); x, y = math.cos(a), math.sin(a); o = len(v); v += [(x * .02 - y * .006, y * .02 + x * .006, 0), (x * .02 + y * .006, y * .02 - x * .006, 0), (x * (.02 + l * .5), y * (.02 + l * .5), l)]; f.append((o, o + 1, o + 2))
        gr.append(join([(v, f, 0)], 'grass', [mat('drygrass', (.16, .105, .045), 0, 1.)]))
    ok = lambda x, y, d: all((x - a) ** 2 + (y - b) ** 2 > (q + d) ** 2 for a, b, q in clear)
    def spot(d=.1): 
        for _ in range(40):
            y = Y[0] + (Y[1] - Y[0]) * r.random() ** 1.7; x = r.uniform(-1, 1) * (1.8 + (y - Y[0]) * .34)
            if ok(x, y, d): return x, y
        return 99, 99
    for _ in range(330): x, y = spot(0); s = r.uniform(.012, .055) * (1 + .03 * (y + 3)); o = obj(r.choice(cl), c, (x, y, rise(y, x)), r.uniform(0, 6), s, 1); o.scale = (s * 1.4, s, s * .7); out.append(o)
    for _ in range(170): x, y = spot(0); out.append(obj(r.choice(gr), c, (x, y, rise(y, x) - .01), r.uniform(0, 6), r.uniform(.6, 1.2), 999))
    sp = join([(*sweep([(0, 0, 0, .017), (0, 0, 1.25, .016)], n=1, seg=8), 0), (*sweep([(.012, 0, 1.25, .010), (.03, .0, 1.36, .001)], n=1, seg=5), 0)], 'broken', [woodm])
    for _ in range(15): x, y = spot(.35); o = obj(sp, c, (x, y, rise(y, x) - .15), 0, r.uniform(.7, 1.3), nid()); o.rotation_euler = (r.uniform(-.7, .7), r.uniform(-.7, .7), 0); out.append(o)
    for _ in range(10):   # dead men further back: a heap under a cloak and a helmet
        for _ in range(9):
            x, y = spot(.6)
            if 20 < y < 90: break
        a = r.uniform(0, 6.3); z = rise(y, x); i = nid(); ca, sa = math.cos(a), math.sin(a); out.append(obj(join([(*sweep([(-.75, 0, .03, .05), (-.35, .03, .08, .12), (.1, 0, .12, .17), (.45, -.02, .10, .15), (.62, 0, .08, .06)], n=4, seg=10, flat=1.2), 0)], 'heap', [cloth_]), c, (x, y, z), a, 1., i)); out.append(obj(join([(*sweep([(0, 0, -.12 * math.cos(b), max(.004, .125 * math.sin(b))) for b in np.arange(9) * math.pi / 8], n=1, seg=14), 0)], 'hm', [steel]), c, (x + ca * .78, y + sa * .78, z + .10), a, 1., i))
    return out
def stormsky(sun=(.16, 1., .185), e=1., fill=(.30, .40, .62), fe=.30):
    """a real sunset after a battle: cold slate clouds above, ONE hot break in them round the low sun. Orange everywhere has no light in it, cold against hot has"""
    T = bpy.context.scene.world.node_tree; N, L = T.nodes, T.links; N.clear(); g = G.__new__(G); g.T = T; co = g.n('TexCoord').outputs['Generated']; x, y, z = g.sep(co)[:3]; s = V(sun).normalized(); dt = g.n('VectorMath', operation='DOT_PRODUCT'); L.new(co, dt.inputs[0]); dt.inputs[1].default_value = s; d = dt.outputs['Value']
    col = g.mix(g.ramp(z, .05, .42), (.52, .20, .12), (.075, .055, .085)); col = g.mix(g.ramp(z, .22, .60), col, (.014, .020, .040)); az = g.add(.20, g.m_('ABSOLUTE', z)); q = g.vec(g.m_('DIVIDE', x, az), g.m_('DIVIDE', y, az), g.mul(z, 2.2)); n = g.noise(g.scale(q, (.62, .62, 1.)), 1.0, 8, .60, .9); n2 = g.noise(g.scale(q, (1.9, 1.5, 1.4)), 1.0, 7, .64, .7)
    near = g.ramp(d, .90, 1.0); col = g.mix(near, col, (1., .40, .10)); col = g.mix(g.ramp(d, .989, 1.0), col, (1., .60, .20)); body = g.ramp(g.add(g.mul(n, .72), g.mul(n2, .34)), .47, .66); edge = g.mul(g.ramp(g.add(g.mul(n, .72), g.mul(n2, .34)), .44, .50), g.ramp(g.add(g.mul(n, .72), g.mul(n2, .34)), .60, .51))
    dark = g.mix(g.ramp(z, .08, .5), (.115, .060, .062), (.018, .022, .040)); dark = g.mix(g.mul(near, .75), dark, (.42, .115, .045)); col = g.mix(g.mul(body, .95), col, dark); col = g.mix(g.mul(edge, g.ramp(d, .72, .97)), col, (1., .62, .26)); col = g.mix(g.ramp(d, .9990, .9994), col, (1., .93, .74))
    ash = g.n('Value'); ash.name = 'ASH'; ash.outputs[0].default_value = 0   # smoke over the whole sky, the sun only a pale disc in it: see ashen()
    grey = g.mix(g.ramp(z, -.02, .50), (.360, .400, .430), (.095, .115, .140)); grey = g.mix(g.mul(body, .62), grey, (.105, .122, .145)); grey = g.mix(g.mul(g.ramp(d, .94, 1.0), .75), grey, (.54, .59, .62)); grey = g.mix(g.mul(g.ramp(d, .9986, .9992), g.m_('SUBTRACT', 1., g.mul(body, .40))), grey, (.74, .75, .70)); col = g.mix(ash.outputs[0], col, grey)
    dst = g.n('Value'); dst.name = 'DUST'; dst.outputs[0].default_value = 0; col = g.mix(dst.outputs[0], col, g.mix(g.mul(body, .55), g.mix(g.ramp(z, 0., .75), (1.0, .98, .94), (.74, .74, .74)), (.74, .72, .69)))   # white dust in the air, see ashen(dust=)
    rd_ = g.n('Value'); rd_.name = 'RED'; rd_.outputs[0].default_value = 0; rc_ = g.mix(g.ramp(z, -.02, .55), (.42, .040, .022), (.040, .006, .010)); rc_ = g.mix(g.mul(body, .80), rc_, (.060, .008, .010)); rc_ = g.mix(g.mul(g.ramp(d, .90, 1.0), .70), rc_, (.85, .13, .05)); col = g.mix(rd_.outputs[0], col, rc_)   # blood red, see ashen(red=)
    bl_ = g.n('Value'); bl_.name = 'BLUE'; bl_.outputs[0].default_value = 0; bc_ = g.mix(g.ramp(z, .02, .60), (.150, .235, .370), (.012, .024, .062)); bc_ = g.mix(g.mul(body, .70), bc_, (.030, .050, .100)); st_ = g.mul(g.mul(g.ramp(z, .005, .030), g.mul(g.ramp(z, .19, .03), g.m_('SUBTRACT', 1., g.mul(body, .45)))), g.ramp(d, .80, .97)); bc_ = g.mix(g.mul(st_, .92), bc_, (1., .50, .20)); col = g.mix(bl_.outputs[0], col, bc_)   # dusk: cold blue and ONE last strip of sun over the ground, see ashen(blue=)
    a, b, m = g.n('Background'), g.n('Background'), g.n('MixShader'); L.new(col, a.inputs[0]); a.inputs[1].default_value = e; b.inputs[0].default_value = (*fill, 1); b.name = 'FILL'; b.inputs[1].default_value = fe; lp = g.n('LightPath'); L.new(g.m_('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']), m.inputs[0]); L.new(b.outputs[0], m.inputs[1]); L.new(a.outputs[0], m.inputs[2]); o = N.new('ShaderNodeOutputWorld'); L.new(m.outputs[0], o.inputs[0]); return s
def _noise(w, h, t, seed, F=((3, .42), (6, .28), (13, .18), (28, .12)), asp=1.):
    from PIL import Image
    r = np.random.default_rng(seed); N = np.zeros((h, w), np.float32)
    for k, q in F: s = Image.fromarray((r.random((int(k * 2 * asp), k + 2)) * 255).astype(np.uint8)).resize((w + w // 2, h), Image.BICUBIC); o = int((t * 9 * k / 6) % (w // 2)); N += q * np.asarray(s, np.float32)[:, o:o + w] / 255
    return (N - N.min()) / (N.max() - N.min())
def _flame(a, z, p, hgt, wid, t, seed):
    """tongues of fire at a place in the world (metres), hidden by whatever stands in front, with its light on the smoke round it"""
    from PIL import Image
    from stick_stage import S, proj
    H, W = z.shape; x, y = proj(p); x2, y2 = proj(V(p) + V((0, 0, hgt))); h = abs(y - y2) * H; w = h * wid / hgt; cx, by = x * W, y * H; d = (V(p) - S.camera.matrix_world.translation).length; x0, x1, y0, y1 = [int(v) for v in (max(0, cx - w * 3), min(W, cx + w * 3), max(0, by - h * 1.7), min(H, by + h * .5))]
    if x1 - x0 < 4 or y1 - y0 < 4: return a
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); v = (by - yy) / h; u = (xx - cx) / w; N = _noise(x1 - x0, y1 - y0, t, seed, ((5, .45), (11, .30), (23, .25)), 1.2); M = _noise(x1 - x0, y1 - y0, t, seed + 1, ((9, .5), (19, .3), (37, .2)), .5); vc = np.clip(v, 0, 1.6)
    body = 1 - np.abs(u + (N - .5) * 1.5 * vc) / np.maximum(.08, .95 * (1 - vc * .62)); f = np.clip(body * 1.25 + (M - .5) * 1.7 - vc * .85 - 2.0 * np.clip(vc - .9, 0, 1) + .22, 0, 1) * np.clip((v + .10) / .12, 0, 1); f = f * f * (3 - 2 * f); on = (z[y0:y1, x0:x1] > d - .45)
    col = np.stack([np.clip(f * 2.2, 0, 1.15), np.clip(f * f * .95, 0, 1), np.clip(f ** 5 * .35, 0, 1)], -1); k = (np.clip(f * 1.5, 0, 1) * on)[..., None]; a = a.copy(); q = a[y0:y1, x0:x1]; g = np.exp(-(u * .62) ** 2 - ((v - .4) * 1.35) ** 2) * (.25 + .75 * on); edge = np.clip(np.minimum.reduce([xx - x0, x1 - xx, yy - y0, y1 - yy]) / (w * .6), 0, 1); a[y0:y1, x0:x1] = q + np.maximum(0, col - q * .55) * k + (g * edge)[..., None] * np.array((.30, .085, .015), np.float32); return a
def battleair(path, sun, t=0., near=5., reach=24., top=.9, warm=(255, 150, 72), cool=(74, 70, 92), smoke=(), rays=.45, bloom=.26, embers=60, seed=5, lens=(), fires=()):
    """pre: dust between us and the hill (hot towards the sun, cold away from it), banks of smoke that stand at a depth, sun rays that people cut into, sparks. sun = direction of the sun (stormsky gives it)"""
    from PIL import Image, ImageFilter, ImageDraw
    from stick_stage import S, proj
    f = path + '.zf.npy'; z = np.load(f); os.remove(f); im = Image.open(path).convert('RGB'); W, H = im.size; z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); a = (np.asarray(im, np.float32) / 255) ** 2.2; w, h = W // 4, H // 4; C = S.camera; bpy.context.view_layer.update(); sx, sy = proj(C.matrix_world.translation + V(sun) * 500)
    big = lambda m, res=Image.BICUBIC: np.asarray(Image.fromarray(m.astype(np.float32)).resize((W, H), res), np.float32); yy, xx = np.mgrid[0:h, 0:w]; ds = np.hypot((xx / w - sx) * W / H, yy / h - sy); hot = .85 * np.exp(-(ds / .22) ** 2) + .16 * np.exp(-(ds / .75) ** 2); L_ = lambda c: (np.array(c, np.float32) / 255) ** 2.2; hz = (L_(cool)[None, None] * (1 - np.clip(hot, 0, 1))[..., None] + L_(warm)[None, None] * np.clip(hot, 0, 1)[..., None]); N = _noise(w, h, t, seed)
    HZ = np.stack([big(hz[..., i]) for i in range(3)], -1); n = big(N); k = np.where(z < 900, top * (1 - np.exp(-np.maximum(0, z - near) / reach)), 0) * (.70 + .45 * n); k = np.clip(k, 0, .97)[..., None]; a = a * (1 - k) + HZ * k
    for i, (cx, cy, rx, ry, dz, c, s) in enumerate(smoke):   # billows: lit on the side of the sun, dark below
        d = ((xx / w - cx) / rx) ** 2 + ((yy / h - cy) / ry) ** 2; N2 = _noise(w, h, t * .7, seed + 11 + i, ((4, .40), (9, .28), (19, .18), (41, .10), (83, .06)), 1.3); m = np.clip(1.15 - d + (N2 - .5) * 2.3, 0, 1); m = m * m * (3 - 2 * m); sh = np.clip(.55 + 2.2 * (N2 - np.roll(N2, 5, 0)) * 4 + .5 * (N2 - .5), .25, 1.6); cs = (L_(c)[None, None] * (.55 + .9 * np.clip(hot, 0, 1))[..., None] + .16 * np.clip(hot, 0, 1)[..., None] * L_(warm)[None, None]) * sh[..., None]
        m_ = (big(m) * s * np.clip((z - dz) / 1.5, 0, 1))[..., None]; a = a * (1 - m_) + np.stack([big(cs[..., j]) for j in range(3)], -1) * m_
    for i, (p, hgt, wid) in enumerate(fires): a = _flame(a, z, p, hgt, wid, t, seed + 31 + i)
    if rays or bloom:
        q = np.clip(np.asarray(Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((w, h), Image.BOX), np.float32) / 255, 0, 1) ** 2.2; sky_ = np.asarray(Image.fromarray(z).resize((w, h), Image.NEAREST)) > 60; br = np.clip(q - .20, 0, 1) * sky_[..., None]; R_ = np.zeros_like(br); wt = 0
        for i in range(36):   # light that streams out from behind the figures
            f_ = 1 - .62 * i / 35; g_ = .965 ** i; X = np.clip(((sx + (xx / w - sx) * f_) * w).astype(int), 0, w - 1); Y = np.clip(((sy + (yy / h - sy) * f_) * h).astype(int), 0, h - 1); R_ += br[Y, X] * g_; wt += g_
        R_ = R_ / wt; bl = lambda m, r: np.stack([np.asarray(Image.fromarray(m[..., i]).filter(ImageFilter.GaussianBlur(r)) if 0 else Image.fromarray((np.clip(m[..., i], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 for i in range(3)], -1); G_ = bl(br, w / 14); add = bl(R_, w / 160) * rays * 1.5 + G_ * bloom; a = a + np.stack([big(add[..., i]) for i in range(3)], -1) * (.30 + .70 * np.clip((z - 3) / 14, 0, 1))[..., None]
    a = a / (1 + np.maximum(0, a - .72) * .75); im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    if embers:
        r = random.Random(seed + 2); u = W / 1080; E = Image.new('RGB', (W, H)); d = ImageDraw.Draw(E)
        for i in range(embers): x, y = (r.random() + .03 * t * r.uniform(-3, 1)) % 1 * W, (r.random() - .05 * t * r.uniform(.5, 2)) % 1 * H; s = r.uniform(1.4, 4.2) * u * (2.0 if i % 13 == 0 else 1); a_ = r.uniform(-.9, .3); l = s * r.uniform(1, 3.4); d.line((x, y, x + l * math.cos(a_), y + l * math.sin(a_)), fill=r.choice(((255, 170, 70), (255, 120, 40), (255, 205, 120))), width=max(1, int(s)))
        e = 1.5 * np.asarray(E.filter(ImageFilter.GaussianBlur(1.3 * u)), np.float32); e = e + 1.7 * np.asarray(E.filter(ImageFilter.GaussianBlur(7 * u)), np.float32); im = Image.fromarray(np.clip(np.asarray(im, np.float32) + e, 0, 255).astype(np.uint8))
    im.save(path)
def film(path, t=0., black=.030, con=1.18, grain=3.2, vig=.12):
    """post: contrast with cold shadows and warm lights, darker towards the edges, a little grain"""
    from PIL import Image
    im = Image.open(path).convert('RGB'); a = np.asarray(im, np.float32) / 255; H, W = a.shape[:2]; l = a @ np.array((.3, .59, .11), np.float32); x = np.clip((l - black) / (1 - black), 0, 1); y = x + (con - 1) * 4 * x * (1 - x) * (x - .42); a = a * (y / np.maximum(l, 1e-3))[..., None]; s = np.clip(1 - l / .42, 0, 1)[..., None]; h_ = np.clip((l - .5) / .5, 0, 1)[..., None]; a = a * (1 + s * np.array((-.10, -.01, .13), np.float32) + h_ * np.array((.05, .01, -.07), np.float32)) + s * np.array((0., .003, .010), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - vig * np.clip(((xx / W - .5) * 1.5) ** 2 + ((yy / H - .48) * 1.35) ** 2 - .10, 0, 1); a = a * v[..., None] + (np.random.default_rng(int(t * 997) + 1).random((H, W, 1)).astype(np.float32) - .5) * grain * 2 / 255; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)

def pauldron(m, trim):
    """shoulder armour: three plates over each other with a rim. Zero = the shoulder, +z = out along the arm's top"""
    P = []
    for i, (z0, R, h) in enumerate(((.030, .098, .070), (-.012, .104, .040), (-.050, .102, .036))):
        rows = [(0, 0, z0 + h * math.sin(b), max(.004, R * math.cos(b) ** .7)) for b in np.linspace(0, math.pi / 2 if i == 0 else .75, 8)]; P.append((*sweep(rows, n=2, seg=26), 0)); P.append((*sweep([(R * math.cos(a), R * math.sin(a), z0 + .002, .0075) for a in np.arange(31) * 2 * math.pi / 30], side=(0, 0, 1), n=1, seg=6), 1))
    return join(P, 'pauldron', [m, trim])
class Spatter:
    """drops thrown from a wound: put(a, b, seed) spreads them on the way from a to b"""
    def __init__(s, c, m, n=26): s.o = [new(ball(), m, c, 999) for _ in range(n)]
    def put(s, a, b, seed=1, wide=.10):
        r = random.Random(seed); a, b = V(a), V(b); d = (b - a); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for o in s.o: u = r.random() ** .8; k = (.0035 + .011 * r.random() ** 3); o.matrix_world = Matrix.Translation(a + d * u + V([r.gauss(0, wide * (.3 + u)) for _ in range(3)])) @ q @ Matrix.Diagonal((k, k, k * r.uniform(1.2, 3.2), 1))

def headblood(m, streaks, top=.80):
    """blood that soaks the crown of the head and runs down it, painted INTO the skin (unit ball): streaks = [(turn, lowest height -1..1, half width)]. Loose drops on a blank head read as eyes, 3D worms as stickers"""
    g = G.__new__(G); g.m, g.T = m, m.node_tree; g.b = g.T.nodes['Principled BSDF']; v = g.pos(); x, y, z = g.sep(v)[:3]; az = g.m_('ARCTAN2', y, x); n = g.noise(v, 3.2, 4, .6); f = g.noise(v, 11., 4, .7); M = g.ramp(g.add(z, g.mul(g.m_('SUBTRACT', n, .5), .55)), top, top + .02)
    for i, (a, lo, w) in enumerate(streaks):
        d = g.m_('ABSOLUTE', g.m_('SUBTRACT', az, g.add(a, g.mul(g.m_('SUBTRACT', g.noise(g.vec(0., float(i), z), 2.6, 3), .5), .55)))); k = g.mul(w, g.add(.55, g.mul(f, .9))); M = g.m_('MAXIMUM', M, g.mul(g.ramp(g.m_('SUBTRACT', d, k), .012, -.012), g.ramp(z, lo, lo + .10)))
    i = g.b.inputs['Base Color']; g.T.links.new(g.mix(M, i.links[0].from_socket, g.mix(f, (.10, .003, .004), (.42, .010, .010))), i); q = g.b.inputs['Roughness']; g.T.links.new(g.mix(M, q.links[0].from_socket, (.22,) * 3), q); return m

# ================= round 3 (2026-12-27): the war around him, churned mud, the sun on his edges, one wound =================
WET = {}   # where a head is bloody: no sun edge on top of it
def sunrim(m, sun, k=5., col=(1., .36, .07), wide=.42, right=.55):
    """a burning edge on everything that turns away from us towards the low sun. Painted into the material, because our ink outline covers the few centimetres a real lamp behind him would light"""
    g = G.__new__(G); g.m, g.T = m, m.node_tree; g.b = g.T.nodes['Principled BSDF']; q = g.n('NewGeometry'); lw = g.n('LayerWeight'); lw.inputs['Blend'].default_value = .5
    s = V(sun).normalized(); d = (V((s.x + right, 0, s.z + .35))).normalized(); dt = g.n('VectorMath', operation='DOT_PRODUCT'); g.T.links.new(q.outputs['Normal'], dt.inputs[0]); dt.inputs[1].default_value = d
    f = g.ramp(lw.outputs['Facing'], 1 - wide, .97); g.set('Emission Color', (*col, 1)); m['rim'] = 1; g.set('Emission Strength', g.mul(g.mul(f, g.ramp(dt.outputs['Value'], -.35, .75)), g.mul(k, g.m_('SUBTRACT', 1., WET[m.name])) if m.name in WET else k)); return m
def bolt(path, A, B, seed=1, col=(255, 214, 200), k=1.):
    """pre, BEFORE battleair: lightning in the sky behind everybody, from A to B (parts of the picture, 0-1), with side branches and the clouds lit round it"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.zf.npy'); z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); r = random.Random(seed); m = Image.new('L', (W, H), 0); D_ = ImageDraw.Draw(m)
    def run(a, b, w, deep):
        P = [a, b]; amp = math.hypot((b[0] - a[0]) * W, (b[1] - a[1]) * H) * .13
        for _ in range(6): P = [q for i in range(len(P) - 1) for q in (P[i], ((P[i][0] + P[i + 1][0]) / 2 + r.uniform(-amp, amp) / W, (P[i][1] + P[i + 1][1]) / 2 + r.uniform(-amp, amp) * .4 / H))] + [P[-1]]; amp *= .52
        for i in range(len(P) - 1): D_.line([(P[i][0] * W, P[i][1] * H), (P[i + 1][0] * W, P[i + 1][1] * H)], fill=int(255 * (1 - .55 * i / len(P)) * (1 if deep else .6)), width=max(1, round(w * W / 1080 * (1 - .6 * i / len(P)))))
        if deep:
            for q in (.22, .45, .66): o = P[int(len(P) * q)]; run(o, (o[0] + r.choice((-1, 1)) * r.uniform(.10, .22), o[1] + r.uniform(.08, .16)), w * .45, 0)
    run(A, B, 9, 1); g = np.asarray(m, np.float32) / 255; s_ = m.resize((W // 4, H // 4)); gl = sum(np.asarray(s_.filter(ImageFilter.GaussianBlur(W / 4 * q)).resize((W, H), Image.BICUBIC), np.float32) / 255 * v for q, v in ((.012, 1.1), (.06, 1.6), (.20, 2.4)))
    a = np.asarray(im, np.float32) / 255; sky = (z > 900)[..., None]; a = a + sky * ((g + gl * .55)[..., None] * k * np.array(col, np.float32) / 255); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)
def slash(path, C, r0, r1, a0, a1, col=(255, 250, 244), k=1., z=None):
    """pre, AFTER battleair: the light a blade leaves behind. A crescent round C (the shoulder) in the plane of the picture, from the angle a0 (thin, old) to a1 (wide, where the blade is now), degrees, 0 = to the right, 90 = up"""
    from PIL import Image, ImageDraw, ImageFilter
    from stick_stage import proj
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.new('L', (W, H), 0); D_ = ImageDraw.Draw(m); n = 60; P = lambda a, r: (lambda q: (q[0] * W, q[1] * H))(proj(V(C) + V((math.cos(a * math.pi / 180), 0, math.sin(a * math.pi / 180))) * r))
    for i in range(n): u, v = i / n, (i + 1) / n; f_ = lambda q: r1 - (r1 - r0) * q ** 1.6; A = lambda q: a0 + (a1 - a0) * q; e = math.copysign(.3, a1 - a0); D_.polygon([P(A(u), r1), P(A(v) + e, r1), P(A(v) + e, f_(v)), P(A(u), f_(u))], fill=int(255 * u ** 1.1))
    if z is not None: z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z).resize((W, H), Image.NEAREST)); m = Image.fromarray((np.asarray(m, np.float32) * (z > (V(C) - bpy.context.scene.camera.matrix_world.translation).length - .22)).astype(np.uint8))   # whoever stands nearer covers it
    b = np.asarray(im, np.float32) / 255; g = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 900)), np.float32) / 255; s_ = m.resize((W // 4, H // 4)); gl = sum(np.asarray(s_.filter(ImageFilter.GaussianBlur(W / 4 * q)).resize((W, H), Image.BICUBIC), np.float32) / 255 * v for q, v in ((.015, .5), (.06, .35)))
    c_ = np.array(col, np.float32) / 255; b = b * (1 - g[..., None] * .92 * k) + c_ * (g[..., None] * .92 * k); b = b + gl[..., None] * c_ * np.array((1., .75, .66), np.float32) * .55 * k; Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).save(path)
def mudlens(path, k, seed=3, edge=False):
    """pre, last: mud hits the lens. k 1 = black, going down the clods slide off and leave the picture free, 0 = clean. edge = only round the border, the middle stays free: a black picture in the first seconds reads as a glitch"""
    if k <= 0: return
    from PIL import Image, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size
    if k >= 1: m = Image.new('L', (W, H), 255)
    else: w, h = W // 3, H // 3; N = _noise(w, h, 0, seed, ((4, .34), (9, .30), (22, .22), (55, .14)), 1.4); N = np.roll(N, int(h * .10 * (1 - k)), 0); q = np.quantile(N, 1 - k); m = Image.fromarray((np.clip((N - q) * 16 + .5, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W / 400))
    if edge: y, x = np.mgrid[0:H, 0:W]; e = np.clip((np.maximum(abs(x / W - .5) * 2, abs(y / H - .5) * 2) - .62) / .22, 0, 1); m = Image.fromarray((np.asarray(m, np.float32) * e).astype(np.uint8))
    im.paste(Image.new('RGB', (W, H), (9, 6, 5)), (0, 0), m); im.save(path)
def whip(path, k):
    """pre, AFTER battleair: the camera whips up or down, everything smears by k of the picture's height. Drawn, no extra render"""
    from PIL import Image
    im = np.asarray(Image.open(path).convert('RGB'), np.float32); n = int(im.shape[0] * k)
    if n < 3: return
    q = np.pad(im, ((n // 2 + 1, n - n // 2), (0, 0), (0, 0)), 'edge'); c = np.cumsum(q, 0, dtype=np.float64); Image.fromarray(np.clip((c[n:n + im.shape[0]] - c[:im.shape[0]]) / n, 0, 255).astype(np.uint8)).save(path)
def halfarrow(me, name, front, L=.86):
    """one piece of an arrow that was cut in two, zero = its own middle"""
    import bmesh; b = bmesh.new(); b.from_mesh(me); z = L * .46; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=front, clear_inner=not front); m = z / 2 if front else (z + L) / 2; bmesh.ops.translate(b, verts=b.verts[:], vec=(0, 0, -m)); o = bpy.data.meshes.new(name); b.to_mesh(o); b.free(); [o.materials.append(q) for q in me.materials]; return o
def sparks(path, P, age, n=46, seed=2, life=.42, d=(-.5, .5)):
    """pre, AFTER battleair: steel on steel at the world point P, age = seconds since the blow. A white star for two frames, then hot threads that fall and cool"""
    if not 0 <= age < life: return
    from PIL import Image, ImageDraw, ImageFilter
    from stick_stage import proj
    im = Image.open(path).convert('RGB'); W, H = im.size; L = Image.new('RGB', (W, H)); D_ = ImageDraw.Draw(L); r = random.Random(seed); q = proj(V(P)); X, Y = q[0] * W, q[1] * H; f = 1 - age / life
    for i in range(n):
        a, v = r.gauss(math.atan2(d[1], d[0]), 1.25), W * r.uniform(.25, 1.5); at = lambda t: (X + math.cos(a) * v * (1 - math.exp(-5 * t)) / 5, Y - math.sin(a) * v * (1 - math.exp(-5 * t)) / 5 + W * .9 * t * t); g = f * r.uniform(.5, 1); D_.line([at(age), at(max(0, age - .045))], fill=(int(255 * min(1, g * 1.6)), int(215 * g), int(120 * g * g)), width=max(1, int(W / 270)))
    if age < .10:
        for a, l in ((.3, .26), (1.87, .20), (3.44, .24), (5.0, .17), (1.1, .10), (4.2, .11)): e = (X + math.cos(a) * l * W, Y - math.sin(a) * l * W); D_.polygon([(X - math.sin(a) * W * .012, Y - math.cos(a) * W * .012), e, (X + math.sin(a) * W * .012, Y + math.cos(a) * W * .012)], fill=(255, 236, 190))
    b = np.asarray(im, np.float32) + np.asarray(L, np.float32) + sum(np.asarray(L.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(W / 4 * k)).resize((W, H), Image.BICUBIC), np.float32) * v for k, v in ((.02, 1.1), (.07, 1.)))
    Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(path)
def streaks(path, A, col=(28, 26, 26)):
    """pre: arrows in flight drag their own blur behind them. A = [(tip, direction it comes from, length m, width px of 1080, alpha, blur px)]"""
    from PIL import Image, ImageDraw, ImageFilter
    from stick_stage import proj
    im = Image.open(path).convert('RGB'); W, H = im.size
    for p, d, l, w, al, bl in A:
        m = Image.new('L', (W, H), 0); D_ = ImageDraw.Draw(m); d = V(d).normalized(); n = 26
        for i in range(n):
            a, b = [proj(V(p) + d * l * q) for q in (i / n, (i + 1) / n)]; D_.line([(a[0] * W, a[1] * H), (b[0] * W, b[1] * H)], fill=int(255 * al * (1 - i / n) ** 1.3), width=max(1, round(w * W / 1080)))
        im.paste(Image.new('RGB', (W, H), col), (0, 0), m.filter(ImageFilter.GaussianBlur(bl * W / 1080)))
    im.save(path)
def ashen(k, lamps=(), dust=0., red=0., blue=0., edge=.16, cold=(.60, .74, .92), hot=(1., .36, .07)):
    """the sun goes behind the smoke. k 0 = burning sunset, 1 = cold and grey (anything between = the smoke closing). dust 1 = the sky is white with dust, for black figures. red 1 = a blood red sky, blue 1 = dusk with one strip of sun. edge = what is left of the painted sun edge. Changes the sky, every sunrim edge and the lamps given as (lamp, warm colour)"""
    m3 = lambda a, b: tuple(x + (y - x) * k for x, y in zip(a, b)); bpy.context.scene.world.node_tree.nodes['ASH'].outputs[0].default_value = k; bpy.context.scene.world.node_tree.nodes['DUST'].outputs[0].default_value = dust; bpy.context.scene.world.node_tree.nodes['RED'].outputs[0].default_value = red; bpy.context.scene.world.node_tree.nodes['BLUE'].outputs[0].default_value = blue
    for m in bpy.data.materials:
        if m.get('rim'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*(v * (1 - (1 - edge) * k) for v in m3(hot, cold)), 1)
    for l, c in lamps: l.data.color = m3(c, cold)
def headwound(m, a, z0, streams, size=.17):
    """ONE torn wound on the head (unit ball) and what runs out of it: streams = [(turn it drifts to, lowest height, half width)], all start in the wound"""
    g = G.__new__(G); g.m, g.T = m, m.node_tree; g.b = g.T.nodes['Principled BSDF']; v = g.pos(); x, y, z = g.sep(v)[:3]; az = g.m_('ARCTAN2', y, x); f = g.noise(v, 12., 4, .7); n = g.noise(v, 5., 4, .65); r = math.sqrt(1 - z0 * z0); c = (r * math.cos(a), r * math.sin(a), z0)
    dv = g.n('VectorMath', operation='DISTANCE'); g.T.links.new(v, dv.inputs[0]); dv.inputs[1].default_value = c; D_ = g.add(dv.outputs['Value'], g.mul(g.m_('SUBTRACT', n, .5), .42)); M = g.ramp(D_, size + .01, size - .01); core = g.ramp(D_, size * .62, size * .30)
    for i, (da, lo, w) in enumerate(streams):
        u = g.ramp(z, z0, lo); mid = g.add(g.add(a, g.mul(u, da)), g.mul(g.mul(g.m_('SUBTRACT', g.noise(g.vec(0., float(i) * 3, z), 3.4, 3), .5), .50), u)); d = g.mul(g.m_('ABSOLUTE', g.m_('SUBTRACT', az, mid)), g.m_('SQRT', g.m_('MAXIMUM', .02, g.m_('SUBTRACT', 1., g.mul(z, z))))); wd = g.mul(w, g.add(g.mul(g.m_('SUBTRACT', 1., u), .75), g.mul(f, .75))); M = g.m_('MAXIMUM', M, g.mul(g.ramp(g.m_('SUBTRACT', d, wd), .010, -.010), g.mul(g.m_('LESS_THAN', z, z0 + .04), g.ramp(z, lo, lo + .035))))
    i = g.b.inputs['Base Color']; red = g.mix(f, (.12, .003, .004), (.40, .008, .008)); red = g.mix(g.mul(core, .7), red, (.10, .003, .004)); g.T.links.new(g.mix(M, i.links[0].from_socket, red), i); q = g.b.inputs['Roughness']; g.T.links.new(g.mix(M, q.links[0].from_socket, (.16,) * 3), q); WET[m.name] = M; return m
def wreck(me, spikes=7, R=.150, h=.105, tall=.085, broken=(2,), bent=(4,), dent=.007, seed=4):
    """a crown that was hit and fell in the mud: ring out of round, one point snapped off, one bent"""
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ring = 4 * spikes * 8; cut = []
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x) % (2 * math.pi); s = a / (2 * math.pi) * spikes; i = int(round(s)) % spikes; o = s - round(s); z = v.co.z; k = max(0, (z - h * .55) / tall)
        if i in broken:
            if v.index < ring: v.co.z = min(z, h * .55 + tall * (.40 + .9 * o + .07 * (v.index // 2 % 2)))
            elif z > h * .55 + tall * .8: cut.append(v); continue
        if i in bent and k > 0: q = 1 - .22 * k * k; v.co.x *= q; v.co.y *= q; v.co.z -= .022 * k * k
        d = math.exp(-(((a - (broken[0] - .6) * 2 * math.pi / spikes) / .34) ** 2)); q = 1 - .10 * d + dent * math.sin(2 * a + seed) * 2 + dent * .5 * math.sin(9 * a); v.co.x *= q; v.co.y *= q
    bmesh.ops.delete(bm, geom=cut, context='VERTS'); bm.to_mesh(me); bm.free(); return me
class Tabard:
    """long battle skirt: loose cloth from the belt to the shins, in shreds at the bottom, pushed out by the legs"""
    def __init__(s, c, m, L=.62, n=96, k=26):
        s.n, s.k, s.L = n, k, L; me = bpy.data.meshes.new('tabard'); me.from_pydata([(0, 0, 0)] * ((n + 1) * (k + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); me.materials.append(m); me.shade_smooth(); s.o = obj(me, c, idx=fid()); md = s.o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .007; u, q = gridrest(s.o, 1.5, L, n, k); edgeattr(s.o, 1 - q)
    def put(s, J, yaw, wind=(0, 0, 0), t=0., sc=1., r0=.150, r1=.235):
        hip = J['hip']; ax = (J['neck'] - hip).normalized(); f = V((math.cos(yaw), math.sin(yaw), 0)); f = (f - ax * f.dot(ax)).normalized(); r = f.cross(ax); W = V(wind); co = []
        for j in range(s.k + 1):
            k = j / s.k; dn = ax.lerp(V((0, 0, 1)), min(1, k * 1.5)).normalized(); mid = hip + ax * .07 - dn * s.L * sc * k + W * k ** 1.6
            for i in range(s.n + 1): a = 2 * math.pi * i / s.n; fold = 1 + .16 * k * math.sin(a * 9 + 1.3 * math.sin(k * 3 + t)) + .07 * k * math.sin(a * 17 + 2); co += (mid + (f * math.cos(a) * (1 + .22 * k) + r * math.sin(a)) * (r0 + (r1 - r0) * k ** .8) * sc * fold + W.normalized() * .035 * k * math.sin(7 * k + a * 3 + 6 * t) if W.length > .01 else mid + (f * math.cos(a) + r * math.sin(a)) * (r0 + (r1 - r0) * k) * sc * fold)[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
def kneecop(m, trim):
    """steel cup over a knee with a fan at the side. Zero = the knee, +x forward"""
    P = [(*sweep([(-.030 + .115 * math.sin(b) , 0, 0, max(.004, .098 * math.cos(b))) for b in np.linspace(0, math.pi / 2, 9)], n=2, seg=22), 0), (*sweep([(-.028, .099 * math.cos(a), .099 * math.sin(a), .008) for a in np.arange(31) * 2 * math.pi / 30], side=(1, 0, 0), n=1, seg=6), 1)]; return join(P, 'kneecop', [m, trim])
def churn(c, m, Y=(-4., 17.), n=430, k=560, seed=6, amp=1.):
    """the ground after two armies crossed it: lumps, hoof pits with a pushed-up rim, ruts. A fan that gets wider with distance, lies on top of field()"""
    r = np.random.default_rng(seed); y = Y[0] + (Y[1] - Y[0]) * np.linspace(0, 1, k + 1) ** 1.35; u = np.linspace(-1, 1, n + 1); yy = np.repeat(y[:, None], n + 1, 1); xx = u[None] * (2.0 + .42 * (yy - Y[0])); h = np.zeros_like(xx); 
    for f, a in ((1.3, .030), (2.9, .024), (6.1, .017), (12.5, .010), (26., .005)):
        for _ in range(4): q, p = r.uniform(0, math.pi), r.uniform(0, 6.3, 2); s = f * r.uniform(.75, 1.3); h += a * .5 * np.sin(s * (xx * math.cos(q) + yy * math.sin(q)) * 2 + p[0] + 1.7 * np.sin(s * (yy * math.cos(q) - xx * math.sin(q)) + p[1]))
    for _ in range(430):
        b = Y[0] + (Y[1] - Y[0]) * r.random() ** 1.3; a = r.uniform(-1, 1) * (1.8 + .40 * (b - Y[0])); w = r.uniform(.07, .13); j0, j1 = np.searchsorted(y, [b - .35, b + .35]); X, Z = xx[j0:j1] - a, yy[j0:j1] - b; q = r.uniform(0, 3.1); e = np.sqrt((X * math.cos(q) + Z * math.sin(q)) ** 2 + ((Z * math.cos(q) - X * math.sin(q)) * .72) ** 2) / w; h[j0:j1] += -.062 * np.exp(-(e ** 4)) + .034 * np.exp(-((e - 1.35) / .28) ** 2)
    v = np.stack([xx, yy, np.maximum(h * amp, -.055) + .05 - .25 * np.maximum(0, np.abs(u)[None] - .96) * 4 + np.vectorize(rise)(yy, xx) * (yy > 13)], -1).reshape(-1, 3); i = np.arange(k * (n + 1)).reshape(k, n + 1)[:, :-1].ravel(); F = np.stack([i, i + 1, i + n + 2, i + n + 1], 1)
    me = bpy.data.meshes.new('churn'); me.from_pydata(v.tolist(), [], F.tolist()); me.materials.append(m); me.shade_smooth(); return obj(me, c, idx=1)
@cached
def wetmud(name, col=(.030, .019, .013)):
    """black, wet, torn earth: dull on the lumps, water only at the bottom of the pits. Never a wide glossy sheet, that is a beach"""
    g = G(name, col, .85, .2); v = g.pos(True); z = g.sep(v)[2]; a, b = g.noise(v, 5., 6, .66, .4), g.noise(v, 34., 4, .7); w = g.ramp(g.add(z, g.mul(g.m_('SUBTRACT', a, .5), .03)), .010, .002); k = g.mix(g.ramp(a, .32, .70), mul(col, .40), mul(col, 1.9)); k = g.mix(g.ramp(g.noise(v, .9, 3), .55, .72), k, (.045, .008, .006)); g.set('Base Color', g.mix(w, k, mul(col, .3))); g.set('Roughness', g.mix(w, g.mix(b, (.55,) * 3, (.95,) * 3), (.06,) * 3)); g.set('Specular IOR Level', g.mix(w, (.10,) * 3, (.5,) * 3)); g.bump(g.mul(g.add(g.mul(a, 1.), g.mul(b, .45)), g.m_('SUBTRACT', 1., w)), .8, .025); return g.m
def warrior(kind='swing', foe=False, seed=1, run=None):
    """a fighting man as ONE mesh, looking along +x, 1.75 m: 0 skin, 1 cloth, 2 steel, 3 wood. Linked copies fill a battle for nothing. kind: swing, lunge, guard, hit, run, dead. run = a moment (radians) of a sprint, for the legs of kind run: build ten, swap them, and a whole crowd really runs"""
    r = random.Random(seed); K_ = dict(   # hip, neck, head, knee/foot near and far, elbow/hand near and far, weapon direction, shield?
        swing=((0, .86), (.12, 1.36), (.20, 1.62), ((.26, .50), (.34, .05)), ((-.20, .46), (-.52, .05)), ((-.02, 1.66), (-.24, 1.92)), ((.36, 1.20), (.50, 1.42)), (-.75, .66), 1),
        lunge=((.05, .74), (.34, 1.18), (.46, 1.42), ((.44, .52), (.48, .05)), ((-.28, .42), (-.72, .05)), ((.30, .92), (.62, 1.02)), ((.60, 1.08), (.92, 1.08)), (1., .10), 0),
        guard=((-.06, .78), (-.12, 1.28), (-.10, 1.55), ((.22, .52), (.20, .05)), ((-.30, .44), (-.52, .05)), ((-.36, 1.10), (-.50, .86)), ((.20, 1.22), (.34, 1.50)), (-.5, -.8), 1),
        hit=((0, .82), (-.30, 1.24), (-.46, 1.46), ((.30, .56), (.52, .10)), ((-.02, .42), (-.36, .05)), ((-.52, 1.50), (-.70, 1.80)), ((-.02, 1.40), (.26, 1.62)), (-.3, .9), 0),
        bow=((-.02, .84), (-.04, 1.36), (.02, 1.62), ((.22, .50), (.26, .05)), ((-.22, .46), (-.38, .05)), ((.30, 1.32), (.58, 1.36)), ((-.36, 1.38), (-.06, 1.42)), (0., 1.), 0),
        kneel=((-.02, .50), (.10, .98), (.26, 1.17), ((.42, .52), (.40, .05)), ((.02, .07), (-.42, .07)), ((.30, .78), (.50, .74)), ((.30, .74), (.50, .66)), (.03, -1.), 0),
        stand=((0, .88), (.02, 1.40), (.06, 1.66), ((.07, .47), (.05, .05)), ((-.04, .47), (-.09, .05)), ((.20, 1.12), (.36, 1.06)), ((.20, 1.10), (.36, 1.00)), (.03, -1.), 0),   # on his feet, both hands on the sword that hangs before him. Same parts as vow, so one mesh can be turned into the other
        vow=((-.04, .46), (.24, .86), (.46, .90), ((.40, .50), (.38, .05)), ((.02, .07), (-.46, .07)), ((.44, .62), (.60, .66)), ((.44, .60), (.60, .60)), (.03, -1.), 0),   # one knee, head bowed low over the planted sword
        run=((0, .86), (.22, 1.34), (.34, 1.58), ((.34, .64), (.18, .28)), ((-.20, .50), (-.58, .30)), ((.10, 1.62), (.34, 1.84)), ((.30, 1.02), (.56, 1.14)), (.45, .9), 1))
    hip, nk, hd, L1, L2, A1, A2, wd, sh = K_['hit' if kind == 'dead' else kind]; P3 = lambda p, y: (p[0], y, p[1]); T = lambda pts, rad, sg=8: (*sweep([(*p, q) for p, q in zip(pts, rad)], n=3, seg=sg), 0); O = []
    if run is not None:
        def leg(a): th = math.radians(14 + 50 * math.sin(a)); sa = th - math.radians(16 + 74 * max(0, math.cos(a)) ** 1.2 + 14 * max(0, -math.sin(a))); k_ = (hip[0] + .41 * math.sin(th), hip[1] - .41 * math.cos(th)); return k_, (k_[0] + .42 * math.sin(sa), max(.05, k_[1] - .42 * math.cos(sa)))
        L1, L2 = leg(run), leg(run + math.pi)
    for (k_, f_), y in ((L1, .10), (L2, -.10)): O.append(T([P3(hip, y * .6), P3(k_, y), P3(f_, y)], (.075, .062, .052))); O.append((*sweep([(f_[0] - .06, y, f_[1], .055), (f_[0] + .05, y, f_[1], .062), (f_[0] + .15, y, f_[1] - .01, .045)], n=2, seg=8), 3))
    d = V(P3(nk, 0)) - V(P3(hip, 0)); q = V(P3(hip, 0)) - d.normalized() * .30; O.append((*sweep([(*q, .235), (*(V(P3(hip, 0)) + d * .05), .150), (*(V(P3(hip, 0)) + d * .62), .165), (*(V(P3(nk, 0)) - d * .04), .11), (*P3(nk, 0), .06)], n=3, seg=12), 1)); H = V(P3(hd, 0)); O.append((*sweep([(H.x, 0, H.z - .15 * math.cos(b), max(.004, .15 * math.sin(b))) for b in np.arange(9) * math.pi / 8], n=1, seg=14), 0)); u = (H - V(P3(nk, 0))).normalized()
    O.append((*sweep([(*(H + u * (.02 + .15 * math.sin(b) * (1.9 if foe and b > 1.4 else 1.1))), max(.004, .166 * math.cos(b))) for b in np.linspace(0, math.pi / 2, 7)], n=1, seg=14), 2))
    S_ = lambda y: tuple(V(P3(nk, y)) - u * .09)
    for (e, h), y in ((A1, .20), (A2, -.20)): O.append(T([S_(y), P3(e, y * 1.25), P3(h, y)], (.058, .052, .048))); O.append((*sweep([(h[0], y, h[1] - .062 * math.cos(b), max(.003, .066 * math.sin(b))) for b in np.arange(7) * math.pi / 6], n=1, seg=10), 0))
    h = V(P3(A1[1], .20)); w = V((wd[0], 0, wd[1])).normalized()
    if kind in ('stand', 'vow'): O.append((*sweep([(*P3(nk, 0), .055), (*H, .055)], n=1, seg=8), 0))      # they are seen from near: without a neck the head floats
    if kind == 'lunge': O.append((*sweep([(*(h - w * .8), .018), (*(h + w * 1.35), .018)], n=1, seg=6), 3)); O.append((*sweep([(*(h + w * 1.33), .045), (*(h + w * 1.62), .003)], n=1, seg=6), 2))
    elif kind == 'bow': b = [(h.x - .30 * (1 - math.cos(a * 1.15)) , h.y, h.z + .78 * math.sin(a)) for a in np.linspace(-1.3, 1.3, 13)]; O.append((*sweep([(*q_, .020) for q_ in b], n=1, seg=6), 3)); O.append((*sweep([(*b[0], .006), (-.06, h.y, 1.42, .006), (*b[-1], .006)], n=1, seg=5), 3))
    elif kind != 'dead': O.append((*sweep([(*(h - w * .1), .02), (*(h + w * .08), .036), (*(h + w * .72), .028), (*(h + w * .86), .003)], n=1, seg=6, flat=.35), 2)); O.append((*sweep([(*(h + w * .09 + V((w.z, 0, -w.x)) * .11), .020), (*(h + w * .09 - V((w.z, 0, -w.x)) * .11), .020)], n=1, seg=6), 3))
    if sh: x, z = A2[1]; O.append((*sweep([(x + .02, -.22, z, .02), (x + .05, -.22, z, .30), (x + .08, -.22, z, .28), (x + .13, -.22, z, .03)], side=(0, 1, 0), n=1, seg=18), 1 if not foe else 2))
    if foe and r.random() < .6: O.append(cape((nk[0] + .04, 0, nk[1] + .02), .36, .85, .55, seed, mi=1))
    return O
def mound(c, m, x, y, h=.9, r=2.6, seed=1):
    """trampled rise that lifts a fight above the shoulders of the man in front, so it reads as a silhouette"""
    q = np.random.default_rng(seed); n = 48; a = np.linspace(-1, 1, n + 1); X, Y = np.meshgrid(a * r, a * r); d = np.clip(np.hypot(X, Y) / r, 0, 1); Z = h * (1 - np.clip((d - .35) / .65, 0, 1) ** 2 * (3 - 2 * np.clip((d - .35) / .65, 0, 1))) - .12 * d
    for f in (2.3, 5.1, 9.7): p = q.uniform(0, 6, 3); Z += .10 / f * np.sin(X * f + p[0] + np.sin(Y * f + p[2])) * np.sin(Y * f + p[1])
    i = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :-1].ravel(); me = bpy.data.meshes.new('mound'); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + n + 2, i + n + 1], 1).tolist()); me.materials.append(m); me.shade_smooth(); return obj(me, c, (x, y, rise(y, x)), idx=1)
def wornflag(im, seed=3, mud=.75):
    """a flag that was carried through a battle: faded, sooty and muddy towards the loose end, a frayed lower edge, blood of whoever held it"""
    from PIL import Image
    W, H = im.size; a = np.asarray(im.convert('RGBA'), np.float32) / 255; A = _noise(W, H, 0, seed, ((4, .4), (9, .3), (22, .2), (60, .1)), .8); B = _noise(W, H, 0, seed + 1, ((6, .3), (17, .3), (43, .25), (120, .15)), .8); yy, xx = np.mgrid[0:H, 0:W]; x, y = xx / W, yy / H; st = lambda v, p, q: np.clip((v - p) / (q - p), 0, 1)
    c = a[..., :3] * (.55 + .75 * A[..., None]); m = (st(A + .30 * x + .22 * y, .62, .85) * mud)[..., None]; c = c * (1 - m) + np.array((.17, .11, .075), np.float32) * (.6 + .8 * B[..., None]) * m; b = st(B + .55 * np.exp(-(((x - .16) / .15) ** 2 + ((y - .82) / .22) ** 2)), .86, .90)[..., None]; c = c * (1 - b) + np.array((.33, .02, .02), np.float32) * b
    f = _noise(W, H, 0, seed + 2, ((14, .5), (40, .3), (110, .2)), .05).mean(0); cut = 1 - .015 - .11 * st(f, .45, .9) ** 1.5; al = a[..., 3] * (y < cut[None]); e = st(y, cut[None] - .035, cut[None])[..., None]; c = c * (1 - .8 * e)
    return Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255).astype(np.uint8), 'RGBA')
