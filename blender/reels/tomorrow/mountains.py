"""TOMORROW, Anisagi's own picture of the opening (1 Jan): big window, mountains at night, one lies on his bed, one sits and tries to play. python3 mountains.py OUT.png W H spp [nocap]"""
from opening import *
NIGHT = dict(hi=(9, 16, 48), lo=(81, 114, 185), moon=(250, 246, 226), glow=(.8, .92, 1.1), gk=1., stars=1, far=((196, 212, 240), (62, 84, 140)), near=((140, 162, 206), (36, 54, 102)), mist=(96, 126, 186), pine=((30, 48, 88), (10, 18, 40)), at=(.70, .20), r=74)
def pic_mountains(w=1500, h=1300, pal=NIGHT, name='mount', e_=1.25):
    """moonlit snow mountains in layers, mist between them, stars, pines in front"""
    import numpy as np
    from PIL import Image, ImageFilter
    q = np.random.default_rng(7); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = yy / h; A = lambda *c_: np.array(c_, np.float32)
    im = A(*pal['hi']) * (1 - u[..., None]) + A(*pal['lo']) * u[..., None]
    st = np.zeros((h, w), np.float32); [st.__setitem__((slice(y, y + s), slice(x, x + s)), b) for x, y, s, b in zip(q.integers(0, w - 5, 260), q.integers(0, int(h * .55), 260), q.choice([2, 3, 5], 260, p=[.6, .3, .1]), q.uniform(90, 255, 260))]; im += st[..., None] * pal['stars']
    mx, my, r = w * pal['at'][0], h * pal['at'][1], pal['r']; d = np.hypot(xx - mx, yy - my); im += (np.exp(-(d / 300) ** 2) * 62 + np.exp(-(d / 130) ** 2) * 60)[..., None] * A(*pal['glow']) * pal['gk']; k = np.clip(r - d, 0, 2)[..., None] / 2; im = im * (1 - k) + A(*pal['moon']) * k
    if pal.get('clouds'):   # heaped summer clouds: white tops, blue-pink bellies
        g = np.random.default_rng(pal['clouds']); al = np.zeros((h, w), np.float32); sh = np.zeros((h, w), np.float32)
        for cx, cy, sz in ((.10, .40, 120), (.34, .49, 90), (.92, .38, 125), (.72, .47, 95), (.53, .50, 70)):
            for _ in range(95): x, y, r_ = cx * w + g.normal(0, sz * .85), cy * h - abs(g.normal(0, sz * .42)) + sz * .4, sz * g.uniform(.10, .30); k_ = np.clip((r_ - np.hypot(xx - x, yy - y)) / 5, 0, 1); lt = np.clip(.62 - ((xx - x) * -.35 + (yy - y)) / (r_ * 2.1), 0, 1); sh = sh * (1 - k_) + lt * k_; al = np.maximum(al, k_)
        al *= np.clip((h * .62 - yy) / (h * .12), 0, 1); cc = A(150, 184, 236) + (A(255, 253, 250) - A(150, 184, 236)) * np.clip(sh * 1.5, 0, 1)[..., None]; im = im * (1 - al[..., None] * .96) + cc * al[..., None] * .96
    def fbm(seed, n, rough=.5):
        g = np.random.default_rng(seed); y = np.zeros(w); a = 1.
        for o in range(8): m = int(n * 2 ** o) + 2; y += a * np.interp(np.linspace(0, m - 1, w), np.arange(m), g.uniform(-1, 1, m)); a *= rough
        return y
    def peaks(P, seed, amp): return np.interp(np.arange(w), [p[0] * w for p in P], [p[1] * h for p in P]) + fbm(seed, 7, .55) * amp
    for P, seed, amp, lit, dark, snow in (([(0, .50), (.14, .40), (.28, .52), (.46, .27), (.60, .46), (.78, .36), (1, .52)], 3, 16, *pal['far'], 1.), ([(0, .58), (.10, .62), (.25, .47), (.42, .66), (.62, .60), (.86, .45), (1, .58)], 5, 15, *pal['near'], .8)):
        top = peaks(P, seed, amp); dep = yy - top[None]; S1, S2, S3 = (fbm(seed + o, 16, .62) for o in (30, 31, 32)); sm = np.convolve(np.pad(top, 30, 'edge'), np.ones(61) / 61, 'valid'); sl = np.gradient(sm); at_ = lambda f, x: np.interp(x, np.arange(w), f)
        edge_ = xx + at_(S3, xx * .3 + dep * 1.4) * 26; right = np.clip(at_(sl, edge_) * 3.5 + .5, 0, 1); rib = right * at_(S1, xx - dep * .55) + (1 - right) * at_(S2, xx + dep * .55); L = np.clip(.16 + right * .52 + rib * .42, 0, 1); L = L * L * (3 - 2 * L)   # the sides turned to the moon are bright snow
        c_ = A(*dark) + (A(*lit) - A(*dark)) * (L * np.clip(1.15 - dep / (h * .42), .12, 1) * snow)[..., None]; mist = np.clip(dep / (h * .34), 0, 1)[..., None] ** 1.6; c_ = c_ * (1 - mist * .75) + A(*pal['mist']) * mist * .75; m = np.clip(dep, 0, 1.5)[..., None] / 1.5; im = im * (1 - m) + c_ * m
    pic = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); from PIL import ImageDraw; d = ImageDraw.Draw(pic)
    for base, col, n, s0 in ((.84, pal['pine'][0], 46, 95), (.95, pal['pine'][1], 30, 190)):
        d.rectangle((0, int(base * h), w, h), fill=col)
        for x in np.linspace(-20, w + 20, n): x += q.uniform(-18, 18); s = s0 * q.uniform(.55, 1.15); b = base * h + 12; [d.polygon([(x, b - s * (1 - .16 * j)), (x - s * (.07 + .052 * j), b - s * (.74 - .17 * j)), (x + s * (.07 + .052 * j), b - s * (.74 - .17 * j))], fill=col) for j in range(5)]
    m = picture(name, pic, .9, e_); b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; return m   # only glows: lamps of the room drew a hard line across it
def calmroom(c, X=.12, Z=1.86, Ww=1.56, Hh=1.30):
    paint('wall', (.085, .125, .165), (.12, .13, .14), age=.15); wood('floor', (.15, .078, .042), 1, True, .45, .5, .3, 0); wood('trim', (.20, .115, .062), 2, rough=.45, worn=.4); t = MATS['trim']
    b = Batch(c, 1); b.box((0, 1.65, 2.2), (7, .1, 4.4), MATS['wall'], r=0); b.done(); b = Batch(c, 2); b.box((0, -.5, -.03), (7, 6, .06), MATS['floor'], r=0); b.done(); b = Batch(c); b.box((0, 1.585, .07), (7, .03, .14), t, r=.006); b.done()
    card(c, (X, 1.592, Z), Ww, Hh, pic_mountains(), idx=3).visible_shadow = False
    b = Batch(c); [b.box((X + s * Ww / 2, 1.56, Z), (.06, .09, Hh + .06), t, r=.008) for s in (-1, 1)]; b.box((X, 1.56, Z + Hh / 2), (Ww + .06, .09, .06), t, r=.008); b.box((X, 1.53, Z - Hh / 2), (Ww + .20, .17, .05), t, r=.010); [b.box((X + s * Ww / 6, 1.575, Z), (.026, .04, Hh), t, r=.004) for s in (-1, 1)]; b.box((X, 1.575, Z + Hh * .17), (Ww, .04, .026), t, r=.004); b.done()
    cu = cloth('curt', (.30, .15, .09)); [sheet(c, X + s * (Ww / 2 + .16) - .15, X + s * (Ww / 2 + .16) + .15, .25, Z + Hh / 2 + .13, 1.47, cu, folds=4, amp=.03, seed=4 + s) for s in (-1, 1)]; b = Batch(c); b.tube((X - Ww / 2 - .4, 1.47, Z + Hh / 2 + .14), (X + Ww / 2 + .4, 1.47, Z + Hh / 2 + .14), .014, metal('rod', (.35, .24, .12), .3, .2), 12); b.done()
    b = Batch(c); rg, rg2 = cloth('rug', (.34, .10, .07)), cloth('rug2', (.50, .33, .18)); b.turn((.12, -.55, 0), [(0, .0005), (.014, .0006), (.014, .48)], rg, 48); b.turn((.12, -.55, 0), [(.0, .56), (.012, .56), (.0145, .46), (.013, .45)], rg2, 48); b.done()
def lying(c):
    calmroom(c); ruined('hero', k=.2); MATS['heroF'] = MATS['heroB']; h = Actor('hero', c, **{**HERO, 'emit': 0}); r = Actor('bud', c, **BUD); up = V((0, 0, 1))
    grp(c, lambda: bed(c, 0, 0, 1.95, .84, (.05, .12, .18), (.10, .19, .27)))((.12, 1.02, 0), (0, 0, -math.pi / 2)); grp(c, lambda: bed(c, 0, 0, 1.85, .80, (.26, .12, .06), (.38, .21, .10)))((-.98, -.05, 0), (0, 0, 0))
    # the one who gives up: flat on his back, one knee up, one hand under his head, phone over his face
    R0 = V((.02, .86, .475)); rp = P(lean=-79, nk=10, nth=86, nkn=-2, fth=138, fkn=108); r.pose(rp, (R0.x, R0.y), math.pi, rz=R0.z); hd = V(r.J['head']); pillow(c, (hd.x + .05, 1.02, hd.z - .17), (.36, .62, .20), cloth('pilw2', (.70, .68, .66)), seed=12, wr=.02, flat=.5); PHN = hd + V((-.27, -.12, .25)); r.pose(rp, (R0.x, R0.y), math.pi, rz=R0.z, nh=PHN + V((.01, -.015, -.06)), fh=hd + V((.07, .15, -.05)))
    b = Batch(c); ang = -.55; b.box(PHN + V((0, 0, .045)), (.014, .085, .165), gloss('phb', (.02, .02, .025), .2), rot=(0, ang, .62), r=.005); b.done(); b = Batch(c, 999); b.box(PHN + V((.0075, -.0055, .045)), (.003, .074, .150), gloss('phs', (.55, .75, 1), .2, 2.5), rot=(0, ang, .62), r=.001); b.done(); light('SPOT', PHN + V((.02, -.03, .05)), hd, 5, (.55, .75, 1), .05, c, 110, .8)
    # the one who tries: on the edge of his bed, bent over the taped guitar
    HY = -.85; H0 = V((-.60, -.52, .47)); f = V((math.cos(HY), math.sin(HY), 0)); left = V((-f.y, f.x, 0)); nk = left + up * .42; front = f + up * .10; gp = H0 + f * .25 + up * .245 - left * .03; guitar(c, 'old')(*hold(gp, nk, front)); S_ = lambda *q: spot(gp, nk, front, q); h.pose(P(lean=16, nk=32, nth=80, nkn=78, fth=74, fkn=70), (H0.x, H0.y), HY, rz=H0.z, nh=S_(.03, -.105, 0), fh=S_(.40, -.085, -.012))
    LP = V((-.66, -.30, 2.02)); lamp_cord(c, LP, col=(.42, .15, .04), e=7, w=.15); light('SPOT', LP + V((0, -.02, -.04)), LP + V((.10, -.15, -2)), 120, (1, .66, .34), .05, c, 104, .7); light('SPOT', (-.1, -3.0, 2.4), (-.5, -.5, .8), 62, (1, .72, .46), .2, c, 34, .9)
    light('AREA', (.12, 1.45, 1.95), (.15, -.6, .1), 46, (.46, .64, 1), 1.2, c); light('SPOT', (1.7, -1.6, 2.7), (.35, 1.0, .65), 75, (.50, .68, 1), .25, c, 44, .8); light('AREA', (1.6, -5, 3.0), (0, 0, .9), 34, (.42, .55, .85), 2.4, c); world((.05, .08, .16), .4)
    return dict(cam=((.02, -8.2, 1.36), (-.02, 0, 1.18), 23.5), halos=[((LP.x, LP.y, LP.z - .03), .16, (1, .62, .28), .32)])
if __name__ == '__main__':
    out = sys.argv[1]; W, H_, spp = [int(q) for q in sys.argv[2:5]]; cam = setup(W, H_, 1, spp); A = lying(coll('b')); loc, tgt, fov = A['cam']; look(cam, V(loc), V(tgt), fov); shoot(out, ink=3 if W <= 540 else 7, inkz=9, thin=3); air(out, halos=A['halos'], sat=1.05, top=.9, gain=1.2, blur=.2, focus=30)
    if 'nocap' not in sys.argv: caption(out, 'BRO, GIVE IT UP ALREADY.', .70, .80, 28)
