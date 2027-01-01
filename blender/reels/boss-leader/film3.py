"""Anisagi's notes of 1 Jan 14:03: the real fall, the boy who throws himself before the blade, the head cut, runs that go slow and then fast, blows with weight"""
from film2 import *
from film2 import EA
RED = (150, 8, 12); MUD = (52, 42, 34); D_ = -2 * BT      # the first half of the fight comes two beats sooner than film2 says
def burst(P_, e, d, k=1.6, col=RED, T=.55, seed=5): return [lambda p: H.drops(p, V(P_), e, k, d, col, T, seed)] if 0 <= e < T else []
def zoomblur(k, n=7):
    """the picture rushes at us: for the fast half of a run and for the moment of a blow"""
    def f(p):
        from PIL import Image
        im = Image.open(p).convert('RGB'); W, H_ = im.size; a = np.zeros((H_, W, 3), np.float32)
        for i in range(n): z = 1 + k * i / (n - 1); w, h = W / z, H_ / z; x, y = (W - w) * .5, (H_ - h) * .45; a += np.asarray(im.transform((W, H_), Image.EXTENT, (x, y, x + w, y + h), Image.BILINEAR), np.float32)
        Y, X = np.mgrid[0:H_, 0:W].astype(np.float32); m = np.clip(np.hypot((X / W - .5), (Y / H_ - .45) * H_ / W) * 2.4 - .42, 0, 1)[..., None]; o = np.asarray(im, np.float32); Image.fromarray(np.clip(o * (1 - m) + a / n * m, 0, 255).astype(np.uint8)).save(p)
    return f
def negative(p):
    """one picture of ink and light on the blow that ends it"""
    from PIL import Image, ImageOps
    im = Image.open(p).convert('L'); im = ImageOps.autocontrast(im, 2); a = np.asarray(im, np.float32) / 255; a = 1 - np.clip((a - .12) * 2.2, 0, 1); Image.fromarray(np.clip(np.stack([a * 255, a * 236 , a * 226], -1), 0, 255).astype(np.uint8)).save(p)
def ramp(fn, t0, t1, n=2, lo=.42, blur=.10):
    """the edit trick: inside every n beats the run first hangs in the air, then shoots off. It starts and ends on the beat, so the steps stay on the song"""
    def g(c, cam):
        upd, N = fn(c, cam); per = n * BT
        def warp(t):
            if t >= t1 - 1e-6: return t, 1.
            q = (t - t0) / per; i = math.floor(q); u = q - i; a = .55; hi = (1 - lo * a) / (1 - a); e = .12; v = mix(lo, hi, ss((u - a + e) / (2 * e))); I = lo * u if u < a - e else None
            if I is None: m = np.linspace(a - e, u, 24); I = lo * (a - e) + float(np.trapezoid([mix(lo, hi, ss((x - a + e) / (2 * e))) for x in m], m))
            return t0 + (i + I) * per, v
        def h(t):
            w, v = warp(t); r = upd(w); k = blur * max(0., v - 1.05); r = dict(r)
            if k > .005: r['after'] = list(r.get('after', [])) + [zoomblur(k)]
            return r
        return h, N
    return g
def late(fn, d):
    def g(c, cam): upd, N = fn(c, cam); return (lambda t: upd(t - d)), N
    return g
def weight(fn, hits, k=1.):
    """a blow pushes the picture: the lens jumps in and the edges rush for three pictures"""
    def g(c, cam):
        upd, N = fn(c, cam)
        def h(t):
            r = dict(upd(t)); e = [t - q for q in hits if 0 <= t - q + 1e-4 < .5]
            if e:
                e = max(0, min(e)); x = math.exp(-e * 9) * k; (a, b, f) = r['cam']; r['cam'] = (a, b, f - 5.5 * x); r['shake'] = r.get('shake', 0) * 1.35 + .035 * x * math.cos(e * 78); r['roll'] = r.get('roll', 0) + 2.4 * x * math.cos(e * 30)
                if e < .10: r['after'] = list(r.get('after', [])) + [zoomblur(.16 * (1 - e / .10) * k)]
            return r
        return h, N
    return g
# ------------------------------------------------------------------ the fall
F1, F2, F3, F4 = B(17), B(17.5), B(18), B(20)      # arrow, arrow, the bolt, the ground
FA_END = B(20.75); RI = 26.40      # until RI one single take: he falls, lies, tears the bolt out, takes the sword that stuck in the mud, kneels, stands
def flow(t, T, V_):
    """a curve through all keys without stopping at any of them (Catmull-Rom, no overshoot): poses that flow into each other"""
    V_ = [np.array(v, float) for v in V_]; n = len(T)
    if t <= T[0]: return V_[0]
    if t >= T[-1]: return V_[-1]
    d = [(V_[i + 1] - V_[i]) / (T[i + 1] - T[i]) for i in range(n - 1)]; m = [np.zeros_like(V_[0])] + [np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / np.where(d[i - 1] + d[i] == 0, 1, d[i - 1] + d[i]), 0) for i in range(1, n - 1)] + [np.zeros_like(V_[0])]; i = max(j for j in range(n - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    return (2 * u ** 3 - 3 * u * u + 1) * V_[i] + (u ** 3 - 2 * u * u + u) * h * m[i] + (-2 * u ** 3 + 3 * u * u) * V_[i + 1] + (u ** 3 - u * u) * h * m[i + 1]
PK = ('lean', 'nk', 'nth', 'nkn', 'fth', 'fkn'); RT = (FA_END - .12, 24.42, 24.92, 25.28, 25.62, 25.86, 26.34); RV = ((-92, 2, 86, 46, 84, 12), (-86, 34, 116, 62, 92, 8), (-16, 26, 120, 90, 92, 10), (40, 4, 102, 116, 40, 104), (26, 26, 88, 90, 4, 94), (36, 34, 92, 98, 8, 98), (15, 10, 24, 26, -22, 14)); RIP = 24.98; XSW = -.66; TSW = F4 + .17
def floor_(J): return -min([J[q][2] - c for q, c in (('hip', .13), ('neck', .13), ('head', .17), ('lk', .075), ('rk', .075), ('lf', .058), ('rf', .058), ('lt', .05), ('rt', .05))])
def watchers(N, t, t0, dx=0.):
    for i, ((x, y), m) in enumerate(zip(((-1.35, 2.9), (1.45, 2.8), (-.62, 3.6), (.75, 3.8), (2.3, 3.3), (-2.3, 3.4)), N.men)): s = K(t, (t0 + .07 * i, 0), (t0 + .6 + .07 * i, 1)); m.put(P(lean=mix(22, 2, s), nk=mix(-6, 6, s), nth=mix(40, 12, s), nkn=mix(36, 10, s), fth=mix(-28, -12, s), fkn=mix(28, 10, s)), (x + dx, y), DN + (-.2 if x > 0 else .2), (.25, .25, .06), t, nh=(x + dx - .12, y - .34, 1.06), fh=(x + dx + .34, y - .18, 1.04), spear=(.04, -.2 * (1 - s) - .05, 1), shield=(-.2, -1, .1))
def fallA(c, cam):
    """from the side: two arrows nail him, he still stands, then a bolt as long as a man takes him off his feet. Half a second in the air without any sound, then the ground"""
    N = place(False, hump=0., n_men=6, host_y=6.)(c, cam); he = Hero(N); A = stuck(N); big = obj(N.am, c, idx=998); big_rest = [V((0, 0, 0))]; extra = [obj(N.am, c, idx=998) for _ in range(14)]; r = random.Random(3); XS = [(r.uniform(-1.4, 3.4), r.choice((r.uniform(-.9, -.35), r.uniform(.5, 2.4))), B(17) + r.uniform(-.05, 1.0)) for _ in extra]; XS = [(x if y > 0 or abs(x - 1.9) > .75 and abs(x + .9) > 1. else x + (1.6 if x > 1 else 1.7), y, h) for x, y, h in XS]; noarrows(N, -4, 4.5, -2.2, .6); fr = light('AREA', (.7, -3.4, 2.4), (.5, 0, .9), 200, (1., .80, .70), 1.6, c)
    X0 = 2.05
    def upd(t):
        x_end = X0 - .36 - 2.7 - .55 * (1 - math.exp(-(1.25 - .8) * 7)); q = K(t, (F3, 0), (F3 + .13, .13, 'o'), (F3 + .75, .46, 'l'), (F4, .80, 'i'), (FA_END, 1.25, 'l')); fl = t >= F3; yaw = 0.
        if not fl:
            j1 = math.exp(-max(0, t - F1) * 5) * (t >= F1); j2 = math.exp(-max(0, t - F2) * 5) * (t >= F2); bk = .16 * ss((t - F1) / .12) + .20 * ss((t - F2) / .12); p = P(lean=8 - 34 * j1 + 30 * j2 * .2 - 24 * j2 + 10 * (t > F2), nk=-8 + 26 * j1 - 20 * j2, nth=20 + 10 * j2, nkn=12 + 26 * (t > F2), fth=-24, fkn=14 + 8 * j1, nsh=-10 - 50 * j1, nel=30, fsh=60 + 40 * j1, fel=50); X = (X0 - bk, 0); J = lr(he.ld.f.pose(p, X, yaw, breath=0), yaw); h = V(J['hip'].tolist()); z = 0; rh = h + V((.10 - .1 * j2, -.34, .55 - .2 * ss((t - F1) / .4))); lh = h + V((.34 - .15 * j1, .22, .40)); sw = V((.6, -.1, .8 - .9 * ss((t - F1) / .4)))
        else:
            vz = 3.5; z0 = .92; T = .80; s_ = min(q, T); g_ = (vz * T + z0 - .20) * 2 / T ** 2; a_ = max(0, q - T); z = z0 + vz * s_ - g_ / 2 * s_ * s_ if q < T else .20 + max(0, .9 * a_ - 4.9 * a_ * a_); u = s_ / T; x = X0 - .36 - 2.7 * u - .55 * (1 - math.exp(-a_ * 7)); nr = math.exp(-(q / .09) ** 2); bd = math.sin(PI * min(1, u * 1.05)) ** .7 if u < .95 else 0
            p = P(lean=-20 - 72 * ss(u * 1.1) + 26 * nr, nk=40 * bd - 8 + 22 * math.exp(-a_ * 9) * (a_ > 0), nth=mix(20, 84, ss(u * 1.6)) + 26 * bd + 40 * math.exp(-a_ * 8) * (a_ > 0), nkn=20 + 44 * bd + 26 * min(1, a_ * 4), fth=mix(-20, 84, ss(u * 1.3)) + 26 * math.exp(-a_ * 8) * (a_ > 0), fkn=10 + 46 * bd, nsh=70 * bd + 150 * ss((u - .5) / .5), nel=16 + 14 * bd, fsh=88 * bd + 120 * ss((u - .5) / .5), fel=14 + 20 * bd); J = lr(he.ld.f.pose(p, (x, 0), yaw, rz=z, breath=0), yaw); rh = lh = None; sw = None; pend = lambda t, p=p: p
        ri = t > RT[0]; gr = ss((t - 25.02) / .26)
        if ri:
            tr = .010 * math.sin(t * 62) * K(t, (24.3, 0), (25., 1), (26.3, .5)); v = flow(t, RT, RV); p = P(**dict(zip(PK, v))); w_ = ss((t - RT[0]) / .22); ar = flow(t, RT, ((150, 16, 120, 14), (120, 30, 95, 30), (20, 40, 30, 50), (40, 50, 20, 40), (50, 40, 10, 30), (50, 40, 10, 30), (30, 40, -10, 30))); p.update(nsh=ar[0], nel=ar[1], fsh=ar[2], fel=ar[3]); p['lean'] += tr * 200
            J0 = lr(he.ld.f.pose(p, (0, 0), yaw, rz=0., breath=0), yaw); pf = P(**dict(zip(PK, flow(RT[2], RT, RV)))); Jf = lr(he.ld.f.pose(pf, (0, 0), yaw, rz=0., breath=0), yaw); foot = x_end + float(Jf['rf'][0]); xr = mix(x_end, foot - float(J0['rf'][0]), ss((t - (RT[2] - .30)) / .30)); J = shift(J0, (xr, 0, mix(.16, floor_(J0), ss((t - 24.5) / .35)))); J = {q_: J_[q_] * (1 - w_) + J[q_] * w_ for q_ in J} if (J_ := {q_: np.array(v_) for q_, v_ in lr(he.ld.f.pose(pend(t), (x, 0), yaw, rz=z, breath=0), yaw).items()}) else J
            h = V(J['hip'].tolist()); grip = V((XSW, -.20, .98)); rh = (V(J['rh'].tolist())).lerp(grip + V((tr, 0, 0)), gr) if t > 25.02 else None; cb = V(J['neck'].tolist()).lerp(h, .42); bd_ = V((math.cos(math.radians(v[0])), 0, -math.sin(math.radians(v[0])))); hb = ss((t - 24.55) / .28); pu = ss((t - RIP + .06) / .14)
            lh = V(J['lh'].tolist()).lerp(cb + bd_ * (.30 + .26 * pu) + V((0, -.02, 0)), hb * (1 - ss((t - RIP - .12) / .2))).lerp(h + V((.24, .12, .16)), ss((t - RIP - .12) / .3)); sw = None
        fsw = ss((t - F3) / .05); he.put(t, yaw, J=J, rh=rh, lh=lh, sword=tuple(sw) if sw else None, shield=(1, -.25, .1) if not fl else None, wind=(-.25, .1, .1) if not fl else (.95 * (1 - min(1, q / .8) * .7), .1, .5), L=1.2); pin(A, he.J, t, HA, yaw)
        sh0 = V((X0 + .02, .10, 1.28)); s = max(0, q)
        if fl: he.sh.hide_render = False; he.sh.matrix_world = Matrix.Translation((sh0.x - .9 * s, sh0.y - 1.1 * s, max(.10, sh0.z + 3.6 * s - 4.9 * s * s))) @ Matrix.Rotation(7 * min(s, .95), 4, V((.3, 1, .4)).normalized()) @ Matrix.Rotation(PI / 2, 4, 'Y')      # torn off his arm
        d = V((1, -.10, .16)).normalized(); ch = V(he.J['neck']).lerp(V(he.J['hip']), .42); big.hide_render = t < F3 - .16; ax = (V(he.J['neck']) - V(he.J['hip'])).normalized(); tip = ch + d * 30 * max(0, F3 - t); aim(big, tip - d * .10, d if not fl else (V((ax.z, 0, -ax.x)) + V((0, -.1, .25))).normalized(), 1.75)
        if t > RIP - .06:      # he tears it out and throws it away
            s2 = t - RIP + .06; go_ = max(0., s2 - .12); d2 = (V((ax.z, 0, -ax.x)) + V((0, -.1, .25))).normalized(); q2 = tip + d2 * .34 * ss(s2 / .12) + V((1.1, -.7, 1.3)) * go_ + V((0, 0, -4.9)) * go_ ** 2; aim(big, V((q2.x, q2.y, max(.05, q2.z))) if go_ < .62 else big_rest[0], d2 if go_ < .02 else V((1., -.25, mix(d2.z, .04, min(1, go_ / .5)))).normalized(), 1.75); big_rest[0] = V((q2.x, q2.y, .05)) if go_ < .62 else big_rest[0]
        if fl:      # his sword flies, turns over and sticks in the mud in front of him; later he pulls himself up on it
            us = min(1., (t - F3) / (TSW - F3)); ps = V((mix(X0 - .2, XSW, us), -.20, .98 + 4 * 1.9 * us * (1 - us))); an = mix(.9, -PI / 2 - 4 * PI, us); wb = .10 * math.exp(-max(0, t - TSW) * 9) * math.sin((t - TSW) * 60) if us >= 1 else 0; ld_ = he.ld.sword; ld_.hide_render = False; hold(ld_, ps, V((math.cos(an) + wb, -.02, math.sin(an))).normalized(), (0, 1, 0))
        for o, (x, y, h) in zip(extra, XS): dd = V((.62, -.05, .78)).normalized(); o.hide_render = h - t > .3; aim(o, V((x, y, -.06)) + dd * 26 * max(0, h - t), dd, 1.05)
        watchers(N, t, F1 + .1, .6); aft = burst((XSW, -.22, .06), t - TSW, (.1, -.4, 1.2), 1.5, MUD, .45, 41) + burst(tuple(ch + V((.2, -.1, .05))), t - RIP, (1., -.4, .6), 2., T=.6, seed=44) + burst(tuple(ch + V((.1, -.1, .1))), t - F1, (.9, -.5, .6), 1.5) + burst(tuple(ch + V((.1, -.12, -.1))), t - F2, (.9, -.5, .5), 1.5, seed=8) + burst(tuple(ch), t - F3, (1., -.4, .5), 2.6, T=.7, seed=11)
        aft += burst((-1.35, -.2, .08), t - F4, (-.3, -.4, 1.2), 2.6, MUD, .6, 4) + burst((-.8, -.3, .08), t - F4, (.6, -.5, 1.), 2.2, MUD, .6, 9) + burst((-1.2, -.2, .2), t - F4, (-.2, -.5, 1.), 1.6, RED, .5, 12)
        for hh, pp in ((F1, .0), (F2, .0)): aft += [zoomblur(.14 * (1 - (t - hh) / .1))] if 0 <= t - hh < .1 else []
        if 0 <= t - F3 < .034: aft.append(negative)
        elif 0 <= t - F3 < .16: aft.append(zoomblur(.22 * (1 - (t - F3) / .16)))
        if 0 <= t - F4 < .12: aft.append(zoomblur(.24 * (1 - (t - F4) / .12)))
        hx = float(J['hip'][0]) if t < RT[0] else x_end; up_ = K(t, (24.02, 0), (25.05, .78), (26.3, 1)); k = K(t, (F3, 0), (F4, 1)); ka = K(t, (F3, 0), (F3 + .30, 1)); dn = K(t, (F4 - .15, 0), (FA_END, 1, 'o')); im = hitk(t, [(F1, 1.1), (F2, 1.1), (F3, 2.4), (F4, 3.0), (TSW, .8), (RIP, .8)], .05, 7, 12); return dict(cam=((mix(1.55, hx + .35, ka) + .60 * up_, mix(-3.5, -3.9, k) + .75 * dn - .15 * up_, mix(.70, .34, k) + .14 * up_), (mix(1.75, hx - .30, ka) + .84 * up_, 0, .50 * up_ + mix(1.25, mix(1.5, .62, K(t, (F3 + .3, 0), (F4, 1))), K(t, (F3, 0), (F3 + .3, 1)))), mix(52, 50, k)), roll=mix(0, -7, k) + 5 * dn, shake=im, rain=.9, after=aft, fire=0)
    return upd, N
from title3d import stone
TITLE = [('I SAID', .105, .5, .085, SY[0]), ('ADVANCE,', .155, .5, .175, SY[2]), ('GOD', .108, .225, .268, SY[3]), ('DAMMIT!', .108, .665, .268, SY[4])]
def scream(c, cam):
    """everybody in one picture: in front the black enemies from behind, in the middle he alone, behind him his whole army up to the burning castle. The camera comes down from above and runs at him"""
    OY = 3.0; N = place(False, hump=0., n_men=6, host_y=7.6)(c, cam); he = Hero(N, False); A = stuck(N); by = Boy(N); noarrows(N, -3, 3, -6, OY + .6); rn = random.Random(12); F = Foes(N, 6, 5)
    [setattr(F.m[q].sh, 'hide_render', True) for q in range(4)]; L = [(-.74, 1.30), (.92, 1.20), (-.98, .05), (1.14, -.05), (-1.30, 1.75), (1.50, 1.65)]; en = [(x, y, rn.random()) for x, y in L]
    kl = light('AREA', (-1.9, OY - 3.0, 3.4), (0, OY, 1.2), 1250, (1., .86, .76), 1.2, c); dark_ = bpy.data.collections.new('nolight'); kl.light_linking.receiver_collection = dark_      # his light does not touch them: they stay black in front of him
    for m, a_ in zip(F.m, F.ax):
        for o in allof(m) + ([a_] if a_ else []):
            if o.name not in dark_.objects: dark_.objects.link(o)
    for q in dark_.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    light('AREA', (0, OY - 1., 7.), (0, OY + 7, .8), 900, (1., .66, .46), 5., c); hs = [(o, o.location.z, o.location.x, o.location.y) for o in N.host.objects if o.type == 'MESH' and o.data.name.startswith('tr') and o.location.y < 34]
    def upd(t):
        ex = K(t, (26.42, 0), (27.05, .2), (27.24, 1, 'i')); sh = sum(a * math.exp(-(t - q) * 5) * (t >= q) for q, a in zip(SY, (.4, .5, 1., .8, 1.))); tr = .010 * math.sin(t * 64) * (.5 + .6 * sh); p = P(lean=12 - 14 * ss((t - 26.5) / .6) - 12 * sh, nk=-4 - 14 * sh, nth=26, nkn=16, fth=-26, fkn=10); p['lean'] += tr * 100; yaw = DN - .22; X = (0, OY); J = lr(he.ld.f.pose(p, X, yaw, breath=0), yaw); h = V(J['hip'].tolist()); rh = V((-.34, OY - .42, 1.0)).lerp(h + V((-.30, -.26, 1.02)), ex); sw = V((.02, -.02, -1)).lerp(V((-.16, -.34, .93)), ex)
        he.put(t, yaw, J=J, rh=rh + V((tr, 0, 0)), lh=h + V((.42, -.04 - .1 * sh, .10 + .12 * sh)), sword=tuple(sw), wind=(.62, .34, .22 + .2 * sh), head=0., L=1.4); pin(A, he.J, t, HA, yaw)
        for i, ((x, y), m) in enumerate(zip(((-1.15, 2.0), (1.25, 1.9), (-.62, 3.0), (.78, 3.2), (2.05, 2.8), (-2.0, 3.0)), N.men)):
            sd = -1 if x < 0 else 1; u = K(t, (27.20 + .05 * i, 0), (27.5 + .05 * i, 1)); rs_ = K(t, (28.0 + .05 * i, 0), (28.3 + .05 * i, 1)); m.put(P(lean=10 + 8 * rs_, nk=16 - 26 * u, nth=12 + 18 * rs_, nkn=10 + 20 * rs_, fth=-12 - 8 * rs_, fkn=10), (x, y + OY), DN - sd * .12, (.25, .25, .06 + .1 * rs_), t, nh=(x - .12, y + OY - .34, .84 + .30 * u), fh=(x + .34, y + OY - .18 - .1 * rs_, 1.0 + .55 * rs_), spear=(.29 * sd * (1 - u), -.05 - .5 * rs_, 1), shield=(-.2, -1, -.4 + .5 * u))
        by.put(t, DN + .1, (.58, 1.45 + OY), P(lean=6, nk=6 - 14 * K(t, (27.2, 0), (27.5, 1)), nth=10, nkn=10, fth=-8, fkn=8), rh=(.40, 1.14 + OY, .84 + .3 * K(t, (28, 0), (28.3, 1))), lh=(.74, 1.18 + OY, .80), spear=(.05, 0, 1))
        for o, z0, x, y in hs: u = ss((t - 27.24 - .016 * (y - 7)) / .25); o.location.z = z0 + u * (.05 + .09 * abs(math.sin((t - 27.2) * 2 * PI / BT + x * 1.7 + y)))      # the whole army wakes up, row by row
        for i, (x, y, f) in enumerate(en):      # the enemies nearest to us, black, from behind: they stand ready, and at the word they step back
            sd = -1 if x < 0 else 1; q = ss((t - 27.26 - .10 * f) / .16); m = F.m[i]; yw = UP + sd * .16; bx, by_ = x + .07 * sd * q, y - .20 * q; J = m.put(P(lean=14 - 26 * q, nk=14 - 20 * q, nth=18, nkn=18, fth=-16 - 10 * q, fkn=14), (bx, by_), yw, (.10, -.14, .05 + .12 * q), t + f, nh=(bx + .34, by_ + .16, 1.0 + .18 * q), fh=(bx - .30, by_ + .30, 1.02 + .2 * q), spear=(.10 * sd, .06 - .10 * q, 1), shield=(-.25, 1, .1)); F.arm_(i, J, 'n', (.25, .25 - .2 * q, 1))
        k = K(t, (RI, 0), (27.25, .80, 'o'), (29.05, 1, 'l')); z_ = sum(.10 * i_ * ss((t - s_) / .09) for i_, s_ in zip((.3, .3, 1.6, .9, 1.5), SY)); loc = V((mix(.80, .10, k), mix(-5.7, -4.75, k), mix(3.6, 1.15, k))); tg = V((0, mix(OY + 1.2, OY, k), mix(1.5, 2.32, k))); loc = loc + (tg - loc) * z_ * .17; return dict(cam=(tuple(loc), tuple(tg), mix(40, 37, k)), title=[lambda p: stone(p, t, TITLE, out=28.86)], fire=1, roll=mix(5, -2, k), shake=.022 * sh * math.sin(t * 75) + hitk(t, [(SY[2], .9), (SY[3], .6), (SY[4], 1.2)], .05, 9, 15), rain=1.5)
    return upd, N
def fallB(c, cam):
    """low in the mud, close: he is finished. He gets one hand under him, slips, and pulls himself up on the sword"""
    N = place(False, hump=.15, n_men=6)(c, cam); he = Hero(N, False); A = stuck(N); T0 = FA_END; S1 = T0 + .42; S2 = T0 + .62; by = Boy(N); noarrows(N, -1.4, 1.4, -3, .6)
    fr = light('AREA', (.9, -2.2, 1.6), (0, -.2, .7), 60, (1., .84, .76), 1., c); DOWN = P(lean=82, nk=26, nth=96, nkn=112, fth=40, fkn=100)
    def upd(t):
        u = K(t, (T0, .0), (S1, .34), (S2, .10, 'i'), (25.28, 1)); p = mix(DOWN, KN, u); tr = .012 * math.sin(t * 66); p['lean'] += tr * 220; p['nk'] += -18 * K(t, (T0 + .1, 0), (S1, 1), (S2, .0)) ; yaw = DN + .20; yaw = mix(DN + .5, DN + .20, u); X = (0, mix(.28, -.13, u)); g = N.ground(0, 0) * .9; J = lr(he.ld.f.pose(p, X, yaw, breath=0), yaw); h = V(J['hip'].tolist()); pl = V((-.34, -.52, 1.02)); rh = V((-.30, -.50, mix(.62, .62, u))).lerp(pl, ss((u - .3) / .6)); lh = V((.34, -.42, .07)).lerp(h + V((.16, -.40, .10)), ss((u - .35) / .6)); he.put(t, yaw, J=J, z=g, rh=rh + V((tr, 0, g * .3)), lh=lh, sword=(.02, -.02, -1), wind=(.30, .22, .05), head=0.); pin(A, he.J, t, HA, yaw); N.ld.sword.matrix_world = Matrix.Translation(V((0, 0, (pl.z - rh.z)))) @ N.ld.sword.matrix_world if hasattr(N.ld, 'sword') else None
        watchers(N, t, T0 - 1.5); by.put(t, DN + .1, (.72, 1.55), P(lean=10, nk=14, nth=10, nkn=10, fth=-8, fkn=8), rh=(.54, 1.24, .84), lh=(.88, 1.28, .80), spear=(.05, 0, 1)); hd = V(he.J['head']); aft = []
        for i in range(5): q = T0 + .1 + .24 * i; aft += burst(tuple(hd + V((-.02, -.14, -.12))), t - q, (.1, -.2, -1), .35, RED, .4, 20 + i)
        aft += burst((.32, -.45, .05), t - S2, (.3, -.5, 1), 1.3, MUD, .45, 31); k = K(t, (T0, 0), (25.3, 1)); return dict(cam=((mix(-.75, -.30, k), mix(-2.6, -2.45, k), mix(.30, .55, k)), (mix(.30, .05, k), .1, mix(.66, 1.02, k)), mix(50, 48, k)), roll=mix(6, 0, k), shake=hitk(t, [(S2, .9)], .05, 9, 9), rain=.8, after=aft)
    return upd, N
# ------------------------------------------------------------------ the boy, the blade, the head
class Lord:
    """their commander: a head taller than anybody, horns, red cape, a blade as long as a man"""
    def __init__(s, N):
        c = N.c; w = copy.copy(N.w); ST = lambda n, v, b: battered(n, (v, v * .97, v * 1.02), 'steel', True, dirt=.3, blood=b); DK = (.040, .034, .036); w.cape = battered('lcape', (.050, .014, .018), rag=.5, glow=.3, dirt=.35, blood=.2); w.pad = ST('lpad', .13, .4); w.chain = battered('lchain', (.075, .072, .078), 'mail', True, (1, 1, .52), dirt=.2, blood=.5); w.mail = battered('lmail', (.085, .082, .09), 'mail', dirt=.2, blood=.3); w.skin = battered('lskin', (.10, .09, .095), 'skin', dirt=.3, blood=.3); w.hand = battered('lhand', (.12, .11, .115), 'skin', dirt=.3, blood=.9); w.head = battered('lhead', (.075, .068, .072), 'skin', dirt=.2, blood=.1); w.bskin = w.skin; w.tab = battered('ltab', DK, 'cloth', rag=.4, dirt=.35, blood=.4); w.fur = battered('lfur', (.46, .40, .31), 'fur', dirt=.5, blood=.2); w.greave = battered('lgrv', (.11, .105, .115), 'steel', dirt=.4, blood=.3); w.vamb = battered('lvam', (.11, .105, .115), 'steel', dirt=.3, blood=.6); w.trim = mat('ltrim', (.42, .36, .26), 0, .4); hm = ST('lst', .15, .5)
        for m, k in ((w.cape, 2.5), (w.pad, 9.), (w.chain, 8.), (w.mail, 7.), (w.skin, 9.), (w.hand, 9.), (w.head, 10.), (w.tab, 3.), (w.fur, 4.), (w.greave, 9.), (w.vamb, 9.), (hm, 9.)): sunrim(m, N.SUN, k, G3, .5)
        s.m = Leader(c, w, sc=1.38); s.m.h = helmet(c, hm, fid(), nose=True, mail=None); s.sw = obj(swordmesh(N.w.helm, w.trim, N.w.leath, 1.55), c, idx=fid()); bone = battered('horn', (.58, .50, .37), 'skin', dirt=.5, blood=.3); s.hn = obj(join([(*sweep([(0, sd * .155, .10, .050), (0, sd * .26, .13, .044), (0, sd * .34, .22, .032), (0, sd * .35, .36, .006)], n=4, seg=10), 0) for sd in (-1, 1)], 'horns', [bone]), c, idx=fid()); s.N = N
    def put(s, t, p, xy, yaw, rh, lh, blade, wind=(.5, .1, .15), rz=None, head=None):
        r, l = R_(yaw); q = {r + 'h': rh, l + 'h': lh}; J = s.m.put(p, xy, yaw, wind, t, nh=q['nh'], fh=q['fh'], rz=rz, L=1.5); hold(s.sw, J[r + 'h'], blade); on_head(s.m.h, J, 1.38, up=.02, k=1.05); s.m.h.matrix_world = s.m.h.matrix_world @ Matrix.Rotation(yaw, 4, 'Z'); s.hn.matrix_world = s.m.h.matrix_world.copy(); return J
    def cuthead(s, M):
        """the head and the helmet leave the body: M = where they are now (moves them from where the neck holds them)"""
        for o in (s.m.f.head, s.m.h, s.hn): o.matrix_world = M @ o.matrix_world
def melee(N, n=7, y0=3., seed=4):
    r = random.Random(seed); own = Mob(N, mesh10(N, False), [(-.9 - .62 * i + r.uniform(-.2, .2), y0 + .8 * j + r.uniform(-.2, .2)) for i in range(-1, n) for j in range(6)], 0., .5); foe = Mob(N, mesh10(N, True), [(.9 + .62 * i + r.uniform(-.2, .2), y0 + .8 * j + r.uniform(-.2, .2)) for i in range(-1, n) for j in range(6)], PI, .5, 2)
    def put(t, s):
        for mb in (own, foe):
            for o, x, y, f, k in mb.O: o.data = mb.M[int((t * 1.3 * k + f) * 10) % 10]; o.location = (x + mb.f[0] * .25 * math.sin(t * 7 + f * 9), y, .03 * abs(math.sin(t * 11 + f * 9))); o.rotation_euler = (0, .1, mb.yaw + .3 * math.sin(f * 30)); o.scale = (1.03 * k,) * 3
    return put
G0, GH, G1 = B(38), B(40), B(41); CUT = B(42); K1 = B(44)
Q0, Q1 = B(-11.05), B(-9.05)
def foe1(c, cam):
    """what the boy sees: the whole black army, before it their commander. He lifts the blade and lets it fall, and the sky goes dark with arrows"""
    N = place(True, hump=.30, n_men=0, host_y=4.6)(c, cam); lo = Lord(N); N.ld.cl.o.hide_render = True; noarrows(N, -3, 3, -4, 2.2); fr = light('AREA', (1.6, -3.4, 2.2), (0, 0, 1.6), 150, (1., .78, .58), 1.6, c); N.ld.put(P(), (0, -60), DN, (0, 0, 0), 0.)
    def upd(t):
        up = K(t, (Q0, .15), (B(-10), 1)); dn = K(t, (B(-9.62), 0), (B(-9.3), 1, 'i')); g = N.ground(0, 0) * .9; p = mix(P(lean=-2, nk=2, nth=12, nkn=6, fth=-12, fkn=6), P(lean=-9, nk=-6, nth=14, nkn=8, fth=-14, fkn=6), up); p = mix(p, P(lean=20, nk=-8, nth=40, nkn=40, fth=-28, fkn=10), dn); yaw = DN + .30; h = V((0, 0, 1.22 + g)); rh = (h + V((-.50, -.10, .25))).lerp(h + V((-.34, .0, 1.16)), up).lerp(h + V((-.30, -.66, .52)), dn); bl = V((-.25, -.45, -.85)).lerp(V((-.10, .05, 1)), up).lerp(V((-.10, -.94, .22)), dn); lo.put(t, p, (0, 0), yaw, tuple(rh), tuple(h + V((.48, -.10, .02))), tuple(bl), wind=(.55, .25, .15)); k = K(t, (Q0, 0), (Q1, 1)); return dict(cam=((mix(-.75, -.45, k), mix(-3.6, -3.0, k), mix(.50, .42, k)), (mix(.05, .0, k), .6, mix(1.75, 1.95, k)), 54), roll=mix(-3, 1, k), shake=hitk(t, [(B(-10), .7), (B(-9.3), .9)], .05, 7, 12), rain=.8, fire=0)
    return upd, N
def guard(c, cam):
    """behind his back the commander lifts the blade. The boy, who could not hold his spear at the start, throws himself in between"""
    N = place(True, hump=0., n_men=0, host_y=40.)(c, cam); he = Hero(N, False); A = stuck(N); lo = Lord(N); by = Boy(N); F = Foes(N, 1, 5); bg = melee(N); R = RUN(); noarrows(N, -3, 3, -2.4, 1.4); fr = light('AREA', (-.4, -3.6, 2.6), (.3, 0, 1.1), 190, (1., .82, .72), 1.6, c)
    def upd(t):
        w = warpt(t, [GH], .09); bg(t, t - G0); up = K(w, (G0, .15), (GH - .30, 1)); ap = K(w, (G0, 0), (GH - .55, 1, 'o')); dn = K(w, (GH - .15, 0), (GH, 1, 'i')); e = w - GH
        tn = K(w, (GH + .10, 0), (GH + .36, 1)); ya = PI if tn < .5 else 0.; p = mix(P(lean=30, nk=-6, nth=50, nkn=54, fth=-32, fkn=16), P(lean=14, nk=10, nth=34, nkn=40, fth=-26, fkn=26), tn); J = lr(he.ld.f.pose(p, (-.52, .10), ya, breath=.8), ya); h = V(J['hip'].tolist()); sd = -1 if ya else 1; he.put(t, ya, J=J, rh=h + V((.42 * sd, .16 * (1 if ya else -1), mix(.30, .05, tn))), lh=h + V((.05 * sd + .3 * tn, -.28 * (1 if ya else -1), .25)), sword=(.9 * sd, 0, mix(-.1, -.5, tn)), wind=(.6 * (1 - 2 * tn), .1, .25), L=1.2); pin(A, he.J, t, HA, ya)
        F.fly(0, w, G0 - .02, (-1.35, .05), 0., 3.2, 2.4)
        X = (mix(1.80, 1.34, ap) - .26 * dn, .12); wk = math.sin(ap * 2 * PI); pl = mix(P(lean=-10, nk=6, nth=26 * (1 - abs(wk)) + 30 * wk, nkn=20 + 20 * max(0, wk), fth=-24 * (1 - abs(wk)) - 30 * wk, fkn=12 + 20 * max(0, -wk)), P(lean=32, nk=-8, nth=50, nkn=52, fth=-34, fkn=12), dn); hz = 1.28; ang = mix(mix(1.2, 2.05 - .9, up), 3.45, dn); hh = V((X[0], X[1], hz)); hand = (hh + V((.12, -.16, 1.02))).lerp(hh + V((-.62, -.16, .18)), dn); bl = V((.55, -.05, .85)).lerp(V((-.05, -.05, 1)), up * .3).normalized() if dn <= 0 else V((math.cos(mix(1.05, 3.6, dn)), -.08, math.sin(mix(1.05, 3.6, dn)))); lo.put(t, pl, X, PI, tuple(hand), tuple(hand + V((.04, .16, -.16))), tuple(bl))
        jn = K(w, (GH - .56, 0), (GH - .05, 1, 'o'))
        if e < 0:      # he comes from the front left, arms wide
            bx, byy = mix(-1.6, .22, jn), mix(-1.5, -.22, jn); q = R.at(w - GH + .6, (0, 0), .45); q = shift(q, (bx - q['hip'][0], byy - q['hip'][1], 0)); pz = P(lean=mix(26, -4, ss(jn * 2 - 1)), nk=-10, nth=mix(50, 26, jn), nkn=mix(60, 20, jn), fth=mix(-36, -30, jn), fkn=mix(60, 12, jn)) if int((w - GH + .56) / .134) % 2 else P(lean=mix(26, -4, ss(jn * 2 - 1)), nk=-10, nth=mix(-36, 26, jn), nkn=mix(60, 20, jn), fth=mix(50, -30, jn), fkn=mix(60, 12, jn)); a = ss(jn * 1.6 - .5); by.put(t, 0., (bx, byy), pz, rh=(bx + .34, byy - .22, mix(.9, 1.20, a)), lh=(bx + .30, byy + .34, mix(.8, 1.16, a)), spear=(.15, 1, .05) if a > .4 else (.9, .2, .3), wind=(-.5, .1, .2), z=.10 * math.sin(PI * jn))
        else:
            s_ = e; T = .62; u = min(1, s_ / T); z = .66 + 2.3 * min(s_, T) - (2.3 * T + .66 - .17) / T ** 2 * min(s_, T) ** 2; x = .22 - 1.15 * u; y = -.22 - .75 * u; bd = math.sin(PI * min(1, u * 1.05)) if u < .95 else 0; p = P(lean=-88 * ss(u * 1.2), nk=36 * bd - 6, nth=mix(20, 87, ss(u * 1.5)) + 16 * bd, nkn=12 + 40 * bd, fth=mix(-20, 84, ss(u * 1.3)), fkn=8 + 40 * bd, nsh=60 * bd + 120 * ss((u - .4) / .6), nel=14, fsh=90 * bd + 110 * ss((u - .4) / .6), fel=14); by.s.put(p, (x, y), 0., (.3, .1, .3 * (1 - u)), t, rz=z); M = by.s.h.matrix_world; by.s.h.matrix_world = Matrix.Translation((-.9 * s_, -.6 * s_, .9 * s_ if s_ < .5 else .45)) @ M @ Matrix.Rotation(-5 * min(s_, .6), 4, 'Y') @ Matrix.Scale(1.22, 4); by.sh.hide_render = True; by.sp.hide_render = False; by.sp.matrix_world = Matrix.Translation((.5 + 1.6 * s_, -.2 + .5 * s_, max(.1, 1.2 + 2 * s_ - 4.9 * s_ * s_))) @ Matrix.Rotation(9 * min(s_, .7), 4, 'Y')
        P_ = (.34, -.30, .92); aft = burst(P_, e, (-.9, -.6, .8), 2.6, T=.7, seed=3) + burst(P_, e, (.5, -.8, .9), 1.8, T=.6, seed=7); aft += [lambda p: H.ink(p, V(P_), e, (-.8, -.3, .35), .75, 2, None, (126, 6, 9))] if 0 <= e < .42 else []; aft += [lambda p: sparks(p, P_, e, 60, 5, .35, (-.5, .6))] if 0 <= e < .35 else []; aft += [flashp(.20 * (1 - e / .07))] if 0 <= e < .07 else []
        k = K(t, (G0, 0), (GH, 1)); k2 = K(t, (GH + .08, 0), (G1, 1)); return dict(cam=((mix(.42, .30, k) - .55 * k2, mix(-5.1, -4.35, k) + .55 * k2, mix(.62, .50, k)), (mix(.42, .30, k) - .58 * k2, 0, mix(1.58, 1.45, k) - .42 * k2), mix(63, 59, k)), roll=mix(-3, 3, k) - 5 * k2, shake=hitk(t, [(GH, 2.4)], .05, 7, 12), rain=1., after=aft, fire=0)
    return upd, N
def kill(c, cam):
    """under the red sun: the commander swings, he goes under the blade, and on the beat the song dies the head comes off. It lands in front of us"""
    N = place(True, hump=0., n_men=0, host_y=30.)(c, cam); he = Hero(N, False); A = stuck(N); lo = Lord(N); noarrows(N, -5, 5, -4, 3); R = RUN(); fr = light('AREA', (-1.2, -3.6, 2.2), (.4, 0, 1.2), 70, (1., .74, .60), 1.4, c); r = random.Random(2)
    def upd(t):
        e = t - CUT; SL = lambda e: K(e, (0, 0), (.10, .012, 'l'), (.46, .15, 'l'), (.84, .70, 'i'), (1.08, .86, 'l')); q = SL(e) if e > 0 else e      # the world hangs after the cut, then falls
        w = t if e < 0 else CUT + q; sl = K(w, (G1 + .10, 0), (B(41.55), 1)); rs = K(w, (B(41.72), 0), (CUT, 1, 'i')); x = K(w, (G1, -1.65), (B(41.5), -.30, 'l'), (CUT, 1.18, 'l'), (CUT + .1, 1.60, 'o'), (CUT + .9, 1.85, 'o'))
        RN = R.at(w - G1, (0, 0), 0.); RN = shift(RN, (x - RN['hip'][0], -.34, 0)); SLD = P(lean=-24, nk=26, nth=96, nkn=58, fth=34, fkn=122); CU = P(lean=20, nk=-14, nth=52, nkn=40, fth=-40, fkn=12); p = mix(SLD, CU, rs); Jp = lr(he.ld.f.pose(p, (x, -.34), 0., breath=0), 0.); bl = ss(sl * 1.3); J = {k: RN[k] * (1 - bl) + np.array(Jp[k]) * bl for k in RN if k in Jp}; h = V(J['hip'].tolist())
        ca = mix(-2.5, .50, rs); ho = V((math.cos(ca) * .5 - .05, -.22, .42 + .5 * math.sin(ca))).lerp(V((.46, -.20, .88)), rs); he.put(t, 0., J=J, rh=h + ho, lh=h + V((-.10 - .2 * rs, .30, .20 + .2 * (1 - rs))), sword=(math.cos(mix(-2.6, .62, rs)), -.06, math.sin(mix(-2.6, .62, rs))), wind=(-.95, .1, .30 + .15 * rs), L=1.25); pin(A, he.J, t, HA, 0.)
        sw = K(w, (G1 + .12, 0), (B(41.55), 1), (B(41.7), 1)); X = (.72, .06); fa = K(e, (.50, 0), (.98, 1, 'i')) if e > 0 else 0; pl = mix(P(lean=-8, nk=4, nth=28, nkn=22, fth=-26, fkn=14), P(lean=34, nk=-4, nth=46, nkn=46, fth=-36, fkn=12), sw); pl = mix(pl, P(lean=30, nk=0, nth=70, nkn=124, fth=40, fkn=126), fa); hz = V((X[0], X[1], 1.26 - .62 * fa)); an = mix(.6, 3.3, sw); hand = hz + V((math.cos(mix(1., 3.1, sw)) * .60, -.18, mix(.95, .62, sw) - .7 * fa)); J2 = lo.put(t, pl, X, PI, tuple(hand), tuple(hand + V((.06, .16, -.10))), (math.cos(an), -.35 * math.sin(PI * sw) - .05, .12 + .5 * (1 - sw) - .9 * fa), wind=(.55, .1, .2))
        nk = V(J2['neck']); aft = []; M = None
        if e >= 0:
            hd = V(J2['head']); zz = hd.z + 3.3 * q - 8.9 * q * q; f = min(1, q / .70); tx = V((mix(hd.x, .78, f), mix(hd.y, -2.2, f), max(.17, zz if f < 1 else .17))); M = Matrix.Translation(tx) @ Matrix.Rotation(-6.4 * f, 4, V((.25, 1, .15)).normalized()) @ Matrix.Translation(-hd); lo.cuthead(M)
            aft += burst(tuple(nk + V((0, -.05, .06))), q * 2.2, (.3, -.2, 1.), 2.8, T=1.1, seed=3) + burst(tuple(nk), q * 2.2, (.9, -.3, .7), 2.4, T=1., seed=6) + burst(tuple(tx), q * 1.6, (-.2, 0, -.6), 1.2, T=1.1, seed=9)
            aft += [lambda p: H.ink(p, nk, q * 1.9, (.35, -.1, 1.), 1.25, 4, None, (126, 6, 9))] if e < .62 else []; aft += [lambda p: cut(p, (.70, -.30, 1.45), .75, 1.6, -60, 60, .9 * (1 - e / .32), 1.1, (255, 226, 214))] if e < .32 else []
            if e < .034: aft.append(negative)
            elif e < .17: aft.append(zoomblur(.25 * (1 - e / .17)))
        ln = CUT + .84; aft += burst((.78, -2.2, .06), t - ln, (0, -.4, 1), 2., MUD, .4, 14)
        if B(41.35) < t < B(41.75): aft.append(lambda p: cut(p, (.9, -.1, 1.75), .9, 1.95, 180 + 150 * (1 - sw), 180, .55 * math.sin(PI * (t - B(41.35)) / (.4 * BT)), .0, (255, 190, 170)))
        k = K(t, (G1, 0), (CUT, 1)); k2 = K(e, (0, 0), (1.05, 1)) if e > 0 else 0; zi = K(t, (B(41.40), 0), (B(41.80), 1, 'o'), (CUT + .05, 1), (CUT + .30, 0, 'o')); return dict(cam=((mix(-.35, .95, k) + .05 * k2, mix(-5.0, -4.5, k) - .1 * k2, mix(.62, .42, k) - .06 * k2), (mix(mix(-.35, .98, k) + .05 * k2, K(t, (B(41.4), .30), (B(41.7), .48), (CUT, .84)), zi), 0, mix(mix(1.5, 1.66, k) - .22 * k2, 1.50, zi)), mix(mix(56, 52, k), 36, zi)), roll=mix(-5, 4, k) - 4 * k2, shake=hitk(t, [(CUT, 2.6), (ln, 1.6)], .05, 7, 12), rain=.8, after=aft, fire=0)
    return upd, N
DU0, DH1, DH2, DU1 = B(11.6), B(12), B(13), B(13.6)
def duel(c, cam):
    """one man, seen clearly: the shield breaks his guard on beat 12, he reels, and on beat 13 the blade drives him into the mud"""
    N = place(True, hump=0., n_men=0, host_y=30.)(c, cam); he = Hero(N); F = Foes(N, 2, 3); m = F.m[1]; bg = melee(N, 6, 3.6, 9); noarrows(N, -3, 3, -3, 1.4); fr = light('AREA', (1.4, -3.4, 2.2), (.4, 0, 1.2), 150, (.86, .92, 1.), 1.4, c)
    keys = [(DU0, 's', -.95, PG, (-.25, .34, .25), (.30, -.20, .45), (-.5, .2, -.8), (1, -.2, .1)), (DH1 - .07, 's', -.35, PG, (-.30, .36, .30), (.16, -.20, .46), (-.6, .2, -.7), (1, -.1, .1)), (DH1, 'i', .02, PS, (-.28, .36, .35), (.60, -.10, .62), (-.6, .2, -.6), (1, 0, .2)), (DH1 + .16, 'o', .08, PB, (-.26, .28, .80), (.42, -.30, .50), (-.7, .1, .6), (.8, -.5, .2)), (DH2 - .13, 's', .16, PW, (-.16, .22, 1.10), (.10, -.38, .36), (-.72, 0, .75), (.5, -.9, .1)), (DH2, 'i', .46, PS, (.56, .06, .34), (-.16, -.38, .30), (.90, 0, -.10), (.3, -1, .1)), (DH2 + .12, 'o', .52, PF, (.44, .02, -.22), (-.2, -.38, .28), (.66, 0, -.78), (.3, -1, .1)), (DU1 + .1, 's', .56, PF, (.42, .02, -.20), (-.2, -.38, .28), (.66, 0, -.76), (.3, -1, .1))]
    def upd(t):
        w = warpt(t, [DH1, DH2], .08); bg(t, 0); act(he, w, 0., (-.1, 0), keys, wind=(-.7, .1, .25)); e1, e2 = w - DH1, w - DH2; yaw = PI; F.hide(0)
        if e1 < 0: F.run(1, w, (.62 + 3.4 * -e1, .02), PI)
        elif e2 < 0:
            r1 = math.exp(-e1 * 4.5); bk = .34 * (1 - math.exp(-e1 * 6)); wob = math.sin(e1 * 11); X = (.66 + bk, .02); p = P(lean=-6 - 34 * r1 + 5 * wob, nk=-26 * r1 + 14 * (1 - r1), nth=30 - 10 * wob, nkn=22 + 20 * r1, fth=-22 + 8 * wob, fkn=24); hh = V((X[0], X[1], .95)); J = m.put(p, X, PI, (.4, .1, .3 * r1), t, nh=tuple(hh + V((.20 * r1 - .25, .40, .25 + .75 * r1))), fh=tuple(hh + V((.25 * r1 - .2, -.40, .1 + .95 * r1))), shield=(-.3, -.6, 1), spear=(.3, .3, 1)); F.arm_(1, J, R_(PI)[0], (.5, .2, .8))
        else:      # straight down into the mud
            u = min(1, e2 / .17); q = u ** 1.7; bo = .07 * math.sin(PI * max(0, min(1, (e2 - .17) / .16))); p = P(lean=mix(-4, -86, q), nk=mix(20, -8, q), nth=mix(40, 84, q) + 30 * math.exp(-max(0, e2 - .17) * 9) * (u >= 1), nkn=mix(40, 20, q), fth=mix(-10, 82, q) + 20 * math.exp(-max(0, e2 - .17) * 9) * (u >= 1), fkn=mix(40, 14, q), nsh=mix(30, 150, q), nel=20, fsh=mix(20, 170, q), fel=20); J = m.put(p, (1.0 + .22 * q, -.04), PI, (.2, .1, .2), t, rz=mix(.86, .19, q) + bo, shield=(0, -.2, 1), spear=(.4, .2, .1)); F.arm_(1, J, R_(PI)[0], (.9, .3, .05))
        P1, P2 = (.50, -.28, 1.35), (1.0, -.25, .95); aft = [lambda p: sparks(p, P1, e_1, 90, 5, .42, (.5, .5))] if 0 <= (e_1 := t - DH1) < .42 else []; aft += burst(P2, t - DH2, (.7, -.5, .9), 2.2, T=.6, seed=3) + burst((1.25, -.25, .06), t - DH2 - .17, (.2, -.5, 1.2), 2.8, MUD, .5, 6) + burst((1.7, -.2, .06), t - DH2 - .17, (.9, -.4, 1.), 2., MUD, .5, 8); aft += [lambda p: cut(p, (.45, -.2, 1.35), .8, 1.45, 100, -20, .8 * (1 - (t - DH2) / .18), .0)] if 0 <= t - DH2 < 0 else []
        if 0 <= t - DH2 < .034: aft.append(flashp(.18))
        k = K(t, (DU0, 0), (DH1, 1)); k2 = K(t, (DH2 - .15, 0), (DH2 + .1, 1)); return dict(cam=((mix(.35, .75, k) + .1 * k2, mix(-4.1, -3.3, k) + .1 * k2, mix(.75, .62, k) - .22 * k2), (mix(.0, .48, k) + .12 * k2, 0, mix(1.4, 1.34, k) - .26 * k2), 54), roll=mix(5, -2, k) - 4 * k2, shake=hitk(t, [(DH1, 1.7), (DH2, 1.5), (DH2 + .17, 1.6)], .05, 8, 13), rain=1.1, after=aft, fire=0)
    return upd, N
FL0, FL1, BO1 = K1, B(46.25), B(46.25) + 2.1; DF, DB, DC = FL0 - B(41), FL1 - 37.1, BO1 - 39.3      # flag, boss, cape: when they come, against film2
END = BO1 + 3.75
SHOTS2 = [(B(4), B(8), weight(late(fight1, D_), (B(5), B(6), B(7)))), (B(8), DU0, weight(late(fight2, D_), (B(9), B(10), B(11)))), (DU0, DU1, weight(duel, (DH1, DH2))), (B(13.6), B(17) - .034, weight(fight3, (B(14), B(15)))), (B(17) - .034, RI, fallA), (RI, 29.05, scream), (29.05, B(32), ramp(flood, 29.05, B(32), 1, .5)), (B(32), B(34), wedge), (B(34), B(36), weight(wave, (B(35),))), (B(36), B(38), weight(crash, (B(37),))), (G0, G1, guard), (G1, K1, kill), (FL0, FL1, weight(late(banner, DF), (B(45),))), (FL1, BO1, late(ending1, DB)), (BO1, END, late(ending2, DC))]
