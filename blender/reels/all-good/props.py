"""Things that only this reel has: the two envelopes, his white delivery scooter, the pizza on the road, mom's call, the shawl, the dinner plates.
Everything is built from rich.py surfaces, so it sits in the same light as the rest."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get('KIT') or os.path.join(HERE, '../../tools')
sys.path[:0] = [p for p in (os.path.join(HERE, '../dad-calling-end'), KIT) if p not in sys.path]
from reelkit import *
from rich import *
import rich
PI = math.pi
TEAL_, SHAWL, WHITE_ = (.10, .34, .42), (.42, .035, .06), (.93, .92, .90)
DADK = dict(sc=1.06, tee=(.17, .21, .10), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=0.)
def grp(c, fn, pivot=(0, 0, 0)): return group(c, fn, pivot)
def bothsides(f):
    """far arm and leg as light as the near ones: needed whenever a figure is seen from the front or from behind"""
    for a, b in (('F', 'B'), ('shoef', 'shoen'), ('solef', 'solen'), ('slvf', 'slvn'), ('shf', 'shn')):
        if f.name + a in MATS and f.name + b in MATS:
            q, w = (MATS[f.name + k].node_tree.nodes['Principled BSDF'].inputs for k in (a, b)); q['Base Color'].default_value = w['Base Color'].default_value[:]; q['Emission Color'].default_value = w['Base Color'].default_value[:]
# ---------- drawn pictures ----------
def pic_mom(size=400, warm=True):
    """mom's portrait: bun, teal dress, red shawl. The same picture is his contact photo and the photo in the frame at the end"""
    from PIL import Image, ImageDraw
    s = 2; W = size * s; im = Image.new('RGB', (W, W), (232, 186, 120) if warm else (150, 150, 146)); d = ImageDraw.Draw(im); k = W / 400; K_ = (22, 18, 24); E = lambda x0, y0, x1, y1, **q: d.ellipse((x0 * k, y0 * k, x1 * k, y1 * k), **q)
    for i in range(24): d.ellipse(((200 - 260 + i * 6) * k, (150 - 260 + i * 6) * k, (200 + 260 - i * 6) * k, (150 + 260 - i * 6) * k), fill=tuple(int(a + (b - a) * i / 24) for a, b in zip((214, 158, 92), (250, 214, 150))))
    d.rounded_rectangle((104 * k, 288 * k, 296 * k, 470 * k), 70 * k, fill=(32, 104, 118), outline=K_, width=int(9 * k)); d.polygon([(84 * k, 400 * k), (112 * k, 296 * k), (170 * k, 270 * k), (206 * k, 400 * k)], fill=(168, 36, 58), outline=K_); d.polygon([(316 * k, 400 * k), (288 * k, 296 * k), (230 * k, 270 * k), (206 * k, 400 * k)], fill=(148, 28, 50), outline=K_)
    E(158, 34, 242, 112, fill=(118, 116, 126), outline=K_, width=int(8 * k)); E(106, 76, 294, 270, fill=(118, 116, 126), outline=K_, width=int(9 * k)); E(118, 104, 282, 268, fill=(247, 243, 235), outline=K_, width=int(7 * k))
    return im.resize((size, size), Image.LANCZOS)
def repaint(name, im):
    """new picture on a material made by rich.picture(), for screens and glass that change every frame"""
    import numpy as np
    im = im.convert('RGBA').transpose(1); I = bpy.data.images[name]; I.pixels.foreach_set((np.asarray(im, np.float32) / 255).ravel()); I.update()
_CALL = {}
def call_screen(t=0., gone=0.):
    """mom's incoming call: rings run out from her picture, the buttons breathe. gone 0..1 = he presses the red one"""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 480, 960; F = lambda z: _CALL.setdefault(z, None) or _CALL.__setitem__(z, ImageFont.truetype(os.path.join(KIT, 'fonts', 'Inter560.ttf'), z)) or _CALL[z]
    if 'bg' not in _CALL:
        im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
        for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(20 + 24 * k), int(58 - 8 * k), int(78 - 20 * k)))
        _CALL['bg'] = im; _CALL['mom'] = pic_mom(); m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((4, 4, 396, 396), fill=255); _CALL['m'] = m
    im = _CALL['bg'].copy(); d = ImageDraw.Draw(im, 'RGBA'); d.text((W / 2 - 40, 108), 'Mom', font=F(128), fill=(255, 255, 255), anchor='mm'); hx, hy, s = 402, 112, 2.6 * (1 + .10 * max(0, math.sin(t * 6.2)) * (1 - gone))
    d.polygon([(hx + 16 * math.sin(k / 20 * PI) ** 3 * s, hy - (13 * math.cos(k / 20 * PI) - 5 * math.cos(k / 10 * PI) - 2 * math.cos(k * .15 * PI) - math.cos(k * .2 * PI)) * s) for k in range(40)], fill=(255, 62, 84))
    d.text((W / 2, 212), 'declined' if gone > .4 else 'calling...', font=F(56), fill=(255, 130, 126) if gone > .4 else (196, 216, 226), anchor='mm')
    if gone < .4:
        for o in (0., .5): u = (t * 1.0 + o) % 1; r = 198 + 60 * u; d.ellipse((240 - r, 486 - r, 240 + r, 486 + r), outline=(200, 226, 240, int(150 * (1 - u))), width=7)
    im.paste(_CALL['mom'], (40, 286), _CALL['m']); d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((42, 288, 438, 684), outline=(240, 244, 250), width=9); br = 3 * math.sin(t * 9)
    for x, col, a in ((122, (226, 52, 50), 0), (358, (46, 190, 92), 1)):
        r = 74 + br * (1 - gone) + (16 * math.sin(min(1, gone * 1.4) * PI) if not a else -24 * gone); d.ellipse((x - r, 840 - r, x + r, 840 + r), fill=col if not (a and gone > .5) else (40, 90, 70))
        d.arc((x - 38, 816, x + 38, 890), 200, 340, fill=(255, 255, 255), width=17) if not a else d.arc((x - 40, 786, x + 36, 862), 60, 200, fill=(255, 255, 255), width=17)
    if gone > .4: im = Image.blend(im, Image.new('RGB', (W, H), (4, 8, 12)), min(1, (gone - .4) / .6) * .55)
    return im
def way_screen():
    """what the phone shows while he rides: the way to the customer"""
    from PIL import Image, ImageDraw
    W, H = 480, 960; im = Image.new('RGB', (W, H), (30, 38, 52)); d = ImageDraw.Draw(im)
    for a, b in (((0, 250), (480, 170)), ((0, 560), (480, 470)), ((0, 830), (480, 760)), ((110, 0), (150, 960)), ((330, 0), (380, 960))): d.line((*a, *b), fill=(66, 80, 102), width=30)
    for x, y, w, h in ((180, 250, 130, 200), (20, 300, 80, 210), (400, 230, 80, 200), (180, 560, 150, 190), (20, 620, 90, 160), (190, 40, 120, 130)): d.rectangle((x, y, x + w, y + h), fill=(42, 52, 70))
    d.line([(146, 900), (132, 535), (346, 494), (330, 200)], fill=(70, 160, 255), width=26, joint='curve'); d.ellipse((288, 96, 376, 184), fill=(240, 70, 62)); d.polygon([(298, 160), (366, 160), (332, 226)], fill=(240, 70, 62)); d.ellipse((316, 124, 348, 156), fill=(255, 255, 255)); d.ellipse((106, 860, 186, 940), fill=(255, 255, 255)); d.polygon([(146, 868), (174, 926), (146, 912), (118, 926)], fill=(70, 160, 255))
    return im
def pic_call(): return picture('call', call_screen(), .3, 1.5, .5)
def bigphone(c, m, w=.165, holder=False):
    """phone with its screen towards the viewer (-y), origin in the middle"""
    def fn(): rbox((0, 0, 0), (w, .02, w * 2), gloss('phA', (.02, .022, .03), .12), c, r=.018); card(c, (0, -.0112, 0), w * .9, w * 1.82, m)
    def clamp():   # the holder broke off the handlebar with it: two jaws and a foot, that is why the phone can stand
        fn(); k = gloss('hold', (.03, .03, .035), .4); [rbox((q * (w / 2 + .006), .004, -.02), (.016, .044, .10), k, c, r=.006) for q in (-1, 1)]; rbox((0, .03, -.02), (w + .03, .016, .06), k, c, r=.006); rbox((0, .055, -w * .72), (.05, .09, .03), k, c, r=.008)
    return grp(c, clamp if holder else fn)
def pic_env(word, col, name):
    """old brown envelope, one word written on it by hand with a thick marker"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rn = random.Random(len(word)); W, H = 900, 520; im = Image.new('RGB', (W, H), (236, 228, 208)); d = ImageDraw.Draw(im)
    for _ in range(500): x, y = rn.randrange(W), rn.randrange(H); v = rn.randint(-7, 7); d.line((x, y, x + rn.randint(4, 26), y + rn.randint(-2, 2)), fill=(236 + v, 228 + v, 208 + v))
    for x, y, r in ((120, 430, 60), (800, 90, 44)): d.ellipse((x - r, y - r, x + r, y + r), outline=(216, 200, 168), width=5)
    d.polygon([(10, 10), (W - 10, 10), (W / 2 + 40, 176), (W / 2 - 40, 176)], fill=(247, 241, 226)); d.line([(10, 10), (W / 2 - 40, 176), (W / 2 + 40, 176), (W - 10, 10)], fill=(150, 134, 100), width=9, joint='curve'); im = im.filter(ImageFilter.GaussianBlur(1.4)); d = ImageDraw.Draw(im); d.line((0, 10, W, 10), fill=(196, 182, 150), width=6); d.line((8, 0, 8, H), fill=(206, 194, 166), width=5); d.line((W - 8, 0, W - 8, H), fill=(206, 194, 166), width=5); d.line((0, H - 8, W, H - 8), fill=(180, 164, 132), width=8)
    f = ImageFont.truetype(FONT, 210); s = min(210, int(210 * (W - 110) / f.getlength(word))); f = ImageFont.truetype(FONT, s); t = Image.new('L', (W, H), 0); ImageDraw.Draw(t).text((W / 2, H / 2 + 88), word, font=f, fill=235, anchor='mm'); t = t.rotate(1.6 if len(word) > 5 else -1.4, Image.BICUBIC); im.paste(Image.new('RGB', (W, H), col), (0, 0), t)
    return picture(name, im, .85, .02)
def pic_note(name='note'):
    """a banknote of no real country"""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (420, 190), (120, 168, 112)); d = ImageDraw.Draw(im); d.rectangle((12, 12, 408, 178), outline=(52, 96, 58), width=7); d.ellipse((150, 32, 270, 158), fill=(182, 208, 160), outline=(52, 96, 58), width=6); [d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(52, 96, 58)) for x in (52, 368) for y in (52, 138)]; d.line((92, 95, 132, 95), fill=(52, 96, 58), width=9); d.line((288, 95, 328, 95), fill=(52, 96, 58), width=9); return picture(name, im, .8, .02)
# ---------- envelopes ----------
def envelope(c, word, col, notes=0, w=.36, seed=1):
    """stands on the table, front to the viewer, open at the top. notes = how many banknotes look out of it, 0 = flat and empty. origin = middle of the foot"""
    h = w * .58; m = pic_env(word, col, 'env' + word); bk = paint('envb', (.74, .68, .55), age=.05, world=False); rn = random.Random(seed); t = .040 if notes else .010
    def fn():
        i = nid(); f = card(c, (0, -t / 2, h / 2), w, h, m, idx=i); b = Batch(c, i); b.box((0, t / 2, h / 2), (w, .004, h), bk, r=.001); [b.box((s * (w / 2 - .002), 0, h / 2), (.004, t, h), bk, r=.001) for s in (-1, 1)]; b.done()
        for k in range(notes): card(c, (rn.uniform(-.07, .07), -t / 2 + .006 + t * .8 * (k + .5) / notes, h + rn.uniform(-.005, .045)), .2, .10, pic_note(), rot=(0, rn.uniform(-.16, .16), 0), curl=.05)
    return grp(c, fn)
def pills(c, p):
    """empty blister strip and an empty brown bottle lying on its side"""
    b = Batch(c); fo, em, br, lb = metal('foil', (.62, .64, .68), .3, 0), gloss('hole', (.16, .17, .2), .5), glass('pilb', (.55, .22, .04), .08, .05, .6), gloss('pilw', (.86, .85, .8), .5); x, y, z = p; b.box((x, y, z + .004), (.15, .062, .005), fo, r=.001)
    [b.blob((x - .058 + i * .029, y + s * .015, z + .007), (.010, .010, .004), em, 10) for i in range(5) for s in (-1, 1)]; q = (x - .055, y + .12, z + .032); b.tube(q, (q[0] + .085, q[1] + .02, q[2]), .031, br, 18); b.tube((q[0] + .015, q[1] + .003, q[2]), (q[0] + .065, q[1] + .016, q[2]), .0318, lb, 18); b.tube((q[0] + .085, q[1] + .02, q[2]), (q[0] + .105, q[1] + .024, q[2]), .024, br, 16); b.done()
# ---------- dinner ----------
def dinner(c, p, w=.34, full=True, seed=1):
    """plate of rice, stew with chunks, greens and a drumstick. Reads as home food from far away"""
    p = V(p); plate2(c, p, w)
    if not full: return
    s = w / .34; rn = random.Random(seed); q = lambda x, y, z: p + V((x, y, z)) * s; ri, st, ca, gr, sk, bn = gloss('rice', (.90, .85, .72), .5, .03, .2, bumps=.9), gloss('stew', (.52, .17, .035), .12, .02, bumps=.35), gloss('carrot', (.92, .36, .05), .25, .03), gloss('pea', (.20, .46, .07), .3, .02), gloss('drum', (.62, .25, .05), .16, .03, bumps=.4), gloss('bonem', (.93, .86, .72), .3)
    b = Batch(c); b.blob(q(-.055, .02, .03), (.074 * s, .062 * s, .05 * s), ri, 26); [b.blob(q(-.055 + .07 * math.cos(a) * r, .02 + .058 * math.sin(a) * r, .034 + .047 * math.sqrt(max(0, 1 - r * r))), (.0085 * s, .0045 * s, .0045 * s), ri, 6) for a, r in [(rn.uniform(0, 6.28), rn.uniform(.1, 1) ** .5) for _ in range(90)]]; b.done()
    b = Batch(c); b.blob(q(.055, .025, .022), (.07 * s, .06 * s, .022 * s), st, 24); [b.blob(q(.055 + rn.uniform(-.045, .045), .025 + rn.uniform(-.035, .035), .042), (.016 * s, .013 * s, .012 * s), rn.choice((ca, st, st)), 10) for _ in range(11)]; [b.blob(q(.0 + rn.uniform(-.05, .05), -.07 + rn.uniform(-.018, .018), .028 + rn.uniform(0, .01)), .0095 * s, gr, 8) for _ in range(26)]; b.done()
    b = Batch(c); a = q(.028, -.012, .075); e = a + V((.075, -.045, .03)) * s; b.blob(a, (.044 * s, .034 * s, .032 * s), sk, 18); b.tube(a, e, .026 * s, sk, 14, .012 * s); b.tube(a + (e - a) * .9, a + (e - a) * 1.4, .008 * s, bn, 8); [b.blob(a + (e - a) * 1.42 + V((0, 0, k * .008 * s)), .0115 * s, bn, 10) for k in (-1, 1)]; b.done()
def chairf(c, x, y, h=1.16, col=(.28, .15, .08), w=.44):
    """chair seen from the front, high back, nobody on it hides its shape"""
    m = wood('chr%s' % str(col), col, 2, rough=.4, worn=1.0); b = Batch(c); b.box((x, y, .475), (w, .42, .035), m, r=.014); [b.tube((x + sx * w * .45, y + sy * .17, 0), (x + sx * w * .4, y + sy * .16, .46), .018, m, 10, .024) for sx in (-1, 1) for sy in (-1, 1)]
    [b.tube((x + s * w * .42, y + .19, .47), (x + s * w * .44, y + .24, h), .024, m, 12, .018) for s in (-1, 1)]; [b.box((x, y + .195 + .05 * (z - .47) / (h - .47), z), (w * .86, .022, .07), m, r=.012) for z in (.70, .88)]; b.box((x, y + .24, h - .05), (w * .98, .03, .13), m, r=.022); [b.blob((x + s * w * .44, y + .243, h + .015), .026, m, 12) for s in (-1, 1)]; b.done()
def shawl_on_chair(c, x, y, h=1.16, w=.40):
    """mom's red shawl over the back of her chair, one end hanging lower, with a fringe"""
    m = cloth('shawl', SHAWL, mul(SHAWL, .55)); i = nid(); N, M = 44, 30; vs = []; b = Batch(c, i)
    for j in range(M + 1):
        v = j / M; s = v * .82 - .30   # way along the cloth, 0 = top of the chair back
        for k in range(N + 1):
            u = k / N - .5; low = .05 * math.sin(u * 5 + .7); fold = .014 * math.sin(u * 21 + 1.2 * math.sin(v * 3)) * min(1, abs(s) * 6 + .25); z = h + .035 - max(0, abs(s) - .025) * (1 + low * 2) - .012 * abs(u) ; yy = y + .24 + (.045 if s < -.025 else -.045 if s > .025 else -.045 * s / .025) - (.012 * s if s > 0 else 0) - fold; vs.append((x + u * w * (1 - .10 * max(0, s)) + .012 * math.sin(v * 9), yy, z))
    me = bpy.data.meshes.new('shc'); me.from_pydata(vs, [], [(j * (N + 1) + k, j * (N + 1) + k + 1, (j + 1) * (N + 1) + k + 1, (j + 1) * (N + 1) + k) for j in range(M) for k in range(N)]); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('shc', me); o.pass_index = i; c.objects.link(o); rn = random.Random(4)
    for k in range(1, N, 2): p = V(vs[M * (N + 1) + k]); b.path([p, p + V((rn.uniform(-.006, .006), -.004, -.03)), p + V((rn.uniform(-.012, .012), -.002, -.062))], .0042, m, 6)
    b.done()
class Shawl:
    """the same shawl round her shoulders. put(J, yaw) every frame"""
    def __init__(s, c, sc=.94):
        s.sc = sc; s.N, s.M = 40, 14; me = bpy.data.meshes.new('shw'); n = s.N + 1; me.from_pydata([(0, 0, 0)] * (n * (s.M + 1)), [], [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(s.M) for k in range(s.N)]); me.materials.append(cloth('shawl', SHAWL, mul(SHAWL, .55))); me.shade_smooth(); s.o = bpy.data.objects.new('shw', me); s.o.pass_index = fid(); c.objects.link(s.o); q = s.o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .014
    def put(s, J, yaw):
        up = (V(J['neck']) - V(J['hip'])).normalized(); f = V((math.cos(yaw), math.sin(yaw), 0)); f = (f - up * f.dot(up)).normalized(); sd = up.cross(f); co = []; k_ = s.sc
        for j in range(s.M + 1):
            v = j / s.M; r = .066 + .125 * min(1, v * 2.1) ** .7 + .018 * v; z = .035 - .06 * v - .27 * v * v
            for k in range(s.N + 1):
                a = -PI + .16 + (2 * PI - .32) * k / s.N; fr = math.cos(a); fold = .008 * math.sin(a * 9 + v * 2) * v; rr = r + fold; e = 1.0 - .30 * abs(fr); drop = -.03 * v * abs(math.cos(a))   # a = 0 is her back; the two ends meet in front
                co += (V(J['neck']) + (f * (-fr) * rr * (.86 if fr > 0 else .80) + sd * math.sin(a) * rr * 1.06 + up * (z + drop + .012 * math.sin(a * 4) * v)) * k_)[:]
        s.o.data.vertices.foreach_set('co', co); s.o.data.update()
# ---------- the ride ----------
def ride(c):
    """white and blue delivery scooter with a box on the rack. same model as dad's scooter in DAD CALLING, other colours. pivot = ground under the middle, front = +x"""
    import scooter as SC
    SC.TEAL, SC.CREAM = (.66, .69, .72), (.07, .08, .10); parts = []
    p0 = SC.scooter(c, 9.); lm = p0.lamp
    def bx():
        b = Batch(c); sp = metal('spok', (.50, .52, .56), .35, .1)   # dark rims with five spokes: a plain round disc looks like an eye
        for x in (-.55, .6):
            for s in (-1, 1):
                b.tube((x, s * .058, .215), (x, s * .074, .215), .036, sp, 16)
                for k in range(5): a_ = k * 1.2566 + .3; b.tube((x + .03 * math.cos(a_), s * .066, .215 + .03 * math.sin(a_)), (x + .132 * math.cos(a_), s * .060, .215 + .132 * math.sin(a_)), .011, sp, 8)
        bl, dk, wh = gloss('dbox', (.05, .20, .42), .35, .01, bumps=.15), gloss('dboxd', (.02, .03, .05), .5), gloss('dboxw', (.88, .88, .84), .5, .02); b.box((-.86, 0, 1.03), (.42, .44, .40), bl, r=.03); b.box((-.86, 0, 1.25), (.45, .47, .06), dk, r=.02); [b.box((-.86, s * .222, 1.03), (.30, .006, .012), wh, r=.001) for s in (-1, 1)]; b.done()
        for s in (-1, 1): sl = slice_mesh(.24, 44, .01); o = bpy.data.objects.new('ic', sl); sl.materials.append(gloss('icc', (1, .70, .16), .5, .05)); o.location = (-.86, s * .226, .93); o.rotation_euler = (PI / 2, 0, 0) if s < 0 else (PI / 2, 0, PI); o.rotation_euler.rotate_axis('Z', PI / 2); o.pass_index = 999; c.objects.link(o)
    p1 = grp(c, bx)
    def hold(): b = Batch(c); dk = gloss('hold', (.03, .03, .035), .4); b.tube((.47, 0, .985), (.45, 0, 1.06), .016, dk, 10); b.done()
    p2 = grp(c, hold)
    def put(p, r=(0, 0, 0)): p0(p, r); p1(p, r); p2(p, r)
    put.lamp = lm; return put
def slice_mesh(R, ang, t):
    """wedge with its point at the origin, along +x"""
    n = 12; a = [(-ang / 2 + ang * i / n) * D for i in range(n + 1)]; vs = [(0, 0, 0)] + [(R * math.cos(q), R * math.sin(q), 0) for q in a] + [(0, 0, t)] + [(R * math.cos(q), R * math.sin(q), t) for q in a]; k = n + 2
    fs = [(0, i + 2, i + 1) for i in range(n)] + [(k, k + i + 1, k + i + 2) for i in range(n)] + [(i + 1, i + 2, k + i + 2, k + i + 1) for i in range(n)] + [(0, 1, k + 1, k), (n + 1, 0, k, k + n + 1)]; me = bpy.data.meshes.new('slice'); me.from_pydata(vs, [], fs); return me
def slice_(c, p, rot=0., R=.25, ang=44, tip=(0, 0), seed=1):
    """one real slice of pizza lying in the rain: crust, melted cheese, pepperoni"""
    rn = random.Random(seed); M = Matrix.Translation(V(p)) @ Euler((tip[0], tip[1], rot)).to_matrix().to_4x4(); i = nid(); cr, ch, pe, sa = gloss('crst', (.72, .38, .10), .4, .02, bumps=.6), gloss('chee', (1, .62, .13), .14, .05, .15, bumps=.35), gloss('pepp', (.62, .05, .03), .2, .03), gloss('sauc', (.60, .06, .02), .15, .02)
    for m, r, z, t in ((cr, R, 0, .012), (ch, R * .93, .012, .009)): me = slice_mesh(r, ang - (4 if m is ch else 0), t); me.materials.append(m); o = bpy.data.objects.new('sl', me); o.matrix_world = M @ Matrix.Translation((.008 if m is ch else 0, 0, z)); o.pass_index = i; c.objects.link(o)
    b = Batch(c, i); P0 = [M @ V((R * math.cos(a * D), R * math.sin(a * D), .016)) for a in [-ang / 2 + ang * k / 9 for k in range(10)]]; b.path(P0, .021, cr, 12); [b.blob(tuple(q), .021, cr, 12) for q in P0]
    for x, y in ((.42, 0), (.72, .14), (.70, -.17)): q = M @ V((x * R, y * R * 1.3, .022)); b.turn(q, [(0, .026), (.005, .0275), (.008, .024), (.0085, .0005)], pe, 16, rot=(tip[0], tip[1], 0))
    for _ in range(3): y = rn.uniform(-.25, .25); q = M @ V((R * rn.uniform(.2, .8), y * R * .6, .02)); b.blob(tuple(q), (.012, .008, .003), sa, 8)
    b.done()
def pizza_box(c, p, rot=0., s=.46, lid=62):
    """box burst open, lid up like a little wall. pivot = middle of the box on the ground"""
    kb, kd = paint('kraft', (.66, .45, .24), age=.4, world=False), paint('kraftd', (.42, .27, .13), age=.4, world=False)
    def fn():
        b = Batch(c); b.box((0, 0, .004), (s, s, .008), kb, r=.002); [b.box((0, q * s / 2, .022), (s, .006, .04), kd, r=.002) for q in (-1, 1)]; [b.box((q * s / 2, 0, .022), (.006, s, .04), kd, r=.002) for q in (-1, 1)]; b.done(); a = lid * D; b = Batch(c); d = V((0, math.cos(PI - a), math.sin(PI - a))) if 0 else V((0, math.cos(a), math.sin(a))); q = V((0, s / 2, .04)) + d * s / 2; b.box(tuple(q), (s, s, .008), kb, rot=(a, 0, 0), r=.002); b.done()
        n = V((0, -math.sin(a), math.cos(a))); o = bpy.data.objects.new('pic', slice_mesh(.30, 46, .002)); o.data.materials.append(gloss('icr', (.72, .07, .04), .6, .03)); o.pass_index = 999; o.matrix_world = Matrix.Translation(q + n * .006 - d * .13) @ Matrix((d, n.cross(d), n)).transposed().to_4x4(); c.objects.link(o)
    g = grp(c, fn); g(p, (0, 0, rot)); return g
def bloodspots(c, pts, r=.02):
    b = Batch(c, 999); m = gloss('blood', (.42, .008, .012), .18); [b.blob(tuple(p), q, m, 14) for p, q in pts]; return b.done()
