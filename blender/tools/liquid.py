"""Water that is really thrown (2026-12-25, ALL GOOD: the lorry drowns him in mud, his head falls into the sink).
Liquid(c, name, material, res).put([(place, radius)])   balls that melt together (metaballs): a sheet stretches, tears into tongues, then into drops, all by itself. radius < .008 is left out
thrown(p, v, age, drag)                                  where a drop is, age seconds after it left p with speed v (metres a second)
fan(at_, n, k, v, age, R, ...)                           a sheet that leaves the ground along a line or a ring, with a ragged rim; its foot lifts off after lift[0] seconds
drops(path, p, age, k, d, col)                           small painted drops (blood, sweat) with a tail that runs out to a point
What went wrong before: painted tongues of water looked like bones, a see-through sheet like glass, a pale opaque colour like dust and sand.
Mud water: colour about (.125, .092, .064), roughness .1, coat 1, and TWO small lamps that show in it (visible_glossy stays on): wet = small hard highlights on a dark body.
He is posed as usual, the balls stop at his body: leave out every ball within .5 m of him while it passes, and give him the mud (wear.py mud=) in the same picture.
Turn the lamps off as soon as the water is gone. Size of the balls .05 to .16 m for a lorry, .012 to .03 m for a sink (res .030 and .020)."""
import math, random, bpy
from propkit import *
from hitfx import _px, _unit, _front, _far
class Liquid:
    """a lot of water at once, as one body: balls on real throws that melt together (metaballs), so a sheet stretches, tears into tongues and then into drops by itself. put([(place, radius)])"""
    def __init__(s, c, name, m, res=.034):
        d = s.d = bpy.data.metaballs.new(name); d.resolution = d.render_resolution = res; d.threshold = .6; d.materials.append(m); s.o = bpy.data.objects.new(name, d); c.objects.link(s.o); s.o.pass_index = nid(); s.o.hide_render = True
    def put(s, B):
        B = [q for q in B if q[1] > .008]; s.d.elements.clear(); s.o.hide_render = not B
        for p, r_ in B: e = s.d.elements.new(); e.co = V(p); e.radius = r_ / .575
def thrown(p, v, age, drag=4.): q = V(p) + V(v) * ((1 - math.exp(-drag * age)) / drag) - V((0, 0, 4.9 * age * age)); q.z = max(q.z, .01); return q
def fan(at_, n, k, v, age, R, seed=1, drag=4., life=(.20, .42), rag=.45, lift=(.07, .30)):
    """a sheet of water: at_(u) = where it leaves the ground for u = 0..1, age(u) = how long ago, v(u) = speed of its rim. k balls from the foot to the rim, the rim is ragged"""
    rn = random.Random(seed); o = []
    for i in range(n):
        u = (i + rn.uniform(-.35, .35)) / (n - 1); a_ = age(u); g = 1 - rag * rn.random() ** 1.5; v_ = V(v(u)) * g
        if a_ <= 0: continue
        f = max(0., 1 - max(0., a_ - life[0]) / (life[1] - life[0])) ** .6
        for j in range(k):   # the foot follows the rim after lift[0] seconds: water flies, it does not stand there like a hill
            s_ = (j + rn.uniform(-.3, .3)) / (k - 1); q_ = rn.uniform(.8, 1.2); s_ >= (a_ - lift[0]) / lift[1] and o.append((thrown(at_(u), v_ * (.12 + .88 * max(0., s_)), a_, drag), R * f * (1.25 - .75 * s_) * q_))
    return o
def drops(path, p, age, k=1.0, d=(0, 0, 1), col=(118, 6, 10), T=.6, seed=5):
    """hitfx.drops with real drops: a round head and a tail that runs out to a point (a line with a ball on it looks like a pin)"""
    from PIL import Image, ImageDraw
    p, d = V(p), V(d).normalized()
    if not 0 <= age < T or not _front(p): return
    im = Image.open(path).convert('RGB'); W, H = im.size; Q = 3; rn = random.Random(seed); P = []; c = lambda q, v, t: p + q * v * t - V((0, 0, 4.9 * t * t))
    for i in range(int(12 * k)):
        q = (d + V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(.5, .7))) * .7).normalized(); v = rn.uniform(.8, 3.0); e = rn.uniform(.0022, .0066); a, b = c(q, v, age), c(q, v, max(0, age - .012))
        if _far(a) and _far(b): P.append((_px(a, W, H), _px(b, W, H), max(.9, e * _unit(a, W, H) * (1 - .35 * age / T))))
    if not P: return
    x0, y0 = (int(max(0, min(min(a[i], b[i]) - R for a, b, R in P) - 3)) for i in (0, 1)); x1, y1 = (int(min(m, max(max(a[i], b[i]) + R for a, b, R in P) + 4)) for i, m in ((0, W), (1, H)))
    if x1 <= x0 or y1 <= y0: return
    o = Image.new('L', ((x1 - x0) * Q, (y1 - y0) * Q), 0); dr = ImageDraw.Draw(o)
    for a, b, R in P:
        a, b = ((V((q[0] - x0, q[1] - y0, 0)) * Q) for q in (a, b)); R *= Q; w = b - a; n = V((-w.y, w.x, 0)).normalized() * R * .92 if w.length > 1e-3 else V((0, 0, 0)); dr.ellipse((a.x - R, a.y - R, a.x + R, a.y + R), fill=255); w.length > R and dr.polygon([(a.x + n.x, a.y + n.y), (b.x, b.y), (a.x - n.x, a.y - n.y)], fill=255)
    im.paste(col, (x0, y0), o.resize((x1 - x0, y1 - y0), Image.BOX)); im.save(path)
