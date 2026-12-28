"""GET UP! 0:00-0:06, the hook in motion (28 Dec). Look of killshot.py + memory.py (the approved stills). 150 BPM song = 12 frames a beat, beat k on frame 12k.
python hook.py OUT mode i/n [frames]   mode draft = small, no finish; full = 540x960 with the whole finish.   python hook.py check = poses only, lists what is wrong
fall    0- 65  the camera rides the giant's glove into dad's jaw, contact on beat 1 (12); he falls in slow motion, the camera rolls down with him, he lands on beat 5 (60)
dream  44-115  from the floor beside him: the boy screams DAD!!, hits the canvas, reaches for him, young mom screams, all slow, soft, glowing (Anisagi: dreamy, dad can't hear it).
               Her hand shuts the boy's eyes on beat 8 (96), dad's own eyes sink
room  102-191  the grown son with the gloves, 10 YEARS LATER
hook_join.py burns one into the other: no fire round the edges (Anisagi 28 Dec: it looked like a photo frame), the fire eats across the picture"""
import look, garb; REC = []; _G = garb.Garb
class GarbR(_G):
    def __init__(s, *a, **k): super().__init__(*a, **k); REC.append(s)
garb.Garb = GarbR
def seen_(ax, ay, bx, by, W, H):
    """how much of a line lies inside the picture, in picture widths"""
    t0, t1, dx, dy = 0., 1., bx - ax, by - ay
    for p, q in ((-dx, ax), (dx, W - ax), (-dy, ay), (dy, H - ay)):
        if abs(p) < 1e-9:
            if q < 0: return 0.
        elif p < 0: t0 = max(t0, q / p)
        else: t1 = min(t1, q / p)
    return max(0., t1 - t0) * math.hypot(dx, dy) / W
import math, inspect      # a drop that flies right past the lens became a white scratch over the whole picture: such a drop is thrown out of the frame (never skipped, the others must keep their dice)
_s = inspect.getsource(garb.spray); _a = "L_ = math.hypot(bx - ax, by - ay) + 1e-3;"; assert _s.count(_a) == 1
exec(_s.replace(_a, _a + " far = L_ > .55 * W * K_; SCR.append((seen_(ax, ay, bx, by, W * K_, H * K_), *[round(v / K_ / W, 5) for v in (ax, ay, bx, by)], bl)) if far and seen_(ax, ay, bx, by, W * K_, H * K_) > .1 else 0; ax, ay, bx, by = (-9e3, -9e3, -9e3, -9e3) if far else (ax, ay, bx, by);"), garb.__dict__); garb.SCR, garb.seen_ = [], seen_
import punch as pu, bmesh
from memory import *
from PIL import ImageDraw
from garb import vest, shortleg, pelvis, sleeve
_rr = ImageDraw.ImageDraw.rounded_rectangle
def rr_(s, xy, radius=0, *a, **k):
    """PIL stops with "x1 must be greater than x0" for some sizes (round corners as wide as the box): one shadow in the crowd killed 20 frames of a run"""
    for r in (radius, radius * .97, radius * .8, 0):
        try: return _rr(s, xy, r, *a, **k)
        except ValueError: pass
ImageDraw.ImageDraw.rounded_rectangle = rr_
look_ = pu.look_; END = 192; FC = 12
class Cloth:
    """the cloth of dress_man() that follows the body: pushed back by where the body was a moment ago"""
    def __init__(s, sc, bulk, seed, tuck): s.G, s.a = REC[:], (sc, bulk, seed, tuck); REC.clear()
    def put(s, J, J0, k=.8, wind=0.):
        sc, bu, seed, tuck = s.a; s.caps(J, sc); W = ((V(J0['hip']) - V(J['hip'])) + (V(J0['neck']) - V(J['neck']))) * .5 * k; W = W * min(1., .16 * sc / max(W.length, 1e-6)); W.z += wind; G_ = s.G
        vest(G_[0], J, sc, bu, W * (0. if tuck else 1.), seed, (.060 / .52) if tuck else -.14); [shortleg(G_[1 + i], J, q, sc, bu, W * .55, seed + 2 + i * 1.9) for i, q in enumerate('nf')]
        pelvis(G_[3], J, sc, bu, .045, -.12, .128, seed, .5, .12); pelvis(G_[4], J, sc, bu, .085, .025, (.158 if tuck else .139), seed, .4); [sleeve(G_[5 + i], J, q, sc, bu, W * .3, seed + 5 + i) for i, q in enumerate('nf') if len(G_) > 5 + i]
    def caps(s, J, sc):
        """seen from above, the top of a sleeve is an open pipe next to the vest (a dark hole on the shoulder): a ball of the same shirt closes it"""
        if len(s.G) < 7 or getattr(s.G[5], 'nocap', False): return
        for g, q in zip(s.G[5:7], 'nf'):      # kept on the sleeve itself: some shots make a new Cloth for every frame
            if not hasattr(g, 'ball'):
                me = bpy.data.meshes.new('cap'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=.069 * sc); [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); bm.free(); me.materials.append(g.o.data.materials[0]); g.ball = bpy.data.objects.new('cap', me); g.o.users_collection[0].objects.link(g.ball)
            g.ball.pass_index = g.o.pass_index; g.ball.data.materials[0] = g.o.data.materials[0]; g.ball.hide_render = g.o.hide_render; a = V(J[q + 's']); g.ball.location = a + (V(J['neck']) - a) * .20
def warp(T, f):
    for (a, u), (b, v) in zip(T, T[1:]):
        if f <= b: return u + (v - u) * (f - a) / (b - a)
    return T[-1][1]
# ---------- 1: the punch and the fall
class Fall:
    T = [(0, -.098), (8, -.040), (12, 0.), (14, .012), (17, .060), (40, .205), (52, .345), (60, .455), (80, .60)]
    def __init__(s, c):
        me = dc_hall(c); canvas_(dict(canvas=me)); s.g = giant(c); [setattr(o, 'hide_render', True) for t in s.g.scar.x for l in t for o in l.t + l.b]; s.d = Man(c, 'dad', DAD); Jd, Jg = s.pose(.06)
        [setattr(o, 'hide_render', True) for o in s.g.a.arm['f'].t + s.g.a.arm['f'].b + s.g.g['f'].objs]
        dirty(c, 'dad', DAD, 1.2, .8); dirty(c, 'giant', GIANT, 1.2, .45); leather(c, 'gldad', RED_GLOVE); leather(c, 'glgiant', (.022, .022, .028)); REC.clear()
        dress_man(c, 'dad', s.d, Jd, (.035, .20, .23), (.30, .135, .014), (.55, .52, .45), (0, 0, 0), True, 0., 1., 1., .22, gloss('dadunder', (.02, .12, .14), .8, .05), True); s.cd = Cloth(1., 1., 1., True); dress_man(c, 'giant', s.g, Jg, (.050, .050, .060), (.23, .012, .022), (.55, .33, .06), (0, 0, 0), False, .50, GB, 3., .30); s.cg = Cloth(GSC, GB, 3., False)
        light('SPOT', (-3.0, 1.8, RH + 2.6), (-.5, 0, RH + 1.2), 2200, (.45, .62, 1), .12, c, 40); light('SPOT', (2.6, 2.0, RH + 2.8), (.2, 0, RH + 1.4), 2200, (1, .42, .26), .12, c, 40); s.A = finish_air(lamps=False)
    def gain(s, f): return K(f, (6, 1.0), (13, 1.4))      # the black glove right at the lens must stay black
    def body(s, a):
        q = lambda *k: K(a, *k); b = dict(x=q((-.08, -.56), (0., -.58), (.012, -.60), (.06, -.80, 'o'), (.45, -1.12)), z=q((-.08, .84), (0., .85), (.012, .86), (.06, .97, 'o'), (.14, .98), (.25, .80, 'i'), (.45, .13, 'i')), lean=q((-.08, 10.), (0., 4.), (.012, 0.), (.06, -36., 'o'), (.45, -88.)), nk=q((-.08, 12.), (0., 4.), (.012, -14., 'l'), (.06, -46., 'o'), (.20, -40.), (.45, -3.)))
        L = {k: q((-.08, u0), (.012, u1), (.06, u2, 'o'), (.45, u3)) for k, u0, u1, u2, u3 in (('nth', 14, 16, 62, 90), ('nkn', 18, 14, 26, 6), ('fth', -14, -12, 22, 126), ('fkn', 14, 14, 64, 86), ('ntoe', 0, 0, 40, 10), ('ftoe', 0, 0, 25, 20))}; b['P'] = P(lean=b['lean'], nk=b['nk'], **L); n = V(pu.tor({**b, 'y': 0.}, 1, 1.)[1]); b['hd'] = V(pu.tor({**b, 'y': 0.}, 1, 1.)[2])
        nh = n + V((.22, -.24, -.26)); b['nh'] = nh.lerp(V((-1.26, -.36, RH + .86)), q((0., 0.), (.06, 1., 'o'))) if a < .06 else n + V((q((.06, -.17), (.12, .30), (.20, .36), (.45, .10)), q((.06, -.36), (.12, -.44), (.20, -.36)), q((.06, -.53), (.12, -.30), (.20, .12), (.33, .44), (.45, .08, 'i')))); b['fh'] = n + V((.26, .20, -.18)) if a < 0 else n + V((q((0., .26), (.06, .47), (.45, -.18)), q((0., .20), (.06, .42)), q((0., -.18), (.06, -.59), (.20, .06), (.33, .30), (.45, .06, 'i')))); return b
    def big(s, a):
        q = lambda *k: K(a, *k); b = dict(x=q((-.08, .52), (0., .32, 'l'), (.06, .08, 'o'), (.45, -.04)), z=q((-.08, 1.08), (0., 1.05), (.45, 1.02)), lean=q((-.08, 12.), (0., 28., 'l'), (.06, 33., 'o'), (.45, 40.)), nk=q((-.08, -4.), (.45, -2.)), tw=q((-.08, 62.), (0., -28., 'l'), (.06, -55., 'o'), (.45, -66.))); lf = q((-.08, 0.), (-.01, 1.)); b['nf'] = (.02 - .50 * lf, .10 * math.sin(PI * lf)); b['ff'] = (1.02, 0.); return b
    def pose(s, a, only=False):
        d, g = s.body(a), s.big(a); hit = lambda t: s.body(t)['hd'] + V((.17, -.05, -.01)) + V((.06, -.08, .02)); n = V(pu.tor({**g, 'y': .16}, -1, GSC)[1]); u = K(a, (-.110, 0.), (0., 1., 'l')); u = .45 * u + .55 * u * u; w = 4 * u * (1 - u)
        nh = (n + V((.80, -.40, -.06))).lerp(hit(0.), u) + V((0, -.20 * w, .06 * w)) if a <= 0 else hit(min(a, .06)) + V((K(a, (.06, 0.), (.16, -.22, 'o'), (.45, -.10)), K(a, (.06, 0.), (.45, .10)), K(a, (.06, 0.), (.16, -.08), (.45, -.40))))
        Jd = s.d.pose(d['P'], (d['x'], 0), 0, rz=RH + d['z'], nh=tuple(d['nh']), fh=tuple(d['fh'])); Jg = s.g.pose(P(lean=g['lean'], nk=g['nk'], tw=g['tw'], **legs((g['x'], g['z']), g['nf'], g['ff'], PI - .002, GSC)), (g['x'], .16), PI - .002, rz=RH + g['z'], nh=tuple(nh), fh=(g['x'] + .06, .62, RH + 1.62)); return Jd, Jg
    def cam(s, f):
        """0-10 on the glove's back, swings out to the side for the contact (the approved angle on 17), then falls and rolls with his head"""
        a = warp(s.T, f); g = V(s.pose(a)[1]['nh']) if f < 18 else V(); r = K(f, (7, 0.), (13, 1.)); k = K(f, (17, 0.), (60, 1.)); hit = math.exp(-(f - 12) * .22) if f >= 12 else 0.; hd = s.body(max(a, 0.))['hd']
        lo = V((-1.50, -2.95, RH + .20)); tg = V((-.64, 0, RH + 1.27)); fv = 56 - 8 * hit; ro = 7.
        lo = lo.lerp(V((-1.95, -2.05, RH + .22)), k); tg = tg.lerp(V((hd.x + .28, 0, max(hd.z, RH + .28))), K(f, (17, 0.), (36, .55), (60, .95))); ro = K(f, (17, 7.), (60, 40.)); fv -= 4 * k
        if r < 1: q = g + V((.66 - .10 * min(1, f / 8), -.50, .22)); lo = q.lerp(lo, r); tg = V((-.62, 0, RH + 1.42)).lerp(tg, r); w = K(f, (0, 90.), (9, 60., 'l')); fv = w + (fv - w) * r; ro = -16 + 23 * r
        am = .045 * math.exp(-(f - 12) * .3) if f >= 12 else 0; return lo, tg + V((am * math.sin(f * 2.4), 0, am * math.cos(f * 2.9))), fv, ro
    def frame(s, f): a = warp(s.T, f); J0 = s.pose(a - .035); J = s.pose(a); s.cd.put(J[0], J0[0]); s.cg.put(J[1], J0[1]); return s.cam(f)
    def finish(s, f, p, zp):
        a = warp(s.T, f); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=.45); depth_(p, zp)
        if a > 0: H = s.body(min(a, .06))['hd']; C = H + V((.17, -.05, -.01)); spray([(H + V((-.08, 0, .10)), (-1, -.15, .75), 520, 9., .40, 0), (H + V((0, 0, .14)), (-.4, -.2, 1), 260, 5.5, .50, 0), (C + V((-.04, -.12, -.03)), (-1, -.25, .30), 150, 6.5, .40, 1), (H + V((.05, -.14, -.02)), (-.6, -.2, -.5), 46, 1.6, .5, 1)], a + .004)(p)
    air = dict(focus=4.9, blur=1.5, top=.86, sat=1.22, gain=1.4)
# ---------- 2: what dad sees from the floor. Dreamy: he can't hear them
BZ = BOY.get('sc', .7) * .84 + .40      # he has pulled himself up on the edge of the ring, else the floor hides him
class Dream:
    air = dict(focus=60, blur=0, top=1., sat=1.0, gain=1.1)
    def __init__(s, c):
        me = dc_hall(c); canvas_(dict(canvas=me)); [setattr(o, 'hide_render', True) for o in c.objects if o.pass_index == 90 and o.type == 'MESH' and len(o.data.vertices) and -3.62 < min((o.matrix_world @ v.co).x for v in o.data.vertices) + .27 < -3.0]; s.d = Man(c, 'dad', DAD); s.F = Fall.__new__(Fall); s.m, s.b = mom(c), Actor('boy', c, **BOY); J = s.pose(62)[0]; dirty(c, 'dad', DAD, 1.2, .8); leather(c, 'gldad', RED_GLOVE); REC.clear()
        dress_man(c, 'dad', s.d, J, (.035, .20, .23), (.30, .135, .014), (.55, .52, .45), (0, 0, 0), True, 0., 1., 1., .22, gloss('dadunder', (.02, .12, .14), .8, .05), True); s.cd = Cloth(1., 1., 1., True)
        for n, s_, br in (('momy', MOM, 0.), ('boy', BOY, 0.)): swap(c, n + 'B', skin_(n + 'Bg', (.80, .78, .75), .6, br)); swap(c, n + 'F', skin_(n + 'Fg', (.60, .58, .58), .6, br))
        light('SPOT', (-6.2, .9, 3.6), (-2.9, -.2, 1.2), 5200, (1, .74, .44), .3, c, 34); light('SPOT', (-1.2, -1.6, RH + 2.6), (-2.9, -.2, 1.35), 520, (1, .90, .78), .2, c, 40); light('SPOT', (-2.4, .9, RH + 1.8), (-1.8, 0, RH + .15), 160, (.50, .66, 1), .15, c, 40)
    def pose(s, f):
        q = lambda *k: K(f, *k); b = s.F.body(.455); n = b['hd']; rc = q((62, 0.), (88, 1.), (97, 1.), (106, 0., 'i'))      # his glove crawls to them, and drops when her hand shuts
        Jd = s.d.pose(P(lean=b['lean'], nk=b['nk'], nth=90, nkn=6, fth=126, fkn=86, ntoe=10, ftoe=20), (b['x'], 0), 0, rz=RH + b['z'], nh=tuple(n + V((.10 - .36 * rc, -.52 - .02 * rc, -.04 + .06 * rc))), fh=tuple(n + V((.42, .42, -.05))))
        y = q((44, .5), (54, .2), (62, 1., 'o'), (74, .35), (84, 1., 'o'), (100, .5)); u = q((84, 0.), (96, 1., 'i')); w = 4 * u * (1 - u); r = math.sin((f - 60) * .20); bx, by = -2.88 + .03 * r, -.34; B = P(lean=17 + 7 * y - 13 * u, nk=-16 * y * (1 - u) + 4 * u, **IDLE); up = max(0., math.sin((f - 58) * .26)) * (1 - u)
        J = s.b.pose(B, (bx, by), 0, rz=BZ, nh=(-2.45, -.52, 1.1), fh=(-2.45, -.12, 1.1), breath=0); H = V(J['head']); hu = q((98, 0.), (108, 1.)); Jb = s.b.pose(B, (bx, by), 0, rz=BZ, nh=tuple(V((-2.42 + .16 * y, -.54, 1.06 + .13 * up)).lerp(H + V((.15, -.10, -.13)), hu)), fh=tuple(V((-2.42 + .10 * y, -.14, 1.06 + .09 * (1 - up))).lerp(H + V((.15, .10, -.13)), hu)), breath=0)
        M = P(lean=8 + 12 * y * (1 - u) + 13 * u, nk=-12 * y * (1 - u) + 20 * u, **IDLE); mp = (-3.36 + .03 * y + .06 * u, .06 - .09 * u); yw = -.75; J = s.m.pose(M, mp, yw, nh=(-3., -.2, 1.6), fh=(-3., .3, 1.6)); A = V(J['head']) + V((.12, -.10, -.12))
        Jm = s.m.pose(M, mp, yw, nh=tuple((A + V((-.09, -.12, 0))).lerp(H + V((.140, -.048, -.028)), u) + V((.10 * w, -.16 * w, .02 * w))), fh=tuple((A + V((.10, .10, 0))).lerp(H + V((.132, .062, -.034)), u) + V((.06 * w, .16 * w, 0)))); return Jd, Jb, Jm
    def cam(s, f): e = K(f, (44, 0.), (120, 1., 'l')); lo = V((-.92 - .36 * e, -.32 + .05 * math.sin(f * .055), RH + .40 - .04 * e)); return lo, V((-3.0, -.26 + .03 * math.sin(f * .07), 1.36 - .03 * e)), 44 - 5 * e, 7 * math.sin((f - 60) * .055) - 3
    def frame(s, f): J = s.pose(f); s.cd.put(J[0], J[0]); return s.cam(f)
    def finish(s, f, p, zp): far_(p, zp, 2.75, 3.6, .030, .55); grade(p, 1.12, 1.0, .3); dream(p, zp, f)
def dream(p, zp, f):
    """a picture that is slipping away: warm light eats the edges of things, two pictures that don't quite meet, the sharpness comes and goes, at last his eyes shut"""
    im = Image.open(p).convert('RGB'); W, H = im.size; B = lambda q, r: np.asarray(q.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r * W / 4)).resize((W, H), Image.BICUBIC), np.float32) / 255; a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H
    z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); beh = np.asarray(Image.fromarray(((z > 2.75) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 200)), np.float32)[..., None] / 255; t = f - 60; rn = random.Random(4); bk = Image.new('L', (W, H)); bd = ImageDraw.Draw(bk)
    for i in range(46): q = W * rn.uniform(.008, .034); X = W * rn.random() + t * rn.uniform(-.5, .5) * W / 540; Y = H * (rn.uniform(.0, .62)) - t * rn.uniform(.1, .7) * W / 540; bd.ellipse((X - q, Y - q, X + q, Y + q), fill=rn.randint(14, 80))
    an = np.arctan2(y - .30, (x - .60) * W / H); ray = .94 + .06 * np.sin(an * 9 + t * .012) * np.sin(an * 23 - t * .02); gl = np.exp(-(((x - .58) / .50) ** 2 + ((y - .34) / .27) ** 2)) * ray + np.asarray(bk.filter(ImageFilter.GaussianBlur(W / 400)), np.float32) / 255 * .8; a = 1 - (1 - a) * (1 - np.clip(gl[..., None] * beh * np.array((.74, .47, .23)), 0, 1)); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    so = K(f, (44, .7), (62, .20), (84, .40), (96, .15), (112, 1.)); lum = a.mean(2, keepdims=True); a = a * .70 + .28 * lum * np.array((1.18, 1.0, .80)); a = a * (1 - so) + so * B(im, .012); d = int(W * (.010 + .022 * so + .006 * math.sin(f * .17))); a = .62 * a + .38 * np.roll(a, (d // 3, d), (0, 1))
    r = np.hypot((x - .52) / .55, (y - .42) / .46)[..., None]; e = np.clip((r - .45) / .6, 0, 1); a = a * (1 - e) + e * B(im, .022)
    hi = Image.fromarray((np.clip((a - .42) / .58, 0, 1) * 255).astype(np.uint8)); g = B(hi, .02) * .55 + B(hi, .07) * .70; a = 1 - (1 - np.clip(a * .92, 0, 1)) * (1 - np.clip(g * np.array((1.05, .86, .60)), 0, 1)); a = a + .055 * np.array((1., .72, .42)) * np.exp(-(((x - .5) / .5) ** 2 + ((y - .36) / .36) ** 2))[..., None]
    lid = K(f, (44, 0.), (79, 0.), (82, .60), (86, 0., 'o'), (100, .0), (116, .62, 'i')); q = np.abs(y - .47 - .10 * (x - .5) ** 2) / .56; m = np.clip((1.10 - lid * 1.12 - q) / (.10 + .10 * lid), 0, 1)[..., None]; a = a * m * np.clip(1.25 - .55 * r, .15, 1); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
# ---------- 4: ten years later
class Room:
    air = dict(focus=60, blur=0, top=.9, sat=1.1, gain=1.15)
    def __init__(s, c):
        s.gl = []; init = st.Glove.put
        def put(g, *a, **k): s.gl.append(g); return init(g, *a, **k)
        st.Glove.put = put; mn = globals()['Man']; keep = []; import memory as mm
        def man_(*a, **k): h = mn(*a, **k); keep.append(h); return h
        mu = mm.mom
        def mom_(*a, **k): h = mu(*a, **k); keep.append(h); return h
        mm.Man, mm.mom = man_, mom_; REC.clear(); s.d = mm.room(c); mm.Man, mm.mom = mn, mu; st.Glove.put = init; s.h, s.m = keep; s.c1 = Cloth(1., 1., 5., True); s.post = s.d['post'][:4]
    def pose(s, f):
        q = lambda *k: K(f, *k); br = math.sin(f / 30 * 2.1); t = q((124, 0.), (150, 1.), (192, 1.4)); nk = 28 + 7 * t + .6 * br; dz = .012 * t; tr = .0022 * math.sin(f * 1.9) * q((150, 0.), (160, 1.)); nh = V((.10 + tr, -.82, 1.085 + dz)); Jh = s.h.pose(P(lean=20 + .35 * br, nk=nk, **IDLE), (-.36, -.60), 0, nh=tuple(nh), fh=(.13 + tr, -.42, 1.105 + dz))
        g = V((tr, 0, dz - .015)); a, b = V((.235, -.64, 1.235)) + g, V((.13, -.62, 1.03)) + g; s.gl[0].put(tuple(a), tuple(b), side=(.35, -1, 0)); Jm = s.m.pose(P(lean=3 + .3 * br, nk=8 + 3 * q((150, 0.), (180, 1.)), nth=2, nkn=2, fth=-2, fkn=2), (-.92, .55), 0, nh=(-.70, .36, .93), fh=(-.69, .60, .95)); return Jh, Jm
    def cam(s, f): u = K(f, (102, 0.), (146, 1., 'o')); e = K(f, (146, 0.), (192, 1.)); return V((-.05 - .11 * u, -5.5, 1.36 + .09 * u)), V((.10 - .30 * u + .02 * e, 0, 1.30 + .06 * u)), 22 + 13 * u - 1.6 * e, 9 - 7 * u
    def frame(s, f): J = s.pose(f); s.c1.put(J[0], J[0], wind=0.); return s.cam(f)
    def finish(s, f, p, zp): shutil.copy(zp, Z2_()); [q(p) for q in s.post]
def Z2_(): return mm_().Z2
def mm_(): import memory; return memory
SHOTS = dict(fall=(Fall, 0, 66), dream=(Dream, 44, 116), room=(Room, 102, END))
def render(o, cam, f, dst, rs, full):
    NOW['t'] = f / 30; lo, tg, fv, ro = o.frame(f); look_(cam, tuple(lo), tuple(tg), fv, ro); shoot(dst, ink=9 if rs >= 2 else 5 if rs >= 1 else 3, inkz=9, thin=5 if rs >= 2 else 3); zp = '/tmp/hz_%d.npy' % os.getpid()
    if full:
        shutil.copy(dst + '.zf.npy', dst + '.z.npy'); shutil.copy(dst + '.zf.npy', zp); [q(dst) for q in (o.A['pre'] if hasattr(o, 'A') else ())]; air(dst, **{**o.air, **({'gain': o.gain(f)} if hasattr(o, 'gain') else {})}); o.finish(f, dst, zp); finish(dst, [])
    for p in (zp, dst + '.far.npy', dst + '.zf.npy', dst + '.z.npy'): os.path.exists(p) and os.remove(p)
def check():
    setup(54, 96, 1, 1); bad = 0
    for n, (C, a, b) in SHOTS.items():
        for o in list(bpy.data.objects): o.hide_render = False
        c = coll('k' + n); o = C(c); prev = None
        for f in range(a, b):
            r = o.pose(warp(Fall.T, f)) if n == 'fall' else o.pose(f)
            for w, J in enumerate(r):
                J = {k: V(v) for k, v in J.items() if hasattr(v, '__len__') and len(v) == 3}; out = []
                if n == 'fall': out += ['FLOOR %s %.2f' % (k, v.z - RH) for k, v in J.items() if v.z < RH - .02]
                if prev and not (n == 'fall' and (f < 20 or f > 45)): out += ['POP %s %.2f' % (k, (v - prev[w][k]).length) for k, v in J.items() if (v - prev[w][k]).length > .13]
                r[w].update(J) if isinstance(r[w], dict) else 0; bad += len(out)
                if out: print(n, f, 'body', w, '; '.join(out))
            prev = [{k: V(v) for k, v in J.items() if hasattr(v, '__len__') and len(v) == 3} for J in r]
    print('findings', bad)
def main():
    os.environ['ZFULL'] = '1'
    if sys.argv[1] == 'check': return check()
    out, mode, im = sys.argv[1:4]; run = im.endswith('c'); i, n = map(int, im.strip('c').split('/'))   # 3/72c = the 3rd of 72 pieces in one run (GitHub machines), 1/4 = every 4th frame
    full = mode == 'full'; fin = full and os.environ.get('GU_FINAL') == '1'; rs = float(os.environ.get('GU_RS', 0)) or (2 if fin else 1 if full else .5); spp = 6 if full else 2;   # GU_FINAL=1 (final.py) = 1080x1920
    os.makedirs(out, exist_ok=True); F = [int(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(range(END)); mm_().Z2 = '/tmp/hm_%d.npy' % os.getpid()
    Q = [(m, f) for m, (C, a, b) in SHOTS.items() for f in F if a <= f < b and m in os.environ.get('GU_SHOTS', m).split(',')]; Q = Q[len(Q) * i // n:len(Q) * (i + 1) // n] if run else [q for j, q in enumerate(Q) if j % n == i]
    for name, (C, a, b) in SHOTS.items():
        T = [f for m, f in Q if m == name]; T = [f for f in T if not os.path.exists('%s/%s_%03d.png' % (out, name, f))]
        if not T: continue
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
        cam = setup(int(540 * rs), int(960 * rs), 1, spp); S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('GU_THREADS', 0)) or (1 if n >= 4 else 4 // n); o = C(coll('b' + name))
        for f in T: d = '%s/%s_%03d.png' % (out, name, f); t = '%s/t_%d.png' % (out, os.getpid()); render(o, cam, f, t, rs, full); os.replace(t, d); print(name, f, *(['SCRATCH', len(garb.SCR), round(max(garb.SCR)[0], 2), garb.SCR if os.environ.get('GU_RS') else ''] if garb.SCR else []), flush=True); garb.SCR.clear()
    print('done', flush=True)
if __name__ == '__main__': main()
