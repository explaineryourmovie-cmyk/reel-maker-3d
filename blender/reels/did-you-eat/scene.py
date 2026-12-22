"""DID YOU EAT? (2026-12-22, own idea): he tells mom he ate chicken, over plain noodles. She says she is full, over an empty plate. He finds out, fails three times,
keeps going, and comes home with food. The lie of the first second is true in the last one.
stills: python3 scene.py --times 0.5,6 --rs 1 --spp 4 --out /tmp/s    gates: python3 ../../tools/run_gates.py .    times: mkplan.py writes plan.json from beat numbers"""
import sys, os
sys.path.insert(0, os.environ.get('KIT') or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ('../tools', '../../tools')) if os.path.isdir(p)))
from reelkit import *
import detail
Y = -8.6; GREY = dict(body=(.5, .52, .58), far=(.3, .31, .36)); SIT_ = P(nth=80, nkn=82, fth=70, fkn=64)
SUIT = dict(sc=1.02, tee=(.05, .06, .1), shorts=(.04, .045, .07), pants=True, shoes=(.05, .04, .04), **GREY)
POOR = dict(wall=(.2, .21, .3), floor=(.17, .11, .09), trim=(.4, .38, .45)); MOMS = dict(wall=(.4, .29, .21), floor=(.24, .13, .08), trim=(.68, .6, .5))
def hero(c, **k): return Actor('hero', c, **{**HERO, **k})
class Mom(Mum):   # breathes like Actor
    def pose(s, p, *a, breath=.5, **k): q = dict(p); w = 2 * math.pi * .33 * NOW['t']; q['lean'] += breath * math.sin(w); q['nk'] += breath * .8 * math.sin(w * 1.3 + 1); return super().pose(q, *a, **k)
def mom(c): return Mom('mom', c)
def b_(n): return R.bt(n)
def grp(c, fn): return group(c, fn, (0, 0, 0))
MC = (40, 120, 130)   # colour of mom's profile picture
# ---------- 0-10 his room: the lie ----------
def his_room(c):
    world((.12, .13, .26), .45); room(c, **POOR, door=0, window=((.12, .18, .46), 1.0), hall=(1, .7, .4), hall_e=.8, detail=.5)
    box((-1.62, .55, .24), (.6, 1.7, .4), mat('bed', (.12, .13, .2), rough=.95), c); box((-1.6, .55, .47), (.58, 1.66, .1), mat('matt', (.4, .4, .46), rough=.95), c)
    tb = grp(c, lambda: table(c, 0, 0, .9, .6, .76, (.27, .15, .09))); bw = grp(c, lambda: noodles(c, (0, 0, 0), .34)); st = grp(c, lambda: chair(c, 0, 0, 1, (.2, .13, .1)))
    pk = grp(c, lambda: (box((0, 0, .02), (.2, .15, .035), mat('pack', (.7, .12, .08), .04), c), box((0, -.02, .042), (.13, .05, .006), mat('packl', (.95, .85, .5), .1), c)))
    fk = grp(c, lambda: (along(new(tube(), mat('fork', (.75, .77, .82), .1), c, nid()), (0, 0, 0), (0, 0, .2), .011), box((0, 0, -.02), (.045, .012, .06), mat('fork', (1, 1, 1)), c)))
    return tb, bw, pk, st, fk
TX = .36
def s_room(c, cam):
    tb, bw, pk, st, fk = his_room(c); h = hero(c); ph, em, L = phone(c); tb((TX, .02, 0)); bw((.26, -.04, .76)); pk((.62, -.12, .76), (0, 0, .4)); st((-.5, -.25, 0))
    light('SPOT', (.2, -1.6, 3.6), (.1, -.1, .8), 260, (1, .74, .46), .25, c, 44); light('AREA', (-2, -5, 3.4), (0, 0, 1), 95, (.62, .7, 1), 2, c); T0 = 'Yes mom, chicken today'
    def upd(t, a):
        r = R.beat(t); n = int(K(r, (.2, 0.), (1.8, len(T0), 'l'))); eat = K(r, (6.0, 0.), (6.6, 1.)); st_ = .02 * math.sin(t * 6)
        h.pose(add(SIT_, lean=10 + 3 * eat, nk=K(r, (0, 20.), (1.9, 20.), (2.6, 30.), (6.6, 26.), (7.5, 12., 'b'))), (-.48, -.25), 0, rz=.6, nh=(.06, -.48, 1.12 + .012 * abs(math.sin(t * 22)) * (r < 1.8)), fh=(.2 + st_, .06, 1.02 + .03 * math.sin(t * 5)))
        H = h.J['nh']; q = H + V((.05, .02, .1)); ph(q, (0, -24 * D, 0)); L.location = H + V((0, -.2, .24)); L.data.energy = 7; fk(h.J['fh'] + V((.05, 0, -.14)), (0, -14 * D, 0))
        M = [('Did you eat?', 0, '21:47', 0, False)] + ([(T0, 1, '21:47', 1 if r < 2.7 else 2, False)] if r >= 1.95 else []) + ([("Good. I'm full too", 0, '21:48', 0, True)] if r >= 7.0 else [])
        d = dict(cam=((0, Y, 1.75), (.02, 0, 1.5), K(r, (0, 30.), (10, 27.5, 'l'))), caps=wa(name='Mom', col=MC, dy=K(r, (-.16, 110.), (.4, 0., 'o')), msgs=M, an=[1, K(r, (1.95, 0.), (2.35, 1., 'b')), K(r, (7.0, 0.), (7.4, 1., 'b'))], body=400, bar=(T0[:n] + ('|' if math.sin(t * 20) > -.3 else '')) if r < 1.95 else '', typing=t if 6.4 < r < 7.0 else None),
                 air=dict(halos=[(H + V((.05, 0, .1)), .2, (.5, .75, 1), .5), ((.26, 0, .98), .2, (1, .75, .4), .16)], sat=1.2, top=.7), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)])
        if 4.5 <= r < 6.4: close(d, (.3, Y, 3.2), (.3, 0, .92), K(r, (4.5, 9.2), (6.4, 8., 'l')), caps=pop('"CHICKEN TODAY"', (.5, .16), 1.5, t, R.at(t, 4.45)), air=dict(sat=1.2, top=.6, blur=.5, halos=[((.26, 0, 1.05), .3, (1, .8, .5), .14)]))
        return d
    return upd
# ---------- 10-18 mom's kitchen, seen through his phone ----------
MX, MS = -.55, .2   # table, her seat
def kitchen(c, warm=1.0):
    world((.3, .2, .16), .42); sd = room(c, **MOMS, door=0, window=((.1, .14, .36), 1.0), hall=(1, .74, .46), hall_e=.85, detail=.5); K_ = dict(sat=.75, val=.72, tint=(.4, .29, .21), pull=.3)
    pack(c, 'kaykit_restaurant/kitchencounter_straight_a_decorated', (-1.22, 1.22, 0), w=.72, **K_); pack(c, 'kaykit_restaurant/stove_multi_decorated', (-.46, 1.22, 0), w=.72, **K_)
    table(c, MX, 0, .86, .62, .76, (.4, .21, .1)); sc = grp(c, lambda: chair(c, 0, 0, -1)); sc((MS + .04, -.2, 0)); chair(c, -1.24, -.12, 1)
    k1 = light('SPOT', (-.3, -1.5, 3.7), (-.2, 0, .8), 330 * warm, (1, .87, .7), .25, c, 48); light('AREA', (-2, -6, 3.2), (0, 0, 1), 120 * warm, (1, .9, .8), 2, c); return sd, k1, sc
def s_mom(c, cam):
    kitchen(c); m = mom(c); plate(c, (-.36, -.12, .76), .32); pt = group(c, lambda: pack(c, 'kaykit_restaurant/pot_a', (0, 0, 0), w=.36, **FOOD), (0, 0, .1)); plate(c, (-.88, -.05, .76), .28)
    def upd(t, a):
        r = R.beat(t); tip = K(r, (.0, .55), (.8, 1.), (3.1, 1.), (3.7, 0.)); dn = K(r, (3.1, 0.), (3.9, 1.)); shk = .025 * sum(math.sin((r - q) * 12) * math.exp(-(r - q) * 4) for q in (1, 2, 3) if r > q) * (r < 3.6); cry = K(r, (4.6, 0.), (5.6, 1.)); sob = osc(t, 2.1, 1.7) * cry
        pp = mix((-.36, -.14, 1.16 + shk), (-.62, .08, .87), dn); pt(pp, (0, -112 * D * tip, 0)); gp = V(pp) + V((.17 * (1 - .4 * tip), -.03, .03))
        nh = mix(tuple(gp), (.0, -.36, 1.27), cry); fh = mix(tuple(gp + V((0, .13, 0))), (.0, -.06, 1.27), cry)
        m.pose(add(SIT_, lean=6 + 9 * cry + sob, nk=K(r, (0, 14.), (3, 22.), (4.4, 30.), (5.6, 34.))), (MS, -.2), math.pi, rz=.6, nh=nh, fh=fh)
        k = K(r, (0, .7), (1.7, .74, 'l'), (3.1, 1.13, 's'))
        cap = pop('MOM CALLED BY ACCIDENT', (.5, .065), 1.25, t, R.at(t, .1), R.at(t, 2.7)) + pop('"I\'M FULL TOO"', (.5, .12), 1.5, t, R.at(t, 3.3))
        d = dict(cam=((0, Y, 1.7), (-.28, 0, 1.34), K(r, (0, 26.), (3, 27.), (8, 22.5, 'l'))), caps=[('PHONE', dict(name='Mom', sub='00:0%d' % (2 + int(r / 2))), k)] + cap, air=dict(halos=[((-.36, 0, .85), .3, (1, .8, .5), .12)], sat=1.15, top=.65), figs=dict(mom=m))
        if 3.4 <= r < 4.9: close(d, (-.36, Y, 3.4), (-.36, 0, .86), K(r, (3.4, 8.4), (4.9, 7.4, 'l')))   # nothing on her plate
        return d
    return upd
# ---------- 18-29 he sees it. silence. drop ----------
def s_dark(c, cam):
    tb, bw, pk, st, fk = his_room(c); h = hero(c); ph, em, L = phone(c); bg = S.world.node_tree.nodes['Background']; sky = MATS['sky'].node_tree.nodes['Principled BSDF'].inputs
    k1 = light('SPOT', (.2, -1.6, 3.6), (.1, -.1, .8), 260, (1, .74, .46), .25, c, 44); k2 = light('AREA', (-2, -5, 3.4), (0, 0, 1), 95, (.62, .7, 1), 2, c); red = light('POINT', (-.1, -.9, .15), None, 0, (1, .1, .03), .25, c); sun = light('SPOT', (-1.6, 4.6, 4.6), (.1, -.9, 0), 0, (1, .84, .6), .08, c, 45); T0 = b_(24); G = gait(0, True)[1]
    AIR = P(lean=8, nk=-12, nth=34, nkn=70, fth=-12, fkn=40); STD = P(lean=4, nk=-6, nth=16, nkn=8, fth=-16, fkn=6)
    def upd(t, a):
        r = R.beat(t); lit = r >= 6 - 1e-3; s = max(0, t - T0); fl = math.exp(-s * 3.2) if lit else 0; dk = K(r, (1.6, 0.), (3.4, 1.)); on = K(r, (3.6, 1.), (4.2, 0.)); drop = K(r, (1.0, 0.), (1.35, 1., 'i')); push = K(r, (2.1, 0.), (3.2, 1.)); fist = K(r, (3.8, 0.), (4.6, 1.)); beat = math.exp(-(r % 1) * 5)
        sit = add(SIT_, lean=10 + 12 * dk + osc(t, .8, .6), nk=K(r, (0, 14.), (1.0, 16.), (3.2, 34.), (4.8, 38.), (5.5, 14., 'b')))
        up = K(r, (5.95, 0.), (6.25, 1., 'o')); ld = K(r, (6.7, 0.), (7.0, 1., 'i')); sq = math.exp(-(r - 7) * 5) * (r >= 7); go = K(r, (7.7, 0.), (8.0, 1.)); rp, rx, rz = gait(max(0, r - 8), True)
        p = mix(mix(sit, AIR, up), STD, ld); p['nth'] += 24 * sq; p['nkn'] += 46 * sq; p['fth'] += 18 * sq; p['fkn'] += 40 * sq; p = mix(p, rp, go)
        x = mix(-.48, -.35, up) + (rx - G) * (r > 8); y = mix(-.25, -.78, up); z = mix(mix(.6, .868, up) + .26 * up * (1 - ld) - .08 * sq, rz, go)
        nh = mix(mix((.06, -.48, 1.12), (.02, -.44, .84), K(r, (3.4, 0.), (4.1, 1.))), (x + .3, y - .2, 1.2 - .08 * ld), up); fh = mix(mix((.2, .06, 1.02), (.18, .04, .98), drop), (.42, .04, .9), push); fh = mix(mix(fh, (.06, .06, .84), fist), (x - .28, y + .1, 1.0), up)
        freehand(h, (p, (x, y), 0, dict(rz=z)), go, nh, fh)
        j = .16 * math.sin(math.pi * min(1, max(0, (r - 6) / .7))) * lit; tl = .1 * kick(t, [T0], 1, 5, 6); tb((TX + .1 * up, .02, j), (0, tl, 0)); bw((.26 + .24 * push + .1 * up, -.02, .76 + 1.5 * j), (0, tl * 1.5, 0)); pk((.66, -.12 + .3 * push, .76 + j), (0, 0, .4)); fa = K(r, (6, 0.), (7, 1., 'i')); st((-.5 - .5 * up, -.25, .2 * fa), (0, -80 * D * fa, 0))
        fk(mix(tuple(h.J['fh'] + V((.05, 0, -.14))), (.14, -.16, .79 + j), drop), (0, mix(-14, -86, drop) * D, .3 * drop)); H = h.J['nh']; ph(mix(tuple(H + V((.05, .02, .1))), (.12, -.24, .79 + j), 1 - on) if not lit else (.12, -.24, .79 + j), (0, (-24 - 64 * (1 - on)) * D, 0)); em.default_value = 6 * on + .2; L.data.energy = 9 * on; L.location = H + V((0, -.2, .24))
        k1.data.energy = 300 * (1 + fl) if lit else 260 * (1 - .93 * dk); k2.data.energy = 330 * (1 + .5 * fl) if lit else 95 * (1 - .75 * dk); red.data.energy = 0 if lit else (6 + 60 * beat) * K(r, (3.4, 0.), (5.2, 1.)); sun.data.energy = 4200 * (1 + .9 * fl) * lit
        bg.inputs[1].default_value = .8 if lit else .45 * (1 - .5 * dk); bg.inputs[0].default_value = (.5, .5, .62, 1) if lit else (.12, .13, .26, 1); sky['Emission Strength'].default_value = 5 + 6 * fl if lit else 1.0; sky['Emission Color'].default_value = (1, .9, .72, 1) if lit else (.12, .18, .46, 1)
        if not lit: cm = ((0, Y, 1.75), (.0, 0, 1.42), K(r, (0, 29.), (6, 26.6, 'l')))
        else: cm = ((0, Y, 1.75), K(r, (6, (-.2, 0, 1.4)), (6.4, (0, 0, 1.4), 'o'), (11, (.15, 0, 1.4))), K(r, (6, 14.), (6.16, 41., 'o'), (6.5, 37.), (7, 34.), (8.2, 34.), (11, 36.)) * punch(t, [R.at(t, 7)], .07))
        d = dict(cam=cm, caps=pop('NOT ANYMORE.', (.5, .14), 1.7, t, R.at(t, 3.6), R.at(t, 6)), shake=kick(t, [T0, R.at(t, 7)], .04), flash=K(t, (T0, .75), (T0 + .14, 0., 'o')) if lit else 0, air=dict(halos=[(H + V((.05, 0, .1)), .2, (.5, .75, 1), .5 * on)] + ([((-.95, 1.6, 1.7), .6, (1, .85, .6), .3)] if lit else []), sat=1.2 - .5 * dk * (not lit), top=.6, fade=1 if lit else 1 - .94 * K(r, (5.62, 0.), (5.85, 1.))), figs=dict(hero=h))
        if 2 <= r < 3.7: close(d, (0, Y, 1.5), (-.16, 0, 1.3), K(r, (2, 13.), (3.7, 11.5, 'l')))
        if 5.2 <= r < 6: close(d, (0, Y, 1.2), (.12, 0, .68), K(r, (5.2, 8.4), (6, 7., 'l')))   # hands on the table in the silence
        return d
    return upd
# ---------- 29-35 fail 1: the office ----------
def s_office(c, cam):
    world((.5, .55, .62), .55); room(c, wall=(.36, .42, .46), floor=(.26, .27, .3), trim=(.7, .72, .74), door=0, window=((.75, .88, 1), 3), detail=0); h = hero(c); bs = Actor('boss', c, **SUIT)
    table(c, .55, 0, .8, .6, .78, (.2, .11, .07)); box((.55, -.29, .42), (.76, .02, .6), mat('deskf', (.17, .09, .06)), c); pack(c, 'kenney_furniture/computerscreen', (.62, .12, .78), h=.34, ry=60, sat=.6, val=.7); chair(c, 1.18, -.1, -1, (.08, .09, .12)); bin_(c, .02, -.62, 5); o_ = box((.5, 1.56, 2.62), (1.5, .04, .42), mat('hire', (.05, .1, .14)), c); text('NOW HIRING', (.5, 1.53, 2.62), .2, mat('hiret', (.95, .95, .9), .6), c, FONT).pass_index = o_.pass_index; cv = grp(c, lambda: cvsheet(c, s=1.05))
    light('AREA', (-2, -5, 3.6), (0, 0, 1), 230, (.9, .95, 1), 2, c); light('SPOT', (.4, -2.5, 3.8), (.2, 0, .9), 260, (1, .95, .85), .3, c, 50); light('AREA', (.4, -3.2, 1.6), (.02, -.6, .4), 30, (1, .95, .9), .6, c)
    def upd(t, a):
        r = R.beat(t); give = K(r, (0, .4), (.7, 1., 'b')); take = K(r, (.8, 0.), (1.1, 1.)); rd = K(r, (1.2, 0.), (1.7, 1.)); over = K(r, (2.2, 0.), (2.9, 1.)); rel = K(r, (3.55, 0.), (4.0, 1., 'i')); sad = K(r, (3.6, 0.), (4.6, 1.))
        A = (.02, -.6, .92); hand = mix(mix((.2, -.34, 1.16), (.62, -.34, 1.22), rd), A, over)
        h.pose(P(lean=mix(6 * give, 7, sad), nk=mix(-6, 34, sad), nth=4, nkn=5, fth=-6, fkn=5), (-.55, -.3), 0, nh=mix(mix((-.2, -.45, 1.05), (.06, -.42, 1.14), give), (-.42, -.42, .82), K(r, (1.1, 0.), (1.9, 1.))), fh=mix((-.1, -.08, 1.0), (-.46, -.05, .8), sad))
        bs.pose(add(SIT_, lean=4 + 14 * over, nk=8 + 10 * rd - 14 * sad), (1.12, -.1), math.pi, rz=.6, nh=mix(mix((.75, -.32, .98), tuple(V(hand) + V((.13, 0, 0))), take), (.72, -.32, .92), K(r, (4.4, 0.), (5, 1.))), fh=(.78, .08, .86))
        q = mix(tuple(h.J['nh'] + V((.12, -.02, .06))), hand, take); cv((q[0], q[1], q[2] - .52 * rel), (0, (8 * math.sin(r * 2) + 40 * rel) * D, 0))
        d = dict(cam=((0, Y, 1.75), (.2, 0, 1.4), K(r, (0, 34.), (6, 31.5, 'l'))), caps=pop('DAY 1', (.5, .13), 1.6, t, R.at(t, .05), R.at(t, 2)) + pop('"WE\'LL CALL YOU"', (.5, .13), 1.5, t, R.at(t, 2.3)), shake=kick(t, [b_(33)], .02), air=dict(halos=[((-.95, 1.6, 1.7), .4, (.8, .92, 1), .22)], top=.6), figs=dict(hero=h, boss=bs))
        if 3 <= r < 5: close(d, (0, Y, 1.5), (.02, -.6, .56), K(r, (3, 9.5), (5, 8.2, 'l')) * punch(t, [b_(33)], .06))
        return d
    return upd
# ---------- 35-42 fail 2: rain ----------
def s_rain(c, cam):
    world((.08, .11, .24), .7); street(c, 17, (-1.15, 2.9, 6.95, 11.0)); h = hero(c); kl = light('AREA', (0, -4, 4), (0, 0, 1), 260, (.7, .78, 1), 2, c); SW = b_(39)
    bx = grp(c, lambda: (box((0, 0, 0), (.3, .34, .4), mat('dbag', (.1, .5, .46), .06), c), box((0, -.175, .02), (.16, .01, .16), mat('dbagl', (.95, .9, .8), .1), c))); pz = grp(c, lambda: (box((0, 0, 0), (.36, .36, .055), mat('pbox', (.72, .5, .28), .04), c), box((0, -.182, 0), (.22, .006, .03), mat('pboxl', (.75, .08, .05), .1), c))); sp = grp(c, lambda: pizza(c, (0, 0, 0), .44, True))
    O = [new(ball(), mat('drop', (.7, .78, 1), .6), c, 999) for _ in range(26)]; rn = random.Random(9); DV = [(rn.uniform(-1.8, 1.8), rn.uniform(-.8, .3), rn.uniform(1, 2.8), rn.uniform(.008, .022)) for _ in O]
    US = 3.0; PS, XS, ZS = gait(US, True); X0 = -.6; XF = XS + X0 + .75; T1, TA = b_(37.4), R.act(b_(37.4))
    FALL = P(lean=-62, nk=20, nth=62, nkn=20, fth=88, fkn=44, nsh=60, nel=20, fsh=-40, fel=20); LIE = P(lean=-38, nk=30, nth=100, nkn=24, fth=112, fkn=60); SITG = P(lean=8, nk=36, nth=110, nkn=62, fth=122, fkn=80)
    def upd(t, a):
        r = R.beat(t); p, x, z = gait(min(US, r), True); x += X0; s = K(r, (3.0, 0.), (4.0, 1., 'l')); rise = K(r, (4.9, 0.), (5.9, 1.))
        if s > 0: p = mix(mix(PS, FALL, ss(s * 1.3)), LIE, K(r, (3.8, 0.), (4.1, 1.))); p = mix(p, SITG, rise); x = mix(XS + X0, XF, s); z = mix(ZS, .17, s * s) + .42 * math.sin(math.pi * s) * (s < 1)
        arms = K(r, (2.9, 0.), (3.4, 1.)); gd = K(r, (3.7, 0.), (4.05, 1.)); nh = mix((x + .42, -.52, z + .36 + .02 * math.sin(r * math.pi)), (x + .1, -.75, z + .75), arms); nh = mix(mix(nh, (x - .32, -.62, .08), gd), (x + .28, -.55, .42), rise); fh = mix(mix((x + .38, -.24, z + .34), (x - .3, .0, z + .7), arms), (x - .3, -.1, .08), gd)
        h.pose(p, (x, -.4), 0, rz=z, nh=nh, fh=fh); J = h.J; tor = (J['neck'] - J['hip']).normalized(); bx(J['neck'] - tor * .2 + V((-tor.z, 0, tor.x)) * .24, (0, math.atan2(tor.x, tor.z), 0))
        f = K(r, (3.0, 0.), (5.0, 1., 'l')); P0 = V((XS + X0 + .5, -.5, ZS + .42)); land = r >= 5; pz((0, 0, -5) if land else (x + .5, -.5, z + .4) if r < 3 else P0 + V((1.15 * f, -.1 * f, 2.3 * f - 2.98 * f * f)), (0, 400 * f * D, 0)); sp((P0.x + 1.15, -.62, .01) if land else (0, 0, -5), (0, 0, .15))
        s_ = t - SW
        for o, (vx, vy, vz, rd) in zip(O, DV): zz = vz * 1.6 * s_ - 4.9 * s_ * s_; at(o, (XF + vx * 1.1 * s_, -.5 + vy * s_, zz if s_ > 0 and zz > 0 else -3), rd * 1.3)
        lag = swing(t, SW + .12, .1, .5, .22); cx = K(r, (0, X0 + .3), (3, XS + X0 + .35, 'l'), (4.4, XF + .3, 'o')) + lag; kl.location.x = x
        return dict(cam=((cx, Y, 1.6), (cx, 0, 1.3), K(r, (0, 36.), (4, 33.), (7, 31., 'l')) * punch(t, [SW], .06)), roll=2.5 * lag, caps=[('RAIN', t if t < T1 else T1 + R.act(t) - TA, 1)] + pop('DAY 60', (.5, .12), 1.6, t, R.at(t, .05), R.at(t, 2.3)) + pop('"YOU\'RE FIRED"', (.5, .12), 1.5, t, R.at(t, 5.05)), shake=kick(t, [SW], .04) + kick(t, [b_(40)], .015),
                    air=dict(shafts=[([(q + .3, 1.1, 2.93), (q + .6, 1.1, 2.93), (q + 1.5, .5, 0), (q - .6, .5, 0)], (1, .72, .42), .3) for q in (-1.15, 2.9)], halos=[((q + .45, 1.1, 2.93), .2, (1, .75, .45), .7) for q in (-1.15, 2.9)], focus=9.0, blur=.9, top=.55, sat=1.15), figs=dict(hero=h))
    return upd
# ---------- 42-47 fail 3: his own cart breaks. 56-60: he lifts it ----------
def lamps(c, y, on=1.0):
    P0 = [(-1.7 + k * .38, y, 2.75 - .16 * math.sin(math.pi * ((k * .38) % 1.7) / 1.7)) for k in range(10)]; curve(c, P0, .008, mat('wire', (.03, .03, .04)), 5); [at(new(ball(), mat('blb', (1, .74, .36), 7 * on), c, 999), V(p) - V((0, 0, .05)), .035) for p in P0]
def s_cart(c, cam, off=0):   # one move cut in two: off = 5 starts at the lift
    world((.2, .15, .3), .62); street(c, 7, (-1.5, 2.9)); h = hero(c); ct = group(c, lambda: cart(c, lit=False), (.45, 0, .1)); w0, w1 = grp(c, lambda: wheel(c)), grp(c, lambda: wheel(c)); TM = [new(ball(), mat('tom', (.65, .03, .03), .03), c, nid()) for _ in range(9)]; rn = random.Random(5); TV = [(rn.uniform(-.2, 1.6), rn.uniform(-1.1, -.2), rn.uniform(.4, 1.8), rn.uniform(.04, .055)) for _ in TM]
    k1 = light('AREA', (-2, -5, 3.8), (0, 0, 1), 210, (1, .72, .55), 2, c); k2 = light('SPOT', (1.5, -4, 3.6), (.2, 0, .8), 300, (1, .82, .6), .3, c, 46); hot = light('AREA', (0, -2, 3.3), (0, 0, .8), 0, (1, .85, .6), 1.4, c); T2 = b_(56); CX = .3; wl = S.world.node_tree.nodes['Background'].inputs[1]
    PUSH = P(lean=20, nk=-14, nth=22, nkn=24, fth=-26, fkn=10); KNE = P(lean=22, nk=34, nth=88, nkn=92, fth=4, fkn=94); HV = P(lean=38, nk=-22, nth=50, nkn=62, fth=-18, fkn=34); TOP = P(lean=10, nk=-10, nth=14, nkn=14, fth=-22, fkn=8)
    def upd(t, a):
        r = R.beat(t) + off; r = min(r, 4.55) if off == 0 else r; roll = K(r, (0, -.75), (1.55, 0., 'l'), (1.8, .06, 'o')); br_ = K(r, (1.5, 0.), (2.0, 1., 'i')); lift = K(r, (4.95, 0.), (5.25, .35, 'o'), (6.0, 1., 's')); go = K(r, (6.8, 0.), (9.0, 1., 'l')); tr = .008 * math.sin(t * 50) * (5.0 < r < 6.0); dn = br_ * (1 - lift); cx = CX + roll + .55 * go; spin = (roll + .55 * go) / .26
        ct((cx + .45, 0, .1 - .19 * dn + tr), (0, (17 * dn + kick(t, [b_(44)], 3, 6, 6)) * D, 0)); w0((cx - .45, -.42, .26), (0, spin, 0)); b = max(0, r - 1.5); wx = min(.62, b * .55); bk = K(r, (5.2, 0.), (5.9, 1.)); fd = ss((b - .4) / .6) * (1 - bk)
        w1(mix((cx + .45 + wx, -.42 - .45 * min(1, b), .26 - .2 * fd), (cx + .45, -.42, .26), bk), (-88 * D * fd, spin + 2 * wx * (1 - bk), 0)); s_ = max(0, t - b_(44) + .1)
        for o, (vx, vy, vz, rd) in zip(TM, TV): fl = (vz + math.sqrt(vz * vz + 19.6 * .9)) / 9.8; q = min(s_, fl); e = q + .35 * (1 - math.exp(-(s_ - q) * 3)); at(o, (CX + .5 + vx * e, -.1 + vy * e, max(rd, 1.05 + vz * q - 4.9 * q * q)) if r > 1.7 else (cx + .5 + .1 * vx, -.02, .9), rd)
        kn = K(r, (2.3, 0.), (3.1, 1.)); up = K(r, (4.6, 0.), (5.0, 1.)); tp = K(r, (5.2, 0.), (6.0, 1.))
        p = mix(add(gait(min(r, 1.6), False, .5)[0], lean=16, nk=-10), P(lean=-12, nk=10, nth=8, nkn=10, fth=-10, fkn=8), br_); p = mix(mix(mix(p, KNE, kn), HV, up), TOP, tp); p = mix(p, add(gait(max(0, r - 6.8), False, .5)[0], lean=14, nk=-10), K(r, (6.7, 0.), (7.0, 1.)))
        hx = -.98 + CX + roll - .08 * br_ + .06 * up + .55 * go; nh = mix(mix(mix((cx - .72, -.42, .95), (hx + .3, -.62, .55), kn), (cx - .66, -.44, .62), up), (cx - .72, -.42, .95), tp); fh = mix(mix(mix((cx - .72, -.12, .97), (hx + .26, -.2, .55), kn), (cx - .66, -.12, .64), up), (cx - .72, -.12, .97), tp)
        h.pose(p, (hx, -.38), 0, nh=nh, fh=fh, bulk=1.06); dk = K(r, (2.2, 0.), (3.4, 1.)) * (r < 5); k1.data.energy = 210 * (1 - .65 * dk); k2.data.energy = 300 * (1 - .6 * dk); hot.data.energy = 130 * (1 + math.exp(-(t - T2) * 3)) if r >= 5 else 0; wl.default_value = .62 * (1 - .45 * dk)
        d = dict(cam=((0, Y, 1.7), (.16, 0, 1.3), K(r, (0, 38.), (2, 37.), (4.95, 33.5, 'l'), (5.2, 39., 'o'), (9, 36.5, 'l')) * punch(t, [b_(44)], .05)), caps=pop('DAY 200', (.5, .1), 1.6, t, R.at(t, .05), R.at(t, 2.2) if not off else -1) + pop('AGAIN.', (.5, .1), 2.1, t, R.at(t, .02) if off else 99), shake=kick(t, [b_(44), T2], .035), air=dict(halos=[((-1.05, 1.1, 2.93), .2, (1, .75, .45), .6)], top=.6, sat=1.18 - .45 * dk, blur=.9, focus=9.4), figs=dict(hero=h))
        if 1.4 <= r < 2.6: close(d, (cx + .5, Y, 1.0), (CX + .62, 0, .36), K(r, (1.4, 11.5), (2.6, 10., 'l')))
        return d
    return upd
def s_again(c, cam): return s_cart(c, cam, 5)
# ---------- 47-56 the low point: smoke, bottles, and then mom writes ----------
def s_low(c, cam):
    tb, bw, pk, st, fk = his_room(c); h = hero(c); ph, em, L = phone(c); tb((TX, .02, 0)); st((-.5, -.25, 0)); [g((0, 0, -9)) for g in (bw, pk, fk)]; S.world.node_tree.nodes['Background'].inputs[1].default_value = .32
    BT = [grp(c, lambda: bottle(c, 0, 0)) for _ in range(4)]; BP = [(.12, .14), (.5, .16), (.64, .02), (.76, .18)]; [bottle(c, x, y, True, q) for x, y, q in ((-.95, -.75, .4), (.95, -.6, 2.6), (1.25, -.35, .2))]; AT = (.42, -.14, .76); ashtray(c, AT); cg = grp(c, lambda: cigarette(c)); BH = grp(c, lambda: bottle(c, 0, 0))
    k1 = light('SPOT', (.3, -1.2, 3.4), (.1, -.1, .7), 150, (.95, .68, .42), .2, c, 36); light('AREA', (-2, -5, 3.4), (0, 0, 1), 46, (.45, .56, 1), 2, c); T0 = 'I failed mom'
    def upd(t, a):
        r = R.beat(t); see = K(r, (2.3, 0.), (2.9, 1.)); swig = K(r, (.0, .0), (.7, 1.), (1.5, 1.), (2.2, 0.)); typ = K(r, (4.1, 0.), (4.5, 1.), (6.9, 1.), (7.1, 0.)); cr = K(r, (7.0, 0.), (7.5, 1., 's')); up = K(r, (8.1, 0.), (8.8, 1., 'b')); br = osc(t, .4, 1.2); n = K(r, (4.5, 0.), (5.3, len(T0), 'l'), (6.2, len(T0), 'l'), (6.8, 0., 'l'))
        h.pose(add(SIT_, lean=K(r, (0, 14.), (.8, 0.), (1.5, 0.), (2.4, 20.), (7, 22.), (8.1, 24.), (8.8, 4.)) + br, nk=K(r, (0, 20.), (.8, -30.), (1.5, -30.), (2.4, 26.), (3.6, 20.), (5.5, 34.), (7.2, 28.), (8.1, 24.), (8.8, -6., 'b'))), (-.48, -.25), 0, rz=.6,
               nh=mix(mix((-.02, -.46, .9), (-.26, -.42, 1.34), swig), (.08, -.48, 1.1 + .01 * abs(math.sin(t * 22)) * (4.5 < r < 5.3 or 6.2 < r < 6.8)), see), fh=mix(mix((.2, .02, 1.0 + .02 * br), (AT[0] - .1, AT[1] + .02, .9), cr), (.1, .04, .86), up))
        H = h.J['nh']; BH(mix(tuple(H + V(mix((.03, -.02, -.12), (.1, .0, .06), swig))), (-.0, -.2, .76), see) if r < 2.6 else (.0, -.2, .76), (0, -118 * D * swig * (1 - see), 0)); q = H + V((.05, .02, .1)); on = see * (1 - cr); ph(q if on > .03 else (.16, -.3, .77), (0, (-24 if on > .03 else -88) * D, 0)); em.default_value = 6 * on + .1; L.data.energy = 7 * on; L.location = H + V((0, -.2, .24))
        [g((x, y, .76)) for g, (x, y) in zip(BT, BP)]; F_ = h.J['fh']; tip = F_ + V((.15, -.02, .06)); out = r > 7.6; cg(F_ + V((.03, -.05, .04)) if not out else (AT[0] - .03, AT[1], AT[2] + .15), (0, mix(-20, 62, cr) * D, 0) if not out else (0, 66 * D, .3)); src = V(tip) if not out else V((AT[0], AT[1], .86)); live = 1 - .8 * K(r, (7.5, 0.), (8.0, 1.))
        smoke = [(src + V((.05 * math.sin(2.2 * t + 7 * k) + .1 * k, 0, .95 * k)), .03 + .13 * k, (.62, .68, .8), .5 * live * math.sin(math.pi * min(1, k * 1.05 + .05))) for k in [((t * .45 + j / 9) % 1) for j in range(9)]]
        M = [('Did you eat?', 0, '23:12', 0, False)] + ([('I saved you a plate', 0, '23:12', 0, True)] if r >= 3.3 else [])
        cp = pop('DAY 230', (.5, .12), 1.6, t, R.at(t, .05), R.at(t, 2)) if r < 2 else wa(name='Mom', col=MC, dy=slide(r, 1.95, 7.05), msgs=M, an=[K(r, (2.3, 0.), (2.7, 1., 'b')), K(r, (3.3, 0.), (3.7, 1., 'b'))], body=268, bar=T0[:int(n)] + ('|' if math.sin(t * 20) > -.3 else ''))
        d = dict(cam=((0, Y, 1.75), (.04, 0, K(r, (1.6, 1.32), (2.6, 1.5))), K(r, (0, 28.5), (9, 26.6, 'l'))), caps=cp, air=dict(halos=smoke + [(q, .2, (.5, .75, 1), .45 * on)], sat=.85, top=.6, gain=.92), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)] if on > .9 else [])
        if 7.2 <= r < 8.2: close(d, (AT[0], Y, 2.4), (AT[0] - .02, 0, .92), K(r, (7.2, 7.4), (8.2, 6.4, 'l')) , caps=[])   # he puts it out
        return d
    return upd
# ---------- 60-67 day 400: the queue, and the man from the office ----------
def sign2(c, a, b):
    """board that turns round: a on the front, b on the back"""
    o = box((0, 0, 0), (.62, .03, .24), mat('sgb', (.6, .06, .05), .1), c)
    for w, y, rz in ((a, -.02, 0), (b, .02, math.pi)): text(w, (0, y, 0), .125, mat('sgt', (1, 1, 1), .5), c, FONT, rot=(math.pi / 2, 0, rz)).pass_index = o.pass_index
def s_queue(c, cam):
    world((.2, .13, .3), .62); street(c, 7, (-1.7, 2.9)); lamps(c, .5); grp(c, lambda: cart(c))((.42, .1, 0)); [grp(c, lambda: wheel(c))((.42 + s * .45, -.32, .26)) for s in (-1, 1)]; h = hero(c); bs = Actor('boss', c, **SUIT); q1 = Actor('cust', c, **GREY, tee=(.2, .14, .34), shorts=(.05, .05, .09), pants=True)
    sg = grp(c, lambda: sign2(c, 'OPEN', 'SOLD OUT')); cash = grp(c, lambda: box((0, 0, 0), (.2, .012, .1), mat('cash', (.16, .5, .2), .12), c)); chicken(c, (.36, -.12, .96), .3)
    light('AREA', (-2, -5, 3.8), (0, 0, 1), 200, (1, .76, .58), 2, c); light('SPOT', (.8, -3, 3.6), (.3, 0, 1), 330, (1, .8, .5), .3, c, 50)
    def upd(t, a):
        r = R.beat(t); ask = K(r, (.2, 0.), (.9, 1., 'b')); fl = K(r, (2.1, 0.), (2.7, 1., 'b')); sad = K(r, (4.1, 0.), (4.9, 1.)); arm = K(r, (1.2, 0.), (1.8, 1.), (2.9, 1.), (3.6, 0.)); br = osc(t, .6, 1)
        bs.pose(P(lean=4 + 5 * ask - 2 * sad + br * .5, nk=-4 + 30 * sad, nth=5, nkn=4, fth=-6, fkn=4), (-.72, -.35), 0, nh=mix((-.6, -.52, .85), (-.36, -.52, 1.16), ask * (1 - .7 * sad)), fh=(-.62, -.1, .84)); cash(bs.J['nh'] + V((.1, -.02, .04)), (0, -12 * D, 0)); q1.pose(P(lean=2 + br, nk=4 * br), (-1.22, .15), 0)
        h.pose(P(lean=4 + 3 * fl - 6 * sad, nk=-2 - 6 * sad), (1.3, -.3), math.pi, bulk=1.1, nh=mix((1.0, -.5, 1.02), (.78, -.5, 1.36), arm), fh=mix((1.02, -.06, 1.02), (1.36, .05, .95), sad)); sg((.42, -.52, 1.4), (0, 0, math.pi * fl))
        d = dict(cam=((.05, Y, 1.7), (.05, 0, 1.38), K(r, (0, 38.), (7, 35., 'l'))), caps=pop('DAY 400', (.5, .1), 1.6, t, R.at(t, .05), R.at(t, 2)) + pop('"WE\'LL CALL YOU"', (.5, .1), 1.6, t, R.at(t, 3.2)), shake=kick(t, [b_(63)], .02), air=dict(halos=[((.42, -.4, .7), .3, (1, .75, .3), .14), ((0, .5, 2.7), .7, (1, .7, .35), .14)], top=.62, sat=1.2, blur=.9, focus=9.4), figs=dict(hero=h, boss=bs, cust=q1))
        if 2 <= r < 3: close(d, (.42, Y, 1.6), (.42, 0, 1.38), K(r, (2, 9.5), (3, 8.6, 'l')), caps=[])
        return d
    return upd
# ---------- 67-75 his own place ----------
def s_shop(c, cam):
    world((.07, .08, .2), .6); y = 1.4; box((0, y + .1, 2.4), (7, .1, 5), mat('gw', (.09, .19, .22), rough=.95), c, idx=1); box((0, 0, -.05), (7, 14, .1), mat('wet', (.07, .07, .1), rough=.35), c, idx=3); detail.surface('gw', 'bricks', 1.1); T = mat('t3', (.05, .045, .06)); glow = mat('shopw', (1, .55, .22), .85, ecol=(1, .6, .26)); sil = mat('sil', (.32, .14, .06), .12)
    box((-.72, y + .03, 1.2), (1.5, .04, 1.3), glow, c, idx=2); [box((x, y - .02, 1.2), (.07, .1, 1.4), T, c) for x in (-1.5, -.72, .06)]; [box((-.72, y - .02, z), (1.64, .1, .08), T, c) for z in (.52, 1.88)]
    for x in (-1.15, -.3):   # guests at the tables, dark against the light
        box((x, y, .78), (.42, .02, .035), sil, c, idx=9); box((x, y, .66), (.04, .02, .24), sil, c, idx=9)
        for s in (-1, 1): at(new(ball(), sil, c, 9), (x + s * .24, y, 1.1), .095); along(new(lathe('gst', [(0, 1), (.7, .95), (1, .45)]), sil, c, 9), (x + s * .24, y, .6), (x + s * .24, y, 1.03), .1)
    box((.75, y + .02, 1.05), (.86, .05, 2.1), mat('sdoor', (.42, .1, .06)), c); box((.75, y - .01, 1.4), (.56, .03, .9), glow, c); [box((x, y - .02, 1.08), (.08, .1, 2.2), T, c) for x in (.28, 1.22)]; box((.75, y - .02, 2.16), (1.02, .1, .08), T, c)
    for k in range(17): box((-1.6 + (k + .5) * .19, y - .32, 2.12), (.19, .72, .035), mat('awn%d' % (k % 2), ((.75, .08, .06), (.93, .88, .8))[k % 2], .06), c, rot=(22 * D, 0, 0))
    box((0, y - .03, 2.68), (2.75, .08, .52), mat('csign', (.03, .03, .04)), c); L_ = neon(c, "MOM'S KITCHEN", 0, y - .09, 2.68, .3)
    sl = light('AREA', (0, .4, 2.7), (0, -.6, 1), 0, (1, .62, .3), 1.6, c); light('AREA', (-3, -5, 4), (0, 0, 1), 105, (.5, .62, 1), 2, c); light('SPOT', (1.6, -3.5, 3), (-.2, -.3, 1), 210, (1, .8, .6), .3, c, 36); h = hero(c, shorts=(.03, .035, .07), pants=True); ph, em, L = phone(c); [grp(c, lambda: bag(c))((x, -.2, 0)) for x in (.5, .88)]; T0 = 'Not without you'
    def upd(t, a):
        r = R.beat(t); n = int(K(r, (3.9, 0.), (5.0, len(T0), 'l'))); lk = K(r, (2.6, 0.), (3.1, 1.)); on = 0
        for i, e in enumerate(L_): v = K(r, (.15 + i * .12, 0.), (.2 + i * .12, 1.)); e.default_value = .1 + 3.2 * v; on += v / len(L_)
        sl.data.energy = 90 * on; q = K(r, (2.5, 0.), (3.1, 1.)); br = osc(t, .5, 1); sm = K(r, (5.3, 0.), (5.8, 1., 'b'))
        h.pose(P(lean=mix(-6, 4, lk) + br * .5, nk=mix(-20, 24, lk) - 14 * sm, nth=4, nkn=3, fth=-6, fkn=4), (-.35, -.3), 0, bulk=1.14, nh=mix((-.3, -.5, .84), (.04, -.5, 1.18 + .01 * abs(math.sin(t * 22)) * (3.9 < r < 5)), q), fh=(-.42, .0, .84)); H = h.J['nh']; qq = H + V((.05, .02, .1)); ph(qq if q > .05 else (0, 0, -5), (0, -24 * D, 0)); L.data.energy = 7 * q; L.location = H + V((0, -.2, .24))
        cp = pop('DAY 900', (.5, .08), 1.6, t, R.at(t, .05), R.at(t, 2.4)) if r < 2.4 else wa(name='Mom', y=100, col=MC, dy=slide(r, 2.45, 99), msgs=[('Did you eat?', 0, '20:02', 0, False)] + ([(T0, 1, '20:02', 1 if r < 6 else 2, True)] if r >= 5.1 else []), an=[K(r, (2.8, 0.), (3.2, 1., 'b')), K(r, (5.1, 0.), (5.5, 1., 'b'))], body=268, bar=(T0[:n] + ('|' if math.sin(t * 20) > -.3 else '')) if r < 5.1 else '')
        return dict(cam=((0, Y, 1.75), (0, 0, K(r, (2.3, 1.72), (3.0, 2.0))), K(r, (0, 37.), (8, 33.5, 'l')) * punch(t, [b_(69)], .04)), caps=cp, air=dict(halos=[((0, 1.3, 2.68), .75, (1, .5, .15), .26 * on), ((-.72, 1.4, 1.2), .5, (1, .7, .35), .2), (H + V((.05, 0, .1)), .18, (.5, .75, 1), .4 * q)], top=.8, sat=1.2, blur=.6, focus=9.6), figs=dict(hero=h), held=[('phone', 'hero', 'n', qq)] if q > .9 else [])
    return upd
# ---------- 75-92 home ----------
def s_momend(c, cam):
    sd, k1, sc = kitchen(c, .8); m = mom(c); h = hero(c, shorts=(.03, .035, .07), pants=True); E = [plate(c, (x, -.12, .76), .32) for x in (-.36, -.86)]; FD = [group(c, lambda: chicken(c, (0, 0, 0), .36), (0, 0, 0)) for _ in (0, 1)]; Zp = E[0].location.z; B2 = [group(c, lambda: bag(c), (0, 0, .2)) for _ in range(2)]
    hl = light('AREA', (.5, 2.7, 1.8), (.4, -1, .6), 0, (1, .85, .58), .9, c); warm = light('AREA', (0, -3, 3.4), (-.2, 0, .8), 0, (1, .82, .55), 1.6, c); wl = S.world.node_tree.nodes['Background'].inputs[1]
    def upd(t, a):
        r = R.beat(t); eat = r >= 11.6; br = osc(t, .45, 1); d_ = K(r, (5.2, 0.), (6.2, 1., 's')); sd(0 if eat else .95 * d_); hl.data.energy = 0 if eat else 80 * d_; sc((MS + .04 - .2 * K(r, (3.2, 0.), (4.0, 1.)) * (not eat), -.2, 0)); hug = K(r, (8.0, 0.), (8.8, 1., 's')); lit = 1. if eat else 0.; warm.data.energy = 190 * max(.4 * d_, lit); k1.data.energy = 240 + 120 * lit; wl.default_value = .42 + .2 * lit
        for o in E: o.location.z = -5 if eat else Zp
        for g, x in zip(FD, (-.36, -.86)): g((x, -.12, .76 if eat else -5))
        if not eat:
            lk = K(r, (2.0, 0.), (2.35, 1., 'b')); up = K(r, (3.0, 0.), (3.8, 1.)); u = min(1, max(0, (r - 3.8) / 1.2)); wp, wx, _ = gait(u, False, .45); wx -= gait(0, False, .45)[1]; tn = K(r, (3.2, 0.), (4.0, 1.)); see = K(r, (6.0, 0.), (6.4, 1., 'b'))
            p = mix(add(SIT_, lean=10 - 6 * lk, nk=34 - 44 * lk), P(lean=2, nk=0), up); p = mix(p, wp, up * (0 < u < 1)); p = mix(p, P(lean=-5, nk=-8, nth=4, nkn=6, fth=-5, fkn=4), see); p = mix(p, P(lean=10, nk=24, nth=8, nkn=8, fth=-10, fkn=10), hug)
            x = MS + wx + .02 * hug; y_ = mix(-.2, .15, K(r, (3.6, 0.), (5.0, 1.))); z = mix(.6, .868 * .94, up); yaw = math.pi - (math.pi - .25) * tn
            nh = mix((.0, -.36, .84), (x + .05, y_ - .24, .82), up); nh = mix(nh, (x + .3, .5, 1.05), K(r, (4.4, 0.), (5.0, 1.), (5.7, 1.), (6.1, 0.))); fh = mix((.0, -.05, .84), (x - .02, y_ + .22, .84), up); nh = mix(nh, (x + .17, y_ - .1, 1.34), see); fh = mix(fh, (x + .17, y_ + .1, 1.36), see)
            hy = mix(2.05, .17, K(r, (6.8, 0.), (8.2, 1.))); hx = mix(.86, x + .47, K(r, (7.2, 0.), (8.4, 1.))); nh = mix(nh, (hx + .06, hy - .24, 1.28), hug); fh = mix(fh, (hx + .1, hy + .02, 1.42), hug)
            m.pose(add(p, lean=osc(t, 2.2, 1.6) * hug), (x, y_), yaw, rz=None if up > .98 else z, nh=nh, fh=fh)
            vis = r > 5.0; hp = mix(P(lean=-2, nk=-4 + br), P(lean=8, nk=-10, nth=6, nkn=6, fth=-8, fkn=8), hug); hp = mix(hp, gait(K(r, (6.9, 0.), (8.2, 3., 'l')), False)[0], .8 * K(r, (6.8, 0.), (7.0, 1.), (8.0, 1.), (8.3, 0.))); dwn = K(r, (7.6, 0.), (8.2, 1.)); yw = -math.pi / 2 - (math.pi / 2) * K(r, (7.2, 0.), (8.0, 1.))
            b0 = mix((hx - .17, hy - .3, 1.02), (1.22, -.05, .2), dwn); b1 = mix((hx + .17, hy - .3, 1.02), (1.5, .2, .2), dwn); a0, a1 = mix((hx - .2, hy - .26, .92), (x - .1, y_ - .2, 1.2), dwn), mix((hx + .2, hy - .26, .92), (x - .08, y_ + .14, 1.08), dwn)
            h.pose(hp, (hx if vis else 9, hy), yw if vis else math.pi, bulk=1.12, nh=a0 if vis else None, fh=a1 if vis else None); [g(b if vis else (0, 0, -5)) for g, b in zip(B2, (b0, b1))]
        else:
            bite = .5 - .5 * math.cos(2 * math.pi * (r - 11.6) / 4); tch = K(r, (14.0, 0.), (14.8, 1.)); [g((x, y, .2)) for g, (x, y) in zip(B2, ((1.0, .55), (1.32, .7)))]
            m.pose(add(SIT_, lean=6 + 2 * br, nk=K(r, (11.6, 0.), (14, 4.), (14.8, 14.))), (MS, -.2), math.pi, rz=.6, nh=mix((-.02, -.4, .9 + .22 * bite), (.0, -.36, 1.28), tch), fh=(-.3, .1, .84)); h.pose(add(SIT_, lean=8 + 2 * br, nk=K(r, (11.6, 6.), (14, -4.))), (-1.16, -.15), 0, rz=.6, bulk=1.1, nh=mix((-.92, -.42, .88), (-.6, -.4, .92), tch), fh=mix((-.86, .1, .86), (-.44, .1, .88), tch))
        cp = pop('KNOCK KNOCK', (.5, .13), 1.5, t, R.at(t, 1.95), R.at(t, 4.4)) + pop('YES MOM, CHICKEN TODAY', (.5, .13), 1.3, t, R.at(t, 11.2), R.at(t, 14.5)) + pop('CALL YOUR MOM TODAY.', (.5, .13), 1.4, t, R.at(t, 14.5)); kk = kick(t, [R.at(t, 2), R.at(t, 2.5), R.at(t, 3)], .012)
        d = dict(cam=((0, Y, 1.7), (-.45, 0, 1.3), K(r, (13, 28.), (17, 25.8, 'l'))) if eat else ((0, Y, 1.7), K(r, (0, (-.28, 0, 1.34)), (3, (-.25, 0, 1.36)), (5.4, (.15, 0, 1.42)), (11, (.25, 0, 1.42))), K(r, (0, 26.), (3, 27.), (5.4, 33.), (8, 32.), (11, 26.))), caps=cp, shake=kk, air=dict(halos=[((.5, 1.5, 1.2), .5, (1, .82, .5), .4 * d_ * (not eat)), ((-.5, 0, .95), .4, (1, .8, .45), .16 * lit)], sat=1.15 + .08 * lit, top=.62), figs=dict(mom=m, hero=h) if r > 5.0 else dict(mom=m))
        if 8.7 <= r < 10.9: close(d, (.6, Y, 1.5), (.6, 0, 1.28), K(r, (8.7, 17.), (10.9, 14.5, 'l')))   # the hug
        if eat and r < 13.2: close(d, (-.5, Y, 3.0), (-.61, 0, .98), K(r, (11.6, 11.5), (13.2, 10.4, 'l')))
        return d
    return upd
R = Reel(__file__, dict(room=s_room, mom=s_mom, roomdark=s_dark, office=s_office, rain=s_rain, cart=s_cart, low=s_low, again=s_again, queue=s_queue, shop=s_shop, momend=s_momend))
if __name__ == '__main__': R.main()
