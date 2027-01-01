"""helpers for film.py: BOSS vs LEADER in motion. Seconds = the reel, 0 = 90.1 s of the song, the drop is 13.0.
python3 film.py --times 1.0,2.5 --rs 1 --spp 4 --out DIR [--size 540x960]      -> DIR/f00030.png ... (without words, words.py lays them on)
Every shot is a builder: it makes its own place and gives upd(t) -> dict(cam, roll, shake, flash, rain, after=[fn(path)])"""
import sets, types, sys, os, math, random
from sets import *
from hall import s_hall
import realmove as RM, numpy as np, hitfx as H
BT = 8.585 / 16; DROP = 13.0; B = lambda k: DROP + k * BT      # beat k counted from the drop
UP, DN = PI / 2, -PI / 2; G3 = (1., .70, .36)
class Cycle:
    """a recorded walk or run that goes on for ever: one full stride is repeated, the seam is blended"""
    def __init__(s, name, a, b, T, soft=1.3, **k): s.m = RM.Move(name, soft=soft, **k); s.a, s.b, s.T = a, b, T; s.k = (b - a) / T; h = lambda u: s.m.at(u, (0, 0), 0)[0]['hip']; s.D = float(h(b)[0] - h(a)[0]); s.o = h(a)
    def at(s, t, P0, yaw):
        """t seconds after the start; the hips start at P0"""
        n = math.floor(t / s.T); u = t / s.T - n; J = s.m.at(s.a + u * s.T * s.k, (0, 0), 0)[0]; w = max(0., (u - .72) / .28); w = w * w * (3 - 2 * w)
        if w > 0: Q = s.m.at(s.a - (1 - u) * s.T * s.k, (0, 0), 0)[0]; J = {q: J[q] * (1 - w) + (Q[q] + np.array([s.D, 0, 0])) * w for q in J}
        c, z = math.cos(yaw), math.sin(yaw); R = np.array([[c, -z, 0], [z, c, 0], [0, 0, 1]]); O = np.array([s.o[0] - n * s.D, s.o[1], 0]); return {q: R @ (v - O) + np.array([P0[0], P0[1], 0]) for q, v in J.items()}
    speed = property(lambda s: s.D / s.T)
WALK = lambda: Cycle('walk', .2, 1.2, 2 * BT); RUN = lambda: Cycle('run', .33, 1.08, 1.10 * BT)
R_ = lambda yaw: ('n', 'f') if math.cos(yaw) >= -1e-9 else ('f', 'n')      # (right, left) in the kit's near / far
def lr(J, yaw): r, l = R_(yaw); m = {r: 'r', l: 'l'}; return {(k if len(k) > 2 else m[k[0]] + k[1]): np.array(v) for k, v in J.items() if k in ('hip', 'neck', 'head') or k[1] in 'pkfteshs' and len(k) == 2 and k[1] != 'b'}
def shift(J, d): d = np.array(d, float); return {k: v + d for k, v in J.items()}
class Hero:
    """the leader: a pose of the kit or recorded joints, the sword always in his right hand, the shield on his left arm"""
    def __init__(s, N, shield=True): s.N, s.ld = N, N.ld; s.sh = obj(shieldmesh(N.w.shcl, N.w.trim, N.w.helm, .47), N.c, idx=fid()) if shield else None; s.stk = []
    def put(s, t, yaw, xy=(0, 0), p=None, J=None, rh=None, lh=None, sword=None, shield=None, wind=(0, 0, 0), z=0., head=0., L=1.36, view=(0, 1, 0), k=1.):
        r, l = R_(yaw)
        if J is None: J = lr(s.ld.f.pose(p, xy, yaw, breath=.5), yaw)
        J = shift(J, (0, 0, z))
        for side, q in (('r', rh), ('l', lh)):
            if q is not None: J = RM.arm(J, side, q, k, 1.10)
        s.J = s.ld.put({}, None, yaw, wind, t, joints=RM.fig(J, yaw, 1.10), sword=sword, hand=r, head=head, L=L, view=view) if 0 else s._go(J, t, yaw, wind, sword, r, head, L, view)
        if s.sh:
            s.sh.hide_render = shield is None
            if shield is not None: n = V(shield).normalized(); s.sh.matrix_world = Matrix.Translation(s.J[l + 'h'] + n * .08) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return s.J
    def _go(s, J, t, yaw, wind, sword, r, head, L, view): return s.ld.put(P(), (0, 0), yaw, wind, t, joints=RM.fig(J, yaw, 1.10), sword=sword, hand=r, head=head, L=L, view=view)
def scaled(J, k):      # a recorded body of height 1 -> a smaller or bigger man, feet stay on the floor
    return {q: np.array([v[0], v[1], v[2]]) * 1. if 0 else v for q, v in J.items()}
class Boy:
    """the youngest: small, helmet far too big"""
    def __init__(s, N): s.N = N; s.s = Soldier(N.c, N.w, 'boy', sc=.80, spear=False, shield=False, seed=9, mail=False); s.sh = obj(shieldmesh(N.w.shcl, N.w.trim, N.w.helm, .36), N.c, idx=fid()); s.sp = obj(join([(*sweep([(0, 0, -.95, .022), (0, 0, 1.05, .020)], n=1, seg=8), 0), (*sweep([(0, 0, 1.03, .022), (0, 0, 1.13, .046), (0, 0, 1.38, .003)], n=1, seg=8, flat=.35), 1)], 'bsp', [N.w.woodm, N.w.helm]), N.c, idx=fid())
    def put(s, t, yaw, xy, p, rh=None, lh=None, z=0., head=0., shield=None, spear=None, wind=(.15, .1, .05), tilt=0., drop=0.):
        r, l = R_(yaw); q = {r + 'h': rh, l + 'h': lh}; J = s.s.put(p, xy, yaw, wind, t, nh=q['nh'], fh=q['fh'], head=head) if not z else s.s.put(p, xy, yaw, wind, t, nh=q['nh'], fh=q['fh'], head=head, rz=s._rz(p, xy, yaw) + z)
        M = s.s.h.matrix_world; s.s.h.matrix_world = M @ Matrix.Translation((0, 0, -.03 - drop)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Scale(1.22, 4); s.sh.hide_render = shield is None; s.sp.hide_render = spear is None
        if shield is not None: n = V(shield).normalized(); s.sh.matrix_world = Matrix.Translation(J[l + 'h'] + n * .07) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if spear is not None: s.sp.matrix_world = Matrix.Translation(J[r + 'h']) @ V(spear).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return J
    def _rz(s, p, xy, yaw): return s.s.f.pose(p, xy, yaw, breath=0)['hip'].z
hitk = lambda t, ks, a=.05, d=9, f=17: sum(a * k * math.exp(-(t - h) * d) * math.cos((t - h) * f * 6.28) for h, k in ks if 0 <= t - h < .7)
STAND = P(lean=3, nk=-4, nth=9, nkn=5, fth=-9, fkn=4, nsh=8, nel=14, fsh=-8, fel=12)
def flashp(k):
    def f(p):
        from PIL import Image
        im = np.asarray(Image.open(p).convert('RGB'), np.float32); Image.fromarray(np.clip(im + (np.array((225, 235, 255), np.float32) - im) * k, 0, 255).astype(np.uint8)).save(p)
    return f
def mobskin(N):
    if not hasattr(N, 'msk'): N.msk = battered('mobskin', (.52, .49, .46), 'skin', dirt=1., blood=.15); sunrim(N.msk, N.SUN, 7., G3, .42)
    return N.msk
def mobblue(N):
    if not hasattr(N, 'mbl'): N.mbl = battered('mobtun', (.040, .085, .33), 'cloth', True, (.8, .8, .4), dirt=.55, blood=.25); sunrim(N.mbl, N.SUN, 4., G3, .42)
    return N.mbl
def mobmesh(N, n=10): return [join(warrior('run', False, 3 + i % 4, run=2 * PI * i / n), 'rm%d' % i, [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]) for i in range(n)]
