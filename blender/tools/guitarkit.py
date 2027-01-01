"""Acoustic guitar for the stickmen (1 Jan 2027, TOMORROW). Local axes: +X = along the neck, -Y = the front with the strings, +Z = up. Origin = middle of the body, about 1 m long.
put = guitar(c, 'old'|'new', strings=6, tag='$499'); put(*hold(pos, neck, front)) places it; spot(pos, neck, front, (x, y, z)) = a point of it in the world (hands!)."""
from rich import *
import rich
from propkit import group
HALF = [(-.25, 0), (-.236, .085), (-.175, .165), (-.095, .19), (-.015, .158), (.05, .130), (.11, .134), (.168, .140), (.214, .108), (.234, .05), (.238, 0)]
BRIDGE, NUT = -.115, .60
def _outline(k=1.0, n=7):
    P = [V((x, 0, z)) for x, z in HALF] + [V((x, 0, -z)) for x, z in HALF[-2:0:-1]]; R = []
    for i in range(len(P)):
        a, b, c_, d = (P[(i + j) % len(P)] for j in (-1, 0, 1, 2))
        for q in range(n): t = q / n; R.append(.5 * ((2 * b) + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3) * k)
    return R
def _slab(b, k, y0, y1, side, front):
    O = _outline(k); n = len(O); vs = [(p.x, y, p.z) for y in (y0, y1) for p in O]
    b._a(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], side, True); b._a([vs[i] for i in range(n)], [tuple(range(n))], front, False); b._a([vs[n + i] for i in range(n)], [tuple(range(n))[::-1]], side, False)
def _frame(neck, front):
    X = V(neck).normalized(); Y = -V(front); Y = (Y - X * Y.dot(X)).normalized(); return Matrix((X, Y, X.cross(Y))).transposed()
def hold(pos, neck, front): return V(pos), tuple(_frame(neck, front).to_euler())
def spot(pos, neck, front, q): return V(pos) + _frame(neck, front) @ V(q)
def string_z(i): return (i - 2.5) * .0088
def pic_tag(s):
    from PIL import ImageDraw
    im = rich._im(260, 360, (250, 244, 226), 4, .1); d = ImageDraw.Draw(im); d.ellipse((112, 18, 148, 54), fill=(60, 50, 45)); d.text((130, 150), s, font=F_('MontserratXB.ttf', 92), fill=(200, 24, 18), anchor='mm'); d.text((130, 262), 'NEW', font=F_('MontserratXB.ttf', 84), fill=(24, 22, 28), anchor='mm'); return picture('gtag', im, .7, .12)
def pic_note(s):
    from PIL import ImageDraw
    im = rich._im(520, 411, (255, 214, 62), 9, .1); d = ImageDraw.Draw(im); d.rectangle((0, 0, 520, 62), fill=(232, 184, 40)); z = 120
    while d.textlength(s, font=F_('MontserratXB.ttf', z)) > 470: z -= 2
    d.text((260, 235), s, font=F_('MontserratXB.ttf', z), fill=(24, 20, 30), anchor='mm'); d.line((60, 318, 450, 306), fill=(200, 28, 20), width=12); return picture('gnote', im, .8, .10)
def guitar(c, kind='old', strings=6, tag=None, broken=None, note=None):
    old = kind == 'old'
    def f():
        top = wood('gtop' + kind, (.30, .155, .065) if old else (.86, .47, .13), 0, rough=.75 if old else .12, worn=1.5 if old else .0); sd = wood('gside' + kind, (.10, .045, .022) if old else (.36, .10, .04), 0, rough=.7 if old else .12, worn=1.2 if old else 0)
        nk = wood('gneck' + kind, (.16, .085, .045) if old else (.42, .20, .08), 0, rough=.6 if old else .2, worn=1 if old else 0); blk = gloss('gblk', (.014, .011, .012), .35); bind = gloss('gbind' + kind, (.30, .26, .18) if old else (.95, .90, .76), .3); steel = metal('gsteel' + kind, (.5, .47, .4) if old else (.9, .88, .8), .25, .6 if old else 0)
        b = Batch(c); _slab(b, 1, -.047, .047, sd, top); _slab(b, 1.012, -.050, -.036, bind, bind); _slab(b, .965, -.0515, -.04, top, top); b.done()
        b = Batch(c, 900); disc = lambda x, r, y, m: b.tube((x, y, 0), (x, y - .002, 0), r, m, 36); disc(.072, .066, -.0505, bind); disc(.072, .060, -.0515, sd); disc(.072, .052, -.0525, blk)
        b.box((BRIDGE, -.058, 0), (.026, .014, .125), blk, r=.004); b.box((BRIDGE + .004, -.067, 0), (.005, .006, .070), bind, r=.001); b.done()
        b = Batch(c); b.box((.40, -.030, 0), (.42, .036, .052), nk, r=.012); b.box((.365, -.055, 0), (.47, .014, .058), blk, r=.003); b.box((.675, -.032, 0), (.155, .026, .088), nk, r=.010); b.done()
        b = Batch(c, 901); [b.box((NUT - .62 * (1 - 2 ** (-i / 12)), -.0625, 0), (.004, .003, .056), steel, r=.001) for i in range(1, 15)]; b.box((NUT, -.062, 0), (.007, .010, .058), bind, r=.001); [b.tube((x, -.0625, 0), (x, -.0640, 0), .006, bind, 10) for x in (.452, .392, .340)]; b.done()
        b = Batch(c); [(b.tube((x, -.032, s * .044), (x, -.032, s * .066), .005, steel, 8), b.blob((x, -.032, s * .074), (.013, .008, .010), steel if not old else bind, 10)) for x in (.632, .675, .718) for s in (-1, 1)]; b.done()
        b = Batch(c, 999); st = gloss('gstr', (.80, .77, .68), .3, .08); [b.tube((BRIDGE, -.072, string_z(i)), (NUT, -.070, string_z(i) * .9), .0017, st, 5) for i in range(6) if i < strings and i != broken]; b.done()
        if old:   # silver tape over the cracks, one strip round the neck: the same guitar must be known again on the stage
            tp, tp2 = gloss('gtape', (.50, .51, .50), .38, bumps=.5), gloss('gtape2', (.40, .41, .41), .45, bumps=.5)
            for x, z, L, a, m in ((-.165, .060, .20, .75, tp), (-.150, .066, .19, -.70, tp2), (-.03, -.108, .17, -.35, tp), (.175, .085, .13, 1.15, tp2)): b = Batch(c); b.box((x, -.0535, z), (L, .003, .036), m, rot=(0, a, 0), r=.001); b.done()
            b = Batch(c); [b.box((.47 + .022 * i, -.046, 0), (.026, .045, .066 + .002 * i), (tp, tp2)[i % 2], rot=(0, .10 * (i - 1), 0), r=.006) for i in range(3)]; b.done()
            b = Batch(c, 999); [b.path([(x, -.0525, z) for x, z in q], .0022, blk, 5) for q in (((-.235, .03), (-.20, .05), (-.185, .035), (-.14, .07), (-.10, .085), (-.085, .125)), ((-.09, -.16), (-.05, -.13), (-.045, -.10), (0, -.085), (.02, -.06)), ((.21, .06), (.18, .075), (.16, .11), (.15, .135)))]; b.done()
        if tag: card(c, (.60, -.100, -.118), .092, .128, pic_tag(tag), rot=(0, math.pi / 2 + .22, 0)); b = Batch(c, 999); b.path([(.655, -.060, -.050), (.650, -.092, -.085), (.648, -.100, -.110)], .003, gloss('gcord', (.75, .12, .08), .6), 6); b.done()
        if note: card(c, (.055, -.082, 0), .215, .170, pic_note(note), rot=(0, math.pi / 2 + .09, 0), curl=.16)   # stuck over the strings: nobody has played it
    return group(c, f, (0, 0, 0))
def stand(c, x, y):
    m = gloss('gstand', (.02, .02, .025), .3); b = Batch(c); [b.path([(x + s * .13, y - .10, .012), (x + s * .05, y + .03, .16), (x, y + .09, .55)], .010, m, 8) for s in (-1, 1)]; b.tube((x, y + .09, .55), (x, y + .24, .012), .010, m, 8); b.path([(x - .10, y - .10, .15), (x - .10, y + .01, .14), (x + .10, y + .01, .14), (x + .10, y - .10, .15)], .010, m, 8); b.done()
