"""DAD CALLING opening: who is where, on which beat. No meshes here, only movement, so the sign bake, the screen feed, the crowd and the scene all read the same choreography.
r = beats since the first frame (r = 0 is song time 18.88 s, r - 32 is the beat count of dad's scene, its first frame is r = 18.024). Hall coordinates: floor 0, stage towards +y.
0-4 he jumps with the sign, she sings, the star walks in | 4 kiss, confetti, he lands and stands still | 6 he runs | 7.4 through the barrier gate | 8 the guard's hand on his chest, the sign flies
10 "NO." | 11.5 the guard turns him round | 12-16 down the aisle, the camera backs away in front of them, through the hall door | 17 out of the street door into the rain | 18.024 = dad's scene"""
import math
from reelkit import *
BEAT = .508; N = 275; END = 32 - 213 / 30 / BEAT; OY = 8.4; D_ = math.pi / 180
rt = lambda t: END + (t - N / 30) / BEAT       # seconds -> beats
tr = lambda r: N / 30 + (r - END) * BEAT
def ip(r, f, w=.02): return (V(f(r + w)) - V(f(r - w))) / (2 * w)
def right(yaw): return V((math.sin(yaw), -math.cos(yaw), 0))
def front(yaw): return V((math.cos(yaw), math.sin(yaw), 0))
class Walk:
    """feet that never slide: every foot is nailed to the floor from strike to lift, the hip travels over it. path(r) -> (x, y), yaw(r). strikes = [(beat, 'R' or 'L'[, (x, y) fixed place[, beat it lifts]])]"""
    def __init__(s, path, yaw, strikes, st=.32, w=.085, sc=1.0, fore=.0, kick=1.0):
        s.P = {'R': [], 'L': []}; s.st, s.sc, s.kick = st, sc, kick
        for q in strikes:
            r, k = q[:2]
            if len(q) > 2: p = V((*q[2], 0))
            else: p = V((*path(r + st / 2), 0)); y = yaw(r + st / 2); p += right(y) * w * sc * (1 if k == 'R' else -1) + front(y) * fore * (1 if k == 'L' else -1)
            s.P[k].append((r, p, q[3] if len(q) > 3 else None))
    def foot(s, k, r):
        L = s.P[k]; i = max([j for j, q in enumerate(L) if q[0] <= r] or [0]); a, p, up_ = L[i]
        if i + 1 == len(L): return p.copy(), True, 0., 1., p
        b1, q, _ = L[i + 1]; lift = up_ or max(a + s.st, b1 - .62)
        if r <= lift: return p.copy(), True, 0., 1. - .9 * max(0, min(1, (r - lift + .12) / .12)), p
        w = (r - lift) / (b1 - lift); d = (q - p).length; e = w * w * (3 - 2 * w); o = p.lerp(q, e); o.z = min(.30, .05 + .20 * d) * s.kick * math.sin(math.pi * w ** .8); return o, False, (-34 * math.sin(2 * math.pi * w) if w < .5 else -14 * math.sin(2 * math.pi * w)) * min(1, d * 2), max(0, (w - .3) / .7) ** 2, q
def legs3(hip, F, yaw, sc=1.0, T=None):
    """thigh, knee and foot angles for the feet F = dict(n=, f=) in the world, whichever way he faces. T = foot pitch in degrees; a planted sole lies flat until the shin leans too far"""
    o = {}; f = front(yaw); nr = right(yaw) * (1 if math.cos(yaw) >= 0 else -1); A, B = .42 * sc, .39 * sc
    for k in 'nf':
        d = V(F[k]) - V(hip); dx, dv = d.dot(f), d.z + .062 * sc; la = max(-.45 * sc, min(.45 * sc, d.dot(nr) - .0525 * sc * (1 if k == 'n' else -1))); dz0 = -math.hypot(dv, la); pit = T[k] if T else 0.; heel = 0.
        for _ in range(4):
            pt = pit + heel; dz = dz0 + max(0, -math.sin(pt * D_)) * .13 * sc + max(0, math.sin(pt * D_)) * .03 * sc; fx = dx + (.13 * sc * (1 - math.cos(pt * D_)) if pt < 0 else 0)
            L = min(math.hypot(fx, dz), (A + B) * .9985); ph = math.atan2(fx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; sh = (th - kn) / D_; heel = heel * .5 + .5 * min(0., (sh + 34) * 1.1)
        o[k + 'th'], o[k + 'kn'], o[k + 'toe'] = th / D_, kn / D_, pt; o[k + 'roll'] = math.atan2(la, -dv) / D_
    return o
def reach(z, hip, feet, sc=1.0):
    """hip height that every foot on the floor can hold: soft minimum"""
    for _, _, _, k, p in feet:   # k: how much weight is on it, comes and goes softly, so the hips never drop in one frame
        q = math.hypot(hip[0] - p.x, hip[1] - p.y); m = math.sqrt(max(.05, (.803 * sc) ** 2 - q * q)) + .062 * sc
        if z > m - .15: z = z - k * .5 * ((z - m) + math.sqrt((z - m) ** 2 + .0004))
    return z
def jump(r, h=.2, pre=.2):
    """one jump per beat, both feet land on the beat: legs give way, then he takes off with exactly the speed the arc needs. returns body height, foot height, 0-1 in the air"""
    v = r % 1.0
    if v < pre: return -h * 4 / (1 - pre) * pre / math.pi * math.sin(math.pi * v / pre), 0., 0.
    w = (v - pre) / (1 - pre); return h * 4 * w * (1 - w), h * 4 * w * (1 - w) * (1 + .35 * math.sin(math.pi * w)), math.sin(math.pi * w)
# ---------- him ----------
X0 = -.25
def hero_xy(r): return Sp(r, (5.8, (X0, 0.)), (6.4, (X0 + .02, .42)), (7, (-.2, 1.55)), (7.5, (-.16, 2.6)), (7.9, (-.24, 3.50)), (8.04, (-.28, 3.68)), (8.35, (-.32, 3.56)), (9.2, (-.30, 3.66)), (10.1, (-.30, 3.66)), (10.6, (-.30, 3.62)), (11.45, (-.30, 3.62)), (12.0, (-.13, 3.40)), (12.6, (.02, 2.52)), (13, (.03, 1.72)), (14, (0., -.40)), (15, (0., -2.62)), (16, (0., -4.82)), (16.6, (.0, -6.10)), (17.1, (.06, -7.20)), (17.5, (.22, -8.04)), (17.8, (.33, -8.36)), (END, (.38, -8.4)), (19, (.64, -8.4)))
def hero_yaw(r): return Sp(r, (5.6, 62.), (6.5, 82.), (7.6, 84.), (8.0, 70.), (8.6, 60.), (11.4, 60.), (11.75, 15.), (12.1, -55.), (12.5, -88.), (16.7, -88.), (17.2, -58.), (17.7, -14.), (END, 0.), (19, 0.)) * D_
HW = Walk(hero_xy, hero_yaw, [(0, 'R'), (0, 'L'), (6.15, 'L'), (6.5, 'R'), (6.85, 'L'), (7.2, 'R'), (7.55, 'L'), (7.88, 'R'), (8.12, 'L'), (8.45, 'R'), (11.72, 'L'), (11.98, 'R'), (12.25, 'L'), (12.6, 'R')] + [(13 + i * .42, 'LR'[i % 2]) for i in range(9)] + [(16.8, 'R'), (17.1, 'L'), (17.5, 'R', (.5, -8.455)), (17.72, 'L', (.14, -8.345), 17.8), (18.45, 'L', (.5, -8.345))], fore=.05)
def hero(r):
    """returns dict(hip xyz, lean, nk, yaw, feet n f, hands n f, handfree) in the hall. near = his right all the way, he never crosses the angle where the figure swaps sides"""
    x, y = hero_xy(r); yaw = hero_yaw(r); R, L = HW.foot('R', r), HW.foot('L', r); z = .845; air = 0.; kiss = K(r, (3.98, 0.), (4.5, 1.))
    if r < 4: jz, fz, air = jump(r + 1 if r < 0 else r); z += jz + .022 * (r % 1 > .2); R, L = [(p + V((0, 0, fz)) - front(yaw) * .10 * air * (1, .7)[i], d and not air, -26 * air, 0, p) for i, (p, d, _, _, _) in enumerate((R, L))]
    else:
        z += -.07 * math.exp(-(r - 4) * 5) * math.sin(min(math.pi, (r - 4) * 6)) - .035 * K(r, (5.2, 0.), (5.95, 1.), (6.3, .3), (6.6, 0.)) - .05 * K(r, (9.98, 0.), (10.5, 1.), (11.4, 1.), (11.9, .2), (12.3, .4), (16.5, .4), (17.2, 0.)); run = K(r, (6., 0.), (6.4, 1.), (7.8, 1.), (8.1, 0.), (12, 0.), (12.6, 1.), (16.8, 1.), (17.3, 0.)); z += run * .025 * math.sin(2 * math.pi * r / .42)
        z = reach(z, (x, y), [R, L])
    lean = Sp(r, (3.9, -5.), (4.15, 4.), (4.7, -1.), (5.4, 1.), (5.95, 13.), (6.5, 24.), (7.5, 22.), (7.95, 12.), (8.1, -16.), (8.45, 2.), (9.2, 10.), (9.9, 9.), (10.35, 4.), (11.3, 5.), (11.7, -6.), (12.2, 14.), (12.8, 24.), (14, 17.), (15, 21.), (16, 17.), (17, 18.), (17.6, 21.), (END, 22.), (19, 40.))
    if r < 3.9: lean = -5 + 4 * math.sin(2 * math.pi * r) * min(1, r * 3)
    nk = Sp(r, (3.9, -14.), (4.2, 2.), (4.6, -13.), (5.4, -11.), (5.9, -18.), (6.5, -30.), (7.6, -30.), (8.0, -14.), (8.12, 20.), (8.6, -16.), (9.9, -20.), (10.25, -4.), (10.7, 30.), (11.4, 38.), (11.8, 22.), (12.2, 8.), (13, 6.), (14.4, -8.), (16, -10.), (17, -22.), (END, -30.), (19, -34.))
    if r < 3.9: nk = -13 + 6 * math.sin(2 * math.pi * r - .9)
    h = V((x, y, z)); f, q = front(yaw), right(yaw); u = V((0, 0, 1)); arm = lambda a, b, c: q * a + f * b + u * c   # to his right, forward, up
    b_ = math.sin(2 * math.pi * (r / .84)); up_ = (.98 + .075 * air - .05 * (r % 1 < .2) * math.sin(math.pi * (r % 1) / .2)) if r < 4 else .98
    tw = .045 * math.sin(math.pi * r) * min(1, max(0, (4 - r) * 3)); S0 = (.387, .037, up_ + tw); S1 = (-.225, -.256, up_ - tw)   # both hands on one line that faces the lens
    nh = Sp(r, (4.0, S0), (4.7, (.387, .03, .93)), (5.35, (.42, .02, .30)), (5.9, (.40, -.06, .12)), (6.5, (.40, -.20, .32)), (7.5, (.42, -.22, .38)), (7.95, (.36, .12, .46)), (8.15, (.38, .34, .78)), (8.6, (.24, .30, .42)), (9.1, (.20, .46, .66)), (9.9, (.18, .47, .68)), (10.2, (.19, .42, .55)), (10.8, (.17, .08, -.03)), (11.45, (.17, .05, -.03)), (11.9, (.40, .10, .42)), (12.4, (.44, .08, .52)), (13.4, (.34, .02, .26)), (14.4, (.42, .04, .40)), (15.4, (.32, .02, .24)), (16.6, (.38, .06, .44)), (17.2, (.34, .30, .42)), (17.7, (.22, .42, .38)), (END, (.18, .44, .36)))
    fh = Sp(r, (4.0, S1), (4.7, (-.225, -.24, .92)), (5.2, (-.22, .22, .40)), (5.9, (-.16, .18, .08)), (6.5, (-.15, .36, .28)), (7.5, (-.18, .40, .40)), (7.95, (-.20, .34, .40)), (8.15, (-.32, .36, .70)), (8.6, (-.24, .22, .30)), (9.9, (-.22, .20, .28)), (10.8, (-.17, .06, -.03)), (11.45, (-.17, .05, -.02)), (11.9, (-.42, .16, .44)), (12.4, (-.42, .06, .50)), (13.4, (-.40, .04, .44)), (15.4, (-.40, .0, .42)), (16.6, (-.36, .0, .42)), (17.4, (-.24, -.22, .34)), (END, (-.16, -.30, .30)))
    run = K(r, (6.0, 0.), (6.4, 1.), (7.7, 1.), (8.0, 0.), (12.2, 0.), (12.8, .8), (16.4, .8), (17.1, 0.)); nh, fh = V(arm(*nh)) + f * .10 * b_ * run + u * .05 * b_ * run, V(arm(*fh)) - f * .13 * b_ * run - u * .05 * b_ * run
    sob = .006 * math.sin(r * 21) * K(r, (10.5, 0.), (10.9, 1.), (11.4, 1.), (11.6, 0.)); return dict(hip=h + V((0, 0, sob)), lean=lean, nk=nk, yaw=yaw, F=dict(n=R[0], f=L[0]), T=dict(n=R[2], f=L[2]), nh=h + nh, fh=h + fh, down=dict(n=R[1], f=L[1]))
# ---------- the guard: on his left all the way, then behind him ----------
def guard_xy(r): return Sp(r, (6.4, (-3.1, 4.0)), (6.9, (-2.75, 3.98)), (7.5, (-1.65, 3.88)), (7.95, (-1.10, 3.82)), (8.1, (-1.04, 3.80)), (8.5, (-1.06, 3.82)), (11.2, (-1.06, 3.82)), (11.6, (-.80, 3.96)), (12.0, (-.36, 4.06)), (12.6, (-.02, 3.40)), (13, (-.10, 2.62)), (14, (-.18, .48)), (15, (-.16, -1.74)), (16, (-.14, -3.95)), (16.6, (-.14, -5.24)), (17.1, (-.14, -6.28)), (17.5, (-.20, -7.18)), (17.8, (-.27, -7.86)), (END, (-.28, -8.1)), (19, (-.28, -8.12)))
def guard_yaw(r): return Sp(r, (7.8, -4.), (8.4, -12.), (11.2, -12.), (11.8, -48.), (12.4, -88.), (16.9, -88.), (17.4, -52.), (17.8, -10.), (END, 0.), (19, 0.)) * D_
GW = Walk(guard_xy, guard_yaw, [(6.2, 'R'), (6.4, 'L')] + [(6.75 + .36 * i, 'RL'[i % 2]) for i in range(4)] + [(8.25, 'R'), (11.5, 'L'), (11.8, 'R'), (12.1, 'L'), (12.45, 'R')] + [(12.85 + i * .42, 'LR'[i % 2]) for i in range(9)] + [(16.62, 'R'), (16.98, 'L'), (17.26, 'R'), (17.6, 'L', (-.52, -8.03)), (17.84, 'R', (-.25, -8.17), 17.9), (18.5, 'R', (.38, -8.17))], sc=1.3, w=.10, st=.32, fore=.05)
def guard(r, H=None):
    """H = joints of him, so the hands really are on him"""
    x, y = guard_xy(r); yaw = guard_yaw(r); R, L = GW.foot('R', r), GW.foot('L', r); run = K(r, (6.4, 1.), (7.8, 1.), (8.05, 0.), (12.2, 0.), (12.8, 1.), (16.6, 1.), (17.2, 0.)); z = 1.07 + run * .03 * math.sin(2 * math.pi * (r + .2) / .42) - .10 * K(r, (15.0, 0.), (15.5, 1.), (16.9, 1.), (17.3, .6), (END, .8)); z = reach(z, (x, y), [R, L], 1.3)
    lean = Sp(r, (6.4, 18.), (7.6, 14.), (8.0, 16.), (8.3, 4.), (9, 3.), (11.2, 3.), (11.8, 9.), (12.4, 14.), (13, 19.), (15, 20.), (15.6, 31.), (16.9, 31.), (17.4, 14.), (END, 10.)); nk = Sp(r, (6.4, -12.), (8, -8.), (8.6, -6.), (9.0, -16.), (10.2, -16.), (10.6, 4.), (12.2, 2.), (13, -8.), (15, -8.), (15.6, -4.), (17, -4.), (END, -4.))
    h = V((x, y, z)); f, q = front(yaw), right(yaw); u = V((0, 0, 1)); w = 2 * math.pi * r / .84; sw = math.sin(w); o = lambda a, b, c: h + q * a + f * b + u * c
    nh, fh = o(.26, .22 * sw * run + .05, .12 + .1 * run), o(-.26, -.22 * sw * run + .05, .12 + .1 * run)
    if H:
        ch = V(H['neck']).lerp(V(H['hip']), .30); fw = front(hero_yaw(r)); chest = ch + fw * .15 - right(hero_yaw(r)) * .03; back_ = V(H['neck']) - fw * .15 + V((0, 0, -.07)); arm_ = V(H['fs']).lerp(V(H['fe']), .5) - fw * .07
        a = K(r, (7.4, 0.), (7.97, 1., 'i')); nh = nh.lerp(o(.12, .62, .42), a).lerp(chest, K(r, (7.8, 0.), (8.0, 1.))); fh = fh.lerp(o(-.3, .10, .1), a)
        pt = K(r, (8.5, 0.), (8.9, 1.), (9.6, 1.), (10.6, 0.)); fh = fh.lerp(h + V((.55, .46, .72)), pt)   # he points up at her: YOU KNOW HIM?
        g = K(r, (11.1, 0.), (11.45, 1.)); fh = fh.lerp(arm_, g); nh = nh.lerp(back_, K(r, (11.55, 0.), (12.0, 1.))); fh = fh.lerp(back_ - right(hero_yaw(r)) * .14 + V((0, 0, -.12)), K(r, (12.2, 0.), (12.8, 1.)))
    return dict(hip=h, lean=lean, nk=nk, yaw=yaw, F=dict(n=R[0], f=L[0]), T=dict(n=R[2], f=L[2]), nh=nh, fh=fh, down=dict(n=R[1], f=L[1]))
# ---------- on the stage (and therefore on the giant screen): places relative to the spot of the kiss ----------
def star_x(r): return Sp(r, (1.2, 2.5), (2.2, 1.75), (3.2, .62), (3.75, .31), (4.0, .245), (7.6, .245), (8.6, .40), (11.5, .40), (12.3, .27), (20, .27))
SW = Walk(lambda r: (star_x(r), 0), lambda r: math.pi, [(0, 'R'), (0, 'L')] + [(1.3 + .45 * i, 'RL'[i % 2]) for i in range(6)] + [(4.02, 'R'), (8.2, 'L'), (8.6, 'R'), (11.8, 'L'), (12.2, 'R')], sc=1.05, w=.07, fore=.05)
def girl_yaw(r): return Sp(r, (2.3, -52.), (3.4, -4.), (3.9, 0.), (7.7, 0.), (8.7, -62.), (11.3, -62.), (12.2, 0.), (20, 0.)) * D_
def girl_x(r): return Sp(r, (2.6, -.10), (3.6, -.19), (4.0, -.215), (7.7, -.215), (8.6, -.16), (11.4, -.16), (12.2, -.215), (20, -.215))
def stage_act(r):
    """dicts for Fig.pose: girl, star. z above the stage floor"""
    bo = math.sin(2 * math.pi * r); sing = K(r, (2.4, 1.), (3.4, 0.)); gx, gy_ = girl_x(r), girl_yaw(r); f, q = front(gy_), right(gy_); k = K(r, (3.4, 0.), (4.0, 1.), (7.6, 1.), (8.4, 0.), (11.5, 0.), (12.3, 1.)); no = K(r, (8.4, 0.), (9.0, 1.), (11.3, 1.), (11.9, 0.)); sw = 1.2 * math.sin(r * 1.1)
    gz = .83 + .018 * sing * bo + .012 * k; h = V((gx, 0, gz)); hd = h + V((f.x * .02, 0, .66)); mic_ = h + f * .30 + q * .02 + V((0, 0, .57 + .01 * bo)); wave = h - q * (.42 + .06 * bo) + f * .12 + V((0, 0, .86 + .05 * math.cos(2 * math.pi * r)))
    kn, kf = h + V((.50, -.16, .54)), h + V((.51, .16, .62)); fl = K(r, (9.55, 0.), (9.9, .25), (10.04, 1.), (10.9, 1.), (11.4, 0.)); nn = h + f * (.26 + .06 * fl) + q * (.02 + .44 * fl) + V((0, 0, .46 + .02 * math.sin(r * 14) * fl)); nf = h - q * .20 + f * .10 + V((0, 0, .14)); nh = mix(mix(tuple(mic_), tuple(kn), k), tuple(nn), no); fh = mix(mix(tuple(wave), tuple(kf), k), tuple(nf), no)
    nh = mix(nh, tuple(h + f * .24 + q * .10 + V((0, 0, .20))), math.sin(math.pi * K(r, (2.5, 0.), (3.9, 1.))) * .6); shk = 26 * math.sin((r - 9.7) * 2 * math.pi * 1.25) * K(r, (9.6, 0.), (9.8, 1.), (10.6, 1.), (11.0, 0.))
    g = dict(p=dict(lean=-5 * sing + 6 * k + sw * .4 + 2 * no, nk=-5 * sing - 14 * k + 12 * no, **legs3(h, dict(n=(gx + q.x * .06 + f.x * .05, q.y * .06 + f.y * .05, 0), f=(gx - q.x * .06 - f.x * .05, -q.y * .06 - f.y * .05, 0)), gy_,   .97)), root=(gx, 0), yaw=gy_, rz=gz, nh=nh, fh=fh, look=gy_ + shk * D_, wind=.06 * bo * sing + .10 * abs(shk) / 26)
    sx = star_x(r); a, b_ = SW.foot('L', r), SW.foot('R', r); wk = K(r, (1.4, 1.), (3.2, 1.), (3.9, 0.)); z = reach(.90 + .01 * bo, (sx, 0), [a, b_], 1.05); hs = V((sx, 0, z)); s1 = math.sin(2 * math.pi * r / .9); op = wk; na, fa = V((-.10 + .16 * s1, -.2, .10)), V((-.10 - .16 * s1, .2, .10)); aw = K(r, (3.1, 0.), (3.9, 1.)); kn2, kf2 = V((-.465, -.17, .25)), V((-.385, .13, .75)); r2 = K(r, (7.7, 0.), (8.5, 1.), (11.6, 1.), (12.2, 0.)); kn2 = mix(tuple(kn2), (-.30, -.26, .16), r2); kf2 = mix(tuple(kf2), (-.50, .10, .46), r2)
    s = dict(p=dict(lean=2 + 3 * wk + 6 * k + sw * .5, nk=-2 + 17 * k, **legs3(hs, dict(n=a[0], f=b_[0]), math.pi, 1.05, dict(n=a[2], f=b_[2]))), root=(sx, 0), yaw=math.pi, rz=z, nh=mix(tuple(hs + na), tuple(hs + V(kn2)), aw), fh=mix(tuple(hs + fa), tuple(hs + V(kf2)), aw)); return g, s
# ---------- camera ----------
def cam(r):
    """hall coordinates: place, target, lens. One path, it never stops and never jumps"""
    L = Sp(r, (-1, (-.08, -3.62, 1.72)), (0, (-.06, -3.85, 1.76)), (2.4, (.0, -4.72, 1.92)), (4, (.0, -4.8, 1.74)), (5.6, (.0, -4.45, 1.52)), (6.8, (.02, -4.05, 1.72)), (8, (.02, -3.35, 2.18)), (10, (.0, -2.95, 2.30)), (11.5, (-.02, -2.80, 2.22)), (12.2, (.06, -2.85, 1.98)), (13, (.02, -3.85, 1.64)), (14, (0., -5.9, 1.46)), (15, (.03, -8.35, 1.50)), (16, (.42, -11.5, 2.06)), (17, (1.45, -14.9, 2.88)), (END, (2.4, -16.8, 3.3)), (END + 1.776, (2.65, -15.5, 2.75)))
    T = Sp(r, (-1, (-.16, 0., 2.10)), (0, (-.15, 0., 2.16)), (2.4, (-.02, 0., 2.64)), (4, (.0, 0., 2.74)), (5.6, (-.03, 0., 2.16)), (6.8, (-.05, 1.3, 1.95)), (8, (-.06, 3.9, 1.62)), (10, (-.03, 4.6, 1.60)), (11.5, (-.10, 3.9, 1.42)), (12.2, (-.02, 3.0, 1.24)), (13, (0., 1.5, 1.12)), (14, (0., -.6, 1.08)), (15, (0., -2.9, 1.02)), (16, (.02, -5.0, .98)), (17, (.28, -7.4, .72)), (END, (.78, -8.4, .42)), (END + 1.776, (.98, -8.4, .66)))
    f = Sp(r, (-1, 49.), (0, 50.), (2.4, 54.), (4, 54.), (5.6, 48.), (6.8, 44.), (8, 37.), (10, 36.), (11.5, 36.5), (12.2, 40.), (13, 47.), (14, 51.), (15, 53.), (16, 53.), (17, 51.), (END, 50.), (END + 1.776, 45.))
    for q, k in ((0, .012), (1, .014), (2, .016), (3, .018), (4, .05), (8, .05), (10, .03), (12, .03), (13, .012), (14, .012), (15, .012), (16, .02)): f *= 1 - k * math.exp(-(r - q) * 6) * (r >= q)
    return L, T, f
