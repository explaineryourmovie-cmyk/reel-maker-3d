"""pick.py frame x,y [x,y ...]   (x, y = 0..1 of the picture) says which object and material lies under these points"""
import sys, os
A = sys.argv[1:]; P = '/home/user/reel-maker-3d/blender/reels/all-good'; os.chdir(P); sys.path.insert(0, P); sys.argv = ['scene_grind.py']
import scene_grind as S, bpy, math
from mathutils import Vector as V
f = int(A[0]); S.R.frame(f / 30, 1, 1); cam = S.R.cam; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); sc = bpy.context.scene; M = cam.matrix_world; fr = [M @ v for v in cam.data.view_frame(scene=sc)]
for q in A[1:]:
    x, y = map(float, q.split(',')); tl, tr = [v for v in fr], 0
    xs = sorted(cam.data.view_frame(scene=sc), key=lambda v: (v.x, v.y)); lo, hi = xs[0], xs[-1]; p = V((lo.x + (hi.x - lo.x) * x, hi.y + (lo.y - hi.y) * y, lo.z)); o = M.translation; d = (M @ p - o).normalized(); o2 = o.copy()
    for n in range(4):
        ok, loc, no, idx, ob, _ = sc.ray_cast(dg, o2, d)
        if not ok: print(q, n, 'nothing'); break
        me = ob.evaluated_get(dg).data; mt = ob.material_slots[me.polygons[idx].material_index].material.name if len(ob.material_slots) else None
        print(q, n, ob.name, 'mat', mt, 'at', [round(v, 3) for v in loc], 'idx', ob.pass_index, 'dist', round((loc - o).length, 2)); o2 = loc + d * .002
