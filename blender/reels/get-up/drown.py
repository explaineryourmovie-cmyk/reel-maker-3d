"""0:24 the drowning hit: the punch that killed dad lands, the ring floor turns into black water, he sinks on his back beside his own memory. Dad lies at the bottom, on the same spot.
python3 drown.py out.png [rs] [spp]"""
from grit import *
from garb import *
from filmburn import scrap, ghost, _fbm, _cells
from arena import _glow
import shutil
from PIL import ImageEnhance
ST = '/mnt/project-files/reels/boxing-mom/stills/'; Z = '/tmp/drown_z.npy'; HZ = RH + 1.92; LAMP = V((.18, 2.2, RH + 4.15))
def lace_(c, h, e, seed, sc=1., n=2):
    """the glove's laces came loose and float up"""
    m = mat('lacem', (.95, .94, 0.90), .45); h, e = V(h), V(e); d = (h - e).normalized(); r = random.Random(seed)
    for i in range(n):
        L = Limb(14, m, c, 999); p0 = h - d * .15 * sc + V((.02 * i, -.075, 0)); ph = r.uniform(0, 6); le = r.uniform(.20, .32); sx = r.uniform(-.25, .25); L.put([p0 + V((sx * u + .045 * math.sin(u * 8 + ph) * u ** .5, -.03 * math.sin(u * 5 + ph), le * u)) for u in [j / 13 for j in range(14)]], .0075)
MEMS = []   # memories in the water (place, width in m, picture, crop, -, -, tilt): tried twice, they pull the eye off him. The GET UP comes as a voice
POSES = dict(
    a=(dict(lean=-78, nk=-52, tw=10, nth=112, nkn=30, fth=92, fkn=40, ntoe=70, ftoe=60), (-.62, -.34, .80), (-.22, .30, .92)),
    b=(dict(lean=-92, nk=-40, tw=12, nth=104, nkn=20, fth=122, fkn=48, ntoe=75, ftoe=60), (-.78, -.36, .66), (-.40, .32, .86)),
    c=(dict(lean=-64, nk=-60, tw=14, nth=100, nkn=36, fth=124, fkn=34, ntoe=75, ftoe=70), (-.80, -.34, .70), (-.30, .32, .98)))
POSES['d'] = (dict(lean=-62, nk=-62, tw=14, nth=112, nkn=16, fth=130, fkn=58, ntoe=80, ftoe=75), (-.24, -.30, .98), (-.98, .30, .46))
POSES['e'] = (dict(lean=-70, nk=-56, tw=16, nth=128, nkn=52, fth=108, fkn=14, ntoe=80, ftoe=75), (-.98, -.32, .50), (-.20, .30, .98))
POSES['f'] = (dict(lean=-58, nk=-66, tw=14, nth=118, nkn=24, fth=104, fkn=50, ntoe=80, ftoe=70), (-.36, -.32, 1.04), (-.80, .30, .74))
POSE = POSES[os.environ.get('PO', 'd')]
def build(c):
    S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; world((.02, .07, .10), .10); bpy.context.view_layer.pass_alpha_threshold = .98; S.cycles.min_transparent_bounces = 24
    me, base, right, fr, corners = ring_set(c); [put_rope(L, k, 0, .05, 0, 0) for k, L in enumerate(right)]; canvas_(dict(canvas=me)); [setattr(o, 'hide_render', True) for o, _ in fr]; [setattr(o, 'hide_render', True) for k in (0, 1) for o in corners[k]]
    # him: on his back, the hips go down first, everything loose trails up
    h = Man(c, 'son', {**SON, 'emit': .0}); J = h.pose(P(**POSE[0]), (.17, 0), 0, rz=HZ - .10, nh=tuple(V((.07, 0, HZ)) + V(POSE[1])), fh=tuple(V((.07, 0, HZ)) + V(POSE[2])))
    dirty(c, 'son', SON, 1.2, .5); leather(c, 'glson', RED_GLOVE); dress_man(c, 'son', h, J, (.80, .115, .008), (.030, .032, .045), (.75, .72, .66), (.02, 0, .03), True, 0., 1., 5., .10, None, True)
    # dad, at the bottom
    d = Man(c, 'dad', {**DAD, 'emit': .0}); q = lying(.20, .12, PI, RH, DAD['sc']); Jd = d.pose(q['p'], q['root'], q['yaw'], rz=q['rz'], nh=(-1.05, -.42, RH + .10), fh=(.42, .42, RH + .07)); dirty(c, 'dad', DAD, 1., .8); leather(c, 'gldad', RED_GLOVE)
    dress_man(c, 'dad', d, Jd, (.035, .20, .23), (.26, .12, .012), (.55, .52, .45), (0, 0, .0), True, 0., 1., 1., .3, None, True)
    # two memories, still burning: mom and the boy shout GET UP, mom covers his eyes
    for i, (p, w, src, box, k, ry, rz) in enumerate(MEMS):
        ghost(ST + src, '/tmp/scrap%d.png' % i, 11 + 3 * i, box=box); light('POINT', (p[0] * .80, p[1] - .15, p[2]), None, 24 * w, (1, .40, .10), .15, c)
    # one lamp far above the water, cold light from the deep, a last bit of warm on dad
    light('SPOT', (.15, .5, RH + 7.0), (.0, 0, HZ), 4600, (.72, .93, 1), .10, c, 26, .6); light('AREA', (-2.6, -1.2, HZ + .9), (0, 0, HZ), 26, (.18, .52, .75), 1.6, c); light('AREA', (2.2, 1.6, HZ - .4), (0, 0, HZ), 60, (.10, .42, .62), 1.2, c); light('AREA', (-.2, -1.3, RH + 1.35), (-.1, 0, RH + .1), 7, (.35, .62, .75), .8, c)
    head, headd = J['head'], Jd['head']; full = lambda p: (shutil.copy(p + '.zf.npy', p + '.z.npy'), shutil.copy(p + '.zf.npy', Z))
    return dict(cam=((.02, -3.72, RH + 1.57), (.02, 0, RH + 1.49), 56), roll=-3, air=dict(focus=60, blur=0, top=1., sat=1.1, gain=1.25), pre=[full], post=[lambda p: water(p, head, J, headd)])
def blur(a, s): from scipy.ndimage import gaussian_filter; return gaussian_filter(a, s)
def water(p, head, J, headd, seed=6):
    """makes it water: light dies with the distance, shafts from the lamp through a moving surface, caustics, bubbles, blood like smoke, embers"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = (np.asarray(im, np.float32) / 255) ** 2.2; z = np.load(Z).astype(np.float32); z = np.asarray(Image.fromarray(z).resize((W, H), 0)); u = W / 1080; r = random.Random(seed); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / W; lx, ly = proj(LAMP); ly = ly * H / W
    hh = y * W / H; far = np.clip(z - 3.7, 0, 9)[..., None]; T = np.exp(-far * np.array((.40, .32, .27))); T *= np.exp(-np.clip(hh - .50, 0, 1)[..., None] * np.array((1.9, 1.15, .85)))
    dl = np.hypot(x - lx, (y - ly)); fogc = np.array((.002, .011, .019)) + np.exp(-(dl / .55) ** 1.4)[..., None] * np.array((.022, .092, .118)); a = a * T + fogc * (1 - np.exp(-far * .55)) + fogc * .10
    # the memories hang in the water behind him, warm, without an edge; the shafts and bubbles go over them
    bh = blur((z > 4.75).astype(np.float32), .9 * u)
    for i, (p_, w_, *_r, rz) in enumerate(MEMS):
        g = Image.open('/tmp/scrap%d.png' % i); X0, Y0 = proj(V(p_)); X1, _ = proj(V(p_) + V((w_, 0, 0))); gw = int(abs(X1 - X0) * W); g = g.resize((gw, int(gw * g.height / g.width)), Image.LANCZOS).rotate(rz, Image.BICUBIC, expand=True); q = Image.new('RGBA', (W, H)); q.paste(g, (int(X0 * W - g.width / 2), int(Y0 * H - g.height / 2))); q = np.asarray(q, np.float32) / 255; al = (q[..., 3] * bh * .90)[..., None]; c_ = q[..., :3] ** 2.2 * np.array((1.15, .82, .60)) * 1.15; hz = np.stack([blur((c_ * al)[..., k], 26 * u) for k in range(3)], -1); a = a * (1 - al) + c_ * al + hz * bh[..., None] * .45
    # shafts: they leave the lamp, wander, and stop behind and in front of him
    an = np.arctan2(x - lx, y - ly + .06); R = np.random.default_rng(seed); q = np.interp(an.ravel(), np.linspace(-1.6, 1.6, 90), blur(R.random(90).astype(np.float32), 1.0)).reshape(an.shape); q2 = np.interp(an.ravel(), np.linspace(-1.6, 1.6, 260), blur(R.random(260).astype(np.float32), 1.2)).reshape(an.shape); q = np.clip((q - .42) / .25, 0, 1) * .7 + np.clip((q2 - .45) / .25, 0, 1) * .5
    n = _fbm(W, H, seed, 3, 5); cone = np.exp(-(an / .50) ** 2); sh = q * cone * np.exp(-dl / .85) * (.5 + .9 * n); beh = blur(np.clip((z - 4.7) / .5, 0, 1), 1.2 * u); a += (sh * (.28 + .72 * beh))[..., None] * np.array((.085, .27, .32))
    # the surface and the lamp seen through it
    wv = _fbm(W, H, seed + 5, 5, 5) - .5; sx = x - lx + wv * .10 + .012 * np.sin(y * 190 + wv * 30); sy = (y - ly) + wv * .05; disc = np.exp(-((sx / .060) ** 2 + (sy / .030) ** 2) ** 1.6); gl = np.exp(-dl / .085) * .55 + np.exp(-dl / .26) * .27; a += (disc * beh)[..., None] * np.array((.95, 1.15, 1.1)) + gl[..., None] * np.array((.55, .95, 1.))
    d1, d2, _ = _cells(W, H, 900, seed); ca = np.exp(-(d2 - d1) / .006); yy2 = np.clip((y / .16), 0, 1); rp = np.clip(1 - y / .15, 0, 1) ** 1.3 * np.exp(-np.abs(x - lx) / .34); a += (blur(ca, 5 * u) * rp * beh * .30)[..., None] * np.array((.6, .95, 1.))
    # caustics crawl over his body, only on what the lamp sees
    d1, d2, _ = _cells(W, H, 620, seed + 3); cs = blur(np.exp(-(d2 - d1) / .0045), 1.4 * u); body = blur(((z > 3.2) & (z < 4.75)).astype(np.float32), 1.5 * u) * np.clip(1.15 - hh * 1.2, 0, 1); a *= 1 + (cs * body * 1.1)[..., None] * np.array((.7, 1., 1.05))
    # blood from his nose goes up like smoke
    hx, hy = proj(head + V((.06, -.14, .10))); hy = hy * H / W; B = np.zeros((H, W), np.float32)
    for i in range(3):
        for j in range(150): s = j / 149; X = hx + (.020 * i - .02) + s * .10 * (i - .6) + .030 * math.sin(s * 9 + i * 2.1) * s ** .7; Y = hy - s * (.23 - .04 * i); w = .0040 + .017 * s ** 1.1; x0, x1, y0, y1 = [int(max(0, v * W)) for v in (X - 3 * w, X + 3 * w, Y - 3 * w, Y + 3 * w)]; B[y0:y1, x0:x1] += np.exp(-((x[y0:y1, x0:x1] - X) ** 2 + (y[y0:y1, x0:x1] - Y) ** 2) / w ** 2) * .060 / (1 + 5 * s) ** .7
    nz = _fbm(W, H, seed + 9, 16, 5); B = np.clip(B * (.35 + 1.1 * nz), 0, 1) * 1.7; B = np.clip(B, 0, .92)[..., None]; a = a * (1 - B) + B * np.array((.16, .003, .006))
    a = np.clip(a, 0, 4); a = a / (1 + np.maximum(0, a - .7) * .8); im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); L = Image.new('RGB', (W, H)); D_ = ImageDraw.Draw(L); add = np.zeros((H, W, 3), np.float32)
    # bubbles: a thin bright ring, light on the upper side, a small window; a string from his head and gloves, some big and soft near the lens
    def bub(X, Y, q, k, soft=0.):
        m = int(q * 1.4 + 4 + soft * 3); x0, x1, y0, y1 = int(max(0, X - m)), int(min(W, X + m)), int(max(0, Y - m)), int(min(H, Y + m))
        if x1 <= x0 or y1 <= y0: return
        dx, dy = (xx[y0:y1, x0:x1] - X) / q, (yy[y0:y1, x0:x1] - Y) / q; rr_ = np.hypot(dx, dy); e = max(.10, 1.1 / q) + soft / q; ring_ = np.exp(-((rr_ - .92) / e) ** 2) * (.30 + .55 * np.clip(-dy, 0, 1) + .15 * np.clip(dy, 0, 1)); hi = np.exp(-(((dx + .38) / .20) ** 2 + ((dy + .42) / .14) ** 2)) * 1.1; add[y0:y1, x0:x1] += ((ring_ + hi) * k)[..., None] * np.array((.72, .95, 1.))
    src = [proj(head + V((.04, -.12, .15))), proj(J['nh']), proj(J['fh']), proj(J['neck'])]
    for i in range(150): sx_, sy_ = src[r.choice((0, 0, 0, 1, 2, 3))]; t = r.random() ** 1.3; q = (1.6 + 11 * r.random() ** 4) * u * 1.0; bub((sx_ + r.gauss(0, .012 + .075 * t) + .02 * math.sin(t * 9)) * W, (sy_ - t * .40) * H, q, r.uniform(.35, .95) * (1 - .4 * t))
    for i in range(9): bub(r.uniform(0, 1) * W, r.uniform(.1, .95) * H, r.uniform(16, 40) * u, .22, 7 * u)
    for i in range(170): X, Y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(.6, 1.9) * u; m = int(q * 3 + 1); x0, x1, y0, y1 = int(max(0, X - m)), int(min(W, X + m)), int(max(0, Y - m)), int(min(H, Y + m)); add[y0:y1, x0:x1] += (np.exp(-((xx[y0:y1, x0:x1] - X) ** 2 + (yy[y0:y1, x0:x1] - Y) ** 2) / q ** 2) * r.uniform(.05, .28))[..., None] * np.array((.6, .9, 1.))
    for w_ in [q[0] for q in MEMS]: X, Y = proj(V(w_)); add += (np.exp(-((x - X) ** 2 + (y - Y * H / W) ** 2) / .017) * (.07 + .17 * n))[..., None] * np.array((1., .42, .10))   # the only warm light down here
    # embers: torn off the pieces, some still glowing
    sp = Image.new('RGB', (W, H)); D_ = ImageDraw.Draw(sp)
    for i in range(46):
        c_ = r.choice(((.12, .62), (.86, .30), (.30, .50), (.72, .46), (.5, .56))); X, Y = (c_[0] + r.gauss(0, .11)) * W, (c_[1] + r.gauss(0, .07)) * H; q = (1.2 + 5 * r.random() ** 3) * u; t = r.uniform(0, 6.3); D_.polygon([(X + math.cos(t + v) * q * w_, Y + math.sin(t + v) * q * w_) for v, w_ in ((0, 1.3), (1.3, .6), (2.7, 1.), (4.2, .7))], fill=r.choice(((255, 150, 40), (255, 96, 16), (200, 52, 8))))
    s = np.asarray(sp, np.float32) / 255; add += s * .95 + np.stack([blur(s[..., i], 7 * u) for i in range(3)], -1) * 1.1
    a = np.asarray(im, np.float32) / 255; a = 1 - (1 - a) * (1 - np.clip(add, 0, 1)); g = blur(np.clip(a.max(2) - .72, 0, 1), 16 * u); a = a + g[..., None] * np.array((.5, .55, .5)); v = np.hypot((x - .5) * 1.05, hh - .44); a *= (1.05 - .75 * np.clip((v - .30) / .38, 0, 1) ** 1.3)[..., None]; a += np.random.default_rng(2).normal(0, .007, (H, W, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
if __name__ == '__main__': picture_of(build, sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[3]) if len(sys.argv) > 3 else 8)
