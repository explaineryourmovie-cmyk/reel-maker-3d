"""Dad-shoes reel v2: shot-for-shot remake of the 1M-view "I need to win" ref (ref1/SHOTMAP.md) + our torn-shirt twists.
Pure Blender (no motion engine): every actor is posed per frame from angle poses + a beat-locked run/walk cycle.
usage: python3 scene.py --frames A B --spp 16 --out DIR [--rs 2] [--motion ignored]   -> DIR/fNNNNN.png (1080x1920 at rs 2)
       python3 scene.py --dump out.json --frames A B   -> joints + camera per frame (bl_gate)
Env FRAME_STEP/FRAME_KEEP (RIFE fill), KIT = blender/tools (ink.py)."""
import sys, os, math, random, json, subprocess
a = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get('KIT', os.path.join(HERE, '../../tools'))
arg = lambda k, d=None, n=1: (a[a.index(k) + 1:a.index(k) + 1 + n] if n > 1 else a[a.index(k) + 1]) if k in a else d
F0, F1 = [int(x) for x in arg('--frames', ['0', '0'], 2)]; SPP = int(arg('--spp', '16')); OUT = arg('--out', '/tmp/out'); RS = int(arg('--rs', '2'))
DUMP = arg('--dump'); os.makedirs(OUT, exist_ok=True)
import bpy, numpy as np
from mathutils import Vector, Matrix
FPS = 30; BEAT = 60 / 99.384; B0 = 0.07           # librosa beat grid of the ref audio (beats.json)
beat = lambda n: B0 + n * BEAT
# real librosa beats (beats.json next to scene.py): every run/shake/splash phase follows THESE, not a fixed tempo,
# because detected beats drift up to 5 frames from a constant grid (dad-shoes v3 gate: 84 of 104 strikes off)
import json as _json, bisect as _bis
_bp = os.path.join(HERE, 'beats.json'); BEATS = _json.load(open(_bp))['beats'] if os.path.exists(_bp) else [B0 + i * BEAT for i in range(200)]
def bphase(t):
    """beats elapsed since the first beat (float); n.0 = exactly on detected beat n, linear between, constant tempo outside."""
    if t <= BEATS[0]: return (t - BEATS[0]) / BEAT
    if t >= BEATS[-1]: return len(BEATS) - 1 + (t - BEATS[-1]) / BEAT
    i = _bis.bisect_right(BEATS, t) - 1; return i + (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])
CUTS = [5.467, 10.90, 13.433, 18.20, 21.0, 23.6, 24.0, 27.867, 33.2, 33.5, 40.0]   # ref cuts (+ impact frames 23.6-24.0, 33.2-33.5)
FONT = os.path.join(HERE, 'Montserrat.ttf'); FONTB = os.path.join(HERE, 'MontserratXB.ttf')
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = bpy.context
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.render.resolution_x = 540 * RS; S.render.resolution_y = 960 * RS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
VL = S.view_layers[0]; VL.use_pass_object_index = True; VL.use_pass_z = True
NIDX = [0]
def mat(name, col, emit=0.0, rough=0.55, metal=0.0, ecol=None, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*(ecol or col), 1); b.inputs['Emission Strength'].default_value = emit
    return m
def beam_mat(col, k, p=2.2):   # fake light shaft: open cone, emission * (1-facing)^p, camera-only (kit look)
    m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); add = nt.nodes.new('ShaderNodeAddShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = p; nt.links.new(inv.outputs[0], pw.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sz.inputs[0])
    fd = nt.nodes.new('ShaderNodeMath'); fd.operation = 'POWER'; fd.inputs[1].default_value = 1.6; nt.links.new(sz.outputs['Z'], fd.inputs[0])  # fades toward the floor end
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], m1.inputs[0]); nt.links.new(fd.outputs[0], m1.inputs[1])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = k; nt.links.new(m1.outputs[0], mk.inputs[0])
    nt.links.new(mk.outputs[0], em.inputs['Strength']); nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], o.inputs[0]); return m
def onlycam(ob):
    ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_shadow = ob.visible_volume_scatter = False; ob.pass_index = 0
def ink(ob):
    NIDX[0] += 1; ob.pass_index = NIDX[0]; return ob
def link(ob, col):
    for c in ob.users_collection: c.objects.unlink(ob)
    col.objects.link(ob); return ob
def box(c, s, m, rot=(0, 0, 0), bevel=0.0, inked=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); ob = C.object; ob.scale = s; ob.data.materials.append(m)
    if bevel: b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return ink(ob) if inked else ob
def sph(c, r, m, sc=(1, 1, 1), seg=20, rot=(0, 0, 0), inked=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 2, radius=r, location=c, rotation=rot); ob = C.object; ob.scale = sc; ob.data.materials.append(m); bpy.ops.object.shade_smooth()
    return ink(ob) if inked else ob
def cyl(a_, b_, r, m, v=16, inked=True):
    a_, b_ = Vector(a_), Vector(b_); d = b_ - a_
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=max(d.length, 1e-3), location=(a_ + b_) / 2)
    ob = C.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y'); ob.data.materials.append(m); bpy.ops.object.shade_smooth()
    return ink(ob) if inked else ob
def cone_beam(top, bottom, r0, r1, m):
    top, bottom = Vector(top), Vector(bottom); d = bottom - top
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r0, radius2=r1, depth=d.length, location=(top + bottom) / 2, end_fill_type='NOTHING')
    ob = C.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = (-d).to_track_quat('Z', 'Y'); ob.data.materials.append(m); onlycam(ob); return ob
def text(s, loc, size, m, rot=(math.radians(90), 0, 0), align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude
    try: cu.font = bpy.data.fonts.load(FONTB, check_existing=True)
    except Exception: pass
    ob = bpy.data.objects.new('t', cu); ob.location = loc; ob.rotation_euler = rot; C.collection.objects.link(ob); ob.data.materials.append(m); return ob
def area(loc, tgt, e, size, col, col_=None):
    L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.size = size; L.color = col; o = bpy.data.objects.new('a', L); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); (col_ or C.collection).objects.link(o); return o
def point(loc, e, col, r=0.1, col_=None):
    L = bpy.data.lights.new('p', 'POINT'); L.energy = e; L.color = col; L.shadow_soft_size = r; o = bpy.data.objects.new('p', L); o.location = loc; (col_ or C.collection).objects.link(o); return o
def spot(loc, tgt, e, ang, col, blend=0.6, r=0.1, col_=None):
    L = bpy.data.lights.new('s', 'SPOT'); L.energy = e; L.spot_size = math.radians(ang); L.spot_blend = blend; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new('s', L); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); (col_ or C.collection).objects.link(o); return o
def newcol(name):
    c = bpy.data.collections.new(name); S.collection.children.link(c); return c
def active(col):
    lc = [l for l in VL.layer_collection.children if l.collection == col][0]; VL.active_layer_collection = lc
# ======================= characters =======================
WHITE = mat('body', (0.93, 0.93, 0.95), emit=0.25, rough=0.45)
HEROB = mat('herobody', (0.95, 0.95, 0.97), emit=0.45, rough=0.4)
ORANGE = mat('orange', (0.95, 0.32, 0.08), rough=0.5); TEAL = mat('teal', (0.05, 0.55, 0.55), rough=0.5)
GREEN = mat('dadshirt', (0.2, 0.28, 0.17), rough=0.85); PANTS = mat('pants', (0.06, 0.06, 0.07), rough=0.8)
CAPM = mat('cap', (0.12, 0.13, 0.12), rough=0.7); PINK = mat('dress', (0.75, 0.42, 0.42), rough=0.8); HAIR = mat('hair', (0.12, 0.08, 0.06), rough=0.7)
TEE = mat('tee', (0.5, 0.52, 0.56), rough=0.85); SHORTS = mat('shorts', (0.05, 0.05, 0.06), rough=0.8)
TEARM = mat('tear', (0.02, 0.018, 0.016), rough=0.9); FRAY = mat('fray', (0.3, 0.36, 0.25), rough=0.95)
OLDSHOE = mat('oldshoe', (0.55, 0.53, 0.5), rough=0.85); SOLE = mat('sole', (0.08, 0.075, 0.07), rough=0.8)
GOLD = mat('gold', (1.0, 0.75, 0.25), rough=0.25, metal=1.0); LEATH = mat('wallet', (0.3, 0.16, 0.08), rough=0.5)
JOINTS = ['hip', 'neck', 'nls', 'nle', 'nlh', 'fls', 'fle', 'flh', 'np', 'nk', 'nf', 'nt', 'fp', 'fk', 'ff', 'ft', 'nk2']
EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (1, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10), (10, 11), (0, 12), (12, 13), (13, 14), (14, 15), (1, 16)]
def skin_obj(nv, edges, radii, m, col, roots=(0,)):
    me = bpy.data.meshes.new('sk'); me.from_pydata([(0, 0, i * 0.01) for i in range(nv)], edges, []); ob = bpy.data.objects.new('sk', me); col.objects.link(ob)
    ob.modifiers.new('sk', 'SKIN'); ob.modifiers.new('sub', 'SUBSURF').levels = 3; ob.modifiers['sub'].render_levels = 3
    for i, r in enumerate(radii): me.skin_vertices[0].data[i].radius = (r, r)
    for r_ in roots: me.skin_vertices[0].data[r_].use_root = True
    ob.data.materials.append(m); ink(ob); return ob
class Fig:
    """stick figure + clothes. kind: son | kid | rival | dad | mom. Joints from FK of an angle pose each frame (side-view acting, any yaw)."""
    def __init__(s, kind, sc, col):
        s.kind, s.sc, s.col = kind, sc, col; R = 0.052 * sc if kind not in ('dad', 'mom') else 0.05 * sc
        s.R = R; body = HEROB if kind == 'son' else WHITE
        s.body = skin_obj(17, EDGES, [R * 1.2, R * 1.15, R, R, R * 1.1, R, R, R * 1.1, R, R, R * 0.95, R * 0.8, R, R, R * 0.95, R * 0.8, R * 0.9], body, col)
        s.head = sph((0, 0, 0), 0.16 * sc if kind in ('son', 'kid', 'rival') else 0.15 * sc, body, seg=32); link(s.head, col)
        s.parts = []   # (obj, fn(J) -> update)
        top = {'son': ORANGE, 'rival': TEAL, 'kid': TEE, 'dad': GREEN, 'mom': PINK}[kind]
        if kind in ('son', 'rival', 'kid'):   # vest / tee: hip->neck chain + short sleeve stubs for the tee
            s.top = skin_obj(3, [(0, 1), (1, 2)], [R * 2.3, R * 2.2, R * 1.9], top, col)
            s.bot = skin_obj(4, [(0, 1), (2, 3)], [R * 1.55, R * 1.35, R * 1.55, R * 1.35], SHORTS, col, roots=(0, 2))
            s.shoes = [skin_obj(2, [(0, 1)], [R * 1.25, R * 1.0], ORANGE if kind == 'son' else (TEAL if kind == 'rival' else OLDSHOE), col) for _ in range(2)]
        if kind == 'dad':
            s.top = skin_obj(7, [(0, 1), (1, 2), (3, 4), (5, 6)], [R * 2.5, R * 2.6, R * 2.2, R * 1.8, R * 1.6, R * 1.8, R * 1.6], GREEN, col, roots=(0, 3, 5))   # shirt + sleeves to below the elbow (separate chains: no skin spikes)
            s.bot = skin_obj(6, [(0, 1), (1, 2), (3, 4), (4, 5)], [R * 2.0, R * 1.75, R * 1.55, R * 2.0, R * 1.75, R * 1.55], PANTS, col, roots=(0, 3))
            s.shoes = [skin_obj(2, [(0, 1)], [R * 1.4, R * 1.15], SOLE, col) for _ in range(2)]
            s.cap = sph((0, 0, 0), 0.155 * sc, CAPM, sc=(1.04, 1.04, 0.62), seg=24); link(s.cap, col)
            s.brim = sph((0, 0, 0), 0.11 * sc, CAPM, sc=(1.0, 0.9, 0.2), seg=20); link(s.brim, col)
            # the TWIST: torn sleeve (near upper arm) + torn back. Black jagged hole + frayed flap.
            s.tear = sph((0, 0, 0), 1.0, TEARM, sc=(1, 1, 1), seg=12); link(s.tear, col)
            s.flap = sph((0, 0, 0), 1.0, FRAY, seg=10); link(s.flap, col)
            s.btear = sph((0, 0, 0), 1.0, TEARM, seg=12); link(s.btear, col)
        if kind == 'mom':
            s.top = skin_obj(4, [(0, 1), (1, 2), (2, 3)], [R * 2.0, R * 1.75, R * 2.4, R * 3.3], PINK, col)   # neck -> waist -> knee flare dress
            s.bot = None; s.shoes = [skin_obj(2, [(0, 1)], [R * 1.1, R * 0.9], SOLE, col) for _ in range(2)]
            s.bun = sph((0, 0, 0), 0.085 * sc, HAIR, seg=16); link(s.bun, col)
        s.J = None
    def place(s, J, yaw, tear=0.0, btear=0.0):
        s.J = J; f = Vector((math.cos(yaw), math.sin(yaw), 0)); sd = Vector((-f.y, f.x, 0))
        P = [Vector(J[n]) for n in JOINTS]
        for i, p in enumerate(P): s.body.data.vertices[i].co = p
        s.head.location = J['head']; R = s.R
        if s.kind in ('son', 'rival', 'kid'):
            for i, p in enumerate([J['hip'] + Vector((0, 0, 0.03 * s.sc)), (Vector(J['hip']) + Vector(J['neck'])) / 2, Vector(J['neck']) - (Vector(J['neck']) - Vector(J['hip'])) * 0.08]): s.top.data.vertices[i].co = p
            k = 0.42
            for i, p in enumerate([J['np'], Vector(J['np']) + (Vector(J['nk']) - Vector(J['np'])) * k, J['fp'], Vector(J['fp']) + (Vector(J['fk']) - Vector(J['fp'])) * k]): s.bot.data.vertices[i].co = p
        if s.kind == 'dad':
            nk, hp = Vector(J['neck']), Vector(J['hip'])
            pts = [hp - (nk - hp) * 0.06, (hp + nk) / 2 + (nk - hp) * 0.1, nk - (nk - hp) * 0.1, J['nls'], Vector(J['nls']) + (Vector(J['nle']) - Vector(J['nls'])) * 1.12, J['fls'], Vector(J['fls']) + (Vector(J['fle']) - Vector(J['fls'])) * 1.12]
            for i, p in enumerate(pts): s.top.data.vertices[i].co = p
            for i, p in enumerate([J['np'], J['nk'], Vector(J['nf']) + Vector((0, 0, 0.05)), J['fp'], J['fk'], Vector(J['ff']) + Vector((0, 0, 0.05))]): s.bot.data.vertices[i].co = p
            hd = Vector(J['head']); up = (hd - nk).normalized()
            s.cap.location = hd + up * 0.05 * s.sc; s.cap.rotation_euler = up.to_track_quat('Z', 'X').to_euler()
            s.brim.location = hd + up * 0.06 * s.sc + f * 0.14 * s.sc; s.brim.rotation_euler = (0, 0, yaw)
            # sleeve tear on the near upper arm (faces camera side), grows with `tear`
            sh, el = Vector(J['nls']), Vector(J['nle']); mid = sh + (el - sh) * 0.55; ad = (el - sh).normalized()
            tz = 0.03 + 0.05 * tear; ny = -sd; nx = ny.cross(ad).normalized(); M3 = Matrix((nx, ny, ad)).transposed()
            s.tear.matrix_world = Matrix.Translation(mid - sd * R * 1.8) @ M3.to_4x4() @ Matrix.Diagonal((tz * 0.6, 0.004, tz, 1))
            s.flap.matrix_world = Matrix.Translation(mid - sd * R * 1.9 - ad * tz * 0.95 + nx * tz * 0.2) @ M3.to_4x4() @ Matrix.Rotation(0.5, 4, 'Y') @ Matrix.Diagonal((tz * 0.35, 0.006, tz * 0.5, 1))
            nrm = (-f - sd).normalized(); upv = Vector((0, 0, 1)); yv = upv.cross(nrm).normalized()
            bk = (hp + nk) / 2 + (nk - hp) * 0.2 + nrm * R * 2.35   # back tear faces back + toward the camera, so a side view sees it
            s.btear.matrix_world = Matrix.Translation(bk) @ Matrix((nrm, yv, upv)).transposed().to_4x4() @ Matrix.Diagonal((0.004, 0.07 * btear + 1e-4, 0.09 * btear + 1e-4, 1))
            s.btear.hide_render = btear < 0.01; s.tear.hide_render = s.flap.hide_render = tear < -0.5
        if s.kind == 'mom':
            nk, hp = Vector(J['neck']), Vector(J['hip'])
            kn = (Vector(J['nk']) + Vector(J['fk'])) / 2
            for i, p in enumerate([nk - (nk - hp) * 0.06, hp + (nk - hp) * 0.45, hp, kn - Vector((0, 0, 0.06))]): s.top.data.vertices[i].co = p
            s.bun.location = Vector(J['head']) - f * 0.13 * s.sc + Vector((0, 0, 0.06 * s.sc))
        for sh_, (a_, b_) in zip(s.shoes, (('nf', 'nt'), ('ff', 'ft'))):
            fa, fb = Vector(J[a_]), Vector(J[b_]); sh_.data.vertices[0].co = fa - (fb - fa) * 0.25; sh_.data.vertices[1].co = fb
    def hide(s, h):
        for c in s.col.all_objects: c.hide_render = h
        if not h and s.kind == 'dad': pass
# ---- FK: side-view angle pose -> 3D joints. angles in degrees; arm/leg angle 0 = straight down, + = forward.
D2R = math.pi / 180
POSE0 = dict(lean=0, nk=0, nsh=4, nel=8, fsh=-4, fel=8, nth=2, nkn=3, fth=-2, fkn=3)
def fk(p, root, yaw, sc, rz=None, lift=0.0):
    f = Vector((math.cos(yaw), math.sin(yaw), 0)); sd = Vector((-f.y, f.x, 0)); up = Vector((0, 0, 1))
    d = lambda ang: f * math.sin(ang * D2R) - up * math.cos(ang * D2R)
    T, NK, UA, FA, TH, SH, FT = 0.52 * sc, 0.21 * sc, 0.29 * sc, 0.27 * sc, 0.42 * sc, 0.41 * sc, 0.13 * sc
    hip = Vector((0, 0, 0)); L = p['lean'] * D2R; tor = f * math.sin(L) + up * math.cos(L)
    neck = hip + tor * T; hd = neck + (f * math.sin(L + p['nk'] * D2R) + up * math.cos(L + p['nk'] * D2R)) * NK
    J = dict(hip=hip, neck=neck, head=hd, nk2=neck + (hd - neck) * 0.4)
    near, far = -sd * 0.075 * sc, sd * 0.075 * sc   # near side = toward the camera (-Y when yaw=0)
    for side, off in (('n', near), ('f', far)):
        sh = neck - tor * 0.035 * sc + off * 0.9; el = sh + d(p[side + 'sh'] + p['lean'] * 0.3) * UA; hn = el + d(p[side + 'sh'] + p['lean'] * 0.3 + p[side + 'el']) * FA
        hp = hip + off * 0.8; kn = hp + d(p[side + 'th']) * TH; ft = kn + d(p[side + 'th'] - p[side + 'kn']) * SH
        ta = p[side + 'th'] - p[side + 'kn']; toe = ft + (f * math.cos(ta * 0.35 * D2R) + up * math.sin(ta * 0.35 * D2R) * 0.2) * FT
        J.update({side + 'ls': sh, side + 'le': el, side + 'lh': hn, side + 'p': hp, side + 'k': kn, side + 'f': ft, side + 't': toe})
    zmin = min(J['nf'].z, J['ff'].z, J['nt'].z, J['ft'].z, J['nk'].z - 0.04 * sc, J['fk'].z - 0.04 * sc)
    off = Vector(root) + Vector((0, 0, (-zmin + lift) if rz is None else rz))
    return {k: v + off for k, v in J.items()}
def mix(p, q, w):
    w = max(0.0, min(1.0, w)); w = w * w * (3 - 2 * w); return {k: p.get(k, 0) * (1 - w) + q.get(k, 0) * w for k in POSE0}
def P(**kw):
    d = dict(POSE0); d.update(kw); return d
def keyed(t, keys):
    """keys: [(t, pose)], holds before/after, smoothstep blend between neighbours (+ tiny breathing)."""
    if t <= keys[0][0]: p = keys[0][1]
    elif t >= keys[-1][0]: p = keys[-1][1]
    else:
        for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
            if ta <= t <= tb: p = mix(pa, pb, (t - ta) / max(1e-6, tb - ta)); break
    p = dict(p); br = math.sin(t * 2 * math.pi / 3.1); p['lean'] += 0.8 * br; p['nk'] += 0.6 * br; return p
# beat-locked run: near foot lands ON each beat, far foot on each half beat (stride = 1 beat)
RUN_K = [0, .12, .25, .5, .62, .75, .87, 1.0]; RUN_TH = [28, 10, -10, -48, -30, 42, 72, 28]; RUN_KN = [10, 40, 25, 48, 120, 128, 62, 10]   # v3: his sprint = high knees, full push-off
def cyc(u, xs, ys):
    u %= 1.0
    for i in range(len(xs) - 1):
        if xs[i] <= u <= xs[i + 1]:
            w = (u - xs[i]) / (xs[i + 1] - xs[i]); w = 0.5 - 0.5 * math.cos(w * math.pi); return ys[i] * (1 - w) + ys[i + 1] * w
    return ys[0]
def run_pose(t, amp=1.0, lean=13, phase_beats=1.0):
    u = bphase(t) / phase_beats; p = dict(POSE0); p['lean'] = lean; p['nk'] = -lean * 0.5
    for side, sh in (('n', 0.0), ('f', 0.5)):
        p[side + 'th'] = cyc(u + sh, RUN_K, RUN_TH) * amp; p[side + 'kn'] = cyc(u + sh, RUN_K, RUN_KN) * amp
        p[side + 'sh'] = -cyc(u + sh + 0.02, RUN_K, RUN_TH) * 1.15 * amp + 12; p[side + 'el'] = 85 + 20 * amp   # fists pump up to the face
    return p
RUN_VS = 0.42   # fraction of each half beat a foot is planted; the rest is flight, so the NEXT strike lands exactly on the grid
def _leg(ph, sc, amp):
    th, kn = cyc(ph, RUN_K, RUN_TH) * amp * D2R, cyc(ph, RUN_K, RUN_KN) * amp * D2R
    return 0.42 * sc * math.sin(th) + 0.41 * sc * math.sin(th - kn), 0.42 * sc * math.cos(th) + 0.41 * sc * math.cos(th - kn)
def run_root(t, sc, amp=1.0, phase_beats=1.0, fly=0.05):
    """hip height for a run: stance foot planted at z=0, then a flight arc into the next strike (gate-checked footfalls on the beat)."""
    v = (bphase(t) / phase_beats * 2) % 1.0; h = lambda ph: _leg(ph, sc, amp)[1]
    if v <= RUN_VS: return h(v / 2)
    w = (v - RUN_VS) / (1 - RUN_VS); a = h(RUN_VS / 2); b = h(0.0); return a + (b - a) * w + fly * amp * 4 * w * (1 - w)
def run_bob(t, phase_beats=1.0): return 0.0   # kept for old calls; height now comes from run_root
def run_speed(sc, amp=1.0, phase_beats=1.0):   # planted feet: hip speed = stance foot's backward speed
    return (_leg(0.0, sc, amp)[0] - _leg(RUN_VS / 2, sc, amp)[0]) / (RUN_VS / 2 * BEAT * phase_beats)
def walk_pose(t, amp=0.45, phase_beats=2.0, lean=3):
    p = run_pose(t, amp, lean, phase_beats); p['nsh'] *= 0.5; p['fsh'] *= 0.5; p['nel'] = p['fel'] = 15; p['nk'] = 0; return p
# ======================= sets (each in its own collection, far apart) =======================
SETS = {}
def stadium():
    col = newcol('stadium'); active(col); SETS['stadium'] = col
    TRACK = mat('track', (0.022, 0.03, 0.065), rough=0.92); TRACK.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.15; LINE = mat('line', (0.4, 0.43, 0.5), emit=0.05)
    box((60, 2, -0.05), (400, 26, 0.1), TRACK, inked=False)
    for k in range(-5, 6): box((60, k * 1.22 + 0.61, 0.004), (400, 0.05, 0.01), LINE, inked=False)
    for i in range(-40, 170, 6):   # lane arrows (the ">" marks) on the far lanes
        for dy in (2.2, 3.4):
            box((i, dy, 0.006), (0.7, 0.07, 0.01), LINE, rot=(0, 0, 0.5), inked=False); box((i, dy - 0.22, 0.006), (0.7, 0.07, 0.01), LINE, rot=(0, 0, -0.5), inked=False)
    WALLM = mat('wall', (0.05, 0.07, 0.13), rough=0.6); ADM = mat('ad', (0.05, 0.08, 0.16), emit=0.12)
    box((60, 6.2, 0.6), (400, 0.25, 1.2), WALLM, inked=False); box((60, 6.06, 0.62), (400, 0.02, 0.5), ADM, inked=False)
    STAND = mat('stand', (0.03, 0.035, 0.06), rough=0.8)
    box((60, 9.5, 0.0), (400, 6.4, 0.1), mat('walkway', (0.03, 0.03, 0.04), rough=0.9), inked=False)
    for r in range(26): box((60, 13.2 + r * 0.85, 0.6 + r * 0.55), (400, 0.85, 0.12), STAND, inked=False)
    # crowd: one mesh of heads + bodies (instanced by numpy), colour attribute, + emissive phone lights / camera flashes
    rng = np.random.default_rng(7); V = []; Fc = []; cols = []
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); ic = C.object; iv = np.array([v.co[:] for v in ic.data.vertices]); ifc = [tuple(p.vertices) for p in ic.data.polygons]; bpy.data.objects.remove(ic)
    n = 0
    for r in range(26):
        for x in np.arange(-45, 165, 0.52):
            if rng.random() < 0.12: continue
            cx, cy, cz = x + rng.uniform(-0.15, 0.15), 13.3 + r * 0.85 + rng.uniform(-0.1, 0.1), 0.66 + r * 0.55
            g = rng.uniform(0.26, 0.48); c = (g * 0.8, g * 0.85, g * 1.05)
            for (ox, oy, oz), (sx, sy, sz) in (((0, 0, 0.4), (0.17, 0.14, 0.3)), ((0, 0, 0.86), (0.12, 0.12, 0.12))):
                V.append(iv * [sx, sy, sz] + [cx + ox, cy + oy, cz + oz]); Fc += [tuple(i + n for i in fc) for fc in ifc]; cols += [c] * len(iv); n += len(iv)
    V = np.concatenate(V); me = bpy.data.meshes.new('crowd'); me.from_pydata(V.tolist(), [], Fc)
    at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.array(cols), np.ones(len(cols))].ravel().tolist())
    ob = bpy.data.objects.new('crowd', me); col.objects.link(ob); cm = mat('crowdm', (1, 1, 1), rough=0.7); nt = cm.node_tree
    an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'col'; nt.links.new(an.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(cm)
    PH = mat('phone', (0.85, 0.9, 1.0), emit=18.0)
    pts = [(rng.uniform(-45, 165), 13.1 + r * 0.85, 1.3 + r * 0.55) for r in range(26) for _ in range(int(rng.integers(70, 120)))]
    V = []; Fc = []; n = 0
    for p in pts:
        V.append(iv * 0.07 + p); Fc += [tuple(i + n for i in fc) for fc in ifc]; n += len(iv)
    me = bpy.data.meshes.new('phones'); me.from_pydata(np.concatenate(V).tolist(), [], Fc); o = bpy.data.objects.new('phones', me); col.objects.link(o); me.materials.append(PH)
    # roof rim + floodlights + bunting
    box((60, 36, 16), (400, 1.0, 0.8), STAND, inked=False); FL = mat('flood', (1, 1, 1), emit=40)
    for x in range(-40, 170, 9):
        box((x, 35.4, 15.4), (1.6, 0.2, 0.7), FL, inked=False)
    BUNT = mat('bunting', (0.75, 0.8, 0.95), emit=0.4)
    for x in np.arange(-44, 165, 0.9):
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.22, depth=0.4, location=(x, 34.6, 14.0 - 0.6 * math.sin((x % 9) / 9 * math.pi)), rotation=(math.pi, 0, 0)); C.object.data.materials.append(BUNT)
    # finish line gantry at x=FINX (own collection: stays visible in the FINISH impact frame)
    fcol = newcol('finish'); active(fcol); SETS['finish'] = fcol
    WH = mat('fin', (0.9, 0.9, 0.92), emit=0.3); BLK = mat('blk', (0.02, 0.02, 0.025))
    for k in range(22): box((FINX, -4.5 + k * 0.5 + 0.25, 0.006), (0.45, 0.5, 0.012), WH if k % 2 else BLK, inked=False)
    active(col)
    global FINPOLE
    FINPOLE = [cyl((FINX, yy, 0), (FINX, yy, 3.6), 0.07, WH) for yy in (-4.6, 5.6)][0]   # near pole: hidden in the tape close-up (it blocked the hero)
    active(fcol)
    box((FINX, 0.5, 3.6), (0.3, 10.6, 0.25), BLK); box((FINX, 4.2, 3.15), (2.8, 0.12, 0.75), BLK); text('FINISH', (FINX, 4.13, 3.15), 0.5, WH)   # far side: behind the runners like his tape shot
    active(col); sun = bpy.data.lights.new('stmoon', 'SUN'); sun.energy = 0.3; sun.color = (0.7, 0.78, 1.0); so = bpy.data.objects.new('stmoon', sun); so.rotation_euler = (math.radians(55), 0, math.radians(20)); col.objects.link(so)
    for x in range(-40, 170, 18): area((x, 28, 14), (x + 3, 0, 0), 1800, 6, (0.8, 0.86, 1.0), col)
    area((60, -40, 6), (60, 0, 1), 4000, 30, (0.55, 0.62, 0.9), col)   # soft front fill so runners read
    return col
FINX = 110.0
def room(name, X, wallc, floorc, lampc):
    col = newcol(name); active(col); SETS[name] = col
    W = mat(name + 'wall', wallc, rough=0.9); Fm = mat(name + 'floor', floorc, rough=0.35)
    box((X, 0, -0.05), (14, 10, 0.1), Fm, inked=False); box((X, 2.2, 2.6), (14, 0.2, 5.4), W, inked=False)
    box((X, 2.08, 0.06), (14, 0.04, 0.12), mat(name + 'skirt', tuple(c * 0.5 for c in wallc)), inked=False)
    return col
def garage():
    X = 1000; col = room('garage', X, (0.36, 0.25, 0.16), (0.12, 0.09, 0.07), None)
    BRICK = mat('brick', (0.2, 0.15, 0.11), rough=0.95)
    for r in range(28):
        for c in range(-9, 10):
            box((X + c * 0.62 + (0.31 if r % 2 else 0), 2.095, 0.1 + r * 0.19), (0.58, 0.01, 0.16), BRICK, inked=False)
    WOOD = mat('wood', (0.22, 0.13, 0.07), rough=0.6); PEG = mat('peg', (0.45, 0.33, 0.2), rough=0.8); MET = mat('met', (0.5, 0.5, 0.52), rough=0.3, metal=0.8)
    box((X + 2.0, 2.05, 2.1), (1.3, 0.04, 1.0), PEG)        # pegboard + tools
    for i, h in enumerate((0.5, 0.35, 0.6, 0.45)): box((X + 1.6 + i * 0.28, 2.0, 2.1 - h / 4), (0.05, 0.03, h), MET)
    box((X + 2.0, 1.5, 0.85), (1.6, 0.8, 0.07), WOOD); [box((X + 2.0 + dx, 1.5, 0.42), (0.07, 0.7, 0.84), WOOD) for dx in (-0.75, 0.75)]   # workbench
    box((X + 2.1, 1.6, 1.0), (0.4, 0.25, 0.22), mat('radio', (0.12, 0.12, 0.13), rough=0.5))
    box((X - 1.6, 2.0, 2.55), (2.2, 0.3, 0.05), WOOD)        # shelf with jars; the "NEW SHIRT" jar at the right end
    JAR = mat('jar', (0.75, 0.85, 0.9), rough=0.08); JAR.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.85
    for i, cc in enumerate([(0.7, 0.3, 0.2), (0.3, 0.5, 0.7), (0.8, 0.7, 0.3), (0.4, 0.6, 0.3)]): box((X - 2.5 + i * 0.32, 2.0, 2.68), (0.2, 0.2, 0.22), mat('can%d' % i, cc, rough=0.5))
    SHELFJ[0] = (X - 1.0, 1.98, 2.72)
    box((X - 1.6, 2.05, 1.45), (0.36, 0.02, 0.36), mat('cal', (0.92, 0.9, 0.85))); box((X - 1.6, 2.04, 1.6), (0.36, 0.02, 0.08), mat('calr', (0.8, 0.3, 0.15)))
    POST = mat('poster', (0.92, 0.88, 0.8), rough=0.9); RED = mat('red', (0.75, 0.15, 0.1)); INKM = mat('inkm', (0.08, 0.06, 0.05))
    box((X + 0.35, 2.05, 2.95), (0.7, 0.02, 0.95), POST)
    text('CITY', (X + 0.35, 2.03, 3.25), 0.13, RED); text('100M', (X + 0.35, 2.03, 3.1), 0.17, INKM); text('FINAL', (X + 0.35, 2.03, 2.58), 0.06, INKM)
    cyl((X + 0.35, 2.03, 2.65), (X + 0.35, 2.03, 2.95), 0.012, INKM); sph((X + 0.35, 2.03, 3.0), 0.035, INKM)   # little runner icon
    for i, (bx, bz, bs) in enumerate([(-3.0, 0.3, 0.6), (-3.0, 0.85, 0.5), (-2.4, 0.25, 0.5)]): box((X + bx, 1.6, bz), (bs, bs, bs), mat('carton%d' % i, (0.45, 0.32, 0.18), rough=0.9))
    # hanging bulb + light cone (warm)
    cyl((X, 0.7, 5.2), (X, 0.7, 3.35), 0.008, INKM); sph((X, 0.7, 3.25), 0.11, mat('bulb', (1, 0.85, 0.6), emit=30), inked=False)
    point((X, 0.7, 3.2), 170, (1.0, 0.72, 0.42), 0.08, col); area((X - 1, -4, 2.5), (X, 1, 1), 70, 4, (1.0, 0.75, 0.5), col)
    area((X + 3, -2, 3), (X, 1, 1), 60, 3, (0.6, 0.65, 0.85), col)
    cone_beam((X, 0.7, 3.25), (X, 0.7, 0.0), 0.08, 1.9, beam_mat((1.0, 0.8, 0.55), 0.9))
    return col
SHELFJ = [None]
def kitchen():
    X = 2000; col = room('kitchen', X, (0.3, 0.2, 0.14), (0.1, 0.07, 0.05), None)
    TILE = mat('tile', (0.16, 0.11, 0.08), rough=0.35)
    for i in range(-7, 7):
        for j in range(-4, 2): box((X + i + 0.5, j + 0.5, 0.001), (0.5, 0.5, 0.004), TILE, inked=False) if (i + j) % 2 else None
    WOOD = mat('kwood', (0.25, 0.14, 0.08), rough=0.55); box((X + 0.4, 0.9, 0.78), (1.8, 0.9, 0.06), WOOD)
    for dx in (-0.4, 1.2): box((X + dx, 0.9, 0.38), (0.07, 0.07, 0.76), WOOD)
    box((X + 1.25, 0.95, 0.45), (0.42, 0.42, 0.05), WOOD); box((X + 1.44, 0.95, 0.75), (0.05, 0.42, 0.6), WOOD)   # son's chair (right)
    for dx in (1.05, 1.42): box((X + dx, 0.95, 0.22), (0.04, 0.04, 0.44), WOOD)
    box((X - 1.0, 2.05, 2.2), (0.45, 0.02, 0.55), mat('frame', (0.75, 0.65, 0.5)))
    sph((X + 1.6, 2.06, 2.55), 0.22, mat('clock', (0.9, 0.88, 0.82)), sc=(1, 0.08, 1))
    box((X + 2.6, 2.0, 1.6), (1.0, 0.3, 0.05), WOOD); [box((X + 2.25 + i * 0.12, 2.0, 1.75), (0.08, 0.18, 0.25), mat('bk%d' % i, c)) for i, c in enumerate([(0.6, 0.2, 0.2), (0.2, 0.4, 0.6), (0.7, 0.6, 0.3), (0.3, 0.5, 0.3)])]
    box((X - 2.6, 2.07, 1.6), (0.9, 0.02, 2.6), mat('kdoor', (0.18, 0.1, 0.06)))
    SH = mat('shade', (0.95, 0.55, 0.2), emit=2.5); cyl((X + 0.4, 0.9, 5.2), (X + 0.4, 0.9, 2.55), 0.008, SH)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.38, radius2=0.12, depth=0.26, location=(X + 0.4, 0.9, 2.45)); C.object.data.materials.append(SH); ink(C.object)
    point((X + 0.4, 0.9, 2.25), 220, (1.0, 0.65, 0.35), 0.1, col); area((X - 1, -4, 2), (X, 1, 1), 90, 4, (0.9, 0.65, 0.45), col)
    cone_beam((X + 0.4, 0.9, 2.33), (X + 0.4, 0.9, 0.0), 0.36, 1.6, beam_mat((1.0, 0.7, 0.4), 0.7))
    INKM = mat('kink', (0.08, 0.06, 0.05))
    cyl((X + 1.6, 2.02, 2.55), (X + 1.6, 2.02, 2.7), 0.012, INKM); cyl((X + 1.6, 2.02, 2.55), (X + 1.7, 2.02, 2.52), 0.012, INKM)   # clock hands
    for fx, fz in ((-1.0, 2.2), (-0.35, 2.45)):   # family pictures: tiny stick family inside
        box((X + fx, 2.04, fz), (0.36, 0.02, 0.44), mat('fr%d' % int(fx * 10), (0.85, 0.8, 0.68)))
        for k, hh in enumerate((0.16, 0.12, 0.08)): cyl((X + fx - 0.1 + k * 0.1, 2.02, fz - 0.15), (X + fx - 0.1 + k * 0.1, 2.02, fz - 0.15 + hh), 0.01, INKM); sph((X + fx - 0.1 + k * 0.1, 2.02, fz - 0.13 + hh), 0.025, INKM)
    CUR = mat('curtain', (0.45, 0.14, 0.12), rough=0.9)
    for i in range(5): box((X - 2.0 + i * 0.09, 2.0, 2.3), (0.08, 0.05, 1.5), CUR, rot=(0, 0, 0.3 * (i % 2)))
    CAT = mat('cat', (0.13, 0.12, 0.12), rough=0.8)   # the cat under the table (his detail)
    sph((X + 0.1, 0.95, 0.12), 0.17, CAT, sc=(1.4, 0.75, 0.62)); sph((X + 0.35, 0.95, 0.2), 0.09, CAT)
    for dy in (-0.04, 0.04): bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.035, depth=0.07, location=(X + 0.37, 0.95 + dy, 0.29)); C.object.data.materials.append(CAT)
    cyl((X - 0.12, 0.95, 0.1), (X - 0.3, 0.95, 0.28), 0.02, CAT)
    cyl((X - 0.1, 0.85, 0.81), (X - 0.1, 0.85, 0.83), 0.15, mat('emptyplate', (0.9, 0.9, 0.88), rough=0.3), v=28)   # mom's EMPTY plate
    return col
def hallway():
    X = 3000; col = room('hallway', X, (0.32, 0.23, 0.17), (0.09, 0.07, 0.06), None)
    DOOR = mat('door', (0.55, 0.36, 0.14), rough=0.6); DARK = mat('dark', (0.01, 0.01, 0.012))
    box((X + 1.75, 2.0, 1.05), (0.95, 0.25, 2.1), DARK, inked=False)                 # door opening (dark room behind)
    dr = box((X + 2.25, 1.55, 1.05), (0.06, 0.95, 2.05), DOOR, rot=(0, 0, math.radians(-25)))
    box((X - 0.8, 2.05, 2.3), (0.45, 0.02, 0.38), mat('pic', (0.7, 0.6, 0.3)))
    sph((X - 2.1, 2.0, 2.2), 0.09, mat('sconce', (1, 0.8, 0.5), emit=20), inked=False); point((X - 2.1, 1.8, 2.2), 40, (1, 0.75, 0.45), 0.1, col)
    PL = mat('plant', (0.15, 0.3, 0.12)); box((X - 2.6, 1.6, 0.2), (0.3, 0.3, 0.4), mat('pot', (0.5, 0.3, 0.2)))
    for k in range(6): cyl((X - 2.6, 1.6, 0.35), (X - 2.6 + 0.3 * math.cos(k), 1.6 + 0.2 * math.sin(k), 1.0 + 0.15 * (k % 2)), 0.02, PL)
    spot((X + 0.1, -0.5, 4.8), (X + 0.1, 0.6, 0), 2600, 34, (1.0, 0.78, 0.5), 0.5, 0.2, col)
    area((X, -4, 2), (X, 1, 1), 160, 5, (0.85, 0.68, 0.52), col)
    cone_beam((X + 0.1, 0.6, 4.6), (X + 0.1, 0.6, 0.0), 0.1, 1.2, beam_mat((1.0, 0.8, 0.55), 0.35))
    return col
def street():
    X = 4000; col = newcol('street'); active(col); SETS['street'] = col
    WET = mat('wet', (0.03, 0.035, 0.05), rough=0.08, metal=0.1)
    box((X + 20, 2, -0.05), (120, 30, 0.1), WET, inked=False); box((X + 20, 3.0, 0.08), (120, 1.0, 0.16), mat('curb', (0.08, 0.09, 0.12), rough=0.4), inked=False)
    rng = random.Random(3); BLD = mat('bld', (0.03, 0.04, 0.07), rough=0.9); WIN = mat('win', (1.0, 0.62, 0.25), emit=0.45)
    for i in range(34):
        bx = X - 30 + i * 3.6 + rng.uniform(-0.5, 0.5); bw = rng.uniform(2.4, 3.4); bh = rng.uniform(5, 16); by = 9 + rng.uniform(0, 6)
        box((bx, by, bh / 2), (bw, 2, bh), BLD, inked=False)
        for wz in np.arange(1.5, bh - 0.8, 1.3):
            for wx in np.arange(-bw / 2 + 0.5, bw / 2 - 0.3, 0.75):
                if rng.random() < 0.22: box((bx + wx, by - 1.01, wz), (0.3, 0.02, 0.4), WIN, inked=False)
    POLE = mat('pole', (0.05, 0.05, 0.06), rough=0.5); LAMP = mat('lamp', (1, 0.85, 0.6), emit=25)
    for i in range(9):
        lx = X - 6 + i * 7.0; cyl((lx, 3.3, 0), (lx, 3.3, 4.2), 0.06, POLE); cyl((lx, 3.3, 4.2), (lx, 2.3, 4.3), 0.045, POLE)
        box((lx, 2.25, 4.22), (0.4, 0.25, 0.08), LAMP, inked=False); spot((lx, 2.2, 4.1), (lx, 1.2, 0), 900, 70, (1, 0.8, 0.55), 0.6, 0.15, col)
        cone_beam((lx, 2.25, 4.15), (lx, 1.4, 0.0), 0.12, 1.7, beam_mat((1.0, 0.85, 0.6), 0.22))
        if i == 3:   # TWIST 4: his old torn shoes hang from this lamp post by their laces
            STREETSHOE[0] = (lx, 3.3, 2.6)
    for i in range(60): cyl((X - 8 + i * 1.0, 3.8, 0), (X - 8 + i * 1.0, 3.8, 1.0), 0.03, POLE)
    box((X + 22, 3.8, 1.0), (60, 0.05, 0.05), POLE); box((X + 22, 3.8, 0.55), (60, 0.04, 0.04), POLE)
    sun = bpy.data.lights.new('smoon', 'SUN'); sun.energy = 0.25; sun.color = (0.5, 0.6, 1.0); so = bpy.data.objects.new('smoon', sun); so.rotation_euler = (math.radians(40), 0, math.radians(30)); col.objects.link(so)
    area((X + 20, -15, 6), (X + 20, 2, 1), 9000, 25, (0.35, 0.45, 0.8), col)
    return col
STREETSHOE = [None]
stadium(); garage(); kitchen(); hallway(); street()
# props
PROPC = newcol('props'); active(PROPC)
wallet = box((0, 0, 0), (0.16, 0.03, 0.11), LEATH, bevel=0.01)
coins = [cyl((0, 0, 0), (0, 0.006, 0), 0.025, GOLD, v=14) for _ in range(9)]
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.15, depth=0.34); jar = C.object; jar.data.materials.append(mat('jarg', (0.55, 0.62, 0.6), rough=0.15)); bpy.ops.object.shade_smooth(); ink(jar)
_jc = cyl((0, 0, -0.17), (0, 0, -0.02), 0.13, GOLD, v=24, inked=False); _jc.parent = jar
_jl = cyl((0, 0, 0.17), (0, 0, 0.21), 0.155, mat('lid', (0.6, 0.25, 0.1), rough=0.4), v=32); _jl.parent = jar
jlab = box((0, 0, 0), (0.3, 0.01, 0.15), mat('label', (0.96, 0.93, 0.82)), inked=False)
jtxt = text('NEW\nSHIRT', (0, 0, 0), 0.062, mat('labink', (0.6, 0.08, 0.05)), align='CENTER'); jtxt.parent = jlab; jtxt.location = (0, -0.8, 0); jtxt.scale = (1 / 0.3, 1 / 0.15, 1 / 0.01)
jtxt.rotation_euler = (math.radians(90), 0, 0); jtxt.data.space_line = 0.85
jcoins = [sph((0, 0, 0), 0.03, GOLD, sc=(1, 1, 0.3), seg=10) for _ in range(6)]
def oldshoe():
    o = [cyl((0, 0, 0), (0.22, 0, 0), 0.055, OLDSHOE)]; o.append(sph((0.2, -0.05, 0.0), 0.03, TEARM, sc=(1.2, 0.3, 0.9)))   # hole at the toe
    return o
oshoe = oldshoe()   # the torn shoe the kid shows dad
newsh = [cyl((0, 0, 0), (0.2, 0, 0), 0.05, ORANGE) for _ in range(2)]
plate = cyl((0, 0, 0), (0, 0, 0.03), 0.17, mat('plate', (0.93, 0.93, 0.9), rough=0.3), v=32)
food = sph((0, 0, 0), 0.1, mat('food', (0.85, 0.65, 0.35)), sc=(1, 1, 0.4))
hang = [cyl((0, 0, 0), (0.2, 0, 0), 0.05, OLDSHOE) for _ in range(2)] + [cyl((0, 0, 0), (0, 0, 0.5), 0.006, mat('lace', (0.8, 0.8, 0.75))) for _ in range(2)]
SPL = mat('splash', (0.8, 0.85, 0.95), emit=1.5); splash = [sph((0, 0, 0), 0.022, SPL, seg=8, inked=False) for _ in range(14)]
medal = sph((0, 0, 0), 0.06, GOLD, sc=(1, 0.25, 1), seg=20); ribbon = cyl((0, 0, 0), (0, 0, 0.3), 0.012, mat('rib', (0.8, 0.1, 0.1)))
def put(ob, loc, rot=(0, 0, 0), show=True):
    ob.location = loc; ob.rotation_euler = rot; ob.hide_render = not show
def putcyl(ob, a_, b_, show=True):
    a_, b_ = Vector(a_), Vector(b_); d = b_ - a_; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    ob.location = (a_ + b_) / 2; ob.scale = (1, 1, max(d.length, 1e-3) / max(ob.dimensions.z / max(ob.scale.z, 1e-6), 1e-6)); ob.hide_render = not show
# characters
FIGC = {k: newcol('fig_' + k) for k in ('son', 'rival', 'kid', 'dad', 'mom', 'dad2', 'r3', 'r4')}
F = {}
for k, sc in (('son', 0.92), ('rival', 0.95), ('kid', 0.72), ('dad', 1.0), ('mom', 0.95), ('r3', 0.93), ('r4', 0.94)):
    active(FIGC[k]); F[k] = Fig('son' if k == 'son' else ('rival' if k in ('rival', 'r3', 'r4') else k), sc, FIGC[k])
F['r3'].top.data.materials[0] = mat('r3v', (0.55, 0.2, 0.6), rough=0.5); F['r4'].top.data.materials[0] = mat('r4v', (0.75, 0.68, 0.15), rough=0.5)
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 800
cam = bpy.data.objects.new('cam', cd); S.collection.objects.link(cam); S.camera = cam
FGC = newcol('fgcrowd'); active(FGC); _dk = mat('fgdark', (0.004, 0.005, 0.01), rough=1.0); _rg = random.Random(5)
for i in range(16):
    _o = sph((-1.0 + i * 0.135 + _rg.uniform(-0.03, 0.03), -0.62 - _rg.uniform(0, 0.08), -1.6), 0.075, _dk, sc=(1, 1.1, 1), inked=False); _o.parent = cam; onlycam(_o)
    _o2 = sph((_o.location.x, _o.location.y - 0.2, -1.6), 0.11, _dk, sc=(1, 1.2, 1), inked=False); _o2.parent = cam; onlycam(_o2)
W0 = bpy.data.worlds.new('w'); W0.use_nodes = True; S.world = W0; BG = W0.node_tree.nodes['Background']
exec(open(os.path.join(HERE, 'acting.py')).read())
