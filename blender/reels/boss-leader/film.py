"""BOSS vs LEADER in motion. Seconds = the reel, 0 = 90.1 s of the song, the drop is 13.0.
python3 film.py --times 1.0,2.5 --rs 1 --spp 4 --out DIR [--size 540x960]      -> DIR/f00030.png ... (without words, words.py lays them on)
Every shot is a builder: it makes its own place and gives upd(t) -> dict(cam, roll, shake, flash, rain, after=[fn(path)])"""
from filmkit import *
from filmkit import R_
# ------------------------------------------------------------------ 0 - 4 the boss sends them
def hall1(c, cam):
    N = s_hall(c, cam, raw=True); he = Hero(N, False); GO = B(-20); W_ = WALK(); men = N.men; TH, DZ = N.TH, N.DZ; T0 = 2.62; rest = V((.64, TH[1] - .10, DZ + .98)); mouth = V((-.10, TH[1] - .16, N.tgt.z + .28)); SPOT = (-.30, -.95); YA, YB = 1.64, 1.64 + PI - .05
    def upd(t):
        dr = K(t, (.0, 1), (.55, 1), (1.25, 0)); pt = K(t, (GO - .42, 0), (GO - .02, 1, 'i'), (GO + .10, 1.06, 'o'), (GO + .30, 1)); h_ = rest.lerp(N.tgt, pt) + V((0, 0, .22 * math.sin(PI * min(1, pt)))); N.boss(nh=N.cup.lerp(mouth, dr), fh=h_, nod=-9 * dr + 5 * hitk(t, [(GO, 1)], 1., 7, 2), point=min(1, pt), tip=.9 * dr)
        y = K(t, (T0, YA), (T0 + .72, YB)); st = K(t, (T0, 0), (T0 + .1, 1), (T0 + .62, 1), (T0 + .8, 0)); s_ = math.sin((t - T0) * 9.2); p = add(STAND, nth=16 * max(0, s_) * st, nkn=34 * max(0, s_) * st, fth=16 * max(0, -s_) * st, fkn=34 * max(0, -s_) * st); p['nk'] -= 5 * K(t, (GO, 0), (GO + .15, 1), (GO + .4, 0)); g = V((math.cos(y), math.sin(y), 0)); rt = V((g.y, -g.x, 0)); X = V((*SPOT, 0))
        J = lr(he.ld.f.pose(p, SPOT, y, breath=.6), y); k = K(t, (T0 + .55, 0), (T0 + .85, 1)); wy = YB - .08
        if k > 0: Jw = W_.at((t - T0 - .55) * 1.25, SPOT, wy); J = {q: J[q] * (1 - k) + Jw[q] * k for q in J}
        h = V(J['hip'].tolist()); sw = mix(0, 1, k); he.put(t, y, J=J, rh=h + rt * .44 + g * .05 + V((0, 0, .10)), lh=h - rt * .42 + g * .04 + V((0, 0, .08)), sword=tuple(rt * .16 + g * .10 - V((0, 0, 1))), wind=tuple(-g * (.10 + .35 * k) + rt * .5 * math.sin(PI * K(t, (T0, 0), (T0 + .9, 1)))), L=1.40)
        for i, ((x, yy, dy), m) in enumerate(zip(((1.02, -.62, .10), (-1.45, -.42, -.12), (1.30, -.33, .16), (-2.15, -.2, -.1)), men)):
            b = K(t, (GO, 0), (GO + .25, 1), (GO + .9, .4)); m.put(P(lean=9 + 9 * b, nk=5 + 24 * b, nth=84, nkn=86, fth=-4, fkn=94), (x, yy), UP + dy, (.06, -.22, 0), t, nh=(x + .10, yy + .34, .62), fh=(x + .30, yy + .22, .84), spear=(.03 + .01 * math.sin(t * 2 + i), .04, 1))
        q = K(t, (0, 0), (2.9, 1)); z = K(t, (GO - .05, 0), (GO + .08, 1, 'o'), (GO + .9, 0)); A, Z_ = V((-.62, -.55, 2.15)), V((-1.32, -3.25, 1.05)); loc = A.lerp(Z_, q); tg = V((.02, 3.4, 2.72)).lerp(V((.30, 3.2, 2.50)), q); return dict(cam=(tuple(loc), tuple(tg), mix(37, 50, q) - 1.6 * z), shake=hitk(t, [(GO, .35)]))
    return upd, N
# ------------------------------------------------------------------ 4 - 8 he walks through them, to the front
SP = ((-1.02, 3.55), (1.06, 3.05), (-1.10, 1.95), (1.14, 1.35), (-1.16, .35), (1.24, -.2)); Y0 = 4.5; TW = 4.0; TC = [B(q) - TW for q in range(-17, -11)]      # his feet land on the beat
def crowd_(N, t, hy, hx=0., wk=1.):
    for i, ((x, y), m) in enumerate(zip(SP, N.men)):
        x *= wk; sd = -1 if x < 0 else 1; pas = ss((y + .9 - hy) / .9 + .5); look_ = math.atan2(hy - y, hx - x); yw = DN + sd * -.30; d = (look_ - yw + PI) % (2 * PI) - PI; d = max(-1.25, min(1.25, d)); m.put(P(lean=14 - 11 * pas, nk=16 - 18 * pas, nth=10, nkn=14 - 8 * pas, fth=-12, fkn=8), (x + sd * .10 * pas, y), yw, (.25, .25, .06), t, nh=(x - .10 - .05 * sd + sd * .10 * pas, y - .34, .98 + .10 * pas), fh=(x + .32 + sd * .10 * pas, y - .12, 1.02 + .05 * pas), spear=(.03 * sd, -.05, 1), shield=(-.20, -1, .10), head=d * .85)
def backs(c, cam):
    """behind him: the torn cape, his own men left and right turn their heads to him, far ahead the black army waits"""
    N = s_mud(c, cam, foe=True, hump=.0, raw=True, host_y=17.); he = Hero(N, False); W_ = WALK(); v = W_.speed; YS = -2.2; SB = ((-.86, -1.5), (.90, -1.1), (-.92, -.1), (.95, .35), (-.98, 1.35), (1.0, 1.9))
    def upd(t):
        s = t - TW; J, wt = heavy(W_.at(s + .108, (.0, YS), UP), UP, (.0, 0), wide=.085, lean=7., roll=1.4, drop=.03, head=6.); h = V(J['hip'].tolist()); he.put(t, UP, J=J, rh=h + V((.38, .02 + .10 * wt, .0)), lh=h + V((-.34, -.02 + .16 * wt, -.03)), sword=(.34, .30, -1.), wind=(-.34, -.50, .16), L=1.5)
        for i_, ((x, y), m) in enumerate(zip(SB, N.men)):
            sd = -1 if x < 0 else 1; pas = ss((h.y - y + .7) / .9 + .2); yw = UP + sd * .12; look_ = math.atan2(h.y + .2 - y, h.x - x); d = (look_ - yw + PI) % (2 * PI) - PI; d = max(-1.3, min(1.3, d)); m.put(P(lean=8 - 6 * pas, nk=12 - 14 * pas, nth=10, nkn=12 - 6 * pas, fth=-12, fkn=8), (x + sd * .07 * pas, y), yw, (-.28, -.22, .07), t, nh=(x + .22 + sd * .07 * pas, y + .30, 1.02), fh=(x - .24 + sd * .07 * pas, y + .18, 1.0), spear=(.03 * sd, .05, 1), shield=(-.1, 1, .1), head=d * .8 * pas)
        k = K(s, (TC[0], 0), (TC[2], 1, 'l')); cy = h.y - mix(2.35, 2.75, k); return dict(cam=((mix(.46, .24, k), cy, 1.02), (.0, cy + 2.6, 1.02 + 2.6 * math.tan(math.radians(9))), 50), roll=mix(-2., 0, k), shake=hitk(s, [(q, .30) for q in TC], .05, 10, 14))
    return upd, N
def walk1(c, cam):
    """from the waist up: the camera glides back in front of him, every man turns his head and steps aside"""
    N = s_mud(c, cam, hump=.0, raw=True); he = Hero(N, False); W_ = WALK()
    def upd(t):
        s = t - TW; J, wt = heavy(W_.at(s + .108, (.02, Y0), DN), DN, (.02, 0), wide=.085, lean=8., roll=1.4, drop=.03, head=10.); h = V(J['hip'].tolist()); he.put(t, DN, J=J, rh=h + V((-.34, .02 + .12 * wt, -.03)), lh=h + V((.34, -.02 - .20 * wt, -.05)), sword=(-.26, .22, -1.), wind=(.30, .62, .22)); crowd_(N, t, h.y, wk=.74)
        cy = Y0 - W_.speed * s - 2.55 + .12 * (s - TC[2]); return dict(cam=((-.20 + .12 * (s - TC[2]), cy, 1.02), (.02, cy + 2., 1.02 + 2 * math.tan(math.radians(17))), 46), shake=hitk(s, [(q, .30) for q in TC], .05, 10, 14))
    return upd, N
def walk2(c, cam):
    N = s_mud(c, cam, hump=.0, raw=True, n_men=4); he = Hero(N, False); by = Boy(N); W_ = WALK(); T1 = B(-11) ; v = W_.speed * 1.0; ST = (-.36, .30); YA = DN + .10
    def upd(t):
        s = T1 - t; go = K(t, (T1 - .30, 0), (T1 + .12, 1)); calm = K(t, (T1 + .15, 0), (T1 + .75, 1)); p = P(lean=4, nk=6, nth=10, nkn=6, fth=-8, fkn=4); J = lr(he.ld.f.pose(p, ST, YA, breath=.5), YA)
        wt = 0.
        if go < 1: Jw, wt = heavy(W_.at(t - T1 + 4 * BT, (ST[0], ST[1] + W_.speed * 4 * BT + .06), DN), DN, (ST[0], 0), wide=.085, lean=7., roll=1.4, head=8.); J = {q: J[q] * go + Jw[q] * (1 - go) for q in J}
        h = V(J['hip'].tolist()); q = 1 - calm; sh = (.011 * math.sin(t * 58) + .007 * math.sin(t * 83)) * q; bx = (.30 + sh, -.08); pb = P(lean=10 - 7 * calm + sh * 120, nk=20 - 24 * calm, nth=14 + sh * 200, nkn=22 - 14 * calm, fth=-8, fkn=18 - 12 * calm)
        Jb = by.put(t, DN + .05, bx, pb, rh=(bx[0] - .20 + sh * 2, -.34, .90 + .05 * calm), lh=(bx[0] + .20 + sh, -.34, .78), spear=(.05 + sh * 3, -.02, 1), shield=(.15, -1, .1), head=-.55 * K(t, (T1 + .05, 0), (T1 + .4, 1), (T1 + 1., .55)), tilt=.10 * (1 - calm), drop=.02 * (1 - calm)); rc = K(t, (T1 - .18, 0), (T1 + .14, 1)); tg = V(Jb['neck']) + V((-.10, .0, .03)); he.put(t, YA if go > .5 else DN, J=J, rh=h + V((-.34, .02 + .12 * wt * (1 - go), -.03)), lh=(h + V((.34, -.02 - .20 * wt * (1 - go), -.05))).lerp(tg, rc), sword=(-.22, .18, -1.), wind=(.22, .30, .06), head=.55 * K(t, (T1 - .3, 0), (T1 + .2, 1), (T1 + 1.0, 1), (T1 + 1.35, -.1)))
        for i, ((x, y), m) in enumerate(zip(((-1.35, 1.5), (1.25, 1.3), (-.9, 3.0), (2.1, 2.5)), N.men)): m.put(P(lean=10, nk=6, nth=10, nkn=12, fth=-12, fkn=8), (x, y), DN, (.25, .2, .06), t, nh=(x - .12, y - .36, 1.0), fh=(x + .32, y - .15, 1.03), spear=(.02, -.05, 1), shield=(-.2, -1, .1))
        k = K(t, (B(-13), 0), (B(-9.3), 1)); return dict(cam=((mix(.20, .06, k), mix(-2.6, -2.4, k), .92), (mix(.06, .0, k), 0, .92 + 2.5 * math.tan(math.radians(18.5))), 45), shake=hitk(t, [(T1, .10)]))
    return upd, N
# ------------------------------------------------------------------ 8 - 13 the arrows
def sky1(c, cam):
    N = s_mud(c, cam, foe=True, hump=.25, raw=True, n_men=2, host_y=12.); he = Hero(N); by = Boy(N); r = random.Random(4); AR = []
    for i in range(330): x0, y0 = r.uniform(-9, 9), r.uniform(15, 30); AR.append((obj(N.am, c, idx=999), V((x0, y0, 2.5)), V((x0 * .2 + r.uniform(-1.6, 1.6), r.uniform(-9, -2), 0)), r.uniform(0, .45), r.uniform(8., 12.), r.uniform(2.4, 3.2)))
    TL = B(-9) - .12
    def upd(t):
        for o, a, b, d, top, k in AR:
            u = (t - TL - d * .7) / 1.25; o.hide_render = not 0 < u < 1; q = a.lerp(b, u) + V((0, 0, 4 * top * u * (1 - u))); dq = (b - a) + V((0, 0, 4 * top * (1 - 2 * u))); aim(o, q, -dq, k * mix(1., .42, u))
        up = K(t, (B(-8.2), 0), (B(-7.1), 1, 'i')); J = lr(he.ld.f.pose(P(lean=4 - 4 * up, nk=-4 - 20 * ss((t - TL) / .5), nth=14, nkn=8 + 16 * up, fth=-12, fkn=6 + 10 * up), (-.34, .0), UP - .05, breath=.5), UP - .05); h = V(J['hip'].tolist()); he.put(t, UP - .05, J=J, z=N.ground(-.34, 0), rh=h + V((.36, .05, .32)), lh=(h + V((-.34, .10, .20))).lerp(h + V((.02, .38, .98)), up), sword=(.3, .1, -1), shield=tuple(V((-.5, 1, .1)).lerp(V((.1, .7, .8)), up)), wind=(.30, -.25, .10))
        by.put(t, UP + .1, (.42, -.05), P(lean=4 - 10 * (1 - up) + 24 * up, nk=-16 + 34 * up, nth=12 + 30 * up, nkn=10 + 50 * up, fth=-10, fkn=8 + 20 * up), rh=(.62, .22, .95), spear=(.06, -.04, 1), z=N.ground(.42, 0) * .5, wind=(.2, -.15, .05))
        for m, x in zip(N.men, (-1.65, 1.75)): m.put(P(lean=2, nk=-12, nth=12, nkn=8, fth=-10, fkn=6), (x, .5), UP, (.25, -.2, .05), t, nh=(x + .34, .85, 1.05), fh=(x - .2, .85, 1.0), spear=(0, .05, 1), shield=(0, 1, .1))
        k = K(t, (B(-9.3), 0), (B(-7), 1)); return dict(cam=((.10, mix(-3.3, -2.9, k), .62), (.06, 8, mix(3.3, 4.2, k)), 56), rain=.6)
    return upd, N
def arrows(c, cam):
    N = s_mud(c, cam, hump=.34, raw=True); he = Hero(N); by = Boy(N); AR_ = V((.10, -.72, .66)).normalized(); r = random.Random(7); HIT = [B(-7), B(-6), B(-5.5), B(-5), B(-4), B(-3.5), B(-3), B(-2.15)]; on = [(obj(N.am, c, idx=998), HIT[i], r.uniform(-.25, .25), r.uniform(-.25, .25)) for i in range(8)]; gr = []
    while len(gr) < 150:
        x, y = r.uniform(-3.2, 3.2), r.uniform(-1.6, 6.5)
        if abs(x) < .85 and -3 < y < 1.0: continue
        gr.append((obj(N.am, c, idx=999), V((x, y, N.ground(x, y) - .05)), B(-7) + r.uniform(-.1, 2.55), AR_ + V((r.uniform(-.12, .12), r.uniform(-.1, .1), 0))))
    FALL = {2: B(-6), 1: B(-4), 4: B(-3)}; XY = ((-1.30, 2.5), (1.40, 2.4), (-.85, 3.6), (.90, 3.9), (2.15, 3.3), (-2.1, 3.4)); fa = [obj(N.am, c, idx=999) for _ in FALL]
    def upd(t):
        low = K(t, (B(-1.98), 0), (B(-1.05), 1)); hs = [(h, 1.3 if i == 7 else .8) for i, h in enumerate(HIT)]; jolt = hitk(t, hs, .055, 11, 4); g = N.ground(0, 0); crouch = P(lean=26 + jolt * 120, nk=8, nth=52, nkn=58, fth=-22, fkn=34); stand = P(lean=7, nk=-9, nth=24, nkn=16, fth=-20, fkn=8); p = mix(crouch, stand, low); yaw = DN + .22; X = (-.16, .05)
        J = lr(he.ld.f.pose(p, X, yaw, breath=.9), yaw); nk = V(J['neck'].tolist()); n = V((.05, -.80, .58)).lerp(V((.55, -.85, .12)), low); lh = (V((.08, -.46, 1.36 + jolt)) ).lerp(V((.44, -.22, .78)), low); he.put(t, yaw, J=J, z=g, rh=V((-.60, .0, .95)).lerp(V((-.56, -.16, 1.02)), low) + V((0, 0, g * .6)), lh=lh + V((0, 0, g)), sword=(-.45, -.10, -.9 + .2 * low), shield=tuple(n), wind=(.34, .26, .10), head=-.10 * low)
        M = he.sh.matrix_world
        for o, h, a, b in on: s = h - t; o.hide_render = s > .30; d = (M.to_3x3() @ V((0, 0, 1))).lerp(AR_, .6).normalized(); T_ = M @ V((a, b, .02)); w = .05 * math.exp(-max(0, -s) * 9) * math.sin(max(0, -s) * 70); aim(o, T_ + AR_ * 22 * max(0, s), d + V((w, 0, w)) if s <= 0 else AR_, 1.15)
        for o, q, h, d in gr: s = h - t; o.hide_render = s > .40; w = .09 * math.exp(-max(0, -s) * 8) * math.sin(max(0, -s) * 60); aim(o, q + AR_ * 20 * max(0, s), d + V((w, 0, 0)), 1.15 + 1.6 * ss(s / .25))
        q = .008 * math.sin(t * 61) * (1 - low); by.put(t, DN - .25, (.34 + q, -.02), P(lean=34 - 22 * low + q * 90, nk=30 - 34 * low, nth=70 - 44 * low, nkn=92 - 62 * low, fth=8 - 16 * low, fkn=60 - 44 * low), rh=(.20, -.34, .62 + .2 * low), lh=(.46, -.34, .62 + .2 * low), head=-.75 * low, z=g * .8, wind=(.2, .1, .05))
        for i, ((x, y), m) in enumerate(zip(XY, N.men)):
            h = FALL.get(i)
            if h is None or t < h: m.put(P(lean=20, nk=20, nth=30, nkn=36, fth=-16, fkn=20), (x, y), DN, (.25, .2, .06), t, nh=(x + .0, y - .42, 1.25 + hitk(t, [(HIT[(i * 2) % 7] + .07, 1)], .05, 9, 5)), fh=(x + .32, y - .15, 1.0), spear=(.1, .05, 1), shield=(0, -.85, .5))
            else: s = t - h; u = min(1, s / .55); m.put(P(lean=12 - 96 * u * u, nk=-20 - 10 * u, nth=30 + 30 * u, nkn=30, fth=10 + 30 * u, fkn=24, nsh=40 + 110 * u, nel=30, fsh=20 + 130 * u, fel=20), (x, y + .5 * u), DN, (.1, .2, .05), t, rz=.84 - .66 * u ** 2.2 + .05 * math.sin(PI * min(1, max(0, s - .55) / .18)) * (s < .73), spear=(.9 * u, .3, 1 - .85 * u), shield=(.6 * u, -.6, .4 + u))
        for o, (i, h) in zip(fa, FALL.items()): s = h - t; x, y = XY[i]; u = min(1, max(0, -s) / .55); o.hide_render = s > .3 or u >= 1; aim(o, V((x, y - .1 + .4 * u, 1.25 - .9 * u * u)) + AR_ * 26 * max(0, s), AR_.lerp(V((0, -.2, 1)), u), 1.15)
        k = K(t, (B(-7.2), 0), (B(-2), 1)); m2 = K(t, (B(-2.1), 0), (B(-.05), 1)); k3 = K(t, (B(-5.2), 0), (B(-4), 1)); loc = V((1.15, -3.3, .50)).lerp(V((.75, -2.55, .58)), k).lerp(V((.62, -2.10, .78)), k3).lerp(V((-.28, -2.6, .70)), K(t, (B(-3), 0), (B(-1.9), 1))).lerp(V((-.38, -1.95, 1.18)), m2); tg = V((.08, .3, 1.32)).lerp(V((.06, .3, 1.36)), k).lerp(V((-.04, .3, 1.80)), m2); return dict(cam=(tuple(loc), tuple(tg), mix(52, 46, m2) - 3 * sum(math.exp(-(t - h) * 9) * (t >= h) for h, _ in hs)), roll=3 * math.sin(t * 1.3) * (1 - low), shake=hitk(t, hs, .040, 10, 15), rain=mix(1., .7, low))
    return upd, N
# ------------------------------------------------------------------ 13 the drop
def drop1(c, cam):
    """two armies run at each other and he is the first: the lens hunts him low through the mud, swings round him, and their whole line comes at us"""
    from film2 import Foes, Mob, mesh10; from film3 import zoomblur, burst, MUD
    N = s_mud(c, cam, foe=True, hump=.0, raw=True, n_men=2, host_y=40.); N.w.foe = True; he = Hero(N); R = RUN(); r = random.Random(11); v = R.speed; noarrows(N, -.9, .9, -4, 12)
    F = Foes(N, 6, 3); FX = ((-.95, 14.0), (1.05, 13.6), (-2.1, 14.5), (2.2, 14.3), (.15, 15.4), (-3.2, 15.0)); L = [(x + r.uniform(-.25, .25), 16.2 + 1.15 * k_ + r.uniform(-.4, .4)) for k_ in range(15) for x in np.arange(-(3.4 + .55 * k_), 3.5 + .55 * k_, .95)]; foe = Mob(N, mesh10(N, True), L, DN, 6.0)
    OW = [(sd * (1.35 + .62 * k_ + r.uniform(0, .25)), -.7 - .75 * k_ + r.uniform(-.3, .3)) for sd in (-1, 1) for k_ in range(7)]; own = Mob(N, mobmesh(N), OW, UP, v)
    hs = [(o, V(o.location)) for o in N.host.objects if o.type == 'MESH' and o.data.name.startswith('tr')]; AR = [(obj(N.am, c, idx=999), r.uniform(-3.2, 3.2), r.uniform(12, 34), r.uniform(.5, 2.6), r.uniform(20, 27)) for _ in range(46)]
    sky = light('SUN', (3, 30, 30), (0, 10, 0), 0, (.74, .84, 1.), .02, c); skyf = light('SUN', (-4, -20, 30), (0, 10, 0), 0, (.74, .84, 1.), .05, c); lamp = light('AREA', (0, 0, 3), (0, 0, 0), 420, (.86, .93, 1.), 2.4, c)
    def upd(t):
        s = t - DROP; J = R.at(s, (0, 0), UP); h = V(J['hip'].tolist()); ph = 2 * PI * s / R.T; he.put(t, UP, J=RM.drunk(J, UP, 24, 0, -24), z=0, rh=h + V((.46, -.06 + .26 * math.sin(ph), .36 + .10 * math.cos(ph))), lh=h + V((-.34, .34 - .08 * math.sin(ph), .46)), sword=(.45, -.30, .85), shield=(-.45, .9, .15), wind=(.14 * math.sin(t * 13), -1.05, .55 + .12 * math.sin(t * 19)), L=1.25)
        for i, (x, y) in enumerate(FX): F.run(i, t, (x * (1 - .12 * s), y - 6.2 * s), DN, .5 + .5 * ss((s - .5) / .4))
        foe.put(t, s); own.put(t, s)
        for o, p in hs: o.location = (p.x, p.y - 5. * s, p.z + .10 * abs(math.sin(t * 11 + p.x * 3 + p.y)))
        for i, m in enumerate(N.men): x = (-1.02, 1.12)[i]; q = R.at(s + 4 * BT + (.5 * BT, .1)[i], (0, 0), UP); q = shift(q, (x - q['hip'][0], h.y + (-.15, .25)[i] - q['hip'][1], 0)); m.put(P(), None, UP, (.1, -.7, .3), t, joints=RM.fig(q, UP, m.sc), spear=(.0, .85, .35), shield=(-.2, 1, .1))
        for o, x, y0, z, va in AR: y = y0 - va * s; o.hide_render = not (h.y - 3.4 < y) or abs(x) < .34 and y < h.y + 1; aim(o, V((x, y, z + .5 * s - 1.6 * s * s)), V((0, 1, .05 + .12 * s)), 1.15)
        fl = sum(a * math.exp(-(s - q) * 7) * (s >= q) for q, a in ((0, 1.), (.13, .8), (BT, .8), (BT + .1, .5))); sky.data.energy = 14 * fl; skyf.data.energy = 1.2 + 5 * fl; lamp.matrix_world = Matrix.Translation((2.2, h.y - 2.6, 3.0)) @ (V((0, h.y + .3, 1.)) - V((2.2, h.y - 2.6, 3.0))).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        k = s / (2 * BT); k2 = ss(k); d = 1.7 + 1.25 * ss(s / .34) - .35 * ss((s - .62) / .45); an = mix(-.44, .40, k2); cx, cy = math.sin(an) * d, h.y - math.cos(an) * d; aft = [flashp(.85 * max(0, 1 - s / .10))] if s < .10 else []
        bt = (s / BT) % .5 * BT; aft += [zoomblur(.016 + .060 * math.exp(-bt * 11))]
        for i_ in range(max(0, int(s / BT * 2) - 1), int(s / BT * 2) + 1): tk = i_ * BT / 2; q = R.at(tk, (0, 0), UP)['hip']; aft += burst((float(q[0]) + .14 * (-1) ** i_, float(q[1]) + .2, .05), s - tk, (.25 * (-1) ** i_, -.9, 1.), 2.6, MUD, .8, 40 + i_)
        mid = [lambda p: bolt(p, (.74, .0), (.86, .50), 5, (225, 235, 255), 1.)] if s < .30 and int(s * 30 + .5) % 4 != 3 else []
        return dict(cam=((cx, cy, mix(.34, .52, k2)), (cx * -.25, h.y + 2.2, mix(1.32, 1.18, k2)), mix(56, 66, ss(s / .3))), roll=mix(-7, 6, k2), shake=hitk(t, [(DROP, 1.3), (B(.5), .6), (B(1), 1.), (B(1.5), .7), (B(2), .6)], .05, 9, 14), skyflash=min(1., fl), rain=1.5, after=aft, mid=mid)
    return upd, N
def drop2(c, cam):
    """towards the lens: he in front, his whole army behind him, and on beat 6 he jumps over us"""
    N = s_mud(c, cam, hump=.0, raw=True, n_men=4, host_y=60.); he = Hero(N); R = RUN(); RM_ = mobmesh(N); r = random.Random(12); T0 = B(3); T1 = B(6); v = R.speed; Y0 = 9.0; noarrows(N, -4, 2.5, -2, 10); N.flags[0].o.hide_render = False
    own = [(obj(RM_[0], c, idx=fid()), x + r.uniform(-.16, .16), 1.9 + .95 * j + r.uniform(-.3, .3), r.random()) for j in range(14) for x in np.arange(-(1.5 + .32 * j), 1.6 + .32 * j, .78)]; lamp = light('AREA', (0, 0, 3), (0, 0, 0), 650, (.90, .95, 1.), 2.6, c)
    def upd(t):
        s = t - T0; J = R.at(s, (0, Y0), DN); h = V(J['hip'].tolist()); lamp.matrix_world = Matrix.Translation((-1.9, h.y - 4.2, 3.0)) @ (V((0, h.y + .6, 1.2)) - V((-1.9, h.y - 4.2, 3.0))).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); ph = 2 * PI * s / R.T; w = K(t, (B(4.6), 0), (B(5.35), 1)); jm = math.sin(PI * .5 * K(t, (B(5.2), 0), (B(6.05), 1, 'o'))); rh = h + V((-.44, -.02 - .18 * math.sin(ph), .30)).lerp(V((-.50, -.10, 1.02)), w)
        if jm > 0: q = ss(jm * 1.5); Jj = lr(he.ld.f.pose(P(lean=10, nk=-12, nth=82, nkn=96, fth=-34, fkn=70), (0, h.y), DN, breath=0), DN); z_ = h.z - Jj['hip'][2]; J = {k: J[k] * (1 - q) + (Jj[k] + np.array([0, 0, z_])) * q for k in J}
        he.put(t, DN, J=RM.drunk(J, DN, 17 * (1 - jm), 0, -19 * (1 - jm)), z=1.0 * jm, rh=rh + V((0, 0, 1.0 * jm)), lh=h + V((.50 , -.14 + .05 * math.sin(ph), .20 + .80 * jm)), sword=tuple(V((-.5, -.25, .9)).lerp(V((-.30, -.10, .95)), w)), shield=(.85, -.6, .05), wind=(.10 + .08 * math.sin(t * 9), .85, .42), L=1.15)
        for o, x, dy, f in own: q = s / BT + round(f) * .5 + .10 * (f - .5); o.data = RM_[int(q * 10) % 10]; o.location = (x, h.y + dy - .25 * s, .09 * abs(math.sin(2 * PI * q))); o.rotation_euler = (0, .16, DN); o.scale = (1.03,) * 3
        for i, m in enumerate(N.men): x = (-.95, .98, -1.55, 1.62)[i]; q = R.at(s + 4 * BT + (i % 2) * .5 * BT + .03 * i, (0, 0), DN); q = shift(q, (x - q['hip'][0], h.y + (1.0, 1.25, 1.9, 2.1)[i] - q['hip'][1], 0)); m.put(P(), None, DN, (.1, .6, .25), t, joints=RM.fig(q, DN, m.sc), spear=(.1, -.55, .8), shield=(.2, -1, .1))
        for i, F_ in enumerate(N.flags[:2]): x = (1.35, -1.9)[i]; y = h.y + (2.6, 4.)[i]; F_.put((x, y, .6), (x - .1, y - .5, 3.6), (.3, 1, .05), t, droop=.1, amp=.16)
        u = ss(s / (T1 - T0)); d = mix(3.5, 2.5, u) - 1.1 * jm; return dict(cam=((mix(-2.5, -1.1, u) * (1 - jm) + .10 * jm, h.y - d + .35 * (1 - u), mix(.50, .36, u)), (.0, h.y, mix(1.15, 1.25, u) + 1.05 * jm), mix(50, 58, u)), roll=mix(-3, 2, u), shake=hitk(t, [(B(4), .5), (B(5), .6)], .04, 9, 13) + .020 * abs(math.sin(s * 2 * PI / BT)), rain=1.2, after=splashes(R, t, T0, (0, Y0), DN) if jm <= 0 else [])
    return upd, N
from film2 import *
from film3 import *
SHOTS = [(0, B(-19), late(hall1, D_)), (B(-19), B(-17), late(backs, D_)), (B(-17), B(-15), late(walk1, D_)), (B(-15), Q0, late(walk2, D_)), (Q0, Q1, foe1), (B(-9.05), B(-7.15), sky1), (B(-7.15), DROP, arrows), (DROP, B(2), drop1), (B(2), B(4), late(ramp(drop2, B(4), B(5), 1, .5), -2 * BT)), *SHOTS2]
BOLTS = [(B(5), (.84, 0), (.74, .44), 3), (B(7), (.20, 0), (.10, .40), 8), (B(9), (.62, 0), (.80, .42), 5), (B(11), (.16, 0), (.30, .40), 9), (B(13), (.78, 0), (.60, .42), 4), (B(15), (.24, 0), (.12, .44), 7), (27.20, (.16, 0), (.06, .46), 12), (27.79, (.88, 0), (.96, .44), 13), (28.07, (.30, 0), (.12, .48), 14), (B(37), (.80, 0), (.66, .44), 6), (B(40), (.30, 0), (.16, .40), 2), (B(45), (.90, 0), (.80, .40), 11), (38.45, (.10, 0), (.22, .34), 15), (40.75, (.82, 0), (.70, .26), 16), (42.35, (.16, 0), (.30, .30), 17)]      # the sky strikes with him, on the blow, flickering for a fifth of a second
def main():
    A = sys.argv; g = lambda k, d: A[A.index(k) + 1] if k in A else d; T = sorted(float(x) for x in g('--times', '0').split(',')); rs, spp = int(g('--rs', 1)), int(g('--spp', 4)); W, H_ = (int(x) for x in g('--size', '540x960').split('x')); out = g('--out', '/tmp/film'); os.makedirs(out, exist_ok=True)
    for a, b, fn in SHOTS:
        ts = [t for t in T if a - 1e-4 <= t + .004 < b]
        if not ts: continue
        for d in (stickfig._me, MATS): d.clear()
        for co_ in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.collections, bpy.data.lights): [co_.remove(x) for x in list(co_)]
        stickfig._id[0], stickfig._fid[0] = 100, 1000; cam = setup(W, H_, rs, spp); S.render.use_persistent_data = True; c = coll('b'); upd, N = fn(c, cam)
        for t in ts:
            NOW['t'] = t; hasattr(N, 'tune') and N.tune(t); r = upd(t); (lx, ly, lz), tg, fov = r['cam']; q = r.get('shake', 0.); look(cam, (lx + q * .5, ly, max(.16, lz + q)), (tg[0] + q * .8, tg[1], tg[2] - q), fov, r.get('roll', 0) + q * 22); bpy.context.view_layer.update(); p = '%s/f%05d.png' % (out, round(t * 30)); shoot(p, ink=9 if rs > 1 else 5, inkz=getattr(N, 'inkz', 9))
            Z_ = np.load(p + '.zf.npy')
            if b < 3: N.post(p, t)
            else:
                h = [q for q in BOLTS if 0 <= t - q[0] + .002 < .24 and not r.get('mid')]; e = t - h[0][0] if h else 1.; N.post(p, t, r.get('rain', 1.), max(r.get('skyflash', 0.), .9 * math.exp(-e * 8) if h else 0.), r.get('fire', 1))
                if h and int(e * 30 + .5) % 4 != 2: r['mid'] = [lambda p: bolt(p, *h[0][1:], (226, 236, 255) if t < 19.2 else (255, 222, 196), .9)]
            r.get('mid') and (np.save(p + '.zf.npy', Z_), [f(p) for f in r['mid']]); r.get('title') and (np.save(p + '.zf.npy', Z_), [f(p) for f in r['title']]); sets.air(p, **N.air); [f(p) for f in r.get('after', [])]; film(p, t); print('OK', p, flush=True)
if __name__ == '__main__': main()
