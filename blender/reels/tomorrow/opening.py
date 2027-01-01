"""TOMORROW (1 Jan 2027), opening stills: python3 opening.py OUT.png snap|new [W H spp] [nocap]. One dorm room, two beds, one lamp."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../../tools'), os.path.join(HERE, '../mirror-year')]
from low import *
import rich
from guitarkit import *
BUD = dict(tee=(.035, .20, .30), shorts=(.07, .07, .09), shoes=(.75, .75, .72), emit=0, far=(.80, .79, .77))
def dorm(c):
    wallpaper('wall', (.120, .130, .150), (.080, .088, .108)); wood('floor', (.085, .052, .034), 1, True, .6, 1.3, .3, 0); wood('trim', (.10, .075, .055), 2, rough=.6, worn=1.3)
    b = Batch(c, 1); b.box((0, 1.65, 2.2), (7, .1, 4.4), MATS['wall'], r=0); b.done(); b = Batch(c, 2); b.box((0, -.5, -.03), (7, 6, .06), MATS['floor'], r=0); b.done(); b = Batch(c); b.box((0, 1.585, .07), (7, .03, .14), MATS['trim'], r=.006); b.done()
    pic_night(); card(c, (0, 1.592, 2.22), .62, .80, MATS['sky'], idx=3).visible_shadow = False; MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .9
    b = Batch(c); [b.box((s * .33, 1.57, 2.22), (.05, .06, .90), MATS['trim'], r=.006) for s in (-1, 1)]; [b.box((0, 1.57, 2.22 + s * .42), (.71, .06, .05), MATS['trim'], r=.006) for s in (-1, 1)]; b.box((0, 1.575, 2.22), (.028, .04, .82), MATS['trim'], r=.004); b.box((0, 1.575, 2.29), (.64, .04, .028), MATS['trim'], r=.004); b.done()
    bed(c, -.66, .62, 1.75, .82, (.15, .10, .075), (.24, .15, .09)); bed(c, .66, .62, 1.75, .82, (.045, .10, .16), (.09, .17, .25))
    [peel(c, *q) for q in ((-.98, 2.25, .24, .5, .15, 1), (-.52, 2.62, .18, .36, .11, 4))]
    nw = wood('nights', (.16, .085, .045), 0, rough=.5, worn=1.2); b = Batch(c); b.box((0, .62, .485), (.40, .36, .03), nw, r=.008); [b.box((q * .17, .62, .24), (.03, .32, .48), nw, r=.006) for q in (-1, 1)]; b.box((0, .47, .37), (.31, .03, .17), nw, r=.008); b.box((0, .62, .13), (.31, .30, .025), nw, r=.006); b.blob((0, .445, .37), (.018, .014, .018), metal('knob', (.6, .45, .2), .3, .3)); b.done(); B = V((0, .62, .50)); ce = gloss('lbase', (.10, .16, .17), .25, bumps=.1); b = Batch(c); b.turn(B, [(0, .062), (.012, .064), (.02, .045), (.06, .058), (.10, .052), (.14, .022), (.155, .014)], ce, 28); b.tube(B + V((0, 0, .15)), B + V((0, 0, .22)), .008, ce, 8); b.done()
    sh = gloss('shadeT', (.55, .36, .18), .9, 1.5, coat=0); sh.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .56, .22, 1); b = Batch(c); b.turn(B + V((0, 0, .19)), [(0, .135), (.155, .082), (.153, .079), (.002, .131)], sh, 32); b.done().visible_shadow = False
    L = B + V((0, -.02, .26)); light('POINT', L, None, 11, LAMPC, .05, c); light('SPOT', (0, .2, 2.1), (0, -.35, .5), 75, (1, .70, .42), .10, c, 110, .9)   # second one = the lamp's light on the two of them, from where the eye expects it
    light('SPOT', (0, -2.6, 2.5), (0, -.1, .85), 95, (1, .76, .52), .25, c, 42, .8); light('AREA', (-2.4, -4.6, 3.2), (0, 0, .9), 40, (.38, .50, .80), 2.4, c); light('AREA', (0, 1.3, 2.4), (0, -.6, .6), 9, (.45, .62, 1), .5, c); world((.05, .08, .15), .35)
    return L
def snapped(c, P, seed=3):
    """the string that let go: bright, curling, thicker where it hits so a phone shows it"""
    m = gloss('gwhip', (1, .96, .84), .2, 2.2, coat=0); strands(c, [P], .0052, m, 999)
def scene(c, mode):
    dorm(c); ruined('hero', k=.45); MATS['heroF'] = MATS['heroB']; h = Actor('hero', c, **{**HERO, 'emit': 0}); r = Actor('bud', c, **BUD); up = V((0, 0, 1)); snap = mode == 'snap'
    HY, RY = -1.12, (-2.60 if snap else -2.02); H0, R0 = V((-.56, -.14, .47)), V((.43 if snap else .57, -.12, .47)); f = V((math.cos(HY), math.sin(HY), 0)); left = V((-f.y, f.x, 0)); fr = V((math.cos(RY), math.sin(RY), 0)); tow = V((fr.y, -fr.x, 0))
    sit = dict(nth=78, nkn=76, fth=74, fkn=68)
    hp = P(lean=-9, nk=-26, **sit) if snap else P(lean=17, nk=34, **sit); nk = left + up * (.55 if snap else .42); front = f + up * .10; gp = H0 + f * (.215 if snap else .25) + up * .245 - left * .03
    old = guitar(c, 'old', broken=5 if snap else None); old(*hold(gp, nk, front)); S_ = lambda *q: spot(gp, nk, front, q)
    h.pose(hp, (H0.x, H0.y), HY, rz=H0.z); hd = V(h.J['head'])
    nh = hd + V((-.19, -.16, -.10)) if snap else S_(.03, -.105, .0); h.pose(hp, (H0.x, H0.y), HY, rz=H0.z, nh=nh, fh=S_(.40, -.085, -.012)); hd = V(h.J['head'])
    halos = []
    if snap:
        hit = hd + (f * .62 + left * .60 - up * .10).normalized() * .160; a = S_(BRIDGE, -.072, string_z(5)); W0 = S_(.25, -.10, 0); lash = [a, a + f * .12 + left * .16 + up * .06, hit + left * .27 - up * .22 + f * .12, hit + left * .16 - up * .05 + f * .08, hit + f * .012]; snapped(c, lash)
        n = S_(NUT, -.07, string_z(5)); snapped(c, [n, n + left * .05 + up * .07 + f * .04, n + left * .13 + up * .08 + f * .05, n + left * .18 + up * .03 + f * .05])
        halos = [(hit, .050, (1, .86, .62), .75)]
        rp = P(lean=-20, nk=-26, nth=98, nkn=52, fth=72, fkn=66); r.pose(rp, (R0.x, R0.y), RY, rz=R0.z); J = r.J; r.pose(rp, (R0.x, R0.y), RY, rz=R0.z, nh=V(J['hip']).lerp(V(J['neck']), .45) + fr * .15, fh=V(J['fs']) + V((-.32, -.14, .25))); F = V(r.J['fh']); d_ = (hd + up * .02 - F).normalized(); Limb(2, MATS['budF'], c, r.hand['f'].pass_index).put([F, F + d_ * .135], .021)   # he points at him
    else:
        N0 = V((.17, -.62, .435)); nn = (.10, .17, 1); nf = (-.10, -1, .17); stand(c, .17, -.64); guitar(c, 'new')(*hold(N0, nn, nf)); light('SPOT', (.55, -2.3, 2.3), N0 + V((0, 0, .1)), 60, (1, .80, .55), .05, c, 26, .6)
        rp = P(lean=-20, nk=-4, nth=80, nkn=66, fth=70, fkn=60); r.pose(rp, (R0.x, R0.y), RY, rz=R0.z, nh=R0 + V((.27, .30, -.04)), fh=spot(N0, nn, nf, (.72, 0, -.05)))
    A = dict(cam=((-.10, -8.2, 1.35), (-.03, 0, 1.10), 22.5), halos=halos, hit=(hit, lash, a, n)) if snap else dict(cam=((.05, -6.4, 1.05), (.02, 0, 1.02), 27.5), halos=halos)
    return A, dict(h=h, r=r)
def impact(path, hit, lash, a, n):
    """what the eye needs at picture 0: the path the string flew (fading fan) and a short star where it cut his cheek"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; q = 2; px = lambda p: V((proj(p)[0] * W * q, proj(p)[1] * H * q)); L = [px(p) for p in lash]; A, N = px(a), px(n); u = W * q / 1080
    def cr(P, m=14): P = [P[0]] + P + [P[-1]]; return [.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3) for i in range(1, len(P) - 2) for t in [k / m for k in range(m)]] + [P[-1]]
    ov = Image.new('RGBA', (W * q, H * q), (255, 240, 205, 0)); d = ImageDraw.Draw(ov); C = cr(L[:5])
    for g in range(9): k = (g + 1) / 10; d.line([tuple((A.lerp(N, j / len(C))).lerp(p, k ** .7)) for j, p in enumerate(C)], fill=(255, 240, 205, int(8 + 95 * k ** 2)), width=int(5 * u))
    h = px(hit); rn = random.Random(4)
    for i in range(11):
        t = 2 * math.pi * (i + rn.uniform(-.2, .2)) / 11; v = V((math.cos(t), math.sin(t))); r0, r1 = 40 * u, (62 + 52 * (i % 2)) * u; w = V((-v.y, v.x)) * 7 * u; d.polygon([tuple(h + v * r0 + w), tuple(h + v * r0 - w), tuple(h + v * r1)], fill=(255, 250, 235, 245))
    w = V((.80, .60)); v = V((-.60, .80)); [d.polygon([tuple(h - w * 44 * u), tuple(h + v * z * u), tuple(h + w * 44 * u), tuple(h - v * z * u)], fill=c_) for c_, z in (((110, 8, 10, 255), 8), ((215, 26, 22, 255), 4.5))]
    ov = ov.resize((W, H), Image.LANCZOS); im.paste(ov, (0, 0), ov); im.save(path)
def caption(path, s, x, y, z=60):
    from PIL import Image, ImageDraw
    im = Image.open(path).convert('RGB'); W = im.width; d = ImageDraw.Draw(im); d.multiline_text((x * W, y * im.height), s, font=rich.F_('MontserratXB.ttf', int(z * W / 720)), fill=(255, 255, 255), stroke_width=max(2, int(6 * W / 720)), stroke_fill=(8, 8, 12), anchor='mm', align='center', spacing=int(8 * W / 720)); im.save(path)
if __name__ == '__main__':
    out, mode = sys.argv[1:3]; W, H_, spp = [int(q) for q in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 960, 16); cam = setup(W, H_, 1, spp); A, _ = scene(coll('b'), mode); loc, tgt, fov = A['cam']; look(cam, V(loc), V(tgt), fov); k = W / 540
    shoot(out, ink=3 if k <= 1 else 7, inkz=9, thin=3); air(out, halos=A['halos'], sat=1.05, top=.75, gain=1.2, blur=.3, focus=30)
    if mode == 'snap': impact(out, *A['hit'])
    if 'nocap' not in sys.argv: caption(out, *(('GIVE UP, BRO.', .70, .415, 34) if mode == 'snap' else ("I'M STARTING TOMORROW.", .60, .375, 32)))
