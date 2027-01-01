"""MIRROR YEAR, look 2 (30 Dec, Anisagi: dark, ONLY lamp light but everything readable, he smokes on a moldy dusty sofa; the wash basin is in its own bathroom).
python3 den.py OUT.png sofa|bath [rs spp]. Materials and small props come from room.py (look 1)"""
import room as R1
from room import *
from rich import *
MOLD = (.028, .036, .018)
def moldwall(name, col, under=(.22, .19, .15)):
    """damp plaster: tide lines, black mould creeping in from corners and floor, flakes gone. Hardly any orange"""
    g = G(name, col, .9, .15); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 1.0, 5), mul(col, .55), mul(col, 1.4)); pn = g.noise(v, 1.4, 7, .66, .5); off = g.m_('GREATER_THAN', pn, .61); rim_ = g.mul(g.m_('GREATER_THAN', pn, .598), g.m_('SUBTRACT', 1.0, off)); c = g.mix(g.mul(rim_, .6), c, mul(col, 1.8)); c = g.mix(off, c, g.mix(g.noise(v, 13.0, 5), mul(under, .45), mul(under, 1.2)))
    run = g.noise(g.vec(g.mul(X, 7.0), 0.0, g.mul(Z, .3)), 1.0, 4, .6); c = g.mix(g.mul(g.ramp(run, .5, .7), .6), c, (.045, .034, .02)); tide = g.m_('ABSOLUTE', g.add(g.noise(g.vec(X, 0.0, g.mul(Z, .6)), 1.1, 4), -.52)); c = g.mix(g.mul(g.ramp(tide, .014, .002), .55), c, (.06, .045, .025))
    big = g.noise(v, 1.3, 4, .6); sp = g.noise(v, 17.0, 5, .7); mo = g.mul(g.ramp(big, .47, .62), g.ramp(sp, .46, .60)); c = g.mix(g.mul(mo, .92), c, MOLD); dirt = g.mul(g.ramp(Z, 1.0, .05), g.ramp(g.noise(v, 3.0, 4), .25, .65)); c = g.mix(g.mul(dirt, .8), c, (.02, .017, .012))
    q = g.vec(g.add(X, g.mul(g.noise(v, 6.0, 3), .16)), Y_, g.add(Z, g.mul(g.noise(v, 5.0, 3), .16))); cr = g.m_('LESS_THAN', g.edge(q, 1.5), .006); c = g.mix(g.mul(cr, .8), c, (.01, .009, .007)); g.set('Base Color', c); g.set('Roughness', .9); g.bump(g.add(g.mul(g.noise(v, 38.0, 4), .2), g.add(g.mul(off, -.9), g.mul(cr, -.9))), .7, .012); return g.m
def oldcloth(name, col, mold=.5, dust=.6):
    """sofa cover: worn thin on the edges, damp stains, clouds of mould, grey dust on everything that faces up"""
    g = G(name, col, .97, .08); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 3.0, 4), mul(col, .6), mul(col, 1.35)); st = g.m_('ABSOLUTE', g.add(g.noise(v, 2.6, 3), -.5)); c = g.mix(g.mul(g.ramp(st, .02, .003), .6), c, (.05, .035, .018)); c = g.mix(g.mul(g.ramp(g.noise(v, 2.1, 3), .55, .68), .55), c, (.06, .045, .025))
    m = g.mul(g.ramp(g.noise(v, 2.8, 4, .6), .60 - .22 * mold, .70 - .16 * mold), g.ramp(g.noise(v, 24.0, 5, .72), .44, .58)); c = g.mix(m, c, g.mix(g.noise(v, 60.0, 2), (.02, .028, .012), (.16, .19, .12)))
    n = g.n('NewGeometry').outputs['Normal']; up = g.ramp(g.sep(n)[2], .45, .95); c = g.mix(g.mul(g.mul(up, g.ramp(g.noise(v, 9.0, 4), .25, .6)), dust), c, (.36, .33, .28)); wv = g.mul(g.m_('SINE', g.mul(X, 420.0)), g.m_('SINE', g.mul(g.add(Z, Y_), 420.0))); g.set('Base Color', c); g.set('Sheen Weight', .25); g.bump(g.add(g.mul(wv, .3), g.noise(v, 11.0, 4)), .4, .008); return g.m
def oldsofa(c, x, y, w=1.6, col=(.12, .15, .115)):
    """front view, sagging seat, one cushion torn open with foam coming out. seat top about z .46, seat front y - .42"""
    m, m2, fo = oldcloth('sofaa', col), oldcloth('sofab', mul(col, 1.2), .75), gloss('foam_', (.5, .4, .2), .95, bumps=.5, coat=0); i = nid(); b = Batch(c); wd = wood('sfoot', (.09, .05, .03), 2); [b.box((x + s * (w / 2 - .12), y - .32, .05), (.07, .07, .1), wd) for s in (-1, 1)]; b.done()
    pillow(c, (x, y - .02, .22), (w - .16, .86, .26), m, i, 3, .012, .22); pillow(c, (x, y + .30, .66), (w - .1, .30, .74), m, i, 4, .02, .28)
    for k, s in enumerate((-1, 1)): j = nid(); pillow(c, (x + s * (w - .34) / 4, y - .07, .40 - .012 * k), ((w - .34) / 2, .74, .17), m2, j, 7 + k, .026, .34); j = nid(); o = pillow(c, (x + s * (w - .34) / 4, y + .15, .74), ((w - .34) / 2, .2, .52), m2, j, 11 + k, .03, .42); o.rotation_euler = (-.16, .03 * s, 0); a = nid(); pillow(c, (x + s * (w / 2 - .06), y - .04, .42), (.2, .84, .52), m, a, 15 + k, .016, .4)
    b = Batch(c); rn = random.Random(4); [b.blob((x + w / 2 - .08 + rn.uniform(-.045, .05), y - .455 + rn.uniform(-.01, .01), .46 + rn.uniform(-.05, .06)), (.026, .018, .022), fo, 7) for _ in range(11)]; b.done(); dk = gloss('burn', (.012, .009, .007), .95, coat=0); b = Batch(c); [b.blob((x + q, y - .40, .47 + e), (.012, .01, .01), dk, 8) for q, e in ((.2, .005), (.26, .0), (.42, .004))]; b.done()
def floorlamp(c, x, y, h=1.5, e=16):
    """bent standing lamp with a stained cloth shade: the ONLY light of the room. returns (point light, down pool, shade strength)"""
    ir = rusty('lampst', (.16, .14, .11)); b = Batch(c); b.turn((x, y, 0), [(0, .15), (.02, .15), (.035, .05), (.05, .012)], ir, 26); b.tube((x, y, .03), (x + .015, y, h - .12), .012, ir, 10); b.done(); g = G('shade', (.55, .36, .16), .9, .1, 1.0); v = g.pos(True); Z = g.sep(v)[2]; n = g.noise(v, 7.0, 4); col = g.mix(g.ramp(n, .52, .68), (1, .56, .22), (.42, .17, .05)); g.set('Emission Color', col); g.set('Emission Strength', g.mul(g.ramp(Z, h + .16, h - .1), 1.5)); g.set('Base Color', (.4, .26, .13, 1)); b = Batch(c); b.turn((x + .015, y, h - .12), [(0, .20), (.27, .115), (.268, .112), (.002, .196)], g.m, 36); o = b.done(); o.visible_shadow = False; o.rotation_euler = (0, 0, 0)
    P_ = light('POINT', (x + .015, y - .03, h), None, e, (1, .60, .28), .07, c); S_ = light('SPOT', (x + .015, y - .03, h + .02), (x - .1, y - .18, 0), e * 5, (1, .62, .3), .05, c, 128, .5); U_ = light('SPOT', (x + .015, y, h), (x - .02, y + .1, 4), e * 1.6, (1, .58, .26), .05, c, 88, .5); return P_, S_, U_
def pic_dad():
    """him as a kid on dad's shoulders, arms up, a medal: he was winning once"""
    from PIL import ImageDraw
    im = rich._im(420, 520, (232, 196, 128), 5, .45); d = ImageDraw.Draw(im); K_ = (24, 20, 24); d.rectangle((0, 380, 420, 520), fill=(112, 128, 76)); W_ = (244, 240, 230)
    d.line((170, 330, 160, 480), fill=W_, width=30); d.line((250, 330, 262, 480), fill=W_, width=30); d.rounded_rectangle((150, 236, 270, 372), 26, fill=(52, 82, 124), outline=K_, width=6); d.rounded_rectangle((168, 96, 252, 176), 18, fill=(226, 104, 26), outline=K_, width=6); d.line((180, 110, 112, 34), fill=W_, width=20); d.line((240, 110, 312, 34), fill=W_, width=20); rich._head(d, 210, 204, 44, col=W_); rich._head(d, 210, 68, 34, col=W_); d.line((184, 170, 176, 250), fill=W_, width=20); d.line((236, 170, 246, 250), fill=W_, width=20); d.ellipse((196, 128, 226, 158), fill=(250, 206, 60), outline=K_, width=4)
    for a in ((300, 0, 210, 190), (210, 190, 420, 260), (210, 190, 250, 520), (210, 190, 0, 330)): d.line(a, fill=(250, 250, 250), width=4)
    d.rectangle((0, 0, 419, 519), outline=(240, 234, 216), width=20); return picture('dadpic', im, .3, .0, .5)
def motes(c, n, x0, x1, y0, y1, z0, z1, seed=2):
    m = gloss('mote', (1, .85, .6), .9, 1.1); b = Batch(c, 999); rn = random.Random(seed); [b.blob((rn.uniform(x0, x1), rn.uniform(y0, y1), rn.uniform(z0, z1)), (rn.uniform(.0018, .0042),) * 3, m, 5) for _ in range(n)]; o = b.done(); o.visible_shadow = False; return o
def den(c):
    moldwall('wall', (.13, .145, .115)); wood('floor', (.075, .048, .032), 1, True, .55, 1.4, .3, 0); wood('trim', (.11, .09, .07), 2, rough=.6, worn=1.2); wood('door', (.10, .06, .04), 2, rough=.55, worn=1.4); gloss('gap', (.01, .007, .005), .9); world((.05, .07, .13), .22)
    old = set(c.objects); sd = room(c, (.1,) * 3, (.1,) * 3, (.1,) * 3, door=0, window=None, hall=(.5, .7, 1), hall_e=.0, detail=0); dr = next(o for o in c.objects if o not in old and o.data.materials and o.data.materials[0] == MATS['door'])
    dd = wood('doord', (.08, .048, .032), 2, rough=.55, worn=1.4); b = Batch(c, dr.pass_index); [(b.box((x, -.028, z), (.33, .012, h), dd, r=.006), b.box((x, -.036, z), (.26, .012, h - .08), MATS['door'], r=.006)) for x in (-.21, .21) for z, h in ((-.55, .72), (.42, .94))]; o = b.done(); o.parent = dr
    m = rusty('pipew', (.15, .145, .125)); b = Batch(c); b.tube((-3, 1.5, 2.72), (3, 1.5, 2.72), .042, m, 14); [b.tube((x - .035, 1.5, 2.72), (x + .035, 1.5, 2.72), .057, m, 14) for x in (-1.2, .2)]; b.tube((-.02 - .22, 1.5, 2.72), (-.24, 1.5, 5), .028, m, 12); b.done(); card(c, (.2, 1.592, 2.42), .22, .5, stain('sts', .22, .5, 9, (40, 24, 10)))
    # window: curtains shut, a finger of night between them
    b = Batch(c); sl = gloss('slit', (.2, .3, .62), .9, .5); b.box((-1.36, 1.585, 1.8), (.10, .01, 1.5), sl, r=0); rd = rusty('rod', (.2, .17, .12)); b.tube((-1.95, 1.45, 2.56), (-.78, 1.45, 2.56), .014, rd); b.done(); cu = oldcloth('curt', (.085, .06, .065), .4, .15); sheet(c, -1.95, -1.375, .95, 2.55, 1.47, cu, 5, .035, .06, 2); sheet(c, -.80, -1.335, .95, 2.55, 1.45, cu, 5, .035, .10, 3)
    frame(c, (-.44, 1.6, 1.62), .27, .335, pic_dad(), .13, (.13, .08, .045)); return sd, dr
def s_sofa(c, cam):
    sd, dr = den(c); SX, SY = -.96, .82; oldsofa(c, SX, SY, 1.62); LP = floorlamp(c, .02, .92, 1.5, 15); h = Actor('hero', c, **{**HERO, 'tee': (.42, .125, .03), 'emit': .05}); bx = wood('crate', (.12, .07, .04), 0, rough=.6, worn=1.3); b = Batch(c); CX, CY, CZ_ = -.06, .02, .36
    for i in range(3): b.box((CX, CY - .27, .06 + i * .115), (.62, .02, .095), bx, r=.006); b.box((CX - .31, CY, .06 + i * .115), (.02, .52, .095), bx, r=.006); b.box((CX + .31, CY, .06 + i * .115), (.02, .52, .095), bx, r=.006)
    [b.box((CX, CY - .2 + i * .133, CZ_ - .015), (.64, .125, .022), bx, r=.005) for i in range(4)]; b.done(); AT = V((CX - .14, CY - .13, CZ_)); ashtray(c, AT, 10); [beer(c, (CX + x, CY + y, CZ_), 1.1, k, l, seed=i) for i, (x, y, k, l) in enumerate(((.03, .1, 'green', 0), (.13, .15, 'amber', .2), (.24, .05, 'amber', 0)))]; grp(c, lambda: cigpack(c))((CX + .03, CY - .16, CZ_), (0, 0, .35)); ph, pe, L = phone(c, .15); ph((CX + .2, CY - .15, CZ_ + .035), (0, 62 * D, 0))
    [bottle_on_floor(c, *q) for q in ((-1.42, -.35, .6, 'green', 1), (-1.0, -.62, 2.5, 'amber', 2), (.50, -.15, -.5, 'amber', 3), (.72, .35, 1.0, 'green', 4))]; [beer(c, p, 1.1, k, 0, seed=s) for p, k, s in (((-1.62, .05, 0), 'amber', 21), ((.42, .75, 0), 'green', 22))]
    b = Batch(c); rn = random.Random(8); bt_, ft_ = gloss('butt', (.45, .42, .36), .9, coat=0), gloss('bfil', (.4, .21, .07), .8, coat=0)
    for _ in range(26): x, y, a = rn.uniform(-1.3, .5), rn.uniform(-.75, -.28), rn.uniform(0, 6.3); d = V((math.cos(a), math.sin(a), 0)) * .03; b.tube(V((x, y, .008)), V((x, y, .008)) + d, .006, bt_, 6); b.tube(V((x, y, .008)) + d, V((x, y, .008)) + d * 1.7, .0065, ft_, 6)
    b.done(); motes(c, 90, -.9, .5, -.2, .7, .5, 1.9)
    HB = grp(c, lambda: beer(c, (0, 0, -.13), 1.25, 'green', .5, seed=40)); cg = grp(c, lambda: cigarette(c)); eb = light('POINT', (0, 0, 0), None, 1.2, (1, .28, .05), .03, c)
    light('AREA', (-2.2, -5, 3.2), (-.4, 0, .9), 17, (.34, .46, .85), 2.5, c); ky = light('SPOT', (.18, -.5, 1.62), (-.95, .5, .85), 66, (1, .62, .32), .14, c, 62); st = gloss('strip', (.45, .68, 1), .9, 3.0); rbox((.50, 1.60, .010), (.93, .02, .016), st, c, r=0, idx=999); dl = light('AREA', (.5, 1.45, .06), (.5, .4, 0), .5, (.45, .66, 1), .5, c)
    def upd(t, a):
        yaw = -.62; f = V((math.cos(yaw), math.sin(yaw), 0)); H0 = V((-1.02, .66, .56)); h.pose(P(lean=17 + osc(t, .3, .6), nk=30, nth=84, nkn=82, fth=76, fkn=66), (H0.x, H0.y), yaw, rz=H0.z, bulk=1.12, nh=(-.60, .06, .66), fh=(-.60, .30, 1.06)); N, F = h.J['nh'], h.J['fh']; HB(N + V((.0, -.03, .02)), (0, 12 * D, 0)); cg(F + V((-.005, -.08, .035)), (0, -58 * D, 0)); tip = F + V((.076, -.08, .164)); eb.location = tip + V((0, -.05, 0)); MATS['tip'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9
        smoke = [(tip + V((.045 * math.sin(2.2 * t + 7 * k) + .07 * k, 0, .03 + .95 * k)), .018 + .10 * k, (.95, .74, .52), .17 * math.sin(math.pi * min(1, k * 1.05 + .08))) for k in [((t * .4 + j / 12) % 1) for j in range(12)]]
        return dict(cam=((-.44, Y, 1.55), (-.44, 0, 1.19), 25.2), caps=[], air=dict(halos=smoke + [(tip, .03, (1, .35, .1), .8), ((.03, .9, 1.5), .30, (1, .56, .22), .42)], shafts=[([(-.14, .9, 1.38), (.2, .9, 1.38), (.75, .7, 0), (-.95, .5, 0)], (1, .58, .26), .20)], sat=.95, top=.45, blur=.5), figs=dict(hero=h))
    return upd
def grime(name, col, w=.17, h=.17):
    """bathroom tiles: uneven glaze, black mould in the joints, yellow water runs, a few cracked, filth near the floor"""
    g = G(name, col, .2, .5); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; X = g.add(X, Y_); a, b = g.m_('DIVIDE', X, w), g.m_('DIVIDE', Z, h); r = g.rnd(g.vec(g.m_('FLOOR', a), g.m_('FLOOR', b), 1.0)); e = lambda q: g.m_('SUBTRACT', .5, g.m_('ABSOLUTE', g.add(g.m_('FRACT', q), -.5))); d = g.m_('MINIMUM', e(a), e(b)); jo = g.m_('LESS_THAN', d, .022); nr = g.ramp(d, .16, .02)
    c = g.mix(r, mul(col, .7), mul(col, 1.25)); mo = g.mul(g.ramp(g.noise(v, 1.7, 4), .42, .62), g.ramp(g.noise(v, 22.0, 5, .7), .42, .60)); c = g.mix(g.mul(mo, g.add(.35, g.mul(nr, .6))), c, (.022, .028, .018)); run = g.noise(g.vec(g.mul(X, 8.0), 0.0, g.mul(Z, .4)), 1.0, 4, .6); c = g.mix(g.mul(g.ramp(run, .52, .7), .6), c, (.10, .075, .035)); c = g.mix(jo, c, (.022, .022, .018)); lo = g.mul(g.ramp(Z, .8, .05), g.ramp(g.noise(v, 4.0, 4), .25, .6)); c = g.mix(g.mul(lo, .8), c, (.025, .022, .016))
    cr = g.mul(g.m_('LESS_THAN', g.edge(v, 5.0), .012), g.m_('GREATER_THAN', r, .84)); c = g.mix(g.mul(cr, .85), c, (.02, .02, .018)); g.set('Base Color', c); g.set('Roughness', g.add(.16, g.mul(mo, .5))); g.bump(g.add(g.mul(jo, -1.0), g.mul(cr, -.5)), .5, .008); return g.m
def tiled(c, m, y0, y1, hx=1.02):   # side walls + floor + ceiling of a small room between y0 and y1
    [rbox((s * (hx + .03), (y0 + y1) / 2, 1.6), (.06, y1 - y0, 3.3), m, c, r=0, idx=3) for s in (-1, 1)]
def filthy(name, col=(.40, .39, .32)):
    """old ceramic: rust runs from the tap, black mould from below, yellow glaze"""
    g = G(name, col, .3, .4); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 3.0, 4), mul(col, .6), mul(col, 1.2)); run = g.noise(g.vec(g.mul(X, 13.0), 0.0, g.mul(Z, 1.2)), 1.0, 4, .6); c = g.mix(g.mul(g.ramp(run, .46, .60), .9), c, g.mix(g.noise(v, 26.0, 3), (.10, .035, .012), (.30, .11, .03)))
    mo = g.mul(g.ramp(g.noise(v, 5.0, 4, .6), .44, .58), g.ramp(g.noise(v, 34.0, 5, .72), .42, .56)); c = g.mix(mo, c, g.mix(g.noise(v, 70.0, 2), (.015, .022, .010), (.10, .14, .06))); g.set('Base Color', c); g.set('Roughness', g.add(.3, g.mul(mo, .6))); g.bump(g.add(g.noise(v, 30.0, 4), mo), .4, .006); return g.m
def mirrordirt(w, h, seed=5, k=1.0):
    """see-through dirt for the mirror: thick at the edges, thin in the middle, black silver spots, runs, one wiped smear"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W_ = 420; H_ = int(W_ * h / w); q = np.random.default_rng(seed); n = sum(np.asarray(Image.fromarray((q.random((int(k * h / w) + 1, k)) * 255).astype('uint8')).resize((W_, H_), 3), float) / 255 * a for k, a in ((5, .45), (14, .3), (45, .25)))
    yy, xx = np.mgrid[0:H_, 0:W_]; e = np.maximum(abs(xx / W_ * 2 - 1), abs(yy / H_ * 2 - 1.0)); al = np.clip(.13 + .35 * (n - .4) + np.clip((e - .52 + (n - .5) * .7) / .42, 0, 1) * .75, 0, .93) * k; al = al if k == 1 else al * (1 - .75 * np.clip((yy / H_ - .35) / .2, 0, 1)); im = Image.fromarray((al * 255).astype('uint8')); d = ImageDraw.Draw(im); rn = random.Random(seed)
    for _ in range(26): x = rn.uniform(0, W_); y = rn.uniform(0, H_ * .5); d.line((x, y, x + rn.uniform(-3, 3), y + rn.uniform(.1, .4) * H_), fill=rn.randint(70, 130), width=rn.randint(1, 3))
    for _ in range(150):
        x, y = rn.uniform(0, W_), rn.uniform(0, H_); f = max(abs(x / W_ * 2 - 1), abs(y / H_ * 2 - 1))
        if rn.random() < f ** 2 and (k == 1 or y < H_ * .55): z = rn.uniform(1, 6) * f; d.ellipse((x - z, y - z, x + z, y + z), fill=int(rn.randint(150, 245) * k))
    im = im.filter(ImageFilter.GaussianBlur(1.1)); t = np.clip((n - .35) * 2.4, 0, 1)[..., None]; rgb = Image.fromarray((np.array((34, 26, 16)) * (1 - t) + np.array((92, 84, 62)) * t).astype('uint8')); rgb.putalpha(im); m = picture('mdirt', rgb, .8, .06); T = m.node_tree; b = T.nodes['Principled BSDF']; t = next(k for k in T.nodes if k.type == 'TEX_IMAGE'); T.links.new(t.outputs['Alpha'], b.inputs['Alpha']); return m
def s_bath(c, cam):
    """small, cold, one tube over the mirror. The mirror is a real opening into the same room built the other way round, so the man in it can do something else than he does"""
    m = grime('tile', (.20, .27, .27)); fl = grime('ftile', (.10, .12, .125), .24, .24); world((.05, .08, .12), .25); WY = 1.0; MZ, MW, MH = 1.72, 1.04, 1.02
    for x0, x1, z0, z1 in ((-1.1, -MW / 2, 0, 3.4), (MW / 2, 1.1, 0, 3.4), (-MW / 2, MW / 2, 0, MZ - MH / 2), (-MW / 2, MW / 2, MZ + MH / 2, 3.4)): rbox(((x0 + x1) / 2, WY + .03, (z0 + z1) / 2), (x1 - x0, .06, z1 - z0), m, c, r=0, idx=1)
    tiled(c, m, -4, WY); rbox((0, -1.5, -.03), (2.2, 5.2, .06), fl, c, r=0, idx=2)
    fr = rusty('mfrm', (.2, .2, .19)); b = Batch(c); [b.box((s * MW / 2, WY - .02, MZ), (.035, .05, MH + .035), fr, r=.006) for s in (-1, 1)]; [b.box((0, WY - .02, MZ + s * MH / 2), (MW + .035, .05, .035), fr, r=.006) for s in (-1, 1)]; b.done()
    # the room behind the glass
    m2 = grime('tile2', (.15, .22, .23)); tiled(c, m2, WY + .06, 4.6); rbox((0, 4.6, 1.6), (2.2, .06, 3.4), m2, c, r=0, idx=5); dw = wood('bdoor', (.10, .07, .05), 2, rough=.6, worn=1.2); rbox((.30, 4.55, 1.05), (.86, .04, 2.1), dw, c, idx=6)
    card(c, (0, WY - .004, MZ), MW, MH, mirrordirt(MW, MH)); [setattr(vl, 'pass_alpha_threshold', .97) for sc in __import__('bpy').data.scenes for vl in sc.view_layers]; ce, ir = filthy('cera'), rusty('pipeb', (.3, .3, .28)); SZ, SYY = .90, WY - .25; b = Batch(c); b.box((0, SYY, SZ - .07), (.86, .48, .15), ce, r=.05); b.box((0, WY - .03, SZ + .07), (.86, .05, .16), ce, r=.02); b.box((0, SYY + .05, .40), (.2, .2, .8), ce, r=.05); b.done(); b = Batch(c, 999); b.turn((0, SYY, SZ + .006), [(0, .19), (.002, .185), (-.001, .0005)], gloss('bowl', (.05, .055, .05), .3), 30); b.done()
    b = Batch(c); b.path([(0, WY - .08, SZ), (0, WY - .08, SZ + .19), (0, WY - .16, SZ + .21), (0, WY - .21, SZ + .16)], .016, ir); [b.tube((s * .16, WY - .08, SZ), (s * .16, WY - .08, SZ + .07), .013, ir) for s in (-1, 1)]; [b.box((s * .16, WY - .08, SZ + .075), (.08, .018, .014), ir, r=.005) for s in (-1, 1)]
    b.tube((.86, WY - .05, 0), (.86, WY - .05, 3.4), .032, ir, 12); b.tube((-1.1, WY - .05, 2.78), (1.1, WY - .05, 2.78), .026, ir, 12); b.done(); [card(c, (x, WY - .006, z), w, h, stain('bs%d' % i, w, h, i + 30, (52, 38, 14))) for i, (x, z, w, h) in enumerate(((-.36, 1.0, .2, .5), (.30, .98, .16, .4), (-.75, 2.4, .26, .7)))]
    tl = gloss('tubeL', (.80, .93, .86), .3, 2.6); b = Batch(c, 999); b.tube((-.38, WY - .09, 2.42), (.38, WY - .09, 2.42), .022, tl); b.done().visible_shadow = False; b = Batch(c); b.box((0, WY - .045, 2.42), (.9, .05, .07), ir); b.done()
    cu = oldcloth('scurt', (.17, .19, .16), 1.0, .1); sheet(c, -1.04, -.70, .16, 2.36, .30, cu, 4, .035, .0, 6); b = Batch(c); b.tube((-1.04, .3, 2.38), (-.62, .3, 2.38), .013, ir); b.tube((.70, WY - .06, 1.42), (.98, WY - .06, 1.42), .011, ir); b.done(); sheet(c, .72, .95, .88, 1.42, WY - .09, cloth('btwl', (.20, .085, .06)), 3, .02, .0, 3)
    h = Actor('hero', c, **{**HERO, 'tee': (.42, .125, .03), 'emit': .04}); w = Actor('mirror', c, **{**HERO, 'tee': (.42, .125, .03), 'emit': .16}); W2 = b_shadow = None
    light('AREA', (0, WY - .22, 2.40), (0, .1, 1.0), 15, (.66, .86, .84), .55, c); light('SPOT', (0, -2.6, 2.6), (0, .6, 1.0), 20, (.42, .58, .95), .3, c, 46); warm = light('SPOT', (.35, -3.4, 1.7), (.1, .5, .9), 30, (1, .60, .28), .1, c, 30)
    for q in (light('AREA', (0, WY + .10, 2.6), (0, WY + .6, 1.4), 30, (.78, .92, 1), .5, c), light('SPOT', (.55, WY + .10, 2.3), (0, WY + .45, 1.6), 20, (.85, .95, 1), .1, c, 70)): q.visible_glossy = False; light('AREA', (0, 4.2, 2.9), (0, 3, .8), 5, (.4, .6, .9), .8, c)
    def upd(t, a):
        dy = SYY - .42; h.pose(P(lean=60 + osc(t, .7, 1.2), nk=50, nth=6, nkn=16, fth=-12, fkn=8), (-.05, dy - .20), math.pi / 2, bulk=1.12, nh=(-.33, SYY - .20, SZ + .03), fh=(.33, SYY - .20, SZ + .03))
        w.pose(P(lean=3, nk=13), (.0, WY + .40), -math.pi / 2, bulk=1.12, nh=(-.27, WY + .36, .86), fh=(.27, WY + .36, .86))
        return dict(cam=((0, Y, 1.52), (0, 0, 1.36), 20.2), caps=[], air=dict(halos=[((0, WY - .1, 2.42), .34, (.72, .9, .85), .24)], sat=.95, top=.35, blur=.0, focus=30), figs=dict(hero=h, mirror=w))
    return upd
if __name__ == '__main__':
    a = sys.argv; w = a[2] if len(a) > 2 else 'sofa'; R = Reel(__file__, dict(room=dict(sofa=s_sofa, bath=globals().get('s_bath'))[w])); R.frame(.5, int(a[3]) if len(a) > 3 else 1, int(a[4]) if len(a) > 4 else 8, a[1])
