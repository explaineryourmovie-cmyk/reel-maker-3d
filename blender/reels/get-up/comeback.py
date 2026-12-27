"""GET UP! the ring fight, rough moving draft: 31.5-37.5, the comeback (copy of fight.py, which keeps 13.35-23.0). Every shot has its own camera, light of the DAD CALLING ring.
python comeback.py OUT_DIR rs spp first last step [i/n]   frames are numbered by reel time * 30, so 411 = 0:13.7
state(t) = pure numbers for both men (who, where, lean, fists), render() only puts them on the figures."""
import look
FANS = []; _fan = look.fan
def _rec(*a, **k): r = _fan(*a, **k); FANS.append(r); return r
look.fan = _rec
from look import *
from bloodkit import Blood3D, Cut
import animefx as ax, hitfx as hf
E = dict(h=1.0, g=GSC)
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
def man(w, t, sh, X, Z, L, N, y=0., s=None, hits=(), feet_=None, guard=(.27, -.06), drop=0., extra=None, st=.24, fx=None):
    """X Z L N = key lists or functions for hip x, hip height, lean, neck. returns the state before the arms"""
    sc = E[w]; s = s if s is not None else (1 if w == 'h' else -1); f = lambda k: k(t) if callable(k) else K(t, *k); xf = (lambda r: X(r)) if callable(X) else (lambda r: K(r, *X)); x, z, l, n = xf(t), f(Z), f(L), f(N); tw = 0.
    for h in hits:
        a = phase(t, h); b = h['big']; ld, dv = max(0, -a), max(0, a); tw += a * 46 * b * (1 if h['k'] == 'n' else -1); l += -8 * ld * b + 9 * dv * b; z -= .055 * ld * b * sc; x += s * (-.07 * ld + .10 * dv) * b * sc
    z += .012 * sc * math.sin(t * 9)
    b = dict(w=w, s=s, sc=sc, x=x, y=y, z=z, lean=l, nk=n, tw=max(-80, min(80, tw)), hits=hits, guard=guard, drop=drop, t=t)
    nf, ff = feet_ if feet_ else feet((w, sh), xf, SH[sh][0], SH[sh][1], (s * st * sc, -s * st * sc), t, .13 * sc, .07 * sc)
    b['nf'], b['ff'] = nf, ff
    if fx: b.update(fx)
    return b
def arms(b, o):
    """fists: guard in front of the chin, pulled back, shot through the target, back"""
    w, s, sc, t = b['w'], b['s'], b['sc'], b['t']; hip, n, hd = tors(b, w)
    for k, sy in (('n', -1), ('f', 1)):
        if k + 'h' in b: continue
        g, dz = b['guard']; p = hd + V((s * (g if k == 'n' else g - .07) * sc, sy * .10 * sc, (dz - b['drop'] + .012 * math.sin(t * 9 + sy)) * sc)); 
        for h in b['hits']:
            if h['k'] != k: continue
            a = phase(t, h)
            if a == 0: continue
            c = p + V((-s * .34 * sc * h['big'], sy * .10 * sc, -.10 * sc)) if h['cock'] is None else n + V((s * h['cock'][0] * sc, sy * h['cock'][1] * sc, h['cock'][2] * sc)); T = V(h['at'](o, b, max(t, h['t']))); 
            if t < h['t'] - .10: p = p.lerp(c, -a)
            elif t < h['t']: u = (a + 1) / 2; p = c.lerp(T, u) + V(h['arc']) * sc * math.sin(PI * u)
            else: p = p.lerp(T, a)
        b[k + 'h'] = p
    return b
# where a fist goes: (other man, me, time) -> world point of the fist
def head_(dx=0., dz=0., deep=.03, y=-.05): return lambda o, b, t: tors(o, o['w'])[2] + V((-b['s'] * (.155 * o['sc'] + .115 * b['sc'] - deep) + dx, y, dz))
def body_(u=.5, deep=.10, y=-.05): return lambda o, b, t: (lambda a: a[0].lerp(a[1], u) + V((-b['s'] * (.135 * o['sc'] * (1.2 if o['w'] == 'g' else 1) + .10 * b['sc'] - deep), y, 0)))(tors(o, o['w']))
def at_(p): return lambda o, b, t: V(p)
# ---------------------------------------------------------------- the shots: (from, to, slow motion table [(film time, acting time)])
SH = {'glove': (13.35, 14.6), 'lift': (14.6, 15.6), 'ribs': (15.6, 17.0), 'elbow': (17.0, 17.6), 'ropes': (17.6, 18.8), 'mom': (18.8, 20.0), 'drive': (20.0, 21.5), 'knee': (21.5, 22.0), 'kill': (22.0, 23.0),
      'up': (31.5, 32.5), 'inside': (32.5, 33.5), 'ribs2': (33.5, 34.1), 'jaw': (34.1, 35.3), 'fall': (35.3, 37.5)}
WARP = {'glove': [(13.35, 13.35), (13.7, 13.7), (13.80, 13.725), (14.6, 14.6)], 'lift': [(14.6, 14.6), (14.87, 14.87), (14.95, 14.89), (15.35, 15.12), (15.6, 15.45)], 'elbow': [(17., 17.), (17.22, 17.22), (17.29, 17.235), (17.6, 17.40)],
        'kill': [(22., 22.), (22.48, 22.48), (22.56, 22.495), (23., 22.98)], 'jaw': [(34.1, 34.1), (34.5, 34.5), (34.6, 34.51), (35.3, 34.86)]}
def act(sh, t):
    W_ = WARP.get(sh)
    if not W_: return t
    for (a, u), (b, v) in zip(W_, W_[1:]):
        if t <= b: return u + (v - u) * (t - a) / (b - a)
    return W_[-1][1]
RETIME = []   # when the song is there: [(new reel time, time in this file)], e.g. [(31.5, 31.5), (34.62, 34.5), (37.5, 37.5)] puts the uppercut on 34.62. No pose key has to move
def film(t):
    for (a, u), (b, v) in zip(RETIME, RETIME[1:]):
        if t <= b: return u + (v - u) * (t - a) / (b - a)
    return t
def shot_at(t): return next((n for n, (a, b) in SH.items() if a - 1e-4 <= t < b - 1e-4), None)
def st_glove(t):
    c = 13.7; hh = [H_(c, 'n', head_(dz=-.05, deep=.06), load=.35, hold=.12, rec=.35, big=1.25, cock=(-.55, .16, .02))]
    g = man('g', t, 'glove', [(13, .62), (c, .62), (c + .07, .74, 'o'), (14.3, .66)], [(13, 1.10), (c, 1.10), (14.0, 1.14)], [(13, 12.), (c, 12.), (c + .06, -6., 'o'), (13.95, -8.), (14.42, 14.)], [(13, 4.), (c, 4.), (c + .06, -58., 'o'), (13.98, -50.), (14.42, 18.)], guard=(.20, -.42))
    h = man('h', t, 'glove', [(13.35, -1.05), (13.6, -.62, 'i'), (c, -.34, 'l'), (13.95, -.42), (14.4, -.62)], [(13.35, .74), (13.5, .60), (c, 1.10, 'o'), (13.92, .70, 'i'), (14.1, .80)], [(13.35, 12.), (c, 20.), (14.1, 4.)], [(13.35, -8.), (c, -22.), (14.4, -30.)], hits=hh)
    if 13.52 < t < 13.92: u = K(t, (13.52, 0.), (13.6, 1.), (13.84, 1.), (13.92, 0.)); h['nf'] = (h['x'] + .10, (h['z'] - .78) * u + .10 * u); h['ff'] = (h['x'] - .42, max(0, h['z'] - .62) * u)
    return h, g
def st_lift(t):
    c = 14.87; up = [(14.6, .76), (c, .74), (c + .05, .95, 'l'), (15.02, 1.30, 'o'), (15.14, 1.30), (15.36, .55, 'i'), (15.45, .50)]
    g = man('g', t, 'lift', [(14.6, .62), (c, .52), (15.45, .55)], [(14.6, 1.05), (14.75, .86), (c, .98), (15.0, 1.16)], [(14.6, 22.), (c, 30.), (15.0, 12.), (15.45, 10.)], [(14.6, -8.), (15.45, 4.)], hits=[H_(c, 'n', body_(.42, .15, -.06), load=.27, hold=.24, rec=.25, big=1.25, cock=(-.35, .22, -.62), arc=(0, 0, -.12))], guard=(.24, -.05))
    h = man('h', t, 'lift', [(14.6, -.30), (c, -.24), (c + .05, -.30, 'l'), (15.12, -.44), (15.4, -.78)], up, [(14.6, 6.), (c, 4.), (c + .06, 46., 'o'), (15.12, 58.), (15.4, 44.)], [(14.6, 4.), (c, 4.), (c + .07, 34., 'o'), (15.45, 24.)], guard=(.27, -.05))
    a = K(t, (c, 0.), (c + .06, 1.), (15.22, 1.), (15.34, 0.))
    if a > 0:
        d = K(t, (c, 0.), (15.1, 1.)); z = max(0, h['z'] - .70); h['nf'] = (h['x'] - .10 - .30 * d, z + .02 * a); h['ff'] = (h['x'] - .24 - .34 * d, z * .92 + .05 * a); n = tors(h, 'h')[1]; h['nh'] = n + V((.36, -.22, -.34 + .10 * d)); h['fh'] = n + V((.40, .22, -.30 + .06 * d))
    else: h['nf'], h['ff'] = (-.20, 0.) if t < c else (-.58, 0.), (-.60, 0.) if t < c else (-1.12, 0.)
    return h, g
def st_ribs(t):
    T = (15.85, 16.2, 16.56); bend = lambda r: 10 + sum(K(r, (q, 0.), (q + .06, 1.25 * k, 'o'), (q + .30, k)) for q, k in zip(T, (9, 13, 20)))
    g = man('g', t, 'ribs', lambda r: .52 + sum(K(r, (q, 0.), (q + .07, .07, 'o')) for q in T), lambda r: 1.10 - sum(K(r, (q, 0.), (q + .08, .05, 'o')) for q in T), bend, lambda r: 6 + sum(imp(r, q, 16, .05, 4) for q in T), guard=(.24, .02), st=.26)
    h = man('h', t, 'ribs', [(15.6, -.36), (15.85, -.22), (16.56, -.10), (17, -.12)], [(15.6, .66), (16.3, .68), (16.56, .74), (17., .72)], [(15.6, 24.), (17., 20.)], [(15.6, -10.), (17., -14.)], hits=[H_(T[0], 'n', body_(.42, .17, -.10), .22, .08, .16, 1.0), H_(T[1], 'f', body_(.45, .17, .0), .26, .08, .16, 1.0), H_(T[2], 'n', body_(.46, .20, -.10), .28, .14, .25, 1.35)])
    return h, g
def st_elbow(t):
    c = 17.22; a = K(t, (17., 0.), (17.12, -1., 'o'), (c, 1., 'i'), (17.32, 1.15), (17.6, .6))
    g = man('g', t, 'elbow', [(17., .60), (c, .42), (17.6, .40)], [(17., .98), (c, .93)], [(17., 34.), (c, 24.), (17.6, 14.)], [(17., 0.), (17.6, 4.)], guard=(.24, -.1), fx=dict(tw=-a * 48)); g['fk'] = dict(fsh=62 + 26 * a, fel=138); g['nh'] = tors(g, 'g')[1].lerp(tors(g, 'g')[0], .75) + V((-.30, -.36, 0))
    h = man('h', t, 'elbow', [(17., -.36), (c, -.33), (c + .06, -.44, 'o'), (17.6, -.60)], [(17., .78), (c, .78), (17.3, .70)], [(17., 8.), (c, 8.), (c + .05, -14., 'o'), (17.4, -10.)], [(17., 0.), (c, 0.), (c + .05, -46., 'o'), (17.4, -22.)], guard=(.27, -.20), drop=K(t, (c, 0.), (c + .1, .25)))
    return h, g
RT5 = (17.75, 17.95, 18.15, 18.35, 18.57)
def st_ropes(t):
    dp = K(t, (17.9, 0.), (18.5, .46), (18.8, .60)); sg = [1, 1, 1, 1, 1.4]
    push = sum(imp(t, q, .10 * k, .05, 9) for q, k in zip(RT5, sg)); hd = lambda dz: (lambda o, b, tt: tors(o, 'h')[2] + V((.25, -.03, dz)))
    h = man('h', t, 'ropes', lambda r: -1.80 - sum(imp(r, q, .10 * k, .05, 9) for q, k in zip(RT5, sg)), lambda r: .74 - .16 * K(r, (17.7, 0.), (18.7, 1.)) - sum(imp(r, q, .04, .05, 9) for q in RT5), lambda r: -8 + K(r, (17.8, 0.), (18.5, 12.)) - sum(imp(r, q, 9 * k, .05, 8) for q, k in zip(RT5, sg)), lambda r: 20 - K(r, (18.56, 0.), (18.62, 62.), (18.8, 44.)) - sum(imp(r, q, 10, .04, 9) for q in RT5[:4]), y=.3, guard=(.24, .02), drop=dp, feet_=((-1.48, 0.), (-1.92, 0.)))
    g = man('g', t, 'ropes', [(17.6, -.80), (18.6, -.92)], [(17.6, 1.10), (18.8, 1.04)], [(17.6, 20.), (18.8, 26.)], [(17.6, 6.), (18.8, 4.)], y=.3, hits=[H_(q, k, hd(-.02 if i < 4 else .0), .24, .05, .17, b, cock=(-.42, .28, .30), arc=(0, 0, .16)) for i, (q, k, b) in enumerate(zip(RT5, 'nfnfn', sg))])
    h['push'] = push; return h, g
T7 = (20.13, 20.37, 20.61, 20.85, 21.09, 21.33)
def st_drive(t):
    X = lambda r: K(r, (20., -.85), (21.5, 1.30, 'l')) + sum(imp(r, q, .07, .04, 8) for q in T7)
    g = man('g', t, 'drive', X, lambda r: 1.10 - .10 * K(r, (20., 0.), (21.4, 1.)) - sum(imp(r, q, .05, .05, 8) for q in T7), lambda r: 4 - sum(imp(r, q, 20, .05, 7) for q in T7), lambda r: 4 - sum(imp(r, q, 40, .05, 7) for q in T7), y=.55, guard=(.34, -.25), drop=.1 + sum(imp(t, q, .30, .05, 7) for q in T7), st=.28)
    h = man('h', t, 'drive', lambda r: K(r, (20., -1.62), (21.5, .52, 'l')), [(20., .74), (21.5, .74)], [(20., 20.), (21.5, 20.)], [(20., -10.), (21.5, -10.)], y=.55, hits=[H_(q, 'nf'[i % 2], head_(dz=-.03, deep=.07, y=-.10 if i % 2 == 0 else .10), .20, .04, .16, 1.15) for i, q in enumerate(T7)])
    return h, g
def st_knee(t):
    c = 21.68; u = K(t, (21.5, 0.), (c, 1., 'i')); x = K(t, (21.5, 1.18), (c, 1.28)); z = K(t, (21.5, 1.04), (c, .60, 'i'), (21.74, .56), (21.85, .61), (22., .60))
    g = man('g', t, 'knee', lambda r: x, lambda r: z, [(21.5, -4.), (c, 24.), (21.76, 38.), (22., 30.)], [(21.5, -18.), (c, 10.), (21.76, 34.), (22., 26.)], y=.35, guard=(.30, -.9), drop=.3, feet_=((x + .10 + .62 * u, .10 * u), (x - .42, 0.)))
    n = tors(g, 'g')[1]; g['fh'] = V((x - .42, .62, RH + .66 + .2 * (1 - u))); g['nh'] = n + V((-.26, -.36, -.62))
    h = man('h', t, 'knee', [(21.5, .12), (22., .20)], [(21.5, .78)], [(21.5, 14.), (22., 6.)], [(21.5, 0.)], y=.35)
    return h, g
CK = 22.48; YK = -.40
def st_kill(t):
    kt = lambda o, b, tt: tors(o, 'h')[2] + V((.30 - .10, -.02, -.02)) if tt <= CK + .001 else V((-1.62, -.62, RH + 1.30)) if False else V((-1.45, -.70, RH + 1.38))
    hf_ = H_(CK, 'f', lambda o, b, tt: V((-1.02, YK - .02, RH + 1.44)).lerp(V((-1.22, YK - .34, RH + 1.22)), K(t, (CK, 0.), (CK + .12, 1., 'o'))), load=.60, hold=.16, rec=.5, big=1.35, cock=(-.80, .20, .22), arc=(0, .10, .06))
    g = man('g', t, 'kill', [(22., .10), (CK - .12, .02), (CK, -.20, 'i'), (CK + .12, -.30, 'o'), (23., -.22)], [(22., .74), (22.32, 1.12), (CK, 1.06), (23., 1.16)], [(22., 26.), (22.32, 0.), (CK, 22., 'i'), (CK + .12, 32., 'o'), (23., 8.)], [(22., 6.), (23., 6.)], y=YK, hits=[hf_], guard=(.25, -.08), st=.27)
    d = CK + .02
    h = man('h', t, 'kill', [(22., -1.12), (CK, -1.20), (d + .10, -1.28, 'o'), (d + .30, -1.24), (23., -1.18)], [(22., .78), (CK, .77), (d + .06, .74), (d + .25, .24, 'i'), (d + .40, .15), (23., .115)], [(22., 10.), (CK, 6.), (d + .05, -10., 'o'), (d + .20, -4.), (d + .42, -93., 'i'), (d + .47, -85., 'o'), (23., -89., 'i')], [(22., 0.), (CK, 0.), (d + .05, -44., 'o'), (d + .22, 30.), (d + .40, 14.), (d + .44, -14.), (23., -4.)], y=YK, guard=(.27, -.05), feet_=((-.98, 0.), (-1.34, 0.)))
    if t > d + .22: k = K(t, (d + .22, 0.), (23., 1.)); h['nf'] = (-.98 + .32 * k, 0.); h['ff'] = (-1.34 + .62 * k, .0)
    if t > d:
        hip, n, hd = tors(h, 'h'); k = K(t, (d, 0.), (d + .10, 1.)); G_ = lambda s_, a, zz: (n.lerp(hip, .75) + V((a, s_ * .24, zz))); fl = K(t, (d + .25, 0.), (d + .44, 1.))
        for kk, s_ in (('nh', -1), ('fh', 1)): p0 = tors({**h, 'lean': 6., 'nk': 0.}, 'h')[2] + V((.24, s_ * .1, -.06)); p1 = G_(s_, .05, -.12).lerp(V((n.x - (.30 if s_ < 0 else -.12), n.y + s_ * .38, RH + .075)), fl); h[kk] = p0.lerp(p1, k); h[kk].z = max(h[kk].z, RH + .075)
    return h, g
XY = -.35
def st_up(t):
    """he pushes himself off dad's spot, facing the ropes. The giant behind him already has his arms up"""
    feet_ = ((K(t, (31.72, -.385), (32.06, -1.42)), K(t, (31.72, .03), (31.88, .14), (32.06, 0.))), (K(t, (31.5, -.385), (31.86, -.385), (32.06, -.56), (32.14, -.56), (32.34, -.96)), K(t, (31.5, .03), (32.14, .03), (32.24, .12), (32.34, 0.))))
    h = man('h', t, 'up', [(31.5, -1.18), (31.74, -1.06, 'o'), (32.0, -1.10), (32.22, -1.20), (32.5, -1.17)], [(31.5, .14), (31.58, .13), (31.76, .44, 'o'), (31.90, .47), (32.10, .55), (32.36, .79), (32.5, .80)], [(31.5, 88.), (31.58, 88.), (31.76, 73., 'o'), (32.0, 67.), (32.16, 46.), (32.42, 4.), (32.5, 2.)], [(31.5, 4.), (31.60, -20.), (31.8, 14.), (32.06, 6.), (32.24, -24.), (32.5, -6.)], y=XY, s=-1, feet_=feet_)
    n = tors(h, 'h')[1]; gu = arms(dict(h, nk=0.), None); a = K(t, (32.02, 0.), (32.36, 1.))
    for k, sy in (('n', -1), ('f', 1)): fl = V((K(t, (31.5, -1.74), (31.6, -1.62)), XY + sy * K(t, (31.5, .34), (31.6, .24)), RH + .105)); m = V((n.x - .16, XY + sy * .22, n.z - .42)); u = K(t, (32.0, 0.), (32.16, 1.)); h[k + 'h'] = fl.lerp(m, u).lerp(gu[k + 'h'], a)
    g = man('g', t, 'up', [(31.5, .15)], [(31.5, 1.17)], [(31.5, -6.), (32.2, -6.), (32.5, 4.)], [(31.5, -14.), (32.2, -14.), (32.42, 12.)], y=1.75, s=1, feet_=((.42, 0.), (-.16, 0.)))
    n = tors(g, 'g')[1]; d = K(t, (32.16, 0.), (32.5, 1.)); b = .02 * math.sin(t * 9); g['nh'] = (n + V((.10, -.44, .62 + b))).lerp(n + V((.34, -.36, -.10)), d); g['fh'] = (n + V((.10, .44, .60 - b))).lerp(n + V((.34, .36, -.10)), d); h['bend'] = -1 if t < 31.92 else 1; return h, g
CI = 33.0
def st_inside(t):
    """the punch that killed dad. He goes in under it, it flies over his shoulder"""
    hit = H_(CI, 'n', at_((.36, -.50, RH + 1.56)), load=.46, hold=.16, rec=.30, big=1.3, cock=(-.40, .36, .08), arc=(0, -.05, .05))
    g = man('g', t, 'inside', [(32.5, -1.06), (32.86, -1.10), (CI, -.86, 'i'), (33.5, -.80)], [(32.5, 1.14), (CI, 1.08), (33.5, 1.06)], [(32.5, 8.), (32.86, 0.), (CI, 14., 'i'), (33.14, 19.), (33.5, 18.)], [(32.5, 0.), (33.5, 6.)], y=XY, s=1, hits=[hit], feet_=((K(t, (32.80, -.74), (32.96, -.44)), .10 * math.sin(PI * K(t, (32.80, 0.), (32.96, 1.)))), (-1.42, 0.)), guard=(.26, -.12))
    h = man('h', t, 'inside', [(32.5, .74), (32.84, .74), (33.10, .34, 's'), (33.5, .30)], [(32.5, .78), (32.80, .74), (32.98, .55), (33.16, .55), (33.5, .66)], [(32.5, 6.), (32.80, 8.), (32.98, 43.), (33.16, 40.), (33.5, 22.)], [(32.5, 0.), (32.98, -12.), (33.5, -6.)], y=XY + .06, s=-1, guard=(.27, -.05), feet_=((K(t, (32.86, .50), (33.04, .06)), .08 * math.sin(PI * K(t, (32.86, 0.), (33.04, 1.)))), (K(t, (33.02, .98), (33.20, .58)), .07 * math.sin(PI * K(t, (33.02, 0.), (33.20, 1.))))))
    g['arm_up'] = K(t, (33.16, 0.), (33.46, 1.)); return h, open_(g, t)
def open_(g, t, k=None):
    """his long arms hang over the small man: too close for him, his ribs are free"""
    k = g.get('arm_up', 1.) if k is None else k; n = tors(g, 'g')[1]; w = .03 * math.sin(t * 13)
    if k > 0:
        q = arms(dict(g), None) if not g['hits'] else arms(dict(g), dict(w='h', s=-1, sc=1., x=.3, y=XY, z=.6, lean=0, nk=0))
        g['nh'] = q['nh'].lerp(n + V((.70, -.44, .06 + w)), k); g['fh'] = q['fh'].lerp(n + V((.70, .42, .04 - w)), k)
    return g
T2 = (33.68, 33.95)
def st_ribs2(t):
    e = lambda v, w: sum(K(t, (q, 0.), (q + .06, v * w_, 'o')) for q, w_ in zip(T2, w)); fl = sum(imp(t, q, 1., .05, 6) for q in T2)
    g = man('g', t, 'ribs2', [(33.5, -.80), (T2[0], -.80), (T2[0] + .06, -.86, 'o'), (T2[1], -.86), (T2[1] + .06, -.95, 'o')], [(33.5, 1.06), (T2[0], 1.06), (T2[0] + .08, 1.02, 'o'), (T2[1], 1.03), (T2[1] + .08, .97, 'o')], [(33.5, 18.), (T2[0], 16.), (T2[0] + .06, 25., 'o'), (T2[1], 22.), (T2[1] + .06, 34., 'o')], lambda r: 6 + sum(imp(r, q, 17, .05, 5) for q in T2), y=XY, s=1, feet_=((-.44, 0.), (-1.42, 0.)))
    open_(g, t, 1.); n = tors(g, 'g')[1]; d = K(t, (T2[1], 0.), (34.1, 1.)); g['nh'] += V((.10 * fl, 0, .10 * fl - .16 * d)); g['fh'] += V((.08 * fl, 0, .06 * fl - .1 * d))
    h = man('h', t, 'ribs2', [(33.5, .30), (T2[0], .27), (34.1, .21)], [(33.5, .66), (T2[0], .72), (34.1, .72)], [(33.5, 22.), (T2[0], 13.), (34.1, 13.)], [(33.5, -6.), (34.1, -10.)], y=XY + .02, s=-1, guard=(.25, -.07), feet_=((.06, 0.), (.58, 0.)), hits=[H_(T2[0], 'n', body_(.46, .085, -.13), .20, .07, .14, 1.1), H_(T2[1], 'f', body_(.50, .03, -.02), .22, .08, .16, 1.2)])
    return h, g
CJ = 34.5
def st_jaw(t):
    """one punch from below, out of the legs, on the jaw. Everything after it is slow"""
    g = man('g', t, 'jaw', [(34.1, -.95), (CJ, -.93), (CJ + .10, -1.00, 'o'), (34.86, -1.08)], [(34.1, .97), (CJ, .94), (CJ + .12, 1.19, 'o'), (34.86, 1.19)], [(34.1, 34.), (CJ, 32.), (CJ + .09, 2., 'o'), (34.86, -14.)], [(34.1, 14.), (CJ, 4.), (CJ + .05, -52., 'o'), (34.86, -44.)], y=XY, s=1, feet_=((-.44, .07 * K(t, (CJ, 0.), (CJ + .14, 1.))), (-1.42, 0.)))
    n = tors(g, 'g')[1]; a = K(t, (34.1, 0.), (34.3, 1.)); k = K(t, (CJ, 0.), (CJ + .20, 1., 'o'))
    for kk, sy in (('nh', -1), ('fh', 1)): p0 = n + V((.70, sy * .43, -.04)); p1 = n + V((.10, sy * .46, -.66)); p2 = n + V((.52, sy * .56, -.22 if sy < 0 else -.05)); g[kk] = p0.lerp(p1, a).lerp(p2, k)
    h = man('h', t, 'jaw', [(34.1, .21), (34.34, .34), (CJ, .36), (34.86, .33)], [(34.1, .72), (34.36, .50), (34.41, .50), (CJ, .80, 'i'), (CJ + .08, .86, 'o'), (34.86, .85)], [(34.1, 13.), (34.36, 26.), (CJ, 0.), (CJ + .08, -8., 'o'), (34.86, -6.)], [(34.1, -10.), (CJ, -14.), (34.86, -24.)], y=XY + .02, s=-1, guard=(.25, -.08), feet_=((.06, 0.), (.58, .05 * K(t, (CJ - .05, 0.), (CJ + .1, 1.)))),
            hits=[H_(CJ, 'n', lambda o, b, tt: JAW() if tt <= CJ + .004 else JAW().lerp(V((.02, XY - .12, RH + 1.80)), K(tt, (CJ, 0.), (CJ + .11, 1., 'o'))), load=.38, hold=.6, big=1.2, cock=(-.06, .20, -.66), arc=(-.02, 0, -.10))])
    return h, g
_jw = []
def JAW():
    """the glove under his chin at the moment it lands"""
    if not _jw: g = dict(w='g', s=1, sc=GSC, x=-.93, y=XY, z=.94, lean=32., nk=4.); hd = tors(g, 'g')[2]; _jw.append(hd + V((.10, -.05, -.285)))
    return _jw[0].copy()
CF = 36.10
def st_fall(t):
    g = man('g', t, 'fall', [(35.3, -1.08), (35.62, -1.10), (CF - .08, -1.02), (CF, -1.0)], [(35.3, 1.19), (35.56, 1.12), (CF - .10, .30, 'i'), (CF, .20, 'l'), (CF + .09, .26, 'o'), (CF + .20, .20, 'i')], [(35.3, -14.), (35.62, -26.), (CF, -92., 'i'), (CF + .09, -83., 'o'), (CF + .22, -89., 'i')], [(35.3, -44.), (35.7, -10.), (CF - .04, 14.), (CF + .05, -10.), (CF + .16, 5.), (CF + .30, 0.)], y=XY, s=1,
            feet_=((K(t, (35.3, -.44), (CF - .10, -.44), (CF + .22, .14)), K(t, (35.3, .07), (35.5, 0.), (CF - .1, 0.), (CF + .06, .16), (CF + .24, .02, 'i'))), (K(t, (35.3, -1.42), (35.42, -1.42), (35.74, -.62), (CF - .06, -.60), (CF + .30, .10)), K(t, (35.42, 0.), (35.58, .10), (35.74, 0.), (CF - .04, 0.), (CF + .12, .10), (CF + .32, .02, 'i')))))
    n = tors(g, 'g')[1]; k = K(t, (35.5, 0.), (CF + .02, 1.)); b = imp(t, CF, .14, .06, 10); fl = RH + .175
    g['nh'] = (n + V((.52, -.56, -.22))).lerp(V((n.x + .40, XY - .62, fl + b)), k); g['fh'] = (n + V((.52, .56, -.05))).lerp(V((n.x - .60, XY + .66, fl + b)), k)
    for kk in ('nh', 'fh'): g[kk].z = max(g[kk].z, fl)
    g['bend'] = -1 if t > 35.92 else 1
    h = man('h', t, 'fall', [(35.3, .33), (35.62, .42), (36.3, .72), (37.5, .72)], [(35.3, .85), (35.8, .79), (CF + .02, .79), (CF + .09, .75), (36.6, .78)], [(35.3, -6.), (35.9, 8.), (37.5, 13.)], [(35.3, -24.), (36., 6.), (37.5, 16.)], s=-1, y=XY + .02, guard=(.24, -.06), feet_=((K(t, (35.86, .06), (36.06, .48)), .05 * math.sin(PI * K(t, (35.86, 0.), (36.06, 1.)))), (K(t, (35.62, .58), (35.84, 1.0)), .05 * math.sin(PI * K(t, (35.62, 0.), (35.84, 1.))) + .05 * (1 - K(t, (35.3, 0.), (35.5, 1.))))))
    n = tors(h, 'h')[1]; q = arms(dict(h), None); u = K(t, (35.35, 0.), (35.8, 1.)); d = K(t, (36.15, 0.), (36.8, 1.)); br = .010 * math.sin((t - 36) * 7) * K(t, (36., 0.), (36.4, 1.))
    h['nh'] = V((.02, XY - .12, RH + 1.80)).lerp(q['nh'], u).lerp(n + V((-.12, -.20, -.50)), d); h['fh'] = q['fh'].lerp(n + V((-.10, .20, -.50)), d); h['z'] += br; return h, g
ST = {k[3:]: v for k, v in list(globals().items()) if k.startswith('st_') and k[3:] in SH}
def state(sh, a):
    h, g = ST[sh](a); f0 = (dict(h), dict(g)); arms(h, f0[1]); arms(g, f0[0]); return h, g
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
    if sh == 'lift': return P_(-.85, -1.75, RH + .07), (-.20, 0, RH + K(t, (14.6, 1.05), (14.87, 1.05), (15.1, 1.30), (15.6, .95))), 74., K(t, (14.6, -4.), (15.1, 7.)), [(14.87, .06), (15.52, .03)]
    if sh == 'ribs': z = sum(imp(t, q, 5, .04, 9) for q in (15.85, 16.2, 16.56)); return P_(K(t, (15.6, -.25), (17., .05)), -1.95, RH + K(t, (15.6, .80), (17., .95))), (K(t, (15.6, .08), (17., .18)), 0, RH + K(t, (15.6, 1.30), (17., 1.18))), 54. - z, K(t, (15.6, 5.), (17., -6.)), [(15.85, .02), (16.2, .025), (16.56, .04)]
    if sh == 'elbow': u = K(t, (17.25, 0.), (17.6, 1.)); return V((-.10, -1.70, RH + 1.38)).lerp(hd + V((.55, -1.15, .02)), u), V((-.12, 0, RH + 1.46)).lerp(hd, u), 46. - 8 * u, K(t, (17., 0.), (17.22, 0.), (17.3, -9.)), [(17.22, .03)]
    if sh == 'ropes': return P_(-3.35, -.50, RH + .28), (-1.45, .30, RH + 1.22), K(t, (17.6, 56.), (18.8, 47.)), -4., [(q, .03) for q in RT5]
    if sh == 'drive': m = K(t, (20., -1.2), (21.5, .95, 'l')); return P_(m - 2.35, .50, RH + 3.7), (m + .22, .55, RH + .55), 48., K(t, (20., -10.), (21.5, 12.)), [(q, .035) for q in T7]
    if sh == 'knee': return P_(.35, -2.1, RH + .10), (K(t, (21.5, .80), (22., .88)), .35, RH + .92), 60., 5., [(21.68, .05)]
    if sh == 'kill': return P_(-.72, K(t, (22., -4.6), (23., -4.2)), RH + .72), (-.72, 0, RH + .92), 50., 0., [(22.95, .03)]
    if sh == 'up': return P_(K(t, (31.5, -2.25), (32.5, -1.75)), K(t, (31.5, -2.6), (32.5, -3.1)), RH + K(t, (31.5, .22), (32.5, .42))), (K(t, (31.5, -1.52), (32.0, -1.36), (32.5, -.98)), XY, RH + K(t, (31.5, .36), (31.8, .58), (32.5, 1.08))), K(t, (31.5, 46.), (31.8, 54.), (32.5, 58.)), K(t, (31.5, -9.), (32.4, 2.)), [(31.52, .015)]
    if sh == 'inside': u = K(t, (32.84, 0.), (33.16, 1.)); return V((-2.75, -1.62, RH + 2.02)).lerp(V((-.72, -3.15, RH + 1.02)), u), V((.02, XY, RH + 1.30)).lerp(V((-.16, XY, RH + 1.34)), u), K(t, (32.5, 54.), (32.9, 57.), (33.4, 46.)), K(t, (32.5, 5.), (33.4, -4.)), [(CI, .025)]
    if sh == 'ribs2': z = sum(imp(t, q, 6, .04, 7) for q in T2); return P_(K(t, (33.5, .62), (34.1, .30)), -2.75, RH + .70), (-.27, XY, RH + 1.27), 53. - z, K(t, (33.5, -7.), (34.1, 3.)), [(q, .035) for q in T2]
    if sh == 'jaw': u = K(t, (34.40, 0.), (34.62, 1.)); return P_(-.10, K(t, (34.1, -3.0), (34.5, -2.75), (35.3, -3.05)), RH + .34), (-.17 - .24 * u, XY, RH + 1.10 + .22 * u), K(t, (34.1, 56.), (34.5, 61.), (35.3, 64.)), K(t, (34.1, -7.), (34.6, 7.)), [(CJ, .06)]
    return P_(K(t, (35.3, -3.25), (37.5, -3.05)), K(t, (35.3, -1.95), (CF, -2.10), (37.5, -2.25)), RH + K(t, (35.3, .40), (CF, .60), (37.5, .95))), (K(t, (35.3, -.80), (CF, -.72), (37.5, -.72)), -.08, RH + K(t, (35.3, 1.15), (35.7, 1.05), (CF, .60), (37.5, .66))), K(t, (35.3, 64.), (CF, 60.), (37.5, 57.)), K(t, (35.3, 5.), (37.5, 0.)), [(CF, .07), (CF + .16, .02)]
# ---------------------------------------------------------------- build
def room(c):
    """0:18.8 mom at home: the open empty box, the open door, rain. Own little place far away from the ring"""
    o = V((0, -60, 0)); wd = (.30, .19, .12); fl = mat('rfl', (.22, .13, .08)); wl = mat('rwl', (.30, .27, .24)); B_ = lambda p, s, m: box(tuple(o + V(p)), s, m, c)
    B_((0, 1, -.05), (6, 6, .1), fl); B_((-1.75, 2.6, 1.4), (3.1, .1, 2.8), wl); B_((2.2, 2.6, 1.4), (2.2, .1, 2.8), wl); B_((.45, 2.6, 2.45), (1.3, .1, .7), wl); B_((-2.2, 1, 1.4), (.1, 4, 2.8), wl); B_((.45, 5, -.06), (8, 5, .1), gloss('wetg', (.05, .07, .10), .08))
    d = B_((1.42, 2.95, 1.05), (.07, .8, 2.1), mat('rdoor', (.34, .10, .07))); tb = mat('rtab', wd); B_((-.55, -.35, .74), (1.3, .7, .06), tb); [B_((x, y, .36), (.07, .07, .72), tb) for x in (-1.1, 0.) for y in (-.6, -.1)]
    bx = mat('rbox', (.42, .27, .14)); q = (-.55, -.42, .79); B_(q, (.62, .42, .03), bx); [B_((q[0] + x, q[1] + y, .88), s, bx) for x, y, s in ((-.31, 0, (.03, .42, .2)), (.31, 0, (.03, .42, .2)), (0, .21, (.62, .03, .2)), (0, -.21, (.62, .03, .2)))]
    l = B_((-.55, -.05, 1.03), (.64, .03, .36), bx); l.rotation_euler = (-.35, 0, 0); light('AREA', tuple(o + V((-1.2, -.6, 2.6))), tuple(o + V((-.4, 0, .8))), 34, (1, .80, .60), .5, c); light('AREA', tuple(o + V((.5, 5.2, 3.6))), tuple(o + V((.45, 2.0, .5))), 260, (.45, .62, 1), 1.2, c)
    me = bpy.data.meshes.new('rain'); rn = random.Random(5); vs, fs = [], []
    for i in range(420): x, y, z, L, w = rn.uniform(-2, 3), rn.uniform(2.9, 6), rn.uniform(0, 3.2), rn.uniform(.18, .4), .004; k = len(vs); vs += [(x - w, y, z), (x + w, y, z), (x + w, y, z + L), (x - w, y, z + L)]; fs.append((k, k + 1, k + 2, k + 3))
    me.from_pydata(vs, [], fs); me.materials.append(mat('rainm', (.7, .8, 1), .55)); r = bpy.data.objects.new('rain', me); r.pass_index = 999; c.objects.link(r); r.location = o; r2 = bpy.data.objects.new('rain2', me); r2.pass_index = 999; c.objects.link(r2); return o, mom(c, old=True), (r, r2)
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
    """the lamps of the DAD CALLING fight: white pool from above, dark hall, blue from the back"""
    for o in rg['light'].values(): bpy.data.objects.remove(o)
    world((.10, .13, .26), .05); B_ = Batch(c, 26); Z = 6.35; cy = .55; rg['light'] = {}
    for k, (x, y, tx, ty, e) in enumerate(((-1.3, cy - 1.35, -.3, .1, 420), (1.3, cy - 1.35, 1.55, .3, 420), (-1.3, cy + 1.35, -.5, .2, 420), (1.3, cy + 1.35, 1.2, .2, 420), (-.3, .15, -.3, .0, 3000))): rg['light'][k] = light('SPOT', (x, y, Z - .5), (tx, ty, RH + .3), e, (1, .97, .92), .05, c, 52 if k < 4 else 50, .5 if k < 4 else .3)
    BL = (.3, .46, 1); op.lamps(c, B_, [((-4.0, op.YS + .2, 8.1), (-2.6, 1.6, .8), BL, 700, 24, .08), ((4.1, op.YS + .2, 8.1), (2.9, 1.8, .8), BL, 700, 24, .08)]); B_.done()
    for q in c.objects:
        if q.type == 'LIGHT' and 4 < q.location.y < 5.5 and 2.5 < q.location.z < 4.2: q.data.energy *= .35
    f = light('AREA', (-1.0, -5.5, 3.4), (-.2, 0, 1.9), 34, (.80, .86, 1), 2.6, c); f.visible_glossy = False
class Scene:
    def __init__(s, c):
        s.c = c; s.rg = ring(c); dc_light(c, s.rg); s.left = left_ropes(c); s.h = Man(c, 'son', SON); s.g = giant(c, old=True); n_ = set(c.objects); s.o, s.mom, s.rain = room(c); own = [o for o in c.objects if o not in n_]; sk = gloss('sackm', (.30, .05, .04), .45, .05); s.sack = [Limb(3, sk, c, fid()), Limb(2, metal('chain', (.3, .3, .32), .3, .1), c, fid())]
        s.home = own; s.beam = [o for o in c.objects if any(m.material and 'ringbeam' in m.material.name for m in o.material_slots)] + [o for o in c.objects if o.type == 'MESH' and o.data.vertices and o.pass_index < 1000 and o.location.length < 1e-3 and min(v.co.z for v in o.data.vertices) > 5.0]
        wet, dk = gloss('bloodm', (.42, .008, .012), .12, .02), gloss('bloodd', (.34, .006, .010), .25, .01); bx = (-XR - .5, XR + .5, YF - .4, YB + .4)
        s.cut = Cut(c, wet, a=-.50); s.B = {}
        def B(n): s.B[n] = Blood3D(c, wet, RH, bx, dk); return s.B[n]
        b = B('elbow'); hh = tors(state('elbow', 17.22)[0], 'h')[2]; b.burst(17.225, hh + V((.10, -.10, .06)), (-.35, -.8, .45), 46, 2.6, 3, .5, .016); b.done()
        b = B('ropes'); [b.burst(q, tors(state('ropes', q)[0], 'h')[2] + V((.1, -.05, 0)), (-.7, -.5, .5), 9, 2.4, i, .6, .014) for i, q in enumerate(RT5[2:])]; b.done()
        b = B('drive'); rn = random.Random(9)
        for i in range(150): q = 19.6 + i * .0125; p = tors(state('drive', max(20., q))[0], 'h')[2]; b.drip(q, (p.x + (min(0, q - 20) * 1.4) + rn.gauss(0, .05), p.y + rn.gauss(0, .07), RH + .5), rn.uniform(.006, .022))
        [b.burst(q, tors(state('drive', q)[1], 'g')[2] + V((-.2, 0, 0)), (.6, .5 * (-1) ** i, .5), 16, 3.0, i, .6, .02) for i, q in enumerate(T7)]; b.done()
        b = B('kill'); b.burst(CK + .01, V((-1.18, YK - .08, RH + 1.42)), (-.75, -.35, .5), 40, 2.6, 7, .4, .018); b.done()
        b = B('jaw'); b.burst(CJ + .005, JAW() + V((.02, -.02, .14)), (.10, -.35, 1.), 46, 3.4, 8, .35, .018); b.done()
        s.all = [o for o in c.objects]; s.front = []; n0 = len(FANS); rn = random.Random(4)
        for j, y in enumerate((-2.7, -3.4)):
            for k in range(8): _rec(c, -3.4 + k * .66 + .3 * j, y, 200 + k + 9 * j, rn, PI / 2, k % 3 == 0, .7)
        s.front = [o for F in FANS[n0:] for o, _ in F[0]]; s.crowd = [[(o, o.matrix_world.copy()) for o, _ in F[0]] for F in FANS[:n0]]
    def put(s, t):
        sh = shot_at(t); a = act(sh, t); NOW['t'] = t; mm = sh == 'mom'; close = {'lift', 'ribs', 'elbow', 'knee', 'ribs2', 'jaw', 'fall'}
        for o in s.front: o.hide_render = sh != 'ropes'
        for o in s.beam: o.visible_camera = sh != 'drive'
        rope_alpha(s.rg, .22 if sh == 'kill' else 1.); 
        for o, _ in s.rg['front']: o.visible_camera = sh in ('kill', 'ropes', 'drive', 'glove', 'mom')
        for l in s.left: l.o.visible_shadow = sh != 'fall'; l.o.visible_camera = sh not in ('inside', 'lift', 'fall', 'up')
        for i in s.rg['corners']:
            for o in s.rg['corners'][i]: o.visible_shadow = sh != 'fall'; o.visible_camera = sh not in ('kill', 'fall', 'ropes', 'lift', 'jaw', 'ribs2', 'knee', 'up', 'inside')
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
            sc = b['sc']; yaw = .002 if b['s'] > 0 else PI - .002; L = legs((b['x'], b['z']), b['nf'], b['ff'], yaw, sc); p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **L); kw = dict(nh=tuple(b['nh']), fh=tuple(b['fh']), bend=b.get('bend', 1))
            if 'fk' in b: p.update(b['fk']); kw.pop('fh')
            b['J'] = F.pose(p, (b['x'], b['y']), yaw, rz=RH + b['z'], **kw)
        sk = sh == 'glove' and t < 13.7 - .02
        for o in s.gobj(): o.hide_render = sk
        if sk: sw = .02 * math.sin(t * 5); s.sack[0].put([(.42 + sw, 0, RH + 1.25), (.42 + sw * .8, 0, RH + 1.75), (.42 + sw * .6, 0, RH + 2.22)], .21); s.sack[1].put([(.42 + sw * .6, 0, RH + 2.4), (.42, 0, 7)], .015)
        s.cut(h['J']['head'], h['J']['neck'], 0. if h['s'] > 0 else PI, (a - 17.225 if t < 18 else 9.)); s.cut.a = -.50 if h['s'] > 0 else .50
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
    if sh == 'knee': hf.dust(p, (1.0, .2, RH + .02), t - 21.68, 1., (0, 0, .4), (.85, .87, .95), .8, 1.)
    if sh == 'jaw' and f(CJ) in (0, 1, 2): ax.burst_lines(p, pj(h['nh']), 1.0, 2, (255, 250, 236), 90, .24)
    if sh == 'fall': ax.ring(p, (-1.4, XY, RH + .02), t - CF, .8); hf.dust(p, (-1.55, XY + .1, RH + .03), t - CF, .55, (0, .1, .3), (.50, .52, .58), 1.0, .8)
def render(s, cam, n, dst, rs):
    t = film(n / 30) + 1e-6; sh, a, C, ro, h, g = s.put(t); look(cam, *C, ro); shoot(dst, ink=9 if rs > 1 else 5 if rs > .7 else 3, inkz=6)
    dr = 1. if sh != 'kill' else 1 - .55 * K(t, (CK - .06, 0.), (CK + .05, 1.)); air(dst, focus=60, blur=1.0, top=.85, sat=1.10 * dr, gain=(.80 if sh == 'drive' else 1.02) if sh != 'kill' else 1.02 * (.80 + .2 * dr)); h and paint(dst, sh, t, a, h, g)
if __name__ == '__main__':
    out, rs, spp, n0, n1, stp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); i, m = map(int, (sys.argv[7] if len(sys.argv) > 7 else '0/1').split('/')); os.makedirs(out, exist_ok=True)
    cam = setup(int(540 * rs), int(960 * rs), 1, spp); S.render.threads_mode = 'FIXED'; S.render.threads = max(1, 4 // m) if m <= 4 else 1
    s = Scene(coll('b')); N = [n for n in range(n0, n1, stp) if shot_at(film(n / 30) + 1e-6)][i::m]
    if len(sys.argv) > 8: N = [int(q) for q in sys.argv[8].split(',')][i::m]
    for n in N:
        d = '%s/f_%04d.png' % (out, n)
        if not os.path.exists(d): render(s, cam, n, d, rs)
    print('done', len(N), flush=True)
