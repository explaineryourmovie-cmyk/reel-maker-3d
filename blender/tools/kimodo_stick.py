# Kimodo motion (npz: posed_joints [T,J,3], Y-up metres, 30 fps) -> our Skin+Subsurf stickman, rendered as a test clip.
# usage: python3 -I kimodo_stick.py motion.npz OUTDIR [--spp 16] [--size 540x960] [--every 1] [--seat auto|none]
# Writes OUTDIR/fNNNNN.png; then: ffmpeg -framerate 30 -i OUTDIR/f%05d.png -pix_fmt yuv420p clip.mp4
# Retarget = joint POSITIONS (no bone-roll maths): the stick mesh vertices are moved to the mocap joints every frame and
# the Skin modifier rebuilds the limbs, so proportions follow the mocap body (SOMA ~1.75 m, same scale as our sets).
import sys, os, math, argparse
import numpy as np
import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument('npz'); ap.add_argument('out')
ap.add_argument('--spp', type=int, default=16); ap.add_argument('--size', default='540x960')
ap.add_argument('--every', type=int, default=1); ap.add_argument('--seat', default='auto')
a = ap.parse_args(sys.argv[1:])
os.makedirs(a.out, exist_ok=True)

S30 = ['Hips', 'Spine1', 'Spine2', 'Chest', 'Neck1', 'Neck2', 'Head', 'Jaw', 'LeftEye', 'RightEye', 'LeftShoulder', 'LeftArm',
       'LeftForeArm', 'LeftHand', 'LeftHandThumbEnd', 'LeftHandMiddleEnd', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand',
       'RightHandThumbEnd', 'RightHandMiddleEnd', 'LeftLeg', 'LeftShin', 'LeftFoot', 'LeftToeBase', 'RightLeg', 'RightShin',
       'RightFoot', 'RightToeBase']
_F = ['Thumb1', 'Thumb2', 'Thumb3', 'ThumbEnd'] + [f + s for f in ('Index', 'Middle', 'Ring', 'Pinky') for s in ('1', '2', '3', '4', 'End')]
S77 = (['Hips', 'Spine1', 'Spine2', 'Chest', 'Neck1', 'Neck2', 'Head', 'HeadEnd', 'Jaw', 'LeftEye', 'RightEye',
        'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand'] + ['LeftHand' + f for f in _F] +
       ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'] + ['RightHand' + f for f in _F] +
       ['LeftLeg', 'LeftShin', 'LeftFoot', 'LeftToeBase', 'LeftToeEnd', 'RightLeg', 'RightShin', 'RightFoot', 'RightToeBase', 'RightToeEnd'])
assert len(S77) == 77

d = np.load(a.npz)
P = d['posed_joints'].astype(np.float64)
names = {30: S30, 77: S77}.get(P.shape[1])
if names is None: sys.exit(f'unknown skeleton with {P.shape[1]} joints (SOMA 30/77 only)')
P = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)  # Kimodo Y-up -> Blender Z-up
P[..., 2] -= min(P[:, names.index('LeftToeBase'), 2].min(), P[:, names.index('RightToeBase'), 2].min()) - 0.03  # toes on floor
ix = {n: i for i, n in enumerate(names)}
T = P.shape[0]
print(f'{T} frames, {P.shape[1]} joints')

def joints(t):
    g = lambda n: Vector(P[t, ix[n]])
    neck = g('Neck1'); head = g('Head'); up = (head - neck).normalized()
    return dict(hip=g('Hips'), neck=neck, hc=head + up * 0.11,
                ls=g('LeftArm'), le=g('LeftForeArm'), lh=g('LeftHand'), rs=g('RightArm'), re=g('RightForeArm'), rh=g('RightHand'),
                lp=g('LeftLeg'), lk=g('LeftShin'), lf=g('LeftFoot'), lt=g('LeftToeBase'),
                rp=g('RightLeg'), rk=g('RightShin'), rf=g('RightFoot'), rt=g('RightToeBase'))

# ---- scene (plain test look: grey floor, soft key, our white hero) ----
bpy.ops.wm.read_factory_settings(use_empty=True)
Sc = bpy.context.scene; C = bpy.context
W, H = map(int, a.size.split('x'))
Sc.render.engine = 'CYCLES'; Sc.cycles.device = 'CPU'; Sc.cycles.samples = a.spp; Sc.cycles.use_denoising = True
Sc.render.resolution_x = W; Sc.render.resolution_y = H; Sc.cycles.max_bounces = 3
Sc.view_settings.view_transform = 'AgX'; Sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.055, 0.07, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.6; Sc.world = w

def mat(col, rough=0.55):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return m
HERO = mat((0.86, 0.86, 0.84), 0.45); FLOOR = mat((0.16, 0.17, 0.2), 0.8); SEAT = mat((0.25, 0.2, 0.18), 0.7)

bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(FLOOR)
k = bpy.data.lights.new('key', 'AREA'); k.energy = 900; k.size = 4
ko = bpy.data.objects.new('key', k); ko.location = (3.5, -3.0, 5.0); ko.rotation_euler = (math.radians(45), 0, math.radians(50)); C.collection.objects.link(ko)
r = bpy.data.lights.new('rim', 'AREA'); r.energy = 500; r.size = 3; r.color = (0.6, 0.75, 1.0)
ro = bpy.data.objects.new('rim', r); ro.location = (-3, 4, 3.5); ro.rotation_euler = (math.radians(-55), 0, math.radians(200)); C.collection.objects.link(ro)

# seat: if the first second is low-hipped (sitting), put a bed/box under the hips where they sit
if a.seat == 'auto':
    hz = P[:min(T, 30), ix['Hips'], 2]
    if hz.mean() < 0.75:
        hx, hy = P[:30, ix['Hips'], 0].mean(), P[:30, ix['Hips'], 1].mean()
        kn = (P[0, ix['LeftShin'], :2] + P[0, ix['RightShin'], :2]) / 2 - P[0, ix['Hips'], :2]
        fw = kn / (np.linalg.norm(kn) + 1e-6)  # thighs point forward: the seat sits BEHIND the knees, feet hang in front
        top = hz.min() - 0.1; depth = 0.9
        cx, cy = hx - fw[0] * (depth / 2 - 0.12), hy - fw[1] * (depth / 2 - 0.12)
        bpy.ops.mesh.primitive_cube_add(location=(cx, cy, top / 2)); s = bpy.context.object
        s.scale = (depth / 2, 1.0, top / 2); s.rotation_euler = (0, 0, math.atan2(fw[1], fw[0])); s.data.materials.append(SEAT)
        print(f'seat added, top {top:.2f} m')

# ---- stickman: same topology/radii as dad-shoes still1.stick(), but kept live (Skin re-evaluates per frame) ----
NM = ['hip', 'neck', 'ls', 'le', 'lh', 'rs', 're', 'rh', 'lp', 'lk', 'lf', 'lt', 'rp', 'rk', 'rf', 'rt', 'nk2']
ED = [('hip', 'neck'), ('neck', 'ls'), ('ls', 'le'), ('le', 'lh'), ('neck', 'rs'), ('rs', 're'), ('re', 'rh'), ('hip', 'lp'), ('lp', 'lk'),
      ('lk', 'lf'), ('lf', 'lt'), ('hip', 'rp'), ('rp', 'rk'), ('rk', 'rf'), ('rf', 'rt'), ('neck', 'nk2')]
R = 0.058
RR = [R * 1.25, R * 1.15, R, R, R * 1.1, R, R, R * 1.1, R, R, R * 0.95, R * 0.8, R, R, R * 0.95, R * 0.8, R * 0.8]
I = {n: i for i, n in enumerate(NM)}

def pts(t):
    J = joints(t); J['nk2'] = J['neck'] + (J['hc'] - J['neck']) * 0.45
    hip = J['hip']; sd = (J['ls'] - J['rs']).normalized() * 0.07
    # keep our narrow stick pelvis (mocap hip joints are wide): pull leg roots toward the stick's 7 cm offset
    J['lp'] = hip + sd + (J['lp'] - hip - sd) * 0.3; J['rp'] = hip - sd + (J['rp'] - hip + sd) * 0.3
    return [J[n] for n in NM], J['hc']

p0, hc0 = pts(0)
me = bpy.data.meshes.new('fig'); me.from_pydata([tuple(p) for p in p0], [(I[x], I[y]) for x, y in ED], [])
fig = bpy.data.objects.new('fig', me); C.collection.objects.link(fig)
fig.modifiers.new('sk', 'SKIN'); fig.modifiers.new('sub', 'SUBSURF').levels = 2
for i, rr in enumerate(RR): me.skin_vertices[0].data[i].radius = (rr, rr)
me.skin_vertices[0].data[0].use_root = True; me.materials.append(HERO)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, segments=32, ring_count=16, location=hc0); head = bpy.context.object
head.data.materials.append(HERO); bpy.ops.object.shade_smooth()

# ---- camera: 3/4 front, follows a smoothed hip path (slow, never snaps) ----
cd = bpy.data.cameras.new('cam'); cd.lens = 30; cam = bpy.data.objects.new('cam', cd); C.collection.objects.link(cam); Sc.camera = cam
hp = P[:, ix['Hips'], :].copy()
for _ in range(40): hp[1:-1] = (hp[:-2] + hp[1:-1] * 2 + hp[2:]) / 4  # heavy smoothing
off = Vector((2.1, -3.0, 0.25))

for t in range(0, T, a.every):
    pp, hc = pts(t)
    for i, p in enumerate(pp): me.vertices[i].co = p
    me.update(); head.location = hc
    tgt = Vector(hp[t]); tgt.z = 1.0
    cam.location = tgt + off; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    Sc.render.filepath = os.path.join(a.out, f'f{t:05d}.png')
    bpy.ops.render.render(write_still=True)
    if t % 30 == 0: print('frame', t, flush=True)
print('done')
