"""DID YOU EAT? (2026-12-22, own idea): he tells mom he ate chicken, over plain noodles. She says she is full, over an empty plate. He finds out, gets rejected, fired, rejected again,
hits rock bottom, gets up, gets the job, and asks HER the question. The lie of the first second is true in the last one.
stills: python3 scene.py --times 0.5,6 --rs 1 --spp 8 --out /tmp/s    gates: python3 ../../tools/run_gates.py .    times: mkplan.py writes plan.json from beat numbers
Every cut hands something over: phone -> call, her empty plate -> his bowl, run out -> run in, CV falls -> rain falls, sitting -> sitting, tie falls -> tie lands, gets up -> runs, CV -> CV, handshake -> phone, his door -> her door."""
import sys, os
sys.path.insert(0, os.environ.get('KIT') or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ('../tools', '../../tools')) if os.path.isdir(p)))
from reelkit import *
from lightkit import *
import lightkit as LK
from rich import *
import rich
from physics import Fall
Y = -8.6; GREY = dict(body=(.5, .52, .58), far=(.3, .31, .36)); SIT_ = P(nth=80, nkn=82, fth=70, fkn=64)
SUIT = dict(sc=1.02, tee=(.05, .06, .1), shorts=(.04, .045, .07), pants=True, shoes=(.05, .04, .04), **GREY); SMART = dict(shorts=(.03, .035, .07), pants=True)
RUGB = ((.05, .12, .2), (.32, .17, .1))
def hero(c, **k): return Actor('hero', c, **{**HERO, **k})
class Mom(Mum):   # breathes like Actor
    def pose(s, p, *a, breath=.5, **k): q = dict(p); w = 2 * math.pi * .33 * NOW['t']; q['lean'] += breath * math.sin(w); q['nk'] += breath * .8 * math.sin(w * 1.3 + 1); return super().pose(q, *a, **k)
def mom(c): return Mom('mom', c)
def b_(n): return R.bt(n)
def grp(c, fn): return group(c, fn, (0, 0, 0))
def ems(m): return MATS[m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
MC = (40, 120, 130); TX = .36; AW = (0, 0, -9)
def warm_key(c, e=300): return light('SPOT', (.2, -1.2, 3.3), (.1, -.1, .8), e, (1, .76, .48), .12, c, 58)
def cool_fill(c, e=75): return light('AREA', (-2, -5, 3.4), (0, 0, 1), e, (.62, .7, 1), 2, c)
def moon(c, e=30): return light('AREA', (-.95, 1.25, 1.8), (-.3, -1, .5), e, (.42, .52, 1), .8, c)
def on_door(c, spots, words):   # letters taped to the door he keeps going out of
    out = []
    for k, ((x, z, a), w) in enumerate(zip(spots, words)): out.append(grp(c, lambda: card(c, (0, 0, 0), .25, .32, pic_letter(w, seed=k + 1), curl=.14))); out[-1]((x, 1.545, z), (0, a, 0))
    return out
SPOT_ = [(.32, 1.72, -.07), (.7, 1.56, .09), (.36, 1.28, .05), (.72, 1.94, -.05), (.7, 1.17, -.08), (.3, 2.05, .06)]
# ---------- his room ----------
def his_room(c, days=20, day=False, **k):
    world((.12, .13, .26), .45); sd = rich_room(c, day=day, rug=RUGB, **k); bed(c, -1.62, .7); radiator(c, 1.78, w=.6); shoes(c, (1.2, 1.15, 0)); pinned(c, (1.27, 1.6, 1.74), .26, .31, pic_calendar(days), .05)
    tb = grp(c, lambda: table2(c, 0, 0, .95, .6, .76)); st = grp(c, lambda: chair2(c, 0, 0, 1)); fm = grp(c, lambda: (frame(c, (0, 0, 0), .15, .19, pic_family()), rbox((0, .04, -.02), (.02, .09, .16), wood('frwb', (.2, .1, .05), 2), c, rot=(-.35, 0, 0)))); BL = lamp_cord(c, (.2, -.1, 2.36)); return sd, tb, st, fm, BL
def s_room(c, cam):
    sd, tb, st, fm, BL = his_room(c); h = hero(c); ph, em, L = phone(c); tb((TX, .02, 0)); st((-.5, -.25, 0)); fm((.62, .16, .88), (0, 0, .15)); ramen(c, (.26, -.06, .76)); pk = grp(c, lambda: noodle_pack(c, w=.2)); pk((.66, -.13, .835), (-.32, 0, .1)); lf = lift(c); fk = grp(c, lambda: thin(c, fork))
    warm_key(c); cool_fill(c); moon(c); T0 = 'Yes mom, chicken today'
    def upd(t, a):
        r = R.beat(t); n = int(K(r, (.2, 0.), (1.8, len(T0), 'l'))); up = K(r, (3.6, 0.), (5.0, 1.), (6.4, 1.), (7.2, .25)); eat = K(r, (6.0, 0.), (6.6, 1.)); buzz = K(r, (9.0, 0.), (9.2, 1.)) * math.sin(t * 90) * .006
        F = V((.29, -.06, .98 + .17 * up + .006 * math.sin(t * 5)))
        h.pose(add(SIT_, lean=10 + 3 * eat, nk=K(r, (0, 20.), (1.9, 20.), (2.6, 30.), (6.6, 26.), (7.5, 12., 'b'), (9, 14.), (9.4, 26., 'b'))), (-.48, -.25), 0, rz=.6, nh=(.05 + buzz, -.48, 1.12 + .012 * abs(math.sin(t * 22)) * (r < 1.8)), fh=(F.x - .05, F.y + .1, F.z + .13))
        lf.location = F; lf.scale = (1, 1, max(.02, F.z - .925)); lf.rotation_euler = (0, .05 * math.sin(t * 3), 0); fk(F + V((0, 0, -.012)), (0, -26 * D, 0)); H = h.J['nh']; q = grip(H); ph(q, (0, 24 * D, 0)); L.location = H + V((0, -.2, .24)); L.data.energy = 8 + 8 * K(r, (9.0, 0.), (9.2, 1.)); em.default_value = 6 + 4 * K(r, (9.0, 0.), (9.2, 1.))
        M = [('Did you eat?', 0, '21:47', 0, False)] + ([(T0, 1, '21:47', 1 if r < 2.7 else 2, False)] if r >= 1.95 else []) + ([("Good. I'm full too", 0, '21:48', 0, True)] if r >= 6.6 else []); steam = [(V((.26 + .04 * math.sin(2 * t + 5 * k), -.05, 1.0 + .5 * k)), .05 + .07 * k, (1, .9, .75), .1 * math.sin(math.pi * k)) for k in [((t * .4 + j / 5) % 1) for j in range(5)]]
        fv = K(r, (0, 31.), (9.1, 28.5, 'l')) if r < 8.7 else 28.61 * math.exp(-1.562 * ((r - 8.7) / 1.3) ** 2)   # even speed to the eye, still speeding up at the cut: s_mom takes the same speed over and slows down
        d = dict(cam=((0, Y, 1.75), mix((.02, 0, 1.5), tuple(V((q.x, 0, q.z))), 1 - (fv / 28.61 - .21) / .79 if r > 8.7 else 0.), fv), caps=wa(name='Mom', col=MC, dy=K(r, (-.16, 110.), (.4, 0., 'o'), (8.84, 0.), (9.28, -1100., 'i')), msgs=M, an=[1, K(r, (1.95, 0.), (2.35, 1., 'b')), K(r, (6.6, 0.), (7.0, 1., 'b'))], body=400, bar=(T0[:n] + ('|' if math.sin(t * 20) > -.3 else '')) if r < 1.95 else '', typing=t if 6.4 < r < 6.6 else None),
                 air=dict(halos=[(q, .2, (.5, .75, 1), .5), ((.2, -.1, 2.36), .16, (1, .75, .4), .4)] + steam, sat=1.2, top=.75, blur=.4), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)])
        if 4.5 <= r < 6.4: close(d, (.3, Y, 3.4), (.31, 0, .97), K(r, (4.5, 8.4), (6.4, 7.4, 'l')), caps=pop('"CHICKEN TODAY"', (.5, .16), 1.5, t, R.at(t, 4.5)), air=dict(sat=1.15, top=.75, blur=.6, halos=[((x[0].x, x[0].y, x[0].z), x[1], x[2], x[3]) for x in steam]))
        elif r >= 8.7: d['sub'] = 1
        return d
    return upd
# ---------- mom's kitchen ----------
MX, MS = -.55, .2; PLT = (-.36, -.12, .76)
def kitchen(c, warm=1.0):
    world((.3, .2, .16), .38); sd = rich_room(c, wall=(.5, .33, .19), stripe=(.44, .27, .15), floor=(.27, .15, .085), trim=(.6, .5, .39), door=(.3, .15, .08), curtain=(.42, .16, .11), hall=(1, .5, .2), hall_e=.75, wains=False, rug=((.1, .22, .24), (.55, .42, .25)), age=1.0)
    counter(c, -1.95, -.12); shelf(c, .33 - .9 + 2.2, 2.05, .62, items='jars', empty=.8, seed=4); frame(c, (1.36, 1.6, 1.62), .25, .31, pic_family()); table2(c, MX, .05, .9, .58, .76, (.42, .23, .11)); sc = grp(c, lambda: chair2(c, 0, 0, -1, (.36, .19, .1))); sc((MS + .04, -.2, 0)); chair2(c, -1.24, -.12, 1, (.36, .19, .1)); lamp_cord(c, (-.4, -.05, 2.36), col=(.4, .1, .06), w=.2)
    b = Batch(c); m = metal('potm', (.52, .5, .48), .28, .12); [b.tube((x, 1.5, 2.72 - .0), (x, 1.5, 2.6), .006, m, 6) for x in (.2,)]; b.done()
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .2; k1 = light('SPOT', (-.3, -1.5, 3.7), (-.2, 0, .8), 60 * warm, (1, .8, .56), .15, c, 48); light('AREA', (-2, -6, 3.2), (0, 0, 1), 40 * warm, (.8, .85, 1), 2, c); global PL; PL = pool(c, (-.42, -.3, 2.3), (-.1, -.15, .85), 120, (1, .72, .4), 68); rim(c, (1.5, 1.1, 2.5), (.2, -.2, 1.05), 260, (.4, .56, 1)); return sd, k1, sc
class Tears:
    """tears that roll off her face and burst on the plate. T = beats when one lands"""
    def __init__(s, c, p, T): s.p, s.T, s.o = V(p), T, [new(ball(), glass('tear', (.75, .9, 1), .02, .35, .7), c, 999) for _ in T]; s.r = Rain(c, 0); s.r.k = .5; s.on = False
    def put(s, t, r, top=.25):   # top = seconds of fall: from the front of her face down to the plate
        if not s.on: [s.r.burst((s.p.x + dx, s.p.y - .055, 0), b_(R.bi(t) - r + T), 12, .55, .0045, .35, 3 + i) for i, (T, dx) in enumerate(zip(s.T, (.07, .062, .075, .066)))]; s.on = True
        for i, (o, T, dx) in enumerate(zip(s.o, s.T, (.07, .062, .075, .066))): u = b_(R.bi(t) - r + T) - t; o.matrix_world = Matrix.Translation(s.p + V((dx, -.055, 4.9 * (top ** 2 - (top - u) ** 2))) if 0 < u < top else V(AW)) @ Matrix.Diagonal((.009, .009, .015, 1))
        s.r.put(t); [setattr(o, 'location', V((0, 0, s.p.z))) for o in s.r.o]
def s_mom(c, cam):   # person 2026-12-23: not rushed, no edits on her, she is crying. One camera move without a cut: her, her face, and down with her tear to the empty plate
    kitchen(c, .85); m = mom(c); plate2(c, PLT, .36); cutlery(c, PLT, .36); plate2(c, (-.9, -.05, .76), .32); pt = group(c, lambda: pot(c, .34), (0, 0, .1)); tr = Tears(c, (PLT[0], PLT[1], .772), (8.2, 9.6, 11.0)); PL.data.energy = 130
    def upd(t, a):
        r = R.beat(t); tip = K(r, (.0, .55), (.9, 1.), (3.7, 1.), (4.6, 0.)); dn = K(r, (3.7, 0.), (4.9, 1., 's')); shk = .025 * sum(math.sin((r - q) * 12) * math.exp(-(r - q) * 4) for q in (1, 2, 3) if r > q) * (r < 3.8); cry = K(r, (4.7, 0.), (6.4, 1., 's')); sob = (.5 + .5 * math.sin(r * 2.1)) * osc(t, 2.1, 2.2) * cry; tr.put(t, r)
        pp = mix((-.36, -.14, 1.16 + shk), (-.66, .12, .87), dn); pt(pp, (0, -112 * D * tip, 0)); gp = V(pp) + V((.17 * (1 - .4 * tip), -.03, .03)); wipe = K(r, (6.0, 0.), (6.9, 1., 's'))
        nh = mix(mix(tuple(gp), (-.04, -.36, .86), K(r, (4.7, 0.), (5.4, 1.))), (-.02, -.36, 1.25), wipe); fh = mix(tuple(gp + V((0, .13, 0))), (-.1, .06, .84), K(r, (4.7, 0.), (5.6, 1.)))
        m.pose(add(SIT_, lean=6 + 13 * cry + sob, nk=K(r, (0, 14.), (3.6, 22.), (4.7, 28.), (6.6, 42., 's')) + .8 * sob), (MS, -.2), math.pi, rz=.6, nh=nh, fh=fh); hd = m.J['head']
        # his phone turns to us and opens into her kitchen, the camera never stops (captions.phone_open)
        cap = pop('MOM CALLED BY ACCIDENT', (.5, .065), 1.25, t, R.at(t, .55), R.at(t, 2.45)) + pop('"I\'M FULL TOO"', (.5, .12), 1.5, t, R.at(t, 4.3), R.at(t, 8.2)); n_ = (t - R.at(t, 0)) * 30 + 1; k = math.exp(math.log(.23) + math.log(.7 / .23) * (1 - math.exp(-n_ / 7.1)) + .03 * min(r, 3)); k *= K(r, (2.35, 1.), (4.2, 1.13 / .766, 's')); cold = K(r, (4.2, 0.), (8, 1.))
        f = K(r, (4.4, 0.), (7.0, 1., 's')); g = K(r, (7.7, 0.), (9.3, 1., 's')); cm = (mix((0, Y, 1.7), (0, Y, 1.9), f), mix((-.28, 0, 1.34), (hd.x - .1, 0, hd.z - .13), f), mix(K(r, (0, 26.5), (4.4, 26.)), K(r, (7.0, 12.), (7.7, 11.4, 'l')), f))
        cm = (mix(cm[0], (PLT[0] + .06, Y, 4.6), g), mix(cm[1], (PLT[0] + .06, PLT[1], .93), g), mix(cm[2], K(r, (9.3, 9.6), (12, 8.8, 'l')), g))   # her face stays in the picture above the plate, so the tear is hers
        if os.environ.get('MEMPIC'):   # the picture his mirror shows: face, bun, dress and empty plate all clear, no hand in front of her
            m.pose(add(SIT_, lean=19, nk=42), (MS + .02, -.2), math.pi, rz=.6, nh=(-.04, -.36, .84), fh=(-.1, .06, .84)); f = g = 0; cold = .55; cap = []; k = 9; cm = ((0, Y, 1.7), (-.12, 0, 1.05), 9.)
        PL.data.spot_size = mix(68, 46, g) * D; PL.data.energy = mix(150, 78, g); PL.location = mix((-.42, -.3, 2.3), (-.5, -.1, 2.3), g); PL.rotation_euler = (V(mix((-.1, -.15, .85), (-.42, -.12, .76), g)) - PL.location).to_track_quat('-Z', 'Y').to_euler()
        return dict(cam=cm, caps=[('PHONE', dict(name='Mom', sub='00:0%d' % (2 + int(r / 2)), hand=os.path.dirname(os.path.abspath(__file__)), k0=.23, k1=.7), k)] + cap, air=dict(halos=[((-.4, -.05, 2.33), .2, (1, .75, .4), .35 * (1 - g))], sat=1.15 - .25 * cold, top=.7 + .1 * g, blur=.4), figs=dict(mom=m))
    return upd
# ---------- 18-29 he sees it. silence. drop ----------
def s_dark(c, cam):
    sd, tb, st, fm, BL = his_room(c); h = hero(c); ph, em, L = phone(c); bw = grp(c, lambda: ramen(c, (0, 0, 0))); pk = grp(c, lambda: noodle_pack(c, w=.2)); fk = grp(c, lambda: thin(c, fork)); bg = S.world.node_tree.nodes['Background']; sky = ems('sky')
    k1 = warm_key(c); k2 = cool_fill(c); mn = moon(c); red = light('POINT', (-.1, -.9, .15), None, 0, (1, .1, .03), .25, c); sun = light('SPOT', (-1.7, 1.35, 3.0), (.3, -1.1, 0), 0, (1, .84, .6), .08, c, 62); T0 = 1e9; G0 = gait(0, True)[1]; RP = rich.Rain(c, 0); RP.burst((.26, -.06, .885), b_(24), 16, .9, .007, .5, 4)
    AIR = P(lean=8, nk=-12, nth=34, nkn=70, fth=-12, fkn=40); STD = P(lean=4, nk=-6, nth=16, nkn=8, fth=-16, fkn=6)
    def upd(t, a):
        r = R.beat(t); lit = False; s = max(0, t - T0); fl = math.exp(-s * 3.2) if lit else 0; dk = K(r, (1.6, 0.), (3.2, 1.)); on = K(r, (3.1, 1.), (3.6, 0.)); drop = K(r, (1.55, 0.), (2.0, 1., 'i')); push = K(r, (2.5, 0.), (3.4, 1.)); fist = K(r, (3.9, 0.), (4.7, 1.)); beat = math.exp(-(r % 1) * 5)
        sit = add(SIT_, lean=10 + 12 * dk + osc(t, .8, .6), nk=K(r, (0, 14.), (1.4, 16.), (3.2, 34.), (4.8, 38.), (5.5, 14., 'b')))
        up = K(r, (5.95, 0.), (6.25, 1., 'o')); ld = K(r, (6.7, 0.), (7.0, 1., 'i')); sq = math.exp(-(r - 7) * 5) * (r >= 7); go = K(r, (7.7, 0.), (8.0, 1.)); rp, rx, rz = gait(max(0, r - 8), True)
        p = mix(mix(sit, AIR, up), STD, ld); p['nth'] += 24 * sq; p['nkn'] += 46 * sq; p['fth'] += 18 * sq; p['fkn'] += 40 * sq; p = mix(p, rp, go)
        x = mix(-.48, -.35, up) + (rx - G0) * (r > 8); y = mix(-.25, -.78, up); z = mix(mix(.6, .868, up) + .26 * up * (1 - ld) - .08 * sq, rz, go)
        nh = mix(mix((.05, -.48, 1.12), (.02, -.44, .84), K(r, (3.4, 0.), (4.1, 1.))), (x + .3, y - .2, 1.2 - .08 * ld), up); fh = mix(mix((.24, .04, 1.17), (.18, .06, 1.08), drop), (.42, .04, .9), push); fh = mix(mix(fh, (.06, .06, .84), fist), (x - .28, y + .1, 1.0), up)
        freehand(h, (p, (x, y), 0, dict(rz=z)), go, nh, fh)
        j = .16 * math.sin(math.pi * min(1, max(0, (r - 6) / .7))) * lit; tl = .1 * kick(t, [T0], 1, 5, 6); tb((TX + .1 * up, .02, j), (0, tl, 0)); BX = .26 + .24 * push + .1 * up; bw((BX, -.06, .76 + 1.5 * j), (0, tl * 1.5, 0)); pk((.72 if r < 6 else .8, -.13 + .2 * push, .835 + j), (-.32, 0, .1)); fm((.62 + .1 * up, .2, .88 + 1.3 * j), (0, tl, .15)); fa = K(r, (6, 0.), (7, 1., 'i')); st((-.5 - .5 * up, -.25, .2 * fa), (0, -80 * D * fa, 0))
        fk(mix(tuple(h.J['fh'] + V((.05, -.1, -.14))), (BX + .1, -.08, .875 + 1.5 * j), drop), (0, mix(-26, 58, drop) * D, .2 * drop)); H = h.J['nh']; ph(mix(tuple(grip(H)), (.08, -.24, .79 + j), 1 - on) if not lit else (.08, -.24, .79 + j), (0, (24 + 64 * (1 - on)) * D, 0)); em.default_value = 6 * on + .2; L.data.energy = 9 * on; L.location = H + V((0, -.2, .24))
        RP.put(t); BL.default_value = 2 if lit else 9 * (1 - .96 * dk); k1.data.energy = 170 * (1 + fl) if lit else 300 * (1 - .95 * dk); k2.data.energy = 260 * (1 + .5 * fl) if lit else 75 * (1 - .72 * dk); mn.data.energy = 0 if lit else 30 + 14 * dk; red.data.energy = 0 if lit else (6 + 60 * beat) * K(r, (3.4, 0.), (5.2, 1.)); sun.data.energy = 2600 * (1 + .9 * fl) * lit
        bg.inputs[1].default_value = .75 if lit else .45 * (1 - .5 * dk); bg.inputs[0].default_value = (.5, .5, .62, 1) if lit else (.12, .13, .26, 1); sky.default_value = 9 + 9 * fl if lit else 1.0
        if not lit: cm = ((0, Y, 1.75), (.0, 0, 1.42), K(r, (0, 30.), (2.1, 30.), (6, 27., 'l')))
        else: cm = ((0, Y, 1.75), K(r, (6, (-.2, 0, 1.4)), (6.4, (0, 0, 1.4), 'o'), (11, (.15, 0, 1.4))), K(r, (6, 14.), (6.16, 41., 'o'), (6.5, 37.), (7, 34.), (8.2, 34.), (11, 36.)) * punch(t, [R.at(t, 7)], .07))
        d = dict(cam=cm, air=dict(halos=[(H + V((.05, 0, .1)), .2, (.5, .75, 1), .5 * on)] + ([((-.95, 1.6, 1.7), .6, (1, .85, .6), .35)] if lit else []), shafts=[([(-1.4, 1.5, 2.3), (-.5, 1.5, 2.3), (.7, -1.2, 0), (-.7, -1.2, 0)], (1, .84, .58), .3)] if lit else [], blur=.4, sat=1.2 - .55 * dk * (not lit), top=.65, fade=1 if lit else 1 - .94 * K(r, (3.7, 0.), (3.98, 1.))), figs=dict(hero=h))
        if on > .98 and not lit: d['held'] = [('phone', 'hero', 'n', tuple(grip(H)))]
        if r < 2.4: close(d, (.26, Y, 5.2), (.26, -.06, .86), K(r, (0, 5.2), (2.4, 6.0, 'l')), air=dict(sat=1.05 - .4 * dk, top=.8, blur=.4), shake=kick(t, [b_(24)], .008))   # his bowl where her plate was. the fork falls, the music stops
        return d
    return upd
# ---------- 26-33 the mirror: silence, drop, one step back per beat, one more crack per beat, it bursts into day 1 ----------
MY = -2.0; EYE = (.03, MY, 1.60)
def bathroom(c):
    world((.1, .13, .24), .35); b = Batch(c, 1); rn = random.Random(5); T = [gloss('tl%d' % k, mul((.1, .2, .27), q), .16) for k, q in enumerate((1, .8, 1.18, .65))]; gr = wood('grt', (.03, .05, .07), 0)
    b.box((0, 1.26, 1.8), (4.4, .1, 4.4), gr); [b.box((-1.9 + x * .2 + (z % 2) * .1, 1.2, .1 + z * .2), (.19, .03, .19), T[min(3, int(rn.random() ** 2 * 4))], r=.01) for x in range(20) for z in range(18)]; b.done()
    b = Batch(c); ce = gloss('cer', (.62, .66, .68), .1); st = metal('stl', (.6, .62, .65), .2, .15); b.box((0, -.98, .9), (2.6, .5, .08), ce, r=.03); b.box((0, -.82, .45), (2.5, .3, .84), wood('cabm', (.12, .07, .05), 0), r=.02); b.path([(-.62, -.95, .94), (-.62, -.95, 1.12), (-.62, -1.12, 1.14), (-.62, -1.16, 1.08)], .018, st)
    b.turn((.62, -.98, .94), [(0, .04), (.11, .045), (.11, .038), (.01, .036), (.01, .0005)], gloss('cupb', (.6, .3, .08), .15), 24); [b.tube((.61 + .02 * k, -.98, .96), (.6 + .06 * k, -.99, 1.17), .007, gloss('tb%d' % k, q, .3)) for k, q in enumerate(((.7, .08, .06), (.08, .3, .7)))]
    b.path([(.74, 1.14, 1.75), (1.3, 1.14, 1.75)], .015, st); b.done(); sheet(c, .82, 1.2, 1.02, 1.75, 1.08, cloth('twl', (.5, .22, .08)), 4, .03)
    F = wood('mfr', (.16, .085, .045), 2, worn=.9); W_ = paint('mwall', (.075, .085, .13), (.2, .19, .2), age=.9); [rbox(p, q, W_, c, idx=3) for p, q in (((-1.95, MY + .02, 1.5), (1.9, .04, 6)), ((1.95, MY + .02, 1.5), (1.9, .04, 6)), ((0, MY + .02, 4.2), (4, .04, 2.6)), ((0, MY + .02, -.75), (4, .04, 2.5)))]
    [rbox(p, q, F, c, idx=4, r=.02) for p, q in (((-1.0, MY - .02, 1.7), (.09, .07, 2.5)), ((1.0, MY - .02, 1.7), (.09, .07, 2.5)), ((0, MY - .02, 2.92), (2.09, .07, .09)), ((0, MY - .02, .48), (2.09, .07, .09)))]
    b = Batch(c, 999); b.tube((-.42, MY - .1, 3.08), (.42, MY - .1, 3.08), .03, gloss('mtube', (.95, .97, 1), .3, 1.)); b.done(); [rbox((x, MY - .08, 3.08), (.05, .09, .09), metal('mcl', (.3, .3, .32), .3), c, idx=5) for x in (-.45, .45)]
    ph_ = pinned2(c, (.6, MY - .05, 1.98), .27, .34, pic_family('famm'), -.09); return ph_
def pinned2(c, p, w, h, m, a): o = card(c, p, w, h, m, rot=(0, a, 0), curl=.1); rbox((p[0], p[1] - .012, p[2] + h * .47), (.1, .006, .035), gloss('tape', (.75, .68, .45), .5), c, rot=(0, .15, 0)); return o
IMP, IMPR, IMP2 = (-.21, MY, 1.40), (.25, MY, 1.29), (-.03, MY, 1.36)   # where his fists meet the glass: left, right, and the last one straight at us
TR = (.385, 0.462, 0.77)   # her tear in the memory picture: x, y on her face, y on the plate
class Punch:
    """a fist that comes at the glass: ball and forearm get bigger towards the viewer, because the long lens would hide the depth. hurt 0-1 = red knuckles"""
    def __init__(s, c, h, k):
        s.h, s.k = h, k; m = h.hand[k].data.materials[0]; i = 61 if k == 'n' else 64; s.arm, s.el, s.fist = new(tube(), m, c, i), new(ball(), m, c, i), new(ball(), m, c, i + 1); bl = gloss('blood', (.42, .008, .012), .18); s.bl = [new(ball(), bl, c, 999) for _ in range(6)]
    def reach(s, imp): k = (-.35 - .5 - Y) / (MY - Y); return tuple(V((0, Y, CZ)) + (V(imp) - V((0, Y, CZ))) * k)   # the hand seen on the same spot as the hit
    def put(s, e, imp, big=.75, hurt=0.):   # e = 0 hidden .. 1 on the glass
        J = s.h.J; a, h = J[s.k + 'e'], J[s.k + 'h']; q, r = V(h), .078
        if e < .02: [o.__setattr__('matrix_world', Matrix.Translation(AW)) for o in (s.arm, s.fist, s.el)]
        else:
            q = V(mix(tuple(h), (imp[0], MY + .12, imp[2]), e)); r = .077 * (1 + big * e); w = .056 * (1 + .6 * big * e); at(s.fist, q, r); d = q - a; s.arm.matrix_world = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w, w, max(d.length, 1e-4), 1)); at(s.el, a, w)
        for i, (o, (x, z, g)) in enumerate(zip(s.bl, ((-.42, .3, .3), (-.1, .42, .34), (.24, .36, .28), (.5, .16, .22), (.08, .06, .17), (-.3, -.08, .13)))):   # split knuckles
            n = V((x, -math.sqrt(1 - x * x - z * z), z)); k = g * min(1, hurt * 1.6 - i * .12) * (1 - .5 * e * (big > 1)); o.matrix_world = Matrix.Translation(q + n * r * (.985 - .2 * k)) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r * k, r * k * .8, r * .24 * k ** .5, 1)) if k > .03 else Matrix.Translation(AW)
CZ = 1.6
def flicker(t, hits, quiet=None):
    """a dying lamp: every hit flares, drops out for two frames, stutters back. quiet = (from, to): it buzzes low"""
    f = int(round(t * 30)); k = 1.
    for h in hits:
        n = f - int(math.ceil((h - .017) * 30))
        if 0 <= n < 9: k = (1.75, 1.5, .12, .05, .9, .3, 1.15, .6, 1.)[n]
    if quiet and quiet[0] <= t < quiet[1]: k = min(k, (.5, .42, .12, .46, .38, .5, .08, .1, .44, .3, .5)[f % 11] * (1 - .55 * (t - quiet[0]) / (quiet[1] - quiet[0])))
    return k
def s_mirror(c, cam):
    """person 2026-12-23: cartoonish at first, then "not hard enough, more crazy, more emotion, blood on his hands, light flicker, limelight on him, better shadows".
    A punch on every beat, left and right, one hard light on him in a dark room, his big shadow on the wall. The hits grow and his whole body goes into them. The fifth one breaks two big pieces loose: mom and her empty plate. He freezes, the camera moves in, her tear falls, he breaks down, and that is what he smashes through"""
    import shatter
    bathroom(c); h = hero(c); PL_, PR_ = Punch(c, h, 'n'), Punch(c, h, 'f'); T0 = b_(28); cold = light('AREA', (-1.7, -1.9, 2.6), (0, -.3, 1.5), 30, (.42, .56, 1), .7, c); em = ems('mtube'); wl = S.world.node_tree.nodes['Background'].inputs[1]
    lime = light('SPOT', (.12, -1.5, 3.7), (0, -.3, 1.15), 0, (1, .95, .86), .05, c, 27); lime.data.spot_blend = .25; foot = light('SPOT', (-.75, -1.93, 1.12), (.1, -.2, 1.62), 0, (.4, .55, 1), .03, c, 75); rm = [light('SPOT', (x, .95, 2.5), (0, -.3, 1.35), 0, q, .1, c, 50) for x, q in ((1.5, (.45, .62, 1)), (-1.5, (.45, .62, 1)))]; drops = [new(ball(), gloss('blood', (.42, .008, .012), .18), c, 999) for _ in range(3)]
    front = light('SPOT', (0, -3.2, 1.75), (0, -1.6, 1.38), 0, (1, .96, .9), .25, c, 42); front.visible_glossy = False   # reaches the fists on the glass
    LB, RB = (2, 3.5, 4.5, 6.91), (3, 4); HT = [b_(26 + b) for b in (2, 3, 3.5, 4, 4.5)]; MEM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mem.jpg')
    def upd(t, a):
        r = R.beat(t); on = r >= 2 - 1e-3 or t >= T0 - .017; s = max(0, t - T0); lk = K(r, (.5, 0.), (1.4, 1., 's')); dr = r if r < 2 - 1e-3 or on else 2; see = K(r, (4.66, 0.), (4.95, 1.), (6.42, 1.), (6.6, 0.)); st = K(r, (5.3, 0.), (6.0, 1., 's'), (6.42, 1.), (6.62, 0.)); fin = r > 5.6; pw = K(r, (2, .55), (3, .62), (3.5, .74), (4, .87), (4.5, 1.))
        hit = lambda b, hold, pre=.62: K(dr, (b - pre, 0.), (b - pre * .45, -1., 's'), (b - .24, -1.), (b - .03, 1., 'l'), (b + hold, 1.), (b + hold + .24, 0., 's'))
        LH = hit(2, .3, .75) if r < 2.9 else hit(3.5, .06, .5) if r < 3.86 else hit(4.5, .14, .5) if r < 5.2 else K(dr, (6.3, 0.), (6.56, -1., 's'), (6.64, -1.), (6.87, 1., 'i')); RH = hit(3, .06) if r < 3.4 else hit(4, .08, .5); I1 = IMP2 if fin else IMP
        L_, R_ = max(0, LH), max(0, RH); bk, fw = max(0, -LH, -RH), max(L_, R_); tr = .009 * math.sin(t * 95) * (r > 2); sob = osc(t, 1.9, 6.) * st; lo = (r > 2.2) * (1 - see) * max(0, 1 - 1.6 * max(bk, fw)) * (not fin); sw = (R_ - L_) * .085 * pw - (max(0, -RH) - max(0, -LH)) * .06   # weight goes into the hitting side; between two hits his head hangs
        rest = lambda x: (x, -.84, .98 + tr); wind = lambda x: (x * 1.3, -.36, 1.2)
        def hand(p, x, v, imp): return mix(rest(x), wind(x), -v) if v < 0 else mix(rest(x), p.reach(imp), v)
        h.pose(P(lean=mix(mix(17, 9, lk), 6, 1 if on else 0) - 13 * bk + (15 + 15 * pw) * fw + 12 * lo + 21 * st + sob + osc(t, 1.7, 2.4) * (r > 2) * (1 - see), nk=mix(mix(38, 2, lk), 8, 1 if on else 0) - 12 * fw - 10 * bk + 34 * lo - 12 * see * (1 - st) + 34 * st + .8 * sob - (14 * K(r, (6.6, 0.), (6.8, 1.)) if fin else 0), nth=5, nkn=4, fth=5, fkn=4), (sw, -.3 - .16 * fw * pw), -math.pi / 2 + .3 * L_ + .08 * R_, bulk=1.05 + .03 * math.sin(t * 10.5) * (r > 2) * (1 - .6 * see), nh=hand(PL_, -.33, LH, I1), fh=hand(PR_, .33, RH, IMPR))
        nl, nr = sum(r >= b - .02 for b in LB), sum(r >= b - .02 for b in RB); PL_.put(L_, I1, 2.6 if fin else .3 + .75 * pw, min(.75, .24 * nl) if nl else 0); PR_.put(R_, IMPR, .3 + .75 * pw, min(.7, .26 * nr) if nr else 0)
        for i, (o, b) in enumerate(zip(drops, (5.15, 5.6, 6.1))): H_ = h.J['nh' if i != 1 else 'fh']; d_ = t - b_(26 + b); z_ = H_.z - .07 - 4.9 * d_ * d_; o.matrix_world = Matrix.Translation((H_.x + .02 * i, H_.y - .09, z_)) @ Matrix.Diagonal((.011, .011, .017, 1)) if d_ > 0 and z_ > .45 else Matrix.Translation(AW)
        fk = flicker(t, HT, (b_(30.72), b_(32.72))) * on; fk = .03 if 6.72 < r < 6.86 else 2. if r >= 6.86 else fk   # black, then the last hit
        cold.data.energy = 26 * (1 - .75 * on) + 5 * on; lime.data.energy = 620 * fk; front.data.energy = 20 * fk + 12 * see * (fk > .03); foot.data.energy = 14 * (.35 + .65 * fk) * on; em.default_value = 11 * fk + .06; wl.default_value = .22 - .09 * on; [setattr(q.data, 'energy', 260 * (.5 + .5 * fk) * on) for q in rm]
        z = K(r, (1.95, h.J['head'].z - .02 if r < 1.96 else 1.56), (3, 1.56), (4.5, 1.70), (5.2, 1.86, 's'), (6.5, 1.8, 's'), (7, 1.6, 'i')); cm = ((0, Y, CZ), (0, 0, z), stepz(r, [(0, 8.6), (2, 11.6), (3, 14.2), (4, 17.2), (4.5, 20.)]) * K(r, (4.7, 1.), (6.5, .8 / .957, 's')) * (1 - .22 * K(r, (6.62, 0.), (7, 1., 'i')))); sc_ = lambda q: scr(q, *cm); cc, c2 = sc_(IMP), sc_(IMPR); u_ = sc_((IMP[0] + 1, MY, IMP[2]))[0] - cc[0]; bd = sc_((0, -.3, 1.32)); bw_ = sc_((1, -.3, 1.32))[0] - bd[0]
        T_ = lambda b: b_(26 + b) - T0; reach = K(r, (1.96, .0), (2.04, .5, 'l'), (2.14, .95, 'o'), (3, 1.), (4, 1.1), (4.08, 2., 'o'), (4.5, 2.1), (4.58, 5., 'o')) if on else 0; rc2 = K(r, (2.97, 0.), (3.06, .5, 'l'), (3.98, .55), (4.06, 1.2, 'o'))
        slip = K(r, (2, .3), (3, .32), (3.1, .5, 'b'), (3.5, .5), (3.6, .66, 'b'), (4, .68), (4.1, .82, 'b'), (4.5, .84), (4.6, 1., 'b')); bl = lambda I, L, x: [((q[0] - I[0]) * 1. + dx, dz, z_, s - T_(b)) for q, (b, dx, dz, z_) in ((I, k) for k in L)]
        BX_ = (-.56 - IMP[0], IMP[2] - 2.80, .56 - IMP[0], IMP[2] - 1.57); P_ = lambda L: [(BX_[0] + (BX_[2] - BX_[0]) * a_, BX_[1] + (BX_[3] - BX_[1]) * b__) for a_, b__ in L]; ka, kb = K(r, (4.6, 0.), (4.78, 1., 'o')), K(r, (4.98, 0.), (5.12, 1., 'o'))   # mom in two big clean pieces: her face on the last hit, her empty plate on the next beat
        big = dict(pic=MEM, box=BX_, polys=[(P_([(0, 0.331), (0.16, 0.163), (0.3, 0.141), (0.62, 0.0191), (0.8, 0.103), (1, 0.179), (0.955, 0.331), (1, 0.517), (0.6, 0.589), (0.33, 0.525), (0.1, 0.551)]), ka, .05 * (1 - ka), -.05 * (1 - ka)), (P_([(0, 0.584), (0.1, 0.563), (0.33, 0.538), (0.6, 0.601), (1, 0.542), (0.92, 0.703), (1, 0.897), (0.8, 0.838), (0.62, 0.875), (0.4, 0.85), (0.17, 0.947), (0.08, 0.863), (0.02, 0.753)]), kb, -.01 - .05 * (1 - kb), .012 + .05 * (1 - kb))], tear=(TR[0], K(r, (5.0, TR[1] - .025), (5.5, TR[1]), (6., TR[2], 'i')), .016 * K(r, (5., 0.), (5.35, 1.))) if 5 < r < 6.02 else None, dim=.12 * ka) if ka > 0 else None
        B1 = bl(IMP, ((3.47, .004, .0, .02), (4.47, -.012, .012, .032)), 0) if r > 3.4 else (); B2 = bl(IMPR, ((3.97, .0, .0, .026),), 0) if r > 3.9 else ()
        def glass(p):
            if not on: return
            if rc2 > 0: shatter.crack(p, c2, u_, s - T_(3), rc2, slip * .6, [(0, 80, .8), (T_(4) - T_(3), 110, 1.)], seed=11, blood=B2)
            shatter.crack(p, cc, u_, s, reach, slip, [(0, 120, 1.), (T_(3.5), 120, 1.), (T_(4.5), 190, 1.3), (T_(5), 25, .4)], [T_(3), T_(3.5), T_(4), T_(4.5), T_(4.5) + .1], keep=(-IMP[0] * .8, IMP[2] - 1.62, .2), blood=B1, big=big, through=r >= 6.86)
        cone = [([(.05, -1.3, 3.5), (.2, -1.3, 3.5), (.72, -.2, .7), (-.62, -.2, .7)], (.95, .97, 1), .22 * min(1.4, fk))]
        return dict(cam=cm, caps=pop('NOT ANYMORE.', (.5, .14), 1.7, t, R.at(t, .2), R.at(t, 1.96)), shake=kick(t, [T0], .06) + sum(kick(t, [q_], .045 + .014 * i_) for i_, q_ in enumerate(HT[1:])) + .004 * math.sin(t * 60) * st, flash=K(t, (T0, .3), (T0 + .07, 0., 'o')) if on else 0, post=[glass], air=dict(halos=[((0, MY - .1, 3.08), .4, (.8, .93, 1), .3 * min(1.3, fk))], shafts=cone if on else [], sat=.8 + .35 * on - .3 * see, top=.8, blur=.4, focus=9.0), figs=dict(hero=h))
    return upd
# ---------- the office ----------
def office(c, gold=0.0):
    a = lambda p, q: lerp(p, q, gold); world(a((.42, .5, .6), (.6, .48, .36)), .5); rich_room(c, wall=a((.27, .37, .41), (.36, .37, .33)), stripe=a((.24, .34, .38), (.33, .34, .3)), floor=(.24, .17, .12), trim=(.55, .55, .55), door=(.26, .13, .07), curtain=(.16, .2, .24), wains=True, day=True, win_e=2.6, age=.25, hall_e=1.2)
    shelf(c, 1.55, 1.95, .75, items='binders', seed=3); shelf(c, 1.55, 1.5, .75, items='books', seed=8); wallclock(c, 1.42, 2.5, hour=9.75, col=(.1, .12, .15)); plantpot(c, -1.62, .7, 1.25, 4); table2(c, .62, 0, .95, .66, .78, (.3, .15, .08), 'deskw'); wood('deskp', (.26, .13, .07), 0); rbox((.62, -.3, .42), (.86, .025, .58), MATS['deskp'], c)
    [rbox((.62 + s * .21, -.317, .42), (.36, .012, .44), wood('deskq', (.33, .17, .09), 0), c) for s in (-1, 1)]; chair2(c, 1.22, -.1, -1, (.1, .1, .12)); grp(c, lambda: laptop(c, 1.2))((.74, .1, .78), (0, 0, math.pi)); books(c, .95, .2, .78, 2, 5); b = Batch(c); b.box((.6, -.27, .81), (.24, .03, .055), wood('npl', (.12, .06, .03), 0)); b.done(); t = text('BOSS', (.6, -.288, .81), .042, gloss('nplt', (1, .8, .4), .3, .5), c, FONT); t.pass_index = 999; paperbin(c, .52, -.78)
    b = Batch(c); fr, tb = gloss('lfr', (.12, .13, .15), .4), gloss('ltube', (.9, .97, 1), .3, 5); b.box((.1, -.1, 3.05), (1.5, .2, .06), fr); [b.tube((x, -.1, 3.08), (x, -.1, 4.6), .006, fr, 6) for x in (-.5, .7)]; b.done(); b = Batch(c, 999); b.box((.1, -.1, 3.012), (1.4, .12, .02), tb); b.done().visible_shadow = False
    o_ = rbox((.5, 1.55, 2.62), (1.42, .05, .4), wood('hire', (.05, .1, .13), 0, rough=.3), c); t = text('NOW HIRING', (.5, 1.515, 2.62), .185, gloss('hiret', (1, .9, .66), .4, .9), c, FONT); t.data.extrude = .01; t.pass_index = o_.pass_index
    light('AREA', (-2, -5, 3.6), (0, 0, 1), 95 + 60 * gold, a((.85, .93, 1), (1, .88, .7)), 2, c); pool(c, (.1, -.35, 2.95), (.5, -.6, .4), 120 * (1 - gold), (.8, 1, .92), 74); light('SPOT', (.4, -2.2, 3.8), (.2, 0, .9), 130 + 60 * gold, a((.95, .97, 1), (1, .9, .7)), .2, c, 52); light('AREA', (0, -3.2, 1.7), (.0, -.6, .4), 26, (1, .95, .9), .6, c); light('SPOT', (-1.7, 1.35, 3.1), (.2, -1, 0), 900 + 1500 * gold, a((.8, .9, 1), (1, .8, .5)), .06, c, 60)
def thin(c, fn):   # no ink line on thin metal: small and far away the line breaks into dots
    n = set(c.objects); fn(c); [setattr(o, 'pass_index', 999) for o in c.objects if o not in n]
def cvcard(c): return grp(c, lambda: card(c, (0, 0, 0), .26, .35, pic_cv(), curl=.12))
class Tie:
    def __init__(s, c, col=(.05, .22, .72)): s.g = grp(c, lambda: tie(c, col))
    def face(s, p, a, turn=-90): s.g(p, tuple((Matrix.Rotation(a, 3, 'Y') @ Matrix.Rotation(turn * D, 3, 'Z')).to_euler()))   # turned to the camera, tilted in the picture
    def on(s, h): J = h.J; t = (J['neck'] - J['hip']).normalized(); s.face(J['neck'] - t * .06 + V((t.z, 0, -t.x)) * .07 + V((0, -.105, 0)), math.atan2(t.x, t.z), -58)
def s_office(c, cam):
    """person 2026-12-23: after the mirror the job scene "looks like it rised to the peak then stopped". So the punch goes on: he runs in behind the flying glass and slams his application on the desk, the boss
    sweeps it into the bin, and he comes back with the next one, faster and faster. DAY 1, 20, 45: six slams on the beats, one shot, the bin fills up. Nothing in here ever stands still"""
    office(c); h = hero(c); bs = Actor('boss', c, **SUIT); SL = (1, 2, 3, 4, 4.5, 5); cv = [cvcard(c) for _ in SL]; A = V((.44, -.34, .945)); bl = [new(ball(), gloss('blood', (.42, .008, .012), .18), c, 999) for _ in range(3)]; U = gait(2, True)[1]; far = (0, 0, -9)
    REST = [(.5 + .05 * x, -.79 - .012 * i, .5 + .022 * i, a) for i, (x, a) in enumerate(((-1.2, -14), (1.1, 12), (-.4, -30), (1.3, 27), (-1.5, 9), (.2, -8)))]
    def upd(t, a):
        r = R.beat(t); run = K(r, (.62, 1.), (.98, 0.)); gp, gx, gz = gait(min(2, 2 * r), True); n = sum(r >= b for b in SL); b0, b1 = SL[max(0, n - 1)] if n else 0, SL[n] if n < len(SL) else 9; gap = min(1, b1 - b0); s = r - b0
        w0, w1 = b0 + .16 * gap ** 1.4, b1 - (.32 if gap > .9 else .22); up = (K(r, (b1 - .5, .5), (b1 - .3, .8), (b1, 0., 'l')) if n == 0 else K(r, (w0, 0.), (w0 + (w1 - w0) * (.55 if gap > .9 else .9), 1., 's'), (w1, 1.), (b1, 0., 'l'))) if n < len(SL) else .35 * K(r, (5.2, 0.), (5.6, 1.)); hit = math.exp(-s * 7) * (n > 0)
        HP = V((-.13, -.07, -.05)); hp = tuple(A + HP); hu = (-.08 + .06 * (1 - gap), -.42, .92)   # the next one comes from his hip, edge first, over the top and down on the desk
        nh = mix(hp, hu, up); nh = (nh[0], nh[1], nh[2] + (.34 if gap > .9 else .2) * math.sin(math.pi * min(1, up)) * (w1 <= r < b1 or n == 0))
        lunge = P(lean=mix(27, 13, up) + 5 * hit, nk=mix(-2, -8, up) - 6 * hit, nth=34, nkn=30, fth=-30, fkn=8); freehand(h, (mix(lunge, add(gp, lean=6), run), (-.32 + (gx - U), -.34), 0, dict(rz=mix(.79, gz, run))), 0, nh, mix((-.3, .0, 1.0), (-.52, .02, 1.12), 1 - up)); H = h.J['nh']
        sw = [K(r, (b + .16, 0.), (b + .3, 1.), (b + .5, 0.)) for b in SL]; q_ = max(sw); bs.pose(add(SIT_, lean=8 + 12 * q_, nk=6 + 6 * hit), (1.16, -.1), math.pi, rz=.6, nh=mix((.8, -.36, 1.02), (.56, -.5, .93), q_), fh=(.86, .1, .86))
        for i, (b, g) in enumerate(zip(SL, cv)):
            p0 = SL[i - 1] + .16 if i else 0
            if r < p0 or (r < b and i and up < .75 and r < b - .34): g(far); continue
            if r < b: tn = 80 * D * min(1, up * 1.05) * (i > 0); q = V(H) - V((HP.x * (.25 + .65 * math.cos(tn)), HP.y, HP.z)) * 1.0 if up > .03 else A; e = K(r, (b - .16, 0.), (b, 1.)); g(mix(tuple(q + V((0, .05, .02))), tuple(A), e), (-34 * D * e, (-16 * (1 - e)) * D, tn)); continue
            f = K(r, (b + .2, 0.), (b + .34, 1.)); x, y, z, an = REST[i]; d_ = max(0, r - b - .3) * .497; zf = max(z, A.z - .5 * 9.8 * d_ * d_); fl = min(1, (A.z - zf) / (A.z - z)); g((mix(A.x + .02 * f, x, fl), mix(A.y, y, f), zf), (-34 * D * (1 - f), an * D * fl + .35 * math.sin(3.1 * fl), 0))
        for i, (o, (x, z)) in enumerate(zip(bl, ((-.018, .036), (.014, .04), (.036, .022)))): o.matrix_world = Matrix.Translation(H + V((x, -.06, z))) @ Matrix.Diagonal((.021, .008, .011, 1)) if r < 2.2 else Matrix.Translation((0, 0, -9))
        go = K(r, (0, 0.), (.95, 1., 'i')); dive = K(r, (5.36, 0.), (6, 1., 'i')); st_ = stepz(max(r, 1), [(1, 14.6), (2, 13.9), (3, 13.1), (4, 12.2), (4.5, 11.5), (5, 10.8)]); tz = K(r, (1, .98), (4, .92), (5.2, .84)); T = mix((.2, 0, 1.44), (.34, -.4, tz), go)
        cm = (mix((0, Y, 1.75), (.34, Y, 2.3), go), mix(T, (.5, -.78, .5), dive), mix(mix(33., st_, go), 3.4, dive) * (1 if r < .97 else punch(t, [b_(33 + b) for b in SL], .06)))
        cap = pop('DAY 1', (.5, .11), 1.6, t, R.at(t, .05), R.at(t, 1.98)) + pop('DAY 20', (.5, .11), 1.6, t, R.at(t, 2), R.at(t, 3.98)) + pop('DAY 45', (.5, .11), 1.7, t, R.at(t, 4), R.at(t, 5.9)) + pop('"WE\'LL CALL YOU"', (.67, .19), 1.05, t, R.at(t, 1.4), R.at(t, 5.5))
        return dict(cam=cm, caps=cap, shake=sum(kick(t, [b_(33 + b)], .016 + .003 * i) for i, b in enumerate(SL)), air=dict(halos=[((-.95, 1.6, 1.7), .4, (.8, .92, 1), .22 * (1 - go))], top=.75, blur=.4, sat=1.02, fade=1 - .9 * K(r, (5.5, 0.), (6, 1.))), figs=dict(hero=h, boss=bs))
    return upd
# ---------- rain street ----------
def bagp(c):   # delivery backpack with straps, lid and a pizza badge
    b = Batch(c); m, d_, w = gloss('dbag', (.05, .46, .42), .3, .05, bumps=.1), gloss('dbagd', (.03, .28, .27), .4), gloss('dbagl', (.95, .92, .82), .3, .1); b.box((0, 0, 0), (.32, .36, .42), m, r=.03); b.box((0, 0, .17), (.335, .375, .06), d_, r=.012); [b.box((0, -.184, z), (.3, .008, .012), w, r=.002) for z in (.12, -.17)]; b.tube((0, -.178, -.02), (0, -.19, -.02), .085, w, 26); b.tube((0, -.19, -.02), (0, -.193, -.02), .07, gloss('piz', (.95, .5, .08), .4, .1), 26); [b.tube((x, -.19, z), (x, -.198, z), .014, gloss('pepp', (.7, .05, .03), .4), 10) for x, z in ((-.03, .01), (.03, 0), (0, -.055))]; b.box((.17, -.1, 0), (.02, .05, .36), d_); b.box((.17, .1, 0), (.02, .05, .36), d_); b.done()
def pbox(c): b = Batch(c); k, rd = paint('kraft', (.68, .46, .24), age=.2, world=False), gloss('pbr', (.72, .07, .04), .5, .06); b.box((0, 0, 0), (.37, .37, .055), k, r=.006); b.box((0, -.187, 0), (.24, .004, .032), rd, r=.001); b.box((0, 0, .029), (.3, .3, .003), rd, r=.001); b.done()
def pizza2(c, s=.46):   # box burst open, the pizza half out of it
    b = Batch(c); k = paint('kraft', (.68, .46, .24), age=.2, world=False); b.box((0, 0, .012), (s, s, .016), k, r=.004); [b.box((q * s / 2, 0, .03), (.012, s, .045), k, r=.003) for q in (-1, 1)]; b.box((0, s * .62, .2), (s, .014, s), k, rot=(-.55, .1, 0), r=.004); b.box((0, s * .605, .2), (s * .7, .012, s * .7), gloss('pbr', (.72, .07, .04), .5, .06), rot=(-.55, .1, 0), r=.004); b.done(); b = Batch(c); cr, ch, sa, pe, ol = gloss('crust', (.82, .47, .15), .5, .04, bumps=.5), gloss('chz', (1, .72, .22), .18, .08, .15, .5), gloss('sauce', (.7, .1, .03), .2, .05), gloss('pepp', (.7, .05, .03), .4), gloss('pars', (.08, .32, .04), .5, .02); r = s * .43; P0 = V((.05, -.05, .035)); b.turn(P0, [(0, r * .96), (.012, r), (.024, r * .97), (.026, r * .9), (.014, r * .86)], cr, 40); b.turn(P0, [(.016, r * .88), (.018, .0005)], sa, 40); rn = random.Random(3)
    for _ in range(46): a, q = rn.uniform(0, 6.28), r * .8 * math.sqrt(rn.random()); b.blob(P0 + V((q * math.cos(a), q * math.sin(a), .02)), (rn.uniform(.02, .045), rn.uniform(.02, .04), .007), ch, 10)
    for a, q in ((0, .55), (1.2, .5), (2.4, .6), (3.6, .52), (4.9, .58), (.6, .05)): b.turn(P0 + V((q * r * math.cos(a), q * r * math.sin(a), .024)), [(0, .034), (.006, .035), (.009, .03), (.0085, .0005)], pe, 18); b.blob(P0 + V((q * r * math.cos(a + .5), q * r * math.sin(a + .5), .028)), (.014, .008, .004), ol, 8)
    b.done()
def wet_street(c, x0=-5, x1=12, seed=3, lamps=(-1.5, 2.9, 7.3)):
    world((.1, .12, .3), .42); city(c, x0, x1, seed=seed); wires(c, x0=x0 - 2, x1=x1 + 2); [street_things(c, k, X=(x0 + 3.4 + k * 5.2, x0 + 7 + k * 5.2)) for k in range(int((x1 - x0) / 6))]; return [lamp(c, x, e=330)[1] for x in lamps]
def s_rain(c, cam):
    HL = wet_street(c); h = hero(c); kl = light('AREA', (0, -4, 4), (0, 0, 1), 150, (.62, .72, 1), 2, c); rim = LK.rim(c, (0, 3.2, 3.4), (0, -.4, 1), 900, (.5, .66, 1), 50); kl.visible_glossy = False; kl.data.energy = 70; lc = pool(c, (0, -.7, 3.4), (0, -.4, .4), 0, (1, .7, .4), 40); SW = b_(43); bx = grp(c, lambda: bagp(c)); pz = grp(c, lambda: pbox(c)); sp = grp(c, lambda: pizza2(c)); rn_ = Rain(c, 460)
    US = 3.0; PS, XS, ZS = gait(US, True); X0 = -.6; XF = XS + X0 + .75; T1, TA = b_(41.4), R.act(b_(41.4)); J0 = [gait(k, True) for k in range(4)]; FT = [J0[k][1] + X0 + leg(0, True)[0] for k in range(4)]
    [rn_.burst((x + .02, -.4 - .05 * (-1) ** k, 0), R.act(b_(39 + k)) if k else -.03 + R.act(b_(39)), 30, 2.3, .014, 1.0, 20 + k) for k, x in enumerate(FT[:3])]; rn_.burst((XF - .1, -.45, 0), R.act(SW), 60, 3.1, .02, 1.5, 7); rn_.burst((XS + X0 + 1.6, -.6, 0), R.act(b_(44)), 22, 1.6, .012, .8, 9)
    FALL = P(lean=-62, nk=20, nth=62, nkn=20, fth=88, fkn=44, nsh=60, nel=20, fsh=-40, fel=20); LIE = P(lean=-38, nk=30, nth=100, nkn=24, fth=112, fkn=60); SITG = P(lean=20, nk=44, nth=110, nkn=62, fth=122, fkn=80); PUFF = lambda J, t, k: [(J['head'] + V((.2 + .3 * q, -.05, -.06 + .1 * q)), .05 + .12 * q, (.8, .88, 1), .3 * k * math.sin(math.pi * q)) for q in [((t * 1.25 + j / 3) % 1) for j in range(3)]]
    def upd(t, a):
        r = R.beat(t); p, x, z = gait(min(US, r), True); x += X0; s = K(r, (3.0, 0.), (4.0, 1., 'l')); rise = K(r, (4.9, 0.), (5.9, 1.))
        if s > 0: p = mix(mix(PS, FALL, ss(s * 1.3)), LIE, K(r, (3.8, 0.), (4.1, 1.))); p = mix(p, add(SITG, lean=osc(t, 1.25, 5), nk=osc(t, 1.25, 4, .2)), rise); x = mix(XS + X0, XF, s); z = mix(ZS, .17, s * s) + .42 * math.sin(math.pi * s) * (s < 1)
        arms = K(r, (2.9, 0.), (3.4, 1.)); gd = K(r, (3.7, 0.), (4.05, 1.)); nh = mix((x + .42, -.52, z + .36 + .02 * math.sin(r * math.pi)), (x + .1, -.75, z + .75), arms); nh = mix(mix(nh, (x - .32, -.62, .08), gd), (x + .28, -.55, .42), rise); fh = mix(mix((x + .38, -.24, z + .34), (x - .3, .0, z + .7), arms), (x - .3, -.1, .08), gd)
        h.pose(p, (x, -.4), 0, rz=z, nh=nh, fh=fh); J = h.J; tor = (J['neck'] - J['hip']).normalized(); BP = J['neck'] - tor * .2 + V((-tor.z, 0, tor.x)) * .26; bx(BP, (0, math.atan2(tor.x, tor.z), 0))
        f = K(r, (3.0, 0.), (5.0, 1., 'l')); P0 = V((XS + X0 + .5, -.5, ZS + .42)); land = r >= 5; pz(AW if land else (x + .5, -.5, z + .4) if r < 3 else P0 + V((1.15 * f, -.1 * f, 2.3 * f - 2.98 * f * f)), (0, 400 * f * D, 0)); sp((P0.x + 1.15, -.62, .01) if land else AW, (0, 0, .15))
        lag = swing(t, SW + .12, .1, .5, .22); cx = K(r, (0, X0 + .3), (3, XS + X0 + .35, 'l'), (4.4, XF + .3, 'o')) + lag; kl.location.x = x; rim.location.x = x + .4; lc.location.x = x + .15; lc.data.energy = 230 * rise; rn_.put(a, cx, [(J['head'], .165), (J['ns'], .08), (BP + V((0, 0, .1)), .15)])
        d = dict(cam=((cx, Y, 1.6), (cx, 0, 1.36), K(r, (0, 37.), (4, 33.), (7, 30., 'l')) * punch(t, [SW], .06)), roll=2.5 * lag, caps=pop('DAY 60', (.5, .12), 1.6, t, R.at(t, .05), R.at(t, 2.3)) + pop('"YOU\'RE FIRED"', (.5, .12), 1.5, t, R.at(t, 5.05)), shake=kick(t, [SW], .04) + kick(t, [b_(44)], .015),
                    air=dict(shafts=[([(q.x - .1, 1.7, q.z), (q.x + .1, 1.7, q.z), (q.x + .8, .8, 0), (q.x - .8, .8, 0)], (1, .72, .42), .2) for q in HL[:2]], halos=[(q, .22, (1, .75, .45), .6) for q in HL] + PUFF(J, t, rise), focus=11.4, blur=.7, top=.75, sat=1.2 - .3 * rise), figs=dict(hero=h))
        if r < 1.15: fx = K(r, (0, FT[0]), (1.15, FT[1], 's')); close(d, (fx, Y, .8), (fx + .02, -.4, .3), K(r, (0, 8.), (1.15, 9.5, 'l')))   # his shoe hits the puddle on the cut
        return d
    return upd
# ---------- 42-47 the interview he was sure about ----------
def s_wait(c, cam):
    world((.32, .4, .5), .42); rich_room(c, wall=(.2, .32, .34), stripe=(.18, .29, .31), floor=(.2, .15, .12), trim=(.5, .52, .52), door=(.3, .15, .08), curtain=(.16, .22, .26), day=True, win_e=1.3, age=.35, hall_e=.4); wallclock(c, 1.42, 1.95, hour=5.2, col=(.12, .12, .14)); plantpot(c, 1.55, .85, 1.1, 7); [chair2(c, x, .55, 1, (.3, .15, .08)) for x in ()]; ch = [chair2(c, x, -.25 + 0 * x, 1, (.12, .13, .17)) for x in (-.5,)]; b = Batch(c); pl, mt = gloss('plast', (.08, .2, .3), .3, bumps=.1), metal('chrm', (.6, .62, .66), .2, .05)
    for x in (-1.35, -.72, -.09 + 1.6): b.box((x, 1.12, .46), (.44, .42, .04), pl, r=.018); b.box((x, 1.36, .78), (.44, .04, .42), pl, rot=(-.12, 0, 0), r=.018); [b.tube((x + s * .18, 1.12 + q * .16, 0), (x + s * .18, 1.12 + q * .16, .45), .013, mt, 8) for s in (-1, 1) for q in (-1, 1)]
    b.done(); o_ = rbox((.5, 1.55, 2.6), (1.2, .05, .32), wood('hire', (.05, .1, .13), 0, rough=.3), c); t_ = text('INTERVIEWS', (.5, 1.515, 2.6), .15, gloss('hiret', (1, .9, .66), .4, .7), c, FONT); t_.pass_index = o_.pass_index
    b = Batch(c); fr, tb_ = gloss('lfr', (.12, .13, .15), .4), gloss('ltube2', (.85, .95, 1), .3, 4); b.box((.1, -.1, 3.05), (1.5, .2, .06), fr); b.done(); b = Batch(c, 999); b.box((.1, -.1, 3.012), (1.4, .12, .02), tb_); b.done().visible_shadow = False; h = hero(c, **SMART); ti = Tie(c); ph, em, L = phone(c); cv = cvcard(c)
    k1 = light('SPOT', (0, -1.6, 3.6), (-.1, -.1, .8), 300, (.85, .95, 1), .15, c, 50); k2 = light('AREA', (-2, -5, 3.4), (0, 0, 1), 120, (.7, .84, 1), 2, c)
    def upd(t, a):
        r = R.beat(t); buzz = K(r, (.9, 0.), (1.3, 1., 'b')); hit = K(r, (2.0, 0.), (2.7, 1.)); pull = K(r, (3.2, 0.), (3.7, 1.)); fall = K(r, (4.0, 0.), (5.0, 1., 'i')); jig = .012 * abs(math.sin(t * 9)) * (1 - buzz)
        h.pose(add(SIT_, lean=K(r, (0, 2.), (1.3, 8.), (2.0, 8.), (2.9, 22.)) + osc(t, .4, .5), nk=K(r, (0, -8.), (1.3, 20.), (2.1, 20.), (3.0, 38.)), nkn=-4 * jig), (-.48, -.25), 0, rz=.6, nh=mix((-.02, -.46, .8 + jig), (.08, -.48, 1.1), buzz * (1 - .9 * K(r, (3.0, 0.), (3.4, 1.)))), fh=mix(mix((.02, .02, .74), (-.18, -.2, 1.16), K(r, (2.8, 0.), (3.2, 1.))), (.2, -.3, .98), pull))
        if r < 3.2: ti.on(h)
        else: f_ = h.J['fh']; ti.face(mix(tuple(f_ + V((.02, -.12, 0))), (.34, -.5, .1), fall), (24 * math.sin(r * 5) - 40 * fall) * D)
        H = h.J['nh']; q = grip(H); on = K(r, (.9, 0.), (1.2, 1.)) * (1 - K(r, (3.0, 0.), (3.4, 1.))); ph(q, (0, (24 + 40 * (1 - on)) * D, 0)); em.default_value = 6 * on + .15; L.data.energy = (8 + 12 * hit) * on; L.location = H + V((0, -.2, .24)); k1.data.energy = 300 - 250 * hit; k2.data.energy = 120 - 92 * hit; MATS['ltube2'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4 * (1 - .93 * hit); S.world.node_tree.nodes['Background'].inputs[1].default_value = .42 - .2 * hit; cv((-1.35 + .63, 1.02, .5) if 0 else AW)
        d = dict(cam=((0, Y, 1.7), (-.02, 0, 1.36), K(r, (0, 30.), (5, 26., 'l'))), caps=pop('DAY 200', (.5, .065), 1.6, t, R.at(t, .05), R.at(t, 1.9)) + pop('WE REGRET TO INFORM YOU...', (.5, .065), 1.25, t, R.at(t, 2.0)), shake=kick(t, [b_(48)], .015), air=dict(halos=[(q, .18, (.5, .75, 1), .4 * on), ((-.95, 1.6, 1.7), .35, (.7, .88, 1), .15)], top=.75, sat=1.05 - .22 * hit, blur=.4, gain=1 - .12 * hit), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)])
        if r >= 4.0: close(d, (.2, Y, 1.4), (.24, -.4, K(r, (4, .9), (5, .22, 'i'))), 12, caps=pop('WE REGRET TO INFORM YOU...', (.5, .065), 1.25, t, R.at(t, 2.0)))   # the tie falls out of the picture
        return d
    return upd
# ---------- 47-56 rock bottom, and then mom writes ----------
def s_low(c, cam):
    sd, tb, st, fm, BL = his_room(c, 30); BL.default_value = .15; S.world.node_tree.nodes['Background'].inputs[1].default_value = .2; h = hero(c, **SMART); rim(c, (-1.6, 1.2, 2.4), (-.4, -.2, 1), 150, (.42, .56, 1)); eb = light('POINT', (0, 0, 0), None, 0, (1, .3, .06), .04, c); ph, em, L = phone(c); tb((TX, .02, 0)); st((-.5, -.25, 0)); fm((.72, .2, .775), (-1.5, 0, .3)); on_door(c, SPOT_[:3], ('NO', 'NO', 'NO'))
    [beer(c, (x, y, .76), 1.1, k, l, seed=i) for i, (x, y, k, l) in enumerate(((.5, .16, 'green', 0), (.62, .0, 'amber', .35), (.77, .16, 'amber', 0)))]
    for i, (x, y, a, k) in enumerate(((-.98, -.72, .5, 'green'), (.92, -.75, 2.5, 'amber'), (1.24, -.3, .3, 'green'))): grp(c, lambda: beer(c, (0, 0, 0), 1.1, k, 0, seed=9 + i))((x, y, .04), (0, 90 * D, a)) if i != 1 else None
    ti = grp(c, lambda: tie(c, (.05, .22, .72))); noodle_g = grp(c, lambda: noodle_pack(c, w=.2)); noodle_g((1.0, .1, .05), (-1.2, .2, .6)); AT = (.4, -.16, .76); ashtray(c, AT, 7); MATS['ash'].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .8; cg = grp(c, lambda: thin(c, cigarette)); BH = grp(c, lambda: beer(c, (0, 0, -.14), 1.1, 'amber', 0, seed=4)); bl = light('AREA', (1.5, .5, .7), (.6, -.6, .03), 22, (1, .8, .55), .25, c); BF = Fall(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bottle.json')); PH0 = V((.24, -.60, .014))
    k1 = light('SPOT', (.3, -1.2, 3.4), (.1, -.1, .7), 45, (.8, .66, .6), .12, c, 38); cool_fill(c, 20); moon(c, 40); light('AREA', (1.3, 1.2, 1.3), (.4, 0, .9), 12, (1, .5, .2), .4, c); T0 = 'I failed mom'
    def upd(t, a):
        r = R.beat(t); see = K(r, (2.3, 0.), (2.9, 1.)); typ = K(r, (4.1, 0.), (4.5, 1.), (6.9, 1.), (7.1, 0.)); cr = K(r, (7.0, 0.), (7.5, 1., 's')); up = K(r, (8.1, 0.), (8.8, 1., 'b')); br = osc(t, .4, 1.2); n = K(r, (4.5, 0.), (5.3, len(T0), 'l'), (6.2, len(T0), 'l'), (6.8, 0., 'l'))
        ti(mix((.78, -.44, .5), (.8, -.44, .03), K(r, (0, 0.), (.45, 1., 'i'))), (0, -88 * D, .4 + .25 * K(r, (0, 1.), (.6, 0.))))
        h.pose(add(SIT_, lean=K(r, (0, 30.), (2.3, 34.), (3.0, 20.), (7, 22.), (8.1, 24.), (8.8, 4.)) + br, nk=K(r, (0, 40.), (1.9, 40.), (2.4, 18.), (3.0, 26.), (3.6, 20.), (5.5, 34.), (7.2, 28.), (8.1, 24.), (8.8, -6., 'b'))), (-.48, -.25), 0, rz=.6,
               nh=mix(mix((.12, -.56, .5), tuple(PH0 + V((-.02, -.02, .12))), K(r, (1.8, 0.), (2.25, 1.))), (.08, -.48, 1.1 + .01 * abs(math.sin(t * 22)) * (4.5 < r < 5.3 or 6.2 < r < 6.8)), see), fh=mix(mix((.2, .02, 1.0 + .02 * br), (AT[0] - .1, AT[1] + .02, .9), cr), (.1, .04, .86), up))
        H = h.J['nh']; BH(*BF.at(t - (R.at(t, 1) - BF.hit)))   # baked physics (bake.py): slips out of his hand, touches the floor on the beat, rolls to the phone
        q = grip(H); on = see * (1 - cr); buz = K(r, (1.7, 0.), (1.8, 1.)); low_ = r < 2.35; up_ = K(r, (2.35, 0.), (2.9, 1.)); ph(PH0 + V((.004 * math.sin(t * 90) * buz * (r < 2.2), 0, 0)) if low_ else q if on > .03 else (.22, -.34, .77), (0, 90 * D, .5) if low_ else (0, (24 + 40 * (1 - up_) if on > .03 else 88) * D, 0)); em.default_value = 6 * max(on, buz * (r < 3)) + .1; love = K(r, (3.3, 0.), (4.0, 1.)); pc = mix((.5, .72, 1), (1, .66, .36), love); L.data.energy = (12 + 12 * love) * max(on, .5 * buz * (r < 3)); L.data.color = pc; L.location = V((.24, -.62, .3)) if low_ else H + V((0, -.2, .24))
        F0 = h.J['fh']; tip = F0 + V((.15, -.02, .06)); out = r > 7.6; cg(F0 + V((.03, -.05, .04)) if not out else (AT[0] - .03, AT[1], AT[2] + .15), (0, mix(-20, 62, cr) * D, 0) if not out else (0, 66 * D, .3)); src = V(tip) if not out else V((AT[0], AT[1], .86)); eb.location = src + V((0, -.08, 0)); eb.data.energy = 1.6 * (not out); live = 1 - .8 * K(r, (7.5, 0.), (8.0, 1.))
        smoke = [(src + V((.05 * math.sin(2.2 * t + 7 * k) + .1 * k, 0, .95 * k)), .03 + .13 * k, (.62, .68, .8), .17 * live * math.sin(math.pi * min(1, k * 1.05 + .05))) for k in [((t * .45 + j / 9) % 1) for j in range(9)]]
        M = [('Did you eat?', 0, '23:12', 0, False)] + ([('I saved you a plate', 0, '23:12', 0, True)] if r >= 3.3 else [])
        cp = pop('DAY 230', (.5, .12), 1.6, t, R.at(t, .05), R.at(t, 2)) if r < 2 else wa(name='Mom', col=MC, dy=slide(r, 1.95, 7.05), msgs=M, an=[K(r, (2.3, 0.), (2.7, 1., 'b')), K(r, (3.3, 0.), (3.7, 1., 'b'))], body=268, bar=T0[:int(n)] + ('|' if math.sin(t * 20) > -.3 else ''))
        pl_ = K(r, (3.3, 0.), (3.6, .35, 'o'), (7.0, 1., 'l'), (8.2, 1.), (8.7, 0.))   # her text pulls the camera to him, he gets up and it lets go
        d = dict(cam=((0, Y, 1.75), mix((.04, 0, K(r, (1.6, 1.34), (2.6, 1.5))), (-.12, 0, 1.64), pl_), mix(K(r, (0, 29.), (9, 26.6, 'l')), 20.5, pl_)), caps=cp, air=dict(halos=smoke + [(q, .2 + .1 * love, pc, .5 * on)], sat=1.05, top=.7, blur=.4), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)] if on > .9 else [])
        if r < 2.2: close(d, (.5, Y, 3.3), mix((.72, -.62, .16), (.36, -.62, .07), K(r, (.7, 0.), (1.9, 1., 's'))), K(r, (0, 9.6), (.7, 8.6, 'l'), (2.2, 6.4)))   # his tie lands, the bottle slips out of his hand, rolls and leads us to the phone: mom
        if 7.2 <= r < 8.2: close(d, (AT[0], Y, 2.6), (AT[0] + .04, 0, .93), K(r, (7.2, 7.4), (8.2, 6.4, 'l')), caps=[])   # he puts it out
        return d
    return upd
# ---------- 56-60 again: same street, same rain, this time it arrives ----------
def s_again(c, cam):
    HL = wet_street(c, -5, 8, 3, (-1.5, 3.2)); h = hero(c); kl = light('AREA', (0, -4, 4), (0, 0, 1), 170, (.66, .74, 1), 2, c); rim = LK.rim(c, (0, 3.2, 3.4), (0, -.4, 1), 1500, (1, .7, .4), 50); kl.visible_glossy = False; kl.data.energy = 110; hot = light('SPOT', (3.0, -2.4, 3.3), (2.2, -.4, .9), 240, (1, .78, .5), .2, c, 50); bx = grp(c, lambda: bagp(c)); pz = grp(c, lambda: pbox(c)); rn_ = Rain(c, 460); cu = Actor('cust', c, **GREY, tee=(.12, .2, .36), shorts=(.05, .05, .09), pants=True); um = grp(c, lambda: umbrella(c))
    X0 = -.75; G1 = [gait(k, True) for k in range(4)]; XE = G1[2][1] + X0 + .28; [rn_.burst((G1[k][1] + X0 + leg(0, True)[0], -.42, 0), R.act(b_(60 + k)) - (0 if k else .03), 44 if k == 0 else 28, 2.9 if k == 0 else 2.2, .016, 1.2, 40 + k) for k in range(3)]; STD = P(lean=30, nk=-2, nth=26, nkn=30, fth=-4, fkn=26)
    def upd(t, a):
        r = R.beat(t); p, x, z = gait(min(2.0, r), True); x += X0; sp = K(r, (2.0, 0.), (2.6, 1.)); hv = osc(t, 1.3, 1.); p = mix(p, add(STD, lean=5 * hv, nk=-4 * hv), sp); x = mix(x, XE, sp); gv = K(r, (2.4, 0.), (3.0, 1., 'b')); z = mix(z, .868 - .045 - .008 * hv, sp); cxu = XE + .92
        nh = mix((x + .42, -.55, z + .36), (x + .5, -.55, 1.12), gv); fh = mix((x + .38, -.24, z + .34), (x + .17, -.26, .56), gv); h.pose(p, (x, -.4), 0, rz=None if sp >= 1 else z, nh=nh, fh=fh); J = h.J; tor = (J['neck'] - J['hip']).normalized(); BP = J['neck'] - tor * .2 + V((-tor.z, 0, tor.x)) * .26; bx(BP, (0, math.atan2(tor.x, tor.z), 0)); tk = K(r, (2.5, 0.), (3.0, 1.))
        PZ = V(mix((x + .5, -.5, z + .4), (x + .56, -.4, 1.13), gv)); pz(PZ, (0, 0, 0)); cu.pose(P(lean=2 + 5 * tk, nk=-2 + 6 * tk), (cxu, -.3), math.pi, nh=mix((cxu - .2, -.5, 1.0), tuple(PZ + V((.15, -.1, -.02))), tk), fh=(cxu - .1, -.05, 1.24)); um((cxu - .06, -.08, 1.28), (0, -.08 + .02 * math.sin(t * 3), 0))
        cx = K(r, (0, X0 + .5), (2.2, XE + .35, 's')); kl.location.x = x; rim.location.x = x + .4; rn_.put(a, cx, [(J['head'], .165), (J['ns'], .08), (BP + V((0, 0, .1)), .15), (V((cxu - .1, -.1, 1.7)), .5)])
        return dict(cam=((cx, Y, 1.6), (cx, 0, 1.36), K(r, (0, 30.), (.5, 37., 'o'), (4, 33., 'l')) * punch(t, [b_(63)], .05)), caps=pop('AGAIN.', (.5, .1), 2.1, t, R.at(t, .02)), shake=kick(t, [b_(60)], .035), air=dict(halos=[(q, .22, (1, .75, .45), .65) for q in HL] + [(J['head'] + V((.2 + .3 * q, -.05, -.06 + .1 * q)), .05 + .12 * q, (.85, .9, 1), .3 * sp * math.sin(math.pi * q)) for q in [((t * 1.3 + j / 3) % 1) for j in range(3)]], shafts=[([(q.x - .1, 1.7, q.z), (q.x + .1, 1.7, q.z), (q.x + .8, .8, 0), (q.x - .8, .8, 0)], (1, .72, .42), .25) for q in HL], focus=11.4, blur=.7, top=.75, sat=1.25), figs=dict(hero=h, cust=cu))
    return upd
# ---------- 60-64 nights: every NO lands on a beat, he keeps writing ----------
def pic_poster(name='postp'):   # his own words, written with a thick marker
    from PIL import ImageDraw
    im = rich._im(760, 560, (250, 240, 214), 12, .25); d = ImageDraw.Draw(im); RED = (206, 34, 26)
    for w, y, z, c_ in (('NOT UNTIL', 46, 124, (26, 24, 34)), ('I WIN.', 214, 214, RED)): d.text((380, y), w, font=rich.F_('MontserratXB.ttf', z), fill=c_, anchor='mt', stroke_width=3, stroke_fill=c_)
    d.line([(70, 446), (260, 430), (480, 440), (690, 424)], fill=RED, width=22, joint='curve'); d.line([(110, 484), (330, 470), (640, 474)], fill=RED, width=14, joint='curve'); return picture(name, im, .7, .16)
def s_study(c, cam):   # 4 AM, he falls asleep over it. NO, NO, NO on the beat wake him, and he answers
    sd, tb, st, fm, BL = his_room(c, 12); BL.default_value = .15; h = hero(c); tb((TX, .02, 0)); st((-.5, -.25, 0)); fm((.76, .16, .88), (0, 0, .1)); lp = grp(c, lambda: laptop(c, 1.8)); lp((.42, .02, .76)); books(c, .1, .2, .76, 3, 2); L6 = on_door(c, SPOT_, ('NO', 'NO', 'NO', 'NO', 'NO', 'NO')); grp(c, lambda: bagp(c))((-1.05, .35, .21), (0, 0, .5)); b = Batch(c); mg = gloss('mug', (.75, .16, .08), .15); b.turn((.68, -.16, .76), [(0, .04), (.1, .042), (.1, .036), (.01, .034), (.01, .0005)], mg, 24); b.path([V((.722 + .028 * math.sin(a), -.16, .81 + .028 * math.cos(a))) for a in [math.pi * i / 8 for i in range(9)]], .006, mg); b.done()
    pn = grp(c, lambda: (along(new(tube(), gloss('pen', (.75, .06, .04), .3), c, nid()), (0, 0, 0), (0, 0, .15), .013))); PO = grp(c, lambda: card(c, (0, 0, 0), .66, .49, pic_poster(), curl=.05)); PO0, PO1 = V((.12, -.24, .772)), V((.52, 1.5, 1.6)); wallclock(c, -.02, 2.42, hour=4.0)
    warm_key(c, 45); cool_fill(c, 26); moon(c, 40); LK.rim(c, (-1.6, 1.2, 2.4), (-.4, -.2, 1), 130); light('POINT', (.3, -.25, 1.0), None, 6, (.55, .75, 1), .1, c); dl = light('SPOT', (.7, -.7, 2.2), (.1, -.1, .76), 230, (1, .7, .38), .06, c, 60); fl = light('SPOT', (.4, -1.6, 2.4), (.5, 1.5, 1.6), 0, (1, .16, .1), .1, c, 46); wn = light('SPOT', (.2, -1.6, 2.6), (.52, 1.5, 1.6), 0, (1, .82, .5), .1, c, 40); NO_ = (-1, -1, -1, 1, 1.5, 2)
    def upd(t, a):
        r = R.beat(t); nod = K(r, (0, .55), (.8, 1., 's'), (1.0, 1.), (1.16, 0., 'o')); wr = K(r, (1.2, 0.), (1.4, 1.), (2.1, 1.), (2.25, 0.)); lift_ = K(r, (2.16, 0.), (2.7, 1., 's')); fly = K(r, (2.72, 0.), (3.0, 1., 'l')); jolt = math.exp(-(r - 1) * 5) * (r >= 1)
        for k, g in enumerate(L6): T = NO_[k]; s = K(r, (T - .34, 0.), (T, 1., 'l')) if T > 0 else 1; x, zz, an = SPOT_[k]; g((mix(.3, x, s), mix(-2.6, 1.545, s), mix(1.55, zz, s)) if s > 0 else AW, (0, an + (1 - s) * 1.6 + .08 * kick(t, [R.at(t, T)] if T > 0 else [], 1, 6, 8), 0))   # each NO flies in and slaps the door on its beat
        hit = max([math.exp(-(r - T) * 5) for T in NO_ if 0 < T <= r] or [0]) * (r < 3); win = math.exp(-(r - 3) * 2.2) if r >= 3 else 0; fl.data.energy = 150 * hit; wn.data.energy = 90 * (r >= 3) + 260 * win; dl.data.energy = 230 * (1 - .45 * hit) * (1 - .6 * max(lift_, max([1 if T - .34 < r < T else 0 for T in NO_] or [0])))   # paper close to the lamp must not burn out
        hold = V((.24, -.42, 1.30)); pp = mix(tuple(PO0), tuple(hold), lift_); pp = mix(pp, tuple(PO1), fly); PO(pp, (-math.pi / 2 * (1 - lift_), -.05 * fly + .06 * kick(t, [R.at(t, 3)], 1, 6, 8), 0)); E1 = V((-.30, -.06, -.12))
        pen = (.1 + .06 * math.sin(t * 15), -.3 + .02 * math.sin(t * 23), .87); nh = mix(mix((.04, -.34, .85), pen, wr), tuple(V(pp) + E1), K(r, (2.08, 0.), (2.2, 1.)) * (1 - K(r, (2.74, 0.), (2.86, 1.)))); nh = mix(nh, (.3, -.36, 1.36), K(r, (2.72, 0.), (2.9, 1., 'o'))); fh = mix((.2, .08, .84), (.22, -.1, 1.34), K(r, (2.72, 0.), (2.9, 1., 'o')))
        h.pose(add(SIT_, lean=mix(mix(20, 12, 1 - nod), 0, lift_) + 16 * nod - 8 * jolt + 12 * math.sin(math.pi * fly) + osc(t, .5 if r < 1 else 1.2, 1.2), nk=mix(26, 56, nod) - 40 * jolt - 34 * lift_), (-.48, -.25), 0, rz=.6, nh=nh, fh=fh); H = h.J['nh']; pn(H + V((.03, -.03, -.09)) if 1.15 < r < 2.14 else (.33, -.3, .775), (0, .5, 0) if 1.15 < r < 2.14 else (0, math.pi / 2, .4))
        q_ = K(r, (.94, 0.), (1.08, .35), (1.94, .5), (2.4, .2), (2.94, .4), (3.03, 1.)); zz = [(0, 27), (1, 23), (1.5, 20.5), (2, 18.5), (2.35, 21), (3, 8.6)]
        return dict(cam=((0, Y, 1.75), mix((.1, 0, 1.42), (.47, 0, 1.63), q_), stepz(r, zz)), caps=pop('4 AM', (.5, .06), 1.6, t, R.at(t, .05), R.at(t, 1.9)), shake=kick(t, [b_(65), b_(65.5), b_(66)], .022) + kick(t, [b_(67)], .045), air=dict(halos=[((.4, 0, .95), .25, (.55, .75, 1), .22), ((.1, -.1, .85), .3, (1, .75, .4), .14)], sat=1.15, top=.75, blur=.4), figs=dict(hero=h))
    return upd
# ---------- 64-69 the same boss, the same bin ----------
def s_hired(c, cam):
    office(c, 1.0); h = hero(c, **SMART); ti = Tie(c); bs = Actor('boss', c, **SUIT); cv = cvcard(c); A = (.52, -.66, 1.0)
    def upd(t, a):
        r = R.beat(t); back = K(r, (1.0, 0.), (1.8, 1.)); st = K(r, (1.7, 0.), (2.5, 1.)); sk = K(r, (2.4, 0.), (3.0, 1., 'b')); joy = K(r, (3.9, 0.), (4.7, 1.)); sh = .03 * math.sin((r - 3) * 2 * math.pi * 2) * (3 <= r < 4); hand = mix(A, (.58, -.2, 1.12), K(r, (1.0, 0.), (1.7, 1.))); lay = K(r, (1.7, 0.), (2.1, 1.)); GR = V((.22, -.45, 1.1 + sh))
        bs.pose(mix(add(SIT_, lean=18 - 12 * back, nk=6), P(lean=10, nk=-2, nth=8, nkn=6, fth=-10, fkn=6), st), (mix(1.16, .7, st), mix(-.1, -.5, st)), math.pi, rz=mix(.6, .868 * 1.02, st) if st < 1 else None, nh=mix(tuple(V(hand) + V((.13, 0, -.04))), tuple(GR + V((.05, 0, 0))), sk) if r > 2.1 else tuple(V(mix(tuple(V(hand) + V((.13, 0, -.04))), (.6, -.3, 1.0), lay))), fh=mix((.85, .1, .86), (.9, -.1, .95), st))
        q = mix(hand, (.42, -.12, .79), lay); cv(q, (-88 * D * lay, 0 if lay else 3 * math.sin(r * 2) * D, 0))
        h.pose(P(lean=mix(2, 7, sk) - 12 * joy, nk=mix(6, -4, sk) - 10 * joy, nth=6, nkn=5 + 6 * joy, fth=-8, fkn=6), (-.26, -.4), 0, bulk=1.05, nh=mix(mix((-.11, -.5, .84), tuple(GR - V((.05, 0, 0))), sk), (-.08, -.55, 1.62), joy), fh=mix((-.16, -.1, .82), (-.38, -.1, 1.55), joy)); ti.on(h)
        d = dict(cam=((0, Y, 1.75), (.2, 0, 1.44), K(r, (0, 33.), (5, 30.5, 'l')) * punch(t, [b_(71)], .07)), caps=(pop('DAY 400', (.5, .07), 1.6, t, R.at(t, .05), R.at(t, 2.0)) if r < 2 else []) + pop('"YOU\'RE HIRED"', (.5, .13), 1.8, t, R.at(t, 3.0)), shake=kick(t, [b_(71)], .03), air=dict(halos=[((-.95, 1.6, 1.7), .5, (1, .85, .6), .32)], shafts=[([(-1.4, 1.5, 2.3), (-.5, 1.5, 2.3), (.6, -1.2, 0), (-.7, -1.2, 0)], (1, .82, .5), .3)], top=.8, blur=.4, sat=1.2), figs=dict(hero=h, boss=bs))
        if r < 1.3: close(d, (.5, Y, 2.6), (.5, -.75, .8), K(r, (0, 9.), (1.3, 8., 'l')), caps=pop('DAY 400', (.5, .06), 1.6, t, R.at(t, .05)))   # over the same bin. he does not let go
        if 2.9 <= r < 3.8: close(d, (.22, Y, 1.5), (.22, -.45, 1.12), K(r, (2.9, 11.), (3.8, 10., 'l')) * punch(t, [b_(71)], .06), caps=pop('"YOU\'RE HIRED"', (.5, .74), 1.8, t, R.at(t, 3.0)))
        return d
    return upd
# ---------- 69-76 the first salary, and he asks her ----------
def s_salary(c, cam):
    sd, tb, st, fm, BL = his_room(c, 25, day=True, win_e=1.6); beam(c, (-1.7, 1.35, 3.0), (.35, -1.0, .1), 2300, GOLD, 62); h = hero(c, **SMART); ph, em, L = phone(c); tb((TX, .02, 0)); st((-.5, -.25, 0)); fm((.62, .14, .88), (0, 0, .1)); books(c, .3, .18, .76, 3, 2); warm_key(c, 200); cool_fill(c, 60); light('AREA', (.4, -3, 2.6), (0, 0, 1), 60, (1, .8, .55), 1.4, c); T0 = 'Did you eat?'; plantpot(c, 1.62, .6, .7, 3); world((.24, .2, .26), .5)
    card(c, (.52, 1.545, 1.86), .5, .37, pic_poster(), rot=(0, -.05, 0), curl=.05); o = card(c, (.5, 1.54, 1.46), .3, .38, pic_offer(), curl=.05); hl = light('AREA', (.5, 2.5, 1.8), (.4, -1, .6), 0, (1, .85, .58), .9, c)
    def upd(t, a):
        r = R.beat(t); n = int(K(r, (3.1, 0.), (3.9, len(T0), 'l'))); wow = K(r, (.4, 0.), (.8, 1., 'b')) * (1 - K(r, (1.9, 0.), (2.4, 1.))); kn = K(r, (5.3, 0.), (5.7, 1., 'b')); go = K(r, (6.0, 0.), (6.6, 1.)); up = K(r, (5.9, 0.), (6.4, 1.)); w = K(r, (6.4, 0.), (7.0, .7, 'l')); wp, wx, _ = gait(w, True, .9); wx -= gait(0, True, .9)[1]
        p = mix(add(SIT_, lean=8 - 8 * wow, nk=K(r, (0, 20.), (.5, 24.), (.9, -2., 'b'), (2.3, 18.), (5.2, 24.), (5.7, 0., 'b'))), P(lean=8, nk=-4, nth=20, nkn=20, fth=-16, fkn=16), up); p = mix(p, wp, K(r, (6.4, 0.), (6.9, 1.))); x = mix(-.48, -.3, up) + wx * (r > 6.3); nh = (.06, -.48, 1.12 + .012 * abs(math.sin(t * 22)) * (3.1 < r < 3.9)); ga = K(r, (6.0, 0.), (6.5, 1.)); y = mix(-.25, -.74, up)
        nh = mix(nh, (x + .3, y - .22, 1.02), ga); h.pose(p, (x, y), 0, rz=mix(.6, .86, up) + .13 * math.sin(math.pi * up), nh=nh, fh=mix(mix((-.06, .02, .84), (-.3, .0, 1.5), wow), (x - .2, y + .2, .95), ga)); H = h.J['nh']; q = grip(H); on = 1 - ga; ph(q, (0, 24 * D, 0)); em.default_value = 6 * on + .2; L.data.energy = 8 * on; L.location = H + V((0, -.2, .24))
        if r < 2.6: cp = wa(name='Bank', heart=False, status='now', col=(34, 122, 78), dy=slide(r, -.2, 2.1), msgs=[('First salary: +$1,850', 0, '18:00', 0, False)], an=[K(r, (.0, 0.), (.35, 1., 'b'))], body=134)
        else: cp = wa(name='Mom', col=MC, dy=slide(r, 2.6, 99), msgs=([(T0, 1, '18:01', 1 if r < 4.3 else 2, False)] if r >= 4.0 else []) + ([("Yes, I'm full", 0, '18:01', 0, True)] if r >= 4.6 else []), an=[K(r, (4.0, 0.), (4.3, 1., 'b')), K(r, (4.6, 0.), (4.9, 1., 'b'))], body=268, bar=(T0[:n] + ('|' if math.sin(t * 20) > -.3 else '')) if r < 4.0 else '', typing=t if 4.3 < r < 4.6 else None)
        fu = K(r, (4.6, 0.), (4.85, .8, 'o'), (5.9, 1., 'l'), (6.4, 0.)); return dict(cam=((0, Y, 1.75), mix((.04, 0, 1.5), (-.16, 0, 1.66), fu), mix(K(r, (0, 30.), (5.3, 27.5, 'l'), (7, 30.)), 20., fu) * punch(t, [b_(73)], .04)), caps=cp, air=dict(halos=[(q, .2, (.5, .75, 1), .3 * on), ((-.95, 1.6, 1.7), .55, (1, .62, .3), .4)], shafts=[([(-1.4, 1.5, 2.3), (-.5, 1.5, 2.3), (.7, -1.2, 0), (-.6, -1.2, 0)], (1, .64, .3), .3)], sat=1.22, top=.8, blur=.4), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)] if on > .9 else [])
    return upd
def pic_offer():
    from PIL import ImageDraw
    im = rich._im(420, 540, (244, 240, 230), 9, .2); d = ImageDraw.Draw(im); d.rounded_rectangle((36, 34, 120, 70), 6, fill=(60, 90, 150)); [d.rounded_rectangle((36, 106 + i * 26, 36 + (340, 300, 330)[i], 116 + i * 26), 4, fill=(150, 152, 162)) for i in range(3)]; d.rounded_rectangle((60, 230, 360, 340), 16, fill=(24, 130, 74)); d.text((210, 285), 'HIRED', font=rich.F_('MontserratXB.ttf', 78), fill=(255, 255, 255), anchor='mm'); return picture('offer', im, .7, .1)
# ---------- 76-92 home ----------
def gbag(c):   # paper bag with real groceries
    b = Batch(c); m = paint('kraft', (.68, .46, .24), age=.2, world=False); rn = random.Random(4); b.box((0, 0, .18), (.28, .19, .36), m, r=.012); [b.box((x, -.097, .18), (.004, .003, .34), gloss('kfold', (.42, .27, .13), .9), r=.001) for x in (-.07, .06)]; br, gr, rd_ = gloss('baguette', (.82, .48, .15), .5, .04, bumps=.4), gloss('leek', (.14, .42, .1), .5, .02), gloss('appl', (.75, .06, .04), .15, .04)
    for x, a in ((-.09, -.12), (-.03, .05)): d = V((math.sin(a), 0, math.cos(a))); p = V((x, .02, .3)); b.tube(p, p + d * .3, .034, br, 14, .03); b.blob(p + d * .3, (.03, .03, .035), br, 12)
    for k in range(6): a = rn.uniform(-.1, .45); d = V((math.sin(a), rn.uniform(-.1, .1), math.cos(a))); p = V((.05, .0, .32)); b.tube(p, p + d * rn.uniform(.16, .26), .013, gr, 7, .02)
    [b.blob((x, y, .375), .042, rd_, 14) for x, y in ((.09, -.05), (.02, -.06), (.1, .03))]; b.done()
def s_momend(c, cam):
    sd, k1, sc = kitchen(c, .85); m = mom(c); h = hero(c, **SMART); E = [grp(c, lambda: plate2(c, (0, 0, 0), .36)) for _ in (0, 1)]; FD = [grp(c, lambda: roast(c, (0, 0, 0), .4)) for _ in (0, 1)]; cutlery(c, PLT, .36); B2 = [group(c, lambda: gbag(c), (0, 0, .2)) for _ in range(2)]
    hl = light('AREA', (.5, 2.7, 1.8), (.4, -1, .6), 0, (1, .62, .3), .9, c); warm = light('AREA', (0, -3, 3.4), (-.2, 0, .8), 0, (1, .82, .55), 1.6, c); wl = S.world.node_tree.nodes['Background'].inputs[1]; bm = beam(c, (.62, 2.9, 2.6), (.1, -1.3, 0), 0, GOLD, 50); fc = light('AREA', (.1, -1.6, 1.9), (.65, .4, 1.4), 0, (1, .74, .46), .5, c)
    fs = new(ball(), gloss('fshadow', (.16, .07, .03), .95), c, 999); fs.scale = (.24, .15, .004); fs.visible_shadow = False   # the floor under his feet, so he stands in the hall and doesn't hover
    def upd(t, a):
        r = R.beat(t) + 1; eat = r >= 11.2; PL.data.energy = 62 if r < 2.9 else 120; br = osc(t, .45, 1); d_ = K(r, (5.2, 0.), (6.2, 1., 's')); sd(0 if eat else .95 * d_); hl.data.energy = 0 if eat else 60 * d_; sc((MS + .04 - .42 * K(r, (3.2, 0.), (4.0, 1.)) * (not eat), -.2, 0)); hug = K(r, (8.0, 0.), (8.8, 1., 's')); lit = 1. if eat else 0.; warm.data.energy = 120 * max(.3 * d_, lit); k1.data.energy = 60 + 190 * lit; wl.default_value = .2 + .22 * lit; bm.data.energy = 0 if eat else 1100 * d_; fc.data.energy = 0 if eat else 26 * d_
        for g, x in zip(E, (-.36, -.9)): g((x, -.12, .76) if not eat else AW)
        for g, x in zip(FD, (-.36, -.86)): g((x, -.12, .76) if eat else AW)
        if not eat:
            lk = K(r, (2.75, 0.), (3.1, 1., 'b')); up = K(r, (3.2, 0.), (3.9, 1.)); u = min(1, max(0, (r - 3.8) / 1.2)); wp, wx, _ = gait(u, False, .14); wx -= gait(0, False, .14)[1]; tn = K(r, (3.2, 0.), (4.0, 1.)); see = K(r, (6.0, 0.), (6.4, 1., 'b'))
            p = mix(add(SIT_, lean=10 - 6 * lk, nk=34 - 44 * lk), P(lean=2, nk=0), up); p = mix(p, wp, up * (0 < u < 1)); p = mix(p, P(lean=-5, nk=-8, nth=4, nkn=6, fth=-5, fkn=4), see); p = mix(p, P(lean=10, nk=24, nth=8, nkn=8, fth=-10, fkn=10), hug)
            x = MS + wx + .02 * hug; y_ = mix(-.2, .15, K(r, (3.6, 0.), (5.0, 1.))); z = mix(.6, .868 * .94, up); yaw = math.pi - (math.pi - .25) * tn
            nh = mix((.0, -.36, .84), (x + .05, y_ - .24, .82), up); nh = mix(nh, (x + .3, .5, 1.05), K(r, (4.4, 0.), (5.0, 1.), (5.7, 1.), (6.1, 0.))); fh = mix((.0, -.05, .84), (x - .02, y_ + .22, .84), up); nh = mix(nh, (x + .17, y_ - .1, 1.34), see); fh = mix(fh, (x + .17, y_ + .1, 1.36), see)
            hy = mix(2.05, .17, K(r, (6.7, 0.), (8.3, 1., 'l'))); hx = x + .47; nh = mix(nh, (hx + .06, hy - .24, 1.28), hug); fh = mix(fh, (hx + .1, hy + .02, 1.42), hug)
            m.pose(add(p, lean=osc(t, 2.2, 1.6) * hug), (x, y_), yaw, rz=None if up > .98 else z, nh=nh, fh=fh)
            vis = r > 5.0; hp = mix(P(lean=-2, nk=-4 + br), P(lean=8, nk=-10, nth=6, nkn=6, fth=-8, fkn=8), hug); hp = mix(hp, gait(K(r, (6.7, .156), (8.3, 3., 'l')), False)[0], K(r, (6.6, 0.), (6.75, 1.), (8.3, 1.), (8.55, 0.))); dwn = K(r, (7.6, 0.), (8.2, 1.)); yw = -math.pi / 2 - (math.pi / 2) * K(r, (8.1, 0.), (8.6, 1.))
            b0 = mix((hx - .17, hy - .3, 1.02), (1.22, -.05, .2), dwn); b1 = mix((hx + .17, hy - .3, 1.02), (1.5, .2, .2), dwn); a0, a1 = mix((hx - .2, hy - .26, .92), (x - .1, y_ - .2, 1.2), dwn), mix((hx + .2, hy - .26, .92), (x - .08, y_ + .14, 1.08), dwn)
            fs.location = (hx, hy, .012) if vis and hug < .9 else AW
            h.pose(hp, (hx if vis else 9, hy), yw if vis else math.pi, bulk=1.12, nh=a0 if vis else None, fh=a1 if vis else None); [g(b if vis else AW) for g, b in zip(B2, (b0, b1))]
        else:
            bite = .5 - .5 * math.cos(2 * math.pi * (r - 11.2) / 4); tch = K(r, (13.4, 0.), (14.2, 1.)); [g((x, y, .2)) for g, (x, y) in zip(B2, ((1.0, .55), (1.32, .7)))]
            m.pose(add(SIT_, lean=6 + 2 * br, nk=K(r, (11.2, 0.), (13.4, 4.), (14.2, 14.))), (MS, -.2), math.pi, rz=.6, nh=mix((-.02, -.4, .9 + .22 * bite), (.0, -.36, 1.28), tch), fh=(-.3, .1, .84) if 0 else (-.08, .1, .84)); h.pose(add(SIT_, lean=8 + 2 * br, nk=K(r, (11.2, 6.), (13.4, -4.))), (-1.2, -.15), 0, rz=.6, bulk=1.1, nh=mix((-.98, -.42, .88), (-.62, -.4, .98), tch), fh=(-.98, .1, .86))
        cp = pop('KNOCK KNOCK', (.5, .13), 1.5, t, R.at(t, 1.0), R.at(t, 3.4)) + pop('YES MOM, CHICKEN TODAY', (.5, .13), 1.3, t, R.at(t, 10.2), R.at(t, 11.95)) + pop('CALL YOUR MOM TODAY.', (.5, .13), 1.4, t, R.at(t, 12.0)); kk = kick(t, [R.at(t, 1), R.at(t, 1.5), R.at(t, 2)], .012)
        d = dict(cam=((0, Y, 1.7), (-.45, 0, 1.3), K(r, (13, 28.5), (17, 25.8, 'l'))) if eat else ((0, Y, 1.7), K(r, (0, (-.28, 0, 1.34)), (3, (-.25, 0, 1.36)), (5.4, (.15, 0, 1.42)), (11, (.25, 0, 1.42))), K(r, (0, 26.), (3, 27.), (5.4, 33.), (8, 32.), (11, 26.))), caps=cp, shake=kk, air=dict(halos=[((.5, 1.5, 1.2), .5, (1, .62, .28), .3 * d_ * (not eat)), ((-.4, -.05, 2.33), .2, (1, .75, .4), .4)], sat=(.85 if not eat else 1.25) + .35 * d_ * (not eat), top=.72, blur=.4), figs=dict(mom=m, hero=h) if r > 5.0 else dict(mom=m))
        if r < 2.9: close(d, (PLT[0], Y, 5.2), (PLT[0], PLT[1], .8), K(r, (1, 5.2), (2.9, 6.0, 'l')), air=dict(sat=.85, top=.8, blur=.4))   # "I'm full": her plate again. the knock shakes it
        if 8.7 <= r < 10.7: close(d, (.6, Y, 1.5), (.6, 0, 1.28), K(r, (8.7, 17.), (10.7, 14.5, 'l')))   # the hug
        if eat and r < 13: close(d, (-.5, Y, 3.4), (-.61, 0, .92), K(r, (11.2, 11.), (13, 9.6, 'l')), air=dict(sat=1.25, top=.8, blur=.5))
        return d
    return upd
R = Reel(__file__, dict(room=s_room, mom=s_mom, roomdark=s_dark, mirror=s_mirror, office=s_office, rain=s_rain, wait=s_wait, low=s_low, again=s_again, study=s_study, hired=s_hired, salary=s_salary, momend=s_momend))
if __name__ == '__main__': R.main()
