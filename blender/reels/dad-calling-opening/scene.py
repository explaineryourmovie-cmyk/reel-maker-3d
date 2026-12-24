"""DAD CALLING, opening, round 2 (275 frames, 9.17 s, cuts on the beat): THAT'S MY GIRL -> she sings, seen from his place and from hers -> the kiss, big and live -> he runs -> guard -> "NO." -> the boot -> thrown out, cut to ../dad-calling.
moves.py = who is where on which beat. hallkit.py = the hall and its people. sign.npz = the sheet physics (bake_sign.py). feed/p*.jpg = the live picture on the phones (feed.py).
python3 scene.py --beats=0,4,8,10,14,17 --rs 1 --spp 6 --out DIR      single pictures by beat"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.environ.get('KIT') or os.path.join(HERE, '../../tools')]
import numpy as np
from hallkit import *
from moves import *
from feed import put_act, pair, FN
from hitfx import dust, drops
from fogfx import Mist, source, capsules
O = V((0, 0, 0)); X_SIGN = np.load(os.path.join(HERE, 'sign.npz'))['X']
bsdf = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs
def turn(o, q): o.rotation_euler = (V(q) - o.location).to_track_quat('-Z', 'Y').to_euler()
class Beam:
    """a moving head that really turns: body, lens, the light it throws and the beam you see in the haze"""
    def __init__(s, c, b, p, col, ang, name, vis=.2, r=.12): m = metal('fixt', (.03, .032, .04), .35, .1); s.p, s.r, s.w = V(p), r, ang; b.box(s.p + V((0, 0, .27)), (.24, .2, .1), m); [b.box(s.p + V((k * r * 1.25, 0, .12)), (.03, .08, .3), m) for k in (-1, 1)]; s.b = new(tube(), m, c, 28); s.l = new(tube(), gloss('lens' + name, col, .3, 12), c, 999); s.l.visible_shadow = False; s.L = light('SPOT', p, (0, 0, 0), 0, col, .05, c, ang, .5); s.c = cone(c, (0, 0, 0), (0, 0, 1), .09, 1, col, vis, 'beam' + name); s.st = MATS['beam' + name].node_tree.nodes['st'].inputs[1]; s.k = vis * 2; s.e = bsdf('lens' + name)['Emission Strength']
    def aim(s, tgt, e, k=1.0):
        tgt = V(tgt); d = tgt - s.p; ln = d.length; d.normalize(); stickfig.along(s.b, s.p - d * s.r * 1.3, s.p + d * s.r, s.r); q = s.p + d * s.r * 1.06; stickfig.along(s.l, q - d * .01, q, s.r * .82); s.L.location = q + d * .03; turn(s.L, tgt); s.L.data.energy = e; s.now = (tuple(q), tuple(tgt), k); w = math.tan(s.w * D / 2) * ln * .72
        s.c.matrix_world = Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w, w, ln * .94, 1)); s.st.default_value = s.k * k * .35; s.e.default_value = 1 + 12 * min(1, k)
# ---------- the living audience ----------
MODES = ['up', 'phone', 'fist', 'up', 'heart', 'phone', 'up']
class Person:
    def __init__(s, c, x, y, i, r, pm):
        COL = [(.05, .09, .17), (.10, .06, .15), (.05, .13, .13), (.16, .16, .19), (.07, .07, .09), (.17, .13, .07), (.06, .11, .08), (.13, .07, .10)]; k = i % 7; s.sc = r.uniform(.93, 1.07); s.x, s.y, s.i = x, y, i; s.m = MODES[(i * 3 + int(abs(x) * 10)) % 7]; s.sd = 1 if x > -.10 else -1; s.ph = r.uniform(-.20, .20); s.half = i % 4 == 1; s.a = r.uniform(.7, 1.15); s.w = [r.uniform(-.06, .06) for _ in range(4)]; s.late = r.uniform(0, .35); s.oh = i % 3 == 0; s.film = i % 2 == 0 or s.m == 'phone'
        s.f = Fig('p%d' % i, c, sc=s.sc, body=(.84, .82, .81), far=(.5, .5, .55), tee=mul(COL[(i * 5 + 1) % 8], 1.5), shorts=COL[(i * 3) % 8], pants=True, shoes=(.12, .12, .14), hair=[(.10, .05, .03), (.03, .025, .03), (.34, .2, .08)][i % 3] if k in (1, 4, 6) else None, cap=mul(COL[(i + 3) % 8], 1.6) if k == 2 else None, emit=.0)
        s.p = None
        if s.film: j = fid(); s.p = group(c, lambda: (setattr(rbox((0, 0, 0), (.092, .014, .185), gloss('phb', (.02, .02, .03), .2), c, r=.008), 'pass_index', j), card(c, (0, -.0085, 0), .082, .168, pm, idx=j)), (0, 0, 0))
    def pose(s, r):
        sc, sd = s.sc, s.sd; u = s.x + .10; op = 5.95 + .36 * max(0, s.y) if s.y > .3 else 10.8 + s.late; shv = K(r, (op, 0.), (op + .45, 1., 'b')); L_ = .87 if s.y > .3 else .84; ux = sd * (L_ + abs(u) * max(0, 1 - L_ / 3.0)) if abs(u) < 3 else u; x = -.10 + mix(u, ux, shv); shove = K(r, (op, 0.), (op + .2, 1.), (op + .8, 0.)) * max(0, 1 - abs(u) / 1.2)
        q = r + s.ph; h0 = .075 * s.a; h1 = .21 * s.a; h = K(r, (3.95, h0), (4.05, h1), (6.3, h1), (7.6 + s.late, .0)) * (1 - shove); h += K(r, (12.6, 0.), (14.5, .05)) * s.a; jz, fz, air_ = jump((q / 2 if s.half and r < 3.9 else q) + 9, max(h, .001)) if h > .004 else (0., 0., 0.)
        look_ = K(r, (6.2 + s.late, 0.), (7.4 + s.late, .55), (11.2, .55), (12.2 + s.late, 1.)); yb = 90 - sd * (-8 - 8 * abs(s.w[0]) * 10); yw = (90 + sd * (9 + abs(s.w[0]) * 90 + 46 * look_)) * D_; f, rt_ = front(yw), right(yw); ns = 1 if math.cos(yw) >= 0 else -1
        z = .835 * sc + jz * 1.0 - .02 * abs(math.sin(math.pi * q)) * (h < .02); hip = V((x, s.y, z)); foot = lambda k: hip * 1 + rt_ * k * ns * .08 * sc + V((0, 0, fz - z)) - f * .08 * air_
        up_ = .52 + .05 * math.sin(2 * math.pi * q + .6) + .03 * air_; W = s.w; m = s.m; sway = .05 * math.sin(math.pi * q)
        H1 = {'phone': ((.12, .22, .47 + .02 * math.sin(q)), (-.12, .22, .40)), 'fist': ((.17 + W[1], .12, .57 + .10 * math.sin(2 * math.pi * q)), (-.25, .2, -.2)), 'heart': ((.05, .1, .56 + .02 * math.sin(2 * math.pi * q)), (-.05, .1, .56 + .02 * math.sin(2 * math.pi * q))), 'up': ((.25 + W[1] + sway, .1 + W[2], up_), (-.25 + W[3] + sway, .12, up_ + .01))}[m]
        H2 = ((.24 + W[1], .08, .56 + .06 * math.sin(2 * math.pi * q)), (-.24 + W[3], .10, .57 + .06 * math.sin(2 * math.pi * q))) if m != 'phone' else H1
        H3 = ((.11, .27, .22), (-.10, .27, .17)) if s.film else ((.06, .15, -.03), (-.06, .16, -.08)); H4 = ((.15, .06, .30), (-.15, .06, .30)) if s.oh and not s.film else H3   # they film it; some put their hands on their head at NO
        a, b_ = K(r, (3.9, 0.), (4.15, 1.)), K(r, (6.4 + s.late, 0.), (7.6 + s.late, 1.)); no = K(r, (10.05 + s.late, 0.), (10.4 + s.late, 1.), (13, 1.), (14, .0)); Q = mix(mix(mix(H1, H2, a), H3, b_), H4, no); sh = V((x, s.y, z + .485 * sc)); hnd = lambda t, k: sh + rt_ * t[0] * k * ns * sc * (1 if k > 0 else -1) * (1 if k > 0 else 1) + f * t[1] * sc + V((0, 0, t[2] * sc))
        nh = sh + rt_ * ns * Q[0][0] * sc + f * Q[0][1] * sc + V((0, 0, Q[0][2] * sc)); fh = sh + rt_ * ns * Q[1][0] * sc + f * Q[1][1] * sc + V((0, 0, Q[1][2] * sc))
        lp = legs3(hip, dict(n=foot(1), f=foot(-1)), yw, sc, dict(n=-22 * air_, f=-22 * air_)); J = s.f.pose(P(lean=2 + 60 * W[0] + 3 * math.sin(math.pi * q) * (r < 7) - 12 * shove, nk=-7 + 40 * W[2] + 5 * math.sin(2 * math.pi * q) * (r < 6.5) + 10 * b_, **lp), (x + O.x, s.y + O.y), yw, rz=z + O.z, nh=tuple(nh + O), fh=tuple(fh + O))
        if s.p: n = V(J['nh']); s.p(n + f * .02 + V((0, 0, .085)), (0, 0, yw - math.pi / 2))
# ---------- confetti: four cannons on the stage edge, one mesh ----------
class Confetti:
    def __init__(s, c, n=680, r0=4.0):
        g = np.random.default_rng(4); s.n, s.r0 = n, r0; k = np.arange(n) % 4; s.p = np.stack([np.array([-2.7, -1.35, 1.35, 2.7])[k], np.full(n, YS - .3), np.full(n, STAGE + .2)], 1); s.v = np.stack([-s.p[:, 0] * .35 + g.normal(0, 1.9, n), g.uniform(-7.5, 1.5, n), g.uniform(7, 15.5, n)], 1); s.vt = g.uniform(.65, 1.15, n); m = 190; to = np.stack([g.uniform(-.85, .85, m), g.uniform(1.0, 3.75, m)], 1); s.v[:m, :2] = (to - s.p[:m, :2]) * 2.6; s.v[:m, 2] = g.uniform(3, 6.5, m); s.vt[:m] = g.uniform(1.5, 2.3, m); s.ph = g.uniform(0, 6.28, n); s.w = g.uniform(-9, 9, (n, 2)); z = .085 * g.uniform(.6, 1.15, n); q = np.array([(-.5, -.3), (.5, -.3), (.5, .3), (-.5, .3)]); s.q = q[None] * z[:, None, None]
        me = bpy.data.meshes.new('conf'); me.from_pydata([(0, 0, 0)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); [me.materials.append(gloss('cf%d' % i, q_, .4, .14)) for i, q_ in enumerate([(.85, .06, .08), (.95, .8, .5), (.9, .88, .86)])]; me.polygons.foreach_set('material_index', [i % 3 for i in range(n)]); s.o = bpy.data.objects.new('conf', me); s.o.pass_index = 999; c.objects.link(s.o)
    def put(s, r, cam=None, to=None):
        t = (r - s.r0) * BEAT; s.o.hide_render = t < 0
        if t < 0: return
        k = 2.6; e = (1 - math.exp(-k * t)) / k; P_ = s.p + s.v * e; P_[:, 2] -= s.vt * (t - e); P_[:, 0] += .10 * np.sin(2.6 * t + s.ph) * min(1, t); P_[:, 1] += .08 * np.sin(2.1 * t + s.ph * 2) * min(1, t); fl = P_[:, 2] < .012; stg = (P_[:, 1] > YS) & (P_[:, 2] < STAGE + .012); lie = .021 + .006 * (np.arange(s.n) * .618 % 1); P_[fl, 2] = lie[fl]; P_[stg, 2] = STAGE + lie[stg]; dn = fl | stg
        tw = np.zeros(s.n)   # paper on the floor jumps when the sign lands and when the boot comes down on it
        for r1, c1, v1 in ((10.05, (.08, 3.07), 1.5), (STOMP, (.0, 2.95), 1.9)):
            u1 = (r - r1) * BEAT
            if u1 <= 0: continue
            d1 = P_[:, :2] - np.array(c1); l1 = np.linalg.norm(d1, axis=1) + 1e-6; v = v1 * np.exp(-(np.maximum(l1 - .45, 0) / .55) ** 2) * (.55 + .45 * np.sin(s.ph * 3) ** 2) * fl; z1 = np.maximum(v * u1 - 3.6 * u1 * u1, 0); up = z1 > 0; P_[:, :2] += d1 / l1[:, None] * (v * .3 * (1 - math.exp(-5 * u1)))[:, None]; P_[:, 2] += z1; tw += np.where(up, s.w[:, 0] * u1 * 1.4, 0)
        a = np.where(dn, tw, s.ph + s.w[:, 0] * t); b_ = np.where(dn, s.ph, s.ph + s.w[:, 1] * t * .5); u = np.stack([np.cos(b_), np.sin(b_), b_ * 0], 1); w = np.stack([-np.sin(b_) * np.cos(a), np.cos(b_) * np.cos(a), np.sin(a)], 1); z_ = np.ones((s.n, 1, 1)) if cam is None else np.clip((np.linalg.norm(P_ - np.array(cam), axis=1) - 1.7) / .7, 0, 1)[:, None, None]
        if cam is not None: a_ = np.array(cam); d_ = np.array(to) - a_; q_ = np.clip(((P_ - a_) @ d_) / (d_ @ d_), 0, 1); z_ = z_ * np.clip((np.linalg.norm(P_ - a_ - q_[:, None] * d_, axis=1) - .20) / .12, 0, 1)[:, None, None]   # and nothing between the lens and the face it looks at
        X = P_[:, None] + (u[:, None] * s.q[..., :1] + w[:, None] * s.q[..., 1:]) * z_; s.o.data.vertices.foreach_set('co', (X + np.array(O)).astype(np.float32).ravel()); s.o.data.update()
class Sheet:
    """the sign: painted on both sides, so it also reads from the stage, real thickness, shape from sign.npz. After the boot (beat 12) it carries the print of the sole"""
    def __init__(s, c):
        ny, nx = X_SIGN.shape[1:3]; me = bpy.data.meshes.new('sign'); me.from_pydata([(0, 0, 0)] * (nx * ny), [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % nx) / (nx - 1), (l.vertex_index // nx) / (ny - 1))) for l in me.loops]; me.shade_smooth(); me.materials.append(pic_sign()); pic_sign(); s_im = bpy.data.images['signp']; W_, H_ = s_im.size; q_ = np.empty(W_ * H_ * 4, np.float32); s_im.pixels.foreach_get(q_); from PIL import Image as I_; me.materials.append(picture('signb', I_.fromarray((q_.reshape(H_, W_, 4)[::-1, ::-1, :3] * 255).astype(np.uint8)), .85, .0)); me.materials.append(s.mud()); s.o = bpy.data.objects.new('sign', me); s.o.pass_index = fid(); m = s.o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .012; m.offset = -1; m.material_offset = 1; m.material_offset_rim = 1; m2 = s.o.modifiers.new('s', 'SUBSURF'); m2.levels = m2.render_levels = 1; c.objects.link(s.o); s.n = (nx - 1) * (ny - 1); s.was = None
    def mud(s):
        from PIL import Image, ImageDraw, ImageFilter
        I = bpy.data.images['signp']; W, H = I.size; a = np.empty(W * H * 4, np.float32); I.pixels.foreach_get(a); im = Image.fromarray((a.reshape(H, W, 4)[::-1, :, :3] * 255).astype(np.uint8)); L = Image.new('L', (W, H)); d = ImageDraw.Draw(L)
        def sole(x, y, an, z):
            q = Image.new('L', (int(190 * z), int(460 * z))); e = ImageDraw.Draw(q); w, h = q.size; e.rounded_rectangle((0, 0, w, h * .62), int(w * .48), fill=235); e.rounded_rectangle((w * .08, h * .68, w * .92, h), int(w * .36), fill=235); [e.line((0, h * i / 15, w, h * i / 15 + w * .16), fill=70, width=int(11 * z)) for i in range(-1, 15)]; q = q.rotate(an, expand=True); L.paste(255, (int(x - q.width / 2), int(y - q.height / 2)), q)
        sole(610, 560, 24, 1.35); sole(1080, 330, 31, 1.2); g = np.random.default_rng(1); n = np.asarray(Image.fromarray((g.random((60, 90)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; k = np.asarray(L.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 * (.45 + .6 * n); k = np.clip(k, 0, .93)[..., None]; b_ = np.asarray(im, np.float32) * (1 - k) + np.array((38, 30, 27)) * k; return picture('signmud', Image.fromarray(b_.astype(np.uint8)), .85, .0)
    def put(s, r):
        x = max(0, min(N0, tr0(r) * 30)); i = min(int(x), N0 - 1); w = x - i; X = X_SIGN[i] * (1 - w) + X_SIGN[i + 1] * w; s.o.data.vertices.foreach_set('co', (X + np.array(O)).astype(np.float32).ravel()); m = 2 if r > STOMP else 0
        if m != s.was: s.o.data.polygons.foreach_set('material_index', [m] * s.n); s.was = m
        s.o.data.update()
STOMP = 12.5
def rear(c):
    """back wall of the hall with the door they throw him out of, and the crowd barrier"""
    blk = MATS['hallw']; ir = MATS['iron']; b = Batch(c, 29); y = -5.2 + .06; w = .49
    [b.box((s * (w + 2.5), y, 5), (5.0, .12, 12), blk, r=.01) for s in (-1, 1)]; b.box((0, y, 1.96 + 4.0), (2 * w + .02, .12, 8), blk, r=.01); [b.box((s * (w + .05), y + .07, 1.0), (.1, .06, 2.06), ir) for s in (-1, 1)]; b.box((0, y + .07, 2.02), (2 * w + .2, .06, .1), ir)
    yb = 2.75; H_ = .98
    def rail(x0, x1, q=0.): [b.tube((x0, yb, z), (x1, yb, z), .026, ir, 10) for z in (H_, .16)]; n = int((x1 - x0) / .13); [b.tube((x0 + (i + .5) * (x1 - x0) / n, yb, .16), (x0 + (i + .5) * (x1 - x0) / n, yb, H_), .009, ir, 6) for i in range(n)]; [b.tube((x, yb, 0), (x, yb, H_ + .04), .032, ir, 10) for x in (x0, x1)]; [b.tube((x, yb - .28, .02), (x, yb + .28, .02), .022, ir, 8) for x in (x0, x1)]
    rail(-3.2, -.74); rail(.62, 3.2); b.done()
    def gt(): g = Batch(c, 31); [g.tube((-1.28, 0, z), (0, 0, z), .024, ir, 10) for z in (H_, .16)]; [g.tube((-1.28 * (i + .5) / 10, 0, .16), (-1.28 * (i + .5) / 10, 0, H_), .009, ir, 6) for i in range(10)]; g.tube((-1.28, 0, .1), (-1.28, 0, H_ + .02), .028, ir, 10); g.box((-1.16, -.02, .80), (.16, .05, .1), ir); g.done()
    return group(c, gt, (0, 0, 0))
def hall_leaf(c):
    def lf(): b = Batch(c, 32); b.box((.49, 0, .98), (.975, .05, 1.95), paint('inside', (.13, .03, .035), (.07, .02, .03), age=.5), r=.004); b.done()
    return group(c, lf, (0, 0, 0))
def corridor(c):
    """behind the hall's back door: red strip lamps on black walls, worn red floor. It ends behind the lens, the next scene starts outside"""
    b = Batch(c, 33); w = paint('corr', (.10, .035, .04), (.06, .03, .035), age=.6); ir = MATS['iron']; y0, y1 = -5.27, -11.0; ym, ln = (y0 + y1) / 2, y0 - y1
    [b.box((s * .92, ym, 1.1), (.12, ln, 2.2), w, r=.004) for s in (-1, 1)]; b.box((0, ym, 2.24), (1.96, ln, .1), w); [b.box((s * .85, ym, .06), (.02, ln, .12), ir) for s in (-1, 1)]; [b.tube((s * .80, y0, 2.02 - .07 * k), (s * .80, y1, 2.02 - .07 * k), .018, ir, 8) for s, k in ((1, 0), (1, 1), (-1, 0))]
    [b.box((s * .855, y, 1.1), (.012, .05, 2.1), ir) for s in (-1, 1) for y in (-6.6, -8.0, -9.4)]; b.done(); rbox((0, ym - .02, -.05), (1.9, ln + .1, .1), gloss('corfl', (.10, .02, .025), .25, bumps=.05), c, idx=34, r=0)
    l = Batch(c, 999); m = gloss('strip', (1, .16, .12), .3, 7); [l.box((s * .848, y, 1.62), (.012, .82, .035), m) for s in (-1, 1) for y in (-5.95, -7.3, -8.7)]; l.done(); g = Batch(c, 35); g.box((0, -6.55, 2.17), (.3, .3, .04), ir); [g.tube((x, -6.55 + y, 2.15), (x, -6.55 + y, 2.03), .007, ir, 6) for x in (-.09, .09) for y in (-.09, .09)]; g.done(); q = Batch(c, 999); q.blob((0, -6.55, 2.10), .05, gloss('lampb', (1, .82, .62), .3, 14), 14); q.done()
def heart(c, b, x, y, z, w):
    """a heart of real bulbs behind them. Dark while she sings alone, on at the kiss: the whole hall celebrates it"""
    ir = MATS['iron']; pt = lambda a: (x + w * .0625 * 16 * math.sin(a) ** 3, z + w * .0625 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))); q = [pt(2 * math.pi * i / 160) for i in range(161)]; L = [0]
    for a, d in zip(q, q[1:]): L.append(L[-1] + math.hypot(d[0] - a[0], d[1] - a[1]))
    b.path([V((a, y + .05, d)) for a, d in q], .035, ir, 8); l = Batch(c, 999); m = [gloss('bulb%d' % j, (1, .22, .16), .3, .2) for j in range(2)] + [gloss('bulbx', (.20, .05, .04), .3, 0)]; n = 34; k = 0
    for i in range(n):
        while L[k + 1] < L[-1] * i / n: k += 1
        l.blob((q[k][0], y - .02, q[k][1]), .062, m[2 if i in (9, 26) else i % 2], 12)   # two are broken, like on every real sign
    l.done(); [b.tube((x + s_ * w * .6, y + .05, z + w * .72), (x + s_ * w * .6, y + .05, 8.4), .012, ir, 6) for s_ in (-1, 1)]
def led(ph=0.0):
    """the screen behind the band shows light, never them: they stand on the stage, a picture of them made it look like a cinema"""
    from PIL import Image
    W, H = 1120, 750; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x - W * .62) / H; y = (y - H * 1.15) / H; a = np.arctan2(x, -y); d = np.hypot(x, y); q = (.5 + .5 * np.cos(a * 22 + ph)) ** 2 * np.clip(1.5 - d, 0, 1) + .25 * np.clip(1.1 - d, 0, 1); c = q[..., None] * np.array((1, .20, .10), np.float32) + (q[..., None] ** 3) * np.array((.1, .5, .2), np.float32) + np.array((.10, .015, .05), np.float32)
    dot = ((np.arange(W) % 7 < 5)[None] & (np.arange(H) % 7 < 5)[:, None]) * .75 + .25; c *= dot[..., None]; return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
def water(name, clear=.8, lift=.05):
    """clear water: you see the skin through it, bent, plus a sharp glint of the lamps. clear = how much shows through; a little pale blue stays so it still reads on a phone"""
    m = mat(name, (.78, .90, 1), lift); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    for k, v in {'Roughness': .02, 'IOR': 1.36, 'Transmission Weight': clear, 'Specular IOR Level': .6, 'Coat Weight': 1., 'Coat Roughness': .03}.items(): b.inputs[k].default_value = v
    return m
class Tear:
    """tears that well up on his face, run down over it and fall from the chin. b = beats of the song when each one starts"""
    def __init__(s, c, b=((11.9, -.052), (12.55, .060), (13.35, -.052), (14.0, .060))):
        m = water('tear', .76, .04); m2 = water('wet', .55, .06); s.g = [new(ball(), mat('glint', (1, 1, 1), 2.2), c, 999) for _ in b]; s.b = b; s.o = [new(lathe('teardrop', [(-1, .001), (-.95, .33), (-.8, .62), (-.55, .87), (-.25, 1.), (.05, .97), (.4, .76), (.8, .46), (1.25, .2), (1.6, .001)]), m, c, 999) for _ in b]; s.L = [Limb(6, m2, c, 999) for _ in b]; s.ob = [setattr(o, 'visible_shadow', False) for o in s.o + s.g] and [o for L in s.L for o in vars(L).values() if isinstance(o, bpy.types.Object)]; [setattr(o, 'visible_shadow', False) for o in s.ob]
    def put(s, H, loc, R, rad=.1545):
        f = V((loc.x - H.x, loc.y - H.y, 0)).normalized(); q = V((-f.y, f.x, 0)); on = lambda x, a: H + (f * math.cos(a) * math.sqrt(1 - (x / rad) ** 2) + V((0, 0, 1)) * math.sin(a)) * rad + q * x
        for i, ((b0, x), o, L, gl) in enumerate(zip(s.b, s.o, s.L, s.g)):
            u = R - b0; go = 11.55 < R < 15 and u > 0; o.hide_render = gl.hide_render = not go; [setattr(z, 'hide_render', not go or i > 1) for z in vars(L).values() if isinstance(z, bpy.types.Object)]
            if not go: continue
            a0 = .12; a = a0 - .95 * ss((u - .25) / 1.0); r_ = .0112 * min(1, u / .25); wob = lambda t: x + .0032 * math.sin((a0 - t) * 7.5 + x * 90); p = on(wob(a), a); fall = max(0, u - 1.3) * BEAT; p = p - V((0, 0, 4.9 * fall * fall)); o.matrix_world = Matrix.Translation(p) @ Matrix.Diagonal((r_, r_, r_ * (1.25 - .2 * min(1, fall * 8)), 1)); k_ = V((loc.x - p.x, loc.y - p.y, loc.z - p.z)).normalized(); gl.matrix_world = Matrix.Translation(p + k_ * r_ * .93 + q * r_ * .3 + V((0, 0, r_ * .32))) @ Matrix.Diagonal((r_ * .17, r_ * .17, r_ * .24, 1)); L.put([on(wob(t), t) for t in (a0 + (max(a, -.83) - a0) * j / 5 for j in range(6))], .0027 * min(1, u / .3))
BKX = -1.05
TP = [(9.6, 6.5, 4.2), (-10.6, 5., 3.6), (11.6, 11., 5.2), (-9.2, 10.5, 5.6), (-12.8, 8., 4.4), (8.4, 13.5, 6.2), (13., 7.5, 3.8), (-7.6, 14., 6.4), (-11.4, 12.6, 5.), (10.4, 9.2, 5.8), (-13.2, 3.6, 3.3), (-9.9, 7.6, 6.)]   # his crying face: phone lights behind him, degrees sideways and up from the lens, metres away
FLASH = [(13.0, -1.25, -1.0), (13.5, 1.3, -1.75), (14.0, -1.2, -2.6), (14.5, 1.25, -2.5), (15.0, -1.3, -3.4), (15.5, 1.3, -4.2), (4.5, -1.6, 1.9), (4.75, 1.7, 2.3), (5.25, -2.1, 1.4)]
def s_open(c, cam_):
    S.cycles.transparent_max_bounces = 24; r_ = random.Random(12); ch = c; h = Fig('hero', c, **{**HERO, 'emit': 0.}); bo = Fig('boun', c, sc=1.3, tee=(.03, .03, .04), shorts=(.03, .03, .04), pants=True, shoes=(.05, .05, .06), cap=(.02, .02, .026), emit=.0); secu = text('SECURITY', (0, 0, 0), .06, mat('sect', (.95, .93, .85), .25), c, FONT); secu.pass_index = 999
    n0 = set(c.objects); b, pm, sl = hall(ch, 's1.jpg', 'song'); LS = [o for o in ch.objects if o.type == 'LIGHT']; AM, BL, WH = (1, .72, .42), (.32, .48, 1), (.86, .92, 1)
    sc_ = next(q for q in MATS['feed'].node_tree.nodes if q.type == 'TEX_IMAGE'); LD = []; [(picture('ledm%d' % j, led(j * math.pi / 2), .5, 1.0), LD.append(next(q for q in MATS['ledm%d' % j].node_tree.nodes if q.type == 'TEX_IMAGE').image)) for j in range(4)]
    BE = [Beam(ch, b, (x, YS + .2, 8.1), BL, 22, 'b%d' % i, .2) for i, x in enumerate((-4.0, -2.9, 3.1, 4.1))]; B1 = Beam(ch, b, (1.9, YS + .2, 8.1), AM, 14, 'star', .5); B2 = Beam(ch, b, (-1.4, YS + .2, 8.1), BL, 22, 'back', .16); FO = Beam(ch, b, (-.35, 2.0, 6.95), WH, 16, 'follow', .3); PF = Beam(ch, b, (-.75, 2.0, 7.05), (1, .88, .74), 13, 'herb', .3); BK = Beam(ch, b, (BKX, -4.55, 5.5), (.80, .88, 1), 11, 'rearspot', .3); HX, HY, HZ = GX + .12, YS + 3.35, STAGE + 1.75; heart(ch, b, HX, HY, HZ, 1.45)
    b.done(); own = set(c.objects); gate = rear(ch); corridor(ch); RE = [o for o in ch.objects if o not in own]; GA = list(gate.objs) if hasattr(gate, 'objs') else []; RE = [o for o in RE if o not in GA and o.name in ch.objects and min((o.matrix_world @ V(q)).y for q in o.bound_box) < -4.9]
    K1 = light('SPOT', (1.5, 2.0, 7.15), (0, 0, 1.6), 0, (1, .74, .46), .07, ch, 34, .7); K2 = light('SPOT', (-1.9, -3.2, 4.4), (0, 0, 1.9), 0, (1, .84, .66), .1, ch, 26, .6); HL = [light('SPOT', (q, -1.6, 7.0), (q * .45, 1.7, 1.2), 0, (1, .62, .34), .1, ch, 58, .8) for q in (-2.4, 2.6)]; GL = light('SPOT', (2.2, 2.2, 7.0), (GX, GY, STAGE + 1), 0, (1, .78, .58), .06, ch, 19, .4); FI = light('AREA', (-1.2, -4.6, 3.3), (0, 0, 1.3), 0, (.56, .64, 1), 2.1, ch); FI.visible_glossy = False; AI = [light('AREA', (0, y, 6.4), (0, y, 0), 0, (1, .70, .46), 1.6, ch) for y in (-3.6, -.6)]
    HR = light('AREA', (HX, HY - .15, HZ), (HX, 0, HZ - .3), 0, (1, .20, .14), 1.6, ch); SB = light('AREA', (GX, GY - .25, STAGE + 1.1), (-.3, 3.6, 1.5), 0, (1, .84, .72), .7, ch); LP = light('SPOT', (0, -6.55, 2.08), (0, -6.55, 0), 0, (1, .80, .62), .05, ch, 140, .4); CO = [light('AREA', (0, y, 2.15), (0, y, 0), 0, (1, .16, .12), .9, ch) for y in (-6.4, -8.2)]; CB = light('SPOT', (.7, -2.6, 7.0), (0, -5.6, .9), 0, (1, .72, .5), .25, ch, 50, .5); PH = light('POINT', (0, 0, -9), None, 0, (.86, .93, 1), .05, ch)
    for q in (HR, SB, LP, *CO, CB, PH): q.visible_glossy = False
    leaf = hall_leaf(ch); act = pair(ch); dm = Fig('drm', ch, tee=(.05, .05, .07), shorts=(.03, .03, .04), body=(.5, .5, .55), far=(.3, .3, .35)); cf = Confetti(ch); sh = Sheet(ch); no3 = text('NO.', (0, 0, 0), 1.0, mat('no3', (1, .96, .93), 5), ch, FONT); no3.pass_index = 999; no3.data.extrude = .02; no3.visible_shadow = False; TE = Tear(ch); TO = [new(ball(), mat('torch', (.92, .96, 1), 9), ch, 999) for _ in range(12)]; [setattr(o, 'visible_shadow', False) for o in TO]; mist = Mist(.020, (.5, .02), (.004, .005, .009), far=16.)
    for k in MATS:
        if k[:4] in ('girl', 'star'): bsdf(k)['Emission Strength'].default_value = 0.   # nobody glows by himself
    X = X0; keep = lambda x, y: abs(x - X) > .52 and not -.2 < x < 1.32; ps = [(s * (x + r_.uniform(-.06, .06)), y + r_.uniform(-.1, .1)) for y in (.55, -.15, -.95, -1.75, -2.55, -3.35, -4.2) for s in (-1, 1) for x in (.98, 1.56)] + [q for q in rows(r_, (1.35, 2.05), .57) if keep(*q)]; n1 = len(ps); ps += [(x + r_.uniform(-.1, .1), y) for y, L in ((.35, (.42, .02)), (-.35, (-.42, .14)), (-1.2, (-.1, .5)), (-2.1, (-.45, .2)), (-3.1, (.0, .5))) for x in L]
    if os.environ.get('NOCROWD'): ps, n1 = [], 0
    n2 = set(c.objects); CR = []; FL = []
    for i, (x, y) in enumerate(ps):
        a = set(c.objects); CR.append(Person(ch, x, y, i, r_, pm)); FL += [o for o in c.objects if o not in a] if i >= n1 else []
    FD = [None]; IM = {}; bpy.context.view_layer.update()
    far = {k: tuple(bsdf(k)['Base Color'].default_value) for k in list(MATS) if any(k == a + 'F' or (k[:-1] in [a + e for e in ('shoe', 'sole', 'slv', 'sh')] and k[-1] == 'f') for a in ('hero', 'boun'))}; near = {k: tuple(bsdf(k[:-1] + ('B' if k[-1] == 'F' else 'n'))['Base Color'].default_value) for k in far}
    def show(L, on, tag={}):
        if tag.get(id(L)) != on: [setattr(o, 'hide_render', not on) for o in L]; tag[id(L)] = on
    act[0].tee.data.materials[0] = act[0].skirt.data.materials[0] = cloth('dressg', (.74, .012, .03))
    def upd(t, a):
        r = rt(t); n = shot(r); loc, tg, fv = cam(r); loc, tg = V(loc), V(tg)
        if r < 6:   # somebody holds this camera: it drifts, corrects itself late and dips when the floor lands
            am = {'him': 1., 'her': 1.15, 'both': .8, 'kiss': .7}.get(n, .35); w_ = 2 * math.tan(fv * D / 2) * (tg - loc).length * am; sd = V((tg.y - loc.y, loc.x - tg.x, 0)).normalized(); o_ = lambda a_, b_: .6 * math.sin(2 * math.pi * .62 * t + a_) + .3 * math.sin(2 * math.pi * 1.37 * t + b_) + .12 * math.sin(2 * math.pi * 3.1 * t + a_ * 2)
            tg = tg + sd * w_ * .020 * o_(.3, 1.9) + V((0, 0, w_ * (.016 * o_(2.2, .4) - .010 * math.exp(-7 * (r % 1))))); loc = loc + sd * .02 * o_(4., 1.) + V((0, 0, .015 * o_(1., 3.)))
        Hr = hero(r); hp = Hr['hip']; ST = n in ('both', 'sees')   # seen from the stage
        show(RE, n != 'him'); show(FL, ST); leaf((-.49, -5.02, 0), (0, 0, 100 * D)); show(leaf.objs, n != 'him')
        # ---------- him and the guard ----------
        br = .5 * math.sin(2 * math.pi * .37 * t); so = K(RB(t), (11.6, 0.), (12.2, 1.), (14.9, 1.), (15., 0.)) * abs(math.sin(math.pi * 1.25 * RB(t))) ** 3; J = h.pose(P(lean=Hr['lean'] + br * (r < 15), nk=Hr['nk'] + 7 * so, **legs3(hp, Hr['F'], Hr['yaw'], 1.0, Hr['T'])), (hp.x, hp.y), Hr['yaw'], rz=hp.z - .012 * so, nh=tuple(Hr['nh']), fh=tuple(Hr['fh']))
        JH = {k: V(v) for k, v in J.items()}; G = guard(r, JH); gp = G['hip']; GJ = bo.pose(P(lean=G['lean'], nk=G['nk'], **legs3(gp, G['F'], G['yaw'], 1.3, G['T'])), (gp.x, gp.y), G['yaw'], rz=gp.z, nh=tuple(G['nh']), fh=tuple(G['fh']))
        u_ = (V(GJ['neck']) - V(GJ['hip'])).normalized(); f_ = V((0, -1, 0)); d_ = f_.cross(u_).normalized(); d_ = d_ if d_.x > 0 else -d_; secu.location = V(GJ['hip']).lerp(V(GJ['neck']), .62) + f_ * .185; secu.rotation_euler = Matrix((d_, u_, d_.cross(u_))).transposed().to_euler()
        k_ = {'hero': ss((abs(math.cos(Hr['yaw'])) - .2) / .6), 'boun': ss((abs(math.cos(G['yaw'])) - .2) / .6)}
        for k in far: bsdf(k)['Base Color'].default_value = mix(near[k], far[k], k_[k[:4]])
        # ---------- the hall is alive ----------
        kis = K(r, (3.96, 0.), (4.06, 1.), (12.6, 1.), (14.5, .45)); v = r - math.floor(r); beat = math.exp(-5 * v); blast = math.exp(-(r - 4) * 2.2) * (r >= 4); hush = K(r, (9.96, 0.), (10.02, 1.), (10.99, 1.), (11.0, 0.)) * (n in ('no', 'face', 'stop'))   # NO.: every lamp but hers goes out
        put_act(r, *act, o=(GX, GY, STAGE)); [p.pose(r) for i, p in enumerate(CR) if i < n1 or ST]; cf.put(r, loc if n in ('kiss', 'both', 'sees', 'face') else None, tuple(J['head']) if n in ('sees', 'face') else (GX, GY, 2.66)); sh.put(r); dr = V((-.75, YS + 3.25, STAGE)); dm.pose(P(lean=6 + 3 * math.sin(2 * math.pi * r), nk=10 + 5 * math.sin(2 * math.pi * r), nth=70, nkn=70, fth=66, fkn=70), (dr.x, dr.y), -math.pi / 2 + .02, rz=dr.z + .85, nh=(dr.x - .30, dr.y - .3, dr.z + 1.22 + .34 * abs(math.sin(math.pi * r))), fh=(dr.x + .40, dr.y - .3, dr.z + 1.22 + .38 * abs(math.sin(math.pi * (r + .5)))))
        ga = K(r, (7.40, 0.), (7.86, 1., 'o')) * 152 + 7 * math.exp(-(r - 7.86) * 3) * math.sin((r - 7.86) * 8) * (r > 7.86); gate((.60, 2.75, 0), (0, 0, -ga * D)); i = max(0, min(FN - 1, int(tr0(r) * 15 + 1e-4)))
        if FD[0] != i: FD[0] = i; k = 'p%03d' % i; IM[k] = IM.get(k) or bpy.data.images.load(os.path.join(HERE, 'feed', k + '.jpg'), check_existing=True); next(q for q in MATS['feedp'].node_tree.nodes if q.type == 'TEX_IMAGE').image = IM[k]
        hr = V((hp.x, hp.y, 1.25)); sw = lambda i: math.sin(math.pi * r / 2 + i * 1.7); dimb = K(r, (3.95, 1.), (4.1, .5), (6.5, .7), (8, .35), (12.5, .3), (14.5, .8)) * (1 - hush); on = 1 - .93 * hush
        for i, (B_, (tx, ty)) in enumerate(zip(BE, ((-1.5, 1.6), (-.4, .6), (.8, .8), (1.9, 1.8)))): B_.aim((tx + .9 * sw(i), ty + .7 * sw(i + .8), .8), 4200 * dimb * (.6 + .8 * beat), dimb * (.5 + .8 * beat))
        B1.aim((GX + .02, GY, STAGE + .8), 1050 * (1 + .5 * blast) * (n != 'no'), (.9 + .5 * blast) * (.35 if ST else 1)); B1.L.data.color = mix(AM, (1, .82, .66), kis); B2.aim((-.9, YS + 2.7, STAGE), 700 * on, on); fo = K(r, (4.5, .0), (5.0, .62), (6.2, .9), (8, 1.), (15.5, 1.), (16.4, 0.)) * on; FO.aim(hr - V((0, 0, .55)), 950 * fo, fo)
        bsdf('blind')['Emission Strength'].default_value = (mix(3.2 * (.7 + .5 * beat), 1.6, kis) + 7 * blast) * on; ec = mix((1, .62, .28, 1), (1, .20, .14, 1), kis); bsdf('edge')['Base Color'].default_value = bsdf('edge')['Emission Color'].default_value = ec; hrt = K(r, (3.95, 0.), (4.0, 1.)) * (1 - hush); sc_.image = LD[int(max(0, r) * 2) % 4]; [bsdf('bulb%d' % j)['Emission Strength'].__setattr__('default_value', .25 + (1 - hrt) * (r < 4) * .8 * (int(max(0, r) * 2) % 2 == j) + hrt * (1.3 + 1.3 * beat + 1.5 * blast)) for j in (0, 1)]; _ = hrt * (1.3 + 1.3 * beat + 1.5 * blast); HR.data.energy = hrt * (150 + 90 * beat); MATS['feed'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = (.55 + .75 * beat + 1.2 * blast) * on
        LS[0].data.energy = mix(700, 620, kis) * on; LS[0].data.color = (1, .50, .36)
        for i in (1, 3): LS[i].data.energy = (mix(420, 210, kis) + 500 * blast) * on; LS[i + 1].data.energy = (mix(900 * (.8 + .35 * beat), 480, kis) + 900 * blast) * on
        for q in LS[5:]: q.data.energy = 60 * on
        hs = K(r, (3.95, 1.), (4.1, .3), (7, .32), (12, .3), (14, .5)) * on; K1.data.energy = 420 * mix(1, .6, kis) * (1 - .8 * hush); turn(K1, hr + V((0, 0, .35))); K2.data.energy = 460 * K(r, (3.9, 1.), (5, .3), (12, .25)) * on; turn(K2, hr + V((0, 0, .5)))
        for L in HL: L.data.energy = 90 * hs
        GL.data.energy = 700 * K(r, (7.5, 0.), (8.8, 1.), (11.5, 1.), (13, .3)) * (n != 'no'); pf = 1 + .3 * blast; gw = V(act[0].J['hip']); lag = .10 * math.sin(2.1 * t + 1) * (r < 4); PF.aim((mix(gw.x, GX - .02, K(r, (2.8, 0.), (3.6, 1.))) + lag, GY, STAGE + 1.25 + .5 * lag), 1350 * pf, .9 * pf * (.4 if ST else 1)); SB.data.energy = 19 * hush * (n == 'face'); LP.data.energy = 240; FI.location = V((loc.x - 1.1, max(loc.y + .3, -4.9) if not ST else 5.0, 3.2)); turn(FI, hr); FI.data.energy = 0
        for L in AI: L.data.energy = 0
        # his face: the follow-spot at the back of the hall finds him, and one phone after the other lights up behind him. They film him cry
        fc = n == 'face'; BK.aim(hr + V((0, 0, .1)), 11000 * fc, 2.4 * fc)
        if fc:   # placed as seen by the camera in the middle of the shot, left and right of his head
            q0, q1, _ = cam(10.8); q0, q1 = V(q0), V(q1); wd = V((q1.x - q0.x, q1.y - q0.y, 0)).normalized(); sd = V((wd.y, -wd.x, 0))
        for i, o in enumerate(TO):
            u = RB(t) - 11.75 - .22 * i; o.hide_render = not (fc and u > 0)
            if o.hide_render: continue
            la, el, ds = TP[i]; w_ = .02 * math.sin(1.7 * t + i * 2.1); o.location = V((q0.x, q0.y, 1.3)) + wd * ds + sd * (ds * math.tan(la * D) + w_) + V((0, 0, ds * math.tan(el * D) + .6 * w_)); q_ = .0062 * ds * K(u, (0, 0.), (.12, 1.4), (.3, 1.)); o.scale = (q_, q_, q_)
        for L in CO: L.data.energy = 46 * K(r, (14.3, 0.), (14.5, 1.))
        CB.data.energy = 950 * K(r, (14.6, 0.), (15.6, 1.)); fl = [(q, x, y, math.exp(-(r - q) * 9)) for q, x, y in FLASH if q <= r < q + .5]; PH.data.energy = sum(260 * k for *_, k in fl); [setattr(q, 'visible_shadow', n != 'no') for q in [cf.o]]
        if fl: PH.location = V((fl[-1][1], fl[-1][2], 1.75))
        world((.06, .08, .16), .10 * (1 - .6 * hush)); TE.put(V(J['head']), loc, RB(t))
        # the word itself stands behind her
        no3.hide_render = n != 'no'; dv = V((tg.x - loc.x, tg.y - loc.y, 0)).normalized(); no3.location = V((loc.x, loc.y, 0)) + dv * 4.6 + V((0, 0, 4.40)); no3.rotation_euler = (math.pi / 2, 0, math.atan2(dv.y, dv.x) - math.pi / 2); q = K(r, (10., .55), (10.12, 1.12), (10.3, 1.), (11.4, 1.06)) * .66; no3.scale = (q, q, q)
        # ---------- picture ----------
        hd = (loc - hr).length; gd = (loc - V((GX, GY, 2.5))).length; ar = dict(focus={'him': 14., 'her': gd + 1.2, 'both': 11., 'kiss': gd + 1.2, 'sees': 11., 'run': 14., 'no': 5.2, 'face': 1.6, 'boot': 2.8}.get(n, hd + 2.4), blur=2.6 if n in ('her', 'kiss', 'boot') else 4. if n == 'face' else 1.0, top=.92, sat=1.18, gain=1.3 if n == 'him' else 1.15, halos=[])
        pre = [lambda path: soft_near(path, min(3.0, hd * .66))] if n in ('him', 'run') else [lambda path: soft_near(path, .9)] if n in ('aisle', 'drag') else []
        for q, p, d, k in ((8., tuple(V(J['ns']).lerp(V(J['hip']), .25)), (0, -.4, .6), .5), (STOMP, (.0, 2.9, .03), (.2, -.3, .5), .45), (FLY, (.0, -5.5, 1.35), (0, -1, .3), .6)):
            if 0 <= (r - q) * BEAT < .9 and n not in ('no', 'face', 'turn'): pre.append(lambda path, p=p, d=d, k=k, ag=(r - q) * BEAT, sd=int(q): dust(path, p, ag, k, d, (.95, .72, .6), .9, seed=sd, grains=0. if sd == 17 else 1.))
        lm = [source(q.now[0], tuple(q.L.data.color), (80 if q in (PF, B1, FO, BK) else 40) * q.now[2], to=q.now[1], ang=2 * a_, soft=.6, reach=14.) for q, a_ in [(q, 9) for q in BE] + [(B1, 7), (B2, 9), (FO, 7), (PF, 6)] + [(BK, 6)] * fc] + [source((HX + x_, HY - .1, HZ + .4), (1, .16, .10), .55 * hrt * (.6 + .6 * beat), reach=4.) for x_ in (-.8, .8)] + [source((x_, 8.3, 5.4), (1, .34, .12), .45 * (.55 + .75 * beat) * on, reach=6.) for x_ in (-1.6, 1.6)]
        if n in ('aisle', 'drag', 'throw'): lm += [source((0, -6.55, 2.08), (1, .74, .5), .55, reach=5.)] + [source((s_ * .8, y_, 1.62), (1, .10, .07), .10, reach=2.5) for s_ in (-1, 1) for y_ in (-5.95, -7.3)]
        if fl: lm.append(source(PH.location, (.86, .93, 1), 1.2 * sum(k for *_, k in fl), reach=5.))
        lm += [source(o.location, (.86, .92, 1), .05, reach=.7) for o in TO if fc and not o.hide_render]
        bd = capsules(J) + capsules(GJ, 1.3) + [c_ for f_ in act[:2] for c_ in capsules(f_.J)]
        pre.append(mist.grab); post = [lambda path: mist.paint(path, t, lm, bd)]
        caps = pop('"YOU KNOW HIM?"', (.5, .13), 1.5, t, tr(8.3), tr(9.97)); hits = [(4, .05, 15), (8, .07, 17), (10, .03, 12), (11., .04, 15), (12.5, .05, 15), (17, .07, 16)]; shake = sum(kick(t, [tr(q)], a_, f, 8) for q, a_, f in hits) + (.012 * math.sin(r * 9.1) + .008 * math.sin(r * 15.7)) * (n in ('run', 'aisle', 'drag', 'throw')); roll = {'him': -1.5 + .8 * r, 'her': 2.5 - 1.2 * (r - 2), 'both': -2 + 1.0 * (r - 3), 'kiss': 3.5 - 2.5 * (r - 4), 'sees': -1.5, 'run': 3.2 * math.sin(r * 4.2), 'stop': -5 + 1.6 * (r - 8), 'no': 3 - 1.2 * (r - 10), 'face': -2 - 8 * (r - 10.6), 'turn': -3 + 3 * (r - 11), 'boot': 6 - 4 * (r - 12.36), 'aisle': 2.4 * math.sin(r * math.pi), 'drag': -7 + 5 * math.sin((r - 14.5) * math.pi), 'throw': 3 - 9 * K(r, (16.95, 0.), (17.5, 1.))}[n]
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=roll, caps=caps, shake=shake, air=ar, pre=pre, post=post, figs=dict(hero=h, guard=bo), travel=1, blur_y=hr.y if n not in ('her', 'kiss', 'no') else GY, sub=n)
    upd.extra = {'p%d' % i for i in range(n1, len(ps))}; return upd
def soft_near(dst, z0, px=8):
    """people right in front of the lens go soft, gently, so nobody pops from sharp to blurred"""
    from PIL import Image, ImageFilter
    im = Image.open(dst).convert('RGB'); W, H = im.size; z = np.load(dst + '.z.npy'); k = np.clip((z0 - z) / .5, 0, 1)
    if k.max() <= 0: return
    m = Image.fromarray((k * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(px * W / 1080)); im.paste(im.filter(ImageFilter.GaussianBlur(px * W / 1080)), (0, 0), m); im.save(dst)
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(max(0, tr(float(v))) * 30) / 30) for v in q[8:].split(','))]
R = Reel(__file__, {'open': s_open}, max_smear=.0)
if __name__ == '__main__': R.main()
