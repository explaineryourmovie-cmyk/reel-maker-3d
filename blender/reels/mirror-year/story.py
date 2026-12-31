"""AFTER WIN! (31 Dec, Anisagi's story): t = 200 + seconds since the glass burst, pictures 4000+; the mirror between his trainings t = 320+, pictures 5600+. Clock and pieces: glass.py. Sets come from full.py.
1.5 nobody in the empty frame | 5 the phone: 7 missed calls | 7 pours it away | 9 runs in the rain | 13 a piece is back | 13.5 push-ups, falls | 17 the pieces fall | 18 sofa, bottle, the voice in the piece on the floor | 25 runs | 29 | 29.5 push-ups | 33 | 33.5 runs | 36 silence | 37 last piece, he is whole, tie | 41 dad"""
import draft as DR, full as FU, glass as GL
from draft import *
from full import *
import rich, low as LW
from PIL import Image
SX = lambda t: (t - 200) / BT
def shift(f, new, old, slope=1.):
    """an older scene on the new clock"""
    def g(c, cam):
        u = f(c, cam); kn = [(new, old)] if not isinstance(new, tuple) else list(zip(new, old))
        def upd(t, a):
            b = SX(t); o = float(np.interp(b, [k[0] for k in kn], [k[1] for k in kn])) if len(kn) > 1 else old + (b - new) * slope; NOW['t'] = T(o); return u(T(o), T(o))
        return upd
    return g
def paint(img, a):
    h_, w_ = a.shape[:2]; img.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h_, w_, 1))], 2).astype(np.float32).ravel()); img.update()
def pieces(c, back=False):
    """black board + bright edge + the glass itself for every piece. returns put(b)"""
    blk = gloss('gboard', (.006, .007, .009), .9, coat=0); ed = gloss('gedge', (.55, .74, .80), .08, .35); ed2 = gloss('gedge2', (.02, .03, .035), .3); fc = gloss('gface', (.035, .05, .06), .42, .05, coat=0); O = []; rn = random.Random(8)
    import date31
    for i, p in enumerate(GL.C):
        cx, cz = p.centroid.coords[0]; mk = lambda q, th, m1, m2, y: (lambda o: (setattr(o, 'location', V((cx, GL.WY + y, GL.MZ + cz))), o)[1])(date31.slab(c, q, cx, cz, th, m1, m2, lambda u, v: (0, 0), 999))
        bd = mk(p.buffer(.002), .004, blk, blk, .012); q = p.buffer(-.004); rg = q.difference(q.buffer(-.0036)); ring = mk(rg, .006, ed, ed2, -.012); face = mk(q.buffer(-.004), .005, fc, ed, -.010); bd.visible_shadow = ring.visible_shadow = face.visible_shadow = False
        O.append((bd, ring, face, V((cx, GL.WY - .012, GL.MZ + cz)), V((rn.uniform(-.25, .25), -rn.uniform(.5, 1.0), rn.uniform(-.1, .5))), Euler([rn.uniform(-1, 1) * 5 for _ in range(3)])))
    def put(b, heal=0.):
        for i, (bd, ring, face, p0, v, r) in enumerate(O):
            on = GL.isin(i, b); outs = [z for a, z in GL.IN[i] if z < 90 and b >= z]; q = (b - outs[-1]) * BT if outs and not on else -1; fall = 0 <= q < 1.0; bd.hide_render = on or back; ring.hide_render = not (on or fall); face.hide_render = not (fall or (on and back)); d = v * q + V((0, 0, -3.6 * q * q)) if fall else V((0, 0, 0)); 
            for o in (ring, face): o.location = p0 + d; o.rotation_euler = Euler([x * q for x in r]) if fall else Euler((0, 0, 0))
        MATS['gedge'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .35 * (1 - heal)
        if heal >= 1: [setattr(q[1], 'hide_render', True) for q in O]
    return put
def bath2(c, cam, *a, **k):
    """the bathroom after the shout: no smashed window, no old cracks, the frame full of holes"""
    D_ = bath(c, cam, *a, **k); bad = ('shard', 'winfr', 'ckl', 'ckd', 'firesky4')
    for o in list(c.objects):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in bad: o.hide_render = True
    return D_
def ghost(D_): return [o for o in D_['c'].all_objects if o.type == 'MESH' and any(q and q.name.startswith('mirror') and 'dirt' not in q.name for q in o.data.materials)] if 'c' in D_ else []
# ---------- 1.5-4 : from inside the wall: he looks for himself, nobody is there
def s_empty(c, cam):
    D_ = bath2(c, cam); h, w, SY, SZ = (D_[k] for k in ('h', 'w', 'SY', 'SZ')); put = pieces(c, True); D_['dirt'].hide_render = True; WM = [o for o in list(c.objects) if o.type == 'MESH' and any(q and q.name.startswith('mirror') and 'dirt' not in q.name for q in o.data.materials)]; [setattr(o, 'hide_render', True) for o in WM]; [setattr(o.data, 'energy', o.data.energy * .8) for o in D_['Ls']]
    KY = light('SPOT', (.8, 2.4, 2.5), (0, .1, 1.4), 75, (.62, .78, 1), .06, c, 50, .5); light('SPOT', (-1.2, -2.6, 2.6), (0, .1, 1.5), 260, (1, .56, .30), .1, c, 50); wk = grime('tile3', (.13, .17, .16)); YW = -3.0; wx, wz, ww, wh = .42, 2.06, 1.95, 1.62
    for x0, x1, z0, z1 in ((-3.5, wx - ww / 2, 0, 3.8), (wx + ww / 2, 3.5, 0, 3.8), (wx - ww / 2, wx + ww / 2, 0, wz - wh / 2), (wx - ww / 2, wx + ww / 2, wz + wh / 2, 3.8)): rbox(((x0 + x1) / 2, YW, (z0 + z1) / 2), (x1 - x0, .08, z1 - z0), wk, c, r=0, idx=5)
    import firesky as FS; PW = (640, 560); sm_ = rich.picture('fwsky', Image.new('RGB', PW), .4, 1.0); SI = [n for n in sm_.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image; cd_ = card(c, (wx, YW - .25, wz), ww * 1.25, wh * 1.25, sm_, rot=(0, 0, math.pi), idx=6); wf = wood('winf2', (.10, .08, .06), 1, rough=.8, worn=1.5); b_ = Batch(c); [b_.box((wx + q * ww / 2, YW + .05, wz), (.06, .06, wh + .06), wf) for q in (-1, 0, 1)]; [b_.box((wx, YW + .05, wz + q * wh / 2), (ww + .06, .06, .06), wf) for q in (-1, 0, 1)]; b_.done(); FL_ = light('SPOT', (wx, YW + .2, wz + .1), (0, .1, 1.4), 0, (.90, .93, 1), .25, c, 60, .6)
    def upd(t, a):
        b = SX(t); br = math.sin(2 * math.pi * 1.3 * t); up = e(b, 1.7, 3.0); tn = e(b, 3.5, 4.5); p = add(mix(HALF, PROUD, .7 * up), lean=2.2 * br - 4, nk=2 * br - 12); k = e(b, 1.9, 2.7) * (1 - e(b, 2.9, 3.6)); J = reach(h, p, (0, .10), math.pi / 2 - 1.15 * tn, r=V((.10, 1.02, 1.80)), l=V((-.27, SY - .08, SZ + .06)), kr=k, kl=1 - tn, bulk=1.12); put(b); s = (b - 1.5) / 3.5; ts = (b - 1.5) * BT; paint(SI, FS.sky(FS.WIN_, ts, *PW)); lc = FS.light(FS.WIN_, ts); m_ = max(1e-3, max(lc)); FL_.data.energy = 30 + 420 * m_; FL_.data.color = tuple(lc / m_)
        return dict(cam=((-.20 + .12 * s, 2.52 + .34 * s, 1.74), (.03, .2, 1.60), 42.), shake=.05 * math.sin(60 * t) * math.exp(-(b - 1.5) * 3), air=dict(halos=[], sat=.95, top=.6, blur=.4, focus=30, gain=1.25), figs=dict(hero=h))
    return upd
# ---------- 4-6 : the phone from the opening, hours later
def pic_missed():
    from PIL import ImageDraw, ImageFont, Image as PI
    F = lambda n, z: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts', n), z); a = np.linspace(0, 1, 1520)[:, None, None]; g = np.array([16, 26, 48]) * (1 - a) + np.array([44, 30, 52]) * a; im = PI.fromarray(np.broadcast_to(g, (1520, 740, 3)).astype('uint8')); d = ImageDraw.Draw(im); d.text((370, 250), '00:01', font=F('Inter-SemiBold.otf', 190), fill=(236, 240, 246), anchor='mm'); d.text((370, 390), 'Friday 1 January', font=F('Inter-Regular.otf', 50), fill=(200, 208, 220), anchor='mm')
    d.rounded_rectangle((26, 560, 714, 990), 56, fill=(236, 240, 244)); d.ellipse((66, 602, 176, 712), fill=(0, 168, 130)); d.text((121, 656), 'D', font=F('Inter-SemiBold.otf', 66), fill=(255, 255, 255), anchor='mm'); d.text((206, 656), 'Dad', font=F('Inter-SemiBold.otf', 66), fill=(16, 20, 26), anchor='lm'); [d.text((66, 790 + 96 * i), s, font=F('Inter-SemiBold.otf', 86), fill=(196, 28, 34), anchor='lm') for i, s in enumerate(('7 missed', 'calls'))]; return rich.picture('lock7', im, .10, 1.5)
def s_missed(c, cam):
    import opening as OP
    k0 = OP.pic_lock; OP.pic_lock = lambda on: pic_missed() if on else k0(0); u = OP.s_open(c, cam); OP.pic_lock = k0
    def upd(t, a):
        s = SX(t) - 5; r = u(500 + 5.4 + s * BT, 0); loc, tgt, fov = r['cam']; tg = V(tgt); r['cam'] = (tuple(tg + (V(loc) - tg) * (1.12 - .10 * s / 2)), tgt, fov); r['shake'] = .0012 * math.sin(2 * math.pi * 24 * t) * ((s * BT) % .5 < .28); return r
    return upd
# ---------- the mirror between the trainings
STM = (dict(clean=0, tee=(.21, .072, .028), k=1., bulk=1.12), dict(clean=.45, tee=(.17, .12, .10), k=.6, bulk=1.17), dict(clean=.7, dress=dict(tee=(.10, .15, .22), shorts=(.02, .025, .04), emit=.0), bulk=1.24))
def s_mirror2(k):
    def f(c, cam):
        S_ = STM[k]; D_ = bath2(c, cam, clean=S_['clean'], tee=S_.get('tee'), k=S_.get('k', 1.), dress=S_.get('dress'), day=None, bottles=k < 1); h, SY, SZ = (D_[q] for q in ('h', 'SY', 'SZ')); put = pieces(c); light('SPOT', (-.6, -2.4, 2.7), (.05, .3, 1.5), (110, 90, 60)[k], (1, .66, .42), .1, c, 46, .5); light('SPOT', (-.5, 1.25, 2.3), (.10, 1.88, 1.5), (26, 34, 44)[k], (.80, .92, 1) if k < 2 else (1, .84, .62), .06, c, 70, .6); [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', (.30, .30, .28, 1)) for m in bpy.data.materials if k == 2 and m.name.split('.')[0] == 'cera' and not m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links]
        for o in D_['Ls']: o.data.energy *= (1.25, .9, .62)[k]
        def upd(t, a):
            b = GL.BM(t); br = math.sin(2 * math.pi * 1.7 * t); jl = sum(math.exp(-(b - q) * 5) for q in GL.HIT if b >= q); dr = e(b, 17.1, 17.9) if b < 20 else 0
            P_ = (add(HALF, lean=3 * br + 14 * dr, nk=-8 + 3 * br + 34 * dr), add(mix(HALF, PROUD, .55), lean=2.2 * br, nk=-6 + 2 * br), add(PROUD, lean=1.2 * br, nk=1.2 * br - 3))[k]; P_ = add(P_, lean=-3 * jl, nk=-4 * jl); root = (.12, .16)
            J = body(h, P_, root, math.pi / 2, bulk=S_['bulk']); hold = 1 if k == 0 else 0
            if hold: J = body(h, P_, root, math.pi / 2, r=V((.27, SY - .08, SZ + .06)), l=V((-.27, SY - .08, SZ + .06)), bulk=S_['bulk'])
            refl(D_, P_, J, root, math.pi / 2, bulk=S_['bulk']); put(b); c_ = GL.cam(b)
            return dict(cam=c_, shake=0, air=dict(halos=[], sat=1.0, top=.6, blur=0, focus=30, gain=1.25), figs=dict(hero=h))
        return upd
    return f
# ---------- 9 / 25 / 33.5 : rain
def s_rain(b0, b1, look_):
    def f(c, cam):
        from rich import city, lamp, wires, street_things, Rain
        hard = look_ > 0; world((.08, .11, .2), .42); X0, X1 = -11, 14; city(c, X0, X1, seed=3 + look_, skyk=dict(lo=(.24, .24, .40), mid=(.09, .11, .22), hi=(.03, .035, .08), e=.5, name='skyl')); wires(c, x0=X0, x1=X1); [street_things(c, k, X=(X0 + 3.4 + k * 5.2, X0 + 7 + k * 5.2)) for k in range(4)]; HL = [lamp(c, x, e=330)[1] for x in (-6.4, -1.9, 2.6, 7.0)]
        if look_ == 2: h = Actor('hero', c, **{**HERO, 'tee': (.10, .15, .22), 'shorts': (.02, .025, .04), 'emit': 0})
        else: ruined('hero', **(dict(tee=(.17, .12, .10), k=.6) if hard else {})); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .09 if not hard else .02)
        bulk = (1.12, 1.17, 1.24)[look_]; kl = light('AREA', (0, -4, 4), (0, 0, 1), 85, (.66, .76, 1), 2, c); kl.visible_glossy = False; rim = light('SPOT', (0, 3.2, 3.2), (0, -.4, 1), 1500 if hard else 1000, (.5, .66, 1), .15, c, 50); warm = light('SPOT', (0, -3, 1.0), (0, 0, 1), 260 if hard else 90, (1, .62, .30), .1, c, 40); rn_ = Rain(c, 620)
        US = lambda t: (SX(t) - b0) * 1.5 + 6; BX = gait_run(6)[1] + (3.0 if hard else 2.4); X = lambda u: gait_run(u)[1] - BX; YR = -.4; steps = [(X(k) + reelkit.leg(0, True)[0], T(b0 + (k - 6) / 1.5)) for k in range(5, 14)]; [rn_.burst((x + .02, YR - .05 * (-1) ** k, 0), ts, 46 if hard else 34, 3.0 if hard else 2.5, .016, 1.05, 20 + k) for k, (x, ts) in enumerate(steps)]
        xe = X(US(T(b1)))
        def upd(t, a):
            b = SX(t); u = US(t); p, _, z = gait_run(u); x = X(u); tired = (1 - .0) * e(b, b0 + 1.5, b1) if not hard else 0; p = add(p, lean=(6 + 7 * tired) if not hard else 9, nk=-6 + 10 * tired); h.pose(p, (x, YR), 0, rz=z, bulk=bulk); J = h.J; hd = V(J['head']); s = (b - b0) / (b1 - b0); kl.location.x = x; rim.location.x = x - .8; warm.location.x = x + 1.6; warm.rotation_euler = (V((x, YR, 1.2)) - V(warm.location)).to_track_quat('-Z', 'Y').to_euler(); cx = x + .4; rn_.put(t, cx, [(hd, .165), (J['ns'], .08)], on=1.0)
            puff = [(hd + V((.2 + .35 * q, -.05, -.06 + .1 * q)), .05 + .13 * q, (.8, .88, 1), .32 * math.sin(math.pi * q)) for j in range(3) for q in [((t * 1.35 + j / 3) % 1)]]; bob = .010 * math.sin(2 * math.pi * 1.5 / BT * t)
            if look_ == 0: cm = (x + 2.3 - .3 * s, -4.4 + .5 * s, .62), (x + .22, YR, 1.0), 31.   # beside him, low over the wet street
            elif look_ == 1:   # one arc: from in front of him, round to his side, so close the drops hit the glass
                an = mix(-.60, -1.20, ss(s)); R_ = mix(3.5, 3.1, s); cm = (x + .15 + R_ * math.cos(an), YR + R_ * math.sin(an), mix(.50, .85, s)), (x + .12, YR, 1.02), 36.
            else: an = -.30; R_ = mix(3.1, 2.3, s); cm = (x + R_ * math.cos(an), YR + R_ * math.sin(an), .95), (x + .05, YR, 1.22), 34.
            return dict(cam=cm, shake=bob, roll=0, air=dict(shafts=[], halos=[(q, .20, (1, .75, .45), .5) for q in HL] + puff, focus=9.0 if look_ == 0 else 30, blur=.9 if look_ == 0 else .3, top=.6, sat=1.0, gain=1.2), figs=dict(hero=h))
        return upd
    return f
# ---------- 13.5 / 29.5 : push-ups
def s_floor(win):
    def f(c, cam):
        his_room2(c, False)
        if win: ruined('hero', tee=(.17, .12, .10), k=.6); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .0)
        else: ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .07)
        fallenlamp(c, .9, V((.46, -.24, .38))) if not win else None; light('AREA', (-2.2, -5, 3.4), (-.6, 0, .6), 62 if not win else 70, (.36, .46, .72), 2.5, c); swt = gloss('sweat', (.6, .8, 1), .05, .3); dps = [new(ball(), swt, c, 999) for _ in range(9)]; light('SPOT', (-1.9, 1.0, 2.2), (-.5, -1., .2), 90 if not win else 260, (.4, .55, 1), .1, c, 60); light('SPOT', (1.6, -2.6, 1.7), (-.5, -1., .3), 90 if not win else 240, (1, .60, .30), .06, c, 40, .5)
        def upd(t, a):
            b = SX(t)
            if win: u = b - 30; q = u % 1; up = (.5 + .5 * math.cos(2 * math.pi * (q + .5))) ** .85; J = pushup(h, FLOOR, .05 + .95 * up, 0, nk=-34, bulk=1.17); hit = math.exp(-((b - .0) % 1) * 7)   # chest down between the beats, arms lock ON the beat
            else: tr = .025 * math.sin(2 * math.pi * 11 * t) * e(b, 15.2, 15.9); up = Sp(b, (13.4, .55), (14, 1.), (14.5, .10), (15.05, .95), (15.5, .10), (16.15, .52), (16.42, .55), (16.62, .06), (16.8, 0), (18, 0)); down = e(b, 16.45, 16.75); J = pushup(h, FLOOR, max(0, up + tr), e(b, 15.6, 16.2) * (1 - down) * .8, nk=mix(-26, -4, e(b, 15.4, 16.)) + 10 * down, slip=.16 * down); hit = 0
            hd = V(J['head'])
            for k, d in enumerate(dps): q = (t * 1.7 + k * .137) % 1; zz = hd.z - .13 - 2.2 * q * q; d.matrix_world = Matrix.Translation(V((hd.x + .05 + .05 * math.sin(k * 2.2), hd.y - .10 + .06 * math.cos(k * 1.7), max(.008, zz)))) @ Matrix.Diagonal((.0065, .0065, .011 if zz > .01 else .002, 1))
            if win: s = (b - 29.4) / 3.6; cm = ((1.55 - .25 * s, -2.75 - .1 * s, .20), (-.16, -1.02, .44), 34.)   # from the floor, in front of him: he comes down to us and goes up on the beat
            else: s = (b - 13.4) / 3.6; cm = ((1.25 - .18 * s, -3.7 + .3 * s, .34), (-.36 + .16 * s, -.95, .46 - .10 * s), 27.)
            return dict(cam=cm, shake=.03 * math.sin(60 * t) * (math.exp(-max(0, b - 16.62) * 5) * (b > 16.62) + .3 * hit * win), air=dict(halos=[], sat=.98, top=.6, gain=1.25, blur=.3, focus=30), figs=dict(hero=h))
        return upd
    return f
# ---------- 18-25 : back on the sofa. The one in the piece of glass speaks
def ghostpics():
    P_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ghost'); return [rich.picture('gh%03d' % k, Image.open(P_ + '/g%03d.jpg' % k).convert('RGB'), .10, 1.25) for k in range(len([q for q in os.listdir(P_) if q[0] == 'g']))]
def s_ghost(c, cam):
    """only for the pictures inside the piece of glass (t = 420 + seconds since b 18, pictures 6600+, kept as ghost/g000.jpg ...)"""
    world((.05, .08, .13), .3); wk = grime('tile4', (.10, .14, .135)); rbox((0, 1.2, 1.5), (5, .06, 4), wk, c, r=0, idx=1); ruined('mirror', k=.3); w = Actor('mirror', c, sc=1.0, **{**HERO, 'emit': 0}); light('SPOT', (0, -.5, 3.0), (0, 0, 1.4), 120, (.72, .95, .82), .06, c, 60, .5); light('SPOT', (-1.6, -2.2, 1.0), (0, 0, 1.5), 70, (.6, .78, 1), .05, c, 40, .5); light('SPOT', (1.5, .8, 2.4), (0, 0, 1.5), 120, (.45, .65, 1), .05, c, 50, .5)
    WD = [18.9 - 18 + q / BT for q in (.0, .28, .62, .95)] + [22.0 - 18 + q / BT for q in (.0, .35, .8)]
    def upd(t, a):
        b = (t - 420) / BT; sp_ = sum(math.exp(-((b - q) / .28) ** 2) for q in WD); p = add(PROUD, lean=5 + 5 * sp_ + 1.5 * math.sin(1.9 * t), nk=12 + 9 * sp_); w.pose(p, (0, 0), -math.pi / 2 + .22 + .10 * math.sin(1.3 * t), bulk=1.24); hd = V(w.J['head']); return dict(cam=((.04, -1.95, 1.52), (0, 0, 1.50), 30.), air=dict(halos=[], sat=.9, top=0, blur=0, focus=30, gain=1.3), figs=dict(mirror=w))
    return upd
def s_sofa(c, cam):
    wc = LW.wallclock; LW.wallclock = lambda c_, x, z, **k: WC(c_, x, z, **{**k, 'hour': 4.3}); his_room2(c, False); LW.wallclock = wc; ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .11); GP = ghostpics(); fallenlamp(c, .5, V((.62, .06, .38))); light('AREA', (-2.2, -5, 3.4), (-.2, 0, 1), 46, (.36, .46, .72), 2.5, c); light('SPOT', (-2.6, -1.2, 2.7), (-.9, .6, .9), 260, (.52, .68, 1), .08, c, 44, .5); light('SPOT', (1.2, -1.0, 2.2), (-.9, .6, .9), 80, (1, .56, .28), .08, c, 40, .5); bo = grp(c, lambda: beer(c, (0, 0, 0), 1.35, 'green', .55, seed=40))
    import date31; from shapely.geometry import Polygon
    PG = Polygon([(-.20, 0), (.13, -.0), (.22, .16), (.16, .44), (.03, .60), (-.12, .47), (-.23, .22)]); fcm = GP[0]; edm = gloss('gedge', (.62, .82, .88), .08, .9); uv = lambda u, v: (u / .48 + .5, v / .64 + .03); sh = date31.slab(c, PG, 0, 0, .012, fcm, edm, uv, 990); rg = date31.slab(c, PG.difference(PG.buffer(-.007)), 0, 0, .016, edm, edm, uv, 999); SP0 = V((.02, -2.55, .012)); gl_ = light('AREA', SP0 + V((-.05, .15, .5)), (-.9, .6, .8), 9, (.62, .85, .95), .4, c)
    for o in (sh, rg): o.location = SP0; o.rotation_euler = (-.20, 0, -.14)
    sit = P(lean=34, nk=34, nth=84, nkn=80, fth=78, fkn=68); H0 = V((-.98, .66, .55)); f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); sd = V((f.y, -f.x, 0))
    def upd(t, a):
        b = SX(t); sip = e(b, 18.0, 18.9) * (1 - e(b, 19.0, 20.0)); lk = e(b, 19.0, 20.2); dn = e(b, 23.4, 24.2); p = add(sit, lean=-14 * sip - 8 * lk + 6 * dn + 1.2 * math.sin(1.9 * t), nk=-34 * sip - 12 * lk + 16 * dn); h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1, breath=0); hd, kn = V(h.J['head']), V(h.J['nk']); rest = kn + f * .06 + up * .24 + sd * .10; mou = hd + f * .22 + sd * .06 - up * .02; fl_ = V((-.36, -.40, .30)); g = rest.lerp(mou, sip).lerp(fl_, dn); h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1, breath=0, nh=g, fh=V(h.J['fk']) + V((-.03, .02, .08))); g = V(h.J['nh']); th = mix(8, -72, sip) * D * (1 - dn); M = Matrix.Rotation(th, 3, sd); bo(g - M @ V((0, 0, .245)), tuple(M.to_euler()))
        k = int(max(0, min(len(GP) - 1, (b - 18) * BT * 30 + .5))); sh.data.materials[0] = GP[k]; s = ss((b - 18) / 7)
        return dict(cam=((.10 - .02 * s, -4.55 + .55 * s, .50 + .02 * s), (-.34 + .12 * s, .2, .78 - .14 * s), 34.), shake=0, air=dict(halos=[], sat=.95, top=.6, gain=1.3, blur=.0, focus=30), figs=dict(hero=h))
    return upd
# ---------- 37-41 : whole
def s_whole(c, cam):
    D_ = bath2(c, cam, clean=1., dress=SUITED, day=None, bottles=False); h, w, SY, SZ, WY = (D_[q] for q in ('h', 'w', 'SY', 'SZ', 'WY')); put = pieces(c); D_['dirt'].hide_render = True; T1, T2 = grp(c, lambda: tie(c, (.42, .02, .03))), grp(c, lambda: tie(c, (.42, .02, .03)))
    for o in D_['Ls']: o.data.color = lerpp(tuple(o.data.color), (1, .84, .62), .8); o.data.energy *= 1.15
    light('SPOT', (-.6, -2.4, 2.7), (.05, .3, 1.5), 105, (1, .74, .48), .1, c, 46, .5); light('SPOT', (-.5, 1.22, 2.45), (.08, 1.9, 1.45), 74, (1, .82, .58), .08, c, 75, .6); light('SPOT', (.9, 2.7, 2.8), (0, 1.8, 1.5), 120, (1, .72, .42), .1, c, 60, .5); light('AREA', (0, 1.6, 3.0), (0, 2.6, 1.2), 30, (1, .80, .56), 1.2, c)
    def upd(t, a):
        b = SX(t); up = Sp(b, (36.9, .55), (38, .62), (39, 1.), (41, 1.)); on = 1 - e(b, 39.3, 40.0); ch = e(b, 38.4, 39) * (1 - e(b, 39.4, 40.2)); nod = e(b, 40.0, 40.4) - e(b, 40.45, 40.9); p = add(PROUD, nk=-9 * ch + 16 * nod, lean=-1.5 * ch); root = (.08, .12); yaw = math.pi / 2; J = body(h, p, root, yaw, bulk=BIG); nk = V(J['neck']); kn = nk - V((0, 0, .075 + .20 * (1 - up))) + V((0, .16, 0)); R_, L_ = V(J['rh']), V(J['lh']); r = V(lerpp(tuple(R_), tuple(kn + V((.035, 0, .01))), on)); l = V(lerpp(tuple(L_), tuple(kn - V((.02, 0, .16))), on)); J = body(h, p, root, yaw, r=r, l=l, bulk=BIG); tieon(T1, h, yaw, p['lean'], up, BIG); refl(D_, p, J, root, yaw, bulk=BIG); tieon(T2, w, -yaw, p['lean'], up, BIG); put(98, heal=e(b, 37.05, 38.4))
        c0 = GL.cam(b); z = e(b, 37.6, 40.8); c_ = (lerpp(c0[0], (-.62, -.62, 1.62), z), lerpp(c0[1], (-.04, 1.4, 1.50), z), mix(c0[2], 36., z)); return dict(cam=c_, shake=.0, air=dict(halos=[], sat=1.08, top=.6, blur=0, focus=30, gain=1.05), figs=dict(hero=h, mirror=w))
    return upd
# ---------- 51-57 : a year later, midnight again: outside, dark, the sky opens over them
def s_end(c, cam):
    import firesky as FS
    own = set(); A0, tie0 = FU.Actor, FU.tie
    def rec(fn):
        def g(*a, **k): n0 = {o.name for o in bpy.data.objects}; r = fn(*a, **k); own.update({o.name for o in bpy.data.objects} - n0); return r
        return g
    FU.Actor, FU.tie = rec(A0), rec(tie0); u = FU.s_hug(c, cam); FU.Actor, FU.tie = A0, tie0; keep = []
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': keep.append(o)
        elif o.type == 'MESH' and o.name not in own: o.hide_render = True
    world((.02, .02, .05), .25); fl = wood('deck', (.05, .032, .022), 2, rough=.35); rbox((.5, -1, -.03), (12, 8, .06), fl, c, r=0, idx=2); ir = gloss('rail', (.012, .012, .016), .4); b_ = Batch(c); [b_.box((.5, 2.35, z), (12, .06, .06), ir) for z in (1.02, .16)]; [b_.box((-5.3 + k * .24, 2.35, .59), (.03, .03, .84), ir) for k in range(49)]; [b_.box((-5.3 + k * 2.4, 2.35, .55), (.10, .10, 1.10), ir) for k in range(6)]; b_.done()
    rn = random.Random(5); hs = gloss('houses', (.008, .009, .014), .9, coat=0); wl = gloss('hwin', (1, .66, .30), .5, 1.1); b_ = Batch(c); b2 = Batch(c, 999); x = -7.
    while x < 8:
        w_, h_ = rn.uniform(.8, 1.6), rn.uniform(.5, 1.9); b_.box((x + w_ / 2, 11, h_ / 2 - .4), (w_, .5, h_ + .8), hs); [b2.box((x + rn.uniform(.15, w_ - .15), 10.7, rn.uniform(-.2, h_ - .15)), (.07, .02, .10), wl) for _ in range(rn.randrange(1, 5))]; x += w_
    b_.done(); b2.done(); SW_, SH_ = 1080, 1920; sk = rich.picture('endsky', Image.new('RGB', (SW_, SH_)), 1., 1.0); SI = [n for n in sk.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image; card(c, (.55, 14, 5.6), 8.55, 15.2, sk, idx=4)
    BK = light('AREA', (.55, 3.6, 3.4), (.55, 1.2, 1.2), 0, (1, .7, .4), 2.4, c); BK.visible_glossy = False; SL, SR = light('SPOT', (-2.2, 3.0, 2.6), (.5, 1.2, 1.2), 0, (1, .5, .3), .3, c, 50, .5), light('SPOT', (3.2, 3.0, 2.6), (.5, 1.2, 1.2), 0, (1, .5, .3), .3, c, 50, .5); FR = light('AREA', (.5, -4, 2.2), (.5, 1.2, 1.1), 0, (1, .7, .5), 3, c)
    def upd(t, a):
        b = SX(t); s = (b - 51) * BT; r = u(T(71.5 + (b - 51) * .5), 0); [setattr(o.data, 'energy', 0) for o in keep]; paint(SI, FS.sky(FS.END, s + 1 / 60, SW_, SH_)); lc = FS.light(FS.END, s + 1 / 60); m_ = max(1e-3, max(lc)); col = tuple(lc / m_); m_ = min(m_, 2.2)
        for L, k in ((BK, 330), (SL, 900), (SR, 900), (FR, 10)): L.data.energy = k * (.10 + m_); L.data.color = col
        z = e(b, 51.0, 55.2); loc, tgt, fov = r['cam']; c0 = (V(loc), V(tgt), fov); c1 = (V((.55, -4.3, 1.05)), V((.55, 1.2, 2.22)), 41.); loc = c0[0].lerp(c1[0], z); tgt = c0[1].lerp(c1[1], z)
        return dict(cam=(tuple(loc), tuple(tgt), mix(c0[2], c1[2], z)), shake=0, air=dict(halos=[], sat=1.08, top=0, blur=0, focus=30, gain=1.1), figs=r['figs'])
    return upd
SETS = [(1.5, 5, s_empty), (5, 7, s_missed), (7, 9, None), (9, 13.02, s_rain(9, 13, 0)), (13.4, 17, s_floor(False)), (18, 25, s_sofa), (25, 29.02, s_rain(25, 29, 1)), (29.4, 33.02, s_floor(True)), (33.4, 36.02, s_rain(33.5, 36, 2)), (36.9, 41, s_whole), (41, 51, shift(s_hug, (41, 45.2, 48.7, 51), (60.9, 65.2, 68.7, 71.5))), (50.95, 58.2, s_end)]
def s_pour2(c, cam):
    """the same pouring, but the frame is empty"""
    K0 = FU.bath; FU.bath = bath2; u = FU.s_pour(c, cam); FU.bath = K0; put = pieces(c)
    def upd(t, a):
        b = SX(t); o = 1.9 + (b - 7) * 1.55; NOW['t'] = T(o); r = u(T(o), T(o)); put(b); r['shake'] = 0; s = (b - 7) / 2; r['cam'] = ((-1.62 + .16 * s, -.30 + .06 * s, 1.62), (.06, .52, 1.22), 40.); return r
    return upd
SETS = [(a, b, s_pour2 if f is None else f) for a, b, f in SETS]
SETS = tuple((T(a) - 1e-6, T(b) - 1e-6, f) for a, b, f in SETS) + tuple((GL.TM(a) - 1e-6, GL.TM(b) - 1e-6, s_mirror2(k)) for a, b, k in ((12.4, 14.05, 0), (17, 18.05, 0), (28.4, 30.05, 1), (32.4, 34.05, 2), (35.4, 37.05, 2))) + ((420, 424, s_ghost),)
from story_need import num, need
