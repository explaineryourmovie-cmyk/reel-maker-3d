"""MARRY ME? - sets, props and key beats. Usage: python3 scene.py OUTDIR beat[,beat] [rs] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from stick_stage import *
from stickfig import _me, MATS
FONT = os.path.join(HERE, 'MontserratXB.ttf'); V = Vector
OUT = sys.argv[1]; WHICH = sys.argv[2].split(','); RS = int(sys.argv[3]) if len(sys.argv) > 3 else 2; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 16
OR, BK, RD = (.9, .2, .03), (.025, .025, .035), (.8, .05, .04)
FR = [((.12, .3, .5), (.95, .75, .1)), ((.15, .4, .25), (.85, .15, .4)), ((.4, .22, .5), (.15, .7, .8))]   # friend tee / party-hat colours
def hero(c, **k): return Fig('hero', c, tee=OR, shorts=BK, shoes=RD, **k)
def girl(c): return Fig('gf', c, sc=.95, tee=(.75, .03, .05), skirt=(.03, .03, .045), hair=(.1, .045, .03))
def rival(c): return Fig('riv', c, sc=1.04, body=(.3, .31, .38), far=(.17, .18, .23), tee=(.05, .06, .1), shorts=(.03, .03, .05), pants=True, cap=(.02, .02, .03))
def friend(c, i): return Fig('fr%d' % i, c, sc=.98, body=(.5, .53, .62), far=(.28, .3, .37), tee=FR[i][0], shorts=(.05, .05, .08), pants=True, hat=FR[i][1])
def room(c, wall, floor, trim, door=1.0, hall=(1, .8, .5), hall_e=6, window=None, wallpaper=None):
    """portrait room: back wall y=1.6, door x .5-1.5, window on the left. door = open amount 0-1"""
    W, F, T = mat('wall', wall, rough=.95), mat('floor', floor, rough=.6), mat('trim', trim)
    y = 1.65
    wi = -.95; box((-2.6, y, 1.7), (2.3, .1, 3.4), W, c, idx=1); box((-.225, y, 1.7), (.45, .1, 3.4), W, c, idx=1) if window else box((-.725, y, 1.7), (1.45, .1, 3.4), W, c, idx=1)
    if window:
        box((wi, y, .55), (1.0, .1, 1.1), W, c, idx=1); box((wi, y, 2.9), (1.0, .1, 1.0), W, c, idx=1)
        box((wi, y + .25, 1.75), (1.2, .02, 1.5), mat('sky', window[0], window[1], ecol=window[0]), c, idx=2).visible_shadow = False
        for z in (1.1, 2.4): box((wi, y - .06, z), (1.12, .1, .07), T, c)
        for x in (wi - .5, wi + .5, wi): box((x, y - .04, 1.75), (.05, .08, 1.3), T, c)
    box((.5, y, 2.8), (1.0, .1, 1.2), W, c, idx=1); box((2.3, y, 1.7), (2.6, .1, 3.4), W, c, idx=1); box((0, 0, -.05), (7, 14, .1), F, c, idx=3)
    for i in range(-14, 15): box((i * .3, -1.5, .001), (.012, 6.2, .004), mat('gap', tuple(x * .55 for x in floor)), c, idx=3)
    box((-1.4, y - .07, .07), (2.8, .03, .14), T, c); box((2.3, y - .07, .07), (2.5, .03, .14), T, c); box((0, y - 5, 3.45), (7, 10.1, .1), mat('ceil', tuple(v * .6 for v in wall)), c, idx=6)
    for x in (-.03, 1.03): box((x, y - .06, 1.1), (.08, .1, 2.24), T, c)
    box((.5, y - .06, 2.24), (1.14, .1, .09), T, c)
    box((.5, y + 1.3, 1.2), (3, .02, 3), mat('hall', hall, hall_e, ecol=hall), c, idx=4); box((.5, y + .7, -.04), (1.6, 1.3, .1), F, c, idx=3)
    a = door * 100 * D; D0 = mat('door', (.22, .1, .05)); box((.99 - .47 * math.cos(a), y - .02 - .47 * math.sin(a) , 1.08), (.94, .05, 2.12), D0, c, rot=(0, 0, a))
    k = V((.99 - .84 * math.cos(a) , y - .84 * math.sin(a), 1.02)); o = new(ball(), mat('knob', (.9, .65, .2), .1), c, nid()); at(o, k + V((-.05 * math.sin(a), -.05 * math.cos(a), 0)), .035)
def sofa(c, x, y, col, w=1.5):
    m = mat('sofa', col, rough=.9); box((x, y, .27), (w, .7, .3), m, c); box((x, y + .3, .6), (w, .2, .6), m, c)
    for s in (-1, 1): box((x + s * w / 2, y, .38), (.17, .74, .52), m, c)
def banner(c, word, cols, z=2.62, w=.29, drop=None, y=1.5, sag=.16):
    n = len(word); X = lambda i: (i - (n - 1) / 2) * w; Z = lambda x: z + sag * (x / (n * w / 2)) ** 2; pts = [V((X(i) , y, Z(X(i)) + .17)) for i in range(-1, n + 1)]
    for a, b in zip(pts, pts[1:]): o = new(tube(), mat('string', (.8, .75, .65)), c, 5); along(o, a, b, .008)
    for i, ch in enumerate(word):
        if ch == ' ': continue
        p = V((X(i), y - .02, Z(X(i)))); r = (0, 0, 0)
        if drop and i in drop:
            if drop[i] is None: continue
            p, r = V(drop[i][0]), drop[i][1]
        m = mat('card%d' % (i % len(cols)), cols[i % len(cols)], .12); o = box(p, (w * .9, .015, .36), m, c, rot=r)
        t = text(ch, p, .27, mat('cardt', (1, 1, 1), .5), c, FONT, rot=(math.pi / 2 + r[0], r[1], r[2])); t.pass_index = o.pass_index; q = (o.rotation_euler.to_matrix() @ V((0, -.014, 0))); t.location = p + q
def balloon(c, x, y, z, col, r=.15):
    i = nid(); o = new(ball(), mat('bal%s' % str(col), col, .06, .3), c, i); o.location = (x, y, z); o.scale = (r, r, r * 1.2); k = new(tube(), mat('string', (.8, .8, .8)), c, 5); along(k, (x, y, z - r * 1.2), (x + .03, y, z - .9), .005)
def ring(c, p, s=1.0, open_=True):
    p = V(p); m = mat('velvet', (.35, .01, .03)); box(p, (.13 * s, .11 * s, .06 * s), m, c); box(p + V((-.075, 0, .07)) * s, (.13 * s, .11 * s, .04 * s), m, c, rot=(0, 75 * D, 0))
    t = bpy.data.meshes.new('tor'); N, M = 24, 8; vs = [((.042 + .009 * math.cos(b)) * math.cos(a), .009 * math.sin(b), (.042 + .009 * math.cos(b)) * math.sin(a)) for a in [2 * math.pi * i / N for i in range(N)] for b in [2 * math.pi * j / M for j in range(M)]]
    t.from_pydata(vs, [], [(i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(N) for j in range(M)])
    o = new(t, mat('gold', (1, .7, .15), .7), c, 999); o.location = p + V((0.01, 0, .07)) * s; o.scale = (s,) * 3; g = new(ball(), mat('gem', (.8, .95, 1), 6), c, 999); at(g, p + V((.01, 0, .125)) * s, .022 * s)
def cake(c, p, lit=True, s=1.0, n=3):
    p = V(p); i = nid()
    for z, r, h, m in ((0, .17, .11, mat('cream', (.95, .85, .75))), (.11, .12, .09, mat('pinkc', (.9, .35, .45)))): o = new(tube(), m, c, nid()); along(o, p + V((0, 0, z)) * s, p + V((0, 0, z + h)) * s, r * s)
    for k in range(n):
        q = p + V(((k - (n - 1) / 2) * .07, 0, .2)) * s; o = new(tube(), mat('cand', (.3, .6, .95)), c, nid()); along(o, q, q + V((0, 0, .09)) * s, .012 * s)
        if lit: f = new(ball(), mat('flame', (1, .55, .12), 14, ecol=(1, .5, .1)), c, 999); f.location = q + V((0, 0, .125)) * s; f.scale = (.016 * s, .016 * s, .034 * s)
def bottle(c, x, y, lying=False, a=0):
    m = mat('glass', (.04, .22, .08), .03, .2); i = nid(); d = V((math.cos(a), math.sin(a) * .5, 0)).normalized() if lying else V((0, 0, 1)); p = V((x, y, .05 if lying else 0))
    for u, v, r in ((0, .2, .045), (.2, .3, .02)): along(new(tube(), m, c, i), p + d * u, p + d * v, r)
def dumbbell(c, x, y, z=.09, r=.09, ax=(1, 0, 0)):
    a = V(ax); i = nid(); p = V((x, y, z)); along(new(tube(), mat('steel', (.6, .62, .68)), c, i), p - a * .16, p + a * .16, .018)
    for s in (-1, 1): along(new(tube(), mat('iron', (.07, .07, .09)), c, nid()), p + a * s * .1, p + a * s * .2, r)
def confetti(c, n, box_, seed=3):
    rn = random.Random(seed); C = [(1, .2, .2), (1, .75, .1), (.2, .6, 1), (.3, .85, .4), (1, .4, .8), (1, 1, 1)]
    for i in range(n): x0, x1, y0, y1, z0, z1 = box_; box((rn.uniform(x0, x1), rn.uniform(y0, y1), rn.uniform(z0, z1)), (.055, .004, .03), mat('cf%d' % (i % 6), C[i % 6], .35), c, rot=[rn.uniform(0, 6) for _ in range(3)], idx=999)
def kiss(c, x, y):
    g, r = girl(c), rival(c); r.pose(P(lean=5, nk=12), (x - .17, y), 0, nh=(x + .17, y - .1, 1.05), fh=(x + .2, y + .06, 1.2)); g.pose(P(lean=4, nk=-14, nth=-8, nkn=20), (x + .17, y), math.pi, nh=(x - .1, y - .12, 1.45), fh=(x - .16, y + .1, 1.5)); return g, r
LIVE = dict(wall=(.34, .25, .22), floor=(.2, .11, .06), trim=(.62, .55, .48)); BC = [(.8, .07, .1), (.85, .35, .4)]
CAM = dict(loc=(0, -8.6, 1.75), tgt=(0, 0, 1.42), fov=36)
def cast_hidden(c, lit):
    h = hero(c); h.pose(P(lean=2, nk=0, nth=84, nkn=84, fth=-8, fkn=88), (-.42, -.55), 0, nh=(.08, -.65, 1.0), fh=(.04, -.45, .96)); ring(c, (.13, -.6, 1.06), 1.45)
    f0 = friend(c, 0); f0.pose(P(lean=20, nk=-18, nth=95, nkn=125, fth=70, fkn=120), (-1.3, -.1), 0, nh=(-.93, -.25, .8), fh=(-.91, .05, .8)); cake(c, (-.86, -.1, .84), True, 1.0)
    f1 = friend(c, 1); f1.pose(P(lean=16, nk=-12, nth=92, nkn=120, fth=66, fkn=115, nsh=150, nel=20, fsh=20, fel=50) if lit else P(lean=20, nk=-16, nth=95, nkn=125, fth=70, fkn=120, nsh=30, nel=135, fsh=20, fel=60), (1.38, .35), math.pi)
def beat(n):
    global S
    for b in (_me, MATS): b.clear()
    cam = setup(540, 960, RS, SPP); c = coll('b'); look(cam, **CAM); ink = dict(ink=9 if RS > 1 else 5, inkz=9); caps = []
    if n in ('b1', 'b2'):
        world((.05, .08, .2), .55); room(c, **LIVE, door=0 if n == 'b1' else .85, window=((.16, .28, .62), 1.2), hall_e=3); banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
        cast_hidden(c, False); light('POINT', (-.8, -.5, 1.35), None, 34, (1, .58, .25), .1, c); light('AREA', (-2.5, -4, 4), (0, 0, 1), 60, (.45, .6, 1), 2, c); light('POINT', (.1, -.95, 1.35), None, 9, (.9, .95, 1), .05, c); light('SPOT', (0, -3, 3.2), (0, 1.5, 2.65), 60, (1, .7, .5), .3, c, 60)
        if n == 'b2': kiss(c, .5, 1.35); light('AREA', (.5, 2.6, 1.6), (.4, -1, .4), 160, (1, .75, .42), .9, c)
        caps = [("SHH! SHE'S COMING!", (.5, .15), 1.3)] if n == 'b1' else []
    if n == 'b3':
        world((.5, .4, .3), .5); room(c, **LIVE, door=1, window=((.05, .09, .25), 1)); banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
        cast_hidden(c, True); kiss(c, .5, 1.05); light('AREA', (0, -1.5, 3.3), (0, 0, 0), 130, (1, .86, .66), 1.6, c); light('AREA', (-2, -6, 3), (0, 0, 1), 130, (1, .9, .8), 2, c); confetti(c, 210, (-1.6, 1.6, -1.2, 1.2, .3, 3.2)); caps = [('SURPRI...', (.5, .145), 1.7)]
    dropA = {0: ((-1.25, .55, .02), (90 * D, 0, .4)), 1: ((-.72, 1.46, 2.2), (0, 35 * D, 0)), 2: ((-.5, 1.46, 2.0), (0, 70 * D, 0)), 3: ((.1, .3, .02), (90 * D, 0, -.5)), 4: ((-.4, 1.46, 1.65), (0, 85 * D, 0))}
    dropB = {0: None, 1: None, 2: None, 3: None, 4: None, 8: None}
    if n == 'b4':
        world((.06, .1, .22), .6); room(c, **LIVE, door=0, window=((.14, .24, .55), 1.4)); banner(c, 'MARRY ME?', BC, drop=dropA); sofa(c, -.75, .75, (.1, .16, .25), 1.5)
        h = hero(c); h.pose(P(lean=-14, nk=48, nth=72, nkn=60, fth=60, fkn=35), (-.55, -.05), 0, rz=.14, nh=(-.12, -.2, .62), fh=(-.35, .1, .3)); box((-.07, -.27, .7), (.1, .02, .17), mat('ph', (.6, .8, 1), 6), c, rot=(0, -20 * D, 0)); light('POINT', (.0, -.3, .85), None, 9, (.5, .72, 1), .05, c)
        for x, y, l, a in ((.7, -.4, 0, 0), (.95, .1, 1, .5), (1.2, -.5, 0, 0), (-1.2, -.7, 1, -.3), (.45, .5, 1, 2.6)): bottle(c, x, y, l, a)
        balloon(c, 1.35, .9, .16, (.5, .05, .07), .11); cake(c, (1.0, .65, .01), False); ring(c, (.35, -.7, .035), 1.2); light('AREA', (-3, -4, 4), (0, 0, .6), 90, (.45, .6, 1), 2, c); light('SPOT', (-.95, 2.3, 2.5), (.2, -1, 0), 260, (.5, .68, 1), .1, c, 50)
        caps = [('CHAT', None, 1)]
    if n == 'b5':
        world((.3, .3, .38), .55); room(c, **LIVE, door=0, window=((1, .9, .7), 5)); banner(c, 'MARRY ME?', BC, drop=dropA); sofa(c, -1.25, .95, (.1, .16, .25), .9)
        h = hero(c); h.pose(P(lean=-8, nk=-18, nth=80, nkn=70, fth=62, fkn=45), (-.75, -.35), 0, rz=.14, nh=(-.3, -.45, .86), fh=(-.95, -.1, .12)); f = friend(c, 0); f.pose(P(lean=34, nk=-10, nth=14, nkn=14, fth=-16, fkn=6), (.45, -.35), math.pi, nh=(-.22, -.46, .84), fh=(.5, -.1, .72)); FIG = f
        for x, y, l, a in ((.95, .1, 1, .5), (1.25, -.6, 0, 0), (.95, -.9, 1, 2.4)): bottle(c, x, y, l, a)
        light('SPOT', (-1.3, 4.2, 3.7), (.2, -.9, 0), 4200, (1, .82, .55), .12, c, 45); light('AREA', (2, -6, 3), (0, 0, 1), 190, (1, .9, .8), 2, c)
        caps = [('GET UP, BRO.', (.6, .15), 1.3)]
    if n == 'b6':
        world((.2, .22, .32), .5); room(c, **LIVE, door=0, window=((1, .55, .3), 2.6)); banner(c, 'MARRY ME?', BC, drop=dropB, y=1.5)
        h = hero(c); h.pose(P(lean=67, nk=-22, nth=-67, nkn=0, fth=-67, fkn=0, nsh=-20, nel=0, fsh=-20, fel=0), (-.42, -.4), 0, rz=.42)
        for x, r in ((-1.3, .07), (-.85, .085), (-.4, .1)): dumbbell(c, x, 1.1, r, r)
        box((1.3, .9, .4), (.6, .45, .05), mat('desk', (.35, .18, .08)), c); box((1.3, .9, .2), (.5, .3, .36), mat('desk', (.35, .18, .08)), c); box((1.3, .95, .56), (.34, .02, .22), mat('lap', (.6, .8, 1), 2), c)
        light('SPOT', (.55, .2, 3.3), (.3, .9, 2.4), 90, (1, .85, .6), .1, c, 90); light('SPOT', (-.1, -.8, 3.3), (0, -.3, 0), 330, (1, .93, .82), .1, c, 55); light('AREA', (-3, -5, 3), (0, 0, 1), 70, (.7, .8, 1), 2, c)
    NEW = dict(wall=(.5, .42, .32), floor=(.3, .17, .08), trim=(.85, .82, .76))
    if n == 'b7':
        world((.05, .07, .17), .7); y = 1.0; W = mat('ext', (.12, .15, .24)); T = mat('t2', (.6, .55, .5))
        box((0, y + .1, 1.8), (6, .1, 4), W, c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('por', (.1, .11, .16)), c, idx=3); box((.75, y, 1.1), (1.0, .06, 2.2), mat('d2', (.3, .05, .04)), c)
        for x in (.2, 1.3): box((x, y - .02, 1.14), (.1, .12, 2.34), T, c)
        box((.75, y - .02, 2.3), (1.2, .12, .1), T, c); at(new(ball(), mat('knob', (.9, .65, .2), .2), c, nid()), (.36, y - .1, 1.02), .045); box((.75, y - .3, .03), (1.2, .6, .06), mat('mat', (.25, .2, .15)), c)
        box((.75, y - .045, .04), (.95, .02, .03), mat('gl', (1, .6, .2), 9), c, idx=0); box((-.95, y, 1.65), (1.0, .06, 1.1), mat('dw', (.02, .03, .06)), c)
        for x in (-1.48, -.42, -.95): box((x, y - .02, 1.65), (.07, .1, 1.2), T, c)
        for z in (1.07, 2.23): box((-.95, y - .02, z), (1.13, .1, .07), T, c)
        o = box((-.02, y - .12, 1.95), (.13, .13, .24), mat('lamp', (1, .75, .4), 7), c); light('POINT', (-.02, y - .45, 1.9), None, 32, (1, .72, .4), .08, c)
        h = Fig('hero', c, tee=(.03, .05, .12), shorts=(.02, .02, .035), pants=True, shoes=(.12, .05, .02)); h.pose(P(lean=3, nk=26, nth=5, nkn=4, fth=-6, fkn=4), (-.3, -.1), 0, bulk=1.22, nh=(.08, -.28, 1.12), fh=(-.2, .1, .76)); box((.12, -.36, 1.2), (.1, .02, .18), mat('ph', (.6, .8, 1), 6), c, rot=(0, -18 * D, 0)); light('POINT', (.16, -.35, 1.42), None, 5, (.5, .72, 1), .05, c)
        light('AREA', (-3, -5, 4), (0, 0, 1), 95, (.5, .62, 1), 2, c); caps = [('CHAT2', None, 1), ("shh! he's coming!", (.70, .285), .95)]
    if n == 'b8':
        world((.6, .5, .38), .55); room(c, **NEW, door=1, window=((.06, .1, .28), 1), hall=(.05, .08, .2), hall_e=1); banner(c, 'HAPPY B-DAY DAD', [(.95, .55, .08), (.1, .5, .6), (.85, .15, .3)], w=.2 , sag=.12); balloon(c, -1.45, .9, 2.1, (.95, .55, .08)); balloon(c, -1.2, 1.1, 1.95, (.1, .5, .6)); balloon(c, 1.5, 1.1, 2.1, (.85, .15, .3))
        h = Fig('hero', c, tee=(.03, .05, .12), shorts=(.02, .02, .035), pants=True, shoes=(.12, .05, .02)); h.pose(P(lean=22, nk=8, nth=62, nkn=95, fth=20, fkn=85), (.52, -.2), math.pi, bulk=1.22, nh=(.12, -.32, .72), fh=(.12, 0, .8))
        k = Fig('kid', c, sc=.58, tee=(.95, .6, .05), shorts=(.1, .2, .5), shoes=(.1, .5, .6), hat=(.85, .15, .3)); k.pose(P(lean=12, nk=-10, nth=30, nkn=20, fth=-30, fkn=30), (.1, -.35), 0, nh=(.5, -.5, .8), fh=(.55, -.1, .85))
        w = Fig('wife', c, sc=.95, tee=(.1, .45, .4), skirt=(.85, .8, .7), hair=(.75, .45, .12)); w.pose(P(lean=3), (-.62, .25), 0, nh=(-.25, .1, 1.0), fh=(-.25, .35, 1.0)); cake(c, (-.2, .2, 1.04), True, 1.1)
        f0 = friend(c, 0); f0.pose(P(nsh=165, nel=10, fsh=150, fel=20), (-1.25, .6), 0); f1 = friend(c, 1); f1.pose(P(nsh=160, nel=15, fsh=170, fel=5), (1.42, .5), math.pi)
        light('AREA', (0, -1.5, 3.3), (0, 0, 0), 120, (1, .84, .6), 1.6, c); light('AREA', (-2, -6, 3), (0, 0, 1), 115, (1, .9, .78), 2, c); confetti(c, 230, (-1.6, 1.6, -1.2, 1.2, .4, 3.2), 8); caps = [('SURPRISE!', (.5, .14), 1.9)]
    d = os.path.join(OUT, n + '.png'); shoot(d, **ink); finish(d, caps, n)
# ---------- post: soft bloom, vignette, fine grain, captions / chat card ----------
def finish(d, caps, n):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.open(d).convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32)
    q = Image.fromarray(np.clip((a - 215) * 6, 0, 255).astype(np.uint8)).resize((W // 4, H // 4)); emi = q.filter(ImageFilter.GaussianBlur(W / 90)).resize((W, H), Image.BILINEAR); a += .22 * np.asarray(emi, np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .5 * np.clip(((xx / W - .5) * 1.1) ** 2 + ((yy / H - .5) * 1.15) ** 2 - .06, 0, 1) * 1.7; a *= v[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); F = lambda s: ImageFont.truetype(FONT, int(s * W / 1080))
    u = W / 1080
    for txt, pos, k in caps:
        if txt.startswith('CHAT'):
            L = [("so sorry. it's not what u think", 0)] if txt == 'CHAT' else [('i miss you', 0)]
            y0 = .055 * H if txt == 'CHAT' else .10 * H; card = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(card); x0, x1 = 170 * u, 910 * u; h = 270 * u
            dr.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(14, 18, 24, 240), outline=(70, 90, 115, 255), width=int(3 * u)); dr.ellipse((x0 + 34 * u, y0 + 28 * u, x0 + 104 * u, y0 + 98 * u), fill=(200, 40, 50)); dr.ellipse((x0 + 54 * u, y0 + 42 * u, x0 + 84 * u, y0 + 72 * u), fill=(245, 240, 235))
            dr.text((x0 + 126 * u, y0 + 40 * u), 'HER', font=F(44), fill=(255, 255, 255)); dr.text((x1 - 34 * u, y0 + 46 * u), '02:14' if txt == 'CHAT' else '4 years later', font=F(30), fill=(140, 155, 175), anchor='ra')
            w = dr.textlength(L[0][0], font=F(36)); dr.rounded_rectangle((x0 + 34 * u, y0 + 130 * u, x0 + 90 * u + w, y0 + 225 * u), 28 * u, fill=(48, 58, 72)); dr.text((x0 + 62 * u, y0 + 154 * u), L[0][0], font=F(36), fill=(255, 255, 255)); im.paste(card, (0, 0), card); continue
        f = F(50 * k); dr = ImageDraw.Draw(im); w = dr.textlength(txt, font=f); x = min(max(pos[0] * W - w / 2, 40 * u), W - 40 * u - w)
        dr.text((x, pos[1] * H), txt, font=f, fill=(255, 255, 255), stroke_width=int(7 * u), stroke_fill=(10, 10, 16))
    im.save(d)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for b in WHICH: beat(b)
