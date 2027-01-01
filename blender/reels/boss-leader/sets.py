"""BOSS vs LEADER, the two places. draw(name, out, W, H, rs, spp): one picture. mud = the leader in front of his army, hall = the boss on his gold.
Same people kit as ADVANCE (warkit, warcast). The hall comes from tools/hallkit.py."""
import os, sys
os.environ['INK_OVER'] = '1'
KIT = os.environ.get('KIT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'); sys.path.insert(0, KIT); sys.path.insert(0, os.path.join(KIT, '../reels/advance'))
from warcast import *
import stickfig, skyfx, types
from stick_stage import *
PI = math.pi
def rain(path, z, t, k=1., lean=.20, col=(214, 224, 236), seed=21):
    """rain in four depths: whoever stands nearer covers the drops behind him, drops in front of bright sky glow. Splashes sit on the ground where it really is"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.NEAREST)); r = random.Random(seed); n = math.hypot(1, lean); dx, dy = lean / n, 1 / n; a = np.asarray(im, np.float32)
    for dist, m_, ln, w, al, bl in ((14, 620, .022, .0008, .30, 0), (7, 300, .042, .0013, .34, 0), (3.2, 90, .085, .0022, .36, .0008), (1.2, 16, .17, .0062, .22, .0026)):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for i in range(int(m_ * k)): x, y, q = (r.random() * 1.3 - .15) * W, ((r.random() + 2.6 * t * r.uniform(.8, 1.2)) % 1.3 - .15) * H, r.uniform(.6, 1.3); L = ln * q * H; d.line((x, y, x + dx * L, y + dy * L), fill=min(255, int(255 * al * q / 1.3 * (1 if k < 1.4 else 1.55))), width=max(1, round(w * W)))
        if bl: m = m.filter(ImageFilter.GaussianBlur(bl * W))
        m = np.asarray(m, np.float32) / 255 * (z > dist); a = a * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]
    if k >= 1.4:      # heavy rain: every drop that lands throws up a small crown, a ring runs out of it
        from stick_stage import proj
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); C = S.camera.matrix_world.translation; r = random.Random(seed + 1)
        for i in range(int(190 * k)):
            T = r.uniform(.45, .7); q = (t / T + r.random()); n_, u = int(q), (q % 1) * T / .20
            if u >= 1: continue
            r2 = random.Random(i * 977 + n_); x, y = C.x + r2.uniform(-3.4, 3.4), C.y + 1.1 + 10 * r2.random() ** 1.7; px, py = proj((x, y, .05)); px, py = px * W, py * H; ds = y - C.y; w_ = W * .050 / ds
            if not (0 < px < W and 0 < py < H) or z[int(py), int(px)] < ds - .5: continue
            c_ = int(235 * (1 - u)); R_ = w_ * (.5 + 2.2 * u); lw = max(1, round(W * .0016)); d.ellipse((px - R_, py - R_ * .32, px + R_, py + R_ * .32), outline=int(c_ * .55), width=lw)
            for j in (-1, 0, 1): h_ = w_ * 3.2 * (1 - abs(j) * .35) * math.sin(PI * min(1, u * 1.1)); d.line((px + j * w_ * .4, py, px + j * w_ * (.6 + 1.2 * u), py - h_), fill=c_, width=lw)
        m = np.asarray(m, np.float32)[..., None] / 255; a = a * (1 - m) + np.array((232, 238, 246), np.float32) * m
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
# ------------------------------------------------------------------ the mud
def tower(c, m, x, y, w, h, seed=1, broken=.0, lit=None):
    """a far castle tower with battlements and slits; broken = how much of its top is shot away"""
    r = random.Random(seed); z = rise(y, x) - 1.; n = 20; P = []; top = [h * (1 - broken * max(0, math.sin(i / n * 2 * PI + seed)) * r.uniform(.7, 1.1)) for i in range(n)]; v = []
    for i in range(n): a = 2 * PI * i / n; v += [(w * 1.12 * math.cos(a), w * 1.12 * math.sin(a), 0), (w * math.cos(a), w * math.sin(a), h * .12), (w * math.cos(a), w * math.sin(a), top[i] * .9), (w * 1.13 * math.cos(a), w * 1.13 * math.sin(a), top[i] * .93), (w * 1.13 * math.cos(a), w * 1.13 * math.sin(a), top[i] + (w * .30 if i % 2 else 0))]
    f = [(5 * i + j, 5 * ((i + 1) % n) + j, 5 * ((i + 1) % n) + j + 1, 5 * i + j + 1) for i in range(n) for j in range(4)]; return obj(join([(v, f, 0)], 'tower', [m]), c, (x, y, z), 0, 1, 999)
def trebuchet(c, m, x, y, yaw, s=1., arm=50):
    b = lambda a, q, r=.11: (*sweep([(*a, r), (*q, r)], n=1, seg=6), 0); P = [b((-2, q, 0), (2, q, 0), .16) for q in (-1, 1)] + [b((x_, q, 0), (0, q * .8, 3.4)) for q in (-1, 1) for x_ in (-1.7, 1.7)] + [b((0, -1, 3.4), (0, 1, 3.4)), b((-2, -1, 0), (-2, 1, 0)), b((2, -1, 0), (2, 1, 0))]; a = arm * D; u = V((math.cos(a), 0, math.sin(a))); o = V((0, 0, 3.4)); P += [b(tuple(o - u * 1.3), tuple(o + u * 4.6), .12), (*sweep([(*(o - u * 1.3 + V((0, 0, .2))), .1), (*(o - u * 1.3 - V((0, 0, .3))), .62), (*(o - u * 1.3 - V((0, 0, 1.2))), .7), (*(o - u * 1.3 - V((0, 0, 1.25))), .05)], n=1, seg=4), 0), b(tuple(o + u * 4.6), tuple(o + u * 4.6 + V((-.5, 0, -1.9))), .03)]; return obj(join(P, 'treb', [m]), c, (x, y, rise(y, x)), yaw, s, nid())
def stakes(c, m, x, y, yaw, seed=1, n=6, s=1.):
    """sharpened poles in a cross, what is left of a barricade"""
    r = random.Random(seed); P = [(*sweep([(-.15, 0, .42, .05), (n * .30, 0, .45, .05)], n=1, seg=8), 0)]
    for i in range(n): q = (-1) ** i; x_ = i * .30 + r.uniform(-.05, .05); l = r.uniform(.85, 1.15); P.append((*sweep([(x_, -q * .45, 0, .045), (x_ + r.uniform(-.1, .1), q * .42 * l, .85 * l, .042), (x_ + .02, q * .52 * l, 1.02 * l, .003)], n=1, seg=8), 0))
    return obj(join(P, 'stakes', [m]), c, (x, y, rise(y, x) - .06), yaw, s, nid())
def deadtree(c, m, x, y, h, seed=1):
    r = random.Random(seed); P = []
    def br(p, d, l, w, k):
        q = p; L = [(*q, w)]
        for i in range(4): d = (d + V((r.gauss(0, .22), r.gauss(0, .12), r.gauss(.03, .12)))).normalized(); q = q + d * l / 4; L.append((*q, w * (1 - .17 * (i + 1))))
        P.append((*sweep(L, n=2, seg=6), 0))
        if k: [br(V(L[i][:3]), (d + V((r.choice((-1, 1)) * r.uniform(.5, 1.1), r.gauss(0, .4), r.uniform(-.1, .4)))).normalized(), l * r.uniform(.4, .62), w * .5, k - 1) for i in (2, 3, 4, 4)]
    br(V((0, 0, -.2)), V((.05, 0, 1)), h, h * .032, 3); return obj(join(P, 'tree', [m]), c, (x, y, rise(y, x)), 0, 1, 999)
CL = 8.      # the castle stands this much higher, so a low camera still sees it over the army
HUMP = .34; PUD = ((.50, -1.75, .85, .46, .10), (-.62, -2.25, .55, .30, .09), (.35, -2.75, .5, .16, .08), (-1.35, -.45, .45, .25, .08), (1.35, -.55, .45, .26, .08))
# the sky tells the story, like ADVANCE: (time, sun colour, cloud colour, right of the middle, above the horizon, size, dark, shut, red, grey, brightness of the sun lamp)
MOODS = [(0, (255, 156, 74), (98, 82, 102), .10, .22, .27, .36, 0., 0., .05, 1.15), (8.13, (255, 146, 66), (98, 80, 96), .10, .24, .27, .36, 0., 0., .05, 1.15), (8.145, (255, 138, 96), (78, 58, 138), .10, .26, .30, .34, 0., 0., .05, 1.3), (11.8, (226, 104, 104), (52, 40, 104), .10, .24, .22, .34, .15, 0., .1, 1.05),
    (12.99, (226, 104, 104), (48, 38, 98), .10, .22, .15, .36, .2, 0., .2, 1.), (13.0, (244, 246, 250), (104, 122, 146), .06, .34, .30, .26, 0., 0., .40, 1.25), (15.1, (252, 246, 236), (106, 120, 146), .10, .40, .30, .26, 0., 0., .35, 1.3), (19.2, (252, 244, 232), (106, 120, 146), .10, .40, .32, .26, 0., 0., .35, 1.3), (19.23, (255, 176, 92), (96, 84, 112), .10, .38, .33, .25, 0., .05, .1, 1.4), (21.9, (255, 146, 66), (92, 72, 104), .08, .36, .34, .26, 0., .15, .05, 1.4),
    (22.15, (255, 96, 46), (128, 30, 26), .04, .26, .28, .36, 0., .8, 0., 1.05), (27.1, (255, 92, 44), (128, 26, 24), .04, .28, .28, .36, 0., .9, 0., 1.05), (28.3, (255, 120, 52), (122, 26, 30), .04, .34, .46, .34, 0., .8, 0., 1.35), (28.9, (255, 132, 58), (118, 26, 34), .04, .36, .52, .34, 0., .75, 0., 1.4), (29.06, (150, 255, 222), (28, 84, 88), .05, .24, .34, .34, 0., 0., .1, 1.35), (30.16, (170, 255, 226), (30, 88, 92), .05, .26, .36, .34, 0., 0., .1, 1.4), (30.18, (255, 190, 84), (70, 92, 150), .05, .26, .36, .32, 0., 0., 0., 1.5), (33.36, (255, 182, 76), (66, 86, 146), .05, .26, .38, .32, 0., 0., 0., 1.5),
    (33.385, (255, 92, 44), (136, 26, 22), .05, .26, .30, .40, 0., .95, 0., 1.2), (36.605, (255, 92, 44), (136, 26, 22), .05, .26, .30, .40, 0., .95, 0., 1.2), (36.61, (255, 206, 150), (86, 108, 158), .04, .24, .31, .36, 0., 0., .1, 1.3), (37.7, (236, 206, 176), (78, 98, 142), .04, .24, .29, .36, 0., 0., .2, 1.2), (39.4, (206, 214, 226), (60, 80, 112), .04, .22, .28, .34, 0., 0., .25, 1.1), (42., (255, 200, 140), (62, 86, 130), .04, .22, .27, .33, 0., 0., .15, 1.1), (60, (255, 200, 140), (62, 86, 130), .04, .22, .27, .33, 0., 0., .15, 1.1)]
def mood(t):
    i = max(0, min(len(MOODS) - 2, sum(t >= m[0] for m in MOODS) - 1)); a, b = MOODS[i], MOODS[i + 1]; u = max(0., min(1., (t - a[0]) / (b[0] - a[0]))); m = lambda x, y: tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return types.SimpleNamespace(**{k: m(x, y) for k, x, y in zip(('warm', 'cool', 'x', 'y', 'size', 'dark', 'close', 'red', 'grey', 'sun'), a[1:], b[1:])})
def s_mud(c, cam, foe=False, hump=None, n_men=6, raw=False, host_y=None):
    """foe = the same field seen the other way: their black army under red flags instead of ours and the castle. raw = the place without acting, for film.py"""
    HUMP = globals()['HUMP'] if hump is None else hump
    SUN = stormsky((.02, 1., .105), e=.9, fill=(.34, .46, .62), fe=.34); gold = (1., .70, .36); w = Wardrobe(SUN, .85, gold); mudm = wetmud('mudA', (.020, .017, .016)); field(c, mudm).location.z = -.10; g_ = churn(c, mudm); g_.pass_index = 997; ashen(.45); b_ = mudm.node_tree.nodes['Principled BSDF']; b_.inputs['Coat Weight'].default_value = .32; b_.inputs['Coat Roughness'].default_value = .30; mudm.node_tree.links.new(b_.inputs['Normal'].links[0].from_socket, b_.inputs['Coat Normal'])
    co = np.empty(len(g_.data.vertices) * 3, np.float32); g_.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); X_, Y_ = co[:, 0], co[:, 1]      # he stands on a low hump, in front of him the water has gathered in the ruts
    co[:, 2] += HUMP * np.exp(-((X_ / .95) ** 2 + ((Y_ - .05) / .75) ** 2) ** 2)
    for x, y, a, b, d in PUD: q = ((X_ - x) / a) ** 2 + ((Y_ - y) / b) ** 2; co[:, 2] = co[:, 2] * (1 - .75 * np.exp(-q ** 2)) - d * np.exp(-q ** 2)
    g_.data.vertices.foreach_set('co', co.ravel()); g_.data.update()
    litter(c, mudm, w.helm, w.woodm, battered('heapm', (.05, .075, .16), 'cloth', True, dirt=.9), clear=[(0, 0, .9), (0, -3, 1.6), (0, 3, 1.6)], Y=(-2.4, 26))
    key = light('SUN', V(SUN) * 30 + V((2.5, 0, 4)), (0, 0, 0), 6.5, (1, .74, .46), .012, c); front = light('AREA', (-3.4, -4.6, 3.6), (0, 0, 1.1), 330, (.66, .80, 1), 2.2, c); kick = light('AREA', (2.6, 1.2, 2.2), (0, 0, 1.3), 90, (1, .62, .30), .8, c)
    ld = Leader(c, w); blk = mat('farblk', (.020, .024, .030), 0, .9); woodd = battered('woodd', (.10, .065, .04), 'cloth', True, dirt=.7, blood=.1); sunrim(woodd, SUN, 4., gold)
    men = [Soldier(c, w, 'm%d' % i, sc=.99 + .03 * (i % 3), spear=i % 3 != 2, shield=True, seed=i) for i in range(n_men)]
    if foe: w.crowd = [mat('fskin', (.10, .09, .09)), mat('fcloth', (.022, .018, .020), 0, .85), mat('fsteel', (.10, .10, .12), 0, .35), mat('fwood', (.03, .02, .016)), battered('fshield', (.42, .36, .27), 'cloth', True, (2.,) * 3, dirt=.5, blood=.2)]; [sunrim(m_, SUN, 2.6, gold, .36) for m_ in w.crowd]
    host = coll('host'); rn = random.Random(5); kinds = [join(trooper(i, (1, -1, .5, -.7, .8, -.4)[i % 6], i % 4 != 3, rn.uniform(1.55, 1.95)), 'tr%d' % i, w.crowd) for i in range(10)]
    y = host_y or (20. if foe else 5.4)
    while y < 120:
        half = 2.6 + y * .40; x = -half + rn.uniform(0, .8); gap = 1.02 + max(0, y - 12) * .010
        while x < half:
            yy = y + rn.uniform(-.28, .28)
            if not (abs(x) < .5 and y < 7): obj(rn.choice(kinds), host, (x, yy, rise(yy, x)), -PI / 2 + rn.uniform(-.14, .14), rn.uniform(.95, 1.06), nid() if y < 30 else 999)
            x += gap * rn.uniform(.86, 1.16)
        y += 1.45 + max(0, y - 10) * .045
    fl = alpha(picture('flagp', wornflag(flagpic(True, 1020, 690, (22, 20, 22), (205, 188, 146)) if foe else flagpic()), .30)); F = []
    for i, (x, y, h, wd, ht) in enumerate(((2.6, 20., 5., 2.4, 1.6), (-5.1, 22., 5.4, 2.4, 1.6), (-2.2, 30., 5.3, 2.5, 1.7), (7.8, 26., 5., 2.6, 1.7), (-1.2, 47., 5.2, 3., 2.), (-12., 34., 6., 3., 2.), (13.5, 40., 6., 3., 2.)) if foe else ((1.95, 4.2, 4.3, 1.5, 1.05), (3.1, 11., 4.6, 1.6, 1.1), (-2.6, 15., 4.3, 1.5, 1.0), (4.8, 21., 5., 2., 1.3), (-1.2, 27., 5.2, 2., 1.3), (-9., 34., 6., 2.4, 1.6), (9.5, 40., 6., 2.4, 1.6))):
        q = Flag(c, fl, w.woodm, wd, ht, n=34 if i < 2 else 20, k=22 if i < 2 else 12); z = rise(y, x); q.put((x, y, z), (x - .10, y, z + h), (1, .15, 0), .4 * i, droop=.30, amp=.10); F.append(q); i > 1 and [setattr(o, 'pass_index', 999) for o in (q.o, q.p.o, q.tip)]
    for a_ in () if foe else ((-15., 92., 2.6, 15 + CL, 1, .25), (-10.2, 96., 3.4, 21 + CL, 2, .10), (-4.6, 99., 2.4, 13 + CL, 3, .35), (-19., 99., 2.2, 11 + CL, 4, .2)): tower(host, blk, *a_)
    for a, b_, h in () if foe else ((-19, -15, 8 + CL), (-15, -10.2, 10 + CL), (-10.2, -4.6, 8.5 + CL)): box(((a + b_) / 2, 97, rise(97) + h / 2 - 1), (b_ - a, 1.2, h), blk, host, idx=999)
    trebuchet(host, w.crowd[3], 8.2, 33., 2.7, 1.25, 62); trebuchet(host, w.crowd[3], 15., 52., 2.9, 1.4, 70); deadtree(host, blk, 5.9, 25., 5.5, 3); deadtree(host, blk, -6.4, 22., 4.6, 8)
    if raw: clear_ = lambda x, y: abs(x) < 1.3 and y > -1.2
    else: clear_ = lambda x, y: False
    am = arrowmesh(w.woodm, mat('feather', (.92, .90, .84)), w.helm); AR = V((.35, -.55, .75)); ra = random.Random(8)
    for _ in range(46):
        y = ra.uniform(-1.6, 9); x = ra.uniform(-1, 1) * (1.5 + .35 * (y + 2))
        if math.hypot(x, y) > .8 and not clear_(x, y) and not (abs(x) < .6 and y < 0): aim(obj(am, c, idx=999), (x, y, -.08), AR + V([ra.uniform(-.2, .2) for _ in range(3)]), 1.05)
    lh = obj(shieldmesh(w.shcl, w.trim, w.helm, .36), c, (-.66, -.62, .25), 0, .80, 998); lh.rotation_euler = (.42, -.25, .4); lh['dirt'] = -.35; lh.hide_render = raw
    sheen = light('AREA', (.4, 4.6, 4.2), (0, -2., 0), 420, (.74, .86, 1.), 3.2, c); warm_ = light('AREA', (-2.4, 3.2, 2.6), (-.4, -1.6, 0), 130, (1., .62, .30), 1.4, c)
    if raw: light('SUN', (-5, -11, 7), (0, 0, 1), 1.9, (.84, .88, 1.), .25, c)      # everybody readable on a phone
    pane = light('AREA', (0, 17., 8.5), (0, -2, 0), 1900, (.74, .85, 1.), 10., c)      # the open sky over the army, for the water and every wet edge
    face = light('AREA', (-1.5, -3.2, 2.2), (0, 0, 1.6), 34, (.80, .88, 1.), .7, c)
    ground = lambda x, y: HUMP * math.exp(-((x / .95) ** 2 + ((y - .05) / .75) ** 2) ** 2) + .012
    def upd(t):
        yaw = -PI / 2 + .42; W_ = (.78, .25, .30); kx, ky = .02, 0.
        ld.put(P(lean=7, nk=-9, nth=-20, nkn=18, fth=25, fkn=7, nsh=10, nel=18, fsh=-10, fel=10), (kx, ky), yaw, W_, t, sword=(.30, -.16, -1.), hand='f', head=-.15, nh=(kx - .47, ky - .20, .98 + HUMP), fh=(kx + .50, ky - .16, 1.0 + HUMP), rz=.845 + HUMP)
        T = [(-1.30, 3.2, 0), (1.42, 3.3, 1), (-.60, 4.2, 2), (.78, 4.3, 3), (2.2, 4.1, 4), (-2.15, 4.0, 5)]
        for (x, y, i), m in zip(T, men):
            s_ = (-1) ** i; m.put(P(lean=10 + 2 * (i % 3), nk=-4 + 3 * (i % 2), nth=20 * s_, nkn=8 if s_ > 0 else 18, fth=-20 * s_, fkn=18 if s_ > 0 else 8), (x, y), -PI / 2 + .10 * ((i * 7) % 5 - 2), (.30, .22, .08), t, nh=(x - .12, y - .36, 1.06), fh=(x + .34, y - .18, 1.05), spear=(.05 * s_, -.10, 1), shield=(-.25, -1, .12))
        return dict(cam=((-.35, -3.25, .50), (.06, 3., 2.05), 54))
    def post(p, t, rk=1., flash=0., fire=1):
        z = np.load(p + '.zf.npy'); z = np.where(z > N_.skyfrom, 1e4, z) if getattr(N_, 'skyfrom', 0) else z; np.save(p + '.zf.npy', np.where((z > 70) & (z < 900) , 25., z)); M_ = mood(t); wa, co = M_.warm, M_.cool
        q_ = rise(97.) + CL; rf = random.Random(6); FIRE = [((x + rf.uniform(-.3, .3), 90., q_ + b + rf.uniform(-.3, .2)), rf.uniform(1.5, 3.3), rf.uniform(.8, 1.3)) for x0, x1, b, n_ in ((-16.6, -13.6, 10.2, 5), (-13.2, -11.8, 9.6, 3), (-8.4, -6.0, 7.4, 5), (-5.6, -3.4, 9.2, 4)) for x in np.linspace(x0, x1, n_)]
        C_ = S.camera.matrix_world.translation.copy(); FI_ = [] if foe or not fire else [(tuple(C_ + (V(q) - C_) * (24. / (V(q) - C_).length)), h * 24. / (V(q) - C_).length, w_ * 24. / (V(q) - C_).length) for q, h, w_ in FIRE]
        def ba(F_): battleair(p, SUN, t, near=7., reach=52., top=.84, warm=wa, cool=co, smoke=[(x_, y_, w_, h_, d_, tuple(.55 * a_ + .45 * b_ * .9 for a_, b_ in zip(c_, co)), k_) for x_, y_, w_, h_, d_, c_, k_ in [(-.05, .47, .30, .05, 12, (104, 116, 130), .55), (1.02, .50, .30, .05, 16, (120, 124, 130), .55), (.36, .20, .13, .17, 22, (50, 52, 60), .85), (.24, .12, .16, .14, 22, (46, 50, 60), .7)]], rays=.50, bloom=.26, embers=30, fires=F_)
        if FI_:      # the glow of a fire never lies on a man who stands in front of it
            from PIL import Image; import shutil
            zf_ = np.load(p + '.zf.npy'); shutil.copy(p, p + '.a'); ba([]); im0 = np.asarray(Image.open(p).convert('RGB'), np.float32); shutil.copy(p + '.a', p); os.remove(p + '.a'); np.save(p + '.zf.npy', zf_); ba(FI_); im1 = np.asarray(Image.open(p).convert('RGB'), np.float32); m_ = np.asarray(Image.fromarray(((z < 16) * 255).astype(np.uint8)).resize(im0.shape[1::-1], Image.BILINEAR), np.float32)[..., None] / 255; Image.fromarray((im1 * (1 - m_) + im0 * m_).astype(np.uint8)).save(p)
        else: ba([])
        skyfx.cruelsky(p, z, t + 3, wa, co, k=1., wound=(M_.x, M_.y), size=M_.size, dark=M_.dark, close=M_.close, flash=flash, wind=3.2); skyfx.air(p, z, t, .8, ash=tuple(int(.5 * a_ + 90) for a_ in wa), smoke=tuple(.8 * b_ + 12 for b_ in co), k=.6, embers=.3 if M_.grey > .3 else 1.)
        rain(p, z, t, rk)
    def tune(t):
        M_ = mood(t); lin = lambda c: tuple((v / 255) ** 1.6 for v in c); w_ = lin(M_.warm); ashen(M_.grey, red=M_.red); key.data.color = w_; key.data.energy = 8.5 * M_.sun; warm_.data.color = w_; kick.data.color = w_; kick.data.energy = 150; c_ = lin(tuple(.35 * v + 165 for v in M_.cool)); pane.data.color = tuple(.5 * a + .5 * b for a, b in zip(w_, c_)); sheen.data.color = c_; pane.data.energy = 2300 * M_.sun
    N_ = types.SimpleNamespace()
    if raw: N_.__dict__.update(c=c, w=w, ld=ld, men=men, flags=F, post=post, tune=tune, am=am, ground=ground, key=key, host=host, SUN=SUN, front=front, air=dict(focus=9., blur=.9, top=.92, sat=1.10), fx=dict(rain=1., flash=0.)); return N_
    return upd, post, dict(focus=6.7, blur=.9, top=.92, sat=1.10)
SETS = dict(mud=s_mud)
try: from hall import s_hall; SETS["hall"] = s_hall
except ImportError: pass
def draw(name, out, W=540, H=960, rs=1, spp=8, t=0., cam_=None):
    for b in (stickfig._me, MATS): b.clear()
    stickfig._id[0], stickfig._fid[0] = 100, 1000; cam = setup(W, H, rs, spp); upd, post, a = SETS[name](coll('b'), cam); NOW['t'] = t; r = upd(t); loc, tgt, fov = cam_ or r['cam']; look(cam, loc, tgt, fov, r.get('roll', 0)); shoot(out, ink=9 if rs > 1 else 5, inkz=a.pop('inkz', 9)); post(out, t); air(out, **a); film(out, t)
if __name__ == '__main__': a = sys.argv; draw(a[1], a[2], *[int(x) for x in a[3:7]])
