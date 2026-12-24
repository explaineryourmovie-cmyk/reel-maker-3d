"""the empty ring as a picture for behind him: python plate.py SCENE_ARGS (same as dad-calling-end/scene.py)"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, '../dad-calling-end'); sys.path.insert(0, E); sys.argv[0] = os.path.join(E, 'scene.py'); os.chdir(E)
import scene, bpy
b0 = scene.R.shots['ring']
def build(c, cam):
    u = b0(c, cam); obs = [o for o in c.objects if o.type == 'MESH' and o.pass_index >= 1000]
    def upd(t, a):
        r = u(t, a); r['pre'], r['post'] = [], []
        for o in obs:
            q = o.matrix_world; z = [q @ __import__('mathutils').Vector(v) for v in o.bound_box]; y = sum(v.y for v in z) / 8
            if -2.2 < y < 2.2: o.hide_render = True
        return r
    return upd
scene.R.shots['ring'] = build; scene.R.main()
