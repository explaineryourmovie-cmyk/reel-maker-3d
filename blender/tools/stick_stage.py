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
    o = bpy.data.objects.new('l', L); o.location = loc; c.objects.link(o); o.visible_camera = False
    if tgt: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
BEVEL = [0]   # rich.py turns this on: every box gets cut edges and real metres for its texture, so nothing reads as a block
def box(c0, s, m, c, rot=(0, 0, 0), idx=None):
    if BEVEL[0]: from rich import rbox; return rbox(c0, s, m, c, rot, idx, r=min(.012, .18 * min(abs(q) for q in s)))
    if 'cube' not in _me:
        v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; me = bpy.data.meshes.new('cube'); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); _me['cube'] = me
    o = new(_me['cube'], m, c, nid() if idx is None else idx); o.location = c0; o.scale = s; o.rotation_euler = rot; return o
from stickfig import _me
def text(s, loc, size, m, c, font, rot=(math.pi / 2, 0, 0)):
    t = bpy.data.curves.new('t', 'FONT'); t.body = s; t.size = size; t.align_x = 'CENTER'; t.align_y = 'CENTER'; t.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('t', t); t.materials.append(m); o.location = loc; o.rotation_euler = rot; c.objects.link(o); return o
def shoot(dst, ink=9, inkz=8, inkc='8,8,14', haze='10,11,17,0.0', thin=3):
    st = S.render.image_settings; st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'
    exr = dst + '.exr'; png = dst + '.raw.png'; S.render.filepath = exr; bpy.ops.render.render(write_still=True)
    st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'; bpy.data.images['Render Result'].save_render(png, scene=S)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ink.py'), exr, png, dst, '30', '--ink', str(ink), '--inkz', str(inkz), '--inkc', inkc, '--haze', haze, '--thin', str(thin), '--zout', dst + '.z.npy', '--size', '%dx%d' % (S['W'], S['H'])], check=True)
    os.remove(exr); os.remove(png)

# ---------- light & air in post (2026-12-22, what the 3M ref has and ours lacked) ----------
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); v = world_to_camera_view(S, S.camera, Vector(p)); return v.x, 1 - v.y
def air(dst, shafts=(), halos=(), focus=9.2, blur=.7, top=.4, sat=1.12, gain=1.0, seed=1, whip=0.0, flash=0.0, fade=1.0):
    """soft background, smoky wall mottling, light shafts [(4 world pts top-l,top-r,bot-r,bot-l), rgb, k], halos [(world pt, radius in frame widths, rgb, k)], dark top for captions"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(dst).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32); u = W / 1080; w, h = W // 4, H // 4
    z = np.load(dst + '.z.npy'); os.remove(dst + '.z.npy'); up = lambda m: np.asarray(Image.fromarray(m.astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
    m1 = up(np.clip((z - focus) / .5, 0, 1) * 255)[..., None] / 255; m2 = up(np.clip((z - 12) / 3, 0, 1) * 255)[..., None] / 255
    if blur: b = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * u)), np.float32); a = a * (1 - m1) + b * m1; b = np.asarray(im.filter(ImageFilter.GaussianBlur(blur * 2.4 * u)), np.float32); a = a * (1 - m2) + b * m2
    if abs(whip) > 10:   # camera whip: background smears sideways (px at 1080 per frame)
        L = abs(whip) * u * .7; m = np.maximum(m1, .0); b = sum(np.roll(a, int(L * (i / 8 - .5)), 1) for i in range(9)) / 9; a = a * (1 - m) + b * m
    r = np.random.default_rng(seed); n = sum(np.asarray(Image.fromarray((r.random((k * 2, k)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) * q for k, q in ((4, .5), (9, .3), (19, .2))) / 255 - .5
    a *= 1 + n[..., None] * .5 * np.maximum(m1, .25)
    add = np.zeros((h, w, 3), np.float32); yy, xx = np.mgrid[0:h, 0:w]
    for pts, col, k in shafts:
        q = [(x * w, y * h) for x, y in map(proj, pts)]; s = Image.new('L', (w, h), 0); ImageDraw.Draw(s).polygon(q, fill=255); s = np.asarray(s.filter(ImageFilter.GaussianBlur(w / 60)), np.float32) / 255
        y0 = min(q[0][1], q[1][1]); y1 = max(q[2][1], q[3][1]); add += (s * np.clip(1 - .75 * (yy - y0) / max(1, y1 - y0), .12, 1) * k * 255)[..., None] * np.array(col, np.float32)
    for p, rad, col, k in halos:
        x, y = proj(p); d = np.hypot(xx - x * w, yy - y * h) / (rad * w); add += (np.exp(-d * d * 2.2) * k * 255)[..., None] * np.array(col, np.float32)
    ad = np.stack([np.asarray(Image.fromarray(add[..., i]).resize((W, H), Image.BILINEAR)) for i in range(3)], -1); a = a + ad * (.42 + .58 * m1) * (1 - np.clip(a, 0, 255) / 255 * .75)
    g = a.mean(2, keepdims=True); a = (g + (a - g) * sat) * gain
    if top: t = np.clip(np.arange(H) / H / .3, 0, 1); a *= (top + (1 - top) * t * t * (3 - 2 * t))[:, None, None]
    a = (a * (1 - flash) + 255 * flash) * fade; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)
