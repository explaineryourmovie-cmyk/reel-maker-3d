"""GET UP! the ring fight, rough moving draft: 13.35-23.0 (the drop fight) and 32.5-37.5 (the comeback). Every shot has its own camera.
python fight.py OUT_DIR rs spp first last step [i/n]   frames are numbered by reel time * 30, so 411 = 0:13.7
state(t) = pure numbers for both men (who, where, lean, fists), render() only puts them on the figures."""
import look, stickfig
FANS = []; _fan = look.fan
def _rec(*a, **k): r = _fan(*a, **k); FANS.append(r); return r
look.fan = _rec
from look import *
from bloodkit import Blood3D, Cut
import animefx as ax, hitfx as hf
E = dict(h=1.0, g=GSC)
def arm_ik(a, tgt, l1, l2, f, sd, bend, out=None):
    """elbow always hangs down, a little out and back. The kit's version flips the elbow over when a fist passes over the shoulder: that popped for one frame"""
    d = V(tgt) - a; L = max(1e-4, min(d.length, (l1 + l2) * .995)); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); q = math.sqrt(max(0, l1 * l1 - x * x)); po = V((0, 0, -1)) + (out if out is not None else sd * 0) * 1.0 - f * .15; n = po - u * po.dot(u); n = n.normalized() if n.length > 1e-3 else -f
    return a + u * x + n * q, a + u * L
stickfig.ik = arm_ik
def q3(*a): return V(a)
def imp(t, t0, a, up=.05, d=5.):
    """a hit going through a body: there in 1-2 frames, then it dies away"""
    q = t - t0; return 0. if q < 0 else a * (q / up if q < up else math.exp(-(q - up) * d))
def tors(b, w):
    s, sc = b['s'], E[w]; hip = V((b['x'], b['y'], RH + b['z'])); f = V((s, 0, 0)); u = V((0, 0, 1)); L = b['lean'] * D; n = hip + (f * math.sin(L) + u * math.cos(L)) * .52 * sc; a = L + b['nk'] * D
    return hip, n, n + (f * math.sin(a) + u * math.cos(a)) * .2 * sc
def H_(t, k, at_, load=.30, hold=.10, rec=.30, big=1., cock=None, arc=(0, 0, 0)): return dict(t=t, k=k, at=at_, load=load, hold=hold, rec=rec, big=big, cock=cock, arc=arc)
def phase(t, h): return K(t, (h['t'] - h['load'], 0.), (h['t'] - .10, -1., 'o'), (h['t'], 1., 'i'), (h['t'] + h['hold'], 1.), (h['t'] + h['hold'] + h['rec'], 0.))
_ft = {}
def feet(key, xf, t0, t1, offs, t, thr, h):
    if key not in _ft: _ft[key] = autostep(xf, t0, t1 + .4, offs, .20, thr)
    F = _ft[key]; return FT(F[0], t, h), FT(F[1], t, h)
def man(w, t, sh, X, Z, L, N, y=0., s=None, hits=(), feet_=None, guard=(.27, -.06), drop=0., wide=.12, extra=None, st=.24, fx=None):
    """X Z L N = key lists or functions for hip x, hip height, lean, neck. returns the state before the arms"""
    sc = E[w]; s = s if s is not None else (1 if w == 'h' else -1); f = lambda k: k(t) if callable(k) else K(t, *k); xf = (lambda r: X(r)) if callable(X) else (lambda r: K(r, *X)); x, z, l, n = xf(t), f(Z), f(L), f(N); tw = 0.
    for h in hits:
        a = phase(t, h); b = h['big']; ld, dv = max(0, -a), max(0, a); tw += a * 46 * b * (1 if h['k'] == 'n' else -1); l += -8 * ld * b + 9 * dv * b; z -= .055 * ld * b * sc; x += s * (-.07 * ld + .10 * dv) * b * sc
    z += .012 * sc * math.sin(t * 9)
    b = dict(w=w, s=s, sc=sc, x=x, y=y, z=z, lean=l, nk=n, tw=max(-80, min(80, tw)), hits=hits, guard=guard, drop=drop, wide=wide, t=t)
    nf, ff = feet_ if feet_ else feet((w, sh), xf, SH[sh][0], SH[sh][1], (s * st * sc, -s * st * sc), t, .13 * sc, .07 * sc)
    b['nf'], b['ff'] = nf, ff
    if fx: b.update(fx)
    return b
def arms(b, o):
    """fists: guard in front of the chin, pulled back, shot through the target, back"""
    w, s, sc, t = b['w'], b['s'], b['sc'], b['t']; hip, n, hd = tors(b, w)
    for k, sy in (('n', -1), ('f', 1)):
        if k + 'h' in b: continue
        g, dz = b['guard']; p = hd + V((s * (max(g, .27) if k == 'n' else max(g, .27) - .02) * sc, sy * b['wide'] * sc, (dz - b['drop'] + .012 * math.sin(t * 9 + sy)) * sc)); 
        for h in b['hits']:
            if h['k'] != k: continue
            a = phase(t, h)
            if a == 0: continue
            c = p + V((-s * .34 * sc * h['big'], sy * .10 * sc, -.10 * sc)) if h['cock'] is None else n + V((s * h['cock'][0] * sc, sy * h['cock'][1] * sc, h['cock'][2] * sc)); T = V(h['at'](o, b, max(t, h['t']))); 
            if t < h['t'] - .10: p = p.lerp(c, -a)
            elif t < h['t']: u = (a + 1) / 2; p = c.lerp(T, u) + V(h['arc']) * sc * math.sin(PI * u)
            else: p = p.lerp(T, a)
        q = p - hd; m = (.155 + .108) * sc
        if q.length < m: p = hd + q.normalized() * m   # a fist never sinks into his own head
        sh_ = n - V((0, 0, .06 * sc)) + V((0, sy * .08 * sc, 0)); q = p - sh_; b[k + 'h'] = sh_ + q * min(1., .56 * sc / max(q.length, 1e-6))
    return b
# where a fist goes: (other man, me, time) -> world point of the fist
def head_(dx=0., dz=0., deep=.03, y=-.05): return lambda o, b, t: tors(o, o['w'])[2] + V((-b['s'] * (.155 * o['sc'] + .115 * b['sc'] - deep) + dx, y, dz))
def body_(u=.5, deep=.10, y=-.05): return lambda o, b, t: (lambda a: a[0].lerp(a[1], u) + V((-b['s'] * (.135 * o['sc'] * (1.2 if o['w'] == 'g' else 1) + .10 * b['sc'] - deep), y, 0)))(tors(o, o['w']))
def at_(p): return lambda o, b, t: V(p)
# ---------------------------------------------------------------- the shots: (from, to, slow motion table [(film time, acting time)])
SH = {'glove': (13.35, 14.6), 'lift': (14.6, 15.6), 'ribs': (15.6, 17.0), 'elbow': (17.0, 17.6), 'ropes': (17.6, 18.8), 'mom': (18.8, 20.0), 'drive': (20.0, 21.5), 'knee': (21.5, 22.0), 'kill': (22.0, 23.0),
      'inside': (32.5, 33.5), 'ribs2': (33.5, 34.1), 'jaw': (34.1, 35.3), 'fall': (35.3, 37.5)}
WARP = {'glove': [(13.35, 13.35), (13.7, 13.7), (13.80, 13.725), (14.6, 14.6)], 'lift': [(14.6, 14.6), (14.866667, 14.866667), (14.95, 14.89), (15.35, 15.12), (15.6, 15.45)], 'elbow': [(17., 17.), (17.233333, 17.233333), (17.3, 17.25), (17.6, 17.40)],
        'kill': [(22., 22.), (674 / 30, 674 / 30), (22.56, 22.485), (23., 22.98)], 'jaw': [(34.1, 34.1), (34.5, 34.5), (34.6, 34.51), (35.3, 34.86)]}
def act(sh, t):
    W_ = WARP.get(sh)
    if not W_: return t
    for (a, u), (b, v) in zip(W_, W_[1:]):
        if t <= b: return u + (v - u) * (t - a) / (b - a)
    return W_[-1][1]
def shot_at(t): return next((n for n, (a, b) in SH.items() if a - 1e-4 <= t < b - 1e-4), None)
def st_glove(t):
    c = 13.7; hh = [H_(c, 'n', head_(dz=-.05, deep=.12), load=.35, hold=.12, rec=.35, big=1.25, cock=(-.55, .16, .02))]
    g = man('g', t, 'glove', [(13, .62), (c, .62), (c + .07, .74, 'o'), (14.3, .66)], [(13, 1.10), (c, 1.10), (14.0, 1.14)], [(13, 12.), (c, 12.), (c + .06, -6., 'o'), (13.95, -8.), (14.42, 14.)], [(13, 4.), (c, 4.), (c + .06, -58., 'o'), (13.98, -50.), (14.42, 18.)], guard=(.30, -.42), y=.15)
    h = man('h', t, 'glove', [(13.35, -1.05), (13.6, -.62, 'i'), (c, -.34, 'l'), (13.95, -.42), (14.4, -.62)], [(13.35, .74), (13.5, .60), (c, 1.10, 'o'), (13.92, .70, 'i'), (14.1, .80)], [(13.35, 12.), (c, 20.), (14.1, 4.)], [(13.35, -8.), (c, -22.), (14.4, -30.)], hits=hh, y=-.13)
    if 13.52 < t < 13.92: u = K(t, (13.52, 0.), (13.6, 1.), (13.84, 1.), (13.92, 0.)); h['nf'] = (h['x'] + .10, (h['z'] - .78) * u + .10 * u); h['ff'] = (h['x'] - .42, max(0, h['z'] - .62) * u)
    return h, g
def st_lift(t):
    c = 14.866667; up = [(14.6, .76), (c, .74), (c + .05, .95, 'l'), (15.02, 1.30, 'o'), (15.14, 1.30), (15.36, .55, 'i'), (15.45, .50)]
    g = man('g', t, 'lift', [(14.6, .62), (c, .52), (15.45, .55)], [(14.6, 1.05), (14.75, .86), (c, .98), (15.0, 1.16)], [(14.6, 22.), (c, 30.), (15.0, 12.), (15.45, 10.)], [(14.6, -8.), (15.45, 4.)], hits=[H_(c, 'n', body_(.42, .15, -.06), load=.27, hold=.16, rec=.14, big=1.25, cock=(-.35, .22, -.62), arc=(0, 0, -.12))], guard=(.27, -.05), y=.17)
    h = man('h', t, 'lift', [(14.6, -.30), (c, -.24), (c + .05, -.30, 'l'), (15.10, -.44), (15.30, -1.06)], up, [(14.6, 6.), (c, 4.), (c + .06, 34., 'o'), (15.12, 40.), (15.4, 40.)], [(14.6, 4.), (c, 4.), (c + .07, 16., 'o'), (15.45, 20.)], guard=(.27, -.05), y=-.15)
    a = K(t, (c, 0.), (c + .06, 1.), (15.22, 1.), (15.34, 0.))
    if a > 0:
        d = K(t, (c, 0.), (15.1, 1.)); z = max(0, h['z'] - .70); h['nf'] = (h['x'] - .10 - .30 * d, z + .02 * a); h['ff'] = (h['x'] - .24 - .34 * d, z * .92 + .05 * a); n = tors(h, 'h')[1]; h['nh'] = n + V((.36, -.22, -.34 + .10 * d)); h['fh'] = n + V((.40, .22, -.30 + .06 * d))
    else: h['nf'], h['ff'] = (-.20, 0.) if t < c else (-.58, 0.), (-.60, 0.) if t < c else (-1.12, 0.)
    return h, g
def st_ribs(t):
    T = (15.866667, 16.2, 16.566667); bend = lambda r: 10 + sum(K(r, (q, 0.), (q + .06, 1.25 * k, 'o'), (q + .30, k)) for q, k in zip(T, (9, 13, 20)))
    g = man('g', t, 'ribs', lambda r: .52 + sum(K(r, (q, 0.), (q + .07, .07, 'o')) for q in T), lambda r: 1.10 - sum(K(r, (q, 0.), (q + .08, .05, 'o')) for q in T), bend, lambda r: 6 + sum(imp(r, q, 16, .05, 4) for q in T), guard=(.27, .02), st=.26, y=.20)
    h = man('h', t, 'ribs', [(15.6, -.36), (15.85, -.22), (16.56, -.10), (17, -.12)], [(15.6, .66), (16.3, .68), (16.56, .74), (17., .72)], [(15.6, 24.), (17., 20.)], [(15.6, -10.), (17., -14.)], hits=[H_(T[0], 'n', body_(.12, .22, -.10), .22, .08, .16, 1.0), H_(T[1], 'f', body_(.16, .17, .0), .26, .08, .16, 1.0), H_(T[2], 'n', body_(.20, .20, -.12), .28, .14, .25, 1.35)], y=-.14)
    return h, g
def st_elbow(t):
    c = 17.233333; a = K(t, (17., 0.), (17.12, -1., 'o'), (c, 1., 'i'), (17.25, .5), (17.42, -.1))
    g = man('g', t, 'elbow', [(17., .62), (c, .27), (17.6, .34)], [(17., .98), (c, .93)], [(17., 34.), (c, 24.), (17.6, 14.)], [(17., 0.), (17.6, 4.)], y=-.17, guard=(.24, -.1), fx=dict(tw=-a * 48)); g['fk'] = dict(fsh=62 + 26 * a, fel=100); g['nh'] = tors(g, 'g')[1].lerp(tors(g, 'g')[0], .75) + V((.34, -.34, -.30))
    h = man('h', t, 'elbow', [(17., -.54), (c, -.37), (c + .02, -.66, 'o'), (17.6, -.76)], [(17., .78), (c, .78), (17.3, .70)], [(17., 8.), (c, 8.), (c + .05, -14., 'o'), (17.31, -2.)], [(17., 0.), (c, 0.), (c + .05, -40., 'o'), (17.31, 2.)], guard=(.27, -.20), drop=K(t, (c, 0.), (c + .1, .25)))
    return h, g
F30 = lambda *n: tuple(q / 30 for q in n)   # hits lie exactly on a picture, or the contact falls between two frames and the glove is never seen on him
RT5 = F30(532, 538, 544, 550, 557)
def st_ropes(t):
    dp = K(t, (17.9, 0.), (18.5, .46), (18.8, .60)); sg = [1, 1, 1, 1, 1.4]
    push = sum(imp(t, q, .10 * k, .05, 9) for q, k in zip(RT5, sg)); hd = lambda dz: (lambda o, b, tt: tors(o, 'h')[2] + V((.25, -.03, dz)))
    h = man('h', t, 'ropes', lambda r: -1.80 - sum(imp(r, q, .10 * k, .05, 9) for q, k in zip(RT5, sg)), lambda r: .74 - .16 * K(r, (17.7, 0.), (18.7, 1.)) - sum(imp(r, q, .04, .05, 9) for q in RT5), lambda r: -8 + K(r, (17.8, 0.), (18.5, 12.)) - sum(imp(r, q, 9 * k, .05, 8) for q, k in zip(RT5, sg)), lambda r: 20 - K(r, (18.56, 0.), (18.62, 62.), (18.8, 44.)) - sum(imp(r, q, 10, .04, 9) for q in RT5[:4]), y=.18, guard=(.24, .02), drop=dp, feet_=((-1.48, 0.), (-1.92, 0.)))
    g = man('g', t, 'ropes', [(17.6, -.60), (18.6, -.68)], [(17.6, 1.10), (18.8, 1.04)], [(17.6, 20.), (18.8, 26.)], [(17.6, 6.), (18.8, 4.)], y=.44, hits=[H_(q, k, hd(-.02 if i < 4 else .0), .24, .05, .17, b, cock=(-.08, .40, .30), arc=(0, 0, .12)) for i, (q, k, b) in enumerate(zip(RT5, 'nfnfn', sg))])
    h['push'] = push; return h, g
T7 = F30(604, 611, 618, 625, 632, 640)
def st_drive(t):
    X = lambda r: K(r, (20., -.85), (21.5, 1.30, 'l')) + sum(imp(r, q, .07, .04, 8) for q in T7)
    g = man('g', t, 'drive', X, lambda r: 1.00 - .06 * K(r, (20., 0.), (21.4, 1.)) - sum(imp(r, q, .04, .06, 8) for q in T7), lambda r: 17 - sum(imp(r, q, 13, .06, 9) for q in T7), lambda r: 6 - sum(imp(r, q, 24, .06, 9) for q in T7), y=.70, wide=.34, guard=(.27, -.30), drop=.1 + sum(imp(t, q, .14, .06, 8) for q in T7), st=.28)
    h = man('h', t, 'drive', lambda r: K(r, (20., -1.46), (21.5, .69, 'l')), [(20., .80), (21.5, .80)], [(20., 20.), (21.5, 20.)], [(20., -10.), (21.5, -10.)], y=.42, hits=[H_(q, 'nf'[i % 2], head_(dz=-.03, deep=.13, y=-.10 if i % 2 == 0 else .10), .20, .04, .16, 1.15) for i, q in enumerate(T7)])
    return h, g
def st_knee(t):
    c = 21.666667; u = K(t, (21.5, 0.), (c, 1., 'i')); x = K(t, (21.5, 1.18), (c, 1.28)); z = K(t, (21.5, 1.04), (c, .67, 'i'), (21.74, .63), (21.85, .68), (22., .67))
    g = man('g', t, 'knee', lambda r: x, lambda r: z, [(21.5, -4.), (c, 24.), (21.76, 38.), (22., 30.)], [(21.5, -18.), (c, 10.), (21.76, 34.), (22., 26.)], y=.35, guard=(.30, -.9), drop=.3, feet_=((x + .10 + .62 * u, .10 * u), (.84, 0.)))
    n = tors(g, 'g')[1]; g['fh'] = V((x - .30, .55, RH + .80 + .2 * (1 - u))); g['nh'] = n + V((-.26, -.36, -.62))
    h = man('h', t, 'knee', [(21.5, -.14), (22., -.10)], [(21.5, .78)], [(21.5, 14.), (22., 6.)], [(21.5, 0.)], y=.35)
    return h, g
CK = 674 / 30; YK = -.40
def st_kill(t):
    kt = lambda o, b, tt: tors(o, 'h')[2] + V((.30 - .10, -.02, -.02)) if tt <= CK + .001 else V((-1.62, -.62, RH + 1.30)) if False else V((-1.45, -.70, RH + 1.38))
    hf_ = H_(CK, 'f', lambda o, b, tt: (tors(o, 'h')[2] + V((.245, .03, -.03)) if t <= CK + .002 else V((-.88, YK - .02, RH + 1.42))).lerp(V((-1.02, YK - .26, RH + 1.18)), K(t, (CK, 0.), (CK + .12, 1., 'o'))), load=.60, hold=.16, rec=.5, big=1.35, cock=(-.80, .20, .22), arc=(0, .10, .06))
    g = man('g', t, 'kill', [(22., .22), (CK - .12, .14), (CK, -.06, 'i'), (CK + .12, -.12, 'o'), (23., .04)], [(22., .74), (22.32, 1.12), (CK, 1.06), (23., 1.16)], [(22., 26.), (22.32, 0.), (CK, 22., 'i'), (CK + .12, 26., 'o'), (23., 6.)], [(22., 6.), (23., 6.)], y=YK + .34, hits=[hf_], guard=(.25, -.08), st=.27)
    d = CK + .02
    h = man('h', t, 'kill', [(22., -1.06), (CK, -1.12), (d + .10, -1.22, 'o'), (d + .30, -1.42), (23., -1.44)], [(22., .78), (CK, .77), (d + .06, .74), (d + .25, .24, 'i'), (d + .40, .15), (23., .115)], [(22., 10.), (CK, 6.), (d + .05, -10., 'o'), (d + .20, -4.), (d + .42, -93., 'i'), (d + .47, -85., 'o'), (23., -89., 'i')], [(22., 0.), (CK, 0.), (d + .05, -44., 'o'), (d + .22, 30.), (d + .40, 14.), (d + .44, -14.), (23., -4.)], y=YK, guard=(.27, -.05), feet_=((-.90, 0.), (-1.26, 0.)))
    if t > d + .04: k = K(t, (d + .04, 0.), (d + .22, 1.)); k2 = K(t, (d + .24, 0.), (d + .46, 1.)); h['ff'] = (-1.26 + .50 * k, .07 * math.sin(PI * k)); h['nf'] = (-.90 + .20 * k2, .06 * math.sin(PI * k2))
    if t > d:
        hip, n, hd = tors(h, 'h'); k = K(t, (d, 0.), (d + .10, 1.)); G_ = lambda s_, a, zz: (n.lerp(hip, .75) + V((a, s_ * .24, zz))); fl = K(t, (d + .25, 0.), (d + .44, 1.))
        for kk, s_ in (('nh', -1), ('fh', 1)): p0 = tors({**h, 'lean': 6., 'nk': 0.}, 'h')[2] + V((.24, s_ * .1, -.06)); p1 = G_(s_, .05, -.12).lerp(V((n.x - (.30 if s_ < 0 else -.12), n.y + s_ * .38, RH + .075)), fl); h[kk] = p0.lerp(p1, k); h[kk].z = max(h[kk].z, RH + .075)
    return h, g
def st_inside(t):
    c = 32.98; far = H_(c, 'f', at_((-1.05, .10, RH + 1.46)), load=.48, hold=.10, rec=.42, big=1.4, cock=(-.78, .34, .20), arc=(0, .16, .05))
    g = man('g', t, 'inside', [(32.5, .55), (c, .28), (33.5, .10)], [(32.5, 1.14), (c, 1.02), (33.5, 1.02)], [(32.5, 4.), (c, 24., 'i'), (33.12, 34.), (33.5, 26.)], [(32.5, 4.), (33.5, 10.)], hits=[far], guard=(.26, -.10), st=.27)
    h = man('h', t, 'inside', [(32.5, -.98), (32.78, -.95), (33.1, -.40), (33.5, -.30)], [(32.5, .80), (32.80, .72), (c, .48), (33.14, .50), (33.5, .62)], [(32.5, 4.), (32.8, 14.), (c, 50.), (33.14, 46.), (33.5, 24.)], [(32.5, 0.), (c, -26.), (33.5, -16.)], y=K(t, (32.8, 0.), (33.1, -.20)), guard=(.25, -.04))
    return h, g
T2 = (33.68, 33.93)
def st_ribs2(t):
    g = man('g', t, 'ribs2', lambda r: -.55 - sum(K(r, (q, 0.), (q + .07, .06, 'o')) for q in T2), lambda r: 1.04 - sum(K(r, (q, 0.), (q + .07, .05, 'o')) for q in T2), lambda r: 20 + sum(K(r, (q, 0.), (q + .06, 14., 'o'), (q + .25, 10.)) for q in T2), lambda r: 6 + sum(imp(r, q, 20, .05, 4) for q in T2), s=1, y=-.3, guard=(.26, -.12), drop=.1)
    h = man('h', t, 'ribs2', [(33.5, .28), (34.1, .16)], [(33.5, .62), (34.1, .64)], [(33.5, 26.), (34.1, 22.)], [(33.5, -12.)], s=-1, y=-.3, hits=[H_(T2[0], 'n', body_(.42, .19, -.10), .20, .06, .14, 1.2), H_(T2[1], 'f', body_(.46, .19, .02), .22, .08, .16, 1.3)])
    return h, g
CJ = 34.5
def st_jaw(t):
    g = man('g', t, 'jaw', [(34.1, -.62), (CJ, -.60), (CJ + .10, -.68, 'o'), (34.86, -.86)], [(34.1, .94), (CJ, .94), (CJ + .12, 1.22, 'o'), (34.86, 1.20)], [(34.1, 40.), (CJ, 38.), (CJ + .08, 0., 'o'), (34.86, -26.)], [(34.1, 14.), (CJ, 6.), (CJ + .05, -72., 'o'), (34.86, -52.)], s=1, y=-.3, guard=(.20, -.45), drop=K(t, (CJ, 0.), (CJ + .15, -.35)), feet_=((-.24, .10 * K(t, (CJ, 0.), (CJ + .14, 1.))), (-1.02, 0.)))
    h = man('h', t, 'jaw', [(34.1, .20), (34.36, .16), (CJ, .06), (34.86, .04)], [(34.1, .62), (34.36, .46), (CJ, .80, 'i'), (CJ + .07, .93, 'o'), (34.86, .88)], [(34.1, 26.), (34.36, 38.), (CJ, 8.), (CJ + .08, -14., 'o'), (34.86, -10.)], [(34.1, -8.), (CJ, -12.), (34.86, -20.)], s=-1, y=-.3, hits=[H_(CJ, 'n', lambda o, b, tt: tors(o, 'g')[2] + V((.05, -.03, -.30)) if t <= CJ + .012 else V((-.12, -.36, RH + 1.32)).lerp(V((-.10, -.34, RH + 1.92)), K(t, (CJ, 0.), (CJ + .13, 1., 'o'))), load=.38, hold=.6, big=1.2, cock=(-.18, .20, -.72), arc=(.10, 0, -.06))], feet_=((-.20, 0.), (.34, .06 * K(t, (CJ - .05, 0.), (CJ + .1, 1.)))))
    return h, g
CF = 36.10
def st_fall(t):
    g = man('g', t, 'fall', [(35.3, -.62), (35.7, -.74), (CF, -.62)], [(35.3, 1.20), (35.62, 1.12), (CF - .1, .42, 'i'), (CF, .17, 'l'), (CF + .09, .25, 'o'), (CF + .2, .17, 'i')], [(35.3, -20.), (35.65, -30.), (CF, -92., 'i'), (CF + .10, -82., 'o'), (CF + .24, -89., 'i')], [(35.3, -48.), (35.8, -20.), (CF, 6.), (CF + .05, -14.), (CF + .16, 4.), (CF + .3, -2.)], s=1, y=-.35, feet_=(( K(t, (35.3, -.24), (35.7, -.16), (CF, .56, 'i')), K(t, (35.3, .10), (35.75, .02), (CF - .1, .34), (CF, .20), (CF + .16, 0., 'i'))), (K(t, (35.3, -1.02), (35.7, -.70), (CF, .50, 'i')), K(t, (35.7, 0.), (CF - .1, .16), (CF + .06, 0.)))))
    hip, n, hd = tors(g, 'g'); k = K(t, (35.5, 0.), (CF - .02, 1.), ); b = imp(t, CF, .12, .06, 10)
    for kk, s_ in (('nh', -1), ('fh', 1)): g[kk] = (n + V((.10, s_ * .62, .30))).lerp(V((n.x - .28, n.y + s_ * .62, RH + .10 + b)), k); g[kk].z = max(g[kk].z, RH + .10)
    h = man('h', t, 'fall', [(35.3, .30), (36.2, .42)], [(35.3, .84), (35.8, .78), (CF + .02, .78), (CF + .09, .74), (36.6, .78)], [(35.3, -6.), (35.9, 8.), (37.5, 12.)], [(35.3, -14.), (36., 8.), (37.5, 14.)], s=-1, y=-.1, guard=(.30, -.20), drop=K(t, (35.5, -.25), (36., .1), (36.6, .62)))
    br = .010 * math.sin((t - 36) * 7) * (t > 36.2); h['z'] += br; return h, g
ST = {k[3:]: v for k, v in list(globals().items()) if k.startswith('st_') and k[3:] in SH}
def state(sh, a):
    h, g = ST[sh](a); f0 = (dict(h), dict(g)); 
    hh, gn, gi = tors(h, 'h')[2], tors(g, 'g')[1], tors(g, 'g')[0]; u = max(0, min(1, (hh - gi).dot(gn - gi) / (gn - gi).length_squared)); c = gi.lerp(gn, u); o = max(.155 + .175 - (hh - c).length, .155 * (1 + GSC) + .01 - (hh - tors(g, 'g')[2]).length)
    if o > 0 and sh not in ('fall',): h['x'] -= h['s'] * o * 1.15; f0 = (dict(h), f0[1])   # two bodies never share a place: the lighter one gives way
    arms(h, f0[1]); arms(g, f0[0]); return h, g
def hands(sh, a, w, k): b = state(sh, a)[0 if w == 'h' else 1]; return b[k + 'h']
# ---------------------------------------------------------------- cameras: every hit its own
def shake(t, hits):
    x = y = 0.
    for i, (q, a) in enumerate(hits):
        if q <= t < q + .6: e = a * math.exp(-(t - q) * 9); x += e * math.sin((t - q) * 71 + i); y += e * math.cos((t - q) * 83 + 2 * i)
    return x, y
def camera(sh, t, h, g):
    hd, gd = tors(h, 'h')[2], tors(g, 'g')[2]; P_ = lambda *a: tuple(a)
    if sh == 'glove':
        f = h['nh']; a = f + V((-.92, -.34, .16)); b = V((-1.05, -.62, RH + 1.35)); u = K(t, (13.82, 0.), (14.35, 1.)); lo = a.lerp(b, u); tg = V((gd.x - .05, 0, RH + 1.98)).lerp(gd, u); return lo, tg, K(t, (13.35, 58.), (13.69, 50.), (13.74, 40.), (14.6, 36.)), K(t, (13.35, 8.), (13.8, -3.)), [(13.7, .05)]
    if sh == 'lift': return P_(-.85, -1.75, RH + .07), (-.20, 0, RH + K(t, (14.6, 1.05), (14.866667, 1.05), (15.1, 1.30), (15.6, .95))), 74., K(t, (14.6, -4.), (15.1, 7.)), [(14.866667, .06), (15.52, .03)]
    if sh == 'ribs': z = sum(imp(t, q, 5, .04, 9) for q in (15.866667, 16.2, 16.566667)); return P_(K(t, (15.6, -.25), (17., .05)), -1.95, RH + K(t, (15.6, .80), (17., .95))), (K(t, (15.6, .08), (17., .18)), 0, RH + K(t, (15.6, 1.30), (17., 1.18))), 54. - z, K(t, (15.6, 5.), (17., -6.)), [(15.866667, .02), (16.2, .025), (16.566667, .04)]
    if sh == 'elbow': u = K(t, (17.23, 0.), (17.38, 1.)); return V((-.10, -1.70, RH + 1.38)).lerp(hd + V((.62, -1.35, -.04)), u), V((-.12, 0, RH + 1.46)).lerp(hd, u), 46. - 8 * u, K(t, (17., 0.), (17.22, 0.), (17.3, -9.)), [(17.22, .03)]
    if sh == 'ropes': return P_(-3.35, -.50, RH + .28), (-1.45, .30, RH + 1.22), K(t, (17.6, 56.), (18.8, 47.)), -4., [(q, .03) for q in RT5]
    if sh == 'drive': m = K(t, (20., -1.2), (21.5, .95, 'l')); return P_(m - 2.35, .50, RH + 3.7), (m + .22, .55, RH + .55), 48., K(t, (20., -10.), (21.5, 12.)), [(q, .035) for q in T7]
    if sh == 'knee': return P_(.35, -2.1, RH + .10), (K(t, (21.5, .66), (22., .74)), .35, RH + .92), 62., 5., [(21.666667, .05)]
    if sh == 'kill': return P_(K(t, (22.4, -.90), (23., -1.12)), K(t, (22., -4.6), (23., -4.3)), RH + .72), (K(t, (22.4, -.90), (23., -1.12)), 0, RH + .92), 50., 0., [(22.95, .03)]
    if sh == 'inside': return P_(1.25, 1.95, RH + 1.95), (-.32, 0, RH + 1.12), K(t, (32.5, 58.), (33.5, 50.)), 6., []
    if sh == 'ribs2': z = sum(imp(t, q, 7, .04, 9) for q in T2); return P_(.55, -2.1, RH + .55), (-.22, -.3, RH + 1.15), 56. - z, -6., [(q, .035) for q in T2]
    if sh == 'jaw': u = K(t, (34.36, 0.), (34.6, 1.)); return P_(.05, -2.25, RH + .20), (-.28, -.3, RH + 1.0 + .45 * u), K(t, (34.1, 58.), (34.5, 66.), (35.3, 62.)), K(t, (34.1, -8.), (34.6, 8.)), [(CJ, .06)]
    return P_(-2.30, K(t, (35.3, -2.35), (37.5, -2.2)), RH + .14), (-.70, -.25, RH + K(t, (35.3, 1.08), (CF, .70), (37.5, .76))), 62., K(t, (35.3, 6.), (37.5, 0.)), [(CF, .10), (CF + .16, .03)]
# ---------------------------------------------------------------- build
def room(c):
    """0:18.8 mom at home: the open empty box, the open door, rain. Own little place far away from the ring"""
    old = set(c.objects); o = V((0, -60, 0)); wd = (.30, .19, .12); fl = mat('rfl', (.22, .13, .08)); wl = mat('rwl', (.30, .27, .24)); B_ = lambda p, s, m: box(tuple(o + V(p)), s, m, c)
    B_((0, 1, -.05), (6, 6, .1), fl); B_((-1.75, 2.6, 1.4), (3.1, .1, 2.8), wl); B_((2.2, 2.6, 1.4), (2.2, .1, 2.8), wl); B_((.45, 2.6, 2.45), (1.3, .1, .7), wl); B_((-2.2, 1, 1.4), (.1, 4, 2.8), wl); B_((.45, 5, -.06), (8, 5, .1), gloss('wetg', (.05, .07, .10), .08))
    d = B_((1.42, 2.95, 1.05), (.07, .8, 2.1), mat('rdoor', (.34, .10, .07))); tb = mat('rtab', wd); B_((-.55, -.35, .74), (1.3, .7, .06), tb); [B_((x, y, .36), (.07, .07, .72), tb) for x in (-1.1, 0.) for y in (-.6, -.1)]
    bx = mat('rbox', (.42, .27, .14)); q = (-.55, -.42, .79); B_(q, (.62, .42, .03), bx); [B_((q[0] + x, q[1] + y, .88), s, bx) for x, y, s in ((-.31, 0, (.03, .42, .2)), (.31, 0, (.03, .42, .2)), (0, .21, (.62, .03, .2)), (0, -.21, (.62, .03, .2)))]
    l = B_((-.55, -.05, 1.03), (.64, .03, .36), bx); l.rotation_euler = (-.35, 0, 0); light('AREA', tuple(o + V((-1.2, -.6, 2.6))), tuple(o + V((-.4, 0, .8))), 34, (1, .80, .60), .5, c); light('AREA', tuple(o + V((.5, 5.2, 3.6))), tuple(o + V((.45, 2.0, .5))), 260, (.45, .62, 1), 1.2, c)
    me = bpy.data.meshes.new('rain'); rn = random.Random(5); vs, fs = [], []
    for i in range(420): x, y, z, L, w = rn.uniform(-2, 3), rn.uniform(2.9, 6), rn.uniform(0, 3.2), rn.uniform(.18, .4), .004; k = len(vs); vs += [(x - w, y, z), (x + w, y, z), (x + w, y, z + L), (x - w, y, z + L)]; fs.append((k, k + 1, k + 2, k + 3))
    me.from_pydata(vs, [], fs); me.materials.append(mat('rainm', (.7, .8, 1), .55)); r = bpy.data.objects.new('rain', me); r.pass_index = 999; c.objects.link(r); r.location = o; r2 = bpy.data.objects.new('rain2', me); r2.pass_index = 999; c.objects.link(r2); m_ = mom(c, old=True); return o, m_, (r, r2), [q for q in c.objects if q not in old]
def left_ropes(c):
    """the ropes behind him can give: cut the stiff ones out of the ring, put soft ones in"""
    import bmesh
    for o in c.objects:
        if o.type == 'MESH' and o.pass_index in (43, 44, 45) and len(o.data.vertices) > 30 and not o.name.startswith('limb'):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -XR + .04 and v.co.y < YB - .04], context='VERTS'); bm.to_mesh(o.data); bm.free()
    m = [gloss('lrope%d' % k, q, .35, .02) for k, q in enumerate(((.10, .16, .50), (.72, .72, .74), (.62, .03, .05)))]; return [Limb(25, m[k], c, 60 + k) for k in range(3)]
def put_left(L, y0, dx):
    for k, l in enumerate(L):
        P_ = []; ya, yb = YF - .14, YB + .1
        for i in range(25): y = ya + (yb - ya) * i / 24; w = max(0, (y - ya) / (y0 - ya) if y < y0 else (yb - y) / (yb - y0)); w = w * w * (3 - 2 * w); P_.append((-XR - dx * w * (.75, 1., 1.)[k], y, RH + RZ[k] - .02 * math.sin(PI * i / 24)))
        l.put(P_, .023)
def dc_light(c, rg):
    """the DAD CALLING light: one hard white lamp over the ring, beams you can see, a blue rim from behind, almost nothing from the front"""
    L = rg['light']; L['key'].data.energy = 2100; L['key'].data.spot_size = 58 * D; L['fill'].data.energy = 20; L['l'].data.energy = 1100; L['r'].data.energy = 700; world((.10, .13, .26), .05); b = Batch(c, 40); ir = MATS['iron']; cy = .55; q0 = []
    for k, (x, y, tx, ty) in enumerate(((-1.75, cy + 1.6, -.5, .2), (1.75, cy + 1.6, 1.2, .2), (-1.75, -1.0, -.3, .1), (1.75, -1.0, 1.3, .3))):
        q = op.head_(c, b, (x, y, 5.6), (tx, ty, RH), WHT, 14 if k < 2 else 1, .15); q0.append(q); light('SPOT', q, (tx, ty, RH + .3), 380, WHT, .05, c, 52, .5); k < 2 and op.cone(c, q, V(q).lerp(V((tx, ty, RH)), .97), .10, .62, WHT, .05, 'beamdc')
    BL = (.3, .46, 1); op.lamps(c, b, [((-4.0, op.YS + .2, 8.1), (-2.6, 1.6, .8), BL, 700, 24, .08), ((4.1, op.YS + .2, 8.1), (2.9, 1.8, .8), BL, 700, 24, .08)]); b.done(); return q0
class Scene:
    def __init__(s, c):
        s.c = c; s.rg = ring(c); n_ = set(c.objects); s.lamp = dc_light(c, s.rg); s.dc = [o for o in c.objects if o not in n_]; s.left = left_ropes(c); s.h = Man(c, 'son', SON); s.g = giant(c, old=True); s.o, s.mom, s.rain, s.home = room(c); sk = gloss('sackm', (.30, .05, .04), .45, .05); s.sack = [Limb(3, sk, c, fid()), Limb(2, metal('chain', (.3, .3, .32), .3, .1), c, fid())]
        s.beam = [o for o in c.objects if any(m.material and 'ringbeam' in m.material.name for m in o.material_slots)] + [o for o in c.objects if o.type == 'MESH' and o.data.vertices and o.pass_index < 1000 and o.location.length < 1e-3 and min(v.co.z for v in o.data.vertices) > 5.0]
        wet, dk = gloss('bloodm', (.42, .008, .012), .12, .02), gloss('bloodd', (.34, .006, .010), .25, .01); bx = (-XR - .5, XR + .5, YF - .4, YB + .4)
        s.cut = Cut(c, wet, a=-.50, w=.0105); s.B = {}
        def B(n): s.B[n] = Blood3D(c, wet, RH, bx, dk); return s.B[n]
        b = B('elbow'); hh = tors(state('elbow', 17.233333)[0], 'h')[2]; b.burst(17.235, hh + V((.10, -.10, .06)), (-.35, -.8, .45), 46, 2.6, 3, .5, .016); b.done()
        b = B('ropes'); [b.burst(q, tors(state('ropes', q)[0], 'h')[2] + V((.1, -.05, 0)), (-.7, -.5, .5), 9, 2.4, i, .6, .014) for i, q in enumerate(RT5[2:])]; b.done()
        b = B('drive'); rn = random.Random(9)
        for i in range(150): q = 19.6 + i * .0125; p = tors(state('drive', max(20., q))[0], 'h')[2]; b.drip(q, (p.x + (min(0, q - 20) * 1.4) + rn.gauss(0, .05), p.y + rn.gauss(0, .07), RH + .5), rn.uniform(.006, .022))
        [b.burst(q, tors(state('drive', q)[1], 'g')[2] + V((-.2, 0, 0)), (.6, .5 * (-1) ** i, .5), 16, 3.0, i, .6, .02) for i, q in enumerate(T7)]; b.done()
        b = B('kill'); b.burst(CK + .01, V((-1.00, YK - .08, RH + 1.42)), (-.75, -.35, .5), 40, 2.6, 7, .4, .018); b.done()
        b = B('jaw'); b.burst(CJ + .005, V((-.18, -.36, RH + 1.62)), (-.35, -.2, 1.), 46, 3.4, 8, .35, .018); b.done()
        s.all = [o for o in c.objects]; s.front = []; n0 = len(FANS); rn = random.Random(4)
        for j, y in enumerate((-2.7, -3.4)):
            for k in range(8): _rec(c, -3.4 + k * .66 + .3 * j, y, 200 + k + 9 * j, rn, PI / 2, k % 3 == 0, .7)
        s.front = [o for F in FANS[n0:] for o, _ in F[0]]; s.crowd = [[(o, o.matrix_world.copy()) for o, _ in F[0]] for F in FANS[:n0]]
    def put(s, t):
        sh = shot_at(t); a = act(sh, t); NOW['t'] = t; mm = sh == 'mom'; close = {'lift', 'ribs', 'elbow', 'knee', 'ribs2', 'jaw', 'fall'}
        for o in s.front: o.hide_render = sh not in ('inside', 'ropes')
        for o in s.beam + [q for q in s.dc if q.type == 'MESH']: o.visible_camera = sh != 'drive'
        rope_alpha(s.rg, .22 if sh == 'kill' else 1.); 
        for o, _ in s.rg['front']: o.visible_camera = sh in ('kill', 'inside', 'ropes', 'drive', 'glove', 'mom')
        for l in s.left: l.o.visible_camera = sh not in ('fall', 'lift', 'drive')
        for i in s.rg['corners']:
            for o in s.rg['corners'][i]: o.visible_camera = sh not in ('kill', 'fall', 'ropes', 'lift', 'jaw', 'ribs2', 'knee')
        j = {'knee': (21.70, .30), 'fall': (CF + .25, .24), 'jaw': (CJ + .02, .22)}.get(sh)   # the hall jumps
        for i, F in enumerate(s.crowd):
            q = (t - j[0] - (i * 7 % 10) * .012) if j else -1; z = 0 if q < 0 else j[1] * abs(math.sin(q * 7.5 + (i % 3) * .2)) * min(1, q * 9); z += .012 * math.sin(t * 6 + i)
            for o, m in F: o.matrix_world = Matrix.Translation((0, 0, z)) @ m
        for n, b in s.B.items(): b(a if n == sh else a if n == 'kill' and False else -999.)
        for l in s.sack: l.put([(.45, 0, -30), (.45, 0, -29.8), (.45, 0, -29.6)][:l.n], .01)
        if mm: return s.home_shot(t)
        for o in s.home: o.hide_render = True
        h, g = state(sh, a)
        for F, b in ((s.h, h), (s.g, g)):
            sc = b['sc']; yaw = .002 if b['s'] > 0 else PI - .002; L = legs((b['x'], b['z']), b['nf'], b['ff'], yaw, sc); p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **L); kw = dict(nh=tuple(b['nh']), fh=tuple(b['fh']))
            if 'fk' in b: p.update(b['fk']); kw.pop('fh')
            b['J'] = F.pose(p, (b['x'], b['y']), yaw, rz=RH + b['z'], **kw)
        sk = sh == 'glove' and t < 13.7 - .02
        for o in s.gobj(): o.hide_render = sk
        if sk: sw = .02 * math.sin(t * 5); s.sack[0].put([(.42 + sw, 0, RH + 1.25), (.42 + sw * .8, 0, RH + 1.75), (.42 + sw * .6, 0, RH + 2.22)], .21); s.sack[1].put([(.42 + sw * .6, 0, RH + 2.4), (.42, 0, 7)], .015)
        s.cut(h['J']['head'], h['J']['neck'], 0. if h['s'] > 0 else PI, ((a - 17.235) * 5 if t < 18 else 9.)); s.cut.a = -.50 if h['s'] > 0 else .50
        put_left(s.left, h['y'], max(0, -XR - (h['x'] - .16) + .10) if sh == 'ropes' else 0.)
        lo, tg, fov, ro, hs = camera(sh, t, h, g); x, y = shake(t, hs); lo, tg = V(lo) + V((0, 0, y * .5)), V(tg) + V((x * .7, 0, y)); return sh, a, (lo, tg, fov), ro, h, g
    def gobj(s):
        if not hasattr(s, '_g'): s._g = [o for o in s.c.objects if o.pass_index >= s.g.a.head.pass_index and False]; G_ = s.g; A_ = G_.a; L_ = [A_.head, A_.tee, A_.pel] + A_.neck.t + A_.trunk.t; [L_.extend(d[k].t) for d in (A_.arm, A_.leg, A_.foot, A_.sole, A_.slv, A_.sho) for k in 'nf' if k in d]; L_ += [A_.strp[k] for k in 'nf']; [L_.extend(g.objs) for g in G_.g.values()]; L_ += [q for l in G_.scar.L for q in l.t] + [q for r in G_.scar.x for l in r for q in l.t]; s._g = [o for o in L_ if o]
        return s._g
    def home_shot(s, t):
        for o in s.home: o.hide_render = False
        o = s.o; q = 6.2 * (t - 18.8) % 3.2; s.rain[0].location = o + V((0, 0, -q)); s.rain[1].location = o + V((0, 0, 3.2 - q)); m = s.mom
        if t < 19.22: u = K(t, (18.8, 0.), (18.98, 1.), (19.12, 1.), (19.22, .3)); m.pose(P(lean=10 + 16 * u, nk=26 * u, **IDLE_), (o.x + .12, o.y + .22), PI * .86, nh=tuple(o + V((-.22, -.22, .99))), fh=tuple(o + V((-.26, .0, 1.0))))
        else:
            r = t - 19.22; p, d, z = gait(r * 4.6 + .3, True, .98); k = min(1., d / 3.2 / 1.0); a0 = V((.12, .22)); b0 = V((.42, 2.5)); L_ = (b0 - a0).length; w = d / L_; e = a0.lerp(b0, min(w, 1.)) if w < 1 else b0 + (b0 - a0).normalized() * (d - L_); m.pose(p, (o.x + e.x, o.y + e.y), K(t, (19.22, 1.95), (19.34, math.atan2(b0.y - a0.y, b0.x - a0.x))), rz=z)
        c = o + V((-1.0, -2.05, 1.62)).lerp(V((-.80, -1.75, 1.55)), K(t, (18.8, 0.), (20., 1.))); return 'mom', t, (c, o + V((-.02, .7, .98)), 50.), 0., None, None
IDLE_ = dict(nth=8, nkn=8, fth=-8, fkn=8)
def paint(p, sh, t, a, h, g):
    """a different mark for every hit, no white flash twice"""
    f = lambda t0: int(round((t - t0) * 30)); pj = lambda w: proj(w)
    if sh in ('glove', 'kill', 'jaw', 'ropes', 'drive', 'ribs', 'ribs2', 'lift', 'inside'):
        for w, b in (('h', h), ('g', g)):
            for q in b['hits']:
                if q['t'] - .085 < a <= q['t'] + .012: hf.rip(p, [hands(sh, a - i * .012, w, q['k']) for i in range(6, -1, -1)], .115 * b['sc'], .9)
    if sh == 'glove' and 0 <= f(13.7) < 5: ax.splat(p, pj(h['nh'] + V((.08, 0, 0))), f(13.7), 1.0, 3)
    if sh == 'lift': hf.dust(p, (-.35, 0, RH + .02), t - 14.88, .9, (0, 0, .3), (.8, .82, .9), .7, 1.0)
    if sh == 'elbow' and f(17.22) in (0, 1): ax.burst_lines(p, pj(tors(h, 'h')[2]), .8, 4, (255, 70, 50), 60, .3)
    if sh == 'knee': hf.dust(p, (1.0, .2, RH + .02), t - 21.666667, 1., (0, 0, .4), (.85, .87, .95), .8, 1.)
    if sh == 'jaw' and f(CJ) in (0, 1, 2): ax.burst_lines(p, pj(h['nh']), 1.0, 2, (255, 250, 236), 90, .24)
    if sh == 'fall': ax.ring(p, (-1.0, -.35, RH + .02), t - CF, .8); hf.dust(p, (-1.25, -.35, RH + .02), t - CF, 1.5, (0, -.2, .4), (.85, .87, .95), 1.2, 1.3)
def render(s, cam, n, dst, rs):
    t = n / 30 + 1e-6; sh, a, C, ro, h, g = s.put(t); look(cam, *C, ro); shoot(dst, ink=9 if rs > 1 else 5 if rs > .7 else 3, inkz=6)
    dr = 1. if sh != 'kill' else 1 - .55 * K(t, (CK - .06, 0.), (CK + .05, 1.)); C_ = (V(C[1]) - V(C[0])).length; air(dst, halos=[(q, .10, WHT, .16) for q in s.lamp[:2]] if sh not in ('mom', 'drive') else (), focus=60 if sh in ('mom', 'drive') else C_ + 1.3, blur=2.6, top=.86, sat=1.10 * dr, gain=(.92 if sh == 'drive' else 1.14) if sh != 'kill' else 1.14 * (.80 + .2 * dr)); h and paint(dst, sh, t, a, h, g)
if __name__ == '__main__':
    out, rs, spp, n0, n1, stp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); i, m = map(int, (sys.argv[7] if len(sys.argv) > 7 else '0/1').split('/')); os.makedirs(out, exist_ok=True)
    cam = setup(int(540 * rs), int(960 * rs), 1, spp); S.render.threads_mode = 'FIXED'; S.render.threads = max(1, 4 // m) if m <= 4 else 1
    s = Scene(coll('b')); N = [n for n in range(n0, n1, stp) if shot_at(n / 30 + 1e-6)][i::m]
    if len(sys.argv) > 8: N = [int(q) for q in sys.argv[8].split(',')][i::m]
    for n in N:
        d = '%s/f_%04d.png' % (out, n)
        if not os.path.exists(d): render(s, cam, n, d, rs)
    print('done', len(N), flush=True)
