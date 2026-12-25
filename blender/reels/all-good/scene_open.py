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
from wear import Wear
UP = V((0, 0, 1))
def fig(c): h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .45, .4); return h
class Grab:
    """keeps the depth picture for what is painted later (air() eats the file)"""
    def __call__(s, p): import numpy as np; s.z = np.load(p + '.z.npy')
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
        r = np.random.default_rng(3); n = np.asarray(Image.fromarray((r.random((60, 34)) * 255).astype(np.uint8)).resize((w, h * 2), Image.BICUBIC), np.float32) / 255; j = int(t * 90 * h / 640) % h; D_ *= (.55 + .9 * n[j:j + h])[..., None]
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
        b = Batch(c); b.box((0, -.024, .010), (.006, .126, .010), dk, r=.001); b.done()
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
        d = V(d).normalized(); q = V((1, 0, 0)).rotation_difference(d); g(p, tuple(q.to_euler())); tip = V(p) + d * (LE + .008); o.matrix_world = Matrix.Translation(tip) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((.008, .0105, .0105, 1)); o.hide_render = glow <= .02 or not show; e.default_value = 1.2 + 11 * glow; L.location = tip + V((0, -.02, .005)); L.data.energy = .16 * glow * show; show or g((0, 0, -9)); put.tip = tip; return tip
    return put
T0 = {k: V(p) for k, p in dict(wallet=(.012, -.222, .76), due=(.0, .040, .765), phone=(-.300, -.090, .808)).items()}   # one above the other, so one tall picture holds both
CHAT1 = dict(clock='23:41', batt=.14, show=(2.93, 5.11), rise=False, H=1740, at=(540, 960), tilt=-.4, blood=4.66, old=[('them', 'ARE YOU OK?', '23:40')], cam=[(3.10, 1.03, 'card'), (3.36, 1.9, 'bar'), (3.90, 1.95, 'bar'), (4.22, 1.35, 'write'), (4.80, 1.5, 'last'), (5.04, .965, 'card')], ev=[('type', 3.24, 3.38, 'NO'), ('del', 3.92, 4.04), ('type', 4.14, 4.55, 'ALL GOOD, MOM.'), ('send', 4.66, '23:41'), ('ticks', 4.76, 1), ('ticks', 4.86, 2), ('ticks', 5.03, 3)])   # sfx.py uses it too
PR = (-1.32, 0, -.10)   # how a phone lies on a table
def over(p, k=1.): n = Euler(PR).to_matrix() @ V((0, -1, 0)); q = V(p) + n * .0112; return (*(q + n * .887 * k), *q)   # the camera straight above a phone, where it is exactly as big as the chat card that opens there (fov 22.2)
DIVE = over(T0['phone'])
def chat_pic(CH, t, T=.66):
    """what a Chat shows at the time t, as a picture for a phone that lies in the scene"""
    if CH.T != T: CH.T = T; CH.C = {}; [m.pop('L', None) for m in CH.items]
    return CH.screen(t)[0].convert('RGB')
def s_hook(c, cam):
    sk = den(c); h = fig(c); w = Wear(h, c); LT = Lighter(c); CG = cig_(c); gr = Grip('lh', c, MATS['heroB'], r=.0195); ph = bigphone(c, picture('lock', lock_screen(0), .25, 1.6, .5), .165); em = MATS['lock'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; wl = wallet(c); wl(T0['wallet'], (0, 0, .05)); card(c, tuple(T0['due']), .250, .304, pic_due(), rot=(-PI / 2, 0, -.045), curl=.10); CH = Chat(pic=pic_mom(), **CHAT1); MI = Mist(.055, far=8.); GZ_, SM, SK = Grab(), Smoke(4), Spray(hot=True, floor=.77, wide=1.7)
    b = Batch(c); co = metal('coin', (.62, .42, .13), .25, .2); [b.tube((x, y, .7855), (x, y, .790), .0135, co, 18) for x, y in ((-.095, -.268), (-.052, -.262))]; b.done(); ashtray(c, (.50, .10, .76), 6)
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
        lit = K(r, (BUZZ - .02, 0., 'l'), (BUZZ + .04, 1.)); puls = 1. if BUZZ < r < BUZZ + .55 or BUZZ + .8 < r < BUZZ + 1.3 else 0.; bz = math.sin(t * 170) * .0022 * puls; ph(T0['phone'] + V((bz, 0, .004 * abs(math.sin(t * 90)) * puls)), (PR[0], 0, PR[2] + bz * 3)); repaint('lock', lock_screen(t, K(r, (BUZZ + .02, 0.), (BUZZ + .35, 1.)))) if BUZZ - .3 < r < BUZZ + .7 or os.environ.get('STILL') else None; em.default_value = 1.35 * lit; t > CH.show[0] + .15 and ph((0, 0, -9)); pl.data.energy = 2.6 * lit; dk = K(r, (-23.1, 0.), (-22.6, 1.)); ml.data.energy = 5 + 30 * dk; sk.default_value = .09 + .22 * dk
        cm = Sp(r, (-24, (.215, -1.52, 1.215, .165, .10, 1.180, 30.5)), (-23, (.210, -1.47, 1.215, .165, .10, 1.180, 30.)), (-22.45, (.200, -1.40, 1.24, .160, .08, 1.165, 29.6)), (-22.0, (.130, -1.24, 1.42, .110, .00, .985, 30.)), (-21.5, (.035, -1.05, 1.66, .016, -.055, .790, 30.)), (-20.9, (.020, -1.00, 1.67, .008, -.060, .775, 29.)), (-20.2, (.010, -.97, 1.66, .002, -.060, .775, 28.2)), (-19.55, (-.235, -.93, 1.60, -.268, -.092, .785, 25.0)), (-18.8, (-.262, -.86, 1.62, -.292, -.092, .79, 24.0)), (-18.2, (*DIVE, 22.2)), (-13, (*DIVE, 22.2)))
        jt = kick(t, [t_(ON)], .006, 11, 8) + kick(t, [t_(BUZZ)], .003, 20, 9)
        def lit_(p):   # what shines on the smoke
            o = V((.010, .015, .030)) * 1.6
            for L_, col, k in ((LT.p, V((1, .52, .20)), .020 * (fire + .6 * strike)), (tip, V((1, .30, .08)), .0035 * drag), (T0['phone'] + V((0, -.05, .1)), V((.5, .72, 1)), .028 * lit)): o = o + col * (k / ((V(p) - V(L_)).length_squared + .012))
            return tuple(min(1.2, x) for x in o)
        LA = [source(LT.p, (1, .54, .20), .013 * (fire * fk + .5 * strike), reach=1.6, core=.02), source(V((.74, 1.6, 1.95)), COOL, .16 * (.3 + .7 * dk), to=(.1, -.4, .8), ang=70, reach=4), source(T0['phone'] + V((0, -.03, .05)), (.45, .68, 1), .012 * lit, reach=1.0)]
        return dict(cam=((cm[0] + jt, cm[1], cm[2] + jt), (cm[3], cm[4], cm[5] + jt * .4), cm[6]), travel=t < 3.4, soft=t > 3.35, caps=[('CHAT', CH, t)] if t >= CH.show[0] else [], air=dict(focus=2.6, blur=2.2, top=1., sat=1.10, gain=1.16), pre=[GZ_, MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J)), lambda p: SM.paint(p, t, lit_, GZ_.z), lambda p: SK.paint(p, t, None, GZ_.z) if t < 1.3 else None], figs=dict(hero=h), held=[])
    SM.stream(at_(ON + .4), at_(-18), lambda u: (lambda md: md[0] + md[1] * .178)(mouth(u)), 70); SM.breath(at_(-22.0), mouth(at_(-22.0))[0], (-.15, -.62, -.75), 170, .95, .55)
    return upd
MP = V((.008, -.115, .812)); DIVEM = over(MP)   # mom's phone, between the two envelopes
CHM = dict(name='Son', pic=pic_son(), clock='23:58', batt=.52, rise=False, H=1740, old=[('me', 'ARE YOU OK?', '23:40', 3), ('them', 'ALL GOOD, MOM.', '23:41')], ev=[('type', 6.30, 6.58, 'FEES PAID \u2764'), ('send', 6.72, '23:58'), ('ticks', 6.82, 1), ('ticks', 6.90, 2)])
CHAT2 = dict(clock='23:58', batt=.09, show=(6.86, 7.50), rise=False, H=1740, at=(540, 960), tilt=-.4, old=[('them', 'ARE YOU OK?', '23:40'), ('me', 'ALL GOOD, MOM.', '23:41', 3)], ev=[('in', 6.90, 'FEES PAID \u2764', '23:58')], cam=[(6.89, 1.01, 'card'), (7.07, 1.86, 'last'), (7.27, 1.92, 'last'), (7.42, .965, 'card')])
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
        ashes.hide_render = r < HIT; tip = V(tipat(r)); lit = K(r, (-7.96, 1.), (-7.90, .35, 'l'), (-7.80, .35), (-7.74, 0., 'l')); em.default_value = 1.2 * lit; pl.data.energy = 3.4 * lit; ml.data.energy = 35 * K(r, (-7.95, 1.), (-7.65, .05)); fl_.data.energy = .8 * K(r, (-7.95, 1.), (-7.65, 0.)); sk.default_value = .31 * K(r, (-7.95, 1.), (-7.65, .15)); repaint('hisph', chat_pic(CT, min(t, 7.3)).resize((580, 1149)))
        sh = kick(t, [at_(HIT)], .012, 12, 8)
        cm = Sp(r, (-10.2, (*DIVE, 22.2)), (-9.48, (*over(T0['phone'], 1.02), 22.3)), (-9.16, (-.150, -.98, 1.72, -.150, -.06, .86, 29.)), (-8.82, (-.010, -1.36, 1.58, -.012, .04, 1.055, 33.)), (-8.45, (-.004, -1.34, 1.57, -.006, .03, 1.035, 32.)), (-8.02, (.012, -1.16, 1.50, .008, -.01, .925, 30.)), (-7.5, (.014, -1.12, 1.48, .010, -.012, .90, 29.)))
        def lit_(p_):
            o_ = V((.012, .018, .034)) * 1.5
            for L__, col, k in ((tip, V((1, .30, .08)), .0045 * (glow if r < HIT else 1.6 * fire)), (T0['phone'] + V((0, -.05, .1)), V((.5, .72, 1)), .030 * lit), (V((.74, 1.3, 1.95)), V((.4, .55, 1)), .06)): o_ = o_ + col * (k / ((V(p_) - V(L__)).length_squared + .012))
            return tuple(min(1.2, x) for x in o_)
        LA = [source((.74, 1.6, 1.95), COOL, .16 * K(r, (-7.95, 1.), (-7.65, .1)), to=(.1, -.4, .8), ang=70, reach=4), source(T0['phone'] + V((0, -.03, .05)), (.45, .68, 1), .016 * lit, reach=1.2), source(tip, (1, .32, .10), .003 * (glow if r < HIT else 3 * fire), reach=.8, core=.02)]
        return dict(cam=((cm[0] + sh * .4, cm[1], cm[2] + sh), (cm[3], cm[4], cm[5] + sh * .5), cm[6]), travel=1, soft=t < CH.show[1] - .14, caps=[('CHAT', CH, t)] if t < CH.show[1] else [], air=dict(focus=2.9, blur=2.0, top=1., sat=1.10, gain=1.16), pre=[GZ_, MI.grab], post=[lambda p_: MI.paint(p_, t, LA, capsules(J)), lambda p_: SM.paint(p_, t, lit_, GZ_.z), lambda p_: SK.paint(p_, t, None, GZ_.z) if t > at_(HIT) - .02 else None], figs=dict(hero=h), held=[])
    SM.stream(at_(-10.5), at_(HIT - .1), lambda u: tipat(beat(u)), 80); SM.stream(at_(HIT + .02), at_(HIT + .75), lambda u: X + V((0, 0, .02)), 130, 1.5); return upd
SHOTS = dict(o_hook=s_hook, o_moms=s_moms, o_paid=s_paid)
SETS = [(-24, -14.106, 'o_hook'), (-14.106, -10.083, 'o_moms'), (-10.083, -7.6, 'o_paid')]
FX = dict(cuts=[], hits=[], pulse=[], bursts=[])
AT = at_
class Part(Reel):
    """this part alone, on the clock of the whole reel"""
    def __init__(s, sets, shots, fx):
        s.dir = HERE; B = json.load(open(os.path.join(HERE, 'beats.json')))['beats']; z = lambda a: 0. if a <= -24 else AT(a); s.plan = dict(dur=AT(sets[-1][1]), beats='beats.json', sets=[[z(a), AT(b), n] for a, b, n in sets], fx={k: [[AT(q[0])] + list(q[1:]) if k != 'pulse' else [AT(q[0]), AT(q[1])] + list(q[2:]) for q in v] for k, v in fx.items()}, detail=0); s.B = B; s.shots = shots; s.sm = 0.; DETAIL['amount'] = 0; s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; s.dur = s.plan['dur']
        s.act = Ramps([], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, B); s.fx.dir = HERE
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (max(0, math.ceil((AT(float(v)) - .017) * 30)) / 30) for v in q[8:].split(','))]
R = Part(SETS, SHOTS, FX)
if __name__ == '__main__': R.main()
