"""ALL GOOD, beats 50 to 70 (37.40 to 47.58 s): he comes home too late. One camera move without a cut.
It stands behind him in the rain when he bursts through the door and stops dead (50), goes past him and looks where he looks: her photo with a candle, her empty chair, her full plate (54), over to dad (57),
down dad's arm to his hand next to her plate (60.8). His son's raw hand comes down on it (61.6), on 62 dad's hand turns and closes. Slowly back until both sit at the table with her chair between them (66). GO HOME FOR DINNER.
r = beats, 0 = the drop. SHOTS + SETS + FX at the bottom are what the lead joins into scene.py.
film it alone: python3 scene_home.py --beats=50,54,62 --rs 1 --spp 6 --out /tmp/h"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as LEAD
from props import *
from lightkit import *
from wetkit import Storm, wetstone, tick
from fogfx import Mist, source, capsules
from handkit import Grip
from timing import beat, time as at_, BEAT
from weight import spring, settle, legs2
from wear import Wear, disc, plain
B0, B1, COOL = 50, 70, LEAD.COOL
YD = -1.62                             # the wall with the front door
HX, HY = .36, -1.22                    # where he stops, holding himself on the door frame
PALM, FWD = V((-.075, .150, .802)), V((.67, -.74, 0))      # dad's left hand on the table: its fingers touch the rim of her plate
TOP = V((-.030, .118, .872))           # where his son's hand lies on it
SEE, IN, TURN = 52.3, 61.6, 62.0       # the camera leaves him; the hand lands; dad's hand turns
def linked(L, objs):
    """a light that only reaches these things: the street lamp must not shine into the room through a wall that is only there for the lens"""
    k = bpy.data.collections.new('only'); [k.objects.link(o) for o in objs]; L.light_linking.receiver_collection = k
class Front:
    """the front of the house with the open door, seen from the rain. Only the lens sees it, so the light in the room stays the same when it is gone. put(r) swings the door and hides everything once the camera is inside"""
    def __init__(s, c):
        old = set(c.objects); m = brick('brkh', (.23, .115, .095)); fr = wood('dfr', (.30, .19, .11), 2, rough=.45, worn=.9); st = wetstone('paveh', (.05, .055, .07), .40)
        b = Batch(c, 1); [b.box((q * 2.5, YD, 2.0), (4.0, .20, 4.0), m, r=.002) for q in (-1, 1)]; b.box((0, YD, 3.12), (1.0, .20, 1.76), m, r=.002); b.done()
        b = Batch(c); [b.box((q * .465, YD - .02, 1.09), (.085, .30, 2.18), fr, r=.012) for q in (-1, 1)]; b.box((0, YD - .02, 2.20), (1.06, .30, .10), fr, r=.012); b.done()
        rbox((0, YD - 2.62, -.012), (8, 5.0, .03), st, c, idx=3, r=0)
        dm = wood('leaf', (.17, .065, .04), 2, rough=.35, worn=.8); hd = metal('knob', (.72, .50, .18), .25, .1)
        def leaf(): rbox((.42, 0, 1.07), (.84, .045, 2.10), dm, c, r=.008); [rbox((x, q * .026, z), (.29, .016, h), dm, c, r=.012) for q in (-1, 1) for x in (.23, .61) for z, h in ((1.62, .72), (.62, .86))]; [rbox((.775, q * .055, 1.05), (.032, .07, .032), hd, c, r=.012) for q in (-1, 1)]; [rbox((.735, q * .088, 1.05), (.12, .022, .026), hd, c, r=.01) for q in (-1, 1)]
        s.leaf = grp(c, leaf); s.P = V((.70, YD - .20, 1.86)); b = Batch(c, 999); b.box(s.P, (.10, .10, .17), gloss('lant', (1, .66, .34), .3, 7.), r=.02); b.done(); b = Batch(c); ir = metal('lant2', (.05, .05, .06), .4, .4); b.box(s.P + V((0, 0, .11)), (.16, .16, .03), ir); b.box(s.P + V((0, 0, -.10)), (.13, .13, .02), ir); b.box(s.P + V((0, .10, .05)), (.03, .14, .03), ir); b.done()
        s.o = [o for o in c.objects if o not in old]
        for o in s.o: o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        s.o[-1].visible_shadow = False
    def put(s, r, inside): t = (r - B0) * BEAT; s.leaf((-.42, YD + .06, 0), (0, 0, settle(t, 38., 700., 101., 1.5, .42) * D)); [setattr(o, 'hide_render', inside) for o in s.o]
class Tears:
    """one tear after the other: a wet line grows down the round face, its drop falls from the chin. runs = (first beat, beats to run down, side, how long the line gets)"""
    def __init__(s, c, runs, sc=1.): s.R, s.runs = .155 * sc, runs; m = gloss('wetline', (.52, .70, .90), .06, .04); s.l = [Limb(9, m, c, 999) for _ in runs]; s.d = [new(ball(), m, c, 999) for _ in runs]
    def put(s, r, hd, yaw, dip, floor=.80):
        f, sd = V((math.cos(yaw), math.sin(yaw), 0)), V((-math.sin(yaw), math.cos(yaw), 0)); hd = V(hd)
        for (r0, n, side, ln), L, o in zip(s.runs, s.l, s.d):
            def on(u): e = .10 - 1.42 * u - dip; a = side + .05 * math.sin(u * 7 + side * 9); return hd + (f * math.cos(a) * math.cos(e) + sd * math.sin(a) * math.cos(e) + V((0, 0, math.sin(e)))) * s.R * .995
            g = (r - r0) / n; [setattr(q, 'hide_render', g <= 0) for q in L.t + [o]]
            if g <= 0: continue
            k = ln * min(1., g) ** 1.6; L.put([on(k * i / 8) for i in range(9)], .0056 * s.R / .155); p = on(k); fl = max(0., (g - 1.12) * n * BEAT); z = p.z - 4.905 * fl * fl; o.hide_render = z < floor; o.matrix_world = Matrix.Translation((p.x, p.y, z)) @ Matrix.Diagonal((.0115, .0115, .0165 + .012 * min(1, fl * 8), 1))
def ribbon(c, p, w=.036, L=.17):
    """black ribbon across the corner of her photo"""
    m = gloss('mourn', (.012, .011, .014), .45); o = rbox((0, 0, 0), (L, .006, w), m, c, r=.002); o.matrix_world = Matrix.Translation(p) @ Euler((0, 45 * D, 0)).to_matrix().to_4x4(); return o
def s_home(c, cam):
    SITF, SEAT = LEAD.SITF, LEAD.SEAT; LEAD.home(c, 'gone'); d = LEAD.people(c, 0); h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); LEAD.quiet_skin(('hero',), .45, .35); W = Wear(h, c)
    [dinner(c, (x, y, .76), .34, True, k + 1) for k, (x, y) in enumerate(zip(SEAT, (-.12, -.135, -.12)))]; shawl_on_chair(c, 0, .52); CN = LEAD.photo(c); ribbon(c, (.03 + .235 / 2 - .040, 1.606, 1.578 + .28 + .028 - .040))
    cl = light('POINT', tuple(CN + V((0, -.03, .01))), None, 9, (1, .60, .25), .02, c); pool(c, (.10, .9, 2.35), (0, .30, .9), 46, (1, .66, .34), 74, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.0), 330, COOL, 60); ke = light('AREA', (-1.7, -1.8, 2.3), (.1, .1, 1.0), 30, (.46, .60, 1), .9, c); wm = light('AREA', (.2, -1.0, 1.75), (0, .1, .8), 13, (1, .72, .42), .5, c)
    FR = Front(c); body = [o for o in W.obj + [q[0] for q in W.all]] + [h.trunk.o if hasattr(h.trunk, 'o') else h.pel, h.pel] + [q[k] for q in (h.strp,) for k in q] + [q[k].o for q in (h.sole,) for k in q]; LN = light('POINT', tuple(FR.P + V((-.05, -.14, -.04))), None, 26, (1, .66, .34), .05, c); BK = light('AREA', (-1.5, -5.6, 3.4), (.2, -1.2, 1.0), 150, (.50, .64, 1), 1.2, c)
    [linked(L, set(FR.o + body)) for L in (LN, BK)]
    import scene_pay as PAY
    PH, scr, fl_ = PAY.handy(c); fl_.default_value = .02; pl = light('POINT', (0, 0, -5), None, 0, (.55, .75, 1), .05, c)
    gd, gh = Grip('gd', c, MATS['dadB'], r=.031), Grip('gh', c, MATS['heroB'], r=.031); T1, T2 = Tears(c, ((61.0, 2.6, -.40, 1.), (62.6, 2.4, .34, .92), (65.2, 2.2, .02, .8))), Tears(c, ((56.4, 1.7, .36, .96), (57.7, 1.5, -.34, .98), (59.0, 1.5, .10, .85), (63.4, 2.4, .44, .9)), 1.06); MI = Mist(.055, far=8.)
    GR = [gd.palm, gh.palm] + gd.neck.t + gh.neck.t + [o for g in (gd, gh) for L in g.f + [g.th] for o in L.t]; ring = new(tube(), metal('gold', (1., .62, .16), .18, .0), c, 999); rawm = gloss('rawk', (.44, .035, .03), .42); raw = [new(ball(), rawm, c, 999) for _ in range(4)]
    pq = [new(disc(lambda x, y: (x * .040, y * .0125, 0), 2, 0, 5, soft=False), plain('wplast', (.78, .46, .27)), c, fid()), new(disc(lambda x, y: (x * .013, y * .0095, .0010), 2, 0, 6, soft=False), plain('wplast2', (.90, .72, .54)), c, 999)]
    y1, y2 = -PI / 2 + .42, -PI / 2 - .50
    def comes(r):
        """50 to 54: two stumbling steps through the door, stops dead, holds himself on the frame, only his back still breathes. His phone slips out of his hand"""
        t = (r - B0) * BEAT; w = ss((r - 51.0) / .5); br = math.sin(t * 2 * PI * 1.35) * w; yaw = PI / 2 - .10; x = K(r, (50, .20), (51.1, HX)); y = K(r, (50, -2.16), (50.45, -1.62, 'l'), (51.1, HY, 'o')); z = K(r, (50, .79), (50.32, .83), (50.62, .775), (51.0, .80), (51.7, .845)) + .006 * br
        q = P(lean=K(r, (50, 27.), (50.5, 24.), (50.95, 15.), (51.25, 3., 'o'), (52.2, 9.)) + 2.4 * br, nk=K(r, (50, -16.), (51.1, -10.), (51.4, -2.), (52.6, 5.)) - 2. * br)
        ft = PAY_foot; n_ = ft(r, [(.30, -2.30, 0), (50.12, 50.62, (.42, -1.40, 0), .13), (51.05, 51.35, (.45, -1.24, 0), .05)]); f_ = ft(r, [(.16, -2.02, 0), (50.55, 51.0, (.24, -1.16, 0), .11)])
        q.update(legs2((x, y, z), yaw, n_, f_)); J = h.pose(q, (x, y), yaw, rz=z); post = V((.455, YD + .16, 1.30)); hip = V(J['hip']); sh = V(J['fs'])
        fh = V(K(r, (50, (x - .20, y + .34, 1.18)), (50.7, (x - .24, y + .20, 1.02)), (51.3, tuple(sh + V((-.10, .06, -.50))), 'o'), (54, tuple(sh + V((-.10, .05, -.51)))))); nh = V(K(r, (50, (x + .06, y + .42, 1.28)), (50.55, (.40, YD + .22, 1.30)), (51.0, tuple(post)), (54, tuple(post + V((0, 0, -.02))))))
        J = h.pose(q, (x, y), yaw, rz=z, nh=tuple(nh), fh=tuple(fh)); W.put(4, yaw, 0, t, wind=(0, -max(0., 1.2 - t * 2.2), 0), wet=1.); hp = V(J['fh'])
        g0 = 51.55; p0 = hp + V((-.02, .05, .03)); s_ = (r - g0) * BEAT
        if s_ < 0: PH(p0, (0, .12, PI / 2 + 1.2)); lit = 1.
        else: T_ = math.sqrt(2 * (p0.z - .012) / 9.81); u = min(1., s_ / T_); hop_ = .05 * abs(math.sin((s_ - T_) * 22)) * math.exp(-(s_ - T_) * 14) if s_ > T_ else 0.; PH((p0.x - .03 * u, p0.y + .10 * u, max(.012, p0.z - 4.905 * s_ * s_) + hop_), (-PI / 2 * u, .12 * (1 - u), (PI / 2 + 1.2) * (1 - u) + .5 * u)); lit = 1. if s_ < T_ + .55 else 0.
        scr.default_value = 3.4 * lit + .02; pl.location = hp + V((0, .12, 0)) if s_ < 0 else V((p0.x, p0.y + .16, .25)); pl.data.energy = 1.1 * lit; return J
    def sits(r):
        """from 60.6 on he sits in his chair, wet and beaten up. His right hand comes over the table, waits above dad's hand for a breath, comes down on it"""
        b_ = math.sin((r - 60) * 2.1) * .7 + .9 * abs(math.sin((r - 60) * 5.2)) * ss((r - 63) / 1.5); lift = .030 * math.sin(PI * ss((r - TURN) / .75 / .62)); top = TOP + V((0, 0, lift - .004 * K(r, (62.6, 0.), (62.9, 1.), (63.4, .4)))); F = V((-.965, .17, -.10)).normalized()
        p = V(K(r, (60.7, (.44, .10, 1.02)), (61.12, tuple(TOP + V((.075, -.005, .075)))), (61.32, tuple(TOP + V((.050, 0, .066)))), (61.6, tuple(TOP), 'i'), (62, tuple(TOP)))) if r < 62 else top; p.z += .006 * math.sin(r * 23) * (1 - ss((r - 61.3) / .3)); wr = p - F * .108 + V((0, .012, .014))
        q = add(SITF, lean=19 + .8 * b_, nk=K(r, (62, 10.), (64.5, 15.), (70, 17.)) + b_); J = h.pose(q, (.47, .44), y2, rz=.60, nh=(.655, .03, .848), fh=tuple(wr)); W.put(4, y2, 0, at_(r), wet=1.); T1.put(r, J['head'], y2, .32 + .1 * ss((r - 62) / 2)); wr = V(J['fh'])
        curl = K(r, (61.45, .15), (61.7, .0), (62.4, .1), (63.0, 1.3)); L = gh.lay(p, F, (0, 0, 1), wr, spread=.10, curl=curl, thumb=1); N = V((0, 0, 1)); side = N.cross(F)
        for i, (o, f_) in enumerate(zip(raw, L)): a = f_[0].lerp(f_[1], .35) + N * .0265; o.matrix_world = Matrix.Translation(a) @ Matrix((F, side, N)).transposed().to_4x4() @ Matrix.Diagonal((.0145 + .003 * (i % 2), .0125, .0065, 1))
        M_ = Matrix.Translation(p - F * .012 + N * .0372 + side * .012) @ Matrix((F * math.cos(.5) + side * math.sin(.5), side * math.cos(.5) - F * math.sin(.5), N)).transposed().to_4x4(); [setattr(o, 'matrix_world', M_ @ Matrix.Translation((0, 0, .0012 * k))) for k, o in enumerate(pq)]; [setattr(o, 'hide_render', True) for o in (h.hand['f'], *[q[0] for q in ()], *W.raw['R'], *W.hp)]; return J
    def dad(r):
        """alone at three full plates, one hand over his eyes. He hears his son, takes the hand away and looks up (57.6), his head sinks again. When the other hand has closed round his he covers his eyes again"""
        t = at_(r); env = .55 + .45 * math.sin(r * 1.35 + .6); sb = abs(math.sin(t * 8.6)) * env * K(r, (50, .7), (57, .8), (57.8, 1.5), (60.2, 1.1), (62, .9), (64, 1.3), (70, 1.)); up = K(r, (57.3, 0.), (57.9, 1.), (58.8, 1.), (59.7, .15), (62, 0.)); face = K(r, (56.9, 1.), (57.55, 0.), (63.9, 0.), (64.9, 1.)); y_ = y1 + .16 * up
        still = 1 - ss((r - IN) / .15); tr = still * .0028; pd = PALM + V((tr * math.sin(t * 41), 0, tr * .6 * math.sin(t * 53))); pd.z -= .003 * K(r, (IN - .05, 0.), (IN + .05, 1.), (IN + .4, .3)); F = FWD.normalized(); wr = pd - F * .108 + V((0, 0, .012)); q = add(SITF, lean=15 + 1.5 * sb - 3 * up, nk=12 + 1.8 * sb - 15 * up); at = (-.50, .46)
        J = d.pose(q, at, y_, rz=.60 + .004 * sb, nh=(-.70, .06, .86), fh=tuple(wr)); f = V((math.cos(y_), math.sin(y_), 0)); eye = V(J['head']) + V((-.020, -.180, -.022)); rest_ = V((-.690, .075, .850)); nh = mix(tuple(rest_), tuple(eye), face); J = d.pose(q, at, y_, rz=.60 + .004 * sb, nh=nh, fh=tuple(wr)); T2.put(r, J['head'], y_, (27 + 1.5 * sb - 18 * up) * D)
        q_ = (r - TURN) / .75; O = TOP + V((0, 0, .030 * math.sin(PI * ss(q_ / .62)))) - V((0, 0, .004 * K(r, (62.6, 0.), (62.9, 1.), (63.4, .4)))); L = gd.hold(pd, F, V(J['fh']), O, q_, thumb=-1, fwd2=(.22, -.975, 0)); a, b = L[2][1], L[2][2]; e = (b - a).normalized() * .0062; m_ = a.lerp(b, .15); along(ring, m_ - e, m_ + e, .0350); d.hand['f'].hide_render = True; return J
    def upd(t, a):
        r = beat(t); tick(a + 3); ins = r > 53.9
        cm = (Sp(r, (50, (-.10, -4.60, 1.34)), (51.5, (-.10, -4.44, 1.36)), (SEE, (-.13, -4.05, 1.40)), (53.2, (-.17, -2.75, 1.45)), (54.1, (-.05, -1.95, 1.47)), (55.0, (.02, -1.80, 1.46)), (56.0, (.06, -1.62, 1.45)), (57.2, (.06, -1.12, 1.40)), (58.6, (.05, -1.04, 1.38)), (59.8, (.08, -1.02, 1.37)), (61.0, (.15, -1.00, 1.31)), (62.2, (.14, -.99, 1.29)), (63.4, (.12, -1.05, 1.29)), (64.7, (.05, -2.30, 1.43)), (66.1, (.01, -4.25, 1.665)), (67.2, (0, -4.85, 1.72)), (70, (0, -5.10, 1.745))),
              Sp(r, (50, (.04, .2, 1.22)), (51.5, (.03, .2, 1.22)), (SEE, (.03, .4, 1.25)), (53.2, (.05, .8, 1.29)), (54.1, (.08, 1.1, 1.29)), (55.0, (.09, 1.1, 1.29)), (56.0, (.07, 1.05, 1.29)), (57.2, (-.41, .22, 1.27)), (58.6, (-.42, .20, 1.265)), (59.8, (-.41, .19, 1.24)), (61.0, (-.045, .10, .870)), (62.2, (-.02, .095, .868)), (63.4, (-.01, .09, .880)), (64.7, (0, .05, 1.03)), (66.1, (0, 0, 1.13)), (67.2, (0, 0, 1.155)), (70, (0, 0, 1.17))),
              Sp(r, (50, 44.), (51.5, 43.5), (SEE, 42.), (53.2, 40.), (54.1, 39.), (55.0, 38.), (56.0, 37.), (57.2, 29.), (58.6, 27.), (59.8, 26.5), (61.0, 26.), (62.2, 25.), (63.4, 25.5), (64.7, 28.), (66.1, 29.), (70, 29.)))
        look(cam, *cm); bpy.context.view_layer.update(); FR.put(r, ins); on = r >= 60.6
        if on: J = sits(r)
        elif r < 54.4: J = comes(r)
        else: J = h.pose(P(), (2.6, -1.0), PI / 2, rz=.86); W.put(4, PI / 2, 0, t, wet=1.)
        DJ = dad(r); [setattr(o, 'hide_render', not on) for o in [gh.palm] + gh.neck.t + [o for L in gh.f + [gh.th] for o in L.t] + raw + pq]; h.hand['f'].hide_render = on; [setattr(o, 'hide_render', on) for o in W.raw['R'] + W.hp]
        close = K(r, (60.2, 0.), (60.8, 1.), (63.6, 1.), (64.3, 0.)) > .5; gd.fine(close); gh.fine(close)
        if r >= 53.9: PH((0, 0, -20)); pl.data.energy = 0.
        out_ = 1 - ss((r - 53.0) / .8); BK.data.energy, LN.data.energy = 150 * out_, 26 * out_; cl.data.energy = 9 * (1 + .07 * math.sin(t * 11) + .05 * math.sin(t * 17.3 + 1)); foc = Sp(r, (50, 3.6), (51.6, 3.7), (52.6, 5.6), (53.4, 4.6), (54.1, 3.4), (56.0, 3.0), (57.2, 1.44), (59.8, 1.42), (61, 1.24), (63.4, 1.26), (64.7, 2.6), (66.1, 4.7), (67.2, 5.4), (70, 5.6))
        LA = [source(CN, (1, .62, .28), .10, reach=2.2, core=.02), source((-.98, 1.6, 1.9), COOL, .34, to=(.1, -.6, .8), ang=80, reach=4.5)]; wall = [source(FR.P + V((0, -.05, 0)), (1, .68, .36), .10 * out_, reach=2.)] if out_ > .02 else []
        pre, post = [MI.grab], [lambda p: MI.paint(p, t, LA + wall, capsules(J) + capsules(DJ, 1.06))]
        if r < 54.0:
            sm = Storm([(FR.P, (1, .70, .40), .8), (V((0, -.6, 1.4)), (1, .72, .44), .35), (V((-1.5, -4.6, 3.0)), (.50, .64, 1), 1.2)], lambda x, y: 0., n=2200, box=(-2.4, 2.4, -5.4, YD - .20), top=4.6, near=.9); pre = [sm.depth] + pre; post.append(lambda p: sm.paint(p, a + 3, cm[0], [(J['head'], .16)] if r < 50.4 else [], speed=1.))
        sh = kick(t, [at_(50)], .012, 11, 8) + .0016 * math.sin(t * 5.3) + .0010 * math.sin(t * 8.7 + 1)
        return dict(cam=cm, shake=sh, travel=1, caps=pop('GO HOME FOR DINNER.', (.5, .745), 1.6, t, at_(66.3)), air=dict(focus=foc, blur=1.0, top=.85, sat=1.06, gain=1.14, halos=[(FR.P, .16, (1, .70, .40), .30 * out_)] if out_ > .05 else []), pre=pre, post=post, figs=dict(hero=h, dad=d) if on or r < 53.4 else dict(dad=d))
    return upd
def PAY_foot(r, S_):
    """one foot: stands on its place, then (lifts, lands, next place, height of the arc)"""
    p = S_[0]
    for a_, b_, q, hi in S_[1:]:
        if r >= b_: p = q
        elif r > a_: w = (r - a_) / (b_ - a_); e = ss(w); return (mix(p[0], q[0], e), mix(p[1], q[1], e), hi * math.sin(PI * w) ** .8)
        else: break
    return p
# ---------- what the lead joins ----------
SHOTS, SETS, FX = dict(home=s_home), [(B0, B1, 'home')], dict(cuts=[], hits=[], pulse=[], bursts=[])
class Part(Reel):
    """this part alone, on the clock of the whole reel (frame 1122 = beat 50)"""
    def __init__(s, sets, shots, fx):
        s.dir = LEAD.HERE; B = json.load(open(os.path.join(s.dir, 'beats.json')))['beats']; s.plan = dict(dur=at_(sets[-1][1]), beats='beats.json', sets=[[at_(a), at_(b), n] for a, b, n in sets], fx=fx, detail=0); s.B = B; s.shots = shots; s.sm = 0.; DETAIL['amount'] = 0; s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; s.dur = s.plan['dur']
        s.act = Ramps([], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, B); s.fx.dir = s.dir
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(at_(float(v)) * 30) / 30) for v in q[8:].split(','))]
    Part(SETS, SHOTS, FX).main()
