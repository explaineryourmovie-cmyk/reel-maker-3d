"""Import one exported motion frame (export.part / export.mjs) into Blender as 4 meshes (crowd, actors, hero, bands)
built in numpy (fast for ~30k primitives) + the camera. Three.js Y-up -> Blender Z-up. Each vertex carries 'col' (colour)
and 'fid' (figure id) so ink.py can draw outlines between figures from the AOV 'fid' pass.
use: import bl_import; objs = bl_import.load(bin_path, json_path, mats={0:..,1:..,2:..,3:..}, cam=cam_obj)"""
import bpy, json, math, numpy as np
C3 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
def _cyl(n, closed=True):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); top = np.c_[np.cos(a), np.full(n, .5), np.sin(a)]; bot = np.c_[np.cos(a), np.full(n, -.5), np.sin(a)]
    V = np.r_[top, bot]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if closed: V = np.r_[V, [[0, .5, 0], [0, -.5, 0]]]; F += [(2 * n, (i + 1) % n, i) for i in range(n)] + [(2 * n + 1, n + i, n + (i + 1) % n) for i in range(n)]
    return V, F
def _sph(nu, nv):
    V = [[0, 1, 0]]; F = []
    for j in range(1, nv):
        th = np.pi * j / nv
        for i in range(nu): ph = 2 * np.pi * i / nu; V.append([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)])
    V.append([0, -1, 0]); V = np.array(V); S = len(V) - 1
    for i in range(nu): F.append((0, 1 + (i + 1) % nu, 1 + i))
    for j in range(nv - 2):
        for i in range(nu): a, b = 1 + j * nu + i, 1 + j * nu + (i + 1) % nu; F.append((a, b, b + nu, a + nu))
    for i in range(nu): a = 1 + (nv - 2) * nu; F.append((S, a + i, a + (i + 1) % nu))
    return V, F
PRIM = {0: _cyl(14), 1: _sph(14, 10), 'head': _sph(28, 18), 2: _cyl(40, False)}
THICK = {0: 1.0}
def _build(name, rows, mat, old=None, thick=1.0):
    verts, faces, cols, fids, off = [], [], [], [], 0
    for r in rows:
        k = int(r[0]); M = np.array(r[2:18]).reshape(4, 4).T
        sc = np.linalg.norm(M[:3, 0])
        if thick != 1.0 and k in (0, 1) and sc < 0.12: M = M.copy(); M[:3, 0] *= thick; M[:3, 2] *= thick; M[:3, 1] *= (thick if k == 1 else 1)
        V, F = PRIM['head'] if (k == 1 and sc > 0.12) else PRIM[k]
        W = (M[:3, :3] @ V.T).T + M[:3, 3]; W = (C3 @ W.T).T
        verts.append(W); faces.extend([tuple(i + off for i in f) for f in F]); off += len(V)
        cols.append(np.tile(np.r_[r[18:21], 1.0], (len(F), 1))); fids.append(np.full(len(F), r[21]))
    me = bpy.data.meshes.new(name)
    if verts:
        V = np.concatenate(verts); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        lens = np.array([len(f) for f in faces]); me.loops.add(int(lens.sum())); me.polygons.add(len(faces))
        me.loops.foreach_set('vertex_index', np.concatenate([np.array(f) for f in faces]).astype(np.int32))
        me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(lens)[:-1]].astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
        me.update(); fc = np.concatenate(cols); fi = np.concatenate(fids)
        a = me.attributes.new('col', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', fc.astype(np.float32).ravel())
        b = me.attributes.new('fid', 'FLOAT', 'FACE'); b.data.foreach_set('value', fi.astype(np.float32))
    me.materials.append(mat)
    if old is not None: old.data, dead = me, old.data; bpy.data.meshes.remove(dead); return old
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def load(bin_path, json_path, mats, cam=None, objs=None, aspect=9 / 16, thick=1.0, pre=None):
    d = np.fromfile(bin_path, np.float32).reshape(-1, 22); meta = json.load(open(json_path)); objs = objs or {}
    if pre is not None: d = pre(d, meta)
    NAMES = {0: 'crowd', 1: 'actors', 2: 'hero', 3: 'bands'}
    for cat in sorted(mats):  # extra cats (4, 5, ...) = scene-defined groups made in pre()
        nm = NAMES.get(cat, 'cat%d' % cat)
        objs[cat] = _build(nm, d[d[:, 1] == cat], mats[cat], objs.get(cat), thick)
    if cam is not None:
        M = np.array(meta['cam']['m']).reshape(4, 4).T; R = C3 @ M[:3, :3]; T = C3 @ M[:3, 3]
        import mathutils; cam.matrix_world = mathutils.Matrix([[*R[0], T[0]], [*R[1], T[1]], [*R[2], T[2]], [0, 0, 0, 1]])
        cam.data.sensor_fit = 'VERTICAL'; cam.data.lens = cam.data.sensor_height / (2 * math.tan(math.radians(meta['cam']['fov']) / 2))
    return objs, meta
