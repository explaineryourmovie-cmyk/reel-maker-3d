"""Free extra detail for every stickfig set (2026-12-22). No AI and no Claude per reel: the sets in propkit.py call dress() by themselves.
dress(c, kind, seed) fills the FREE spots of a set (kind = room gym street store) from the model packs in blender/tools/packs and gives
walls and floors a drawn surface (planks with grain, wallpaper, bricks, rubber tiles). Another seed = another furnished place.
Everything added is muted and pulled toward the wall colour, so the eye stays on the characters. Inked with the thin set line, never the bold one.
pack(c, 'kenney_furniture/books', (x, y, z), h=.2) places any model: h = height in metres (or w = width), ry = turn in degrees, 0 faces the camera.
Off: dress(..., amount=0), plan.json "detail": 0, or env DETAIL=0. amount 1 = normal, .5 = only the big pieces.
Licences: KayKit + Kenney CC0. vnb_gym is CC BY 4.0: put "3D gym models: VNB-Leo" in the caption of a reel that shows the gym."""
import bpy, math, os, random
from mathutils import Vector, Matrix
import stickfig
from stickfig import new, nid, mat, along, at, tube, ball, lathe, MATS, D
from stick_stage import box, light
PACKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'packs')
CONF = dict(amount=float(os.environ.get('DETAIL', 1)), seed=1)
_src = {}   # pack id -> (mesh, size); the mesh keeps a fake user so it survives a set change
def _load(id):
    if id in _src and _src[id][2] in bpy.data.meshes: return _src[id]
    f = os.path.join(PACKS, id + '.glb')
    if not os.path.exists(f): raise SystemExit('no model %s in blender/tools/packs' % id)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); N = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    vs, fs, mi, uv, mats = [], [], [], [], []
    for o in N:
        if o.type != 'MESH': continue
        me, M, off = o.data, o.matrix_world, len(vs); vs += [M @ v.co for v in me.vertices]; L = me.uv_layers.active
        for p in me.polygons:
            m = me.materials[p.material_index] if me.materials else None
            if m not in mats: mats.append(m)
            fs.append([off + i for i in p.vertices]); mi.append(mats.index(m)); uv += [tuple(L.data[i].uv) if L else (0, 0) for i in p.loop_indices]
    for o in N: bpy.data.objects.remove(o)
    lo, hi = [Vector([f_(v[i] for v in vs) for i in range(3)]) for f_ in (min, max)]; mid = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    me = bpy.data.meshes.new('pk_' + id); me.from_pydata([v - mid for v in vs], [], fs); U = me.uv_layers.new(); [setattr(U.data[i], 'uv', q) for i, q in enumerate(uv)]
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.use_fake_user = True; me.update(); _src[id] = (me, hi - lo, me.name); return _src[id]
def _mute(m, tint, sat, val, pull):
    """copy of a pack material that fits our look: less colour, darker, pulled toward the wall colour, no shine"""
    key = 'pk %s %s %.2f %.2f %.2f' % (m.name if m else '-', tuple(round(x, 3) for x in tint), sat, val, pull)
    if key in MATS: return MATS[key]
    q = m.copy() if m else bpy.data.materials.new(key); q.use_nodes = True; T = q.node_tree; b = next(n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color']
    h = T.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
    if s.links: T.links.new(s.links[0].from_socket, h.inputs['Color'])
    else: h.inputs['Color'].default_value = s.default_value
    x = T.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs['Factor'].default_value = pull; x.inputs['B'].default_value = (*tint, 1); T.links.new(h.outputs['Color'], x.inputs['A']); T.links.new(x.outputs['Result'], s)
    for n, v in (('Roughness', .85), ('Metallic', 0), ('Specular IOR Level', .1), ('Emission Strength', 0)):
        i = b.inputs[n]; [T.links.remove(l) for l in list(i.links)]; i.default_value = v
    MATS[key] = q; return q
def pack(c, id, p, h=None, w=None, ry=0, tint=(.2, .18, .26), sat=.8, val=.75, pull=.25, tilt=0):
    me, size, _ = _load(id); s = h / size.z if h else w / size.x if w else 1.0
    o = bpy.data.objects.new(id, me.copy()); c.objects.link(o); o.pass_index = nid(); o.location = p; o.rotation_euler = (0, tilt * D, ry * D); o.scale = (s, s, s)
    for i, m in enumerate(me.materials): o.data.materials[i] = _mute(m, tint, sat, val, pull)
    return o
# ---------- drawn surfaces: world position -> small brightness steps on the set's own colour ----------
def surface(name, kind, k=1.0):
    """kind = planks paper bricks tiles concrete. Multiplies the material's flat colour, so a set keeps its palette"""
    m = MATS.get(name)
    if not m or m.get('surf'): return
    m['surf'] = kind; T = m.node_tree; L = T.links; b = T.nodes['Principled BSDF']; col = b.inputs['Base Color'].default_value[:]
    N = lambda t, **q: (lambda n: [setattr(n, a, v) for a, v in q.items()] and n or n)(T.nodes.new('ShaderNode' + t))
    def M(op, a, b_=0.0):
        n = N('Math', operation=op)
        for i, v in enumerate((a, b_)): L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def vec(x, y, z=0.0):
        n = N('CombineXYZ')
        for i, v in enumerate((x, y, z)): L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def noise(v, sc, det=2): n = N('TexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(v, n.inputs['Vector']); return n.outputs[0]
    def rnd(v): n = N('TexWhiteNoise', noise_dimensions='3D'); L.new(v, n.inputs['Vector']); return n.outputs['Value']
    g = N('SeparateXYZ'); L.new(N('NewGeometry').outputs['Position'], g.inputs[0]); X, Y, Z = g.outputs; f = lambda v, s_: M('FLOOR', M('DIVIDE', v, s_))
    edge = lambda v, s_, w_: M('LESS_THAN', M('MULTIPLY', M('FRACT', M('DIVIDE', v, s_)), s_), w_)
    cen = lambda v: M('SUBTRACT', v, .5)
    if kind == 'planks':
        i = f(X, .3); y = M('ADD', Y, M('MULTIPLY', rnd(vec(i, 3.0)), 1.7)); r = rnd(vec(i, f(y, 1.7))); gr = noise(vec(M('MULTIPLY', X, 26.0), M('MULTIPLY', Y, 1.6), M('MULTIPLY', r, 9.0)), 1.0, 3)
        v = M('ADD', M('ADD', M('MULTIPLY', cen(r), .42), M('MULTIPLY', cen(gr), .55)), M('MULTIPLY', edge(y, 1.7, .012), -.35))
    elif kind == 'paper':   # broad soft stripes + a small repeated leaf, only just visible
        st = M('GREATER_THAN', M('FRACT', M('DIVIDE', X, .36)), .5); a = M('SUBTRACT', M('MULTIPLY', M('FRACT', M('DIVIDE', X, .18)), .18), .09); zz = M('ADD', Z, M('MULTIPLY', st, .15)); q = M('SUBTRACT', M('MULTIPLY', M('FRACT', M('DIVIDE', zz, .3)), .3), .15)
        lf = M('LESS_THAN', M('ADD', M('MULTIPLY', M('ABSOLUTE', a), 2.2), M('ABSOLUTE', q)), .05); v = M('ADD', M('ADD', M('MULTIPLY', st, .10), M('MULTIPLY', lf, .20)), M('MULTIPLY', cen(noise(vec(X, 0.0, Z), 2.5)), .2))
    elif kind == 'bricks':
        i = f(Z, .13); x = M('ADD', X, M('MULTIPLY', M('MODULO', M('ABSOLUTE', i), 2.0), .16)); r = rnd(vec(f(x, .32), i)); jt = M('MAXIMUM', edge(x, .32, .014), edge(Z, .13, .014))
        v = M('ADD', M('ADD', M('MULTIPLY', cen(r), .5), M('MULTIPLY', jt, -.4)), M('MULTIPLY', cen(noise(vec(X, 0.0, Z), 1.6)), .5))
    elif kind == 'tiles':
        r = rnd(vec(f(X, .75), f(Y, .75))); sp = M('GREATER_THAN', noise(vec(X, Y), 60.0, 0), .68); v = M('ADD', M('ADD', M('MULTIPLY', cen(r), .3), M('MULTIPLY', sp, .5)), M('MULTIPLY', M('MAXIMUM', edge(X, .75, .014), edge(Y, .75, .02)), -.45))
    else: v = M('ADD', M('MULTIPLY', cen(noise(vec(X, Y, Z), 1.3, 4)), .7), M('MULTIPLY', cen(noise(vec(X, Y, Z), 9.0, 3)), .35))   # no cracks: they read as loose hairs
    n = N('VectorMath', operation='SCALE'); n.inputs[0].default_value = col[:3]; L.new(M('ADD', M('MULTIPLY', v, k), 1.0), n.inputs['Scale']); L.new(n.outputs[0], b.inputs['Base Color'])
# ---------- recipes: the free spots of each set ----------
def _col(name, d): m = MATS.get(name); return tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) if m else d
def _room(c, rn, a):
    W, T = _col('wall', (.27, .25, .37)), _col('trim', (.55, .52, .6)); surface('wall', 'paper'); surface('floor', 'planks'); surface('door', 'planks', .5)
    y = 1.6; K_ = dict(tint=W, pull=.3); lo = mat('wains', tuple(x * .8 for x in W), rough=.9); hi = mat('wainsh', tuple(x * .98 for x in W), rough=.9); wh = MATS.get('trim') or mat('trim', T)
    for x0, x1 in ((-3.2, -.08), (1.08, 3.2)):   # panelled lower wall, stops at the door frame
        box(((x0 + x1) / 2, y - .012, .5), (x1 - x0, .02, .86), lo, c, idx=1); box(((x0 + x1) / 2, y - .03, .95), (x1 - x0, .05, .045), wh, c); n = max(1, round((x1 - x0) / .52)); w = (x1 - x0) / n
        for i in range(n): box((x0 + (i + .5) * w, y - .026, .52), (w * .74, .012, .58), hi, c)
    box((0, y - .03, 3.3), (7, .06, .05), hi, c)
    cu = mat('curtain', rn.choice([(.34, .1, .16), (.12, .2, .34), (.3, .2, .12)]), rough=.95); win = 'sky' in MATS   # curtains on a rod, folds are thin tubes
    if win:
        along(new(tube(), mat('rod', (.3, .2, .12)), c, nid()), (-1.72, y - .1, 2.4), (-.2, y - .1, 2.4), .016)   # stays under a banner (cards end at 2.44)
        for x0, s in ((-1.62, 1), (-.3, -1)):
            i = nid(); [along(new(lathe('fold', [(0, 1.15), (.35, .85), (1, 1)]), cu, c, i), (x0 + s * k * .052 + .01 * (k % 2), y - .08 - .02 * (k % 2), .98), (x0 + s * k * .05, y - .09, 2.4), .036) for k in range(4)]
    f = ['small_a', 'small_b', 'small_c', 'medium']; rn.shuffle(f)
    pics = [(.34, .2, .16), (.14, .24, .34), (.3, .26, .14)]
    def fr(n, x, z, h):   # frame with a small landscape in it: sky, hill, sun
        o = pack(c, 'kaykit_furniture/pictureframe_' + n, (x, y - .05, z), h=h, **K_); w = o.scale.x * _src['kaykit_furniture/pictureframe_' + n][1].x; q = pics.pop(rn.randrange(len(pics))); yy = y - .05 - o.scale.y * .1 - .004
        box((x, yy, z + h / 2), (w * .62, .004, h * .62), mat('pic%s' % n, q, rough=.9), c, idx=9); box((x, yy - .004, z + h * .3), (w * .62, .004, h * .22), mat('pih%s' % n, tuple(v * .5 for v in q), rough=.9), c, idx=9); at(new(ball(), mat('pis', (.6, .45, .25), rough=.9), c, 9), (x + w * .14, yy, z + h * .62), h * .06)
    fr(f[0], 1.36, 1.95, .34); fr(f[1], 1.68, 1.72, .3); fr(f[2], 1.34, 1.52, .26)
    box((-.19, y - .02, 1.22), (.075, .02, .12), wh, c)   # light switch by the door
    rc = rn.choice([(.2, .06, .09), (.07, .13, .2), (.17, .11, .06)]); rl = tuple(min(1, v * 2.3 + .05) for v in rc)   # woven rug: border, stripes, fringe
    for q, (w, d, m) in enumerate(((2.7, 1.25, rc), (2.5, 1.08, rl), (2.42, 1.0, rc))): box((.05, -.7, .002 + .002 * q), (w, d, .004), mat('rug%d' % (q % 2), m, rough=1), c, idx=10 + q % 2)
    for x in range(-5, 6): box((.05 + x * .21, -.7, .009), (.03, .78 if x % 2 else .5, .002), mat('rug1', rl), c, idx=10)
    for x in (-1.33, 1.43): [box((x, -1.28 + k * .058, .003), (.07, .018, .004), mat('rug1', rl), c, idx=10) for k in range(21)]
    if a < .75: return
    big = rn.choice([('kenney_furniture/bookcaseopen', 1.22), ('kenney_furniture/sidetabledrawers', .74)]); o = pack(c, big[0], (1.62, 1.36, 0), h=big[1], **K_)
    if big[1] > 1:
        for z in (.09, .37, .66): pack(c, 'kenney_furniture/books', (1.5 + rn.uniform(0, .14), 1.3, z), h=.19, ry=rn.choice([0, 0, 180]), **K_)
    pack(c, 'kenney_furniture/' + rn.choice(['plantsmall1', 'plantsmall2']), (1.52, 1.34, big[1]), h=.26, **K_); pack(c, 'kenney_furniture/' + rn.choice(['radio', 'books']), (1.76, 1.34, big[1]), h=.17, **K_)
    pack(c, rn.choice(['kenney_furniture/pottedplant', 'kaykit_furniture/cactus_medium_a']), (-1.78, .62, 0), h=.95, **K_)
def _gym(c, rn, a):
    surface('gw', 'bricks', 1.3); surface('gf', 'tiles'); K_ = dict(tint=(.1, .11, .14), pull=.35, sat=.7, val=.8); m = mat('duct', (.13, .14, .17), rough=.6)
    along(new(tube(), m, c, nid()), (-3.4, 1.35, 3.95), (3.4, 1.35, 3.95), .17); [along(new(tube(), mat('ductr', (.2, .21, .25)), c, nid()), (x, 1.35, 3.95), (x + .05, 1.35, 3.95), .185) for x in (-1.6, -.5, .6, 1.7)]
    for s, g in ((-1, 'painting'), (1, 'painting_small')): pack(c, 'vnb_gym/' + g, (s * 1.42, 1.56, 1.95 if s < 0 else 2.3), h=.5 if s < 0 else .4, **K_)
    pack(c, 'vnb_gym/' + rn.choice(['e_machine_3', 'sm_machine']), (.62, 1.1, 0), h=1.95, ry=0, **K_)
    if a < .75: return
    pack(c, 'vnb_gym/bench_press', (-.32, 1.05, 0), h=1.0, ry=rn.choice([0, 25]), **K_); pack(c, 'vnb_gym/weight_stand_1', (1.72, 1.0, 0), h=1.15, **K_)
    [pack(c, 'vnb_gym/kettlebell', (x, .75, 0), h=q, ry=rn.uniform(-40, 40), **K_) for x, q in ((-1.72, .27), (-1.5, .23), (-1.31, .2))]
    for k, (x, q) in enumerate(((1.12, .42), (1.22, .36))): pack(c, 'vnb_gym/weight_b', (x, 1.42 - .08 * k, 0), h=q, ry=80, tilt=0, **K_)
def _street(c, rn, a, n=7):
    surface('kerb', 'concrete'); surface('wet', 'concrete', .5); K_ = dict(tint=(.14, .085, .22), pull=.45, sat=.8, val=.6); y = 5.3; aw = [(.35, .08, .16), (.08, .22, .3), (.36, .2, .06)]
    for k in range(n + 2):   # shop fronts along the houses: glowing window, striped awning, door
        x = -3.6 + k * 1.2
        if rn.random() < .25: continue
        q = aw[k % 3]; box((x - .14, y + .1, .72), (.66, .04, .72), mat('shop', (.8, .42, .2), .28), c); box((x - .14, y + .06, .72), (.03, .03, .72), mat('shopf', (.05, .035, .08)), c); box((x + .38, y + .1, .6), (.24, .04, 1.0), mat('shopd', (.06, .04, .1)), c)
        for j in range(6): box((x - .5 + j * .145, y - .1, 1.2), (.145, .42, .03), mat('aw%d' % (k % 3), q, .04) if j % 2 else mat('aww', (.5, .42, .48), .04), c, rot=(24 * D, 0, 0))
    for k in range(max(3, n // 3)): pack(c, 'kaykit_city/' + ['car_sedan', 'car_taxi', 'car_hatchback'][(k + CONF['seed']) % 3], (-1.4 + k * 3.7, 3.6, .02), h=.95, ry=90, **K_)
    if a < .75: return
    for k in range(max(3, n // 3)): x = .75 + 3.85 * k; pack(c, 'kaykit_city/firehydrant', (x, 1.25, .13), h=.55, **K_); pack(c, 'kaykit_city/bench', (x - 1.0, 1.75, .13), w=1.2, **K_); pack(c, 'kaykit_city/bush', (x + 1.1, 2.0, .13), h=.8, **K_)
def _store(c, rn, a):
    surface('ww', 'concrete', 1.2); surface('wf', 'concrete', .9); K_ = dict(tint=(.16, .19, .22), pull=.3); st = mat('wrib', (.12, .145, .17), rough=.9)
    for x in range(-6, 5): box((x * .85, 1.585, 3), (.07, .03, 6), st, c)
    for z in (3.75, 4.1): along(new(tube(), mat('pipe', (.35, .12, .07), rough=.5), c, nid()), (-6, 1.45, z), (4, 1.45, z), .045)
    for x in (-2.6, -.9, .85, 2.5):   # floor paint
        box((x, -.95, .002), (1.5, .07, .004), mat('fline', (.55, .4, .05), rough=.8), c, idx=3)
    for b in (-1.75, -.05, 1.65):   # yellow-black feet on the racks, bay number on top
        for k in range(4): box((b, .94, .06 + k * .1), (.1, .02, .1), mat('hz%d' % (k % 2), ((.75, .5, .03), (.04, .04, .05))[k % 2]), c, idx=7)
        box((b, .93, 2.5), (.22, .02, .2), mat('bay', (.6, .62, .6)), c)
    if a < .75: return
    wd = mat('pallet', (.3, .19, .1), rough=.95)
    for x, y0 in ((-1.3, .62), (1.55, .7)):
        for z in (.03, .12): [box((x + q, y0, z), (.12, .62, .03), wd, c, idx=8) for q in (-.32, -.16, 0, .16, .32)]
        box((x, y0, .075), (.76, .1, .07), wd, c); pack(c, 'kenney_furniture/' + rn.choice(['cardboardboxopen', 'cardboardboxclosed']), (x - .1, y0, .14), h=.4, ry=rn.uniform(-15, 15), tint=(.4, .26, .13), pull=.3)
    box((.28, .9, .5), (.24, .14, .42), mat('ext', (.42, .03, .03), rough=.4), c)
RECIPE = dict(room=_room, gym=_gym, street=_street, store=_store)
def dress(c, kind, seed=None, amount=None, **k):
    a = CONF['amount'] if amount is None else amount
    if a > 0 and kind in RECIPE: RECIPE[kind](c, random.Random('%s%s' % (kind, CONF['seed'] if seed is None else seed)), a, **k)
    if stickfig._id[0] >= 999: raise SystemExit('detail: too many props, thin set ink ids ran into the bold character ids')
