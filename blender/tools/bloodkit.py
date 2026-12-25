"""Blood that is really there (person, 24 Dec: 'the blood particles should feel like they are there').
Blood3D = small wet drops as real geometry: thrown along the punch, stretched by their speed, pulled down by gravity, lit and shadowed
          by the lamps of the scene, and every drop that reaches the floor leaves a flat stain that stays.
Cut     = a split brow and a thin line that runs down the face with the head.
Time is given by the reel (clock = seconds that already contain the slow motion), so drops hang in the air when the fight slows down.
Keep it to drops and one thin line: Instagram hides gore."""
import math, random
import numpy as np
import bpy
from mathutils import Vector as V, Matrix
from lightkit import *
from rich import *
from stickfig import Limb
G9 = 9.81
def _ico(sub=2):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); v = np.array([q.co[:] for q in b.verts]); f = [[q.index for q in p.verts] for p in b.faces]; b.free(); return v, f
class Blood3D:
    def __init__(s, c, mat, floor, box, dark=None):
        """floor = height, box = (x0, x1, y0, y1) of the canvas: outside it a drop falls away and leaves nothing"""
        s.c, s.m, s.dk, s.fl, s.box, s.P = c, mat, dark or mat, floor, box, []
    def burst(s, t0, pos, d, n, speed, seed=1, spread=.55, big=.020):
        """n drops from pos along d. A few fat ones, many fine ones; the fine ones are faster"""
        rn = random.Random(seed); d = V(d).normalized()
        for i in range(n):
            f = rn.random() ** 2.6; r = .0050 + (big - .0050) * f; v = (d + V((rn.gauss(0, spread), rn.gauss(0, spread), rn.gauss(0, spread * .8)))) * speed * rn.uniform(.25, 1.15) * (1 - .35 * f)
            s.P.append((t0 + rn.uniform(0, .02), *(V(pos) + V([rn.uniform(-.035, .035) for _ in range(3)])), *v, r))
    def drip(s, t0, pos, r=.0085): s.P.append((t0, *pos, 0, 0, -.12, r))
    def done(s):
        A = s.A = np.array(s.P, np.float64); s.n = len(A); h = np.maximum(.001, A[:, 3] - s.fl); vz = A[:, 6]; s.T = (vz + np.sqrt(vz * vz + 2 * G9 * h)) / G9; L = A[:, 1:3] + A[:, 4:6] * s.T[:, None]; x0, x1, y0, y1 = s.box
        s.L = L; s.ok = (L[:, 0] > x0) & (L[:, 0] < x1) & (L[:, 1] > y0) & (L[:, 1] < y1); s.v, f = _ico(2); k = len(s.v); s.o = []
        for nm, m in (('bl_air', s.m), ('bl_floor', s.dk)):
            me = bpy.data.meshes.new(nm); me.from_pydata([(0, 0, -40)] * (k * s.n), [], [[q + k * i for q in p] for i in range(s.n) for p in f]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(nm, me); o.pass_index = 999; s.c.objects.link(o); s.o.append(o)
        return s
    def __call__(s, t):
        A = s.A; a = t - A[:, 0]; k = len(s.v); r = A[:, 7]; far = np.array((0, 0, -40.))
        p = A[:, 1:4] + A[:, 4:7] * a[:, None]; p[:, 2] -= .5 * G9 * a * a; v = A[:, 4:7].copy(); v[:, 2] -= G9 * a; sp = np.linalg.norm(v, axis=1); u = v / np.maximum(sp, 1e-6)[:, None]
        on = (a >= 0) & ((a < s.T) | ~s.ok) & (p[:, 2] > s.fl - 1.5); st = 1 + np.minimum(2.6, sp * .55); al = s.v @ u.T   # verts x drops
        W = (s.v[:, None, :] * r[None, :, None] / np.sqrt(st)[None, :, None]) + al[:, :, None] * u[None] * (r * (st - 1 / np.sqrt(st)))[None, :, None]; W = W + p[None]; W[:, ~on] = far; s.o[0].data.vertices.foreach_set('co', W.transpose(1, 0, 2).astype(np.float32).ravel()); s.o[0].data.update()
        b = a - s.T; g = np.clip(b / .05, 0, 1) ** .5 * 1.9 * r; hv = A[:, 4:6]; hs = np.linalg.norm(hv, axis=1); hu = np.where(hs[:, None] > .05, hv / np.maximum(hs, 1e-6)[:, None], np.array((1., 0.))); el = 1 + np.minimum(1.6, hs * .5)   # long stains where it came in flat
        X = s.v[:, 0][:, None] * g * el; Y = s.v[:, 1][:, None] * g; Q = np.stack([X * hu[:, 0] - Y * hu[:, 1] + s.L[:, 0], X * hu[:, 1] + Y * hu[:, 0] + s.L[:, 1], s.v[:, 2][:, None] * .0018 + s.fl + .004 + 0 * X], -1); Q[:, ~((b > 0) & s.ok)] = far; s.o[1].data.vertices.foreach_set('co', Q.transpose(1, 0, 2).astype(np.float32).ravel()); s.o[1].data.update()
class Cut:
    """call(head, neck, yaw, seconds since it opened): a split brow, one line down the cheek, a drop at its end"""
    def __init__(s, c, mat, R=.1530, w=.0058, a=.66):
        s.R, s.w, s.a = R, w, a; s.l = [Limb(6, mat, c, 999) for _ in range(2)]; s.b = []
        for _ in range(5): o = bpy.data.objects.new('cutb', bpy.data.meshes.new('cutb')); v, f = _ico(2); o.data.from_pydata([tuple(q) for q in v], [], f); o.data.polygons.foreach_set('use_smooth', [True] * len(f)); o.data.materials.append(mat); o.pass_index = 999; c.objects.link(o); s.b.append(o)
    def __call__(s, hd, nk, yaw, t):
        U = (V(hd) - V(nk)).normalized(); F = V((math.cos(yaw), math.sin(yaw), 0)); F = (F - U * F.dot(U)).normalized(); S_ = U.cross(F)
        def on(a, e, k=1.): return V(hd) + (F * math.cos(a) * math.cos(e) + S_ * math.sin(a) * math.cos(e) + U * math.sin(e)) * s.R * k
        far = V((0, 0, -30)); br = lambda u: on(s.a + .10 * math.sin(u * 5) + .12 * u, .48 - 1.25 * u); g = (min(1., max(0., t / 1.1)),)
        for L, a0, a1, w in ((s.l[0], 0., min(g[0], .45), s.w), (s.l[1], .43, g[0], s.w * .72)): L.put([br(a0 + (a1 - a0) * i / 5) if a1 - a0 > .02 else far + V((0, 0, .01 * i)) for i in range(6)], w)   # sunk into the skin: a flat wet film, thinner lower down, never a pipe
        Fa = (br(0) - V(hd)).normalized(); Sa = U.cross(Fa).normalized(); Ua = Fa.cross(Sa); rot = Matrix((Fa, Sa, Ua)).transposed() @ Matrix.Rotation(.35, 3, 'X')   # lies flat on the skin
        sm_ = [(br(0), (.0040, .020, .0050)), (br(g[0]), (.0070, .0056, .0088)), (on(s.a - .10, .455), (.0036, .0075, .0036)), (on(s.a + .15, .42), (.0036, .0060, .0050)), (on(s.a + .02, .385), (.0040, .0105, .0085))]
        for o, (p, z) in zip(s.b, sm_): o.matrix_world = Matrix.Translation(p if t > 0 else far) @ (rot @ Matrix.Diagonal(z)).to_4x4()
