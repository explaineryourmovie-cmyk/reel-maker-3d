"""DAD CALLING, opening (2026-12-23): the concert inside CLUB 24. One hall, one camera axis, so pictures 1 to 3 can become one push-in without a cut.
1 crowd: he holds THAT'S MY GIRL up, she sings on stage and on the giant screen   2 kiss: everybody jumps, only he stands still   3 no: the guard asks, she says no
Every light has a lamp or a screen you can see. The live picture on the screen is a real render of the same characters (s1.jpg, s2.jpg).
python3 scene.py feed1|feed2|crowd|kiss|no [--rs 2 --spp 12 --out DIR]    feeds first, the hall loads them"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('KIT') or os.path.join(HERE, '../../tools'))
from reelkit import *
from lightkit import *
from rich import *
from stick_stage import shoot, air, proj
from stickfig import _me, Limb
STAGE, YS, SCR = 1.15, 4.9, (0, 8.6, 6.0, 5.6, 3.75)   # stage height, stage edge, screen x y z w h
GIRL = dict(sc=.97, dress=(.74, .012, .03), shoes=(.5, .01, .02), emit=.12); STAR = dict(sc=1.05, tee=(.72, .4, .07), shorts=(.02, .02, .03), pants=True, shoes=(.05, .05, .06), emit=.12)
# ---------- people ----------
class Hair:
    """long loose hair in real locks: a cap of hair, a parting and a curtain of strands that falls over the back"""
    def __init__(s, c, col=(.11, .035, .02), n=13, sc=1.0): m = gloss('hairg', col, .32, .02, var=.35, coat=.35); i = fid(); s.sc, s.n = sc, n; s.top = new(ball(), m, c, i); s.L = [Limb(6, m, c, i) for _ in range(n)]
    def put(s, J, f, wind=0.0, seed=1):
        H, u = V(J['head']), (V(J['head']) - V(J['neck'])).normalized(); f = (V(f) - u * V(f).dot(u)).normalized(); d = u.cross(f); q = s.sc; r = random.Random(seed)
        s.top.matrix_world = Matrix.Translation(H - f * .03 * q + u * .026 * q) @ Matrix((f, d, u)).transposed().to_4x4() @ Matrix.Diagonal((.156 * q, .168 * q, .163 * q, 1))
        for k, L in enumerate(s.L):
            a = (k / (s.n - 1) - .5) * 2; b = f * (-.09 - .06 * math.cos(a * 1.4)) + d * .135 * a; ln = .5 - .1 * abs(a); P_ = []
            for j in range(6): w = j / 5; P_.append(H + (u * .06 + b * (.8 + .5 * w) - V((0, 0, 1)) * ln * w - f * wind * w * w + d * .012 * math.sin(w * 6 + k * .6) + f * .012 * math.sin(w * 5 + k * .5)) * q)
            L.put(P_, .036 * q)
class Quiff:
    def __init__(s, c, sc=1.0, col=(.03, .022, .03)): m = gloss('quiff', col, .25, .02, var=.4); i = fid(); s.sc = sc; s.top = new(ball(), m, c, i); s.b = [Limb(4, m, c, i) for _ in range(5)]; j = fid(); s.g = [new(ball(), gloss('shades', (.01, .01, .015), .08), c, j) for _ in range(2)]
    def put(s, J, f):
        H, u = V(J['head']), (V(J['head']) - V(J['neck'])).normalized(); f = (V(f) - u * V(f).dot(u)).normalized(); d = u.cross(f); q = s.sc; M = Matrix((f, d, u)).transposed().to_4x4(); s.top.matrix_world = Matrix.Translation(H - f * .04 * q + u * .038 * q) @ M @ Matrix.Diagonal((.142 * q, .158 * q, .142 * q, 1))
        for k, L in enumerate(s.b): a = (k / 4 - .5) * .17; L.put([H + (d * a - f * .10 + u * .13) * q, H + (d * a - f * .02 + u * .185) * q, H + (d * a * .95 + f * .07 + u * .20) * q, H + (d * a * .85 + f * .125 + u * .165) * q], .046 * q)
        for o, e in zip(s.g, (-1, 1)): o.matrix_world = Matrix.Translation(H + (f * .135 + d * .062 * e + u * .015) * q) @ M @ Matrix.Diagonal((.03 * q, .052 * q, .036 * q, 1))
def mic(c, p, d, s=1.0):
    p, d = V(p), V(d).normalized(); b = Batch(c); m = metal('micb', (.05, .05, .06), .3, 0); h = metal('mich', (.5, .5, .54), .35, 0); b.tube(p - d * .1 * s, p + d * .12 * s, .017 * s, m, 12, .024 * s); b.blob(p + d * .155 * s, .042 * s, h, 14); b.tube(p + d * .118 * s, p + d * .13 * s, .036 * s, m, 12); b.done()
# ---------- the sign ----------
def pic_sign(name='signp', seed=3, mud=0.0):
    """cardboard and marker, made at a kitchen table: brown board, tape, thick wobbly strokes, one arrow that points at her"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W, H = 1500, 1000; r = random.Random(seed); g = np.random.default_rng(seed); n = np.asarray(Image.fromarray((g.random((90, 9)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5; n2 = g.random((H, W)) - .5; a = np.zeros((H, W, 3), np.float32); a[:] = (214, 176, 126); a += (n * 20 + n2 * 9)[..., None]; a -= ((np.arange(W) % 22 < 2) * 7)[None, :, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((44, 44, W - 44, H - 44), 26, fill=(250, 246, 236, 255)); d.line((W * .5, 44, W * .5 + 5, H - 44), fill=(205, 196, 178, 150), width=5)
    def word(t, x, y, z, col, sp=0.0):
        f = F_('MontserratXB.ttf', z)
        for ch in t:
            w = f.getlength(ch)
            if ch != ' ':
                q = Image.new('RGBA', (int(w + 90), int(z * 1.6))); e = ImageDraw.Draw(q); e.text((q.width / 2, q.height / 2), ch, font=f, fill=(*col, 255), anchor='mm', stroke_width=int(z * .012), stroke_fill=(*col, 255))
                for k in range(26): yy = r.uniform(0, q.height); e.line((0, yy, q.width, yy + r.uniform(-60, 60)), fill=(*[min(255, int(v + 26)) for v in col], 80), width=3)   # marker strokes
                m = Image.new('L', q.size); ImageDraw.Draw(m).text((q.width / 2, q.height / 2), ch, font=f, fill=255, anchor='mm', stroke_width=int(z * .012)); q.putalpha(m); q = q.rotate(r.uniform(-4.5, 4.5), Image.BICUBIC); im.paste(q, (int(x + w / 2 - q.width / 2), int(y - q.height / 2 + r.uniform(-9, 9))), q)
            x += w + sp * z
    word("THAT'S MY", 118, 270, 218, (26, 26, 34)); word('GIRL', 118, 640, 400, (206, 20, 34), .0)
    P_ = [(1180, 800), (1275, 700), (1322, 560), (1335, 440)]; [d.line((*p, *q), fill=(26, 26, 34, 255), width=44, joint='curve') for p, q in zip(P_, P_[1:])]; [d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(26, 26, 34, 255)) for x, y in P_]; d.polygon([(1240, 470), (1342, 330), (1420, 478)], fill=(26, 26, 34, 255))
    for x, y, q in ((40, 30, -38), (W - 40, 34, 40), (46, H - 36, 36), (W - 44, H - 34, -40)): t = Image.new('RGBA', (230, 70), (232, 214, 160, 190)).rotate(q, Image.BICUBIC, expand=True); im.paste(t, (int(x - t.width / 2), int(y - t.height / 2)), t)
    return picture(name, im, .85, .0)
def sign(c, w=1.12):
    def fn():
        h = w * 2 / 3; card(c, (0, -.012, 0), w, h, pic_sign()); rbox((0, 0, 0), (w * 1.004, .018, h * 1.004), cloth('board', (.42, .27, .14)), c, r=.004); b = Batch(c); b.box((0, .022, -.1), (.05, .022, h + .3), wood('stick', (.45, .28, .13), 2)); b.done()
    return group(c, fn, (0, 0, 0))
# ---------- the hall ----------
def cone(c, a, b_, r0, r1, col, k, name):
    """light you can see in the haze, from a lamp that is there. Only for the camera: it lights nothing"""
    if name not in MATS:
        m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = lambda t: T.nodes.new('ShaderNode' + t); o, mx, tr, em, lw, tc, sp, pw, mu, nz, gm = N('OutputMaterial'), N('MixShader'), N('BsdfTransparent'), N('Emission'), N('LayerWeight'), N('TexCoord'), N('SeparateXYZ'), N('Math'), N('Math'), N('TexNoise'), N('NewGeometry'); L = T.links.new
        iv, fz, m3, m4 = N('Math'), N('Math'), N('Math'), N('Math'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L(lw.outputs['Facing'], iv.inputs[1]); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.4; L(iv.outputs[0], pw.inputs[0]); L(tc.outputs['Object'], sp.inputs[0]); fz.operation = 'SUBTRACT'; fz.inputs[0].default_value = 1.0; L(sp.outputs[2], fz.inputs[1]); m4.operation = 'POWER'; m4.inputs[1].default_value = 1.5; L(fz.outputs[0], m4.inputs[0]); mu.operation = 'MULTIPLY'; L(pw.outputs[0], mu.inputs[0]); L(m4.outputs[0], mu.inputs[1])
        L(gm.outputs['Position'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 4; m3.operation = 'MULTIPLY'; L(mu.outputs[0], m3.inputs[0]); L(nz.outputs[0], m3.inputs[1]); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 1.0; add_ = N('AddShader'); st = N('Math'); st.name = 'st'; st.operation = 'MULTIPLY'; st.inputs[1].default_value = k * 2; L(m3.outputs[0], st.inputs[0]); L(st.outputs[0], em.inputs[1]); L(tr.outputs[0], add_.inputs[0]); L(em.outputs[0], add_.inputs[1]); L(add_.outputs[0], o.inputs[0]); MATS[name] = m
    seg = 40; vs = [(R * math.cos(2 * math.pi * i / seg), R * math.sin(2 * math.pi * i / seg), z) for z, R in ((0, r0), (1, r1)) for i in range(seg)]; me = bpy.data.meshes.new('cone'); me.from_pydata(vs, [], [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]); me.shade_smooth(); me.materials.append(MATS[name]); o = bpy.data.objects.new('cone', me); a, b_ = V(a), V(b_); d = b_ - a; o.matrix_world = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1)); o.pass_index = 999; c.objects.link(o)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; return o
def truss(b, p, q, m, w=.26):
    p, q = V(p), V(q); d = (q - p).normalized(); s = d.orthogonal().normalized(); t = d.cross(s); C = [(s * i + t * j) * w / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = max(2, int((q - p).length / w / 1.15)); X = [p.lerp(q, i / n) for i in range(n + 1)]
    [b.tube(p + e, q + e, .019, m, 8) for e in C]; [b.tube(X[i] + C[k], X[i + 1] + C[(k + 1) % 4], .009, m, 5) for i in range(n) for k in range(4)]
def head_(c, b, p, tgt, col, e=12, r=.12):
    """moving head lamp under a truss: yoke, body, lens. returns where the light leaves it"""
    p, tgt = V(p), V(tgt); m = metal('fixt', (.03, .032, .04), .35, .1); d = (tgt - p).normalized(); s = d.cross(V((0, 0, 1))); s = s.normalized() if s.length > .01 else V((1, 0, 0)); b.box(p + V((0, 0, .27)), (.24, .2, .1), m); [b.box(p + s * k * r * 1.25 + V((0, 0, .12)), (.03, .08, .3), m) for k in (-1, 1)]; b.tube(p - d * r * 1.3, p + d * r * 1.0, r, m, 18); q = p + d * r * 1.06; l = Batch(c, 999); l.tube(q - d * .01, q, r * .82, gloss('lens%s' % str(col), col, .3, e), 18); l.done().visible_shadow = False; return q + d * .02
def crowdman(c, x, y, i, r, mode, yaw=math.pi / 2, dark=1.0, phone_=None, low=0.0):
    """one person of the audience, own size, own clothes, own way of being happy"""
    COL = [(.05, .09, .17), (.10, .06, .15), (.05, .13, .13), (.16, .16, .19), (.07, .07, .09), (.17, .13, .07), (.06, .11, .08), (.13, .07, .10)]; tee = mul(COL[(i * 5 + 1) % 8], dark * 1.5); sc = r.uniform(.93, 1.07); k = i % 7
    f = Fig('p%d' % i, c, sc=sc, body=mul((.84, .82, .81), dark), far=mul((.4, .41, .47), dark), tee=tee, shorts=mul(COL[(i * 3) % 8], dark), pants=True, shoes=(.12, .12, .14), hair=[(.10, .05, .03), (.03, .025, .03), (.34, .2, .08)][i % 3] if k in (1, 4, 6) else None, cap=mul(COL[(i + 3) % 8], 1.6) if k == 2 else None, emit=.0)
    hop = r.uniform(0, .12) if mode in ('jump',) else 0; h = 1.32 * sc + hop - low; X = lambda a, b, q: (x + a, y + b, h + q); yaw = yaw + r.uniform(-.25, .25); a = r.uniform(-.06, .06)
    if mode == 'phone' or phone_: nh, fh = X(.13, .2, .50), X(-.13, .2, .43)
    elif mode == 'fist': nh, fh = X(.17 + a, .12, .57), X(-.25, .2, -.2)
    elif mode == 'heart': nh, fh = X(.05, .1, .56), X(-.05, .1, .56)
    elif mode == 'look': nh, fh = X(.3, .1, -.5), X(-.3, .1, -.5)
    else: nh, fh = X(.25 + a, .1 + a, .54), X(-.25 + a, .12 - a, .55 + a)
    J = f.pose(P(lean=r.uniform(-4, 6), nk=r.uniform(-10, 0), nth=r.uniform(0, 14), nkn=r.uniform(4, 22), fth=r.uniform(-10, 4)), (x, y), yaw, rz=.835 * sc + hop - low, nh=nh, fh=fh)
    if phone_:
        p = V(J['nh']) + V((-.0, -.045, .07)); o = rbox(p, (.092, .014, .185), gloss('phb', (.02, .02, .03), .2), c, r=.008); card(c, p + V((0, -.0085, 0)), .082, .168, phone_, idx=o.pass_index)
    return f, J
def feed_mat(which, e):
    from PIL import Image, ImageDraw
    p = os.path.join(HERE, which); im = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (1500, 1000), (90, 30, 30)); d = ImageDraw.Draw(im, 'RGBA'); W, H = im.size
    [d.line((W * i / 8, 0, W * i / 8, H), fill=(0, 0, 0, 70), width=2) for i in range(1, 8)]; [d.line((0, H * i / 5, W, H * i / 5), fill=(0, 0, 0, 70), width=2) for i in range(1, 5)]   # it is made of panels, like every real stage screen
    q = im.crop((int(W * .3), 0, int(W * .3 + H * .49), H)); return picture('feed', im, .5, e), picture('feedp', q, .3, 1.5)
def hall(c, feed, mood):
    """CLUB 24 from the inside: giant screen, trusses with real lamps, speakers, band gear, stage edge with the club's own neon name"""
    warm = mood == 'song'; blk = paint('hallw', (.030, .036, .062), (.05, .045, .06), age=.5); ir = metal('iron', (.07, .075, .09), .35, .1); fm, pm = feed_mat(feed, 1.35); sx, sy, sz, sw, sh = SCR; b = Batch(c, 20)
    b.box((0, 10.2, 5), (16, .3, 12), blk, r=.01); [b.box((s * 5.4, 5, 5), (.3, 14, 12), blk, r=.01) for s in (-1, 1)]; b.box((0, 4, 10.2), (16, 16, .2), blk)
    for i in range(-9, 10): b.box((i * .62, 10.0, 5), (.09, .12, 10), blk, r=.01)
    b.done(); fl = gloss('clubfl', (.022, .024, .034), .28, bumps=.05); rbox((0, 2.93, -.05), (14, 16.14, .1), fl, c, idx=3, r=0)   # ends at the back door of the hall
    # stage
    b = Batch(c, 21); dk = wood('stagef', (.035, .032, .042), 0, True, .22, .7, .28); b.box((0, YS + 2.4, STAGE - .06), (10.6, 4.9, .12), dk, r=.01); ply = paint('stagep', (.03, .032, .05), (.06, .055, .07), age=.4); b.box((0, YS + 2.5, STAGE / 2 - .06), (10.4, 4.6, STAGE - .1), ply); [b.box((-5 + i * .9, YS + .17, STAGE / 2 - .06), (.03, .05, STAGE - .16), ir) for i in range(13)]; b.box((0, YS - .06, STAGE - .06), (10.6, .03, .13), ir); b.done()
    n = Batch(c, 999); n.box((0, YS - .09, STAGE - .015), (10.6, .02, .022), gloss('edge', (1, .62, .28) if warm else (.45, .66, 1), .3, 2.6)); n.done()
    # screen in its frame, hung on chains
    b = Batch(c, 22); [b.box((sx, sy + .02, sz + s * (sh / 2 + .08)), (sw + .34, .24, .16), ir) for s in (-1, 1)]; [b.box((sx + s * (sw / 2 + .08), sy + .02, sz), (.16, .24, sh + .3), ir) for s in (-1, 1)]; b.box((sx, sy + .1, sz), (sw, .06, sh), blk); [b.tube((sx + s * sw * .36, sy, sz + sh / 2), (sx + s * sw * .36, sy, 10), .014, ir, 6) for s in (-1, 1)]; b.done(); card(c, (sx, sy + .055, sz), sw, sh, fm, idx=23)
    s_ = light('AREA', (sx, sy - .3, sz), (0, 0, 1.2), 1100, (1, .62, .42) if warm else (1, .60, .58), 3.6, c); s_.visible_glossy = False
    # speakers in a curve, left and right
    b = Batch(c, 24); sp, gr = gloss('spk', (.02, .021, .027), .5), metal('grill', (.05, .052, .06), .5, 0)
    for s in (-1, 1):
        for i in range(8): a = .05 * i; z = 8.0 - i * .38; y = YS + .5 - .012 * i * i * 1.6; b.box((s * 2.52, y, z), (.92, .5, .37), sp, rot=(a, 0, 0)); b.box((s * 2.52, y - .26, z), (.82, .02, .29), gr, rot=(a, 0, 0)); [b.tube((s * 2.52 + q, y - .27, z), (s * 2.52 + q, y - .285, z), .1, sp, 14) for q in (-.24, .24)]
        b.tube((s * 2.52, YS + .5, 7.9), (s * 2.52, YS + .5, 10), .02, ir, 6); [b.box((s * (2.6 + .95 * k), YS - .5, .36), (.9, .7, .7), sp) for k in (0, 1, 2)]; [b.tube((s * (2.6 + .95 * k), YS - .87, .36), (s * (2.6 + .95 * k), YS - .855, .36), .27, gr, 20) for k in (0, 1, 2)]
    b.done()
    # band gear: drums on a riser, amps, monitors, cables
    b = Batch(c, 25); ch = metal('chrome', (.6, .6, .64), .2, 0); dr = gloss('drum', (.10, .02, .03), .2); hd = gloss('dhead', (.72, .7, .66), .5); X, Y = -.75, YS + 2.7; b.box((X, Y + .1, STAGE + .16), (2.0, 1.4, .3), ply); z = STAGE + .32; b.tube((X, Y - .3, z + .3), (X, Y + .1, z + .3), .3, dr, 26); b.tube((X, Y - .315, z + .3), (X, Y - .3, z + .3), .28, hd, 26); [b.tube((X + q, Y - .1, z + .62), (X + q, Y - .02, z + .84), .15, dr, 18) for q in (-.2, .2)]; b.tube((X + .55, Y - .1, z + .3), (X + .55, Y - .1, z + .62), .21, dr, 20); b.tube((X - .5, Y - .1, z + .4), (X - .5, Y - .1, z + .58), .17, ch, 20)
    for q, h, t in ((-.72, .98, .2), (.78, 1.05, -.2), (.42, 1.2, -.1)): b.tube((X + q, Y, z), (X + q, Y, z + h), .011, ch, 6); b.turn((X + q, Y, z + h), [(0, .24), (.02, .06), (.03, .001)], gloss('cymb', (.75, .5, .16), .2), 22, rot=(.25, t, 0))
    for x in (-2.5, 2.35): b.box((x, YS + 3.0, STAGE + .5), (.9, .45, 1.0), sp); [b.tube((x + i, YS + 2.76, STAGE + j), (x + i, YS + 2.75, STAGE + j), .18, gr, 18) for i in (-.21, .21) for j in (.27, .7)]
    for x in (-1.7, 2.1): b.box((x, YS + .38, STAGE + .13), (.62, .4, .26), sp, rot=(-.45, 0, 0))
    b.done(); t = text('CLUB 24', (X, Y - .325, z + .3), .11, mat('drt', (.05, .04, .06)), c, FONT); t.pass_index = 25
    # trusses and lamps
    b = Batch(c, 26); truss(b, (-5, YS + .2, 8.55), (5, YS + .2, 8.55), ir, .34); truss(b, (-5, 2.0, 7.4), (5, 2.0, 7.4), ir, .3); [truss(b, (s * 4.7, YS + .2, STAGE), (s * 4.7, YS + .2, 8.5), ir, .34) for s in (-1, 1)]
    for s in (-1, 1):   # warm audience lamps on the side towers: they light the crowd from behind
        w = Batch(c, 999)
        for i in range(5):
            z = 1.95 + i * .58; b.box((s * 2.44, YS + .05, z), (.56, .14, .5), ir); [b.tube((s * 2.44 + q, YS - .02, z), (s * 2.44 + q, YS - .05, z), .125, metal('fixt', (.03, .032, .04), .35, .1), 18) for q in (-.135, .135)]; [w.tube((s * 2.44 + q, YS - .05, z), (s * 2.44 + q, YS - .056, z), .1, gloss('blind', (1, .66, .34), .3, 3.2 if warm else 1.1), 18) for q in (-.135, .135)]
        w.done(); L_ = light('AREA', (s * 2.44, YS - .15, 3.4), (s * .4, 0, 1.2), 420 if warm else 170, (1, .66, .36), 1.6, c); L_.visible_glossy = False; rim(c, (s * 2.35, YS - .3, 3.3), (-s * .5, .2, 1.45), 900 if warm else 420, (1, .62, .32), 62, .08)
    [light('AREA', (x, YS - .6, 7.6), (x, YS + .2, 8.55), 60, (.5, .62, 1), .8, c) for x in (-3, 0, 3)]
    return b, pm, s_
def near_blur(dst, z0=3.6, px=9):
    """people right in front of the lens go soft, like on a real camera"""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(dst).convert('RGB'); W, H = im.size; z = np.load(dst + '.z.npy'); m = Image.fromarray(((z < z0) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(px * W / 1080)); a = np.asarray(m, np.float32)[..., None] / 255; Image.fromarray((np.asarray(im, np.float32) * (1 - a) + np.asarray(im.filter(ImageFilter.GaussianBlur(px * W / 1080)), np.float32) * a).astype(np.uint8)).save(dst)
def fan(y): return 1
# ---------- the live picture on the screen ----------
def feed_back(c, warm=True):
    b = Batch(c, 3); g = G('fback', (0, 0, 0), 1, 0, 1); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; n = g.noise(v, .8, 4); g.set('Emission Color', g.mix(g.ramp(g.add(Z, g.mul(n, 1.2)), .6, 3.6), (.34, .055, .05), (.02, .02, .075))); rbox((0, 4, 1.5), (16, .02, 9), g.m, c, idx=3, r=0); rn = random.Random(5)
    for i in range(34): x = rn.uniform(-2.3, 2.3); z = rn.uniform(.1, 2.75); m = gloss('bok%d' % (i % 3), ((1, .55, .2), (1, .34, .22), (.95, .75, .5))[i % 3], 1, .75); b.tube((x, 3.0 + .02 * i, z), (x, 2.99 + .02 * i, z), rn.uniform(.05, .17), m, 26)
    b.idx = 999; b.done()
def s_feed1(c, cam):
    world((.2, .16, .3), .35); feed_back(c); g = Fig('girl', c, **GIRL); h = Hair(c, sc=.97); yaw = -.5; f = V((math.cos(yaw), math.sin(yaw), 0)); H = V((.27, -.36, 1.46)); J = g.pose(P(lean=-6, nk=-4), (0, 0), yaw, nh=(.24, -.3, 1.40), fh=(.55, .30, 1.75)); h.put(J, f, .12); m = V(J['nh']); mic(c, m + V((0, -.03, .05)), V(J['head']) + f * .13 - m, 1.15)
    pool(c, (1.6, -2.4, 3.9), (0, 0, 1.4), 330, (1, .76, .52), 40); rim(c, (-1.6, 2.2, 3.2), (0, 0, 1.4), 420, (1, .5, .3), 45); rim(c, (1.9, 2, 2.8), (0, 0, 1.4), 200, (.5, .6, 1), 45)
    return dict(cam=((.05, -4.4, 1.46), (.1, 0, 1.44), 14.5), air=dict(focus=5.2, blur=5, top=1, sat=1.15))
def s_feed2(c, cam):
    world((.2, .16, .3), .32); feed_back(c); g = Fig('girl', c, **GIRL); s = Fig('star', c, **STAR); h = Hair(c, sc=.97); q = Quiff(c, 1.05); Js = s.pose(P(lean=8, nk=15, nth=6), (.265, 0), math.pi, nh=(-.22, -.18, 1.14), fh=(-.26, .10, 1.50)); Jg = g.pose(P(lean=6, nk=-10, nth=4), (-.215, 0), 0, rz=.89, nh=(.30, -.16, 1.42), fh=(.3, .16, 1.5)); h.put(Jg, (1, 0, 0), .04); q.put(Js, (-1, 0, 0)); [setattr(o, 'hide_render', True) for o in q.g]
    print('heads', V(Jg['head']), V(Js['head']), (V(Jg['head']) - V(Js['head'])).length)
    pool(c, (-.3, -3.0, 3.9), (0, 0, 1.5), 250, (1, .74, .56), 40); rim(c, (-2, 2.2, 2.9), (0, 0, 1.4), 420, (1, .42, .3), 45); rim(c, (2, 2.2, 2.9), (0, 0, 1.4), 420, (1, .66, .36), 45)
    return dict(cam=((0, -4.4, 1.52), (.02, 0, 1.47), 14), air=dict(focus=5.2, blur=5, top=1, sat=1.15))
# ---------- 1 the packed concert ----------
def audience(c, r, spots, modes, pm, keep=lambda x, y: True, dark=1.0, start=0, low=0.0):
    for i, (x, y) in enumerate(spots):
        if keep(x, y): m = modes[(i * 3 + int(abs(x) * 10)) % len(modes)]; crowdman(c, x, y, start + i, r, m, dark=dark, phone_=pm if m == 'phone' else None, low=low)
def rows(r, ys, step=.56):
    out = []
    for k, y in enumerate(ys): w = .30 * (y + 5.4) + .5; n = int(2 * w / step); out += [(-w + (i + .5 * (k % 2) + r.uniform(-.16, .16)) * step, y + r.uniform(-.12, .12)) for i in range(n + 1)]
    return out
def lamps(c, b, L):
    for k, (p, t, col, e, w, vis) in enumerate(L):
        q = head_(c, b, p, t, col, 14 if vis else 1.5); d = (V(t) - q)
        if e: light('SPOT', q, t, e, col, .05, c, w, .5)
        if vis: n = d.normalized() * d.length * .92; cone(c, q, q + n, .09, math.tan(w * D / 2) * d.length * .72, col, vis, 'beam%s%.2f' % (str(col), vis))
def s_crowd(c, cam):
    r = random.Random(12); world((.10, .13, .26), .24); b, pm, sl = hall(c, 's1.jpg', 'song'); G0 = V((1.15, YS + 1.35, STAGE)); AM, BL = (1, .72, .42), (.32, .48, 1)
    lamps(c, b, [((1.9, YS + .2, 8.1), (1.15, YS + 1.3, STAGE + .8), AM, 1700, 13, .6)] + [((x, YS + .2, 8.1), (tx, ty, .8), cl, 4200, 22, .20) for x, tx, ty, cl in ((-4.0, -1.5, 1.6, BL), (-2.9, -.2, .2, BL), (3.1, .6, .6, BL), (4.1, 1.9, 1.8, BL))] + [((-1.4, YS + .2, 8.1), (-.9, YS + 2.7, STAGE), BL, 700, 22, .16), ((.3, YS + .2, 8.1), (0, YS + 2.4, STAGE), AM, 0, 14, 0)]); b.done()
    g = Fig('girl', c, **GIRL); h = Hair(c, sc=.97); J = g.pose(P(lean=-5, nk=-6, nth=10, nkn=14), (G0.x, G0.y), -math.pi / 2 - .35, rz=STAGE + .81, nh=(G0.x - .13, G0.y - .28, STAGE + 1.42), fh=(G0.x + .5, G0.y - .1, STAGE + 1.75)); f = V((-.34, -.94, 0)); h.put(J, f, .06); m = V(J['nh']); mic(c, m + V((0, -.03, .05)), V(J['head']) + f * .13 - m, 1.1)
    dm = Fig('drm', c, tee=(.05, .05, .07), shorts=(.03, .03, .04), body=(.5, .5, .55), far=(.3, .3, .35)); dm.pose(P(lean=6, nk=10, nth=70, nkn=70, fth=66, fkn=70), (-.75, YS + 3.25), -math.pi / 2, rz=STAGE + .85, nh=(-1.05, YS + 2.95, STAGE + 1.5), fh=(-.35, YS + 2.95, STAGE + 1.65))
    X = -.32; he = Fig('hero', c, **HERO); S0 = V((X + .10, -.12, 2.30)); J = he.pose(P(lean=-4, nk=-14, nth=4, nkn=4, fth=-6, fkn=4), (X, 0), 1.02, nh=(X + .37, -.17, 2.0), fh=(X - .30, -.06, 1.93)); sg = sign(c, 1.16); sg(S0, (-.06, -.045, -.06))
    audience(c, r, rows(r, (.95, 1.55, 2.15, 2.8)), ['up', 'phone', 'fist', 'up', 'heart', 'phone', 'up'], pm, lambda x, y: not (abs(x - X) < .34 and y < 1.2)); audience(c, r, [(-1.12, -.25), (.72, -.05), (1.22, -.55)], ['up', 'fist', 'phone'], pm, start=70); audience(c, r, [(-.60, -2.45), (.66, -2.6)], ['up', 'fist'], pm, start=80, dark=.5)
    K1 = light('SPOT', (2.3, 1.9, 5.2), (X, 0, 1.6), 420, (1, .74, .46), .10, c, 34, .7); light('SPOT', (-1.9, -3.2, 4.4), (X, -.1, 1.9), 170, (1, .84, .66), .1, c, 26, .6); light('AREA', (-1.6, -4.6, 3.4), (X, 0, 1.4), 40, (.56, .64, 1), 2.2, c).visible_glossy = False; [light('SPOT', (q, -1.6, 7.0), (q * .45, 1.7, 1.2), 620, (1, .62, .34), .1, c, 58, .8) for q in (-2.4, 2.6)]   # house lights over the crowd, off as soon as she kisses him
    return dict(cam=((.0, -5.3, 1.95), (.0, 0, 2.62), 51), post=[near_blur], air=dict(focus=7.5, blur=.8, top=.88, sat=1.15, gain=1.12))
def confetti_(c, n, seed, zone, cols, size=.05):
    r = random.Random(seed); B = [Batch(c, 999) for _ in cols]
    for i in range(n): k = i % len(cols); s = size * r.uniform(.6, 1.2); B[k].box((r.uniform(*zone[0]), r.uniform(*zone[1]), r.uniform(*zone[2])), (s, .003, s * .55), gloss('cf%d' % k, cols[k], .4, .12), rot=tuple(r.uniform(0, 6) for _ in range(3)), r=.001)
    [q.done() for q in B]
def star_pair(c, x, y, z):
    g = Fig('girl', c, **GIRL); s = Fig('star', c, **STAR); h = Hair(c, sc=.97); q = Quiff(c, 1.05); Js = s.pose(P(lean=8, nk=15, nth=6), (x + .265, y), math.pi, rz=z + .87, nh=(x - .2, y - .17, z + 1.12), fh=(x - .12, y + .13, z + 1.62)); Jg = g.pose(P(lean=6, nk=-14, nth=4), (x - .215, y), 0, rz=z + .89, nh=(x + .26, y - .16, z + 1.42), fh=(x + .3, y + .16, z + 1.5)); h.put(Jg, (1, 0, 0), .02); q.put(Js, (-1, 0, 0)); [setattr(o, 'hide_render', True) for o in q.g]; return g, s
def s_kiss(c, cam):
    r = random.Random(5); world((.10, .13, .28), .26); b, pm, sl = hall(c, 's2.jpg', 'kiss'); WH, BL = (1, .8, .62), (.3, .46, 1)
    lamps(c, b, [((1.7, YS + .2, 8.1), (1.05, YS + 1.3, STAGE + .8), WH, 1600, 15, .5), ((-3.2, YS + .2, 8.1), (-1.5, 1.6, 1), BL, 4200, 26, .16), ((3.3, YS + .2, 8.1), (1.8, 1.4, 1), BL, 4200, 26, .16)]); b.done(); star_pair(c, 1.05, YS + 1.3, STAGE)
    X = -.08; he = Fig('hero', c, **HERO); J = he.pose(P(lean=2, nk=-12, nth=2, nkn=3, fth=-3, fkn=3), (X, -.35), 1.18, nh=(X + .3, -.5, .97), fh=(X - .26, -.3, .78)); sg = sign(c, .92); sg(V(J['nh']) + V((.30, .035, -.37)), (.03, .30, -.08))
    see = lambda x, y: abs(x - 1.05 * (y + 5) / 11.2) < .34; q_ = rows(r, (.75, 1.4, 2.05, 2.75)); audience(c, r, q_, ['up', 'jump', 'up', 'phone', 'jump', 'fist', 'heart'], pm, lambda x, y: not (abs(x - X) < .46 and y < 1.0) and not see(x, y)); audience(c, r, q_, ['look'], pm, lambda x, y: see(x, y) and not (abs(x - X) < .46 and y < 1.0), start=50); audience(c, r, [(-1.05, -.3), (1.1, -.2), (-1.28, -1.3)], ['jump', 'up', 'up'], pm, start=70); audience(c, r, [(-.62, -2.4), (.68, -2.5)], ['up', 'up'], pm, start=80, dark=.4)
    confetti_(c, 330, 4, ((-3.4, 3.4), (-1.6, 7), (1.6, 8.2)), [(.85, .06, .08), (.95, .8, .5), (.9, .88, .86)], .085)
    light('AREA', (-1.2, -4.8, 3.2), (X, 0, 1.2), 62, (.5, .62, 1), 2, c).visible_glossy = False; light('SPOT', (.6, 2.0, 7.2), (X, -.35, 1.2), 520, (.72, .82, 1), .07, c, 13, .35)
    return dict(cam=((.0, -5.0, 1.45), (.0, 0, 2.30), 51), post=[near_blur], air=dict(focus=7.5, blur=.8, top=.88, sat=1.15, gain=1.12))
def sec_text(c, J, f, w=.27):
    u = (V(J['neck']) - V(J['hip'])).normalized(); f = V(f).normalized(); d = u.cross(f); t = text('SECURITY', V(J['hip']).lerp(V(J['neck']), .46) + f * .194 + V((.04, 0, 0)), .052, mat('sect', (.95, .93, .85), .25), c, FONT); t.rotation_euler = Matrix((d, u, f)).transposed().to_euler(); t.pass_index = 999; return t
def s_no(c, cam):
    r = random.Random(8); world((.10, .13, .28), .32); b, pm, sl = hall(c, 's3.jpg', 'kiss'); YP = YS - .72; X = -.62; WH, BL = (.86, .92, 1), (.3, .46, 1); sl.data.energy = 330
    lamps(c, b, [((-2.4, YS + .2, 8.1), (-1.6, YS + 2.4, STAGE), BL, 500, 22, .12)])
    F0 = head_(c, b, (-.35, 2.0, 6.95), (X, YP, .6), WH, 16); light('SPOT', F0, (X + .05, YP, .7), 900, WH, .05, c, 17, .3); cone(c, F0, (X, YP + .1, .1), .08, .8, (.6, .74, 1), .10, 'fbeam'); b.done()
    he = Fig('hero', c, **HERO); J = he.pose(P(lean=9, nk=34, nth=16, nkn=16, fth=-8, fkn=10), (X, YP), 0, nh=(X + .32, YP - .16, 1.10), fh=(X + .1, YP + .12, .82))
    gy = math.pi + .95; gu = Fig('guard', c, sc=1.12, tee=(.016, .017, .022), shorts=(.03, .032, .045), pants=True, shoes=(.02, .02, .02), cap=(.02, .02, .026), emit=.08); gf = V((math.cos(gy), math.sin(gy), 0)); Jg = gu.pose(P(lean=2, nk=-8, nth=10, nkn=6, fth=-10, fkn=4), (X + .78, YP + .05), gy, nh=(X + .17, YP - .15, 1.24), fh=(X + 1.0, YP + .02, 2.0), bulk=1.22); sec_text(c, Jg, (-.30, -.95, 0))
    GX = .62; g = Fig('girl', c, **GIRL); h = Hair(c, sc=.97); gz = STAGE; Ja = g.pose(P(lean=-3, nk=14, nth=4, nkn=4, fth=-6), (GX, YS + .55), math.pi, rz=gz + .8, nh=(GX - .42, YS + .3, gz + 1.18), fh=(GX + .1, YS + .7, gz + .85)); h.put(Ja, (-1, 0, 0), -.02)
    s = Fig('star', c, **STAR); q = Quiff(c, 1.05); Js = s.pose(P(lean=2, nk=6, nth=4, fth=-6), (GX + .52, YS + .75), math.pi, rz=gz + .87, nh=(GX + .06, YS + .36, gz + 1.0), fh=(GX + .6, YS + .9, gz + .8)); q.put(Js, (-1, 0, 0))
    sg = sign(c, .95); sg((.10, YP - .42, .17), (-52 * D, 0, .12))
    # crowd barrier between us and them, phones up: everybody films it
    ir = MATS['iron']; b = Batch(c, 27); yb = 2.75; [b.tube((-3, yb, z), (3, yb, z), .024, ir, 10) for z in (.95, .2)]; [b.tube((-3 + i * .125, yb, .2), (-3 + i * .125, yb, .95), .009, ir, 6) for i in range(49)]; b.done()
    audience(c, r, [(.62, .7), (-.60, .9)], ['phone'], pm, dark=.5, start=60, low=.42)
    light('AREA', (-.6, -.6, 3.4), (0, YP, 1.2), 46, (.55, .66, 1), 1.8, c).visible_glossy = False; light('SPOT', (2.2, 2.2, 7.0), (GX + .2, YS + .6, STAGE + 1), 700, (1, .78, .58), .06, c, 19, .4)
    return dict(cam=((.12, -2.6, 2.35), (.12, YS, 1.60), 34), post=[near_blur], air=dict(focus=8.6, blur=.9, top=.85, sat=1.12, gain=1.12), caps=pop('"YOU KNOW HIM?"', (.5, .12), 1.15, 9, 0) + pop('"NO."', (.50, .182), 2.0, 9, 0))
def s_feed3(c, cam): world((.2, .16, .3), .32); feed_back(c); return dict(cam=((0, -4.4, 1.52), (.02, 0, 1.47), 14), air=dict(focus=5.2, blur=6, top=1, sat=1.15))
SHOTS = dict(feed3=(s_feed3, 750, 500, 's3.jpg'), feed1=(s_feed1, 750, 500, 's1.jpg'), feed2=(s_feed2, 750, 500, 's2.jpg'), crowd=(s_crowd, 540, 960, None), kiss=(s_kiss, 540, 960, None), no=(s_no, 540, 960, None))
def run(n, rs, spp, out):
    fn, W, H, save = SHOTS[n]; [q.clear() for q in (_me, MATS)]; stickfig._id[0], stickfig._fid[0] = 100, 1000; cam = setup(W, H, rs, spp); S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; d = fn(coll('b'), cam); look(cam, *d['cam'], d.get('roll', 0)); p = os.path.join(out, n + '.png'); os.makedirs(out, exist_ok=True)
    shoot(p, ink=9 if rs > 1 else 5, inkz=9); [q(p) for q in d.get('post', [])]; air(p, **d['air']); finish(p, d.get('caps', []))
    if save: from PIL import Image; Image.open(p).convert('RGB').resize((1500, 1000)).save(os.path.join(HERE, save), quality=94)
if __name__ == '__main__':
    A = sys.argv; g_ = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
    [run(n, g_('--rs', 1), g_('--spp', 6), g_('--out', '/tmp/s')) for n in A[1].split(',')]
