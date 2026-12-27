"""GET UP! shared look (28 Dec): the people and the ring. Every part does `from look import *`, builds with Cast(c) and ring(c).
Heads are blank: who is who reads from hair, size, clothes, scar and blood only.
Stills: python3 stills.py NAME /tmp/out.png [rs] [spp]"""
import sys, os
MY = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(MY, '../../tools'), os.path.join(MY, '../dad-calling-end')]

from ring import *
from stick_stage import *
from propkit import Mum
from captions import finish
HERE = MY
# one signature per person, the same in every scene
DAD = dict(sc=1.06, tee=(.05, .22, .25), shorts=(.72, .70, .66), shoes=(.10, .10, .12), emit=.05)          # teal shirt, WHITE shorts
SON = dict(sc=1.0, tee=OR, shorts=(.025, .025, .035), shoes=(.8, .05, .04), emit=.05)                       # orange shirt, BLACK shorts
BOY = {**SON, 'sc': .62}                                                                                     # the same colours, small
MOM = dict(sc=.98, dress=(.34, .05, .16), shoes=(.12, .05, .06), emit=.05)                                   # wine red dress, young and old
YOUNG, GREY = (.018, .014, .018), (.62, .62, .66)                                                            # black hair, grey hair
GIANT = dict(sc=1.48, tee=(.030, .031, .040), shorts=(.10, .01, .015), shoes=(.05, .05, .06), emit=.03, far=(.55, .55, .6)); GSC = 1.48; GB = 1.35   # bulk for pose()
BLACK_GLOVE = (.030, .030, .038)
class Scar:
    """long red scar over the giant's blank head, from the crown over the 'eye' to the cheek, with stitches. old=True adds a second one (ten years later)"""
    def __init__(s, c, sc=GSC, old=False):
        m = gloss('scarm', (.42, .035, .03), .45, .03); s.R = .1530 * sc; s.n = 2 if old else 1; s.sc = sc; s.L = [Limb(8, m, c, 999) for _ in range(s.n)]; s.x = [[Limb(2, m, c, 999) for _ in range(5)] for _ in range(s.n)]
    def __call__(s, hd, nk, yaw, side=None):
        U = (V(hd) - V(nk)).normalized(); F = V((math.cos(yaw), math.sin(yaw), 0)); F = (F - U * F.dot(U)).normalized(); S_ = U.cross(F); g = side if side is not None else (-1 if S_.y > 0 else 1)
        on = lambda a, e: V(hd) + (F * math.cos(a) * math.cos(e) + S_ * g * math.sin(a) * math.cos(e) + U * math.sin(e)) * s.R
        for i in range(s.n):
            a0, a1, e0, e1 = ((.62, .95, 1.12, -.55), (1.55, 1.12, .35, -.62))[i]; p = lambda u: (a0 + (a1 - a0) * u + .05 * math.sin(u * 7), e0 + (e1 - e0) * u)
            s.L[i].put([on(*p(j / 7)) for j in range(8)], .0072 * s.sc)
            for j, T in enumerate(s.x[i]): a, e = p((j + .7) / 5.4); T.put([on(a - .13, e + .05), on(a + .13, e - .05)], .0046 * s.sc)
class Lace:
    """white lace on a glove's cuff. put(hand, elbow, pull=point where mom holds the two ends, or None: tied, ends hang)"""
    def __init__(s, c): m = mat('lacem', (.95, .94, .90), .10); i = fid(); s.x = [Limb(2, m, c, i) for _ in range(6)]; s.e = [Limb(9, m, c, i) for _ in range(2)]; s.b = [Limb(7, m, c, i) for _ in range(2)]
    def put(s, hand, elbow, pull=None, sc=1.0, cam=(0, -1, 0)):
        h, e = V(hand), V(elbow); d = (h - e).normalized(); n = V(cam) - d * d.dot(V(cam)); n.normalize(); w = d.cross(n); r = .080 * sc; q = lambda a, k: h - d * a * sc + (n * math.cos(k) + w * math.sin(k)) * r; far = V((0, 0, -30))
        for j in range(3): s.x[2 * j].put([q(.02 + .034 * j, -.55), q(.054 + .034 * j, .55)], .0052 * sc); s.x[2 * j + 1].put([q(.02 + .034 * j, .55), q(.054 + .034 * j, -.55)], .0052 * sc)
        k0 = q(.128, 0) + n * .006
        for j, L in enumerate(s.e):
            sg = 1 if j else -1; end = V(pull[j]) if pull else k0 + V((.03 * sg, 0, -.13)) * sc; L.put([k0.lerp(end, i / 8) + V((0, 0, -.010 * math.sin(PI * i / 8))) + (w * sg * .02 * math.sin(PI * i / 8)) for i in range(9)], .0052 * sc)
            s.b[j].put([k0 + (w * sg * .05 * math.sin(PI * i / 6) + d * -.028 * math.sin(2 * PI * i / 6)) * sc if not pull else far + V((0, 0, .01 * i)) for i in range(7)], .0050 * sc)
class Man:
    """Actor + his gloves. pose(...) as usual, gloves follow. gl='nf' which hands wear one"""
    def __init__(s, c, name, spec, col=RED_GLOVE, gl='nf', bulk=1.0): s.a = Actor(name, c, **spec); s.sc = spec['sc']; s.bulk = bulk; s.g = {k: Glove(c, col, 'gl' + name, s.sc) for k in gl}; [setattr(s.a.hand[k], 'hide_render', True) for k in gl]
    def pose(s, *a, **k):
        J = s.a.pose(*a, breath=0, **{'bulk': s.bulk, **k}); [g.put(J[q + 'h'], J[q + 'e']) for q, g in s.g.items()]; return J
def giant(c, old=False, name='giant'):
    m = Man(c, name, GIANT, BLACK_GLOVE, bulk=GB); m.scar = Scar(c, GSC, old); p0 = m.pose
    def pose(p, root, yaw=0., **k): J = p0(p, root, yaw, **k); m.scar(J['head'], J['neck'], yaw); return J
    m.pose = pose; return m
def mom(c, old=False, name=None): return Mum(name or ('momo' if old else 'momy'), c, **MOM, hair=GREY if old else YOUNG)
def lying(x, y, yaw, z=RH, sc=1.0): return dict(p=P(lean=88, nk=6, nth=-86, nkn=6, fth=-80, fkn=16), root=(x, y), yaw=yaw, rz=z + .115 * sc)
def ring(c, warm=False, crowd=True, seed=21):
    """the ring in the hall (canvas height RH, ropes XR YF YB as in dad-calling-end/ring.py), harder light: one white lamp from above, cold blue hall, red edge.
    warm=True = the memory light (old ring in his head). returns dict(corners, right, light lists)"""
    S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; rn = random.Random(seed); world((.30, .17, .08) if warm else (.07, .11, .26), .07)
    keep = op.feed_mat, op.text; dark = gloss('phs', (.2, .3, .5), .3, .4); op.feed_mat = lambda w, e: (gloss('scr0', (.012, .012, .02), .4), dark)
    try: b, pm, sl = op.hall(c, 's1.jpg', 'kiss')
    finally: op.feed_mat = keep[0]
    for o in list(c.objects):   # a fight hall, not the club: no drums, no screen, no club name
        if o.pass_index in (22, 23, 25): bpy.data.objects.remove(o)
    sl.data.energy = 60; ir = MATS['iron']; Z = 6.0; key = (1, .80, .52) if warm else (1, .97, .92); cold = (1, .45, .14) if warm else (.30, .48, 1)
    for x, y in ((-1.2, -.6), (1.2, -.6), (-1.2, 1.7), (1.2, 1.7)): b.box((x, y, Z), (.9, .5, .22), ir); b.tube((x, y, Z), (x, y, 10), .012, ir, 6)
    lm = Batch(c, 999); [lm.box((x, y, Z - .12), (.8, .4, .02), gloss('lampf', key, .3, 5)) for x, y in ((-1.2, -.6), (1.2, -.6), (-1.2, 1.7), (1.2, 1.7))]; lm.done()
    LT = dict(key=light('SPOT', (.0, .2, Z - .2), (0, .3, RH), 2600, key, .22, c, 62, .35), l=light('SPOT', (-3.6, 2.6, 5.0), (0, 0, RH + 1), 1300, cold, .15, c, 50), r=light('SPOT', (3.6, 2.6, 5.0), (0, 0, RH + 1), 1300, (1, .5, .2) if warm else (1, .16, .12), .15, c, 50), fill=light('AREA', (0, -5.5, 3.6), (0, 0, 1.8), 95, (1, .8, .55) if warm else (.75, .84, 1), 2.6, c)); LT['fill'].visible_glossy = False
    op.cone(c, (0, .2, Z - .1), (0, .2, RH + .2), .5, 2.3, key, .05, 'ringbeam'); b.done(); me, base, right, fr, corners = ring_set(c)
    for o in list(c.objects):
        if o.type == 'FONT' and o.data.body == 'CLUB 24': bpy.data.objects.remove(o)
    [put_rope(right[k], k, .3, 0, 0, 0) for k in range(3)]; i = 0
    if crowd:
        for y, n_, st in ((3.35, 9, .6), (3.95, 9, .62), (4.5, 9, .62)):
            for k in range(n_): i += 1; fan(c, (k - (n_ - 1) / 2) * st + (.3 if y == 3.95 else 0) + rn.uniform(-.08, .08), y, i, rn, -PI / 2, i % 3 == 0, .8)
        for sx in (-1, 1):
            for x in (4.1, 4.7):
                for y in (.5, 1.3, 2.1): i += 1; fan(c, sx * x, y + rn.uniform(-.1, .1), i, rn, PI if sx > 0 else 0, i % 4 == 0, .7)
    return dict(corners=corners, right=right, front=fr, light=LT, canvas=me)
def rope_alpha(rg, a): [setattr(x, 'default_value', a) for _, x in rg['front']]   # front ropes nearly gone when the camera is close to them
def picture_of(build, out, rs=1, spp=6):
    """one still: build(c) -> dict(cam=(loc, tgt, fov), roll, caps, air, post)"""
    NOW['t'] = 0.; cam = setup(540, 960, rs, spp); d = build(coll('b')); look(cam, *d['cam'], d.get('roll', 0)); shoot(out, ink=9 if rs > 1 else 5, inkz=9); [q(out) for q in d.get('pre', [])]; air(out, **{**dict(focus=60, blur=1.2, top=.8, sat=1.08, gain=1.1), **d.get('air', {})}); [q(out) for q in d.get('post', [])]; finish(out, d.get('caps', [])); print('still', out, flush=True)
def cap(txt, y=.12, k=1.4, x=.5): return pop(txt, (x, y), k, 9., 0.)
