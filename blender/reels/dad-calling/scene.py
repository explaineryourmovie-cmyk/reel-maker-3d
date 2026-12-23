"""DAD CALLING, the hand grab (2026-12-23). One camera, zero cuts: he lies in the rain outside the concert and lets dad's call ring, the phone drops into the puddle, he sinks after it through the reflected lights,
the bars shut on every heartbeat, and on the drop dad's taped hand locks on his wrist, breaks the bars and rips him back out of the puddle.
r = beats, 0 = the drop. The street (A) and the water below it (U) are two collections; only the one the lens is in renders, and the water line wipes between them while the camera crosses z = 0.
stills: python3 scene.py --times 1,4.1 --rs 1 --spp 4 --out /tmp/s    numbers: mkplan.py    sound: mix.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('KIT') or os.path.join(HERE, '../../tools'))
from reelkit import *
from lightkit import *
from rich import *
from stick_stage import shoot, air, proj
import shatter, fxgrab
from handkit import Grip, Taped
YB = -.4; Z3 = V((0, 0, 1)); DROP = 152 / 30
def coll_(c, n): q = bpy.data.collections.new(n); c.children.link(q); return q
def pic_call():
    """dad's call: old cap, one hand in boxing tape. The same hand comes for him"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = 480, 960; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); K_ = (18, 16, 22); F = lambda z: ImageFont.truetype(os.path.join(FONTS, 'Inter560.ttf'), z)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(28 + 16 * k), int(54 - 14 * k), int(92 - 40 * k)))
    d.text((W / 2, 92), 'Dad', font=F(118), fill=(255, 255, 255), anchor='mm'); d.text((W / 2, 188), 'calling...', font=F(52), fill=(190, 210, 230), anchor='mm')
    ph_ = Image.new('RGB', (400, 400), (226, 176, 104)); p = ImageDraw.Draw(ph_); p.rectangle((0, 300, 400, 400), fill=(120, 78, 48)); p.rounded_rectangle((95, 268, 285, 430), 60, fill=(26, 96, 104), outline=K_, width=9)
    p.ellipse((110, 90, 270, 270), fill=(246, 243, 236), outline=K_, width=10); p.pieslice((102, 74, 278, 262), 180, 360, fill=(96, 72, 50), outline=K_, width=9); p.rounded_rectangle((60, 152, 200, 178), 12, fill=(96, 72, 50), outline=K_, width=8)
    p.line((262, 330, 322, 268), fill=(26, 96, 104), width=46); p.line((312, 280, 326, 214), fill=(214, 164, 88), width=50); p.ellipse((282, 128, 376, 222), fill=(246, 243, 236), outline=K_, width=9)
    for y in (172, 196, 222, 248): p.line((286, y + 9, 368, y - 9), fill=(214, 164, 88), width=19); p.line((286, y + 20, 366, y + 2), fill=K_, width=4)
    m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((4, 4, 396, 396), fill=255); im.paste(ph_, (40, 262), m); d.ellipse((42, 264, 438, 660), outline=(240, 244, 250), width=9)
    for x, col, a in ((122, (226, 52, 50), 0), (358, (46, 190, 92), 1)): d.ellipse((x - 74, 756, x + 74, 904), fill=col); d.arc((x - 38, 806, x + 38, 880), 200, 340, fill=(255, 255, 255), width=17) if not a else d.arc((x - 40, 776, x + 36, 852), 60, 200, fill=(255, 255, 255), width=17)
    return picture('call', im, .3, 1.5, .5)
def dadphone(c):
    m = pic_call()
    def fn(): rbox((0, 0, 0), (.185, .024, .37), gloss('phb', (.03, .035, .05), .2), c, r=.02); card(c, (0, -.0135, 0), .165, .335, m)
    la = light('POINT', (0, 0, -9), None, 0, (.5, .72, 1), .07, c); la.visible_glossy = False   # else its bulb shows as a white ball in the puddle
    return group(c, fn, (0, 0, 0)), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], la
def pic_screen():
    """the giant screen on the arena: the star in a red dress in front of the lights"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGB', (600, 420), (40, 10, 60)); d = ImageDraw.Draw(im)
    for i in range(9): x = 30 + i * 68; d.polygon([(x, 0), (x + 14, 0), (x + 90 - i * 18, 420), (x - 60 - i * 6 + 40, 420)], fill=((190, 40, 150), (60, 110, 230), (240, 150, 60))[i % 3])
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im); K_ = (18, 10, 22); d.polygon([(262, 176), (338, 176), (392, 430), (208, 430)], fill=(214, 24, 40), outline=K_); d.line((270, 196, 222, 330), fill=(246, 240, 234), width=22)
    d.ellipse((252, 78, 348, 174), fill=(246, 240, 234), outline=K_, width=8); d.pieslice((240, 66, 344, 186), 95, 300, fill=(70, 34, 26)); d.line((334, 200, 366, 246, 350, 180), fill=(246, 240, 234), width=22, joint='curve'); d.line((338, 146, 352, 184), fill=K_, width=16); return picture('bigscreen', im, .6, .8)
def arena(c):
    """the back street of the concert hall: big screen, neon ribs, lit doors, barriers. Everything that glows is there to be mirrored in the puddle"""
    sky(c, 15, (.55, .1, .42), (.16, .06, .3), (.02, .025, .1), .55, .5); ground(c, 1.5, 7); b = Batch(c, 20); dk = paint('hall_', (.1, .085, .15), (.05, .04, .08), age=.5); ir = metal('iron', (.06, .065, .08), .4, .3); Y = 7.0
    b.box((.4, Y + .6, 3.6), (15, 1.2, 7.2), dk, r=.03); b.box((.4, Y - .2, 2.42), (15.2, .8, .16), ir); b.box((.4, Y - .1, 6.9), (15.3, .5, .3), ir)
    M, C_, G_ = gloss('neM', (1, .1, .55), .4, 5.5), gloss('neC', (.08, .55, 1), .4, 5), gloss('neG', (1, .6, .2), .4, 4.5)
    for i in range(17): x = -6.4 + i * .85; (abs(x - .4) > 2.7) and b.box((x, Y - .06, 4.6), (.07, .08, 3.7), (M, C_)[i % 2], r=.01)
    b.box((.4, Y - .1, 4.75), (4.9, .16, 3.5), ir); card(c, (.4, Y - .2, 4.75), 4.7, 3.3, pic_screen())
    gl = gloss('dooL', (1, .4, .13), .5, .95, var=.5); si = gloss('people', (.05, .02, .05), .9, .02); rn = random.Random(4)
    for i in range(7):
        x = -4.9 + i * 1.75; b.box((x, Y - .02, 1.24), (1.42, .04, 2.0), gl, r=.002); [b.box((x + q, Y - .08, 1.24), (.06, .1, 2.05), ir) for q in (-.72, 0, .72)]; b.box((x, Y - .08, 1.55), (1.42, .08, .05), ir)
        for _ in range(3): q = x + rn.uniform(-.6, .6); h = rn.uniform(.95, 1.2); b.blob((q, Y - .06, h + .12), (.11, .03, .13), si); b.box((q, Y - .06, h - .4), (.27, .03, .86), si, r=.01)
    for i in range(38): b.blob((-6.8 + i * .39, Y - .64, 2.42), .05, G_, 8)
    t = text('LIVE TONIGHT', (.4, Y - .66, 2.86), .62, gloss('live', (1, .72, .34), .4, 5), c, FONT); t.data.extrude = .03; t.pass_index = 999
    for k in range(6):   # crowd barriers on the kerb
        x = -4.2 + 1.65 * k + (.5 if k > 2 else 0); [b.tube((x, 2.4, z), (x + 1.45, 2.4, z), .022, ir, 8) for z in (.26, 1.02)]; [b.tube((x + q * 1.45 / 9, 2.4, .26), (x + q * 1.45 / 9, 2.4, 1.02), .011, ir, 6) for q in range(10)]; [b.tube((x + q, 2.2, .14), (x + q, 2.6, .14), .02, ir, 6) for q in (.1, 1.35)]
    b.done(); return lamp(c, 2.15, 1.75, 3.1, 620, (1, .68, .34), -1)
def puddle(c):
    g = G('pud', (.012, .015, .03), .02, .8); v = g.pos(True); g.set('Coat Weight', 1.0); g.set('Coat Roughness', .01); g.bump(g.noise(v, 5.0, 2), .12, .01); n = 60; vs = [V((-.1, -1.7, .004))]
    for i in range(n): a = 2 * math.pi * i / n; q = 1 + .1 * math.sin(3 * a + 1) + .07 * math.sin(5 * a) + .04 * math.sin(9 * a + 2); vs.append(V((-.1 + 2.1 * q * math.cos(a), -1.7 + 2.3 * q * math.sin(a), .004)))
    me = bpy.data.meshes.new('pud'); me.from_pydata(vs, [], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]); me.materials.append(g.m); o = bpy.data.objects.new('pud', me); o.pass_index = 4; c.objects.link(o); return o
def ceiling(c):
    """the surface seen from below: the concert lights broken up by the ripples, black around them"""
    g = G('ceil', (0, 0, 0), 1, 0, 1); v = g.pos(); X, Y_, _ = g.sep(v)[:3]; w = g.noise(v, 1.6, 3, .55, .8); q = g.vec(g.add(X, g.mul(w, 1.3)), g.add(Y_, g.mul(g.noise(v, 2.1, 2), 1.1)), w)
    ca = g.m_('SUBTRACT', 1.0, g.ramp(g.edge(q, 1.5), .0, .16)); cb = g.m_('SUBTRACT', 1.0, g.ramp(g.edge(q, 3.4), .0, .1)); f = g.add(g.mul(ca, 1.0), g.add(g.mul(cb, .22), .2))
    rr = g.m_('SQRT', g.add(g.mul(X, X), g.mul(g.mul(Y_, Y_), .8))); fall = g.m_('POWER', g.m_('SUBTRACT', 1.0, g.ramp(rr, .1, 3.3)), 2.0); col = g.mix(g.ramp(g.noise(v, .7, 2), .42, .58), (1, .16, .6), (.12, .5, 1)); col = g.mix(g.ramp(g.noise(g.scale(v, (1, 1, 1), (1, 0, 0)), .9, 2), .55, .66), col, (1, .66, .28)); col = g.mix(g.m_('SUBTRACT', 1.0, g.ramp(rr, .0, 1.0)), col, (1, .86, .8)); g.set('Emission Color', g.mix(g.mul(g.mul(f, fall), .85), tuple(q / 2 for q in DEEP), col)); g.set('Emission Strength', 2.0)   # far away it fades into the same blue as the water behind him, no edge
    me = bpy.data.meshes.new('ceil'); me.from_pydata([(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], [], [(3, 2, 1, 0)]); me.materials.append(g.m); o = bpy.data.objects.new('ceil', me); o.pass_index = 3; c.objects.link(o); o.visible_shadow = False
    k = G('deep', (0, 0, 0), 1, 0, 1); Z = k.sep(k.pos(True))[2]; k.set('Emission Color', k.mix(k.ramp(Z, -3.6, .2), (.002, .004, .014), DEEP)); back = rbox((0, 11, -4), (60, .02, 24), k.m, c, idx=3, r=0); back.visible_shadow = False; return o
class Bubbles:
    def __init__(s, c):
        g = G('bub', (.7, .88, 1), .05, .9, .5); g.set('Emission Color', (.5, .78, 1, 1)); g.set('Alpha', .55); me = bpy.data.meshes.new('bub'); s.o = bpy.data.objects.new('bub', me); s.o.pass_index = 999; me.materials.append(g.m); c.objects.link(s.o); s.o.visible_shadow = False
    def put(s, P):
        vs, fs = [], []; [Rain._ball(vs, fs, V(p), q) for p, q in P if q > .001]; m = s.o.data.materials[0]; old = s.o.data; me = bpy.data.meshes.new('bub'); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); s.o.data = me; bpy.data.meshes.remove(old)
DEEP = (.008, .014, .06)
R0, R1 = -4.55, .8   # the lens goes under, the lens comes up
def s_grab(c, cam):
    A, U = coll_(c, 'above'), coll_(c, 'under'); world((.12, .1, .3), .4); bg = S.world.node_tree.nodes['Background'].inputs
    LQ, LP = arena(A); puddle(A); rn_ = Rain(A, 430, slant=.1); ce = ceiling(U); bu = Bubbles(U)
    h = Actor('hero', c, **HERO); dad = Actor('dad', c, sc=1.06, tee=(.03, .24, .27), shorts=(.07, .06, .07), pants=True, shoes=(.2, .1, .05), cap=(.24, .15, .08), emit=.14); tp = Taped(dad, c); gh, gd = Grip('hh', c, MATS['heroB']), Grip('dh', c, MATS['dadB'], wrap=MATS['tape']); h.hand['n'].hide_render = dad.hand['n'].hide_render = True
    ph, pe, pl = dadphone(c)
    # street: magenta and blue from the hall behind them, warm lamp on dad's side
    kA = light('AREA', (-2.2, -5, 3.2), (0, 0, .8), 85, (.62, .66, 1), 2, A); kA.visible_glossy = False; rim(A, (-2.6, 3.4, 3.4), (0, -.4, .8), 900, (1, .22, .66), 48); rB = rim(A, (2.8, 3.2, 3.2), (.3, -.4, 1), 500, (.3, .55, 1), 48); wm = pool(A, (1.7, -1.9, 3.3), (.35, -.4, .9), 0, (1, .7, .4), 60)
    # water: the lights above are the only thing left, blue edge from behind, a breath of fill so he never gets lost
    top_ = light('SPOT', (.4, .6, 0), (0, YB, -2), 0, (1, .6, .82), .3, U, 95, .9); rU = light('SPOT', (-2, 2.6, 0), (0, YB, -2), 0, (.2, .5, 1), .2, U, 70); fU = light('AREA', (1.6, -4.5, -2), (0, YB, -2), 26, (.36, .5, 1), 2, U); hit = light('POINT', (0, 0, -9), None, 0, (1, .82, .55), .1, U)
    rd = random.Random(8); BB = [(rd.uniform(-.55, .55), rd.uniform(-.35, .3), rd.random(), rd.uniform(.5, 1.1), rd.uniform(.006, .02), rd.uniform(0, 6)) for _ in range(120)]; SNOW = [(rd.uniform(-2.2, 2.2), rd.uniform(-2.5, 3), rd.uniform(-6, 1), rd.uniform(.003, .007)) for _ in range(150)]; DROPB = [(rd.uniform(0, 6.28), rd.uniform(.4, 1), rd.uniform(-1, 1), rd.uniform(.008, .03)) for _ in range(90)]
    act = Ramps([(b(1.12), b(2.0), .1, b(2.06))], 12); ra = lambda r: act(b(r))   # the rain hangs in the air while he does, and lands when he lands
    a_ = lambda r: ra(r); rn_.burst((.02, YB - .1, 0), a_(.93), 120, 4.6, .032, 1.25, 3); rn_.burst((.1, YB - .2, 0), a_(1.0), 70, 3.2, .02, 2.0, 5); rn_.burst((.3, -.95, 0), a_(-5.98), 34, 2.0, .015, .8, 6); rn_.burst((-.1, YB - .2, 0), a_(-5.35), 40, 1.7, .016, 1.6, 7); rn_.burst((-.12, YB - .12, 0), a_(2.0), 60, 2.9, .022, 1.7, 8); rn_.burst((.12, YB - .2, 0), a_(2.03), 40, 2.4, .02, 1.3, 9)
    LIE = P(lean=-84, nk=-2, nth=84, nkn=6, fth=98, fkn=34); SINK = P(lean=-104, nk=-22, nth=112, nkn=30, fth=126, fkn=44); LIMP = P(lean=-116, nk=-34, nth=118, nkn=46, fth=134, fkn=58); PULL = P(lean=-20, nk=-26, nth=22, nkn=50, fth=4, fkn=34); AIR = P(lean=6, nk=-22, nth=46, nkn=88, fth=2, fkn=62); LAND = P(lean=26, nk=20, nth=52, nkn=66, fth=26, fkn=62); WEAK = P(lean=13, nk=12, nth=18, nkn=26, fth=-6, fkn=16); HUG = P(lean=15, nk=20, nth=8, nkn=14, fth=-10, fkn=10)
    REACH = P(lean=62, nk=-34, nth=74, nkn=96, fth=34, fkn=96); HAUL = P(lean=-14, nk=8, nth=28, nkn=30, fth=-14, fkn=10); STAND = P(lean=6, nk=8, nth=10, nkn=12, fth=-8, fkn=6); DHUG = P(lean=9, nk=14, nth=10, nkn=12, fth=-8, fkn=8)
    def pose_all(r, t):
        # ---- hero
        hz = K(r, (-5.55, .1), (-4.5, -.42, 's'), (-3, -1.15, 'l'), (-1, -1.9, 'l'), (0, -2.05, 'l')); sway = .03 * math.sin(r * 1.3) * ss((r + 5) / 1.5); lp = K(r, (-8, LIE), (-5.6, LIE), (-4, SINK), (-.8, LIMP))
        hipL = V((-.02 + sway, YB, hz))
        rest = V((-.06, -.62, .5)); drop_ = V((.12, -.86, .06)); up = hipL + V((-.36 + .03 * math.sin(r * 1.7), -.12, .66 + .02 * math.sin(r * 2.3)))
        Wl = mix(mix(tuple(rest + V((0, 0, .012 * math.sin(r * 9) * (r < -6.6)))), tuple(drop_), K(r, (-6.75, 0.), (-6.1, 1., 'i'))), tuple(up), K(r, (-5.3, 0.), (-3.7, 1.)))
        W = V(Wl); hip = hipL; p = lp
        if r >= 0:
            w0 = V(Wl); W = V(K(r, (0, tuple(w0)), (.07, tuple(w0 + V((.02, 0, -.07))), 'o'), (.86, (.04, -.5, .3), 'i'), (1.3, (.36, -.5, 1.66), 'o'), (1.62, (.4, -.5, 1.7)), (2.0, (.4, -.52, 1.13), 'i'), (2.2, (.4, -.52, 1.06), 'o'), (3, (.42, -.54, 1.14)), (4, (.4, -.6, 1.12), 'i'), (7, (.4, -.6, 1.14))))
            p = K(r, (0, lp), (.55, PULL), (.95, PULL), (1.3, AIR), (1.7, AIR), (2.0, LAND, 'i'), (2.25, LAND), (3, WEAK), (3.7, WEAK), (4.0, HUG, 'i'), (7, HUG)); L = p['lean'] * D; tor = V((math.sin(L), 0, math.cos(L))); hang = W + V((-.08, .1, -.53)) - tor * .47; hang.y = YB
            g = K(r, (0, 0.), (.6, 1.)); hip = hipL.lerp(hang, g); gz = K(r, (1.72, 0.), (2.0, 1., 'i')); st = V((K(r, (2, -.1), (3, -.08), (3.7, -.08), (4, .12, 'i'), (4.3, .09)), YB, K(r, (2, .72), (2.2, .64, 'o'), (3, .8), (4, .835)))); hip = hip.lerp(st, gz)
        fhT = None
        if r < -5: fhT = hip + V((-.3, .16, .02)) + V((0, 0, max(0, .05 - hip.z)))
        elif r < 0: fhT = mix(tuple(hip + V((-.3, .16, .05))), tuple(hip + V((-.72 + .03 * math.sin(r * 1.5 + 1), .18, .42))), K(r, (-5, 0.), (-3.4, 1.)))
        else: fhT = K(r, (0, tuple(hipL + V((-.72, .18, .42)))), (.6, tuple(hip + V((-.36, .15, -.05)))), (1.3, tuple(hip + V((-.45, .1, .5)))), (2, tuple(hip + V((-.38, .1, .22)))), (3.6, tuple(hip + V((-.1, .08, -.02)))), (4.4, (.62, -.12, 1.12)))
        J = h.pose(p, (hip.x, YB - K(r, (3.5, 0.), (4, .06))), 0, rz=hip.z, nh=tuple(W), fh=tuple(fhT), breath=.55 if r < -5 or r > 2.4 else .1); W = V(J['nh'])
        # ---- grip frame
        ax = (V(J['nh']) - V(J['ne'])).normalized(); sd = V((0, 1, 0)).cross(ax).normalized(); fr = ax.cross(sd).normalized(); fr = fr if fr.y < 0 else -fr
        come = K(r, (-.34, 1.), (0, 0., 'i')); DW = W + sd * .105 + ax * .115 + (ax * 1.5 + sd * .25) * come
        # ---- dad above the water
        dx = K(r, (.8, .82), (1.3, .8), (2, .84), (3.6, .84), (4, .7, 'i'), (4.3, .72)); dp = K(r, (.7, REACH), (.92, REACH), (1.4, HAUL, 'o'), (1.8, HAUL), (2.1, STAND), (3.7, STAND), (4.0, DHUG, 'i')); dz = K(r, (.7, .62), (.92, .62), (1.4, .87, 'o'), (7, .885))
        sh_ = V(J['fs']); bk = V(J['neck']) + V((-.17, .0, -.16)); pat = .07 * max([math.exp(-abs(r - q) * 9) for q in (4.5, 5.5, 6.5)]); dfh = K(r, (.9, (dx + .1, -.1, .5)), (1.4, (dx + .4, -.1, 1.2)), (2.3, (dx + .3, -.1, 1.1)), (3, tuple(sh_ + V((.05, .02, .07))), 'i'), (3.6, tuple(sh_ + V((.03, .02, .07)))), (4.05, tuple(bk + V((-pat, 0, 0))))) if r > .5 else (dx, 0, .6)
        dJ = dad.pose(dp, (dx, YB + K(r, (3.5, .02), (4, .2))), math.pi, rz=dz, nh=tuple(DW), fh=tuple(dfh))
        if r >= R1: dw = V(dJ['nh']); ad = (V(dJ['ne']) - dw).normalized()
        else: dw = DW; ad = (ax * 1.0 + sd * .16).normalized()
        close_ = K(r, (-.1, 0.), (.02, 1., 'i')); hold = K(r, (.3, 0.), (.62, 1., 'b'))
        gd.wrap(W, ax, sd, fr, .054, dw, close_, tip=-ax); gh.wrap(dw + ad * .05, ad, -sd, fr, .071, W + ax * .02, hold, tip=(ax * .8 - sd * .25 + fr * .25).normalized(), limp=1)
        under = R0 < r < R1; tp.put(dw, ad, V(dJ['ne']) if not under else dw + ad * 1.9, V(dJ['ns']) if not under else dw + ad * 2.6, r, r > -.4)
        return J, dJ, W, ax, sd, hip
    def mode(under, r):
        A.hide_render, U.hide_render = under, not under
        bg[0].default_value = (.03, .05, .2, 1) if under else (.12, .1, .3, 1); bg[1].default_value = .22 if under else .4
        for o in dad.col.objects: pass
        for k in dadobj: k.hide_render = under or r < .4
        for k in tp.objs + gd.objs: k.hide_render = r < -.02
        dad.hand['n'].hide_render = True; [g_.fine(under and r < .22) for g_ in (gh, gd)]
    dadobj = [o for L in ([dad.head, dad.tee, dad.pel, dad.cap, dad.brim], dad.neck.t + dad.neck.b, dad.trunk.t + dad.trunk.b, *[dad.arm[k].t + dad.arm[k].b + dad.leg[k].t + dad.leg[k].b + dad.foot[k].t + dad.foot[k].b + dad.sole[k].t + dad.sole[k].b + [dad.strp[k]] + dad.slv[k].t + dad.slv[k].b + dad.sho[k].t + dad.sho[k].b for k in 'nf'], [dad.hand['f']]) for o in L]
    def camera(r, W, hip, t):
        hb = max([math.exp(-max(0, r - q) * 6) * (r >= q) for q in (-4, -3, -2, -1)] + [0])
        if r < 0:
            loc = Sp(r, (-10, (.5, -5.6, .85)), (-8, (.0, -5.3, .55)), (-6.4, (-.05, -5.1, .48)), (-5.4, (.0, -4.6, .3)), (R0, (.1, -4.4, 0.)), (-3.7, (.35, -4.3, -1.25)), (-1.6, (.75, -3.9, -3.2)), (0, (.5, -3.7, -2.35))); tg = Sp(r, (-10, (-.02, 0, 1.0)), (-8, (-.33, 0, .52)), (-6.7, (-.2, 0, .46)), (-6.0, (-.14, -.3, .3)), (-5.3, (-.17, -.4, .12)), (R0, (-.24, -.4, -.06)), (-3.7, (-.1, -.4, -.75)), (-2.2, (-.12, -.4, -1.5)), (-1, tuple(W)), (0, tuple(W)))
            fv = Sp(r, (-10, 40.), (-8, 25.), (-6.6, 26.5), (-5.6, 30.), (R0, 34.), (-3.6, 47.), (-2.2, 42.), (-1, 19.), (0, 14.5)) * (1 - .025 * hb); ro = Sp(r, (-5.4, 0.), (-4.6, -1.), (-1, -13.), (0, -15.))
        else:
            z = W.z; loc = Sp(r, (0, (.5, -3.7, -2.35)), (.3, (.45, -3.6, -2.6)), (R1, (-.5, -3.9, 0.)), (1.12, (-.85, -4.1, .4)), (2, (-.75, -4.5, .5)), (3, (.1, -4.8, .95)), (4, (.75, -4.9, 1.15)), (7, (1.05, -4.7, 1.2)))
            tg = K(r, (0, tuple(W)), (.45, tuple(mix(tuple(W), tuple(hip), .3))), (R1, (.1, -.4, .1)), (1.12, (.3, -.4, .95), 'o'), (1.6, (.36, -.4, 1.12)), (2, (.32, -.4, .92), 'i'), (3, (.32, -.4, 1.1)), (4, (.36, -.4, 1.2)), (7, (.38, -.4, 1.26)))
            fv = K(r, (0, 14.5), (.05, 13.), (.3, 34., 'o'), (R1, 44.), (1.2, 42.), (2, 40.), (2.15, 37., 'o'), (3, 33.), (4, 27., 'i'), (7, 20., 'l')); ro = K(r, (0, -15.), (.12, -22., 'o'), (R1 + .05, 360., 's'), (1.3, 367., 'o'), (2, 356., 'i'), (3, 361.), (4, 360.))
        return loc, tg, fv, ro
    NE = dict(neM=5.5, neC=5, neG=4.5, live=5, bigscreen=.8); EM = {k: MATS[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for k in NE}
    rest0, ax0 = (-.06, -.62, .5), V((.35, -.3, .88)).normalized()
    def upd(t, a):
        r = bi_(t); J, dJ, W, ax, sd, hip = pose_all(r, t); under = R0 < r < R1; loc, tg, fv, ro = camera(r, W, hip, t); cz = loc[2]
        # phone: in his hand, slips, splashes, sinks beside him, dies on the last heartbeat
        hand_ = W + ax * .27 + V((.01, -.2, 0)); fallk = K(r, (-6.45, 0.), (-6.0, 1., 'i')); pz = K(r, (-6, 0.), (-4.6, -.55, 'o'), (-1, -2.35, 'l'), (0, -2.8, 'l'))
        if r < -6.45: pp, rot = hand_, (-6 * D, 4 * D, 0)
        elif r < -6: q0 = V(rest0) + ax0 * .27 + V((.01, -.2, 0)); pp = q0.lerp(V((.3, -.95, .02)), fallk); rot = mix((-6 * D, 4 * D, 0), (-60 * D, 50 * D, 20 * D), fallk)
        else: pp = V((.3 + .1 * ss((r + 6) / 3), -.95 + .35 * ss((r + 6) / 2), pz)); rot = mix((-60 * D, 50 * D, 20 * D), (-8 * D + .15 * math.sin(r), 24 * D + .3 * math.sin(r * .9), -.25), ss((r + 6) / 2.2))
        if r > .3: pp = V((0, 0, -30))
        buzz = math.sin(t * 160) * (1 if (t * 1.25) % 1 < .55 else 0); pp = V(pp) + V((.0035 * buzz * (r < -2), 0, 0)); ph(pp, rot); on = K(r, (-2.0, 1.), (-1.75, .0, 'i')) if r > -2 else 1; pe.default_value = (1.55 + .25 * abs(buzz)) * on + .01; pl.location = pp + V((-.03, -.22, .04)); pl.data.energy = (3.2 if r < -6 else 9 if under else 4) * on
        # lights
        dive = K(r, (R0, 0.), (-1, 1.)); go = K(r, (0, 0.), (R1, 1., 'i')); hb = max([math.exp(-max(0, r - q) * 5) * (r >= q) for q in (-4, -3, -2, -1)] + [0]); lum = (1 - .62 * dive) * (1 + .25 * hb) if r < 0 else .5 + 1.3 * go + 1.4 * math.exp(-r * 7)
        ce.location = (0, mix(.4, 3.6, dive) if r < 0 else mix(3.6, .2, go), 0); sc_ = mix(1.0, .62, dive) if r < 0 else mix(.62, 1.35, go); ce.scale = (sc_, sc_, 1)
        for o, e, dz_ in ((top_, 520, 2.3), (rU, 640, 1.2)): o.location.z = hip.z + dz_; o.rotation_euler = (V((0, YB, hip.z)) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e * lum
        fU.location.z = hip.z - .3; fU.data.energy = mix(30, 16, dive) if r < 0 else 34; hit.location = W + V((.25, -.5, .25)); hit.data.energy = 20 * math.exp(-max(0, r) * 5) * (r >= -.02)
        bt_ = 1 + .9 * max([math.exp(-(r - q) * 4.5) * (r >= q) for q in range(1, 8)] + [0]); [EM[k].__setattr__('default_value', v * bt_) for k, v in NE.items()]   # the hall lights hit every beat after the pull
        wm.data.energy = 400 * K(r, (.7, 0.), (1.2, 1.)); LQ.data.energy = 620
        # water and air
        rn_.put(ra(r), 0, [(J['head'], .165), (J['ns'], .08)] + ([(dJ['head'], .17), (dJ['fs'], .09)] if r > .6 else [])) if not under or abs(cz) < .3 else None
        if under or abs(cz) < .3:
            B = []; rs = r if r < 0 else r * 3.2
            for i, (x, y, ph0, v, q, w) in enumerate(BB): u = (ph0 + (r + 6) * v * .33) % 1; src = V(J['head']) if i % 3 == 0 else V(J['hip']) if i % 3 == 1 else W; B.append((src + V((x * (.3 + u) + .05 * math.sin(9 * u + w), y, u * 2.4 - .05)) - (V((0, 0, 2.6 * u * ss(r / .6))) if r > 0 else V((0, 0, 0))), q * min(1, u * 6) * (.35 if r < -5.2 else 1)))
            B += [((x, y, z), q * .55) for x, y, z, q in SNOW]
            if r > -.34: B += [(W + V((math.cos(an) * k * (.12 + 1.5 * max(0, r) ** .6), -.1 + .25 * y, math.sin(an) * k * (.12 + 1.3 * max(0, r) ** .6) + .3 * (r < 0))), q * (1.1 if r >= 0 else .5)) for an, k, y, q in DROPB]
            bu.put([q for q in B if q[0][2] < -.01])
        mode(under, r)
        def grade(u):
            if u: q = W if r > -.4 else V(J['head']); s0 = ce.location; e = lum; return dict(shafts=[((V((s0.x - w + k, s0.y - 1, 0)), V((s0.x + w + k, s0.y - 1, 0)), V((k * 2.3 + w * 3.2, YB, hip.z - 1.2)), V((k * 2.3 - w * 3.2, YB, hip.z - 1.2))), col, .17 * e) for k, w, col in ((-.85, .06, (1, .3, .7)), (-.5, .12, (1, .45, .8)), (-.1, .07, (.95, .8, 1)), (.2, .14, (.8, .8, 1)), (.62, .06, (.4, .6, 1)), (.95, .1, (.25, .55, 1)))], halos=[(pp, .2, (.4, .65, 1), .5 * on)] + ([(W, .5, (1, .82, .55), .9 * math.exp(-r * 6))] if r >= 0 else []), focus=7.5, blur=1.2, top=.9, sat=1.25)
            return dict(shafts=[([(LP.x - .1, 1.7, LP.z), (LP.x + .1, 1.7, LP.z), (LP.x + .7, .8, 0), (LP.x - .9, .8, 0)], (1, .72, .42), .2)], halos=[(LP, .24, (1, .72, .42), .6), ((.4, 6.4, 2.9), .55, (1, .5, .3), .16), ((-4, 6.8, 4.5), .5, (1, .12, .6), .2), ((4.6, 6.8, 4.5), .5, (.1, .5, 1), .2)] + ([(pp, .2, (.45, .7, 1), .35 * on)] if r < -5.6 else []), focus=6.2, blur=1.0, top=.72, sat=1.22)
        def wipe(path):   # half in, half out: the other side of the surface is rendered too and the water line runs over the lens
            if abs(cz) >= WZ or not (-5.2 < r < -4 or .5 < r < 1): return
            mode(not under, r); l2 = (loc[0], loc[1], .03 if under else -.03); look(cam, l2, tg, fv, ro); q = path + '.o.png'; shoot(q, ink=9 if S['W'] > 540 else 5, inkz=9); air(q, **grade(not under)); fxgrab.waterline(path, q, under, cz / WZ, t); os.remove(q); mode(under, r); look(cam, loc, tg, fv, ro)
        def paint_(path): fxgrab.apply(path, r, t, HERE, proj(W), proj(W + ax * .3), under)
        cl = (loc[0], loc[1], (min(cz, -.03) if under else max(cz, .03)))
        caps = pop("I CAN'T LET HIM SEE ME LIKE THIS", (.5, .12), 1.2, t, .1, b(-6.0)) + pop("LET'S GO HOME.", (.5, .7), 1.7, t, b(4.5))
        return dict(cam=(cl, tg, fv), roll=ro, caps=caps, shake=kick(t, [b(0), b(1), b(2)], .05, 19, 7) + kick(t, [b(3), b(4)], .02), air=grade(under), post=[wipe, paint_], figs=dict(hero=h, dad=dad) if r > .6 else dict(hero=h), travel=0 if -1.2 < r < .1 or .1 < r < 1.3 else 1)
    return upd
def Sp(r, *ks):
    """camera path through keys (r, value) without ever stopping at one: K() eases to a halt on every key, that is what reads as a jerky camera"""
    if isinstance(ks[0][1], tuple): return tuple(Sp(r, *[(q[0], q[1][i]) for q in ks]) for i in range(len(ks[0][1])))
    X, Y_ = [q[0] for q in ks], [q[1] for q in ks]; n = len(X)
    if r <= X[0]: return Y_[0]
    if r >= X[-1]: return Y_[-1]
    dl = [(Y_[i + 1] - Y_[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]; tn = [dl[0]] + [0 if dl[i - 1] * dl[i] <= 0 else 3 * (X[i + 1] - X[i - 1]) / ((2 * X[i + 1] - X[i] - X[i - 1]) / dl[i - 1] + (X[i + 1] + X[i] - 2 * X[i - 1]) / dl[i]) for i in range(1, n - 1)] + [dl[-1]]
    i = max(j for j in range(n - 1) if r >= X[j]); h = X[i + 1] - X[i]; w = (r - X[i]) / h
    return (2 * w ** 3 - 3 * w * w + 1) * Y_[i] + (w ** 3 - 2 * w * w + w) * h * tn[i] + (3 * w * w - 2 * w ** 3) * Y_[i + 1] + (w ** 3 - w * w) * h * tn[i + 1]
WZ = .3; b = lambda r: DROP + r * .508; bi_ = lambda t: (t - DROP) / .508
R = Reel(__file__, {'grab': s_grab}, max_smear=.0)
if __name__ == '__main__': R.main()
