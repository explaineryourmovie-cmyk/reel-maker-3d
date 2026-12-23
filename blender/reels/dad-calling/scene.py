"""DAD CALLING, the hand grab, round 2 (2026-12-23). Every step has a cause: the bouncer throws him out of CLUB 24 -> his phone rings, it is dad -> he is too ashamed and declines -> dad, who was calling from right behind the door, says "SON?" ->
he spins round, backs away, his heel slips off the wet top step -> he falls backwards down the stairs -> dad runs and grabs his wrist ON THE DROP -> two hard pulls against his whole weight -> into dad's arms.
One camera, zero cuts. Everything is keyed in beats: r = beats, 0 = the drop. Feet are placed in the world and the legs follow (legs()), so nobody slides. x to the right, heights count from the landing.
stills: python3 scene.py --beats=-13.5,-9,-4.5,.2 --rs 1 --spp 4 --out /tmp/s    the approved key pictures: v1_rejected/stills_round2.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get('KIT') or os.path.join(HERE, '../../tools')
sys.path.insert(0, KIT)
from reelkit import *
from lightkit import *
from rich import *
from wetkit import Storm, wetstone, tick
from handkit import Grip, Taped
DROP = 213 / 30; b = lambda r: DROP + r * .508; bi_ = lambda t: (t - DROP) / .508
H = 1.33; RUN, N = .34, 7; RISE = H / N; Y0, Y1 = -1.0, 1.2   # landing height, steps going down to the right from x = 0, street at 0
LAMP = V((-2.3, .72, H + 2.42)); SIGN = V((-.52, 1.04, H + 2.86)); POST = V((4.3, .75, 3.9))
RED, WARM_, COOL = (1, .09, .14), (1, .66, .34), (.56, .72, 1); PI = math.pi
def floor(x, y):
    if y > Y1 - .05 and x < 3.3: return None
    if y < Y0 or x > RUN * N: return 0.
    return H if x < 0 else H - RISE * (int(x / RUN) + 1)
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
    for k in range(6):
        x = -7.0 + (.27 if k % 2 else 0)
        while x < RUN * N - .1:
            w = rn.uniform(.42, .62); z = .01 + hh * (k + .5); top = H - .075 if x + w < .02 else H - RISE * (math.floor(min(x + w, RUN * N - .01) / RUN) + 1) - .055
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
    b_ = Batch(c, 20); [b_.box(q, w_, BR, r=.004) for q, w_ in (((-4.64, Y1 + .5, 5.0), (5.32, 1, 10.0)), ((1.14, Y1 + .5, 5.0), (4.32, 1, 10.0)), ((-1.5, Y1 + .5, (H + 1.96 + 10) / 2), (.96, 1, 10 - H - 1.96)), ((-1.5, Y1 + .5, H / 2 - .01), (.96, 1, H - .02)))]; b_.box((-4.67, Y1 - .03, H + .12), (5.26, .07, .24), DK); b_.box((1.17, Y1 - .03, H + .12), (4.26, .07, .24), DK); b_.box((-2.0, Y1 - .05, H + 4.5), (10.7, .16, .12), DK); b_.box((-2.0, Y1 - .03, H + 4.36), (10.62, .09, .07), DK)
    for i in range(5):   # dark upstairs windows
        x = -5.4 + i * 1.85; b_.box((x, Y1 - .01, H + 5.6), (.8, .06, 1.3), gloss('wdark', (.012, .016, .03), .06)); [b_.box((x + q, Y1 - .05, H + 5.6), (.05, .07, 1.36), DK) for q in (-.42, 0, .42)]; [b_.box((x, Y1 - .05, H + q), (.9, .09, .06), DK) for q in (4.94, 5.6, 6.27)]
    b_.tube((1.55, Y1 - .09, .1), (1.55, Y1 - .09, 9.5), .055, IR, 12); [b_.tube((1.55, Y1 - .09, z), (1.55, Y1 - .09, z + .07), .072, IR, 12) for z in (1.6, 3.4, 5.2)]; b_.box((-4.3, Y1 - .12, H + 2.2), (.5, .22, .7), metal('acm', (.2, .21, .23), .45, .5)); b_.path([V((-4.3, Y1 - .06, H + 2.55)), V((-4.3, Y1 - .06, H + 3.6)), V((SIGN.x - 1.3, Y1 - .06, H + 3.6))], .018, IR); b_.done()
    # landing and steps
    b_ = Batch(c, 5); b_.box((-3.55, (Y0 + Y1) / 2, H / 2 - .03), (7.1, Y1 - Y0 - .02, H - .06), SW_, r=.01); b_.box((-3.54, (Y0 + Y1) / 2 - .02, H - .035), (7.16, Y1 - Y0 + .04, .07), ST, r=.014)
    for i in range(N - 1): z = H - RISE * (i + 1); x = RUN * (i + .5); b_.box((x, (Y0 + Y1) / 2, z / 2 - .02), (RUN, Y1 - Y0 - .02, z - .04), SW_, r=.006); b_.box((x + .012, (Y0 + Y1) / 2 - .015, z - .024), (RUN + .035, Y1 - Y0 + .03, .048), ST, r=.012)
    b_.done()
    b_ = Batch(c); zt = lambda x: H - max(0, x) * RISE / RUN   # hand rail on the wall side
    for x in (-.02, 1.02, 2.05): b_.tube((x, Y1 - .16, zt(x) - .1), (x, Y1 - .16, zt(x) + .86), .02, IR, 10)
    b_.path([V((-.25, Y1 - .16, H + .86)), V((-.02, Y1 - .16, H + .86)), V((2.05, Y1 - .16, zt(2.05) + .86)), V((2.3, Y1 - .16, zt(2.05) + .8))], .026, IR, 12); b_.done()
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
# ---------- who is where, in beats ----------
def hero_at(r):
    hip = Sp(r, (-13.98, (-1.12, .81)), (-13, (-.84, .775)), (-12.2, (-.52, .81)), (-11.2, (-.33, .85)), (-10.6, (-.365, .862)), (-6.2, (-.36, .862)), (-5.5, (-.24, .85)), (-4.5, (.10, .815)), (-3.5, (.20, .71)), (-2.2, (.38, .58)), (0, (.50, .46)), (.25, (.56, .385)), (.6, (.52, .43)), (.85, (.52, .43)), (1.15, (.36, .60)), (1.5, (.42, .555)), (1.85, (.42, .55)), (2.25, (.08, .80)), (2.65, (-.09, .855)), (3.0, (-.22, .845)), (3.4, (-.235, .858)), (9, (-.235, .858)))
    lean = Sp(r, (-13.98, 22.), (-13.1, 40.), (-12.3, 32.), (-11.4, 16.), (-10.9, -5.), (-10.3, 7.), (-7, 9.), (-6.1, 6.), (-5.7, 0.), (-5.2, -3.), (-4.5, -20.), (-3.4, -32.), (-2.2, -46.), (0, -58.), (.25, -65.), (.6, -56.), (.85, -56.), (1.15, -38.), (1.5, -45.), (1.85, -45.), (2.25, -4.), (2.65, 13.), (3.0, 21.), (3.4, 15.), (9, 15.))
    nk = Sp(r, (-13.98, -30.), (-13, -34.), (-12, -14.), (-11, 8.), (-10.2, 10.), (-9.4, 26.), (-7, 28.), (-6.2, 22.), (-5.85, -8.), (-5.2, 2.), (-4.5, 14.), (-2.2, 18.), (0, 26.), (.12, 8.), (.35, 34.), (.85, 20.), (1.1, 6.), (1.4, 28.), (1.85, 16.), (2.2, 2.), (3, 16.), (3.5, 24.), (9, 26.))
    yaw = K(r, (-6.0, 0.), (-5.35, PI, 's'))   # he spins round at "SON?"
    nf = steps(r, -1.0, [(-13.5, -12.95, -.68, 0), (-12.2, -11.65, -.27, 0), (-5.95, -5.6, -.30, 0), (-5.2, -4.62, .125, 0)]); ff = steps(r, -1.36, [(-14.2, -13.55, -1.0, 0), (-13.0, -12.35, -.46, 0), (-11.55, -11.1, -.44, 0), (-5.75, -5.3, -.16, 0)])
    if r > -4.5: nf = Sp(r, (-4.5, (.125, 0., 0.)), (-4.1, (.20, .01, 24.)), (-3.6, (.25, -.10, 14.)), (-3.2, (.25, -RISE, 0.)), (-3, (.25, -RISE, 0.)), (-1, (.25, -RISE, 9.)), (0, (.25, -RISE, 14.)), (.25, (.25, -RISE, 22.)), (1.15, (.25, -RISE, 0.)), (1.9, (.24, -RISE, 0.)), (2.1, (.12, .07, -14.)), (2.35, (-.02, 0., 0.)), (2.62, (-.03, 0., 0.)), (2.8, (-.10, .05, -10.)), (3.0, (-.15, 0., 0.)), (9, (-.15, 0., 0.)))
    if r > -4.5: ff = Sp(r, (-4.5, (-.16, 0., 0.)), (-3.4, (-.15, .03, 12.)), (-2.2, (-.14, .16, 26.)), (-.8, (-.07, .06, 20.)), (0, (-.045, .02, 16.)), (.3, (-.045, .0, 14.)), (1.1, (-.045, 0., 0.)), (2.2, (-.045, 0., 0.)), (2.4, (-.18, .08, -14.)), (2.65, (-.33, 0., 0.)), (9, (-.33, 0., 0.)))
    o = lambda *k: V(hip3) + V(Sp(r, *k)); hip3 = (hip[0], 0, hip[1]); shiver = .006 * math.sin(r * 23) * (-11 < r < -6)
    N_ = [(-13.98, (.44, -.18, .36)), (-13.1, (.52, -.16, .5)), (-12.2, (.36, -.22, .58)), (-11.4, (.3, -.28, .22)), (-10.7, (.12, -.26, -.03)), (-9.7, (.34, -.36, .25)), (-7.0, (.34, -.36, .26)), (-6.3, (.16, -.26, .02)), (-5.7, (-.02, -.26, .04)), (-5.2, (-.24, -.3, .2)), (-4.5, (-.44, -.26, .34)), (-3.4, (-.32, -.16, .66)), (-2.2, (-.10, -.1, .80)), (-1, (-.07, -.06, .70)), (0, (-.08, -.06, .59))]
    F_ = [(-13.98, (-.3, .16, .3)), (-13.1, (-.42, .15, .55)), (-12.4, (-.22, .16, .34)), (-12.0, (.12, .16, .02)), (-11.5, (.38, .16, .28)), (-10.9, (.2, .16, .2)), (-10.2, (.0, .16, .0)), (-6.2, (.0, .16, .0)), (-5.7, (.02, .2, .02)), (-5.2, (.1, .2, .2)), (-4.5, (.35, .2, .45)), (-3.4, (.62, .24, .60)), (-2.2, (.9, .3, .5)), (0, (.88, .3, .26)), (.25, (.74, .3, -.12)), (.7, (.72, .28, .0)), (1.15, (.70, .28, .2)), (1.5, (.72, .28, .0)), (2.1, (.42, .22, .22)), (2.4, (.05, .24, .0)), (2.72, (-.38, .24, .3)), (3.05, (-.68, .24, .30)), (9, (-.70, .24, .29))]
    if r < 0: nh = o(*N_) + V((0, 0, shiver))
    else: nh = V(Sp(r, (0, (.42, -.06, 1.05)), (.08, (.455, -.06, 1.0)), (.25, (.50, -.06, .93)), (.6, (.45, -.06, 1.0)), (.85, (.45, -.06, 1.0)), (1.15, (.16, -.06, 1.14)), (1.5, (.24, -.06, 1.08)), (1.85, (.25, -.06, 1.07)), (2.25, (-.16, -.08, 1.2)), (2.65, (-.42, -.1, 1.02)), (3.05, (-.62, -.05, .95)), (3.4, (-.68, -.05, .97)), (9, (-.68, -.05, .98))))
    return hip, lean, nk, yaw, nf, ff, nh, o(*F_)
def dad_at(r):
    hip = Sp(r, (-13.98, (-2.62, .90)), (-9.6, (-2.62, .90)), (-8.6, (-2.15, .895)), (-7.6, (-1.74, .90)), (-6.2, (-1.72, .90)), (-4.6, (-1.70, .885)), (-4.0, (-1.60, .82)), (-3, (-1.28, .85)), (-2, (-.95, .82)), (-1, (-.70, .82)), (0, (-.54, .81)), (.25, (-.40, .74)), (.6, (-.38, .66)), (.85, (-.40, .61)), (1.15, (-.29, .66)), (1.5, (-.26, .62)), (1.85, (-.27, .58)), (2.25, (-.58, .70)), (2.65, (-.80, .83)), (3.05, (-.88, .87)), (3.5, (-.80, .885)), (9, (-.80, .885)))
    lean = Sp(r, (-13.98, 4.), (-9.6, 4.), (-8.6, 9.), (-7.5, 4.), (-6.4, 5.), (-6.0, 13.), (-4.7, 8.), (-3.9, 27.), (-2.2, 40.), (-1, 46.), (0, 50.), (.25, 55.), (.6, 35.), (.85, 35.), (1.15, -17.), (1.5, -4.), (1.85, 5.), (2.25, -25.), (2.65, -9.), (3.05, -9.), (3.5, 9.), (9, 9.))
    nk = Sp(r, (-13.98, 4.), (-9.6, 6.), (-7, 4.), (-6.7, 18.), (-6.2, -8.), (-4.6, 2.), (-3.8, -18.), (0, -20.), (.25, -24.), (.7, 4.), (1.15, 20.), (1.5, 6.), (2.2, 24.), (3, 10.), (3.6, 16.), (9, 18.))
    y = K(r, (-9.4, .58), (-7.6, .5), (-4.4, .46), (-2.0, .06), (2.5, .06), (3.1, .0))
    nf = steps(r, -2.56, [(-9.5, -8.85, -2.02, 0), (-8.2, -7.6, -1.64, 0), (-3.7, -1.5, -.27, 0), (2.38, 2.75, -.74, 0)], slide=(0, .32, .07)); ff = steps(r, -2.70, [(-8.9, -8.2, -1.86, 0), (-4.5, -3.3, -1.12, 0), (-1.5, -.35, -.95, 0), (.32, .72, -.56, 0), (2.0, 2.36, -1.0, 0)])
    ho = V((hip[0], y, hip[1])); N_ = Sp(r, (-13.98, (.10, -.27, .585)), (-7, (.10, -.27, .585)), (-6.3, (.27, -.3, .1)), (-5.9, (.44, -.24, .32)), (-4.6, (.38, -.22, .22)), (-3.4, (.05, -.2, .08)), (-2.2, (.72, -.16, .34)), (-1.0, (.62, -.12, .24)), (0, (.8, -.1, .3)))
    F_ = Sp(r, (-13.98, (-.10, .15, .1)), (-6.4, (-.10, .15, .1)), (-5.9, (.1, .15, .2)), (-4.6, (.0, .15, .1)), (-3.3, (.42, .15, .36)), (-2, (-.3, .15, .22)), (0, (-.34, .18, .16)), (.12, (.0, .17, -.06)), (.3, (.34, .16, -.12)))
    return hip, lean, nk, y, nf, ff, ho + V(N_), ho + V(F_)
def boun_at(r):
    x = Sp(r, (-13.98, -1.78), (-13.1, -1.36), (-12.6, -1.38), (-12.1, -1.46), (-11.3, -1.5), (-10, -1.5)); y = K(r, (-13.98, .3), (-13.1, .16), (-12.4, .2), (-11.35, .85), (-10.1, 2.6)); yaw = K(r, (-12.5, 0.), (-11.7, 1.35)); lean = Sp(r, (-13.98, 10.), (-13.1, 27.), (-12.5, 12.), (-12.0, 5.), (-11.35, 44.), (-9.5, 44.))
    nf = steps(r, -1.75, [(-14.1, -13.5, -1.12, 0), (-12.4, -11.95, -1.42, 0), (-11.5, -11.1, -1.48, 0)]); ff = steps(r, -2.02, [(-12.8, -12.3, -1.6, 0), (-11.95, -11.55, -1.54, 0)]); go = math.sin((r + 12.1) * 7.4) * (-12.1 < r < -9.9); nf = (nf[0], nf[1] + .11 * max(0, go), nf[2] - 24 * max(0, go)); ff = (ff[0], ff[1] + .11 * max(0, -go), ff[2] - 24 * max(0, -go)); h_ = V((x, y, 1.05 - .2 * K(r, (-11.9, 0.), (-11.35, 1.)))); k = K(r, (-12.9, 1.), (-12.2, 0.)); push = K(r, (-13.98, .45), (-13.15, 1., 'i'))
    hz = K(r, (-13.98, 1.05), (-13.1, .99), (-12.3, 1.09), (-12.0, 1.09), (-11.35, .97)); return (x, hz), lean, y, yaw, nf, ff, h_ + V(mix((.12, -.25, -.02), (.5 + .42 * push, -.28, .34), k)), h_ + V(mix((-.12, .2, -.02), (.48 + .42 * push, -.06, .26), k))
HUG = (-.2, -.26, 1.19)   # dad's taped hand on his son's back, measured by --hug
def cam_at(r):
    L = Sp(r, (-13.98, (.9, -8.4, 3.3)), (-12.2, (1.15, -7.1, 2.75)), (-10.4, (1.5, -3.9, 1.75)), (-9.0, (1.5, -2.38, 1.41)), (-7.3, (1.40, -2.18, 1.36)), (-6.0, (1.15, -2.55, .95)), (-4.95, (.96, -2.35, .36)), (-4.35, (1.0, -2.3, .26)), (-3.4, (1.7, -3.2, .02)), (-2.2, (2.15, -4.1, .18)), (-1.0, (1.55, -3.3, .55)), (0, (.8, -2.7, .78)), (.3, (.86, -3.0, .72)), (1, (1.0, -4.7, .5)), (2, (.7, -5.3, .55)), (3, (.62, -5.1, 1.05)), (4, (.7, -4.7, 1.3)), (5.2, (.55, -3.7, 1.42)), (6.2, (.16, -2.1, 1.36)), (7.1, (-.06, -1.15, 1.3)))
    T = Sp(r, (-13.98, (-.72, 0, .42)), (-12.2, (-.52, 0, .66)), (-10.4, (-.42, -.12, 1.06)), (-9.0, (-.36, -.2, 1.2)), (-7.3, (-.33, -.2, 1.2)), (-6.0, (-.28, -.1, .72)), (-4.95, (-.02, 0, .17)), (-4.35, (.05, 0, .16)), (-3.4, (.12, 0, .48)), (-2.2, (.14, 0, .76)), (-1.0, (.33, -.06, 1.02)), (0, (.36, -.06, 1.06)), (.3, (.40, -.06, .97)), (1, (.10, 0, .92)), (2, (-.02, 0, .98)), (3, (-.36, 0, 1.06)), (4, (-.46, 0, 1.02)), (5.2, (-.42, -.05, 1.14)), (6.2, HUG), (7.1, HUG))
    f = Sp(r, (-13.98, 50.), (-12.2, 45.), (-10.4, 36.), (-9.0, 31.), (-7.3, 29.), (-6.0, 36.), (-4.95, 25.), (-4.35, 24.), (-3.4, 41.), (-2.2, 46.), (-1.0, 32.), (0, 22.)) if r < 0 else Sp(r, (0, 22.), (.1, 20.), (.35, 33.), (1, 44.), (2, 46.), (3, 38.), (4, 33.), (5.2, 28.), (6.2, 23.), (7.1, 21.))
    ro = Sp(r, (-6.4, 0.), (-4.9, -5.), (-3.4, -6.), (-2.2, -7.), (0, -9.)) if r < 0 else Sp(r, (0, -9.), (.12, -12.), (.4, 3.), (1, 5.), (1.9, 3.), (2.3, -4.), (3, -1.), (4, 0.), (7.1, 0.))
    for q, k in ((1, .07), (2, .09), (3, .05), (4, .035), (5, .02), (6, .02)): f *= 1 - k * math.exp(-(r - q) * 6) * (r >= q)
    for q in (-4, -3, -2, -1): f *= 1 - .022 * math.exp(-(r - q) * 6) * (r >= q)   # the heartbeat is in the lens too
    return L, T, f, ro
def s_steps(c, cam):
    world((.05, .07, .13), .5); st = stage(c); h = Actor('hero', c, **{**HERO, 'emit': .03}); dad = Actor('dad', c, sc=1.06, tee=(.05, .2, .22), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=.03); bo = Actor('boun', c, sc=1.3, tee=(.03, .03, .04), shorts=(.03, .03, .04), pants=True, shoes=(.05, .05, .06), cap=(.02, .02, .026), emit=.02)
    for k, m in MATS.items():   # soaked: cloth and skin catch the light, that is what makes them sit in the rain
        if k[:4] in ('hero', 'dadB', 'dadt', 'dads', 'dadc', 'boun'): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .42; q['Specular IOR Level'].default_value = .45
    gd, gh, gd2 = Grip('dh', c, MATS['dadB'], wrap=mat('tape', (.95, .7, .36), .03)), Grip('hh', c, MATS['heroB']), Grip('dh2', c, MATS['dadB']); tp = Taped(dad, c); ph = dadphone(c, pic_call(), 'phA'); ph2 = dadphone(c, None, 'phB'); em = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    # light: only what the picture shows. bulb over the door, neon, street lamp from behind, the door when it is open, the phone
    bulb = light('SPOT', tuple(LAMP - V((0, .02, .08))), (LAMP.x + .9, -.2, H), 0, WARM_, .035, c, 150, .5); ne = rect(light('AREA', (SIGN.x + .05, SIGN.y - .05, SIGN.z), (SIGN.x + .4, -2.2, 0), 0, RED, .5, c), 3.2, .4); nw = rect(light('AREA', (SIGN.x + .05, SIGN.y - .12, SIGN.z), (SIGN.x + .05, 3, SIGN.z), 0, RED, .5, c), 3.2, .3)
    back = light('SPOT', (POST.x - .45, POST.y + .15, POST.z - .3), (0, 0, H + .5), 0, COOL, .7, c, 70, .5); dl = light('AREA', (-1.5, Y1 - .1, H + 1.0), (-.7, -2, H + .3), 0, (1, .2, .16), .8, c); pl = light('POINT', (0, 0, -9), None, 0, (.5, .72, 1), .05, c); fill = light('AREA', (1.5, -7, 5), (0, 0, 1.6), 0, (.5, .62, 1), 4, c); key = light('SPOT', (0, 0, -9), (0, 0, 0), 0, COOL, .05, c, 50, .6)
    for L in (back, dl, pl, fill, key): L.visible_glossy = False
    st['post'][0].data.shadow_soft_size = .7   # a lamp with a sharp point of light threw his shoe on the step edge as a black hole
    secu = text('SECURITY', (0, 0, 0), .06, mat('sect', (.95, .93, .85), .25), c, FONT); secu.pass_index = 999; red = light('AREA', (-1.5, Y1 + 1.0, H + 1.88), (-1.5, Y1 + 1.0, H), 0, (1, .16, .14), .7, c); red.visible_glossy = False
    def grip_(): b2 = Batch(c); sk = MATS['heroB']; P_ = [V((-.098, .02, -.105)), V((-.088, -.02, -.085)), V((-.05, -.03, -.055))]; b2.path(P_, .021, sk, 12); [b2.blob(tuple(q), .021, sk, 12) for q in P_]; b2.done(); [(b3.path([V((.07, .03, z)), V((.092, .004, z)), V((.082, -.02, z + .004))], .018, sk, 10), [b3.blob(q, .018, sk, 10) for q in ((.092, .004, z), (.082, -.02, z + .004))], b3.done()) for z in (-.115, -.073, -.031, .011) for b3 in (Batch(c),)]
    thumb = group(c, grip_, (0, 0, 0))
    AWAY = (0, 0, -40); up = V((0, 0, H))
    def wrist(J, k, x):   # frame of a hand that closes round the wrist J[kh], from the side dad stands on (x)
        w = V(J[k + 'h']); ax = (w - V(J[k + 'e'])).normalized(); sd = V((0, 1, 0)).cross(ax).normalized(); sd = sd if sd.dot(V((x, 0, H + 1.1)) - w) > 0 else -sd; fr = ax.cross(sd).normalized(); return w, ax, sd, (fr if fr.y < 0 else -fr)
    REL = -4.15; rel = [None]; CALL = 80 * D   # beat the phone leaves his hand, and the lean of his forearm while he reads it
    def hand_phone(r): hd = hero_at(r)[6]; return hd + V((.07, -.08, .12))
    def upd(t, a):
        r = bi_(t); tick(a + 3); figs = {}
        hip, lean, nk, yaw, nf, ff, nh, fh = hero_at(r); wob = .5 * math.sin(r * 1.9)
        lp = legs(hip, nf, ff, yaw, 1.0); J = h.pose(P(lean=lean + wob * (r < -5), nk=nk, **lp), (hip[0], K(r, (2.3, 0.), (3.0, .07))), yaw, rz=H + hip[1], nh=tuple(nh + up), fh=tuple(fh + up), breath=0); figs['hero'] = h; W = V(J['nh'])
        grab = 0 if r < -.02 or r > 2.72 else 2 if r > .5 else 1; dh, dl_, dn, dy, dnf, dff, dnh, dfh = dad_at(r)
        if grab or -.02 <= r < 3.6:
            w, ax, sd, fr = wrist(J, 'n', dh[0]); g_ = w + sd * .105 + ax * .09; back_ = V(J['neck']) + V((.10, -.24, -.17)); hug = K(r, (2.72, 0.), (3.2, 1.)); dnh = g_.lerp(back_, hug) - up; two = w - ax * .13 + sd * .09 + V((0, .05, 0)); dfh = (dfh + up).lerp(two, K(r, (.2, 0.), (.5, 1.))).lerp(V(J['neck']) + V((.12, .16, -.28)), K(r, (2.6, 0.), (3.05, 1.))) - up
        elif r >= 3.6: pat = .05 * max(math.exp(-abs(r - q) * 8) for q in (4, 5, 6)); dnh = V(J['neck']) + V((.10 + pat, -.24, -.17)) - up; dfh = V(J['neck']) + V((.12, .16, -.28)) - up
        dp = legs(dh, dnf, dff, 0., 1.06); dJ = dad.pose(P(lean=dl_, nk=dn, **dp), (dh[0], dy), 0, rz=H + dh[1], nh=tuple(dnh + up), fh=tuple(dfh + up), breath=0); figs['dad'] = dad
        bz = r < -9.95
        if bz: bh, bl, by_, byw, bnf, bff, bn, bf = boun_at(r); bJ = bo.pose(P(lean=bl, nk=-4, **legs(bh, bnf, bff, byw, 1.3)), (bh[0], by_), byw, rz=H + bh[1], nh=tuple(bn + up), fh=tuple(bf + up), breath=0)
        else: bJ = bo.pose(P(), (0, 0), 0, rz=-40); secu.location = AWAY
        if bz:
            u_ = (V(bJ['neck']) - V(bJ['hip'])).normalized(); f_ = V((0, -1, 0)); d_ = f_.cross(u_).normalized(); d_ = d_ if d_.x > 0 else -d_; secu.location = V(bJ['hip']).lerp(V(bJ['neck']), .62) + f_ * .185; secu.rotation_euler = Matrix((d_, u_, d_.cross(u_))).transposed().to_euler()
        rest = r > 2.9; [g.fine((g is gd and grab and r < .7) or (g is gd and r > 4.6)) for g in (gd, gh, gd2)]
        for o in gd.objs: o.hide_render = not (grab or rest)
        for o in gh.objs: o.hide_render = not grab
        for o in gd2.objs: o.hide_render = grab != 2
        h.hand['n'].hide_render = bool(grab); dad.hand['n'].hide_render = bool(grab or rest); dad.hand['f'].hide_render = grab == 2; dw = V(dJ['nh'])
        if grab:
            ad = (V(dJ['ne']) - dw).normalized(); gd.wrap(w, ax, sd, fr, .054, dw, K(r, (-.02, .7), (.04, 1.)), tip=-ax); s2 = (-sd + ad * sd.dot(ad)).normalized(); f2 = ad.cross(s2).normalized(); f2 = f2 if f2.y < 0 else -f2; gh.wrap(dw + ad * .06, ad, s2, f2, .079, w + ax * .02, K(r, (.05, .35), (.3, 1.)), tip=ax)
            if grab == 2: gd2.wrap(w - ax * .14, ax, sd, fr, .054, V(dJ['fh']), 1, tip=-ax)
        if rest: fw = (dw - V(dJ['ne'])).normalized(); fw = (fw * .5 + V((.8, .25, -.1))).normalized(); gd.lay(dw + fw * .05 + V((0, -.01, 0)), fw, (.25, -1, 0), dw, curl=.5)
        tp.put(dw, (V(dJ['ne']) - dw).normalized(), V(dJ['ne']), V(dJ['ns']), r)
        # phones: his rings in his hand, is lowered still ringing, flies when he slips. Dad's is at his ear until he hears that ringing behind him
        buzz = math.sin(t * 150) * ((t * 1.25) % 1 < .55); show = -11.15 < r < .8
        def held(J): fa = V(J['nh']) - V(J['ne']); an = math.atan2(fa.x, fa.z); q = an - CALL; return V(J['nh']) + Matrix.Rotation(q, 3, 'Y') @ V((.07, -.075, .115)) - up, (-6 * D, 4 * D + q, 0.)
        if r < REL or rel[0] is None: pp, rot = held(J); pp = pp + V((-.2, .2, .04)) * K(r, (-11.0, 1.), (-10.5, 0.))   # out of his pocket
        if r >= REL:
            if rel[0] is None:
                hh, lh, nh_, yh, nfh, ffh, qn, qf = hero_at(REL); J2 = h.pose(P(lean=lh, nk=nh_, **legs(hh, nfh, ffh, yh, 1.0)), (hh[0], 0), yh, rz=H + hh[1], nh=tuple(qn + up), fh=tuple(qf + up), breath=0); rel[0] = held(J2); J = h.pose(P(lean=lean, nk=nk, **lp), (hip[0], K(r, (2.4, 0.), (3.1, -.06))), yaw, rz=H + hip[1], nh=tuple(nh + up), fh=tuple(fh + up), breath=0)
            p0, r0 = rel[0]; a0 = r0[1]; pp = V(Sp(r, (REL, tuple(p0)), (-3.4, (.0, -.42, 1.24)), (-2.2, (.86, -.5, 1.47)), (-1, (1.35, -.5, 1.2)), (0, (1.6, -.5, .5)), (.8, (1.9, -.5, -1.1)))); rot = Sp(r, (REL, r0), (-3.4, (4 * D, a0 + 40 * D, 6 * D)), (-2.2, (20 * D, a0 + 120 * D, -20 * D)), (0, (60 * D, a0 + 215 * D, -60 * D)), (.8, (200 * D, a0 + 330 * D, -80 * D)))
        pp = (V(pp) + up + V((.003 * buzz, 0, 0))) if show else V(AWAY); ph(pp, rot); thumb(pp if show and r < REL else AWAY, rot); em('call').default_value = 1.05; pl.location = pp + V((-.08, -.1, .1)); pl.data.energy = (2.2 + .3 * buzz) * show
        if r < -7: q2 = V(dJ['head']) + V((.035, -.19, -.03)); r2 = (4 * D, 24 * D, 0)
        elif r < -4.4: q2 = V(dJ['nh']).lerp(V(dJ['nh']) + V((.03, -.08, .1)), 1); e2 = V(dJ['head']) + V((.035, -.19, -.03)); q2 = e2.lerp(q2, K(r, (-7, 0.), (-6.6, 1.))); r2 = mix((4 * D, 24 * D, 0), (0, 60 * D, 0), K(r, (-7, 0.), (-6.4, 1.)))
        else: k = K(r, (-4.4, 0.), (-2.9, 1., 'i')); q2 = (V(dad_at(-4.4)[6]) + V((.03, -.08, .1))).lerp(V((-1.2, -.35, .02)), k) + up; r2 = mix((0, 60 * D, 0), (90 * D, 60 * D, 0), k)
        ph2(q2, r2)
        # the door: open until the guard is back inside, slams on beat -10
        o_ = K(r, (-11.3, 105.), (-10.0, 0., 'i')); st['leaf']((-1.99, Y1 - .1, H), (0, 0, -(o_ + 3 * math.exp(-(r + 10) * 5) * math.sin((r + 10) * 14) * (r > -10)) * D)); em('inside').default_value = .75 * min(1, o_ / 30)
        bt = 1 + .55 * max([math.exp(-(r - q) * 4) * (r >= q) for q in range(0, 8)] + [0]); quiet = K(r, (-4.8, 1.), (-4.1, .62), (-.05, .55), (0., 1., 'l')); go = K(r, (-1, 0.), (0, 1.))
        bulb.data.energy = 150; ne.data.energy = 60 * bt * quiet; nw.data.energy = 22 * bt * quiet; back.data.energy = 1050; dl.data.energy = 60 * min(1, o_ / 60); red.data.energy = 26 * min(1, o_ / 30); fill.data.energy = 130 * (.6 + .4 * quiet) * (1 + 1.3 * K(r, (-5.6, 0.), (-4.9, 1.), (-3.8, 1.), (-3, 0.))); st['post'][0].data.energy = 260; st['neon'].b.inputs['Emission Strength'].default_value = 2.7 * (.75 + .25 * quiet) * (.8 + .2 * bt)
        key.location = V((2.4, .75, 2.6)) + up; key.rotation_euler = (V((.1, 0, .95)) + up - key.location).to_track_quat('-Z', 'Y').to_euler(); key.data.energy = 480 * go; key.data.color = COOL
        loc, tg, fv, ro = cam_at(r); loc, tg = V(loc) + up, V(tg) + up; PQ = st['post'][1]; W3 = [(LAMP, WARM_, 1.5), (SIGN + V((-.6, -.2, 0)), RED, .8 * bt), (SIGN + V((.8, -.2, 0)), RED, .8 * bt), (PQ, COOL, 3.4), (V((.4, 1.5, H + 1.6)), COOL, 1.1)] + ([(V((-1.5, .9, H + 1)), (1, .25, .2), .9)] if o_ > 20 else []) + ([(pp, (.5, .72, 1), .1)] if show else [])
        sm = Storm(W3, floor, n=2700); bodies = [(J['head'], .16), (J['ns'], .08), (dJ['head'], .175), (dJ['fs'], .09)] + ([(bJ['head'], .2)] if bz else []); sh = []
        def hit(r0, p, k, n=5):
            age = (R.act(t) - R.act(b(r0))) if r0 < -.5 else t - b(r0)
            if 0 <= age < .42: sh.append((V(p) + up, age + .02, k * (1 - age / .45)))
        hit(-12.95, (-.68, -.1, .02), .25); hit(-12.35, (-.46, 0, .02), .2); hit(-11.65, (-.27, -.1, .02), .25); hit(-4.55, (.13, -.09, .02), .7); hit(0, tuple(W - up), 1.1); hit(.06, (-.08, -.05, .02), .5); hit(1, tuple(W - up), .45); hit(2, tuple(W - up), .55); hit(2.35, (-.02, -.05, .02), .3); hit(3.02, (-.45, -.1, 1.15), .4)
        spd = 1. if t < 2 / 30 else max(0., min(1., (R.act(t) - R.act(t - 1 / 30)) * 30)); pre = [sm.depth]; rain = lambda path: sm.paint(path, a + 3, loc, bodies, shock=sh, speed=spd)
        halos = [(LAMP, .16, WARM_, .5), (PQ, .15, COOL, .5)] + [(SIGN + V((x, 0, 0)), .33, RED, .14 * bt * quiet) for x in (-1.0, .1, 1.1)] + ([(pp, .16, (.4, .62, 1), .16)] if show else [])
        blur = Sp(r, (-13.98, .8), (-10.6, 2.), (-9.2, 13.), (-7.2, 13.), (-6, 5.), (-4.8, 5.), (-3.6, 2.), (-2.2, .9), (-1, 3.), (0, 5.), (.4, 3.), (1, .8), (7, .8)); focus = (loc - V((tg.x, -.1, tg.z))).length + mix(1.0, .75, ss((r + 11) / 2)) if r < 1 else 9
        caps = pop('GET OUT.', (.5, .80), 1.5, t, b(-13.1), b(-11)) + pop("I CAN'T ANSWER.", (.5, .1), 1.4, t, b(-9.0), b(-6.7)) + pop('"SON?"', (.5, .1), 1.6, t, b(-6), b(-4.35)) + pop("LET'S GO HOME.", (.5, .82), 1.7, t, b(4.0), b(6.1))
        pq = proj  # screen place of the wrist is only known after look(): the post step asks for it
        def edit(path):
            import impact; impact.apply(path, r, proj(W), S['W'])
        shake = kick(t, [b(0)], .06, 19, 7) + kick(t, [b(1), b(2)], .04, 17, 8) + kick(t, [b(3)], .02) + kick(t, [b(-10)], .012) + kick(t, [b(-13.1)], .02)
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=ro, caps=caps, shake=shake, air=dict(halos=halos, focus=focus, blur=blur, top=.66, sat=1.0, gain=1.06 * (.9 + .1 * quiet)), pre=pre, post=[rain, edit], figs=figs, travel=0 if -.1 < r < .1 else 1)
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
