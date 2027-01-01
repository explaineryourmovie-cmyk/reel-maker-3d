"""MIRROR YEAR, look 3 (30 Dec, Anisagi on look 2: too glowy, too little detail, light and mess must show a man going under; opens close on him lighting the cigarette).
python3 low.py OUT.png light|wide|sink [rs spp]. light + wide are ONE room: the camera pulls back between them without a cut.
Light idea: the lamp lies knocked over on the floor. It hits him from below and throws his own shadow huge on the wall. No halo, no shaft, no dust sparkle"""
from den import *
import den as DN
from handkit import Grip
from mathutils import Matrix
LAMPC = (1, .66, .34); YAW = -.62; SK = {}   # SK = the parts of a set, for the moving version (draft.py)
def wallpaper(name, a=(.115, .125, .098), b=(.070, .082, .068), under=(.17, .145, .115)):
    """old striped paper: torn off in big flakes down to grey plaster, mould clouds, tide lines, grease, brown runs"""
    g = G(name, a, .92, .12); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; st = g.m_('GREATER_THAN', g.m_('SINE', g.mul(X, 62.0)), .1); th = g.m_('GREATER_THAN', g.m_('SINE', g.mul(X, 62.0)), .985)
    fl = g.mul(g.m_('GREATER_THAN', g.mul(g.m_('SINE', g.mul(X, 31.0)), g.m_('SINE', g.mul(Z, 38.0))), .80), .5); c = g.mix(st, a, b); c = g.mix(fl, c, mul(a, 1.7)); c = g.mix(g.mul(th, .6), c, (.16, .13, .07)); c = g.mix(g.mul(g.noise(v, 1.2, 5), .75), c, mul(b, .45))
    pn = g.noise(v, 1.25, 8, .68, .6); off = g.m_('GREATER_THAN', pn, .585); rim_ = g.mul(g.m_('GREATER_THAN', pn, .570), g.m_('SUBTRACT', 1.0, off)); c = g.mix(rim_, c, (.27, .245, .19)); pl = g.mix(g.noise(v, 11.0, 6, .7), mul(under, .35), mul(under, 1.25)); c = g.mix(off, c, pl)
    run = g.noise(g.vec(g.mul(X, 8.0), 0.0, g.mul(Z, .3)), 1.0, 5, .65); c = g.mix(g.mul(g.ramp(run, .50, .66), .75), c, (.040, .026, .013)); tide = g.m_('ABSOLUTE', g.add(g.noise(g.vec(X, 0.0, g.mul(Z, .6)), 1.1, 4), -.50)); c = g.mix(g.mul(g.ramp(tide, .012, .002), .7), c, (.05, .034, .018))
    mo = g.mul(g.ramp(g.noise(v, 1.5, 4, .6), .44, .58), g.ramp(g.noise(v, 19.0, 6, .74), .45, .57)); c = g.mix(g.mul(mo, .95), c, (.012, .015, .010)); lo = g.mul(g.ramp(Z, 1.1, .05), g.ramp(g.noise(v, 3.0, 5), .2, .6)); c = g.mix(g.mul(lo, .85), c, (.016, .013, .009))
    q = g.vec(g.add(X, g.mul(g.noise(v, 6.0, 3), .16)), Y_, g.add(Z, g.mul(g.noise(v, 5.0, 3), .16))); cr = g.mul(off, g.m_('LESS_THAN', g.edge(q, 4.5), .014)); c = g.mix(cr, c, (.008, .007, .006)); g.set('Base Color', c); g.bump(g.add(g.mul(g.noise(v, 45.0, 4), .25), g.add(g.mul(off, -1.0), g.mul(cr, -.8))), .9, .014); return g.m
def peel(c, x, z, w, L, out=.16, seed=1):
    """a strip of wallpaper that let go at the top and hangs down over itself, its pale back towards us"""
    rn = random.Random(seed); N, M = 7, 16; vs = []; m = gloss('pback', (.21, .185, .14), .95, bumps=.5, coat=0)
    for j in range(M + 1):
        k = j / M; a = min(1, k * 3); y = out * (math.sin(math.pi * min(1, k * 1.15)) * .75 + .25 * k); zz = .05 * math.sin(math.pi * a * .5) - L * max(0, k - .12) / .88
        for i in range(N + 1): u = i / N - .5; vs.append((x + u * w * (1 - .35 * k * rn.random() * (abs(u) > .4)), 1.592 - y * (.75 + .5 * u * math.sin(seed)), z + zz + (rn.uniform(-.05, .03) if j == M else 0) + .02 * math.sin(5 * u + seed)))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]; me = bpy.data.meshes.new('peel'); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new('peel', me); o.pass_index = nid(); c.objects.link(o); return o
def ruined(name, tee=(.21, .072, .028), k=1.0):
    """skin and shirt of somebody who stopped washing: grime, ash, sweat, holes. Call BEFORE Actor(name): the kit then finds these materials"""
    for n, col in ((name + 'B', (.56, .52, .46)), (name + 'F', (.33, .31, .29))):
        g = G(n, col, .75, .15, .0); v = g.pos(); a = g.ramp(g.noise(v, 2.3, 6, .68, .4), .47, .66); b = g.ramp(g.noise(v, 7.0, 6, .75), .56, .68); c = g.mix(g.mul(a, .62 * k), col, (.15, .115, .08)); c = g.mix(g.mul(b, .55 * k), c, (.07, .055, .045)); g.set('Base Color', c); MATS[n] = g.m
    for n, q in ((name + 'tee', 1), (name + 'slvn', .95), (name + 'slvf', .6)):
        col = mul(tee, q); g = G(n, col, .95, .1, .0); v = g.scale(g.pos(), (1, 1, .55)) if n.endswith('tee') else g.pos(); c = g.mix(g.noise(v, 9.0, 5), mul(col, .55), mul(col, 1.25)); w = g.ramp(g.noise(v, 6.5, 4, .6, .8), .54, .60); c = g.mix(g.mul(w, .7), c, mul(col, .28)); ed = g.m_('ABSOLUTE', g.add(g.noise(v, 5.0, 3), -.47)); c = g.mix(g.mul(g.ramp(ed, .02, .004), .6), c, (.16, .12, .07))
        h_ = g.noise(v, 10.5, 2, .4, .5); c = g.mix(g.m_('GREATER_THAN', h_, .665), c, (.012, .009, .008)); c = g.mix(g.m_('GREATER_THAN', h_, .690), c, (.42, .38, .33)); g.set('Base Color', c); g.bump(g.noise(v, 22.0, 4), .5, .01); MATS[n] = g.m
def hunch(h, B=.10, rag=.05):
    """a back that gave up: the shirt bends out behind instead of one straight tube, the hem hangs in rags"""
    P0 = [(-.2, .125), (-.17, .134), (.3, .122), (.72, .130), (.88, .122), (.96, .092), (1.0, .05)]; n = 26; pr = []
    for i in range(n + 1):
        z = -.2 + 1.2 * i / n; k = next(j for j in range(len(P0) - 1) if z <= P0[j + 1][0] + 1e-6); (a, p), (b, q) = P0[k], P0[k + 1]; pr.append((z, p + (q - p) * (z - a) / (b - a)))
    rn = random.Random(5); vs = []; S_ = 32
    for j, (z, q) in enumerate(pr):
        o = -B * math.sin(math.pi * max(0, min(1, (z + .1) / 1.1))) ** 1.2
        for i in range(S_): a = 2 * math.pi * i / S_; w = .004 * math.sin(3 * a + 9 * z) + .003 * math.sin(7 * a - 14 * z); vs.append(((q + w) * math.cos(a) + o, (q + w) * math.sin(a), z - (rag * abs(math.sin(4.5 * a + 1)) * rn.uniform(.3, 1.3) if j == 0 else 0)))
    fs = [(j * S_ + i, j * S_ + (i + 1) % S_, (j + 1) * S_ + (i + 1) % S_, (j + 1) * S_ + i) for j in range(n) for i in range(S_)] + [tuple(range(S_))[::-1], tuple(range(n * S_, (n + 1) * S_))]
    me = bpy.data.meshes.new('teeh'); me.from_pydata(vs, [], fs); me.materials.append(h.tee.data.materials[0]); me.shade_smooth(); h.tee.data = me; h.trunk.o.hide_render = True
def pic_bill(i):
    from PIL import ImageDraw
    im = rich._im(340, 440, (214, 206, 182), 20 + i, .8); d = ImageDraw.Draw(im); K = (30, 27, 32); d.text((170, 62), ('RENT', 'POWER BILL', 'LOAN')[i % 3], font=rich.F_('MontserratXB.ttf', (92, 48, 92)[i % 3]), fill=K, anchor='mm')
    for y in (128, 156, 184): d.line((30, y, 310 - (y * 37 + i * 50) % 110, y), fill=(120, 112, 100), width=9)
    t = Image_text(('FINAL\nNOTICE', 'UNPAID', 'OVERDUE')[i % 3]).resize((330, 190)); im.paste((190, 16, 12), (5, 226), t); return picture('bill%d' % i, im, .85, .0)
def Image_text(s):
    from PIL import Image, ImageDraw
    m = Image.new('L', (300, 130), 0); d = ImageDraw.Draw(m); d.rectangle((3, 3, 296, 126), outline=225, width=7); d.multiline_text((150, 64), s, font=rich.F_('MontserratXB.ttf', 48 if '\n' in s else 56), fill=235, anchor='mm', align='center', spacing=0); return m
def flameobj(c):
    def f():
        for k, (s, col, e) in enumerate(((1, (1, .34, .04), 5), (.62, (1, .74, .28), 11))): b = Batch(c, 999); b.turn((0, 0, 0), [(q * .085 * (s if k else 1) + .002, max(.0003, .0145 * s * math.sin(math.pi * min(1, q * .93 + .09)) ** .8 * (1 - q * .55))) for q in [j / 12 for j in range(13)]], gloss('flm%d' % k, col, .9, e, coat=0), 14, rot=(0, 0, 0)); o = b.done(); o.visible_shadow = False; o.location = (0, -.012 * k, 0)
    return grp(c, f)
def lighterobj(c):
    def f(): m = metal('zip', (.36, .33, .28), .35, .7); b = Batch(c); b.box((0, 0, -.035), (.038, .022, .062), m, r=.004); b.box((0, 0, .004), (.030, .016, .018), metal('zip2', (.5, .48, .42), .3, .3), r=.002); b.box((-.034, 0, .010), (.034, .022, .036), m, rot=(0, -.7, 0), r=.004); b.done()
    return grp(c, f)
def rubbish(c):
    """the last months, lying where they fell"""
    rn = random.Random(11); b = Batch(c); bt_, ft_ = gloss('butt', (.36, .33, .27), .9, coat=0), gloss('bfil', (.33, .16, .055), .8, coat=0)
    for _ in range(46): x, y, a = rn.uniform(-1.7, .7), rn.uniform(-.95, .1), rn.uniform(0, 6.3); d = V((math.cos(a), math.sin(a), 0)) * .03; b.tube(V((x, y, .008)), V((x, y, .008)) + d, .006, bt_, 6); b.tube(V((x, y, .008)) + d, V((x, y, .008)) + d * 1.7, .0065, ft_, 6)
    b.done(); ash = gloss('ashp', (.13, .125, .115), 1, bumps=.6, coat=0); b = Batch(c, 3); [b.blob((rn.uniform(-1.6, .5), rn.uniform(-.8, 0), .001), (rn.uniform(.02, .08), rn.uniform(.015, .05), .003), ash, 9) for _ in range(16)]; b.done()
    for i, (x, y, a) in enumerate(((-1.22, -.62, .4), (-.86, -.86, -.5), (-.40, -.74, 1.1), (-1.5, -.30, -.9), (.16, -.72, .2))): card(c, (x, y, .012 + .002 * i), .20, .26, pic_bill(i), rot=(-math.pi / 2, 0, a), curl=.25)
    cr = gloss('crmp', (.36, .33, .27), .9, bumps=.5, coat=0); [pillow(c, (x, y, .035), (.085, .08, .075), cr, None, s, .02, .8) for s, (x, y) in enumerate(((-1.35, -.8), (-.66, -.55), (.30, -.5), (-1.62, -.62)))]
    pillow(c, (.50, .62, .25), (.46, .40, .52), gloss('sack', (.012, .013, .015), .28, bumps=.2), None, 5, .035, .6); b = Batch(c); b.turn((.50, .62, .47), [(0, .10), (.05, .035), (.09, .03), (.15, .075)], gloss('sack', (.012, .013, .015), .28, bumps=.2), 14); b.done()   # rubbish bag nobody took out
    cl = oldcloth('heap', (.055, .06, .085), .5, .3); cl2 = oldcloth('heap2', (.12, .055, .045), .4, .3); pillow(c, (-1.62, -.02, .09), (.52, .42, .20), cl, None, 8, .045, .7); pillow(c, (-1.50, -.10, .19), (.36, .30, .13), cl2, None, 9, .05, .7)
    [card(c, (x, y, .075), .25, .325, pic_bill(i), rot=(-1.12, 0, a * .35), curl=.12) for i, (x, y, a) in enumerate(((-.62, -1.45, .5), (-1.12, -1.35, -.4), (-.35, -1.12, -.9)))]; bottle_on_floor(c, -1.0, -1.62, .3, 'amber', 8); light('SPOT', (-.3, -.7, 1.6), (-.5, -1.3, 0), 5, LAMPC, .3, c, 100)
    [bottle_on_floor(c, *q) for q in ((-1.42, -.42, .6, 'green', 1), (-.98, -.40, 2.5, 'amber', 2), (-.72, -.92, -.5, 'amber', 3), (.44, -.30, 1.0, 'green', 4), (-1.16, -.95, 1.9, 'green', 6))]; [beer(c, p, 1.1, k, 0, seed=s) for p, k, s in (((-.30, .10, 0), 'amber', 21), ((.30, .34, 0), 'green', 22), ((-1.66, .28, 0), 'green', 23), ((.18, .12, 0), 'amber', 24))]
def crate(c, CX, CY, lamp=False):
    bx = wood('crate', (.085, .05, .03), 0, rough=.7, worn=1.5); b = Batch(c); Z = .36
    for i in range(3): [b.box(p, s, bx, r=.006) for p, s in (((CX, CY - .23, .06 + i * .115), (.50, .02, .095)), ((CX - .25, CY, .06 + i * .115), (.02, .44, .095)), ((CX + .25, CY, .06 + i * .115), (.02, .44, .095)))]
    [b.box((CX, CY - .17 + i * .113, Z - .015), (.52, .105, .022), bx, r=.005) for i in range(4)]; b.done(); [plate2(c, (CX + .10 + .008 * i, CY + .02 - .006 * i, Z + .024 * i), .24) for i in range(4)]; b = Batch(c); rn = random.Random(3); mo = gloss('fuzz', (.05, .07, .035), 1, bumps=.8, coat=0); fd = gloss('oldfood', (.13, .06, .02), .8, bumps=.6, coat=0); [b.blob((CX + .10 + rn.uniform(-.06, .06), CY + rn.uniform(-.05, .05), Z + .10), (rn.uniform(.012, .03),) * 2 + (.012,), rn.choice((mo, fd)), 8) for _ in range(9)]; b.done()
    ashtray(c, (CX - .15, CY - .12, Z), 14); beer(c, (CX + .19, CY + .10, Z), 1.1, 'amber', 0, seed=5); grp(c, lambda: cigpack(c))((CX + .13, CY - .19, Z), (0, 0, .35)); ph, pe, L = phone(c, .10); ph((CX + .17, CY - .16, Z + .02), (0, 75 * D, .2)); return ph, pe, L
def fallenlamp(c, k=1.0, B=V((.06, -.42, .38))):
    """his cheap table lamp, shade knocked crooked, bulb showing: small, hard and the only light"""
    ce = gloss('lbase', (.10, .13, .12), .25, bumps=.1); ir = rusty('lampst', (.16, .14, .11)); b = Batch(c); b.turn(B, [(0, .062), (.012, .064), (.02, .045), (.06, .058), (.10, .052), (.14, .022), (.155, .014)], ce, 28); b.tube(B + V((0, 0, .15)), B + V((0, 0, .20)), .008, ir, 8); b.path([B + V((.05, .02, .01)), B + V((.16, .04, .006)), B + V((.24, -.02, .004)), B + V((.27, -.06, -.12)), B + V((.27, -.07, -.37))], .005, gloss('wirem', (.015, .015, .02), .6), 6); b.done()
    A = B + V((0, 0, .245)); bu = gloss('bulbk', (1, .80, .48), .3, 9 * k); b = Batch(c, 999); b.blob(A, (.024, .024, .031), bu, 14); b.done().visible_shadow = False; e = (0, -24 * D, 0); g = G('shade3', (.30, .19, .09), .9, .1, 1.0); v = g.pos(True); n = g.noise(v, 14.0, 5); g.set('Emission Color', g.mix(g.ramp(n, .50, .75), (.98, .50, .17), (.45, .18, .05))); g.set('Emission Strength', .95 * k); g.set('Base Color', (.26, .17, .09, 1)); SP = A + V((-.022, 0, .020)); b = Batch(c); b.turn(SP, [(0, .135), (.155, .082), (.153, .079), (.002, .131)], g.m, 32, rot=e); tr = gloss('trimr', (.09, .045, .022), .8, coat=0); [b.turn(SP, [(z - .005, q + .002), (z + .009, q + .004), (z + .011, q - .004)], tr, 32, rot=e) for z, q in ((0, .135), (.146, .084))]; b.done().visible_shadow = False
    S1 = light('SPOT', A + V((-.03, .03, 0)), V((-.86, .72, 1.12)), 42 * k, LAMPC, .014, c, 120, .35); S2 = light('POINT', A + V((0, -.06, -.02)), None, 3.2 * k, LAMPC, .03, c); return S1, S2
def low(c):
    wallpaper('wall'); wood('floor', (.052, .036, .026), 1, True, .75, 1.6, .3, 0); wood('trim', (.075, .06, .046), 2, rough=.7, worn=1.5); wood('door', (.075, .047, .032), 2, rough=.65, worn=1.6); gloss('gap', (.004, .003, .003), .9); world((.05, .08, .15), .30)
    SK['door'] = room(c, (.1,) * 3, (.1,) * 3, (.1,) * 3, door=0, window=None, hall=(.5, .7, 1), hall_e=0, detail=0); dd = wood('doord', (.06, .038, .026), 2, rough=.65, worn=1.6); b = Batch(c); [b.box((.5 + x, 1.60, 1.08 + z), (.33, .012, h), dd, r=.006) for x in (-.21, .21) for z, h in ((-.55, .72), (.42, .94))]; SK['panel'] = b.done()
    m = rusty('pipew', (.13, .125, .11)); b = Batch(c); b.tube((-3, 1.5, 2.66), (3, 1.5, 2.66), .042, m, 14); [b.tube((x - .035, 1.5, 2.66), (x + .035, 1.5, 2.66), .057, m, 14) for x in (-1.3, .1)]; b.tube((-.18, 1.5, 2.66), (-.18, 1.5, 5), .028, m, 12); b.done(); [card(c, (x, 1.591, z), w, h, stain('sl%d' % i, w, h, i + 9, (30, 17, 7))) for i, (x, z, w, h) in enumerate(((.1, 2.30, .26, .7), (-1.3, 2.25, .3, .8), (-.55, 2.42, .2, .46)))]
    [peel(c, *q) for q in ((-1.06, 2.56, .30, .55, .17, 1), (-.10, 1.36, .20, .42, .11, 4), (-1.62, 1.9, .22, .6, .15, 3))]
    frame(c, (-.17, 1.6, 2.02), .22, .275, pic_dad(), .17, (.10, .06, .035)); wallclock(c, -.50, 2.18, y=1.57, r=.135, hour=11.917, col=(.10, .035, .02)); pinned(c, (-.21, 1.585, 1.58), .20, .25, pic_date(), -.05); pinned(c, (.30, 1.57, 1.62), .30, .39, pic_bill(0), .06)
    card(c, (.06, -.665, .20), .25, .325, pic_bill(2), rot=(-.16, .10, 0), curl=.2)
    st = gloss('strip', (.40, .58, .75), .9, 1.6); rbox((.50, 1.60, .010), (.93, .02, .014), st, c, r=0, idx=999); light('AREA', (.5, 1.45, .06), (.5, .4, 0), .25, (.45, .66, 1), .5, c)
def s_den(c, cam, mode='wide'):
    near = mode == 'light'; low(c); oldsofa(c, -.90, .84, 1.62, (.085, .10, .078)); rubbish(c); ph, pe, L = crate(c, .02, -.38); SK['lamp'] = fallenlamp(c, .20 if near else 1)   # close: the lamp is flickering out, only the flame lights him
    ruined('hero'); h = Actor('hero', c, **{**HERO, 'emit': 0}); hunch(h, .11); fl, zi, cg = flameobj(c), lighterobj(c), grp(c, lambda: cigarette(c)); fp = light('POINT', (0, 0, 0), None, 2.6 if near else .5, (1, .50, .16), .010, c); pass
    light('AREA', (-2.2, -5, 3.4), (-.6, 0, .9), 16 if near else 62, (.36, .46, .72), 2.5, c)
    G2 = Grip('lf', c, MATS['heroB'], .0185); G1 = Grip('ln', c, MATS['heroB'], .0200); [(q.fine(near), [setattr(o, 'hide_render', not near) for o in q.objs]) for q in (G1, G2)]; h.hand['f'].hide_render = h.hand['n'].hide_render = near; bottle_on_floor(c, -.34, -.30, 1.9, 'amber', 40)
    SK.update(locals())
    def upd(t, a):
        f = V((math.cos(YAW), math.sin(YAW), 0)); sd = V((f.y, -f.x, 0)); up = V((0, 0, 1)); H0 = V((-.98, .66, .55)); p = P(lean=44, nk=42, nth=84, nkn=80, fth=78, fkn=68); h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1); hd = h.J['head']; g_ = (f * .70 - up * .68).normalized(); mo = hd + g_ * .150 - up * .035
        cd = (f * .95 - up * .30).normalized(); cg(mo, (0, math.asin(-cd.z), YAW)); tip = mo + cd * .15; F = tip + V((0, 0, -.035)) + f * .012; zi(F - up * .012, (0, 0, YAW)); fl(F, (0, .10 * math.sin(9 * t), 0)); fp.location = F + up * .035 + sd * .02 + f * .01
        C = F - up * .070 + f * .012; w2 = C - sd * .05 - up * .10 + f * .07; h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1, nh=h.J['nk'] + V((.13, -.02, -.10)), fh=w2 if near else C - up * .02)
        G1.lay(h.J['nh'] + V((.02, 0, -.04)), (.35, .1, -1), (.9, -.45, .3), h.J['nh'], .10, .5)
        if near: G2.wrap(C, up, f * .75 - sd * .45, sd * .8 + f * .3, .018, h.J['fh'], 1, up)
        ph((.20, -.36, .385), (0, 75 * D, .2)); cam = ((.12, -2.9, 1.10), (tip.x - .09, 0, tip.z + .035 + .0), 17.5) if near else ((-.52, Y, 1.40), (-.52, 0, 1.20), 25.0)
        return dict(cam=cam, caps=[], air=dict(halos=[(F + up * .03, .05 if near else .02, (1, .45, .14), .30)], sat=.86, top=.7, gain=1.1, blur=1.6 if near else .3, focus=3.9 if near else 30), figs=dict(hero=h))
    return upd
def pic_fire(w=900, h=900, seed=4, B=((430, 400, 330, (1, .62, .22), 230), (720, 250, 190, (1, .20, .12), 130), (170, 620, 170, (.35, .55, 1), 120))):
    """real shells: a ball of sparks in 3D (thick in the middle, thin at the rim), trails that burn out and droop, a white core, lit smoke, bloom"""
    from PIL import Image, ImageFilter
    import numpy as np
    q = np.random.default_rng(seed); a = np.zeros((h, w, 3), np.float32)
    def dots(x, y, v, col):
        i = np.clip(x.astype(int), 0, w - 1); j = np.clip(y.astype(int), 0, h - 1); ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); np.add.at(a, (j[ok], i[ok]), (v[ok, None] * np.array(col, np.float32)))
    smoke = np.zeros((h, w, 3), np.float32); yy, xx = np.mgrid[0:h, 0:w]
    for x0, y0, R, col, n in B:
        d = q.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; sp = R * q.uniform(.80, 1.05, n); col = np.array(col)
        for u in np.linspace(.10, 1, 260):
            e = 1 - (1 - u) ** 2.2; x = x0 + d[:, 0] * sp * e; y = y0 + d[:, 1] * sp * e + R * .20 * u * u; br = (.10 + .9 * u ** 2.2) * (q.random(n) < .75) * q.uniform(.4, 1.3, n); dots(x + q.normal(0, .5, n), y + q.normal(0, .5, n), br * .55, col * (1 - .35 * u) + .35 * u)
        dots(x, y, np.full(n, 9.) * q.uniform(.3, 1.2, n), (1, .92, .78)); r2 = ((xx - x0) ** 2 + (yy - y0) ** 2) / R ** 2; smoke += (np.exp(-r2 * 1.6) * .16)[..., None] * col + (np.exp(-r2 * 22) * .5)[..., None] * (col * .5 + .5)
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; im = lambda z, s: np.stack([np.fft.irfft2(np.fft.rfft2(z[..., k]) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), s=(h, w)) for k in range(3)], -1).clip(0); n_ = np.asarray(Image.fromarray((q.random((9, 9)) * 255).astype('uint8')).resize((w, h), 3), np.float32)[..., None] / 255
    o = im(a, .8) * 1.5 + im(a, 4) * 2.2 + im(a, 18) * 3.0 + smoke * (.4 + 1.1 * n_) + np.array((.012, .018, .045)); o = 1 - np.exp(-o * .80); return picture('firesky%d' % seed, Image.fromarray((o ** (1 / 1.75) * 255).clip(0, 255).astype('uint8')), 1, 1.5)
def s_sink(c, cam):
    """from the side and behind: he hangs over the sink, the man in the mirror stands. Wall smashed open beside the mirror: that is where the fireworks come in"""
    m = grime('tile', (.15, .19, .175)); fl = grime('ftile', (.07, .08, .078), .24, .24); world((.05, .08, .13), .30); WY, MZ, MW, MH = 1.0, 1.86, 1.30, 1.30; X1 = 1.62; rn = random.Random(6); C0 = V((-2.75, -4.1, 1.60)); HD = V((.02, WY + .32, 1.90))
    for x0, x1, z0, z1 in ((-3, -MW / 2, 0, 3.6), (MW / 2, X1, 0, 3.6), (-MW / 2, MW / 2, 0, MZ - MH / 2), (-MW / 2, MW / 2, MZ + MH / 2, 3.6)): rbox(((x0 + x1) / 2, WY + .05, (z0 + z1) / 2), (x1 - x0, .10, z1 - z0), m, c, r=0, idx=1)
    rbox((X1 + .03, -1, 1.7), (.06, 4.2, 3.8), m, c, r=0, idx=3); rbox((-.6, -1.4, -.03), (5, 5, .06), fl, c, r=0, idx=2)
    # what the glass shows behind the other one: the smashed window of the wall behind him, New Year outside
    YB = 3.0; k = (YB - C0.y) / (HD.y - C0.y); W0 = C0 + (HD - C0) * k; W0.z += .04; ww, wh = 1.42, 1.42; card(c, (W0.x, YB - .02, W0.z), ww, wh, pic_fire(), idx=4).visible_shadow = False; fw = wood('winfr', (.075, .055, .04), 1, rough=.8, worn=1.7); b = Batch(c); [b.box((W0.x + s * ww / 2, YB - .06, W0.z), (.08, .08, wh + .08), fw) for s in (-1, 1)]; [b.box((W0.x, YB - .06, W0.z + s * wh / 2), (ww + .08, .08, .08), fw) for s in (-1, 1)]; b.box((W0.x + .02, YB - .06, W0.z + .52), (.045, .05, .36), fw, rot=(0, .10, 0)); b.box((W0.x - .56, YB - .06, W0.z + .05), (.28, .05, .045), fw, rot=(0, -.08, 0)); b.box((W0.x + .54, YB - .06, W0.z + .10), (.30, .05, .045), fw, rot=(0, .12, 0)); b.done()
    gs = gloss('shard', (.10, .15, .17), .1, .12); vs, fs = [], []
    for k in range(26):
        a = k / 26 * 6.283; u, v_ = math.cos(a), math.sin(a); q = max(abs(u), abs(v_)); u, v_ = u / q * ww / 2, v_ / q * wh / 2; L = rn.uniform(.10, .34); T_ = V((-v_, 0, u)).normalized() * rn.uniform(.06, .13); p = V((W0.x + u, YB - .05, W0.z + v_)); i = len(vs); vs += [p + T_, p - T_, p + V((-u, 0, -v_)).normalized() * L + T_ * rn.uniform(-.9, .9)]; fs.append((i, i + 1, i + 2))
    me = bpy.data.meshes.new('shards'); me.from_pydata(vs, [], fs); me.materials.append(gs); o = bpy.data.objects.new('shards', me); o.pass_index = nid(); c.objects.link(o)
    fr = rusty('mfrm', (.16, .15, .14)); b = Batch(c); [b.box((s * MW / 2, WY - .02, MZ), (.04, .05, MH + .04), fr, r=.006) for s in (-1, 1)]; [b.box((0, WY - .02, MZ + s * MH / 2), (MW + .04, .05, .04), fr, r=.006) for s in (-1, 1)]; b.done(); SK['dirt'] = card(c, (0, WY - .002, MZ), MW, MH, mirrordirt(MW, MH, 9, .30)); [setattr(vl, 'pass_alpha_threshold', .97) for sc in bpy.data.scenes for vl in sc.view_layers]
    ck = gloss('ckl', (.42, .5, .5), .3, .10); ck2 = gloss('ckd', (.01, .012, .012), .8); b = Batch(c, 999); O = V((.47, WY - .006, 2.34))   # one old punch
    for k in range(11):
        a = k / 11 * 6.283 + rn.uniform(-.2, .2); p0 = O; L = rn.uniform(.18, .75)
        for j in range(5):
            p1 = p0 + V((math.cos(a) * L / 5, 0, math.sin(a) * L / 5)); a += rn.uniform(-.28, .28)
            if abs(p1.x) > MW / 2 - .02 or abs(p1.z - MZ) > MH / 2 - .02: break
            b.tube(p0, p1, .0022, ck, 4); b.tube(p0 + V((.004, 0, -.003)), p1 + V((.004, 0, -.003)), .0024, ck2, 4); p0 = p1
    b.done()
    m2 = grime('tile2', (.085, .115, .11)); rbox((X1 + .03, 3, 1.7), (.06, 3.8, 3.4), m2, c, r=0, idx=3); rbox((.6, YB + .04, 1.7), (6, .06, 3.8), m2, c, r=0, idx=5)
    ce, ir = filthy('cera', (.36, .35, .28)), rusty('pipeb', (.26, .25, .23)); SZ, SY = .90, WY - .27; b = Batch(c); b.turn((0, SY, SZ - .17), [(0, .06), (.03, .13), (.10, .245), (.165, .285), (.185, .285), (.18, .255), (.10, .20), (.03, .08), (.028, .001)], ce, 40); b.box((0, WY - .06, SZ - .01), (.62, .12, .06), ce, r=.02); b.box((0, WY - .02, SZ + .07), (.62, .03, .14), ce, r=.01); b.tube((0, SY + .06, 0), (0, SY + .06, SZ - .15), .085, ce, 24, .06); b.done()
    b = Batch(c); b.path([(0, WY - .06, SZ), (0, WY - .06, SZ + .17), (0, WY - .13, SZ + .20), (0, WY - .20, SZ + .15)], .016, ir, 12); [b.tube((s * .17, WY - .06, SZ), (s * .17, WY - .06, SZ + .06), .013, ir) for s in (-1, 1)]; [b.box((s * .17, WY - .06, SZ + .065), (.08, .018, .014), ir, r=.005) for s in (-1, 1)]; b.tube((-.80, WY - .05, 0), (-.80, WY - .05, 3.4), .03, ir, 12); b.tube((-3, WY - .05, 2.86), (X1, WY - .05, 2.86), .026, ir, 12); b.tube((.12, SY, SZ - .2), (.12, SY + .02, 0), .02, ir, 12); b.done()
    [card(c, (x, WY - .004, z), w, h_, stain('bs%d' % i, w, h_, i + 30, col)) for i, (x, z, w, h_, col) in enumerate(((-.36, .92, .24, .56, (52, 26, 9)), (.36, .90, .2, .5, (52, 26, 9)), (-.68, 1.6, .34, 1.5, (40, 24, 9)), (.62, 1.0, .24, .9, (30, 24, 10))))]
    tl = gloss('tubeL', (.62, .80, .66), .3, 1.6); b = Batch(c, 999); b.tube((-.30, WY - .09, 2.66), (.30, WY - .09, 2.66), .018, tl); b.done().visible_shadow = False; b = Batch(c); b.box((0, WY - .045, 2.66), (.74, .05, .06), ir); b.done()
    b = Batch(c); bt_ = gloss('butt', (.36, .33, .27), .9, coat=0)
    for _ in range(20): x, y, a = rn.uniform(-1.2, .9), rn.uniform(-.9, .6), rn.uniform(0, 6.3); b.tube(V((x, y, .008)), V((x + .04 * math.cos(a), y + .04 * math.sin(a), .008)), .006, bt_, 6)
    b.done(); [bottle_on_floor(c, *q) for q in ((-.55, -.10, .6, 'green', 1), (.66, .30, 2.2, 'amber', 2))]
    ruined('hero'); ruined('mirror', k=.55); h = Actor('hero', c, **{**HERO, 'emit': 0}); w = Actor('mirror', c, sc=1.42, **{**HERO, 'emit': 0}); hunch(h, .13); hunch(w, .05)
    light('SPOT', (0, WY - .10, 2.62), (0, .25, .8), 62, (.70, .92, .74), .05, c, 125, .5); light('SPOT', (.7, -3.2, 2.5), (.05, .3, 1.0), 150, (1, .50, .22), .08, c, 40, .4); light('AREA', (-2.6, -4, 3), (0, .4, 1), 40, (.34, .46, .78), 2, c)
    light('SPOT', (.10, WY + .06, 1.18), HD + V((0, .05, -.05)), 17, (.72, .95, .80), .03, c, 120, .6).visible_glossy = False; light('SPOT', (W0.x, YB - .15, W0.z + .3), HD, 90, (1, .55, .25), .15, c, 70, .5)
    SK.update(locals())
    def upd(t, a):
        sk = .006 * math.sin(41 * t); h.pose(P(lean=63 + osc(t, .7, 1.5), nk=58, nth=22, nkn=44, fth=-4, fkn=26), (0, .06), math.pi / 2, bulk=1.12, nh=(-.265, SY - .06 + sk, SZ + .05), fh=(.265, SY - .06 - sk, SZ + .05))
        p = P(lean=27, nk=30); w.pose(p, (0, 2), -math.pi / 2, rz=1.0, bulk=1.25, breath=0); q = HD - w.J['head']; w.pose(p, (q.x, 2 + q.y), -math.pi / 2, rz=1.0 + q.z, bulk=1.25, breath=0, nh=(-.44, WY + .26, 1.10), fh=(.48, WY + .26, 1.10))
        return dict(cam=(C0, (.12, .8, 1.50), 29.5), caps=[], air=dict(halos=[], sat=.95, top=.65, blur=.0, focus=30, gain=1.08), figs=dict(hero=h, mirror=w))
    return upd
if __name__ == '__main__':
    a = sys.argv; w = a[2]; sets = dict(light=lambda c, k: s_den(c, k, 'light'), wide=lambda c, k: s_den(c, k, 'wide'), sink=globals().get('s_sink')); R = Reel(__file__, dict(room=sets[w])); R.frame(.5, int(a[3]) if len(a) > 3 else 1, int(a[4]) if len(a) > 4 else 8, a[1])
