"""shared by grind.py, bedroom.py, ring.py: kit imports, the beat clock, the two people, their boxing gear"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.environ.get('KIT') or os.path.join(HERE, '../../tools'); sys.path.insert(0, KIT)
from reelkit import *
from lightkit import *
from rich import *
from wetkit import Storm, wetstone, tick
from stickfig import Limb
PI = math.pi; BEAT = .508; R0 = 16
CA, CB = 50.5, 58.5   # two bars of song AND picture left out here (nothing new happened in it). All keys stay in song beats
bt_ = lambda r: (r - R0 - (CB - CA if r >= CB else max(0., r - CA))) * BEAT          # beat -> local time
rr = lambda t: t / BEAT + R0 + (CB - CA if t / BEAT + R0 >= CA - 1e-6 else 0.)             # local time -> beat. ALL keys of this part are written in r
HEROK = {**HERO, 'emit': .03}
DADK = dict(sc=1.06, tee=(.05, .2, .22), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=.03)
TAPE = (.95, .7, .36); RED_GLOVE = (.72, .02, .03)
def legs(hip, nf, ff, yaw, sc):
    """thigh and knee angles that put both ankles on their world places (x, height above the landing), so planted feet never slide"""
    o = {}; s = 1 if math.cos(yaw) >= 0 else -1; k_ = max(.05, abs(math.cos(yaw))); A, B = .42 * sc, .39 * sc
    for k, (x, z) in (('n', nf), ('f', ff)):
        dx, dz = (x - hip[0]) * s * k_, z + .062 * sc - hip[1]
        for _ in range(2):
            L = min(math.hypot(dx, dz), (A + B) * .998); ph = math.atan2(dx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; toe = math.sin((th - kn) * .55) * .13 * sc; dz = z + .062 * sc + max(0, -toe) - hip[1]
        o[k + 'th'], o[k + 'kn'] = th / D, kn / D
    return o
def steps(r, x0, S_, slide=None, h=.11):
    """(from dad-calling/scene.py) one foot: planted at x0, then for each (lifts, lands, x, z) an arc to the next place. slide = (from, to, metres): it skids while it carries weight"""
    x, z = x0, 0.
    for a, b1, x1, z1 in S_:
        if r >= b1: x, z = x1, z1
        elif r > a: w = (r - a) / (b1 - a); e = ss(w); x, z = x + (x1 - x) * e, z + (z1 - z) * e + h * math.sin(math.pi * w); break
        else: break
    if slide and r > slide[0] and x == S_[-2][2]: x += slide[2] * (1 - (1 - min(1, (r - slide[0]) / (slide[1] - slide[0]))) ** 2)
    return (x, z)
def recol(name, col):
    """change the colour of a figure material that exists"""
    q = MATS[name].node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value = (*col, 1); q['Emission Color'].default_value = (*col, 1)
def bothsides(fig, spec):
    """far limbs as light as near ones, for a camera that walks all the way round"""
    n = fig.name; B = MATS[n + 'B'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]; recol(n + 'F', B)
    for a, b in (('shoef', 'shoen'), ('solef', 'solen'), ('slvf', 'slvn'), ('shf', 'shn')):
        if n + a in MATS and n + b in MATS: recol(n + a, MATS[n + b].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3])
class Glove:
    """boxing glove: round fist, thumb, cuff with a white band. put(hand, elbow) every frame, hide the round hand of the figure (fig.hand[k].hide_render = True)"""
    def __init__(s, c, col=RED_GLOVE, name='glove', sc=1.0):
        m = gloss(name, col, .22, .02, var=.2, coat=.5); w = mat('cuffw', (.9, .88, .84), .02); i = fid(); s.sc = sc; s.f = new(ball(), m, c, i); s.k = new(ball(), m, c, i); s.th = Limb(3, m, c, fid()); s.cu = Limb(2, m, c, i); s.bd = new(tube(), w, c, fid()); s.objs = [s.f, s.k, s.bd] + s.th.t + s.th.b + s.cu.t + s.cu.b
    def put(s, hand, elbow, up=(0, 0, 1), side=None):
        h, e = V(hand), V(elbow); d = (h - e).normalized(); q = s.sc; u = V(up) - d * d.dot(V(up)); u = u.normalized() if u.length > .05 else d.orthogonal().normalized(); sd = V(side) if side is not None else d.cross(u); sd = (sd - d * sd.dot(d)); sd = sd.normalized() if sd.length > .05 else d.cross(u); M = Matrix((d, sd, d.cross(sd))).transposed().to_4x4()
        s.f.matrix_world = Matrix.Translation(h + d * .045 * q) @ M @ Matrix.Diagonal((.115 * q, .098 * q, .105 * q, 1)); s.k.matrix_world = Matrix.Translation(h + d * .085 * q + u * .012 * q) @ M @ Matrix.Diagonal((.085 * q, .092 * q, .088 * q, 1)); s.cu.put([h - d * .105 * q, h - d * .01 * q], .073 * q); along(s.bd, h - d * .118 * q, h - d * .07 * q, .078 * q)
        s.th.put([h + sd * .075 * q - d * .02 * q + u * .02 * q, h + sd * .098 * q + d * .045 * q + u * .035 * q, h + sd * .07 * q + d * .095 * q + u * .05 * q], .034 * q)
class Wrap:
    """boxing tape round fist and forearm (his in the grind, dad's always): same tape as in dad's grab"""
    def __init__(s, c, n=6): m, m2 = mat('tape', TAPE, .03), mat('tape2', tuple(x * .55 for x in TAPE), .02); i = fid(); s.p = new(ball(), m, c, i); s.b = [new(tube(), m if k % 2 else m2, c, i) for k in range(n)]; s.n = n; s.objs = [s.p] + s.b
    def put(s, hand, elbow, sc=1.0):
        h, e = V(hand), V(elbow); d = (e - h).normalized(); at(s.p, h, .081 * sc)
        for k, o in enumerate(s.b): a = h + d * (.03 + .026 * k) * sc; tl = V((.006, 0, .004)); along(o, a - tl, a + d * .029 * sc + tl, (.062 + .003 * (k % 2)) * sc)
class Tears:
    """two wet lines down a face, drops run along them and fall. call(head, yaw, beats since the first one, on)"""
    def __init__(s, c, Rh=.1545): s.R = Rh; tm = gloss('tearb', (.36, .62, .95), .08, .10); s.d = [new(ball(), tm, c, 999) for _ in range(7)]; s.l = [Limb(5, gloss('wetl', (.40, .60, .92), .12, .02), c, 999) for _ in range(2)]
    def __call__(s, hd, yaw, q0, k, tip=0.):
        F = V((math.cos(yaw), math.sin(yaw), 0)); Sd = V((-F.y, F.x, 0)); far = V((0, 0, -30))
        def on(side, u): a, e = side * (.42 + .10 * u), .16 - 1.05 * u + tip; return V(hd) + (F * math.cos(a) * math.cos(e) + Sd * math.sin(a) * math.cos(e) + V((0, 0, math.sin(e)))) * s.R
        for j, L in enumerate(s.l):
            side = 1 if j else -1; g = max(0., min(1., (q0 - .35 * j) / 1.2)); L.put([on(side, g * i / 4) if k and g > .02 else far + V((0, 0, .01 * i)) for i in range(5)], .0058)
        for j, o in enumerate(s.d):
            side = 1 if j % 2 else -1; u = (q0 - .35 * (j % 2) - .9 * (j // 2)) / 1.2; p = far
            if k and 0 <= u <= 1: p = on(side, u ** 1.5)
            elif k and u > 1: d = (u - 1) * 1.2 * BEAT; p = on(side, 1) + V((0, 0, -4.2 * d * d)) if d < .5 else far
            o.matrix_world = Matrix.Translation(p) @ Matrix.Diagonal((.0100, .0100, .0100 * (1.5 if u <= 1 else 1.9), 1))
