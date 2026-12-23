"""Ready sets and props for stickfig reels (2026-12-22, lifted from MARRY ME?). Every function takes a collection c.
Sets: room(c, **LIVE, door=0..1, window=(rgb, glow)) gym street store yard club front. Put lights yourself with light(); 540x960 frame, camera about 8.6 m away.
room gym street store furnish themselves (detail.py: shelves, frames, curtains, rug, machines, shops). detail=0 turns it off for one shot.
Props: sofa seat banner balloon ring cake bottle dumbbell crate confetti phone_prop. group(c, fn, pivot) moves any of them as one object."""
import bpy, math, os, random
from stick_stage import *
from stickfig import _me, MATS
from mathutils import Matrix
from detail import dress, pack, CONF as DETAIL
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'MontserratXB.ttf'); V = Vector
OR = (.9, .2, .03)
def group(c, fn, pivot):
    """make props, return put(p, rot) that moves them as one rigid object"""
    old = set(c.objects); fn(); bpy.context.view_layer.update(); P0 = Matrix.Translation(V(pivot)).inverted(); L = [(o, P0 @ o.matrix_world) for o in c.objects if o not in old]
    def put(p, rot=(0, 0, 0)):
        from mathutils import Euler
        M = Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4()
        for o, m in L: o.matrix_world = M @ m
    put.objs = [o for o, _ in L]; return put
def room(c, wall, floor, trim, door=1.0, hall=(1, .8, .5), hall_e=6, window=None, wallpaper=None, detail=None):
    """portrait room: back wall y=1.6, door x .5-1.5, window on the left. door = open amount 0-1"""
    W, F, T = mat('wall', wall, rough=.95), mat('floor', floor, rough=.6), mat('trim', trim)
    y = 1.65
    wi = -.95; box((-2.6, y, 3), (2.3, .1, 6), W, c, idx=1); box((-.225, y, 3), (.45, .1, 6), W, c, idx=1) if window else box((-.725, y, 3), (1.45, .1, 6), W, c, idx=1)
    if window:
        box((wi, y, .55), (1.0, .1, 1.1), W, c, idx=1); box((wi, y, 4.2), (1.0, .1, 3.6), W, c, idx=1)
        box((wi, y + .25, 1.75), (1.2, .02, 1.5), mat('sky', window[0], window[1], ecol=window[0]), c, idx=2).visible_shadow = False
        for z in (1.1, 2.4): box((wi, y - .06, z), (1.12, .1, .07), T, c)
        for x in (wi - .5, wi + .5, wi): box((x, y - .04, 1.75), (.05, .08, 1.3), T, c)
    box((.5, y, 4.1), (1.0, .1, 3.8), W, c, idx=1); box((2.3, y, 3), (2.6, .1, 6), W, c, idx=1); box((0, 0, -.05), (7, 14, .1), F, c, idx=3)
    for i in range(-14, 15): box((i * .3, -1.5, .001), (.012, 6.2, .004), mat('gap', tuple(x * .72 for x in floor)), c, idx=3)
    box((-1.4, y - .07, .07), (2.8, .03, .14), T, c); box((2.3, y - .07, .07), (2.5, .03, .14), T, c)
    for x in (-.03, 1.03): box((x, y - .06, 1.1), (.08, .1, 2.24), T, c)
    box((.5, y - .06, 2.24), (1.14, .1, .09), T, c)
    box((.5, y + 1.3, 1.2), (3, .02, 3), mat('hall', hall, hall_e, ecol=hall), c, idx=4); box((.5, y + .7, -.04), (1.6, 1.3, .1), F, c, idx=3)
    a = door * 100 * D; D0 = mat('door', (.22, .1, .05)); dr_ = box((.99 - .47 * math.cos(a), y - .02 - .47 * math.sin(a) , 1.08), (.94, .05, 2.12), D0, c, rot=(0, 0, a))
    k = V((.99 - .84 * math.cos(a) , y - .84 * math.sin(a), 1.02)); kn_ = new(ball(), mat('knob', (.9, .65, .2), .1), c, nid())
    def setdoor(q):   # 0 closed .. 1 open
        a = q * 100 * D; dr_.location = (.99 - .47 * math.cos(a), y - .02 - .47 * math.sin(a), 1.08); dr_.rotation_euler = (0, 0, a); at(kn_, V((.99 - .84 * math.cos(a), y - .84 * math.sin(a), 1.02)) + V((-.05 * math.sin(a), -.05 * math.cos(a), 0)), .035)
    dress(c, 'room', amount=detail); setdoor(door); return setdoor
def sofa(c, x, y, col, w=1.5):
    m = mat('sofa', col, rough=.9); box((x, y, .27), (w, .7, .3), m, c); box((x, y + .3, .6), (w, .2, .6), m, c)
    for s in (-1, 1): box((x + s * w / 2, y, .38), (.17, .74, .52), m, c)
def seat(c, x, y, col=(.1, .16, .28)):   # sofa seen from the side, back on the left
    m = mat('sofa', col, rough=.9); box((x, y + .1, .24), (.95, 1.0, .36), m, c); box((x + .04, y + .1, .45), (.85, .96, .1), m, c); box((x - .5, y + .1, .5), (.2, 1.02, .9), m, c)
SIT = dict(nth=80, nkn=82, fth=68, fkn=60)
def banner(c, word, cols, z=2.62, w=.29, drop=None, y=1.5, sag=.16):
    n = len(word); X = lambda i: (i - (n - 1) / 2) * w; Z = lambda x: z + sag * (x / (n * w / 2)) ** 2; pts = [V((X(i) , y, Z(X(i)) + .17)) for i in range(-1, n + 1)]
    cards = {}
    for a, b in zip(pts, pts[1:]): o = new(tube(), mat('string', (.8, .75, .65)), c, 5); along(o, a, b, .008)
    for i, ch in enumerate(word):
        if ch == ' ': continue
        p = V((X(i), y - .02, Z(X(i)))); r = (0, 0, 0)
        if drop and i in drop:
            if drop[i] is None: continue
            p, r = V(drop[i][0]), drop[i][1]
        m = mat('card%d' % (i % len(cols)), cols[i % len(cols)], .12); o = box(p, (w * .9, .015, .36), m, c, rot=r)
        t = text(ch, p, .27, mat('cardt', (1, 1, 1), .5), c, FONT, rot=(math.pi / 2 + r[0], r[1], r[2])); t.pass_index = o.pass_index; q = (o.rotation_euler.to_matrix() @ V((0, -.014, 0))); t.location = p + q; cards[i] = (o, t, p, r)
    return cards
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
def crate(c, p, s=.42, rot=0):
    o = box(p, (s, s, s * .8), mat('crate', (.5, .3, .13), .02, .9), c, rot=(0, 0, rot)); box(V(p) + V((0, -.003, 0)), (s * .16, s * 1.0, s * .805), mat('tape', (.75, .6, .38), .02), c, rot=(0, 0, rot), idx=o.pass_index); return o
def gym(c, detail=None):
    box((0, 1.65, 3), (7, .1, 7), mat('gw', (.1, .11, .14), rough=.95), c, idx=1); box((0, 1.58, 1.05), (7, .02, .09), mat('stripe', (.9, .6, .03), .1), c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('gf', (.05, .052, .06), rough=.55), c, idx=3)
    box((.0, 1.58, 2.75), (2.2, .03, .62), mat('sign', (.02, .02, .03)), c); t = text('NO DAYS OFF', (0, 1.55, 2.75), .26, mat('signt', (1, .62, .06), 1.5), c, FONT); t.pass_index = 999
    m = mat('rack', (.3, .04, .04)); [box((x, 1.2, .8), (.07, .3, 1.6), m, c) for x in (-1.65, -.75)]
    for z in (.45, .95, 1.4):
        box((-1.2, 1.2, z), (.95, .3, .05), m, c)
        for k in range(3): dumbbell(c, -1.5 + k * .3, 1.05, z + .11, .07 + .012 * (z < .9), (0, 1, 0))
    along(new(lathe('bag', [(0, .5), (.03, .95), (.5, 1), (.97, .95), (1, .5)]), mat('bag', (.35, .05, .05)), c, nid()), (1.35, .9, .8), (1.35, .9, 1.9), .2); along(new(tube(), mat('chain', (.5, .5, .55)), c, 5), (1.35, .9, 1.9), (1.35, .9, 4.5), .012)
    dress(c, 'gym', amount=detail)
def street(c, n=7, lamps=(-1.15, 2.6), detail=None):
    [box((0, 9, .1 + k * .2), (40, .1, .201), mat('ns%d' % k, tuple(a_ * (1 - min(1, k / 26)) + b_ * min(1, k / 26) for a_, b_ in zip((.95, .3, .38), (.09, .07, .27))), .62, ecol=tuple(a_ * (1 - min(1, k / 26)) + b_ * min(1, k / 26) for a_, b_ in zip((.95, .3, .38), (.09, .07, .27)))), c, idx=2) for k in range(60)]; rn = random.Random(4)
    for k in range(n):
        x = -3.6 + k * 1.2; h = rn.uniform(2.2, 4.4); box((x, 6, h / 2), (1.15, 1, h), mat('bld%d' % (k % 3), ((.13, .08, .24), (.16, .095, .27), (.11, .07, .21))[k % 3]), c)
        for zz in range(int(h / .55) - 1):
            for q in (-.3, 0, .3):
                if rn.random() < .3 and not (abs(x + q + .15) < .45 and zz in (1, 2, 3)): box((x + q, 5.48, .7 + zz * .55), (.17, .02, .27), mat('win', (1, .62, .3), .75), c, idx=999)
    box((6, 0, -.05), (34, 20, .1), mat('wet', (.045, .05, .075), rough=.16), c, idx=3); box((6, 1.5, .06), (34, 1.4, .14), mat('kerb', (.12, .13, .17), rough=.4), c)
    for x in lamps: along(new(tube(), mat('pole', (.05, .05, .06)), c, nid()), (x, 1.2, 0), (x, 1.2, 3.0), .045); box((x + .28, 1.2, 3.02), (.7, .12, .09), mat('pole', (.05, .05, .06)), c); box((x + .45, 1.15, 2.95), (.3, .1, .05), mat('lmp', (1, .8, .5), 12), c, idx=999); light('SPOT', (x + .45, 1.0, 2.9), (x + .5, -.3, 0), 620, (1, .74, .42), .1, c, 80)
    dress(c, 'street', amount=detail, n=n)
def store(c, bays=(-1.75, -.05, 1.65), detail=None):
    box((-1, 1.65, 3), (12, .1, 7), mat('ww', (.16, .19, .22), rough=.95), c, idx=1); box((0, 0, -.05), (12, 14, .1), mat('wf', (.2, .2, .21), rough=.5), c, idx=3); m = mat('shelf', (.85, .3, .03))
    for x in bays: box((x, 1.2, 1.35), (.07, .5, 2.7), m, c)
    rn = random.Random(2)
    for z in (.12, 1.0, 1.88):
        box(((bays[0] + bays[-1]) / 2, 1.2, z), (bays[-1] - bays[0] + .05, .5, .06), m, c)
        for x in [b + q for b in bays[:-1] for q in (.38, .85, 1.32)]:
            if rn.random() < .85: crate(c, (x + rn.uniform(-.03, .03), 1.1, z + .2), .42 - rn.random() * .08)
    box((0, 1.0, 3.12), (.8, .08, .34), mat('clk', (.01, .01, .015)), c); t = text('02:47', (0, .95, 3.12), .24, mat('red', (1, .06, .04), 3), c, FONT); t.pass_index = 999
    dress(c, 'store', amount=detail)
def yard(c):
    for k in range(95):
        w = min(1, max(0, (k - 42) / 26)); col = (1.0 * (1 - w) + .2 * w, .42 * (1 - w) + .12 * w, .2 * (1 - w) + .52 * w); box((0, 9, .2 + k * .13), (20, .1, .131), mat('sk%d' % k, col, .75, ecol=col), c, idx=2)
    o = new(ball(), mat('sun', (1, .85, .5), 3), c, 999); at(o, (-1.6, 8.7, 1.5), .55); [box((-4 + k * 1.3, 7, .7 + .35 * (k % 3)), (1.25, .5, 1.4 + .7 * (k % 3)), mat('far', (.3, .13, .33)), c, idx=2) for k in range(7)]
    box((0, 0, -.05), (14, 20, .1), mat('asph', (.2, .14, .22), rough=.7), c, idx=3); w = mat('truck', (.92, .9, .86), .04); y = 1.3
    box((-.45, y, 1.5), (2.5, 1.2, 1.95), w, c); box((-.45, y - .605, .62), (2.5, .02, .16), mat('or', OR, .05), c); i = nid(); box((1.2, y, 1.05), (.75, 1.15, 1.25), mat('cab', (.05, .2, .32), .05), c, idx=i); box((1.3, y - .58, 1.35), (.42, .02, .42), mat('gl', (.12, .2, .3), .1, .1), c); box((.35, y, .45), (2.6, 1.0, .16), mat('ch', (.03, .03, .04)), c)
    for x in (-1.2, 1.15): along(new(tube(), mat('tyre', (.02, .02, .025)), c, nid()), (x, y - .62, .33), (x, y - .4, .33), .33); along(new(tube(), mat('rim', (.6, .6, .65)), c, nid()), (x, y - .64, .33), (x, y - .6, .33), .16)
    for ch, x, cc in (('M', -.78, BC[0]), ('E', -.18, BC[1])): p = V((x, y - .63, 1.86)); o = box(p, (.5, .02, .62), mat('k' + ch, cc, .12), c); t = text(ch, p + V((0, -.02, 0)), .5, mat('cardt', (1, 1, 1), .5), c, FONT); t.pass_index = o.pass_index
    # the depot behind the truck: lit upper windows, wall lamps, cypress trees, parking lines, bollard lights
    dw, dk = mat('dep', (.42, .27, .3), rough=.9), mat('dept', (.16, .11, .18)); box((-.2, 3.6, 2.0), (4.4, .6, 4.0), dw, c); box((-.2, 3.5, 4.05), (4.7, .9, .14), dk, c); box((-.2, 3.27, 2.72), (4.4, .04, .08), dk, c)
    for x in (-1.75, -.72, .31, 1.34): box((x, 3.27, 3.32), (.86, .04, .84), mat('depw', (1, .78, .42), 1.5), c); box((x, 3.23, 3.32), (.03, .04, .84), dk, c); box((x + .2, 3.22, 3.02), (.24, .02, .24), mat('dsil', (.5, .28, .12), .2), c, idx=999)
    for x, h, r in ((-2.75, 5.2, .5), (2.45, 5.6, .55), (3.05, 4.5, .45)): along(new(lathe('cyp', [(0, .35), (.12, .8), (.35, 1), (.7, .6), (1, .02)]), mat('cyp', (.05, .05, .1), rough=1), c, nid()), (x, 4.3, .1), (x, 4.3, h), r)
    for k in range(-2, 4): box((k * 1.25 - .5, -1.6, .003), (.05, 2.6, .006), mat('line', (.6, .5, .55)), c, idx=3)
    for x in (-1.6, 1.6): box((x, -.75, .2), (.09, .09, .4), dk, c); box((x, -.75, .42), (.1, .1, .07), mat('bol', (1, .75, .35), 8), c, idx=999); light('POINT', (x, -.95, .4), None, 14, (1, .7, .35), .06, c)
    t = text('MOVERS', (-.48, y - .62, 1.26), .4, mat('ink', (.04, .04, .06)), c, FONT); t.pass_index = 999
def club(c):
    box((0, 1.65, 2), (7, .1, 5), mat('cw', (.13, .02, .07), rough=.8), c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('cf', (.05, .02, .05), rough=.18), c, idx=3)
    for z in (1.15, 1.6):
        box((0, 1.45, z), (3.6, .28, .04), mat('sh', (.05, .02, .03)), c); box((0, 1.33, z - .025), (3.6, .01, .012), mat('led', (1, .08, .28), 1.8), c, idx=999); rn = random.Random(int(z * 9))
        for k in range(19):
            x = -1.65 + k * .183; q = rn.choice([(.05, .4, .45), (.5, .08, .2), (.45, .25, .05), (.1, .15, .45)]); i = nid(); m = mat('b%s' % str(q), tuple(v * .5 for v in q), .12, .2)
            if rn.random() < .85 and z < 2: along(new(tube(), m, c, 7), (x, 1.42, z + .02), (x, 1.42, z + .22), .04); along(new(tube(), m, c, 7), (x, 1.42, z + .22), (x, 1.42, z + .31), .016)
    box((0, .95, .5), (3.7, .5, 1.0), mat('bar', (.09, .03, .05), rough=.35), c); box((0, .92, 1.02), (3.8, .62, .06), mat('bart', (.25, .08, .1), rough=.2), c); box((0, .69, .08), (3.7, .01, .02), mat('led', (1, .08, .28), 1.8), c, idx=999)
    pts = [V((.36 * 16 * math.sin(a) ** 3 / 16, 1.55, 2.38 + .36 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)) for a in [2 * math.pi * k / 48 for k in range(49)]]
    nz = pts[27:] + pts[1:23]   # neon heart with a crack: broken at the bottom
    for a, b in zip(nz, nz[1:]): along(new(tube(), mat('neon', (1, .07, .25), 7), c, 999), a, b, .022)
    light('AREA', (0, 1.0, 2.7), (0, -1, .8), 55, (1, .1, .3), .9, c); light('AREA', (3, -2, 2.6), (0, 0, 1), 85, (.15, .45, 1), 1.2, c); light('AREA', (-3, -3, 3), (0, 0, 1), 90, (1, .3, .42), 1.5, c); light('SPOT', (.2, -2.5, 3.8), (0, 0, 1.2), 210, (1, .72, .7), .2, c, 34)
def front(c):
    world((.05, .07, .17), .7); y = 1.0; W = mat('ext', (.12, .15, .24)); T = mat('t2', (.6, .55, .5))
    box((0, y + .1, 1.8), (6, .1, 4), W, c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('por', (.1, .11, .16)), c, idx=3); box((.75, y, 1.1), (1.0, .06, 2.2), mat('d2', (.3, .05, .04)), c)
    for x in (.2, 1.3): box((x, y - .02, 1.14), (.1, .12, 2.34), T, c)
    box((.75, y - .02, 2.3), (1.2, .12, .1), T, c); at(new(ball(), mat('knob', (.9, .65, .2), .2), c, nid()), (.36, y - .1, 1.02), .045); box((.75, y - .3, .03), (1.2, .6, .06), mat('mat', (.25, .2, .15)), c)
    box((.75, y - .045, .04), (.95, .02, .03), mat('gl', (1, .6, .2), 9), c, idx=0); box((-.95, y, 1.65), (1.0, .06, 1.1), mat('dw', (.02, .03, .06)), c)
    for x in (-1.48, -.42, -.95): box((x, y - .02, 1.65), (.07, .1, 1.2), T, c)
    for z in (1.07, 2.23): box((-.95, y - .02, z), (1.13, .1, .07), T, c)
    o = box((-.02, y - .12, 1.95), (.13, .13, .24), mat('lamp', (1, .75, .4), 7), c); light('POINT', (-.02, y - .45, 1.9), None, 32, (1, .72, .4), .08, c)
    light('AREA', (-3, -5, 4), (0, 0, 1), 95, (.5, .62, 1), 2, c)
BC = [(.8, .07, .1), (.85, .35, .4)]
LIVE = dict(wall=(.27, .25, .37), floor=(.2, .125, .1), trim=(.55, .52, .6)); NEW = dict(wall=(.5, .4, .34), floor=(.33, .17, .1), trim=(.85, .82, .76))   # evening flat, warm new home
def phone(c, e=6, turn=42):
    """a real phone: dark body, lit screen turned a little to the viewer so it never reads as a white stick. returns put(pos, rot), glow strength socket, point light.
    Hold it with put(grip(hand, tilt), (0, tilt, 0)): tilt > 0 leans the top away from him, so the screen looks up at his face. 88 degrees = lying on the table, screen up"""
    m, k = mat('ph', (.6, .8, 1), e), mat('phb', (.035, .04, .055), rough=.25)
    def fn():
        for o in (box((0, 0, 0), (.022, .122, .232), k, c), box((-.0115, 0, .002), (.004, .104, .208), m, c)): o.location = Matrix.Rotation(turn * D, 3, 'Z') @ o.location; o.rotation_euler[2] += turn * D
    return group(c, fn, (0, 0, 0)), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], light('POINT', (0, 0, -5), None, 0, (.5, .72, 1), .05, c)
def grip(hand, tilt=.42, up=.07):
    """where a phone sits in the fist: its lower half is behind the hand ball, so it is held, not floating"""
    return V(hand) + V((math.sin(tilt) * up + .012, .045, math.cos(tilt) * up))
# ---------- food and work props (2026-12-22, DID YOU EAT?) ----------
FOOD = dict(sat=1.1, val=1.0, pull=0)   # food is a story prop, so it keeps its full colour
def curve(c, pts, r, m, idx=None):
    """bent tube through pts: noodles, cables, bag handles"""
    k = bpy.data.curves.new('cv', 'CURVE'); k.dimensions = '3D'; k.bevel_depth = r; k.bevel_resolution = 3; q = k.splines.new('NURBS'); q.points.add(len(pts) - 1); q.use_endpoint_u = True; q.order_u = 3
    for a, b in zip(q.points, pts): a.co = (*b, 1)
    o = bpy.data.objects.new('cv', k); k.materials.append(m); o.pass_index = nid() if idx is None else idx; c.objects.link(o); return o
def table(c, x, y, w=.95, d=.62, h=.76, col=(.3, .16, .08)):
    m = mat('table%s' % str(col), col, rough=.7); box((x, y, h - .03), (w, d, .06), m, c); [box((x + sx * (w / 2 - .06), y + sy * (d / 2 - .06), (h - .06) / 2), (.06, .06, h - .06), m, c) for sx in (-1, 1) for sy in (-1, 1)]
def chair(c, x, y, yaw=1, col=(.24, .13, .08)):
    """side view, seat top .5. yaw 1 = the sitter faces right"""
    m = mat('chair%s' % str(col), col, rough=.8); box((x, y, .47), (.42, .42, .06), m, c); [box((x + sx * .18, y + sy * .18, .22), (.045, .045, .45), m, c) for sx in (-1, 1) for sy in (-1, 1)]
    [box((x - yaw * .19, y + sy * .18, .74), (.045, .045, .52), m, c) for sy in (-1, 1)]; [box((x - yaw * .19, y, z), (.035, .34, .09), m, c) for z in (.72, .92)]
def noodles(c, p=(0, 0, 0), w=.3):
    """bowl of plain noodles, origin = bottom of the bowl"""
    rn = random.Random(3); p = V(p); o = pack(c, 'kaykit_restaurant/bowl', p, w=w, **FOOD); h = o.scale.z * max(v.co.z for v in o.data.vertices); i = nid(); m = [mat('nood%d' % k, q, .12) for k, q in enumerate(((.95, .68, .2), (.88, .56, .13)))]; d = new(ball(), m[1], c, i); d.location = p + V((0, 0, h * .7)); d.scale = (w * .42, w * .42, h * .3)
    for k in range(17):
        a0, R0 = rn.uniform(0, 6.28), rn.uniform(.05, .36) * w; z = h * (.86 + rn.uniform(0, .2)); curve(c, [p + V((R0 * math.cos(a0 + j * .75) + .02 * w * math.sin(j * 3), R0 * math.sin(a0 + j * .75), z + .05 * h * math.sin(j * 2.3 + k))) for j in range(7)], .026 * w, m[k % 2], nid() if k % 3 == 0 else i)
def plate(c, p, w=.3): return pack(c, 'kaykit_restaurant/plate', p, w=w, **FOOD)
def chicken(c, p=(0, 0, 0), w=.34):
    """plate with a whole roast chicken and vegetables, origin = bottom of the plate"""
    p = V(p); plate(c, p, w); s = w / .34; sk, dk, bn, i = mat('roast', (.62, .25, .05), .06, .35), mat('roastd', (.5, .17, .03), .04, .35), mat('bone', (.95, .9, .8), .1), nid()
    o = new(ball(), sk, c, i); o.location = p + V((0, .01, .095)) * s; o.scale = (.105 * s, .078 * s, .07 * s)
    for y in (-.05, .06): along(new(lathe('drum', [(0, .25), (.12, .8), (.38, 1), (.75, .5), (1, .22)]), dk, c, nid()), p + V((-.04, y, .1)) * s, p + V((.125, y * 1.25, .135)) * s, .046 * s); j = nid(); along(new(tube(), bn, c, j), p + V((.115, y * 1.25, .133)) * s, p + V((.155, y * 1.3, .143)) * s, .009 * s); at(new(ball(), bn, c, j), p + V((.16, y * 1.3, .145)) * s, .016 * s)
    for a, col in ((3.5, 0), (3.9, 1), (4.3, 0), (4.7, 1), (5.1, 0), (5.5, 1), (2.8, 1), (.2, 0)): at(new(ball(), mat('veg%d' % col, ((.12, .45, .08), (.95, .42, .05))[col], .05), c, nid()), p + V((.125 * math.cos(a), .115 * math.sin(a), .045)) * s, .023 * s)
def pizza(c, p=(0, 0, 0), s=.42, squashed=False):
    p = V(p); b = mat('pbox', (.62, .42, .24), rough=.9); box(p + V((0, 0, .02)), (s, s, .04), b, c); L = box(p + V((0, s / 2, s / 2 + .02)), (s, .03, s), b, c, rot=((-24 if squashed else -8) * D, (7 if squashed else 0) * D, 0)); L.location.y += .08
    o = new(tube(), mat('crust', (.8, .45, .14)), c, nid()); o.location = p + V((0, 0, .04)); o.scale = (s * .42, s * .42, .025); o = new(tube(), mat('chz', (1, .68, .16), .1), c, nid()); o.location = p + V((0, 0, .06)); o.scale = (s * .36, s * .36, .012)
    for a, r in ((0, .22), (1.3, .2), (2.5, .24), (3.9, .2), (5.1, .22), (0, 0)): o = new(tube(), mat('pep', (.75, .08, .04)), c, nid()); o.location = p + V((r * s * math.cos(a), r * s * math.sin(a), .07)); o.scale = (.055 * s / .42, .055 * s / .42, .01)
def cvsheet(c, p=(0, 0, 0), s=1.0):
    """his application: a sheet with an orange portrait, reads at a glance. Faces the camera"""
    p = V(p); w = mat('sheet', (.95, .95, .92), .25); i = nid(); box(p, (.24 * s, .008, .32 * s), w, c, idx=i); f = lambda x, z, a, b, m: box(p + V((x * s, -.007, z * s)), (a * s, .006, b * s), m, c, idx=i); f(-.06, .08, .08, .1, mat('cvp', OR, .2)); g = mat('cvl', (.25, .28, .34)); f(.055, .11, .09, .02, g); f(.055, .07, .09, .014, g)
    for k in range(5): f(0, -.01 - k * .03, .19 - .03 * (k % 2), .012, g)
def bag(c, p=(0, 0, 0), s=1.0):
    p = V(p); m = mat('paper', (.66, .43, .22), rough=.95); i = nid(); box(p + V((0, 0, .19)) * s, (.3 * s, .2 * s, .38 * s), m, c, idx=i); t = text('MOM\'S', p + V((0, -.104, .2)) * s, .085 * s, mat('ink', (.5, .05, .04)), c, FONT); t.pass_index = i
    for k in range(3): along(new(tube(), mat('bread%d' % (k % 2), ((.85, .5, .18), (.2, .5, .12))[k % 2]), c, nid()), p + V((-.08 + k * .08, .02, .34)) * s, p + V((-.1 + k * .1, .02, .52)) * s, .032 * s)
def cart(c, sign="MOM'S KITCHEN", lit=True):
    """street food cart, origin = middle of the wheels on the ground, 1.5 wide. Wheels at x -.45 and .45 (first two returned objects lists)"""
    b, w, t = mat('cartb', (.07, .32, .36), .03), mat('cartw', (.9, .85, .75), .05), mat('tyre', (.03, .03, .035)); y0 = -.36
    box((0, 0, .62), (1.4, .7, .56), b, c); box((0, 0, .93), (1.52, .8, .06), w, c); box((0, y0, .42), (1.4, .02, .07), w, c)
    [box((x, y, 1.45), (.045, .045, 1.0), w, c) for x in (-.68, .68) for y in (-.3, .3)]
    for k in range(8): box((-.7 + (k + .5) * .175, -.08, 1.98), (.175, .98, .035), mat('awn%d' % (k % 2), ((.75, .08, .06), (.93, .88, .8))[k % 2], .06), c, rot=(14 * D, 0, 0)); box((-.7 + (k + .5) * .175, -.555, 1.8), (.175, .03, .13), mat('awn%d' % (k % 2), (1, 1, 1)), c)
    o = box((0, y0 - .015, .68), (1.24, .03, .26), mat('csign', (.04, .035, .04)), c); q = text(sign, (0, y0 - .035, .68), .145, mat('csignt', (1, .75, .25), 2.2 if lit else .3), c, FONT); q.pass_index = o.pass_index
    pack(c, 'kaykit_restaurant/pot_b', (-.42, 0, .96), w=.42, **FOOD); pack(c, 'kaykit_restaurant/crate_tomatoes', (.42, .02, .96), w=.4, **FOOD)
def wheel(c, r=.26):
    t = new(tube(), mat('tyre', (.03, .03, .035)), c, nid()); along(t, (0, -.04, 0), (0, .04, 0), r); t = new(tube(), mat('rim', (.7, .66, .6)), c, nid()); along(t, (0, -.055, 0), (0, .04, 0), r * .66)
    for k in range(3): box((0, -.06, 0), (r * 1.25, .015, .035), mat('spoke', (.2, .2, .22)), c, rot=(0, k * 60 * D, 0))
def bin_(c, x, y, full=0, s=1.0):
    m = mat('bin', (.16, .18, .22), .02, .5); along(new(lathe('binl', [(0, .78), (1, 1), (.985, .9), (.1, .7)]), m, c, nid()), (x, y, 0), (x, y, .46 * s), .2 * s); rn = random.Random(2)
    for k in range(full): g = group(c, lambda: cvsheet(c), (0, 0, 0)); g((x + rn.uniform(-.09, .09), y + .06 - k * .03, .42 * s + rn.uniform(0, .09)), (rn.uniform(-.2, .2), rn.uniform(-.6, .6), rn.uniform(-.3, .3)))
class Mum(Fig):
    """the mother: grey hair in a bun instead of a ponytail, dress with an apron"""
    def __init__(s, name, col, **k): super().__init__(name, col, **{**dict(sc=.94, dress=(.1, .34, .42), hair=(.3, .3, .36), shoes=(.35, .2, .16), emit=.2), **k})
    def pose(s, p, root, yaw=0.0, **k):
        J = super().pose(p, root, yaw, **k); f = V((math.cos(yaw), math.sin(yaw), 0)); hu = (J['head'] - J['neck']).normalized(); at(s.hair, J['head'] - f * .062 * s.sc + hu * .022 * s.sc, .152 * s.sc); q = J['head'] - f * .225 * s.sc + hu * .035 * s.sc; s.tail.put([q, q + hu * .01, q + hu * .02], .07 * s.sc); return J
def neon(c, word, x, y, z, size, col=(1, .55, .16)):
    """sign of single letters, properly spaced. returns the glow sockets, so letters can light up one by one"""
    from PIL import ImageFont
    F = ImageFont.truetype(FONT, 100); W = F.getlength(word); out = []
    for i, ch in enumerate(word):
        if ch == ' ': continue
        m = mat('neon%s%d' % (word, i), col, .1); a = F.getlength(word[:i]) + F.getlength(ch) / 2 - W / 2; text(ch, (x + a * size / 100, y, z), size, m, c, FONT).pass_index = 999; out.append(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
    return out
def ashtray(c, p, butts=5):
    p = V(p); o = new(lathe('ash', [(0, .8), (.7, 1), (1, .95), (.99, .8), (.35, .7)]), mat('ash', (.12, .13, .16), .02, .3), c, nid()); o.location = p; o.scale = (.09, .09, .045); rn = random.Random(1)
    for k in range(butts): a = k * 1.3; q = p + V((.045 * math.cos(a), .04 * math.sin(a), .035)); d = V((math.cos(a + rn.uniform(-1, 1)), math.sin(a), .9)).normalized() * .05; i = nid(); along(new(tube(), mat('cig', (.92, .9, .85)), c, i), q, q + d, .011); along(new(tube(), mat('filt', (.75, .42, .14)), c, i), q + d * .55, q + d, .0115)
def cigarette(c):
    """origin = filter end, points along +x, glowing tip"""
    i = nid(); along(new(tube(), mat('filt', (.75, .42, .14)), c, i), (0, 0, 0), (.04, 0, 0), .0135); along(new(tube(), mat('cig', (.92, .9, .85)), c, i), (.04, 0, 0), (.15, 0, 0), .013); at(new(ball(), mat('tip', (1, .28, .05), 5), c, 999), (.152, 0, 0), .015)
