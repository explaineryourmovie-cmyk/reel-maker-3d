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
def horse(pose='stand', seg=12, rear=0.):
    """parts of a horse, material 0. pose: stand, step, stamp. rear = degrees it goes up on its hind legs"""
    y = .17; P = [sweep([(-.86, 0, 1.30, .10), (-.74, 0, 1.36, .27), (-.45, 0, 1.36, .335), (-.05, 0, 1.27, .325), (.35, 0, 1.27, .345), (.62, 0, 1.33, .30), (.80, 0, 1.40, .15)], seg=seg + 4, flat=.86),
        sweep([(.44, 0, 1.40, .28), (.72, 0, 1.68, .225), (.93, 0, 1.97, .165), (1.03, 0, 2.18, .125), (1.06, 0, 2.27, .06)], seg=seg, flat=.62),
        sweep([(.96, 0, 2.21, .085), (1.08, 0, 2.17, .135), (1.24, 0, 2.02, .118), (1.40, 0, 1.84, .080), (1.50, 0, 1.72, .078), (1.55, 0, 1.655, .045)], seg=seg, flat=.66)]
    P += [sweep([(1.02, q * .065, 2.25, .045), (1.035, q * .078, 2.36, .036), (1.06, q * .08, 2.46, .004)], seg=8, n=3) for q in (-1, 1)]
    P += [sweep([(1.08, 0, 2.31, .05), (.94, 0, 2.27, .10), (.76, 0, 2.02, .12), (.58, 0, 1.76, .10), (.42, 0, 1.62, .03)], seg=8, flat=.3)]   # mane
    P += [sweep([(-.84, 0, 1.52, .05), (-1.02, 0, 1.42, .085), (-1.14, .02, 1.05, .11), (-1.12, .03, .66, .085), (-1.18, .03, .40, .01)], seg=8, flat=.7)]
    F = dict(stand=[(.50, 1.22, .155), (.53, .92, .105), (.53, .70, .078), (.54, .44, .05), (.55, .20, .056), (.60, .08, .062), (.63, 0, .082)], step=[(.50, 1.22, .155), (.72, .98, .10), (.92, .86, .078), (.84, .62, .05), (.74, .46, .056), (.72, .36, .06), (.69, .28, .076)], stamp=[(.50, 1.22, .155), (.66, .95, .10), (.78, .74, .078), (.76, .48, .05), (.72, .26, .056), (.76, .15, .06), (.79, .07, .078)])
    H = [(-.58, 1.24, .235), (-.47, .94, .155), (-.62, .68, .082), (-.66, .58, .07), (-.62, .34, .05), (-.60, .18, .058), (-.55, .08, .062), (-.52, 0, .082)]; H2 = [(x + (.16 if z < .9 else .05), z, r) for x, z, r in H]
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
def helmet(c, m, idx, k=1., nose=True):
    """open steel cap with a rim; k > 1 = far too big. Zero = middle of the head"""
    R = .168; P = [sweep([(0, 0, .01, R), (0, 0, .06, R * .97), (0, 0, .11, R * .82), (0, 0, .155, R * .52), (0, 0, .178, .02)], seg=28, n=5), sweep([(R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), .012, .014) for a in np.arange(37) * 2 * math.pi / 36], side=(0, 0, 1), n=1, seg=8)]
    P.append(sweep([(R * math.cos(b) * 1.01, 0, .01 + .172 * math.sin(b), .012) for b in np.arange(13) * math.pi / 12], n=1, seg=8))
    o = obj(join([(v, f, 0) for v, f in P], 'helmet', [m]), c, idx=idx); return o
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
    for x in (-.5, 0, .5): d.ellipse((cx + x * w - .1 * w, cy + .2 * w, cx + x * w + .1 * w, cy + .4 * w), fill=blue)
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
    k = g.mix(a, mul(col, .45), mul(col, 1.75)); k = g.mix(g.mul(g.ramp(b, .52, .68), .5), k, mul(col, 2.3)); g.set('Base Color', g.mix(p, k, mul(col, .35))); g.set('Roughness', g.mix(p, (.72,) * 3, (.05,) * 3)); h = g.add(g.mul(g.add(g.mul(a, 1.), g.mul(b, .35)), g.m_('SUBTRACT', 1., p)), g.mul(q, .28)); g.bump(h, .85, .05); return g.m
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
