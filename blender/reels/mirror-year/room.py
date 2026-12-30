"""MIRROR YEAR (30 Dec 2026): his room, one place for the whole opening: table, window with the city, door for the NO posters, wash basin with the mirror.
still: python3 room.py OUT.png [rs spp]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from reelkit import *
from lightkit import *
from rich import *
import rich
Y = -8.6; SIT_ = P(nth=80, nkn=82, fth=70, fkn=64); RUST = (.30, .105, .03)
def grp(c, fn): return group(c, fn, (0, 0, 0))
def rustwall(name, col, under=(.33, .27, .2)):
    """old plaster: big flakes gone, damp from above, long rust runs down from pipes and nails"""
    g = G(name, col, .85, .25); v = g.pos(True); X, Y_, Z = g.sep(v)[:3]; c = g.mix(g.noise(v, 1.0, 5), mul(col, .55), mul(col, 1.35))
    pn = g.noise(v, 1.5, 7, .66, .5); off = g.m_('GREATER_THAN', pn, .60); rim_ = g.mul(g.m_('GREATER_THAN', pn, .588), g.m_('SUBTRACT', 1.0, off)); c = g.mix(g.mul(rim_, .7), c, mul(col, 1.9)); c = g.mix(off, c, g.mix(g.noise(v, 13.0, 5), mul(under, .45), mul(under, 1.2)))
    run = g.noise(g.vec(g.mul(X, 9.0), 0.0, g.mul(Z, .32)), 1.0, 4, .6); area = g.ramp(g.noise(v, .8, 2), .36, .54); c = g.mix(g.mul(g.mul(g.ramp(run, .46, .62), area), .95), c, g.mix(g.noise(v, 20.0, 3), mul(RUST, .55), mul(RUST, 1.3)))
    damp = g.mul(g.ramp(g.add(Z, g.mul(g.noise(v, 1.6, 4), 1.5)), 3.7, 4.9), .7); c = g.mix(damp, c, (.035, .03, .022)); dirt = g.mul(g.ramp(Z, .9, .05), g.ramp(g.noise(v, 3.0, 4), .25, .65)); c = g.mix(g.mul(dirt, .8), c, (.03, .02, .013))
    q = g.vec(g.add(X, g.mul(g.noise(v, 6.0, 3), .16)), Y_, g.add(Z, g.mul(g.noise(v, 5.0, 3), .16))); cr = g.m_('LESS_THAN', g.edge(q, 1.7), .006); c = g.mix(g.mul(cr, .8), c, (.012, .01, .008)); g.set('Base Color', c); g.set('Roughness', g.add(.5, g.mul(g.noise(v, 8.0), .5))); g.bump(g.add(g.mul(g.noise(v, 38.0, 4), .2), g.add(g.mul(off, -.9), g.mul(cr, -.9))), .7, .012); return g.m
def rusty(name, col=(.3, .3, .28)):
    g = G(name, col, .5, .4); v = g.pos(True); r = g.ramp(g.noise(v, 7.0, 6, .65), .40, .56); c = g.mix(r, col, g.mix(g.noise(v, 28.0, 4), (.09, .03, .012), (.46, .17, .045))); g.set('Base Color', c); g.set('Metallic', g.mul(g.m_('SUBTRACT', 1.0, r), .7)); g.set('Roughness', g.add(.3, g.mul(r, .55))); g.bump(g.add(g.mul(r, .6), g.mul(g.noise(v, 60.0, 3), .5)), .6, .008); return g.m
def stain(name, w, h, seed=1, col=(96, 38, 10)):
    """rust run with soft edges, see-through: a card right on the thing that leaks"""
    from PIL import Image, ImageDraw, ImageFilter
    W_, H_ = 200, int(200 * h / w); im = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(im); rn = random.Random(seed)
    for _ in range(26): x = rn.gauss(W_ / 2, W_ * .14); L = H_ * rn.uniform(.3, .98) * math.exp(-((x - W_ / 2) / (W_ * .3)) ** 2); d.line((x, 0, x + rn.uniform(-5, 5), L), fill=rn.randint(90, 230), width=rn.randint(3, 11))
    im = im.filter(ImageFilter.GaussianBlur(3.5)); rgb = Image.new('RGB', im.size, col); rgb.putalpha(im); m = picture(name, rgb, .8, 0); T = m.node_tree; b = T.nodes['Principled BSDF']; t = next(n for n in T.nodes if n.type == 'TEX_IMAGE'); T.links.new(t.outputs['Alpha'], b.inputs['Alpha']); return m
def pic_date():
    from PIL import ImageDraw
    im = rich._im(320, 400, (226, 212, 178), 6, .7); d = ImageDraw.Draw(im); d.rectangle((0, 0, 320, 96), fill=(150, 26, 18)); d.text((160, 50), 'DECEMBER', font=rich.F_('MontserratXB.ttf', 48), fill=(250, 240, 220), anchor='mm'); d.text((160, 246), '31', font=rich.F_('MontserratXB.ttf', 210), fill=(26, 22, 26), anchor='mm'); return picture('date31', im, .7, .05)
def cigpack(c):   # own brand, empty, crushed open
    b = Batch(c); r_, w_ = gloss('cpr', (.5, .03, .025), .3), gloss('cpw', (.8, .77, .7), .5); b.box((0, 0, .05), (.075, .03, .1), r_, r=.004); b.box((0, -.0165, .03), (.062, .002, .035), w_, r=.001); b.box((0, .0, .099), (.066, .022, .003), gloss('cpk', (.01, .008, .006), .9), r=.001); b.box((0, .022, .118), (.075, .006, .045), w_, rot=(-.5, 0, 0), r=.002); b.done()
def basin(c, x=1.36, y=1.36, lit=0.0):
    """wash basin with a leaking tap, open rusty pipes below, a spotted mirror over it. returns strength socket of the mirror"""
    ce = gloss('cera', (.52, .51, .45), .15, bumps=.05); ir = rusty('pipeb', (.34, .33, .3)); b = Batch(c); n = 30
    prof = [(-.17, .02), (-.16, .10), (-.09, .19), (-.02, .235), (0, .245), (.012, .24), (.008, .215), (-.05, .18), (-.1, .10), (-.115, .0005)]; b.turn((x, y - .02, .92), prof, ce, 36); b.box((x, y + .14, .93), (.5, .16, .05), ce, r=.02); b.box((x, y + .2, 1.04), (.5, .025, .2), ce, r=.01)
    b.path([(x, y + .14, .95), (x, y + .14, 1.09), (x, y + .05, 1.12), (x, y - .04, 1.10), (x, y - .05, 1.06)], .015, ir); [b.tube((x + s * .13, y + .14, .95), (x + s * .13, y + .14, 1.0), .013, ir) for s in (-1, 1)]; [b.box((x + s * .13, y + .14, 1.01), (.075, .018, .014), ir, r=.005) for s in (-1, 1)]
    b.path([(x, y, .76), (x, y, .52), (x + .02, y, .44), (x + .08, y, .42), (x + .12, y, .48), (x + .13, y + .1, .56), (x + .13, y + .25, .56)], .026, ir); b.path([(x - .13, y + .14, .9), (x - .13, y + .2, .5), (x - .13, y + .2, .0)], .012, ir); b.done()
    fr = rusty('mfrm', (.22, .2, .17)); mz, mw, mh = 1.72, .5, .72; b = Batch(c); [b.box((x + s * mw / 2, 1.565, mz), (.035, .05, mh + .035), fr, r=.006) for s in (-1, 1)]; [b.box((x, 1.565, mz + s * mh / 2), (mw + .035, .05, .035), fr, r=.006) for s in (-1, 1)]; b.done()
    g = G('mirr', (.35, .4, .42), .06, .8, 0); g.set('Metallic', 1.0); v = g.pos(True); sp = g.ramp(g.noise(v, 9.0, 5, .65), .55, .68); g.set('Base Color', g.mix(sp, (.42, .48, .5), (.06, .035, .02))); g.set('Roughness', g.add(.05, g.mul(sp, .7))); g.set('Emission Color', (.6, .8, 1, 1)); g.set('Emission Strength', lit); rbox((x, 1.575, mz), (mw, .01, mh), g.m, c, r=0)
    s_ = stain('st_b', .2, .5, 4); card(c, (x + .02, y - .262, .80), .2, .22, s_); return g.b.inputs['Emission Strength']
def pipes(c):
    m = rusty('pipew', (.26, .25, .22)); b = Batch(c); y = 1.5
    for z, r in ((2.96, .045), (2.82, .028)): b.tube((-3, y, z), (3, y, z), r, m, 14); [b.tube((x - .035, y, z), (x + .035, y, z), r * 1.35, m, 14) for x in (-1.5, -.1, 1.2)]
    b.tube((1.72, y, 0), (1.72, y, 2.82), .028, m, 12); b.tube((-.2, y, 2.96), (-.2, y, 5), .03, m, 12); [b.box((x, y + .05, 2.9), (.03, .1, .24), m) for x in (-1.0, .55)]
    b.turn((1.72, y - .03, 1.02), [(0, .0005), (.001, .06), (.014, .06), (.015, .0005)], m, 18, rot=(math.pi / 2, 0, 0)); b.done()
    for i, (x, z, w, h) in enumerate(((-.1, 2.45, .3, .75), (1.2, 2.5, .24, .6), (-1.55, 2.4, .3, .8), (.55, 2.6, .2, .4))): card(c, (x, 1.592 if x != .55 else 1.53, z), w, h, stain('st%d' % i, w, h, i + 5))
def build(c):
    rustwall('wall', (.27, .30, .225)); rustwall('wains', (.15, .19, .15)); rustwall('wainsh', (.18, .225, .17)); world((.10, .10, .13), .3)
    sd = rich_room(c, wall=(.2, .21, .16), floor=(.13, .075, .045), trim=(.2, .16, .12), door=(.17, .085, .045), curtain=(.16, .075, .05), age=1.6, hall_e=.35, win_e=1.0); pipes(c); em = basin(c); [setattr(o, 'hide_render', True) for o in c.objects if o.data and getattr(o.data, 'materials', None) and o.data.materials and o.data.materials[0] == MATS.get('pane')]; radiator(c, -.98, w=.72, h=.52, col=(.3, .25, .2))
    bed(c, -1.75, .55, col=(.16, .13, .1), pat=(.26, .17, .1)); pinned(c, (1.37, 1.6, 2.36), .27, .34, pic_date(), .06); wallclock(c, .5, 2.52, y=1.56, r=.21, hour=11.917, col=(.2, .07, .03)); BL = lamp_cord(c, (.12, -.1, 2.34), col=(.24, .1, .04))
    [bottle_on_floor(c, *q) for q in ((-1.12, -.62, .6, 'green', 1), (-.86, -.95, 2.3, 'amber', 2), (1.12, -.6, -.4, 'amber', 3), (1.32, -.15, 1.2, 'green', 4), (.98, .55, 2.8, 'green', 5))]; [beer(c, p, 1.1, k, 0, seed=s) for p, k, s in (((1.12, .95, 0), 'amber', 21), ((-1.3, -.3, 0), 'green', 22), ((-1.18, -.18, 0), 'amber', 23))]
    b = Batch(c); rn = random.Random(8); cr = gloss('crmp', (.62, .58, .5), .8); [b.blob((x, y, .035), (.045, .04, .035), cr, 6) for x, y in ((.78, -.95), (1.42, -.75), (-.55, -1.15))]; bt_, ft_ = gloss('butt', (.75, .7, .6), .8), gloss('bfil', (.6, .32, .1), .7)
    for _ in range(22): x, y, a = rn.uniform(-.1, 1.0), rn.uniform(-1.1, -.35), rn.uniform(0, 6.3); d = V((math.cos(a), math.sin(a), 0)) * .03; b.tube(V((x, y, .008)), V((x, y, .008)) + d, .006, bt_, 6); b.tube(V((x, y, .008)) + d, V((x, y, .008)) + d * 1.7, .0065, ft_, 6)
    b.done(); return sd, em, BL
def bottle_on_floor(c, x, y, a, k, s): grp(c, lambda: beer(c, (0, 0, 0), 1.1, k, 0, seed=s))((x, y, .04), (0, 90 * D, a))
def s_room(c, cam):
    sd, em, BL = build(c); h = Actor('hero', c, **{**HERO, 'tee': (.62, .19, .035)}); TX = .4; table2(c, TX, .02, 1.0, .62, .76, (.22, .115, .06)); chair2(c, -.5, -.25, 1, (.19, .095, .05))
    AT = V((.33, -.17, .76)); ashtray(c, AT, 9); [beer(c, p, 1.1, k, l, seed=i) for i, (p, k, l) in enumerate((((.62, .17, .76), 'green', 0), ((.76, .04, .76), 'amber', 0), ((.49, .2, .76), 'amber', .15), ((.84, .2, .76), 'green', 0)))]; grp(c, lambda: cigpack(c))((.5, -.17, .76), (0, 0, .35)); ph, pe, L = phone(c, 9)
    HB = grp(c, lambda: beer(c, (0, 0, -.13), 1.25, 'green', .55, seed=40)); cg = grp(c, lambda: cigarette(c)); eb = light('POINT', (0, 0, 0), None, 1.5, (1, .3, .06), .04, c)
    light('AREA', (.1, -1.0, 3.3), (.2, 1.6, 2.0), 34, (1, .74, .5), 1.2, c); light('SPOT', (-.5, .2, 3.2), (-.3, 1.6, 2.6), 40, (1, .66, .38), .2, c, 110); pool(c, (.12, -.15, 2.25), (.05, -.2, .7), 210, (1, .62, .3), 86); light('SPOT', (.1, -2.3, 3.2), (0, 0, 1.0), 46, (1, .72, .5), .2, c, 50); light('AREA', (-2, -5, 3.4), (0, 0, 1), 26, (.5, .62, .9), 2, c); rim(c, (-1.5, 1.2, 2.2), (-.4, -.2, 1.0), 150, (.45, .56, 1)); light('SPOT', (.9, -.9, 2.7), (1.36, 1.5, 1.5), 130, (1, .7, .42), .15, c, 46)
    def upd(t, a):
        h.pose(add(SIT_, lean=26, nk=34), (-.48, -.25), 0, rz=.6, bulk=1.1, nh=(.0, -.52, .82), fh=(.21, -.10, .95)); N, F = h.J['nh'], h.J['fh']; tip = AT + V((.0, -.01, .06)); cg(F + V((.045, -.10, -.03)), (0, 55 * D, 0)); MATS['tip'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5; eb.location = AT + V((0, -.05, .06)); HB(N + V((.0, -.03, -.01)), (0, 10 * D, 0))
        ph((.66, -.20, .80), (0, 50 * D, 0)); L.location = V((.6, -.32, .98)); L.data.energy = 9
        smoke = [(AT + V((.05 * math.sin(2.2 * t + 7 * k) + .12 * k, 0, .1 + 1.0 * k)), .03 + .14 * k, (.75, .68, .6), .10 * math.sin(math.pi * min(1, k * 1.05 + .05))) for k in [((t * .45 + j / 9) % 1) for j in range(9)]]
        return dict(cam=((.1, Y, 1.75), (.18, 0, 1.47), 31.8), caps=[], air=dict(halos=smoke + [((.12, -.1, 2.3), .26, (1, .66, .32), .5), ((.66, -.2, .9), .2, (.5, .75, 1), .45)], shafts=[([(.02, -.1, 2.3), (.22, -.1, 2.3), (1.1, -.4, 0), (-.95, -.4, 0)], (1, .62, .32), .16)], sat=1.12, top=.35, blur=.4), figs=dict(hero=h))
    return upd
if __name__ == '__main__':
    d_ = os.path.dirname(os.path.abspath(__file__)); R = Reel(__file__, dict(room=s_room)); a = sys.argv; R.frame(.5, int(a[2]) if len(a) > 2 else 1, int(a[3]) if len(a) > 3 else 8, a[1])
