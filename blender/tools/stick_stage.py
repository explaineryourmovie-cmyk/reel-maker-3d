"""Shared stage for stickfig reels: render settings, lights, boxes, ink + finish. import after stickfig."""
import bpy, math, os, sys, subprocess
from mathutils import Vector
from stickfig import *
S = bpy.context.scene
def setup(W=540, H=960, rs=2, spp=16):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    r = S.render; r.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
    r.resolution_x, r.resolution_y, r.resolution_percentage = W * rs, H * rs, 100; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
    r.use_persistent_data = False; v = bpy.context.view_layer; v.use_pass_object_index = True; v.use_pass_z = True
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
    S['W'], S['H'] = W * rs, H * rs; return cam
def world(c, k): b = S.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k
def look(cam, loc, tgt, fov, roll=0):
    from mathutils import Quaternion
    cam.location = loc; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll * D); cam.data.lens = 12 / math.tan(fov * D / 2)
def coll(n): c = bpy.data.collections.new(n); S.collection.children.link(c); return c
def light(kind, loc, tgt, e, col, size, c, ang=60, blend=.6):
    L = bpy.data.lights.new('l', kind); L.energy = e; L.color = col
    if kind == 'AREA': L.size = size
    else: L.shadow_soft_size = size
    if kind == 'SPOT': L.spot_size = ang * D; L.spot_blend = blend
    o = bpy.data.objects.new('l', L); o.location = loc; c.objects.link(o)
    if tgt: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def box(c0, s, m, c, rot=(0, 0, 0), idx=None):
    if 'cube' not in _me:
        v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; me = bpy.data.meshes.new('cube'); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); _me['cube'] = me
    o = new(_me['cube'], m, c, nid() if idx is None else idx); o.location = c0; o.scale = s; o.rotation_euler = rot; return o
from stickfig import _me
def text(s, loc, size, m, c, font, rot=(math.pi / 2, 0, 0)):
    t = bpy.data.curves.new('t', 'FONT'); t.body = s; t.size = size; t.align_x = 'CENTER'; t.align_y = 'CENTER'; t.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('t', t); t.materials.append(m); o.location = loc; o.rotation_euler = rot; c.objects.link(o); return o
def shoot(dst, ink=9, inkz=8, inkc='8,8,14', haze='10,11,17,0.0'):
    st = S.render.image_settings; st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'
    exr = dst + '.exr'; png = dst + '.raw.png'; S.render.filepath = exr; bpy.ops.render.render(write_still=True)
    st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'; bpy.data.images['Render Result'].save_render(png, scene=S)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ink.py'), exr, png, dst, '30', '--ink', str(ink), '--inkz', str(inkz), '--inkc', inkc, '--haze', haze, '--size', '%dx%d' % (S['W'], S['H'])], check=True)
    os.remove(exr); os.remove(png)
