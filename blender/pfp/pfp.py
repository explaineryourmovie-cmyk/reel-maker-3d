"""Needs tools/warcast.py (branch claude/project-thread-yokred) and bpy, OpenEXR, scipy. Profile picture: our stickman chest up, light behind him. python3 pfp.py orange|red|king OUT.png [size] [rs] [spp]"""
import os, sys, math
os.environ['INK_OVER'] = '1'
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../tools'); sys.path.insert(0, K)
from warcast import *
from stick_stage import *
import numpy as np, bpy
from PIL import Image, ImageFilter
LOOK = dict(  # glow rgb 0-1, edge light, shirt colour
    orange=dict(g=(1., .40, .06), edge=(1., .36, .06), cloth=(.040, .030, .030), wound=False),
    red=dict(g=(.92, .03, .03), edge=(1., .05, .03), cloth=(.022, .018, .020), wound=True),
    king=dict(g=(.42, .13, 1.), edge=(.50, .22, 1.), cloth=(.030, .022, .060), wound=True))
def backdrop(path, g):
    n = 1400; y, x = np.mgrid[0:n, 0:n] / n; r = np.hypot((x - .5) / .95, (y - .56)); g = np.array(g)
    k = np.exp(-(r / .27) ** 2)[..., None]; h = np.exp(-(r / .36) ** 2)[..., None]; rn = np.random.default_rng(3)
    a = g * (.045 + .62 * h) + (g * .42 + np.array((1., .80, .55)) * (.30 if g[1] > .3 else .10)) * k
    m = sum(np.asarray(Image.fromarray((rn.random((q, q)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), float) * w for q, w in ((5, .5), (13, .3), (34, .2))) / 255 - .5
    Image.fromarray((np.clip(a * (1 + .38 * m[..., None]), 0, 1) * 255).astype(np.uint8)).save(path)
def torso(m, c, seed=2):
    """shoulders and chest as one shirt: wide, sloping, real folds that run from the armpits and the collar"""
    N, M = 260, 200; prof = np.array([(-.42, .262, .150), (-.25, .268, .155), (-.12, .284, .158), (-.05, .290, .152), (.0, .282, .142), (.035, .252, .128), (.060, .205, .112), (.080, .150, .098), (.096, .102, .088), (.106, .078, .080)])
    t = np.linspace(0, 1, len(prof)); from scipy.interpolate import PchipInterpolator as Pc; P_ = Pc(t, prof)(np.linspace(0, 1, M)); a = np.arange(N) * 2 * PI / N
    z = P_[:, 0:1]; e = 2 / 2.5; cx = np.sign(np.cos(a)) * abs(np.cos(a)) ** e; cy = np.sign(np.sin(a)) * abs(np.sin(a)) ** e; X = P_[:, 1:2] * cx; Y = P_[:, 2:3] * cy; Z = np.repeat(z, N, 1)
    f = 0
    for sx in (-1, 1):   # folds fan out of each armpit across the chest
        dx, dz = X * -sx + .205, Z + .13; r = np.hypot(dx, dz); th = np.arctan2(dz, dx); f = f + np.sin(th * 5 + 1.3 * sx + 9 * r + 1.5 * np.sin(Z * 21 + sx)) * np.exp(-((r - .135) / .05) ** 2) * .0125
    f = f + .009 * np.sin(Z * 62 + 2.4 * np.sin(X * 13)) * np.clip((-.17 - Z) / .1, 0, 1) + .004 * np.sin(np.arctan2(X, .05 + .11 - Z) * 9) * np.exp(-((Z - .03) / .05) ** 2)
    Y = Y * (1 + f / .15); Z = Z + .004 * np.sin(X * 20 + 1) ; v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(M - 1) for i in range(N)]
    me = bpy.data.meshes.new('torso'); me.from_pydata(v.tolist(), [], F); me.materials.append(m); me.shade_smooth(); o = obj(me, c, idx=fid()); o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v.astype(np.float32).ravel()); return o
def logo(tor, m1, m2, c, x0=.112, z0=-.128, s=.046):
    """the fork arrow, lying on the cloth"""
    dg = bpy.context.evaluated_depsgraph_get()
    def strip(P, w, head, m):
        P = [np.array(p, float) for p in P]; L, R = [], []
        for i, p in enumerate(P): d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); q = np.array((-d[1], d[0])) * w; L.append(p + q); R.append(p - q)
        v = [q for lr_ in zip(L, R) for q in lr_]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]
        if head: n = len(v); q = np.array((-d[1], d[0])); v += [P[-1] + q * w * 2.7 - d * w * .8, P[-1] - q * w * 2.7 - d * w * .8, P[-1] + d * w * 3.6]; f.append((n, n + 1, n + 2))
        w3 = []
        for u in v: h, p, nn, _ = tor.ray_cast(V((x0 + u[0] * s, -1, z0 + u[1] * s)), V((0, 1, 0))); w3.append(tuple(p + V((0, -.007 - .0012 * (m is m2), 0))))
        me = bpy.data.meshes.new('logo'); me.from_pydata(w3, [], f); me.materials.append(m); obj(me, c, idx=999).visible_shadow = False
    bz = lambda s_: [((1 - t) ** 2 * 0 + 2 * (1 - t) * t * .08 * s_ + t * t * .72 * s_, (1 - t) ** 2 * 0 + 2 * (1 - t) * t * .48 + t * t * .82) for t in np.linspace(0, 1, 16)]
    strip([(0, -1. + .1 * i) for i in range(11)], .13, False, m1); strip(bz(-1), .13, True, m1); strip(bz(1), .13, True, m2)
PI = math.pi
def build(kind, out, W=1080, rs=2, spp=32):
    Q = LOOK[kind]; cam = setup(W, W, rs, spp); c = coll('p'); BG = '/tmp/o/bg_%s.png' % kind; backdrop(BG, Q['g']); world((.10, .11, .16), .25)
    m = bpy.data.materials.new('bg'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); i, e, o = (T.nodes.new(q) for q in ('ShaderNodeTexImage', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial')); i.image = bpy.data.images.load(BG); T.links.new(i.outputs[0], e.inputs[0]); T.links.new(e.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new('bg'); S_ = 1.02; me.from_pydata([(-S_, 1.6, -S_), (S_, 1.6, -S_), (S_, 1.6, S_), (-S_, 1.6, S_)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', p) for k, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); bg = obj(me, c, idx=999); bg.visible_diffuse = bg.visible_glossy = bg.visible_shadow = False
    skin = battered('hd', (.84, .82, .79), 'skin', True, (.155,) * 3, dirt=.05 if kind == 'orange' else .22, blood=0); nk = battered('nk', (.80, .78, .75), 'skin', dirt=.1, blood=0)
    if Q['wound']: headwound(skin, -PI / 2 + .55, .52, [(-.05, -.35, .034), (.16, .05, .024)], .10)
    shirt = cloth('shirt', tuple(.6 * q for q in Q['cloth'])); shirt.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .08
    sun = (0, 1, .25); [sunrim(a, sun, k, Q['edge'], w, right=0) for a, k, w in ((skin, 8., .55), (nk, 4., .5), (shirt, 3.2, .42))]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1); h = bpy.context.object; h.data.materials.append(skin); h.data.shade_smooth(); HZ = .282; h.location = (0, -.012, HZ); h.scale = (.155,) * 3; h.pass_index = fid(); h.rotation_euler = (.10, 0, 0)
    n = Limb(2, nk, c, h.pass_index); n.put([(0, 0, .04), (0, 0, .22)], .056); limbrest(n)
    t = torso(shirt, c); bpy.context.view_layer.update()
    if 1: col = Limb(33, shirt, c, t.pass_index + 50); col.put([(.083 * math.cos(a), .088 * math.sin(a) - .006,   .106 - .018 * max(0, -math.sin(a))) for a in np.linspace(0, 2 * PI, 33)], .0130); limbrest(col)
    sh = [Limb(3, shirt, c, fid()) for _ in range(2)]
    for L, s in zip(sh, (-1, 1)): L.put([(s * .235, .0, -.068), (s * .300, .01, -.20), (s * .325, .0, -.50)], .078); limbrest(L, 3 * s)
    if kind == 'king':
        fm = battered('fur', (.36, .30, .235), 'fur', dirt=.2, blood=0); sunrim(fm, sun, 3., Q['edge'], .42, right=0); fur = Fur(c, fm, n=3600, seed=5, r=.050, l=.062); fur.o.pass_index = fur.core.o.pass_index = 999; fur.put([(-.250 * math.sin(a) * 1., -.118 * math.cos(a) - .01, .040 - .055 * math.cos(a) ** 3 * (math.cos(a) > 0) + .03 * (1 - abs(math.sin(a)))) for a in np.linspace(-2.6, 2.6, 15)])
        gold = battered('gold', (.95, .60, .12), 'steel', True, dirt=.0, blood=0); sunrim(gold, sun, 3., Q['edge'], .4, right=0); ruby = mat('ruby', (.55, .01, .02), .5, .1); cr = obj(crownmesh(gold, 7, .150, .085, .085, jewel=ruby), c, (0, -.004, HZ + .070), idx=fid()); cr.rotation_euler = (0, .09, -PI / 2)
    if 1:
        w = mat('lw', (.80, .78, .76), .25); p = mat('lp', Q['g'], .9, ecol=Q['g']); logo(t, w, p, c, **(dict(z0=-.165, x0=.120, s=.040) if kind == 'king' else {}))
    light('AREA', (-1.15, -1.0, .95), (0, 0, .18), 40, (1., .94, .88), .35, c); light('AREA', (1.1, -.9, .1), (0, 0, .1), 4., Q['edge'], .6, c)
    for s in (-1, 1): light('AREA', (s * .9, .75, .55), (0, 0, .12), 26, Q['edge'], .5, c)
    UP_ = 3.; [setattr(q, 'location', q.location + V((0, 0, UP_))) for q in bpy.data.objects if q is not cam]; kz, fv = (.150, 18.8) if kind == 'king' else (.135, 16.4); look(cam, (0, -2.6, UP_ + kz - .04), (0, 0, UP_ + kz), fv); os.environ['ZFULL'] = '1'; shoot(out, ink=13 if rs > 1 else 5, inkz=9)
    z = np.load(out + '.zf.npy'); [os.remove(out + q) for q in ('.z.npy', '.zf.npy')]; im = Image.open(out).convert('RGB'); a = np.asarray(im, np.float32); R = im.size[0]
    bm = Image.fromarray(((z > 3.5) * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS); B = np.asarray(Image.composite(im, Image.new('RGB', im.size), bm).filter(ImageFilter.GaussianBlur(R * .028)), np.float32); a = 255 - (255 - a) * (255 - B * .34) / 255   # the light spills round his edges
    b2 = np.asarray(Image.fromarray(np.clip((a - 190) * 2, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(R * .012)), np.float32); a = 255 - (255 - a) * (255 - b2 * .25) / 255
    y, x = np.mgrid[0:R, 0:R] / R - .5; v = np.clip(1.06 - 1.0 * np.maximum(0, np.hypot(x, y) - .30) ** 1.2 * 2.2, .25, 1); a = a * v[..., None]; a += np.random.default_rng(1).normal(0, 2.2, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W, W), Image.LANCZOS).save(out); print('OK', out)
if __name__ == '__main__': A = sys.argv; build(A[1], A[2], *(int(q) for q in A[3:]))
