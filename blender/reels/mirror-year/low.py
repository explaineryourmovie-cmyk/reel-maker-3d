"""MIRROR YEAR, look 3 (30 Dec, Anisagi on look 2: too glowy, too little detail, light and mess must show a man going under; opens close on him lighting the cigarette).
python3 low.py OUT.png light|wide|sink [rs spp]. light + wide are ONE room: the camera pulls back between them without a cut.
Light idea: the lamp lies knocked over on the floor. It hits him from below and throws his own shadow huge on the wall. No halo, no shaft, no dust sparkle"""
from den import *
import den as DN
from handkit import Grip
from mathutils import Matrix
LAMPC = (1, .66, .34); YAW = -.62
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
def pic_bill(i):
    from PIL import ImageDraw
    im = rich._im(340, 440, (206, 196, 168), 20 + i, .9); d = ImageDraw.Draw(im); K = (40, 36, 40); d.rectangle((24, 26, 150, 48), fill=K)
    for y in range(80, 270, 22): d.line((24, y, 316 - (y * 37 + i * 50) % 120, y), fill=(120, 112, 100), width=6)
    t = Image_text(('FINAL\nNOTICE', 'UNPAID', 'OVERDUE')[i % 3]); im.paste((176, 22, 16), (20, 292), t); return picture('bill%d' % i, im, .85, .0)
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
    [card(c, (x, y, .012), .22, .29, pic_bill(i), rot=(-math.pi / 2, 0, a), curl=.12) for i, (x, y, a) in enumerate(((-.62, -1.45, .5), (-1.12, -1.35, -.4), (-.35, -1.12, -.9)))]; bottle_on_floor(c, -1.0, -1.62, .3, 'amber', 8); light('SPOT', (-.3, -.7, 1.6), (-.5, -1.3, 0), 5, LAMPC, .3, c, 100)
    [bottle_on_floor(c, *q) for q in ((-1.42, -.42, .6, 'green', 1), (-.98, -.40, 2.5, 'amber', 2), (-.72, -.92, -.5, 'amber', 3), (.44, -.30, 1.0, 'green', 4), (-1.16, -.95, 1.9, 'green', 6))]; [beer(c, p, 1.1, k, 0, seed=s) for p, k, s in (((-.30, .10, 0), 'amber', 21), ((.30, .34, 0), 'green', 22), ((-1.66, .28, 0), 'green', 23), ((.18, .12, 0), 'amber', 24))]
def crate(c, CX, CY):
    bx = wood('crate', (.085, .05, .03), 0, rough=.7, worn=1.5); b = Batch(c); Z = .36
    for i in range(3): [b.box(p, s, bx, r=.006) for p, s in (((CX, CY - .23, .06 + i * .115), (.50, .02, .095)), ((CX - .25, CY, .06 + i * .115), (.02, .44, .095)), ((CX + .25, CY, .06 + i * .115), (.02, .44, .095)))]
    [b.box((CX, CY - .17 + i * .113, Z - .015), (.52, .105, .022), bx, r=.005) for i in range(4)]; b.done(); [plate2(c, (CX + .10 + .008 * i, CY + .02 - .006 * i, Z + .024 * i), .24) for i in range(4)]; b = Batch(c); rn = random.Random(3); mo = gloss('fuzz', (.05, .07, .035), 1, bumps=.8, coat=0); fd = gloss('oldfood', (.13, .06, .02), .8, bumps=.6, coat=0); [b.blob((CX + .10 + rn.uniform(-.06, .06), CY + rn.uniform(-.05, .05), Z + .10), (rn.uniform(.012, .03),) * 2 + (.012,), rn.choice((mo, fd)), 8) for _ in range(9)]; b.done()
    ashtray(c, (CX - .14, CY - .10, Z), 14); beer(c, (CX - .19, CY + .10, Z), 1.1, 'green', 0, seed=5); grp(c, lambda: cigpack(c))((CX - .02, CY - .15, Z), (0, 0, .35)); ph, pe, L = phone(c, .10); ph((CX + .17, CY - .16, Z + .02), (0, 75 * D, .2)); return ph, pe, L
def fallenlamp(c, k=1.0, A=V((-.14, -.34, .50)), to=V((-.98, .42, .98))):
    """the lamp he knocked over: shade towards him, pole and foot away. the only light in the room"""
    d = (to - A).normalized(); e = d.to_track_quat('Z', 'Y').to_euler(); ir = rusty('lampst', (.16, .14, .11)); fl = V((.66, -.50, .10)); b = Batch(c); b.tube(A - d * .06, fl, .011, ir, 10); q = (fl - A).normalized().to_track_quat('Z', 'Y').to_euler(); b.turn(fl, [(0, .012), (.01, .06), (.025, .13), (.04, .13)], ir, 26, rot=q); b.path([fl + V((.02, 0, -.08)), V((.80, -.62, .006)), V((.95, -.40, .006)), V((1.1, -.55, .006))], .005, gloss('wirem', (.015, .015, .02), .6), 6); b.done()
    g = G('shade3', (.30, .19, .09), .9, .1, 1.0); v = g.pos(True); n = g.noise(v, 14.0, 5); g.set('Emission Color', g.mix(g.ramp(n, .50, .75), (.95, .46, .14), (.40, .15, .04))); g.set('Emission Strength', .55 * k); g.set('Base Color', (.26, .17, .09, 1)); b = Batch(c); b.turn(A - d * .10, [(0, .075), (.21, .150), (.208, .146), (.002, .071)], g.m, 30, rot=e); tr = gloss('trimr', (.07, .035, .02), .8, coat=0); [b.turn(A - d * .10, [(z - .006, q + .002), (z + .010, q + .005), (z + .012, q - .004)], tr, 30, rot=e) for z, q in ((0, .075), (.20, .149))]; E_ = Euler(e).to_matrix(); [b.tube(A - d * .10 + E_ @ V((.077 * math.cos(q), .077 * math.sin(q), 0)), A - d * .10 + E_ @ V((.152 * math.cos(q), .152 * math.sin(q), .21)), .0022, tr, 4) for q in [i * 6.283 / 14 for i in range(14)]]; b.done()
    S1 = light('SPOT', A + d * .02, V((-.86, .72, 1.12)), 66 * k, LAMPC, .012, c, 118, .35); S2 = light('POINT', A - d * .13 + V((0, -.05, .03)), None, .8 * k, (1, .5, .2), .03, c); return S1, S2
def low(c):
    wallpaper('wall'); wood('floor', (.052, .036, .026), 1, True, .75, 1.6, .3, 0); wood('trim', (.075, .06, .046), 2, rough=.7, worn=1.5); wood('door', (.075, .047, .032), 2, rough=.65, worn=1.6); gloss('gap', (.004, .003, .003), .9); world((.05, .08, .15), .30)
    room(c, (.1,) * 3, (.1,) * 3, (.1,) * 3, door=0, window=None, hall=(.5, .7, 1), hall_e=0, detail=0); dd = wood('doord', (.06, .038, .026), 2, rough=.65, worn=1.6); b = Batch(c); [b.box((.5 + x, 1.60, 1.08 + z), (.33, .012, h), dd, r=.006) for x in (-.21, .21) for z, h in ((-.55, .72), (.42, .94))]; b.done()
    m = rusty('pipew', (.13, .125, .11)); b = Batch(c); b.tube((-3, 1.5, 2.66), (3, 1.5, 2.66), .042, m, 14); [b.tube((x - .035, 1.5, 2.66), (x + .035, 1.5, 2.66), .057, m, 14) for x in (-1.3, .1)]; b.tube((-.18, 1.5, 2.66), (-.18, 1.5, 5), .028, m, 12); b.done(); [card(c, (x, 1.591, z), w, h, stain('sl%d' % i, w, h, i + 9, (30, 17, 7))) for i, (x, z, w, h) in enumerate(((.1, 2.30, .26, .7), (-1.3, 2.25, .3, .8), (-.55, 2.42, .2, .46)))]
    [peel(c, *q) for q in ((-1.06, 2.56, .30, .55, .17, 1), (-.10, 1.36, .20, .42, .11, 4), (-1.62, 1.9, .22, .6, .15, 3))]
    frame(c, (-.17, 1.6, 2.02), .22, .275, pic_dad(), .17, (.10, .06, .035)); wallclock(c, -.50, 2.18, y=1.57, r=.135, hour=11.917, col=(.10, .035, .02)); pinned(c, (-.21, 1.585, 1.58), .20, .25, pic_date(), -.05); pinned(c, (.50, 1.585, 1.62), .20, .26, pic_bill(0), .06); pinned(c, (.31, 1.585, 1.40), .17, .22, pic_bill(2), -.1)
    st = gloss('strip', (.40, .58, .75), .9, 1.6); rbox((.50, 1.60, .010), (.93, .02, .014), st, c, r=0, idx=999); light('AREA', (.5, 1.45, .06), (.5, .4, 0), .25, (.45, .66, 1), .5, c)
def s_den(c, cam, mode='wide'):
    near = mode == 'light'; low(c); oldsofa(c, -.90, .84, 1.62, (.085, .10, .078)); rubbish(c); ph, pe, L = crate(c, .02, .46); fallenlamp(c, .20 if near else 1)   # close: the lamp is flickering out, only the flame lights him
    h = Actor('hero', c, **{**HERO, 'tee': (.25, .085, .03), 'emit': .02}); fl, zi, cg = flameobj(c), lighterobj(c), grp(c, lambda: cigarette(c)); fp = light('POINT', (0, 0, 0), None, 2.6 if near else .5, (1, .50, .16), .010, c); HB = grp(c, lambda: beer(c, (0, 0, -.15), 1.25, 'green', .4, seed=40))
    light('AREA', (-2.2, -5, 3.4), (-.6, 0, .9), 11 if near else 20, (.30, .44, .85), 2.5, c)
    G2 = Grip('lf', c, h.head.data.materials[0], .0185); G2.fine(near); [setattr(o, 'hide_render', not near) for o in G2.objs]; h.hand['f'].hide_render = near
    def upd(t, a):
        f = V((math.cos(YAW), math.sin(YAW), 0)); sd = V((f.y, -f.x, 0)); up = V((0, 0, 1)); H0 = V((-.98, .66, .55)); p = P(lean=33, nk=27, nth=84, nkn=80, fth=78, fkn=68); h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1); hd = h.J['head']; g_ = (f * .86 - up * .42).normalized(); mo = hd + g_ * .150 - up * .035
        cd = (f * .95 - up * .30).normalized(); cg(mo, (0, math.asin(-cd.z), YAW)); tip = mo + cd * .15; F = tip + V((0, 0, -.035)) + f * .012; zi(F - up * .012, (0, 0, YAW)); fl(F, (0, .10 * math.sin(9 * t), 0)); fp.location = F + up * .035 + sd * .02 + f * .01
        C = F - up * .070 + f * .012; w2 = C - sd * .05 - up * .10 + f * .07; h.pose(p, (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1, nh=h.J['nk'] + V((.05, -.06, .13)), fh=w2 if near else C - up * .02); N = h.J['nh']; HB(N + V((.0, -.05, .03)), (0, 22 * D, 0))
        if near: G2.wrap(C, up, f * .75 - sd * .45, sd * .8 + f * .3, .018, h.J['fh'], 1, up)
        ph((.19, .30, .40), (0, 75 * D, .2)); cam = ((.12, -2.9, 1.10), (tip.x - .09, 0, tip.z + .035 + .0), 17.5) if near else ((-.52, Y, 1.40), (-.52, 0, 1.20), 25.0)
        return dict(cam=cam, caps=[], air=dict(halos=[(F + up * .03, .05 if near else .02, (1, .45, .14), .30)], sat=.86, top=.5, blur=1.6 if near else .3, focus=3.9 if near else 30), figs=dict(hero=h))
    return upd
def pic_fire():
    """the sky he sees through the hole: far roofs and the first fireworks"""
    from PIL import Image, ImageDraw, ImageFilter
    W_, H_ = 700, 1000; im = Image.new('RGB', (W_, H_), (7, 10, 24)); gl = Image.new('RGB', (W_, H_)); d = ImageDraw.Draw(gl); rn = random.Random(4)
    for x, y, R, col in ((300, 330, 270, (255, 176, 70)), (540, 620, 170, (255, 70, 50)), (120, 700, 140, (110, 170, 255))):
        for k in range(46):
            a = k / 46 * 6.283 + rn.uniform(-.05, .05); L = R * rn.uniform(.7, 1); p0 = None
            for q in range(14):
                u = q / 13; p1 = (x + L * u * math.cos(a), y + L * u * math.sin(a) + 60 * u * u * R / 270); w = .25 + .75 * u
                if p0 and u > .15: d.line((*p0, *p1), fill=tuple(int(v * w) for v in col), width=3 + int(2 * u))
                p0 = p1
            d.ellipse((p1[0] - 5, p1[1] - 5, p1[0] + 5, p1[1] + 5), fill=(255, 240, 210))
    from PIL import ImageChops
    im = ImageChops.add(ImageChops.add(im, gl.filter(ImageFilter.GaussianBlur(26))), gl.filter(ImageFilter.GaussianBlur(1))); d = ImageDraw.Draw(im); x = 0
    while x < W_:
        w = rn.randint(60, 130); y = rn.randint(800, 900); d.rectangle((x, y, x + w, H_), fill=(4, 5, 9)); [d.rectangle((x + 12 + 24 * i, y + 16 + 30 * j, x + 22 + 24 * i, y + 30 + 30 * j), fill=(190, 130, 60)) for i in range(w // 24 - 1) for j in range(4) if rn.random() < .3]; x += w
    return picture('firesky', im, 1, 1.7)
def s_sink(c, cam):
    """from the side and behind: he hangs over the sink, the man in the mirror stands. Wall smashed open beside the mirror: that is where the fireworks come in"""
    m = grime('tile', (.12, .155, .145)); fl = grime('ftile', (.06, .07, .068), .24, .24); world((.05, .08, .13), .22); WY, MZ, MW, MH = 1.0, 1.72, 1.0, 1.04; wx0, wx1, wz0, wz1 = .74, 1.30, 1.42, 2.36; X1 = 1.62
    for x0, x1, z0, z1 in ((-3, -MW / 2, 0, 3.4), (MW / 2, wx0, 0, 3.4), (-MW / 2, MW / 2, 0, MZ - MH / 2), (-MW / 2, MW / 2, MZ + MH / 2, 3.4), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, 3.4), (wx1, X1, 0, 3.4)): rbox(((x0 + x1) / 2, WY + .05, (z0 + z1) / 2), (x1 - x0, .10, z1 - z0), m, c, r=0, idx=1)
    rbox((X1 + .03, -1, 1.7), (.06, 4.2, 3.4), m, c, r=0, idx=3); rbox((-.6, -1.4, -.03), (5, 5, .06), fl, c, r=0, idx=2)
    # hole: broken tiles and brick round it, sky behind
    br = gloss('brk', (.13, .055, .035), .95, bumps=.8, coat=0); pl = gloss('mort', (.17, .16, .14), .95, bumps=.8, coat=0); rn = random.Random(6); b = Batch(c); cx, cz = (wx0 + wx1) / 2, (wz0 + wz1) / 2
    for k in range(34):
        a = k / 34 * 6.283; ex, ez = .30 * math.cos(a), .49 * math.sin(a); q = max(abs(ex) / .28, abs(ez) / .47); ex, ez = ex / q * 1.0, ez / q * 1.0; s_ = rn.uniform(.05, .13); b.box((cx + ex * rn.uniform(.86, 1.02), WY + rn.uniform(.0, .07), cz + ez * rn.uniform(.90, 1.02)), (s_, .07, s_ * rn.uniform(.5, .9)), rn.choice((br, br, pl)), rot=(rn.uniform(-.2, .2), rn.uniform(-.7, .7), 0), r=.01)
    [b.box((cx + rn.uniform(-.35, .35), WY - rn.uniform(.1, .4), .03), (rn.uniform(.05, .12), .07, .05), rn.choice((br, pl)), rot=(0, 0, rn.uniform(0, 3)), r=.01) for _ in range(12)]; b.done(); card(c, (1.75, 2.3, 2.15), 2.3, 3.0, pic_fire(), idx=4).visible_shadow = False; card(c, (1.21, 1.26, 1.95), .82, 1.17, pic_fire(), idx=4).visible_shadow = False
    fr = rusty('mfrm', (.16, .15, .14)); b = Batch(c); [b.box((s * MW / 2, WY - .02, MZ), (.04, .05, MH + .04), fr, r=.006) for s in (-1, 1)]; [b.box((0, WY - .02, MZ + s * MH / 2), (MW + .04, .05, .04), fr, r=.006) for s in (-1, 1)]; b.done(); card(c, (0, WY - .002, MZ), MW, MH, mirrordirt(MW, MH, 9, .62)); [setattr(vl, 'pass_alpha_threshold', .97) for sc in bpy.data.scenes for vl in sc.view_layers]
    ck = gloss('ckl', (.42, .5, .5), .3, .10); ck2 = gloss('ckd', (.01, .012, .012), .8); b = Batch(c, 999); O = V((.30, WY - .006, 2.02))   # one old punch
    for k in range(11):
        a = k / 11 * 6.283 + rn.uniform(-.2, .2); p0 = O; L = rn.uniform(.18, .75)
        for j in range(5):
            p1 = p0 + V((math.cos(a) * L / 5, 0, math.sin(a) * L / 5)); a += rn.uniform(-.28, .28)
            if abs(p1.x) > MW / 2 - .02 or abs(p1.z - MZ) > MH / 2 - .02: break
            b.tube(p0, p1, .0022, ck, 4); b.tube(p0 + V((.004, 0, -.003)), p1 + V((.004, 0, -.003)), .0024, ck2, 4); p0 = p1
    b.done()
    m2 = grime('tile2', (.085, .115, .11)); rbox((X1 + .03, 3, 1.7), (.06, 3.8, 3.4), m2, c, r=0, idx=3); rbox((.6, 4.4, 1.7), (6, .06, 3.4), m2, c, r=0, idx=5); rbox((1.0, 4.34, 1.05), (.86, .05, 2.1), wood('bdoor', (.05, .035, .026), 2, rough=.7, worn=1.4), c, idx=6)
    ce, ir = filthy('cera', (.36, .35, .28)), rusty('pipeb', (.26, .25, .23)); SZ, SY = .90, WY - .27; b = Batch(c); b.turn((0, SY, SZ - .17), [(0, .06), (.03, .13), (.10, .245), (.165, .285), (.185, .285), (.18, .255), (.10, .20), (.03, .08), (.028, .001)], ce, 40); b.box((0, WY - .06, SZ - .01), (.62, .12, .06), ce, r=.02); b.box((0, WY - .02, SZ + .07), (.62, .03, .14), ce, r=.01); b.tube((0, SY + .06, 0), (0, SY + .06, SZ - .15), .085, ce, 24, .06); b.done()
    b = Batch(c); b.path([(0, WY - .06, SZ), (0, WY - .06, SZ + .17), (0, WY - .13, SZ + .20), (0, WY - .20, SZ + .15)], .016, ir, 12); [b.tube((s * .17, WY - .06, SZ), (s * .17, WY - .06, SZ + .06), .013, ir) for s in (-1, 1)]; [b.box((s * .17, WY - .06, SZ + .065), (.08, .018, .014), ir, r=.005) for s in (-1, 1)]; b.tube((-.68, WY - .05, 0), (-.68, WY - .05, 3.4), .03, ir, 12); b.tube((-3, WY - .05, 2.66), (X1, WY - .05, 2.66), .026, ir, 12); b.tube((.12, SY, SZ - .2), (.12, SY + .02, 0), .02, ir, 12); b.done()
    [card(c, (x, WY - .004, z), w, h_, stain('bs%d' % i, w, h_, i + 30, col)) for i, (x, z, w, h_, col) in enumerate(((-.36, .92, .24, .56, (52, 26, 9)), (.36, .90, .2, .5, (52, 26, 9)), (-.68, 1.6, .34, 1.5, (40, 24, 9)), (.62, 1.0, .24, .9, (30, 24, 10))))]
    tl = gloss('tubeL', (.62, .80, .66), .3, 1.6); b = Batch(c, 999); b.tube((-.30, WY - .09, 2.42), (.30, WY - .09, 2.42), .018, tl); b.done().visible_shadow = False; b = Batch(c); b.box((0, WY - .045, 2.42), (.74, .05, .06), ir); b.done()
    b = Batch(c); bt_ = gloss('butt', (.36, .33, .27), .9, coat=0)
    for _ in range(20): x, y, a = rn.uniform(-1.2, .9), rn.uniform(-.9, .6), rn.uniform(0, 6.3); b.tube(V((x, y, .008)), V((x + .04 * math.cos(a), y + .04 * math.sin(a), .008)), .006, bt_, 6)
    b.done(); [bottle_on_floor(c, *q) for q in ((-.55, -.10, .6, 'green', 1), (.66, .30, 2.2, 'amber', 2))]
    tee = dict(tee=(.25, .085, .03)); h = Actor('hero', c, **{**HERO, **tee, 'emit': .02}); w = Actor('mirror', c, **{**HERO, **tee, 'emit': .03})
    light('SPOT', (0, WY - .10, 2.38), (0, .25, .8), 60, (.70, .92, .74), .05, c, 125, .5); light('SPOT', (1.05, 1.5, 2.0), (-.1, .1, .95), 120, (1, .46, .20), .10, c, 60, .4); light('AREA', (-2.6, -4, 3), (0, .4, 1), 34, (.30, .44, .85), 2, c)
    light('SPOT', (0, WY + .12, 2.42), (0, WY + .5, 1.45), 60, (.70, .92, .74), .03, c, 110, .5).visible_glossy = False; light('AREA', (.4, 3.8, 3.0), (.4, 3, .8), 5, (.4, .6, .8), .8, c)
    def upd(t, a):
        h.pose(P(lean=58 + osc(t, .7, 1.2), nk=44, nth=8, nkn=18, fth=-14, fkn=6), (0, .02), math.pi / 2, bulk=1.1, nh=(-.27, SY - .10, SZ + .05), fh=(.27, SY - .10, SZ + .05)); w.pose(P(lean=9, nk=22), (.02, WY + .42), -math.pi / 2, bulk=1.1, nh=(-.27, WY + .22, .95), fh=(.27, WY + .22, .95))
        return dict(cam=((-3.5, -3.5, 1.78), (.30, .8, 1.36), 28.5), caps=[], air=dict(halos=[], sat=.90, top=.5, blur=.0, focus=30), figs=dict(hero=h, mirror=w))
    return upd
if __name__ == '__main__':
    a = sys.argv; w = a[2]; sets = dict(light=lambda c, k: s_den(c, k, 'light'), wide=lambda c, k: s_den(c, k, 'wide'), sink=globals().get('s_sink')); R = Reel(__file__, dict(room=sets[w])); R.frame(.5, int(a[3]) if len(a) > 3 else 1, int(a[4]) if len(a) > 4 else 8, a[1])
