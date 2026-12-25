"""DAD CALLING, the hand grab, round 2 (2026-12-23). Every step has a cause: the bouncer throws him out of CLUB 24 -> his phone rings, it is dad -> he is too ashamed and declines -> dad, who was calling from right behind the door, says "SON?" ->
he spins round, backs away, his heel slips off the wet top step -> he falls backwards down the stairs -> dad runs and grabs his wrist ON THE DROP -> two hard pulls against his whole weight -> into dad's arms.
KEY STILLS ONLY for now (plan for the person's OK): STILLS below holds one full pose per moment, r = beats, 0 = the drop. No animation yet.
stills: python3 scene.py --times $(python3 scene.py --keys) --rs 1 --spp 4 --out /tmp/s"""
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
def stage(c):
    """a real back entrance: wet brick, steel door, seven stone steps with a rail, one bulb over the door, one neon sign, one street lamp. Nothing else gives light"""
    sky(c, 17, (.055, .06, .11), (.03, .035, .075), (.008, .01, .03), .5, .6); BR = brick('club', (.17, .105, .10), (.09, .085, .09), wet=.55); DK = paint('trim', (.12, .12, .15), (.06, .06, .08), age=.7); IR = metal('ironr', (.05, .055, .07), .32, .45); ST, SW_ = wetstone('land', (.105, .11, .135), .46), wetstone('side', (.10, .10, .12), wall=True)
    b_ = Batch(c, 20); b_.box((-2.0, Y1 + .5, 5.0), (10.6, 1, 10.0), BR, r=.02); b_.box((-2.0, Y1 - .03, H + .12), (10.6, .07, .24), DK); b_.box((-2.0, Y1 - .05, H + 4.5), (10.7, .16, .12), DK); b_.box((-2.0, Y1 - .03, H + 4.36), (10.62, .09, .07), DK)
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
    b_ = Batch(c, 21); DX = -1.5; inn = gloss('inside', (.62, .05, .06), .8, .55, var=.6); b_.box((DX, Y1 - .005, H + .98), (.98, .03, 1.96), inn, r=.002); [b_.box((DX + q, Y1 - .06, H + 1.0), (.09, .16, 2.06), DK) for q in (-.54, .54)]; b_.box((DX, Y1 - .06, H + 2.03), (1.2, .18, .1), DK); b_.done()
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
def s_steps(c, cam):
    world((.05, .07, .13), .5); st = stage(c); h = Actor('hero', c, **{**HERO, 'emit': .03}); dad = Actor('dad', c, sc=1.06, tee=(.05, .2, .22), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=.03); bo = Actor('boun', c, sc=1.3, tee=(.03, .03, .04), shorts=(.03, .03, .04), pants=True, shoes=(.05, .05, .06), emit=.02)
    for k, m in MATS.items():   # soaked: cloth and skin catch the light, that is what makes them sit in the rain
        if k[:4] in ('hero', 'dadB', 'dadt', 'dads', 'dadc', 'boun'): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .42; q['Specular IOR Level'].default_value = .45
    gd, gh, gd2 = Grip('dh', c, MATS['dadB'], wrap=mat('tape', (.95, .7, .36), .03)), Grip('hh', c, MATS['heroB']), Grip('dh2', c, MATS['dadB']); tp = Taped(dad, c); ph = dadphone(c, pic_call(), 'phA'); ph2 = dadphone(c, None, 'phB'); em = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    # light: only what the picture shows. bulb over the door, neon, street lamp from behind, the door when it is open, the phone
    bulb = light('SPOT', tuple(LAMP - V((0, .02, .08))), (LAMP.x + .9, -.2, H), 0, WARM_, .035, c, 150, .5); ne = rect(light('AREA', (SIGN.x + .05, SIGN.y - .05, SIGN.z), (SIGN.x + .4, -2.2, 0), 0, RED, .5, c), 3.2, .4); nw = rect(light('AREA', (SIGN.x + .05, SIGN.y - .12, SIGN.z), (SIGN.x + .05, 3, SIGN.z), 0, RED, .5, c), 3.2, .3)
    back = light('SPOT', (POST.x - .45, POST.y + .15, POST.z - .3), (0, 0, H + .5), 0, COOL, .06, c, 70, .5); dl = light('AREA', (-1.5, Y1 - .1, H + 1.0), (-.7, -2, H + .3), 0, (1, .2, .16), .8, c); pl = light('POINT', (0, 0, -9), None, 0, (.5, .72, 1), .05, c); fill = light('AREA', (1.5, -7, 5), (0, 0, 1.6), 0, (.5, .62, 1), 4, c); key = light('SPOT', (0, 0, -9), (0, 0, 0), 0, COOL, .05, c, 50, .6)
    for L in (back, dl, pl, fill, key): L.visible_glossy = False
    AWAY = (0, 0, -40); up = V((0, 0, H))
    def wrist(J, k, x):   # frame of a hand that closes round the wrist J[kh], from the side dad stands on (x)
        w = V(J[k + 'h']); ax = (w - V(J[k + 'e'])).normalized(); sd = V((0, 1, 0)).cross(ax).normalized(); sd = sd if sd.dot(V((x, 0, H + 1.1)) - w) > 0 else -sd; fr = ax.cross(sd).normalized(); return w, ax, sd, (fr if fr.y < 0 else -fr)
    def upd(t, a):
        r = bi_(t); q = min(STILLS, key=lambda q: abs(q[1] - r))[2]; tick(a + 3); hq = q['hero']; hx, hz = hq[1]; dq, bq, grab, p_ = q.get('dad'), q.get('boun'), q.get('grab'), q.get('phone')
        J = h.pose(P(**hq[0]), (hx, q.get('hy', 0.)), hq[2], rz=H + hz, nh=tuple(V(hq[3]) + up), fh=tuple(V(hq[4]) + up), breath=0); figs = dict(hero=h)
        if dq:
            nh_, fh_ = V(dq[3]) + up, V(dq[4]) + up
            if grab: w, ax, sd, fr = wrist(J, 'n', dq[1][0]); nh_ = w + sd * .105 + ax * .09; fh_ = (w - ax * .13 + sd * .09 + V((0, .05, 0))) if grab == 2 else fh_
            dJ = dad.pose(P(**dq[0]), (dq[1][0], q.get('dy', .02)), dq[2], rz=H + dq[1][1], nh=tuple(nh_), fh=tuple(fh_), breath=0); figs['dad'] = dad
        else: dJ = dad.pose(P(), (0, 0), 0, rz=-40)
        bJ = bo.pose(P(**bq[0]), (bq[1][0], q.get('by', .1)), bq[2], rz=H + bq[1][1], nh=tuple(V(bq[3]) + up), fh=tuple(V(bq[4]) + up), breath=0) if bq else bo.pose(P(), (0, 0), 0, rz=-40)
        [g.fine(q.get('fine', 0) and g is gd) for g in (gd, gh, gd2)]
        for o in gd.objs + gh.objs: o.hide_render = not grab
        for o in gd2.objs: o.hide_render = grab != 2
        h.hand['n'].hide_render = dad.hand['n'].hide_render = bool(grab); dad.hand['f'].hide_render = grab == 2
        if grab:
            dw = V(dJ['nh']); ad = (V(dJ['ne']) - dw).normalized(); gd.wrap(w, ax, sd, fr, .054, dw, 1, tip=-ax); s2 = (-sd + ad * sd.dot(ad)).normalized(); f2 = ad.cross(s2).normalized(); f2 = f2 if f2.y < 0 else -f2; gh.wrap(dw + ad * .06, ad, s2, f2, .066, w + ax * .02, 1, tip=ax)
            if grab == 2: gd2.wrap(w - ax * .14, ax, sd, fr, .054, V(dJ['fh']), 1, tip=-ax)
        if dq: dw = V(dJ['nh']); tp.put(dw, (V(dJ['ne']) - dw).normalized(), V(dJ['ne']), V(dJ['ns']), r)
        for o in tp.objs: o.hide_render = not dq
        pp = V(p_[0]) + up if p_ else V(AWAY); ph(pp, p_[1] if p_ else (0, 0, 0)); em('call').default_value = q.get('scr', 1.05); pl.location = pp + V(q.get('pl', (0, -.16, .03))); pl.data.energy = q.get('ple', 0)
        ph2(*((V(dJ['head']) + V(q['dadcall']), (4 * D, 24 * D, 0)) if q.get('dadcall') else (AWAY,)))
        o_ = q.get('open', 0.); st['leaf']((-1.99, Y1 - .1, H), (0, 0, -o_ * D)); em('inside').default_value = .75 if o_ else 0.
        E = {**dict(bulb=95, ne=60, nw=22, back=1050, dl=0, fill=130), **q.get('E', {})}
        for L, n in ((bulb, 'bulb'), (ne, 'ne'), (nw, 'nw'), (back, 'back'), (dl, 'dl'), (fill, 'fill')): L.data.energy = E[n]
        st['post'][0].data.energy = 260; kl, kt, ke, kc = q.get('key', ((0, 0, 5), (0, 0, 0), 0, COOL)); key.location = V(kl) + up; key.rotation_euler = (V(kt) + up - key.location).to_track_quat('-Z', 'Y').to_euler(); key.data.energy, key.data.color = ke, kc
        loc, tg, fv, ro = q['cam']; loc, tg = V(loc) + up, V(tg) + up; PQ = st['post'][1]
        sm = Storm([(LAMP, WARM_, 1.5), (SIGN + V((-.6, -.2, 0)), RED, .8), (SIGN + V((.8, -.2, 0)), RED, .8), (PQ, COOL, 3.4), (V((.4, 1.5, H + 1.6)), COOL, 1.1)] + ([(V((-1.5, .9, H + 1)), (1, .25, .2), .9)] if o_ else []) + ([(pp, (.5, .72, 1), .1)] if p_ else []), floor, n=q.get('rain', 2600))
        bodies = [(J['head'], .16), (J['ns'], .08)] + ([(dJ['head'], .175), (dJ['fs'], .09)] if dq else []) + ([(bJ['head'], .2)] if bq else []); shock = [((V(q['shock'][2]) + up) if len(q['shock']) > 2 else V(J['nh']), *q['shock'][:2])] if 'shock' in q else ()
        halos = [(LAMP, .16, WARM_, .5), (PQ, .15, COOL, .5), (SIGN + V((-1.0, 0, 0)), .34, RED, .14), (SIGN + V((.1, 0, 0)), .34, RED, .14), (SIGN + V((1.1, 0, 0)), .3, RED, .14)] + ([(pp, .16, (.4, .62, 1), .16)] if p_ else [])
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=ro, caps=q.get('caps', []), air=dict(halos=halos, focus=q.get('focus', 9), blur=q.get('blur', .8), top=.66, sat=1.0, gain=1.06), pre=[lambda path: sm.paint(path, a + 3, loc, bodies, shock=shock)], post=[q['post']] if 'post' in q else [], figs=figs)
    return upd
def bars(k):
    def f(path): import shatter; shatter.lids(path, k)
    return f
# one full moment each: (name, beat, dict(who=(pose, (hip x, hip height), yaw, near hand, far hand), cam=(loc, tgt, fov, roll), light E)). Heights count from the landing
STILLS = [
 ('shove', -12.4, dict(hero=(dict(lean=34, nk=-20, nth=58, nkn=46, fth=-34, fkn=40), (-.28, .74), 0, (.37, -.16, 1.22), (-.68, .15, 1.28)), boun=(dict(lean=22, nk=-6, nth=34, nkn=22, fth=-26, fkn=6), (-1.42, 1.0), 0, (-.54, -.12, 1.32), (-.56, .1, 1.2)), by=.2, open=105, E=dict(dl=70, bulb=110),
   dad=(dict(lean=3, nk=6, nth=4, nkn=6, fth=-4, fkn=4), (-2.62, .93), 0, (-2.5, .28, 1.5), (-2.75, .7, 1.02)), dy=.55, dadcall=(.035, -.19, -.03), cam=((.9, -8.4, 3.3), (-.72, 0, .42), 50, 0), caps=[('GET OUT.', (.5, .1), 1.5)])),
 ('call', -8.5, dict(hero=(dict(lean=8, nk=26, nth=6, nkn=8, fth=-10, fkn=6), (-.36, .84), 0, (-.02, -.36, 1.10), (-.36, .16, .84)), phone=((.05, -.44, 1.22), (-6 * D, 4 * D, 34 * D)), ple=2.4, pl=(-.1, -.02, .12), dad=(dict(lean=4, nk=6, nth=5, nkn=6, fth=-6, fkn=4), (-1.72, .93), 0, (-1.58, .26, 1.49), (-1.86, .7, 1.02)), dy=.55, dadcall=(.035, -.19, -.03), cam=((1.5, -2.35, 1.40), (-.36, -.2, 1.2), 31, 0), focus=3.6, blur=13, E=dict(bulb=170), caps=[("I CAN'T ANSWER.", (.5, .1), 1.4)])),
 ('slip', -4.7, dict(hero=(dict(lean=-20, nk=16, nth=2, nkn=-12, fth=34, fkn=20), (.15, .79), PI, (-.3, -.3, 1.02), (.5, .2, 1.24)), dad=(dict(lean=20, nk=-8, nth=30, nkn=20, fth=-28, fkn=20), (-1.6, .88), 0, (-1.1, -.12, 1.16), (-1.8, .2, .85)), dy=.05, cam=((.95, -2.3, .34), (-.02, 0, .16), 21, -6), shock=(.07, .55, (.13, -.09, .01)), focus=3.4, blur=5, caps=[('"SON?"', (.5, .1), 1.5)])),
 ('fall', -2.2, dict(hero=(dict(lean=-52, nk=16, nth=58, nkn=26, fth=22, fkn=30), (.42, .52), PI, (.35, -.1, 1.32), (1.35, .3, 1.0)), phone=((1.05, -.5, 1.28), (20 * D, 50 * D, -20 * D)), ple=1.6, dad=(dict(lean=44, nk=-26, nth=62, nkn=56, fth=-30, fkn=36), (-1.0, .74), 0, (-.06, -.12, .98), (-1.35, .2, .95)), dy=.04, cam=((2.2, -4.4, .25), (.12, 0, .74), 46, -7), E=dict(back=1200), post=bars(.42), rain=2800)),
 ('grab', .14, dict(hero=(dict(lean=-58, nk=22, nth=52, nkn=18, fth=20, fkn=26), (.50, .46), PI, (.42, -.06, 1.05), (1.4, .3, .7)), dad=(dict(lean=50, nk=-18, nth=44, nkn=40, fth=-26, fkn=14), (-.56, .82), 0, (0, 0, 0), (-.8, .2, .9)), grab=1, fine=1, cam=((.8, -2.7, .78), (.36, -.06, 1.06), 25, -8), key=((1.6, .7, 2.2), (.35, 0, 1.15), 800, COOL), E=dict(fill=60, ne=95), shock=(.07, 1.1), rain=1700, focus=3.4, blur=5)),
 ('pull', 1.2, dict(hero=(dict(lean=-50, nk=20, nth=36, nkn=10, fth=18, fkn=8), (.48, .50), PI, (.36, -.06, 1.12), (1.2, .28, .55)), dad=(dict(lean=-26, nk=22, nth=48, nkn=52, fth=18, fkn=34), (-.42, .60), 0, (0, 0, 0), (0, 0, 0)), grab=2, cam=((.8, -5.8, .5), (.02, 0, .98), 47, 4), key=((2.8, .9, 2.8), (0, 0, .9), 520, COOL), shock=(.16, .35), rain=2800)),
 ('home', 4.6, dict(hero=(dict(lean=15, nk=22, nth=8, nkn=14, fth=-10, fkn=10), (-.22, .835), PI, (-.5, -.46, 1.02), (-.92, .22, 1.12)), dad=(dict(lean=9, nk=16, nth=10, nkn=12, fth=-8, fkn=8), (-.80, .885), 0, (-.1, -.2, 1.2), (-.05, .25, 1.12)), dy=.16, hy=-.06, cam=((.9, -5.2, 1.5), (-.5, 0, .92), 29, 0), E=dict(bulb=260), caps=[("LET'S GO HOME.", (.5, .82), 1.7)])),
]
if __name__ == '__main__' and '--keys' in sys.argv: print(','.join('%.3f' % (round(b(q[1]) * 30) / 30) for q in STILLS)); sys.exit()
R = Reel(__file__, {'steps': s_steps}, max_smear=.0)
if __name__ == '__main__': R.main()
