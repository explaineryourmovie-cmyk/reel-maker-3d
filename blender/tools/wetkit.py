"""Real rain and real wet ground (2026-12-23, DAD CALLING round 2: "rain looks unrealistic", "his reflection doesn't ripple", "cheap glow").
ripples(g, v, T)      height of rain rings for a glossy material, so everything mirrored in it wobbles where a drop lands. T = the value node of clock(g)
wetstone(name, ..)    stone or asphalt under running rain: worn grain, standing water in the hollows, rings in the water
Spray(..)             water thrown up by a body or a wheel, and sparks of metal on the road: painted streaks, not 3D beads
Storm(..).paint(path) draws the rain AFTER the render, hidden behind things by the depth picture, and only bright where a lamp or the neon is near. Use it in the scene's `pre` list, before air().
Splash()              water thrown up by a foot or a thing that lands in a puddle: hit(...) for each one, depth in `pre`, paint in `post` (3D drops turn into little white boxes in the motion blur)"""
import math, random, os
from stick_stage import proj, S
from rich import *
V = Vector; CLOCKS = []
def clock(g): n = g.n('Value'); CLOCKS.append(n.outputs[0]); return n.outputs[0]
def tick(a):   # call once per frame with the acting time, so slow motion slows the rings too
    for o in CLOCKS:
        try: o.default_value = a
        except ReferenceError: pass
def ripples(g, v, T, scales=(3.6, 5.7), speed=1.5):
    X, Y, _ = g.sep(v)[:3]; out = 0.0
    for k, sc in enumerate(scales):
        n = g.n('TexVoronoi', voronoi_dimensions='2D'); g.put(n, 'Vector', g.vec(g.add(X, k * 3.7), g.add(Y, k * 1.9), 0.0)); n.inputs['Scale'].default_value = sc
        d = n.outputs['Distance']; c = g.sep(n.outputs['Color'])[0]; ph = g.m_('FRACT', g.add(g.mul(T, speed), g.mul(c, 7.0))); q = g.m_('SUBTRACT', d, g.mul(ph, .5)); env = g.m_('EXPONENT', g.mul(g.mul(q, q), -260.0)); out = g.add(out, g.mul(g.mul(g.m_('SINE', g.mul(q, 62.0)), env), g.mul(g.m_('SUBTRACT', 1.0, ph), g.ramp(d, .5, .3))))
    return out
def wetstone(name, col=(.05, .055, .07), puddle=.5, joint=None, wall=False):
    """puddle: .3 = nearly all water, .7 = few puddles. wall=True: a riser or wall with water running down it"""
    g = G(name, col, .4, .5); v = g.pos(True); gr = g.noise(v, 70.0, 3); big = g.noise(v, 2.3, 4); T = clock(g); c = g.mix(gr, mul(col, .5), mul(col, 1.5)); c = g.mix(g.mul(g.ramp(big, .45, .7), .6), c, mul(col, .45))
    if wall:
        run = g.noise(g.scale(v, (9, 9, .7)), 1.6, 3, .6, .6); g.set('Base Color', c); g.set('Roughness', g.mix(g.ramp(run, .45, .6), (.55,) * 3, (.12,) * 3)); g.bump(g.add(g.mul(gr, .5), g.mul(run, 1.2)), .5, .012); return g.m
    p = g.ramp(g.noise(v, .8, 4, .5, .4), puddle - .06, puddle + .05); g.set('Base Color', g.mix(p, c, mul(col, .3))); g.set('Roughness', g.mix(p, (.3,) * 3, (.035,) * 3)); g.set('Coat Weight', p); g.set('Coat Roughness', .02)
    h = g.add(g.mul(g.mul(gr, .45), g.m_('SUBTRACT', 1.0, g.mul(p, .95))), g.add(g.mul(g.noise(v, 6.0, 2), g.mul(p, .16)), g.mul(ripples(g, v, T), g.add(.08, g.mul(p, .42))))); g.bump(h, .55, .012); return g.m
class Storm:
    """lamps = [(world pos, colour 0-1, power)], floor(x, y) = height of what a drop lands on, box = (x0, x1, y0, y1)"""
    def __init__(s, lamps, floor, box=(-5, 6, -4.5, 5), n=1500, slant=.16, seed=3, top=7.5, amb=(.30, .38, .52), near=.7): s.L, s.fl, s.bx, s.n, s.sl, s.sd, s.top, s.amb, s.near = lamps, floor, box, n, slant, seed, top, amb, near   # near: no drop closer to the lens than this (a drop at .8 m becomes a fat pale pole)
    def lit(s, p):
        c = V(s.amb) * .16
        for q, col, e in s.L: d = (V(q) - p).length_squared; c += V(col) * (e / (.35 + d))
        return c
    def depth(s, path):
        """in `pre`: remember the depth picture, so paint() can run in `post`, after the camera blur (blurring thin streaks sideways turned them into little boxes)"""
        import numpy as np; s.z = np.load(path + '.z.npy')
    def paint(s, path, a, cam, bodies=(), hang=0.0, shock=(), speed=1.0):
        """a = acting time, speed = how fast it runs (slow motion: streaks shrink to hanging beads). bodies = [(centre, radius)] where drops burst. shock = [(origin, age seconds, strength)] a ring of water knocked off by a hit"""
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        im = Image.open(path).convert('RGB'); W, H = im.size; z = s.z if getattr(s, 'z', None) is not None else np.load(path + '.z.npy'); zh, zw = z.shape[:2]; u = W / 1080; lay = [Image.new('RGB', (W, H)) for _ in range(3)]; dr = [ImageDraw.Draw(q) for q in lay]; cl = V(cam); x0, x1, y0, y1 = s.bx; vel = 8.2; fd = V((-s.sl, 0, -1)).normalized()
        def vis(p, px, py):
            i, j = int(py * zh), int(px * zw)
            return 0 <= i < zh and 0 <= j < zw and float(z[i, j]) > (p - cl).length * .97
        def dot(p, r, k, col):
            x, y = proj(p)
            if (p - cl).length > s.near and vis(p, x, y): d = (p - cl).length; q = max(.55 * u, r * W * 1.9 / d); c = tuple(int(min(255, 255 * v * k)) for v in col); dr[1].ellipse((x * W - q, y * H - q, x * W + q, y * H + q), fill=c)
        for i in range(s.n):
            r0 = random.Random(i * 7919 + s.sd); T = s.top / vel; uu = a / T * r0.uniform(.92, 1.1) + r0.random() * 9; cyc = math.floor(uu); f = uu - cyc
            for back in (0, 1):
                rn = random.Random((i * 104729 + (cyc - back) * 7877 + s.sd) & 0xffffff); x, y = rn.uniform(x0, x1), rn.uniform(y0, y1); g = s.fl(x, y)
                if g is None: continue
                if not back:
                    h = s.top * (1 - f)
                    if h < g: continue
                    p = V((x + s.sl * (h - g), y, h)); ln = rn.uniform(.22, .46) * max(.09, min(1, speed)); q = p - fd * ln; A, B = proj(p), proj(q); d = (p - cl).length
                    if d < s.near or not vis(p, *A): continue
                    c = s.lit(p); near = d < 2.6; k = (.6 if near else 1.7) * rn.uniform(.45, 1.0) * min(1, 6.5 / d); w = max(1, int(round(W * .0042 / d * 1.6 * (2.2 if near else 1)))); col = tuple(int(min(210, 255 * v * k)) for v in c); m = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2); L = dr[2 if near else 0]
                    L.line((A[0] * W, A[1] * H, m[0] * W, m[1] * H), fill=col, width=w); L.line((m[0] * W, m[1] * H, B[0] * W, B[1] * H), fill=tuple(v // 2 for v in col), width=w)
                    if speed < .5: m_ = w * .62; L.ellipse((A[0] * W - m_, A[1] * H - m_, A[0] * W + m_, A[1] * H + m_), fill=col)
                else:
                    age = f * T
                    if age > .55: continue
                    p = V((x, y, g)); c = s.lit(p + V((0, 0, .1))); X = proj(p)
                    if vis(p, *X):   # ring running out on the water
                        q = age / .55; rad = .02 + .15 * q; A, B = proj(p + V((rad, 0, 0))), proj(p + V((0, rad, 0))); ex, ey = abs(A[0] - X[0]) * W, abs(B[1] - X[1]) * H
                        if ex > 1.5: col = tuple(int(min(150, 255 * v * .75 * (1 - q) ** 1.5)) for v in c); dr[1].ellipse((X[0] * W - ex, X[1] * H - ey, X[0] * W + ex, X[1] * H + ey), outline=col, width=max(1, int(1.6 * u)))
                    if age > .2: continue
                    e = age / .2
                    for m in range(6): an = rn.uniform(0, 6.28); vx = rn.uniform(.15, .55); vz = rn.uniform(.6, 1.6); dot(p + V((math.cos(an) * vx * age, math.sin(an) * vx * age, vz * age - 4.9 * age * age + .004)), rn.uniform(.0014, .0036), 1.3 * (1 - e * .6), c)
        for j, (c0, r) in enumerate(bodies):   # rain bursting on heads and shoulders: a thin shimmer along the top edge
            for m in range(16):
                uu = a * (6 + (m % 5)) + j * .37 + m * .31; k = math.floor(uu); f = uu - k; rn = random.Random(j * 991 + m * 77 + k * 13); an = rn.gauss(0, .75); p = V(c0) + V((math.sin(an) * r, -rn.uniform(0, .6) * r, math.cos(an) * r)); t = f * .16; p += V((math.sin(an) * .5 * t + rn.uniform(-.3, .3) * t, 0, rn.uniform(.3, 1.1) * t - 4.9 * t * t)); dot(p, rn.uniform(.0008, .0022), .8 * (1 - f * .6), s.lit(p))
        for o, age, k in shock:   # water flung off when something stops dead: thin streaks that fly outwards and fall
            rn = random.Random(5)
            for m in range(int(150 * k)):
                d = V((rn.gauss(0, 1), rn.gauss(0, .7), rn.gauss(.25, 1))).normalized(); v = rn.uniform(.8, 4.6); e = (1 - math.exp(-5 * age)) / 5; q = lambda t: V(o) + d * (.13 + v * (1 - math.exp(-5 * t)) / 5) - V((0, 0, 4.9 * t * t)); p, p2 = q(age), q(max(0, age - (.012 + .016 * (m % 3)) * max(.15, min(1, speed)))); A, B = proj(p), proj(p2)
                if vis(p, *A): c = s.lit(p); dd = (p - cl).length; w = max(1, int(round(W * min(.0042, rn.uniform(.002, .009) / dd * 1.1)))); dr[1].line((A[0] * W, A[1] * H, B[0] * W, B[1] * H), fill=tuple(int(min(235, 255 * v_ * 1.5 + 14)) for v_ in c), width=w)
        lay[0] = lay[0].filter(ImageFilter.GaussianBlur(.75 * u)); lay[1] = lay[1].filter(ImageFilter.GaussianBlur(.45 * u)); lay[2] = lay[2].filter(ImageFilter.GaussianBlur(3.2 * u)); A_ = np.asarray(im, np.float32)
        for q in lay: B_ = np.asarray(q, np.float32); A_ = 255 - (255 - A_) * (255 - B_) / 255
        Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8)).save(path)
class Splash:
    """hit(second, point on the water, strength, radius of the thing, push) for every step or fall, then depth(path) in `pre` and paint(path, t, camera, light) in `post`.
    Strands of water shoot out of the ring around the shoe for a moment, bend over in true gravity, tear into drops and fall back; rings run out on the water"""
    def __init__(s): s.H, s.z = [], None
    def hit(s, t0, p, k=1., r=.07, push=(0, 0, 0), n=70, seed=1):
        """k 1 = a man lands with both feet, .5 = a quick step"""
        rn = random.Random(seed * 7919 + 13); q = k ** .5; J, D = [], []; m = int(24 * min(1.4, .5 + .5 * k)); V_ = lambda an, sp, up: V((math.cos(an) * sp, math.sin(an) * sp, sp * up)) + V(push) * rn.uniform(.4, 1.1)
        for i in range(m): sp = q * rn.uniform(.40, 1.05) * (1.5 if rn.random() < .3 else 1.); J.append(((i + rn.uniform(-.45, .45)) / m * 2 * math.pi, rn.uniform(0, .018), sp, rn.uniform(1.1, 2.0), rn.uniform(.0016, .0040) * min(1.2, q)))
        J = [(an, late, V_(an, sp, up), rr) for an, late, sp, up, rr in J]
        for i in range(int(n * min(1.5, k))): f = rn.random() ** 2.4; an = rn.uniform(0, 2 * math.pi); D.append((an, rn.uniform(0, .05), V_(an, q * rn.uniform(.5, 2.1) * (1.1 - .5 * f), rn.uniform(.8, 1.9)), .0011 + .0036 * f * min(1.2, q)))
        s.H.append((t0, V(p), k, r, J, D))
    def on(s, t): return any(0 <= t - h[0] < .95 for h in s.H)
    def depth(s, path):
        import numpy as np; s.z = np.load(path + '.z.npy')
    def paint(s, path, t, light, shut=1 / 60, gush=.07, Q=2):
        """light(point) = colour of the light there, 0 to 1. shut = how long the shutter is open, gush = how long the water keeps shooting out"""
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        if not s.on(t): return
        im = Image.open(path).convert('RGB'); w0, h0 = im.size; W, H = w0 * Q, h0 * Q; u = W / 1080; z = s.z; zh, zw = z.shape[:2]; bpy.context.view_layer.update(); M = S.camera.matrix_world; cl, fw = M.translation.copy(), M.to_3x3() @ V((0, 0, -1)); wat, dark = Image.new('RGB', (W, H)), Image.new('L', (W, H)); d, dk = ImageDraw.Draw(wat), ImageDraw.Draw(dark)
        far = lambda p: (p - cl).dot(fw)
        def pr(p): x, y = proj(p); return x * W, y * H
        def vis(p, q): i, j = int(q[1] / H * zh), int(q[0] / W * zw); return 0 <= i < zh and 0 <= j < zw and float(z[i, j]) > far(p) * .985
        col = lambda c, k: tuple(int(min(255, max(0, 255 * v * k))) for v in c)
        def line(A, B, c, k, w): d.line(A + B, fill=col(c, k), width=max(1, round(w))); dk.line(A + B, fill=int(min(255, 150 * k)), width=max(1, round(w)) + 2)
        def bead(X, g, c, k): d.ellipse((X[0] - g, X[1] - g, X[0] + g, X[1] + g), fill=col(c, k)); e = g * 1.45; dk.ellipse((X[0] - e, X[1] - e, X[0] + e, X[1] + e), fill=int(min(255, 150 * k)))
        for t0, p, k, r, J, D in s.H:
            a = t - t0
            if not 0 <= a < .95: continue
            c = light(p + V((0, 0, .1)))
            for j, late in enumerate((0, .07, .16)):   # rings
                q = (a - late) / (.8 - late)
                if not 0 < q < 1: continue
                R = r + k ** .5 * (.42 - .08 * j) * (1 - (1 - q) ** 1.7); P = [p + V((math.cos(i / 24 * math.pi) * R, math.sin(i / 24 * math.pi) * R, .003)) for i in range(49)]; X = [pr(v) for v in P]; e = (1 - q) ** 1.5 * (.62 - .15 * j)
                for i in range(48):
                    if vis((P[i] + P[i + 1]) / 2, ((X[i][0] + X[i + 1][0]) / 2, (X[i][1] + X[i + 1][1]) / 2)): d.line(X[i] + X[i + 1], fill=col(c, e), width=max(1, round((3. - .7 * j) * u)))
            foot = lambda an: p + V((math.cos(an) * r, math.sin(an) * r, .004))
            old = None; N = 10
            for an, late, v, rr in J + J[:1]:   # strands: what left first is the tip, what left last still hangs at the water. Between the feet of two strands there is a thin skin of water
                b = a - late
                if not 0 < b < .5: old = None; continue
                o = foot(an); T_ = [min(b, gush) * i / (N - 1) for i in range(N)]; P = [o + v * (1 - 6.5 * q) * (b - q) - V((0, 0, 4.905 * (b - q) ** 2)) for q in T_]; torn = min(1, max(0, (b - gush - .01) / .10)); g = max(.5 * u, rr * W * 1.9 / max(.5, far(o))); X = [pr(q) for q in P]; ok = [P[i].z > p.z and vis(P[i], X[i]) for i in range(N)]
                if old and torn < .7 and ok[N // 2] and old[1][N // 2]: f_ = (1 - torn / .7); m_ = [X[N // 2 - 1], *X[N // 2:], *old[0][N // 2:][::-1], old[0][N // 2 - 1]]; d.polygon(m_, fill=col(c, .26 * f_)); dk.polygon(m_, fill=int(60 * f_))
                old = (X, ok); wd = lambda i: g * (.55 + 1.25 * (i / (N - 1)) ** 1.6) * (1 - .75 * torn)
                if torn < 1:
                    for i in range(N - 1):
                        if not (ok[i] and ok[i + 1]): continue
                        (x0, y0), (x1, y1) = X[i], X[i + 1]; L = max(1e-3, math.dist(X[i], X[i + 1])); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; a0, a1 = wd(i), wd(i + 1); e = (.80 - .34 * i / (N - 1)) * (1 - torn); d.polygon([(x0 + nx * a0, y0 + ny * a0), (x1 + nx * a1, y1 + ny * a1), (x1 - nx * a1, y1 - ny * a1), (x0 - nx * a0, y0 - ny * a0)], fill=col(c, e)); dk.line(X[i] + X[i + 1], fill=int(120 * e), width=max(1, round(2 * a1 + 1.5 * u)))
                for i in range(0, N, 2):   # it tears: beads along the strand
                    if ok[i] and (torn > .15 or i == 0): bead(X[i], max(.6 * u, g * (1.05 - .07 * i) * (1. if i else .5 + .5 * torn)), c, .92 * (torn if i else 1.))
            for an, late, v, rr in D:   # loose drops
                b = a - late
                if b < 0: continue
                o = foot(an); fly = lambda b_: o + v * b_ - V((0, 0, 4.905 * b_ * b_)); land = (v.z + math.sqrt(v.z * v.z + .08)) / 9.81
                if b < land:
                    p1, p0 = fly(b), fly(max(0, b - shut)); X1, X0 = pr(p1), pr(p0)
                    if not vis(p1, X1): continue
                    g = max(.75 * u, rr * W * 1.9 / max(.5, far(p1))); L = max(1e-3, math.dist(X1, X0)); e = .34 + .62 / (1 + .16 * L / g); nx, ny = (X0[1] - X1[1]) / L * g, (X1[0] - X0[0]) / L * g; d.polygon([(X0[0] + nx * .3, X0[1] + ny * .3), (X1[0] + nx, X1[1] + ny), (X1[0] - nx, X1[1] - ny), (X0[0] - nx * .3, X0[1] - ny * .3)], fill=col(c, e)); bead(X1, g, c, e); dk.line(X0 + X1, fill=int(150 * e), width=max(1, round(1.8 * g)) + 2)   # streak and head equally bright, a brighter head looked like a pin
                elif b < land + .22:   # and it leaves a small ring
                    q = (b - land) / .22; l_ = fly(land); l_.z = p.z + .003; X1 = pr(l_)
                    if vis(l_, X1): A, B = pr(l_ + V((.055 * q + .006, 0, 0))), pr(l_ + V((0, .055 * q + .006, 0))); ex, ey = abs(A[0] - X1[0]), max(.8, abs(B[1] - X1[1])); d.ellipse((X1[0] - ex, X1[1] - ey, X1[0] + ex, X1[1] + ey), outline=col(c, .42 * (1 - q)), width=max(1, round(1.2 * u)))
        A = np.asarray(im, np.float32); m = np.asarray(dark.filter(ImageFilter.GaussianBlur(1. * u)).resize((w0, h0), Image.BOX), np.float32)[..., None] / 255; B = np.asarray(wat.filter(ImageFilter.GaussianBlur(.5 * u)).resize((w0, h0), Image.BOX), np.float32); A = A * (1 - .55 * m); Image.fromarray(np.clip(255 - (255 - A) * (255 - B) / 255, 0, 255).astype(np.uint8)).save(path)
class Spray:
    """a crash on a wet road, painted over the finished picture (2026-12-25: 3D drops looked like little crystals, 3D sparks like white beads). Every drop flies its own curve and is a short streak, as long as it moves while the shutter is open.
    burst(t0, pos, dir, n, speed, seed, spread, big) as in Blood3D, then done(). paint(path, t, lit): lit(p) -> colour of the light there (Storm.lit), z = depth picture. hot=True: sparks, yellow to red, they jump once off the road"""
    def __init__(s, hot=False, floor=0., wide=1.): s.hot, s.fl, s.P, s.M, s.wide = hot, floor, [], [], wide   # wide: thicker sparks for a close-up
    def burst(s, t0, pos, d, n, speed, seed=1, spread=.5, big=.012, mist=0.):
        rn = random.Random(seed); d = V(d).normalized()
        for _ in range(int(n)):
            f = rn.random() ** 3; v = (d + V((rn.gauss(0, spread), rn.gauss(0, spread), rn.gauss(0, spread * .8)))) * speed * rn.uniform(.22, 1.2) * (1 - .3 * f)
            if v.z < 0: v.z *= -.6
            s.P.append((t0 + rn.uniform(0, .03), *(V(pos) + V([rn.uniform(-.06, .06) for _ in range(3)])), *v, .0016 + (big - .0016) * f, rn.uniform(.16, .55)))
        if mist: s.M.append((t0, V(pos), d * speed * .22, mist, seed))   # the fine cloud that hangs behind the drops
    def done(s):
        import numpy as np
        A = s.A = np.array(s.P or [(9e9,) + (0,) * 8], np.float64); h = np.maximum(.001, A[:, 3] - s.fl); vz = A[:, 6]; s.T = (vz + np.sqrt(vz * vz + 19.62 * h)) / 9.81; return s
    def at(s, a):
        """places after a seconds each; sparks go on after the first landing"""
        import numpy as np
        A = s.A; b = np.minimum(a, s.T); p = A[:, 1:4] + A[:, 4:7] * b[:, None]; p[:, 2] -= 4.905 * b * b
        if s.hot: e = np.maximum(0, a - s.T); vz = (9.81 * s.T - A[:, 6]) * .42; p[:, :2] += A[:, 4:6] * .6 * e[:, None]; p[:, 2] = np.where(e > 0, np.maximum(s.fl + .004, s.fl + vz * e - 4.905 * e * e), p[:, 2])
        return p
    def paint(s, path, t, lit=None, z=None, k=1., shut=.5 / 30):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        A = s.A; a = t - A[:, 0]; on = np.where((a > 0) & (a < (A[:, 8] if s.hot else s.T)))[0]; mi = [m for m in s.M if 0 <= t - m[0] < .5]
        if not len(on) and not mi: return
        im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.z.npy') if z is None else z; zh, zw = z.shape[:2]; bpy.context.view_layer.update(); cam = S.camera; C = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=S.render.resolution_x, y=S.render.resolution_y) @ cam.matrix_world.inverted()); eye = np.array(cam.matrix_world.translation)
        def pr(p): q = np.c_[p, np.ones(len(p))] @ C.T; w = np.maximum(q[:, 3], 1e-6); return np.c_[(q[:, 0] / w + 1) / 2 * W, (1 - q[:, 1] / w) / 2 * H, q[:, 3]]
        sh = shut * (1.5 if s.hot else 1.); p = s.at(a)[on]; q0, q1 = pr(s.at(np.maximum(0, a - sh))[on]), pr(p); L = [Image.new('RGB', (W, H)) for _ in range(2)]; D_ = [ImageDraw.Draw(q) for q in L]; dist = np.linalg.norm(p - eye, axis=1); r_ = A[on, 7]; age = a[on]; life = A[on, 8]; grid = {}
        for i in range(len(on)):
            (x0, y0, w0), (x1, y1, w1) = q0[i], q1[i]
            if w0 < .25 or w1 < .25 or not (0 <= x1 < W and 0 <= y1 < H) or float(z[int(y1 / H * zh), int(x1 / W * zw)]) < dist[i] * .97: continue
            if s.hot: u = min(1, age[i] / life[i]); c = np.array((1., .80 - .50 * u, .42 - .40 * u) if s.wide == 1 else (1., .64 - .42 * u, .26 - .24 * u)) * 330 * (1 - u) ** .7; wd = max(1, W * .0030 * s.wide / dist[i])
            else:
                g = tuple(np.round(p[i] * 4).astype(int)); c0 = grid.get(g)
                if c0 is None: c0 = np.array(lit(V(p[i]))); c0 = grid[g] = c0 * .35 + c0.mean() * np.array((.60, .66, .72))   # water shines paler than the lamp that lights it, else it looks like sparks
                wd = max(1, r_[i] * W * 1.9 / dist[i]); st = math.hypot(x1 - x0, y1 - y0); c = c0 * 255 * 1.5 * min(1, .35 + wd * 1.6 / max(wd, st)) + 7   # a long streak spreads the same light over more picture
            c = tuple(int(min(255, v * k)) for v in c); d = D_[1 if (not s.hot and dist[i] < 1.3) else 0]; wd = int(round(wd)); d.line((x0, y0, x1, y1), fill=c, width=wd)
            if wd > 2: e = wd / 2 - .5; [d.ellipse((x - e, y - e, x + e, y + e), fill=c) for x, y in ((x0, y0), (x1, y1))]
        u = W / 1080; B = [np.asarray(L[0].filter(ImageFilter.GaussianBlur(.6 * u)), np.float32), np.asarray(L[1].filter(ImageFilter.GaussianBlur(3 * u)), np.float32)]
        if s.hot: sm = L[0].resize((W // 4, H // 4), Image.BOX); B.append(np.asarray(sm.filter(ImageFilter.GaussianBlur(5 * u)).resize((W, H), Image.BICUBIC), np.float32) * 2.2)   # they light the wet air around them
        if mi:
            q4 = Image.new('RGB', (W // 4, H // 4)); lay = np.zeros((H // 4, W // 4, 3), np.float32)
            for t0, pos, v, m, sd in mi:
                e = t - t0; rn = random.Random(sd)
                for j in range(7):
                    pp = pos + v * (1 - math.exp(-5 * e)) / 5 * rn.uniform(.5, 2.4) + V((rn.gauss(0, .12), rn.gauss(0, .10), rn.uniform(0, .10))) * (1 + 5 * e); R = (.05 + .55 * (1 - math.exp(-6 * e))) * rn.uniform(.5, 1); x, y, w = pr(np.array([pp]))[0]
                    if w < .5: continue
                    i_, j_ = min(zh - 1, max(0, int(y / H * zh))), min(zw - 1, max(0, int(x / W * zw)))
                    if float(z[i_, j_]) < w * .9: continue
                    rr = R * W * 1.05 / w / 4; X, Y = x / 4, y / 4; x0, x1, y0, y1 = int(max(0, X - 2.4 * rr)), int(min(W // 4, X + 2.4 * rr)), int(max(0, Y - 2 * rr)), int(min(H // 4, Y + 1.4 * rr))
                    if x1 <= x0 or y1 <= y0: continue
                    gx, gy = np.meshgrid(np.arange(x0, x1) - X, np.arange(y0, y1) - Y); gg = np.exp(-(gx * gx + (gy * 1.25) ** 2) / (rr * rr) * 1.6) * m * (1 - e / .5) ** 1.6 * min(1, e / .03); cl = np.array(lit(pp), np.float32); lay[y0:y1, x0:x1] += gg[..., None] * (cl * .35 + cl.mean() * np.array((.60, .66, .74), np.float32)) * 95   # pale like the drops, warm mist looked like fire
            B.append(np.asarray(Image.fromarray(np.clip(lay, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2 * u)).resize((W, H), Image.BICUBIC), np.float32))
        A_ = np.asarray(im, np.float32)
        for q in B: A_ = 255 - (255 - A_) * (255 - np.clip(q, 0, 255)) / 255
        Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8)).save(path)
