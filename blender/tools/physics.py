"""Falling things with Blender's own rigid body physics (2026-12-23, person: "when things fall they look fake").
find(...) tries many small throws, keeps the one that lands and stops where the shot needs it, and saves every frame to a json in the reel folder. Bake once and commit the file, so each render job moves the prop the same way.
Use in scene.py: F = Fall('bottle.json'); put(*F.at(seconds since release)); F.hit = seconds from release to the first touch, so release at (beat time - F.hit) and the bang lands on the beat."""
import json, math, os, random
FPS, SUB = 60, 10
def simulate(verts, start, vel, spin, walls, secs, mass=.4, bounce=.35, friction=.45, damp=.12):
    """verts = shape around its own origin (centre of mass), start = 4x4 matrix, vel m/s, spin rad/s about world axes, walls = [(centre, size, bounce)]. The floor is z = 0"""
    import bpy
    from mathutils import Matrix, Vector, Quaternion
    sc = bpy.data.scenes.new('phys'); bpy.context.window.scene = sc if bpy.context.window else sc; vl = sc.view_layers[0]; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, int(secs * FPS) + 12
    def obj(n, vs, kind, b, f):
        me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs], [], []); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.convex_hull(bm, input=bm.verts); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
        with bpy.context.temp_override(scene=sc, view_layer=vl, object=o, active_object=o, selected_objects=[o]): bpy.ops.rigidbody.object_add(type=kind)
        q = o.rigid_body; q.collision_shape = 'CONVEX_HULL'; q.restitution, q.friction = b, f; q.use_margin = True; q.collision_margin = .0005; return o
    with bpy.context.temp_override(scene=sc, view_layer=vl): bpy.ops.rigidbody.world_add()
    sc.rigidbody_world.substeps_per_frame = SUB; sc.rigidbody_world.solver_iterations = 30; sc.rigidbody_world.point_cache.frame_end = sc.frame_end
    bx = lambda c, s: [(c[0] + x * s[0] / 2, c[1] + y * s[1] / 2, c[2] + z * s[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    obj('floor', bx((0, 0, -.5), (20, 20, 1)), 'PASSIVE', .55, .6); [obj('w%d' % i, bx(c, s), 'PASSIVE', b, .5) for i, (c, s, b) in enumerate(walls)]
    o = obj('body', verts, 'ACTIVE', bounce, friction); q = o.rigid_body; q.mass = mass; q.linear_damping, q.angular_damping = .02, damp; q.use_deactivation = False
    M = Matrix(start); w = Vector(spin); o.rotation_mode = 'QUATERNION'   # a few keyed frames hand the throw over to the physics
    LD = 7
    for f in range(1, LD + 1):
        d = (f - LD) / FPS; o.location = M.translation + Vector(vel) * d; o.rotation_quaternion = (Quaternion(w, w.length * d) if w.length else Quaternion()) @ M.to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); q.kinematic = f < LD; q.keyframe_insert('kinematic', frame=f)
    out = []
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f); m = o.evaluated_get(vl.depsgraph).matrix_world
        if f >= LD: out.append([*m.translation, *m.to_quaternion()])
    for x in list(sc.collection.objects): bpy.data.objects.remove(x)
    bpy.data.scenes.remove(sc); return out
def find(path, verts, make, score, secs=1.6, n=60, seed=1, **k):
    """make(rng) -> dict(start, vel, spin, walls); score(frames) -> smaller is better"""
    rn = random.Random(seed); best = None
    for i in range(n):
        q = make(rn); P = simulate(verts, secs=secs, **q, **k); s = score(P)
        if best is None or s < best[0]: best = (s, P)
    s, P = best; hit = next((i for i in range(1, len(P) - 1) if (P[i + 1][2] - P[i][2]) - (P[i][2] - P[i - 1][2]) > .3 / FPS), 0) / FPS   # the frame where the fall breaks
    json.dump(dict(fps=FPS, hit=round(hit, 4), score=round(s, 4), frames=[[round(x, 5) for x in p] for p in P]), open(path, 'w')); return s, hit, P
class Fall:
    def __init__(s, path): j = json.load(open(path)); s.P, s.fps, s.hit = j['frames'], j['fps'], j['hit']
    def at(s, t):
        from mathutils import Quaternion
        x = max(0, min(len(s.P) - 1.001, t * s.fps)); i = int(x); a, b = s.P[i], s.P[min(i + 1, len(s.P) - 1)]; f = x - i
        return tuple(p + (q - p) * f for p, q in zip(a[:3], b[:3])), tuple(Quaternion(a[3:]).slerp(Quaternion(b[3:]), f).to_euler())
if __name__ == "__main__":   # a ball that falls 1 m must touch after .45 s
    import bpy
    from mathutils import Matrix
    vs = [(.05 * math.cos(a) * math.cos(b), .05 * math.sin(a) * math.cos(b), .05 * math.sin(b)) for a in [i * math.pi / 8 for i in range(16)] for b in [j * math.pi / 8 - math.pi / 2 for j in range(9)]]
    P = simulate(vs, Matrix.Translation((0, 0, 1.05)), (1, 0, 0), (0, 0, 0), [], 1.2); h = next(i for i, p in enumerate(P) if P[i + 1][2] > p[2] + .002) / FPS; assert abs(h - .45) < .05, h; assert max(p[2] for p in P[int(h * FPS) + 6:]) > .08; assert min(p[2] for p in P) > .04; assert P[24][0] > .25, 'the throw speed is lost'; print('physics OK, touch at %.2f s' % h)
