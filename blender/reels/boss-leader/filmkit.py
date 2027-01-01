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
    speed = property(lambda s: s.D / s.T * s.amp)
    amp = 1.
def sprint(s, amp=1.38, lift=1.45, bob=1.7):
    """turns a recorded run into a hard sprint: longer strides (the standing foot still does not slide), higher knees, more bounce"""
    at0 = s.at; s.amp = amp; U = np.linspace(0, s.T, 24, endpoint=False); hz = float(np.mean([at0(u, (0, 0), 0)['hip'][2] for u in U])); fl = {q: min(float(at0(u, (0, 0), 0)[q][2]) for u in U) for q in ('lf', 'rf', 'lt', 'rt')}
    def at(t, P0, yaw):
        J = at0(t, (0, 0), 0); hip = np.array(J['hip'], float); adv = hip[0]; d = (hip[2] - hz) * (bob - 1) - .035; O = {}
        for q, v in J.items():
            v = np.array(v, float)
            if q in fl: O[q] = np.array([adv * amp + (v[0] - adv) * amp, (1 if q[0] == 'l' else -1) * (.115 if q[1] == 'f' else .14) + .25 * v[1], fl[q] + (v[2] - fl[q]) * lift])
            else: O[q] = np.array([adv * amp + v[0] - adv, v[1], v[2] + d])
        for l in 'lr':
            p, k_, f = J[l + 'p'], J[l + 'k'], J[l + 'f']; a, b = np.linalg.norm(k_ - p), np.linalg.norm(f - k_); P, F = O[l + 'p'], O[l + 'f']; w = F - P; L = np.linalg.norm(w); m = (a + b) * .995
            if L > m: F2 = P + w * m / L; O[l + 't'] = O[l + 't'] + F2 - F; F = O[l + 'f'] = F2; w = F - P; L = m
            u = w / L; x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0., a * a - x * x)); n = np.array([1., 0, .15]); n = n - u * (n @ u); n /= np.linalg.norm(n); O[l + 'k'] = P + u * x + n * h; O[l + 'k'][1] = (1 if l == 'l' else -1) * .13 + .25 * O[l + 'k'][1]
        for q in J:
            if len(q) == 2 and q[1] == 'b' and q[0] in 'lr' : pass
        c, z = math.cos(yaw), math.sin(yaw); R = np.array([[c, -z, 0], [z, c, 0], [0, 0, 1]]); return {q: R @ v + np.array([P0[0], P0[1], 0]) for q, v in O.items()}
    s.at = at; return s
def splashes(R, t, t0, P0, yaw, v=1., every=.5, k=1.):
    """mud that jumps up under every step"""
    a = []; n = int(math.floor((t - t0) / (BT * every)))
    for i in range(max(0, n - 2), n + 1):
        tk = t0 + i * BT * every; age = t - tk
        if 0 <= age < .42: h = R.at((tk - t0) * v, P0, yaw)['hip']; a.append(lambda p, h=h, age=age, i=i: H.drops(p, V((h[0] + .25 * math.cos(yaw), h[1] + .25 * math.sin(yaw), .05)), age, .9 * k, (-.5 * math.cos(yaw), -.5 * math.sin(yaw), 1.2), (46, 38, 32), .45, 5 + i))
    return a
WALK = lambda: Cycle('walk', .2, 1.2, 2 * BT); RUN = lambda: sprint(Cycle('run', .33, 1.08, BT))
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
def heavy(J, yaw, cx, t=0., wide=.155, lean=9., drop=.035, roll=3.5, head=6.):
    """a man of weight, not a model: feet and knees apart on their own two tracks (never in front of each other), hips that don't sway, shoulders that lean into every step, a small drop when the foot takes the load. cx = the middle line of his way (sideways)"""
    f = np.array([math.cos(yaw), math.sin(yaw), 0]); l = np.array([-f[1], f[0], 0]); J = {q: np.array(v, float) for q, v in J.items()}; c0 = float(np.array([cx[0], cx[1], 0]) @ l); hl = float(J['hip'] @ l) - c0; mv = lambda q, lat: J.__setitem__(q, J[q] + l * (lat + c0 - float(J[q] @ l)))
    for q in J:
        if q in RM.UPPER or q == 'hip' or q[1] == 'p': J[q] = J[q] - l * hl * .85
    gap = float((J['lf'] - J['rf']) @ f); wt = max(-1., min(1., gap / .45)); dip = drop * (.5 + .5 * abs(wt))      # lowest with both feet on the floor
    for sd, q in ((1, 'l'), (-1, 'r')): mv(q + 'f', sd * wide); mv(q + 't', sd * (wide + .035)); mv(q + 'k', sd * (wide * 1.02))
    for q in RM.UPPER + ('hip', 'lp', 'rp'): J[q] = J[q] - np.array([0, 0, dip])
    J = RM.drunk(J, yaw, lean, roll * wt, head); w = J['ls'] - J['rs']; w = w / max(1e-6, np.linalg.norm(w)); J['ls'] = J['ls'] + w * .02; J['rs'] = J['rs'] - w * .02; return J, wt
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
def noarrows(N, x0, x1, y0, y1):
    """no arrow in the mud where the camera flies"""
    bpy.context.view_layer.update()
    for o in N.c.objects:
        if o.data is N.am and x0 < o.matrix_basis.translation.x < x1 and y0 < o.matrix_basis.translation.y < y1: o.hide_render = True
        elif o.name.startswith('broken') and x0 < o.location.x < x1 and y0 < o.location.y < y1: o.hide_render = True
        elif o.type == 'MESH' and x0 < o.location.x < x1 and y0 < o.location.y < y1 and o.location.length > .3 and max(o.dimensions) > 1.2 and max(o.dimensions.x, o.dimensions.y) < 2.5: o.hide_render = True
