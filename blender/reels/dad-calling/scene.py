"""DAD CALLING, the hand grab, version 2 (2026-12-24). He is thrown out of CLUB 24 and slides to the edge of a 3 m loading dock -> dad rings, he can not answer, dad writes that he is outside ->
a headlight finds him, he backs away in shame, his heel goes over the edge -> falls. ONLY NOW dad is seen: he drops everything and sprints, cut on every heartbeat -> grab ON THE DROP -> the weight drags dad to the edge, the body swings into the wall (1),
heave (2), heave and throw (3), into his arms (4) -> LET'S GO HOME -> dad winds his own boxing tape round the son's fist (12, 13, 14), the fist closes (15) -> cut to the bag (16).
r = beats, 0 = the drop. x to the right, heights in hero_at / dad_at / SHOTS count from the landing. A hard cut wherever SHOTS starts a new line.
stills: python3 scene.py --beats=-13.5,-9,-4.5,.2 --rs 1 --spp 4 --out /tmp/s"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get('KIT') or os.path.join(HERE, '../../tools')
sys.path.insert(0, KIT)
from reelkit import *
from lightkit import *
from rich import *
from wetkit import Storm, wetstone, tick
from handkit import Grip, Taped
from fogfx import Mist, source, capsules
import words
DROP = 213 / 30; b = lambda r: DROP + r * .508; bi_ = lambda t: (t - DROP) / .508
H = 3.0; Y0, Y1 = -1.0, 1.2   # height of the loading dock, its edge is x = 0, the alley is at 0
LAMP = V((-2.3, .72, H + 2.42)); SIGN = V((-.52, 1.04, H + 2.86)); POST = V((4.3, .75, H + 2.3))
RED, WARM_, COOL = (1, .09, .14), (1, .66, .34), (.56, .72, 1); PI = math.pi
def floor(x, y):
    if y > Y1 - .05 and x < 3.3: return None
    return H if x < 0 and y > Y0 else 0.
def pic_call():
    """dad's call: old cap, one hand in boxing tape. The same hand comes for him"""
    from PIL import Image, ImageDraw, ImageFont
    W, H_ = 480, 960; im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im); K_ = (18, 16, 22); F = lambda z: ImageFont.truetype(os.path.join(KIT, 'fonts', 'Inter560.ttf'), z)
    for y in range(H_): k = y / H_; d.line((0, y, W, y), fill=(int(28 + 16 * k), int(54 - 14 * k), int(92 - 40 * k)))
    d.text((W / 2, 92), 'Dad', font=F(118), fill=(255, 255, 255), anchor='mm'); d.text((W / 2, 188), 'calling...', font=F(52), fill=(190, 210, 230), anchor='mm')
    ph_ = Image.new('RGB', (400, 400), (226, 176, 104)); p = ImageDraw.Draw(ph_); p.rectangle((0, 300, 400, 400), fill=(120, 78, 48)); p.rounded_rectangle((95, 268, 285, 430), 60, fill=(26, 96, 104), outline=K_, width=9)
    p.ellipse((110, 90, 270, 270), fill=(246, 243, 236), outline=K_, width=10); p.pieslice((102, 74, 278, 262), 180, 360, fill=(96, 72, 50), outline=K_, width=9); p.rounded_rectangle((60, 152, 200, 178), 12, fill=(96, 72, 50), outline=K_, width=8)
    p.line((262, 330, 322, 268), fill=(26, 96, 104), width=46); p.line((312, 280, 326, 214), fill=(214, 164, 88), width=50); p.ellipse((282, 128, 376, 222), fill=(246, 243, 236), outline=K_, width=9)
    for y in (172, 196, 222, 248): p.line((286, y + 9, 368, y - 9), fill=(214, 164, 88), width=19); p.line((286, y + 20, 366, y + 2), fill=K_, width=4)
    m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((4, 4, 396, 396), fill=255); im.paste(ph_, (40, 262), m); d.ellipse((42, 264, 438, 660), outline=(240, 244, 250), width=9)
    for x, col, a in ((122, (226, 52, 50), 0), (358, (46, 190, 92), 1)): d.ellipse((x - 74, 756, x + 74, 904), fill=col); d.arc((x - 38, 806, x + 38, 880), 200, 340, fill=(255, 255, 255), width=17) if not a else d.arc((x - 40, 776, x + 36, 852), 60, 200, fill=(255, 255, 255), width=17)
    return picture('call', im, .3, 1.5, .5)
def dadphone(c, m, n):
    def fn(): rbox((0, 0, 0), (.165, .02, .33), gloss(n, (.02, .022, .03), .12), c, r=.018); m and card(c, (0, -.0112, 0), .148, .3, m)
    return group(c, fn, (0, 0, 0))
GLYPH = {'C': [[(a_, 'c', .5, .5) for a_ in range(48, 313, 12)]], 'L': [[(.12, 1), (.12, 0), (.72, 0)]], 'U': [[(.1, 1), (.1, .34)] + [(.44 - .34 * math.cos(q * math.pi / 10), .34 - .34 * math.sin(q * math.pi / 10)) for q in range(1, 10)] + [(.78, .34), (.78, 1)]],
    'B': [[(.1, 0), (.1, 1), (.46, 1)] + [(.46 + .25 * math.sin(q * math.pi / 8), .77 + .23 * math.cos(q * math.pi / 8)) for q in range(1, 8)] + [(.46, .54), (.1, .54)], [(.46, .54)] + [(.5 + .28 * math.sin(q * math.pi / 8), .27 + .27 * math.cos(q * math.pi / 8)) for q in range(1, 8)] + [(.5, 0), (.1, 0)]],
    '2': [[(.4 - .32 * math.cos(q * math.pi / 10), .68 + .32 * math.sin(q * math.pi / 10)) for q in range(0, 11)] + [(.66, .5), (.08, 0), (.76, 0)]], '4': [[(.62, 0), (.62, 1), (.04, .3), (.84, .3)]]}
GLYPH['C'] = [[(.46 + .42 * math.cos(q[0] * D), .5 + .5 * math.sin(q[0] * D)) for q in GLYPH['C'][0]]]
def neon(c, txt, x, y, z, size, col, e, name):
    """real sign writing: one bent glass tube per stroke, pale hot core, a dark wire holding it off the bricks. x = left edge, z = foot of the letters"""
    g = G(name, lerp(col, (1, 1, 1), .3), .3, .5, 0); g.set('Emission Color', (*lerp(col, (1, .5, .45), .22), 1)); g.set('Emission Strength', e); b_ = Batch(c, 999); w = Batch(c, 22); ir = metal('ironr', (.05, .055, .07), .32, .45)
    for ch in txt:
        if ch == ' ': x += size * .45; continue
        for st in GLYPH[ch]:
            P_ = [V((x + u * size, y, z + v * size)) for u, v in st]; b_.path(P_, size * .052, g.m, 10); [b_.blob(tuple(q), size * .052, g.m, 8) for q in P_]; [w.tube(q, q + V((0, Y1 - y, 0)), .008, ir, 6) for q in (P_[0], P_[-1])]
        x += size * .98
    b_.done().visible_shadow = False; w.done(); return g
def pic_gig(name, word, col, seed):
    """old gig poster: sun-bleached, rain-streaked, a corner torn off"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rn = random.Random(seed); W, h = 300, 420; im = Image.new('RGB', (W, h), (178, 168, 150)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(FONT, z); d.rectangle((14, 14, W - 14, h - 14), fill=col); d.ellipse((60, 70, 240, 250), fill=tuple(int(v * .45) for v in col)); d.polygon([(150, 95), (205, 235), (95, 235)], fill=(196, 184, 160)); d.text((W / 2, 300), word, font=F(50), fill=(214, 204, 180), anchor='mm'); d.text((W / 2, 356), 'CLUB 24  DOORS 10 PM', font=F(18), fill=(196, 184, 160), anchor='mm')
    for _ in range(60): x = rn.randrange(W); y = rn.randrange(h); d.line((x, y, x + rn.randint(-3, 3), y + rn.randint(20, 120)), fill=tuple(int(v * rn.uniform(.5, .9)) for v in im.getpixel((x, y))), width=rn.randint(1, 3))
    d.polygon([(W, 0), (W - 70 - seed * 6, 0), (W - 40, 34), (W, 90)], fill=(34, 22, 20)); return picture(name, im.filter(ImageFilter.GaussianBlur(.8)), .5, .02)
def worn(c, DK, IR):
    """what is left lying behind a club: stone courses, a barred cellar window with one lamp on, posters, bags, crate, bottles, a gutter pipe that spills"""
    rn = random.Random(11); b_ = Batch(c, 5); M = [wetstone('blk%d' % i, q, wall=True) for i, q in enumerate(((.125, .125, .145), (.095, .10, .122), (.145, .135, .14), (.08, .085, .105)))]; hh = .205
    for k in range(14):
        x = -7.0 + (.27 if k % 2 else 0)
        while x < -.2:
            w = rn.uniform(.42, .62); z = .01 + hh * (k + .5); w = min(w, -x); top = H - .075
            if z + hh / 2 <= top and not (x + w > -1.6 and x < -.6 and k in (2, 3)): b_.box((x + w / 2, Y0 + .012, z), (w - .014, .06 + rn.uniform(0, .022), hh - .014), rn.choice(M), r=.012)
            x += w
    b_.done(); b_ = Batch(c); cx = -1.1; b_.box((cx, Y0 - .004, .63), (.92, .02, .36), gloss('cellar', (1, .52, .2), .6, .42, var=.7)); [b_.box((cx + q, Y0 - .02, .63), (.05, .1, .46), DK) for q in (-.48, .48)]; [b_.box((cx, Y0 - .02, .63 + q), (1.04, .11, .05), DK) for q in (-.2, .2)]; [b_.tube((cx - .36 + i * .145, Y0 - .03, .44), (cx - .36 + i * .145, Y0 - .03, .82), .011, IR, 8) for i in range(6)]; b_.done()
    b_ = Batch(c); bk = gloss('bagb', (.02, .022, .03), .16, bumps=.5); [b_.blob((-3.15 + dx, -1.55 + dy, r * .85), (r, r * .85, r * .95), bk, 14) for dx, dy, r in ((0, 0, .27), (.4, .1, .2), (-.36, -.06, .22), (.1, -.26, .16))]; [b_.tube((-3.15 + dx, -1.55 + dy, z), (-3.13 + dx, -1.55 + dy, z + .09), .03, bk, 8, .012) for dx, dy, z in ((0, 0, .46), (.4, .1, .33))]
    wd = wood('crate', (.24, .15, .08), 0, rough=.5); X, Y = 2.75, -.25; [b_.box((X, Y + s_ * .17, .05 + k * .095), (.46, .02, .07), wd, r=.004) for s_ in (-1, 1) for k in range(3)]; [b_.box((X + s_ * .22, Y, .05 + k * .095), (.02, .34, .07), wd, r=.004) for s_ in (-1, 1) for k in range(3)]; b_.done()
    [beer(c, p_, 1.05, k, 0, seed=i) for i, (p_, k) in enumerate((((2.66, -.3, .05), 'green'), ((2.84, -.2, .05), 'amber'), ((-4.35, -.72, H), 'green'), ((-2.35, -1.32, 0), 'amber')))]
    [card(c, (x, Y1 - .012 - i * .002, H + z), .52, .73, pic_gig('gig%d' % i, w, col, i), rot=(0, a, 0)) for i, (x, z, w, col, a) in enumerate(((.42, 1.35, 'NO SLEEP', (92, 30, 38), .03), (.97, 1.28, 'NIGHT 24', (34, 50, 78), -.05), (-3.45, 1.35, 'LAST CALL', (70, 62, 34), -.03)))]
    b_ = Batch(c); b_.box((-.42, Y1 - .07, H + 1.62), (.24, .14, .32), metal('meter', (.22, .23, .25), .4, .5)); b_.tube((-.42, Y1 - .05, H + 1.78), (-.42, Y1 - .05, H + 2.55), .016, IR, 8); b_.tube((-.42, Y1 - .05, H + .24), (-.42, Y1 - .05, H + 1.46), .016, IR, 8); b_.path([V((1.55, Y1 - .09, .2)), V((1.55, Y1 - .3, .08))], .055, IR, 12); b_.done()
def stage(c, back=True):
    """a real back entrance: wet brick, steel door, seven stone steps with a rail, one bulb over the door, one neon sign, one street lamp. Nothing else gives light"""
    sky(c, 17, (.055, .06, .11), (.03, .035, .075), (.008, .01, .03), .5, .6); BR = brick('club', (.17, .105, .10), (.09, .085, .09), wet=.55); DK = paint('trim', (.12, .12, .15), (.06, .06, .08), age=.7); IR = metal('ironr', (.05, .055, .07), .32, .45); ST, SW_ = wetstone('land', (.105, .11, .135), .46), wetstone('side', (.10, .10, .12), wall=True)
    b_ = Batch(c, 20); [b_.box(q, w_, BR, r=.004) for q, w_ in (((-4.64, Y1 + .5, 6.5), (5.32, 1, 13.0)), ((1.14, Y1 + .5, 6.5), (4.32, 1, 13.0)), ((-1.5, Y1 + .5, (H + 1.96 + 13) / 2), (.96, 1, 13 - H - 1.96)), ((-1.5, Y1 + .5, H / 2 - .01), (.96, 1, H - .02)))]; b_.box((-4.67, Y1 - .03, H + .12), (5.26, .07, .24), DK); b_.box((1.17, Y1 - .03, H + .12), (4.26, .07, .24), DK); b_.box((-2.0, Y1 - .05, H + 4.5), (10.7, .16, .12), DK); b_.box((-2.0, Y1 - .03, H + 4.36), (10.62, .09, .07), DK)
    for i in range(5):   # dark upstairs windows
        x = -5.4 + i * 1.85; b_.box((x, Y1 - .01, H + 5.6), (.8, .06, 1.3), gloss('wdark', (.012, .016, .03), .06)); [b_.box((x + q, Y1 - .05, H + 5.6), (.05, .07, 1.36), DK) for q in (-.42, 0, .42)]; [b_.box((x, Y1 - .05, H + q), (.9, .09, .06), DK) for q in (4.94, 5.6, 6.27)]
    b_.tube((1.55, Y1 - .09, .1), (1.55, Y1 - .09, 12.5), .055, IR, 12); [b_.tube((1.55, Y1 - .09, z), (1.55, Y1 - .09, z + .07), .072, IR, 12) for z in (1.6, 3.4, 5.2)]; b_.box((-4.3, Y1 - .12, H + 2.2), (.5, .22, .7), metal('acm', (.2, .21, .23), .45, .5)); b_.path([V((-4.3, Y1 - .06, H + 2.55)), V((-4.3, Y1 - .06, H + 3.6)), V((SIGN.x - 1.3, Y1 - .06, H + 3.6))], .018, IR); b_.done()
    # landing and steps
    b_ = Batch(c, 5); b_.box((-3.55, (Y0 + Y1) / 2, H / 2 - .03), (7.1, Y1 - Y0 - .02, H - .06), SW_, r=.01); b_.box((-3.54, (Y0 + Y1) / 2 - .02, H - .035), (7.16, Y1 - Y0 + .04, .07), ST, r=.014)
    b_.done(); b_ = Batch(c); yl, bk = paint('hazy', (.75, .50, .05), (.30, .19, .05), age=.8), paint('hazb', (.03, .03, .035), (.06, .06, .06), age=.6)   # worn hazard strip on the edge, rubber bumpers, a post and a chain that nobody hooked in
    for i in range(11): b_.box((-.07, Y0 + .1 + i * .2, H + .004), (.13, .196, .012), yl if i % 2 else bk, r=.002); b_.box((.004, Y0 + .1 + i * .2, H - .035), (.014, .196, .062), yl if i % 2 else bk, r=.002)
    [b_.box((.05, y, H - .42), (.10, .16, .5), gloss('rub', (.02, .02, .024), .5), r=.02) for y in (.55, 1.0)]; [b_.tube((-.12, y, H), (-.12, y, H + .95), .028, IR, 12) for y in (Y1 - .14,)]; b_.path([V((-.12, Y1 - .16, H + .88)), V((-.09, Y1 - .19, H + .6)), V((-.05, Y1 - .2, H + .3)), V((.03, Y1 - .2, H - .1)), V((.04, Y1 - .2, H - .5))], .014, IR, 8); b_.done()
    # doorway: dirty red light from inside, a steel leaf that opens to the left and hides dad
    b_ = Batch(c, 21); DX = -1.5; inn = gloss('inside', (.62, .05, .06), .8, .55, var=.6); co = paint('corr', (.34, .035, .04), (.16, .02, .03), age=.8); [b_.box(q, w_, co, r=.004) for q, w_ in (((DX - .53, Y1 + 1.0, H + .98), (.1, 2.0, 2.1)), ((DX + .53, Y1 + 1.0, H + .98), (.1, 2.0, 2.1)), ((DX, Y1 + 1.0, H + 2.01), (1.1, 2.0, .1)), ((DX, Y1 + 1.0, H - .06), (1.1, 2.0, .1)))]; [b_.box((DX + q, Y1 + 1.0, H + .1), (.03, 2.0, .16), DK, r=.004) for q in (-.47, .47)]; [b_.box((DX, Y1 + y_, H + 1.945), (.5, .12, .03), inn, r=.004) for y_ in (.45, 1.25)]; back and b_.box((DX, Y1 + 2.0, H + .98), (.98, .03, 1.96), inn, r=.002); [b_.box((DX + q, Y1 - .06, H + 1.0), (.09, .16, 2.06), DK) for q in (-.54, .54)]; b_.box((DX, Y1 - .06, H + 2.03), (1.2, .18, .1), DK); b_.done()
    LM = paint('leaf', (.10, .135, .15), (.05, .06, .07), age=.9)
    def lf(): b2 = Batch(c); b2.box((.49, 0, .98), (.98, .06, 1.94), LM, r=.01); b2.box((.49, -.036, .5), (.86, .014, .5), IR); b2.tube((.86, -.07, .85), (.86, -.07, 1.15), .016, IR); [b2.blob((x, -.034, z), .012, IR, 6) for x in (.05, .93) for z in (.1, .7, 1.3, 1.88)]; b2.done()
    leaf = group(c, lf, (0, 0, 0))
    b_ = Batch(c); b_.path([V((LAMP.x, Y1, LAMP.z + .16))] + [V((LAMP.x, Y1 - .5 * math.sin(a), LAMP.z + .16 + .16 * math.sin(2 * a))) for a in (.4, .8, 1.2, 1.57)], .016, IR, 10); b_.turn((LAMP.x, LAMP.y, LAMP.z + .02), [(0, .2), (.02, .2), (.11, .08), (.17, .035), (.2, 0)], IR, 24); b_.done(); b_ = Batch(c, 999); b_.blob(tuple(LAMP), (.055, .055, .065), gloss('bulb', (1, .74, .42), .3, 9)); b_.done().visible_shadow = False
    n1 = neon(c, 'CLUB 24', SIGN.x - 1.62, SIGN.y, SIGN.z - .27, .52, RED, 2.7, 'neonA'); b_ = Batch(c, 22); [b_.box((SIGN.x, Y1 - .05, SIGN.z + q), (3.5, .05, .035), IR) for q in (-.17, .18)]; b_.done()
    worn(c, DK, IR)
    # street: asphalt, kerb, the block across the crossing, one lamp
    rbox((2, -4, -.05), (44, 20, .1), wetstone('road', (.05, .054, .07), .36), c, idx=4, r=0); [block(c, 4.55 + i * 2.35, 2.32, h_, 6.6, 5 + i, mul(co, .55), k_, None, .16, fire=i == 0, idx=30 + i) for i, (h_, co, k_) in enumerate(((6.9, (.24, .24, .3), 'brick'), (5.6, (.2, .22, .28), 'plaster'), (7.6, (.22, .2, .24), 'brick')))]
    b_ = Batch(c, 6); b_.box((6.4, 4.1, .06), (6.0, 4.9, .12), wetstone('pave', (.09, .095, .115), .6), r=.02); b_.done(); wires(c, 4.4, 6.0, 3, 1, 9)
    return dict(leaf=leaf, neon=n1, post=lamp(c, POST.x, POST.y, POST.z, 0, COOL, -1))
def rect(L, w, h): L.data.shape = 'RECTANGLE'; L.data.size, L.data.size_y = w, h; L.visible_glossy = False; return L
def pic_msg():
    """what dad writes after the call he could not answer. This is why dad can be there in time"""
    from PIL import Image, ImageDraw, ImageFont
    W, H_ = 480, 960; im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(os.path.join(KIT, 'fonts', 'Inter560.ttf'), z)
    for y in range(H_): k = y / H_; d.line((0, y, W, y), fill=(int(16 + 14 * k), int(26 + 8 * k), int(48 - 10 * k)))
    d.text((W / 2, 78), 'Dad', font=F(84), fill=(255, 255, 255), anchor='mm'); d.line((30, 140, W - 30, 140), fill=(80, 92, 120), width=4); d.text((W / 2, 196), 'Missed call', font=F(44), fill=(255, 96, 90), anchor='mm')
    for y0, x0, x1, T_ in ((238, 54, 452, ("I'm outside,", 'son.')), (424, 54, 366, ('Take your', 'time.'))):   # both are his, so both stand on the left
        d.rounded_rectangle((x0 - 32, y0, x1, y0 + 172), 40, fill=(238, 240, 246)); [d.text((x0, y0 + 50 + 72 * i), q, font=F(60), fill=(18, 22, 34), anchor='lm') for i, q in enumerate(T_)]
    return picture('msg', im, .3, 1.35, .5)
# ---------- the shots: (starts on beat, name). Every line is a hard cut on the beat ----------
SH = [(-14, 'out'), (-12, 'deep'), (-10, 'call'), (-8, 'msg'), (-6, 'beam'), (-4.9, 'heel'), (-4, 'fall'), (-3, 'run'), (-2, 'above'), (-1, 'reach'), (0, 'grab'), (.3, 'snap'), (2, 'heave'), (3, 'launch'), (5, 'hug'), (8, 'tears'), (12, 'tape')]
def shot_at(r): return [n for q, n in SH if r >= q - 1e-3][-1] if r >= SH[0][0] else 'out'
WR = [(0, (.50, .60)), (.3, (.43, .28)), (.6, (.30, -.16)), (1, (.24, -.34)), (1.25, (.25, -.31)), (1.9, (.245, -.36)), (2.12, (.245, -.38)), (2.45, (.20, .02)), (2.75, (.21, -.10)), (3.02, (.22, -.16)), (3.25, (.12, .34)), (3.5, (-.16, .98)), (3.75, (-.44, 1.24)), (4, (-.56, 1.16)), (4.4, (-.6, 1.05))]   # the wrist dad holds: the whole pull hangs on this one path
FIST = V((-.60, -.26, 1.24)); HUGX = -.45   # his near hand on dad's back in the wide hug
def hero_at(r):
    """pose dict (all angles), hip (x, y, height), yaw, near hand, far hand"""
    if r < -10:   # flies out of the door, hits the stone, slides until his head hangs over the edge, pushes himself up, sees how deep it is
        x = Sp(r, (-14, -1.75), (-13.1, -.98), (-12.6, -.74), (-12.1, -.66), (-11.2, -.66), (-10.2, -.72)); y = K(r, (-14, .95), (-13.1, .05, 'l')); z = Sp(r, (-14, .98), (-13.6, .90), (-13.08, .15), (-12.95, .19), (-12.7, .135), (-11.75, .135), (-11.4, .33), (-11.1, .43), (-10.6, .465), (-10, .465))
        lean = Sp(r, (-14, 42.), (-13.5, 74.), (-13.08, 97.), (-12.8, 90.), (-11.8, 90.), (-11.1, 66.), (-10.6, 36.), (-10, 22.)); nk = Sp(r, (-14, -34.), (-13.3, -44.), (-13.05, 10.), (-12.7, -20.), (-11.9, -6.), (-11.4, 16.), (-10.9, -20.), (-10, 14.))
        nt = Sp(r, (-14, -30.), (-13.5, -78.), (-13.05, -104.), (-12.7, -86.), (-11.8, -87.), (-11.1, -10.), (-10.6, 6.), (-10, 6.)); nn = Sp(r, (-14, 60.), (-13.5, 38.), (-13.05, 42.), (-12.7, 6.), (-11.8, 4.), (-11.1, 84.), (-10.6, 96.), (-10, 96.))
        ft = Sp(r, (-14, 36.), (-13.5, -50.), (-13.05, -96.), (-12.6, -89.), (-11.8, -88.), (-11.1, 0.), (-10.6, 2.), (-10, 2.)); fn_ = Sp(r, (-14, 80.), (-13.5, 70.), (-13.05, 74.), (-12.6, 8.), (-11.8, 6.), (-11.1, 80.), (-10.6, 92.), (-10, 92.))
        a = Sp(r, (-14, (.52, -.2, .62)), (-13.5, (.86, -.2, .34)), (-13.05, (1.02, -.2, -.02)), (-12.6, (.94, -.22, -.02)), (-12, (.62, -.24, -.04)), (-11.4, (.50, -.24, -.06)), (-11, (.52, -.24, -.24)), (-10.5, (.46, -.26, -.18)), (-10, (.34, -.32, .16))); bb = Sp(r, (-14, (.42, .2, .74)), (-13.5, (.84, .2, .42)), (-13.05, (1.0, .22, .02)), (-12.6, (.86, .22, -.05)), (-12, (.56, .22, -.05)), (-11.4, (.48, .22, -.06)), (-11, (.50, .22, -.24)), (-10.4, (.40, .22, -.36)), (-10, (.34, .2, -.36)))
        h_ = V((x, y, z)); return P(lean=lean, nk=nk, nth=nt, nkn=nn, fth=ft, fkn=fn_), h_, 0., h_ + V(a), h_ + V(bb)
    if r < -6:   # on his knees in the rain with the ringing phone
        h_ = V((-.72, 0, .465)); sh = .006 * math.sin(r * 23); nk = Sp(r, (-10, 16.), (-9.4, 27.), (-8.3, 30.), (-7.9, 22.), (-7.2, 30.), (-6, 34.)); lean = Sp(r, (-10, 16.), (-9, 10.), (-8.2, 13.), (-7, 17.), (-6, 19.))
        return P(lean=lean, nk=nk, nth=6, nkn=96, fth=2, fkn=92), h_, 0., h_ + V(Sp(r, (-10, (.3, -.34, .16)), (-9.5, (.36, -.36, .27)), (-6, (.37, -.36, .28)))) + V((0, 0, sh)), h_ + V((.12, .16, -.08))
    if r < -4.55:   # up on his feet, blinded, one step back too many
        hip = Sp(r, (-6, (-.42, .66)), (-5.6, (-.36, .84)), (-5.1, (-.20, .85)), (-4.7, (-.06, .845)), (-4.55, (-.01, .83))); lean = Sp(r, (-6, 26.), (-5.6, 4.), (-5.1, -4.), (-4.55, -9.)); nk = Sp(r, (-6, -10.), (-5.6, -4.), (-4.55, 6.))
        nf = steps(r, -.36, [(-5.35, -5.0, -.10, 0)]); ff = steps(r, -.56, [(-5.75, -5.4, -.28, 0), (-4.95, -4.62, .075, 0)]); h_ = V((hip[0], 0, hip[1]))
        return P(lean=lean, nk=nk, **legs(hip, nf, ff, PI, 1.)), h_, PI, h_ + V(Sp(r, (-6, (-.12, -.26, .1)), (-5.5, (-.36, -.26, .66)), (-4.8, (-.33, -.26, .72)), (-4.55, (-.36, -.26, .60)))), h_ + V(Sp(r, (-6, (.1, .2, .06)), (-5, (.1, .2, .12)), (-4.55, (.3, .22, .24))))
    if r < 4.05:
        L_ = lambda *k: Sp(r, *k)
        hip = L_((-4.55, (-.01, .83)), (-4.2, (.08, .74)), (-3.4, (.24, .60)), (-2.4, (.40, .38)), (-1.2, (.48, .14)), (0, (.50, .02)), (.3, (.76, -.42)), (.55, (.72, -.92)), (.8, (.46, -1.27)), (1, (.235, -1.34)), (1.25, (.40, -1.34)), (1.6, (.26, -1.37)), (2.12, (.25, -1.40)), (2.45, (.27, -.99)), (2.75, (.24, -1.08)), (3.02, (.24, -1.17)), (3.25, (.30, -.68)), (3.5, (.26, .22)), (3.75, (.0, .98)), (4.05, (-.262, .872)))
        lean = L_((-4.55, -9.), (-4.2, -20.), (-3.4, -38.), (-2.4, -52.), (-1.2, -60.), (0, -62.), (.3, 6.), (.55, 24.), (.8, 16.), (1, -3.), (1.25, 9.), (1.6, 0.), (2.12, 4.), (2.45, 14.), (3.02, 2.), (3.25, 6.), (3.5, 24.), (3.75, 40.), (4.05, 16.))
        nk = L_((-4.55, 6.), (-4.2, 34.), (-3.2, 20.), (-1, 26.), (-.1, 30.), (.15, 44.), (.35, -36.), (.6, -20.), (.9, 14.), (1.06, -30.), (1.3, 6.), (1.7, -16.), (2.1, -26.), (2.45, 14.), (3, -24.), (3.3, 26.), (3.7, 4.), (4.05, 18.))
        nt = L_((-4.55, 14.), (-4.2, 40.), (-3.4, 74.), (-2.4, 92.), (-1.2, 98.), (0, 99.), (.25, 70.), (.5, -8.), (.75, -34.), (1, 24.), (1.12, 34.), (1.4, 4.), (1.65, 26.), (1.9, 2.), (2.1, 30.), (2.45, 42.), (2.8, 6.), (3.02, 34.), (3.25, -18.), (3.5, -52.), (3.75, 10.), (3.95, 24.), (4.05, 10.))
        nn = L_((-4.55, 6.), (-4.2, 30.), (-3.4, 22.), (-1.2, 8.), (0, 6.), (.25, 50.), (.5, 30.), (.75, 8.), (1, 62.), (1.4, 14.), (1.65, 66.), (1.9, 18.), (2.1, 74.), (2.45, 86.), (2.8, 24.), (3.02, 78.), (3.25, 6.), (3.5, 16.), (3.75, 74.), (3.95, 34.), (4.05, 14.))
        ft = L_((-4.55, -12.), (-4.2, 20.), (-3.4, 60.), (-2.4, 98.), (-1.2, 112.), (0, 112.), (.25, 90.), (.5, 14.), (.75, -20.), (1, 34.), (1.15, 20.), (1.4, 30.), (1.65, 2.), (1.9, 28.), (2.1, 6.), (2.45, 20.), (2.8, 32.), (3.02, 8.), (3.25, -34.), (3.5, -66.), (3.75, -12.), (4.05, -6.))
        fn_ = L_((-4.55, 10.), (-4.2, 26.), (-3.4, 50.), (-2.4, 40.), (-1.2, 32.), (0, 30.), (.25, 60.), (.5, 46.), (.75, 16.), (1, 70.), (1.4, 70.), (1.65, 14.), (1.9, 66.), (2.1, 20.), (2.45, 60.), (2.8, 68.), (3.02, 24.), (3.25, 12.), (3.5, 24.), (3.75, 60.), (4.05, 8.))
        h_ = V((hip[0], 0, hip[1])); nh = V(L_((-4.55, (-.37, -.26, 1.43)), (-4.2, (-.12, -.22, 1.52)), (-3.4, (.08, -.14, 1.30)), (-2.4, (.24, -.1, 1.02)), (-1.2, (.42, -.08, .74)), (-.05, (.51, -.06, .60)))) if r < 0 else V((lambda q: (q[0], -.06, q[1]))(L_(*WR)))
        fh = h_ + V(L_((-4.55, (.3, .22, .24)), (-4.2, (.5, .24, .52)), (-3.4, (.84, .3, .56)), (-2.2, (.94, .3, .22)), (-1, (.92, .3, .36)), (0, (.86, .3, .1)), (.3, (.42, .3, .72)), (.6, (.30, .3, .64)), (1, (-.20, .26, .52)), (1.3, (-.10, .30, .80)), (1.8, (-.18, .26, .64)), (2.12, (-.1, .24, .5)), (2.45, (-.2, .24, .86)), (3.02, (-.2, .24, .80)), (3.3, (.32, .30, .66)), (3.6, (.26, .32, .62)), (3.85, (-.22, .28, .62)), (4.05, (-.44, .24, .3))))
        if r > 3.8: w = K(r, (3.8, 0.), (4.05, 1.)); p = mix(dict(lean=lean, nk=nk, nth=nt, nkn=nn, fth=ft, fkn=fn_), {k: v for k, v in dict(lean=lean, nk=nk, **legs(hip, (-.20, 0., 0.), (-.34, 0., 0.), PI, 1.)).items() if 'toe' not in k}, w); return P(**p), h_, PI, nh, fh
        if r < -2.9:   # the heel goes over the edge, then both feet shoot up in front of him. They never go through the stone
            fl = lambda *k: (lambda q: (q[0], q[1], 0.))(L_(*k)); u = K(r, (-3.6, 0.), (-2.9, 1.)); lg = legs(hip, fl((-4.55, (-.10, 0.)), (-4.1, (-.11, .01)), (-3.7, (-.20, .16)), (-2.9, (-.30, .42))), fl((-4.55, (.075, 0.)), (-4.42, (.115, -.045)), (-4.2, (.15, -.01)), (-3.9, (.08, .15)), (-3.6, (-.06, .32)), (-2.9, (-.20, .56))), PI, 1.)
            return P(**mix(dict(lean=lean, nk=nk, **{k: v for k, v in lg.items() if 'toe' not in k}), dict(lean=lean, nk=nk, nth=nt, nkn=nn, fth=ft, fkn=fn_), u)), h_, PI, nh, fh
        return P(lean=lean, nk=nk, nth=nt, nkn=nn, fth=ft, fkn=fn_), h_, PI, nh, fh
    if r < 12 - 1e-3:   # against his dad
        sob = Sp(r, (4.6, .4), (6, 1.), (8, 1.5), (12, .9)) * (math.sin(r * 5.3) + .45 * abs(math.sin(r * 12.4))); hip = Sp(r, (4.05, (-.262, .872)), (4.3, (-.24, .79)), (4.8, (-.235, .858)), (8, (-.235, .858))); h_ = V((hip[0], 0, hip[1])); lean = Sp(r, (4.05, 16.), (4.3, 24.), (4.9, 15.), (8, 15.)) + sob; nk = Sp(r, (4.05, 18.), (4.4, 30.), (5, 24.), (8, 28.)) + sob
        return P(lean=lean, nk=nk, **legs(hip, (-.20, 0., 0.), (-.34, 0., 0.), PI, 1.)), h_, PI, V(Sp(r, (4.05, (-.585, -.06, 1.15)), (4.5, (-.7, -.05, 1.0)), (8, (-.70, -.05, .985)))), h_ + V(Sp(r, (4.05, (-.44, .24, .3)), (4.4, (-.70, .24, .29)), (8, (-.70, .24, .29))))
    r -= 4; jerk = sum(math.exp(-(r - q) * 7) * (r >= q) for q in (8, 9, 10)); h_ = V((-.16, 0, .858)); up_ = K(r, (10.9, 0.), (11.05, 1., 'o'))   # his fist held out, dad winds the tape
    return P(lean=5, nk=Sp(r, (8, 22.), (10.8, 20.), (11.1, 2.), (12, 4.)), **legs((-.16, .858), (-.10, 0., 0.), (-.28, 0., 0.), PI, 1.)), h_, PI, FIST + V((-.014 * jerk, 0, .012 * jerk + .05 * up_)), h_ + V((-.06, .2, .02))
def dad_at(r):
    """None while nobody knows he is there"""
    if r < -3 - 1e-3: return None
    if r < -1 - 1e-3:   # he ran the moment he saw the boy slip
        x = Sp(r, (-3, -5.5), (-2, -3.45), (-1, -1.55)); p, _, z = gait(r * 2 + 8, True, 1.06); p = {**p, 'lean': Sp(r, (-3, 30.), (-1, 30.)), 'nk': -20.}; h_ = V((x, 0, z)); a = math.sin(r * 2 * PI); return p, h_, h_ + V((.30 + .16 * a, -.24, .34 + .16 * a)), h_ + V((.18 - .22 * a, .22, .32 - .1 * a))
    if r >= 12 - 1e-3:
        r -= 4; h_ = V((-1.02, .02, .885)); return P(lean=11, nk=Sp(r, (8, 20.), (10.9, 18.), (11.1, 6.)), **legs((-1.02, .885), (-.92, 0., 0.), (-1.14, 0., 0.), 0., 1.06)), h_, None, None
    hip = Sp(r, (-1, (-1.55, .80)), (-.5, (-.90, .72)), (0, (-.50, .70)), (.3, (-.44, .46)), (.65, (-.40, .25)), (1, (-.36, .21)), (1.25, (-.37, .23)), (1.9, (-.38, .22)), (2.12, (-.37, .22)), (2.45, (-.50, .48)), (2.75, (-.46, .43)), (3.02, (-.44, .39)), (3.25, (-.66, .56)), (3.5, (-.92, .72)), (3.8, (-1.02, .80)), (4.05, (-.90, .86)), (4.3, (-.95, .80)), (4.9, (-.80, .885)), (8, (-.80, .885)))
    lean = Sp(r, (-.9, 34.), (-.5, 58.), (0, 74.), (.3, 84.), (.65, 97.), (1, 98.), (1.9, 97.), (2.12, 99.), (2.45, 66.), (2.75, 72.), (3.02, 80.), (3.25, 30.), (3.5, -12.), (3.8, -26.), (4.05, -14.), (4.4, -4.), (4.9, 9.), (8, 9.)); nk = Sp(r, (-.9, -22.), (0, -26.), (.3, -40.), (.7, -14.), (1.05, 24.), (1.5, 4.), (2, 20.), (2.4, -34.), (3.0, 10.), (3.4, 24.), (4, 14.), (5, 16.), (8, 18.))
    h_ = V((hip[0], K(r, (-.9, 0.), (4.6, .06), (8, .03)), hip[1])); lie = P(lean=lean, nk=nk, nth=Sp(r, (.2, -50.), (.65, -84.), (2.12, -86.)), nkn=Sp(r, (.2, 20.), (.65, 6.), (1, 14.), (1.4, 4.), (2.12, 6.)), fth=Sp(r, (.2, -70.), (.65, -92.), (2.12, -90.)), fkn=Sp(r, (.2, 10.), (1, 10.), (1.2, 20.), (2.12, 6.)))
    nf = steps(r, -1.05, [(-.8, -.38, -.20, 0)]) if r < 1 else steps(r, -.13, [(3.25, 3.6, -.66, 0), (3.72, 3.95, -.72, 0)]); ff = steps(r, -1.60, [(-.55, -.12, -1.05, 0)]) if r < 1 else steps(r, -.98, [(3.4, 3.75, -1.26, 0), (4.35, 4.7, -.99, 0)]); std = P(lean=lean, nk=nk, **legs(hip, nf, ff, 0., 1.06)); w = K(r, (.1, 0.), (.5, 1.), (2.05, 1.), (2.6, 0.)); q = {k: v for k, v in std.items() if 'toe' not in k}; p = std if w <= 0 else mix(q, lie, w)
    f = h_ + V(Sp(r, (-.9, (.2, .2, .2)), (-.4, (.6, .2, .1)), (0, (.50, .2, .1)))) if r < 0 else V(Sp(r, (0, (.0, .2, .8)), (.3, (.04, .2, .3)), (.6, (.03, .17, .05)), (2.1, (.02, .17, .05))))
    return p, h_, h_ + V(Sp(r, (-.9, (.5, -.2, .40)), (-.5, (.82, -.14, .22)), (0, (1.0, -.1, -.1)))), f
def boun_at(r):   # stands in the door with both arms still out, turns away, the door does the rest
    x, y = -1.52, K(r, (-14, .98), (-13.4, 1.1), (-12.3, 2.7)); yaw = K(r, (-13.3, -.5), (-12.7, 2.0)); k = K(r, (-14, 1.), (-13.2, 0.)); h_ = V((x, y, 1.05)); f = V((math.cos(yaw), math.sin(yaw), 0)); sd = V((-f.y, f.x, 0)); return (x, 1.08), K(r, (-14, 26.), (-13.3, 6.)), y, yaw, h_ + f * (.16 + .7 * k) - sd * .26 + V((0, 0, .34 * k)), h_ + f * (.16 + .7 * k) + sd * .26 + V((0, 0, .30 * k))
def cam_at(r, pp):
    n = shot_at(r); q = [a for a, m in SH if m == n][0]; u = r - q; S2 = lambda *k: Sp(u, *k)
    if n == 'out': return S2((0, (2.5, -4.3, .55)), (.95, (1.9, -3.5, -.35)), (2, (1.7, -3.15, -.55))), S2((0, (-1.1, .3, .80)), (.9, (-.25, 0, .10)), (2, (-.12, 0, -.05))), S2((0, 44.), (.9, 42.), (2, 40.)), -8.
    if n == 'deep': return S2((0, (-1.55, -1.75, 2.55)), (2, (-1.35, -1.75, 2.30))), S2((0, (-.10, -.05, -.25)), (1, (-.22, -.05, .05)), (2, (-.34, -.05, .42))), S2((0, 47.), (2, 45.)), 5.
    if n == 'call': return S2((0, (.62, -2.2, .98)), (2, (.42, -1.75, .92))), S2((0, (-.60, -.2, .84)), (2, (-.56, -.2, .87))), stepz(r, [(-10, 37.), (-9, 33.)]), 0.
    if n == 'msg': return tuple(V(pp) + V((.10, -1.15, .10))), tuple(V(pp) + V((0, 0, -.01))), stepz(r, [(-8, 23.), (-7, 19.5)]), -3.
    if n == 'beam': return S2((0, (2.1, -4.3, .05)), (1.1, (1.6, -3.6, .15))), S2((0, (-.40, 0, .55)), (1.1, (-.16, 0, .62))), 34., -5.
    if n == 'heel': return S2((0, (.62, -1.55, .46)), (.9, (.50, -1.30, .36))), S2((0, (-.08, 0, .06)), (.9, (.06, 0, -.02))), 32., -9.
    if n == 'fall': return S2((0, (2.3, -3.7, -.9)), (1, (2.1, -3.2, -1.3))), S2((0, (.16, 0, .70)), (1, (.40, 0, .60))), S2((0, 38.), (1, 40.)), -14.
    if n == 'run': x = dad_at(r)[1].x; return (x + 2.35, -2.3, .50), (x + .14, 0, 1.08), S2((0, 48.), (1, 43.)), 5.
    if n == 'above': return S2((0, (-.42, -1.30, 1.22)), (1, (-.50, -1.95, 2.30))), S2((0, (.66, 0, .48)), (1, (.78, 0, .28))), S2((0, 46.), (1, 43.)), S2((0, 4.), (1, 20.))   # he drops away from us
    if n == 'reach': return S2((0, (.36, -3.1, .62)), (1, (.40, -2.4, .62))), S2((0, (.30, 0, .72)), (.5, (.22, -.02, .69)), (1, (.40, -.05, .63))), S2((0, 38.), (1, 32.)), -5.
    if n == 'grab': return (.62, -2.0, .44), (.44, -.05, .56), S2((0, 21.), (.3, 27.)), S2((0, -9.), (.3, -14.))
    if n == 'snap': return S2((0, (2.5, -4.9, -.9)), (.7, (2.2, -4.3, -1.9)), (1.7, (1.8, -3.8, -2.1))), S2((0, (.28, 0, .10)), (.5, (.22, 0, -.55)), (.75, (.16, 0, -.70)), (1.7, (.13, 0, -.66))), S2((0, 38.), (.7, 36.), (1.7, 33.)), S2((0, -10.), (.6, -5.), (.75, 7.), (1.7, 3.))
    if n == 'heave': return S2((0, (1.25, -2.55, 1.25)), (1, (1.10, -2.55, 1.10))), S2((0, (.02, -.05, -.22)), (.45, (-.02, -.05, .02)), (1, (.0, -.05, -.12))), S2((0, 40.), (.45, 37.), (1, 40.)), 7.
    if n == 'launch': return S2((0, (2.3, -4.9, -1.5)), (.6, (2.0, -4.9, -.2)), (1.1, (1.5, -4.5, .7)), (2, (1.0, -4.0, 1.05))), S2((0, (-.02, 0, -.28)), (.35, (-.05, 0, .28)), (.75, (-.42, 0, .92)), (1.1, (-.52, 0, .92)), (2, (-.52, 0, 1.0))), S2((0, 40.), (.7, 43.), (1.1, 36.), (2, 33.)), S2((0, 5.), (.6, -6.), (1.05, 4.), (2, 0.))
    if n == 'tears': return S2((0, (-.30, -1.95, 1.22)), (4, (-.36, -1.55, 1.24))), S2((0, (-.50, -.05, 1.38)), (4, (-.52, -.05, 1.36))), S2((0, 31.), (4, 26.)), S2((0, -2.), (4, 1.5))
    if n == 'hug': return S2((0, (2.9, -2.7, .10)), (3, (2.2, -2.2, .50))), S2((0, (-.55, 0, .92)), (3, (-.52, 0, 1.0))), stepz(r, [(5, 36.), (6, 33.), (7, 30.)]), S2((0, -4.), (3, 0.))
    return S2((0, (-.44, -2.0, 1.36)), (2.6, (-.60, -1.75, 1.32)), (3.05, (-1.35, -1.45, 1.36)), (4, (-1.45, -1.35, 1.36))), S2((0, tuple(FIST + V((.06, 0, 0)))), (2.6, tuple(FIST + V((.0, 0, .03)))), (3.05, tuple(FIST + V((-.05, 0, .09))))), stepz(r, [(12, 30.), (13, 27.), (14, 24.), (15, 21.)]), S2((0, -3.), (2.9, -3.), (3.1, 4.), (4, 5.))
SLAM = (1, 2.1, 3.05, 4)
def s_steps(c, cam):
    sys.path.insert(1, os.path.join(HERE, '../dad-calling-end')); from scooter import scooter
    from common import Wrap
    world((.05, .07, .13), .16); st = stage(c); h = Actor('hero', c, **{**HERO, 'emit': 0.}); dad = Actor('dad', c, sc=1.06, tee=(.05, .2, .22), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=0.); bo = Actor('boun', c, sc=1.3, tee=(.03, .03, .04), shorts=(.03, .03, .04), pants=True, shoes=(.05, .05, .06), cap=(.02, .02, .026), emit=0.)
    for k, m in MATS.items():   # soaked: cloth and skin catch the light, that is what makes them sit in the rain
        if k[:4] in ('hero', 'dadB', 'dadt', 'dads', 'dadc', 'boun'): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .42; q['Specular IOR Level'].default_value = .45
    TP = mat('tape', (.95, .7, .36), .03); gd, gh, gd2 = Grip('dh', c, MATS['dadB'], wrap=TP), Grip('hh', c, MATS['heroB']), Grip('dh2', c, MATS['dadB']); gf = Grip('hf', c, MATS['heroB'], wrap=None); gf.fine(True); tp = Taped(dad, c); ph = dadphone(c, pic_call(), 'phA'); pm = dadphone(c, pic_msg(), 'phB'); sc_ = scooter(c, 6.); sc_((-6.75, .12, H), (0, 0, 0))
    MI = Mist(.10, low=(.55, .34), far=16.)
    idb = fid(); T2 = mat('tape2', (.48, .35, .18), .02); BN = 9; band = [new(tube(), TP if i % 2 else T2, c, idb) for i in range(BN)]; palm = [new(ball(), TP if i % 2 else T2, c, idb) for i in range(4)]; strip = Limb(9, TP, c, fid())
    # light: only what the picture shows. bulb over the door, neon, street lamp from behind, the door when it is open, the phone, the headlight of dad's scooter
    bulb = light('SPOT', tuple(LAMP - V((0, .02, .08))), (LAMP.x + .9, -.2, H), 0, WARM_, .035, c, 150, .5); ne = rect(light('AREA', (SIGN.x + .05, SIGN.y - .05, SIGN.z), (SIGN.x + .4, -2.2, 0), 0, RED, .5, c), 3.2, .4); nw = rect(light('AREA', (SIGN.x + .05, SIGN.y - .12, SIGN.z), (SIGN.x + .05, 3, SIGN.z), 0, RED, .5, c), 3.2, .3)
    back = light('SPOT', (POST.x - .45, POST.y + .15, POST.z - .3), (0, 0, H - .1), 0, COOL, .7, c, 80, .5); dl = light('AREA', (-1.5, Y1 - .1, H + 1.0), (-.7, -2, H + .3), 0, (1, .2, .16), .8, c); pl = light('POINT', (0, 0, -9), None, 0, (.5, .72, 1), .05, c); fill = light('AREA', (1.5, -7, 6), (0, 0, H), 0, (.5, .62, 1), 4, c); key = light('SPOT', (3.5, -1.5, H + 3.0), (0, 0, H - .1), 0, COOL, .10, c, 66, .5); low = light('AREA', (2.4, -2.2, .5), (.1, 0, H - .7), 0, (.45, .58, 1), 1.6, c); hd = light('SPOT', (-6.05, .12, H + .92), (0, 0, H + .9), 0, (1, .90, .70), .06, c, 50, 1.)
    for L in (back, dl, pl, fill, key, low, hd): L.visible_glossy = False
    st['post'][0].data.shadow_soft_size = .7
    secu = text('SECURITY', (0, 0, 0), .06, mat('sect', (.95, .93, .85), .25), c, FONT); secu.pass_index = 999; red = light('AREA', (-1.5, Y1 + 1.0, H + 1.88), (-1.5, Y1 + 1.0, H), 0, (1, .16, .14), .7, c); red.visible_glossy = False
    WS = gloss('wetline', (.50, .66, .84), .08); drops = [new(ball(), WS, c, 999) for _ in range(6)]; trail = [Limb(9, WS, c, 999) for _ in range(2)]
    def grip_(): b2 = Batch(c); sk = MATS['heroB']; P_ = [V((-.098, .02, -.105)), V((-.088, -.02, -.085)), V((-.05, -.03, -.055))]; b2.path(P_, .021, sk, 32); [b2.blob(tuple(q), .021, sk, 32) for q in P_]; b2.done(); [(b3.path([V((.07, .03, z)), V((.092, .004, z)), V((.082, -.02, z + .004))], .018, sk, 32), [b3.blob(q, .018, sk, 32) for q in ((.092, .004, z), (.082, -.02, z + .004))], b3.done()) for z in (-.115, -.073, -.031, .011) for b3 in (Batch(c),)]
    thumb = group(c, grip_, (0, 0, 0)); AWAY = (0, 0, -40); up = V((0, 0, H)); CALL = 80 * D
    def wrist(J, k, x):   # frame of a hand that closes round the wrist J[kh], from the side dad is on (x, height above the landing)
        w = V(J[k + 'h']); ax = (w - V(J[k + 'e'])).normalized(); sd = V((0, 1, 0)).cross(ax).normalized(); sd = sd if sd.dot(V((x[0], 0, H + x[1])) - w) > 0 else -sd; fr = ax.cross(sd).normalized(); return w, ax, sd, (fr if fr.y < 0 else -fr)
    def show(objs, on):
        for o in objs: o.hide_render = not on
    def upd(t, a):
        r = bi_(t); tick(a + 3); figs = {}; n = shot_at(r); p, hp, yaw, nh, fh = hero_at(r); nh = V((HUGX, -.21, 1.05 + .008 * math.sin(r * 5.3))) if n == 'hug' else nh; J = h.pose(p, (hp.x, hp.y), yaw, rz=H + hp.z, nh=tuple(nh + up), fh=tuple(fh + up), breath=0); figs['hero'] = h; W = V(J['nh']); q = dad_at(r); tape = n == 'tape'; grab = 0 if r < -1e-3 or r > 4.25 else 1 if r < 2 else 2; rest = 4.25 < r < 12 - 1e-3
        if q:
            dp, dh, dnh, dfh = q
            if grab: w, ax, sd, fr = wrist(J, 'n', (dh.x + .5, dh.z + .4)); dnh = w + sd * .105 + ax * .09 - up; two = w - ax * .13 + sd * .09 + V((0, .05, 0)) - up; dfh = V(dfh).lerp(two, K(r, (1.95, 0.), (2.1, 1.)))
            if grab and r > 4: k = K(r, (4, 0.), (4.25, 1.)); dnh = V(dnh).lerp(V(J['neck']) + V((.10, -.24, -.17)) - up, k); dfh = V(dfh).lerp(V(J['neck']) + V((.12, .16, -.28)) - up, k)
            if rest: pat = .05 * max(math.exp(-abs(r - q2) * 8) for q2 in (5, 6, 7, 9, 11)); dnh = V(J['neck']) + V((.10 + pat, -.24, -.17)) - up; dfh = V(J['neck']) + V((-.03 if n == 'hug' else .12, .16, -.28)) - up   # in the wide hug the far hand stays behind his back, else it is a loose ball beside him
            if tape:   # one full turn round the fist per beat, the yank lands on the beat
                rt = r - 4; ad = (W - V(J['ne'])).normalized(); e2 = V((0, 0, 1)); e2 = (e2 - ad * e2.dot(ad)).normalized(); e3 = ad.cross(e2); e3 = e3 if e3.y < 0 else -e3; m = min(max(rt - 8, 0), 2.86); fl = math.floor(m); f_ = m - fl; ph_ = 2 * PI * (fl + K(f_, (0, 0.), (.42, .30), (1, 1., 'i'))) + 2.2; prog = min(1, m / 2.86); hgt = -.155 + .235 * prog; off = K(rt, (10.7, 0.), (11.05, 1.)); cs, sn = math.cos(ph_), math.sin(ph_); st0 = W + ad * hgt + (e2 * cs + e3 * sn) * .072; dnh = W + ad * (hgt + .03) + (e2 * cs + e3 * sn) * (.20 + .05 * math.exp(-f_ * 5)) + V((-.05, 0, .02)) + V((-.40, -.05, -.42)) * off - up; dfh = W - ad * .10 - e2 * .115 + V((0, .02, 0)) - up
            dJ = dad.pose(dp, (dh.x, dh.y), 0, rz=H + dh.z, nh=tuple(V(dnh) + up), fh=tuple(V(dfh) + up), breath=0); figs['dad'] = dad
        else: dJ = dad.pose(P(), (0, 0), 0, rz=-40)
        bz = r < -12
        if bz: bh, bl, by_, byw, bn, bf = boun_at(r); bJ = bo.pose(P(lean=bl, nk=-4), (bh[0], by_), byw, rz=H + bh[1], nh=tuple(bn + up), fh=tuple(bf + up), breath=0); u_ = (V(bJ['neck']) - V(bJ['hip'])).normalized(); f_ = V((math.cos(byw), math.sin(byw), 0)); sd_ = f_.cross(u_).normalized(); sd_ = sd_ if sd_.x > 0 else -sd_; nrm = sd_.cross(u_); secu.location = V(bJ['hip']).lerp(V(bJ['neck']), .62) + nrm * .185 if nrm.y < 0 else V(AWAY); secu.rotation_euler = Matrix((sd_, u_, nrm)).transposed().to_euler()
        else: bJ = bo.pose(P(), (0, 0), 0, rz=-40); secu.location = AWAY
        # hands with fingers wherever a hand is the story
        reach = -1 - 1e-3 <= r < -1e-3; show(gd.objs, grab or rest or reach or tape); show(gh.objs, grab or reach or n in ('above', 'hug')); show(gd2.objs, grab == 2 or tape); show(gf.objs, tape); [g.fine(n in ('reach', 'grab', 'heave', 'hug') and (g is not gd or 1)) for g in (gd, gh, gd2)]
        h.hand['n'].hide_render = bool(grab or reach or n in ('above', 'hug') or tape); dad.hand['n'].hide_render = bool(grab or rest or reach or tape); dad.hand['f'].hide_render = grab == 2 or tape; dw = V(dJ['nh'])
        if reach or n == 'above':
            x1 = (W - V(J['ne'])).normalized(); s1 = V((0, 1, 0)).cross(x1).normalized(); gh.wrap(W + x1 * .12, s1, V((0, 1, 0)), V((0, -1, 0)), .05, W, K(r, (-1, .0), (-.1, .12)), tip=x1)
            if reach: x2 = (dw - V(dJ['ne'])).normalized(); s2 = V((0, 1, 0)).cross(x2).normalized(); gd.wrap(dw + x2 * .12, s2, V((0, 1, 0)), V((0, -1, 0)), .05, dw, K(r, (-1, 0.), (-.1, .1)), tip=x2)
        if grab:
            ad = (V(dJ['ne']) - dw).normalized(); gd.wrap(w, ax, sd, fr, .054, dw, K(r, (0, .8), (.05, 1.)), tip=-ax); s2 = (-sd + ad * sd.dot(ad)).normalized(); f2 = ad.cross(s2).normalized(); f2 = f2 if f2.y < 0 else -f2; gh.wrap(dw + ad * .06, ad, s2, f2, .079, w + ax * .02, K(r, (.05, .35), (.3, 1.)), tip=ax)
            if grab == 2: gd2.wrap(w - ax * .14, ax, sd, fr, .054, V(dJ['fh']), 1, tip=-ax)
        if rest: fw = (dw - V(dJ['ne'])).normalized(); fw = (fw * .5 + V((.8, .25, -.1))).normalized(); gd.lay(dw + fw * .05 + V((0, -.01, 0)), fw, (.25, -1, 0), dw, curl=.5)
        if n == 'hug': f3 = (W - V(J['ne'])).normalized(); f3 = (f3 * .5 + V((-.8, -.05, .12))).normalized(); gh.lay(W + f3 * .05 + V((0, -.01, 0)), f3, (-.25, -1, 0), W, curl=.5)   # his open hand holds on to dad's shirt
        tp.put(dw, (V(dJ['ne']) - dw).normalized(), V(dJ['ne']), V(dJ['ns']), r)
        cnt = 0
        if tape:
            cl = K(rt, (10.95, .55), (11.04, 1.08, 'o')); gf.wrap(W + ad * .085 - e2 * .055, V((0, -1, 0)), e2, ad, .026, W, cl, tip=ad); sx = (st0 - V(dJ['nh'])).normalized(); gd.wrap(dw + V((.05, 0, .01)), sx, V((-sx.z, 0, sx.x)), V((0, -1, 0)), .012, dw, 1, tip=sx); gd2.lay(V(dJ['fh']) - ad * .055, -ad, -e2, V(dJ['fh']), curl=-.5); cnt = prog * (BN + 4)
            for i, o in enumerate(band): a0 = W + ad * (-.17 + .022 * i); tl = e2 * (.0015 if i % 2 else -.0015); along(o, a0 - tl, a0 + ad * .0262 + tl, .0635 + .003 * (i % 2)); o.hide_render = i > cnt
            for i, o in enumerate(palm): o.matrix_world = Matrix.Translation(W + ad * (.030 + .021 * i) + e2 * .004) @ Matrix((ad, e3, e2)).transposed().to_4x4() @ Matrix.Diagonal((.0165, .098 - .003 * abs(i - 1), .066 - .002 * (i % 2), 1)); o.hide_render = BN + i > cnt
            tp.tail.o.hide_render = True; end = dw; mid = st0.lerp(end, .5) - V((0, 0, .03)); strip.put([st0.lerp(mid, i / 4) if i <= 4 else mid.lerp(end, (i - 4) / 4) for i in range(9)], .012); strip.o.hide_render = off > .3
        else: show(band + palm + [strip.o], False); tp.tail.o.hide_render = False
        [setattr(o, 'location', AWAY) for o in drops]; show([L.o for L in trail], n in ('tears', 'hug') and r > 5.8)
        if n in ('tears', 'hug') and r > 5:   # they run down his cheek one after the other and drip on dad's sleeve
            hd_ = V(J['head']); R_ = .158
            on_ = lambda th, al, k=1.: hd_ + V((math.sin(th) * math.sin(al), -math.sin(th) * math.cos(al), math.cos(th))) * R_ * k
            for j, al in enumerate((-.80, -.22)):
                full = K(r, (5.6 + .7 * j, 0.), (7.6 + .7 * j, 1.))
                trail[j].put([on_(1.50 + 1.0 * max(.02, full) * i / 8, al + .035 * math.sin(max(.02, full) * i / 8 * 7 + j), .992) for i in range(9)], .0050)
            for i in range(6):
                al = (-.80, -.22)[i % 2]; v = r - 5.6 - .7 * (i % 2) - (i // 2) * 1.35
                if v < 0: continue
                v %= 4.05; th = K(v, (0, 1.50), (.5, 1.66), (1.7, 2.52, 'i')); f9 = th - 1.5; o = drops[i]
                if v < 1.7: o.location = on_(th, al + .035 * math.sin(f9 * 7 + i % 2)); o.scale = (.0105, .009, .019)
                elif v < 2.3: o.location = on_(2.52, al) - V((0, 0, 4.9 * ((v - 1.7) * .508) ** 2)); o.scale = (.009, .009, .016)
        # the phone: rings in his hand while he kneels, the message stays on, it drops when he gets up
        buzz = math.sin(t * 150) * ((t * 1.25) % 1 < .55) * (r < -8.25); ring = r < -8 - 1e-3; on = -10.4 < r < -6 - 1e-3
        fa = V(J['nh']) - V(J['ne']); an = math.atan2(fa.x, fa.z); q3 = an - CALL; pp = V(J['nh']) + Matrix.Rotation(q3, 3, 'Y') @ V((.07, -.075, .115)) + V((.003 * buzz, 0, 0)); rot = (-6 * D, 4 * D + q3, 0.)
        ph(pp if on and ring else AWAY, rot); pm(pp if on and not ring else AWAY, rot); thumb(pp if on else AWAY, rot)
        o_ = K(r, (-13.1, 105.), (-12.05, 0., 'i')); st['leaf']((-1.99, Y1 - .1, H), (0, 0, -(o_ + 3 * math.exp(-(r + 12) * 5) * math.sin((r + 12) * 14) * (r > -12)) * D)); MATS['inside'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .75 * min(1, o_ / 30)
        bt = 1 + .7 * max([math.exp(-(r - q) * 4) * (r >= q) for q in range(-14, 17) if not -5 < q < 0] + [0]); quiet = K(r, (-4.8, 1.), (-4.1, .62), (-.05, .55), (0., 1., 'l')); go = K(r, (-4.6, 0.), (-3.8, .7), (0, 1.)); beam = K(r, (-6.35, 0.), (-5.95, 1.)) * K(r, (4.6, 1.), (5, .6))
        bulb.data.energy = 260; ne.data.energy = 60 * bt * quiet; nw.data.energy = 24 * bt * quiet; back.data.energy = 1150; dl.data.energy = 60 * min(1, o_ / 60); red.data.energy = 26 * min(1, o_ / 30); fill.data.energy = 14 * (.6 + .4 * quiet); st['post'][0].data.energy = 260; st['neon'].b.inputs['Emission Strength'].default_value = 2.7 * (.75 + .25 * quiet) * (.75 + .25 * bt); key.data.energy = 230 + 330 * go; low.data.energy = 5 + 9 * go; hd.data.energy = (1700 if n == "run" else 1100) * beam * (.94 + .06 * math.sin(t * 40))
        try: sc_.lamp.default_value = 9 * beam
        except AttributeError: pass
        loc, tg, fv, ro = cam_at(r, pp - up); loc, tg = V(loc) + up, V(tg) + up; PQ = st['post'][1]; HL = V((-6.02, .12, H + .92)); W3 = [(LAMP, WARM_, 1.5), (SIGN + V((-.6, -.2, 0)), RED, .8 * bt), (SIGN + V((.8, -.2, 0)), RED, .8 * bt), (PQ, COOL, 3.4), (V((.4, 1.5, H + 1.6)), COOL, 1.1), (V((1.2, .8, H - 1.6)), COOL, .8)] + ([(V((-1.5, .9, H + 1)), (1, .25, .2), .9)] if o_ > 20 else []) + ([(pp, (.5, .72, 1), .1)] if on else []) + ([(V((x, 0, H + .9)), (1, .88, .66), 1.5 * beam) for x in (-5, -3.4, -1.8, -.4)] if beam > .1 else [])
        sm = Storm(W3, floor, n=3300, box=(-7.5, 5.5, -4.5, 5), top=H + 6.); bodies = [(J['head'], .16), (J['ns'], .08)] + ([(dJ['head'], .175), (dJ['fs'], .09)] if q else []) + ([(bJ['head'], .2)] if bz else []); sh = []
        def hit(r0, p_, k):
            age = (R.act(t) - R.act(b(r0))) if r0 < -.5 else t - b(r0)
            if 0 <= age < .42 and shot_at(r0 + .001) == n or 0 <= age < .42 and r0 == 0: sh.append((V(p_) + up, age + .02, k * (1 - age / .45)))
        hit(-13.05, (-.5, -.1, .04), 1.3); hit(-12.7, (-.1, -.1, .04), .5); hit(-4.55, (.02, -.09, .03), .8); hit(0, tuple(W - up), 1.2); hit(1, (.06, -.05, -.9), 1.3); hit(4, (-.5, -.1, 1.1), .9); hit(3.3, (.0, -.1, .02), .6); [hit(q4 / 2, (dad_at(q4 / 2)[1].x + .2, -.1, .02), .5) for q4 in (-6, -5, -4)]; [hit(q4, tuple(W - up), .25) for q4 in (12, 13, 14, 15)]
        spd = 1. if t < 2 / 30 else max(0., min(1., (R.act(t) - R.act(t - 1 / 30)) * 30)); pre = [sm.depth, MI.grab]; rain = lambda path: sm.paint(path, a + 3, loc, bodies, shock=sh, speed=spd)
        LA = [source(LAMP - V((0, 0, .1)), WARM_, .34, to=(LAMP.x + .3, LAMP.y - .25, 0), ang=120, reach=5), source((PQ.x - .1, PQ.y - .1, PQ.z), COOL, .45, reach=8), source((3.5, -1.5, H + 3.0), COOL, .07, to=(0, 0, H - .1), ang=62, reach=9)] + [source(SIGN + V((x, -.1, 0)), RED, .20 * bt * quiet, reach=4) for x in (-1.2, -.4, .4, 1.2)]
        if beam > .02: LA.append(source((-6.02, .12, H + .92), (1, .86, .60), 4.2 * beam, to=(0, 0, H + .9), ang=34, reach=12, core=.9, soft=.9))
        if on: LA.append(source(pp + V((-.06, -.08, .05)), (.42, .62, 1), .006, reach=1.2))
        if o_ > 3: LA.append(source((-1.5, Y1 - .15, H + 1.1), (1, .10, .09), .4 * min(1, o_ / 60), to=(-.9, -2.5, H + .3), ang=100, reach=4))
        halos = []; body = capsules(J) + (capsules(dJ, 1.06) if q else []) + (capsules(bJ, 1.3) if bz else [])
        blur = dict(call=9., msg=16., hug=2., tape=14., tears=12., heel=6., grab=5., run=4., reach=4.).get(n, 1.2); focus = (loc - V((tg.x, -.1, tg.z))).length + .8
        caps = pop('GET OUT.', (.5, .84), 1.5, t, b(-13.7), b(-12.05)) + pop("I CAN'T ANSWER.", (.5, .085), 1.4, t, b(-9.7), b(-8.05)) + pop('"SON!"', (.5, .895), 2.0, t, b(-2.95), b(-1.3)) + (words.lines(t) if os.environ.get('WORDS') else [])   # the hug's words go on after the render: words.py
        def edit(path):
            import impact; impact.apply(path, r, proj(W), S['W'])
        shake = kick(t, [b(0)], .07, 19, 7) + kick(t, [b(1), b(4)], .06, 17, 8) + kick(t, [b(2.1), b(3.1)], .03, 17, 9) + kick(t, [b(-13.05)], .05) + kick(t, [b(-12)], .02)
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=ro, sub=[m for _, m in SH].index(n), caps=caps, shake=shake, air=dict(halos=halos, focus=focus, blur=blur, top=.8, sat=1.0, gain=1.0), pre=pre, post=[lambda p: MI.paint(p, t, LA, body), rain, edit], figs=figs, travel=n != 'run', whip_max=45 if n == 'run' else 400)
    return upd
def legs(hip, nf, ff, yaw, sc):
    """thigh, knee and foot angles that put both ankles on their world places (x, height above the landing, pitch). A planted sole lies flat; only when the shin leans far does the heel come up"""
    o = {}; s = 1 if math.cos(yaw) >= 0 else -1; k_ = max(.05, abs(math.cos(yaw))); A, B = .42 * sc, .39 * sc
    for k, q in (('n', nf), ('f', ff)):
        x, z = q[:2]; pit = q[2] if len(q) > 2 else 0.; dx, dz0 = (x - hip[0]) * s * k_, z + .062 * sc - hip[1]; heel = 0.
        for _ in range(4):
            pt = pit + heel; dz = dz0 + max(0, -math.sin(pt * D)) * .13 * sc + max(0, math.sin(pt * D)) * .03 * sc; fx = dx + (.13 * sc * (1 - math.cos(pt * D)) if pt < 0 else 0)
            L = min(math.hypot(fx, dz), (A + B) * .9985); ph = math.atan2(fx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; sh = (th - kn) / D; heel = heel * .5 + .5 * min(0., (sh + 34) * 1.1)
        o[k + 'th'], o[k + 'kn'], o[k + 'toe'] = th / D, kn / D, pt
    return o
def steps(r, x0, S_, slide=None, h=.12):
    """one foot: planted at x0, then for each (lifts, lands, x, z) an arc to the next place. slide = (from, to, metres): it skids while it carries weight"""
    x, z, p = x0, 0., 0.
    for a, b1, x1, z1 in S_:
        if r >= b1: x, z = x1, z1
        elif r > a: w = (r - a) / (b1 - a); e = ss(w); x, z = x + (x1 - x) * e, z + (z1 - z) * e + h * math.sin(math.pi * w); p = -30 * math.sin(2 * math.pi * w) if w < .5 else -13 * math.sin(2 * math.pi * w); break
        else: break
    if slide and r > slide[0] and x == S_[-2][2]: x += slide[2] * (1 - (1 - min(1, (r - slide[0]) / (slide[1] - slide[0]))) ** 2)
    return (x, z, p)
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(b(float(v)) * 30) / 30) for v in q[8:].split(','))]
R = Reel(__file__, {'steps': s_steps}, max_smear=.0)
if __name__ == '__main__': R.main()
