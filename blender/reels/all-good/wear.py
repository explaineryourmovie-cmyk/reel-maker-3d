"""What the month does to him (person, 2026-12-25: "make it look as crazy as possible with him actually getting fucked up"). The same marks in every scene, so the damage only ever grows:
    w = Wear(h, c)                      once, after the Actor (and after bothsides / quiet_skin); mirror=True for his twin in a mirror (levels 0 and 1)
    w.put(level, yaw, t=t)              after EVERY pose (it reads h.J, so also after side_head)
level 0 nothing · 1 fresh bandage with a red spot, scraped knee, raw knuckles (night 1) · 2 grey bandage, mud up to the knees, sweat, left hand wrapped, plasters (doors) · 3 blood coming through, black eye, torn shirt (warehouse, dishes)
      4 left sleeve gone, shirt in rags, blood dried on his face, dirt everywhere (desk, the slide, payday, the ending)
wind=(x, y, z) blows the two loose ends of the bandage; tails=(point, point) pulls them straight to two world points (his hands tie the knot). wet=1: soaked, darker cloth and shine. fresh=0..1: how far the red has come through. wrap=False: left hand still bare. bleed: size of the blood on the wrapped hand. mud=0..1: more dirt than the level has (a lorry splash)
Left and right are HIS OWN: the spot, the black eye, the wrapped hand and the lost sleeve are on his left (right side of the picture when he faces us).
How: dirt, sweat and scrapes live INSIDE his materials (noise that is fixed to his body, limbs carry a 'rest' position for it), only bandage, blood, black eye, plasters and holes are extra shapes."""
import bpy, math, random
import numpy as np
from mathutils import Vector as V, Matrix
from stickfig import new, fid, Limb, MATS, along, ball
TAU = 2 * math.pi
def sm(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
class N_:
    """short hand for shader nodes"""
    def __init__(s, m): s.m = m; s.N, s.L = m.node_tree.nodes, m.node_tree.links; s.b = s.N['Principled BSDF']
    def sock(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.L.new(v, i)
        else: i.default_value = v
    def m_(s, op, *a, clamp=False): n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; [s.sock(n.inputs[i], v) for i, v in enumerate(a)]; return n.outputs[0]
    def noise(s, v, sc, det=4., rough=.6): n = s.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; s.L.new(v, n.inputs['Vector']); return n.outputs[0]
    def attr(s, name, kind='GEOMETRY'): n = s.N.new('ShaderNodeAttribute'); n.attribute_name = name; n.attribute_type = kind; return n
    def mix(s, f, a, b, mode='MIX'): n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; s.sock(n.inputs[0], f); s.sock(n.inputs[6], (*a, 1) if isinstance(a, tuple) and len(a) == 3 else a); s.sock(n.inputs[7], (*b, 1) if isinstance(b, tuple) and len(b) == 3 else b); return n.outputs[2]
    def step(s, x, a, b): n = s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; s.sock(n.inputs[0], x); s.sock(n.inputs[1], a); s.sock(n.inputs[2], b); return n.outputs[0]
def grime(base, name, kind, dirt, k):
    """copy of one of his materials that can get dirty. The object says how much: ['dirt'] 0..1, ['cut'] 0..1 = scraped knee or elbow, ['wet'] 0..1. kind: 'limb' (rest position), 'tee', 'head'"""
    if name in MATS: return MATS[name]
    m = MATS[base].copy(); m.name = name; MATS[name] = m; q = N_(m); c0 = tuple(q.b.inputs['Base Color'].default_value)[:3]; D, W = q.attr('dirt', 'OBJECT').outputs[2], q.attr('wet', 'OBJECT').outputs[2]
    if kind == 'limb': v = q.attr('rest').outputs[1]
    else: tc = q.N.new('ShaderNodeTexCoord'); mp = q.N.new('ShaderNodeMapping'); q.L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs[3].default_value = (1, 1, .52) if kind == 'tee' else (.155,) * 3; v = mp.outputs[0]
    xyz = q.N.new('ShaderNodeSeparateXYZ'); q.L.new(v, xyz.inputs[0]); X, Y, Z = xyz.outputs; big, fine = q.noise(v, 9., 5., .62), q.noise(v, 34., 4., .7); n = q.m_('ADD', q.m_('MULTIPLY', big, .74), q.m_('MULTIPLY', fine, .26))
    low = q.step(Z, .16, .02) if kind == 'tee' else q.step(Z, .02, .34) if kind == 'limb' else q.step(Z, .02, -.12)   # dirt comes from below: hem, shins, chin
    x = q.m_('ADD', n, q.m_('MULTIPLY', low, .16)); D_ = q.m_('MINIMUM', D, .72); thr = q.m_('SUBTRACT', .80, q.m_('MULTIPLY', D_, .46)); f = q.m_('MULTIPLY', q.step(x, thr, q.m_('ADD', thr, .13)), k); f = q.m_('MULTIPLY', f, q.m_('GREATER_THAN', D, .001)); col = q.mix(f, c0, dirt)
    veil = q.m_('MULTIPLY', D_, q.m_('MULTIPLY', q.step(big, .30, .62), .34)); col = q.mix(veil, col, tuple(.45 * a + .55 * b for a, b in zip(c0, dirt))); tm = q.m_('SUBTRACT', .67, q.m_('MULTIPLY', D, .20)); mk = q.m_('MULTIPLY', q.step(n, tm, q.m_('ADD', tm, .020)), q.step(D, .745, .79)); col = q.mix(mk, col, (.150, .082, .038))   # above every level (level 4 = .72 stays as it was): splats of thick wet mud with clean skin between them, a lorry splash
    if kind == 'tee':   # sweat: dark at the collar, under the arms and down the middle
        sw = q.m_('ADD', q.step(q.m_('ADD', Z, q.m_('MULTIPLY', big, .22)), .40, .56), q.m_('MULTIPLY', q.step(q.m_('ADD', q.m_('ABSOLUTE', Y), q.m_('MULTIPLY', big, .05)), .118, .150), q.step(Z, .16, .34))); col = q.mix(q.m_('MULTIPLY', q.m_('MULTIPLY', sw, D, clamp=True), .55), col, tuple(a * .34 for a in c0))
    if kind == 'limb':   # scraped: red and raw, only at the front of the knee or elbow
        C = q.attr('cut', 'OBJECT').outputs[2]; d = q.m_('SQRT', q.m_('ADD', q.m_('POWER', q.m_('DIVIDE', Y, .047), 2.), q.m_('POWER', q.m_('DIVIDE', q.m_('SUBTRACT', Z, .020), .060), 2.))); d = q.m_('ADD', d, q.m_('MULTIPLY', q.m_('SUBTRACT', q.noise(v, 46., 4., .7), .5), 2.1)); on = q.m_('MULTIPLY', q.m_('GREATER_THAN', X, 0.), C)
        col = q.mix(q.m_('MULTIPLY', q.step(d, 1.55, .85), q.m_('MULTIPLY', on, .80)), col, (.72, .17, .13)); col = q.mix(q.m_('MULTIPLY', q.step(d, .95, .45), on), col, (.30, .012, .012))
    dk = q.N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; q.sock(dk.inputs[0], q.m_('MULTIPLY', W, .42)); q.L.new(col, dk.inputs[6]); dk.inputs[7].default_value = tuple(a * .25 for a in c0) + (1,); col = dk.outputs[2]
    q.L.new(col, q.b.inputs['Base Color']); q.L.new(col, q.b.inputs['Emission Color']); r = q.b.inputs['Roughness'].default_value; q.L.new(q.m_('SUBTRACT', q.m_('ADD', r, q.m_('MULTIPLY', f, .25)), q.m_('MULTIPLY', W, .30), clamp=True), q.b.inputs['Roughness']); return m
def stain(name, col, k=1., rough=.8, grain=5., cut=0.):
    """blood, bruise: soft at the edge, uneven inside. The edge comes from the point value 'a' of the mesh"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; q = N_(m); q.b.inputs['Base Color'].default_value = (*col, 1); q.b.inputs['Roughness'].default_value = rough; q.b.inputs['Specular IOR Level'].default_value = .25
    tc = q.N.new('ShaderNodeTexCoord'); nz = q.noise(tc.outputs['Object'], grain, 5.); a = q.attr('a').outputs[2]; a = q.step(a, .02, .50); q.L.new(q.m_('MULTIPLY', q.m_('MULTIPLY', a, q.m_('MULTIPLY_ADD', nz, 2.6, .15 - cut), clamp=True), k), q.b.inputs['Alpha']); MATS[name] = m; return m
def cloth_(name, col, dirt, k):
    """gauze with dirt that grows with k"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; q = N_(m); q.b.inputs['Roughness'].default_value = .95; q.b.inputs['Specular IOR Level'].default_value = .1; tc = q.N.new('ShaderNodeTexCoord'); nz = q.noise(tc.outputs['Object'], 3.4, 6.)
    q.L.new(q.mix(q.m_('MULTIPLY_ADD', nz, 3., -1.75 + .9 * k, clamp=True), col, dirt), q.b.inputs['Base Color']); MATS[name] = m; return m
def plain(name, col, rough=.7):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; MATS[name] = m; return m
def mesh(vs, fs, A=None):
    me = bpy.data.meshes.new('wear'); me.from_pydata(vs, [], fs); me.shade_smooth()
    if A: q = me.attributes.new('a', 'FLOAT', 'POINT'); q.data.foreach_set('value', A)
    return me
def disc(place, seed=1, rag=0., rect=0, jag=0., soft=True, n=6, seg=40):
    """a round, ragged, torn or strip shaped patch; place(x, y) with x, y in -1..1 puts it on the body"""
    rn = random.Random(seed); W = [(k, rn.uniform(0, TAU), rn.uniform(.5, 1) / (1 + .35 * k)) for k in (2, 3, 4, 5, 7, 11)]; J = [1 + (rn.uniform(-jag, jag * .5) if i % 2 else rn.uniform(0, jag * .6)) for i in range(seg)]; vs, A, fs = [place(0, 0)], [1.], [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(1, n + 1):
        for i in range(seg):
            a = TAU * i / seg; r = (1 + rag * sum(w * math.sin(k * a + p) for k, p, w in W)) * (1 + (J[i] - 1) * j / n); r *= (abs(math.cos(a)) ** rect + abs(math.sin(a)) ** rect) ** (-1 / rect) if rect else 1.; vs.append(place(j / n * r * math.cos(a), j / n * r * math.sin(a))); A.append(sm(1.12 * (1 - j / n)) if soft else 1.)
    fs += [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + (i + 1) % seg, 1 + j * seg + (i + 1) % seg) for j in range(n - 1) for i in range(seg)]; return mesh(vs, fs, A)
def on_ball(a, b, lift=1.008):   # a, b = half size as angles; sits round +Z of a ball of radius 1
    def f(x, y): x, y = x * a, y * b; l = math.hypot(x, y) or 1e-6; return (math.sin(l) * x / l * lift, math.sin(l) * y / l * lift, math.cos(l) * lift)
    return f
def on_tube(a, b, lift=1.03): return lambda x, y: (math.sin(x * a) * lift, y * b, math.cos(x * a) * lift)   # a = half width as angle, b = half length in radii; the tube runs along Y, the patch looks along +Z
def drip(w, L, lift, seed=3, seg=26):
    """blood that ran down the round face: thin, uneven, a fat drop at its end; starts at y = 0 and runs to -L (angles)"""
    rn = random.Random(seed); ph = rn.uniform(0, TAU); f = on_ball(1, 1, lift); vs, fs = [], []
    for i in range(seg + 1): u = i / seg; k = w * (.75 + .35 * math.sin(u * 9 + ph)) * (1 if u < .8 else 1 + 1.5 * math.sin((u - .8) / .2 * math.pi)) * (1 if u < .97 else .5); x0 = .035 * math.sin(u * 7 + ph) * u; vs += [f(x0 - k, -L * u), f(x0, -L * u - .004), f(x0 + k, -L * u)]
    for i in range(seg): a = i * 3; fs += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return mesh(vs, fs, [1.] * len(vs))
TEE = ((-.2, .12), (-.17, .134), (.3, .118), (.72, .128), (.88, .122), (.96, .092), (1.0, .05))   # the shirt of stickfig.py
def tee_r(z):
    for (z0, r0), (z1, r1) in zip(TEE, TEE[1:]):
        if z <= z1: return r0 + (r1 - r0) * (max(z, z0) - z0) / (z1 - z0)
    return TEE[-1][1]
def on_tee(az, z, da, dz, lift=1.02, tw=0.):   # da in radians, dz in shirt lengths, tw turns the patch
    ct, st = math.cos(tw), math.sin(tw)
    def f(x, y): u, v = da * x * .125, dz * y * .52; a, q = az + (u * ct - v * st) / .125, z + (u * st + v * ct) / .52; r = tee_r(q) * lift; return (r * math.cos(a), r * math.sin(a), q)
    return f
def rags(deep, seed=4, seg=72):
    """the shirt with a torn hem"""
    rn = random.Random(seed); K = []; a = 0.
    while a < 1: K.append((a, rn.uniform(0, deep) if len(K) % 2 else rn.uniform(-.035, .02))); a += rn.uniform(.025, .075)
    K.append((1., K[0][1])); cut = lambda u: next(p[1] + (q[1] - p[1]) * (u - p[0]) / (q[0] - p[0]) for p, q in zip(K, K[1:]) if u <= q[0]); vs, fs = [], []; Z = [(0, 1.), (.02, 1.), (.18, .8), (.42, 0.), (.72, 0.), (.96, 0.), (1.1, 0.), (1.16, 0.), (1.2, 0.)]; n = len(Z)
    for i in range(seg):
        a = TAU * i / seg; c = cut(i / seg)
        for z, k in Z: q = -.2 + z + c * k; r = tee_r(q); vs.append((r * math.cos(a), r * math.sin(a), q))
    fs = [(i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]; return mesh(vs, fs)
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
GAUZE = {1: ((.90, .88, .84), (.72, .68, .60), .1), 2: ((.74, .69, .60), (.36, .28, .20), .60), 3: ((.64, .56, .45), (.25, .18, .12), .85), 4: ((.54, .45, .34), (.17, .12, .08), 1.08)}
DIRT = {0: 0., 1: .24, 2: .46, 3: .60, 4: .72}   # how much of him is dirty
def basis(d, x=None): return d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
class Wear:
    def __init__(s, h, c, mirror=False):
        s.h, s.c, s.lv, s.mi = h, c, None, -1 if mirror else 1; N = h.name; s.all = []; HD, TE = h.head.pass_index, h.tee.pass_index; B, F = N + 'B', N + 'F'; mud, sk = (.120, .080, .050), (.215, .155, .105); far = lambda k, a: a if k == 'n' else tuple(.8 * q for q in a)
        s.lim = [(h.arm[k], 'arm', k) for k in 'nf'] + [(h.leg[k], 'leg', k) for k in 'nf'] + [(h.slv[k], 'slv', k) for k in h.slv] + [(h.sho[k], 'sho', k) for k in h.sho] + [(h.foot[k], 'foot', k) for k in 'nf']; s.obj = [h.head, h.neck.o, h.tee, h.hand['n'], h.hand['f']] + [q[0].o for q in s.lim]
        for o, nm, k in s.lim: b = {'arm': B if k == 'n' else F, 'leg': B if k == 'n' else F, 'slv': N + 'slv' + k, 'sho': N + 'sh' + k, 'foot': N + 'shoe' + k}[nm]; o.o.data.materials[0] = grime(b, b + 'w', 'limb', far(k, sk if nm in ('arm', 'leg') else mud), .88 if nm != 'sho' else .6); o.o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
        h.tee.data.materials[0] = grime(N + 'tee', N + 'teew', 'tee', mud, .90); h.head.data.materials[0] = grime(B, B + 'h', 'head', sk, .62); h.hand['n'].data.materials[0] = h.head.data.materials[0]; h.hand['f'].data.materials[0] = grime(F, F + 'h', 'head', far('f', sk), .62); s.shirt = {0: h.tee.data, 3: rags(.17), 4: rags(.30, 7)}; [s.shirt[k].materials.append(h.tee.data.materials[0]) for k in (3, 4)]
        s.G = {k: cloth_('gauze%d' % k, *v) for k, v in GAUZE.items()}; bl, bd = stain('wblood', (.44, .008, .010), .98, .30, 3.4), stain('wblood2', (.165, .012, .010), .94, .65, 4.5); raw = stain('wraw', (.60, .055, .045), .88, .5, 5.); br0, br1, br2 = stain('wbruise0', (.50, .42, .12), .46, .7, 2.), stain('wbruise', (.34, .07, .27), .80, .7, 2.2), stain('wbruise2', (.085, .018, .11), .92, .7, 2.4); pl, pd = plain('wplast', (.78, .46, .27), .6), plain('wplast2', (.90, .72, .54), .8); run, dry = plain('wrun', (.40, .006, .008), .22), plain('wdry', (.150, .012, .010), .6)
        skin = plain(N + 'bare', (.80, .72, .66), .6)
        def add(me, m, idx, lo, hi=9): o = new(me, m, c, idx); o.data.shade_smooth(); s.all.append((o, lo, hi)); return o
        # ---- head: (object, how far to his left, how high, turn). A stain keeps the ink number of what it sits on, or 999, so no line is drawn round it
        b1, b2, kn = fid(), fid(), fid(); s.head = [(add(disc(on_ball(a, b, 1.007 + .002 * n_), sd, rg), m, HD, lo, hi), az, el, tw) for n_, (m, az, el, a, b, sd, rg, tw, lo, hi) in enumerate((
            (br0, .52, -.20, .50, .40, 3, .10, .2, 3, 9), (br1, .50, -.18, .41, .32, 3, .12, .2, 3, 9), (br2, .47, -.14, .29, .20, 5, .14, .1, 3, 9)))]
        s.head += [(add(drip(.036, .56, 1.018), run, 999, 3, 3), .20, .16, -.08), (add(drip(.044, .74, 1.018), dry, 999, 4), .18, .16, -.08), (add(drip(.028, .40, 1.018, 8), dry, 999, 4), -.02, .16, .06)]   # blood that ran out under the bandage, red first, dry later
        s.band = [add(band(.46, .02, 0., .180), s.G[1], b1, 1), add(band(.31, .18, 1.1 * s.mi, .130, 1.045, rag=.06), s.G[1], b2, 1)]
        s.spot = [(add(disc(on_ball(a, a * .72, 1.056 + .003 * j), sd, .16), m, 999, lo, hi), az, el, 0.) for j, (m, az, el, a, sd, lo, hi) in enumerate(((bl, .30, .42, .23, 3, 1, 1), (bl, .30, .42, .30, 3, 2, 2), (bl, .30, .41, .42, 4, 3, 3), (bd, .32, .40, .52, 4, 4, 9), (bl, .28, .41, .24, 7, 4, 9)))]; s.head += s.spot
        def strip(az, el, tw, lo, a=.30, b=.105): i = fid(); s.head += [(add(disc(on_ball(a, b, 1.020), 2, 0, 5, soft=False), pl, i, lo), az, el, tw), (add(disc(on_ball(a * .30, b * .72, 1.026), 2, 0, 6, soft=False), pd, 999, lo), az, el, tw)]
        strip(-.50, -.16, .55, 3); strip(-.50, -.16, -.75, 4)
        s.knot = add(disc(lambda x, y: (x, y, .55 * (1 - x * x - y * y) if x * x + y * y < 1 else 0), 2, .1, soft=False), s.G[1], kn, 1); ti = fid(); s.tail = [Ribbon(c, s.G[1], ti) for _ in range(2)]; [s.all.append((q.o, 1, 9)) for q in s.tail]
        # ---- shirt: blood from the head, and holes with the skin behind them
        s.tee = [add(disc(on_tee(az, z, da, dz, 1.015 + .002 * n_), sd, .16), m, TE, lo, hi) for n_, (m, az, z, da, dz, sd, lo, hi) in enumerate(((bl, .40, .80, .30, .09, 11, 3, 3), (bd, .38, .78, .44, .14, 11, 4, 9), (bl, .22, .60, .13, .055, 12, 3, 3), (bd, .20, .58, .18, .07, 12, 4, 9), (bd, .62, .44, .12, .05, 13, 4, 9)))]
        for az, z, da, dz, tw, sd, lo in ((-.34, .30, .24, .20, .5, 21, 3), (.72, .60, .22, .24, -.45, 22, 3), (.30, .10, .20, .17, -.7, 23, 4), (1.6, .36, .26, .22, .4, 24, 4), (-1.5, .55, .26, .24, -.4, 25, 3), (2.7, .50, .30, .26, .5, 26, 4)):   # long rips, the skin under them grazed
            i = fid(); s.tee.append(add(disc(on_tee(az, z, da, dz, 1.035, tw), sd, .10, 0, .42, False, 4, 26), skin, i, lo)); s.tee.append(add(disc(on_tee(az, z, da * .42, dz * .72, 1.048, tw + .25), sd, .2), raw, i, lo))
        # ---- hands and knees
        i, j = fid(), fid(); s.wrap = [add(ball(), s.G[2], i, 2), add(band(.30, -.35, .4, .26, 1.115, rag=.05), s.G[2], j, 2), add(band(-.55, .35, 1.9, .22, 1.105, rag=.05, seed=5), s.G[2], fid(), 2), add(band(.12, -.12, .7, .30, 1.090, rag=.05, seed=6), s.G[2], fid(), 2)]; s.wrist = add(mesh(*(lambda n: ([(math.cos(TAU * k / n) * r_, math.sin(TAU * k / n) * r_, z_) for z_, r_ in ((0, .96), (0, 1), (1, 1), (1, .96)) for k in range(n)], [(j_ * n + k, j_ * n + (k + 1) % n, (j_ + 1) * n + (k + 1) % n, (j_ + 1) * n + k) for j_ in range(3) for k in range(n)]))(24)), s.G[2], i, 2)
        s.wb = [add(disc(on_ball(.60, .42, 1.128), 5, .16), bl, 999, 3), add(disc(on_ball(.40, .30, 1.132), 8, .16), bd, 999, 4)]; s.raw = {k: [add(disc(on_ball(.80, .56, 1.012), 5 + n_, .18), raw, -1, 1), add(disc(on_ball(.42, .30, 1.018), 9 + n_, .18), bd, -1, 2)] for n_, k in enumerate('LR')}
        i = fid(); s.hp = [add(disc(on_ball(.62, .22, 1.035), 2, 0, 5, soft=False), pl, i, 2), add(disc(on_ball(.20, .16, 1.050), 2, 0, 6, soft=False), pd, 999, 2)]; i = fid(); s.kp = [add(disc(on_tube(1.15, .46, 1.045), 2, 0, 5, soft=False), pl, i, 2), add(disc(on_tube(.36, .33, 1.06), 2, 0, 6, soft=False), pd, 999, 2)]
        s.Rn = {id(q[0]): (lambda n: (n, 6 if q[0].n == 2 else 6 + 1 + 3))(len(q[0].o.data.vertices) // 24) for q in s.lim}
    def rest(s, L, e, off, side):
        """where every point of a limb sits on his body: x to the front, y to his left, z along the limb from the elbow or knee (metres). Dirt and scrapes hang on this, so they never swim"""
        n, k = s.Rn[id(L)]; co = np.empty(n * 24 * 3, np.float32); L.o.data.vertices.foreach_get('co', co); co = co.reshape(n, 24, 3); C = co.mean(1); z = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; z -= z[k]; t = V(C[min(n - 1, 8)] - C[5]).normalized(); a = t.cross(side); a = a.normalized() if a.length > 1e-3 else t.orthogonal(); b = t.cross(a); q = co[7] - C[7]; r = max(1e-5, np.linalg.norm(q[0])); ca, sa = q @ np.array(a) / r * .054, q @ np.array(b) / r * .054
        w = np.empty((n, 24, 3), np.float32); w[..., 0] = ca + off; w[..., 1] = sa; w[..., 2] = z[:, None]; return w
    def put(s, lv, yaw, nod=0., t=0., wind=(0, 0, 0), tails=None, wet=0., fresh=None, wrap=None, bleed=1., mud=None, left=None):
        h, J = s.h, s.h.J; sc, R = h.sc, h.R; f = V((math.cos(yaw), math.sin(yaw), 0)); side = V((-f.y, f.x, 0)); flip = f.x < 0; L, Q = ('n', 'f') if flip == (s.mi > 0) else ('f', 'n'); L, Q = (left, 'nf'['fn'.index(left)]) if left else (L, Q); nm = dict(L=L, R=Q); mi = s.mi; T = Matrix.Translation; rot = basis   # left = 'n' or 'f': which of his arms is the left one, when he was posed facing +x and turned afterwards (on the bike)
        if lv != s.lv:
            s.lv = lv; [setattr(o, 'hide_render', not lo <= lv <= hi) for o, lo, hi in s.all]; h.tee.data = s.shirt[4 if lv >= 4 else 3 if lv >= 3 else 0]
            if lv:
                for o in s.band + [s.knot] + [q.o for q in s.tail] + s.wrap + [s.wrist]: o.data.materials[0] = s.G[max(1, min(4, lv))]
        for o in s.obj: o['dirt'] = DIRT.get(lv, 1.) if mud is None else mud; o['wet'] = float(wet); o['cut'] = 0.; o.update_tag()
        for k in 'LR': h.leg[nm[k]].o['cut'] = float(lv >= (1 if k == 'L' else 3)); h.arm[nm[k]].o['cut'] = float(lv >= (4 if k == 'L' else 3))
        for i, (o, n_, k) in enumerate(s.lim):
            w = s.rest(o, None, 0., side)
            if n_ in ('slv', 'sho', 'foot'): w[..., 0] += 3 + 2 * 'slv sho foot'.split().index(n_)
            if (k == L): w[..., 1] += 0.; w[..., 0] += 0.
            o.o.data.attributes['rest'].data.foreach_set('vector', w.ravel())
        H = V(J['head']); up = (H - J['neck']).normalized(); fw = f - up * f.dot(up); fw = fw.normalized() if fw.length > 1e-3 else V((0, 0, -1)); lf = up.cross(fw); MH = T(H) @ Matrix((fw, lf, up)).transposed().to_4x4() @ Matrix.Scale(.155 * sc, 4); sy = lambda az, el: V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        if h.sm is None: h.head.matrix_world = MH   # a ball looks the same turned, but the dirt on it has to turn with him
        if V(h.tee.matrix_world.col[0][:3]).dot(f) < 0: h.tee.matrix_world = h.tee.matrix_world @ Matrix.Diagonal((-1, -1, 1, 1))
        if not lv: return
        for k in 'LR':   # the ink number follows the hand, near and far change places when he turns
            for o in s.raw[k]: o.pass_index = h.hand[nm[k]].pass_index
        for o, az, el, tw in s.head: az, tw = az * mi, tw * mi; d = sy(az, el); x = V((-math.sin(az), math.cos(az), 0)); y = d.cross(x); o.matrix_world = MH @ Matrix((x, y, d)).transposed().to_4x4() @ Matrix.Rotation(tw, 4, 'Z')
        for o in s.band: o.matrix_world = MH
        if fresh is not None and lv == 1: s.spot[0][0].matrix_world = s.spot[0][0].matrix_world @ Matrix.Diagonal((max(.02, fresh), max(.02, fresh), 1, 1))
        # the knot sits behind his right ear, the two ends hang from it, swing with him and stream in the wind
        kd = sy(-2.25 * mi, .10); K = MH @ (kd * 1.07); x = V((-kd.y, kd.x, 0)).normalized(); s.knot.matrix_world = MH @ T(kd * 1.03) @ Matrix((x, kd.cross(x), kd)).transposed().to_4x4() @ Matrix.Diagonal((.20, .16, .18, 1)); cam = bpy.context.scene.camera; face = (V(cam.matrix_world.translation) - H).normalized() if cam else V((0, -1, 0)); w = V(wind); out = (MH.to_3x3() @ kd).normalized()
        for j, q in enumerate(s.tail):
            if tails: E = V(tails[j]); S0 = MH @ (sy((1.35, -1.35)[j] * mi, .10) * 1.04); P = [S0.lerp(E, i / 12) - V((0, 0, .010 * math.sin(math.pi * i / 12))) for i in range(13)]
            else:
                p = K - face * .012 * j; P = [p.copy()]; Ln = (.31, .22)[j] * sc / 12
                for i in range(12): e = i / 12; d = V((0, 0, -1)) * (1 - .55 * math.exp(-e * 5)) + out * (1.05 * math.exp(-e * 4) + .16 * j) + w * (.35 + e) + V((math.sin(t * 9 + j * 2 - e * 5), math.cos(t * 7.3 + j - e * 4), .4 * math.sin(t * 11 - e * 6 + j))) * (.05 + .30 * min(1.4, w.length)) * e; p = p + d.normalized() * Ln; P.append(p.copy())
            q.put(P, .0265 * sc, face)
        [setattr(o, 'matrix_world', h.tee.matrix_world) for o in s.tee]
        if h.slv and lv >= 3: Mi = h.slv[L].o.matrix_basis.inverted(); h.slv[L].put([Mi @ J[L + 's'], Mi @ J[L + 's'].lerp(J[L + 'e'], .13 if lv >= 4 else .33)], R * 1.36)   # torn off, only the seam is left. On the bike the skins hang on the bike's matrix (rigid()): without Mi the sleeve flew next to his hand like an orange ball
        cd = face; ra = R * 1.42; wr = lv >= 2 if wrap is None else wrap; [setattr(o, 'hide_render', not wr) for o in s.wrap + [s.wrist]]; [setattr(o, 'hide_render', not (wr and lv >= lo)) for o, lo in zip(s.wb, (3, 4))]
        for k in 'LR':
            q = nm[k]; a, u = V(J[q + 'h']), (V(J[q + 'h']) - V(J[q + 'e'])).normalized(); d = (u * .55 + cd * .75 + V((0, 0, .35))).normalized(); h.hand[q].matrix_world = T(a) @ rot(u) @ Matrix.Scale(ra, 4)
            if k == 'L':
                Mw = T(a) @ rot(u) @ Matrix.Scale(ra, 4); s.wrap[0].matrix_world = Mw @ Matrix.Scale(1.06, 4); [setattr(o, 'matrix_world', Mw) for o in s.wrap[1:3]]; s.wrap[3].matrix_world = Mw @ Matrix.Rotation(1.25, 4, 'X')   # the last turn runs over the knuckles
                along(s.wrist, a - u * .135 * sc, a - u * .050 * sc, R * 1.16); [setattr(o, 'matrix_world', T(a) @ rot((u * z + cd * .9 + V((0, 0, g_))).normalized()) @ Matrix.Scale(ra, 4)) for o, z, g_ in zip(s.wb, (.45, .45), (.25, .25))]; [setattr(o, 'matrix_world', o.matrix_world @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Diagonal((bleed, bleed, 1, 1))) for o in s.wb if bleed != 1.]
            else: e = (cd * .85 + V((0, 0, .12)) - u * .30).normalized(); [setattr(o, 'matrix_world', T(a) @ rot(e) @ Matrix.Rotation(.5, 4, 'Z') @ Matrix.Scale(ra, 4)) for o in s.hp]
            hide = k == 'L' and wr; [setattr(o, 'hide_render', hide or lv < lo) for o, lo in zip(s.raw[k], (1, 2))]; [setattr(o, 'matrix_world', T(a) @ rot(d) @ Matrix.Rotation(.3, 4, 'Z') @ Matrix.Scale(ra, 4)) for o in s.raw[k]]
            if k == 'R':   # plaster on the right shin, below the knee, where the leg is straight
                Kn, F_ = V(J[q + 'k']), V(J[q + 'f']); y = (Kn - F_).normalized(); z = f * .6 + cd; z = (z - y * z.dot(y)).normalized(); x = y.cross(z); M = T(Kn.lerp(F_, .30)) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(0., 4, 'Z') @ Matrix.Scale(R, 4); [setattr(o, 'matrix_world', M) for o in s.kp]
