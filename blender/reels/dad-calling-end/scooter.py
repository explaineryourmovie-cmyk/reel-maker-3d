"""Dad's scooter: an old teal and cream step-through, looked after for years. It stands by the house in the grind and is sold in the bedroom scene.
put = scooter(c)   pivot = ground under the middle, front points to +x, 1.72 long, seat at .8. put((x, y, z), (0, 0, yaw)).  put.lamp = strength socket of the headlight glass (0 = off)"""
from common import *
TEAL, CREAM = (.035, .27, .27), (.72, .64, .47)
def loft(b, S_, m, seg=20, e=.7):
    """smooth skin through sections (x, z, tilt of the section plane in degrees, half width y, half depth). tilt 0 = section stands upright across x"""
    k_ = [(i / 3,) for i in range(3 * len(S_) - 2)]; S_ = [Sp(i[0], *[(j, tuple(float(v) for v in S)) for j, S in enumerate(S_)]) for i in k_]
    vs = []; q = lambda v: math.copysign(abs(v) ** e, v)
    for x, z, a, hy, hd in S_:
        u = V((-math.sin(a * D), 0, math.cos(a * D))); vs += [V((x, 0, z)) + V((0, 1, 0)) * hy * q(math.cos(2 * PI * i / seg)) + u * hd * q(math.sin(2 * PI * i / seg)) for i in range(seg)]
    n = len(S_); b._a(vs, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)], m, True); b._a([], [], m, True); o = len(b.v) - n * seg
    b.f += [list(range(o, o + seg))[::-1], list(range(o + (n - 1) * seg, o + n * seg))]; b.mi += [b.m.index(m)] * 2; b.sm += [False] * 2
def scooter(c, lamp_e=0.0):
    t, cr = gloss('scoT', TEAL, .2, .01, var=.12), gloss('scoC', CREAM, .25, .01, var=.1); ch = metal('scoch', (.62, .62, .64), .22, .15); rb = gloss('scorb', (.018, .018, .022), .55, coat=.1); st = gloss('scost', (.16, .075, .035), .38, bumps=.2); dk = metal('scodk', (.07, .07, .08), .4, .2)
    hl = gloss('scohl', (1, .86, .6), .15, lamp_e or .12); rl = gloss('scorl', (.55, .02, .02), .2, .08)
    def fn():
        b = Batch(c, nid())   # tyres, own outline
        for x in (-.55, .6): b.turn((x, .055, .215), [(0, .13), (0, .19), (.02, .212), (.055, .218), (.09, .212), (.11, .19), (.11, .13)], rb, 32, rot=(PI / 2, 0, 0))
        b.done(); b = Batch(c, nid())
        for x in (-.55, .6): b.turn((x, .06, .215), [(0, .0), (0, .05), (.012, .06), (.03, .10), (.02, .135), (.1, .135), (.09, .10), (.108, .06), (.12, .05), (.12, .0)], cr, 26, rot=(PI / 2, 0, 0)); b.tube((x, -.075, .215), (x, .075, .215), .024, ch, 12)
        b.done()
        b = Batch(c, nid())   # rear body with the two round cheeks, tunnel, floor
        loft(b, [(-.93, .50, 20, .03, .03), (-.89, .50, 14, .13, .10), (-.74, .50, 6, .185, .19), (-.55, .50, 0, .195, .215), (-.36, .49, -8, .175, .20), (-.22, .47, -20, .14, .17), (-.14, .40, -40, .13, .12)], t, 26)
        loft(b, [(-.20, .30, -30, .14, .07), (-.10, .245, -8, .165, .042), (.1, .235, 0, .175, .036), (.27, .245, 14, .17, .038), (.36, .30, 45, .165, .035)], t, 20)
        loft(b, [(.34, .27, 75, .17, .024), (.405, .42, 72, .205, .022), (.445, .60, 76, .21, .022), (.475, .76, 80, .185, .022), (.49, .87, 84, .12, .022), (.495, .92, 86, .055, .02)], t, 22)   # leg shield
        loft(b, [(.40, .20, -55, .05, .02), (.47, .37, -30, .075, .05), (.60, .425, 0, .08, .052), (.73, .37, 32, .072, .045), (.80, .25, 60, .04, .02)], t, 18)   # front mudguard
        loft(b, [(.43, .955, 0, .05, .04), (.47, .975, 4, .085, .07), (.545, .975, 4, .09, .075), (.60, .97, 4, .078, .068)], t, 20); b.done()   # headset
        b = Batch(c, nid())   # cream: stripe round the cheeks, edge of the shield, floor strips
        for s in (-1, 1): b.path([V((x, s * (y + .004), z)) for x, y, z in ((-.87, .135, .47), (-.74, .19, .455), (-.55, .20, .45), (-.36, .18, .45), (-.2, .142, .44))], .016, cr, 8); b.path([V((.345, s * .172, .27)), V((.41, s * .208, .42)), V((.45, s * .213, .60)), V((.48, s * .188, .76)), V((.495, s * .122, .87)), V((.5, s * .05, .925))], .013, ch, 8)
        [b.box((.09, y, .282), (.34, .02, .01), rb, r=.003) for y in (-.12, -.07, .07, .12)]; b.done()
        b = Batch(c, nid())   # two part seat and the rack
        loft(b, [(-.80, .755, 8, .06, .03), (-.76, .765, 4, .115, .05), (-.56, .765, 0, .13, .055), (-.43, .76, -3, .125, .05), (-.30, .755, -3, .12, .05), (-.17, .735, -8, .085, .042), (-.12, .725, -10, .04, .02)], st, 20, .8); b.done()
        b = Batch(c, nid()); [b.path([V((-.80, s * .09, .74)), V((-1.0, s * .09, .79)), V((-1.02, s * .09, .83))], .011, ch) for s in (-1, 1)]; [b.tube((x, -.1, z), (x, .1, z), .01, ch, 8) for x, z in ((-.88, .765), (-.95, .782), (-1.02, .825))]
        b.path([V((.47, -.30, .985)), V((.475, -.12, .985)), V((.475, .12, .985)), V((.47, .30, .985))], .014, ch); [b.tube((.468, s * .29, .985), (.44, s * .40, .98), .021, rb, 12) for s in (-1, 1)]; [b.path([V((.50, s * .20, .98)), V((.535, s * .3, .975)), V((.52, s * .38, .965))], .006, ch, 6) for s in (-1, 1)]
        for s in (-1, 1): b.path([V((.46, s * .22, .99)), V((.42, s * .27, 1.10)), V((.41, s * .28, 1.17))], .006, ch, 6); b.blob((.405, s * .285, 1.215), (.014, .055, .055), ch, 14)
        b.tube((.605, 0, .97), (.625, 0, .97), .075, ch, 22); b.tube((.58, 0, .42), (.6, 0, .215), .03, ch, 12); b.tube((-.55, -.12, .16), (-.86, -.13, .2), .04, dk, 14, .045); b.path([V((-.05, -.08, .2)), V((-.09, -.17, .02)), V((-.02, -.2, .012))], .011, dk, 8); b.done()
        b = Batch(c, nid()); b.tube((.62, 0, .97), (.634, 0, .97), .062, hl, 22); b.done(); b = Batch(c, nid()); b.blob((-.925, 0, .56), (.025, .045, .032), rl, 12); b.box((-.955, 0, .40), (.012, .17, .11), cr, rot=(0, -.15, 0), r=.004); b.done()
    put = group(c, fn, (0, 0, 0)); put.lamp = hl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; return put
if __name__ == '__main__':
    cam = setup(960, 720, 1, 12); world((.3, .34, .5), .8); c = coll('b'); scooter(c)((0, 0, 0)); scooter(c)((1.9, .5, 0), (0, 0, -.9)); rbox((0, 0, -.05), (12, 12, .1), paint('fl', (.3, .3, .34)), c, idx=3); light('AREA', (-2, -4, 4), (0, 0, .5), 260, (1, .85, .65), 1.5, c); light('SPOT', (3, 3, 3), (0, 0, .5), 300, (.6, .7, 1), .1, c)
    look(cam, (.6, -4.6, 1.3), (.75, 0, .55), 29); shoot('/tmp/grind/scooter.png', ink=6, inkz=9)
