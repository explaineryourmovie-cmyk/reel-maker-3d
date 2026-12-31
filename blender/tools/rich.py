"""Rich surfaces, props and weather for stickfig reels (2026-12-22, DID YOU EAT?). The person's rule: nothing may look like a block, every surface has age and detail.
Everything is made here from nodes and Pillow drawings, no downloads. Import after propkit: `from rich import *`.
Surfaces   wood paint brick wet metal glass gloss cloth paper -> material by name (register them BEFORE room() so the set uses them)
Shapes     Batch (hundreds of soft-edged pieces in one object), rbox, sheet (hanging cloth), card (picture with uv)
Places     sky, block (a building front with real windows, balconies, pipes, a shop), city
Things     ramen noodle_pack beer plate2 cutlery roast lamp_cord radiator bed boots
Weather    Rain: every drop falls, lands, throws a crown and leaves a ring. burst() = one big splash. All from time, so frames can render in any order"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
import stickfig, stick_stage
from stickfig import new, nid, along, at, tube, ball, lathe, MATS, D
from stick_stage import light
V = Vector; FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
# ---------- node helper ----------
class G:
    def __init__(s, name, col, rough=.6, spec=.4, emit=0.0):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.T = s.m.node_tree; s.b = s.T.nodes['Principled BSDF']; s.set('Base Color', (*col, 1)); s.set('Roughness', rough); s.set('Specular IOR Level', spec); s.set('Emission Color', (*col, 1)); s.set('Emission Strength', emit); MATS[name] = s.m
    def set(s, k, v):
        i = s.b.inputs[k]
        if hasattr(v, 'links'): s.T.links.new(v, i)
        else: i.default_value = v
    def n(s, t, **p):
        n = s.T.nodes.new('ShaderNode' + t); [setattr(n, a, v) for a, v in p.items()]; return n
    def put(s, n, k, v):
        if hasattr(v, 'links'): s.T.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    def m_(s, op, a, b=0.0): n = s.n('Math', operation=op); s.put(n, 0, a); s.put(n, 1, b); return n.outputs[0]
    def add(s, a, b): return s.m_('ADD', a, b)
    def mul(s, a, b): return s.m_('MULTIPLY', a, b)
    def pos(s, world=False): return s.n('NewGeometry').outputs['Position'] if world else s.n('TexCoord').outputs['Object']
    def sep(s, v): n = s.n('SeparateXYZ'); s.put(n, 0, v); return n.outputs
    def vec(s, x, y, z): n = s.n('CombineXYZ'); [s.put(n, i, v) for i, v in enumerate((x, y, z))]; return n.outputs[0]
    def scale(s, v, k, rot=(0, 0, 0)): n = s.n('Mapping'); s.put(n, 'Vector', v); n.inputs['Scale'].default_value = k; n.inputs['Rotation'].default_value = rot; return n.outputs[0]
    def noise(s, v, sc=1.0, det=3, ro=.55, dist=0.0): n = s.n('TexNoise'); s.put(n, 'Vector', v); [n.inputs[a].__setattr__('default_value', b) for a, b in (('Scale', sc), ('Detail', det), ('Roughness', ro), ('Distortion', dist))]; return n.outputs[0]
    def edge(s, v, sc): n = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); s.put(n, 'Vector', v); n.inputs['Scale'].default_value = sc; return n.outputs['Distance']
    def cell(s, v, sc): n = s.n('TexVoronoi'); s.put(n, 'Vector', v); n.inputs['Scale'].default_value = sc; return n.outputs['Distance']
    def rnd(s, v): n = s.n('TexWhiteNoise', noise_dimensions='3D'); s.put(n, 'Vector', v); return n.outputs['Value']
    def ramp(s, x, a, b): n = s.n('MapRange', interpolation_type='SMOOTHSTEP'); s.put(n, 0, x); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def mix(s, f, a, b):
        n = s.n('Mix', data_type='RGBA'); s.put(n, 'Factor', f); I = [i for i in n.inputs if i.type == 'RGBA']
        for i, v in zip(I, (a, b)):
            if hasattr(v, 'links'): s.T.links.new(v, i)
            else: i.default_value = (*v, 1)
        return next(o for o in n.outputs if o.type == 'RGBA')
    def bump(s, h, k=.4, dist=.01, prev=None):
        n = s.n('Bump'); n.inputs['Strength'].default_value = k; n.inputs['Distance'].default_value = dist; s.put(n, 'Height', h)
        if prev is not None: s.put(n, 'Normal', prev)
        s.T.links.new(n.outputs[0], s.b.inputs['Normal']); return n.outputs[0]
    def scratches(s, v, n=3, w=.012, amount=.5):
        """thin long scratches in a few directions, only in some areas"""
        out = 0.0
        for k in range(n):
            q = s.scale(v, (1.1, 1.1, 1.1), (0, .5 + k * 1.1, .4 + k * .9)); q = s.scale(q, (15 + 5 * k, 7, 3.2)); e = s.m_('LESS_THAN', s.edge(q, 1.0), w * .55); on = s.ramp(s.noise(s.scale(v, (1, 1, 1)), 4.1 + k * 1.7, 2), .74 - .12 * amount, .78 - .12 * amount); out = s.m_('MAXIMUM', out, s.mul(e, on))
        return out
def mul(c, k): return tuple(min(1, x * k) for x in c)
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def cached(f):
    def g(name, *a, **k): return MATS[name] if name in MATS else f(name, *a, **k)
    g.__doc__ = f.__doc__; return g
# ---------- surfaces ----------
@cached
def wood(name, col, ax=0, world=False, rough=.42, worn=.6, plank=0.0, across=1):
    """grain along axis ax, knots, scratches, pale worn patches. plank > 0: boards of that width across axis `across`"""
    g = G(name, col, rough, .45); v = g.pos(world); S = g.sep(v); t = [S[0], S[1], S[2]]
    if plank:
        i = g.m_('FLOOR', g.m_('DIVIDE', t[across], plank)); r1 = g.rnd(g.vec(i, 3.0, 0.0)); y = g.add(t[ax], g.mul(r1, 1.9)); j = g.m_('FLOOR', g.m_('DIVIDE', y, 1.5)); r = g.rnd(g.vec(i, j, 1.0)); fx = g.m_('FRACT', g.m_('DIVIDE', t[across], plank)); fy = g.m_('FRACT', g.m_('DIVIDE', y, 1.5))
        gap = g.m_('MAXIMUM', g.m_('GREATER_THAN', g.m_('ABSOLUTE', g.add(fx, -.5)), .5 - .006 / plank), g.m_('LESS_THAN', fy, .006)); v = g.vec(*[g.add(q, g.mul(r, 7.0 + k)) for k, q in enumerate(t)])
    k = [26.0, 26.0, 26.0]; k[ax] = 1.6; f = g.noise(g.scale(v, k), 1.0, 5, .62, .6); k2 = [7.0, 7.0, 7.0]; k2[ax] = .55; w = g.noise(g.scale(v, k2), 1.0, 2, .5, 1.6); ring = g.m_('ABSOLUTE', g.m_('SINE', g.mul(w, 26.0)))
    h = g.add(g.mul(f, .65), g.mul(ring, .35)); c = g.mix(g.ramp(h, .2, .8), mul(col, .5), mul(col, 1.45)); kn = [3.0, 3.0, 3.0]; kn[ax] = 1.1; c = g.mix(g.mul(g.ramp(g.cell(g.scale(v, kn), 1.0), .16, .05), .8), c, mul(col, .28))
    if plank: c = g.mix(g.mul(g.ramp(r, .2, 1.0), .45), c, mul(col, .45)); c = g.mix(gap, c, mul(col, .12))
    wr = g.ramp(g.noise(g.pos(world), 2.3, 4), .56, .72); c = g.mix(g.mul(wr, .4 * worn), c, lerp(mul(col, 1.7), (.5, .45, .4), .4)); sc = g.scratches(g.pos(world), 3, .014, worn); c = g.mix(g.mul(sc, .4), c, lerp(mul(col, 2.0), (.6, .55, .5), .3))
    g.set('Base Color', c); g.set('Roughness', g.add(g.mul(f, .3), g.add(g.mul(wr, .25), rough - .15))); hh = g.add(g.mul(h, .5), g.mul(sc, -.8)); hh = g.add(hh, g.mul(gap, -2.0)) if plank else hh; g.bump(hh, .45, .006); return g.m
@cached
def paint(name, col, under=(.5, .46, .4), stripe=None, leaf=None, age=.6, world=True, low=None):
    """painted or papered wall: uneven tone, cracks, places where the paint has come off, water stains, dirt near the floor, scuffs. low = second colour below .95 m"""
    g = G(name, col, .85, .25); v = g.pos(world); X, Y, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 1.1, 4), mul(col, .72), mul(col, 1.28))
    if stripe:
        fx = g.m_('FRACT', g.m_('DIVIDE', X, .3)); st = g.m_('GREATER_THAN', fx, .5); c = g.mix(g.mul(st, .55), c, stripe); ln = g.m_('LESS_THAN', g.m_('ABSOLUTE', g.add(g.m_('FRACT', g.m_('DIVIDE', X, .15)), -.5)), .035); c = g.mix(g.mul(ln, .5), c, mul(stripe, 1.7))
        lx = g.mul(g.add(g.m_('FRACT', g.m_('DIVIDE', g.add(X, .075), .3)), -.5), .3); zz = g.m_('FRACT', g.m_('DIVIDE', Z, .26)); lz = g.mul(g.add(zz, -.5), .26); d = g.m_('SQRT', g.add(g.mul(lx, lx), g.mul(lz, lz))); an = g.m_('ARCTAN2', lz, lx); pet = g.add(.022, g.mul(g.m_('ABSOLUTE', g.m_('COSINE', g.mul(an, 2.5))), .024)); c = g.mix(g.mul(g.m_('LESS_THAN', d, pet), .75), c, leaf or mul(stripe, 2.2)); c = g.mix(g.m_('LESS_THAN', d, .011), c, mul(col, .5))
    wv = g.noise(v, 6.0, 3); q = g.vec(g.add(X, g.mul(wv, .16)), Y, g.add(Z, g.mul(g.noise(v, 5.0, 3), .16))); on = g.ramp(g.noise(v, .9, 2), .56 - .06 * age, .64); cr = g.mul(g.m_('LESS_THAN', g.edge(q, 1.5), .0055), on)
    pn = g.noise(v, 1.7, 6, .62, .3); off = g.m_('GREATER_THAN', pn, .735 - .06 * age); rim = g.mul(g.m_('GREATER_THAN', pn, .722 - .06 * age), g.m_('SUBTRACT', 1.0, off)); st2 = g.noise(g.vec(X, Y, g.mul(Z, .35)), 1.3, 4); ring = g.m_('ABSOLUTE', g.add(st2, -.56)); c = g.mix(g.mul(g.ramp(st2, .54, .66), .3 * age), c, lerp(mul(col, .55), (.2, .13, .05), .5)); c = g.mix(g.mul(g.ramp(ring, .012, .002), .3 * age), c, mul(col, .4))
    c = g.mix(g.mul(rim, .6), c, mul(col, 1.7)); c = g.mix(off, c, g.mix(g.noise(v, 14.0, 4), mul(under, .6), mul(under, 1.15))); c = g.mix(g.mul(cr, .85), c, mul(col, .16)); dirt = g.mul(g.ramp(Z, .75, .05), g.ramp(g.noise(v, 3.5, 4), .3, .7)); c = g.mix(g.mul(dirt, .55), c, mul(col, .3))
    sc = g.mul(g.scratches(v, 2, .012, .5), g.ramp(Z, 1.6, .6)); c = g.mix(g.mul(sc, .5), c, mul(col, 1.9)); g.set('Base Color', c); g.set('Roughness', g.add(.55, g.mul(g.noise(v, 8.0), .5))); g.bump(g.add(g.add(g.mul(g.noise(v, 40.0, 3), .12), g.mul(off, -.7)), g.mul(cr, -.9)), .5, .008); return g.m
@cached
def brick(name, col, mortar=(.3, .27, .27), w=.26, h=.085, world=True, wet=0.0):
    g = G(name, col, .8, .35); v = g.pos(world); X, Y, Z = g.sep(v)[:3]; X = g.add(X, Y); i = g.m_('FLOOR', g.m_('DIVIDE', Z, h)); x = g.add(X, g.mul(g.m_('MODULO', g.m_('ABSOLUTE', i), 2.0), w / 2)); j = g.m_('FLOOR', g.m_('DIVIDE', x, w)); r = g.rnd(g.vec(i, j, 0.0)); r2 = g.rnd(g.vec(i, j, 5.0)); nz = g.mul(g.add(g.noise(v, 30.0, 3), -.5), .006)
    fx = g.mul(g.m_('FRACT', g.m_('DIVIDE', x, w)), w); fz = g.mul(g.m_('FRACT', g.m_('DIVIDE', Z, h)), h); dx = g.m_('MINIMUM', fx, g.m_('SUBTRACT', w, fx)); dz = g.m_('MINIMUM', fz, g.m_('SUBTRACT', h, fz)); d = g.add(g.m_('MINIMUM', dx, dz), nz); face = g.ramp(d, .004, .009)
    c = g.mix(r, mul(col, .55), mul(col, 1.45)); c = g.mix(g.mul(g.m_('GREATER_THAN', r2, .88), .6), c, lerp(col, (.08, .06, .07), .7)); c = g.mix(g.mul(g.noise(v, 22.0, 4), .5), c, mul(col, .6)); c = g.mix(face, mul(mortar, .8), c); st = g.noise(g.vec(X, 0.0, g.mul(Z, .3)), 1.2, 4); c = g.mix(g.mul(g.ramp(st, .5, .75), .55), c, mul(col, .3)); g.set('Base Color', c); g.set('Roughness', .85 - .5 * wet); g.bump(g.add(face, g.mul(g.noise(v, 45.0, 3), .3)), .6, .012); return g.m
@cached
def wet(name, col=(.035, .04, .06), puddle=.52):
    """rainy street: grains of asphalt, deep mirror puddles with a soft edge, cracks"""
    g = G(name, col, .4, .6); v = g.pos(True); p = g.ramp(g.noise(v, .55, 4, .5, .4), puddle - .035, puddle + .03); gr = g.noise(v, 95.0, 2); cr = g.mul(g.m_('LESS_THAN', g.edge(g.scale(v, (1, 1, 1)), .8), .008), 1.0)
    c = g.mix(gr, mul(col, .45), mul(col, 1.35)); c = g.mix(g.mul(cr, .7), c, mul(col, .15)); g.set('Base Color', g.mix(p, c, mul(col, .35))); g.set('Roughness', g.mix(p, (.36,) * 3, (.03,) * 3)); g.set('Coat Weight', g.mul(p, 1.0)); g.set('Coat Roughness', .02); h = g.add(g.mul(g.mul(gr, .5), g.m_('SUBTRACT', 1.0, p)), g.mul(g.noise(v, 7.0, 1), g.mul(p, .22))); g.bump(h, .35, .012); return g.m
@cached
def metal(name, col, rough=.3, rust=.3):
    g = G(name, col, rough, .5); g.set('Metallic', .85); v = g.pos(); r = g.ramp(g.noise(v, 9.0, 5), .72 - .25 * rust, .8 - .2 * rust); sc = g.scratches(v, 3, .012, .8); g.set('Metallic', g.m_('SUBTRACT', .85, g.mul(r, .8))); c = g.mix(r, g.mix(g.noise(v, 14.0, 3), mul(col, .75), mul(col, 1.15)), (.2, .07, .025)); g.set('Base Color', g.mix(g.mul(sc, .5), c, mul(col, 1.7))); g.set('Roughness', g.add(rough, g.mul(r, .5))); g.bump(g.add(g.mul(r, .4), g.mul(sc, -.4)), .3, .004); return g.m
@cached
def glass(name, col, rough=.03, emit=0.0, trans=.9):
    g = G(name, col, rough, .6, emit); g.set('Transmission Weight', trans); g.set('IOR', 1.45); g.set('Coat Weight', .6); g.set('Coat Roughness', .02); return g.m
@cached
def gloss(name, col, rough=.12, emit=0.0, sss=0.0, bumps=0.0, var=.25, coat=.6):
    """glazed, plastic or wet food surface"""
    g = G(name, col, rough, .5, emit); g.set('Coat Weight', coat); g.set('Coat Roughness', .06); v = g.pos(); g.set('Base Color', g.mix(g.noise(v, 16.0, 4), mul(col, 1 - var), mul(col, 1 + var)))
    if sss: g.set('Subsurface Weight', sss); g.set('Subsurface Radius', (.02, .01, .004)); g.set('Subsurface Scale', .4)
    if bumps: g.bump(g.add(g.noise(v, 60.0, 4), g.mul(g.cell(v, 130.0), .6)), bumps, .004)
    return g.m
@cached
def cloth(name, col, pat=None, world=False):
    """woven fabric, optional check pattern colour"""
    g = G(name, col, .95, .1); v = g.pos(world); X, Y, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 5.0, 4), mul(col, .65), mul(col, 1.3)); wv = g.mul(g.m_('SINE', g.mul(X, 900.0)), g.m_('SINE', g.mul(g.add(Z, Y), 900.0)))
    if pat:
        for q in (X, g.add(Y, Z)): c = g.mix(g.mul(g.m_('LESS_THAN', g.m_('FRACT', g.m_('DIVIDE', q, .13)), .38), .5), c, pat)
    g.set('Base Color', c); g.set('Sheen Weight', .3); g.bump(g.add(g.mul(wv, .25), g.noise(v, 9.0, 3)), .3, .006); return g.m
# ---------- pictures ----------
def F_(n, z):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, n), int(z))
def picture(name, im, rough=.7, emit=0.0, coat=0.0):
    """Pillow image -> material (use with card or any mesh with uv)"""
    import numpy as np
    if name in MATS: return MATS[name]
    im = im.convert('RGBA').transpose(1); I = bpy.data.images.get(name); I = I if I and tuple(I.size) == im.size else bpy.data.images.new(name, *im.size); I.pixels.foreach_set((np.asarray(im, np.float32) / 255).ravel()); I.pack()
    g = G(name, (1, 1, 1), rough, .3, emit); t = g.n('TexImage', image=I); g.set('Base Color', t.outputs[0]); g.set('Emission Color', t.outputs[0]); g.set('Coat Weight', coat); return g.m
def card(c, p, w, h, m, rot=(0, 0, 0), idx=None, curl=0.0):
    """picture facing the camera (-y). curl bends the free lower corner like real paper"""
    n = 6; vs = [((i / n - .5) * w, -curl * w * ((i / n) * (1 - j / n)) ** 2, (j / n - .5) * h) for j in range(n + 1) for i in range(n + 1)]; fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new('card'); me.from_pydata(vs, [], fs); U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % (n + 1)) / n, (l.vertex_index // (n + 1)) / n)) for l in me.loops]; me.shade_smooth()
    o = bpy.data.objects.new('card', me); me.materials.append(m); o.location = p; o.rotation_euler = rot; o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
# ---------- shapes ----------
def cbox(c0, s, r, rot=None):
    """box with cut edges: 24 points, so every edge catches the light"""
    h = [abs(x) / 2 for x in s]; r = min(r, min(h) * .6); vs, ix = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a in range(3): q = [sg * (h[k] - (0 if k == a else r)) for k, sg in enumerate((sx, sy, sz))]; ix[(sx, sy, sz, a)] = len(vs); vs.append(V(q))
    fs = []
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        for sg in (-1, 1):
            f = []
            for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[a], k[b], k[d] = sg, u, w; f.append(ix[(*k, a)])
            fs.append(f if sg > 0 else f[::-1])
        for u in (-1, 1):
            for w in (-1, 1):
                k0 = [0, 0, 0]; k0[a], k0[b], k0[d] = -1, u, w; k1 = list(k0); k1[a] = 1; f = [ix[(*k0, b)], ix[(*k1, b)], ix[(*k1, d)], ix[(*k0, d)]]; fs.append(f if u * w > 0 else f[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): f = [ix[(sx, sy, sz, a)] for a in range(3)]; fs.append(f if sx * sy * sz > 0 else f[::-1])
    M = Euler(rot).to_matrix() if rot else None; return [(M @ v if M else v) + V(c0) for v in vs], fs
def rbox(c0, s, m, c, rot=(0, 0, 0), idx=None, r=.012):
    vs, fs = cbox((0, 0, 0), s, r); me = bpy.data.meshes.new('rb'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('rb', me); me.materials.append(m); o.location = c0; o.rotation_euler = rot; o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
class Batch:
    """many pieces, one object: b = Batch(c); b.box(...); b.tube(...); b.done()"""
    def __init__(s, c, idx=None): s.c, s.idx, s.v, s.f, s.mi, s.sm, s.m = c, idx, [], [], [], [], []
    def _a(s, vs, fs, m, sm):
        if m not in s.m: s.m.append(m)
        o = len(s.v); s.v += vs; s.f += [[i + o for i in f] for f in fs]; s.mi += [s.m.index(m)] * len(fs); s.sm += [sm] * len(fs)
    def box(s, c0, sz, m, rot=None, r=.012): s._a(*cbox(c0, sz, r, rot), m, False)
    def tube(s, a, b, r, m, seg=10, r2=None):
        a, b = V(a), V(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix(); L = (b - a).length; r2 = r if r2 is None else r2; vs = [a + q @ V((R * math.cos(2 * math.pi * i / seg), R * math.sin(2 * math.pi * i / seg), z)) for R, z in ((r, 0), (r2, L)) for i in range(seg)]
        s._a(vs, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], m, True); s._a([], [], m, True); o = len(s.v) - 2 * seg; s.f += [list(range(o, o + seg))[::-1], list(range(o + seg, o + 2 * seg))]; s.mi += [s.m.index(m)] * 2; s.sm += [False] * 2
    def path(s, pts, r, m, seg=8): [s.tube(a, b, r, m, seg) for a, b in zip(pts, pts[1:])]
    def turn(s, p, prof, m, seg=20, rot=None):
        """lathe: prof = [(z, r)] in metres"""
        M = Euler(rot).to_matrix() if rot else Matrix.Identity(3); vs = [V(p) + M @ V((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for z, r in prof for i in range(seg)]; s._a(vs, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)], m, True)
    def blob(s, p, r, m, seg=10):
        r = r if isinstance(r, tuple) else (r,) * 3; n = seg // 2 + 1; vs = [V(p) + V((r[0] * math.sin(math.pi * j / n) * math.cos(2 * math.pi * i / seg), r[1] * math.sin(math.pi * j / n) * math.sin(2 * math.pi * i / seg), -r[2] * math.cos(math.pi * j / n))) for j in range(n + 1) for i in range(seg)]; s._a(vs, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n) for i in range(seg)], m, True)
    def done(s):
        me = bpy.data.meshes.new('batch'); me.from_pydata(s.v, [], s.f); [me.materials.append(m) for m in s.m]; me.polygons.foreach_set('material_index', s.mi); me.polygons.foreach_set('use_smooth', s.sm); me.update(); o = bpy.data.objects.new('batch', me); o.pass_index = nid() if s.idx is None else s.idx; s.c.objects.link(o); return o
def sheet(c, x0, x1, z0, z1, y, m, folds=5, amp=.05, gather=.0, seed=1, idx=None):
    """hanging cloth with real folds. gather pulls it together at half height, like a tied curtain"""
    rn = random.Random(seed); N, M = folds * 10, 26; ph = [rn.uniform(-.5, .5) for _ in range(folds + 2)]; vs = []
    for j in range(M + 1):
        w = j / M; pull = 1 - gather * math.exp(-((w - .42) / .16) ** 2)
        for i in range(N + 1): u = i / N; q = u * folds; k = int(q); a = 2 * math.pi * (q + .35 * ph[min(k, folds)]); vs.append((x0 + (x1 - x0) * u * pull, y + amp * math.sin(a) * (.45 + .55 * (1 - w)) + .012 * math.sin(a * 2.3 + w * 5), z0 + (z1 - z0) * w + .008 * math.sin(a)))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]; me = bpy.data.meshes.new('sheet'); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('sheet', me); o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
def pillow(c, p, s, m, idx=None, seed=1, wr=.02, flat=.35):
    """soft body: pillow, blanket, mattress, cloth bag"""
    rn = random.Random(seed); W = [(rn.uniform(4, 14), rn.uniform(4, 14), rn.uniform(0, 6)) for _ in range(7)]; n = 22; me = bpy.data.meshes.new('pil'); vs = []
    for j in range(n + 1):
        for i in range(2 * n):
            a, b = 2 * math.pi * i / (2 * n), math.pi * (j / n - .5); e = lambda q: math.copysign(abs(q) ** flat, q); x, y, z = e(math.cos(a)) * e(math.cos(b)), e(math.sin(a)) * e(math.cos(b)), math.sin(b); w = wr * sum(math.sin(k * x * s[0] + l * y * s[1] + o) for k, l, o in W) / 2; vs.append((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2 + (w if z > -.2 else 0)))
    fs = [(j * 2 * n + i, j * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + i) for j in range(n) for i in range(2 * n)]; me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('pil', me); o.location = p; o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
# ---------- weather ----------
import bmesh
ICO = []
class Rain:
    """every drop falls, lands, throws up a crown and leaves a ring. put(a, cx, hits): a = acting time (slow-mo slows the rain), cx = camera x, hits = body points that also splash"""
    def __init__(s, c, n=420, w=7.0, y=(-3.2, 3.4), h=6.5, seed=5, size=1.0, slant=.12):
        s.n, s.w, s.y, s.h, s.k, s.sl, s.seed = n, w, y, h, size, slant, seed; s.d = [(random.Random(seed * 1000 + i)).random() for i in range(n)]; g = G('rain', (.75, .86, 1), .04, .9, .16); g.set('Emission Color', (.6, .76, 1, 1)); g.set('Alpha', .62); g2 = G('splash', (.86, .93, 1), .03, 1.0, .13); g2.set('Emission Color', (.7, .84, 1, 1)); g2.set('Transmission Weight', .8); g2.set('IOR', 1.33); g2.set('Alpha', .5); s.o = []
        for m in (g.m, g2.m): me = bpy.data.meshes.new('rain'); o = bpy.data.objects.new('rain', me); o.pass_index = 999; me.materials.append(m); c.objects.link(o); o.visible_shadow = False; s.o.append(o)
        s.b = []
    def burst(s, p, a0, n=26, v=2.4, r=.02, spread=1.0, seed=1): s.b.append((V(p), a0, n, v, r, spread, seed))   # one big splash (a foot, a fall) at acting time a0
    @staticmethod
    def _drop(vs, fs, p, r, l, d):   # pointed drop along d
        o = len(vs); d = d.normalized(); x = d.orthogonal().normalized(); y = d.cross(x); vs.append(p - d * l * .5); vs += [p + d * l * .22 + (x * math.cos(q) + y * math.sin(q)) * r for q in (0, 1.257, 2.513, 3.77, 5.027)]; vs.append(p + d * l * .5); fs += [(o, o + 1 + (i + 1) % 5, o + 1 + i) for i in range(5)] + [(o + 6, o + 1 + i, o + 1 + (i + 1) % 5) for i in range(5)]
    @staticmethod
    def _tear(vs, fs, p, r, l, d, n=10):   # smooth round water drop with a short tail along d, for the drops you can see big
        o = len(vs); d = d.normalized(); x = d.orthogonal().normalized(); y = d.cross(x); pr = [(-l, .0), (-l * .55, .3), (-r * .75, .72), (0, 1.), (r * .55, .84), (r * .88, .48)]; vs.append(p + d * pr[0][0]); vs += [p + d * h + (x * math.cos(q) + y * math.sin(q)) * r * k for h, k in pr[1:] for q in [2 * math.pi * i / n for i in range(n)]]; vs.append(p + d * r); m = len(pr) - 1
        fs += [(o, o + 1 + (i + 1) % n, o + 1 + i) for i in range(n)] + [(o + 1 + k * n + i, o + 1 + k * n + (i + 1) % n, o + 1 + (k + 1) * n + (i + 1) % n, o + 1 + (k + 1) * n + i) for k in range(m - 1) for i in range(n)] + [(o + 1 + m * n, o + 1 + (m - 1) * n + i, o + 1 + (m - 1) * n + (i + 1) % n) for i in range(n)]
    @staticmethod
    def _ball(vs, fs, p, r):
        if not ICO: me = bpy.data.meshes.new('ico'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); ICO.extend([[v.co.copy() for v in bm.verts], [tuple(v.index for v in q.verts) for q in bm.faces]]); bm.free(); bpy.data.meshes.remove(me)
        o = len(vs); vs += [p + q * r for q in ICO[0]]; fs += [(o + i, o + j, o + k) for i, j, k in ICO[1]]
    @staticmethod
    def _ring(vs, fs, p, r, w, n=22):
        o = len(vs); vs += [p + V((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z)) for q, z in ((r - w, 0), (r, w * .5), (r + w, 0)) for i in range(n)]; fs += [(o + k * n + i, o + k * n + (i + 1) % n, o + (k + 1) * n + (i + 1) % n, o + (k + 1) * n + i) for k in (0, 1) for i in range(n)]
    def _crown(s, vs, fs, p, u, k, rn):
        """u 0-1 life of the splash"""
        n = 26; r0, r1 = k * (.014 + .034 * u), k * (.02 + .058 * u); h = k * .05 * math.sin(math.pi * min(1, u * 1.3)) * (u < .77); o = len(vs); j = [.62 + .38 * math.sin(i * 2 * math.pi * 7 / n + rn.random()) * rn.uniform(.5, 1) for i in range(n)]
        if h > .002: vs += [p + V((r0 * math.cos(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * i / n), 0)) for i in range(n)] + [p + V((r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), h * j[i])) for i in range(n)]; fs += [(o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i) for i in range(n)]
        for i in range(7): a = 2 * math.pi * (i + rn.random()) / 7; q = rn.uniform(.6, 1.25); s._ball(vs, fs, p + V((math.cos(a) * k * .15 * u * q, math.sin(a) * k * .15 * u * q, k * (.30 * q * u - .30 * u * u) + .004)), k * .0085 * rn.uniform(.6, 1.2) * (1 - .4 * u))
    fine = False   # True: close to the camera, water sheet with a thin curled lip and many small round drops instead of the cheap crown
    def _sheet(s, vs, fs, p, u, k, rn):
        n, R = 96, 7; o = len(vs); ph = [rn.uniform(0, 6.283) for _ in range(5)]; H = k * .062 * math.sin(math.pi * min(1, u ** .75)); g_ = lambda a: .60 + .13 * math.sin(5 * a + ph[0]) + .12 * math.sin(9 * a + ph[1]) + .10 * math.sin(16 * a + ph[2]) + .07 * math.sin(27 * a + ph[3])
        for j in range(R):
            q = j / (R - 1)
            for i in range(n): a = 2 * math.pi * i / n; e_ = g_(a); r = k * (.014 + .030 * u + (.012 + .030 * u) * q ** 1.8 * (.8 + .4 * e_)); vs.append(p + V((r * math.cos(a), r * math.sin(a) * .8, H * e_ * math.sin(q * 1.75) / .98)))
        fs += [(o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i) for j in range(R - 1) for i in range(n)]
        for i in range(46): a = rn.uniform(0, 6.283); q = rn.uniform(.7, 1.7); e_ = rn.uniform(.5, 1.5); t_ = u * .3; r = k * (.03 + .11 * u * q); z = H * .7 * g_(a) * (1 - u) + k * (.20 * e_ * u - .20 * u * u); s._tear(vs, fs, p + V((r * math.cos(a), r * math.sin(a) * .8, max(.003, z))), (r2 := k * .0026 * rn.uniform(.4, 1.5)), r2 * 1.5, V((math.cos(a) * q, math.sin(a) * q, e_ - 2 * u)), 14)
    def put(s, a, cx=0.0, hits=(), on=1.0):
        A, Af, B, Bf = [], [], [], []; vel = 7.2; T0 = s.h / vel; fd = V((-s.sl, 0, -1))
        for i in range(int(s.n * on)):
            u = a / T0 * (.9 + .2 * s.d[i]) + s.d[i] * 13; cyc = math.floor(u); f = u - cyc; T = T0 / (.9 + .2 * s.d[i])
            for back in (0, 1):
                rn = random.Random((i * 7919 + (cyc - back) * 104729 + s.seed) & 0xffffff); x = rn.uniform(-s.w / 2, s.w / 2); x += s.w * round((cx - x) / s.w); y = rn.uniform(*s.y); near = 1.0
                if not back: z = s.h * (1 - f); p = V((x + s.sl * z, y, z)); s._drop(A, Af, p, .0042 * s.k * rn.uniform(.7, 1.3), rn.uniform(.16, .34) * s.k, fd)
                else:
                    age = f * T
                    if age < .3: s._crown(B, Bf, V((x, y, .004)), age / .3, s.k * rn.uniform(.75, 1.35), rn)
                    if age < .62: q = age / .62; s._ring(B, Bf, V((x, y, .005)), s.k * (.02 + .16 * q), s.k * .0052 * (1 - q)); (q > .25) and s._ring(B, Bf, V((x, y, .005)), s.k * (.01 + .09 * (q - .25)), s.k * .004 * (1 - q))
        for j, h in enumerate(hits):   # drops bursting on head, shoulders and the box
            for m in range(3):
                u = a * (5.3 + .9 * m) + j * .37 + m * .31; k = math.floor(u); f = u - k; rn = random.Random(j * 991 + m * 77 + k * 13); r = h[1] if isinstance(h, tuple) else .1; c0 = h[0] if isinstance(h, tuple) else h; an = rn.uniform(-1.1, 1.1); p = V(c0) + V((math.sin(an) * r, -abs(rn.gauss(0, .03)), math.cos(an) * r)); [s._ball(B, Bf, p + V((rn.uniform(-.5, .5) * f * .3 + math.sin(an) * .08 * f, 0, .22 * f * rn.uniform(.6, 1.2) - .3 * f * f)), .008 * s.k * rn.uniform(.5, 1.1) * (1 - .5 * f)) for _ in range(5)]
        for p, a0, n, v, r, sp, sd in s.b:
            t = a - a0; rn = random.Random(sd)
            if 0 <= t < 1.1:
                for i in range(n):
                    an = rn.uniform(0, 6.283); vx = rn.uniform(.25, 1) * sp * v * .55; vz = rn.uniform(.45, 1.1) * v; q = p + V((math.cos(an) * vx * t, math.sin(an) * vx * t * .7, vz * t - 4.9 * t * t)); d = V((math.cos(an) * vx, math.sin(an) * vx * .7, vz - 9.8 * t)); rr = r * rn.uniform(.35, 1.1)
                    if q.z > p.z + .003: s._tear(B, Bf, q, rr * (.40 if s.fine else .72), rr * (.7 if s.fine else 1.1) + min(.05, d.length * .012), d)
                for q in (0, .1, .2): (t > q) and s._ring(B, Bf, V((p.x, p.y, p.z + .006)), (.05 + (t - q) * 1.1 * sp) * min(1, v / 2), .016 * min(1, v / 2) * max(0, 1 - (t - q) / 1.0), 44)
                if t < (.42 if s.fine else .3): (s._sheet(B, Bf, V((p.x, p.y, p.z + .004)), t / .42, 3.9 * sp * v / 2.4, rn) if s.fine else s._crown(B, Bf, V((p.x, p.y, p.z + .004)), t / .3, 3.4 * sp * v / 2.4, rn))
        for o, vs, fs in ((s.o[0], A, Af), (s.o[1], B, Bf)):
            m = o.data.materials[0]; old = o.data; me = bpy.data.meshes.new('rain'); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o.data = me; bpy.data.meshes.remove(old)
# ---------- places ----------
def sky(c, y=14.0, lo=(.95, .34, .36), mid=(.36, .13, .42), hi=(.05, .055, .2), e=.8, cloud=.5, w=60, name='skyr'):
    """painted evening sky: three-colour fade with lit clouds and a few stars"""
    if name not in MATS:
        g = G(name, (0, 0, 0), 1, 0, e); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; col = g.mix(g.ramp(Z, .5, 5.0), lo, mid); col = g.mix(g.ramp(Z, 3.5, 11.0), col, hi); n = g.noise(g.vec(g.mul(X, .16), 0.0, g.mul(Z, .55)), 1.0, 6, .6, .5); cl = g.mul(g.ramp(n, .48, .68), cloud); col = g.mix(cl, col, g.mix(g.ramp(Z, 1.0, 8.0), mul(lo, 1.25), mul(mid, 1.5)))
        s = g.mul(g.m_('LESS_THAN', g.cell(g.vec(X, 0.0, Z), 1.6), .022), g.ramp(Z, 5.0, 8.0)); col = g.mix(s, col, (1, .95, .85)); g.set('Emission Color', col)
    o = rbox((0, y, 7), (w, .02, 16), MATS[name], c, idx=2, r=0); o.visible_shadow = False; return o
WINC = [(1, .62, .26), (1, .74, .42), (.98, .5, .2), (.75, .85, 1)]
def _win(b, x, y, z, w, h, rn, fr, lit, wall, style=0):
    """one real window: hole with depth, frame, bars, sill, glass, curtain, and somebody's life behind it"""
    k = rn.randrange(4); L = gloss('winl%d' % k, WINC[k], .5, 1.15 + .25 * rn.random(), var=.3); dk = glass('wind', (.05, .07, .13), .05, 0, .0); b.box((x, y - .012, z), (w, .02, h), L if lit else dk, r=.002)
    if lit:
        cu = gloss('wincu%d' % k, mul(WINC[k], .5), .8, .45); si = gloss('winsi', (.14, .06, .05), .9, .03); q = rn.random()
        for s in (-1, 1): b.box((x + s * w * .4, y - .03, z), (w * .2, .012, h * .98), cu, r=.002)
        if q < .3: b.blob((x + w * .1, y - .035, z - h * .12), (w * .13, .01, w * .14), si); b.box((x + w * .1, y - .035, z - h * .37), (w * .32, .012, h * .26), si, r=.004)   # someone at the window
        elif q < .55: b.box((x - w * .1, y - .035, z - h * .3), (w * .1, .012, h * .14), si, r=.003); [b.blob((x - w * .1 + d_ * w * .08, y - .035, z - h * .14 + abs(d_) * -.01), (w * .07, .01, h * .1), si, 6) for d_ in (-1, 0, 1)]   # plant
        elif q < .75: b.tube((x + w * .08, y - .035, z + h * .5), (x + w * .08, y - .035, z + h * .28), .004, si, 5); b.box((x + w * .08, y - .035, z + h * .24), (w * .26, .012, h * .1), si, r=.004)   # lamp
        else: [b.box((x, y - .035, z + h * (.42 - .1 * i)), (w * .9, .008, h * .035), cu, r=.001) for i in range(5)]   # blinds
    t = .035
    for s in (-1, 1): b.box((x + s * (w / 2 + t / 2), y - .07, z), (t, .16, h + 2 * t), fr); b.box((x, y - .07, z + s * (h / 2 + t / 2)), (w + 2 * t, .16, t), fr)
    b.box((x, y - .045, z), (.02, .03, h), fr, r=.004); b.box((x, y - .045, z + h * .12), (w, .03, .02), fr, r=.004); b.box((x, y - .12, z - h / 2 - .06), (w + .18, .22, .05), fr); b.box((x, y - .1, z + h / 2 + .09), (w + .16, .16, .08), fr)
    if style == 1: [b.box((x + s * (w * .5 + .11), y - .09, z), (.13, .03, h), fr, rot=(0, 0, s * .2)) for s in (-1, 1)]
def block(c, x, w, h, y=6.0, seed=1, col=(.34, .13, .12), kind='brick', shop=None, lit=.55, fire=False, idx=20, shopcol=(.55, .1, .09), sign_e=2.2):
    """front of one building, x = middle, y = wall. Ground floor 1.55 m of shop when shop = its name"""
    rn = random.Random(seed); b = Batch(c, idx); wl = brick('bk%s' % str(col), col) if kind == 'brick' else paint('pl%s' % str(col), col, mul(col, 1.7), age=1.0); fr = wood('bfr%d' % (seed % 3), ((.42, .4, .44), (.1, .09, .12), (.3, .2, .16))[seed % 3], 2, rough=.6); st = paint('stone', (.3, .28, .33), (.2, .18, .2), age=.7); ir = metal('iron', (.05, .055, .07), .45, .5); z0 = 1.75 if shop else .35
    b.box((x, y + .5, h / 2), (w, 1, h), wl, r=.02); b.box((x, y - .03, .16), (w + .02, .1, .32), st)
    n = max(2, int(w / .72)); fl = int((h - z0 - .35) / .98); dx = w / n
    for f in range(fl):
        z = z0 + .55 + f * .98
        for i in range(n): _win(b, x - w / 2 + (i + .5) * dx, y, z, .36, .6, rn, fr, rn.random() < lit, wl, seed % 2)
        if f and seed % 3 != 1: b.box((x, y - .03, z - .49), (w + .02, .1, .06), st)
        if rn.random() < .75: i = rn.randrange(n); ax = x - w / 2 + (i + .5) * dx; b.box((ax, y - .24, z - .44), (.34, .3, .24), gloss('ac', (.42, .43, .46), .5)); [b.box((ax, y - .395, z - .52 + q * .035), (.26, .012, .012), ir, r=.002) for q in range(5)]; b.box((ax, y - .16, z - .58), (.3, .24, .02), ir)
        if rn.random() < .5: i = rn.randrange(n); ax = x - w / 2 + (i + .5) * dx; b.box((ax, y - .24, z - .36), (.4, .12, .1), gloss('pot', (.4, .14, .07), .8)); [b.blob((ax + rn.uniform(-.17, .17), y - .25 + rn.uniform(-.04, .03), z - .27 + rn.uniform(0, .05)), rn.uniform(.035, .06), gloss('leaf%d' % (q % 2), ((.06, .16, .05), (.1, .2, .06))[q % 2], .7), 6) for q in range(8)]
    for q, (o, d) in enumerate(((.0, .16), (.1, .24), (.17, .3))): b.box((x, y - d / 2 + .02, h - .16 + o), (w + d * .6, d, .08), st)
    for i in range(int(w / .16)): b.box((x - w / 2 + (i + .5) * .16, y - .1, h - .23), (.07, .14, .07), st, r=.006)
    b.box((x, y + .5, h + .2), (w, .9, .3), wl)
    px = x + w / 2 - .09; b.tube((px, y - .07, .3), (px, y - .07, h - .2), .035, ir); [b.tube((px, y - .07, z), (px, y - .07, z + .05), .048, ir) for z in (1.0, 2.2, 3.4, 4.6) if z < h - .4]
    r = rn.random(); X = x + rn.uniform(-.25, .25) * w   # roof life
    if r < .45: wd = wood('tank', (.24, .14, .09), 2); b.tube((X, y + .5, h + .75), (X, y + .5, h + 1.45), .36, wd, 18); b.tube((X, y + .5, h + 1.45), (X, y + .5, h + 1.72), .4, ir, 18, .03); [b.tube((X, y + .5, h + z), (X, y + .5, h + z + .03), .37, ir, 18) for z in (.85, 1.1, 1.35)]; [b.tube((X + sx * .27, y + .5 + sy * .25, h + .3), (X + sx * .23, y + .5 + sy * .22, h + .78), .022, ir, 6) for sx in (-1, 1) for sy in (-1, 1)]
    else: b.box((X, y + .4, h + .55), (.3, .3, .5), wl); b.box((X, y + .4, h + .82), (.36, .36, .06), st)
    X2 = x - rn.uniform(.1, .35) * w; b.tube((X2, y + .3, h + .3), (X2, y + .3, h + 1.25), .012, ir, 6); [b.tube((X2 - q, y + .3, h + z), (X2 + q, y + .3, h + z), .008, ir, 5) for q, z in ((.2, 1.2), (.26, 1.05), (.16, .92))]
    if fire:   # iron stairs zigzag down the front
        fx, fw = x - .1, min(1.5, w * .6)
        for f in range(1, fl):
            z = z0 + .55 + f * .98 - .42; b.box((fx, y - .36, z), (fw, .5, .025), ir); [b.tube((fx - fw / 2, y - .6, z + q), (fx + fw / 2, y - .6, z + q), .011, ir, 6) for q in (.2, .38)]; [b.tube((fx - fw / 2 + k * fw / 12, y - .6, z), (fx - fw / 2 + k * fw / 12, y - .6, z + .38), .007, ir, 5) for k in range(13)]
            if f > 1: s = 1 if f % 2 else -1; [b.tube((fx - s * fw * .36, y - .48 + q, z - .98), (fx + s * fw * .3, y - .48 + q, z), .013, ir, 6) for q in (0, .2)]; [b.box((fx - s * fw * .36 + s * fw * .66 * k / 8, y - .38, z - .98 + .98 * k / 8), (.1, .2, .012), ir, r=.002) for k in range(1, 8)]
    if shop: front_shop(c, b, x, y, w, shop, shopcol, rn, fr, ir, sign_e)
    b.done()
def front_shop(c, b, x, y, w, name, col, rn, fr, ir, sign_e=2.2):
    from propkit import text, FONT
    pt = wood('shp%s' % str(col), col, 0, rough=.4, worn=.8); W = w - .16; gl = gloss('shopin', (1, .6, .26), .6, 1.0, var=.45); si = gloss('shopsi', (.16, .07, .05), .9, .05); b.box((x, y - .1, 1.54), (W + .1, .2, .34), pt); b.box((x, y - .13, 1.74), (W + .16, .3, .05), fr); b.box((x, y - .08, .2), (W, .16, .36), pt)
    dw = .46; dx = x + (W / 2 - dw / 2 - .05) * (1 if rn.random() < .5 else -1); wx = x - (dx - x) * (dw + .1) / (W - dw - .1); ww = W - dw - .16
    b.box((wx, y - .01, .88), (ww, .02, .98), gl, r=.002)
    for sz in (.62, .9, 1.16):   # goods on shelves in the window
        b.box((wx, y - .05, sz), (ww * .96, .06, .018), si, r=.002); n = int(ww / .085)
        for i in range(n):
            if rn.random() < .8: hh = rn.uniform(.06, .17); m = gloss('good%d' % (i % 5), ((.6, .12, .08), (.15, .3, .34), (.7, .42, .1), (.3, .14, .3), (.2, .3, .12))[i % 5], .5, .16); xx = wx - ww / 2 + (i + .6) * .085; (b.tube((xx, y - .06, sz + .01), (xx, y - .06, sz + hh), .026, m, 8) if i % 2 else b.box((xx, y - .06, sz + .01 + hh / 2), (.055, .04, hh), m, r=.004))
    for q in (-1, 0, 1): b.box((wx + q * ww / 2, y - .1, .88), (.045, .07, 1.0), pt)
    for z in (.38, 1.37): b.box((wx, y - .1, z), (ww + .04, .08, .045), pt)
    b.box((dx, y - .03, .76), (dw, .06, 1.36), pt); b.box((dx, y - .065, .95), (dw * .66, .02, .74), gl, r=.002); b.tube((dx - dw * .38, y - .1, .62), (dx - dw * .38, y - .1, .84), .014, metal('brass', (.7, .45, .14), .25, .1), 8)
    N = int(W / .13); a = 26 * D
    for i in range(N):   # striped awning with a scalloped edge
        m = cloth('awr%s' % str(col), mul(col, 1.3)) if i % 2 else cloth('aww', (.62, .55, .5)); xx = x - W / 2 + (i + .5) * W / N; b.box((xx, y - .42, 1.36), (W / N, .62, .012), m, rot=(a, 0, 0), r=.002); b.box((xx, y - .695, 1.185), (W / N, .012, .085), m, r=.002); b.tube((xx, y - .7, 1.143), (xx, y - .69, 1.143), W / N / 2, m, 12)
    [b.tube((x + s * W / 2, y - .12, 1.12), (x + s * W / 2, y - .69, 1.2), .01, ir, 6) for s in (-1, 1)]
    t = text(name, (x, y - .215, 1.55), .2, gloss('sg%s%.1f' % (name, sign_e), (1, .78, .42), .4, sign_e), c, FONT); t.data.extrude = .012; t.pass_index = 999; bpy.context.view_layer.update(); k = min(1, (W - .1) / max(.01, t.dimensions.x)); t.scale = (k, k, k)
BLK = [((.36, .14, .12), 'brick', 'NOODLES', (.5, .09, .07)), ((.2, .24, .3), 'plaster', None, None), ((.4, .22, .12), 'brick', 'LAUNDRY', (.07, .25, .33)), ((.3, .17, .28), 'plaster', 'BOOKS', (.12, .26, .16)), ((.24, .13, .15), 'brick', None, None), ((.4, .3, .2), 'plaster', 'BAKERY', (.45, .22, .07)), ((.16, .2, .27), 'brick', 'PHARMACY', (.08, .3, .26))]
def city(c, x0=-5.5, x1=7.5, y=6.0, seed=3, lit=.55, sky_=True, far=True, skyk={}):
    """a street of different old buildings, haze and a skyline behind them, wet road, kerb, lamps, wires and what stands on a real pavement"""
    rn = random.Random(seed); x, k = x0, seed
    if sky_: sky(c, **skyk)
    if far:
        for L, (yy, cc, e) in enumerate(((11.5, (.2, .1, .25), .55), (9.6, (.13, .075, .18), .4))):   # far towers fade into the haze
            b = Batch(c, 3); m = gloss('far%d' % L, cc, 1, e, var=.12); w1 = gloss('farw%d' % L, (1, .6, .35), 1, .75 - .2 * L); xx = x0 - 3
            while xx < x1 + 4:
                w, h = rn.uniform(.8, 1.8), rn.uniform(5.2, 9.5) - 1.5 * L; b.box((xx + w / 2, yy, h / 2), (w, .4, h), m); rn.random() < .5 and b.tube((xx + w / 2, yy, h), (xx + w / 2, yy, h + .9), .02, m, 5); rn.random() < .4 and b.box((xx + w / 2, yy, h + .2), (w * .5, .3, .5), m)
                [b.box((xx + .13 + i * .16, yy - .21, .8 + j * .24), (.07, .01, .11), w1, r=.001) for i in range(int((w - .15) / .16)) for j in range(int((h - 1) / .24)) if rn.random() < .3]; xx += w + rn.uniform(0, .25)
            b.done()
    while x < x1:
        col, kind, shop, sc = BLK[k % len(BLK)]; w = rn.uniform(1.75, 2.6); block(c, x + w / 2, w - .03, rn.uniform(4.4, 6.6), y, k, col, kind, shop, lit, fire=not shop, idx=20 + k % 30, shopcol=sc); x += w; k += 1
    ground(c)
def ground(c, kerb=1.35, y1=6.0):
    st = paint('pave', (.17, .17, .2), (.1, .1, .12), age=.4); rbox((2, -4, -.05), (44, 2 * (4 + kerb), .1), wet('wetr'), c, idx=4, r=0); b = Batch(c, 5); pv = wet('wetp', (.09, .09, .12), .6); b.box((2, (kerb + y1) / 2 + .1, .06), (44, y1 - kerb, .14), pv, r=.02); [b.box((-20 + i * .62, kerb, .065), (.6, .16, .16), st, r=.02) for i in range(72)]; b.done(); b = Batch(c, 6); dk = gloss('joint', (.02, .02, .03), .6); [b.box((-20 + i * .75, (kerb + y1) / 2, .131), (.014, y1 - kerb, .004), dk, r=.001) for i in range(58)]; [b.box((2, kerb + .75 * j, .131), (44, .014, .004), dk, r=.001) for j in range(1, 6)]
    for x in (-3.4, .4, 4.2, 8.0): b.box((x, kerb - .13, .003), (.55, .2, .012), metal('drain', (.07, .07, .08), .4, .5)); [b.box((x - .22 + i * .075, kerb - .13, .01), (.03, .16, .012), dk, r=.002) for i in range(7)]
    b.done()
def lamp(c, x, y=1.75, h=3.05, e=520, col=(1, .72, .4), side=1, on=1.0):
    """old cast-iron street lamp with a glass head"""
    b = Batch(c); ir = metal('lampi', (.05, .06, .07), .35, .3); b.turn((x, y, .13), [(0, .13), (.05, .13), (.09, .09), (.32, .075), (.36, .095), (.4, .05), (h - .3, .034), (h - .26, .055), (h - .2, .034)], ir, 14); P0 = [V((x, y, h - .1)) + V((side * .42 * math.sin(a), 0, .26 * (1 - math.cos(a)) * 1.0)) for a in [math.pi * .5 * i / 6 for i in range(7)]]; b.path(P0, .022, ir); q = P0[-1]; b.turn((q.x, y, q.z - .12), [(.17, .02), (.15, .06), (.1, .15), (.02, .19), (0, .17)], ir, 16); b.done(); b = Batch(c, 999); b.blob((q.x, y, q.z - .15), (.1, .1, .085), gloss('lampg%s' % str(col), col, .3, 13 * on)); b.done().visible_shadow = False
    L = light('SPOT', (q.x, y - .05, q.z - .24), (q.x - side * .1, y - 2.2, 0), e, col, .08, c, 96, .8); return L, V((q.x, y, q.z - .14))
def street_things(c, seed=1, y=2.2, X=(-2.4, 2.1)):
    """bin bags, crates, hydrant, bike, post box: things that belong on a pavement"""
    x0, x1 = X; b = Batch(c); bk = gloss('bagb', (.02, .022, .03), .22, bumps=.5); rn = random.Random(seed); [b.blob((x0 + dx, y + 1.2 + dy, .13 + r * .8), (r, r * .8, r * .95), bk, 12) for dx, dy, r in ((0, 0, .24), (.33, .08, .2), (.14, -.2, .17))]; b.done()
    b = Batch(c); rd = gloss('hyd', (.55, .05, .04), .3); X_, Y_ = x1, y; b.turn((X_, Y_, .13), [(0, .11), (.04, .11), (.05, .08), (.36, .078), (.38, .1), (.42, .1), (.45, .07), (.52, .03), (.55, .03)], rd, 14); [b.tube((X_, Y_, .42), (X_ + s * .14, Y_, .42), .04, rd, 10) for s in (-1, 1)]; b.tube((X_, Y_, .4), (X_, Y_ - .13, .4), .05, rd, 10); b.done()
def wires(c, y=4.6, z=4.9, n=3, x0=-6, x1=8):
    b = Batch(c, 7); m = gloss('wirem', (.015, .015, .02), .6)
    for k in range(n): b.path([V((x0 + (x1 - x0) * i / 16, y + .1 * k, z + .22 * k - .35 * math.sin(math.pi * i / 16))) for i in range(17)], .009, m, 5)
    b.done()
stick_stage.BEVEL[0] = 1
# ---------- drawn pictures ----------
PAPER = (238, 232, 218)
def _im(w, h, col=PAPER, seed=1, dirt=.5):
    """old paper: tone, fibres, fold lines, a stain"""
    from PIL import Image, ImageFilter
    import numpy as np
    r = np.random.default_rng(seed); n = np.asarray(Image.fromarray((r.random((9, 9)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5; f = r.random((h, w)) - .5; a = np.ones((h, w, 3), np.float32) * np.array(col, np.float32); a *= (1 + dirt * .28 * n + .05 * f)[..., None]; a[int(h / 2) - 1:int(h / 2) + 1] *= .9; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def _head(d, x, y, r, col=(245, 243, 238), hair=None):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(20, 18, 24), width=max(2, int(r * .13)))
    if hair: d.pieslice((x - r, y - r, x + r, y + r), 120, 300, fill=hair, outline=(20, 18, 24), width=max(2, int(r * .1))); d.ellipse((x - r * 1.5, y - r * .5, x - r * .8, y + r * .2), fill=hair, outline=(20, 18, 24), width=max(2, int(r * .1)))
def pic_family(name='family'):
    """mom hugging her small son on a sunny day: why he keeps going"""
    from PIL import ImageDraw
    im = _im(320, 400, (250, 205, 120), 3, .2); d = ImageDraw.Draw(im); d.ellipse((210, 40, 280, 110), fill=(255, 240, 180)); d.rectangle((0, 270, 320, 400), fill=(120, 160, 80)); K_ = (20, 18, 24)
    d.polygon([(110, 190), (165, 190), (195, 330), (80, 330)], fill=(40, 135, 140), outline=K_); _head(d, 138, 145, 44, hair=(70, 60, 66)); d.rounded_rectangle((190, 245, 235, 325), 10, fill=(240, 120, 30), outline=K_, width=4); _head(d, 212, 212, 34); d.line((160, 215, 215, 260), fill=(245, 243, 238), width=14); d.rectangle((0, 0, 319, 399), outline=(245, 240, 230), width=18); return picture(name, im, .35, .06, .3)
def pic_cv(name='cvpic', title=('JOB', 'APPLICATION')):
    """the form he hands in. The title fills the top third, so it still reads when only the top sticks out of a bin (person 2026-12-23: JOB APPLICATION reads more natural than CV)"""
    from PIL import ImageDraw
    INK, OR = (30, 34, 48), (236, 110, 28); im = _im(480, 640, (247, 245, 238), 5, .2); d = ImageDraw.Draw(im); y = 22
    for w in title:
        z = 10
        while F_('MontserratXB.ttf', z + 2).getlength(w) < 436 and z < 104: z += 2
        d.text((240, y), w, font=F_('MontserratXB.ttf', z), fill=INK, anchor='mt'); y += int(z * .72) + 20
    d.rounded_rectangle((22, y, 458, y + 10), 5, fill=OR); y += 32
    d.rounded_rectangle((36, y, 196, y + 180), 10, fill=OR); _head(d, 116, y + 76, 44); d.pieslice((52, y + 122, 180, y + 254), 180, 360, fill=(255, 150, 60), outline=(20, 18, 24), width=5); d.rectangle((36, y + 181, 196, y + 256), fill=(247, 245, 238))
    for i, w in enumerate((210, 180, 200, 150)): d.rounded_rectangle((224, y + 14 + i * 44, 224 + w, y + 30 + i * 44), 6, fill=(140, 146, 160))
    y += 214; [d.rounded_rectangle((36, y + i * 34, 36 + (400, 360, 390, 300, 380, 240)[i], y + 14 + i * 34), 6, fill=(165, 170, 182)) for i in range(6) if y + 14 + i * 34 < 620]
    return picture(name, im, .6, .12)
def pic_letter(word='NO', name=None, seed=1):
    """rejection letter you can read from across the room"""
    from PIL import ImageDraw
    im = _im(420, 540, (240, 236, 226), seed, .5); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 34, 120, 70), 6, fill=((60, 90, 150), (150, 60, 60), (60, 120, 90), (110, 80, 140))[seed % 4]); [d.rounded_rectangle((36, 106 + i * 26, 36 + (340, 300, 330, 350, 310, 220)[i], 116 + i * 26), 4, fill=(150, 152, 162)) for i in range(4)]; [d.rounded_rectangle((36, 420 + i * 24, 36 + (330, 200)[i], 429 + i * 24), 4, fill=(165, 166, 175)) for i in range(2)]
    from PIL import Image
    f = F_('MontserratXB.ttf', 112 if len(word) < 4 else 58); w = int(f.getlength(word)) + 44; s = Image.new('RGBA', (w, int(f.size * 1.35)), (0, 0, 0, 0)); e = ImageDraw.Draw(s); e.rounded_rectangle((4, 4, w - 5, s.size[1] - 5), 14, outline=(205, 28, 30, 255), width=9); e.text((w / 2, s.size[1] / 2), word, font=f, fill=(205, 28, 30, 255), anchor='mm'); s = s.rotate(9 + 4 * (seed % 3), expand=True, resample=3); im.paste(s, (210 - s.size[0] // 2, 300 - s.size[1] // 2), s); return picture(name or 'let%s%d' % (word, seed), im, .8, .08)
def pic_calendar(done=20, name=None, month='MARCH'):
    from PIL import ImageDraw
    im = _im(400, 480, (242, 238, 228), 7, .3); d = ImageDraw.Draw(im); d.rectangle((0, 0, 400, 110), fill=(190, 40, 34)); d.text((200, 56), month, font=F_('MontserratXB.ttf', 62), fill=(255, 250, 240), anchor='mm')
    for i in range(30):
        x, y = 44 + (i % 7) * 52, 150 + (i // 7) * 66; d.text((x, y), str(i + 1), font=F_('MontserratXB.ttf', 26), fill=(50, 50, 60), anchor='mm')
        if i < done: d.line((x - 19, y - 19, x + 19, y + 19), fill=(205, 30, 30), width=7); d.line((x - 19, y + 19, x + 19, y - 19), fill=(205, 30, 30), width=7)
    return picture(name or 'cal%d%s' % (done, month), im, .8, .04)
def pic_pack(name='packp'):
    """instant noodle bag: a word, a bowl, a cheap price"""
    from PIL import ImageDraw
    im = _im(480, 380, (214, 34, 26), 4, .5); d = ImageDraw.Draw(im); d.rectangle((0, 0, 480, 26), fill=(240, 190, 40)); d.rectangle((0, 354, 480, 380), fill=(240, 190, 40)); d.text((240, 84), 'NOODLES', font=F_('MontserratXB.ttf', 82), fill=(255, 240, 200), anchor='mm', stroke_width=5, stroke_fill=(120, 10, 8)); d.pieslice((110, 130, 370, 350), 0, 180, fill=(250, 246, 236), outline=(60, 10, 8), width=6); d.ellipse((110, 208, 370, 272), fill=(250, 196, 70), outline=(60, 10, 8), width=6)
    for k in range(9): d.arc((130 + k * 22, 214, 190 + k * 22, 264), 180, 360 if k % 2 else 340, fill=(200, 130, 30), width=5)
    d.ellipse((372, 118, 466, 212), fill=(250, 210, 50)); d.text((419, 165), '0.40', font=F_('MontserratXB.ttf', 34), fill=(150, 14, 10), anchor='mm'); return picture(name, im, .28, .06, .7)
def pic_label(name='beerl', col=(196, 28, 26)):
    from PIL import ImageDraw
    im = _im(700, 300, (244, 226, 180), 8, .4); d = ImageDraw.Draw(im); d.rectangle((0, 0, 700, 22), fill=(200, 150, 50)); d.rectangle((0, 278, 700, 300), fill=(200, 150, 50))
    for x in (175, 525): d.ellipse((x - 118, 34, x + 118, 266), fill=col, outline=(200, 150, 50), width=10); d.text((x, 138), 'BEER', font=F_('MontserratXB.ttf', 76), fill=(255, 246, 220), anchor='mm'); [d.line((x + a, 216, x + a * .6, 192), fill=(240, 200, 90), width=7) for a in (-50, -25, 0, 25, 50)]; d.text((x, 84), '5.0%', font=F_('MontserratXB.ttf', 28), fill=(240, 200, 90), anchor='mm')
    return picture(name, im, .5, .05)
def pic_night(name='sky', day=False, seed=2):
    """what is outside a window: roofs, lit windows, moon; or a bright hazy morning"""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 480, 600; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); a, b = ((255, 214, 150), (150, 190, 235)) if day else ((92, 70, 140), (14, 20, 62))
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=tuple(int(b[i] + (a[i] - b[i]) * k) for i in range(3)))
    rn = random.Random(seed); d.ellipse((330, 60, 392, 122), fill=(255, 244, 214)) if not day else d.ellipse((300, 250, 420, 370), fill=(255, 250, 225)); im = im.filter(ImageFilter.GaussianBlur(2)); d = ImageDraw.Draw(im)
    for L, (c, y0) in enumerate((((60, 48, 104), 300), ((38, 32, 74), 380), ((20, 18, 44), 455))):
        if day: c = tuple(int(q * .5 + v * .5) for q, v in zip(c, (230, 190, 170)))
        x = -20
        while x < W:
            w, h = rn.randint(46, 100), rn.randint(-50, 60); d.rectangle((x, y0 + h, x + w, H), fill=c)
            for i in range(x + 8, x + w - 10, 17):
                for j in range(y0 + h + 12, H, 24):
                    if rn.random() < (.1 if day else .34): d.rectangle((i, j, i + 8, j + 12), fill=rn.choice([(255, 196, 96), (255, 224, 150), (255, 160, 70)]))
            x += w + rn.randint(0, 12)
    return picture(name, im, .9, 1.0)
# ---------- room parts ----------
def rich_room(c, wall=(.17, .2, .33), stripe=(.12, .15, .27), floor=(.2, .115, .07), trim=(.36, .33, .38), door=(.22, .1, .05), doorq=0, age=.8, hall=(1, .74, .46), hall_e=.9, day=False, curtain=(.1, .17, .3), wains=True, leaf=None, win_e=1.0, rug=None, under=(.42, .38, .34)):
    """furnished-by-hand base: papered and cracked wall, real boards, panel door, window with the city outside, folded curtains. returns setdoor"""
    from propkit import room
    paint('wall', wall, under, stripe, leaf, age); wood('floor', floor, 1, True, .4, .9, .3, 0); wood('trim', trim, 2, rough=.5, worn=.9); wood('door', door, 2, rough=.4, worn=.8); gloss('gap', mul(floor, .2), .8); pic_night(day=day); old = set(c.objects); sd = room(c, wall, floor, trim, door=doorq, window=((.1, .14, .36), win_e), hall=hall, hall_e=hall_e, detail=0)
    for o in list(c.objects):
        if o.data.materials and o.data.materials[0] == MATS['sky']: bpy.data.objects.remove(o)
        elif o.data.materials and o.data.materials[0] == MATS['door']: dr = o
    card(c, (-.95, 1.9, 1.75), 1.25, 1.55, MATS['sky'], idx=2).visible_shadow = False; MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = win_e
    g = rbox((-.95, 1.68, 1.75), (1.0, .008, 1.3), glass('pane', (.9, .95, 1), .02), c, idx=2, r=0); g.visible_shadow = False; g.visible_diffuse = False
    dd = wood('doord', mul(door, .8), 2, rough=.4, worn=.8); b = Batch(c, dr.pass_index)
    for x in (-.21, .21):
        for z, h in ((-.55, .72), (.42, .94)): b.box((x, -.028, z), (.33, .012, h), dd, r=.006); b.box((x, -.036, z), (.26, .012, h - .08), MATS['door'], r=.006)
    b.box((-.36, -.03, -.05), (.07, .012, .2), metal('plateb', (.6, .42, .16), .3, .3)); o = b.done(); o.parent = dr
    b = Batch(c); y = 1.6
    if wains:
        lo, hi = paint('wains', mul(wall, .62), under, age=age), paint('wainsh', mul(wall, .8), under, age=age); wh = MATS['trim']
        for x0, x1 in ((-3.2, -.08), (1.08, 3.2)):
            b.box(((x0 + x1) / 2, y - .012, .5), (x1 - x0, .02, .88), lo); b.box(((x0 + x1) / 2, y - .035, .96), (x1 - x0, .06, .05), wh); b.box(((x0 + x1) / 2, y - .025, .92), (x1 - x0, .04, .02), wh); n = max(1, round((x1 - x0) / .46)); w = (x1 - x0) / n
            for i in range(n): b.box((x0 + (i + .5) * w, y - .026, .52), (w * .78, .014, .6), hi); b.box((x0 + (i + .5) * w, y - .036, .52), (w * .62, .014, .46), lo)
    b.box((0, y - .05, 3.34), (7, .1, .05), MATS['trim']); b.box((0, y - .03, 3.28), (7, .06, .05), MATS['trim']); b.done()
    b = Batch(c); rd = metal('rodm', (.5, .34, .12), .3, .4); b.tube((-1.78, y - .13, 2.5), (-.13, y - .13, 2.5), .015, rd); [b.blob((x, y - .13, 2.5), .032, rd) for x in (-1.78, -.13)]; [b.tube((-1.72 + k * .062, y - .13, 2.478), (-1.72 + k * .062, y - .13, 2.51), .021, rd, 8) for k in list(range(7)) + list(range(19, 26))]; b.done(); cu = cloth('curt%s' % str(curtain), curtain); sheet(c, -1.76, -1.3, .92, 2.48, y - .13, cu, 5, .035, .3, 2); sheet(c, -.15, -.58, .92, 2.48, y - .13, cu, 5, .035, .3, 3)
    b = Batch(c); wp = gloss('swi', (.75, .72, .66), .3); b.box((-.2, y - .012, 1.25), (.085, .02, .13), wp); b.box((-.2, y - .026, 1.255), (.03, .014, .055), wp); b.box((1.5, y - .045, .2), (.13, .02, .085), wp); [b.blob((1.5 + s * .025, y - .058, .2), .008, gloss('blk', (.01, .01, .01)), 6) for s in (-1, 1)]; b.done()
    if rug:
        a, e = rug; b = Batch(c, 10); ra, re = cloth('ruga%s' % str(a), a, mul(a, 1.8), True), cloth('ruge%s' % str(e), e, None, True)
        for q, (w, d, m) in enumerate(((2.7, 1.3, re), (2.52, 1.14, ra), (2.34, .98, re), (2.26, .92, ra))): b.box((.02, -.7, .004 + .003 * q), (w, d, .006), m, r=.002)
        for i in range(8): x = -1.0 + i * .29; [b.box((x + s * .035 * k, -.7 + .055 * (3 - k) * t, .018), (.05, .05, .004), re, rot=(0, 0, .785), r=.001) for k in range(4) for s in (-1, 1) for t in (-1, 1) if (k or s > 0) and (k < 3 or t > 0)]   # the corner tiles once: two in the same place render black on a processor
        for x in (-1.36, 1.4): [b.tube((x - .04, -1.33 + k * .032, .006), (x + .04, -1.33 + k * .032 + .008 * math.sin(k * 3), .005), .006, re, 5) for k in range(40)]
        b.done()
    return sd
def frame(c, p, w, h, m, tilt=0, col=(.3, .17, .08), y=None):
    b = Batch(c); fr = wood('frw%s' % str(col), col, 0, rough=.35); x, y, z = p; t = .035; i = nid(); b.idx = i
    for s in (-1, 1): b.box((x + s * (w / 2 + t / 2) * math.cos(tilt) , y - .02, z - s * (w / 2) * math.sin(tilt)), (t, .035, h + 2 * t), fr, rot=(0, tilt, 0)); b.box((x + s * (h / 2 + t / 2) * math.sin(tilt), y - .02, z + s * (h / 2 + t / 2)), (w + 2 * t, .035, t), fr, rot=(0, tilt, 0))
    b.done(); card(c, (x, y - .016, z), w, h, m, rot=(0, tilt, 0), idx=i)
def pinned(c, p, w, h, m, tilt=0, curl=.18, tape=True):
    card(c, V(p) + V((0, -.012, 0)), w, h, m, rot=(0, tilt, 0), curl=curl); tape and rbox(V(p) + V((h * .48 * math.sin(tilt), -.018, h * .48 * math.cos(tilt))), (.09, .004, .034), gloss('tapem', (.85, .78, .5), .35), c, rot=(0, tilt + .1, 0), r=.001)
def lamp_cord(c, p, top=4.6, col=(.05, .2, .17), e=9, w=.17):
    """enamel shade on a wire with a glowing bulb. returns the bulb's strength socket"""
    x, y, z = p; b = Batch(c); m = gloss('enam%s' % str(col), col, .15, bumps=.05); b.tube((x, y, z + .13), (x, y, top), .007, gloss('wirem', (.015, .015, .02), .6), 6); b.turn(p, [(.15, .016), (.13, .035), (.08, .045), (.05, w * .55), (0, w), (-.012, w * 1.03), (-.008, w * .97), (.045, w * .5)], m, 26); b.done(); B = gloss('bulb%s' % str(col), (1, .82, .5), .3, e); b = Batch(c, 999); b.blob((x, y, z - .012), (.045, .045, .055), B, 14); b.done().visible_shadow = False; return B.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def radiator(c, x, y=1.52, w=.8, h=.56, col=(.5, .48, .47)):
    b = Batch(c); m = paint('rad', col, (.25, .12, .06), age=1.4, world=False); n = int(w / .085); [b.box((x - w / 2 + (i + .5) * .085, y, .1 + h / 2), (.066, .11, h), m, r=.022) for i in range(n)]; b.tube((x - w / 2, y, .17), (x + w / 2, y, .17), .024, m); b.tube((x - w / 2, y, h + .02), (x + w / 2, y, h + .02), .024, m); b.tube((x + w / 2 + .05, y, 0), (x + w / 2 + .05, y, .19), .017, metal('pipe', (.45, .2, .1), .4, .5)); b.done()
def bed(c, x, y, l=1.7, w=.7, col=(.16, .2, .36), pat=(.4, .3, .32), ry=0):
    """mattress on old pallets, wrinkled check blanket, dented pillow. long side along y"""
    b = Batch(c); wd = wood('pall', (.3, .19, .11), 0, rough=.7); [b.box((x, y - l / 2 + (i + .5) * l / 9, .12), (w, l / 9 - .035, .025), wd) for i in range(9)]; [b.box((x + s * (w / 2 - .05), y, .055), (.08, l, .1), wd) for s in (-1, 0, 1)]; b.done(); pillow(c, (x, y, .24), (w, l, .2), cloth('matt', (.5, .47, .44), (.36, .36, .46)), seed=2, wr=.008, flat=.22); pillow(c, (x + .02, y - .16, .34), (w + .1, l * .72, .1), cloth('blank%s' % str(col), col, pat), seed=5, wr=.03, flat=.3); pillow(c, (x, y + l * .36, .4), (w * .74, .34, .15), cloth('pilw', (.62, .6, .58)), seed=9, wr=.02, flat=.55)
def shoes(c, p, col=(.32, .05, .04), rot=0):
    b = Batch(c); m, s_ = cloth('oldsh', col), gloss('soleo', (.7, .68, .62), .5); x, y, z = p
    for k, d in ((0, 0), (1, .13)): b.blob((x + .05 * k, y + d, z + .05), (.13, .052, .05), m, 14); b.blob((x - .05 + .05 * k, y + d, z + .085), (.07, .045, .05), m, 12); b.box((x + .05 * k, y + d, z + .014), (.26, .095, .028), s_, r=.012); [b.tube((x + .03 + .024 * i + .05 * k, y + d - .03, z + .098 - .008 * i), (x + .03 + .024 * i + .05 * k, y + d + .03, z + .098 - .008 * i), .005, s_, 5) for i in range(3)]
    b.done()
# ---------- food and table ----------
def strands(c, paths, r, m, idx=None):
    """many noodles in one object"""
    k = bpy.data.curves.new('str', 'CURVE'); k.dimensions = '3D'; k.bevel_depth = r; k.bevel_resolution = 3; k.resolution_u = 4
    for pts in paths:
        q = k.splines.new('NURBS'); q.points.add(len(pts) - 1); q.use_endpoint_u = True; q.order_u = 4
        for a, b in zip(q.points, pts): a.co = (*b, 1)
    o = bpy.data.objects.new('str', k); k.materials.append(m); o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
def ramen(c, p=(0, 0, 0), w=.36, hole=None, seed=3):
    """bowl of plain instant noodles in broth: glazed bowl with a painted band, 90 thin wavy strands, oil drops. hole = (x, y) where the fork pulls them up"""
    rn = random.Random(seed); p = V(p); R = w / 2; h = w * .42; b = Batch(c); wh, bl = gloss('china', (.86, .84, .8), .1, var=.08), gloss('chinab', (.05, .13, .42), .1, var=.2); P0 = [(0, .36), (.02, .4), (.06, .42), (.16, .62), (.36, .82), (.62, .94), (.86, .985), (1, 1), (1.012, .985), (1, .965), (.8, .94), (.6, .89), (.4, .74), (.3, .3)]
    b.turn(p, [(z * h, r * R) for z, r in P0], wh, 48); [b.turn(p, [(z0 * h, r0 * R * 1.006), (z1 * h, r1 * R * 1.006)], bl, 48) for z0, r0, z1, r1 in ((.66, .952, .8, .978), (.86, .988, .885, .99), (.57, .925, .595, .935))]
    [b.box((0, 0, 0), (0, 0, 0), bl)] if 0 else None; b.done()
    zt = h * .8; b = Batch(c); br = glass('broth', (.95, .52, .14), .04, .05, .45); b.turn(p + V((0, 0, zt)), [(0, R * .95), (.001, R * .5), (.001, .0005)], br, 40); b.done()
    N = [gloss('noo%d' % k, q, .2, .05, .25, var=.12) for k, q in enumerate(((1, .74, .27), (.97, .64, .18), (1, .82, .4)))]; G_ = [[], [], []]
    for k in range(92):   # curls lying over each other, higher in the middle
        a0, L = rn.uniform(0, 6.28), rn.uniform(2.0, 4.6); r0 = R * rn.uniform(.1, .84); cx, cy = [rn.uniform(-.16, .16) * R for _ in (0, 1)]; f, ph = rn.uniform(13, 18), rn.uniform(0, 6); pts = []
        for j in range(34):
            u = j / 33; a = a0 + L * u; r = r0 * (1 + .1 * math.sin(3 * u * 6.28 + ph)); r += .011 * w / .36 * math.sin(f * a + ph); x, y = cx + r * math.cos(a), cy + r * math.sin(a); q = math.hypot(x, y); s = min(1, R * .9 / max(q, 1e-6)); x, y = x * s, y * s; q = math.hypot(x, y) / R; pts.append(p + V((x, y, zt + .034 * (1 - q * q) * (k / 92) + .006 * math.sin(5 * a + ph) + .005 + (-.03 * (abs(u - .5) * 2) ** 6))))
        G_[k % 3].append(pts)
    i = nid(); [strands(c, g_, .0052 * w / .36, m, i + 0) for g_, m in zip(G_, N)]; b = Batch(c, i); ol = glass('oil', (1, .7, .2), .02, .06, .6); [b.turn(p + V((rn.uniform(-.7, .7) * R, rn.uniform(-.8, -.3) * R, zt + .002)), [(0, rn.uniform(.006, .013)), (.002, .0005)], ol, 12) for _ in range(9)]; b.done()
def lift(c, w=.05, n=16, seed=4):
    """noodles hanging from the fork, origin = fork tip, length 1 (scale z with the height above the bowl)"""
    rn = random.Random(seed); m = MATS.get('noo0') or gloss('noo0', (1, .74, .27), .2, .05, .25, var=.12); P0 = []
    for k in range(n):
        x, y, ph = rn.uniform(-w, w) * .6, rn.uniform(-w, w) * .5, rn.uniform(0, 6); L = rn.uniform(.78, 1.12); P0.append([V((x * (1 + .5 * u) + .007 * math.sin(26 * u + ph), y + .007 * math.cos(22 * u + ph), .02 * math.sin(math.pi * min(1, u * 9)) - L * u)) for u in [j / 30 for j in range(31)]])
    return strands(c, P0, .0062, m)
def fork(c, L=.24):
    """points down: tines at the origin, handle along +z"""
    b = Batch(c); m = metal('steelf', (.78, .79, .82), .16, 0); [b.tube((x, 0, -.0), (x, .004, .055), .0035, m, 8, .004) for x in (-.015, -.005, .005, .015)]; b.box((0, .005, .066), (.04, .007, .03), m, r=.004); b.tube((0, .005, .08), (0, 0, .12), .008, m, 8, .006); b.box((0, 0, .12 + (L - .12) / 2), (.017, .006, L - .12), m, r=.003); return b.done()
def plate2(c, p, w=.34, chip=True):
    """white glazed plate with a painted blue rim, empty: only a scratch or two and the lamp's reflection"""
    p = V(p); R = w / 2; b = Batch(c); wh, bl = gloss('china', (.86, .84, .8), .1, var=.08), gloss('chinab', (.05, .13, .42), .1, var=.2); P0 = [(0, .58), (.012, .6), (.03, .8), (.052, .99), (.057, 1.0), (.057, .985), (.036, .76), (.02, .64), (.014, .56), (.0135, 1e-5)]; b.turn(p, [(z * w / .34 * .82, r * R) for z, r in P0], wh, 56); q = lambda r: (.036 + (.057 - .036) * (r - .76) / (.985 - .76)) * w / .34 * .82 + .0012
    [b.turn(p, [(q(a), a * R), (q(e), e * R)], bl, 56) for a, e in ((.93, .965), (.86, .875))]; [b.blob(p + V((.815 * R * math.cos(k * math.pi / 8), .815 * R * math.sin(k * math.pi / 8), q(.815))), (.008, .008, .0012), bl, 8) for k in range(16)]; return b.done()
def cutlery(c, p, w=.34):
    b = Batch(c); m = metal('steelf', (.78, .79, .82), .16, 0); x, y, z = p
    for s in (-1, 1): X = x + s * (w / 2 + .045); b.box((X, y - .03, z + .006), (.014, .15, .005), m, r=.002); b.blob((X, y + .07, z + .009), (.021, .034, .006), m, 14) if s > 0 else [b.box((X + q, y + .085, z + .007), (.0045, .055, .004), m, r=.001) for q in (-.013, -.0045, .0045, .013)] + [b.box((X, y + .052, z + .007), (.032, .02, .004), m, r=.002)]
    b.done()
def roast(c, p=(0, 0, 0), w=.42, steam=False):
    """whole roast chicken: glazed skin with darker spots, crossed legs, potatoes, lemon, herbs"""
    p = V(p); plate2(c, p, w); s = w / .42; sk = G('roastk', (.7, .27, .05), .2, .5, .04); v = sk.pos(); n = sk.noise(v, 11.0, 5); col = sk.mix(sk.ramp(n, .3, .7), (.93, .45, .09), (.4, .11, .018)); sk.set('Base Color', col); sk.set('Emission Color', col); sk.set('Coat Weight', .8); sk.set('Coat Roughness', .08); sk.set('Subsurface Weight', .15); sk.set('Subsurface Scale', .02); sk.bump(sk.add(sk.noise(v, 70.0, 4), sk.mul(sk.cell(v, 150.0), .7)), .5, .004); m = MATS['roastk']; bn = gloss('bonem', (.93, .86, .72), .3); q = lambda *a: p + V(a) * s
    b = Batch(c); b.blob(q(-.012, .012, .105), (.118 * s, .088 * s, .078 * s), m, 28); b.blob(q(-.055, .0, .125), (.075 * s, .07 * s, .066 * s), m, 22); b.done()
    for y in (-.072, .078): b = Batch(c); b.blob(q(.045, y, .1), (.066 * s, .036 * s, .047 * s), m, 20); d = V((.105, -y * .45, .03)) * s; a = q(.075, y, .105); b.tube(a, a + d, .03 * s, m, 14, .013 * s); b.tube(a + d * .95, a + d * 1.32, .0085 * s, bn, 8); [b.blob(a + d * 1.34 + V((0, e * .009 * s, .004 * s)), .0125 * s, bn, 10) for e in (-1, 1)]; b.blob(q(-.07, y * 1.12, .115), (.05 * s, .021 * s, .032 * s), m, 16); b.done()
    b = Batch(c); po, le, li, pr, to = gloss('potat', (.85, .52, .12), .3, .03, bumps=.3), gloss('lem', (1, .78, .08), .25, .05), gloss('lemi', (1, .9, .45), .2, .06), gloss('pars', (.08, .32, .04), .5, .02), gloss('chto', (.8, .06, .03), .1, .04); rn = random.Random(6)
    for k in range(17):
        a = -.25 + k * .39 + rn.uniform(-.07, .07); r = rn.uniform(.128, .148); x, y = r * math.cos(a) * 1.02, r * math.sin(a)
        if k % 3 == 0: b.blob(q(x, y, .042), .021 * s, to, 14); b.blob(q(x, y, .063), (.007 * s,) * 3, pr, 6)
        else: b.blob(q(x, y, .04), (.031 * s, .024 * s, .021 * s), po, 12)
        for _ in range(3): e = rn.uniform(0, 6.28); b.blob(q(x + .02 * math.cos(e), y + .02 * math.sin(e), .052 + rn.uniform(0, .012)), (.011 * s, .007 * s, .005 * s), pr, 6)
    for x, y, r_ in ((-.135, -.075, .5), (.12, -.1, -.4)): b.turn(q(x, y, .06), [(0, .03 * s), (.007 * s, .03 * s)], le, 20, rot=(.9, 0, r_)); b.turn(q(x, y, .06), [(.008 * s, .026 * s), (.0085 * s, .0005)], li, 20, rot=(.9, 0, r_)); b.turn(q(x, y, .06), [(-.001 * s, .026 * s), (-.0015 * s, .0005)], li, 20, rot=(.9, 0, r_))
    b.done()
BEERP = [(0, .02), (.004, .031), (.012, .034), (.15, .034), (.17, .0325), (.192, .025), (.212, .0165), (.235, .0135), (.275, .0128), (.279, .0152), (.29, .0152), (.292, .0128)]
def beer(c, p=(0, 0, 0), s=1.15, col='amber', level=.6, cap=False, label=True, seed=1):
    """glass bottle with a real label, beer inside, cold drops on the glass. origin = bottom"""
    p = V(p); i = nid(); C = dict(amber=(.62, .2, .025), green=(.03, .38, .09))[col]; g = glass('bott' + col, C, .03, .06, .82); b = Batch(c, i); b.turn(p, [(z * s, r * s) for z, r in BEERP], g, 32)
    if level: b.turn(p, [(.008 * s, .029 * s), (.012 * s, .031 * s)] + [(z * s, .031 * s) for z in (.05, level * .16)] + [(level * .16 * s + .0004, .0005)], glass('ale' + col, mul(C, .75), .05, .1, .5), 24); b.turn(p, [(level * .16 * s, .0312 * s), ((level * .16 + .008) * s, .0312 * s)], gloss('foam', (.95, .85, .62), .8, .08), 24)
    if cap: b.turn(p, [(.284 * s, .017 * s), (.296 * s, .0165 * s), (.299 * s, .0005)], metal('capm', (.75, .16, .1), .3, 0), 22)
    b.turn(p, [(.236 * s, .0143 * s), (.262 * s, .0139 * s)], gloss('foilg', (.8, .56, .16), .25), 24); rn = random.Random(seed); dw = glass('dew', (.95, .98, 1), .02, .05, .7)
    for _ in range(54): a, z = rn.uniform(math.pi, 2 * math.pi), rn.uniform(.012, .2); r = .0345 if z < .16 else .0345 - (z - .16) * .33; b.blob(p + V((r * math.cos(a), r * math.sin(a), z)) * s, (.0016 * s * rn.uniform(.6, 1.6),) * 2 + (.0021 * s * rn.uniform(.6, 1.7),), dw, 6)
    b.done()
    if label:
        n = 28; m = pic_label('beerl' + col, (196, 28, 26) if col == 'amber' else (16, 92, 52)); vs = [p + V((.0352 * s * math.cos(-math.pi * 1.35 + 1.7 * math.pi * k / n), .0352 * s * math.sin(-math.pi * 1.35 + 1.7 * math.pi * k / n), z * s)) for z in (.042, .128) for k in range(n + 1)]; me = bpy.data.meshes.new('lab'); me.from_pydata(vs, [], [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]); U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % (n + 1)) / n, l.vertex_index // (n + 1))) for l in me.loops]; me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('lab', me); o.pass_index = i; c.objects.link(o)
def noodle_pack(c, p=(0, 0, 0), w=.2, open_=True, seed=1):
    """crinkled bag lying flat or standing against something: rotate it with group()"""
    n = 14; h = w * .78; rn = random.Random(seed); vs = [(((i / n) - .5) * w, -.018 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) - .0035 * math.sin(i * 2.7 + j * 1.9 + seed) , ((j / n) - .5) * h) for j in range(n + 1) for i in range(n + 1)]; me = bpy.data.meshes.new('pk'); me.from_pydata([V(p) + V(v) for v in vs], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % (n + 1)) / n, (l.vertex_index // (n + 1)) / n)) for l in me.loops]; me.materials.append(pic_pack()); me.shade_smooth(); o = bpy.data.objects.new('pk', me); o.pass_index = nid(); c.objects.link(o); return o
def table2(c, x, y, w=.95, d=.62, h=.76, col=(.34, .18, .09), name=None, cloth_=None):
    """old wooden table: boards, apron, turned legs"""
    m = wood(name or 'tabl%s' % str(col), col, 0, rough=.32, worn=1.0); lg = wood('tleg%s' % str(col), mul(col, .8), 2, rough=.5); b = Batch(c); n = 4; [b.box((x, y - d / 2 + (i + .5) * d / n, h - .02), (w, d / n - .004, .04), m, r=.008) for i in range(n)]; b.box((x, y - d / 2 + .04, h - .085), (w - .1, .025, .09), lg); [b.box((x + s * (w / 2 - .05), y, h - .085), (.025, d - .1, .09), lg) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): q = V((x + sx * (w / 2 - .055), y + sy * (d / 2 - .055), 0)); b.turn(q, [(0, .018), (.05, .022), (.09, .016), (.14, .026), (.3, .03), (.5, .024), (.54, .032), (.57, .022), (.6, .034), (h - .04, .034)], lg, 14)
    b.done()
def chair2(c, x, y, yaw=1, col=(.26, .13, .07)):
    m = wood('chr%s' % str(col), col, 2, rough=.4, worn=1.0); b = Batch(c); b.box((x, y, .475), (.42, .42, .035), m, r=.014); [b.tube((x + sx * .2, y + sy * .18, 0), (x + sx * .16, y + sy * .16, .46), .017, m, 10, .023) for sx in (-1, 1) for sy in (-1, 1)]; [b.tube((x - .18, y + sy * .17, .2), (x + .18, y + sy * .17, .2), .012, m, 8) for sy in (-1, 1)]; b.tube((x, y - .17, .2), (x, y + .17, .2), .012, m, 8)
    for sy in (-1, 1): b.tube((x - yaw * .175, y + sy * .17, .47), (x - yaw * .24, y + sy * .17, 1.02), .021, m, 10, .015)
    [b.tube((x - yaw * .178, y + k * .07, .49), (x - yaw * .232, y + k * .07, .95), .009, m, 8) for k in (-1, 0, 1)]; b.box((x - yaw * .24, y, .98), (.026, .4, .1), m, r=.01); b.done()

def tie(c, col=(.55, .05, .06)):
    """a striped tie, origin = knot, hangs down 0.42. Faces +x (side view)"""
    m = cloth('tie%s' % str(col), col, mul(col, .7)); m2 = cloth('tie2%s' % str(col), tuple(q + (w - q) * .35 for q, w in zip(col, (.8, .88, 1))), col); b = Batch(c); b.box((0, 0, 0), (.035, .06, .045), m, r=.01); n = 6; [b.box((.004 + .012 * math.sin(k * .5), 0, -.045 - k * .06), (.014, .055 + .065 * (k / n), .066), (m, m2)[k % 2], r=.003) for k in range(n)]; b.box((.004, 0, -.4), (.012, .07, .07), m, rot=(.785, 0, 0), r=.003); return b.done()
def umbrella(c, col=(.6, .05, .06)):
    """origin = hand on the handle, canopy .62 above"""
    b = Batch(c); m = cloth('umb%s' % str(col), col); ir = metal('lampi', (.05, .06, .07), .35, .3); n = 32; R = .62; prof = [(.62 + .2 * math.cos(q * math.pi / 2 / 8) , R * math.sin(q * math.pi / 2 / 8)) for q in range(9)]; vs = [V((r * math.cos(2 * math.pi * i / n) * (1 - .05 * (i % 4 == 2) * r), r * math.sin(2 * math.pi * i / n) * (1 - .05 * (i % 4 == 2) * r), z - (.035 * r / R if i % 4 == 0 else 0))) for z, r in prof for i in range(n)]
    b._a(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)], m, True); b.tube((0, 0, -.1), (0, 0, .88), .011, ir); return b.done()
def shelf(c, x, z, w, y=1.6, items='jars', empty=.0, seed=1, col=(.34, .19, .1)):
    """wall shelf on brackets: glass jars (empty = share with nothing in them), books or binders"""
    wd = wood('shelfw', col, 0); b = Batch(c); rn = random.Random(seed); b.box((x, y - .11, z), (w, .2, .028), wd); [b.box((x + s * w * .38, y - .06, z - .06), (.02, .1, .1), metal('iron', (.05, .055, .07), .45, .5)) for s in (-1, 1)]; X = x - w / 2 + .05
    while X < x + w / 2 - .04:
        if items == 'jars': r = rn.uniform(.035, .05); h = rn.uniform(.1, .16); b.turn((X, y - .11, z + .014), [(0, r), (h * .8, r), (h * .9, r * .75), (h, r * .75)], glass('jarg', (.75, .88, .9), .04, .04, .85), 16); b.tube((X, y - .11, z + .014 + h), (X, y - .11, z + .034 + h), r * .85, metal('jarl', (.5, .36, .14), .3, .3), 14); rn.random() >= empty and b.tube((X, y - .11, z + .018), (X, y - .11, z + .018 + h * rn.uniform(.15, .6)), r * .88, gloss('fill%d' % rn.randrange(3), ((.6, .35, .1), (.7, .6, .4), (.35, .12, .06))[rn.randrange(3)], .7), 14); X += r * 2 + .03
        else: w_, h = (rn.uniform(.025, .05), rn.uniform(.17, .25)) if items == 'books' else (.055, .26); k = rn.randrange(5); b.box((X, y - .11, z + .014 + h / 2), (w_, .16, h), gloss('bkc%d' % k, ((.4, .1, .08), (.1, .22, .34), (.12, .28, .18), (.5, .34, .12), (.26, .13, .28))[k], .6), r=.004); items == 'binders' and b.box((X, y - .195, z + .19), (.035, .006, .06), gloss('lbl', (.85, .83, .78), .6)); X += w_ + .004
    b.done()
def wallclock(c, x, z, y=1.6, r=.16, hour=9.8, col=(.3, .06, .05)):
    b = Batch(c); b.tube((x, y, z), (x, y - .05, z), r, gloss('clkr%s' % str(col), col, .25), 36); fc = gloss('clkf', (.9, .87, .78), .5, .1, var=.08); b.tube((x, y - .05, z), (x, y - .054, z), r * .86, fc, 36); k_ = gloss('blk', (.01, .01, .01)); [b.box((x + r * .72 * math.sin(a), y - .057, z + r * .72 * math.cos(a)), (.008, .004, .022 if i % 3 else .036), k_, rot=(0, a, 0), r=.001) for i in range(12) for a in [i * math.pi / 6]]
    for a, L in ((hour * math.pi / 6, .45), (hour % 1 * 2 * math.pi, .68)): b.box((x + r * L / 2 * math.sin(a), y - .062, z + r * L / 2 * math.cos(a)), (.011, .004, r * L), k_, rot=(0, a, 0), r=.001)
    b.done()
def plantpot(c, x, y, h=.9, seed=1, z=0):
    """floor plant with real bending leaves"""
    rn = random.Random(seed); b = Batch(c); b.turn((x, y, z), [(0, .1), (.02, .11), (.22, .145), (.23, .155), (.26, .155), (.26, .135), (.22, .13), (.22, .001)], gloss('potc', (.5, .2, .1), .5, bumps=.2), 24); lf = [gloss('lfa', (.05, .2, .07), .35, .02), gloss('lfb', (.1, .3, .08), .35, .02)]
    for k in range(17):
        a, t = rn.uniform(0, 6.28), rn.uniform(.25, 1); L = h * rn.uniform(.5, .85); P0 = [V((x + math.cos(a) * L * t * .75 * u ** 1.4, y + math.sin(a) * L * t * .5 * u ** 1.4, z + .22 + L * (u - .42 * t * u * u * 1.2))) for u in [i / 9 for i in range(10)]]; sd = V((-math.sin(a), math.cos(a), 0)); W = [.045 * math.sin(math.pi * min(1, .06 + u * .97)) for u in [i / 9 for i in range(10)]]; vs = [p + sd * w * e + V((0, 0, -abs(e) * w * .25)) for p, w in zip(P0, W) for e in (-1, 0, 1)]; b._a(vs, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(9) for j in (0, 1)], lf[k % 2], True)
    b.done()
def counter(c, x0, x1, y=1.24, col=(.2, .36, .36), tiles=(.62, .56, .46), stove=True):
    """old kitchen row: cupboards with handles, worn top, tap, tiles, a stove with a dead flame"""
    b = Batch(c); cb, tp, hd = paint('cab', col, (.4, .28, .16), age=1.3, world=False), wood('ctop', (.36, .2, .1), 0, rough=.3, worn=1.0), metal('hand', (.6, .45, .2), .3, .3); w = x1 - x0; n = max(2, round(w / .42)); d = w / n; tl = gloss('tile', tiles, .15, var=.3); k = int(w / .125)
    b.box(((x0 + x1) / 2, y, .46), (w, .58, .8), cb); b.box(((x0 + x1) / 2, y - .01, .885), (w + .04, .66, .05), tp); b.box(((x0 + x1) / 2, y + .03, .04), (w - .04, .5, .08), gloss('blk', (.01, .01, .01)))
    for i in range(n): X = x0 + (i + .5) * d; b.box((X, y - .3, .4), (d - .03, .025, .62), cb); b.box((X, y - .316, .4), (d - .13, .012, .5), cb); b.box((X, y - .3, .79), (d - .03, .025, .12), cb); b.tube((X - .05, y - .335, .79), (X + .05, y - .335, .79), .008, hd, 8); b.tube((X + d * .36, y - .335, .5), (X + d * .36, y - .335, .62), .008, hd, 8)
    [b.box((x0 + (i + .5) * w / k, 1.592, .98 + j * .1), (w / k - .006, .018, .094), tl, r=.004) for i in range(k) for j in range(2)]
    if stove:
        X = x1 - .33; en, bk = gloss('enamw', (.72, .7, .64), .2, bumps=.05), gloss('blkg', (.02, .02, .025), .15); b.box((X, y - .02, .46), (.62, .64, .88), en); b.box((X, y - .345, .4), (.5, .02, .42), en); b.box((X, y - .36, .4), (.36, .01, .24), bk); b.tube((X - .2, y - .385, .64), (X + .2, y - .385, .64), .012, hd, 8); b.box((X, y - .02, .915), (.62, .6, .02), bk)
        for i in range(4): b.tube((X - .21 + i * .14, y - .345, .81), (X - .21 + i * .14, y - .38, .81), .026, bk, 14); b.box((X - .21 + i * .14, y - .385, .82), (.006, .006, .03), en, r=.001)
        for s in (-1, 1): b.turn((X + s * .15, y - .05, .925), [(0, .1), (.012, .1), (.012, .086), (0, .086)], hd, 20); [b.box((X + s * .15, y - .05, .945), (.22, .012, .012), bk, rot=(0, 0, r_)) for r_ in (0, 1.571)]
    b.done()
def pot(c, w=.36, col=(.52, .5, .48)):
    """dented aluminium pot with two handles, origin = bottom"""
    r, h = w / 2, w * .5; b = Batch(c); m = metal('potm', col, .28, .12); b.turn((0, 0, 0), [(0, .002), (.0, r * .9), (.012, r * .96), (h * .96, r), (h, r * 1.03), (h, r * .97), (h * .94, r * .95), (.02, r * .92), (.014, .002)], m, 40); bk = gloss('blkh', (.03, .025, .025), .4)
    for s in (-1, 1): P0 = [V((s * (r * .98 + .05 * math.sin(a)), .055 * math.cos(a), h * .78)) for a in [math.pi * i / 8 for i in range(9)]]; b.path(P0, .011, bk)
    return b.done()
def books(c, x, y, z, n=4, seed=1):
    rn = random.Random(seed); b = Batch(c)
    for k in range(n): t = rn.uniform(.03, .05); w = rn.uniform(.2, .26); a = rn.uniform(-.25, .25); q = (seed + k) % 5; b.box((x, y, z + t / 2), (w, .17, t), gloss('bkc%d' % q, ((.4, .1, .08), (.1, .22, .34), (.12, .28, .18), (.5, .34, .12), (.26, .13, .28))[q], .6), rot=(0, 0, a), r=.005); b.box((x + .006, y - .003, z + t / 2), (w - .01, .172, t - .014), gloss('pages', (.85, .8, .68), .9), rot=(0, 0, a), r=.002); z += t
    b.done(); return z
def laptop(c, e=1.6):
    """origin = middle of the base, screen side faces -x (a sitter on the left sees it)"""
    b = Batch(c); m = metal('lapm', (.36, .38, .42), .35, 0); b.box((0, 0, .008), (.24, .32, .014), m, r=.006); b.box((-.02, 0, .0165), (.14, .28, .003), gloss('blk', (.01, .01, .01)), r=.001); b.box((.145, 0, .115), (.01, .32, .21), m, rot=(0, .22, 0), r=.004); b.done(); s = rbox((.138, 0, .115), (.003, .295, .185), gloss('lapscr', (.6, .78, 1), .3, e), c, rot=(0, .22, 0), r=0); return s
def paperbin(c, x, y, r=.2, h=.46):
    """wire waste basket stuffed with CVs"""
    b = Batch(c); m = metal('wire', (.12, .14, .17), .3, .1); n = 26; R0 = r * .74
    for k in range(n):
        a = 2 * math.pi * k / n; e = 2 * math.pi * (k + 3) / n; f = 2 * math.pi * (k - 3) / n; [b.tube((x + R0 * math.cos(a), y + R0 * math.sin(a), .01), (x + r * math.cos(q), y + r * math.sin(q), h), .0045, m, 5) for q in (e, f)]
    for z in (.012, h * .5, h): q = R0 + (r - R0) * z / h; P0 = [V((x + q * math.cos(2 * math.pi * i / 30), y + q * math.sin(2 * math.pi * i / 30), z)) for i in range(31)]; b.path(P0, .011 if z == h else .007, m, 6)
    b.done(); rn = random.Random(2); cv = pic_cv()
    for k in range(9): card(c, (x + rn.uniform(-.07, .07), y + .1 - k * .024, .22 + rn.uniform(0, .27)), .21, .28, cv, rot=(rn.uniform(-.25, .1), rn.uniform(-.7, .7), rn.uniform(-.3, .3)), curl=rn.uniform(.1, .5))
