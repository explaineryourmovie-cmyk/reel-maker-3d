"""r 26 to 32, the quiet heart of the reel: new gloves on his bed, and through the window what they cost. Dad gives his scooter key to a buyer and walks home on foot in the rain.
One camera, no cut: gloves -> up with the glove -> to the wet window -> the key falls into the buyer's hand on beat 29 -> dad walks off under the street lamp -> back into the room -> the glove hits the lens on beat 32.
Light: bedside lamp (warm, inside), street lamp (cold, outside), a little night sky. Nothing else."""
from common import *
from hitfx import Blood
from scooter import scooter
WX0, WX1, WZ0, WZ1, WY = -.62, 1.02, .98, 2.42, 1.6      # window opening, inner face of the wall
GX, GY, GZ = -.02, .34, .515                              # the box with the gloves on the bed
SY = 5.55                                                 # the scooter's line on the street
LAMPP = V((.80, 1.16, .93)); COLD_ = (.60, .74, 1); WARMB = (1, .66, .36)
def pic_tag():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (300, 420), (244, 240, 228)); d = ImageDraw.Draw(im); d.rectangle((16, 16, 284, 404), outline=(200, 30, 34), width=9); d.ellipse((130, 34, 170, 74), fill=(60, 50, 44)); d.text((150, 170), 'NEW', font=F_('MontserratXB.ttf', 100), fill=(200, 30, 34), anchor='mm'); d.text((150, 300), '$189', font=F_('MontserratXB.ttf', 96), fill=(26, 26, 32), anchor='mm'); return picture('tagp', im, .7, .02)
def pic_sold():
    from PIL import Image, ImageDraw, ImageFilter
    rn = random.Random(4); im = Image.new('RGB', (720, 420), (198, 152, 98)); d = ImageDraw.Draw(im, 'RGBA'); [d.line((x, 0, x, 420), fill=(150, 108, 64, 60), width=3) for x in range(0, 720, 16)]
    f = F_('MontserratXB.ttf', 84); d.text((360, 86), 'FOR SALE', font=f, fill=(60, 46, 36, 255), anchor='mm'); [d.line((110, 86 + k, 610, 90 - k), fill=(196, 22, 28, 255), width=13) for k in (0,)]
    d.text((360, 268), 'SOLD', font=F_('MontserratXB.ttf', 236), fill=(200, 18, 26, 255), anchor='mm')
    for _ in range(40): x = rn.randrange(720); y = rn.randrange(420); d.line((x, y, x + rn.randint(-2, 2), y + rn.randint(15, 60)), fill=(120, 84, 50, 60), width=2)
    return picture('soldp', im, .8, .03)
def pic_fight():
    from PIL import Image, ImageDraw, ImageFilter
    rn = random.Random(9); im = Image.new('RGB', (420, 600), (196, 178, 142)); d = ImageDraw.Draw(im); d.rectangle((18, 18, 402, 582), fill=(112, 26, 28)); d.ellipse((70, 130, 350, 410), fill=(196, 150, 74))
    for s in (-1, 1): d.rounded_rectangle((210 + s * 62 - 62, 220, 210 + s * 62 + 62, 340), 46, fill=(236, 226, 200) if s < 0 else (30, 28, 36)); d.rectangle((210 + s * 128 - 26, 240, 210 + s * 128 + 26, 322), fill=(236, 226, 200) if s < 0 else (30, 28, 36))
    d.text((210, 76), 'FINAL FIGHT', font=F_('MontserratXB.ttf', 50), fill=(240, 226, 190), anchor='mm'); d.text((210, 478), 'CLUB 24', font=F_('MontserratXB.ttf', 78), fill=(240, 226, 190), anchor='mm'); d.text((210, 540), 'SATURDAY 9 PM', font=F_('MontserratXB.ttf', 28), fill=(214, 190, 150), anchor='mm')
    for _ in range(70): x = rn.randrange(420); y = rn.randrange(600); d.line((x, y, x + rn.randint(-20, 20), y + rn.randint(-20, 20)), fill=tuple(int(q * .8) for q in im.getpixel((x, y))), width=1)
    return picture('fightp', im.filter(ImageFilter.GaussianBlur(.7)), .6, .0)
def soften(z0, px):
    """what is right in front of the lens goes out of focus (drops on the glass, curtain, his shoulder)"""
    def fn(dst):
        import numpy as np
        from PIL import Image, ImageFilter
        im = Image.open(dst).convert('RGB'); W, H = im.size; z = np.load(dst + '.z.npy'); q = px * W / 1080
        if not (z < z0).any(): return
        m = Image.fromarray(((z < z0) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(q * .8)); a = np.asarray(m, np.float32)[..., None] / 255
        Image.fromarray((np.asarray(im, np.float32) * (1 - a) + np.asarray(im.filter(ImageFilter.GaussianBlur(q)), np.float32) * a).astype(np.uint8)).save(dst)
    return fn
def room_(c):
    wl, lo, hi, tr = paint('wall', (.15, .17, .27), (.40, .36, .32), None, None, .8), paint('wains', (.085, .10, .165), (.3, .27, .24), age=.9), paint('wainsh', (.11, .13, .205), (.3, .27, .24), age=.9), wood('trim', (.30, .27, .29), 0, rough=.5, worn=.9)
    b = Batch(c, 11); T = .18; Y = WY + T / 2; [b.box(((x0 + x1) / 2, Y, (z0 + z1) / 2), (x1 - x0, T, z1 - z0), wl, r=0) for x0, x1, z0, z1 in ((-3.4, WX0, 0, 3.6), (WX1, 3.4, 0, 3.6), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, 3.6))]; b.done()
    b = Batch(c, 12)
    for x0, x1 in ((-3.4, WX0 - .12), (WX0 - .12, WX1 + .12), (WX1 + .12, 3.4)):
        b.box(((x0 + x1) / 2, WY - .011, .44), (x1 - x0, .022, .86), lo, r=.002); b.box(((x0 + x1) / 2, WY - .03, .885), (x1 - x0, .06, .045), tr); n = max(1, round((x1 - x0) / .46)); w = (x1 - x0) / n; [b.box((x0 + (i + .5) * w, WY - .028, .46), (w * .76, .014, .6), hi) for i in range(n)]
    b.box((0, WY - .02, .07), (6.8, .04, .14), tr); b.done()
    rbox((0, -.7, -.06), (6.8, 4.62, .12), wood('floor', (.17, .098, .06), 1, True, .4, .9, .26, 0), c, idx=3, r=0)
    # window: a real hole in a real wall. reveal, sill, casing, sash with a transom bar so nothing crosses the view
    b = Batch(c, 13); m = tr; xc, zc, w, h = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2, WX1 - WX0, WZ1 - WZ0
    for s, x in ((-1, WX0), (1, WX1)): b.box((x + s * .05, WY - .02, zc), (.12, .05, h + .2), m); b.box((x - s * .022, WY + .10, zc), (.045, .06, h), m)
    b.box((xc, WY - .024, WZ1 + .06), (w + .34, .07, .13), m); b.box((xc, WY + .10, WZ1 - .022), (w, .06, .045), m); b.box((xc, WY + .10, WZ0 + .025), (w, .06, .05), m); b.box((xc, WY + .10, 2.08), (w, .05, .04), m); b.box((xc, WY + .10, 2.25), (.035, .045, .3), m)
    b.box((xc, WY - .05, WZ0 - .02), (w + .36, .2, .045), m, r=.012); b.done()
    b = Batch(c); rd = metal('rodm', (.42, .30, .14), .35, .4); b.tube((WX0 - .34, WY - .13, 2.62), (WX1 + .34, WY - .13, 2.62), .014, rd); [b.blob((x, WY - .13, 2.62), .032, rd) for x in (WX0 - .36, WX1 + .36)]; b.done()
    cu = cloth('curt', (.17, .075, .085)); sheet(c, WX0 - .30, WX0 + .12, .72, 2.6, WY - .13, cu, 6, .035, .32, 2); sheet(c, WX1 + .30, WX1 - .12, .72, 2.6, WY - .13, cu, 6, .035, .32, 3)
    # bed with its head under the window, clothes over the end, pillow
    bed(c, .22, .68, 1.62, 1.12, (.10, .135, .25), (.30, .25, .28)); b = Batch(c); wd = wood('hb', (.20, .11, .06), 0, rough=.5); b.box((.22, 1.50, .42), (1.16, .05, .78), wd, r=.02); b.done()
    # bedside table with the lamp that lights the room
    b = Batch(c); wd = wood('nst', (.23, .125, .065), 0, rough=.5); x, y = LAMPP.x + .16, LAMPP.y + .06; b.box((x, y, .56), (.40, .36, .035), wd); b.box((x, y + .01, .44), (.36, .32, .18), wd); b.box((x, y - .157, .44), (.30, .014, .13), wd); b.blob((x, y - .17, .44), .014, rd, 8); [b.box((x + i * .16, y + j * .13, .175), (.035, .035, .35), wd) for i in (-1, 1) for j in (-1, 1)]; b.done()
    b = Batch(c); L = LAMPP; b.turn((L.x + .16, L.y + .06, .578), [(0, .075), (.012, .08), (.03, .05), (.06, .03), (.11, .042), (.17, .03), (.22, .012), (.30, .012)], gloss('lampf', (.05, .13, .14), .2), 24); b.done()
    b = Batch(c, 999); b.turn((L.x + .16, L.y + .06, .80), [(0, .135), (.02, .132), (.20, .085), (.205, .08)], gloss('shade', (1, .62, .30), .8, 1.55, var=.1), 28); b.done().visible_shadow = False
    b = Batch(c); wk = gloss('mug', (.45, .44, .42), .3); b.turn((L.x + .03, L.y - .06, .578), [(0, .03), (.005, .034), (.08, .036), (.082, .033), (.01, .028)], wk, 18); b.done(); books(c, L.x + .06, L.y + .12, .578, 2, 3) if False else None
    pinned(c, (1.62, WY, 1.72), .56, .80, pic_fight(), .03); pinned(c, (-1.22, WY, 1.60), .40, .54, pic_night() if False else pic_family(), -.04)
    b = Batch(c); [b.box((-2.2, WY - .28, .0 + z), (.8, .5, .03), wood('shf', (.2, .11, .06), 0)) for z in (.03, .45, .9)]; [b.box((-2.2 + s * .4, WY - .28, .46), (.03, .5, .92), wood('shf', (.2, .11, .06), 0)) for s in (-1, 1)]; b.done()
def box_(c):
    """open cardboard box with tissue paper, lid leaning behind it"""
    kr, ti = gloss('boxk', (.045, .04, .05), .55, .0, bumps=.15, coat=.1), gloss('tissue', (.70, .67, .64), .8, .0, bumps=.3, var=.08, coat=0); b = Batch(c); x, y, z = GX, GY, GZ - .125; w, d, h = .52, .37, .135
    b.box((x, y, z + .006), (w, d, .012), kr); [b.box((x, y + s * d / 2, z + h / 2), (w, .012, h), kr, r=.003) for s in (-1, 1)]; [b.box((x + s * w / 2, y, z + h / 2), (.012, d, h), kr, r=.003) for s in (-1, 1)]; b.done()
    pillow(c, (x, y, z + .055), (w - .03, d - .03, .09), ti, seed=7, wr=.05, flat=.4); rn = random.Random(3)
    for k in range(9): a = k / 9 * 6.28; sheet_ = pillow(c, (x + math.cos(a) * w * .40, y + math.sin(a) * d * .38, z + (.075 if math.sin(a) < -.3 else .11)), (.17, .12, .07), ti, seed=20 + k, wr=.06, flat=.7, idx=40); sheet_.rotation_euler = (rn.uniform(-.5, .5), rn.uniform(-.6, .6), a)
    o = rbox((x + .10, y + .30, z + .13), (.54, .025, .36), kr, c); o.rotation_euler = (-.42, .08, -.06); t = text('CHAMP', (0, 0, 0), .085, mat('goldt', (.75, .5, .16), .05), c, FONT); t.pass_index = 999; t.matrix_world = Matrix.Translation((x + .10, y + .283, z + .13)) @ Euler((-.42, .08, -.06)).to_matrix().to_4x4() @ Matrix.Rotation(PI / 2, 4, 'X')
class Wrap(Wrap):   # turns lean across the arm, never along it: along it the turns shrink and leave black gaps when the forearm points down to the left
    def put(s, hand, elbow, sc=1.0):
        h, e = V(hand), V(elbow); d = (e - h).normalized(); x = V((.8, 0, .55)); x = x - d * x.dot(d); x = x.normalized() if x.length > .2 else d.orthogonal().normalized(); at(s.p, h, .081 * sc)
        for k, o in enumerate(s.b): a = h + d * (.03 + .026 * k) * sc; tl = x * .0045; along(o, a - tl, a + d * .029 * sc + tl, (.062 + .003 * (k % 2)) * sc)
class Keys:
    """scooter key on a ring with a leather tab, hangs from p"""
    def __init__(s, c):
        def fn(): b = Batch(c, 999); m = metal('keym', (.9, .78, .42), .22, 0); g = mat('keyg', (1, .82, .45), .35); b.path([V((.022 * math.sin(a), 0, -.022 + .022 * math.cos(a))) for a in [2 * PI * i / 12 for i in range(13)]], .005, m, 6); b.tube((0, -.004, -.062), (0, .006, -.062), .026, g, 16); b.box((0, 0, -.115), (.016, .009, .085), g, r=.002); [b.box((.013, 0, -.118 - i * .030), (.020, .008, .013), g, r=.001) for i in range(2)]; b.box((-.03, .006, -.075), (.03, .008, .09), gloss('tab', (.62, .05, .04), .4), rot=(0, .45, 0), r=.004); b.done(); [setattr(o, 'scale', (1.45,) * 3) for o in list(c.objects)[-1:]]
        s.put = group(c, fn, (0, 0, 0))
def outside(c):
    sky(c, 15, (.05, .06, .11), (.03, .035, .075), (.008, .01, .03), .5, .6); rbox((0, 7.2, -.05), (24, 11.0, .1), wetstone('road', (.05, .056, .075), .40), c, idx=4, r=0)
    b = Batch(c, 6); pv = wetstone('pave', (.085, .09, .11), .55); b.box((0, 8.1, .06), (24, 2.0, .12), pv, r=.02); [b.box((-9 + i * .62, 7.12, .062), (.6, .14, .135), paint('kerb', (.13, .13, .16), (.08, .08, .1), age=.5), r=.02) for i in range(30)]; b.done()
    [block(c, x, 2.9, h_, 9.1, sd, col, k, None, li, idx=30 + i) for i, (x, h_, sd, col, k, li) in enumerate(((-4.5, 5.6, 5, (.13, .085, .085), 'brick', .16), (-1.55, 6.6, 8, (.10, .115, .15), 'plaster', .10), (1.4, 5.9, 3, (.14, .095, .085), 'brick', .16), (4.35, 6.9, 6, (.10, .11, .14), 'plaster', .1)))]
    b = Batch(c); b.box((-1.55, 9.06, .95), (.8, .07, 1.7), wood('hdoor', (.10, .055, .04), 2)); b.done()
    return lamp(c, -1.45, 7.35, 3.3, 0, COLD_, 1)
BQ = [(28, 26), (30, 27.9), (30.9, 28.45), (31.72, 28.72), (32, 29), (32.3, 29.2), (34.7, 30.75), (35.1, 31.1), (36, 32)]
def BW(q):
    """song beat -> the older clock of the poses. The hush (29.7 to 31.9) belongs to dad and his scooter, the key lands on 32"""
    i = max(j for j, p in enumerate(BQ[:-1]) if p[0] <= q or j == 0); (a, u), (b, v) = BQ[i], BQ[i + 1]; return u + (v - u) * (q - a) / (b - a)
FACE = (33.2, 34.7)   # seen from the street: his face behind the wet window
def s_bedroom(c, cam):
    cam.data.clip_start = .01; world((.10, .13, .24), .10); room_(c); box_(c); post = outside(c); PQ = post[1]
    h = Actor('hero', c, **HEROK); dad = Actor('dad', c, **DADK); by = Actor('buy', c, sc=1.03, tee=(.16, .165, .18), shorts=(.05, .06, .09), pants=True, shoes=(.05, .05, .055), hair=None, emit=.03)
    for k, m in MATS.items():   # the people outside are soaked, he is dry
        if k[:4] in ('dadB', 'dadt', 'dads', 'dadc', 'buyB', 'buyt', 'buys'): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .42; q['Specular IOR Level'].default_value = .45
    col_ = Limb(5, MATS['dadtee'], c, dad.tee.pass_index)   # turned-up collar
    W1, W2, DW, DW2 = Wrap(c), Wrap(c), Wrap(c, 9), Wrap(c, 9); BL1, BL2 = Blood(c, W1.p.pass_index), Blood(c, W2.p.pass_index); G1, G2 = Glove(c), Glove(c, name='glove'); K1 = Keys(c); sc_ = scooter(c); sc_((.98, SY, 0), (0, 0, PI))
    sg = group(c, lambda: (rbox((0, .008, 0), (.50, .012, .30), cloth('board', (.42, .27, .14)), c, r=.004), card(c, (0, 0, 0), .49, .29, pic_sold())), (0, 0, .15)); st = Limb(3, gloss('strg', (.55, .5, .4), .8), c, 999)
    tag = group(c, lambda: (rbox((0, .004, -.046), (.078, .004, .112), mat('tagb', (.8, .78, .7)), c, r=.001), card(c, (0, 0, -.046), .076, .11, pic_tag())), (0, 0, 0)); ts = Limb(2, MATS['strg'], c, 999)
    # rain on the pane: beads that stay and a few that run down, each with a wet trail
    gl = glass('bead', (.92, .96, 1), .02, 0, 1.0); rn = random.Random(2); BD = [(new(ball(), gl, c, 999), rn.uniform(WX0 + .06, WX1 - .06), rn.uniform(WZ0 + .06, 2.04), rn.uniform(.0025, .0058)) for _ in range(120)]; RN = [(new(ball(), gl, c, 999), new(ball(), gl, c, 999), rn.uniform(WX0 + .08, WX1 - .08), rn.uniform(0, 1), rn.uniform(.16, .42), rn.uniform(.0045, .0068)) for _ in range(8)]
    for o, x, z, r_ in BD: o.matrix_world = Matrix.Translation((x, WY + .126, z)) @ Matrix.Diagonal((r_, .002, r_ * 1.25, 1))
    for q in BD: q[0].visible_shadow = False
    for q in RN: q[0].visible_shadow = q[1].visible_shadow = False
    LV = LAMPP + V((.16, -.10, .02)); lp = light('POINT', LV, None, 36, WARMB, .09, c); lp.visible_glossy = False
    up_ = light('SPOT', (LAMPP.x - .05, LAMPP.y - .25, 1.25), (GX, GY, GZ), 48, WARMB, .09, c, 62, .8)   # same lamp, its cone toward the bed
    rf = light('AREA', (.9, -1.9, 2.3), (-.35, .2, 1.1), 0, (1, .74, .50), 1.6, c); rf.visible_glossy = False   # lamp light coming back from the walls
    moon = light('AREA', (.2, WY + .30, 1.75), (-.1, -.4, .5), 9, (.45, .58, 1), 1.2, c); moon.visible_glossy = False
    sl = light('SPOT', PQ + V((.0, -.12, -.05)), (.1, SY - .3, .6), 900, COLD_, .07, c, 82, .7); sl.visible_glossy = False; sr = light('SPOT', (2.7, 7.0, 3.3), (0, SY - .2, .9), 260, (.45, .56, 1), .15, c, 60, .7); sr.visible_glossy = False; fl_ = light('AREA', (-.6, 2.4, 3.4), (.1, SY, .8), 85, (.5, .62, 1), 1.6, c); fl_.visible_glossy = False
    AW = (0, 0, -30)
    def hero(r):
        """near arm = the one on our side. bends over the bed, lifts the glove on both palms, looks up at the window; then both gloves on, turns, hits the lens"""
        late = r > 29.5
        if not late:
            k = K(r, (26.75, 0.), (27.9, 1.)); hd = K(r, (27.35, 0.), (28.2, 1.)); hip = K(r, (26.0, (-.50, .735)), (26.75, (-.50, .725)), (27.95, (-.54, .862))); g = K(r, (26.55, (GX - .125, GY - .045, GZ + .055)), (27.0, (GX - .10, GY - .06, GZ + .20)), (27.8, (-.12, GY - .10, 1.20)))
            le = K(r, (26.0, 55.), (26.75, 57.), (27.95, 5.)); pz = P(lean=le, nk=K(r, (26.4, 6.), (27.6, 30.), (28.25, -6.)), **legs(hip, (-.53, 0.), (-.66, 0.), 0, 1.0)); yaw = K(r, (27.2, 0.), (28.2, .62))
            nh = K(r, (26.0, (-.30, .02, .86)), (26.6, (g[0] - .085, g[1] - .095, g[2] - .085)), (99, (0, 0, 0))) if r < 26.6 else (g[0] - .085, g[1] - .095, g[2] - .085); fh = K(r, (26.0, (-.20, .62, .92)), (26.6, (g[0] + .045, g[1] + .12, g[2] - .075))) if r < 26.6 else (g[0] + .045, g[1] + .12, g[2] - .075); return pz, hip, yaw, nh, fh, V(g), k
        a = K(r, (31.5, 0.), (31.74, 1., 's')); f = K(r, (31.62, 0.), (31.93, 1., 'i')); yaw = K(r, (30.9, .55), (31.55, -.35), (31.93, -.92)); x = K(r, (29.5, -.54), (30.6, -.44), (31.45, -.44), (31.93, -.38)); hip = (x, .86 - .035 * a)
        pz = P(lean=5 - 6 * a + 26 * f, nk=K(r, (30.9, 4.), (31.5, 12.), (31.93, -8.)), **legs(hip, (-.50, 0.), (-.28, 0.), 0, 1.0)); fx = V((math.cos(yaw), math.sin(yaw), 0)); S_ = V((x, HY, 1.30)); rt = V((fx.y, -fx.x, 0))
        gd = K(r, (30.6, 0.), (31.45, 1.)); g0 = S_ + fx * (.30 - .10 * a) + V((0, 0, -.28 + .30 * gd)); fh = g0 - rt * .15 + V((0, 0, .03)) + fx * .02; nh0 = g0 + rt * .11 - fx * .12 * a - V((0, 0, .05 * a)); nh = nh0.lerp(PUNCH, f); return pz, hip, yaw, tuple(nh), tuple(fh), None, 1.
    HY = .30; PUNCH = CAM1 + (V((-.26, .12, 1.28)) - CAM1).normalized() * .215
    fce = light('AREA', (-.05, WY + .5, 2.1), (-.5, .3, 1.45), 0, (.62, .74, 1), .5, c); fce.visible_glossy = False   # the street lamp through the pane
    tears = Tears(c)
    def upd(t, a):
        Q = rr(t); r = BW(Q); face = FACE[0] <= Q < FACE[1]; tick(a + 3); figs = dict(hero=h, dad=dad)
        pz, hip, yaw, nh, fh, gp, lk = hero(r); J = h.pose(pz, (hip[0], HY), yaw, rz=hip[1], nh=nh, fh=fh, breath=.3); W1.put(J['nh'], J['ne']); W2.put(J['fh'], J['fe']); BL1.put(J['nh'], J['ne'], 0 if r > 29.5 else .95); BL2.put(J['fh'], J['fe'], 0 if r > 29.5 else .8); late = r > 29.5
        for k in 'nf': h.hand[k].hide_render = True
        # the pair of gloves: resting in the box, one lifted; later both on his fists
        rest2 = V((GX + .150, GY + .05, GZ + .055)); d2 = V((.93, -.30, .10)).normalized()
        if late: G1.put(J['nh'], J['ne']); G2.put(J['fh'], J['fe'])
        else:
            d0 = V((-.94, -.30, .10)); d1 = V((.10, -.34, .93)); d_ = (d0 * (1 - lk) + d1 * lk).normalized(); G1.put(gp, gp - d_ * .3, up=(0, -.2, 1), side=tuple(V((0, -.9, .45)) * (1 - lk) + V((-1, -.1, 0)) * lk)); G2.put(rest2, rest2 - d2 * .3, side=(0, -.9, .45))
        tw = .5 * math.exp(-max(0, r - 26.6) * .9) * math.sin((r - 26.6) * 5.4) if r > 26.6 else 0.
        if late: tag(AW); ts.put([V(AW)] * 2, .001)
        else: p0 = gp - d_ * .10 + V((.01, -.082, 0)); p1 = p0 + V((.035 * math.sin(tw) + .01, -.03, -.05)); ts.put([p0, p1], .0028); tag(p1, (-.5 * (1 - lk) - .06, tw * .6, .12))
        # dad: holds the key out, lets go on 28.72 so it lands on beat 29, stands a moment, turns away from us, walks. every foot stays where it lands
        sx = DX; yw = K(r, (29.12, 0.), (29.80, PI)); S1 = [(29.18, 29.62, sx + .02, 0.), (30.08, 30.66, sx - .78, 0.), (31.22, 31.80, sx - 1.62, 0.)]; S2 = [(29.50, 30.06, sx - .36, 0.), (30.64, 31.24, sx - 1.20, 0.), (31.78, 32.4, sx - 2.0, 0.)]
        fa, fb = steps(r, sx + .09, S1, h=.07), steps(r, sx - .08, S2, h=.07); hx = K(r, (29.2, sx), (29.6, sx - .04)) if r < 29.6 else Sp(r, (29.6, sx - .04), (30.08, sx - .22), (30.66, sx - .60), (31.24, sx - 1.0), (31.8, sx - 1.42), (32.4, sx - 1.8)); w = K(r, (29.4, 0.), (30.0, 1.)); bob = .018 * w * math.cos((r - 30.08) / .58 * 2 * PI); dh = (hx, .905 - .018 * w - bob)
        gv = K(r, (26, 1.), (29.02, 1.), (29.56, 0.)); pd = P(lean=K(r, (28.6, 9.), (29.4, 6.), (30.1, 13.)), nk=K(r, (28.6, 8.), (29.3, 12.), (30.1, 30.)), **legs(dh, fa, fb, yw, 1.06)); hp = V((HX, SY - .34, 1.24)); sw = math.sin((r - 30.08) / 1.16 * 2 * PI) * 13 * w; s0 = P_free(dad, pd, dh, yw, sw)
        nhd = mix(tuple(s0[0]), tuple(hp + V((-.06, 0, .225))), gv); dJ = dad.pose(pd, (dh[0], DY), yw, rz=dh[1], nh=nhd, fh=tuple(s0[1]), breath=.3); DW.put(dJ['nh'], dJ['ne'], 1.06); DW2.put(dJ['fh'], dJ['fe'], 1.06)
        for k in 'nf': dad.hand[k].hide_render = True
        nn, u_ = V(dJ['neck']), (V(dJ['head']) - V(dJ['neck'])).normalized(); f_ = V((math.cos(yw), math.sin(yw), 0)); sd = V((-f_.y, f_.x, 0)); col_.put([nn + u_ * .035 + f_ * .07 * math.cos(q) + sd * .085 * math.sin(q) for q in (.7, 1.9, PI, -1.9, -.7)], .034)
        # buyer astride, his palm waits, dips when the key lands, closes, goes to the ignition
        dip = -.03 * math.exp(-max(0, r - 29) * 5) * (r >= 29) * math.cos((r - 29) * 9); hb = K(r, (29.35, tuple(hp + V((.03, 0, -.05)))), (30.1, (.60, SY - .20, 1.05))); hb = V(hb) + V((0, 0, dip)); BX = 1.23
        bJ = by.pose(P(lean=K(r, (29.3, 16.), (30.1, 10.)), nk=K(r, (28.7, 10.), (29.1, 16.), (30.2, 4.)), nth=66, nkn=62, fth=66, fkn=62), (BX, SY - .02), PI, rz=.90, nh=tuple(hb), fh=(.56, SY + .25, 1.02), breath=.3)
        ph_ = V(dJ['nh']) + V((.03, -.075, -.055)); T0 = 28.72; land = hb + V((.095, -.075, .17)); fk = max(0, min(1, (r - T0) / (29 - T0))); kp = ph_ if r < T0 else (ph_.lerp(land, fk) + V((0, 0, (ph_.z - land.z) * (fk - fk * fk))) if r < 29 else land + V((0, .0, 0)))
        lay = K(r, (28.94, 0.), (29.06, 1.)); K1.put(kp - V((0, 0, .10 * lay)) if r < 31.5 else AW, (0, (.18 * math.sin((r - 26) * 5) if r < T0 else 0) + 1.35 * lay, .3 * lay))
        sb = V((.60, SY - .30, .985)); sa = .05 * math.sin(r * 2.4) + (.12 * math.exp(-(r - 29.1) * 1.6) * math.sin((r - 29.1) * 7) if r > 29.1 else 0); sp = sb + V((.17 * math.sin(sa), -.02, -.14)); sg(sp, (0, -sa, 0)); st.put([sp + V((-.20, 0, 0)), sb, sp + V((.20, 0, 0))], .004)
        ks = 1 - .5 * K(r, (28.0, 0.), (28.6, 1.), (30.7, 1.), (31.1, 0.))   # beads shrink when the lens stands right behind the pane, they must not cover a face
        for o, x, z, r_ in BD: o.matrix_world = Matrix.Translation((x, WY + .126, z)) @ Matrix.Diagonal((r_ * ks, .002, r_ * 1.25 * ks, 1))
        for o, o2, x, ph, v_, r_ in RN:
            r_ = r_ * ks
            u = (a * v_ + ph * 3) % 1.0; z = 2.03 - (u + .018 * math.sin(u * 40)) * 1.0; x_ = x + .012 * math.sin(z * 17 + ph * 9); o.matrix_world = Matrix.Translation((x_, WY + .126, z)) @ Matrix.Diagonal((r_, .0025, r_ * 1.5, 1)); L_ = min(.05, u * .3) + .001; o2.matrix_world = Matrix.Translation((x_, WY + .127, z + L_)) @ Matrix.Diagonal((r_ * .3, .0010, L_, 1))
        loc, tg, fv = CAM(r); c0 = CAM(BW(max(28, Q - 1 / 30 / BEAT)))
        if face: n_ = Q - FACE[0]; hd_ = V(J['head']); loc, tg, fv = (hd_.x + .30 - .05 * n_, WY + .62 - .10 * n_, hd_.z + .02), (hd_.x + .03, hd_.y, hd_.z - .05), 27. - 1.5 * n_
        fce.data.energy = 7. if face else 0.; tears(J['head'], 1.15, Q - 32.7, face)
        out = K(r, (27.9, 0.), (28.5, 1.), (30.9, 1.), (31.4, 0.)); sm = Storm([(PQ, COLD_, 2.6), (V((.4, 7.6, 2.4)), COLD_, .7), (V((0, 3.2, 2.2)), COLD_, .35)], lambda x, y: .12 if y > 7.1 else 0., box=(-3.4, 3.2, 2.0, 8.6), n=2300); bodies = [(dJ['head'], .17), (dJ['fs'], .08), (bJ['head'], .16), (bJ['ns'], .08)]
        rf.data.energy = 24 + 26 * K(r, (31.4, 0.), (31.9, 1.))
        halos = [(PQ, .13, COLD_, .30 * max(.35, out)), (LV, .20, WARMB, .12 * (1 - out))]
        return dict(sub=int(face), cam=(loc, tg, fv), figs=figs, post=[lambda path: camblur(path, c0, (loc, tg, fv), y=tg[1], shutter=.22)] if (27.6 < r < 28.8 or 31.0 < r < 31.9) and not face else [], pre=[lambda path: rain_out(sm, path, a + 3, loc, bodies), soften(mix(.02, .95, out), 9)], air=dict(halos=halos, focus=mix(3.1, 7.0, out) if not face else 2.4, blur=mix(1.6, .9, out), top=K(r, (31.6, .72), (32, 1.)), sat=1.0, gain=1.10), held=[('glove', 'hero', 'n', tuple(gp))] if gp is not None and r > 26.7 else [])
    return upd
def rain_out(sm, path, a, loc, bodies):
    """rain only beyond the pane: whatever stands in the room is put back untouched"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert('RGB'); sm.paint(path, a, loc, bodies); z = np.load(path + '.z.npy'); m = Image.fromarray(((z < WY + .08 - loc[1]) * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR); Image.composite(im, Image.open(path).convert('RGB'), m).save(path)
def CAM(r):
    loc = Sp(r, (26, (-.04, -.66, 1.10)), (26.7, (.16, -1.02, 1.22)), (27.3, (.26, -1.02, 1.32)), (27.9, (.28, -.35, 1.48)), (28.45, (.28, .62, 1.55)), (28.9, (.27, .98, 1.55)), (29.8, (.20, 1.02, 1.52)), (30.55, (.12, .95, 1.54)), (31.1, (.10, -.20, 1.46)), (31.55, (.10, -1.05, 1.36)), (31.95, tuple(CAM1)))
    tg = Sp(r, (26, (-.17, GY, .56)), (26.7, (-.09, GY, .69)), (27.3, (-.10, GY + .1, .98)), (27.9, (.12, 1.8, 1.24)), (28.45, (.44, 4.2, 1.24)), (28.9, (.57, SY - .3, 1.15)), (29.35, (.47, SY - .3, 1.05)), (30.1, (-.05, SY - .3, .98)), (30.55, (-.34, SY - .3, .98)), (31.1, (-.42, 3.2, 1.12)), (31.55, (-.36, .5, 1.24)), (31.95, (-.24, .13, 1.285)))
    fv = Sp(r, (26, 36.), (26.7, 47.), (27.3, 51.), (27.9, 48.), (28.45, 38.), (28.9, 30.), (29.3, 33.), (30.0, 42.), (30.55, 43.), (31.1, 48.), (31.55, 50.), (31.95, 46.)); return loc, tg, fv
CAM1 = V((-.02, -.62, 1.33))
DX, DY, HX = .04, SY - .34, .60
def P_free(f, p, hip, yaw, sw):
    """where both hands hang and swing when nobody holds them, elbows a little bent"""
    sc = f.sc; q = V((math.cos(yaw), math.sin(yaw), 0)); L = p['lean'] * D; sh = V((hip[0], DY, hip[1])) + (q * math.sin(L) + V((0, 0, 1)) * math.cos(L)) * .46 * sc; s = V((-q.y, q.x, 0)); s = (s if s.y < 0 else -s) * max(.25, abs(math.cos(yaw))); return [sh + s * k * .10 + q * (-.10 + .5 * math.sin(k * sw * D)) - V((0, 0, .535 * sc)) for k in (1, -1)]
