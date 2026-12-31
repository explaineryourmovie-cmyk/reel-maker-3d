"""MIRROR YEAR, the rest of the reel: from "WIN!" to the hug. t = 200 + seconds since the burst (b = beats since the burst, BT seconds each); pictures 4000 + frame.
b 0-6 pours it away | 6-12 runs and breaks | 12-16 push-ups, falls | 16-20 NO NO NO | 20-32 the mirror again: "Are you already tired? Did you forget?" | 32-48 the same things, now he does them | 48-60 31 December, tie | 60-76 dad"""
import draft as DR
from draft import *
import rich, low as LW, den as DN
BT = 60 / 118.69; T = lambda b: 200 + b * BT; B = lambda t: (t - 200) / BT
SW = dict(nsh='fsh', nel='fel', nth='fth', nkn='fkn', ntoe='ftoe', nroll='froll'); SW.update({v: k for k, v in SW.items()})
swap = lambda p: {SW.get(k, k): v for k, v in p.items()}
PROUD = P(lean=-2, nk=0, nth=3, nkn=2, fth=-3, fkn=2, nsh=4, fsh=4, nel=14, fel=14); BEND = P(lean=50, nk=32, nth=22, nkn=42, fth=-2, fkn=26); HALF = P(lean=22, nk=20, nth=12, nkn=22, fth=-6, fkn=14)
def body(h, p, root, yaw, r=None, l=None, **k):
    """p speaks of RIGHT (n) and LEFT (f) limbs, whichever way he faces: turning round never swaps his arms. returns joints as rh, lh"""
    fl = math.cos(yaw) < -1e-9; J = h.pose(swap(p) if fl else p, root, yaw, nh=l if fl else r, fh=r if fl else l, **k); return dict(J, rh=V(J['fh' if fl else 'nh']), lh=V(J['nh' if fl else 'fh']))
def reach(h, p, root, yaw, r=None, l=None, kr=1., kl=1., **k):
    """hands go from where the arm would hang (k = 0) to the target (k = 1)"""
    J = body(h, p, root, yaw, **k); q = lambda a, b, w: None if b is None else V(lerpp(tuple(a), tuple(b), w)); return body(h, p, root, yaw, q(J['rh'], r, kr), q(J['lh'], l, kl), **k)
def tieon(g, h, yaw, lean, up=1., bulk=1.):
    J = h.J; t = (J['neck'] - J['hip']).normalized(); f = V((math.cos(yaw), math.sin(yaw), 0)); g(J['neck'] - t * (.075 + .20 * (1 - up)) + f * (.124 + .03 * (bulk - 1)) * h.sc, tuple((Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(lean * D, 3, 'Y')).to_euler()))
def cleantile(name, col, w=.17, h=.17):
    """the same tiles scrubbed: even glaze, clean joints, one or two cracked ones left"""
    g = G(name, col, .2, .5); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; X = g.add(X, Y_); a, b = g.m_('DIVIDE', X, w), g.m_('DIVIDE', Z, h); r = g.rnd(g.vec(g.m_('FLOOR', a), g.m_('FLOOR', b), 1.0)); e_ = lambda q: g.m_('SUBTRACT', .5, g.m_('ABSOLUTE', g.add(g.m_('FRACT', q), -.5))); d = g.m_('MINIMUM', e_(a), e_(b)); jo = g.m_('LESS_THAN', d, .020)
    c = g.mix(r, mul(col, .88), mul(col, 1.1)); c = g.mix(jo, c, mul(col, .42)); g.set('Base Color', c); g.set('Roughness', .16); g.bump(g.mul(jo, -1.0), .5, .008); return g.m
def bath(c, cam, clean=0., tee=None, k=1., dress=None, day=None, bottles=True):
    """the same bathroom, clean 0 = the teaser's, 1 = scrubbed, mended, new glass. returns its parts"""
    K0 = {q: getattr(LW, q) for q in ('grime', 'filthy', 'rusty', 'mirrordirt', 'bottle_on_floor', 'stain', 'ruined', 'hunch', 'HERO', 'gloss', 'world')}
    if clean > .3: LW.grime = lambda n, col, *a: (cleantile if clean > .6 else K0['grime'])(n, mul(col, 1 + 1.6 * clean), *a)
    if clean > .6: LW.filthy = lambda n, col=0: gloss(n, (.72, .72, .68), .15, .4); LW.rusty = lambda n, col=0, *a: metal(n, (.45, .46, .48), .25, .05); LW.stain = lambda n, w, h, s, col: K0['stain'](n, w, h, s, mul(col, .0)) if 0 else K0['mirrordirt'](.1, .1, s, .02)
    if clean > .3 or not bottles: LW.bottle_on_floor = lambda *a, **q: None
    LW.mirrordirt = lambda w, h, s, kk: K0['mirrordirt'](w, h, s, kk * (1 - .92 * clean))
    if dress: LW.HERO = {**K0['HERO'], **dress}; LW.ruined = lambda *a, **q: None; LW.hunch = lambda *a: None
    else: LW.ruined = lambda n, **q: K0['ruined'](n, tee or (.21, .072, .028), k); LW.hunch = (lambda h, b: K0['hunch'](h, b * .5, .05 * k)) if k < 1 else (lambda h, b: K0['hunch'](h, .09))
    s_sink(c, cam); [setattr(LW, q, v) for q, v in K0.items()]; D_ = dict(LW.SK); w = D_['w']; D_['R0'] = w.R / 1.42; w.sc = 1.; w.R = D_['R0']; Ls = [o for o in c.objects if o.type == 'LIGHT']; D_['Ls'] = Ls; D_['fw'] = [o for o in Ls if o.data.color[0] > .95 and o.data.color[2] < .3]; D_['tube'] = [o for o in Ls if abs(o.data.energy - 62) < .1]; D_['under'] = [o for o in Ls if abs(o.data.energy - 17) < .1]
    m = MATS['firesky4']; b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for q in ('Base Color', 'Emission Color') for l in list(b.inputs[q].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = (*(day or (.10, .16, .30)), 1); b.inputs['Emission Strength'].default_value = 1. if day else .5; [setattr(o.data, 'energy', 0) for o in D_['fw']]
    if clean > .6:
        for o in c.objects:
            if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('ckl', 'ckd', 'shard', 'butt', 'bfil'): o.hide_render = True
    else: [setattr(o, 'hide_render', True) for o in c.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] == 'ckd']
    return D_
def refl(D_, p, J, root, yaw, bulk=1.12, sc=1., **k):
    """the honest reflection of the pose he has now"""
    w, WY = D_['w'], D_['WY']; w.sc = sc; w.R = D_['R0'] * sc; F = lambda q: V((q.x, 2 * WY - q.y, q.z)); return body(w, swap(p), (root[0], 2 * WY - root[1]), -yaw, r=F(J['lh']), l=F(J['rh']), bulk=bulk, **k)
def bottle(c, D_, col='green', s=1.25):
    """a bottle and its twin in the mirror. put(hand, angle in the picture plane) keeps the neck of it in the fist"""
    A = [grp(c, lambda: beer(c, (0, 0, 0), s, col, .3, seed=40)) for _ in (0, 1)]; WY = D_['WY']
    def put(H, th, own=True, twin=None):
        q = V(H) - Euler((0, th, 0)).to_matrix() @ V((0, 0, .16)); A[0](q, (0, th, 0)); 
        if twin is None: A[1]((q.x, 2 * WY - q.y, q.z), (0, th, 0))
        else: A[1](*twin)
        return V(H) + Euler((0, th, 0)).to_matrix() @ V((0, 0, .175))
    put.g = A; return put
# ---------- b 0-6 : nobody else in the glass. He pours it away ----------
def s_pour(c, cam):
    D_ = bath(c, cam, 0); h, SY, SZ, WY = (D_[k] for k in ('h', 'SY', 'SZ', 'WY')); bo = bottle(c, D_); al = gloss('alepour', (.75, .36, .06), .08, .45); st = [stickfig.Limb(5, al, c, 999) for _ in (0, 1)]; dr = [[new(ball(), al, c, 999) for _ in range(9)] for _ in (0, 1)]; [setattr(o.data, 'energy', o.data.energy * 1.35) for o in D_['Ls']]
    def upd(t, a):
        b = B(t); rec = math.exp(-b * 1.6); br = osc(t, .95, 1) * (1 - e(b, 4, 6) * .5); lo = e(b, .9, 1.9); up = e(b, 5.0, 5.9); p = mix(add(PROUD, lean=-12 * rec + 8 + 2 * br, nk=-8 * rec + 14, nth=8 * rec, nkn=14 * rec), add(HALF, lean=2 * br, nk=2 * br), lo * (1 - .55 * up)); p = add(p, nk=-14 * up); y = .02 + .10 * lo
        G0 = V((.36, SY - .02, SZ + .20)); over = V((.13, SY - .10, 1.34)); k1 = e(b, .5, 1.45); k2 = e(b, 1.6, 2.35); k3 = e(b, 5.0, 5.45); H = V(lerpp(tuple(G0), tuple(over), k2)) + V((0, 0, .10 * math.sin(math.pi * k2))); H = V(lerpp(tuple(H), (.40, SY - .02, SZ + .24), k3)); ld = V((-.27, SY - .08, SZ + .06))
        sh = .004 * math.sin(43 * t); J = reach(h, p, (0, y), math.pi / 2, r=H + V((sh, 0, 0)), l=ld, kr=k1, kl=e(b, .8, 1.5), bulk=1.12); th = -128 * D * e(b, 1.9, 2.65) * (1 - e(b, 4.95, 5.35)); m = bo(J['rh'] if k1 > .98 else G0, th); refl(D_, p, J, (0, y), math.pi / 2)
        on = 2.45 < b < 5.02; q0 = m if on else V(AWAY); g = min(1, max(0, (b - 2.45) / .35)); zb = mix(q0.z, SZ - .10, g ** 2); gl = 1 + .25 * math.sin(2 * math.pi * 5.2 * t)
        for i, o in enumerate(st):
            F = lambda q: V((q.x, 2 * WY - q.y, q.z)) if i else V(q); pts = [F(V((q0.x - .055 * u ** .6 + .004 * math.sin(30 * t + 9 * u), q0.y, mix(q0.z, zb, u ** 1.5)))) for u in (0, .22, .48, .75, 1)] if on else [V((0, .01 * j, -9)) for j in range(5)]; o.put(pts, .0125 * gl * (1 - .5 * e(b, 4.5, 5)))
            for j, d in enumerate(dr[i]): u = (t * 3.1 + j * .37) % 1; an = j * 2.4; pz = V((q0.x - .055, q0.y, SZ - .10)) + V((.10 * u * math.cos(an), .10 * u * math.sin(an), .26 * u - .42 * u * u)); d.matrix_world = Matrix.Translation(F(pz) if on and g >= 1 else V(AWAY)) @ Matrix.Diagonal((.007, .007, .007, 1))
        cm = Sp(b, (0, (-1.75, -2.2, 1.98)), (2, (-1.62, -1.9, 1.92)), (6, (-1.36, -1.35, 1.84))), Sp(b, (0, (.02, .9, 1.62)), (2.4, (.02, .75, 1.42)), (4.6, (.02, .75, 1.38)), (6, (.0, .9, 1.62))), Sp(b, (0, 36.), (2.4, 33.), (6, 31.))
        return dict(cam=cm, shake=.05 * math.sin(60 * t) * math.exp(-b * 2.2), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.2), figs=dict(hero=h))
    return upd
# ---------- the street, twice ----------
def runpose(u): return gait_run(u)
def s_run(c, cam, win=False):
    """same street, same camera. First time he breaks after nine steps, second time nothing stops him"""
    from rich import city, lamp, wires, street_things, Rain
    SKY = dict(lo=(1.0, .52, .22), mid=(.62, .30, .34), hi=(.12, .18, .42), e=1.0, name='skyw') if win else dict(lo=(.20, .22, .36), mid=(.09, .11, .22), hi=(.03, .035, .08), e=.5, name='skyl')
    world((.42, .34, .34) if win else (.08, .11, .2), .75 if win else .38); X0, X1 = (-11, 12); city(c, X0, X1, seed=3, skyk=SKY); wires(c, x0=X0, x1=X1); [street_things(c, k, X=(X0 + 3.4 + k * 5.2, X0 + 7 + k * 5.2)) for k in range(4)]; HL = [lamp(c, x, e=60 if win else 330)[1] for x in (-6.4, -1.9, 2.6, 7.0)]
    if win: h = Actor('hero', c, **{**HERO, 'tee': (.62, .62, .60), 'shorts': (.02, .025, .04), 'emit': .05})
    else: ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .09)
    kl = light('AREA', (0, -4, 4), (0, 0, 1), 60 if win else 85, (1, .86, .7) if win else (.62, .72, 1), 2, c); kl.visible_glossy = False; rim = light('SPOT', (0, 3.2, 3.2), (0, -.4, 1), 2100 if win else 950, (1, .62, .28) if win else (.5, .66, 1), .15, c, 50); sun = light('SPOT', (-14, 2.6, 4.2), (0, -.4, .8), 9000 if win else 0, (1, .55, .24), .3, c, 40)
    rn_ = Rain(c, 60 if win else 520); SPS = 1.5 / BT   # three steps every two beats: the foot is on the beat again and again
    if win:
        bulk = 1.22; US = lambda t: (B(t) - 32) * 1.5 + 6; X = lambda u: gait_run(u)[1] - gait_run(6)[1] - 2.4; steps = [(X(k) + reelkit.leg(0, True)[0], T(32 + (k - 6) / 1.5)) for k in range(6, 13)]
    else:
        bulk = 1.12; US = lambda t: 6 + 1.5 * (min(B(t), 9.0) - 6) + .55 * max(0, min(B(t), 11.2) - 9.0) + .0 * t
        KNEE = P(lean=58, nk=30, nth=34, nkn=40, fth=10, fkn=36)
        def pf(t):
            b = B(t); g = gait_run(US(t))[0]; w = e(b, 7.4, 8.8); p = mix(add(g, lean=6), staggering(US(t) + .5 * 0, 1.0), w); return mix(p, add(KNEE, lean=5 * math.sin(2 * math.pi * 1.35 * t) * e(b, 10.2, 11), nk=6 * math.sin(2 * math.pi * 1.35 * t - .8)), e(b, 9.4, 10.5))
        GO = planted(pf, lambda t, s: 0, T(6), T(12), (-2.0, -.4), 500); steps = [(GO(T(q))[0] + .34, T(q)) for q in (6.02, 6.67, 7.33, 8., 8.67)]
    [rn_.burst((x + .02, -.4 - .05 * (-1) ** k, 0), ts, 34, 2.5, .015, 1.05, 20 + k) for k, (x, ts) in enumerate(steps)]
    def upd(t, a):
        b = B(t)
        if win: u = US(t); p, x_, z = gait_run(u); x = X(u); p = add(p, lean=3); J = h.pose(p, (x, -.4), 0, rz=z, bulk=bulk)
        else:
            p = pf(t); x = GO(t)[0]; J = h.pose(p, (x, -.4), 0, bulk=bulk); k = e(b, 9.6, 10.5)
            if k > 0: n_, f_ = V(J['nh']), V(J['fh']); J = h.pose(p, (x, -.4), 0, bulk=bulk, nh=V(lerpp(tuple(n_), tuple(V(J['nk']) + V((-.01, -.03, .07))), k)), fh=V(lerpp(tuple(f_), tuple(V(J['fk']) + V((-.01, .02, .07))), k)))
        cx = x + (Sp(b, (32, .95), (36, .35), (40, .0)) if win else Sp(b, (6, .75), (9, .25), (12, .28))); hd = V(J['head']); kl.location.x = x; kl.location.y = -4; rim.location.x = x - .8; rn_.put(t, cx, [(hd, .165), (J['ns'], .08)], on=1.0)
        puff = [(hd + V((.2 + .35 * q, -.05, -.06 + .1 * q)), .05 + .13 * q, (.8, .88, 1), .32 * math.sin(math.pi * q)) for j in range(3) for q in [((t * 1.35 + j / 3) % 1)]]
        cm = ((cx + 2.5, -4.6 + (.5 * (b - 32) / 4 if win else .22 * (b - 6)), .80 if win else .95), (cx - .10, -.3, 1.04 if win else mix(1.02, .86, e(b, 9, 11))), Sp(b, (32, 30.), (36, 27.)) if win else Sp(b, (6, 32.), (12, 25.))); bob = .012 * math.sin(2 * math.pi * SPS * t) * (win or b < 9)
        return dict(cam=cm, shake=bob, roll=0, air=dict(shafts=[], halos=[(q, .20, (1, .75, .45), .25 if win else .5) for q in HL] + puff, focus=9.0, blur=.9, top=.7, sat=1.15 if win else .95, gain=1.1), figs=dict(hero=h))
    return upd
def gait_run(u): return GOOD(u, True)
# ---------- his room, twice ----------
def pushup(h, c0, up, sag=0., nk=None, yaw=0., bulk=1.12, slip=0., tw=0.):
    """toes and hands stay where they are; up 0 = chest on the floor, 1 = arms straight. c0 = toes (x, y)"""
    a = mix(4.5, 21.5, up) * D; L = .81; hx = c0[0] + L * math.cos(a); hz = .06 + L * math.sin(a) - .10 * sag; p = P(lean=90 - math.degrees(a) + 3 - 9 * sag, nk=-34 if nk is None else nk, nth=-90 + math.degrees(a) + 5 * sag, nkn=0 + 8 * sag, fth=-90 + math.degrees(a) + 5 * sag, fkn=8 * sag, ntoe=-62, ftoe=-62); S_ = c0[0] + 1.27; H = (S_ + .02 + slip, c0[1] - .17, .06), (S_ + .02 + slip, c0[1] + .17, .06)
    return h.pose(p, (hx, c0[1]), yaw, rz=max(.13, hz), bulk=bulk, nh=V(H[0]), fh=V(H[1]))
def his_room2(c, win):
    K0 = {q: getattr(LW, q) for q in ('card', 'bottle_on_floor', 'wallpaper', 'peel', 'pinned', 'rubbish', 'stain')}; BF, CD = K0['bottle_on_floor'], K0['card']
    if win: LW.wallpaper = lambda n, *a: K0['wallpaper'](n, (.36, .33, .25), (.29, .27, .21), (.40, .36, .29)); LW.peel = lambda *a, **k: None; LW.stain = lambda n, w, h, s, col: K0['stain'](n, .02, .02, s, col)
    LW.bottle_on_floor = lambda c_, x, y, *a: BF(c_, x, y, *a) if y > -.88 else None; LW.card = lambda c_, p, *a, **k: CD(c_, p, *a, **k) if not (p[2] < .1 and p[1] < -.84) else None; LW.low(c); oldsofa(c, -.90, .84, 1.62, (.12, .15, .12) if win else (.085, .10, .078)); 
    if not win: LW.rubbish(c)
    [setattr(LW, q, v) for q, v in K0.items()]; return dict(LW.SK)
FLOOR = (-1.62, -1.02)
def s_push(c, cam, win=False):
    his_room2(c, win)
    if win: world((.35, .33, .36), .55); floorlamp(c, .02, .92, 1.5, 6); plantpot_(c); light('SPOT', (2.6, -2.6, 2.7), (-.8, .2, .6), 900, (1, .66, .36), .10, c, 46, .4); h = Actor('hero', c, **{**HERO, 'tee': (.62, .62, .60), 'shorts': (.02, .025, .04), 'emit': .03})
    else: ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .07); crate(c, .42, -.20); fallenlamp(c, .9, V((.46, -.24, .38)))
    light('AREA', (-2.2, -5, 3.4), (-.6, 0, .6), 150 if win else 62, (.8, .82, .95) if win else (.36, .46, .72), 2.5, c); swt = gloss('sweat', (.6, .8, 1), .05, .2); dps = [new(ball(), swt, c, 999) for _ in range(5)]; rb = light('SPOT', (-1.9, 1.0, 2.2), (-.5, -1., .2), 160 if win else 50, (1, .7, .45) if win else (.4, .55, 1), .1, c, 60)
    def upd(t, a):
        b = B(t); 
        if win:
            u = b - 36; q = u % 1; up = .5 + .5 * math.cos(2 * math.pi * q); up = up ** .8; pop_ = 0; J = pushup(h, FLOOR, .06 + .94 * up, 0, nk=-30, bulk=1.24); hit = math.exp(-q * 7)
        else:
            tr = .025 * math.sin(2 * math.pi * 11 * t) * e(b, 13.0, 13.9); up = Sp(b, (12, .92), (12.55, .10), (13.05, .95), (13.7, .12), (14.45, .50), (14.85, .56), (15.12, .10), (15.3, .0), (16, .0)); down = e(b, 14.95, 15.25); J = pushup(h, FLOOR, max(0, up + tr), e(b, 13.8, 14.6) * (1 - down) * .8, nk=mix(-26, -4, e(b, 13.6, 14.4)) + 10 * down, slip=.16 * down); hit = 0
        hd = V(J['head'])
        for k, d in enumerate(dps): q = (t * 1.7 + k * .23) % 1; d.matrix_world = Matrix.Translation(V((hd.x + .06 + .02 * k, hd.y - .10, max(.008, hd.z - .13 - 2.2 * q * q)))) @ Matrix.Diagonal((.0065, .0065, .011 if hd.z - .13 - 2.2 * q * q > .01 else .002, 1))
        s = (b - (36 if win else 12)) / 4; cm = ((.62 - .30 * s, -4.4 + .5 * s, .46), (-.42 + .05 * s, -.9, .50), 25.) if win else ((.62 - .22 * s, -4.4 + .35 * s, .46), (-.42 + .10 * s, -.9, .46 - .06 * s), 25.)
        return dict(cam=cm, shake=.02 * math.sin(60 * t) * (math.exp(-max(0, b - 15.2) * 5) * (b > 15.2) + .5 * hit * win), air=dict(halos=[], sat=1.1 if win else .92, top=.7, gain=1.15, blur=.3, focus=30), figs=dict(hero=h))
    return upd
def plantpot_(c): rich.plantpot(c, .92, 1.1, 1.0, 7); rich.books(c, .02, 1.25, .0, 5, 3)
SP_ = [(.32, 1.72, -.08), (.70, 1.50, .10), (.34, 1.24, .06), (.71, 1.93, -.05)]
def s_no(c, cam, win=False):
    """fail: every NO flies in from us and slams on his door, he folds a little more each time. win: the same door, he tears them off on the beats and slams the YES on it himself"""
    his_room2(c, win); L = [grp(c, lambda k=k: card(c, (0, 0, 0), .27, .345, rich.pic_letter('NO', seed=k + 1), curl=.10)) for k in range(4)]; yes = grp(c, lambda: card(c, (0, 0, 0), .36, .46, pic_yes(), curl=.06)); DZ = 1.548
    if win:
        world((.35, .33, .36), .5); floorlamp(c, -.12, 1.0, 1.5, 5); rich.books(c, -.55, .9, .55, 3, 4); light('SPOT', (-2.2, -3.0, 2.7), (.4, 1.4, 1.3), 640, (1, .70, .42), .08, c, 48, .4); h = Actor('hero', c, **{**HERO, 'tee': (.10, .16, .26), 'shorts': (.03, .035, .05), 'pants': True, 'emit': .03}); light('AREA', (1.8, -4, 3), (.3, 1, 1.2), 90, (.7, .8, 1), 2, c)
    else:
        ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .11); crate(c, .42, -.02); lp = grp(c, lambda: rich.laptop(c, 1.6)); lp((.34, -.05, .36), (0, 0, .25)); fallenlamp(c, .8, V((.62, .06, .38))); light('AREA', (-2.2, -5, 3.4), (-.2, 0, 1), 60, (.36, .46, .72), 2.5, c); light('SPOT', (-.4, -1.6, 2.7), (.5, 1.6, 1.6), 60, (.8, .88, 1), .06, c, 44, .5); light('SPOT', (.30, -.10, .60), (-.4, .5, 1.1), 9, (.62, .8, 1), .06, c, 90, .7)
    H0 = V((-.40, .52, .55)); sit = P(lean=22, nk=22, nth=84, nkn=80, fth=78, fkn=68)
    def upd(t, a):
        b = B(t)
        if not win:
            HIT = (16, 17, 18, 19); n = sum(b >= q for q in HIT); u = b - math.floor(b); jl = math.exp(-u * 6) * (n > 0); fold = Sp(b, (16, 0.), (17, .22), (18, .5), (19, .85), (20, 1.)); p = add(sit, lean=26 * fold - 7 * jl, nk=30 * fold - 9 * jl); yaw = -.35
            for k, (g, (x, z, an)) in enumerate(zip(L, SP_)): q = (b - HIT[k] + .42) / .42; f = max(0, min(1, q)) ** 1.8; g(V(lerpp((.1 + .4 * (k % 2), -5.6, 1.1), (x, DZ, z), f)) if q > 0 else AWAY, (-1.2 * (1 - f), an + (2.2 - k) * (1 - f), .02 * math.sin(40 * t) * math.exp(-max(0, b - HIT[k]) * 5)))
            J = h.pose(p, (H0.x, H0.y), yaw, rz=H0.z, bulk=1.1); hd = V(J['head']); ty = .02 * math.sin(2 * math.pi * 6 * t) * (b < 16.9); ky = V((.24, -.10, .43)); gr = e(b, 17.3, 18.5); h.pose(p, (H0.x, H0.y), yaw, rz=H0.z, bulk=1.1, nh=V(lerpp(tuple(ky + V((0, 0, ty))), tuple(hd + V((.10, -.13, .02))), gr)), fh=V(lerpp(tuple(ky + V((-.02, .14, -ty))), tuple(hd + V((.08, .12, .04))), gr)))
            cm = Sp(b, (16, (.12, -5.2, 1.18)), (20, (.12, -4.4, 1.22))), Sp(b, (16, (.12, .8, 1.20)), (20, (.10, .8, 1.16))), 29.
            return dict(cam=cm, shake=.045 * math.sin(60 * t) * jl, roll=1.3 * jl * (-1) ** n, air=dict(halos=[], sat=.92, top=.7, gain=1.15, blur=.3, focus=30), figs=dict(hero=h))
        TR = (40, 40.5, 41, 41.5); Y_ = 42.5; x = .16; p = add(PROUD, lean=4, nk=-4); yaw = 1.05; J = body(h, p, (x, .98), yaw, bulk=1.22); r, l = V(J['rh']), V(J['lh'])
        for k, (g, (X_, z, an)) in enumerate(zip(L, SP_)):
            q = (b - TR[k]) * BT; right = k % 2 == 1; w = max(0, 1 - abs(b - TR[k]) / .42); w = w * w * (3 - 2 * w); hh = V((X_, DZ - .05, z - .05))
            if b < TR[k]: g((X_, DZ, z), (0, an, 0))
            else: s = -1 if not right else 1; g((X_ + s * .9 * min(q, .7) , DZ - 1.6 * min(q, .9), max(.02, z + .7 * q - 3.6 * q * q)), (-5 * min(q, .8), an + 3 * q * s, 2 * q))
            if right: r = V(lerpp(tuple(r), tuple(hh), w))
            else: l = V(lerpp(tuple(l), tuple(hh), w))
        w = e(b, 41.7, 42.1); s = e(b, 42.28, 42.5); YP = V((.50, DZ - .004, 1.60)); hh = V(lerpp((.36, .72, 1.52), (.50, DZ - .05, 1.62), s)); r = V(lerpp(tuple(r), tuple(hh), w)); rel = e(b, 43.1, 43.6); r = V(lerpp(tuple(r), tuple(J['rh']), rel)); push = 12 * s * (1 - rel); p = add(p, lean=push - 6 * w * (1 - s), nk=-push * .5); J = body(h, p, (x + .06 * s, .98 + .05 * s), yaw, r=r, l=l, bulk=1.22); yes(YP if s >= 1 else (V(J['rh']) + V((0, .02, -.05)) if w > .3 else AWAY), (0, -.05 if s >= 1 else .3 * (1 - s), 0)); jl = math.exp(-max(0, b - Y_) * 3) * (b >= Y_)
        cm = Sp(b, (40, (-.55, -3.3, 1.30)), (42.3, (-.30, -2.9, 1.42)), (44, (.05, -2.2, 1.52))), Sp(b, (40, (.34, 1.4, 1.36)), (44, (.42, 1.5, 1.52))), Sp(b, (40, 29.), (44, 27.))
        return dict(cam=cm, shake=.05 * math.sin(60 * t) * jl, roll=1.5 * jl, air=dict(halos=[], sat=1.1, top=.7, gain=1.12, blur=.3, focus=30), figs=dict(hero=h))
    return upd
def pic_yes():
    from PIL import ImageDraw
    im = rich._im(420, 540, (246, 243, 234), 3, .2); d = ImageDraw.Draw(im); [d.rounded_rectangle((36, 60 + i * 26, 36 + (340, 300, 330)[i], 70 + i * 26), 4, fill=(150, 152, 162)) for i in range(3)]; d.rounded_rectangle((36, 190, 384, 390), 18, outline=(18, 120, 52), width=14); d.text((210, 290), 'YES', font=rich.F_('MontserratXB.ttf', 150), fill=(18, 120, 52), anchor='mm'); [d.rounded_rectangle((36, 430 + i * 26, 36 + (330, 200)[i], 440 + i * 26), 4, fill=(165, 166, 175)) for i in range(2)]; return picture('yesp', im, .8, .10)
# ---------- b 20-32 : the voice comes back ----------
def s_again(c, cam):
    D_ = bath(c, cam, 0); h, w, SY, SZ, WY = (D_[k] for k in ('h', 'w', 'SY', 'SZ', 'WY')); bo = bottle(c, D_); T0 = D_['tube'][0].data.energy; U0 = D_['under'][0].data.energy
    def upd(t, a):
        b = B(t); br = math.sin(2 * math.pi * .8 * t); lift = e(b, 20.3, 21.7) * (1 - e(b, 25.6, 27.2)); hi = e(b, 30.75, 31.35); sm = e(b, 31.72, 32.0); look_ = e(b, 25.6, 27.4) * (1 - e(b, 30.6, 31.1)); p = add(HALF, lean=-12 * lift + 2 * br + 8 * look_ - 20 * hi * (1 - sm) + 18 * sm, nk=-34 * lift + 22 * look_ + 2 * br - 20 * hi * (1 - sm)); y = .12
        J = body(h, p, (0, y), math.pi / 2, bulk=1.12); hd = V(J['head']); dn = V((.26, SY - .16, 1.16)); mo = hd + V((.17, .20, -.02)); st = 1 - e(b, 21.3, 21.7) * .28; H = V(lerpp(tuple(dn), tuple(mo), lift * st)) + V((.006 * math.sin(41 * t), 0, 0)); H = V(lerpp(tuple(H), tuple(hd + V((.30, -.05, .32))), hi)); H = V(lerpp(tuple(H), (.10, SY - .05, SZ + .16), sm)); p2 = p; J = body(h, p, (0, y), math.pi / 2, r=H, l=V((-.27, SY - .08, SZ + .06)), bulk=1.12)
        th = mix(-8, -58, lift * st) * D; th = mix(th, 150 * D * 0 - 20 * D, hi); th = mix(th, -100 * D, sm)
        F = lambda q: V((q.x, 2 * WY - q.y, q.z)); d_ = e(b, 21.0, 21.9); fall = max(0, (b - 21.45)) * BT; H2 = F(H); own = V((.40, WY + .42, 1.02)); H2 = V(lerpp(tuple(H2), tuple(own), d_)); tw = None
        q = V(H2) - V((0, 0, .16)); q.z = q.z - 4.9 * fall * fall; tw = ((q.x, q.y, q.z) if b < 23 else AWAY, (0, th * (1 - d_) + 2.5 * fall, 0)); bo(H, th, twin=tw)
        gr = e(b, 21.6, 23.2); sp_ = sum(math.exp(-((b - q) / .30) ** 2) for q in (22.9, 24.6, 25.1, 27.0, 27.9)); sc = mix(1., 1.42, gr); w.sc = sc; w.R = D_['R0'] * sc; pw = mix(swap(p), P(lean=24, nk=24), d_); HT = V(lerpp(tuple(F(hd)), (.02 + .03 * math.sin(1.7 * t), WY + .42 - .10 * sp_ - .10 * e(b, 26.4, 27.4), 1.90 - .05 * sp_), gr)); body(w, pw, (0, 2), -math.pi / 2, rz=1., bulk=mix(1.12, 1.28, gr), breath=0); d = HT - w.J['head']
        body(w, pw, (d.x, 2 + d.y), -math.pi / 2, rz=1. + d.z, bulk=mix(1.12, 1.28, gr), breath=0, l=V(lerpp(tuple(H2), (.46, WY + .26, 1.12), gr)), r=V(lerpp(tuple(F(J['lh'])), (-.44, WY + .26, 1.12), gr)))
        fl = .3 if 21.4 < b < 21.6 or 21.8 < b < 21.95 or 30.62 < b < 30.75 else 1; D_['tube'][0].data.energy = T0 * fl * .9; D_['under'][0].data.energy = U0 * (.5 + 1.5 * gr)
        cm = Sp(b, (20, (-2.5, -3.5, 1.62)), (24, (-2.2, -3.0, 1.64)), (29, (-1.75, -2.25, 1.68)), (32, (-1.9, -2.5, 1.66))), Sp(b, (20, (.06, .85, 1.50)), (24, (.06, .95, 1.58)), (29, (.03, 1.0, 1.70)), (32, (.05, .9, 1.55))), Sp(b, (20, 28.), (24, 26.), (29, 25.), (32, 29.))
        return dict(cam=cm, shake=.05 * math.sin(60 * t) * e(b, 31.8, 32), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.15), figs=dict(hero=h, mirror=w))
    return upd
# ---------- b 44-48 : the same mirror, four times ----------
STATE = (dict(clean=.2, tee=(.20, .075, .03), k=.8, bulk=1.12, y=.10, day=(.10, .16, .30), g=1.0), dict(clean=.5, tee=(.16, .17, .19), k=.45, bulk=1.16, y=.12, day=(.30, .34, .48), g=1.1), dict(clean=.7, dress=dict(tee=(.62, .62, .60), shorts=(.02, .025, .04), emit=.02), bulk=1.22, y=.14, day=(.75, .45, .28), g=.9), dict(clean=1., dress=dict(tee=(.10, .16, .26), shorts=(.03, .035, .05), pants=True, emit=.02), bulk=1.30, y=.16, day=(1., .62, .34), g=.8))
def s_state(k):
    def f(c, cam):
        S_ = STATE[k]; D_ = bath(c, cam, S_['clean'], S_.get('tee'), S_.get('k', 1.), S_.get('dress'), S_['day'], bottles=k < 1); h, SY, SZ = (D_[q] for q in ('h', 'SY', 'SZ')); warm = k / 3; tw = gloss('towel', (.75, .74, .70), .95, bumps=.5, coat=0)
        for o in D_['Ls']: o.data.color = lerpp(tuple(o.data.color), (1, .84, .64), .75 * warm); o.data.energy *= 1 + .5 * warm
        def upd(t, a):
            b = B(t) - 44 - k; br = math.sin(2 * math.pi * 1.5 * t) * (1 - warm); P_ = (add(BEND, lean=5 * br - 4, nk=5 * br - 14), add(HALF, lean=6 + 2 * br - 6 * b, nk=2), mix(HALF, PROUD, .55 + .45 * e(b, 0, .8)), add(PROUD, lean=-1, nk=-2))[k]; root = (0, S_['y']); L_, R_ = V((-.27, SY - .08, SZ + .06)), V((.27, SY - .08, SZ + .06)); J = body(h, P_, root, math.pi / 2, bulk=S_['bulk']); hd = V(J['head'])
            if k == 0: J = body(h, P_, root, math.pi / 2, r=R_, l=L_, bulk=S_['bulk'])
            elif k == 1: J = body(h, P_, root, math.pi / 2, r=hd + V((.10, .13 , .04 - .14 * e(b, .1, .9))), l=L_, bulk=S_['bulk'])
            elif k == 2: J = reach(h, P_, root, math.pi / 2, r=R_, l=L_, kr=1 - e(b, .1, .8), kl=1 - e(b, .2, .9), bulk=S_['bulk'])
            else: J = body(h, add(P_, nel=30 * e(b, 0, .5), fel=30 * e(b, 0, .5), nsh=-6, fsh=-6), root, math.pi / 2, bulk=S_['bulk'])
            refl(D_, P_, J, root, math.pi / 2, bulk=S_['bulk']); z = (k + b) / 4
            return dict(cam=(tuple(mix(x, y, z) for x, y in zip((-2.2, -3.0, 1.62), (-1.7, -2.15, 1.66))), (.04, .95, 1.55), 26.), shake=.03 * math.sin(60 * t) * math.exp(-b * 6), air=dict(halos=[], sat=1.0 + .1 * warm, top=.75, blur=0, focus=30, gain=1.15 * S_['g']), figs=dict(hero=h))
        return upd
    return f
# ---------- b 48-60 : 31 December ----------
SUITED = dict(tee=(.80, .80, .78), shorts=(.022, .026, .045), pants=True, shoes=(.10, .05, .03), emit=.0); BIG = 1.30
def s_tie(c, cam):
    D_ = bath(c, cam, 1., dress=SUITED, day=(.09, .10, .20), bottles=False); h, w, SY, SZ, WY = (D_[q] for q in ('h', 'w', 'SY', 'SZ', 'WY')); T1, T2 = grp(c, lambda: tie(c, (.42, .02, .03))), grp(c, lambda: tie(c, (.42, .02, .03))); ph, pe, PL = phone(c, 3)
    for o in D_['Ls']: o.data.color = lerpp(tuple(o.data.color), (1, .80, .56), .85); o.data.energy *= 1.25
    PO = V((-.24, WY - .09, SZ + .075)); bk = light('SPOT', (.9, -1.6, 2.7), (0, .2, 1.4), 60, (1, .72, .44), .1, c, 50); TURN = 57.6; WK_ = lambda t: 1.9 * max(0, t - T(TURN + .5)); lv = lambda t: mix(PROUD, reelkit.gait(1 + WK_(t), False)[0], e(B(t), TURN + .3, TURN + 1.0)); GO = planted(lv, lambda t, s: 0, T(TURN), T(60.1), (0, 0))
    def upd(t, a):
        b = B(t); br = math.sin(2 * math.pi * .38 * t); up = Sp(b, (48, .0), (49.3, .05), (51.8, .97), (52.3, 1.), (60, 1.)); ch = e(b, 50.6, 52) * (1 - e(b, 52.6, 53.4)); dn = e(b, 53.6, 54.3) * (1 - e(b, 55.6, 56.3)); p = add(PROUD, lean=1.2 * br - 2 * ch, nk=-10 * ch + 26 * dn + .8 * br); tn = e(b, TURN, TURN + .9); yaw = math.pi / 2 + 1.75 * tn; root = [0, .14]
        g = GO(t); d = g[0]; root = (math.cos(yaw) * d, .14 + math.sin(yaw) * d * .9); p = mix(p, lv(t), tn) if b > TURN else p
        J = body(h, p, root, yaw, bulk=BIG); nk, hip = V(J['neck']), V(J['hip']); f = V((math.cos(yaw), math.sin(yaw), 0)); kn = nk - V((0, 0, .075 + .20 * (1 - up))) + f * .16; tug = .012 * math.sin(2 * math.pi * 2.2 * t) * (b < 52); on = e(b, 47, 48.1) * (1 - e(b, 52.5, 53.4)); touch = e(b, 56.2, 56.8) * (1 - e(b, TURN - .1, TURN + .35)); sd = V((f.y, -f.x, 0))
        r = kn + sd * .035 + V((0, 0, .01 + tug)); l = kn - sd * .02 - V((0, 0, .16 - tug * 2)); R_, L_ = V(J['rh']), V(J['lh']); r = V(lerpp(tuple(R_), tuple(r), on)); l = V(lerpp(tuple(L_), tuple(l), on)); r = V(lerpp(tuple(r), (.20, WY - .035, 1.52), touch)); J = body(h, p, root, yaw, r=r, l=l, bulk=BIG); tieon(T1, h, yaw, p['lean'], up, BIG)
        if b < TURN: Jw = refl(D_, p, J, root, yaw, bulk=BIG); tieon(T2, w, -yaw, p['lean'], up, BIG)
        else:   # he goes, the one in the glass stays, and nods
            nod = e(b, 58.5, 59.0) - e(b, 59.1, 59.7) * .8; pw = add(PROUD, lean=5 * nod, nk=30 * nod); body(w, pw, (0, 2 * WY - .14), -math.pi / 2, bulk=BIG, l=V(lerpp((.20, WY + .035, 1.52), tuple(V((.26, 2 * WY - .10, .92))), e(b, TURN + .2, TURN + 1.)))); tieon(T2, w, -math.pi / 2, pw['lean'], 1., BIG)
        lit = 53.1 < b < 57; bz = .004 * math.sin(170 * t) * (53.1 < b < 53.7); ph(PO + V((bz, 0, .07)), (-.12, 0, 0)); pe.default_value = 3.5 if lit else .04; PL.data.energy = 5 if lit else 0; PL.location = PO + V((0, -.12, .12))
        cm = Sp(b, (48, (-1.95, -2.55, 1.60)), (52, (-1.55, -1.75, 1.62)), (56, (-1.45, -1.55, 1.64)), (60, (-1.12, -1.10, 1.66))), Sp(b, (48, (.02, .95, 1.42)), (52, (.0, 1.1, 1.54)), (56, (.0, 1.1, 1.52)), (60, (.02, 1.2, 1.56))), Sp(b, (48, 33.), (52, 30.), (60, 29.))
        return dict(cam=cm, shake=0, air=dict(halos=[], sat=1.08, top=.75, blur=0, focus=30, gain=1.0), figs=dict(hero=h, mirror=w))
    return upd
# ---------- b 60-76 : dad ----------
def s_hug(c, cam):
    """dad alone at the table for two. The door opens, light falls on him. "Yes, dad." The hug, in front of the family picture"""
    world((.12, .09, .07), .22); wp = wallpaper('dadwall', (.30, .23, .15), (.20, .15, .10), (.24, .2, .15)); WL = 1.95; DX0, DX1, DH = 1.62, 2.46, 2.12
    for x0, x1, z0, z1 in ((-4, DX0, 0, 3.6), (DX1, 5, 0, 3.6), (DX0, DX1, DH, 3.6)): rbox(((x0 + x1) / 2, WL + .05, (z0 + z1) / 2), (x1 - x0, .10, z1 - z0), wp, c, r=0, idx=1)
    rbox((0, .5, -.03), (9, 7, .06), wood('dadfl', (.14, .08, .045)), c, r=0, idx=2); dw = wood('ddoor', (.20, .10, .05), 2, rough=.4, worn=.8); b_ = Batch(c); [b_.box((x, WL - .02, DH / 2), (.07, .06, DH + .1), dw) for x in (DX0, DX1)]; b_.box(((DX0 + DX1) / 2, WL - .02, DH + .05), (DX1 - DX0 + .07, .06, .08), dw); b_.box((-1.6, WL - .02, .07), (6.3, .03, .14), dw); b_.done()
    leaf = grp(c, lambda: (rbox(((DX1 - DX0) / 2, 0, DH / 2), (DX1 - DX0, .045, DH), dw, c), [rbox(((DX1 - DX0) / 2 + s * .19, -.026, z), (.26, .012, q), wood('ddoor2', (.15, .075, .04), 2, rough=.4), c) for s in (-1, 1) for z, q in ((.55, .75), (1.5, .85))], rbox((DX1 - DX0 - .08, -.05, 1.02), (.03, .05, .12), metal('knob', (.6, .5, .3), .2, 0), c)))
    hm = gloss('hallg', (.5, .36, .22), .9, .55); rbox((2.0, 4.2, 1.5), (4, .05, 4), hm, c, r=0, idx=5); rbox((2, 3.2, -.03), (4, 2.4, .06), MATS['dadfl'], c, r=0, idx=6)
    rich.frame(c, (.56, WL - .02, 1.98), .50, .40, rich.pic_family(), 3); WC(c, -.34, 2.10, y=WL - .01, hour=11.99); table2(c, .72, .42, w=.86, d=.72); [rich.plate2(c, (x, y, .765), .25, False) for x, y in ((.94, .42), (.52, .20))]; rich.chair2(c, 1.38, .46, -1); chg = grp(c, lambda: rich.chair2(c, 0, 0, 1)); beer(c, (.80, .66, .76), 1.0, 'green', .6, seed=8)
    ruined('dad', tee=(.05, .13, .14), k=.2); dd = Actor('dad', c, sc=1.06, tee=(.05, .13, .14), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=0); hunch(dd, .08); s = Actor('son', c, **{**HERO, **SUITED}); TI = grp(c, lambda: tie(c, (.42, .02, .03))); ph, pe, PL = phone(c, 2.5)
    WR = light('SPOT', (-1.5, .2, 2.7), (.3, .8, 1.0), 170, (1, .60, .30), .08, c, 70, .6); FR = light('AREA', (.2, -3.4, 2.6), (.5, .9, 1.1), 42, (.75, .80, 1), 2, c); HB_ = light('SPOT', (2.2, 3.3, 2.1), (.5, .5, 1.0), 0, (1, .78, .5), .06, c, 70, .3); RL = light('SPOT', (1.5, .9, 2.9), (.6, 1.2, 1.3), 0, (1, .74, .46), .1, c, 80, .7); FW = light('SPOT', (-2.6, -1.6, 2.6), (.55, 1.2, 1.4), 0, (1, .5, .25), .2, c, 50, .6)
    sit = P(lean=20, nk=30, nth=86, nkn=84, fth=82, fkn=82); DY, SY_ = 1.32, 1.10; DE, SE = .42, .71; S0 = (2.05, 2.55); US = lambda t: 1.75 * (t - T(62.0)); U2 = lambda t: 2.0 * (t - T(65.2)); W1 = lambda t: mix(reelkit.gait(US(t), False)[0], PROUD, e(B(t), 63.0, 63.6)); A1 = planted(W1, lambda t, x: -math.pi / 2 - .35 * e(B(t), 62.3, 63.4), T(62), T(64), S0)
    hold = A1(T(64)); W2 = lambda t: mix(mix(PROUD, reelkit.gait(.35 + U2(t), False)[0], e(B(t), 65.2, 65.8)), PROUD, e(B(t), 67.6, 68.3)); LEN = math.hypot(hold[0] - SE, hold[1] - SY_)
    def track(P0, P1, u): return (mix(P0[0], P1[0], u), mix(P0[1], P1[1], u))
    A2 = planted(W2, lambda t, x: 0, T(65.2), T(68.4), (0, 0)); DU = A2(T(68.4))[0]; UD = lambda t: 1.9 * (t - T(66.4)); up_ = lambda b: e(b, 64.2, 65.8); W3 = lambda t: mix(mix(PROUD, reelkit.gait(.35 + UD(t), False)[0], e(B(t), 66.4, 66.8)), PROUD, e(B(t), 67.7, 68.3)); A3 = planted(W3, lambda t, x: 0, T(66.4), T(68.4), (0, 0)); DD_ = A3(T(68.4))[0]
    def upd(t, a):
        b = B(t); br = math.sin(2 * math.pi * .33 * t); op = -1.35 * e(b, 61.0, 62.2); leaf((DX0, WL - .02, 0), (0, 0, -op)); HB_.data.energy = 520 * e(b, 61.0, 62.0); RL.data.energy = 60 * e(b, 64, 68); FW.data.energy = 120 * sum(math.exp(-(b - q) * 1.3) for q in (69, 71, 72, 74) if b >= q); FW.data.color = (1, .55, .28) if int(b) % 2 else (1, .38, .30); hug = e(b, 67.5, 68.7); sob = math.sin(2 * math.pi * 1.7 * t) * e(b, 69, 70) * (1 - .6 * e(b, 74, 76))
        # son
        if b < 65.2: x, y, yw = A1(t) if b >= 62 else (*S0, -math.pi / 2); ps = W1(t) if b >= 62 else PROUD; yw = yw if b < 64 else hold[2]
        else: u = A2(t)[0] / DU; x, y = track(hold, (SE, SY_), u); yw = mix(hold[2], -math.pi, e(b, 65.0, 66.0)); ps = W2(t)
        ps = add(ps, lean=11 * hug + 1.6 * sob + 1. * br, nk=20 * hug + 2 * sob); Js = body(s, ps, (x, y), yw, bulk=BIG)
        # dad: sees the light, looks, gets up holding the table, walks
        lk = e(b, 61.6, 62.6); st = up_(b); u = A3(t)[0] / DD_ if b > 66.4 else 0; D0 = (.10, 1.02); mid = track((.0, .42), D0, e(b, 64.6, 66.2)); root = track(mid, (DE, DY), u); pd = mix(add(sit, nk=-34 * lk, lean=-8 * lk + br), P(lean=30, nk=-10, nth=40, nkn=52, fth=30, fkn=50), e(b, 64.0, 64.8)); pd = mix(pd, add(PROUD, lean=7, nk=2), e(b, 64.7, 65.9)); pd = mix(pd, W3(t), e(b, 66.4, 66.8)); pd = add(pd, lean=11 * hug - 1.6 * sob, nk=12 * hug); yd = mix(-.22, .55, lk) * (1 - e(b, 66.4, 67.6)) ; yd = mix(yd, 0, hug)
        Jd = body(dd, pd, root, yd, bulk=1.08); rz = mix(.52, Jd['hip'].z, e(b, 64.2, 65.6)); kw = dict(rz=rz) if st < 1 else {}; Jd = body(dd, pd, root, yd, bulk=1.08, **kw)
        hs, hd = V(Js['neck']), V(Jd['neck']); pat = .030 * abs(math.sin(2 * math.pi * 1.0 * t)) * e(b, 70, 71)
        sr = V((hd.x - .15, root[1] + .06, hd.z - .20)); sl = V((hd.x - .13, root[1] - .13, hd.z - .10)); dr_ = V((hs.x + .13, y - .13, hs.z - .22 + pat)); dl = V((hs.x + .15, y + .05, hs.z - .06)); op2 = e(b, 66.6, 67.5) * (1 - hug)
        body(s, ps, (x, y), yw, bulk=BIG, r=V(lerpp(tuple(V(lerpp(tuple(Js['rh']), (x - .42, y + .22, 1.30), op2))), tuple(sr), hug)) if b > 66.4 else None, l=V(lerpp(tuple(V(lerpp(tuple(Js['lh']), (x - .40, y - .24, 1.18), op2))), tuple(sl), hug)) if b > 66.4 else None); tieon(TI, s, yw, ps['lean'], 1., BIG)
        q = V((.34, .30, 1.02)); tb = V((.36, .20, .80)); on = 1 - e(b, 61.8, 62.8); ho = e(b, 63.8, 64.3) * (1 - e(b, 65.4, 66.)); op3 = e(b, 66.9, 67.6) * (1 - hug); r_ = V(lerpp(tuple(Jd['rh']), tuple(q + V((-.02, -.05, -.06))), on)); r_ = V(lerpp(tuple(r_), tuple(tb), ho)); r_ = V(lerpp(tuple(r_), (root[0] + .42, root[1] - .22, 1.26), op3)); r_ = V(lerpp(tuple(r_), tuple(dr_), hug)); l_ = V(lerpp(tuple(Jd['lh']), (.33, .62, .80), ho)); l_ = V(lerpp(tuple(l_), (root[0] + .42, root[1] + .2, 1.34), op3)); l_ = V(lerpp(tuple(l_), tuple(dl), hug)); Jd = body(dd, pd, root, yd, bulk=1.08, r=r_, l=l_, **kw)
        ph(V(Jd['rh']) + V((.03, .02, .06)) if b < 62.4 else V((.42, .24, .79)), (0, 25 * D, 0) if b < 62.4 else (0, 88 * D, .3)); pe.default_value = 2.2 if b < 63 else .3; PL.data.energy = 3 if b < 63 else 0; bk = e(b, 64.3, 65.1); chg((-.02 - .34 * bk, .42 - .04 * bk, 0), (0, 0, .25 * bk))
        cm = Sp(b, (60, (.10, -2.35, 1.22)), (61.4, (.22, -2.45, 1.24)), (63.4, (1.30, -2.7, 1.40)), (65.2, (1.05, -2.9, 1.42)), (67.6, (.62, -2.5, 1.42)), (70, (.56, -1.75, 1.46)), (76, (.50, -1.15, 1.50))), Sp(b, (60, (.28, .42, 1.06)), (61.4, (.42, .5, 1.12)), (63.4, (1.62, 1.5, 1.22)), (65.2, (1.05, 1.2, 1.20)), (67.6, (.62, 1.2, 1.30)), (70, (.56, 1.2, 1.40)), (76, (.55, 1.2, 1.46))), Sp(b, (60, 36.), (63.4, 38.), (65.2, 44.), (67.6, 40.), (70, 37.), (76, 35.))
        return dict(cam=cm, shake=0, air=dict(halos=[], sat=1.1, top=.7, blur=0, focus=30, gain=1.15), figs=dict(hero=s, dad=dd))
    return upd
SETS = [(0, 6, s_pour), (6, 12, s_run), (12, 16, s_push), (16, 20, s_no), (20, 32, s_again), (32, 36, lambda c, k: s_run(c, k, True)), (36, 40, lambda c, k: s_push(c, k, True)), (40, 44, lambda c, k: s_no(c, k, True))] + [(44 + k, 45 + k, s_state(k)) for k in range(4)] + [(48, 60, s_tie), (60, 76, s_hug)]
SETS = tuple((T(a) - 1e-6, T(b) - 1e-6, f) for a, b, f in SETS); NF = int(math.ceil(76 * BT * 24))
