"""Bake frames A..B of a reelkit reel into one plain .blend (no Python needed to render it).
python farm_bake.py <reel dir> <first frame> <last frame> out.blend   (RS=1 SPP=4 for a small check). Frames of ONE scene; it then reopens the file and compares every value and mesh on every frame"""
import sys, os, zlib
R, A, B, OUT = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4]); sys.argv = sys.argv[:1]
os.chdir(R); sys.path[:0] = [R, os.path.join(R, '../../tools')]
import bpy, numpy as np, reelkit, scene
class Got(Exception): pass
def stop(*a, **k): raise Got
reelkit.shoot = stop
reel = scene.R
RS, SPP = int(os.environ.get('RS', 2)), int(os.environ.get('SPP', 20))
def val(v): return tuple(v) if hasattr(v, '__len__') and not isinstance(v, str) else v
def snap():
    s = {}
    for o in bpy.data.objects:
        rot = {'QUATERNION': 'rotation_quaternion', 'AXIS_ANGLE': 'rotation_axis_angle'}.get(o.rotation_mode, 'rotation_euler')
        for p in ('location', rot, 'scale', 'hide_render', 'visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_camera', 'pass_index'): s['O', o.name, p] = val(getattr(o, p))
        if o.type == 'LIGHT':
            for p in ('energy', 'color', 'spot_size', 'spot_blend', 'shadow_soft_size', 'size'):
                if hasattr(o.data, p): s['L', o.name, p] = val(getattr(o.data, p))
        if o.type == 'CAMERA': s['L', o.name, 'lens'] = o.data.lens
    for m in list(bpy.data.materials) + list(bpy.data.worlds):
        if m.node_tree:
            for n in m.node_tree.nodes:
                for i, q in enumerate(n.inputs):
                    if hasattr(q, 'default_value') and not q.is_linked: s['N', m.id_type, m.name, n.name, i] = val(q.default_value)
    for im in bpy.data.images:
        if im.size[0]: a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); s['I', im.name] = zlib.crc32(a)
    mesh = {}
    for me in bpy.data.meshes: a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); mesh[me.name] = a
    return s, mesh
F = list(range(A, B + 1)); SN = []; ME = []
for f in F:
    try: reel.frame(f / 30, RS, SPP, 'x')
    except Got: s, m = snap(); SN.append(s); ME.append(m)
    assert reel.cur == reel.shot(F[0] / 30), 'one scene per file'
if len({frozenset(s) for s in SN}) != 1: sys.exit('objects appear or vanish between frames: needs one file per frame')
ch = [k for k in SN[0] if any(s[k] != SN[0][k] for s in SN)]; mch = [n for n in ME[0] if any(len(m[n]) != len(ME[0][n]) or (m[n] != ME[0][n]).any() for m in ME)]
bad = [k for k in ch if k[0] == 'I'] + [n for n in mch if len({len(m[n]) for m in ME}) > 1]
print('moving values', len(ch), 'moving meshes', len(mch), 'of', len(ME[0]), 'cannot bake', bad)
if bad: sys.exit(1)
for k in ch:
    if k[0] == 'O': T, p = bpy.data.objects[k[1]], k[2]
    elif k[0] == 'L': T, p = bpy.data.objects[k[1]].data, k[2]
    else: T, p = (bpy.data.worlds if k[1] == 'WORLD' else bpy.data.materials)[k[2]].node_tree.nodes[k[3]].inputs[k[4]], 'default_value'
    for f, s in zip(F, SN): setattr(T, p, s[k]); T.keyframe_insert(p, frame=f)
for n in mch:
    me = bpy.data.meshes[n]; obs = [o for o in bpy.data.objects if o.data == me]
    if not obs: continue
    o = obs[0]; o.shape_key_add(name='Basis', from_mix=False)   # absolute keys: one full shape per frame, exact on every whole frame
    for f, m in zip(F, ME): kb = o.shape_key_add(name='f%d' % f, from_mix=False); kb.data.foreach_set('co', m[n]); kb.interpolation = 'KEY_LINEAR'
    sk = me.shape_keys; sk.use_relative = False
    for f, kb in zip(F, list(sk.key_blocks)[1:]): sk.eval_time = kb.frame; sk.keyframe_insert('eval_time', frame=f)
sc = bpy.context.scene; sc.frame_start, sc.frame_end, sc.render.fps = A, B, 30; sc.cycles.use_animated_seed = False
st = sc.render.image_settings; st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'; st.exr_codec = 'ZIP'
sc.render.filepath = '//render/raw_####'; bpy.ops.file.pack_all(); sc.frame_set(A)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('saved', os.path.getsize(OUT) / 1e6, 'MB', [i.filepath for i in bpy.data.images if not i.packed_file and i.source == 'FILE'])

bpy.ops.wm.open_mainfile(filepath=OUT); [o.modifiers.clear() for o in bpy.data.objects if o.type == 'MESH']; dg = bpy.context.evaluated_depsgraph_get(); worst = 0.; wm = 0.; gone = set()
for f, s, m in zip(F, SN, ME):
    bpy.context.scene.frame_set(f)
    t, _ = snap()
    for k, v in s.items():
        if k[0] == 'I': assert t[k] == v, k; continue
        if k not in t: gone.add(k[2] if k[0] == 'N' else k[1]); continue
        x, y = np.atleast_1d(np.array(v, float)) if not isinstance(v, str) else v, t[k]
        if isinstance(v, str): assert v == y; continue
        d = np.abs(x - np.atleast_1d(np.array(y, float))).max()
        if d > worst: worst = d; wk = k
    for o in bpy.data.objects:
        if o.type == 'MESH': e = o.evaluated_get(dg).data; a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); d = np.abs(a - m[o.data.name]).max(); wm = max(wm, d)
print('dropped on save (unused):', gone); print('CHECK all frames: biggest value difference', worst, 'biggest mesh difference (m)', wm)
