"""ALL GOOD, the opening the person directed (2026-12-25, 21:20 India): beats -24 to 2, frames 0 to 393. It replaces the crash as the hook.
  hook  -24 .. -13.32   pitch black, two sparks, on beat -23 the lighter burns: his bandaged head, a cigarette. The flame goes down to the table and shows why: empty wallet, FEES DUE. The phone lights up: ARE YOU OK? He types NO, takes it back, ALL GOOD, MOM.
  moms  -13.32 .. -10.5 the boom is her cough. All she has goes into FEES, MEDICINE is empty from the first picture to the last
  paid  -10.5 .. -8     his phone: FEES PAID. He looks at the cigarette and drives it into the paper that said FEES DUE. He learns that the money is gone, never that she is ill
  wipe  -8 .. 0         the foggy mirror: tonight's crash, himself on the floor, the three of them at dinner. The glass goes dark and he sees himself. He draws back
  burst 0 .. 2          his fist hits on the drop, the glass bursts at us, hangs in the air with his memories in it, we fly through the hole into the first picture of the grind (frame 394, scene_grind.py)
stills: python3 scene_open.py --beats=-24,-23.9,-23 --rs 1 --spp 6 --out /tmp/o"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
import scene as LEAD
from PIL import Image as _I
import animefx, stick_stage, timing
from animefx import burst_lines
from shatter import cells
from wear import Wear
UP, POSE_ = V((0, 0, 1)), P
def fig(c): h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .45, .4); return h
class Grab:
    """keeps the depth picture for what is painted later (air() eats the file)"""
    def __call__(s, p): import numpy as np; s.z = np.load(p + '.z.npy')
def swirl(w, h, t, seed=3):
    """threads and eddies in the smoke: noise pushed around by slower noise, its ridges are the threads. About 1 on average"""
    import numpy as np
    from PIL import Image
    rn_ = np.random.default_rng(seed); f = lambda c: np.asarray(Image.fromarray((rn_.random((c * 3, c)) * 255).astype(np.uint8)).resize((w * 2, h * 3), Image.BICUBIC), np.float32) / 255
    A, B, C, D = f(9), f(11), f(15), f(31); yy, xx = np.mgrid[0:h, 0:w]; at = lambda F, x, y: F[y.astype(int) % (h * 3), x.astype(int) % (w * 2)]; u = t * h * .10
    dx, dy = (at(A, xx, yy + u) - .5) * w * .55, (at(B, xx + w // 2, yy + u * .7) - .5) * w * .55; q = lambda F, k: 1 - abs(2 * at(F, xx + dx * k + w // 3, yy + dy * k + u * 1.6) - 1); r = .54 * q(C, 1.) + .46 * q(D, .8); return .40 + 1.12 * np.clip(r, 0, 1) ** 1.7
class Smoke:
    """cigarette smoke, painted over the finished picture: many small puffs that rise, curl and grow, thin where they are young. lit(p) = colour of the light there, so it is only seen where something shines on it.
    stream(t0, t1, pos(t), rate) from the tip, breath(t0, pos, dir, n) blown out"""
    def __init__(s, seed=1): s.P, s.rn = [], random.Random(seed)
    def stream(s, t0, t1, pos, rate=60, k=1.):
        n = int((t1 - t0) * rate)
        for i in range(n): u = t0 + (t1 - t0) * (i + s.rn.random()) / n; s.P.append((u, V(pos(u)), V((s.rn.gauss(0, .006), s.rn.gauss(0, .006), .26 + s.rn.uniform(0, .05))), .0045, .030, 1.5, .55 * k, s.rn.uniform(0, 6.28)))
    def breath(s, t0, pos, d, n=140, speed=.9, dur=.45, k=1.):
        d = V(d).normalized()
        for i in range(n): u = s.rn.random(); s.P.append((t0 + dur * u, V(pos), (d + V([s.rn.gauss(0, .16) for _ in range(3)])) * speed * s.rn.uniform(.45, 1.1), .012, .105, 1.7, .42 * k, s.rn.uniform(0, 6.28)))
    def paint(s, path, t, lit, z, k=1.):
        import numpy as np
        from PIL import Image, ImageFilter
        im = Image.open(path).convert('RGB'); W, H = im.size; w, h = W // 3, H // 3; D_ = np.zeros((h, w, 3), np.float32); zh, zw = z.shape[:2]; bpy.context.view_layer.update(); cam = LEAD.S.camera; M = cam.matrix_world.normalized().inverted(); foc = cam.data.lens / 24 * h; on = 0
        for t0, p, v, r0, gr, life, a, ph in s.P:
            e = t - t0
            if not 0 < e < life: continue
            dr = (1 - math.exp(-2.6 * e)) / 2.6; q = p + V((v.x * dr, v.y * dr, v.z * (dr if v.length > .4 else e) + .10 * e * e * (v.length > .4))) + V((math.sin(e * 3.1 + t0 * 5 + 1.3 * math.sin(e * 2)) * .030 * e, math.cos(e * 2.3 + t0 * 4) * .02 * e, 0)); c = M @ q
            if c.z > -.25: continue
            x, y = w / 2 + c.x / -c.z * foc, h / 2 - c.y / -c.z * foc; r = max(1.1, (r0 + gr * e) / -c.z * foc); R_ = int(r * 2.4) + 1; x0, x1, y0, y1 = max(0, int(x) - R_), min(w, int(x) + R_ + 1), max(0, int(y) - R_), min(h, int(y) + R_ + 1)
            if x1 <= x0 or y1 <= y0 or float(z[min(zh - 1, max(0, int(y / h * zh))), min(zw - 1, max(0, int(x / w * zw)))]) < -c.z * .985: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) - x, np.arange(y0, y1) - y); al = a * min(1, e / .06) * (1 - e / life) ** 1.3 * (r0 / (r0 + gr * e)) ** .62; D_[y0:y1, x0:x1] += (np.exp(-(gx * gx + gy * gy) / (r * r) * 1.5) * al * k)[..., None] * np.array(lit(q), np.float32); on = 1
        if not on: return
        D_ *= swirl(w, h, t)[..., None]
        lay = np.stack([np.asarray(Image.fromarray(D_[..., i]).resize((W, H), Image.BICUBIC)) for i in range(3)], -1); A = np.asarray(im, np.float32); lay = np.clip(lay, 0, None); lay = 235 * (1 - np.exp(-lay)); Image.fromarray(np.clip(255 - (255 - A) * (1 - lay / 255), 0, 255).astype(np.uint8)).save(path)
# ---------- his room, the same one he studies in later (scene_grind.s_gdesk): one table, one window, the night outside ----------
def den(c):
    world((.05, .07, .14), .05); Y1 = 1.55; XW = .74; b = Batch(c, 1); wl = paint('dwall', (.13, .17, .21), (.28, .27, .25), age=1.); [b.box(q, w, wl, r=.002) for q, w in (((XW - 2.0, Y1 + .1, 1.8), (3.0, .2, 3.8)), ((XW + 1.62, Y1 + .1, 1.8), (2.24, .2, 3.8)), ((XW, Y1 + .1, .60), (1.0, .2, 1.4)), ((XW, Y1 + .1, 3.10), (1.0, .2, 1.2)))]; b.done(); rbox((0, -1.5, -.05), (8, 7, .1), wood('dfloor', (.11, .075, .055), 1, True, .4, .9, .3, 0), c, idx=3, r=0)
    tr = wood('trim', (.42, .33, .25), 0, rough=.5, worn=.8); b = Batch(c); [b.box((XW + s_ * .52, Y1 - .03, 1.90), (.075, .09, 1.26), tr) for s_ in (-1, 1)]; b.box((XW, Y1 - .03, 2.50), (1.14, .1, .09), tr); b.box((XW, Y1 - .06, 1.29), (1.18, .18, .05), tr); b.box((XW, Y1 + .02, 1.90), (.035, .04, 1.2), tr); b.box((XW, Y1 + .02, 2.04), (1.0, .04, .035), tr); b.done(); card(c, (XW + .02, Y1 + .32, 1.86), 1.30, 1.50, pic_night(), idx=2).visible_shadow = False; sk = MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; sk.default_value = .30
    b = Batch(c, 999); dw = glass('dew', (.8, .9, 1), .02, .06, .6); rn = random.Random(8)
    for _ in range(110): x, z = XW + rn.uniform(-.48, .48), rn.uniform(1.34, 2.46); q = rn.uniform(.003, .0075); b.blob((x, Y1 + .05, z), (q, .003, q * 1.4), dw, 8); rn.random() < .25 and b.tube((x, Y1 + .05, z), (x + rn.uniform(-.006, .006), Y1 + .05, z + rn.uniform(.05, .2)), .0022, dw, 5)
    b.done(); card(c, (-.62, Y1 - .012, 2.0), .46, .55, pic_calendar(27, 'calg', 'MARCH'), idx=4, curl=.04); shelf(c, -.60, 1.36, .80, y=Y1, items='books', seed=5); table2(c, 0, 0, 1.62, .66, .76, (.27, .14, .075)); chairf(c, 0, .60); return sk
def pic_due():
    """the letter: two words, the biggest thing on it"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 840, 1020; im = Image.new('RGB', (W, H), (240, 236, 226)); d = ImageDraw.Draw(im); rn = random.Random(4)
    for _ in range(420): x, y = rn.randrange(W), rn.randrange(H); v = rn.randint(-6, 6); d.line((x, y, x + rn.randint(4, 30), y + rn.randint(-2, 2)), fill=(240 + v, 236 + v, 226 + v))
    d.rectangle((60, 66, 210, 150), fill=(40, 56, 98)); [d.rectangle((240, 74 + i * 30, 240 + (430, 330, 380)[i], 88 + i * 30), fill=(120, 122, 134)) for i in range(3)]; R_ = (196, 18, 22); t = Image.new('L', (W, H), 0); q = ImageDraw.Draw(t); f = ImageFont.truetype(FONT, 318); s = min(318, int(318 * (W - 150) / f.getlength('FEES'))); f = ImageFont.truetype(FONT, s); q.rounded_rectangle((36, 214, W - 36, 826), 34, outline=255, width=26); q.text((W / 2, 378), 'FEES', font=f, fill=255, anchor='mm'); q.text((W / 2, 664), 'DUE', font=ImageFont.truetype(FONT, int(s * 1.12)), fill=255, anchor='mm'); im.paste(R_, (0, 0), t)
    d = ImageDraw.Draw(im); [d.rectangle((60, 872 + i * 34, 60 + (700, 640, 300)[i], 884 + i * 34), fill=(150, 150, 158)) for i in range(3)]; d.line((0, H / 2 + 4, W, H / 2), fill=(222, 216, 204), width=5); return picture('due', im, .8, .015)
def wallet(c):
    """lies open towards us: the long pocket for notes gapes and is empty, no card in the slots, only mom's picture behind the window. origin = middle, on the table"""
    le, l2, dk, st = gloss('wal', (.30, .115, .040), .36, bumps=.5), gloss('wal2', (.40, .165, .060), .36, bumps=.5), gloss('wali', (.012, .006, .004), .9), gloss('wals', (.86, .62, .34), .8); im = pic_mom(260)
    def fn():
        b = Batch(c, nid()); b.box((0, .004, .005), (.312, .196, .010), le, r=.005); b.box((0, .056, .0115), (.290, .062, .003), dk, r=.0008); b.done()   # back wall, and the dark inside of the open pocket
        for s_ in (-1, 1):
            b = Batch(c, nid()); X = s_ * .077; b.box((X, -.026, .016), (.150, .126, .009), l2, r=.004); [b.box((X + k * .0104, -.082, .0212), (.006, .0016, .001), st, r=.0002) for k in range(-6, 7)]; [b.box((X + s_ * .068, -.026 + k * .0104, .0212), (.0016, .006, .001), st, r=.0002) for k in range(-5, 6)]; b.done()
        for k in range(3): b = Batch(c, nid()); b.box((-.077, -.012 - .022 * k, .0225 + .0022 * k), (.118, .050, .0022), le if k % 2 == 0 else l2, r=.001); b.done()   # three empty slots, one step lower each
        i = nid(); b = Batch(c, i); b.box((.077, -.026, .0216), (.096, .098, .003), dk, r=.001); b.done(); card(c, (.077, -.026, .0238), .082, .084, picture('walpic', im, .3, .04, .4), rot=(-PI / 2, 0, 0), idx=i)
        b = Batch(c); b.box((0, -.024, .010), (.006, .126, .010), dk, r=.001); co = metal('coin', (.62, .42, .13), .25, .2); [b.tube((x, y, .0255), (x, y, .030), .0135, co, 18) for x, y in ((-.107, -.046), (-.064, -.040))]; b.done()   # two coins are all that is left
    return grp(c, fn)
def pic_son(size=400):
    """his picture on mom's phone, the twin of pic_mom()"""
    from PIL import Image, ImageDraw
    s = 2; W = size * s; im = Image.new('RGB', (W, W), (120, 168, 196)); d = ImageDraw.Draw(im); k = W / 400; K_ = (22, 18, 24)
    for i in range(24): d.ellipse(((200 - 260 + i * 6) * k, (150 - 260 + i * 6) * k, (200 + 260 - i * 6) * k, (150 + 260 - i * 6) * k), fill=tuple(int(a + (b - a) * i / 24) for a, b in zip((96, 146, 178), (176, 214, 230))))
    d.rounded_rectangle((92 * k, 284 * k, 308 * k, 470 * k), 74 * k, fill=(232, 104, 22), outline=K_, width=int(9 * k)); d.ellipse((108 * k, 78 * k, 292 * k, 268 * k), fill=(247, 243, 235), outline=K_, width=int(9 * k)); return im.resize((size, size), Image.LANCZOS)
def lock_screen(t, on=1., clock='23:40', who='Mom', pic=None, L=('ARE YOU', 'OK?'), c0=(14, 30, 56), c1=(34, 56, 90)):
    """a phone in the dark: the clock and one message, big enough for a thumb-sized picture"""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 480, 960; F = lambda z, b=1: ImageFont.truetype(os.path.join(KIT, 'fonts', 'Inter560.ttf'), z); im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    d.text((W / 2, 150), clock, font=F(148), fill=(236, 242, 248), anchor='mm'); u = ss(on); y0 = 300 - 60 * (1 - u); z = Image.new('RGBA', (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(z); q.rounded_rectangle((18, y0, W - 18, y0 + 340), 46, fill=(240, 244, 248, int(246 * u))); im.paste(z, (0, 0), z)
    if u > .4:
        p = pic or pic_mom(120); m = Image.new('L', (120, 120), 0); ImageDraw.Draw(m).ellipse((2, 2, 118, 118), fill=255); im.paste(p, (44, int(y0) + 26), m); d = ImageDraw.Draw(im); d.text((186, y0 + 86), who, font=F(76), fill=(16, 22, 30), anchor='lm'); hx, hy, s_ = 186 + F(76).getlength(who) + 48, y0 + 88, 1.75
        d.polygon([(hx + 16 * math.sin(k / 20 * PI) ** 3 * s_, hy - (13 * math.cos(k / 20 * PI) - 5 * math.cos(k / 10 * PI) - 2 * math.cos(k * .15 * PI) - math.cos(k * .2 * PI)) * s_) for k in range(40)], fill=(240, 48, 74)); z = min(94, *(int(94 * (W - 70) / F(94).getlength(l)) for l in L)); [d.text((W / 2, y0 + 206 + 84 * i), l, font=F(z), fill=(16, 22, 30), anchor='mm') for i, l in enumerate(L)]
    return im
class Lighter:
    """the cheap plastic lighter everybody knows: blue body, metal hood, wheel. put(p, lean, flame 0-1): p = where the flame comes out. The flame is a real shape with its own point light"""
    def __init__(s, c, z=1.30):
        pl, st, dk, rd = gloss('ltpl', (.02, .30, .66), .12, .02), metal('ltst', (.74, .73, .70), .22, .05), gloss('ltdk', (.03, .03, .035), .5), gloss('ltrd', (.70, .05, .03), .3)
        def body():
            b = Batch(c, nid()); q = lambda *a: tuple(v * z for v in a); b.box(q(0, 0, -.068), q(.036, .021, .088), pl, r=.0085 * z); b.box(q(0, 0, -.012), q(.0345, .0205, .026), st, r=.004 * z); b.tube(q(.009, -.0095, .001), q(.009, .0095, .001), .0085 * z, dk, 14); b.box(q(.0165, 0, .004), q(.013, .016, .007), rd, r=.002 * z); b.done()
        s.b = grp(c, body); m = gloss('lflame', (1, .27, .025), .5, 1.9, var=.06); m2 = gloss('lflame2', (1, .60, .17), .5, 2.0, var=.05); b = Batch(c, 999); b.turn((0, 0, 0), [(0, .004), (.012, .0125), (.028, .0135), (.050, .0085), (.074, .0030), (.092, .0002)], m, 16); s.f = b.done(); b = Batch(c, 999); b.turn((0, -.004, .003), [(0, .002), (.010, .0072), (.024, .0074), (.050, .0002)], m2, 12); s.f2 = b.done(); s.f.visible_shadow = s.f2.visible_shadow = False
        s.L = light('POINT', (0, 0, 0), None, 0., (1, .56, .22), .012, c); s.L.visible_glossy = False
    def put(s, p, lean=0., flame=0., t=0., wind=0.):
        p = V(p); s.b(p, (0, lean, 0)); fl = 1 + .10 * math.sin(t * 41) + .07 * math.sin(t * 67 + 1); k = max(.001, flame); sw = .10 * math.sin(t * 9.3) + .07 * math.sin(t * 15.1) + wind
        for o, q in ((s.f, 1.), (s.f2, 1.)): o.hide_render = flame < .03; o.matrix_world = Matrix.Translation(p + V((-.004, 0, .002))) @ Matrix(((k * .5 + .5, 0, sw, 0), (0, k * .5 + .5, 0, 0), (0, 0, k * fl, 0), (0, 0, 0, 1)))
        s.p = p + V((sw * .04, 0, .040 * k)); s.L.location = s.p + V((-.014, -.055, -.004)); return fl   # the lamp stands a little before the flame: it shows the fingers and the lighter, and does not burn out the tip of the cigarette
def clean(w, tail=True):
    """after w.put(): no raw knuckles where a Grip is the hand (they sat on his wrist like a pink cap), and no loose ends of the bandage if tail=False"""
    [setattr(o, 'hide_render', True) for L in w.raw.values() for o in L]; tail or [setattr(q.o, 'hide_render', True) for q in w.tail]
def cig_(c, n=1., name='cg'):
    """origin = filter end, along +x, n = how much of it is left. returns put(p, direction, glow), its tip"""
    LE = .062 + .108 * n; fi, wh, ash = gloss('cfil', (.72, .38, .10), .7), gloss('cwht', (.93, .91, .86), .8), gloss('cash', (.30, .29, .28), .95, bumps=.6); tm = gloss('ctip', (1, .22, .03), .6, 6.)
    def fn(): b = Batch(c, nid()); b.tube((0, 0, 0), (.052, 0, 0), .0122, fi, 14); b.tube((.052, 0, 0), (LE, 0, 0), .0118, wh, 14); b.tube((LE, 0, 0), (LE + .010, 0, 0), .0112, ash, 12, .0095); b.done()
    g = grp(c, fn); o = new(ball(), tm, c, 999); e = tm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; L = light('POINT', (0, 0, 0), None, 0., (1, .30, .07), .012, c); L.visible_glossy = False
    def put(p, d, glow=.3, show=True):
        d = V(d).normalized(); q = V((1, 0, 0)).rotation_difference(d); g(p, tuple(q.to_euler())); tip = V(p) + d * (LE + .008); o.matrix_world = Matrix.Translation(tip) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((.008, .0105, .0105, 1)); o.hide_render = glow <= .02 or not show; e.default_value = 1. + 2.3 * glow; L.location = tip + V((0, -.02, .005)); L.data.energy = .16 * glow * show; show or g((0, 0, -9)); put.tip = tip; return tip
    return put
T0 = {k: V(p) for k, p in dict(wallet=(.012, -.222, .76), due=(.0, .040, .765), phone=(-.300, -.090, .808)).items()}   # one above the other, so one tall picture holds both
CHAT1, CHAT2 = timing.CHAT1, timing.CHAT2   # sfx_open.py uses them too
PR = (-1.32, 0, -.10)   # how a phone lies on a table
def over(p, k=1.): n = Euler(PR).to_matrix() @ V((0, -1, 0)); q = V(p) + n * .0112; return (*(q + n * .887 * k), *q)   # the camera straight above a phone, where it is exactly as big as the chat card that opens there (fov 22.2)
DIVE = over(T0['phone'])
def chat_pic(CH, t, T=.66):
    """what a Chat shows at the time t, as a picture for a phone that lies in the scene"""
    if CH.T != T: CH.T = T; CH.C = {}; [m.pop('L', None) for m in CH.items]
    return CH.screen(t)[0].convert('RGB')
def s_hook(c, cam):
    sk = den(c); h = fig(c); w = Wear(h, c); LT = Lighter(c); CG = cig_(c); gr = Grip('lh', c, MATS['heroB'], r=.0195); ph = bigphone(c, picture('lock', lock_screen(0), .25, 1.6, .5), .165); em = MATS['lock'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; wl = wallet(c); wl(T0['wallet'], (0, 0, .05)); card(c, tuple(T0['due']), .250, .304, pic_due(), rot=(-PI / 2, 0, -.045), curl=.10); CH = Chat(pic=pic_mom(), **CHAT1); MI = Mist(.055, far=8.); GZ_, SM, SK = Grab(), Smoke(4), Spray(hot=True, floor=.77, wide=1.7)
    ashtray(c, (.50, .10, .76), 6)
    ml = rim(c, (1.25, 1.30, 2.35), (.0, .25, 1.15), 0, COOL, 46, .25); pl = light('AREA', (-.29, -.13, 1.02), (-.20, .2, 1.2), 0., (.55, .76, 1), .22, c); fl_ = light('AREA', (-.9, -2.4, 1.9), (0, 0, 1.0), .2, (.42, .55, 1), 1.4, c)
    S1, S2, ON, OUT, BUZZ = -24., -23.5, -23., -20.15, -20.   # two sparks, the flame, the thumb lets go, the phone
    yaw = -PI / 2 + .50; t_ = at_
    def tipof(H): return V(H) + V((.52, -.76, -.46)).normalized() * .148, V((.60, -.76, -.24)).normalized()
    def body(r, t):
        br = math.sin(t * 2.1); lift = K(r, (-22.5, 0.), (-21.9, 1.)); bow = K(r, (-24, .8), (-23.1, 1.), (-22.5, 1.), (-21.9, 0.)); return add(SITF, lean=11 + 5 * bow + .8 * br, nk=9 + 9 * bow - 6 * lift + .6 * br + K(r, (-20., 0.), (-19.5, 9.)))
    def mouth(u): J = h.pose(body(beat(u), u), (0, .46), yaw, rz=.60); return tipof(J['head'])
    def wick(r, tip): return (V(tip) + V((.002, -.002, -.052 - .012 * K(r, (-23.6, 1.), (-23.1, 0.)) - .03 * K(r, (-22.5, 0.), (-22.3, 1.)))) ).lerp(V(Sp(r, (-22.4, (.22, -.05, 1.08)), (-21.55, (.075, .165, .930)), (-20.9, (.052, .172, .920)), (-20.1, (.058, .170, .924)), (-19.5, (.20, .20, .95)), (-13, (.24, .22, .95)))), K(r, (-22.42, 0.), (-21.6, 1.)))
    TIP0 = [V(q) for q in (lambda md: (md[0], md[0] + md[1] * .178))(mouth(at_(-23.7)))][1]
    [SK.burst(max(-.05, t_(s_)), tuple(wick(s_, TIP0) + V((.010, -.006, .006))), (-.45, -.55, .62), n, v, sd, .62) for s_, n, v, sd in ((S1 - .12, 60, 1.5, 3), (S1 - .04, 50, 1.2, 13), (S2, 60, 1.6, 5), (S2 + .06, 30, 1.2, 6), (ON - .05, 24, 1.0, 7))]; SK.done()
    def upd(t, a):
        r = beat(t); q = body(r, t); strike = max(0., 1 - abs(r - S1) / .16, 1 - abs(r - S2 - .03) / .16, .8 * (1 - abs(r - ON + .05) / .10)); J = h.pose(q, (0, .46), yaw, rz=.60); H = V(J['head']); m_, d = tipof(H); tip = m_ + d * .178; wk = wick(r, tip); root = wk + V((.062, .070, -.150)); J = h.pose(q, (0, .46), yaw, rz=.60, nh=(-.27, .43, .62), fh=tuple(root))   # one hand holds the lighter, the other one lies in his lap: nothing may stand between the flame and his face (a hand round the flame hid both)
        w.put(1, yaw, 0, t, wrap=False); clean(w, False); fire = 0. if r < ON else K(r, (ON, .55), (ON + .10, 1.3, 'o'), (ON + .32, 1.)) * K(r, (OUT - .06, 1.), (OUT, 0., 'l')); drag = K(r, (ON + .05, 0.), (ON + .40, 1.), (-22.45, 1.), (-22.0, .30), (-13, .34)); CG(m_, d, drag if r > ON + .05 else 0.); fk = LT.put(wk, .06, fire, t, -.22 * K(r, (-22.3, 0.), (-21.8, 1.), (-21.4, .5), (-21., 0.)))
        LT.L.data.energy = 1.08 * fire * fk + 1.05 * strike * (.75 + .25 * math.sin(t * 190)); LT.L.data.color = (1, .55, .21) if fire > .02 else (1, .70, .36)
        C = wk + V((-.004, 0, -.116)); gr.wrap(C, (.06, 0, 1), (.86, .42, 0), (.30, -.95, 0), .026, tuple(root), 1., (0, -.4, 1)); gr.fine(True); h.hand['f'].hide_render = True; th = K(r, (S1 - .1, 0.), (S1 + .05, 1.), (S1 + .28, 0.), (S2 - .06, 0.), (S2 + .08, 1.), (S2 + .3, 0.), (ON - .07, 0.), (ON + .06, 1.), (OUT - .08, 1.), (OUT + .05, 0.)); q0 = V(gr.palm.matrix_world.translation); gr.th.put([q0 + V((.0, -.026, .040)), wk + V((.052, -.022, -.042)), wk + V((.044, -.016, -.006 - .004 * th)), wk + V((.018 - .004 * th, -.010, .014 - .009 * th))], .0205)
        lit = K(r, (BUZZ - .02, 0., 'l'), (BUZZ + .04, 1.)); puls = 1. if BUZZ < r < BUZZ + .55 or BUZZ + .8 < r < BUZZ + 1.3 else 0.; bz = math.sin(t * 170) * .0022 * puls; ph(T0['phone'] + V((bz, 0, .004 * abs(math.sin(t * 90)) * puls)), (PR[0], 0, PR[2] + bz * 3)); k_ = round(K(r, (BUZZ + .02, 0.), (BUZZ + .35, 1.)), 3); k_ != getattr(ph, 'state', None) and (repaint('lock', lock_screen(t, k_)), setattr(ph, 'state', k_)); em.default_value = 1.35 * lit; t > CH.show[0] + .15 and ph((0, 0, -9)); pl.data.energy = 2.6 * lit; dk = K(r, (-23.1, 0.), (-22.6, 1.)); ml.data.energy = 5 + 30 * dk; sk.default_value = .09 + .22 * dk
        cm = Sp(r, (-24, (.215, -1.52, 1.215, .165, .10, 1.180, 30.5)), (-23, (.210, -1.47, 1.215, .165, .10, 1.180, 30.)), (-22.45, (.200, -1.40, 1.24, .160, .08, 1.165, 29.6)), (-22.0, (.130, -1.24, 1.42, .110, .00, .985, 30.)), (-21.5, (.035, -1.05, 1.66, .016, -.055, .790, 30.)), (-20.9, (.020, -1.00, 1.67, .008, -.060, .775, 29.)), (-20.2, (.010, -.97, 1.66, .002, -.060, .775, 28.2)), (-19.55, (-.235, -.93, 1.60, -.268, -.092, .785, 25.0)), (-18.8, (-.262, -.86, 1.62, -.292, -.092, .79, 24.0)), (-18.2, (*DIVE, 22.2)), (-13, (*DIVE, 22.2)))
        jt = kick(t, [t_(ON)], .006, 11, 8) + kick(t, [t_(BUZZ)], .003, 20, 9)
        def lit_(p):   # what shines on the smoke
            o = V((.010, .015, .030)) * 1.6
            for L_, col, k in ((LT.p, V((1, .52, .20)), .020 * (fire + .6 * strike)), (tip, V((1, .30, .08)), .0035 * drag), (T0['phone'] + V((0, -.05, .1)), V((.5, .72, 1)), .028 * lit)): o = o + col * (k / ((V(p) - V(L_)).length_squared + .012))
            return tuple(min(1.2, x) for x in o)
        LA = [source(LT.p, (1, .54, .20), .013 * (fire * fk + .5 * strike), reach=1.6, core=.02), source(V((.74, 1.6, 1.95)), COOL, .16 * (.3 + .7 * dk), to=(.1, -.4, .8), ang=70, reach=4), source(T0['phone'] + V((0, -.03, .05)), (.45, .68, 1), .012 * lit, reach=1.0)]
        return dict(cam=((cm[0] + jt, cm[1], cm[2] + jt), (cm[3], cm[4], cm[5] + jt * .4), cm[6]), travel=t < 3.4, soft=t > 3.35, caps=[('CHAT', CH, t)] if t >= CH.show[0] else [], air=dict(focus=2.6, blur=2.2, top=1., sat=1.10, gain=1.16), pre=[GZ_, MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J)), lambda p: SM.paint(p, t, lit_, GZ_.z), lambda p: SK.paint(p, t, None, GZ_.z) if t < 1.3 else None], figs=dict(hero=h), held=[])
    SM.stream(at_(ON + .4), at_(-18), lambda u: (lambda md: md[0] + md[1] * .178)(mouth(u)), 70); SM.breath(at_(-22.15), mouth(at_(-22.15))[0], (-.34, -.58, -.74), 300, 1.55, .60, 1.7)
    return upd
MP = V((.008, -.115, .812)); DIVEM = over(MP)   # mom's phone, between the two envelopes
CHM = dict(timing.CHM, pic=pic_son())
def s_moms(c, cam):
    """beats -14.1 to -10.1. We come out of her phone: ALL GOOD, MOM. On the boom she coughs, blood on the cloth. The last money hangs over MEDICINE, which is empty from the first picture to the last; she carries it over and pushes it into FEES on beat -11. Then back into her phone: FEES PAID"""
    BL = home(c, 'ill'); m = Mum('mom', c, dress=TEAL_, emit=0.); bothsides(m); quiet_skin(('mom',), .5, .3); sw = Shawl(c); photo(c, x=.09, gone=False, im=pic_family()); MI = Mist(.05, far=8.); GZ_ = Grab()
    em = envelope(c, 'MEDICINE', (170, 22, 26), 0, .335); ef = envelope(c, 'FEES', (24, 40, 92), 3, .335, 3); pills(c, (-.535, -.20, .76)); nt = grp(c, lambda: [card(c, (.012 * k, .006 * k, .010 * k), .2, .1, pic_note(), rot=(0, .07 * k - .05, 0), curl=.05) for k in range(3)]); lk = dict(clock='23:41', who='Son', pic=pic_son(120), L=('ALL GOOD,', 'MOM.'), c0=(70, 34, 30), c1=(150, 84, 50)); ph = bigphone(c, picture('momph', lock_screen(0, 1., **lk).resize((580, 1149)), .75, 1.0, 0.), .165); ph(MP, PR); CM = Chat(**CHM); CH1, CH2 = Chat(pic=pic_mom(), **CHAT1), Chat(pic=pic_mom(), **CHAT2)
    b = Batch(c); tw = gloss('tissue', (.90, .90, .88), .9); rn = random.Random(5); [b.blob((.62 + rn.uniform(-.05, .05), -.02 + rn.uniform(-.05, .05), .785 + rn.uniform(-.005, .02)), (.035, .03, .024), tw, 9) for _ in range(7)]; [b.blob((.56 + rn.uniform(-.03, .03), .12 + rn.uniform(-.03, .03), .782), (.03, .028, .02), tw, 9) for _ in range(5)]; b.done()
    Lp = pool(c, (0, -.05, 2.10), (0, .02, .8), 115, (1, .74, .44), 96, .05); Lr = rim(c, (-1.0, 1.55, 2.2), (0, .3, 1.15), 260, COOL, 50); fr = light('AREA', (-1.4, -3, 2.0), (0, 0, 1.0), 46, (.55, .68, 1), 1.2, c)
    hk = cloth('hanky', (.42, .60, .74), (.9, .9, .9)); tis = Batch(c, fid()); [tis.blob((.030 * math.cos(k * 1.05) * (1 + .35 * (k % 2)), -.004 * (k % 3), .034 * math.sin(k * 1.05) - .012), (.036, .022, .032), hk, 14) for k in range(6)]; [tis.blob((x_, .0, z_), (.024, .016, .042), hk, 12) for x_, z_ in ((-.034, -.075), (.004, -.090), (.040, -.070))]; o = tis.done()
    rd_ = gloss('blood', (.42, .008, .012), .3); tb = Batch(c, 999); [tb.blob((x_, y_, z_), (w_, .010, h_), rd_, 14) for x_, y_, z_, w_, h_ in ((.016, -.019, -.012, .024, .018), (.032, -.017, -.024, .016, .014), (.004, -.015, -.060, .009, .012), (-.018, -.017, .012, .010, .009))]; o2 = tb.done()
    CO, G = (-13.32, -12.62, -10.70), 6.76   # she coughs on the boom, once more, and again when it is paid; G = her phone shows the chat
    def cough(r): return sum(math.exp(-max(0., r - k) * 2.4) * math.sin(min(1., max(0., r - k) / .10) * PI / 2) * (1.15, .9, .7)[i] * (.72 + .28 * math.cos((r - k) * 21)) for i, k in enumerate(CO) if r >= k)
    def upd(t, a):
        r = beat(t); co = cough(r); br_ = .5 + .5 * math.sin(t * 3.1); tr = .0035 * math.sin(t * 37) + .003 * math.sin(t * 53); yaw = -PI / 2 + .06
        NT = V(Sp(r, (-14.2, (-.262, -.215, 1.085)), (-13.3, (-.262, -.215, 1.08)), (-12.35, (-.262, -.215, 1.035)), (-11.95, (-.20, -.225, 1.085)), (-11.45, (.20, -.225, 1.115)), (-11.18, (.283, -.215, 1.085)), (-10.98, (.285, -.2035, .985)), (-9.9, (.285, -.2035, .985)))) + V((tr, 0, tr + .010 * co * (r < -12))); H = NT + V((.065 - .02 * K(r, (-11.9, 0.), (-11.3, 1.)), .03, .06)); go = K(r, (-12.1, 0.), (-11.3, 1.)); lean = mix(13., 12., go) + 8.5 * co + 1.2 * br_ + K(r, (-11.3, 0.), (-10.98, 4., 'i'), (-10.6, 0.)); q = add(SITF, lean=lean, nk=mix(15., 14., go) + 11 * co); q["tw"] = mix(-9., 7., go)
        J = m.pose(q, (0, .46), yaw, rz=.60, nh=(-.075, .10, 1.11), fh=tuple(H)); hd = V(J['head']); J = m.pose(q, (0, .46), yaw, rz=.60, nh=tuple(hd + V((-.035, -.165, -.105 + .006 * co))), fh=tuple(H)); sw.put(J, yaw); nt(NT, (0, -.10 + .10 * math.sin((r + 11.9) * 2.6) * (0 < r + 11.9 < 1.2), -.10)); q_ = V(J['nh']) + V((.050, -.030, .012)); o.location = q_; o2.location = q_; o2.hide_render = r < -13.05
        push = K(r, (-11.12, 0.), (-10.98, .08, 'i'), (-10.6, 0.)); em((-.270, -.24, .76), (-.12 - .02 * co, 0, .05)); ef((.285, -.22, .76), (-.10 - push, 0, -.07)); on = t >= G; ph.key = getattr(ph, 'key', None)
        if on: repaint('momph', chat_pic(CM, t).resize((580, 1149)))
        elif s_moms.last: repaint('momph', lock_screen(0, 1., **lk).resize((580, 1149)))
        s_moms.last = on; sh = kick(t, [at_(-13.32)], .026, 9, 6.5) + kick(t, [at_(-11)], .012, 11, 9)
        w = Sp(r, (-14.2, (*DIVEM, 22.2)), (-13.95, (*over(MP, 1.05), 22.4)), (-13.62, (-.02, -1.50, 2.03, .0, -.10, .92, 25.)), (-13.34, (-.05, -3.18, 1.84, .008, .0, 1.115, 28.6)), (-12.7, (-.05, -3.32, 1.82, .008, 0, 1.10, 29.4)), (-11.1, (.03, -3.20, 1.80, .012, 0, 1.09, 28.6)), (-10.82, (.035, -3.02, 1.84, .012, -.02, 1.07, 28.)), (-10.52, (.02, -1.35, 2.02, .008, -.10, .90, 25.)), (-10.28, (*over(MP, 1.04), 22.3)), (-10., (*DIVEM, 22.2))); cm = (tuple(V(w[:3]) + V((sh * .4, 0, sh))), tuple(V(w[3:6]) + V((sh * .2, 0, sh * .6))), w[6])
        LA = [source((0, -.02, 2.10), (1, .70, .40), .50, to=(0, 0, .7), ang=92, reach=3.2), source((-.98, 1.6, 1.8), COOL, .20, to=(0, -.6, .9), ang=80, reach=4)]
        return dict(cam=cm, travel=1, soft=t > CH2.show[0] + .14, caps=[('CHAT', CH1, t)] if t < CH1.show[1] else [('CHAT', CH2, t)] if t >= CH2.show[0] else [], air=dict(focus=4.4 if -13.6 < r < -10.7 else 99, blur=1.5, top=.85, sat=1.1, gain=1.12), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J, .94))], figs=dict(hero=m))
    return upd
s_moms.last = False
def pinch(g, p, d, root, side, k=1.):
    """a hand that holds a thin stick between thumb and two fingers. p = where it holds, d = towards the free end, root = wrist, side = out of the back of the hand"""
    p, d, root = V(p), V(d).normalized(), V(root); F = (p - root).normalized(); N = V(side); N = (N - F * N.dot(F)).normalized(); U = N.cross(F).normalized(); L = (p - root).length; c0 = p - F * .088; M = Matrix.Translation(c0) @ Matrix((N, F, U)).transposed().to_4x4() @ Matrix.Diagonal((.036, .058, .066, 1)); q = []
    for j in range(4):
        h = (j - 1.5) * .036; a = c0 + U * h + F * .030 + N * .012
        if j > 1: e = p + N * .014 + U * (.004 + .020 * (j - 2.5)) ; q.append([a, a + F * .026 + N * .024, a.lerp(e, .55) + N * .026, a.lerp(e, .85) + N * .012, e])   # the two fingers next to the thumb hold it
        else: q.append([a, a + F * .036 + N * .006, a + F * .050 - N * .022, a + F * .028 - N * .044, a + F * .006 - N * .040])   # the others are rolled in
    b = c0 + U * .052 - N * .006; e = p - N * .014 + U * .006; return g._set(root, c0 - F * .035, M, q, [b, b.lerp(e, .4) + U * .018 - N * .010, b.lerp(e, .75) + U * .010 - N * .010, e])
NC = .85   # how much of the cigarette is left when the message comes
def s_paid(c, cam):
    """beats -10.1 to -7.6, his table again. Out of his phone: FEES PAID. The cigarette burns down over the paper; he looks at it and stubs it out on the word DUE on beat -8. The phone goes to sleep: dark"""
    sk = den(c); h = fig(c); w = Wear(h, c); CG = cig_(c, NC); CB = cig_(c, .30, 'cb'); g = Grip('ph_', c, MATS['heroB'], r=.0195); CH = Chat(pic=pic_mom(), **CHAT2); CT = Chat(pic=pic_mom(), **CHAT2); ph = bigphone(c, picture('hisph', chat_pic(CT, 7.3).resize((580, 1149)), .7, 1.2, 0.), .165); ph(T0['phone'], PR); em = MATS['hisph'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; wl = wallet(c); wl(T0['wallet'], (0, 0, .05)); card(c, tuple(T0['due']), .250, .304, pic_due(), rot=(-PI / 2, 0, -.045), curl=.10); ashtray(c, (.50, .10, .76), 6); MI = Mist(.055, far=8.); GZ_, SM, SK = Grab(), Smoke(9), Spray(hot=True, floor=.772, wide=1.7)
    ml = rim(c, (1.25, 1.30, 2.35), (.0, .25, 1.15), 35, COOL, 46, .25); pl = light('AREA', (-.29, -.13, 1.02), (-.06, .2, 1.15), 0., (.62, .80, 1), .30, c); fl_ = light('AREA', (-.9, -2.4, 1.9), (0, 0, 1.0), .8, (.42, .55, 1), 1.4, c); b = Batch(c, 999); am, ch = gloss('ashp', (.10, .095, .09), 1.), gloss('charp', (.02, .015, .012), 1.); X = V((.012, -.022, .7665)); rn = random.Random(3); b.tube(X + V((0, 0, .0002)), X + V((0, 0, .0012)), .020, ch, 18); [b.blob(tuple(X + V((rn.gauss(0, .016), rn.gauss(0, .014), .002))), (rn.uniform(.002, .006),) * 2 + (.002,), am, 6) for _ in range(26)]; ashes = b.done()
    HIT, yaw = -8., -PI / 2 + .16; SK.burst(at_(HIT), tuple(X + V((0, -.004, .006))), (.05, -.35, .9), 90, 1.25, 11, 1.15); SK.burst(at_(HIT + .30), tuple(X + V((0, -.004, .006))), (-.3, -.35, .8), 30, .8, 12, 1.1); SK.done()
    def hold(r): return V(Sp(r, (-10.2, (.105, -.075, 1.02)), (-9.1, (.105, -.075, 1.025)), (-8.72, (.098, -.080, 1.045)), (-8.40, (.085, -.070, 1.030)), (-8.18, (.050, -.050, .950)), (-8.0, (.0195, -.030, .8155)), (-7.5, (.0195, -.030, .8135))))
    def dirn(r): u = K(r, (-8.45, 0.), (-8.08, 1.)); return V((-.72, -.46, .30)).lerp(V((-.13, .13, -1.)), u).normalized()
    def tipat(r): return hold(r) + dirn(r) * (.135 if r < HIT else .045)
    def upd(t, a):
        r = beat(t); br = math.sin(t * 2.6); see = K(r, (-9.3, 0.), (-8.75, 1.)); dw = K(r, (-8.4, 0.), (-8., 1., 'i')); hit = max(0., r - HIT); q = add(SITF, lean=10 + .8 * br + 7 * dw, nk=17 + 5 * see + .6 * br - 2 * dw); p, d = hold(r), dirn(r); tw = .5 * math.sin(hit * 9) * math.exp(-hit * 3) if hit > 0 else 0.; root = p + V((.070, .118, .085)).lerp(V((.055, .085, .135)), dw); J = h.pose(q, (0, .46), yaw, rz=.60, nh=(-.27, .43, .62), fh=tuple(root)); w.put(1, yaw, 0, t, wrap=False); clean(w, False); h.hand['f'].hide_render = True
        pinch(g, p, d, root, V((-.35, -.60, .70)).lerp(V((-.2, -.85, .35)), dw)); g.fine(True)
        glow = .45 + .55 * K(r, (-8.9, 0.), (-8.6, 1.), (-8.3, .4)); fire = K(r, (HIT, 1.), (HIT + .10, .55), (HIT + .34, .0)); L_ = .062 + .108 * NC; fr = p - d * (L_ - .135 + .008)
        if r < HIT: CG(fr, d, glow); CB((0, 0, -9), (1, 0, 0), 0., False)
        else: CG((0, 0, -9), (1, 0, 0), 0., False); e = V((math.sin(tw), 0, 0)) * .010; CB(X + V((0, 0, .004)) - (d + e) * (.062 + .108 * .30 + .008), d + e, .9 * fire)
        ashes.hide_render = r < HIT; tip = V(tipat(r)); lit = K(r, (-7.96, 1.), (-7.90, .35, 'l'), (-7.80, .35), (-7.74, 0., 'l')); em.default_value = 1.2 * lit; pl.data.energy = 2.6 * lit; ml.data.energy = 35 * K(r, (-7.95, 1.), (-7.65, .05)); fl_.data.energy = .8 * K(r, (-7.95, 1.), (-7.65, 0.)); sk.default_value = .31 * K(r, (-7.95, 1.), (-7.65, .15)); repaint('hisph', chat_pic(CT, min(t, 7.3)).resize((580, 1149)))
        sh = kick(t, [at_(HIT)], .012, 12, 8)
        cm = Sp(r, (-10.2, (*DIVE, 22.2)), (-9.36, (*over(T0['phone'], 1.02), 22.3)), (-9.06, (-.150, -.98, 1.72, -.150, -.06, .86, 29.)), (-8.76, (-.010, -1.36, 1.58, -.012, .04, 1.055, 33.)), (-8.45, (-.004, -1.34, 1.57, -.006, .03, 1.035, 32.)), (-8.02, (.012, -1.16, 1.50, .008, -.01, .925, 30.)), (-7.5, (.014, -1.12, 1.48, .010, -.012, .90, 29.)))
        def lit_(p_):
            o_ = V((.012, .018, .034)) * 1.5
            for L__, col, k in ((tip, V((1, .30, .08)), .0045 * (glow if r < HIT else 1.6 * fire)), (T0['phone'] + V((0, -.05, .1)), V((.5, .72, 1)), .055 * lit), (V((.74, 1.3, 1.95)), V((.4, .55, 1)), .11)): o_ = o_ + col * (k / ((V(p_) - V(L__)).length_squared + .012))
            return tuple(min(1.2, x) for x in o_)
        LA = [source((.74, 1.6, 1.95), COOL, .16 * K(r, (-7.95, 1.), (-7.65, .1)), to=(.1, -.4, .8), ang=70, reach=4), source(T0['phone'] + V((0, -.03, .05)), (.45, .68, 1), .016 * lit, reach=1.2), source(tip, (1, .32, .10), .003 * (glow if r < HIT else 3 * fire), reach=.8, core=.02)]
        return dict(cam=((cm[0] + sh * .4, cm[1], cm[2] + sh), (cm[3], cm[4], cm[5] + sh * .5), cm[6]), travel=1, soft=t < CH.show[1] - .14, caps=[('CHAT', CH, t)] if t < CH.show[1] else [], air=dict(focus=2.9, blur=2.0, top=1., sat=1.10, gain=1.16), pre=[GZ_, MI.grab], post=[lambda p_: MI.paint(p_, t, LA, capsules(J)), lambda p_: SM.paint(p_, t, lit_, GZ_.z), lambda p_: SK.paint(p_, t, None, GZ_.z) if t > at_(HIT) - .02 else None], figs=dict(hero=h), held=[])
    SM.stream(at_(-10.5), at_(HIT - .1), lambda u: tipat(beat(u)), 80); SM.stream(at_(HIT + .02), at_(HIT + .75), lambda u: X + V((0, 0, .02)), 130, 1.5); return upd
# ---------- the third memory is alive: the boy at the table, then the boy at the glass ----------
FLK, HP = -1.5, V((-.15, 0, 1.80))   # the light comes back and he stands there; where his fist hits the glass
H1, H2 = -.985, -.522   # pictures 349 and 356: two blows that crack the glass; on the drop he comes through it (person 2026-12-25: one single punch "feels so light")
FC, FT, FF = V((.34, -5., 1.72)), V((.34, 0, .933)), 35.8   # the camera of the film, its picture covers the whole glass
def gp(x, z, d):
    """the point that is seen at x, z on the glass, d metres before the film camera (2.876 = as big as life)"""
    f = (FT - FC).normalized(); rt = V((1, 0, 0)); up = rt.cross(f); return FC + (f + rt * (x / 2.876) + up * ((z - GZ) / 2.876)) * d
def shrunk(g, p, k):
    """makes a finished Grip smaller round the point p (a boy's fist)"""
    S_ = Matrix.Translation(V(p)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-V(p)); g.palm.matrix_world = S_ @ g.palm.matrix_world; [setattr(o, 'matrix_world', S_) for o in g.objs if o is not g.palm]
def fistat(g, p, d, root, k=1.):
    """a closed fist whose knuckles point along d, middle at p"""
    p, d = V(p), V(d).normalized(); side = V((0, 0, 1)); side = (side - d * side.dot(d)).normalized(); ax = d.cross(side); g.wrap(p - side * .004 - d * .015, ax, side, d, .014, tuple(root), 1., tuple(d)); g.fine(True); k != 1. and shrunk(g, p, k)
def s_kidfilm(c, cam):
    """the film in the glass, beats -2.42 to .1: he laughs between mom and dad; the light goes out, and when it is back he stands at the glass with his fist drawn back. Left, right on the last two half beats, then he goes back with his whole body, and on the drop he comes"""
    S_ = stick_stage.S; rs = S_['W'] // 540; S_['W'], S_['H'] = 540 * rs, 740 * rs; S_.render.resolution_x, S_.render.resolution_y = S_['W'], S_['H']
    BL = home(c, 'kid'); wd_ = bpy.context.scene.world; d = people(c, 1); m = Mum('mom', c, dress=TEAL_, emit=0.); h = Actor('hero', c, sc=.66, **{**HERO, 'emit': 0.}); bothsides(m); bothsides(h); quiet_skin(('mom', 'hero'), .5, .3); [dinner(c, (x, -.10, .76), .34, True, k + 1) for k, x in enumerate(SEAT)]; b = Batch(c); b.box((0, .44, .57), (.36, .34, .16), cloth('cushc', (.2, .3, .5), (.6, .5, .4)), r=.03); b.done(); g, g2 = Grip('kf', c, MATS['heroB'], r=.0215), Grip('kf2', c, MATS['heroB'], r=.0215)
    Lp = pool(c, (0, -.05, 2.10), (0, .1, .8), 120, (1, .78, .48), 100, .06); Lb = beam(c, (-1.05, 2.6, 2.3), (.2, -.2, .7), 700, (1, .66, .32), 40); La = light('AREA', (0, -3.4, 2.2), (0, 0, 1), 46, (1, .80, .58), 1.6, c); MI = Mist(.05, far=8.); H0 = gp(-.17, 1.93, 2.15); ky = light('AREA', tuple(H0 + V((.10, -.95, .95))), tuple(H0 + V((0, 0, -.12))), 0., (.70, .84, 1), .34, c); rm = light('SPOT', tuple(H0 + V((-.85, 1.35, .75))), tuple(H0 + V((0, 0, -.15))), 0., (1, .62, .28), .10, c, 40, .6); rm2 = light('SPOT', tuple(H0 + V((.95, 1.2, .5))), tuple(H0 + V((0, 0, -.2))), 0., (1, .62, .28), .10, c, 40, .6)
    sun = MATS['sunset'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e0 = sun.default_value; wn = [n for n in wd_.node_tree.nodes if n.type == 'BACKGROUND'][0].inputs['Strength']; w0 = wn.default_value
    def upd(t, a):
        r = beat(t); s = t - at_(-2.42); near = r >= FLK - .06; up = .5 + .5 * math.sin(s * 6); la = math.sin(s * 8) * (not near); mo = math.sin(s * 4.5) * (not near); y1, y2 = -PI / 2 + .55, -PI / 2 - .55
        d.pose(add(SITF, lean=9 + 2.2 * la, nk=8 - 6 * la), (-.52, .46), y1, rz=.60, nh=(-.62, .02, .84), fh=(-.17, .30, 1.10) if not near else (-.42, .02, .84)); m.pose(add(SITF, lean=12 + 1.5 * mo, nk=12 + 4 * mo), (.50, .46), y2, rz=.60, nh=(.13, .30, 1.12) if not near else (.40, .04, .86), fh=(.52, .04, .86))
        [setattr(o, 'hide_render', not near) for o in g.objs + g2.objs]
        if not near: J = h.pose(add(SITF, lean=4 + 3 * math.sin(s * 6), nk=-10 + 6 * math.sin(s * 6 + .6)), (0, .42), -PI / 2, rz=.72 + .018 * up, nh=(-.21, .20, 1.36 + .03 * up), fh=(.21, .20, 1.38 - .03 * up))
        else:
            w1 = K(r, (-1.56, .8), (-1.30, .8), (-1.14, 1.), (-1., 1.), (-.95, 0.)); s1 = K(r, (-1.11, 0.), (-1.004, 1., 'i'), (-.87, 1.), (-.62, 0.)); w2 = K(r, (-.98, 0.), (-.72, 1.), (-.5, 1.), (-.45, 0.)); s2 = K(r, (-.61, 0.), (-.504, 1., 'i'), (-.39, 1.), (-.18, 0.)); w3 = K(r, (-.44, 0.), (-.20, 1.)); go = K(r, (-.135, 0.), (-.004, 1., 'i')); br = math.sin(t * 3.) * .8
            q = P(lean=-1 + br * .5 - 8 * w1 * (1 - s1) - 6 * w2 * (1 - s2) - 17 * w3 * (1 - go) + 17 * max(s1, s2) + 25 * go, nk=13 + br - 14 * K(r, (FLK + .02, 0.), (FLK + .30, 1.)) + 5 * max(s1, s2, go) - 6 * w3 * (1 - go), nth=4, nkn=6, fth=-4, fkn=6, tw=-24 * w1 * (1 - s1) + 26 * s1 + 24 * w2 * (1 - s2) - 26 * s2 - 40 * w3 * (1 - go) + 34 * go)
            HD_ = H0.lerp(gp(-.19, 1.92, 1.76), max(s1, s2)).lerp(gp(-.12, 1.90, 2.50), w3 * (1 - go)).lerp(gp(-.25, 1.95, 1.28), go); NR, NW, FR, FW = gp(-.42, 1.30, 2.14), gp(-.48, 1.76, 2.44), gp(.06, 1.30, 2.12), gp(.15, 1.74, 2.42)
            hand = NR.lerp(NW, w1).lerp(gp(-.25, 1.79, 1.30), s1) if r < H2 else NR.lerp(gp(-.54, 1.82, 2.78), w3).lerp(gp(HP.x, HP.z, .70), go); oth = FR.lerp(FW, w2).lerp(gp(-.05, 1.83, 1.30), s2).lerp(gp(.20, 1.46, 2.40), w3 * .5 + go * .5 if r > -.3 else 0.); hand += V((0, 0, .10 * math.sin(PI * min(1, s1 if r < -1 else 0)))); xy, z_ = V((H0.x, H0.y)), .5
            for _ in range(3): J = h.pose(q, tuple(xy), -PI / 2, rz=z_, nh=tuple(hand), fh=tuple(oth)); e = HD_ - V(J['head']); xy += V((e.x, e.y)); z_ += e.z
            J = h.pose(q, tuple(xy), -PI / 2, rz=z_, nh=tuple(hand), fh=tuple(oth))
            for g_, a_, b_, k_ in ((g, 'nh', 'ne', max(s1, go)), (g2, 'fh', 'fe', s2)): v = (V(J[a_]) - V(J[b_])).normalized(); v = v.lerp((V(FC) - V(J[a_])).normalized(), k_); fistat(g_, J[a_], v, V(J[a_]) - v * .10, .60)
            h.hand['n'].hide_render = h.hand['f'].hide_render = True
        wm = 1. if not near else .16; Lp.data.energy, Lb.data.energy, La.data.energy, sun.default_value, wn.default_value, BL.default_value = 120 * wm, 700 * wm, 46 * (0 if near else 1), e0 * (1 if not near else .30), w0 * (1 if not near else .30), 9 * (1 if not near else .28); ky.data.energy = 11. * near; rm.data.energy = 130. * near; rm2.data.energy = 95. * near
        LA = [source((0, -.02, 2.10), (1, .74, .44), .30 * wm, to=(0, 0, .7), ang=100, reach=3.2), source((-1.0, 1.9, 2.1), (1, .60, .26), 1.1 * wm, to=(.2, -.4, .7), ang=50, reach=4)]
        blur_ = any(b - .125 < r < b - .012 for b in (H1, H2, 0)); return dict(cam=(tuple(FC), tuple(FT), FF), mb=5 if blur_ else 0, air=dict(focus=3.4 if near else 6.2, blur=3.2 if near else 1.2, top=1., sat=1.15, gain=1.06, halos=[] if near else [(V((x, -.1, .98)), .05, (1, .9, .75), .18) for x in SEAT]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA)], figs=dict(hero=h, mom=m, dad=d))
    return upd
class GlassK(Glass):
    """the foggy mirror; behind the third wipe runs the film of the boy (pics/mem/4_nn.jpg, scene_kid.py). When the light has gone out and come back the fog is gone, only the rim is still white"""
    def memory(s, k, n):
        if k < 2: return Glass.memory(s, k, n)
        import numpy as np
        from PIL import Image
        f = os.path.join(HERE, 'pics', 'mem', '4_%02d.jpg' % max(0, min(39, s.fr)))
        if f not in s.mem: s.mem.clear(); s.mem[f] = np.asarray(Image.open(f).convert('RGB').resize((s.W, s.H), Image.LANCZOS), np.float32) * 1.12
        return s.mem[f]
    def cracked(s, A, r):
        """the glass after his first and his second blow: the same pieces that fly on the drop (cells(4)), each a little out of place and with its own light, bright lines between them, crushed glass where he hits"""
        import numpy as np
        from PIL import Image, ImageDraw
        if r < H1: return A
        if not hasattr(s, 'cid'):
            im = Image.new('I', (s.W, s.H), 0); d = ImageDraw.Draw(im); Q = cells(4); [d.polygon([(s.X(HP.x + x), s.Z(HP.z - y)) for x, y in P], fill=i + 1) for i, (_, P) in enumerate(Q)]; I = s.cid = np.asarray(im).astype(np.int32); R_ = np.random.default_rng(9); n = len(Q) + 1
            s.yy, s.xi = np.mgrid[0:s.H, 0:s.W]; dx, dy = s.xi - s.X(HP.x), s.yy - s.Z(HP.z); s.cd = np.hypot(dx, dy) * GW / s.W; s.cray = R_.uniform(.60, 1.30, 23)[((np.arctan2(dy, dx) / (2 * PI) + .5) * 23).astype(int) % 23]
            m = np.array([(0., 0.)] + [(sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)) for _, P in Q]); cr = np.hypot(m[:, 0], m[:, 1]); s.cf = np.exp(-cr / .6); s.cv = m / (cr[:, None] + .05) + R_.normal(0, .7, (n, 2)); s.cg = R_.normal(0, 1, n); s.gone = (cr > .06) & (cr < .55) & (R_.random(n) < .08); s.gone[0] = False
            e = (I != np.roll(I, 1, 0)) | (I != np.roll(I, 1, 1)); g = lambda q, k: np.logical_or.reduce([np.roll(q, (a_, b_), (0, 1)) for a_ in range(k) for b_ in range(k)]); s.ce = g(e, 3); s.cs = np.roll(s.ce, (4, 4), (0, 1)) & ~s.ce; s.sp = R_.random((s.H // 3 + 1, s.W // 3 + 1)).repeat(3, 0).repeat(3, 1)[:s.H, :s.W]
        two = r >= H2; b = H2 if two else H1; reach = K(r, (H1 - .02, .10), (H1 + .05, .50, 'o'), (H2 - .001, .58), (H2, 1.0), (H2 + .06, 3., 'o')); amp = (15 if two else 8) * (1 + .9 * math.exp(-(r - b) * 7) * math.sin((r - b) * 60)); ins = s.cd < reach * s.cray; I = s.cid; ox, oy = (s.cv[:, 0] * s.cf * amp)[I] * ins, (s.cv[:, 1] * s.cf * amp)[I] * ins
        B = A[np.clip(s.yy + oy, 0, s.H - 1).astype(int), np.clip(s.xi + ox, 0, s.W - 1).astype(int)] * (1 + np.clip(s.cg * (.34 if two else .16), -.7, 1.2)[I] * ins)[..., None]
        if two: B[s.gone[I]] = (7, 10, 16)
        B[s.cs & ins] *= .45; al = ((s.ce & ins) * (.90 if two else .80) * np.clip(1.25 - s.cd / (1.5 if two else .75), .25, 1))[..., None]; B = B * (1 - al) + np.array((222, 238, 248), np.float32) * al; al = (np.clip(1.5 - s.cd / (.062 if two else .042), 0, 1) * (.55 + .45 * s.sp))[..., None]; return B * (1 - al) + np.array((226, 238, 246), np.float32) * al
    def __call__(s, r, hx, rx, lamp, glow):
        import numpy as np
        from PIL import Image, ImageDraw
        s.fr = round((12.129 + r * .50538) * 30) - 327; s.fr += s.fr == 29   # on picture 356 the fist is already there
        if r < FLK - .06: return Glass.__call__(s, r, hx, rx, lamp, glow)
        if not hasattr(s, 'rim'):
            y, x = np.mgrid[0:s.H, 0:s.W].astype(np.float32); d = np.minimum(np.minimum(x, s.W - x) / s.W, np.minimum(y, s.H - y) / s.W); s.rim = np.clip((.085 - d + .13 * (s.nz - .5)) / .10, 0, 1)[..., None] * .8
        A = s.cracked(s.memory(2, 0), r) * glow; A = A * (1 - s.rim) + (s.fog + 14) * lamp * s.rim; ba = s.ba * np.clip(.25 + s.rim, 0, 1); A = A * (1 - ba) + s.bd * ba * max(lamp, .15); im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA'); rn = random.Random(12)
        for _ in range(13):   # what is left of the water runs down
            x, y0, L, w = rn.uniform(40, s.W - 40), rn.uniform(300, 1500), rn.uniform(60, 260), rn.uniform(4, 8); e = min(1, .35 + .25 * (r - FLK) + rn.random() * .4); d.line([(x + 5 * math.sin(q * .8 + w), y0 + L * e * q / 10) for q in range(11)], fill=(120, 140, 152, int(60 * lamp)), width=int(w)); lamp > .3 and s.bead(d, x + 5 * math.sin(8 + w), y0 + L * e, w * 1.1)
        return im, 1.
MIRC = ((-1.9, (-.205, -3.12, 1.62, -.12, 0, 1.72)), (-1.5, (-.09, -3.12, 1.63, -.06, 0, 1.76)), (H1, (-.03, -3.00, 1.65, -.03, 0, 1.78)), (H1 + .12, (-.02, -3.20, 1.63, -.02, 0, 1.79)), (H2, (-.02, -3.06, 1.65, -.02, 0, 1.79)), (H2 + .12, (.0, -3.40, 1.62, -.01, 0, 1.80)), (-.12, (.0, -3.06, 1.67, -.02, 0, 1.80)), (0, (-.01, -2.90, 1.69, -.03, 0, 1.80)))   # the way to the glass: every blow throws the camera back; goes on in s_burst
class Chips:
    """splinters that jump off the glass: n little triangles from round p, thrown at us. put(seconds since the blow)"""
    def __init__(s, c, name, n, seed, p, spread=.1, v=(1., 4.), size=(.003, .010), out=2.2):
        import numpy as np
        R_ = np.random.default_rng(seed); s.n = n; s.p = np.array(p) + np.c_[R_.normal(0, spread, n), np.full(n, -.03), R_.normal(0, spread * 1.1, n)]; d = s.p - np.array(p); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-4; s.v = d * R_.uniform(.3, out, n)[:, None]; s.v[:, 1] = -R_.uniform(*v, n); s.v[:, 2] += R_.uniform(-.2, 1.4, n); q = R_.normal(0, 1, (n, 3, 3)); q -= q.mean(1, keepdims=True); s.q = q * (R_.uniform(*size, n) * (1 + 1.6 * (R_.random(n) < .10)))[:, None, None]; s.ax, s.om = R_.normal(0, 1, (n, 3)), R_.uniform(8, 34, n)
        me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * (3 * n), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)]); me.materials.append(MATS.get('gchip') or gloss('gchip', (.72, .88, .96), .08, .75)); s.o = bpy.data.objects.new(name, me); s.o.pass_index = 999; s.o.visible_shadow = False; c.objects.link(s.o)
    def put(s, T):
        import numpy as np
        s.o.hide_render = T <= 0
        if T <= 0: return
        co = np.einsum('nij,nkj->nki', turns(s.ax, s.om * T), s.q) + (s.p + s.v * ((1 - math.exp(-1.3 * T)) / 1.3) + np.array((0, 0, -4.9 * T * T)))[:, None, :]; s.o.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.o.data.update()
def washroom(c, pane=True):
    """tiled wall, frame, basin, tube light. pane=False: a real opening in the wall where the glass was"""
    b = Batch(c, 1); rn = random.Random(5); T = [gloss('tl%d' % k, mul((.085, .16, .22), q), .14) for k, q in enumerate((1, .8, 1.18, .65))]; gr = wood('grt', (.03, .05, .07), 0); x0, z0, z1 = GW / 2 + .03, GZ - GH / 2 - .03, GZ + GH / 2 + .03
    if pane: b.box((0, .10, 1.8), (4.4, .1, 4.4), gr)
    else: [b.box(q, w, gr, r=.001) for q, w in (((-x0 - 1., .10, 1.8), (2., .1, 4.4)), ((x0 + 1., .10, 1.8), (2., .1, 4.4)), ((0, .10, (z0 - .4) / 2), (2 * x0, .1, z0 + .4)), ((0, .10, (z1 + 4.) / 2), (2 * x0, .1, 4. - z1)))]
    for x in range(20):
        for z in range(18):
            px, pz = -1.9 + x * .2 + (z % 2) * .1, .1 + z * .2; k = T[min(3, int(rn.random() ** 2 * 4))]; (pane or abs(px) > GW / 2 + .055 or abs(pz - GZ) > GH / 2 + .055) and b.box((px, .04, pz), (.19, .03, .19), k, r=.01)
    b.done(); F = wood('mfr', (.16, .085, .045), 2, worn=.9); [rbox(p, q, F, c, idx=4, r=.02) for p, q in (((-GW / 2 - .04, -.03, GZ), (.09, .07, GH + .17)), ((GW / 2 + .04, -.03, GZ), (.09, .07, GH + .17)), ((0, -.03, GZ + GH / 2 + .04), (GW + .17, .07, .09)), ((0, -.03, GZ - GH / 2 - .04), (GW + .17, .07, .09)))]
    b = Batch(c); ce, st = gloss('cer', (.62, .66, .68), .1), metal('stl', (.6, .62, .65), .2, .15); b.box((0, -.24, .82), (2.6, .5, .08), ce, r=.03); b.path([(-.38, -.10, .86), (-.38, -.10, 1.0), (-.38, -.24, 1.02), (-.38, -.28, .97)], .018, st); b.turn((-.60, -.16, .86), [(0, .04), (.11, .045), (.11, .038), (.01, .036), (.01, .0005)], gloss('cupb', (.6, .3, .08), .15), 24); b.done()
    b = Batch(c, 999); b.tube((-.36, -.10, 2.96), (.36, -.10, 2.96), .026, gloss('mtube', (.8, .92, 1), .3, 5.), 12); b.done(); return MATS['mtube'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def s_wipe(c, cam):
    """beats -7.6 to 0 (scene.s_mirror with the bandage and the boy). The tube flickers on, he hangs over the basin; three wipes on the three booms: tonight's crash, himself on the floor, the three of them at dinner. At -1.6 the light goes out, on -1.5 it is back: the boy he was stands at the glass and looks at him. GET UP. In the breath he draws his fist back, on the drop he hits the glass from his side"""
    world((.07, .10, .18), .22); tube_ = washroom(c); GL = GlassK(); mp = picture('mirr', _I.new('RGB', (GL.W, GL.H), (20, 26, 34)), .5, .85, .15); mc = card(c, (0, -.012, GZ), GW, GH, mp, idx=2); mc0 = mc.location.copy(); C1, C2 = Chips(c, 'cp1', 90, 3, HP, .06, (.8, 3.4)), Chips(c, 'cp2', 260, 4, HP, .24, (1.4, 6.6), (.003, .015))
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .4, .45); g = Grip('gw', c, MATS['heroB'], r=.031); wr = Wear(h, c); MI = Mist(.09, far=6.)
    tb = light('AREA', (0, -.16, 2.93), (.1, -.9, 1.3), 16, (.62, .80, 1), .6, c); mem = light('AREA', (-.08, -.03, 1.95), (.15, -1.0, 1.55), 26, (1, .66, .32), .9, c); mem.data.shape = 'RECTANGLE'; mem.data.size, mem.data.size_y = 1.1, .45; bk = light('SPOT', (-1.7, -2.6, 2.7), (.2, -.8, 1.3), 95, COOL, .2, c, 40, .6); mem.visible_glossy = False
    COLS, POW = ((.62, .76, 1), (.60, .78, .82), (1, .66, .32), (.86, .84, .86)), (17, 9, 26, 12)
    def upd(t, a):
        r = beat(t); lamp = K(r, (-7.56, 0., 'l'), (-7.50, .8, 'l'), (-7.40, .06, 'l'), (-7.27, .12, 'l'), (-7.20, .95, 'l'), (-7.12, .30, 'l'), (-6.98, 1., 'l'), (-1.72, 1., 'l'), (-1.68, .25, 'l'), (-1.63, .8, 'l'), (-1.60, .0, 'l'), (-1.495, .0, 'l'), (-1.475, 1.15, 'l'), (-1.41, .45, 'l'), (-1.35, 1., 'l'), (H1 - .01, 1., 'l'), (H1 + .02, .15, 'l'), (H1 + .06, 1.15, 'l'), (H1 + .10, .45, 'l'), (H1 + .16, 1., 'l'), (H2 - .01, 1., 'l'), (H2 + .02, .05, 'l'), (H2 + .06, 1.25, 'l'), (H2 + .10, .10, 'l'), (H2 + .15, .85, 'l'), (H2 + .19, .25, 'l'), (H2 + .25, .72, 'l'), (0, .62, 'l')) * (1 - .10 * (math.sin(t * 57) > .93)); glow = K(r, (-1.67, 1., 'l'), (-1.60, 0., 'l'), (-1.495, 0., 'l'), (-1.475, 1., 'l')); glow *= .55 + .45 * min(1, lamp) if r > H1 else 1; f1, f2 = K(r, (H1, 0.), (H1 + .11, 1., 'o'), (H2, .45), (H2 + .1, 0.)), K(r, (H2, 0.), (H2 + .13, 1., 'o'), (-.05, .80)); gd = K(r, (H1, 0.), (H1 + .13, 1., 'o'))
        hx = Sp(r, (-8, -.50), (-6.42, -.50), (-6.30, -.485), (-6.0, -.10), (-5.76, .245), (-5.55, .295), (-4.42, .30), (-4.30, .285), (-4.0, -.10), (-3.76, -.45), (-3.55, -.50), (-2.42, -.50), (-2.30, -.485), (-2.0, -.10), (-1.76, .245), (-1.55, .295), (0, .30))
        hz = 1.90 + Sp(r, (-8, .0), (-6.4, -.02), (-6.0, .065), (-5.6, .0), (-4.4, -.02), (-4., .05), (-3.6, -.02), (-2.4, -.03), (-2., .065), (-1.6, .035), (-1., .03), (0, .03)); up = K(r, (-6.95, 0.), (-6.50, 1.), (H1, 1.), (H1 + .08, 0., 'o'))   # up: the hand leaves the basin and lands on the glass; the first blow throws it off
        rx = Sp(r, (-8, -.16), (-7.0, -.17), (-6.35, -.30), (-6.0, -.13), (-5.68, .20), (-5.4, .235), (-4.45, .25), (-4.0, .04), (-3.68, -.25), (-3.4, -.275), (-2.45, -.285), (-2., -.13), (-1.68, .20), (-1.3, .232), (-.8, .25), (0, .30)); fr = K(r, (-1.49, 0.), (-1.38, 1.), (-1.0, .7), (0, .8))
        bow = K(r, (-7.05, 1.), (-6.50, 0.)); sh_ = Sp(r, (-5.2, 0.), (-4.5, 2.), (-3.5, 9.), (-2.9, 13.), (-2.45, 6.), (-1.9, 0.), (-1.2, -5.), (0, -5.)); br_ = math.sin(t * 3.4) * (1 + bow); tw = Sp(r, (-8, 0.), (-6.4, -10.), (-6., 9.), (-5.5, 3.), (-4.45, 9.), (-4., -10.), (-3.5, -3.), (-2.45, -10.), (-2., 9.), (-1.4, 0.), (0, 0.))
        yaw = PI / 2 + .12 - .10 * (1 - K(r, (-1.9, 0.), (-1.45, 1.))) * (1 if rx < 0 else 0) + .30 * fr; W = V((hx - .02, -.075, hz + .06)); LN = V((rx - .20, -.36, .90)).lerp(V((rx - .25, -.70 - .26 * f2, 1.36 + .12 * f2)), gd); W = LN.lerp(W, up) + V((0, -.14 * math.sin(up * PI), 0))
        J = h.pose(P(lean=9 + 21 * bow + .8 * br_ + .4 * sh_ - 13 * fr - 13 * f1 - 19 * f2, nk=6 + 30 * bow + sh_ + .8 * br_ - 2 * fr - 9 * f1 - 10 * f2, nth=4 + 14 * f2, nkn=4 + 10 * f2, fth=-6 - 16 * f2, fkn=4 + 6 * f2, tw=tw), (rx, -.80 + .02 * bow - .05 * fr - .06 * f1 - .24 * f2), yaw, rz=.80 - .03 * bow, nh=tuple(W + V((.02, -.05, -.06))), fh=tuple(V((rx - .21 + .43 * (1 - K(r, (-7.0, 0.), (-6.4, 1.))), -.34, .93)).lerp(V((rx + .22, -.72 - .26 * f2, 1.30 + .14 * f2)), gd))); wr.put(1, yaw, 0, t, wrap=False); clean(wr); w = V(J['nh']); on = up > .55
        h.hand['n'].hide_render = on; [setattr(o, 'hide_render', not on) for o in g.objs]
        if on: ti = Sp(r, (-6.4, -.30), (-6., .30), (-5.5, .10), (-4.4, .25), (-4., -.35), (-3.5, -.12), (-2.4, -.30), (-2., .30), (-1.5, .10), (0, .10)); u = ss((up - .55) / .45); g.lay(V((w.x, mix(w.y + .06, -.045, u), w.z + .07)), (ti, .0, 1), (0, -1, 0), w, spread=.24 + .06 * abs(ti), curl=0.); g.fine(True)
        im, cov = GL(r, hx, rx, .05 + .95 * lamp, glow); repaint('mirr', im); k = 0 if r < -4.1 else 1 if r < -2.1 else 2 if r < FLK - .06 else 3; tube_.default_value = 5 * lamp; tb.data.energy = 16 * lamp; vis = min(1, cov * 3.2) * glow; mem.data.energy = POW[k] * vis; mem.data.color = COLS[k]; mem.location.x = -.08 if k != 1 else .12; bk.data.energy = 95 * (.35 + .65 * lamp)
        C1.put(t - at_(H1) + .012); C2.put(t - at_(H2) + .012); mc.location = mc0 + V((kick(t, [at_(H1)], .008, 16, 9) + kick(t, [at_(H2)], .014, 16, 8), 0, kick(t, [at_(H1)], .006, 13, 9) + kick(t, [at_(H2)], .011, 13, 8))); hk = kick(t, [at_(H1)], .040, 11, 8) + kick(t, [at_(H2)], .075, 11, 7); near_ = 7 if H1 + .02 < r < H1 + .17 else 10 if H2 + .02 < r < H2 + .22 else 0
        jt = kick(t, [at_(W1), at_(W2)], .010, 10, 8) + kick(t, [at_(W3)], .016, 10, 7) + kick(t, [at_(FLK + .02)], .007, 11, 8)
        cm = Sp(r, (-8, (.02, -3.80, 1.50, .0, 0, 1.60)), (-6.9, (-.04, -3.52, 1.56, -.06, 0, 1.67)), (-6.3, (-.02, -3.40, 1.60, -.05, 0, 1.70)), (-5.6, (-.22, -3.16, 1.62, -.14, 0, 1.73)), (-4.5, (-.25, -3.02, 1.64, -.16, 0, 1.75)), (-3.6, (.08, -3.14, 1.62, .02, 0, 1.73)), (-2.5, (.11, -2.99, 1.64, .035, 0, 1.75)), *MIRC)
        LA = [source((0, -.12, 2.93), (.62, .82, 1), .25 * lamp, reach=2.2), source((-.05 if k != 1 else .12, -.06, 1.95), COLS[k], .28 * vis * POW[k] / 26, to=(.0, -2, 1.7), ang=140, reach=2.2)]
        jt += hk; return dict(cam=((cm[0] + jt * .6, cm[1], cm[2] + jt), (cm[3] + jt * .3, cm[4], cm[5] + jt * .5), 40. - 3.2 * sum(math.exp(-(r - b_) * 9) for b_ in (H1, H2) if r >= b_)), roll=34 * hk, mb=near_ * (1 if stick_stage.S['W'] < 1000 else 2), caps=pop('"GET', (.355, .77), 2.5, t, at_(H1) - .002, at_(-.02)) + pop('UP."', (.655, .77), 2.5, t, at_(H2) - .002, at_(-.02)), air=dict(focus=3.6, blur=.0, top=.85, sat=1.08, gain=1.04), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J))], figs=dict(hero=h))
    return upd
def hero_pic(name, box):
    """the picture on a piece of the mirror"""
    from PIL import Image, ImageDraw
    if name in ('good', 'fees'): return Image.open(os.path.join(HERE, 'pics', dict(good='good.png', fees='fees_due.jpg')[name])).convert('RGB')
    im = Image.open(os.path.join(HERE, 'pics', 'mem', name + '.jpg')).convert('RGB'); W, H = im.size; return im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H))).resize((512, int(512 * (box[3] - box[1]) * H / ((box[2] - box[0]) * W))), Image.LANCZOS).point(lambda v: min(255, int(v * (1.5 if name[0] == '2' else 1.15) + 6)))
# ---------- the drop ----------
BY, BK, END = 6., 2.1, V((-.10, 1.0, 1.80))   # the first picture of the grind stands BY metres behind the wall; its wide surroundings are BK times as big; from END it fills the frame exactly (fov 42)
def beyond(small=False):
    """what lies behind the mirror: picture 394 (pics/f394.png) in the middle of the same street seen with a very wide lens (pics/wide394.jpg, made by scene_beyond.py). The middle is divided by what air() and finish() do to every picture, so on picture 393 it looks exactly like 394"""
    import numpy as np
    from PIL import Image, ImageFilter
    W, H = (540, 960) if small else (1080, 1920); f = np.asarray(Image.open(os.path.join(HERE, 'pics', 'f394.png')).convert('RGB').resize((W, H), Image.LANCZOS), np.float32); yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .5 * np.clip(((xx / W - .5) * 1.1) ** 2 + ((yy / H - .5) * 1.15) ** 2 - .06, 0, 1) * 1.7
    r = np.random.default_rng(1); n = sum(np.asarray(Image.fromarray((r.random((k * 2, k)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) * q for k, q in ((4, .5), (9, .3), (19, .2))) / 255 - .5; f = f / (v * (1 + n * .125))[..., None]
    q = np.clip((f - 215) * 6, 0, 255); em = np.asarray(Image.fromarray(q.astype(np.uint8)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(W / 90)).resize((W, H), Image.BILINEAR), np.float32); f = Image.fromarray(np.clip(f - .22 * em, 0, 255).astype(np.uint8))   # the glow round lamps is added again by finish()
    w = Image.open(os.path.join(HERE, 'pics', 'wide394.jpg')).convert('RGB').resize((int(W * BK) // 2 * 2, int(H * BK) // 2 * 2), Image.BICUBIC); m = Image.new('L', (W, H), 0); m.paste(255, (int(W * .03), int(H * .02), int(W * .97), int(H * .98))); m = m.filter(ImageFilter.GaussianBlur(W * .012)); w.paste(f, ((w.width - W) // 2, (w.height - H) // 2), m); return f, w
def glow_card(c, name, im, p, w, h):
    """a picture that shines by itself and takes no light: its colours stay exactly as they are"""
    m = picture(name, im, 1., 1., 0.); b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.; o = card(c, p, w, h, m, idx=2); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o, b.inputs['Emission Strength']
def clip_poly(P, x0, x1, z0, z1):
    for ax, lim, s_ in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            ia, ib = (a[ax] - lim) * s_ >= 0, (b[ax] - lim) * s_ >= 0
            if ia: Q.append(a)
            if ia != ib: k = (lim - a[ax]) / (b[ax] - a[ax]); Q.append(tuple(a[i] + (b[i] - a[i]) * k for i in (0, 1)))
        P = Q
        if len(P) < 3: return []
    return P
class Shards:
    """the mirror in pieces, one mesh: every piece has a front with its part of the picture, bright ground edges and a dark back. put(poses) gives every piece its place and turn"""
    def __init__(s, c, polys, uvs, mats, th=.0065):
        import numpy as np
        V_, F_, U_, M_, s.own, s.loc, s.mid = [], [], [], [], [], [], []
        for i, (P, uv, mt) in enumerate(zip(polys, uvs, mats)):
            n = len(P); cx, cz = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; s.mid.append((cx, 0., cz)); k = len(V_); q = 1 - min(.16, .0085 / math.sqrt(abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, P[1:] + P[:1]))) / 2))   # the edge is cut at an angle, so it is seen from the front, equally wide on all pieces
            for dy, z_ in ((0, q), (th, 1.)): V_ += [((p[0] - cx) * z_, dy, (p[1] - cz) * z_) for p in P]
            V_ += [((p[0] - cx), th * .5, (p[1] - cz)) for p in P]; s.own += [i] * (3 * n); uq = [((u - sum(a[0] for a in uv) / n) * q + sum(a[0] for a in uv) / n, (v - sum(a[1] for a in uv) / n) * q + sum(a[1] for a in uv) / n) for u, v in uv]
            F_.append([k + j for j in range(n)]); U_ += uq; M_.append(mt); F_.append([k + n + j for j in range(n)][::-1]); U_ += uv[::-1]; M_.append(len(s.MATS))
            for j in range(n):
                j2 = (j + 1) % n
                for a, b in ((k, k + 2 * n), (k + 2 * n, k + n)): F_.append([a + j, b + j, b + j2, a + j2]); U_ += [(0, 0)] * 4; M_.append(len(s.MATS) + 1)
        me = bpy.data.meshes.new('shards'); me.from_pydata(V_, [], F_); U = me.uv_layers.new(); U.data.foreach_set('uv', [x for u in U_ for x in u]); [me.materials.append(m) for m in s.MATS + [metal('gback', (.10, .12, .15), .25, .1), gloss('gedge', (.62, .86, .95), .15, .85)]]; me.polygons.foreach_set('material_index', M_); me.update(); s.o = bpy.data.objects.new('shards', me); s.o.pass_index = 999; c.objects.link(s.o); s.L = np.array(V_, np.float32); s.own = np.array(s.own)
    def put(s, T, R):
        """T = places (n x 3), R = turns (n x 3 x 3)"""
        import numpy as np
        co = np.einsum('nij,nj->ni', R[s.own], s.L) + T[s.own]; s.o.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); s.o.data.update()
def turns(ax, a):
    """rotation matrices for many axes (n x 3) and angles (n)"""
    import numpy as np
    ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); c_, s_ = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; K_ = np.zeros((len(a), 3, 3)); K_[:, 0, 1], K_[:, 0, 2], K_[:, 1, 0], K_[:, 1, 2], K_[:, 2, 0], K_[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]; return np.eye(3) * c_ + s_ * K_ + (1 - c_) * ax[:, :, None] * ax[:, None, :]
HERO5 = (   # the pieces that carry a memory: picture, what part of it (x0, y0, x1, y1), size, where on the glass it starts, where it hangs in the picture (x, y, metres before the lens), where it leaves
    ('din', (.02, .27, .66, .60), .285, (-.42, 2.18), (.245, .175, 1.22), (-.9, .75)), ('1_24', (.04, .16, .64, .88), .245, (.16, 2.10), (.80, .245, 1.30), (.95, .8)), ('2_20', (.18, .12, .98, .98), .245, (-.50, 1.45), (.215, .735, 1.26), (-1., -.6)), ('fees', (0, 0, 1, 1), .235, (.22, 1.46), (.79, .70, 1.32), (.95, -.55)), ('good', (0, 0, 1, 1), .225, (-.02, 1.22), (.47, .915, 1.45), (.1, -1.)))   # all of them are HIS memories: he never saw mom's blood, so she is not in them
def s_burst(c, cam):
    """beats 0 to 2, pictures 364 to 393. The boy comes through the glass, fist first and so close that it fills the picture; three flat pictures; our man is thrown back past the camera and the camera with him. The middle of the glass flies past us on 0, the rest with a second blow on .5, only then time slows down and his memories hang in the air. The boy shoots past us, we fly through the hole until the first picture of the grind fills the frame"""
    import numpy as np
    world((.06, .09, .16), .20); tube_ = washroom(c, False); small = stick_stage.S['W'] < 1000; f_, w_ = beyond(small); hc = 2 * (BY - END.y) * math.tan(21 * D); far1, e1 = glow_card(c, 'wide394', w_, (END.x, BY + .012, END.z), hc * BK * .5625, hc * BK); far2, e2 = glow_card(c, 'f394', f_, (END.x, BY, END.z), hc * .5625, hc)
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); kid = Actor('kid', c, sc=1.02, **{**HERO, 'emit': 0.}); bothsides(kid); quiet_skin(('hero', 'kid'), .4, .45); wr = Wear(h, c)
    tb = light('AREA', (0, -.16, 2.93), (.0, -.9, 1.5), 16, (.62, .80, 1), .6, c); tb2 = light('AREA', (-.5, .30, 2.75), (-.15, -.1, 1.7), 9, (.70, .84, 1), .4, c); warm = light('AREA', (-.15, .75, 1.9), (-.15, -1.5, 1.8), 10, (1, .72, .42), .5, c); fr = light('AREA', (-.9, -2.6, 2.3), (-.1, 0, 1.8), 5, (.60, .76, 1), .8, c); ky = light('SPOT', (-1.15, -2.9, 2.75), (-.14, -1.2, 1.78), 330, (.90, .95, 1), .10, c, 46, .6); rmk = light('SPOT', (.75, 1.9, 2.75), (-.3, -.3, 1.8), 520, (1, .74, .42), .08, c, 40, .6); [setattr(q, 'visible_glossy', False) for q in (warm, fr, ky)]
    GL = GlassK(); gi, _ = GL(-.02, .3, .3, 1., 1.); rn = random.Random(7); X0, X1, Z0, Z1 = -GW / 2, GW / 2, GZ - GH / 2, GZ + GH / 2; polys, uvs, mats, kind = [], [], [], []
    Shards.MATS = [picture('gl0', gi, .06, .92, .5)] + [picture('hm%d' % k, hero_pic(q[0], q[1]), .10, 1.0, .35) for k, q in enumerate(HERO5)]; EM = [m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for m_ in Shards.MATS]
    for r_, P in cells(4):
        P = clip_poly([(HP.x + x, HP.z - y) for x, y in P], X0, X1, Z0, Z1)
        if len(P) < 3: continue
        A = abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, P[1:] + P[:1]))) / 2
        if A < 9e-5: continue
        if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
        rim_ = min(min(p[0] - X0, X1 - p[0], p[1] - Z0, Z1 - p[1]) for p in P) < .012 and r_ > .5 and rn.random() < .40
        polys.append(P); uvs.append([((x - X0) / GW, (z - Z0) / GH) for x, z in P]); mats.append(0); kind.append(-2 if rim_ else -1)
    shp = [((-.50, .16), (-.34, .42), (.05, .50), (.47, .33), (.50, -.12), (.16, -.46), (-.33, -.40)), ((-.46, .38), (.12, .50), (.50, .20), (.42, -.33), (-.05, -.50), (-.50, -.16)), ((-.50, .30), (-.10, .49), (.44, .40), (.50, -.10), (.22, -.48), (-.40, -.42)), ((-.46, .34), (-.05, .50), (.45, .42), (.50, -.05), (.46, -.43), (-.05, -.50), (-.48, -.42)), ((-.50, .34), (.02, .46), (.49, .37), (.48, -.24), (.10, -.45), (-.46, -.37))]
    for k, q in enumerate(HERO5): asp = hero_pic(q[0], q[1]).size; h_ = q[2] * asp[1] / asp[0]; P = [(q[3][0] + x * q[2], q[3][1] + z * h_) for x, z in shp[k]][::-1]; polys.append(P); uvs.append([(x + .5, z + .5) for x, z in shp[k]][::-1]); mats.append(k + 1); kind.append(k)
    SH = Shards(c, polys, uvs, mats); SH.o.visible_shadow = False; N = len(polys); M0 = np.array(SH.mid); kind = np.array(kind); R_ = np.random.default_rng(5); d_ = M0 - np.array(HP); dist = np.linalg.norm(d_, axis=1) + 1e-4; u_ = d_ / dist[:, None]; size = np.array([math.sqrt(abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, P[1:] + P[:1]))) / 2) for P in polys])
    two = dist > .40 + .16 * R_.random(N); v0 = u_ * (1.9 + 1.7 * R_.random(N))[:, None] / (1 + .5 * dist)[:, None]; v0[:, 1] = -(11. * np.exp(-dist * 1.1) + 2.5 + 4.5 * R_.random(N)); v0 += R_.normal(0, .30, (N, 3)); ax = R_.normal(0, 1, (N, 3)); ax[:, 1] *= .5; om = R_.uniform(5, 17, N) * np.where(size > .10, .6, 1.); late = np.clip(dist * .012, 0, .02) + two * .245   # the ring round the middle flies with the second blow
    CH1, CH2 = Chips(c, 'chA', 520, 6, HP, .15, (3., 15.), (.003, .013), 3.2), Chips(c, 'chB', 420, 8, HP, .46, (3., 12.), (.003, .014), 3.0)
    nr = 230; R2 = np.random.default_rng(12); rp = np.c_[R2.uniform(-.95, .70, nr), R2.uniform(.06, 1.12, nr), R2.uniform(1.0, 2.6, nr)]; keep_ = np.hypot(rp[:, 0] + .12, rp[:, 2] - 1.78) > .13; rp = rp[keep_]; nr = len(rp); rl, rw = R2.uniform(.018, .055, nr), R2.uniform(.0011, .0021, nr); base = np.array([(0, 0, 1), (1, 0, -.35), (-.5, .87, -.35), (-.5, -.87, -.35), (0, 0, -.8)]); fc = [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)]
    rme = bpy.data.meshes.new('hang'); rme.from_pydata([(0, 0, 0)] * (5 * nr), [], [tuple(5 * i + k for k in f_) for i in range(nr) for f_ in fc]); rme.materials.append(gloss('rhang', (.74, .86, .98), .1, .55)); ro = bpy.data.objects.new('hang', rme); ro.pass_index = 999; ro.visible_shadow = False; c.objects.link(ro); rco = base[None] * np.stack([rw, rw, rl], 1)[:, None, :] + rp[:, None, :]   # the rain behind the mirror: it hangs in the air, we fly through it
    g, g2 = Grip('bf', c, MATS['heroB'], r=.0215), Grip('bf2', c, MATS['heroB'], r=.0215); fa = Limb(3, MATS['heroB'], c, fid()); sl = Limb(3, gloss('kslv', (.74, .20, .02), .55), c, fid()); ARM = g.objs + g2.objs + fa.t + fa.b + sl.t + sl.b
    def tau(r): return K(r, (0, .0, 'l'), (.05, .030, 'l'), (.50, .245, 'l'), (.72, .330, 'l'), (.84, .345, 'l'), (1.12, .375, 'l'), (1.34, .46, 'l'), (1.6, .62, 'l'), (2., .95, 'l'))
    CAMS = ((-.3, (*MIRC[-1][1], 40.)), (0, (*MIRC[-1][1], 40.)), (.05, (-.01, -2.92, 1.69, -.03, 0, 1.80, 46.)), (.24, (-.03, -3.28, 1.62, -.05, 0, 1.80, 47.)), (.46, (-.08, -3.36, 1.62, -.09, 0, 1.80, 45.)), (.62, (-.11, -3.52, 1.60, -.12, 0, 1.80, 47.)), (.84, (-.14, -3.40, 1.62, -.14, 0, 1.80, 44.)), (1.12, (-.15, -2.75, 1.68, -.145, .3, 1.80, 42.)), (1.32, (-.14, -1.60, 1.74, -.135, .9, 1.80, 42.)), (1.54, (-.12, -.42, 1.785, -.12, 1.9, 1.80, 42.)), (1.74, (-.105, .62, 1.798, -.105, 4., 1.80, 42.)), (1.90, (*END, END.x, BY, END.z, 42.)), (2.1, (*END, END.x, BY, END.z, 42.)))
    def camat(r): return Sp(r, *CAMS)
    def upd(t, a):
        r = max(0., beat(t)); T_ = tau(r); cm = camat(r); L0 = np.array(cm[:3]); fi = int(round((t - at_(0)) * 30 - .26)); flat = fi < 3 or fi == 8
        # ---- the pieces
        tt = np.maximum(0, T_ - late); P_ = M0 + v0 * ((1 - np.exp(-tt * 1.3)) / 1.3)[:, None]; P_[:, 2] -= .5 * 9.8 * tt ** 2 * .8; A_ = om * tt; rimm = kind == -2; P_[rimm] = M0[rimm]; A_ = np.where(rimm, 0., A_); Rm = turns(ax, A_); wait = two & (T_ < late) & (kind == -1); P_[wait] += (u_ * (.012 * math.exp(-r * 4)) + np.array((0, -.02, 0)))[wait]
        lk = (V(cm[3:6]) - V(cm[:3])).normalized(); rt = lk.cross(UP).normalized(); up_ = rt.cross(lk); th_ = math.tan(cm[6] * D / 2); go = K(r, (1.10, 0.), (1.62, 1., 'i')); out_ = 1 - (1 - min(1, max(0, r - .04) / .40)) ** 3
        for i in np.where(kind >= 0)[0]:
            q = HERO5[kind[i]]; sx, sy, dd = q[4]; sl_ = min(1, max(0, (r - .3) / .85)); dd = dd * (1 - .17 * sl_) * (1 - go) + .10 * go; ex = 1 + .11 * sl_; W3 = V(cm[:3]) + lk * dd + rt * ((sx - .5) * ex * 2 * th_ * .5625 * dd + q[5][0] * go * .55) + up_ * ((.5 - sy) * ex * 2 * th_ * dd + q[5][1] * go * .55); P_[i] = np.array(V((M0[i][0], M0[i][1], M0[i][2])).lerp(W3, out_)); s_ = (1, -1, 1, -1, 1)[kind[i]]; Rm[i] = np.array(Matrix.Rotation(s_ * (.38 - .62 * sl_ + 1.5 * go), 3, 'Z') @ Matrix.Rotation(-.22 * s_ + .40 * sl_ * s_ + 1.2 * go, 3, 'X') @ Matrix.Rotation(s_ * (.17 - .27 * sl_) + 2.4 * s_ * (1 - out_), 3, 'Y'))
        SH.put(P_, Rm); CH1.put(T_ + .004); CH2.put(T_ - .245)
        rq = rco.copy(); rq[..., 2] -= .55 * max(0, T_ - .1); ro.hide_render = r < .08; rme.vertices.foreach_set('co', rq.astype(np.float32).ravel()); rme.update()
        # ---- the boy: through the hole up to the hips, his fist at the lens; then he shoots past us
        aw = K(r, (.98, 0.), (1.34, 1., 'i')); AW_ = V((1.05, -3.1, -.55)) * aw; HD_ = V(Sp(r, (-.1, (-.26, .10, 2.02)), (0, (-.27, -.04, 2.03)), (.08, (-.34, -.38, 2.09)), (.20, (-.37, -.52, 2.12)), (1., (-.38, -.80, 2.08)), (2., (-.38, -.9, 2.05)))) + AW_
        F_ = V((HP.x + .06 + .05 * min(1, r * 4), Sp(r, (-.1, -.05), (0, -.50), (.05, -1.32), (.12, -1.70), (.24, -1.86), (.50, -1.90), (1., -2.02), (2.1, -2.1)), HP.z - .05 - .06 * min(1, r * 4))) + AW_; q = POSE_(lean=46 - 8 * math.exp(-r * 8), nk=-26, nth=10, nkn=30, fth=-22, fkn=46, tw=34); xy, z_ = V((-.10, .55)), 1.30
        for _ in range(4): J = kid.pose(q, tuple(xy), -PI / 2, rz=z_, nh=tuple(F_), fh=tuple(HD_ + V((.50, .30, -.30))), breath=0); e = HD_ - V(J['head']); xy += V((e.x, e.y)); z_ += e.z
        J = kid.pose(q, tuple(xy), -PI / 2, rz=z_, nh=tuple(F_), fh=tuple(HD_ + V((.50, .30, -.30))), breath=0); kid.hand['n'].hide_render = kid.hand['f'].hide_render = True; sd = V(J['neck']) + V((-.20, -.02, -.10)); el = sd.lerp(F_, .46) + V((-.05, 0, -.07)); vf = (F_ - el).normalized(); fistat(g, F_, vf.lerp(V((.02, -1, .02)), .6), F_ - vf * .1, 2.0); wr_ = F_ - vf * .17; fa.put([wr_, el.lerp(wr_, .30), el], .080); sl.put([el.lerp(wr_, .14), el, sd], .108); vg = (V(J['fh']) - V(J['fe'])).normalized(); fistat(g2, J['fh'], vg, V(J['fh']) - vg * .1, 1.)
        gone_ = aw >= 1; [setattr(o, 'hide_render', gone_) for o in ARM]; show = getattr(kid, 'show', None)
        if gone_: kid.pose(q, (0, 40.), -PI / 2, breath=0)
        # ---- our man: the blow throws him off his feet, past the camera
        fl = K(r, (0, 0.), (.05, .10, 'l'), (.40, .55, 'l'), (.62, 1., 'l')); J2 = h.pose(POSE_(lean=-23 - 50 * fl, nk=-14 - 26 * fl, nth=18 + 46 * fl, nkn=14 + 26 * fl, fth=-22 + 74 * fl, fkn=10 + 40 * fl, tw=-18 * fl), (.27 + .34 * fl, -1.12 - 2.0 * fl), PI / 2 + .36, rz=.80 + .34 * math.sin(min(1, fl * 1.2) * PI * .6), nh=(.03 + .34 * fl, -.98 - 1.3 * fl, 1.48 + .40 * fl), fh=(.50 + .40 * fl, -1.02 - 1.3 * fl, 1.44 + .46 * fl), breath=0); wr.put(1, PI / 2 + .36, 0, t, wrap=False); clean(wr)
        if fl >= 1: h.pose(POSE_(), (0, -40.), 0., breath=0); wr.put(1, 0., 0, t, wrap=False)
        fl_ = 1 + 2.4 * math.exp(-r * 9) + 1.4 * math.exp(-(r - .5) * 9) * (r > .5); tube_.default_value = 5 * fl_; tb.data.energy = 0 if flat else 15 * fl_; tb2.data.energy = 0 if flat else 9 * fl_; warm.data.energy = 0 if flat else 7 * math.exp(-r * 3) + 1.5; fr.data.energy = 0 if flat else 5; rmk.data.energy = 0 if flat else 520; ky.data.energy = 300 if flat else 330 * (.70 + .30 * min(1.6, fl_)); [setattr(e_, 'default_value', 0. if flat else .92 if k_ == 0 else .84) for k_, e_ in enumerate(EM)]; e = K(r, (0, .10), (.40, .20), (.85, .50), (1.20, 1.)); e1.default_value = e2.default_value = 0. if flat else e; far2.hide_render = False
        s1_, s2_ = math.exp(-r * 6), math.exp(-(r - .5) * 6) * (r > .5); jt = V((math.sin(t * 171) * .55, 0, math.sin(t * 143))) * (.085 * s1_ + .070 * s2_); post = []; same = K(r, (1.2, 0.), (1.88, 1.)); mb = 0 if flat else 8 if r < .50 else 9 if r < .80 else 6 if r < 1.05 else 14 if r < 1.62 else 9 if r < 1.80 else 5 if r < 1.88 else 0; mb = mb if small else mb * 2 if r < 1.05 else mb * 3 if r < 1.80 else mb   # full size: enough copies that no edge shows as a comb
        if flat: k = min(fi, 3); post.append(lambda p: animefx.manga2(p, animefx.proj(F_), (3.6, 2.45, 2.45, 3.0)[k], lit=((255, 244, 226), (250, 118, 20), (255, 244, 226), (250, 118, 20))[k], mid=(250, 118, 20), seed=21 + fi, flip=k % 2, rad=(.20, .30, .36, .0)[k]))
        elif r < .5: post.append(lambda p: burst_lines(p, animefx.proj(F_), .75 * math.exp(-(r - .2) * 4), 5, (226, 240, 255), 80, .34))
        elif r < .95: post.append(lambda p: burst_lines(p, animefx.proj(F_), .60 * math.exp(-(r - .6) * 7), 9, (226, 240, 255), 70, .40))
        return dict(cam=(tuple(V(cm[:3]) + jt), tuple(V(cm[3:6]) + jt * .6), cm[6]), roll=1.6 * math.sin(min(1, r / 1.9) * PI) * (r < 1.9) + 6.5 * s1_ * math.cos(r * 24) - 5. * s2_ * math.cos((r - .5) * 24), mb=mb, air=dict(focus=99., blur=0., top=1., sat=mix(1.08, 1., same), gain=mix(1.06, 1., same)), pre=[animefx.keepz] if flat else [], post=post, figs={})
    return upd
SHOTS = dict(o_hook=s_hook, o_moms=s_moms, o_paid=s_paid, o_wipe=s_wipe, o_burst=s_burst)
SETS = [(-24, -14.106, 'o_hook'), (-14.106, -10.083, 'o_moms'), (-10.083, -7.6, 'o_paid'), (-7.6, 0, 'o_wipe'), (0, 1.95, 'o_burst')]
FX = dict(cuts=[], hits=[], pulse=[], bursts=[])
AT = at_
class Part(Reel):
    """this part alone, on the clock of the whole reel"""
    def __init__(s, sets, shots, fx):
        s.dir = HERE; B = json.load(open(os.path.join(HERE, 'beats.json')))['beats']; z = lambda a: 0. if a <= -24 else AT(a); s.plan = dict(dur=AT(sets[-1][1]), beats='beats.json', sets=[[z(a), AT(b), n] for a, b, n in sets], fx={k: [[AT(q[0])] + list(q[1:]) if k != 'pulse' else [AT(q[0]), AT(q[1])] + list(q[2:]) for q in v] for k, v in fx.items()}, detail=0); s.B = B; s.shots = shots; s.sm = 0.; DETAIL['amount'] = 0; s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; s.dur = s.plan['dur']
        s.act = Ramps([], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, B); s.fx.dir = HERE
def beats_arg():
    """--beats=-24,-23.5 -> --times in seconds, on the picture that shows this beat"""
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (max(0, math.ceil((AT(float(v)) - .017) * 30)) / 30) for v in q[8:].split(','))]
R = Part(SETS, SHOTS, FX)
if __name__ == '__main__': beats_arg(); R.main()
