"""Crowd-cliff reel, Blender renderer. Motion comes from the three.js engine (export.mjs -> frames dir of .bin/.json);
this script owns the LOOK (sets, light, materials, ink). usage:
  python3 scene.py --motion DIR --frames A B --spp 16 --out OUTDIR [--rs 2]      -> OUTDIR/fNNNNN.png
Tools: agents/tools/blender (bl_import, ink). Set env KIT to that folder (default ../../../agents/tools/blender)."""
import sys, os, math, random, subprocess
a = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get('KIT', os.path.join(HERE, '../../../agents/tools/blender')); sys.path.insert(0, KIT)
import bpy, numpy as np
from mathutils import Vector
import bl_import
sys.path.insert(0, HERE); import hall_set
arg = lambda k, d=None, n=1: (a[a.index(k) + 1:a.index(k) + 1 + n] if n > 1 else a[a.index(k) + 1]) if k in a else d
MOT = arg('--motion'); F0, F1 = [int(x) for x in arg('--frames', ['0', '0'], 2)]; SPP = int(arg('--spp', '16')); OUT = arg('--out', '/tmp/out'); RS = int(arg('--rs', '2'))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = bpy.context
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 3
S.render.resolution_x = 540 * RS; S.render.resolution_y = 960 * RS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
VL = S.view_layers[0]; VL.use_pass_object_index = True; VL.use_pass_z = True
aov = VL.aovs.add(); aov.name = 'fid'; aov.type = 'VALUE'
def mat(name, col, emit=0.0, rough=0.55, metal=0.0, attr=False, fid=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if attr:  # per-face colour from the exported 'col' attribute (crowd grey -> freed white)
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0; mx.inputs[6].default_value = (*col, 1); nt.links.new(at.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    ao = nt.nodes.new('ShaderNodeOutputAOV'); ao.aov_name = 'fid'
    if fid is None: fa = nt.nodes.new('ShaderNodeAttribute'); fa.attribute_name = 'fid'; ad = nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value = 1.0; nt.links.new(fa.outputs['Fac'], ad.inputs[0]); nt.links.new(ad.outputs[0], ao.inputs['Value'])
    else: ao.inputs['Value'].default_value = fid
    return m
def box(c, s, m, rot=(0, 0, 0), name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); ob = C.object; ob.scale = s; ob.data.materials.append(m); ob.name = name; return ob
# ---------- figure materials (motion import) ----------
CROWD = mat('crowd', (1.0, 1.0, 1.0), rough=0.45, attr=True); ACT = mat('actor', (1.0, 1.0, 1.0), rough=0.45, attr=True)
HERO = mat('hero', (1.0, 1.0, 1.0), emit=0.8, rough=0.4); BAND = mat('band', (1.0, 0.04, 0.04), emit=0.35, rough=0.85)  # v5: hero reads pure white, band stays red in the dark
FREED = mat('freed', (1.0, 1.0, 1.0), emit=10.0, rough=0.4)  # v5b: crowd members freed on the beat (high wide)
HALO = bpy.data.materials.new('halo'); HALO.use_nodes = True; _n = HALO.node_tree; _n.nodes.clear()  # soft glow ball around each freed person
_o = _n.nodes.new('ShaderNodeOutputMaterial'); _e = _n.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value = (0.85, 0.9, 1.0, 1); _e.inputs[1].default_value = 2.5
_t = _n.nodes.new('ShaderNodeBsdfTransparent'); _m = _n.nodes.new('ShaderNodeMixShader'); _lw = _n.nodes.new('ShaderNodeLayerWeight'); _lw.inputs[0].default_value = 0.5
_pw = _n.nodes.new('ShaderNodeMath'); _pw.operation = 'POWER'; _pw.inputs[1].default_value = 0.35; _n.links.new(_lw.outputs['Facing'], _pw.inputs[0])
_n.links.new(_pw.outputs[0], _m.inputs[0]); _n.links.new(_e.outputs[0], _m.inputs[1]); _n.links.new(_t.outputs[0], _m.inputs[2]); _n.links.new(_m.outputs[0], _o.inputs[0])
MATS = {0: CROWD, 1: ACT, 2: HERO, 3: BAND, 4: FREED, 5: HALO}
# ---------- outdoor set (three.js x,y,z -> blender x,-z,y): slab top z=0, x in [-72,0], y in [0,32], edge at x=0 ----------
CONC = mat('slab_top', (0.055, 0.058, 0.068), rough=0.9, fid=0); FACE = mat('slab_face', (0.03, 0.032, 0.04), rough=0.95, fid=0)  # v5e: dark cliff face like his
TRIM = mat('trim', (0.6, 0.62, 0.68), rough=0.6, fid=0); GATE = mat('gate', (0.12, 0.13, 0.16), rough=0.9, fid=0)
REDL = mat('redl', (1.0, 0.06, 0.08), emit=6, fid=0); DOORG = mat('doorglow', (0.9, 0.1, 0.12), emit=1.2, fid=0)
CITY = mat('city', (0.09, 0.095, 0.115), rough=0.9, fid=0)
def _city_windows(m):  # v5b: lit window grid on every tower (world-space, so any box size gets real floors)
    nt = m.node_tree; N = nt.nodes.new; bs = nt.nodes['Principled BSDF']
    geo = N('ShaderNodeNewGeometry'); sx = N('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sx.inputs[0])
    def op(o, a, b=None):
        n = N('ShaderNodeMath'); n.operation = o
        for k, v in ((0, a), (1, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: nt.links.new(v, n.inputs[k])
        return n.outputs[0]
    hx = op('ADD', sx.outputs['X'], sx.outputs['Y'])  # facade coordinate (fronts face -y, sides face x)
    col = op('LESS_THAN', op('FRACT', op('DIVIDE', hx, 2.2)), 0.55); flo = op('LESS_THAN', op('FRACT', op('DIVIDE', sx.outputs['Z'], 3.2)), 0.5)
    cell = N('ShaderNodeCombineXYZ'); nt.links.new(op('FLOOR', op('DIVIDE', hx, 2.2)), cell.inputs[0]); nt.links.new(op('FLOOR', op('DIVIDE', sx.outputs['Z'], 3.2)), cell.inputs[1])
    wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
    lit = op('GREATER_THAN', wn.outputs['Value'], 0.68); w = op('MULTIPLY', op('MULTIPLY', col, flo), lit)
    ramp = N('ShaderNodeMix'); ramp.data_type = 'RGBA'; nt.links.new(wn.outputs['Value'], ramp.inputs['Factor'])
    ramp.inputs['A'].default_value = (1.0, 0.72, 0.45, 1); ramp.inputs['B'].default_value = (0.75, 0.85, 1.0, 1)
    nt.links.new(ramp.outputs['Result'], bs.inputs['Emission Color']); nt.links.new(op('MULTIPLY', w, 0.3), bs.inputs['Emission Strength'])
_city_windows(CITY)
def _face_panels(m):  # v6: concrete panel seams + ledge bands on the cliff face (was one flat empty block)
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']; geo = nt.nodes.new('ShaderNodeNewGeometry')
    bt = nt.nodes.new('ShaderNodeTexBrick'); bt.offset = 0.0; bt.inputs['Scale'].default_value = 1.0; bt.inputs['Mortar Size'].default_value = 0.06
    bt.inputs['Brick Width'].default_value = 6.0; bt.inputs['Row Height'].default_value = 3.0; bt.inputs['Color1'].default_value = (0.034, 0.036, 0.045, 1); bt.inputs['Color2'].default_value = (0.026, 0.028, 0.036, 1)
    bt.inputs['Mortar'].default_value = (0.012, 0.012, 0.016, 1); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(90), 0, math.radians(90))
    nt.links.new(geo.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], bt.inputs['Vector']); nt.links.new(bt.outputs['Color'], bs.inputs['Base Color'])
WIN = mat('win', (0.9, 0.75, 0.55), emit=2.0, fid=0)
OUTD = []
OUTD.append(box((-36, 16, -0.01), (72, 32, 0.02), CONC, name='slabtop'))
OUTD.append(box((-36, 16, -120.02), (72, 31.98, 240), FACE, name='slab'))
OUTD.append(box((-36, 0.06, 0.0), (72, 0.12, 0.06), TRIM)); OUTD.append(box((-0.06, 16, 0.0), (0.12, 32, 0.06), TRIM))
for i in range(0, 72, 4): OUTD.append(box((-i - 0.5, -0.005, -1.5), (0.04, 0.01, 3.0), mat('seam%d' % i, (0.12, 0.12, 0.14), fid=0)) if False else None)
OUTD.append(box((-65, 16, 4.5), (10, 34, 9), GATE, name='gate'))
z = -1.0
while z > -31:
    y = -z; OUTD.append(box((-59.98, y + 1.2, 1.5), (0.02, 2.2, 3.0), DOORG))
    for dy in (0.05, 2.35): OUTD.append(box((-59.94, y + dy, 1.5), (0.06, 0.06, 3.0), REDL))
    OUTD.append(box((-59.94, y + 1.2, 3.0), (0.06, 2.3, 0.06), REDL)); z -= 2.6
random.seed(5)
for i in range(70):  # distant city skyline in the haze (behind the slab, across the void)
    x = random.uniform(-260, 200); y = random.uniform(380, 560); w = random.uniform(8, 22); h = random.uniform(5, 30)  # v6 (was 8-42) v5e: lower, further skyline like his
    d = random.uniform(8, 16); b = box((x, y, h / 2 - 40), (w, d, h + 80), CITY); OUTD.append(b)
    if random.random() < 0.6:  # v5b: setback tier + mast so towers read finished, not raw blocks
        h2 = random.uniform(5, 18); OUTD.append(box((x, y, h - 40 + h2 / 2), (w * 0.6, d * 0.6, h2), CITY))
        if random.random() < 0.5: OUTD.append(box((x, y, h - 40 + h2 + 4), (0.4, 0.4, 8), CITY))
    if random.random() < 0.5: OUTD.append(box((x, y - 8.5, h - 40 + 1.2), (1.0, 0.3, 1.0), REDL))
for obj in OUTD:
    if obj: obj.pass_index = 0
# sky + light
W = bpy.data.worlds.new('w'); W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sx.outputs['Z'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.05, 0.055, 0.07, 1); ramp.color_ramp.elements[1].position = 0.25; ramp.color_ramp.elements[1].color = (0.004, 0.005, 0.008, 1)
nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0; S.world = W
sun = bpy.data.lights.new('moon', 'SUN'); sun.energy = 4.0; sun.color = (0.75, 0.8, 1.0); sun.angle = math.radians(3)
so = bpy.data.objects.new('moon', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-60)); C.collection.objects.link(so)
for loc, e in (((-20, -25, 30), 5000), ((10, 30, 25), 4000)):
    L = bpy.data.lights.new('fill', 'AREA'); L.energy = e; L.size = 30; L.color = (0.6, 0.65, 0.9); o = bpy.data.objects.new('fill', L); o.location = loc
    o.rotation_euler = (Vector((-15, 10, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); C.collection.objects.link(o)
for i, x in enumerate((-30, -10)):  # red gate glow
    L = bpy.data.lights.new('gg', 'POINT'); L.energy = 1500; L.color = (1, 0.15, 0.2); o = bpy.data.objects.new('gg', L); o.location = (-58.5, 2 + i * 6, 1.6); C.collection.objects.link(o)
L = bpy.data.lights.new('void', 'AREA'); L.energy = 45000; L.size = 60; L.color = (0.75, 0.78, 0.95)  # v5: lights the cliff face + the fallers in the void
o = bpy.data.objects.new('void', L); o.location = (45, 16, -25); o.rotation_euler = (Vector((0, 16, -25)) - o.location).to_track_quat('-Z', 'Y').to_euler(); C.collection.objects.link(o)
FIGS = bpy.data.collections.new('figs')  # v5e: void light only lights the figures (light linking), not the cliff face
o.light_linking.receiver_collection = FIGS
def glow(png, thr=240, amt=0.55):  # v5: soft bloom on white heroes / freed people (hero + freed glow like the ref's high wide)
    from PIL import Image, ImageFilter
    im = Image.open(png).convert('RGB'); a = np.asarray(im).astype(np.float32); m = (a.min(2) > thr).astype(np.uint8) * 255
    w, h = im.size; q = Image.fromarray(m).resize((w // 4, h // 4), Image.BILINEAR); g = Image.blend(q.filter(ImageFilter.GaussianBlur(3)), q.filter(ImageFilter.GaussianBlur(9)), 0.5).point(lambda v: min(255, v * 1.6)).resize((w, h), Image.BILINEAR)  # v6: tight + wide bloom
    a = np.clip(a + amt * np.asarray(g, np.float32)[..., None] * (np.array([235, 240, 255]) / 255.0), 0, 255).astype(np.uint8); Image.fromarray(a).save(png)
HALL_ROOT, HALL_ARM = hall_set.build(-600.0)
ARMZ = [0.0]; HEAD = [None]
HITS = [(23.29, 0.5), (25.10, 1.0), (26.94, 0.8), (27.54, 1.0), (29.98, 0.9), (33.65, 0.9), (34.85, 0.9)]  # ref fight/rip beats (SHOTMAP): time, strength
def hitfx(png, t, meta):  # v6: punch impact = white burst at the contact + 1-frame flash + decaying camera shake + punch-in zoom
    from PIL import Image, ImageDraw
    hs = [(t - h, s) for h, s in HITS if 0 <= t - h < 0.32]
    if not hs or HEAD[0] is None: return
    dt, st = hs[0]; k = math.exp(-dt * 11) * st; im = Image.open(png).convert('RGB'); W, H = im.size
    M = np.array(meta['cam']['m']).reshape(4, 4).T; p = np.linalg.inv(M) @ np.array([*(HEAD[0] - np.array([0, 0.35, 0])), 1.0])
    th = math.tan(math.radians(meta['cam']['fov']) / 2); cx = (p[0] / -p[2] / (th * W / H) + 1) / 2 * W; cy = (1 - p[1] / -p[2] / th) / 2 * H
    ov = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(ov); R = W * (0.05 + 0.16 * (1 - math.exp(-dt * 14))); rnd = random.Random(int(t * 1000))
    for i in range(12):  # burst spikes
        a = i / 12 * 2 * math.pi + rnd.uniform(-0.15, 0.15); r0 = R * 0.35; r1 = R * rnd.uniform(0.8, 1.25)
        dr.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=255, width=max(2, int(W * 0.006)))
    dr.ellipse([cx - R * 0.55, cy - R * 0.55, cx + R * 0.55, cy + R * 0.55], outline=255, width=max(2, int(W * 0.004)))
    a = np.asarray(im, np.float32); o = np.asarray(ov, np.float32)[..., None] / 255 * min(1, 1.3 * k)
    a = a * (1 - o) + np.array([255, 246, 225]) * o
    if dt < 0.07: a = a + (255 - a) * 0.22 * st  # 1-2 frame white flash on the hit
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); z = 1.0 + 0.045 * k; sh = W * 0.014 * k
    dx = sh * rnd.uniform(-1, 1); dy = sh * rnd.uniform(-1, 1); nw, nh = W / z, H / z; x0 = (W - nw) / 2 - dx; y0 = (H - nh) / 2 - dy
    im = im.crop((int(max(0, x0)), int(max(0, y0)), int(min(W, x0 + nw)), int(min(H, y0 + nh)))).resize((W, H), Image.LANCZOS); im.save(png)
def pre(d, meta):  # the engine's machine band (unit-scale band near x=0 in the hall) drives our clamp arm; drop it (hall look has its own)
    sc = np.linalg.norm(d[:, 2:5], axis=1); mb = (d[:, 0] == 2) & (sc > 0.5)
    if mb.any(): ARMZ[0] = float(d[mb][0][2 + 13]) - 1.9  # three y of the band -> blender z
    hh = d[(d[:, 1] == 2) & (d[:, 0] == 1) & (np.linalg.norm(d[:, 2:5], axis=1) > 0.12)]; HEAD[0] = hh[0, 14:17].copy() if len(hh) else None
    d = d[~mb].copy(); cr = d[:, 1] == 0; fr = cr & (d[:, 18:21].mean(1) > 0.8)
    keep = ~cr | fr | ((d[:, 21].astype(np.int64) * 2654435761 % 1000) >= 380)  # v6: thin the crowd ~38% like his (gaps = readable)
    d = d[keep]; cr = d[:, 1] == 0; fr = cr & (d[:, 18:21].mean(1) > 0.8)
    lo = cr & ~fr; d[lo, 18:21] = d[lo, 18:21] * 1.15 + 0.02  # v5: lighter crowd so fallers read against the slab face
    d[fr, 1] = 4  # freed crowd members glow white (high wide)
    hd = d[fr & (d[:, 0] == 1) & (np.linalg.norm(d[:, 2:5], axis=1) > 0.12)].copy()  # their heads -> halo balls
    if False and len(hd):  # v6: halo balls read as white balls (ink outlined); bloom in post does the glow
        hd[:, 1] = 5; hd[:, 2:5] *= 4.5; hd[:, 6:9] *= 4.5; hd[:, 10:13] *= 4.5; hd[:, 15] -= 0.6; d = np.concatenate([d, hd])
    return d
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 600
cam = bpy.data.objects.new('cam', cd); C.collection.objects.link(cam); S.camera = cam
S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '32'
objs = None
_hf = bpy.data.lights.new('hallfill', 'AREA'); _hf.energy = 900; _hf.size = 6; _hf.color = (0.8, 0.84, 1.0)
HFILL = bpy.data.objects.new('hallfill', _hf); HFILL.parent = cam; HFILL.location = (0, 1.5, 1.0); C.collection.objects.link(HFILL)
for f in range(F0, F1 + 1):
    nm = os.path.join(MOT, 'f%05d' % f); objs, meta = bl_import.load(nm + '.bin', nm + '.json', MATS, cam, objs, thick=1.4, pre=pre); HALL_ARM.location.z = ARMZ[0]
    for ob in objs.values():
        if ob.name not in FIGS.objects: FIGS.objects.link(ob)
    hall = meta.get('shot') == 1
    HFILL.hide_render = not hall  # v5b: soft camera-side fill in the hall so the queued people read (not black)
    exr = os.path.join(OUT, 'tmp_%05d.exr' % f); S.render.filepath = exr; bpy.ops.render.render(write_still=True)
    im = bpy.data.images['Render Result']; st = S.render.image_settings; st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'
    png = exr.replace('.exr', '.png'); im.save_render(png, scene=S); st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'
    subprocess.run([sys.executable, os.path.join(KIT, 'ink.py'), exr, png, os.path.join(OUT, 'f%05d.png' % f), '9' if hall else '25', '--fid', '--ink', '3' if RS == 1 else '5', '--inkz', '9', '--inkc', '22,24,32'] + (['--hz', '14', '--haze', '10,11,17,0.55'] if hall else ['--hz', '300', '--haze', '24,28,35,0.8']) + [ '--size', '%dx%d' % (540 * RS // 2 * 2 if RS == 1 else 1080, 960 if RS == 1 else 1920)], check=True)
    glow(os.path.join(OUT, 'f%05d.png' % f)); os.remove(exr); os.remove(png)
