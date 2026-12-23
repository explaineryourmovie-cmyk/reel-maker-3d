"""Hands with fingers for the moments a hand IS the story (2026-12-23, DAD CALLING). The kit's round hands are right everywhere else.
Grip.wrap(C, ax, side, fr, rad, root, k, tip): four fingers go round a bar (centre C, direction ax, radius rad). side = where the palm sits, fr = towards the viewer, root = the wrist this hand grows from,
k = 0 open (fingers point along tip) .. 1 closed. Taped = forearm, boxing tape and a loose end for the arm that ends in such a hand."""
import math
from stickfig import *
from stickfig import Limb, new, ball, tube, along, mat, fid, nid
V = Vector
class Grip:
    def __init__(s, name, c, m, r=.0215, wrap=None):   # wrap = material of boxing tape round the palm, the fingers stay bare
        i = fid(); s.r = r; s.palm = new(ball(), wrap or m, c, i); s.neck = Limb(2, wrap or m, c, i); s.f = [Limb(5, m, c, fid()) for _ in range(4)]; s.th = Limb(4, m, c, fid());
        if wrap: [o.data.materials.__setitem__(0, wrap) for L in s.f for o in L.t[:2] + L.b[:3]]
        s.objs = [s.palm] + s.neck.t + s.neck.b + [o for L in s.f + [s.th] for o in L.t + L.b]; s.i, s.ids = i, {o: o.pass_index for o in s.objs}
    def fine(s, on):
        """True = every finger has its own outline (close-up), False = one outline round the whole hand (wide shot, else it looks like a skeleton)"""
        for o in s.objs: o.pass_index = s.ids[o] if on else s.i
    def wrap(s, C, ax, side, fr, rad, root, k, tip, limp=0):
        C, ax, side, fr, tip = map(V, (C, ax, side, fr, tip)); R = rad + s.r * .95; pc = C + side * (rad + .043); q = max(0., min(1.15, k)); arc = lambda a, h, R_=R: C + ax * h + (side * math.cos(a) + fr * math.sin(a)) * R_
        root = V(root); po = root + (tip * .085 if limp else (C - root) * .0) if q < 1 else pc; po = root + tip * .08 if limp else pc; p = po.lerp(pc, min(1, q))
        up = (ax - ax.dot(side) * side).normalized(); M = Matrix((side, up.cross(side), up)).transposed().to_4x4(); s.palm.matrix_world = Matrix.Translation(p) @ M @ Matrix.Diagonal((.044, .06, .08, 1)); s.neck.put([root, p.lerp(root, .35)], .046)
        for j, L in enumerate(s.f):
            h = (j - 1.5) * .041; ln = (.92, 1.0, .98, .82)[j]; A = [arc(a * D, h) for a in (18, 62, 104, 146, 146 + 42 * ln)]; b0 = p + up * h * .8 + fr * .03 + tip * .02; B = []
            for i in range(5): B.append(b0 + tip * (.045 * i * ln) + (fr * (.004 * i * i) if limp else fr * (.03 + .010 * i) - side * .012 * i))
            L.put([x.lerp(y, q) for x, y in zip(B, A)], s.r * (1.0 if j < 3 else .92))
        sg = -1 if limp else 1; A = [p + fr * .03 + up * .03 * sg, arc(38 * D, .085 * sg), arc(76 * D, .098 * sg), arc(112 * D, .092 * sg)]; B = [p + fr * .035, p + fr * .06 + tip * .03 - side * .02, p + fr * .075 + tip * .06 - side * .03, p + fr * .08 + tip * .085 - side * .035]; s.th.put([x.lerp(y, q) for x, y in zip(B, A)], s.r * 1.08)
class Taped:
    """dad's arm: jacket sleeve down to the middle of the forearm, then turns of boxing tape to the knuckles and one loose end"""
    N = 9
    def __init__(s, fig, c, sleeve=(.03, .24, .27), tape=(.95, .7, .36)):
        m, m2 = mat('tape', tape, .1), mat('tape2', tuple(x * .5 for x in tape), .08); q = nid(); s.b = [new(tube(), m if i % 2 else m2, c, q) for i in range(s.N)]; s.fore = Limb(2, mat('dadB', (.9,) * 3), c, fid()); s.sl = Limb(3, mat('slvL', tuple(x * .55 for x in sleeve)), c, fid()); s.cuff = new(tube(), mat('cuff', tuple(x * .4 for x in sleeve)), c, fid()); s.tail = Limb(6, m, c, nid()); s.objs = s.b + s.fore.t + s.fore.b + s.sl.t + s.sl.b + [s.cuff] + s.tail.t + s.tail.b
    def put(s, w, ad, el, sh, r, on=True):
        w, el, sh = V(w), V(el), V(sh); d = (el - w).normalized(); x = d.orthogonal().normalized(); s.fore.put([w, el], .052); st, e = -.045, min(.33, (el - w).length * .62); n = s.N   # the sleeve always starts before the elbow
        for i, o in enumerate(s.b):   # every turn leans the other way a little, like tape wound by hand
            a = w + d * (st + (e - st) * i / n); q = w + d * (st + (e - st) * (i + 1.12) / n); tl = V((.011, 0, .006)); along(o, a - tl, q + tl, .0645 + .0045 * (i % 2))
        c0 = w + d * (e + .015); s.sl.put([c0, el, sh], .074); along(s.cuff, c0 - d * .02, c0 + d * .035, .083); p = w + d * (e - .06) + V((.05, -.05, 0)); s.tail.put([p + V((.035 * i, -.01 * i, -.035 * i + .02 * math.sin(i * 1.1 + r * 5))) for i in range(6)], .0105)
