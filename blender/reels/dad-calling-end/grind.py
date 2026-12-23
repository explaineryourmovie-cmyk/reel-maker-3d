"""The grind: dad's back yard, one camera that walks 240 degrees round the punching bag and never cuts, while the seasons pass: night rain (r 7-13), snow (r 13-19), low sun (r 19-26).
He starts clumsy, breaks down, dad's hand on his shoulder gets him up, and he ends by punching the bag into the sky. Every punch lands on a beat (HITS).
Physics: the bag is a pendulum with dad as a spring behind it, every hit kicks it, chain and dad's body follow. Feet: refoot() ties both ankles to the ground in 3D, so nothing slides whatever the body does.
Light: porch lamp, lit window, street lamp behind the fence, sky, and later the sun. Nothing else."""
from common import *
from scooter import scooter
from handkit import Grip
from rich import _win
from hitfx import rip, dust, drops, Blood
import numpy as np
# ---------- time ----------
FIST = (-0.64, -0.105, 1.315)   # his fist on the first frame
HITS = [(8, 'n', .55), (9, 'f', .5), (10, 'n', .6), (11, 'n', .35), (14, 'f', .7), (15, 'n', .9), (16, 'f', .75), (17, 'n', 1.), (17.5, 'f', .7), (18, 'n', 1.05), (19, 'f', .8), (20, 'n', 1.15), (21, 'f', .85), (21.5, 'n', 1.15), (22, 'f', .85), (22.5, 'n', 1.2), (23, 'f', .9), (23.5, 'n', 1.25), (24, 'f', 1.0)]   # beat, hand (n = right, f = left), force
UP = 25.0
k_rain = lambda r: K(r, (12.4, 1.), (13.8, 0.)); k_fall = lambda r: K(r, (12.6, 0.), (13.8, 1.), (18.2, 1.), (19.6, 0.)); k_cover = lambda r: K(r, (13.0, 0.), (16.6, 1.), (19.2, 1.), (22.4, 0.)); k_sun = lambda r: K(r, (18.2, 0.), (20.8, 1.)); k_day = lambda r: K(r, (12.8, 0.), (15.0, 1.))
PIV = V((0, 0, 2.70)); BR, BL, BT = .175, 1.02, .82   # chain hook, bag radius, length, chain length
def spring(t, w, d): return math.sin(w * t) * math.exp(-d * t) if t > 0 else 0.
def bag(r, before=False):
    """swing angle (away from him), side swing, jump. before = without the hit that lands right now"""
    a = s = 0.
    for h, k, f in HITS:
        if r < h or (before and r <= h + 1e-6) : continue
        t = (r - h) * BEAT; loose = K(h, (13., 0.), (21., 1.)); a += f * (.080 + .055 * loose) * spring(t, 7.4 - 1.8 * loose, 4.6 - 1.9 * loose); s += (1 if k == 'n' else -1) * f * (.02 + .03 * loose) * spring(t, 8.5, 3.0)
    j = 0.
    if r > UP: t = (r - UP) * BEAT; a += .62 * spring(t, 4.2, 1.1); j = max(0., 1.75 * t - 4.6 * t * t)
    return a, s, j
def bagM(r, before=False): a, s, j = bag(r, before); return Matrix.Translation(PIV + V((0, 0, j))) @ Euler((s, -a, 0)).to_matrix().to_4x4()
def onbag(r, x, y, z, before=False): return bagM(r, before) @ V((x, y, z - PIV.z))   # point given on the hanging, still bag
# ---------- body ----------
def refoot(fig, J, feet, yaw):
    """put both ankles on given world points: feet = {'n': (point, foot yaw, pitch in degrees), 'f': ..}. pitch > 0 = heel up. Knees bend forward"""
    sc, R = fig.sc, fig.R; f = V((math.cos(yaw), math.sin(yaw), 0)); A, B = .42 * sc, .39 * sc
    for k in 'nf':
        p, fy, pt = feet[k]; an = V(p); hp = J[k + 'p']; d = an - hp; L = d.length
        if L > (A + B) * .999: L = (A + B) * .999
        u = d.normalized(); x = (A * A - B * B + L * L) / (2 * L); h = math.sqrt(max(0, A * A - x * x)); ff = V((math.cos(fy), math.sin(fy), 0)); fw = (f + ff * .8); fw = (fw - u * fw.dot(u)).normalized(); kn = hp + u * x + fw * h; an = hp + u * L
        v = (ff * math.cos(pt * D) - V((0, 0, 1)) * math.sin(pt * D)) * .13 * sc; to = an + v; J[k + 'k'], J[k + 'f'], J[k + 't'] = kn, an, to; side = V((0, 0, 1)).cross(ff)
        fig.leg[k].put([hp, kn, an], R); fig.foot[k].put([an - v * .12, to], R * (1.05 if fig.sole else .95))
        if fig.sole: dn = v.normalized().cross(side); dn = dn if dn.z < 0 else -dn; fig.sole[k].put([an - v * .22 + dn * R * .75, to + v * .08 + dn * R * .75], R * .52); o = -side if side.dot(hp - J['hip']) < 0 else side; fig.strp[k].matrix_world = Matrix.Translation(an + v * .45 + o * R * .95) @ Matrix.Rotation(fy, 4, 'Z') @ Matrix.Diagonal((R * .6, R * .2, R * .22, 1))
        if fig.sho: fig.sho[k].put([hp, kn, kn.lerp(an, .86)] if fig.pants else [hp, hp.lerp(kn, .55)], R * 1.22)
    fig.J = J; return J
def hipz(hx, hy, yaw, feet, hz, sc):
    """never higher than both legs can reach, so no foot is pulled off the ground"""
    sd = V((-math.sin(yaw), math.cos(yaw), 0)); sd = sd if sd.y >= 0 else -sd
    for k, s in (('n', -1), ('f', 1)): p = feet[k][0]; q = V((hx, hy, 0)) + sd * s * .0525 * sc; d2 = (q.x - p.x) ** 2 + (q.y - p.y) ** 2; hz = min(hz, p.z + math.sqrt(max(.01, (.800 * sc) ** 2 - d2)))
    return hz
def foot(r, x0, y, S_, sc, yaw):
    x, z = steps(r, x0, S_, h=.07); mv = 0.
    for a, b1, *_ in S_:
        if a < r < b1: mv = math.sin(PI * (r - a) / (b1 - a))
    return (V((x, y, z + .058 * sc)), yaw, 16 * mv)
def arm(r, k, hx, z0):
    """where fist k is: guard, then for every hit wind up, straight out in 2 frames, contact on the beat, back"""
    s = -1 if k == 'n' else 1; tired = K(r, (8, 0.), (11.0, 1.), (13.2, 1.), (14.0, 0.)); g = V((hx + .31 + (.05 if k == 'f' else 0) - .02 * tired, s * .105, z0 + .50 - .16 * tired)); p = g
    for h, q, f in HITS:
        if q != k or not h - .46 < r < h + .42: continue
        C = onbag(h, -BR - .072, s * .045, 1.24 + (.05 if k == 'f' else 0), True); W = V((hx + .06, s * .20, z0 + .40)); n = r - h
        if n < -.14: p = g.lerp(W, ss((n + .46) / .30))
        elif n < 0: w = (n + .14) / .14; p = W.lerp(C, w * w * (1.6 - .6 * w))
        else: q0 = onbag(r, -BR - .072, s * .045, 1.24 + (.05 if k == 'f' else 0)); w = ss((n - .05) / .37); p = (q0 if n < .10 else onbag(h + .10, -BR - .072, s * .045, 1.24 + (.05 if k == 'f' else 0))).lerp(g, w)
    return p
def drive(r):
    """what the punch does to the whole body: lean, turn, weight forward"""
    ln = yw = fx = 0.
    for h, k, f in HITS:
        n = r - h; s = 1 if k == 'n' else -1; w = K(n, (-.46, 0.), (-.15, -.55), (0., 1., 'i'), (.12, 1.), (.48, 0.)); ln += w * f * 11; yw += w * s * f * .26; rx = max(-.05, min(.26, onbag(h, -BR - .072, 0, 1.24, True).x + .247)) * K(n, (-.42, 0.), (0., 1., 's'), (.12, 1.), (.48, 0.)); fx += w * f * .055 + .6 * rx; ln += 48 * rx
    return ln, yw, fx
def pose_hero(h, r):
    ln, yw, fx = drive(r); see = K(r, (12.0, 0.), (12.35, 1.), (12.8, 1.), (13.4, 0.)); sag = K(r, (11.15, 0.), (11.75, 1.), (12.75, 1.), (13.45, 0.)); load = K(r, (24.25, 0.), (24.72, 1.), (25.0, 0., 'i')); up = K(r, (24.86, 0.), (25.05, 1., 'o')); skill = K(r, (13, 0.), (19, 1.)); lift = K(r, (25.05, 0.), (25.4, 1., 'o'))
    ff = foot(r, -.60, .13, [(13.2, 13.5, -.56, 0), (18.3, 18.6, -.60, 0), (24.3, 24.6, -.36, 0)], 1, .12); nf = foot(r, -1.10, -.13, [(13.5, 13.85, -1.06, 0), (18.6, 18.9, -1.10, 0), (24.5, 24.8, -.78, 0)], 1, -.38)
    ff, nf = [(q[0] - V((.08, 0, 0)), *q[1:]) for q in (ff, nf)]   # an arm's length from the bag, so every punch is nearly straight
    bob = .013 * skill * math.sin(2 * PI * (r - .25)) * (1 - load) * (1 - up); hx = (ff[0].x + nf[0].x) / 2 - .02 + fx - .06 * sag + .05 * up; hz = .815 + bob - .055 * sag - .125 * load + .035 * up
    heel = 10 + 20 * max(0, yw) / .3 * (1 - sag) + 26 * up; nf = (nf[0] + V((.02 * heel / 30, 0, .13 * math.sin(heel * D) * .55)), nf[1] + .5 * max(0, yw), max(nf[2], heel))
    p = P(lean=7 + ln - 3 * skill + 42 * sag + 16 * load - 12 * up, nk=-3 - .5 * ln + (6 * sag + 1.8 * sag * osc(r * BEAT, 1.5, 1)) * (1 - see) - 40 * see - 8 * up); yaw = yw * (1 - sag) - .25 * load + .32 * up
    z0 = hz; nh, fh = arm(r, 'n', hx, z0), arm(r, 'f', hx, z0)
    if load or up:
        lo = V((hx + .10, -.15, .80)); C = onbag(UP, -BR + .02, -.03, 1.0, True); top = V((-.32, -.09, 1.93)); q = lo if r < 24.8 else lo.lerp(C, ((r - 24.8) / .2) ** 2) if r < 25 else (C + V((.03, 0, .5 * K(r, (25., 0.), (25.2, 1., 'o'))))).lerp(top, K(r, (25.04, 0.), (25.45, 1., 's'))); nh = nh.lerp(q, ss(load * 1.4) if r < 24.72 else 1); fh = fh.lerp(V((hx + .20, .20, z0 + .20)), max(load * .3, up)); 
        if r > 25.45: nh = top + V((0, 0, .006 * math.sin((r - 25.45) * 9)))
    hz = hipz(hx, 0, yaw, dict(n=nf, f=ff), hz, 1); J = h.pose(p, (hx, 0.), yaw, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=.5)
    J = refoot(h, J, dict(n=nf, f=ff), yaw)
    if sag > 0:   # hands on his knees, fighting for air
        kn, kf = J['nk'] + V((.03, -.015, .055)), J['fk'] + V((.03, .015, .055)); J = h.pose(p, (hx, 0.), yaw, rz=hz, nh=tuple(V(nh).lerp(kn, sag)), fh=tuple(V(fh).lerp(kf, sag)), breath=.5); J = refoot(h, J, dict(n=nf, f=ff), yaw)
    return J
def pose_dad(d, r, hJ):
    a, s, j = bag(r); go = K(r, (11.4, 0.), (12.05, 1.), (12.75, 1.), (13.4, 0.)); off = K(r, (24.98, 0.), (25.12, 1., 'o')); ob = K(r, (24.98, 0.), (25.42, 1., 'o')); sc = 1.06; give = .55 * a * (1 - off); cheer = K(r, (25.28, 0.), (25.6, 1.))
    ff = foot(r, .60, .19, [(11.7, 12.0, .42, 0), (12.8, 13.1, .60, 0), (25.1, 25.42, .98, 0)], sc, PI - .15); nf = foot(r, 1.12, -.15, [(11.35, 11.75, -.02, 0), (13.05, 13.45, 1.12, 0), (25.02, 25.30, 1.42, 0)], sc, PI + .35); fy = K(r, (11.7, .19), (12.0, -.16), (12.8, -.16), (13.1, .19)); ff = (V((ff[0].x, fy, ff[0].z)), ff[1], ff[2])
    ny = K(r, (11.35, -.15), (11.75, -.46), (13.05, -.46), (13.45, -.15)); nf = (V((nf[0].x, ny, nf[0].z)), nf[1], max(nf[2], 7))
    hx = .84 + give - .56 * go + .34 * ob; hy = .02 - .34 * go; hz = .865 - .012 * abs(give) * 10 - .12 * go - .02 * ob
    p = P(lean=13 - 40 * give + 13 * go - 26 * ob + 14 * cheer, nk=-4 - 8 * go - 6 * cheer); hold = lambda y, z: onbag(r, BR + .06, y, z)
    nh, fh = hold(-.11, 1.30), hold(.11, 1.08); sh = V(hJ['ns']) + V((.035, -.115, .0)); tap = .03 * max(0, math.sin((r - 12.0) * 2 * PI)) if 12 < r < 12.75 else 0; nh = nh.lerp(V(sh) + V((0, 0, tap)) + V((.0, -.06, -.06 * math.sin(PI * min(1, max(0, go))) * (1 - go))), go)
    fh = fh.lerp(V((hx - .05, hy + .20, hz + .02)), go)
    if off: hd = V((hx, hy, hz)); e = .5 + .5 * math.sin((r - 25.3) * 2 * PI * 1.5); nh = nh.lerp(hd + V((-.30 - .02 * e, -.24 + .05 * cheer, .62 + .32 * cheer)), off); fh = fh.lerp(hd + V((-.26, .26, .55 + .36 * cheer)), off)
    yaw = PI + .10 * go; hz = hipz(hx, hy, yaw, dict(n=nf, f=ff), hz, sc); J = d.pose(p, (hx, hy), yaw, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=.4); return refoot(d, J, dict(n=nf, f=ff), yaw)
class Tape:
    """hand wraps that hold up when they fill the frame: under-layer, turns up the forearm, bands across the knuckles and the thumb"""
    def __init__(s, c, n=7):
        g = G('tapeA', TAPE, .8, .12, .02); v = g.pos(True); g.set('Base Color', g.mix(g.noise(v, 55., 4), mul(TAPE, .78), mul(TAPE, 1.04))); g.bump(g.noise(v, 240., 2), .22, .002) ; m = MATS['tapeA']; m2 = mat('tapeB', mul(TAPE, .70), .01, .8); i = fid(); s.i = i; s.n = n; s.u = new(tube(), m2, c, i); s.p = new(ball(), m, c, i); s.b = [new(tube(), m if k % 2 else m2, c, i) for k in range(n)]; s.w = [new(ball(), m2 if k % 2 else m, c, i) for k in range(5)]; s.th = Limb(3, m, c, i)
    def put(s, hand, elbow, sc=1.0, side=1):
        h, e = V(hand), V(elbow); d = (e - h).normalized(); u = V((0, 0, 1)) - d * d.z; u = u.normalized() if u.length > .1 else V((1, 0, 0)); x = d.cross(u); B = Matrix((x, u, d)).transposed(); at(s.p, h, .078 * sc); along(s.u, h, h + d * .19 * sc, .0605 * sc)
        for k, o in enumerate(s.b): a = h + d * (.045 + .024 * k) * sc; tl = u * (.005 if k % 2 else -.004); along(o, a - tl, a + d * .0265 * sc + tl, (.0665 + .0035 * (k % 2)) * sc)
        for k, o in enumerate(s.w): q = (k - 2) * .024; o.matrix_world = Matrix.Translation(h - d * q * sc) @ (B @ Euler(((.22, -.18, .1, -.12, .25)[k], (.15, .1, -.2, .12, -.1)[k], 0)).to_matrix()).to_4x4() @ Matrix.Diagonal((math.sqrt(.0835 ** 2 - q * q) * sc, math.sqrt(.0835 ** 2 - q * q) * sc, .016 * sc, 1))
        s.th.put([h + x * side * .055 * sc + d * .03 * sc, h + x * side * .078 * sc - d * .015 * sc + u * .01, h + x * side * .05 * sc - d * .062 * sc + u * .015], .025 * sc)
# ---------- yard ----------
CV = []   # cover sockets of every surface that snow can lie on
def snowy(m, thr=.35):
    """let snow settle on what faces up: white, matt, in growing patches"""
    T = m.node_tree; b = T.nodes.get('Principled BSDF')
    if not b or b.inputs['Emission Strength'].default_value > .3: return
    N = lambda t: T.nodes.new('ShaderNode' + t); L = T.links.new; ge, sp, nz, ad, mr, vl, mu, rm = N('NewGeometry'), N('SeparateXYZ'), N('TexNoise'), N('Math'), N('MapRange'), N('Value'), N('Math'), N('MapRange'); vl.outputs[0].default_value = 0; CV.append(vl.outputs[0]); L(ge.outputs['True Normal'], sp.inputs[0]); L(ge.outputs['Position'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 5
    ad.operation = 'ADD'; L(nz.outputs[0], ad.inputs[0]); mu.operation = 'MULTIPLY_ADD'; L(vl.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 1.0; mu.inputs[2].default_value = -.82; L(mu.outputs[0], ad.inputs[1]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .16; L(ad.outputs[0], mr.inputs[0]); rm.inputs[1].default_value = thr; rm.inputs[2].default_value = thr + .3; L(sp.outputs[2], rm.inputs[0]); f = N('Math'); f.operation = 'MULTIPLY'; L(mr.outputs[0], f.inputs[0]); L(rm.outputs[0], f.inputs[1])
    for n_ in [q for q in T.nodes if q.type == 'BUMP']:   # rain rings and grain vanish under the snow
        q = N('Math'); q.operation = 'MULTIPLY_ADD'; L(f.outputs[0], q.inputs[0]); q.inputs[1].default_value = -.85 * n_.inputs['Strength'].default_value; q.inputs[2].default_value = n_.inputs['Strength'].default_value; L(q.outputs[0], n_.inputs['Strength'])
    for k, v in (('Base Color', (.80, .85, .94, 1)), ('Roughness', .75), ('Coat Weight', 0.), ('Metallic', 0.)):
        i = b.inputs[k]; x = N('Mix'); x.data_type = 'RGBA' if k == 'Base Color' else 'FLOAT'; I = [q for q in x.inputs if q.type == ('RGBA' if k == 'Base Color' else 'VALUE') and q.name in 'AB']; L(f.outputs[0], x.inputs['Factor'] if k != 'Base Color' else x.inputs[0])
        if i.is_linked: L(i.links[0].from_socket, I[0])
        else: I[0].default_value = i.default_value
        I[1].default_value = v; L(next(o for o in x.outputs if o.type == ('RGBA' if k == 'Base Color' else 'VALUE')), i)
def gable(b, cx, cy, w, d, h, rh, wall, roof, over=.25, ax=0):
    """house body with a pitched roof made of courses of tiles. ax 0 = ridge along x"""
    b.box((cx, cy, h / 2), (w, d, h), wall, r=.01); W, Dp = (w, d) if ax == 0 else (d, w); n = 9; sl = math.atan2(rh, Dp / 2 + over)
    for s in (-1, 1):
        for i in range(n):
            q = (i + .5) / n; y = s * (Dp / 2 + over) * (1 - q); z = h - .06 + rh * q; ln = math.hypot(Dp / 2 + over, rh) / n * 1.35; b.box((cx, cy + y, z) if ax == 0 else (cx + y, cy, z), (W + 2 * over, ln, .05) if ax == 0 else (ln, W + 2 * over, .05), roof, rot=(s * -sl - s * .04, 0, 0) if ax == 0 else (0, s * sl + s * .04, 0), r=.01)
    for s in (-1, 1):   # gable triangles
        P_ = [V((-Dp / 2, 0)), V((Dp / 2, 0)), V((0, rh * .93))]; v = [(cx + s * (w / 2), cy + p.x, h - .02 + p.y) if ax == 0 else (cx + p.x, cy + s * (d / 2), h - .02 + p.y) for p in P_]; b._a([V(q) for q in v], [(0, 1, 2)], wall, False)
def yard(c):
    rn = random.Random(4); old = set(MATS); GR = wetstone('dirt', (.115, .098, .088), .50); PV = wetstone('slab', (.17, .17, .19), .62); WD = wood('fenceW', (.26, .165, .10), 2, rough=.6, worn=1.2); WD2 = wood('fenceW2', (.20, .13, .085), 2, rough=.6, worn=1.2); TB = wood('timber', (.33, .20, .10), 0, rough=.5, worn=1.); TBz = wood('timberz', (.33, .20, .10), 2, rough=.5, worn=1.); IR = metal('ironr', (.05, .055, .07), .35, .5); SI = paint('siding', (.20, .27, .33), (.42, .38, .33), age=.9); TR = paint('trimh', (.52, .50, .46), (.3, .25, .2), age=.8); RF = paint('rooft', (.13, .085, .085), (.07, .06, .07), age=.9)
    rbox((0, 0, -.05), (30, 30, .1), GR, c, idx=3, r=0); b = Batch(c, 4)   # slabs from the porch to the bag
    for i in range(5):
        for j in range(3): b.box((-.75 + j * .74 + rn.uniform(-.02, .02), 1.75 + i * .74, .012 + rn.uniform(0, .008)), (.70, .70, .05), PV, rot=(rn.uniform(-.01, .01), 0, rn.uniform(-.02, .02)), r=.02)
    b.done()
    # house: clapboards, porch, door, lit window, lamp
    HY = 6.3; b = Batch(c, 20); b.box((0, HY + 1.5, 1.7), (10.6, 3, 3.4), SI, r=.01); [b.box((0, HY - .015 - .008 * (i % 2), .22 + i * .165), (10.62, .03, .152), SI, rot=(-.07, 0, 0), r=.004) for i in range(20)]; b.box((0, HY - .03, .08), (10.7, .1, .18), PV)
    n = 11
    for i in range(n): q = (i + .5) / n; b.box((0, HY - .5 + 2.6 * q, 3.36 + 1.7 * q), (11.4, .36, .06), RF, rot=(.58, 0, 0), r=.012)
    b.box((0, HY - .5, 3.32), (11.4, .05, .2), TR); b.path([V((-5.6, HY - .58, 3.33)), V((5.6, HY - .58, 3.33))], .06, IR, 10); b.tube((4.4, HY - .1, .1), (4.4, HY - .1, 3.3), .045, IR, 10); b.done()
    b = Batch(c, 21); b.box((-.75, HY - .55, .10), (2.2, 1.1, .2), PV, r=.02); b.box((-.75, HY - 1.25, .05), (1.3, .34, .1), PV, r=.02); DX = -.75; dr = wood('hdoor', (.30, .06, .05), 2, rough=.35, worn=.7); b.box((DX, HY - .05, 1.22), (.86, .06, 2.0), dr); [b.box((DX + s * .2, HY - .09, z), (.27, .02, h_), dr) for s in (-1, 1) for z, h_ in ((.75, .7), (1.7, .7))]; [b.box((DX + s * .5, HY - .07, 1.24), (.1, .12, 2.12), TR) for s in (-1, 1)]; b.box((DX, HY - .07, 2.33), (1.2, .14, .12), TR); b.blob((DX + .34, HY - .13, 1.2), .035, metal('knob', (.6, .42, .16), .25, .1)); b.box((DX, HY - .62, .215), (.7, .42, .025), cloth('mat', (.16, .10, .07), (.24, .16, .1)), r=.004)
    b.done(); LP = V((DX + .82, HY - .22, 2.12)); b = Batch(c, 22); b.path([V((LP.x, HY, LP.z + .16)), V((LP.x, HY - .12, LP.z + .2)), V((LP.x, LP.y, LP.z + .16))], .013, IR); b.turn((LP.x, LP.y, LP.z), [(.0, .10), (.03, .10), (.10, .05), (.14, .02), (.17, 0)], IR, 18); b.done(); b = Batch(c, 999); bl = gloss('porchb', (1, .74, .42), .3, 8.); b.blob(tuple(LP - V((0, 0, .02))), (.05, .05, .06), bl); b.done().visible_shadow = False
    b = Batch(c, 23); fr = paint('winfr', (.62, .60, .55), (.4, .35, .3), age=.6); WX = 1.75; [ _win(b, x, HY, 1.75, 1.05, 1.1, random.Random(s_), fr, l_, SI, 1) for x, s_, l_ in ((WX, 3, True), (-3.1, 5, False), (3.9, 8, False))]; b.done()
    # dad's things on the porch side: boots, bin, ladder, plant
    b = Batch(c, 24); [b.tube((x, HY - .12, .12), (x + .0, HY - .02, 2.7), .022, TB, 8) for x in (-2.25, -1.85)]; [b.tube((-2.25, HY - .115 + .1 * i / 9, .3 + .27 * i), (-1.85, HY - .115 + .1 * i / 9, .3 + .27 * i), .016, TB, 8) for i in range(9)]; gal = metal('galv', (.34, .36, .38), .4, .4); b.turn((3.05, HY - .42, 0), [(0, .19), (.02, .2), (.5, .235), (.52, .25), (.55, .25), (.58, .235), (.66, .12), (.68, .03), (.7, 0)], gal, 24); [b.turn((3.05, HY - .42, 0), [(z, .22), (z + .012, .235), (z + .024, .222)], gal, 24) for z in (.15, .32)]; b.done()
    # fences on three sides
    capL = []; H_ = 1.62; SN = gloss('snowcap', (.78, .82, .9), .8, .0, var=.06, coat=0.)
    for ax, sgn, lo, hi in (('x', -1, -7.2, 6.2), ('x', 1, -7.2, 6.2), ('y', -1, -6.6, 6.6)):
        b = Batch(c, 25); u = lo
        while u < hi:
            w = rn.uniform(.115, .155); h = H_ + rn.uniform(-.05, .05) - (.14 if rn.random() < .06 else 0); q = 6.6 + rn.uniform(-.008, .008); p = (sgn * q, u + w / 2, h / 2 + .04) if ax == 'x' else (u + w / 2, sgn * (q + .5), h / 2 + .04); b.box(p, (.024, w - .008, h) if ax == 'x' else (w - .008, .024, h), rn.choice((WD, WD, WD2)), rot=(rn.uniform(-.012, .012), 0, 0) if ax == 'x' else (0, rn.uniform(-.012, .012), 0), r=.004); u += w
        for z in (.42, 1.32): b.box((sgn * 6.54, (lo + hi) / 2, z) if ax == 'x' else (0, sgn * 7.04, z), (.05, hi - lo, .09) if ax == 'x' else (hi - lo, .05, .09), WD2)
        for i in range(7): u = lo + (hi - lo) * (i + .5) / 7; b.box((sgn * 6.5, u, .88) if ax == 'x' else (u, sgn * 7.0, .88), (.11, .11, 1.76), WD2)
        b.done(); o = rbox((sgn * 6.6, (lo + hi) / 2, H_ + .10) if ax == 'x' else (0, sgn * 7.1, H_ + .10), (.08, hi - lo, .08) if ax == 'x' else (hi - lo, .08, .08), SN, c, idx=26, r=.03); capL.append(o)
    # shed, stacked tyres, wood pile, bare tree
    b = Batch(c, 27); gable(b, -5.1, -3.1, 2.0, 2.3, 1.95, .75, WD2, RF, .18, 1); [b.box((-4.085, -4.2 + i * .19, .98), (.03, .175, 1.92), WD, r=.004) for i in range(13)]; b.box((-4.05, -3.1, .95), (.03, .82, 1.8), wood('shedd', (.13, .20, .19), 2, rough=.5, worn=1.3)); b.box((-4.03, -3.1, .95), (.02, .10, 1.9), WD2, rot=(.42, 0, 0)); b.tube((-4.0, -2.78, .95), (-4.0, -2.78, 1.08), .012, IR); b.done(); o = rbox((-5.1, -3.1, 2.685), (.30, 2.64, .09), SN, c, idx=26, r=.04); capL.append(o)
    b = Batch(c, 28); rb = gloss('tyreb', (.02, .02, .025), .6, coat=.1); [b.turn((-4.2 + dx, -1.35 + dy, .02 + .19 * i), [(0, .17), (0, .29), (.03, .32), (.15, .32), (.18, .29), (.18, .17), (0, .17)], rb, 24) for i, dx, dy in ((0, 0, 0), (1, .03, -.02), (2, -.02, .03))]; [b.tube((-5.6 + .02 * (i % 3), .15 + .17 * (i % 6) + .08 * (i // 6 % 2), .10 + .15 * (i // 6)), (-4.95 + .03 * (i % 2), .15 + .17 * (i % 6) + .08 * (i // 6 % 2), .10 + .15 * (i // 6)), .075, wood('logw', (.27, .17, .1), 0, rough=.7), 9) for i in range(18)]; b.done()
    b = Batch(c, 29); BK = wood('bark', (.11, .085, .08), 2, rough=.8, worn=.3)
    def branch(p, d, L, r_, lv):
        n_ = 4; P_ = [p]
        for i in range(n_): d = (d + V((rn.uniform(-.2, .2), rn.uniform(-.2, .2), rn.uniform(-.02, .16)))).normalized(); P_.append(P_[-1] + d * L / n_)
        for i in range(n_): b.tube(P_[i], P_[i + 1], r_ * (1 - .13 * i), BK, 8 if lv < 2 else 5, r_ * (1 - .13 * (i + 1))); lv < 2 and b.blob(tuple(P_[i + 1]), r_ * (1 - .13 * (i + 1)), BK, 8)
        if lv < 4:
            for k in range(3 if lv else 4): q = rn.randint(2, 4); a_ = rn.uniform(0, 6.28); e = (d + V((math.cos(a_), math.sin(a_), rn.uniform(-.1, .5))) * rn.uniform(.6, 1.0)).normalized(); branch(P_[q], e, L * rn.uniform(.55, .75), r_ * .52, lv + 1)
    branch(V((-4.7, 2.7, 0)), V((.05, 0, 1)), 2.3, .17, 0); b.done()
    # the bag's gallows: post, arm, brace, steel shoes
    b = Batch(c, 30); px, py = -2.15, .22; b.box((px, py, 1.5), (.17, .17, 3.0), TBz, r=.012); b.box((-.88, py / 2 + .02, 2.98), (2.95, .15, .19), TB, rot=(0, 0, -math.atan2(py, 2.15)), r=.012); b.box((-1.68, .17, 2.55), (1.12, .10, .12), TB, rot=(0, -.78, -.1), r=.01); b.box((px, py, .10), (.34, .34, .2), PV, r=.02); [b.box((px, py - s * .092, 2.93), (.24, .012, .30), IR, r=.003) for s in (-1, 1)]; [b.blob((px + dx, py - .103, 2.93 + dz), .016, IR, 6) for dx in (-.07, .07) for dz in (-.09, .09)]; b.tube((0, 0, 2.86), (0, 0, 2.73), .022, IR, 10); b.box((0, 0, 2.99), (.12, .19, .22), IR, r=.004); b.done(); o = rbox((-.88, py / 2 + .02, 3.10), (2.95, .16, .08), SN, c, idx=26, rot=(0, 0, -math.atan2(py, 2.15)), r=.03); capL.append(o)
    # grass along the fences and round the posts
    b = Batch(c, 31); gm = [gloss('grs%d' % i, q, .5, coat=.1) for i, q in enumerate(((.07, .13, .05), (.11, .15, .055), (.05, .10, .045)))]
    SP = [(rn.uniform(-6.4, 6.4), -6.9 + abs(rn.gauss(0, .5))) for _ in range(150)] + [(s * (6.4 - abs(rn.gauss(0, .5))), rn.uniform(-6.6, 5.6)) for s in (-1, 1) for _ in range(120)] + [(px + rn.gauss(0, .25), py + rn.gauss(0, .25)) for _ in range(16)] + [(-4.7 + rn.gauss(0, .5), 2.7 + rn.gauss(0, .5)) for _ in range(45)] + [(rn.uniform(-6, 6), rn.uniform(-6, 5)) for _ in range(150)]
    for x, y in SP:
        if math.hypot(x, y) < 1.9 or (abs(x) < 1.4 and y > 1.2): continue
        for _ in range(4): a_ = rn.uniform(0, 6.28); l_ = rn.uniform(.07, .20); q = V((x + rn.gauss(0, .04), y + rn.gauss(0, .04), -.01)); m_ = q + V((math.cos(a_) * l_ * .2, math.sin(a_) * l_ * .2, l_ * .6)); b.tube(q, m_, .007, rn.choice(gm), 4, .005); b.tube(m_, m_ + V((math.cos(a_) * l_ * .35, math.sin(a_) * l_ * .35, l_ * .35)), .005, b.m[-1], 4, .001)
    b.done()
    # the neighbours, seen over the fence
    for i, (x, y, w, d, h, rh, ax, co, s_) in enumerate(((-11.5, 1.5, 4.5, 5, 3.4, 1.7, 1, (.25, .20, .22), 1), (-11.8, -5.5, 4.2, 5, 4.2, 1.6, 0, (.20, .23, .28), 2), (-5.0, -14, 5, 4, 3.3, 1.8, 0, (.27, .21, .19), 3), (2.6, -16, 5.2, 4, 3.0, 1.9, 1, (.21, .23, .27), 4), (9.6, -13, 5, 4.5, 4.4, 1.7, 0, (.25, .22, .24), 5), (12.0, -3, 4.5, 5.2, 3.5, 1.7, 1, (.22, .22, .27), 6), (12.2, 5, 4.5, 5.2, 3.5, 1.7, 1, (.27, .21, .19), 7))):
        b = Batch(c, 40 + i); wl = paint('nb%d' % i, co, (.3, .27, .25), age=.8); gable(b, x, y, w, d, h, rh, wl, RF, .3, ax); b.box((x + w * .22, y + d * .1, h + rh * .8), (.45, .45, 1.2), WD2); lt = gloss('nbw%d' % i, WINC[i % 3], .5, 1.0, var=.3); dk = gloss('nbd', (.03, .04, .07), .1)
        for k in (-1, 0, 1):
            for f_ in (0, 1): lit = (k + f_ + i) % 3 == 0; m_ = lt if lit else dk; tx = -math.copysign(1, x) if abs(x) > 8 and abs(y) < 9 else 0; q = (x + tx * (w / 2 + .01), y + k * d * .28, 1.2 + f_ * 1.55) if tx else (x + k * w * .28, y + d / 2 + .01, 1.2 + f_ * 1.55); b.box(q, (.03, .75, .95) if tx else (.75, .03, .95), m_, r=.002); b.box(q, (.05, .04, .95) if tx else (.04, .05, .95), TR, r=.002)
        b.done()
    # street lamp in the lane behind the fence (front light of the night part) and wires
    SL = V((-3.6, -7.9, 4.3)); b = Batch(c, 50); b.tube((SL.x, SL.y - .5, 0), (SL.x, SL.y - .5, 4.45), .055, IR, 12); b.path([V((SL.x, SL.y - .5, 4.45)), V((SL.x, SL.y - .2, 4.6)), V((SL.x, SL.y, 4.45))], .03, IR); b.turn(tuple(SL), [(0, .2), (.03, .19), (.12, .06), (.16, 0)], IR, 18); b.done(); b = Batch(c, 999); slg = gloss('lanel', (.72, .84, 1), .3, 9.); b.blob(tuple(SL), (.12, .12, .06), slg); b.done().visible_shadow = False
    b = Batch(c, 51); wm = gloss('wirem', (.015, .015, .02), .6)
    for k in range(2): b.path([V((-12 + 24 * i / 20, -8.4 - .15 * k, 5.2 + .2 * k - .6 * math.sin(PI * i / 20))) for i in range(21)], .012, wm, 5)
    b.done()
    put = scooter(c); put((1.45, 4.85, .0), (0, 0, PI + .20)); 
    for k in set(MATS) - old:
        if k not in ('snowcap', 'porchb', 'lanel', 'hdoor') and not k.startswith(('winl', 'nbw', 'wincu')): snowy(MATS[k])
    return dict(caps=capL, LP=LP, SL=SL, WIN=V((WX, HY - .2, 1.75)), porch=bl, lane=slg)
def make_bag(c):
    lea = gloss('leather', (.20, .055, .03), .38, .01, bumps=.35, var=.4, coat=.25); dk = gloss('leatherd', (.07, .025, .02), .4, .0, bumps=.3); tp = gloss('duct', (.38, .39, .41), .35, .0, var=.15); ir = metal('chainm', (.42, .42, .45), .3, .3); z1 = PIV.z - BT; z0 = z1 - BL
    def fn():
        b = Batch(c, fid()); b.turn((0, 0, 0), [(z0, .0), (z0 + .004, .10), (z0 + .03, .158), (z0 + .07, BR), (z0 + .25, BR * 1.012), (z0 + .6, BR * .99), (z1 - .06, BR), (z1 - .02, .165), (z1, .14), (z1 + .002, 0)], lea, 36)
        for z in (z0 + .16, z1 - .12): b.turn((0, 0, 0), [(z - .022, BR), (z - .02, BR + .006), (z + .02, BR + .006), (z + .022, BR)], dk, 36)
        b.turn((0, 0, 0), [(1.12, BR), (1.121, BR + .0055), (1.215, BR + .006), (1.216, BR)], tp, 36); b.turn((0, 0, 0), [(1.20, BR + .001), (1.202, BR + .0085), (1.29, BR + .008), (1.292, BR)], tp, 36, rot=None)
        for a in range(4): q = V((math.cos(a * PI / 2 + .78) * .15, math.sin(a * PI / 2 + .78) * .15, z1 - .03)); b.box(q, (.035, .035, .10), dk, rot=(0, 0, a * PI / 2 + .78), r=.004)
        b.done(); b = Batch(c, 60)
        for a in range(4):
            p = V((math.cos(a * PI / 2 + .78) * .145, math.sin(a * PI / 2 + .78) * .145, z1 + .02)); q = V((0, 0, PIV.z - .38)); n = 8
            for i in range(n): u, w = p.lerp(q, i / n), p.lerp(q, (i + 1.25) / n); s_ = V((.009, 0, 0)) if i % 2 else V((0, .009, 0)); b.tube(u + s_, w + s_, .0045, ir, 6); b.tube(u - s_, w - s_, .0045, ir, 6)
        for i in range(8): z = PIV.z - .38 + .048 * i; s_ = V((.012, 0, 0)) if i % 2 else V((0, .012, 0)); b.tube(V((0, 0, z)) + s_, V((0, 0, z + .058)) + s_, .006, ir, 6); b.tube(V((0, 0, z)) - s_, V((0, 0, z + .058)) - s_, .006, ir, 6)
        b.blob((0, 0, PIV.z - .385), .022, ir, 8); b.done()
    return group(c, fn, tuple(PIV))
# ---------- sky ----------
SUND = V((.36, -.93, .20)).normalized()
def sky_world():
    """clouds that change with the season. The sky really lights the yard"""
    T = S.world.node_tree; T.nodes.clear(); N = lambda t, **k: T.nodes.new('ShaderNode' + t); L = T.links.new; tc, sp, nz, mp = N('TexCoord'), N('SeparateXYZ'), N('TexNoise'), N('Mapping'); L(tc.outputs['Generated'], sp.inputs[0]); L(tc.outputs['Generated'], mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1.8, 1.8, 7.5); L(mp.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 7; nz.inputs['Distortion'].default_value = .4
    def mr(s_, a, b): n = N('MapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; L(s_, n.inputs[0]); return n.outputs[0]
    def mx(f, a, b): n = N('Mix'); n.data_type = 'RGBA'; I = [i for i in n.inputs if i.type == 'RGBA']; L(f, n.inputs[0]); L(a, I[0]); L(b, I[1]); return next(o for o in n.outputs if o.type == 'RGBA')
    col = {k: N('RGB').outputs[0] for k in ('lo', 'hi', 'cl', 'gl')}; g = mx(mr(sp.outputs[2], 0., .55), col['lo'], col['hi']); cs = N('Value').outputs[0]; m = N('Math'); m.operation = 'MULTIPLY'; L(mr(nz.outputs[0], .44, .70), m.inputs[0]); L(cs, m.inputs[1]); g = mx(m.outputs[0], g, col['cl'])
    dt = N('VectorMath'); dt.operation = 'DOT_PRODUCT'; nn = N('VectorMath'); nn.operation = 'NORMALIZE'; L(tc.outputs['Generated'], nn.inputs[0]); L(nn.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = SUND; gs = N('Value').outputs[0]; pw = N('Math'); pw.operation = 'POWER'; L(mr(dt.outputs['Value'], .45, 1.0), pw.inputs[0]); pw.inputs[1].default_value = 1.6; m = N('Math'); m.operation = 'MULTIPLY'; L(pw.outputs[0], m.inputs[0]); L(gs, m.inputs[1]); g = mx(m.outputs[0], g, col['gl'])
    bg, bg2, mi, lp, o = N('Background'), N('Background'), N('MixShader'), N('LightPath'), N('OutputWorld'); L(g, bg.inputs[0]); L(g, bg2.inputs[0]); L(lp.outputs['Is Camera Ray'], mi.inputs[0]); L(bg.outputs[0], mi.inputs[1]); L(bg2.outputs[0], mi.inputs[2]); L(mi.outputs[0], o.inputs[0]); return dict(col=col, cloud=cs, glow=gs, amb=bg.inputs[1], see=bg2.inputs[1])
def flakes(path, a, cam, n, lit, seed=2, vf=.95, size=.0075, box_=(-5, 5, -5.5, 5.5, 4.4), puffs=(), gold=0.):
    """snow (or dust in the sun): every flake sways down, hidden behind things by the depth picture. puffs = [(centre, age s, amount, colour)] knocked off the bag"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.z.npy'); zh, zw = z.shape[:2]; cl = V(cam); la = [Image.new('RGB', (W, H)) for _ in range(3)]; dr = [ImageDraw.Draw(q) for q in la]; x0, x1, y0, y1, top = box_
    M = (S.camera.matrix_world.normalized().inverted()); f = S.camera.data.lens / 24 * H
    def dot(p, r_, col, k):
        q = M @ p
        if q.z > -.35: return
        x, y = W / 2 + f * q.x / -q.z, H / 2 - f * q.y / -q.z
        if not (0 <= x < W and 0 <= y < H): return
        d = (p - cl).length
        if float(z[int(y * zh / H), int(x * zw / W)]) < d * .985: return
        R_ = max(.5 * W / 1080, r_ * f / -q.z); near = d < 1.9; k *= .45 if near else 1; R_ *= 1.5 if near else 1; dr[2 if near else 0 if d > 5 else 1].ellipse((x - R_, y - R_, x + R_, y + R_), fill=tuple(int(min(250, 255 * v * k)) for v in col))
    for i in range(n):
        q = random.Random(i * 7919 + seed); v = vf * q.uniform(.7, 1.3); u = a * v / top + q.random() * 9; cyc = math.floor(u); u -= cyc; q = random.Random((i * 104729 + cyc * 7877 + seed) & 0xffffff); x, y, w1, w2, ph = q.uniform(x0, x1), q.uniform(y0, y1), q.uniform(.8, 1.8), q.uniform(.6, 1.5), q.uniform(0, 6)
        p = V((x + .16 * math.sin(a * w1 + ph) - .35 * (1 - u) * (1 - gold), y + .14 * math.sin(a * w2 + ph * 2), top * ((1 - u) if gold < .5 else .15 + .8 * u))); dot(p, size * q.uniform(.6, 1.5), lit(p), q.uniform(.6, 1.0))
    for o, age, k, col in puffs:
        q = random.Random(int(o.x * 997) + int(k * 100)); fa = max(0, 1 - age / .55)
        for m in range(int(70 * k)):
            d = V((q.gauss(-.25, 1), q.gauss(0, 1), q.gauss(.35, .8))).normalized(); v = q.uniform(.5, 2.6); e = (1 - math.exp(-5 * age)) / 5; dot(V(o) + d * (BR * .8 + v * e) - V((0, 0, 2.2 * age * age)), q.uniform(.003, .009) * (1 + 1.5 * age), col, fa * q.uniform(.4, 1.))
    A_ = np.asarray(im, np.float32); u = W / 1080
    for q, bl in zip(la, (1.1, .8, 4.5)): B_ = np.asarray(q.filter(ImageFilter.GaussianBlur(bl * u)), np.float32); A_ = 255 - (255 - A_) * (255 - B_) / 255
    Image.fromarray(np.clip(A_, 0, 255).astype(np.uint8)).save(path)
# ---------- scene ----------
def s_grind(c, cam):
    CV.clear(); world((0, 0, 0), 0); sk = sky_world(); Y = yard(c); put = make_bag(c)
    he = Actor('hero', c, **HEROK); dad = Actor('dad', c, **DADK); bothsides(he, None); bothsides(dad, None); wr = {(f, k): Tape(c) for f in ('h', 'd') for k in 'nf'}
    bl = {k: Blood(c, wr[('h', k)].i, .0885) for k in 'nf'}; bm = mat('bloodw', (.33, .012, .016), .02, .35); kn_ = [new(ball(), bm, c, 999) for _ in range(12)]; sm_ = [new(ball(), bm, c, 999) for _ in range(5)]
    gr = Grip('hg', c, MATS['heroB'], wrap=MATS['tapeA']); gr.fine(True)
    for f in (he, dad): [setattr(f.hand[k], 'hide_render', True) for k in 'nf']
    for k, m in MATS.items():
        if k.startswith(('heroB', 'herotee', 'heroslv', 'herosh', 'dadB', 'dadtee', 'dadslv', 'dadsh', 'dadcap')): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = .45; q['Specular IOR Level'].default_value = .4
    porch = light('SPOT', tuple(Y['LP'] - V((0, .04, .06))), (.3, .6, .3), 0, (1, .68, .36), .05, c, 150, .6); win = light('AREA', tuple(Y['WIN'] - V((0, .12, 0))), (1.5, 1, .3), 0, (1, .7, .4), .9, c); lane = light('SPOT', tuple(Y['SL'] - V((0, 0, .06))), (0, .2, .7), 0, (.62, .77, 1), .10, c, 95, .5)
    sun = light('SUN', (0, 0, 9), None, 0, (1, .58, .26), .0, c); sun.data.angle = .012; sun.rotation_euler = (-SUND).to_track_quat('-Z', 'Y').to_euler(); bounce = light('AREA', (-.6, 5.6, 2.6), (0, 0, 1), 0, (1, .66, .42), 4.5, c)
    for L_ in (win, bounce, porch): L_.visible_glossy = False
    em = lambda m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e_p, e_l = em(Y['porch']), em(Y['lane']); SK = dict(lo=((.085, .10, .17), (.56, .64, .80), (1.0, .44, .22)), hi=((.020, .028, .062), (.28, .38, .60), (.13, .16, .36)), cl=((.11, .12, .18), (.70, .76, .88), (.86, .33, .27)), gl=((0, 0, 0), (0, 0, 0), (1.0, .62, .32)))
    LP_, SL_ = Y['LP'], Y['SL']
    def upd(t, a):
        r = rr(t); tick(t + 3); n1, s1 = k_day(r), k_sun(r); cv = k_cover(r)
        for o in CV: o.default_value = cv
        for o in Y['caps']: o.scale.z = max(.02, cv ** 1.4); o.hide_render = cv < .06
        for k, (A_, B_, C_) in SK.items(): sk['col'][k].default_value = (*lerp(lerp(A_, B_, n1), C_, s1), 1)
        sk['cloud'].default_value = .8 - .15 * s1; sk['glow'].default_value = .85 * s1; sk['amb'].default_value = 1.0 - .25 * n1 - .20 * s1; sk['see'].default_value = 1.0 - .10 * n1 + .05 * s1
        porch.data.energy = 460 * (1 - .75 * n1) * (1 - s1); e_p.default_value = 8 * (1 - .4 * n1) * (1 - s1) + .1; win.data.energy = 26 * (1 - .5 * n1) * (1 - s1); lane.data.energy = 2300 * K(r, (7, .55), (9, 1.)) * (1 - n1) ** 1.5; e_l.default_value = 9 * (1 - n1) + .05; sun.data.energy = 5.2 * s1; bounce.data.energy = 55 * s1
        put(PIV + V((0, 0, bag(r)[2])), (bag(r)[1], -bag(r)[0], 0)); J = pose_hero(he, r); Jd = pose_dad(dad, r, J)
        for f, j, sc in (('h', J, 1.0), ('d', Jd, 1.06)): [wr[(f, k)].put(j[k + 'h'], j[k + 'e'], sc, -1 if (k == 'n') == (f == 'h') else 1) for k in 'nf']
        [bl[k].put(J[k + 'h'], J[k + 'e'], K(r, (9.95, 0.), (10.1, .22), (12, .3), (15.5, .4), (18, .6), (24, 1.))) for k in 'nf']; bM = bagM(r)
        for i_, (o, (yy_, zz_, q_, r1_)) in enumerate(zip(sm_, ((-.05, 1.25, 1., 17.02), (.045, 1.30, .8, 18.02), (-.02, 1.215, .7, 21.02), (.02, 1.262, .9, 22.02), (-.07, 1.20, .6, 23.02)))): w_ = min(1, max(0, (r - r1_) * 4)); o.hide_render = w_ <= 0; o.matrix_world = bM @ Matrix.Translation((-math.sqrt((BR + .009) ** 2 - yy_ ** 2), yy_, zz_ - PIV.z)) @ Matrix.Rotation(yy_ / BR, 4, 'Z') @ Matrix.Diagonal((.003, .030 * q_ * w_ + 1e-4, (.020 + .012 * (i_ % 2)) * q_ * w_ + 1e-4, 1))
        cl = r < 8.0 or r >= UP + .28; w_ = wr[('h', 'n')]   # close-ups: a fist with fingers. It takes over on the frame of an impact
        gr.fine(r < 7.9 or r > 25.55)
        for o in gr.objs: o.hide_render = not cl
        for o in [w_.p] + w_.w + w_.th.t + w_.th.b: o.hide_render = cl
        if cl:
            hn, F_d = V(J['nh']), (V(J['nh']) - V(J['ne'])).normalized(); vw = V((math.sin(-38 * D), -math.cos(-38 * D), .1)) if r < 9 else V((-.42, .90, -.05)); sd = (vw - F_d * F_d.dot(vw)).normalized(); sd = Matrix.Rotation((150 if r < 9 else 205) * D, 3, F_d) @ sd; ax = sd.cross(F_d); ax = ax if (ax.z > 0 if r < 9 else ax.x < 0) else -ax; gr.wrap(hn + F_d * .035 - sd * .035, ax, sd, F_d, .021, hn - F_d * .05, 1, tip=F_d)
            knf = (hn + F_d * .035 - sd * .035, ax, sd, F_d)
        for o in kn_: o.hide_render = r < UP + .28   # placed only from then on; before it they would sit in the yard at full size
        # one camera: round the bag, never stopping
        ph = Sp(r, (7, -40.), (8, -35.), (10, -14.), (12, 10.), (14, 40.), (15.6, 60.), (16.55, 114.), (18, 130.), (20, 147.), (23, 176.), (25, 197.), (26, 207.)) * D; ds = math.exp(Sp(r, (7, math.log(.50)), (7.5, math.log(1.0)), (8.2, math.log(2.6)), (9.6, math.log(4.8)), (12.2, math.log(4.4)), (14.5, math.log(4.9)), (17, math.log(4.5)), (20, math.log(4.15)), (23, math.log(4.05)), (25.1, math.log(3.95)), (25.5, math.log(2.1)), (26, math.log(.50)))); zc = Sp(r, (7, .06), (8.2, .7), (9.8, 1.85), (11.2, 1.5), (12.6, .75), (15, 1.0), (16.1, 1.75), (18, .4), (21, -.25), (24, -.42), (25, -.38), (25.5, -.30), (26, -.10))
        k0, k1 = K(r, (7, 1.), (8.6, 0., 'q')), K(r, (25.04, 0.), (25.78, 1., 'q')); G_ = V(FIST) + V((-.018, .015, .035)); ce = V((Sp(r, (7, -.5), (8.4, -.44), (10, -.08), (12, -.18), (14.5, -.02), (18, 0.), (22, .0), (24.5, .05), (25.1, -.06)), .05, Sp(r, (7, 1.1), (10, 1.25), (12, 1.10), (15, 1.2), (20, 1.32), (24, 1.40), (25, 1.5)))); tg = ce.lerp(G_, k0).lerp(V(J['nh']) + V((0, 0, .05)), k1); lo = tg + V((math.sin(ph) * ds, -math.cos(ph) * ds, zc)); lo.z = max(.32, lo.z); fv = Sp(r, (7, 40.), (9.4, 44.), (12, 42.), (15, 44.), (18, 46.), (20, 51.), (25, 52.), (26, 40.))
        hits = [(h, f) for h, _, f in HITS] + [(UP, 2.2)]; sh = sum(.010 * f * math.sin((r - h) * BEAT * 17 * 2 * PI) * math.exp(-(r - h) * BEAT * 11) for h, f in hits if 0 <= r - h < 1)
        lp = [(LP_, (1, .68, .36), 1.6 * (1 - s1)), (Y['WIN'], (1, .7, .4), .5 * (1 - s1)), (SL_, (.62, .77, 1), 3.0 * (1 - n1))]; kr, kf = k_rain(r), k_fall(r); bodies = [(J['head'], .155), (J['ns'], .08), (Jd['head'], .165), (Jd['fs'], .09), (onbag(r, 0, 0, 1.86), .15)]; pre = []
        sho = []; pf = []
        for h, k, f in HITS + [(UP, 'n', 2.)]:
            ag = (r - h) * BEAT
            if 0 <= ag < .55:
                o = onbag(h, -BR, 0, 1.24 if h < UP else 1.05, True)
                if kr > .3: sho.append((o, ag + .03, .55 * f))
                else: pf.append((o, ag + .03, f, lerp((.85, .9, 1.), (1., .72, .38), s1)))
        if kr > .02: st = Storm(lp, lambda x, y: 0. if y < 5.6 else None, box=(-5.5, 5.5, -5.5, 6), n=int(3000 * kr), top=6.5, amb=(.30, .38, .54)); pre.append(lambda p: st.paint(p, t + 3, lo, bodies if kr > .5 else (), shock=sho))
        def lit(p):
            q = V(lerp((.34, .40, .52), (.62, .68, .80), n1))
            for w, col, e in lp: q += V(col) * (e / (.6 + (w - p).length_squared))
            return tuple(q)
        if kf > .02 or (pf and kr <= .3): pre.append(lambda p: flakes(p, t + 3, lo, int(2100 * kf), lit, puffs=pf))
        if s1 > .2: pre.append(lambda p: flakes(p, t + 3, lo, int(260 * s1), lambda q: (1, .74, .4), seed=9, vf=.10, size=.0032, box_=(-3, 3, -3.5, 3, 3.0), gold=1.))
        if r >= UP + .28:   # his raw knuckles, on the side we see
            C_, ax_, sd_, fr_ = knf
            for o in kn_: o.matrix_world = Matrix.Translation((0, 0, -9))
            S.view_layers[0].update(); dg_ = bpy.context.evaluated_depsgraph_get()
            for j_, o in enumerate(kn_):   # scraped skin, three uneven spots per finger (j_ // 4), on the skin exactly where the lens sees each finger
                q_ = C_ + ax_ * ((j_ % 4 - 1.5) * .041 + (0, .008, -.007)[j_ // 4]) + (sd_ * math.cos(62 * D) + fr_ * math.sin(62 * D)) * .0414 + V((0, 0, .008 - .006 * (j_ % 2) + (0, -.007, .009)[j_ // 4])); d_ = (q_ - lo).normalized(); hit, p_, n_, *_ = S.ray_cast(dg_, q_ - d_ * .16, d_, distance=.3); o.hide_render = not hit
                if not hit: continue
                y_ = n_.cross(ax_).normalized(); o.matrix_world = Matrix.Translation(p_) @ Matrix((y_.cross(n_), y_, n_)).transposed().to_4x4() @ Matrix.Diagonal(((.0052, .0072, .0030)[j_ // 4] * (1 + .25 * (j_ % 3 - 1)), (.0090, .0040, .0034)[j_ // 4] * (1.1 - .3 * (j_ % 2)), .0016, 1))
        fxl = []
        def fist(q, k):
            if q > 24.75: lo_ = V((V(J['hip']).x + .10, -.15, .80)); C_ = onbag(UP, -BR + .02, -.03, 1.0, True); return lo_.lerp(C_, max(0, min(1, (q - 24.8) / .2)) ** 2) if q <= 25 else C_ + V((.03, 0, .5 * K(q, (25., 0.), (25.2, 1., 'o'))))
            return arm(q, k, V(J['hip']).x, V(J['hip']).z)
        for i_, (h_, k_, f_) in enumerate(HITS + [(UP, 'n', 2.)]):
            n_ = r - h_
            if -.13 < n_ < .035 and h_ > 13 or -.13 < n_ < .035 and f_ > .5: fxl.append(lambda p, h_=h_, k_=k_, f_=f_, i_=i_: rip(p, [fist(max(h_ - .30, r - .17 + .17 * q / 7), k_) for q in range(8)], .085, min(1.15, .35 + .65 * f_), seed=i_ + 1))
            ag = n_ * BEAT
            if 0 <= ag < 1.0:
                o_ = onbag(h_, -BR - .01, 0, 1.24 if h_ < UP else 1.02, True); c_ = lerp(lerp((.42, .46, .55), (.80, .84, .92), n1), (1., .80, .52), s1); g_ = (.35 if h_ < 13 else .62 if h_ < 18.5 else .85) * f_
                fxl.append(lambda p, o_=o_, ag=ag, g_=g_, c_=c_, i_=i_: dust(p, o_, ag, g_ * .8, (-.55, -.25 if r < 16 else .35, .45), c_, seed=i_ + 3))
                if h_ > 16.9 and ag < .5: fxl.append(lambda p, o_=o_, ag=ag, f_=f_, i_=i_: drops(p, o_, ag, .35 + .3 * f_, (-.8, 0, .5), seed=i_ + 11))
        look_ = (tg - lo).normalized(); SP_ = lo + SUND * 40; hl = []
        if (LP_ - lo).normalized().dot(look_) > .5 and s1 < .9: hl += [(LP_, .20, (1, .68, .36), .5 * (1 - s1) * (1 - .4 * n1)), (Y['WIN'], .16, (1, .66, .36), .16 * (1 - s1))]
        if (SL_ - lo).normalized().dot(look_) > .5 and n1 < .9: hl.append((SL_, .2, (.62, .77, 1), .5 * (1 - n1)))
        if SUND.dot(look_) > .4 and s1 > .05: hl += [(SP_, .16, (1, .80, .55), .75 * s1), (SP_, .75, (1, .42, .18), .26 * s1)]
        return dict(cam=(tuple(lo), tuple(tg), fv), roll=Sp(r, (7, -3.), (10, 0.), (18, 1.5), (24, -2.), (26, 0.)), shake=sh, pre=pre, post=fxl + ([carry(os.path.join(HERE, '../dad-calling/join_dad.jpg'), (round(t * 30) + .5) / 8, zoom=1.12)] if t < .26 else []), air=dict(halos=hl, focus=ds + 2.4, blur=1.3, top=.80, sat=1.04 + .08 * s1, gain=1.14 + .05 * n1 - .09 * s1), figs=dict(hero=he, dad=dad))
    return upd
