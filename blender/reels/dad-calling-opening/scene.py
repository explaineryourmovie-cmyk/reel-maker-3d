"""DAD CALLING, opening in motion (275 frames, 9.17 s, one camera, no cut): concert -> kiss -> guard -> "NO." -> out through CLUB 24's back door, last frame = first frame of ../dad-calling/scene.py.
moves.py = who is where on which beat. hallkit.py = the hall and its people. sign.npz = the sheet physics (bake_sign.py). feed/ = the live picture on the giant screen (feed.py).
python3 scene.py --beats=0,4,8,10,14,17 --rs 1 --spp 6 --out DIR      single pictures by beat"""
import sys, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.environ.get('KIT') or os.path.join(HERE, '../../tools')]
import numpy as np
from hallkit import *
from moves import *
from feed import put_act, pair, FN
sp_ = importlib.util.spec_from_file_location('street', os.path.join(HERE, '../dad-calling/scene.py')); street = importlib.util.module_from_spec(sp_); sys.path.insert(0, os.path.dirname(sp_.origin)); sp_.loader.exec_module(street)
O = V((-1.5, OY, street.H)); X_SIGN = np.load(os.path.join(HERE, 'sign.npz'))['X']
bsdf = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs
def turn(o, q): o.rotation_euler = (V(q) - o.location).to_track_quat('-Z', 'Y').to_euler()
class Beam:
    """a moving head that really turns: body, lens, the light it throws and the beam you see in the haze"""
    def __init__(s, c, b, p, col, ang, name, vis=.2, r=.12): m = metal('fixt', (.03, .032, .04), .35, .1); s.p, s.r, s.w = V(p), r, ang; b.box(s.p + V((0, 0, .27)), (.24, .2, .1), m); [b.box(s.p + V((k * r * 1.25, 0, .12)), (.03, .08, .3), m) for k in (-1, 1)]; s.b = new(tube(), m, c, 28); s.l = new(tube(), gloss('lens' + name, col, .3, 12), c, 999); s.l.visible_shadow = False; s.L = light('SPOT', p, (0, 0, 0), 0, col, .05, c, ang, .5); s.c = cone(c, (0, 0, 0), (0, 0, 1), .09, 1, col, vis, 'beam' + name); s.st = MATS['beam' + name].node_tree.nodes['st'].inputs[1]; s.k = vis * 2; s.e = bsdf('lens' + name)['Emission Strength']
    def aim(s, tgt, e, k=1.0):
        tgt = V(tgt); d = tgt - s.p; ln = d.length; d.normalize(); stickfig.along(s.b, s.p - d * s.r * 1.3, s.p + d * s.r, s.r); q = s.p + d * s.r * 1.06; stickfig.along(s.l, q - d * .01, q, s.r * .82); s.L.location = q + d * .03; turn(s.L, tgt); s.L.data.energy = e; w = math.tan(s.w * D / 2) * ln * .72
        s.c.matrix_world = Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w, w, ln * .94, 1)); s.st.default_value = s.k * k; s.e.default_value = 1 + 12 * min(1, k)
# ---------- the living audience ----------
MODES = ['up', 'phone', 'fist', 'up', 'heart', 'phone', 'up']
class Person:
    def __init__(s, c, x, y, i, r, pm):
        COL = [(.05, .09, .17), (.10, .06, .15), (.05, .13, .13), (.16, .16, .19), (.07, .07, .09), (.17, .13, .07), (.06, .11, .08), (.13, .07, .10)]; k = i % 7; s.sc = r.uniform(.93, 1.07); s.x, s.y, s.i = x, y, i; s.m = MODES[(i * 3 + int(abs(x) * 10)) % 7]; s.sd = 1 if x > -.10 else -1; s.ph = r.uniform(-.05, .09); s.a = r.uniform(.7, 1.15); s.w = [r.uniform(-.06, .06) for _ in range(4)]; s.late = r.uniform(0, .35); s.oh = i % 3 == 0; s.film = i % 2 == 0 or s.m == 'phone'
        s.f = Fig('p%d' % i, c, sc=s.sc, body=(.84, .82, .81), far=(.5, .5, .55), tee=mul(COL[(i * 5 + 1) % 8], 1.5), shorts=COL[(i * 3) % 8], pants=True, shoes=(.12, .12, .14), hair=[(.10, .05, .03), (.03, .025, .03), (.34, .2, .08)][i % 3] if k in (1, 4, 6) else None, cap=mul(COL[(i + 3) % 8], 1.6) if k == 2 else None, emit=.0)
        s.p = None
        if s.film: j = fid(); s.p = group(c, lambda: (setattr(rbox((0, 0, 0), (.092, .014, .185), gloss('phb', (.02, .02, .03), .2), c, r=.008), 'pass_index', j), card(c, (0, -.0085, 0), .082, .168, pm, idx=j)), (0, 0, 0))
    def pose(s, r):
        sc, sd = s.sc, s.sd; u = s.x + .10; op = 6.15 + .42 * max(0, s.y) if s.y > .3 else 10.8 + s.late; shv = K(r, (op, 0.), (op + .45, 1., 'b')); L_ = .87 if s.y > .3 else .84; ux = sd * (L_ + abs(u) * max(0, 1 - L_ / 3.0)) if abs(u) < 3 else u; x = -.10 + mix(u, ux, shv); shove = K(r, (op, 0.), (op + .2, 1.), (op + .8, 0.)) * max(0, 1 - abs(u) / 1.2)
        q = r + s.ph; h0 = .075 * s.a; h1 = .21 * s.a; h = K(r, (3.95, h0), (4.05, h1), (6.3, h1), (7.6 + s.late, .0)) * (1 - shove); h += K(r, (12.6, 0.), (14.5, .05)) * s.a; jz, fz, air_ = jump(q + 9, max(h, .001)) if h > .004 else (0., 0., 0.)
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
    def put(s, r):
        t = (r - s.r0) * BEAT; s.o.hide_render = t < 0
        if t < 0: return
        k = 2.6; e = (1 - math.exp(-k * t)) / k; P_ = s.p + s.v * e; P_[:, 2] -= s.vt * (t - e); P_[:, 0] += .10 * np.sin(2.6 * t + s.ph) * min(1, t); P_[:, 1] += .08 * np.sin(2.1 * t + s.ph * 2) * min(1, t); fl = P_[:, 2] < .012; stg = (P_[:, 1] > YS) & (P_[:, 2] < STAGE + .012); lie = .021 + .006 * (np.arange(s.n) * .618 % 1); P_[fl, 2] = lie[fl]; P_[stg, 2] = STAGE + lie[stg]; dn = fl | stg
        tw = np.zeros(s.n)   # paper on the floor jumps when the sign lands and when the boot comes down on it
        for r1, c1, v1 in ((10.05, (.08, 3.07), 1.5), (STOMP, (.0, 2.95), 1.9)):
            u1 = (r - r1) * BEAT
            if u1 <= 0: continue
            d1 = P_[:, :2] - np.array(c1); l1 = np.linalg.norm(d1, axis=1) + 1e-6; v = v1 * np.exp(-(np.maximum(l1 - .45, 0) / .55) ** 2) * (.55 + .45 * np.sin(s.ph * 3) ** 2) * fl; z1 = np.maximum(v * u1 - 3.6 * u1 * u1, 0); up = z1 > 0; P_[:, :2] += d1 / l1[:, None] * (v * .3 * (1 - math.exp(-5 * u1)))[:, None]; P_[:, 2] += z1; tw += np.where(up, s.w[:, 0] * u1 * 1.4, 0)
        a = np.where(dn, tw, s.ph + s.w[:, 0] * t); b_ = np.where(dn, s.ph, s.ph + s.w[:, 1] * t * .5); u = np.stack([np.cos(b_), np.sin(b_), b_ * 0], 1); w = np.stack([-np.sin(b_) * np.cos(a), np.cos(b_) * np.cos(a), np.sin(a)], 1); X = P_[:, None] + u[:, None] * s.q[..., :1] + w[:, None] * s.q[..., 1:]; s.o.data.vertices.foreach_set('co', (X + np.array(O)).astype(np.float32).ravel()); s.o.data.update()
class Sheet:
    """the sign: printed front, brown back, real thickness, shape from sign.npz. After the boot (beat 12) it carries the print of the sole"""
    def __init__(s, c):
        ny, nx = X_SIGN.shape[1:3]; me = bpy.data.meshes.new('sign'); me.from_pydata([(0, 0, 0)] * (nx * ny), [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); U = me.uv_layers.new(); [setattr(U.data[l.index], 'uv', ((l.vertex_index % nx) / (nx - 1), (l.vertex_index // nx) / (ny - 1))) for l in me.loops]; me.shade_smooth(); me.materials.append(pic_sign()); me.materials.append(cloth('board', (.42, .27, .14))); me.materials.append(s.mud()); s.o = bpy.data.objects.new('sign', me); s.o.pass_index = fid(); m = s.o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .012; m.offset = -1; m.material_offset = 1; m.material_offset_rim = 1; m2 = s.o.modifiers.new('s', 'SUBSURF'); m2.levels = m2.render_levels = 1; c.objects.link(s.o); s.n = (nx - 1) * (ny - 1); s.was = None
    def mud(s):
        from PIL import Image, ImageDraw, ImageFilter
        I = bpy.data.images['signp']; W, H = I.size; a = np.empty(W * H * 4, np.float32); I.pixels.foreach_get(a); im = Image.fromarray((a.reshape(H, W, 4)[::-1, :, :3] * 255).astype(np.uint8)); L = Image.new('L', (W, H)); d = ImageDraw.Draw(L)
        def sole(x, y, an, z):
            q = Image.new('L', (int(190 * z), int(460 * z))); e = ImageDraw.Draw(q); w, h = q.size; e.rounded_rectangle((0, 0, w, h * .62), int(w * .48), fill=235); e.rounded_rectangle((w * .08, h * .68, w * .92, h), int(w * .36), fill=235); [e.line((0, h * i / 15, w, h * i / 15 + w * .16), fill=70, width=int(11 * z)) for i in range(-1, 15)]; q = q.rotate(an, expand=True); L.paste(255, (int(x - q.width / 2), int(y - q.height / 2)), q)
        sole(610, 560, 24, 1.35); sole(1080, 330, 31, 1.2); g = np.random.default_rng(1); n = np.asarray(Image.fromarray((g.random((60, 90)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; k = np.asarray(L.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 * (.45 + .6 * n); k = np.clip(k, 0, .93)[..., None]; b_ = np.asarray(im, np.float32) * (1 - k) + np.array((38, 30, 27)) * k; return picture('signmud', Image.fromarray(b_.astype(np.uint8)), .85, .0)
    def put(s, r):
        x = max(0, min(N, (tr(r)) * 30)); i = min(int(x), N - 1); w = x - i; X = X_SIGN[i] * (1 - w) + X_SIGN[i + 1] * w; s.o.data.vertices.foreach_set('co', (X + np.array(O)).astype(np.float32).ravel()); m = 2 if r > STOMP else 0
        if m != s.was: s.o.data.polygons.foreach_set('material_index', [m] * s.n); s.was = m
        s.o.data.update()
STOMP = 12.5; OYC = 2.2 - OY
class Storm2(street.Storm):   # dad's rain, but it knows where he and the guard are now, and it stays outside
    now = {}
    def paint(s, path, a, cam_, bodies=(), hang=0.0, shock=(), speed=1.0): return super().paint(path, a, Storm2.now['loc'], Storm2.now['bodies'], hang, (), 1.0) if Storm2.now['wet'] else None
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
    def lf(): b = Batch(c, 32); b.box((.49, 0, .98), (.975, .05, 1.95), MATS['inside'], r=.004); b.done()
    return group(c, lf, (0, 0, 0))
def s_open(c, cam_):
    S.cycles.transparent_max_bounces = 24; r_ = random.Random(12)
    # the street and its light are dad's scene itself, run at its first frame, so the join is exact
    orig, fl0 = street.stage, street.floor; street.stage = lambda q: orig(q, back=False); street.Storm = Storm2; street.floor = lambda x, y: None if y > street.Y1 - .12 else fl0(x, y); cs = coll('street'); su = street.s_steps(cs, cam_); street.stage = orig; CL = dict(zip(su.__code__.co_freevars, [q.cell_contents for q in su.__closure__])); h, bo, secu = CL['h'], CL['bo'], CL['secu']
    li = Batch(cs, 21); co_ = MATS['corr']; y_ = street.Y1 + 1.0; h_ = street.H; [li.box((-1.5 + q * .484, y_, h_ + 1.03), (.02, 1.97, 1.84), co_, r=.002) for q in (-1, 1)]; li.box((-1.5, y_, h_ + 1.952), (.95, 1.97, .014), co_, r=.002); li.done()   # one clean skin over wall and brick, which lie in one place there (black dots)
    own = set(); walk = lambda q: [own.add(q)] if isinstance(q, bpy.types.Object) else [walk(v) for v in (q.values() if isinstance(q, dict) else q if isinstance(q, (list, tuple)) else vars(q).values() if isinstance(q, Limb) else ())]; [walk(v) for f in (h, bo) for v in vars(f).values()]; own.add(secu); SKY = [o for o in cs.objects if o.type == 'MESH' and any(m and m.name == 'skyr' for m in o.data.materials)]; assert SKY; ST = [o for o in cs.objects if o not in own and o not in SKY]
    # the hall
    ch = coll('hall'); b, pm, sl = hall(ch, 's1.jpg', 'song'); LS = [o for o in ch.objects if o.type == 'LIGHT']; AM, BL, WH = (1, .72, .42), (.32, .48, 1), (.86, .92, 1); GX, GY = .78, YS + .85
    BE = [Beam(ch, b, (x, YS + .2, 8.1), BL, 22, 'b%d' % i, .2) for i, x in enumerate((-4.0, -2.9, 3.1, 4.1))]; B1 = Beam(ch, b, (1.9, YS + .2, 8.1), AM, 14, 'star', .5); B2 = Beam(ch, b, (-1.4, YS + .2, 8.1), BL, 22, 'back', .16); FO = Beam(ch, b, (-.35, 2.0, 6.95), WH, 16, 'follow', .16)
    b.done(); gate = rear(ch); K1 = light('SPOT', (2.3, 1.9, 5.2), (0, 0, 1.6), 0, (1, .74, .46), .10, ch, 34, .7); K2 = light('SPOT', (-1.9, -3.2, 4.4), (0, 0, 1.9), 0, (1, .84, .66), .1, ch, 26, .6); HL = [light('SPOT', (q, -1.6, 7.0), (q * .45, 1.7, 1.2), 0, (1, .62, .34), .1, ch, 58, .8) for q in (-2.4, 2.6)]; GL = light('SPOT', (2.2, 2.2, 7.0), (GX, GY, STAGE + 1), 0, (1, .78, .58), .06, ch, 19, .4); FI = light('AREA', (-1.2, -4.6, 3.3), (0, 0, 1.3), 0, (.56, .64, 1), 2.1, ch); FI.visible_glossy = False; AI = [light('AREA', (0, y, 6.4), (0, y, 0), 0, (1, .70, .46), 1.6, ch) for y in (-3.6, -.6)]
    CE = light('AREA', (0, OYC, .25), (0, OYC, 2), 0, (1, .2, .16), .8, ch); CE.visible_glossy = False   # what the red floor throws back at the corridor ceiling
    bpy.context.view_layer.update()
    for o in ch.objects: o.matrix_world = Matrix.Translation(O) @ o.matrix_world
    for q in BE + [B1, B2, FO]: q.p = q.p + O
    gate_ = gate; gate = lambda p, rot: gate_(V(p) + O, rot); leaf = hall_leaf(ch); act = pair(ch); dm = Fig('drm', ch, tee=(.05, .05, .07), shorts=(.03, .03, .04), body=(.5, .5, .55), far=(.3, .3, .35)); cf = Confetti(ch); sh = Sheet(ch)
    X = X0; keep = lambda x, y: not (abs(x - X) < .36 and y < 1.1); ps = [q for q in rows(r_, (.88, 1.38, 1.90, 2.38), .57) if keep(*q)] + [(s * (x + r_.uniform(-.08, .08)), y + r_.uniform(-.12, .12)) for y in (-.15, -.95, -1.75, -2.55, -3.35, -4.2) for s in (-1, 1) for x in (.98, 1.56)]
    ps = [] if os.environ.get('NOCROWD') else ps; CR = [Person(ch, x, y, i, r_, pm) for i, (x, y) in enumerate(ps)]; HA = [o for o in ch.objects if o not in leaf.objs]; FD = [None]; IM = {}
    far = {k: tuple(bsdf(k)['Base Color'].default_value) for k in list(MATS) if any(k == a + 'F' or (k[:-1] in [a + e for e in ('shoe', 'sole', 'slv', 'sh')] and k[-1] == 'f') for a in ('hero', 'boun'))}; near = {k: tuple(bsdf(k[:-1] + ('B' if k[-1] == 'F' else 'n'))['Base Color'].default_value) for k in far}
    def show(L, on, tag=[{}]):
        if tag[0].get(id(L)) != on: [setattr(o, 'hide_render', not on) for o in L]; tag[0][id(L)] = on
    for q in act[3].g: HA.remove(q)
    def upd(t, a):
        r = rt(t); P_ = lambda p: V(p) + O; loc, tg, fv = cam(r); loc, tg = P_(loc), P_(tg); out_ = loc.y < street.Y1 + .02; stc = loc.y < 3.3; inh = r < 17.2; Hr = hero(r); hp = Hr['hip']
        sr = su(t - N / 30, t - N / 30) if stc or r < .05 else None; show(ST, stc); show(SKY, not inh); show(HA, inh);   # the street's mirror sky stands right in front of the giant screen, so it stays away while we look into the hall
        show(leaf.objs, r > 15.5); leaf(V((-1.99, 3.17, O.z)), (0, 0, K(r, (16.35, 100.), (17.0, 0., 'i')) * D))
        # ---------- him and the guard ----------
        br = .5 * math.sin(2 * math.pi * .37 * t); J = Fig.pose(h, P(lean=Hr['lean'] + br * (r < 15), nk=Hr['nk'], **legs3(hp, Hr['F'], Hr['yaw'], 1.0, Hr['T'])), (hp.x + O.x, hp.y + O.y), Hr['yaw'], rz=hp.z + O.z, nh=tuple(P_(Hr['nh'])), fh=tuple(P_(Hr['fh'])))
        JH = {k: V(v) - O for k, v in J.items()}; G = guard(r, JH); gp = G['hip']; GJ = Fig.pose(bo, P(lean=G['lean'], nk=G['nk'], **legs3(gp, G['F'], G['yaw'], 1.3, G['T'])), (gp.x + O.x, gp.y + O.y), G['yaw'], rz=gp.z + O.z, nh=tuple(P_(G['nh'])), fh=tuple(P_(G['fh'])))
        u_ = (V(GJ['neck']) - V(GJ['hip'])).normalized(); f_ = V((front(G['yaw']).x * .0, -1, 0)); d_ = f_.cross(u_).normalized(); d_ = d_ if d_.x > 0 else -d_; secu.location = V(GJ['hip']).lerp(V(GJ['neck']), .62) + f_ * .185; secu.rotation_euler = Matrix((d_, u_, d_.cross(u_))).transposed().to_euler()
        wet = K(r, (15.2, 0.), (17.0, 1.)); k_ = {'hero': ss((abs(math.cos(Hr['yaw'])) - .2) / .6), 'boun': ss((abs(math.cos(G['yaw'])) - .2) / .6)}
        for k in far: bsdf(k)['Base Color'].default_value = mix(near[k], far[k], k_[k[:4]])
        for k in MATS:
            if k[:4] in ('hero', 'boun') : q = bsdf(k); q['Roughness'].default_value = mix(.7, .42, wet); q['Specular IOR Level'].default_value = mix(.15, .45, wet); q['Emission Strength'].default_value = mix(.13 if k[0] == 'h' else .07, .03 if k[0] == 'h' else .02, wet) * (.5 if k[4:] == 'F' else 1)
        # ---------- the hall is alive ----------
        kis = K(r, (3.96, 0.), (4.06, 1.), (12.6, 1.), (14.5, .45)); v = r - math.floor(r); beat = math.exp(-5 * v); blast = math.exp(-(r - 4) * 2.2) * (r >= 4)
        if inh:
            put_act(r, *act, o=(GX + O.x, GY + O.y, STAGE + O.z)); [p.pose(r) for p in CR]; cf.put(r); sh.put(r); q = .10 * abs(math.sin(math.pi * r)); dr = V((-.75, YS + 3.25, STAGE)) + O; dm.pose(P(lean=6 + 3 * math.sin(2 * math.pi * r), nk=10 + 5 * math.sin(2 * math.pi * r), nth=70, nkn=70, fth=66, fkn=70), (dr.x, dr.y), -math.pi / 2 + .02, rz=dr.z + .85, nh=(dr.x - .30, dr.y - .3, dr.z + 1.22 + .34 * abs(math.sin(math.pi * r))), fh=(dr.x + .40, dr.y - .3, dr.z + 1.22 + .38 * abs(math.sin(math.pi * (r + .5)))))
            ga = K(r, (7.46, 0.), (7.92, 1., 'o')) * 152 + 7 * math.exp(-(r - 7.92) * 3) * math.sin((r - 7.92) * 8) * (r > 7.92); gate((.60, 2.75, 0), (0, 0, -ga * D)); i = max(0, min(FN - 1, int(t * 15 + 1e-4)))
            if FD[0] != i:
                FD[0] = i
                for n in ('f', 'p'):
                    k = '%s%03d' % (n, i); IM[k] = IM.get(k) or bpy.data.images.load(os.path.join(HERE, 'feed', k + '.jpg'), check_existing=True); next(q for q in MATS['feed' + ('p' if n == 'p' else '')].node_tree.nodes if q.type == 'TEX_IMAGE').image = IM[k]
            hr = P_((hp.x, hp.y, 1.25)); sw = lambda i: math.sin(math.pi * r / 2 + i * 1.7); dimb = K(r, (3.95, 1.), (4.1, .35), (6.5, .5), (8, .25), (12.5, .25), (14.5, .8))
            for i, (B_, (tx, ty)) in enumerate(zip(BE, ((-1.5, 1.6), (-.4, .6), (.8, .8), (1.9, 1.8)))): B_.aim(P_((tx + .9 * sw(i), ty + .7 * sw(i + .8), .8)), 4200 * dimb * (.75 + .5 * beat), dimb * (.7 + .5 * beat))
            B1.aim(P_((GX + .02, GY, STAGE + .8)), 1650 * (1 + .5 * blast), .9 + .5 * blast); B1.L.data.color = mix(AM, (1, .82, .66), kis); B2.aim(P_((-.9, YS + 2.7, STAGE)), 700, 1); fo = K(r, (4.5, .0), (5.0, .62), (6.2, .9), (8, 1.), (15.5, 1.), (16.4, 0.)); FO.aim(hr - V((0, 0, .55)), 950 * fo, fo)
            MATS['blind'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = mix(3.2 * (.7 + .5 * beat), 1.1, kis) + 7 * blast; ec = mix((1, .62, .28, 1), (.45, .66, 1, 1), kis); bsdf('edge')['Base Color'].default_value = bsdf('edge')['Emission Color'].default_value = ec
            LS[0].data.energy = mix(1100, 760, kis); LS[0].data.color = mix((1, .62, .42), (1, .60, .58), kis)
            for i in (1, 3): LS[i].data.energy = mix(420, 170, kis) + 500 * blast; LS[i + 1].data.energy = mix(900 * (.8 + .35 * beat), 420, kis) + 900 * blast
            hs = K(r, (3.95, 1.), (4.1, .16), (7, .26), (12, .3), (14, .5)); K1.data.energy = 420 * mix(1, .5, kis); turn(K1, hr + V((0, 0, .35))); K2.data.energy = 170 * K(r, (3.9, 1.), (5, .25), (12, .25)); turn(K2, hr + V((0, 0, .5)))
            for L in HL: L.data.energy = 620 * hs
            GL.data.energy = 700 * K(r, (7.5, 0.), (8.8, 1.), (11.5, 1.), (13, .3)); FI.location = V((loc.x - 1.1, max(loc.y + .3, 3.7), O.z + 3.2)); turn(FI, hr); FI.data.energy = K(r, (3.9, 40.), (5, 60.), (8, 48.), (12, 60.), (15.5, 80.), (16.5, 10.))
            CE.data.energy = 9 * K(r, (13, 0.), (13.6, 1.), (16.4, 1.), (17.1, 0.))
            for L in AI: L.data.energy = 150 * K(r, (11, 0.), (12.6, 1.))
        wk = mix((.10, .13, .27, .27), (.05, .07, .13, .5), K(r, (14.2, 0.), (15.4, 1.))); world(wk[:3], wk[3]); S.cycles.sample_clamp_indirect = 3 if r < 15 else 10
        Storm2.now = dict(loc=tuple(loc), wet=loc.y < .15, bodies=[(V(J['head']), .16), (V(J['ns']), .08), (V(GJ['head']), .2)] if J['hip'].y < 1.0 else [])
        # ---------- picture ----------
        w = K(r, (14.6, 0.), (16.2, 1.)); hd = (loc - hr).length if inh else 8.4; A0 = dict(halos=[], focus=7.5 if r < 6 else hd + 2.4, blur=.8, top=.88, sat=1.15, gain=1.12); A1 = sr['air'] if sr else A0; ar = {k: mix(A0[k], A1[k], w) for k in ('focus', 'blur', 'top', 'sat', 'gain')}; ar['halos'] = [(p, q, col, k * w) for p, q, col, k in A1['halos']] if sr and out_ else []
        nb = [lambda path: soft_near(path, min(3.0, hd * .66))] if r < 16.6 else []
        caps = pop('"YOU KNOW HIM?"', (.5, .12), 1.15, t, tr(8.4), tr(11.62)) + pop('"NO."', (.50, .182), 2.0, t, tr(10), tr(11.62)); shake = kick(t, [tr(4)], .05, 15, 8) + kick(t, [tr(8)], .065, 17, 8) + kick(t, [tr(10)], .02) + kick(t, [tr(12)], .035, 15, 8) + kick(t, [tr(7.5)], .02) + sum(kick(t, [tr(q)], .008) for q in (0, 1, 2, 3, 13, 14, 15, 16)); roll = Sp(r, (6, 0.), (7.6, -1.6), (8.2, 1.2), (9, 0.), (11.5, 0.), (12.2, 2.0), (13.2, -1.4), (14.4, 1.2), (15.8, -.8), (17, 0.), (END, 0.))
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=roll, caps=caps, shake=shake, air=ar, pre=nb + (sr['pre'] if sr and out_ else []), post=[sr['post'][0]] if sr and out_ else [], figs=dict(hero=h, guard=bo), travel=1, blur_y=hr.y if inh else 0)
    return upd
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
