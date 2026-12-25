"""What the month does to him (person, 2026-12-25: "make it look as crazy as possible with him actually getting fucked up"). The same marks in every scene, so the damage only ever grows:
    w = Wear(h, c)                      once, after the Actor
    w.put(level, yaw, t=t)              after EVERY pose (it reads h.J, so also after side_head)
level 0 nothing · 1 fresh bandage, small red spot, raw knuckles, scraped knee (night 1) · 2 grey bandage, dirt, left hand taped, plasters (doors) · 3 blood coming through, shirt torn, black eye (warehouse, dishes)
      4 left sleeve gone, blood dried on his face, dirt everywhere (desk, the slide, payday, the ending)
wind=(x, y, z) blows the two loose ends of the bandage; tails=(point, point) pulls them straight to two world points (his hands tie the knot). wet=1: soaked.
Left and right are HIS OWN: the bandage spot, the black eye, the taped hand and the lost sleeve are on his left (right side of the picture when he faces us)."""
import bpy, math, random
from mathutils import Vector as V, Matrix
from stickfig import new, fid, Limb, MATS, along
TAU = 2 * math.pi
def sm(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def stain(name, col, k=1., rough=.8, grain=5., cut=0.):
    """dirt, blood, bruise: soft at the edge, uneven inside. The edge comes from the point value 'a' of the mesh"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'a'; tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = grain; nz.inputs['Detail'].default_value = 5.; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 2.2; q.inputs[2].default_value = -.25 - cut; L.new(nz.outputs['Fac'], q.inputs[0]); w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.use_clamp = True; L.new(a.outputs['Fac'], w.inputs[0]); L.new(q.outputs[0], w.inputs[1]); e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = k; L.new(w.outputs[0], e.inputs[0]); L.new(e.outputs[0], b.inputs['Alpha']); MATS[name] = m; return m
def cloth_(name, col, dirt, k):
    """gauze: fine weave lines and dirt that grows with k"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.4; nz.inputs['Detail'].default_value = 6.; L.new(tc.outputs['Object'], nz.inputs['Vector']); r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; r.use_clamp = True; r.inputs[1].default_value = 3.; r.inputs[2].default_value = -1.75 + .9 * k; L.new(nz.outputs['Fac'], r.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['A'].default_value = (*col, 1); x.inputs['B'].default_value = (*dirt, 1); L.new(r.outputs[0], x.inputs['Factor']); L.new(x.outputs['Result'], b.inputs['Base Color']); MATS[name] = m; return m
def plain(name, col, rough=.7, emit=0.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; MATS[name] = m; return m
def mesh(vs, fs, A=None):
    me = bpy.data.meshes.new('wear'); me.from_pydata(vs, [], fs); me.shade_smooth()
    if A: q = me.attributes.new('a', 'FLOAT', 'POINT'); q.data.foreach_set('value', A)
    return me
def disc(place, seed=1, rag=0., rect=0, jag=0., soft=True, n=6, seg=30):
    """a round, ragged, torn or strip shaped patch; place(x, y) with x, y in -1..1 puts it on the body"""
    rn = random.Random(seed); ph = [rn.uniform(0, TAU) for _ in range(3)]; J = [1 + (rn.uniform(-jag, jag * .5) if i % 2 else rn.uniform(0, jag * .6)) for i in range(seg)]; vs, A, fs = [place(0, 0)], [1.], [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(1, n + 1):
        for i in range(seg):
            a = TAU * i / seg; r = (1 + rag * (.5 * math.sin(3 * a + ph[0]) + .3 * math.sin(5 * a + ph[1]) + .35 * math.sin(9 * a + ph[2]))) * (1 + (J[i] - 1) * j / n); r *= (abs(math.cos(a)) ** rect + abs(math.sin(a)) ** rect) ** (-1 / rect) if rect else 1.; vs.append(place(j / n * r * math.cos(a), j / n * r * math.sin(a))); A.append(sm(1.12 * (1 - j / n)) if soft else 1.)
    fs += [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + (i + 1) % seg, 1 + j * seg + (i + 1) % seg) for j in range(n - 1) for i in range(seg)]; return mesh(vs, fs, A)
def on_ball(a, b, lift=1.008):   # a, b = half size as angles; sits round +Z of a ball of radius 1
    def f(x, y): x, y = x * a, y * b; l = math.hypot(x, y) or 1e-6; return (math.sin(l) * x / l * lift, math.sin(l) * y / l * lift, math.cos(l) * lift)
    return f
TEE = ((-.2, .12), (-.17, .134), (.3, .118), (.72, .128), (.88, .122), (.96, .092), (1.0, .05))   # the shirt of stickfig.py
def tee_r(z):
    for (z0, r0), (z1, r1) in zip(TEE, TEE[1:]):
        if z <= z1: return r0 + (r1 - r0) * (max(z, z0) - z0) / (z1 - z0)
    return TEE[-1][1]
def on_tee(az, z, da, dz, lift=1.02): return lambda x, y: ((lambda r, a, q: (r * lift * math.cos(a), r * lift * math.sin(a), q))(tee_r(z + dz * y), az + da * x, z + dz * y))
def band(e0, e1, turn, w, r=1.030, seg=60, rag=0., seed=2):
    """gauze once round a ball: e0 = how high in front, e1 = how high behind, turn = where the slope points"""
    rn = random.Random(seed); ph = [rn.uniform(0, TAU) for _ in range(2)]; vs = []; R = (-1, -.96, -.4, .4, .96, 1)
    for i in range(seg):
        a = TAU * i / seg; e = (e0 + e1) / 2 + (e0 - e1) / 2 * math.cos(a - turn); k = w * (1 + rag * (.5 * math.sin(5 * a + ph[0]) + .5 * math.sin(11 * a + ph[1])))
        for j in R: q = e + j * k; rr = r if abs(j) < .99 else .99; vs.append((rr * math.cos(q) * math.cos(a), rr * math.cos(q) * math.sin(a), rr * math.sin(q)))
    n = len(R); return mesh(vs, [(i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)])
class Ribbon:
    def __init__(s, c, m, idx, n=12): s.n = n; me = mesh([(0, 0, 0)] * (2 * (n + 1)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); s.o = new(me, m, c, idx)
    def put(s, P, w, face):
        co = []
        for i, p in enumerate(P): d = P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]; q = d.cross(face); q = q.normalized() if q.length > 1e-5 else V((0, 0, 1)); k = w * (1 if i < len(P) - 1 else .72); co += (p + q * k)[:] + (p - q * k)[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
GAUZE = {1: ((.90, .88, .84), (.72, .68, .60), .1), 2: ((.72, .68, .60), (.36, .29, .21), .55), 3: ((.62, .56, .47), (.27, .20, .14), .80), 4: ((.52, .45, .36), (.19, .135, .09), 1.05)}
class Wear:
    def __init__(s, h, c):
        s.h, s.c, s.lv = h, c, None; N = h.name; s.all = []; B, HD, TE = h.head.pass_index, h.head.pass_index, h.tee.pass_index; skin = MATS[N + 'B']
        s.G = {k: cloth_('gauze%d' % k, *v) for k, v in GAUZE.items()}; bl, bd = stain('wblood', (.36, .010, .012), .96, .35, 4.), stain('wblood2', (.17, .012, .010), .92, .7, 5.); raw = stain('wraw', (.62, .075, .060), .80, .5, 5.); br1, br2 = stain('wbruise', (.36, .10, .26), .66, .7, 2.4), stain('wbruise2', (.115, .025, .125), .84, .7, 2.6); dt = stain('wdirt', (.095, .066, .045), .74, .95, 5., .12); dh = stain('wdirt2', (.15, .11, .08), .50, .95, 4., .15); pl, pd = plain('wplast', (.80, .50, .30), .6), plain('wplast2', (.90, .72, .54), .8)
        def add(me, m, idx, lo, hi=9): o = new(me, m, c, idx); o.data.shade_smooth(); s.all.append((o, lo, hi)); return o
        # ---- head: (object, how far to his left, how high, turn). A stain keeps the ink number of what it sits on, so no line is drawn round it
        b1, b2, kn = fid(), fid(), fid(); s.head = [(add(disc(on_ball(a, b, 1.006), sd, rg), m, HD, lo, hi), az, el, tw) for m, az, el, a, b, sd, rg, tw, lo, hi in (
            (br1, .60, -.10, .34, .27, 3, .16, .2, 3, 9), (br2, .56, -.04, .20, .15, 5, .2, .1, 3, 9), (dh, -.55, -.30, .34, .18, 6, .3, .5, 2, 9), (dh, .20, -.48, .22, .13, 7, .3, -.3, 3, 9), (dt, -.95, .02, .26, .20, 8, .3, .9, 4, 9), (dh, 1.35, -.2, .30, .25, 9, .3, .4, 4, 9), (dh, -1.7, -.15, .34, .25, 12, .3, .4, 3, 9))]
        s.head += [(add(disc(on_ball(.030, .24, 1.007), 4, .10, 4), bd, HD, 4), .43, .06, .05), (add(disc(on_ball(.022, .12, 1.007), 9, .10, 4), bd, HD, 3), .27, .15, -.05)]   # blood that ran out under the bandage and dried
        s.band = [(add(band(.44, .02, 0., .150), s.G[1], b1, 1), 1), (add(band(.30, .16, 1.1, .105, 1.040, rag=.05), s.G[1], b2, 1), 1)]
        s.head += [(add(disc(on_ball(a, a * .8, 1.050), sd, .16), m, i_, lo, hi), az, el, 0.) for m, az, el, a, sd, i_, lo, hi in ((bl, .33, .42, .085, 3, b2, 1, 1), (bl, .33, .41, .13, 3, b2, 2, 2), (bl, .33, .40, .19, 4, b2, 3, 3), (bd, .34, .39, .25, 4, b2, 4, 9), (bl, .31, .40, .12, 7, b2, 4, 9))]
        def strip(az, el, tw, lo, a=.20, b=.070): i = fid(); s.head += [(add(disc(on_ball(a, b, 1.016), 2, 0, 5, soft=False), pl, i, lo), az, el, tw), (add(disc(on_ball(a * .30, b * .74, 1.021), 2, 0, 6, soft=False), pd, i, lo), az, el, tw)]
        strip(-.52, -.02, .55, 3); strip(-.52, -.02, -.75, 4)
        s.knot = add(disc(lambda x, y: (x, y, .55 * (1 - x * x - y * y) if x * x + y * y < 1 else 0), 2, .2, soft=False), s.G[1], kn, 1); s.tail = [Ribbon(c, s.G[1], fid()) for _ in range(2)]; [s.all.append((q.o, 1, 9)) for q in s.tail]
        # ---- shirt: dirt, blood from the head, and holes with the skin behind them
        s.tee = [add(disc(on_tee(az, z, da, dz), sd, .28), m, TE, lo, hi) for m, az, z, da, dz, sd, lo, hi in ((dt, -.30, .34, .60, .17, 3, 2, 9), (dt, .55, .10, .55, .15, 4, 2, 9), (dt, .25, .66, .50, .13, 5, 3, 9), (dt, -.85, .74, .45, .15, 6, 3, 9), (dt, -.1, -.02, .7, .12, 8, 4, 9), (dt, 1.3, .45, .6, .25, 9, 3, 9), (dt, 2.8, .5, .9, .25, 10, 3, 9), (dt, -2.1, .3, .7, .2, 14, 3, 9), (bd, .42, .84, .30, .09, 11, 3, 9), (bd, .30, .60, .10, .05, 12, 3, 9), (bd, .52, .50, .08, .04, 13, 4, 9))]
        for az, z, da, dz, sd, lo in ((-.62, .22, .40, .11, 21, 3), (.62, .76, .34, .10, 22, 3), (.10, -.08, .46, .13, 23, 4), (1.25, .30, .34, .13, 24, 4), (-1.5, .62, .36, .10, 25, 4)): s.tee.append(add(disc(on_tee(az, z, da, dz, 1.03), sd, .10, 0, .62, False, 4, 22), skin, fid(), lo)); s.tee.append(add(disc(on_tee(az + .02, z, da * .55, dz * .5, 1.045), sd, .3), raw, s.tee[-1].pass_index, lo))
        # ---- hands and knees
        i = fid(); hb = lambda q: h.hand[q].pass_index; s.wrap = [add(band(.10, .10, 0, .52, 1.07), s.G[2], i, 2), add(band(-.30, .42, .6, .20, 1.10, rag=.05), s.G[2], fid(), 2)]; s.wrist = add(mesh(*(lambda n: ([(math.cos(TAU * k / n) * r_, math.sin(TAU * k / n) * r_, z_) for z_, r_ in ((0, .96), (0, 1), (1, 1), (1, .96)) for k in range(n)], [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)]))(24)), s.G[2], i, 2)
        s.wb = [add(disc(on_ball(.42, .30, 1.115), 5, .2), bl, i, 3), add(disc(on_ball(.36, .26, 1.115), 8, .2), dt, i, 3)]; s.raw = {k: [add(disc(on_ball(.72, .50, 1.012), 5 + n_, .25), raw, -1, 1), add(disc(on_ball(.30, .22, 1.016), 9 + n_, .25), bd, -1, 2)] for n_, k in enumerate('LR')}
        i = fid(); s.hp = [add(disc(on_ball(.46, .155, 1.03), 2, 0, 5, soft=False), pl, i, 2), add(disc(on_ball(.16, .115, 1.04), 2, 0, 6, soft=False), pd, i, 2)]; s.knee = {k: [add(disc(on_ball(.95, .80, 1.02), 5 + n_, .25), raw, -1, 1 if n_ == 0 else 3), add(disc(on_ball(.45, .40, 1.025), 9 + n_, .25), bd, -1, 1 if n_ == 0 else 3)] for n_, k in enumerate('LR')}; i = fid(); s.kp = [add(disc(on_ball(.80, .24, 1.05), 2, 0, 5, soft=False), pl, i, 2), add(disc(on_ball(.26, .18, 1.06), 2, 0, 6, soft=False), pd, i, 2)]; s.shin = {k: add(disc(on_ball(.8, 1.2, 1.02), 15 + n_, .3), dh, -1, 3) for n_, k in enumerate('LR')}
    def put(s, lv, yaw, nod=0., t=0., wind=(0, 0, 0), tails=None, wet=0):
        h, J = s.h, s.h.J; sc, R = h.sc, h.R; f = V((math.cos(yaw), math.sin(yaw), 0)); flip = f.x < 0; L, Q = ('n', 'f') if flip else ('f', 'n'); nm = dict(L=L, R=Q); T = Matrix.Translation; rot = lambda d, x=None: d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if lv != s.lv:
            s.lv = lv; [setattr(o, 'hide_render', not lo <= lv <= hi) for o, lo, hi in s.all]
            if lv:
                for o in [q[0] for q in s.band] + [s.knot] + [q.o for q in s.tail] + s.wrap + [s.wrist]: o.data.materials[0] = s.G[max(1, min(4, lv))]
        if not lv: return
        for k in 'LR':   # the ink number follows the hand and the leg, near and far change places when he turns
            for o in s.raw[k]: o.pass_index = h.hand[nm[k]].pass_index
            for o in s.knee[k] + [s.shin[k]]: o.pass_index = h.leg[nm[k]].o.pass_index
        H = V(J['head']); up = (H - J['neck']).normalized(); fw = f - up * f.dot(up); fw = fw.normalized() if fw.length > 1e-3 else V((0, 0, -1)); lf = up.cross(fw); MH = T(H) @ Matrix((fw, lf, up)).transposed().to_4x4() @ Matrix.Scale(.155 * sc, 4); sy = lambda az, el: V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        for o, az, el, tw in s.head: d = sy(az, el); x = V((-math.sin(az), math.cos(az), 0)); y = d.cross(x); o.matrix_world = MH @ Matrix((x, y, d)).transposed().to_4x4() @ Matrix.Rotation(tw, 4, 'Z')
        for o, _ in s.band: o.matrix_world = MH
        # the knot sits behind his right ear, the two ends hang from it, swing with him and stream in the wind
        kd = sy(-2.45, .06); K = MH @ (kd * 1.07); x = V((-kd.y, kd.x, 0)).normalized(); s.knot.matrix_world = MH @ T(kd * 1.03) @ Matrix((x, kd.cross(x), kd)).transposed().to_4x4() @ Matrix.Diagonal((.15, .12, .14, 1)); cam = bpy.context.scene.camera; face = (V(cam.matrix_world.translation) - H).normalized() if cam else V((0, -1, 0)); w = V(wind); out = (MH.to_3x3() @ kd).normalized()
        for j, q in enumerate(s.tail):
            if tails: E = V(tails[j]); S0 = MH @ (sy((1.35, -1.35)[j], .10) * 1.04); P = [S0.lerp(E, i / 12) - V((0, 0, .010 * math.sin(math.pi * i / 12))) for i in range(13)]
            else:
                p = K.copy(); P = [p.copy()]; Ln = (.23, .17)[j] * sc / 12
                for i in range(12): e = i / 12; d = V((0, 0, -1)) * (1 - .55 * math.exp(-e * 5)) + out * (.95 * math.exp(-e * 4) + .10 * j) + w * (.35 + e) + V((math.sin(t * 9 + j * 2 - e * 5), math.cos(t * 7.3 + j - e * 4), .4 * math.sin(t * 11 - e * 6 + j))) * (.05 + .30 * min(1.4, w.length)) * e; p = p + d.normalized() * Ln; P.append(p.copy())
            q.put(P, .0165 * sc, face)
        MT = h.tee.matrix_world @ Matrix.Diagonal((1, -1 if flip else 1, 1, 1)); [setattr(o, 'matrix_world', MT) for o in s.tee]
        if h.slv and lv >= 4: k = L; h.slv[k].put([J[k + 's'], J[k + 's'].lerp(J[k + 'e'], .13)], R * 1.36)   # the sleeve is gone, a rest hangs at the seam
        cd = face; ra = R * 1.42
        for k in 'LR':
            q = nm[k]; a, u = V(J[q + 'h']), (V(J[q + 'h']) - V(J[q + 'e'])).normalized(); d = (u * .55 + cd * .75 + V((0, 0, .35))).normalized()
            if k == 'L': Mw = T(a) @ rot(u) @ Matrix.Scale(ra, 4); [setattr(o, 'matrix_world', Mw) for o in s.wrap]; along(s.wrist, a - u * .120 * sc, a - u * .050 * sc, R * 1.12); [setattr(o, 'matrix_world', T(a) @ rot((u * z + cd * .8 + V((0, 0, g_))).normalized()) @ Matrix.Scale(ra, 4)) for o, z, g_ in zip(s.wb, (.75, -.1), (.35, -.25))]
            else: e = (cd * .85 + V((0, 0, .12)) - u * .12).normalized(); [setattr(o, 'matrix_world', T(a) @ rot(e) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Scale(ra, 4)) for o in s.hp]
            hide = k == 'L' and lv >= 2; [setattr(o, 'hide_render', hide or lv < lo) for o, lo in zip(s.raw[k], (1, 2))]; [setattr(o, 'matrix_world', T(a) @ rot(d) @ Matrix.Rotation(.3, 4, 'Z') @ Matrix.Scale(ra, 4)) for o in s.raw[k]]
            A, Kn, B = V(J[q + 'p']), V(J[q + 'k']), V(J[q + 'f']); d0, d1 = (Kn - A).normalized(), (B - Kn).normalized(); g = d0 - d1; cc = min(R * (.35 + d0.angle(d1, 0.)), (Kn - A).length * .46); C = Kn - g * cc / 4; e = (g.normalized() if g.length > .25 else f) + cd * .35; e = e.normalized(); Mk = T(C) @ rot(e) @ Matrix.Scale(R, 4); [setattr(o, 'matrix_world', Mk) for o in s.knee[k]]
            if k == 'L': [setattr(o, 'matrix_world', Mk @ Matrix.Rotation(.35, 4, 'Z')) for o in s.kp]
            s.shin[k].matrix_world = T(Kn.lerp(B, .55)) @ rot((f * .4 + cd).normalized()) @ Matrix.Scale(R, 4)
