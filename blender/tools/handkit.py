"""Hands with fingers for the moments a hand IS the story (2026-12-23, DAD CALLING). The kit's round hands are right everywhere else.
Grip.wrap(C, ax, side, fr, rad, root, k, tip): four fingers go round a bar (centre C, direction ax, radius rad). side = where the palm sits, fr = towards the viewer, root = the wrist this hand grows from,
k = 0 open (fingers point along tip) .. 1 closed. Grip.lay = flat on something, Grip.hold = lies under another hand, turns and closes round it (ALL GOOD ending). Taped = forearm, boxing tape and a loose end for the arm that ends in such a hand."""
import math
from stickfig import *
from stickfig import Limb, new, ball, tube, along, at, mat, fid, nid
V = Vector
class Grip:
    def __init__(s, name, c, m, r=.0215, wrap=None):   # wrap = material of boxing tape round the palm, the fingers stay bare
        i = fid(); s.r = r; s.palm = new(ball(), wrap or m, c, i); s.neck = Limb(2, wrap or m, c, i); s.f = [Limb(5, m, c, fid(), (wrap, 2) if wrap else None) for _ in range(4)]; s.th = Limb(4, m, c, fid());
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
    def flat(s, p, fwd, nrm, spread=.12, curl=.0, thumb=-1, tuck=0.):
        """where the parts of a flat hand are: palm matrix, four fingers, thumb. nrm = out of its back. thumb: on its right side (-1) or left side (1), looking along the fingers with the back of the hand up: a left hand has -1, a right hand 1. tuck = 1: the thumb lies along the fingers"""
        p, F, N = V(p), V(fwd).normalized(), V(nrm).normalized(); U = N.cross(F).normalized() * -thumb; M = Matrix.Translation(p) @ Matrix((N, F, U)).transposed().to_4x4() @ Matrix.Diagonal((.036, .062, .07, 1)); L = []
        for j in range(4): h = (j - 1.5) * .037; ln = (.9, 1.0, .96, .8)[j]; d = (F + U * (j - 1.5) * spread).normalized(); L.append([p + U * h + F * .035 + d * (.034 * i * ln) - N * (.006 + curl * i * i * .004) for i in range(5)])
        q = p - U * .045; d = (F * (.75 + .2 * tuck) - U * (.75 - .5 * tuck)).normalized(); return M, L, [q + d * (.03 * i) - N * .004 for i in range(4)]
    def _set(s, root, wrist, M, L, T): s.palm.matrix_world = M; s.neck.put([V(root), wrist], .046); [f.put(q, s.r * (1 if j < 3 else .92)) for j, (f, q) in enumerate(zip(s.f, L))]; s.th.put(T, s.r * 1.05); s.pts = L; return L
    def lay(s, p, fwd, nrm, root, spread=.12, curl=.0, thumb=-1, tuck=0.):
        """a flat hand resting on somebody (a hug, a pat): palm at p, fingers along fwd, nrm = away from the body it lies on, root = the wrist"""
        return s._set(root, V(p) - V(fwd).normalized() * .03, *s.flat(p, fwd, nrm, spread, curl, thumb, tuck))
    def hold(s, p, fwd, root, O, q, thumb=-1, fwd2=None, rx=.100, rz=.066, spread=.12):
        """a hand lies flat on the table with another hand on it (q = 0), turns its palm up and closes round it (q = 1). O = middle of the hand on top, its fingers come up on the side fwd2 points to. While it turns it stands on its edge with the fingers half closed, so they do not reach into the plate: lift the hand on top by .085 * sin(pi * ss(q / .62)) meanwhile"""
        e = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0., min(1., x))); O, up = V(O), V((0, 0, 1)); F = V(fwd).normalized().lerp(V(fwd2 or fwd).normalized(), e(q * 1.2)).normalized(); S0 = up.cross(F); a = math.pi * e(q / .62); N = up * math.cos(a) - S0 * thumb * math.sin(a); p = V(p).lerp(O - up * (rz + .006) - F * .012, e(q * 1.2)) + up * .03 * math.sin(a)
        M, L, T = s.flat(p, F, N, spread, .0, thumb); w = e((q - .42) / .58); c = .55 * math.sin(a)
        T = [x + N.cross(F).normalized() * -thumb * .038 * math.sin(a) for x in T]   # the thumb keeps close to the fingers, or it pokes through the hand on top
        for f in L:   # every joint bends a little more than the one before
            d = f[1] - f[0]; l = d.length; d = d / l; n = (N - d * N.dot(d)).normalized()
            for i in range(1, 5): f[i] = f[i - 1] + (d * math.cos(c * (i - .5)) - n * math.sin(c * (i - .5))) * l
        if w > 0:
            U = S0 * thumb; ring = lambda h, d: O + U * h + F * math.sin(d * D) * rx - up * math.cos(d * D) * rz   # U = from the thumb to the little finger, now that the palm looks up
            L = [[x.lerp(ring((j - 1.5) * .037, d), w) for x, d in zip(f, (22, 60, 94, 120, 120 + 26 * (.9, 1.0, .96, .8)[j]))] for j, f in enumerate(L)]; T = [x.lerp(y, w) for x, y in zip(T, (p - U * .045, O - U * .080 - F * .066 - up * .012, O - U * .104 - F * .058 + up * (rz - .010), O - U * .124 - F * .002 + up * (rz + .024)))]
        return s._set(root, p - F * .03, M, L, T)
class Taped:
    """dad's arm: jacket sleeve down to the middle of the forearm, then turns of boxing tape to the knuckles and one loose end"""
    N = 9
    def __init__(s, fig, c, sleeve=(.03, .24, .27), tape=(.95, .7, .36)):
        m, m2 = mat('tape', tape, .1), mat('tape2', tuple(x * .72 for x in tape), .08); q = nid(); s.b = [new(tube(), m if i % 2 else m2, c, q) for i in range(s.N)]; s.fore = Limb(2, mat('dadB', (.9,) * 3), c, fid()); s.sl = Limb(3, mat('slvL', tuple(x * .55 for x in sleeve)), c, fid()); s.cuff = new(tube(), mat('cuff', tuple(x * .4 for x in sleeve)), c, fid()); s.tail = Limb(6, m, c, nid()); s.objs = s.b + s.fore.t + s.fore.b + s.sl.t + s.sl.b + [s.cuff] + s.tail.t + s.tail.b
    def put(s, w, ad, el, sh, r, on=True):
        w, el, sh = V(w), V(el), V(sh); d = (el - w).normalized(); x = d.orthogonal().normalized(); s.fore.put([w, el], .052); st, e = -.045, min(.33, (el - w).length * .62); n = s.N   # the sleeve always starts before the elbow
        for i, o in enumerate(s.b):   # every turn leans the other way a little, like tape wound by hand
            a = w + d * (st + (e - st) * i / n); q = w + d * (st + (e - st) * (i + 1.14) / n); tl = V((.0014, 0, .001)); along(o, a - tl, q + tl, .0645 + .0012 * (i % 2))
        c0 = w + d * (e + .015); s.sl.put([c0, el, sh], .080); along(s.cuff, c0 - d * .02, c0 + d * .035, .088); p = w + d * (e - .06) + V((.05, -.05, 0)); s.tail.put([p + V((.035 * i, -.01 * i, -.035 * i + .02 * math.sin(i * 1.1 + r * 5))) for i in range(6)], .0105)
