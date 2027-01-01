"""Reusable stickman v2 (2026-12-22). Fixes vs the dad_v3 figure: crisp capsule joints (no Skin-modifier noodle bends),
grey far limbs, off-white body without glow, clothes that overlap (no waist gap), shoes with sole + stripe,
one ink id per body part so ink.py draws a bold line around every limb. Use with ink.py; view transform = Standard.
  fig = Fig('hero', col, tee=(..), shorts=(..), shoes=(..)); fig.pose(P(...), (x, y), yaw, rz=None, nh=Vector|None, fh=Vector|None)
"""
import bpy, math
from mathutils import Vector, Matrix
D = math.pi / 180
POSE0 = dict(lean=0, nk=0, nsh=4, nel=8, fsh=-4, fel=8, nth=2, nkn=3, fth=-2, fkn=3)
def P(**k): d = dict(POSE0); d.update(k); return d
_id = [100]
def nid(): _id[0] += 1; return _id[0]
_fid = [1000]
def fid(): _fid[0] += 1; return _fid[0]   # character parts: bold outline; everything below 1000 = set, thin outline
MATS = {}
def mat(name, col, emit=0.0, rough=0.7, ecol=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.15
    b.inputs['Emission Color'].default_value = (*(ecol or col), 1); b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
_me = {}
def lathe(key, prof, seg=28):
    """unit-length surface of revolution along +Z. prof = [(z, r)]"""
    if key in _me: return _me[key]
    vs, fs = [], []
    for z, r in prof: vs += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    n = len(prof)
    for j in range(n - 1): fs += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    fs += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    me = bpy.data.meshes.new(key); me.from_pydata(vs, [], fs); me.shade_smooth(); _me[key] = me; return me
def ball(): return lathe('ball', [(-math.cos(math.pi * i / 16), max(1e-4, math.sin(math.pi * i / 16))) for i in range(17)], 32)
def tube(): return lathe('tube', [(0, 1), (1, 1)])
def new(me, m, col, idx=0):
    o = bpy.data.objects.new(me.name, me.copy()); o.data.materials.clear(); o.data.materials.append(m); col.objects.link(o); o.pass_index = idx; return o
def along(o, a, b, r, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; L = max(d.length, 1e-5)
    o.matrix_world = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r, r2 or r, L, 1))
def at(o, c, r): o.matrix_world = Matrix.Translation(Vector(c)) @ Matrix.Diagonal((r, r, r, 1))
class Limb:
    """arm, leg, finger: ONE smooth skin with rounded bends (2026-12-23). Before, loose tubes and balls lay in the same place at every joint: a zigzag seam at knees and elbows, "his legs are glitched".
    tape = (material, joints): the skin up to that joint is wrapped, a little thicker, with a clean edge"""
    SEG, CAP, BEND = 24, 6, 7
    def __init__(s, n, m, col, idx, tape=None):
        s.n, s.tape = n, tape; rings = 2 * s.CAP + 2 + s.BEND * (n - 2) + (2 if tape else 0); S = s.SEG; F = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(rings - 1) for i in range(S)] + [tuple(range(S))[::-1], tuple(range((rings - 1) * S, rings * S))]
        me = bpy.data.meshes.new('limb'); me.from_pydata([(0, 0, 0)] * (rings * S), [], F); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('limb', me); col.objects.link(o); o.pass_index = idx; s.o = o; s.t, s.b = [o], []
        if tape: me.materials.append(tape[0]); cut = s.CAP + 1 + s.BEND * (tape[1] - 1) + s.BEND // 2 + 1; s.cut = cut; [setattr(q, 'material_index', 1) for q in me.polygons if q.index < cut * S]
    def put(s, pts, r):
        P = [Vector(p) for p in pts]; D_ = []
        for a, b in zip(P, P[1:]): d = b - a; D_.append(d.normalized() if d.length > 1e-6 else (D_[-1] if D_ else Vector((0, 0, 1))))
        R = []; q = math.pi / 2; n = s.CAP
        for i in range(n): a = q * (1 - i / n); R.append((P[0] - D_[0] * r * math.sin(a), D_[0], max(r * math.cos(a), r * 1e-3)))
        R.append((P[0], D_[0], r))
        for k in range(1, s.n - 1):
            d0, d1 = D_[k - 1], D_[k]; ang = math.acos(max(-1, min(1, d0.dot(d1)))); c = min(r * (.35 + 1.0 * ang), (P[k] - P[k - 1]).length * .46, (P[k + 1] - P[k]).length * .46); A, B = P[k] - d0 * c, P[k] + d1 * c
            for j in range(s.BEND): u = j / (s.BEND - 1); t = (d0 * (1 - u) + d1 * u); R.append((A * (1 - u) ** 2 + P[k] * 2 * u * (1 - u) + B * u * u, t.normalized() if t.length > 1e-5 else d1, r))
        R.append((P[-1], D_[-1], r))
        for i in range(1, n + 1): a = q * i / n; R.append((P[-1] + D_[-1] * r * math.sin(a), D_[-1], max(r * math.cos(a), r * 1e-3)))
        if s.tape: k = s.cut; c, t, w = R[k - 1]; R = [(c_, t_, w_ * 1.09) for c_, t_, w_ in R[:k]] + [(c + t * r * .02, t, r * 1.09), (c + t * r * .04, t, r)] + R[k:]
        S = s.SEG; t0 = R[0][1]; x = t0.orthogonal().normalized(); co = []
        for c, t, w in R:   # carry the same side round every bend, so the skin never twists
            x = (x - t * x.dot(t)).normalized(); y = t.cross(x)
            for i in range(S): a = 2 * math.pi * i / S; v = c + (x * math.cos(a) + y * math.sin(a)) * w; co += v[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
def ik(a, tgt, l1, l2, f, sd, bend, out=None):
    """elbow hangs below / behind the shoulder-hand line in side view whichever way the figure faces; in front or back view it points down and outward"""
    d = Vector(tgt) - a; L = min(d.length, (l1 + l2) * 0.999); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x))
    side = f.cross(sd).z; n = u.cross(sd); n = (n.normalized() if n.length > 1e-4 else Vector((0, 0, 1))) * (-1 if side > 0 else 1) * bend; w = min(1, max(0, (abs(f.y) - .5) / .4))
    if out is not None and w > 0:
        g = Vector((0, 0, -1)) + out * .8; g = g - u * g.dot(u); n = (n * (1 - w) + (g.normalized() if g.length > 1e-3 else out) * w).normalized(); n = (n - u * n.dot(u)).normalized()
    return a + u * x + n * h, a + u * L
class Fig:
    def __init__(s, name, col, sc=1.0, body=(0.93, 0.92, 0.90), far=(0.46, 0.47, 0.52), tee=None, shorts=None, shoes=None, skirt=None, dress=None, hair=None, cap=None, hat=None, pants=False, sleeve=True, emit=0.05):
        if dress: tee = skirt = dress; sleeve = False   # one-piece: one colour, one ink id, bare arms
        s.sway = 0.0; s.sm = None; s.sc, s.col, s.name = sc, col, name; s.R = 0.054 * sc; s.pants = pants
        B = mat(name + 'B', body, emit); Fm = mat(name + 'F', far, emit * 0.5)
        i = fid(); s.head = new(ball(), B, col, i); s.neck = Limb(2, B, col, i); s.trunk = Limb(2, B, col, fid())
        s.arm = {'n': Limb(3, B, col, fid()), 'f': Limb(3, Fm, col, fid())}; s.leg = {'n': Limb(3, B, col, fid()), 'f': Limb(3, Fm, col, fid())}
        s.hand = {'n': new(ball(), B, col, fid()), 'f': new(ball(), Fm, col, fid())}   # round hands with their own outline
        dk = lambda c, k=0.55: tuple(x * k for x in c)
        s.foot = {}; s.sole = {}; s.strp = {}; s.slv = {}; s.sho = {}
        for k in 'nf':
            q = 1 if k == 'n' else 0.6; i = fid()
            s.foot[k] = Limb(2, mat(name + 'shoe' + k, dk(shoes, q)) if shoes else (B if k == 'n' else Fm), col, i)
            if shoes: s.sole[k] = Limb(2, mat(name + 'sole' + k, (0.9 * q,) * 3), col, i); s.strp[k] = new(ball(), mat(name + 'sole' + k, (1, 1, 1)), col, i)
            if tee and sleeve: s.slv[k] = Limb(2, mat(name + 'slv' + k, dk(tee, 1 if k == 'n' else 0.6)), col, fid())
            if shorts: s.sho[k] = Limb(3 if pants else 2, mat(name + 'sh' + k, dk(shorts, 1 if k == 'n' else 0.6)), col, fid())
        s.tee = new(lathe('tee', [(-.2, .12), (-.17, .134), (.3, .118), (.72, .128), (.88, .122), (.96, .092), (1.0, .05)]), mat(name + 'tee', tee), col, fid()) if tee else None
        s.pel = new(lathe('pel', [(-.2, .06), (-.14, .10), (0, .112), (.12, .108)]), mat(name + 'shn', shorts), col, fid()) if shorts else None
        s.skirt = new(lathe('skirt', [(0, .2), (.02, .205), (.75, .115), (1, .105)]), mat(name + 'sk', skirt), col, fid()) if skirt else None
        if dress: s.skirt.pass_index = s.tee.pass_index; s.skirt.data.materials[0] = s.tee.data.materials[0]
        if hair: H = mat(name + 'hair', hair); i = fid(); s.hair = new(ball(), H, col, i); s.tail = Limb(3, H, col, i)
        else: s.hair = None
        if cap: C = mat(name + 'cap', cap); i = fid(); s.cap = new(lathe('dome', [(0, 1.05)] + [(1.05 * math.sin(a * 9 * D), max(1e-3, 1.05 * math.cos(a * 9 * D))) for a in range(1, 11)]), C, col, i); s.brim = new(ball(), C, col, i)
        else: s.cap = None
        if hat: s.hat = new(lathe('cone', [(0, 1), (1, .04)]), mat(name + 'hat', hat), col, fid()); s.pom = new(ball(), mat('pom', (1, .85, .2)), col, fid())
        else: s.hat = None
    def pose(s, p, root, yaw=0.0, rz=None, nh=None, fh=None, bulk=1.0, bend=1, joints=None):   # joints = finished joints from a real recording (realmove.fig)
        sc = s.sc; root = root or (0, 0); f = Vector((math.cos(yaw), math.sin(yaw), 0)); sd = Vector((-f.y, f.x, 0)); up = Vector((0, 0, 1))
        cs = 1 if sd.y >= 0 else -1; sd = sd * cs   # near side is always the camera side (-Y)
        d = lambda a: f * math.sin(a * D) - up * math.cos(a * D)
        L = p['lean'] * D; tor = f * math.sin(L) + up * math.cos(L); hip = Vector((0, 0, 0)); neck = tor * .52 * sc; a = L + p['nk'] * D
        head = neck + (f * math.sin(a) + up * math.cos(a)) * .2 * sc; J = dict(hip=hip, neck=neck, head=head)
        q_ = p.get('tw', 0.) * D; sdp = sd; ss_ = sd * math.cos(q_) + (f - tor * f.dot(tor)) * -math.sin(q_)   # tw: shoulders turn against the hips (degrees, + = near shoulder in front)
        for k, o in (('n', -sd * .07 * sc * bulk), ('f', sd * .07 * sc * bulk)):
            so = o * 1.15 if not q_ else ss_ * (o.dot(sd) * 1.45); sh = neck - tor * .06 * sc + so; b = p[k + 'sh'] + p['lean'] * .3; el = sh + d(b) * .28 * sc; hn = el + d(b + p[k + 'el']) * .27 * sc
            hp = hip + o * .75; kn = hp + d(p[k + 'th']) * .42 * sc; sa = p[k + 'th'] - p[k + 'kn']; ft = kn + d(sa) * .39 * sc
            if p.get(k + 'roll'):   # the whole leg leans sideways from the hip, so a planted foot stays put while the body turns over it
                lr = lambda v: v - up * v.dot(up) * (1 - math.cos(p[k + 'roll'] * D)) - sd * -v.dot(up) * math.sin(p[k + 'roll'] * D); kn, ft = hp + lr(kn - hp), hp + lr(ft - hp)
            ta = p.get(k + 'toe', sa * .55) * D; tv = f * math.cos(ta) + up * math.sin(ta); J.update({k + 's': sh, k + 'e': el, k + 'h': hn, k + 'p': hp, k + 'k': kn, k + 'f': ft, k + 't': ft + tv * .13 * sc})
        z = -min(J['nf'].z, J['ff'].z, J['nk'].z, J['fk'].z, J['nt'].z, J['ft'].z) + .058 * sc if rz is None else rz
        off = Vector((root[0], root[1], z)); J = {k: v + off for k, v in J.items()}
        for k, t in (('n', nh), ('f', fh)):
            if t is not None: J[k + 'e'], J[k + 'h'] = ik(J[k + 's'], t, .28 * sc, .27 * sc, f, sd, bend, -sd if k == 'n' else sd)
        if joints: J = dict(joints)
        J['nb'], J['fb'] = J['nh'], J['fh']   # tells first_render_gates.py that this figure has hands
        s.miss = {k: (J[k + 'h'] - Vector(t)).length for k, t in (('n', nh), ('f', fh)) if t is not None}   # metres between the hand and the point it was asked to hold (the arm is .55 m long): the dump carries it, HAND MISSES warns
        return s.draw(J, f, sd, ss_ if q_ else sd, bulk)
    def draw(s, J, f, sd, ss_=None, bulk=1.0):
        """put the body on given joints: J as pose() makes it, f = to his front, sd = to his far side, ss_ = far side of the turned shoulders. For falls that come out of a simulation (all-good/fallsim.py)"""
        sc = s.sc; up = Vector((0, 0, 1)); ss_ = sd if ss_ is None else ss_; q_ = ss_ is not sd
        s.J = J; R = s.R; at(s.head, J['head'], .155 * sc)
        if s.sm is not None and not (s.hair or s.cap or s.hat):   # smear: stretch the head along its velocity (metres per frame), 1-2 frames. Kept small: at .4 the head looked squashed (DID YOU EAT? motion test)
            v = Vector(s.sm); k = min(.14, max(0, v.length - .05) * 2.6)
            if k: q = v.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.head.matrix_world = Matrix.Translation(J['head'] - v * .25) @ q @ Matrix.Diagonal((.155 * sc * (1 - .3 * k), .155 * sc * (1 - .3 * k), .155 * sc * (1 + k), 1))
        s.neck.put([J['neck'], J['neck'].lerp(J['head'], .5)], R * .8); s.trunk.put([J['hip'], J['neck']], R * 1.05)
        axis = J['neck'] - J['hip']; X = axis.normalized().cross(sd) * -1
        M = Matrix((X, sd, axis.normalized())).transposed().to_4x4()
        st_ = (sd + ss_ * 1.0).normalized() if q_ else sd; M1 = M if not q_ else Matrix((st_.cross(axis.normalized()), st_, axis.normalized())).transposed().to_4x4()   # the shirt turns half way between hips and shoulders
        def lay(o, c, sx, sy, sz): o.matrix_world = Matrix.Translation(c) @ (M1 if o is s.tee else M) @ Matrix.Diagonal((sx, sy, sz, 1))
        if s.tee: lay(s.tee, J['hip'], sc * (.86 + .3 * (bulk - 1)), sc * bulk, axis.length)
        if s.pel: lay(s.pel, J['hip'], sc * .9, sc, axis.length)
        if s.skirt:
            k = (J['nk'] + J['fk']) / 2; v = (J['hip'] - k).normalized()
            c = J['hip'] - v * .24 * sc; s.skirt.matrix_world = Matrix.Translation(c) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((sc, sc, .3 * sc, 1))
        for k in 'nf':
            s.arm[k].put([J[k + 's'], J[k + 'e'], J[k + 'h']], R * (1 + .7 * (bulk - 1))); s.leg[k].put([J[k + 'p'], J[k + 'k'], J[k + 'f']], R)
            at(s.hand[k], J[k + 'h'], R * 1.42 * (1 + .5 * (bulk - 1)))
            fa, fb = J[k + 'f'], J[k + 't']; v = fb - fa; s.foot[k].put([fa - v * .12, fb], R * (1.05 if s.sole else .95))
            if s.sole:
                dn = v.normalized().cross(sd) ; dn = dn if dn.z < 0 else -dn; s.sole[k].put([fa - v * .22 + dn * R * .75, fb + v * .08 + dn * R * .75], R * .52)
                s.strp[k].matrix_world = Matrix.Translation(fa + v * .45 - sd * R * .95) @ Matrix.Diagonal((R * .6, R * .2, R * .22, 1))
            if s.slv: s.slv[k].put([J[k + 's'], J[k + 's'].lerp(J[k + 'e'], .55)], R * 1.32 * (1 + .6 * (bulk - 1)))
            if s.sho: s.sho[k].put([J[k + 'p'], J[k + 'k'], J[k + 'k'].lerp(J[k + 'f'], .86)] if s.pants else [J[k + 'p'], J[k + 'p'].lerp(J[k + 'k'], .55)], R * 1.22)
        hu = (J['head'] - J['neck']).normalized(); H = J['head']; r = .155 * sc
        if s.hair: at(s.hair, H - f * .035 * sc + hu * .03 * sc, r * 1.04); s.tail.put([H - f * .12 * sc, H - f * (.15 + s.sway * .5) * sc - up * .16 * sc, H - f * (.13 + s.sway * 1.3) * sc - up * (.32 - abs(s.sway) * .4) * sc], .062 * sc)
        Mh = Matrix((hu.cross(sd) * -1, sd, hu)).transposed().to_4x4()
        if s.cap: s.cap.matrix_world = Matrix.Translation(H + hu * .03 * sc) @ Mh @ Matrix.Diagonal((r, r, r, 1)); s.brim.matrix_world = Matrix.Translation(H + hu * .045 * sc + f * .17 * sc) @ Mh @ Matrix.Diagonal((.1 * sc, .11 * sc, .02 * sc, 1))
        if s.hat: b = H + hu * .11 * sc; s.hat.matrix_world = Matrix.Translation(b) @ Mh @ Matrix.Diagonal((.095 * sc, .095 * sc, .23 * sc, 1)); at(s.pom, b + hu * .23 * sc, .032 * sc)
        return J
    def stray(s, lim=.18):
        """[(part, metres)] of body parts that are not on the body. On the bike one torn sleeve was posed in world points while his skins hung on the bike's matrix: an orange ball beside his hand, found by eye only after two wrong guesses (all-good, 2026-12-25)"""
        import numpy as np
        J, out = s.J, []; P = [('neck', s.neck.o, ('neck', 'head')), ('trunk', s.trunk.o, ('hip', 'neck')), ('head', s.head, ('head',))]
        for k in 'nf': P += [(n + ' ' + k, q[k].o if hasattr(q[k], 'o') else q[k], [k + x for x in j]) for n, q, j in (('arm', s.arm, 'seh'), ('leg', s.leg, 'pkf'), ('foot', s.foot, 'ft'), ('hand', s.hand, 'h'), ('sleeve', s.slv, 'se'), ('shorts', s.sho, 'pk')) if k in q]
        for n, o, js in P:
            if o.hide_render: continue
            co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co); c = o.matrix_world @ Vector(co.reshape(-1, 3).mean(0).tolist()); Q = [Vector(J[j]) for j in js]
            d = min((c - (a + (b - a) * max(0, min(1, (c - a).dot(b - a) / max(1e-9, (b - a).length_squared))))).length for a, b in zip(Q, Q[1:] or Q))
            if d > lim * s.sc: out.append((n, round(d, 2)))
        return out
