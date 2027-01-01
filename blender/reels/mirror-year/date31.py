"""the ending: his scream breaks the SCREEN itself; the pieces hang in the air, then slam together into 31 / DECEMBER / RELEASING, one per beat, his year inside the numbers. Black film-trailer look: no fireworks, no colour (Anisagi 30 Dec: colourful fireworks + stacked bold words = "an Indian dad posting status"); on every beat a cold light goes off behind the glass.
a = seconds since the burst (inner 19.71). Beats: 1.523 (31), 2.028 (DECEMBER), 2.533 (RELEASING + sky), 3.04, 3.545, 4.05 (biggest), black at END"""
import os, sys, math, random, numpy as np, bpy
from low import *
import stick_stage, stickfig, reelkit, rich
from mathutils import Matrix, Euler, Vector as Vec
from shapely.geometry import Polygon, MultiPoint, box
from shapely.ops import unary_union, voronoi_diagram, triangulate
from shapely import constrained_delaunay_triangles as cdt
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); BEAT = 60 / 118.69; B0 = 1.523; END = 4.95
HITS = [B0 + k * BEAT for k in range(7)]   # the 7th blows the date into the lens
D, FOV = 4.0, 40.; HH = 2 * D * math.tan(math.radians(FOV / 2)); WW = HH * 9 / 16; CZ = 1.5
def ez(t, a, b): return max(0., min(1., (t - a) / (b - a)))
def load(n, wide=None): return Image.open(HERE + '/year/' + n + '.jpg').convert('RGB')
def cold(n):
    """a memory seen in cold broken glass: little colour, deep blacks"""
    q = np.asarray(load(n)).astype(np.float32) / 255; g = q @ np.array([.3, .59, .11], np.float32); g = np.clip(g / np.percentile(g, 97), 0, 1) ** 1.25; q = np.clip(q / np.percentile(q, 97), 0, 1) ** 1.25; q = (q * .35 + g[..., None] * .65) * np.array([.80, .93, 1.], np.float32) * .92; return Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8))
def emit(name, im, k):
    m = rich.picture(name, im, .12, k, .6); return m
def outline(txt, size, font='MontserratXB', sp=1.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(HERE + '/../../tools/fonts/%s.ttf' % font, check_existing=True); cu.space_character = sp; cu.body = txt; cu.size = size; cu.resolution_u = 6; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
    P = [Polygon([me.vertices[i].co[:2] for i in f.vertices]) for f in me.polygons]; g = unary_union([p.buffer(1e-5) for p in P if p.is_valid and p.area > 1e-9]); bpy.data.objects.remove(o); x0, y0, x1, y1 = g.bounds
    from shapely.affinity import translate; return translate(g, -(x0 + x1) / 2, -y0)
def cells(shape, pts):
    x0, y0, x1, y1 = shape.bounds; V_ = voronoi_diagram(MultiPoint(pts), envelope=box(x0 - .5, y0 - .5, x1 + .5, y1 + .5)); out = []
    for q in V_.geoms:
        r = shape.intersection(q)
        for p in (r.geoms if hasattr(r, 'geoms') else [r]):
            if p.geom_type == 'Polygon' and p.area > 4e-5: out.append(p)
    return out
def slab(c, p, cx, cy, th, mat, side, uv, idx, both=False):
    """one piece of glass: front with picture, dark back, bright broken edge; origin in its middle"""
    vs, fs, mi, uvs = [], [], [], []
    for t in cdt(p).geoms:
        k = len(vs); q = list(t.exterior.coords)[:3]; ar = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]); q = q if ar > 0 else q[::-1]
        vs += [(x - cx, -th / 2, y - cy) for x, y in q]; fs.append((k, k + 1, k + 2)); mi.append(0); uvs += [uv(x, y) for x, y in q]
        k = len(vs); vs += [(x - cx, th / 2, y - cy) for x, y in q]; fs.append((k + 2, k + 1, k)); mi.append(0 if both else 1); uvs += [uv(x, y) for x, y in q]
    for ring in [p.exterior] + list(p.interiors):
        q = list(ring.coords)
        for (x, y), (u, v) in zip(q, q[1:]): k = len(vs); vs += [(x - cx, -th / 2, y - cy), (u - cx, -th / 2, v - cy), (u - cx, th / 2, v - cy), (x - cx, th / 2, y - cy)]; fs.append((k, k + 1, k + 2, k + 3)); mi.append(1); uvs += [(0, 0)] * 4
    me = bpy.data.meshes.new('gl'); me.from_pydata(vs, [], fs); me.materials.append(mat); me.materials.append(side); [setattr(f, 'material_index', m) for f, m in zip(me.polygons, mi)]; U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', uvs[l.vertex_index]) for l in me.loops]
    if both:   # second picture layout: one whole memory fits into this piece
        x0, y0, x1, y1 = p.bounds; f = max((x1 - x0) / 1.5, y1 - y0); U2 = me.uv_layers.new(name='mem')
        for l in me.loops: v_ = me.vertices[l.vertex_index].co; U2.data[l.index].uv = ((v_.x + cx - (x0 + x1) / 2) / f / 1.5 + .5, (v_.z + cy - (y0 + y1) / 2) / f + .5)
        me.uv_layers[0].active_render = True
    o = bpy.data.objects.new('gl', me); o.pass_index = idx; c.objects.link(o); return o
def s_date(c, cam):
    rc = random.Random(3); rn = lambda a, b: rc.uniform(a, b); world((.02, .03, .06), .04); side = gloss('glside', (.55, .80, .86), .08, .55); side2 = gloss('glside2', (.55, .68, .80), .06, .22)
    # 1. the screen
    im = load('burst'); scr = emit('scr', im, 1.0); C = (0, .12); pts = [(C[0] + r_ * math.cos(q), C[1] + r_ * math.sin(q)) for k in range(96) for r_, q in [(.06 + 1.75 * (k / 96) ** 1.25 * rn(.85, 1.15), k * 2.399 + rn(-.3, .3))]]
    A = []
    for k, p in enumerate(cells(box(-WW / 2, -HH / 2, WW / 2, HH / 2), pts)):
        x, y = p.centroid.coords[0]; o = slab(c, p.buffer(-.0015), x, y, .02, scr, side, lambda u, v: (u / WW + .5, v / HH + .5), 900 + k, True) if p.buffer(-.0015).geom_type == 'Polygon' else None
        if o is None: continue
        d = V((x - C[0], 0, y - C[1])); L = d.length; A.append((o, V((x, 0, CZ + y)), d * rn(1.0, 1.9) + V((rn(-.12, .12), -rn(.5, 2.9) * math.exp(-L * .7), rn(-.1, .25))), Euler([rn(-1, 1) * 3.2 for _ in range(3)]), rn(0, 1)))
    # 2. the date, made of broken mirror
    YR = [emit('yr%d' % k, cold(n), .86) for k, n in enumerate(('0flame', '1drink', '2throw', '5phone', '4sink', '6scream', '3dad'))]; ice = Image.new('RGB', (64, 64)); a_ = np.zeros((64, 64, 3)); a_[:] = np.linspace(1, .62, 64)[:, None, None] * np.array([235, 244, 255]); white = emit('white31', Image.fromarray(a_.astype(np.uint8)), 1.15)
    LN = []
    for txt, w, z0, n, th, h0 in (('31', 1.42, 1.34, 46, .12, 0), ('DECEMBER', 1.36, 1.115, 0, .02, 1), ('RELEASING', .74, 3.02, 0, .01, 2)):
        g = outline(txt, 1., *(('AntonOFL', 1.) if h0 == 0 else ('Oswald500', 1.75))); f = w / (g.bounds[2] - g.bounds[0]); from shapely.affinity import scale; g = scale(g, f, f, origin=(0, 0)); x0, y0, x1, y1 = g.bounds; pc = []; hh = y1 - y0
        for k, p in enumerate(cells(g, [(rn(x0, x1), rn(y0, y1)) for _ in range(n)]) if n else g.geoms):
            q = p if h0 else p.buffer(-.004); q = max(q.geoms, key=lambda s: s.area) if q.geom_type == 'MultiPolygon' else q
            if q.is_empty: continue
            x, y = q.centroid.coords[0]; tx, ty = (rn(-.012, .012), rn(-.012, .012)) if not h0 else (0, 0); asp = 1.5 * hh / w; au = min(1, w / hh / 1.5); o = slab(c, q, x, y, th, YR[0] if not h0 else white, side2, lambda u, v: (((u - x0) / w - .5) * au + .5 + tx, (v - y0) / hh * min(1, asp) + (1 - min(1, asp)) / 2 + ty), 10 + h0)
            an = rn(0, 2 * math.pi); pc.append((o, V((x, 0, z0 + y)), V((math.cos(an) * rn(1.2, 2.6), rn(-3.0, .6), math.sin(an) * rn(1.6, 3.0))), Euler([rn(-1, 1) * 7 for _ in range(3)]), rn(0, 1), Euler([rn(-.05, .05) for _ in range(3)]) if not h0 else Euler((0, 0, 0))))
        LN.append((pc, HITS[h0], h0))
    DU = []   # glass dust thrown out by the hits
    for k in range(150): sz = rn(.004, .013); me = bpy.data.meshes.new('du'); me.from_pydata([V((sz, 0, 0)), V((-sz * .6, 0, sz)), V((-sz * .5, 0, -sz))], [], [(0, 1, 2)]); me.materials.append(side2); o = bpy.data.objects.new('du', me); o.pass_index = 999; c.objects.link(o); an = rn(0, 6.283); DU.append((o, V((rn(-.6, .6), -.1, rn(1.4, 2.2))), V((math.cos(an) * rn(.6, 3.2), rn(-3.2, -.3), math.sin(an) * rn(.6, 2.6) + .5)), [rn(-20, 20) for _ in range(3)]))
    # 3. wet black floor, sky behind
    fl = gloss('wet', (.010, .012, .018), .10, 0, coat=1.) ; FL = rbox((0, 3, .99), (14, 16, .06), fl, c, r=0, idx=3)
    T2, T3, T4, T5 = HITS[2:6]; yy, xx = np.mgrid[0:320, 0:180].astype(np.float32); hz = np.exp(-(((xx - 90) / 40) ** 2 + ((yy - 150) / 62) ** 2)) + .35 * np.exp(-(((xx - 90) / 100) ** 2 + ((yy - 200) / 26) ** 2)); hz = hz[..., None] * np.array([.30, .42, .56], np.float32)   # a cold light behind the glass
    SI = bpy.data.images.new('sky31', 180, 320); sk = rich.picture('sky31', Image.new('RGB', (180, 320)), 1., 1.0); SI = bpy.data.images['sky31'] if 'sky31' in bpy.data.images else SI; SI = [n for n in sk.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image; card(c, (0, 5.0, 2.75), 5.2, 9.2, sk, idx=4)
    K1 = light('SPOT', (-2.2, -3.0, 4.2), (0, 0, 1.6), 0, (.80, .90, 1), .05, c, 60, .5); K2 = light('SPOT', (1.6, 2.4, 3.4), (0, 0, 1.6), 0, (.70, .84, 1), .1, c, 80, .6); K3 = light('SPOT', (-1.8, 2.4, 3.0), (0, 0, 1.6), 0, (.45, .65, 1), .1, c, 80, .6)
    def upd(t, a_):
        a = t - 100; u = (1 - math.exp(-min(a, 1.0) / .15)) * .47 + .02 * min(a, 1.0); mem = a > .40; back = ez(a, 1.02, B0 - .02) ** 2.6   # flies, hangs, is sucked back
        for o, p, v, r, w in A:
            q = p + v * u; s = 1 - back; tgt = V((p.x * .55, .1, 1.75 + (p.z - CZ) * .25)); q = q.lerp(tgt, back); o.location = q; k = u * 1.25 + .06 * a + back * 3; k = k if not mem else k * (1 - .72 * ss(ez(a, .40, .62)) * (1 - back)); me = o.data; lit = a > .40 + .34 * w; me.uv_layers[1 if lit else 0].active_render = True; me.materials[0] = YR[int(w * 6.99)] if lit else scr; o.rotation_euler = (r.x * k, r.y * k, r.z * k); o.scale = [max(.001, 1 - .75 * back)] * 3; o.hide_render = a >= B0 - .02
        hit = max([math.exp(-(a - h) * 8) * (1 if k in (0, 1, 5, 6) else .55) for k, h in enumerate(HITS) if a >= h - .005] or [0])
        for pc, h, li in LN:
            for o, p, v, r, w, r0 in pc:
                s0 = h - .40 - .10 * w; k = ez(a, s0, h - .17 * (1 - w)) ** 2.4; bl = max(0, a - HITS[6]); m = 1 - k; j = hit * .035 * (li == 0 or a > HITS[2]); o.hide_render = a < s0; o.location = p + V((v.x * 1.3, -abs(v.y) * 3.2 - 2.2, v.z * 1.0)) * (1 - math.exp(-bl / .22)) * (bl > 0) + v * m + V((v.x * .02, -abs(v.y) * .10, v.z * .02)) * j * 6; o.rotation_euler = (r0.x + r.x * (m + bl * .8) + r.x * j * .4, r0.y + r.y * m, r0.z + r.z * m + r.z * j * .4)
        for o, p, v, r in DU:
            z = max([h for h in (HITS[0], HITS[5], HITS[6]) if a >= h - .005] or [99]); q = a - z; o.hide_render = q < 0 or q > .9; g = 1 - math.exp(-max(q, 0) / .28); o.location = p + v * g * .8 - V((0, 0, 1.1)) * max(q, 0) ** 2; o.rotation_euler = [w * max(q, 0) for w in r]
        n = int(max(0, a - B0 + .005) / (BEAT / 2)); m_ = YR[(0, 1, 2, 6, 4, 3, 5)[min(n, 99) % 7]] if a < T5 - .005 else YR[5]
        for o, *_ in LN[0][0]: o.data.materials[0] = m_
        FL.hide_render = a < B0 - .30; bk = (a >= B0 - .005) * (.05 + max([math.exp(-(a - h) * 4.2) * q for h, q in zip(HITS, (.75, .45, .35, .45, .45, .95, .8)) if a >= h - .005] or [0])); s_ = np.clip(hz * bk * 235 + np.random.default_rng(int(a * 24)).normal(0, 1.2, hz.shape).astype(np.float32), 0, 255); SI.pixels.foreach_set((np.concatenate([s_[::-1], np.full((320, 180, 1), 255, np.float32)], 2).astype(np.float32) / 255).ravel()); SI.update()
        glow = sum(math.exp(-(a - h) * 3.2) * q for h, q in zip(HITS[2:], (.8, .7, .8, 1.6)) if a >= h - .005); K1.data.energy = 260 * (a < B0) + 420 * (a >= B0); K2.data.energy = 1500 * glow; K3.data.energy = 900 * glow * (a >= HITS[3] - .005)
        dz = ez(a, B0 - .28, B0); far = 4.7; yaw = mix(.0, .62, ss(ez(a, .12, 1.15))); yaw = mix(yaw, -.20, dz ** 1.5) if a < B0 else mix(-.20, .13, ss(ez(a, B0, END))); dist = mix(mix(D, 3.35, ez(a, 0, 1.1)), 2.6, math.sin(math.pi * dz) * .5) if a < B0 else mix(4.45, 3.95, ez(a, B0, END)) - .34 * hit; tz = mix(CZ, 1.72, dz); cz = mix(CZ, 1.42, dz)
        return dict(cam=((math.sin(yaw) * dist, -math.cos(yaw) * dist, cz), (0, 0, tz), FOV), roll=3.0 * math.sin(a * 1.3) * ez(a, .1, .8) * (1 - dz) + 2.2 * hit * math.sin(70 * a), shake=.055 * hit * math.sin(83 * a), air=dict(halos=[], sat=1.0, top=0, blur=0, focus=30, gain=1.1))
    return upd
