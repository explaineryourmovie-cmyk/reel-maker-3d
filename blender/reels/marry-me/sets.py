"""MARRY ME? - sets, props and key beats. Usage: python3 scene.py OUTDIR beat[,beat] [rs] [spp]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from stick_stage import *
from stickfig import _me, MATS
FONT = os.path.join(HERE, 'MontserratXB.ttf'); V = Vector
OUT, WHICH, RS, SPP = '.', [], 2, 16   # scene.py (the animated reel) imports this file; run it directly only for stills
if __name__ == '__main__': OUT = sys.argv[1]; WHICH = sys.argv[2].split(','); RS = int(sys.argv[3]) if len(sys.argv) > 3 else 2; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 16
OR, BK, RD = (.9, .2, .03), (.025, .025, .035), (.8, .05, .04)
FR = [((.12, .3, .5), (.95, .75, .1)), ((.15, .4, .25), (.85, .15, .4)), ((.4, .22, .5), (.15, .7, .8))]   # friend tee / party-hat colours
def hero(c, **k): return Fig('hero', c, tee=OR, shorts=BK, shoes=RD, emit=.16, **k)
def girl(c): return Fig('gf', c, sc=.95, dress=(.8, .015, .05), hair=(.1, .045, .03))
def rival(c): return Fig('riv', c, sc=1.04, body=(.3, .31, .38), far=(.17, .18, .23), tee=(.05, .06, .1), shorts=(.03, .03, .05), pants=True, cap=(.02, .02, .03))
def friend(c, i, hat=True): return Fig('fr%d' % i, c, sc=.98, body=(.34, .35, .47), far=(.18, .19, .27), tee=FR[i][0], shorts=(.05, .05, .08), pants=True, hat=FR[i][1] if hat else None)
def room(c, wall, floor, trim, door=1.0, hall=(1, .8, .5), hall_e=6, window=None, wallpaper=None):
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
    setdoor(door); return setdoor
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
def kiss(c, x, y):
    g, r = girl(c), rival(c); r.pose(P(lean=5, nk=12), (x - .17, y), 0, nh=(x + .17, y - .1, 1.05), fh=(x + .2, y + .06, 1.2)); g.pose(P(lean=4, nk=-14, nth=-8, nkn=20), (x + .17, y), math.pi, nh=(x - .1, y - .12, 1.45), fh=(x - .16, y + .1, 1.5)); return g, r
LIVE = dict(wall=(.27, .25, .37), floor=(.2, .125, .1), trim=(.55, .52, .6)); BC = [(.8, .07, .1), (.85, .35, .4)]
CAM = dict(loc=(0, -8.6, 1.75), tgt=(0, 0, 1.42), fov=36)
def cast_hidden(c, lit):
    h = hero(c); h.pose(P(lean=2, nk=0, nth=84, nkn=84, fth=-8, fkn=88), (-.42, -.55), 0, nh=(.08, -.65, 1.0), fh=(.04, -.45, .96)); ring(c, (.13, -.6, 1.06), 1.45)
    f0 = friend(c, 0); f0.pose(P(lean=20, nk=-18, nth=95, nkn=125, fth=70, fkn=120), (-1.3, -.1), 0, nh=(-.93, -.25, .8), fh=(-.91, .05, .8)); cake(c, (-.86, -.1, .84), True, 1.0)
    f1 = friend(c, 1); f1.pose(P(lean=16, nk=-12, nth=92, nkn=120, fth=66, fkn=115, nsh=150, nel=20, fsh=20, fel=50) if lit else P(lean=20, nk=-16, nth=95, nkn=125, fth=70, fkn=120, nsh=30, nel=135, fsh=20, fel=60), (1.38, .35), math.pi)
def crate(c, p, s=.42, rot=0):
    o = box(p, (s, s, s * .8), mat('crate', (.5, .3, .13), .02, .9), c, rot=(0, 0, rot)); box(V(p) + V((0, -.003, 0)), (s * .16, s * 1.0, s * .805), mat('tape', (.75, .6, .38), .02), c, rot=(0, 0, rot), idx=o.pass_index); return o
def gym(c):
    box((0, 1.65, 3), (7, .1, 7), mat('gw', (.1, .11, .14), rough=.95), c, idx=1); box((0, 1.58, 1.05), (7, .02, .09), mat('stripe', (.9, .6, .03), .1), c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('gf', (.05, .052, .06), rough=.55), c, idx=3)
    box((.0, 1.58, 2.75), (2.2, .03, .62), mat('sign', (.02, .02, .03)), c); t = text('NO DAYS OFF', (0, 1.55, 2.75), .26, mat('signt', (1, .62, .06), 1.5), c, FONT); t.pass_index = 999
    m = mat('rack', (.3, .04, .04)); [box((x, 1.2, .8), (.07, .3, 1.6), m, c) for x in (-1.65, -.75)]
    for z in (.45, .95, 1.4):
        box((-1.2, 1.2, z), (.95, .3, .05), m, c)
        for k in range(3): dumbbell(c, -1.5 + k * .3, 1.05, z + .11, .07 + .012 * (z < .9), (0, 1, 0))
    along(new(lathe('bag', [(0, .5), (.03, .95), (.5, 1), (.97, .95), (1, .5)]), mat('bag', (.35, .05, .05)), c, nid()), (1.35, .9, .8), (1.35, .9, 1.9), .2); along(new(tube(), mat('chain', (.5, .5, .55)), c, 5), (1.35, .9, 1.9), (1.35, .9, 4.5), .012)
def street(c, n=7, lamps=(-1.15, 2.6)):
    [box((0, 9, .1 + k * .2), (40, .1, .201), mat('ns%d' % k, tuple(a_ * (1 - min(1, k / 26)) + b_ * min(1, k / 26) for a_, b_ in zip((.95, .3, .38), (.09, .07, .27))), .62, ecol=tuple(a_ * (1 - min(1, k / 26)) + b_ * min(1, k / 26) for a_, b_ in zip((.95, .3, .38), (.09, .07, .27)))), c, idx=2) for k in range(60)]; rn = random.Random(4)
    for k in range(n):
        x = -3.6 + k * 1.2; h = rn.uniform(2.2, 4.4); box((x, 6, h / 2), (1.15, 1, h), mat('bld%d' % (k % 3), ((.13, .08, .24), (.16, .095, .27), (.11, .07, .21))[k % 3]), c)
        for zz in range(int(h / .55) - 1):
            for q in (-.3, 0, .3):
                if rn.random() < .3 and not (abs(x + q + .15) < .45 and zz in (1, 2, 3)): box((x + q, 5.48, .7 + zz * .55), (.17, .02, .27), mat('win', (1, .62, .3), .75), c, idx=999)
    box((6, 0, -.05), (34, 20, .1), mat('wet', (.045, .05, .075), rough=.16), c, idx=3); box((6, 1.5, .06), (34, 1.4, .14), mat('kerb', (.12, .13, .17), rough=.4), c)
    for x in lamps: along(new(tube(), mat('pole', (.05, .05, .06)), c, nid()), (x, 1.2, 0), (x, 1.2, 3.0), .045); box((x + .28, 1.2, 3.02), (.7, .12, .09), mat('pole', (.05, .05, .06)), c); box((x + .45, 1.15, 2.95), (.3, .1, .05), mat('lmp', (1, .8, .5), 12), c, idx=999); light('SPOT', (x + .45, 1.0, 2.9), (x + .5, -.3, 0), 620, (1, .74, .42), .1, c, 80)
def store(c, bays=(-1.75, -.05, 1.65)):
    box((-1, 1.65, 3), (12, .1, 7), mat('ww', (.16, .19, .22), rough=.95), c, idx=1); box((0, 0, -.05), (12, 14, .1), mat('wf', (.2, .2, .21), rough=.5), c, idx=3); m = mat('shelf', (.85, .3, .03))
    for x in bays: box((x, 1.2, 1.35), (.07, .5, 2.7), m, c)
    rn = random.Random(2)
    for z in (.12, 1.0, 1.88):
        box(((bays[0] + bays[-1]) / 2, 1.2, z), (bays[-1] - bays[0] + .05, .5, .06), m, c)
        for x in [b + q for b in bays[:-1] for q in (.38, .85, 1.32)]:
            if rn.random() < .85: crate(c, (x + rn.uniform(-.03, .03), 1.1, z + .2), .42 - rn.random() * .08)
    box((0, 1.0, 3.12), (.8, .08, .34), mat('clk', (.01, .01, .015)), c); t = text('02:47', (0, .95, 3.12), .24, mat('red', (1, .06, .04), 3), c, FONT); t.pass_index = 999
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
def beat(n):
    global S
    for b in (_me, MATS): b.clear()
    cam = setup(540, 960, RS, SPP); c = coll('b'); look(cam, **CAM); ink = dict(ink=9 if RS > 1 else 5, inkz=9); caps = []; A = {}
    if n == 'h1':
        world((.1, .03, .09), .6); club(c); look(cam, (0, -8.6, 1.6), (0, 0, 1.38), 30); g, r_ = girl(c), rival(c); x, y = .05, -.2
        r_.pose(P(lean=6, nk=12, nth=4, nkn=6, fth=-10, fkn=8), (x - .18, y), 0, nh=(x + .2, y - .12, 1.0), fh=(x + .22, y + .06, 1.18)); g.pose(P(lean=5, nk=-14, nth=-8, nkn=70, fth=2, fkn=4), (x + .17, y), math.pi, nh=(x - .33, y - .2, 1.34), fh=(x - .16, y + .1, 1.5))
        box((x - .36, y - .26, 1.42), (.1, .02, .18), mat('ph', (.6, .8, 1), 5), c, rot=(0, -14 * D, 0)); light('POINT', (x - .4, y - .4, 1.45), None, 4, (.55, .75, 1), .05, c); caps = [('CHAT0', None, 1)]; A = dict(halos=[((0, 1.5, 2.36), .75, (1, .08, .5), .42), ((x - .36, y - .3, 1.42), .13, (.5, .75, 1), .5), ((0, .6, .1), .8, (.9, .05, .3), .14)], blur=1.6, focus=8.9, sat=1.2)
    if n in ('b1', 'b2'):
        world((.05, .08, .2), .55); room(c, **LIVE, door=0 if n == 'b1' else .85, window=((.16, .28, .62), 1.2), hall_e=3); banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
        cast_hidden(c, False); light('POINT', (-.8, -.5, 1.35), None, 34, (1, .58, .25), .1, c); light('AREA', (-2.5, -4, 4), (0, 0, 1), 60, (.45, .6, 1), 2, c); light('POINT', (.1, -.95, 1.35), None, 9, (.9, .95, 1), .05, c); light('SPOT', (0, -3, 3.2), (0, 1.5, 2.65), 60, (1, .7, .5), .3, c, 60)
        if n == 'b2': kiss(c, .5, 1.35); light('AREA', (.5, 2.6, 1.6), (.4, -1, .4), 160, (1, .75, .42), .9, c)
        caps = [("SHH! SHE'S COMING!", (.5, .13), 1.3)] if n == 'b1' else []; A = dict(halos=[((-.86, -.3, 1.15), .34, (1, .5, .16), .42), ((.13, -.65, 1.22), .1, (1, .85, .5), .4), ((-.95, 1.6, 1.7), .28, (.3, .42, 1), .2)] + ([((.5, 1.5, 1.2), .5, (1, .75, .4), .4)] if n == 'b2' else []), sat=1.2)
    if n == 'b3':
        world((.5, .4, .3), .5); room(c, **LIVE, door=1, window=((.05, .09, .25), 1)); banner(c, 'MARRY ME?', BC); balloon(c, -1.45, .9, 2.2, (.8, .07, .1)); balloon(c, -1.2, 1.1, 2.0, (.9, .5, .55)); balloon(c, 1.5, 1.1, 2.15, (.8, .07, .1)); sofa(c, -1.1, 1.0, (.1, .16, .25), 1.2)
        cast_hidden(c, True); kiss(c, .5, 1.05); light('AREA', (0, -1.5, 3.3), (0, 0, 0), 130, (1, .86, .66), 1.6, c); light('AREA', (-2, -6, 3), (0, 0, 1), 130, (1, .9, .8), 2, c); confetti(c, 130, (-1.6, 1.6, -1.2, 1.2, .3, 3.2)); caps = [('SURPRI...', (.5, .125), 1.7)]; A = dict(halos=[((.5, 1.5, 1.3), .5, (1, .85, .6), .3), ((.13, -.65, 1.22), .1, (1, .85, .5), .35)], top=.5, gain=.88, sat=1.25)
    dropA = {0: ((-1.25, .55, .02), (90 * D, 0, .4)), 1: ((-.72, 1.46, 2.2), (0, 35 * D, 0)), 2: ((-.5, 1.46, 2.0), (0, 70 * D, 0)), 3: ((.1, .3, .02), (90 * D, 0, -.5)), 4: ((-.4, 1.46, 1.65), (0, 85 * D, 0))}
    dropB = {0: None, 1: None, 2: None, 3: None, 4: None, 8: None}
    WS = [(-1.45, 1.6, 2.4), (-.45, 1.6, 2.4), (.95, -1.5, 0), (-.55, -1.5, 0)]   # window light shaft: window top edge -> floor
    if n == 'b4':
        world((.07, .1, .26), .7); look(cam, (0, -8.6, 1.6), (-.1, 0, 1.47), 31); room(c, **LIVE, door=0, hall_e=.6, window=((.2, .34, .8), 1.3)); banner(c, 'MARRY ME?', BC, drop=dropA); seat(c, -.72, -.1)
        h = hero(c); h.pose(P(lean=30, nk=34, **SIT), (-.42, -.15), 0, rz=.6, nh=(.16, -.3, .8), fh=(.14, .05, .74)); box((.24, -.32, .86), (.1, .02, .17), mat('ph', (.6, .8, 1), 6), c, rot=(0, -20 * D, 0)); light('POINT', (.28, -.5, 1.0), None, 13, (.5, .72, 1), .05, c)
        for x, y, l, a in ((.72, -.5, 0, 0), (.9, -.2, 1, .5)): bottle(c, x, y, l, a)
        ring(c, (.45, -.9, .035), 1.3); light('AREA', (-3, -5, 4), (0, 0, .8), 150, (.5, .62, 1), 2, c); light('SPOT', (-1.0, 4.4, 4.2), (.2, -.9, 0), 2300, (.5, .68, 1), .08, c, 45); caps = [('CHAT', None, 1)]
        A = dict(shafts=[(WS, (.35, .5, 1), .2)], halos=[((.24, -.3, .86), .24, (.45, .7, 1), .5), ((-.95, 1.6, 1.7), .3, (.3, .45, 1), .18)], sat=1.2)
    if n == 'b5':
        world((.5, .52, .66), .75); room(c, **LIVE, door=0, window=((1, .93, .8), 5)); banner(c, 'MARRY ME?', BC, drop=dropA); seat(c, -.95, -.1)
        h = hero(c); h.pose(P(lean=8, nk=-16, **SIT), (-.68, -.2), 0, rz=.6, nh=(-.16, -.35, 1.12), fh=(-.45, .05, .62)); f = friend(c, 0); f.pose(P(lean=20, nk=-6, nth=16, nkn=10, fth=-16, fkn=6), (.52, -.25), math.pi, nh=(-.06, -.37, 1.12), fh=(.6, 0, .85))
        for x, y, l, a in ((1.05, .3, 1, .5), (1.2, -.6, 0, 0)): bottle(c, x, y, l, a)
        light('SPOT', (-1.6, 4.6, 4.6), (.1, -.9, 0), 7000, (1, .84, .6), .08, c, 45); light('AREA', (2, -6, 3.5), (0, 0, 1), 420, (.92, .92, 1), 2.5, c); caps = [('GET UP, BRO.', (.6, .13), 1.3)]
        A = dict(shafts=[(WS, (1, .86, .62), .4)], halos=[((-.95, 1.6, 1.7), .34, (1, .9, .72), .25)], top=.6, gain=.95)
    if n == 'b6':
        world((.2, .22, .32), .5); room(c, **LIVE, door=0, window=((1, .55, .3), 2.6)); banner(c, 'MARRY ME?', BC, drop=dropB, y=1.5)
        h = hero(c); h.pose(P(lean=-3, nk=-20, nsh=-6, nel=12, fsh=6, fel=14), (-.35, -.2), 0); f = friend(c, 0); f.pose(P(lean=2, nk=-8, nsh=50, nel=20), (-1.0, .1), 0, nh=(-.5, -.1, 1.38)); sofa(c, 1.35, 1.0, (.1, .16, .25), .7)
        for k, (x, y, a) in enumerate(((.1, -.7, .3), (.45, -.35, 1.2), (-.05, -1.1, 2.0), (.75, -.8, -.6), (1.05, -.3, .5))): q = V((x, y, .02)); o = box(q, (.26, .36, .012), mat('card%d' % (k % 2), BC[k % 2], .12), c, rot=(0, 0, a)); t = text('MARRY'[k], q + V((0, 0, .012)), .27, mat('cardt', (1, 1, 1), .5), c, FONT, rot=(0, 0, a)); t.pass_index = o.pass_index
        caps = []; A = dict(shafts=[(WS, (1, .82, .55), .34)], halos=[((-.95, 1.6, 1.7), .4, (1, .85, .6), .22), ((.75, 1.45, 2.6), .22, (1, .3, .25), .35)], top=.6); light('SPOT', (-1.6, 4.6, 4.6), (.1, -.9, 0), 5200, (1, .8, .55), .08, c, 45); light('AREA', (2, -6, 3.5), (0, 0, 1), 260, (.95, .92, 1), 2.5, c); light('SPOT', (.55, .2, 3.3), (.3, .9, 2.4), 90, (1, .85, .6), .1, c, 90); light('SPOT', (-.1, -.8, 3.3), (0, -.3, 0), 330, (1, .93, .82), .1, c, 55); light('AREA', (-3, -5, 3), (0, 0, 1), 70, (.7, .8, 1), 2, c)
    if n == 'g1':
        world((.1, .12, .2), .5); gym(c); h = hero(c, far=(.93, .92, .90)); h.pose(P(nth=8, nkn=0, fth=8, fkn=0), (0, -.3), -math.pi / 2, bulk=1.12, nh=(-.33, -.4, 1.8), fh=(.33, -.4, 1.8))
        along(new(tube(), mat('steel', (.7, .72, .78)), c, nid()), (-1.0, -.42, 1.81), (1.0, -.42, 1.81), .02)
        for sg in (-1, 1):
            for x, rr in ((.72, .27), (.82, .27), (.91, .19)): along(new(tube(), mat('pl%d' % int(rr * 100), (.45, .03, .03) if rr > .2 else (.08, .08, .1)), c, nid()), (sg * x, -.42, 1.81), (sg * (x + .07), -.42, 1.81), rr)
        light('SPOT', (0, -1.2, 5.2), (0, -.3, 0), 1100, (1, .92, .8), .12, c, 42); light('AREA', (-3, -5, 3), (0, 0, 1), 80, (.65, .75, 1), 2, c); light('SPOT', (0, -.6, 3.6), (0, 1.6, 2.7), 60, (1, .7, .4), .2, c, 80); caps = [('DAY 90', (.5, .155), 1.4)]; along(new(lathe('lampd', [(0, 1), (.4, .75), (1, .12)]), mat('lsh', (.05, .05, .06)), c, nid()), (0, -.3, 3.62), (0, -.3, 3.82), .34); along(new(tube(), mat('bulb', (1, .95, .85), 9), c, 999), (0, -.3, 3.6), (0, -.3, 3.63), .29); A = dict(shafts=[([(-.28, -.3, 3.6), (.28, -.3, 3.6), (1.35, -.3, 0), (-1.35, -.3, 0)], (1, .92, .78), .26)], halos=[((0, -.3, 3.6), .24, (1, .92, .75), .6)], top=0)
    if n == 'g2':
        world((.08, .11, .24), .7); street(c); h = hero(c); h.pose(P(lean=15, nk=-9, nth=-32, nkn=72, fth=46, fkn=50, nsh=50, nel=70, fsh=-32, fel=80), (-.15, -.4), 0, rz=.87, bulk=1.12); light('AREA', (-3, -5, 4), (0, 0, 1), 170, (.6, .72, 1), 2, c); caps = [('DAY 240', (.5, .10), 1.4), ('RAIN', None, 1)]; A = dict(shafts=[([(-.85, 1.1, 2.93), (-.55, 1.1, 2.93), (.35, .5, 0), (-1.75, .5, 0)], (1, .72, .42), .3)], halos=[((-.7, 1.1, 2.93), .2, (1, .75, .45), .75), ((.3, 8.9, .9), .95, (1, .25, .42), .3)], focus=9.0, blur=.9, top=.55, sat=1.15)
    if n == 'g3':
        world((.2, .24, .3), .5); store(c); h = hero(c); h.pose(P(lean=-7, nk=6, nth=26, nkn=12, fth=-20, fkn=16), (-.3, -.4), 0, bulk=1.15, nh=(.28, -.6, .93), fh=(.3, -.2, .93)); crate(c, (.2, -.36, 1.13), .46); crate(c, (.21, -.36, 1.5), .4, .12)
        f = friend(c, 0, False); f.pose(P(lean=24, nk=-6, nth=20, nkn=26, fth=-14, fkn=10), (1.15, .3), math.pi, nh=(.78, .1, .74), fh=(.78, .45, .74)); crate(c, (.72, .3, .58), .42); crate(c, (.72, .3, .19), .46)
        light('SPOT', (0, -.8, 4.2), (0, -.2, 0), 800, (.85, .95, 1), .2, c, 65); light('AREA', (-3, -5, 3), (0, 0, 1), 90, (.7, .82, 1), 2, c); caps = [('NIGHT SHIFT', (.5, .09), 1.3)]; A = dict(shafts=[([(-.35, -.3, 4.2), (.35, -.3, 4.2), (1.5, -.3, 0), (-1.5, -.3, 0)], (.7, .88, 1), .24)], halos=[((0, .95, 3.12), .2, (1, .1, .08), .35)], blur=1.4, focus=9.0, top=.45)
    if n == 'g4':
        world((.75, .55, .5), .6); yard(c); h = hero(c); h.pose(P(lean=-3, nk=-12, nsh=-8, nel=12, fsh=8, fel=14), (.62, -.5), math.pi, bulk=1.2); f = friend(c, 0, False); f.pose(P(lean=2, nk=-8, nsh=30, nel=20), (1.24, -.3), math.pi, nh=(.78, -.45, 1.4)); light('AREA', (-3.5, -4, 3), (0, 0, 1), 280, (1, .86, .72), 1.5, c); crate(c, (-1.05, -.2, .19), .46); look(cam, (0, -8.6, 1.6), (0, 0, 1.55), 45); caps = [('DAY 900', (.5, .12), 1.4)]; A = dict(halos=[((-.2, 3.2, 3.3), .9, (1, .62, .25), .22), ((-1.6, -.8, .42), .14, (1, .75, .35), .6), ((1.6, -.8, .42), .14, (1, .75, .35), .6)], top=0, focus=11.5, blur=.7, sat=1.18)
    NEW = dict(wall=(.5, .4, .34), floor=(.33, .17, .1), trim=(.85, .82, .76))
    if n == 'b7':
        front(c)
        h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); h.pose(P(lean=3, nk=26, nth=5, nkn=4, fth=-6, fkn=4), (-.3, -.1), 0, bulk=1.22, nh=(.08, -.28, 1.12), fh=(-.2, .1, .76)); box((.12, -.36, 1.2), (.1, .02, .18), mat('ph', (.6, .8, 1), 6), c, rot=(0, -18 * D, 0)); light('POINT', (.16, -.35, 1.42), None, 5, (.5, .72, 1), .05, c)
        caps = [('CHAT2', None, 1), ("shh! he's coming!", (.70, .285), .95)]; A = dict(halos=[((-.02, .9, 1.95), .34, (1, .68, .35), .6), ((.12, -.4, 1.2), .15, (.5, .75, 1), .5), ((.75, .95, .05), .35, (1, .55, .2), .35)], sat=1.18, top=.6)
    if n == 'b8':
        world((.6, .5, .38), .55); room(c, **NEW, door=1, window=((.06, .1, .28), 1), hall=(.05, .08, .2), hall_e=1); banner(c, 'HAPPY B-DAY DAD', [(.95, .55, .08), (.1, .5, .6), (.85, .15, .3)], w=.2 , sag=.12); balloon(c, -1.45, .9, 2.1, (.95, .55, .08)); balloon(c, -1.2, 1.1, 1.95, (.1, .5, .6)); balloon(c, 1.5, 1.1, 2.1, (.85, .15, .3))
        h = Fig('hero', c, tee=OR, shorts=(.03, .035, .07), pants=True, shoes=(.12, .05, .02), emit=.16); h.pose(P(lean=22, nk=8, nth=62, nkn=95, fth=20, fkn=85), (.52, -.2), math.pi, bulk=1.22, nh=(.12, -.32, .72), fh=(.12, 0, .8))
        k = Fig('kid', c, sc=.58, tee=(.08, .35, .75), shorts=(.05, .06, .12), shoes=(.1, .5, .6), hat=(.85, .15, .3)); k.pose(P(lean=12, nk=-10, nth=30, nkn=20, fth=-30, fkn=30), (.1, -.35), 0, nh=(.5, -.5, .8), fh=(.55, -.1, .85))
        w = Fig('wife', c, sc=.95, tee=(.1, .45, .4), skirt=(.85, .8, .7), hair=(.75, .45, .12)); w.pose(P(lean=3), (-.62, .25), 0, nh=(-.25, .1, 1.0), fh=(-.25, .35, 1.0)); cake(c, (-.2, .2, 1.04), True, 1.1)
        f0 = friend(c, 0); f0.pose(P(nsh=165, nel=10, fsh=150, fel=20), (-1.25, .6), 0); f1 = friend(c, 1); f1.pose(P(nsh=160, nel=15, fsh=170, fel=5), (1.42, .5), math.pi)
        light('AREA', (0, -1.5, 3.3), (0, 0, 0), 120, (1, .84, .6), 1.6, c); light('AREA', (-2, -6, 3), (0, 0, 1), 115, (1, .9, .78), 2, c); confetti(c, 130, (-1.6, 1.6, -1.2, 1.2, .4, 3.2), 8); caps = [('SURPRISE!', (.5, .125), 1.9)]; A = dict(halos=[((-.2, .1, 1.35), .22, (1, .7, .3), .4)], top=.55, gain=.85)
    d = os.path.join(OUT, n + '.png'); shoot(d, **ink); air(d, **A); finish(d, caps, n)
FI = os.path.join(HERE, 'Inter560.ttf')
def wa_card(im, q, u):
    """chat that reads like the real app. q: name, status, heart, msgs [(text, me, time, ticks 0/1/2, heart)], typing (seconds or None), bar (typed text or None), y, dy, rows (fixed height)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = im.size; F = lambda s: ImageFont.truetype(FI, int(s * u)); x0, x1, y0 = 120 * u, 960 * u, q.get('y', 88) * u + q.get('dy', 0) * u; f, ft = F(45), F(27)
    hts = [(58 * (m[0].count('\n') + 1) + 62) * u for m in q['msgs']]; body = max(sum(h + 14 * u for h in hts) + (84 * u if q.get('typing') is not None else 0), q.get('body', 0) * u); h = 132 * u + 22 * u + body + (112 * u if q.get('bar') is not None else 8 * u)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(60, 110, 200, 120)); im.paste(ov.filter(ImageFilter.GaussianBlur(18 * u)), (0, 0), ov.filter(ImageFilter.GaussianBlur(18 * u))); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def heart(hx, hy, s): d.polygon([(hx + 16 * math.sin(k / 20 * math.pi) ** 3 * s, hy - (13 * math.cos(k / 20 * math.pi) - 5 * math.cos(k / 10 * math.pi) - 2 * math.cos(k * .15 * math.pi) - math.cos(k * .2 * math.pi)) * s) for k in range(40)], fill=(255, 62, 84))
    def ticks(x, y, n):
        for j in range(n): X = x + j * 11 * u; d.line([(X, y + 12 * u), (X + 7 * u, y + 19 * u), (X + 21 * u, y + 3 * u)], fill=(150, 215, 255) if n > 1 else (190, 215, 205), width=max(1, int(3.4 * u)))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(11, 18, 24, 255), outline=(62, 84, 110, 255), width=max(1, int(3 * u))); d.rounded_rectangle((x0 + 3 * u, y0 + 3 * u, x1 - 3 * u, y0 + 90 * u), 37 * u, fill=(31, 42, 50)); d.rectangle((x0 + 3 * u, y0 + 60 * u, x1 - 3 * u, y0 + 130 * u), fill=(31, 42, 50))
    cx, cy = x0 + 78 * u, y0 + 66 * u; r = 42 * u; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=q.get('col', (208, 44, 54))); d.ellipse((cx - 19 * u, cy - 24 * u, cx + 19 * u, cy + 14 * u), fill=(245, 240, 235)); d.pieslice((cx - 30 * u, cy + 8 * u, cx + 30 * u, cy + 66 * u), 200, 340, fill=(245, 240, 235))
    d.text((x0 + 140 * u, y0 + 22 * u), q['name'], font=F(47), fill=(255, 255, 255)); w = d.textlength(q['name'], font=F(47))
    if q.get('heart'): heart(x0 + 140 * u + w + 36 * u, y0 + 50 * u, 1.25 * u)
    d.text((x0 + 140 * u, y0 + 78 * u), 'typing...' if q.get('typing') is not None else q['status'], font=F(31), fill=(70, 214, 130) if q.get('typing') is not None else (150, 165, 175)); y = y0 + 154 * u
    clip = (int(x0 + 4 * u), int(y0 + 134 * u), int(x1 - 4 * u), int(y0 + h - (108 * u if q.get('bar') is not None else 6 * u)))
    for i, ((tx, me, tm, tk, ht), hh) in enumerate(zip(q['msgs'], hts)):
        an = (q.get('an') or [1] * 9)[i]; base, d0, yk = ov, d, y   # an: 0 = still outside, 1 = in place (slides in like the app)
        if an < 1: lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); y = y + (1 - an) * 130 * u
        w = max(d.textlength(l, font=f) for l in tx.split('\n')) + 56 * u; w = max(w, d.textlength(tx.split('\n')[-1], font=f) + 56 * u + (62 * u if ht else 0), 230 * u); bx = x1 - 26 * u - w if me else x0 + 26 * u
        d.rounded_rectangle((bx, y, bx + w, y + hh), 26 * u, fill=(18, 110, 84) if me else (47, 60, 69)); d.multiline_text((bx + 28 * u, y + 14 * u), tx, font=f, fill=(255, 255, 255), spacing=12 * u)
        if ht: heart(bx + 28 * u + d.textlength(tx.split('\n')[-1], font=f) + 34 * u, y + hh - 80 * u, 1.3 * u)
        d.text((bx + w - (72 if tk else 22) * u, y + hh - 42 * u), tm, font=ft, fill=(175, 200, 200), anchor='ra')
        if tk: ticks(bx + w - 60 * u, y + hh - 38 * u, tk)
        if an < 1:
            cut = lay.crop(clip); sh = int((1 - an) * (260 if me else -420) * u); mv_ = Image.new('RGBA', cut.size, (0, 0, 0, 0)); mv_.paste(cut, (sh, 0)); base.alpha_composite(mv_, clip[:2]); d = d0; y = yk
        y += (hh + 14 * u) * min(1, max(0, an))
    if q.get('typing') is not None:
        d.rounded_rectangle((x0 + 26 * u, y, x0 + 190 * u, y + 72 * u), 26 * u, fill=(47, 60, 69))
        for j in range(3): r = (8 + 5 * max(0, math.sin(q['typing'] * 11 - j))) * u; cx = x0 + (68 + 40 * j) * u; d.ellipse((cx - r, y + 36 * u - r, cx + r, y + 36 * u + r), fill=(205, 215, 220))
    if q.get('bar') is not None:
        yb = y0 + h - 100 * u; d.rounded_rectangle((x0 + 26 * u, yb, x1 - 128 * u, yb + 78 * u), 39 * u, fill=(31, 42, 50)); d.text((x0 + 60 * u, yb + 14 * u), q['bar'] or 'Message', font=F(39), fill=(235, 240, 242) if q['bar'] else (125, 140, 150)); cx, cy = x1 - 70 * u, yb + 39 * u
        d.ellipse((cx - 40 * u, cy - 40 * u, cx + 40 * u, cy + 40 * u), fill=(26, 178, 120)); d.polygon([(cx - 17 * u, cy - 19 * u), (cx + 23 * u, cy), (cx - 17 * u, cy + 19 * u), (cx - 9 * u, cy)], fill=(255, 255, 255))
    im.paste(ov, (0, 0), ov)
def fog(im, q, k):
    """steam on a mirror, wiped away along q['path'] (0-1 screen points) up to q['n'] of its length. q['rect'] = mirror"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W, H = im.size; w, h = W // 4, H // 4; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x0, y0, x1, y1 = q['rect']; d.rounded_rectangle((x0 * w, y0 * h, x1 * w, y1 * h), w // 40, fill=255); p = q['path']; n = q['n'] * (len(p) - 1); pts = [(a * w, b * h) for a, b in p[:int(n) + 1]]
    if n > 0 and int(n) < len(p) - 1: f = n - int(n); a, b = p[int(n)], p[int(n) + 1]; pts.append(((a[0] + (b[0] - a[0]) * f) * w, (a[1] + (b[1] - a[1]) * f) * h))
    if len(pts) > 1:
        R = .1 * w; d.line(pts, fill=0, width=int(2 * R), joint='curve'); [d.ellipse((x - R, y - R, x + R, y + R), fill=0) for x, y in pts]
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(w / 110)), np.float32); r = np.random.default_rng(4); nz = np.asarray(Image.fromarray((r.random((40, 24)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; m = Image.fromarray(np.clip(m * (.72 + .28 * nz) * k, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    im.paste((168, 192, 194), (0, 0), m)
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
        if txt == 'RAIN':
            rn = random.Random(7); ov = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ov)
            for _ in range(330): x, y, l = rn.uniform(0, W * 1.1), rn.uniform(-60, H), rn.uniform(40, 120) * u; sp = 1900 * u * (.8 + .5 * l / (120 * u)) * (pos or 0); x = (x - .16 * sp) % (W * 1.1); y = (y + 60 + sp) % (H + 60) - 60; dr.line([(x, y), (x - l * .16, y + l)], fill=rn.randint(60, 150), width=max(1, int(2 * u)))
            im.paste((185, 200, 235), (0, 0), ov.point(lambda v: int(v * .6))); continue
        if txt == 'WA': wa_card(im, pos, u); continue
        if txt == 'FOG': fog(im, pos, k); continue
        if txt.startswith('CHAT'):
            L = {'CHAT0': [('working late tonight', 0, 1), ('ok babe. going to sleep', 1, 0)], 'CHAT': [("so sorry. it's not what u think", 0, 0)], 'CHAT2': [('i miss you', 0, 0)]}[txt]
            y0 = {'CHAT0': .06, 'CHAT': .055, 'CHAT2': .10}[txt] * H; card = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(card); x0, x1 = 130 * u, 950 * u; h = (155 + 115 * len(L)) * u
            dr.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(14, 18, 24, 240), outline=(70, 90, 115, 255), width=int(3 * u)); dr.ellipse((x0 + 34 * u, y0 + 28 * u, x0 + 104 * u, y0 + 98 * u), fill=(232, 110, 30) if txt == 'CHAT0' else (200, 40, 50)); dr.ellipse((x0 + 54 * u, y0 + 42 * u, x0 + 84 * u, y0 + 72 * u), fill=(245, 240, 235))
            dr.text((x0 + 126 * u, y0 + 40 * u), {'CHAT0': 'BOYFRIEND', 'CHAT': 'GIRLFRIEND', 'CHAT2': 'EX'}[txt], font=F(44), fill=(255, 255, 255)); dr.text((x1 - 34 * u, y0 + 46 * u), {'CHAT0': '23:48', 'CHAT': '02:14', 'CHAT2': '4 years later'}[txt], font=F(30), fill=(140, 155, 175), anchor='ra')
            for k_, (tx, me, ht) in enumerate(L):
                if pos and k_ >= pos.get('n', 9):
                    if pos.get('typing') is not None and k_ == pos.get('n'):   # three typing dots
                        by = y0 + (128 + 115 * k_) * u; bx = x1 - 90 * u - 150 * u; dr.rounded_rectangle((bx, by, bx + 206 * u, by + 98 * u), 28 * u, fill=(24, 122, 84))
                        for j in range(3): r_ = (9 + 5 * max(0, math.sin(pos['typing'] * 12 - j))) * u; cx = bx + (58 + 45 * j) * u; dr.ellipse((cx - r_, by + 49 * u - r_, cx + r_, by + 49 * u + r_), fill=(235, 255, 245))
                    break
                w = dr.textlength(tx, font=F(40)) + (52 * u if ht else 0); by = y0 + (128 + 115 * k_) * u; bx = x1 - 90 * u - w if me else x0 + 34 * u
                dr.rounded_rectangle((bx, by, bx + 56 * u + w, by + 98 * u), 28 * u, fill=(24, 122, 84) if me else (48, 58, 72)); dr.text((bx + 28 * u, by + 24 * u), tx, font=F(40), fill=(255, 255, 255))
                if ht: hx, hy, q_ = bx + w + 8 * u, by + 50 * u, 1.25 * u; dr.polygon([(hx + 16 * math.sin(t_ / 20 * math.pi) ** 3 * q_, hy - (13 * math.cos(t_ / 20 * math.pi) - 5 * math.cos(t_ / 10 * math.pi) - 2 * math.cos(t_ * .15 * math.pi) - math.cos(t_ * .2 * math.pi)) * q_) for t_ in range(40)], fill=(255, 60, 80))
            if pos:   # animated card: slide in from the top, dy in 1080 px
                if pos.get('dy'): card = card.transform(card.size, Image.AFFINE, (1, 0, 0, 0, 1, -pos['dy'] * u))
            im.paste(card, (0, 0), card); continue
        f = F(50 * k); dr = ImageDraw.Draw(im); w = dr.textlength(txt, font=f); x = min(max(pos[0] * W - w / 2, 40 * u), W - 40 * u - w)
        dr.text((x, pos[1] * H), txt, font=f, fill=(255, 255, 255), stroke_width=int(7 * u), stroke_fill=(10, 10, 16))
    im.save(d)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for b in WHICH: beat(b)
