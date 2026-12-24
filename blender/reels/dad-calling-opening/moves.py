"""DAD CALLING opening: who is where, on which beat. No meshes here, only movement, so the sign bake, the screen feed, the crowd and the scene all read the same choreography.
r = beats since the first frame (r = 0 is song time 18.88 s, r - 32 is the beat count of dad's scene, its first frame is r = 18.024). Hall coordinates: floor 0, stage towards +y.
Round 2 (2026-12-24, the person: "feels like he's in a cinema"): no picture of them on a screen any more. He stands in the front row, she is five steps in front of him, and we also see it from HER side.
0-4 he jumps with the sign, she sings, the star walks in | 4 kiss, confetti, he stands still | 6 he runs | 7.4 through the barrier gate | 8 the guard's hand on his chest, the sign flies
10 "NO." | 11.5 the guard turns him round | 12.5 the boot on GIRL | 12-16 down the aisle | 17 the shove, he flies at the lens | 18.024 = cut to dad's scene, he comes flying out of the door"""
import math
from reelkit import *
from timing import *
OY = 8.4; D_ = math.pi / 180
def ip(r, f, w=.02): return (V(f(r + w)) - V(f(r - w))) / (2 * w)
def right(yaw): return V((math.sin(yaw), -math.cos(yaw), 0))
def front(yaw): return V((math.cos(yaw), math.sin(yaw), 0))
class Walk:
    """feet that never slide: every foot is nailed to the floor from strike to lift, the hip travels over it. path(r) -> (x, y), yaw(r). strikes = [(beat, 'R' or 'L'[, (x, y) fixed place[, beat it lifts]])]"""
    def __init__(s, path, yaw, strikes, st=.32, w=.085, sc=1.0, fore=.0, kick=1.0):
        s.P = {'R': [], 'L': []}; s.st, s.sc, s.kick = st, sc, kick
        for q in sorted(strikes, key=lambda e: e[0]):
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
def hero_xy(r): return Sp(r, (5.8, (X0, 1.3)), (6.4, (X0 + .02, 1.50)), (7, (-.2, 2.18)), (7.5, (-.16, 2.86)), (7.9, (-.24, 3.52)), (8.04, (-.28, 3.68)), (8.35, (-.32, 3.56)), (9.2, (-.30, 3.66)), (10.1, (-.30, 3.66)), (10.6, (-.30, 3.62)), (11.45, (-.30, 3.62)), (12.0, (-.13, 3.40)), (12.6, (.02, 2.52)), (13, (.03, 1.72)), (14, (0., -.40)), (15, (0., -2.62)), (16, (0., -4.50)), (16.6, (.0, -5.40)), (17.0, (.0, -5.92)), (17.3, (.03, -6.62)), (END, (.11, -8.62)), (19, (.3, -11.)))
def hero_yaw(r): return Sp(r, (5.6, 62.), (6.5, 82.), (7.6, 84.), (8.0, 70.), (8.6, 60.), (11.4, 60.), (11.75, 15.), (12.1, -55.), (12.5, -88.), (19, -88.)) * D_
HW = Walk(hero_xy, hero_yaw, [(0, 'R'), (0, 'L'), (6.1, 'L'), (6.5, 'R'), (7, 'L'), (7.5, 'R'), (8, 'L'), (8.4, 'R'), (11.7, 'R'), (12, 'L')] + [(12.5 + i * .5, 'RL'[i % 2]) for i in range(10)], fore=.05)
FLY = 17.02   # the shove: both feet leave the floor
def hero(r):
    """returns dict(hip xyz, lean, nk, yaw, feet n f, hands n f, handfree) in the hall. near = his right all the way, he never crosses the angle where the figure swaps sides"""
    x, y = hero_xy(r); yaw = hero_yaw(r); R, L = HW.foot('R', r), HW.foot('L', r); z = .845; air = 0.; kiss = K(r, (3.98, 0.), (4.5, 1.))
    if r < 4: jz, fz, air = jump(r + 1 if r < 0 else r, (.20, .145, .235, .17)[int(max(0, r)) % 4]); z += jz + .022 * (r % 1 > .2); R, L = [(p + V((0, 0, fz)) - front(yaw) * .10 * air * (1, .7)[i], d and not air, -26 * air, 0, p) for i, (p, d, _, _, _) in enumerate((R, L))]
    else:
        z += -.07 * math.exp(-(r - 4) * 5) * math.sin(min(math.pi, (r - 4) * 6)) - .035 * K(r, (5.2, 0.), (5.95, 1.), (6.3, .3), (6.6, 0.)) - .05 * K(r, (9.98, 0.), (10.5, 1.), (11.4, 1.), (11.9, .2), (12.3, .4), (16.5, .4), (17.2, 0.)); run = K(r, (6., 0.), (6.4, 1.), (7.8, 1.), (8.1, 0.), (12, 0.), (12.6, 1.), (16.8, 1.), (17.3, 0.)); z -= run * .028 * math.cos(4 * math.pi * (r - .06))
        z = reach(z, (x, y), [R, L])
    fly = max(0., (r - FLY) * BEAT)
    if fly: z += 1.98 * fly - 3.1 * fly * fly
    lean = Sp(r, (3.9, -5.), (4.15, 4.), (4.7, -1.), (5.4, 1.), (5.95, 13.), (6.5, 24.), (7.5, 22.), (7.95, 12.), (8.1, -16.), (8.45, 2.), (9.2, 10.), (9.9, 9.), (10.35, 4.), (11.3, 5.), (11.7, -6.), (12.2, 14.), (12.8, 24.), (14, 17.), (15, 21.), (16, 17.), (16.8, 14.), (17.02, 6.), (17.12, -14.), (17.4, 16.), (END, 58.), (19, 80.))
    if r < 3.9: lean = -5 + 4 * math.sin(2 * math.pi * r) * min(1, r * 3)
    nk = Sp(r, (3.9, -14.), (4.2, 2.), (4.6, -13.), (5.4, -11.), (5.9, -18.), (6.5, -30.), (7.6, -30.), (8.0, -14.), (8.12, 20.), (8.6, -16.), (9.9, -20.), (10.25, -4.), (10.7, 30.), (11.4, 38.), (11.8, 22.), (12.2, 8.), (13, 6.), (14.4, -8.), (16, -10.), (16.9, -14.), (17.06, 34.), (17.35, 10.), (END, -34.), (19, -40.))
    if r < 3.9: nk = -13 + 6 * math.sin(2 * math.pi * r - .9)
    h = V((x, y, z)); f, q = front(yaw), right(yaw); u = V((0, 0, 1)); arm = lambda a, b, c: q * a + f * b + u * c   # to his right, forward, up
    b_ = math.cos(2 * math.pi * r); up_ = (.98 + .075 * air - .05 * (r % 1 < .2) * math.sin(math.pi * (r % 1) / .2)) if r < 4 else .98
    tw = (.075 * math.sin(math.pi * r + .4) + .03 * math.sin(2.3 * r + 1)) * min(1, max(0, (4 - r) * 1.5)); S0 = (.387, .037, up_ + tw); S1 = (-.225, -.256, up_ - tw)   # both hands on one line that faces the lens
    nh = Sp(r, (4.0, S0), (4.7, (.387, .03, .93)), (5.35, (.42, .02, .30)), (5.9, (.40, -.06, .12)), (6.5, (.40, -.20, .32)), (7.5, (.42, -.22, .38)), (7.95, (.36, .12, .46)), (8.15, (.38, .34, .78)), (8.6, (.24, .30, .42)), (9.1, (.20, .46, .66)), (9.9, (.18, .47, .68)), (10.2, (.19, .42, .55)), (10.8, (.17, .08, -.03)), (11.45, (.17, .05, -.03)), (11.9, (.40, .10, .42)), (12.4, (.44, .08, .52)), (13.4, (.34, .02, .26)), (14.4, (.42, .04, .40)), (15.4, (.32, .02, .24)), (16.6, (.38, .06, .44)), (17.05, (.42, -.10, .40)), (17.3, (.60, .02, .72)), (END, (.46, .52, .62)))
    fh = Sp(r, (4.0, S1), (4.7, (-.225, -.24, .92)), (5.2, (-.22, .22, .40)), (5.9, (-.16, .18, .08)), (6.5, (-.15, .36, .28)), (7.5, (-.18, .40, .40)), (7.95, (-.20, .34, .40)), (8.15, (-.32, .36, .70)), (8.6, (-.24, .22, .30)), (9.9, (-.22, .20, .28)), (10.8, (-.17, .06, -.03)), (11.45, (-.17, .05, -.02)), (11.9, (-.42, .16, .44)), (12.4, (-.42, .06, .50)), (13.4, (-.40, .04, .44)), (15.4, (-.40, .0, .42)), (16.6, (-.36, .0, .42)), (17.05, (-.42, -.12, .42)), (17.35, (-.62, .06, .60)), (END, (-.50, .46, .44)))
    run = K(r, (6.0, 0.), (6.4, 1.), (7.7, 1.), (8.0, 0.), (12.2, 0.), (12.8, .8), (16.4, .8), (17.1, 0.)); nh, fh = V(arm(*nh)) + f * .10 * b_ * run + u * .05 * b_ * run, V(arm(*fh)) - f * .13 * b_ * run - u * .05 * b_ * run
    if fly:   # both legs trail behind him and scissor
        q_ = min(1., fly / .16); q_ = q_ * q_ * (3 - 2 * q_); w_ = math.sin((r - FLY) * 5.2); u_ = V((0, 0, 1)); R, L = [(V(p).lerp(h - f * (.30 + .16 * k * w_) + q * .09 * k - u_ * (.60 - .10 * k * w_), q_), False, -38 * q_, 0, p) for (p, _, _, _, _), k in ((R, 1), (L, -1))]
    sob = .006 * math.sin(r * 21) * K(r, (10.5, 0.), (10.9, 1.), (11.4, 1.), (11.6, 0.)); return dict(hip=h + V((0, 0, sob)), lean=lean, nk=nk, yaw=yaw, F=dict(n=R[0], f=L[0]), T=dict(n=R[2], f=L[2]), nh=h + nh, fh=h + fh, down=dict(n=R[1], f=L[1]))
# ---------- the guard: on his left all the way, then behind him ----------
def guard_xy(r): return Sp(r, (6.4, (-3.1, 4.0)), (6.9, (-2.75, 3.98)), (7.5, (-1.65, 3.88)), (7.95, (-1.10, 3.82)), (8.1, (-1.04, 3.80)), (8.5, (-1.06, 3.82)), (11.2, (-1.06, 3.82)), (11.6, (-.80, 3.96)), (12.0, (-.36, 4.06)), (12.6, (-.02, 3.40)), (13, (-.10, 2.62)), (14, (-.18, .48)), (15, (-.16, -1.74)), (16, (-.12, -3.62)), (16.6, (-.08, -4.50)), (17.0, (-.05, -5.02)), (17.3, (-.04, -5.22)), (END, (-.04, -5.28)), (19, (-.04, -5.3)))
def guard_yaw(r): return Sp(r, (7.8, -4.), (8.4, -12.), (11.2, -12.), (11.8, -48.), (12.4, -88.), (19, -88.)) * D_
GW = Walk(guard_xy, guard_yaw, [(6.0, 'R'), (6.5, 'L'), (7, 'R'), (7.5, 'L'), (8, 'R'), (8.35, 'L'), (11.5, 'L')] + [(12 + i * .5, 'RL'[i % 2]) for i in range(11)], sc=1.3, w=.10, st=.32, fore=.05)
def guard(r, H=None):
    """H = joints of him, so the hands really are on him"""
    x, y = guard_xy(r); yaw = guard_yaw(r); R, L = GW.foot('R', r), GW.foot('L', r); run = K(r, (6.4, 1.), (7.8, 1.), (8.05, 0.), (12.2, 0.), (12.8, 1.), (16.6, 1.), (17.2, 0.)); z = 1.07 - run * .03 * math.cos(4 * math.pi * (r - .06)) - .06 * K(r, (15.6, 0.), (16.2, 1.)); z = reach(z, (x, y), [R, L], 1.3)
    lean = Sp(r, (6.4, 18.), (7.6, 14.), (8.0, 16.), (8.3, 4.), (9, 3.), (11.2, 3.), (11.8, 9.), (12.4, 14.), (13, 19.), (15, 20.), (15.6, 24.), (16.6, 8.), (16.85, 4.), (17.06, 36.), (17.4, 26.), (END, 18.)); nk = Sp(r, (6.4, -12.), (8, -8.), (8.6, -6.), (9.0, -16.), (10.2, -16.), (10.6, 4.), (12.2, 2.), (13, -8.), (15, -8.), (15.6, -4.), (17, -4.), (END, -4.))
    h = V((x, y, z)); f, q = front(yaw), right(yaw); u = V((0, 0, 1)); sw = -math.cos(2 * math.pi * r); o = lambda a, b, c: h + q * a + f * b + u * c
    nh, fh = o(.26, .22 * sw * run + .05, .12 + .1 * run), o(-.26, -.22 * sw * run + .05, .12 + .1 * run)
    if H:
        ch = V(H['neck']).lerp(V(H['hip']), .30); fw = front(hero_yaw(r)); chest = ch + fw * .15 - right(hero_yaw(r)) * .03; back_ = V(H['neck']) - fw * .15 + V((0, 0, -.07)); arm_ = V(H['fs']).lerp(V(H['fe']), .5) - fw * .07
        a = K(r, (7.4, 0.), (7.97, 1., 'i')); nh = nh.lerp(o(.12, .62, .42), a).lerp(chest, K(r, (7.8, 0.), (8.0, 1.))); fh = fh.lerp(o(-.3, .10, .1), a)
        pt = K(r, (8.5, 0.), (8.9, 1.), (9.6, 1.), (10.6, 0.)); fh = fh.lerp(h + V((.55, .46, .72)), pt)   # he points up at her: YOU KNOW HIM?
        g = K(r, (11.1, 0.), (11.45, 1.)); fh = fh.lerp(arm_, g); nh = nh.lerp(back_, K(r, (11.55, 0.), (12.0, 1.))); fh = fh.lerp(back_ - right(hero_yaw(r)) * .14 + V((0, 0, -.12)), K(r, (12.2, 0.), (12.8, 1.)))
        w = K(r, (16.45, 0.), (16.8, 1.)); go = K(r, (16.88, 0.), (17.04, 1., 'i')); of = K(r, (17.04, 0.), (17.16, 1.)); nh, fh = [p.lerp(o(s * .22, .20, .40), w * .55 * (1 - go)).lerp(o(s * .17, .72 - .22 * K(r, (17.3, 0.), (17.9, 1.)), .40), of) for p, s in ((nh, 1), (fh, -1))]   # he draws back and throws him with both hands
    return dict(hip=h, lean=lean, nk=nk, yaw=yaw, F=dict(n=R[0], f=L[0]), T=dict(n=R[2], f=L[2]), nh=nh, fh=fh, down=dict(n=R[1], f=L[1]))
# ---------- on the stage (and therefore on the giant screen): places relative to the spot of the kiss ----------
def star_x(r): return Sp(r, (1.2, 2.5), (2.2, 1.75), (3.2, .62), (3.75, .31), (4.0, .245), (7.6, .245), (8.6, .40), (11.5, .40), (12.3, .27), (20, .27))
SW = Walk(lambda r: (star_x(r), 0), lambda r: math.pi, [(0, 'R'), (0, 'L')] + [(1.3 + .45 * i, 'RL'[i % 2]) for i in range(6)] + [(4.02, 'R'), (8.2, 'L'), (8.6, 'R'), (11.8, 'L'), (12.2, 'R')], sc=1.05, w=.07, fore=.05)
def girl_yaw(r): return Sp(r, (2.3, -52.), (3.4, -4.), (3.9, 0.), (7.7, 0.), (8.7, -62.), (11.3, -62.), (12.2, 0.), (20, 0.)) * D_
def girl_x(r): return Sp(r, (2.6, -.10), (3.6, -.19), (4.0, -.215), (7.7, -.215), (8.6, -.16), (11.4, -.16), (12.2, -.215), (20, -.215))
def stage_act(r):
    """dicts for Fig.pose: girl, star. z above the stage floor"""
    bo = math.sin(2 * math.pi * r); sing = K(r, (2.4, 1.), (3.4, 0.)); gx, gy_ = girl_x(r), girl_yaw(r); f, q = front(gy_), right(gy_); k = K(r, (3.4, 0.), (4.0, 1.), (7.6, 1.), (8.4, 0.), (11.5, 0.), (12.3, 1.)); no = K(r, (8.4, 0.), (9.0, 1.), (11.3, 1.), (11.9, 0.)); sw = 1.2 * math.sin(r * 1.1)
    gz = .83 + .018 * sing * bo + .012 * k; sg = K(r, (2.9, 1.), (3.5, 0.)); gz -= .035 * sg * abs(math.sin(math.pi * (r + .08))) ** 1.5; h = V((gx, 0, gz)) + q * .055 * math.sin(math.pi * r + .35) * sg; hd = h + V((f.x * .02, 0, .66)); mic_ = h + f * .30 + q * .02 + V((0, 0, .57 + .01 * bo)); wave = h - q * (.40 + .09 * math.sin(math.pi * r + .9)) + f * (.10 + .22 * max(0, math.sin(math.pi * r * .5 + .4))) + V((0, 0, .80 + .13 * math.sin(math.pi * r + 1.1) + .05 * bo))
    kn, kf = h + V((.50, -.16, .54)), h + V((.51, .16, .62)); fl = K(r, (9.55, 0.), (9.9, .25), (10.04, 1.), (10.9, 1.), (11.4, 0.)); nn = h + f * (.26 + .06 * fl) + q * (.02 + .44 * fl) + V((0, 0, .46 + .02 * math.sin(r * 14) * fl)); nf = h - q * .20 + f * .10 + V((0, 0, .14)); nh = mix(mix(tuple(mic_), tuple(kn), k), tuple(nn), no); fh = mix(mix(tuple(wave), tuple(kf), k), tuple(nf), no)
    nh = mix(nh, tuple(h + f * .24 + q * .10 + V((0, 0, .20))), math.sin(math.pi * K(r, (2.5, 0.), (3.9, 1.))) * .6); shk = 26 * math.sin((r - 9.7) * 2 * math.pi * 1.25) * K(r, (9.6, 0.), (9.8, 1.), (10.6, 1.), (11.0, 0.))
    g = dict(p=dict(lean=-5 * sing + sg * (4.5 * math.sin(math.pi * r + .2) - 2 * math.sin(2 * math.pi * r)) + 6 * k + sw * .4 + 2 * no, nk=-5 * sing + sg * (7 * math.sin(2 * math.pi * r - .7) - 4 * math.sin(math.pi * r)) - 14 * k + 12 * no, **legs3(h, dict(n=(gx + q.x * .06 + f.x * .05, q.y * .06 + f.y * .05, 0), f=(gx - q.x * .06 - f.x * .05, -q.y * .06 - f.y * .05, 0)), gy_,   .97)), root=(h.x, h.y), yaw=gy_, rz=gz, nh=nh, fh=fh, look=gy_ + shk * D_, wind=.06 * bo * sing + sg * .16 * math.sin(math.pi * r - .9) + .10 * abs(shk) / 26)
    sx = star_x(r); a, b_ = SW.foot('L', r), SW.foot('R', r); wk = K(r, (1.4, 1.), (3.2, 1.), (3.9, 0.)); z = reach(.90 + .01 * bo, (sx, 0), [a, b_], 1.05); hs = V((sx, 0, z)); s1 = math.sin(2 * math.pi * r / .9); op = wk; na, fa = V((-.10 + .16 * s1, -.2, .10)), V((-.10 - .16 * s1, .2, .10)); aw = K(r, (3.1, 0.), (3.9, 1.)); kn2, kf2 = V((-.465, -.17, .25)), V((-.385, .13, .75)); r2 = K(r, (7.7, 0.), (8.5, 1.), (11.6, 1.), (12.2, 0.)); kn2 = mix(tuple(kn2), (-.30, -.26, .16), r2); kf2 = mix(tuple(kf2), (-.50, .10, .46), r2)
    s = dict(p=dict(lean=2 + 3 * wk + 6 * k + sw * .5, nk=-2 + 17 * k, **legs3(hs, dict(n=a[0], f=b_[0]), math.pi, 1.05, dict(n=a[2], f=b_[2]))), root=(sx, 0), yaw=math.pi, rz=z, nh=mix(tuple(hs + na), tuple(hs + V(kn2)), aw), fh=mix(tuple(hs + fa), tuple(hs + V(kf2)), aw)); return g, s
# ---------- camera: cuts on the beat ----------
GX, GY = .95, 5.75   # where they kiss, on the stage
def ez(r, a, b): w = max(0., min(1., (r - a) / (b - a))); return 1 - (1 - w) ** 4
SHOTS = [(0, 'him'), (2, 'her'), (3, 'both'), (4, 'kiss'), (5, 'sees'), (6, 'run'), (8, 'stop'), (10, 'no'), (10.6, 'face'), (11, 'turn'), (12.36, 'boot'), (13, 'aisle'), (14.5, 'drag'), (16, 'throw')]
def shot(r): return [n for a, n in SHOTS if r >= a - .01][-1] if r > 0 else 'him'
def cam(r, n=None):
    """hall coordinates: place, target, lens. Every shot starts already moving and never stops"""
    n = n or shot(r); hx, hy = hero_xy(r); G_ = V((GX, GY, 0)); s_ = Sp
    if n == 'him': L = s_(r, (0, (-.02, -7.0, 2.10)), (2, (.10, -6.2, 2.16))); T = (.13, 1.3, 1.98); f = 29. - 2.4 * ez(r, 1, 1.3) - .5 * r
    elif n == 'her': L = s_(r, (2, (.30, 2.9, 1.86)), (3, (.62, 3.2, 1.80))); T = s_(r, (2, (.98, 5.75, 2.52)), (3, (1.12, 5.75, 2.50))); f = 34 - 2. * (r - 2)
    elif n == 'both': L = s_(r, (3, (.62, 8.75, 2.52)), (4, (.52, 8.62, 2.46))); T = s_(r, (3, (.62, 4.4, 2.26)), (4, (.50, 4.4, 2.28))); f = 55 - 4 * (r - 3)
    elif n == 'kiss': L = s_(r, (4, (.80, 2.7, 2.10)), (5, (1.04, 3.05, 2.18))); T = (.97, 5.75, 2.60); f = 32 - 7 * ez(r, 4, 4.35) - 1.2 * (r - 4)
    elif n == 'sees':
        k = ez(r, 5.47, 5.8); L = (.50, 8.6, 2.46); T = mix((.52, 4.4, 2.26), (hx + .02, hy, 1.56), k); f = mix(44, 12.5, k) - 1.0 * (r - 5)
    elif n == 'run': L = (hx * .5 + .10, hy - s_(r, (6, 2.5), (7, 2.9), (8, 2.2)), s_(r, (6, 1.55), (8, 1.35))); T = s_(r, (6, (.18, 4.6, 1.85)), (8, (.10, 5.0, 1.75))); f = s_(r, (6, 50.), (7.5, 54.), (8, 46.))
    elif n == 'stop': L = s_(r, (8, (.30, 6.0, 2.62)), (10, (.16, 5.75, 2.50))); T = s_(r, (8, (-.60, 3.65, 1.50)), (9, (-.58, 3.65, 1.46)), (10, (-.55, 3.65, 1.52))); f = 58 - 7 * ez(r, 8, 8.4) - .8 * (r - 8)
    elif n == 'no': L = s_(r, (10, (.18, 3.55, 1.92)), (10.6, (.26, 3.70, 1.95))); T = (.95, 5.7, 2.90); f = 41 - 8 * ez(r, 10, 10.15) - 3 * (r - 10)
    elif n == 'face': q = (r - 10.6) / .4; L = (hx + .36 - .10 * q, hy + 1.18 - .16 * q, 1.30 + .03 * q); T = (hx + .02, hy + .04, 1.475 + .02 * q); f = 48 - 10 * q
    elif n == 'turn': L = s_(r, (11.0, (.05, -1.6, 1.95)), (12.36, (.10, -1.9, 1.75))); T = s_(r, (11.0, (.0, 3.9, 1.52)), (12.36, (.02, 3.4, 1.30))); f = 38.
    elif n == 'boot': L = s_(r, (12.36, (.62, 4.42, .50)), (13, (.50, 4.26, .42))); T = (.05, 3.0, .10); f = 40 - 5 * ez(r, 12.5, 12.8)
    elif n == 'aisle': L = s_(r, (13, (.02, -2.4, 1.55)), (14.5, (.06, -5.0, 1.45))); T = (hx, hy, 1.18); f = 46.
    elif n == 'drag': L = (hx + s_(r, (14.5, .55), (15.1, .30), (16, .22)), hy - 1.75, .62); T = (hx - .02, hy + .2, 1.22); f = s_(r, (14.5, 58.), (16, 52.))
    else: L = s_(r, (16, (.05, -9.4, .92)), (17, (.0, -9.2, .98)), (END, (-.02, -9.35, 1.10))); T = s_(r, (16, (.0, -4.6, 1.20)), (17, (0, -5.6, 1.22)), (END, (.06, -8.0, 1.32))); f = 44 - 5 * ez(r, 16, 16.3) + 12 * ez(r, 17, 17.5)
    return tuple(L), tuple(T), f
