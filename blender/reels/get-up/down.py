"""GET UP! 0:23-0:32.5 and 0:37-0:43 as stills (28 Dec 2026). python3 down.py SHOT OUT.png [--spp 12] [--rs 1]
count   0:23  he lies on dad's spot, arm under the ropes, referee counts
nose    0:24.5 close: blood from the nose, the empty glove hand
echo    0:26  same spot, warm: young mom (black hair) and the little boy scream at him
turn    0:30  the boy fades, the light goes cold (echo and real laid over each other)
real    0:30.5 same mom, same pose, same camera: grey, soaked, cold hard light
fist    0:31.5 the glove closes and pushes off the canvas
knees   0:37.5 on his knees in front of mom, the giant flat on dad's spot
hand    0:39  glove off, his bare hand in both of hers
hug     0:41  I CAME BACK.
Hero, moms and ropes keep ONE world place through count, nose, echo, real, fist: only hair and light change."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../dad-calling-end')]
from look import *      # shared people and colours (thread "Write the boxing mom reel")
import ring as RG
from bloodkit import _ico
from handkit import Grip
A_ = sys.argv; SHOT = A_[1]; OUT = os.path.abspath(A_[2]); opt = lambda k, d: type(d)(A_[A_.index(k) + 1]) if k in A_ else d
SPP, RS = opt('--spp', 14), opt('--rs', 1)
GLV = RED_GLOVE; WHITE_ = (.80, .79, .78)
SON, BOY = {**SON, 'far': WHITE_}, {**BOY, 'far': WHITE_}
STEP = .13                                   # what mom and boy stand on: heads come between the ropes
HX, HY, HYAW = .10, YB - .50, 72 * D          # his neck on the canvas, body runs away from the ropes: dad's spot
MX, MY = .20, YB + .42
class Locks:
    """loose hair that frames a blank face, so its colour reads from the front. wet = thin strands stuck down, drops at the ends"""
    def __init__(s, c, col, sc, wet=False):
        s.c, s.sc, s.wet = c, sc, wet; m = gloss('lk%s' % (wet,), col, .12 if wet else .45, .05, var=.25); i = fid(); s.cap = new(ball(), m, c, i); s.f = [new(ball(), m, c, i) for _ in range(2)]; n = 9 if wet else 7; s.l = [[Limb(5, m, c, i) for _ in range(n)] for _ in range(2)]; s.dm = gloss('drp', (.7, .85, 1), .05, .15); s.d = [new(ball(), s.dm, c, 999) for _ in range(12)] if wet else []
    def put(s, J, yaw, sway=0.):
        q = s.sc; H = J['head']; u = (H - J['neck']).normalized(); f = V((math.cos(yaw), math.sin(yaw), 0)); f = (f - u * f.dot(u)).normalized(); r = u.cross(f); R = .155 * q; rn = random.Random(5)
        s.cap.matrix_world = Matrix.Translation(H - f * .045 * q + u * .030 * q) @ Matrix((f, r, u)).transposed().to_4x4() @ Matrix.Diagonal((R * 1.06, R * 1.13, R * 1.10, 1))
        for sd, o in zip((-1, 1), s.f): o.matrix_world = Matrix.Translation(H + f * .055 * q + r * sd * .075 * q + u * .115 * q) @ Matrix((f, (r * .8 - u * .6 * sd).normalized(), (u * .8 + r * .6 * sd).normalized())).transposed().to_4x4() @ Matrix.Diagonal((R * .62, R * .72, R * .30, 1))
        k = 0; dn = V((0, 0, -1))
        for sd, L in zip((-1, 1), s.l):
            for j, l in enumerate(L):
                w = j / (len(L) - 1); a = H + r * sd * R * (1.02 - .1 * w) + f * R * (.30 - 1.15 * w) + u * R * .45; ln = (.40 if s.wet else .36) * q * rn.uniform(.85, 1.1); o = r * sd * (.012 if s.wet else .055) * q; e = rn.uniform(-.02, .02)
                P_ = [a, a + dn * ln * .3 + o * .9, a + dn * ln * .58 + o * .8 + r * e, a + dn * ln * .82 + o * .5 + f * .02 + r * e, a + dn * ln + o * (.1 if s.wet else -.1) + f * .03]; l.put(P_, (.013 if s.wet else .030) * q)
                if s.wet and k < 12 and j % 3 == 0: d = s.d[k]; d.matrix_world = Matrix.Translation(P_[-1] + dn * rn.uniform(.02, .16)) @ Matrix.Diagonal((.006, .006, .012, 1)); k += 1
        for d in s.d[k:]: d.matrix_world = Matrix.Translation((0, 0, -30))
def blood_mats(): return gloss('bloodw', (.42, .006, .012), .08, .02), gloss('bloodf', (.24, .006, .010), .14, .0)
def pool(c, spots):
    m = blood_mats()[1]; rn = random.Random(3)
    for x, y, r in spots:
        n = 40; ph = [rn.uniform(0, 6.3) for _ in range(4)]; P_ = [(x + math.cos(a) * r * (1 + .10 * math.sin(2 * a + ph[0]) + .08 * math.sin(3 * a + ph[1]) + .05 * math.sin(5 * a + ph[2])), y + .8 * math.sin(a) * r * (1 + .1 * math.sin(3 * a + ph[3])), RH + .005) for a in [2 * PI * i / n for i in range(n)]]
        me = bpy.data.meshes.new('pool'); me.from_pydata(P_, [], [tuple(range(n))]); me.materials.append(m); o = bpy.data.objects.new('pool', me); o.pass_index = 999; c.objects.link(o)
def nose(c, H, face, down, side, long=1.0):
    """blood on a blank head: starts where a nose is, runs over the skin the way gravity pulls"""
    m = blood_mats()[0]; R = .1545; n = V(face).normalized(); g = V(down); g = (g - n * g.dot(n)).normalized(); t = n.cross(g)
    for q, w, l in ((-.10, .0105, .9 * long), (.10, .0085, .62 * long)):
        L = Limb(7, m, c, 999); L.put([V(H) + (n * math.cos(l * i / 6 * 1.5) + g * math.sin(l * i / 6 * 1.5) + t * (q + .04 * math.sin(i * 1.3))).normalized() * R for i in range(7)], w)
    o = new(ball(), m, c, 999); o.matrix_world = Matrix.Translation(V(H) + n * R) @ Matrix((n, t, g)).transposed().to_4x4() @ Matrix.Diagonal((.006, .030, .016, 1))
def cut_brow(c, H, face, up):
    m = blood_mats()[0]; n = V(face).normalized(); u = V(up); u = (u - n * u.dot(n)).normalized(); t = n.cross(u); p = (n + u * .55 + t * .45).normalized(); L = Limb(3, m, c, 999); L.put([V(H) + (p + t * q - u * abs(q) * .4).normalized() * .1545 for q in (-.16, 0, .16)], .008); L = Limb(6, m, c, 999); L.put([V(H) + (p - u * .22 * i + t * .05 * math.sin(i)).normalized() * .1545 for i in range(6)], .006)
def down(c, lift=0., fist=False):
    """face turned to the lens, near arm folded under him, far arm out under the bottom rope"""
    h = Actor('hero', c, **SON); f = V((math.cos(HYAW), math.sin(HYAW), 0)); r = V((-f.y, f.x, 0)); hip = V((HX, HY, 0)) - f * .52
    hand = V((HX, HY, RH + .085)) + f * .34 + r * -.36; near = V((HX, HY, RH + .085)) + r * .36 - f * .16
    if fist: hand = V((HX, HY, RH + .10)) + f * .40 - r * .14
    J = h.pose(P(lean=88 - 30 * lift, nk=6 - 30 * lift, nth=-84, nkn=10, fth=-88, fkn=4, ntoe=-70, ftoe=-70), (hip.x, hip.y), HYAW, rz=RH + .125 + .02 * lift, nh=tuple(near), fh=tuple(hand), breath=0)
    # which hand is which depends on the camera side: glove both
    G_ = [Glove(c, GLV, 'glR') for _ in range(2)]
    for g, k in zip(G_, 'nf'): h.hand[k].hide_render = True; g.put(J[k + 'h'], J[k + 'e'], up=(0, 0, 1))
    return h, J, f, r
def ropes_ring(c):
    rs = RG.ring_set(c); me, base, right, fr, corners = rs
    for k in range(3): RG.put_rope(right[k], k, .5, 0, 0, 0)
    return rs
def people(c, n=3, dark=.45, up_=4, yaw=-PI / 2, y0=3.75, xs=11):
    rn = random.Random(9); i = 0
    for y in [y0 + .6 * k for k in range(n)]:
        for k in range(xs): i += 1; RG.fan(c, (k - (xs - 1) / 2) * .6 + rn.uniform(-.1, .1), y, i, rn, yaw, i % up_ == 0, dark, z=.16 * (y - y0))
def back(c, col, col2, seed=2, bok=None, e=1.):
    rbox((0, 8.5, 3), (16, .05, 9), mat('bk', col, 1.0, 1), c, idx=60, r=0); q = Batch(c, 999); rn = random.Random(seed)
    for i in range(34): x, z = rn.uniform(-5, 5), rn.uniform(2.4, 6.5); q.tube((x, 8.4, z), (x, 8.39, z), rn.uniform(.05, .17), gloss('bok%d' % (i % 3), tuple(v * (.6 + .3 * (i % 3)) for v in col2), 1, e), 20)
    q.done()
def mother(c, old, x=MX, y=MY, z=STEP, pose='scream', yaw=-PI / 2):
    dr = tuple(v * .5 for v in MOM['dress']) if old else MOM['dress']
    m = Actor('mom', c, sc=.98, dress=dr, shoes=(.2, .1, .08), emit=.03, far=(.80, .79, .78)); lk = Locks(c, (.33, .34, .37) if old else (.008, .006, .008), .98, old)
    if pose == 'scream':
        rz = z + .835; H = V((x, y, 0))
        J = m.pose(P(lean=17, nk=6, nth=4, nkn=8, fth=2, fkn=6), (x, y), yaw, rz=rz, nh=(x - .16, y - .30, z + 1.33), fh=(x + .16, y - .30, z + 1.33), breath=0)
        hd = J['head']; J = m.pose(P(lean=17, nk=6, nth=4, nkn=8, fth=2, fkn=6), (x, y), yaw, rz=rz, nh=(hd.x - .155, hd.y - .15, hd.z - .085), fh=(hd.x + .155, hd.y - .15, hd.z - .085), breath=0)
    lk.put(J, yaw); return m, lk, J
def rain_on(path, k=.5, seed=4):
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W_, H_ = im.size; L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L); rn = random.Random(seed)
    for i in range(150): x, y = rn.uniform(0, W_), rn.uniform(-.1, 1) * H_; l = rn.uniform(.02, .07) * H_; d.line((x, y, x - l * .10, y + l), fill=int(rn.uniform(60, 190) * k), width=max(1, W_ // 540))
    im.paste((200, 220, 255), (0, 0), L.filter(ImageFilter.GaussianBlur(W_ / 1400))); im.save(path)
def words(path, T):
    """T = [(text, x, y, size as part of width, alpha, rgb)]"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.open(path).convert('RGB'); W_, H_ = im.size
    for s, x, y, z, a, col in T:
        f = ImageFont.truetype(FONT, int(z * W_)); L = Image.new('L', im.size, 0); ImageDraw.Draw(L).text((x * W_, y * H_), s, font=f, fill=int(255 * a), anchor='mm'); sh = L.filter(ImageFilter.GaussianBlur(W_ / 90)); im.paste((0, 0, 0), (0, 0), sh); im.paste((0, 0, 0), (0, int(W_ / 260)), L); im.paste(col, (0, 0), L)
    im.save(path)
W1 = (255, 250, 240)
cam = setup(540, 960, RS, SPP); S.cycles.transparent_max_bounces = 16; S.cycles.sample_clamp_indirect = 3; c = coll(SHOT); post = []; T = []; A = dict(focus=9, blur=.6, top=.55)
if SHOT in ('count', 'nose', 'echo', 'real', 'fist'):
    rs = ropes_ring(c); h, J, F, Rr = down(c, lift=.55 if SHOT == 'fist' else 0., fist=SHOT == 'fist')
    for o, a in rs[3]: o.hide_render = True
    warm = SHOT == 'echo'; eye = V((HX - .32, HY - 1.55, RH + .86))
    if SHOT in ('echo', 'real'): CAM = (eye, V((MX - .06, YB, RH + .36)), 48)
    H = J['head']
    if SHOT == 'echo':
        world((.45, .22, .08), .10); back(c, (.16, .055, .018), (1, .62, .25), e=1.4); people(c, 2, .26, 3)
        mother(c, False); b = Actor('boy', c, **BOY); bx, by = MX - .47, MY - .14; jb = b.pose(P(lean=14, nk=-2, nth=3, fth=3), (bx, by), -PI / 2 + .25, rz=.39 + .835 * .62, nh=(bx - .15, YB + .02, RH + .06), fh=(bx + .17, YB - .06, RH + .06), breath=0)
        light('SPOT', (-1.6, .6, 5.2), (MX, MY, RH + .5), 760, (1, .70, .38), .25, c, 34, .7); light('AREA', (.2, 0.2, RH + 1.9), (MX, MY, RH + .4), 22, (1, .72, .42), 1.0, c); light('AREA', (1.2, 4.6, 3.6), (MX, MY, RH + .6), 120, (1, .6, .25), 1.2, c)
        T = [('get up...', .50, .115, .115, .95, (255, 226, 180)), ('get up...', .56, .165, .080, .45, (255, 206, 150)), ('6', .88, .06, .10, .5, W1)]; A = dict(focus=2.9, blur=1.6, top=.6, sat=1.1, halos=[((MX, MY + .3, RH + .8), .7, (1, .6, .25), .22)])
    if SHOT == 'real':
        world((.10, .16, .30), .06); back(c, (.006, .010, .022), (.35, .5, .9), e=.35); people(c, 2, .16, 4)
        mother(c, True); light('SPOT', (-.9, .3, 5.4), (MX, MY - .05, RH + .5), 800, (.80, .90, 1), .05, c, 24, .25); light('AREA', (.2, .1, RH + 1.9), (MX, MY, RH + .4), 14, (.75, .87, 1), .8, c); light('AREA', (1.0, 4.4, 3.8), (MX, MY, RH + .8), 260, (.55, .75, 1), .5, c)
        post.append(lambda p: rain_on(p, .35)); T = [('GET UP!', .5, .115, .20, 1, (255, 255, 255)), ('8', .88, .045, .10, .6, W1)]; A = dict(focus=2.9, blur=1.6, top=.75, sat=.95)
    if SHOT == 'count':
        world((.10, .14, .26), .05); back(c, (.008, .010, .020), (.5, .55, .9), e=.35); people(c, 2, .14, 4)
        rx, ry = HX + .72, HY - .25; ref = Actor('ref', c, sc=1.04, tee=(1.5, 1.5, 1.5), shorts=(.03, .03, .035), pants=True, shoes=(.04, .04, .05), emit=.03, far=(.8, .8, .8)); ref_ = [new(ball(), mat('bow', (.02, .02, .025)), c, 999) for _ in range(2)]; jr = ref.pose(P(lean=26, nk=22, nth=78, nkn=88, fth=8, fkn=92), (rx, ry), PI - .15, rz=RH + .50, nh=(HX + .30, HY - .42, RH + .52), fh=(rx - .10, ry + .12, RH + 1.62), breath=0)
        light('SPOT', (-.4, -.6, 5.6), (HX, HY, RH), 1700, (1, .95, .88), .07, c, 30, .35); light('AREA', (-1.6, -.8, RH + 1.8), (HX, HY, RH), 14, (.7, .82, 1), 1.0, c)
        [at(o, jr['neck'] + V((-.075, -.03 + .05 * k, .0)), .035) for k, o in enumerate(ref_)]; CAM = (V((-1.25, -1.05, RH + 2.05)), V((HX + .10, HY - .12, RH + .30)), 50); T = [('3', .24, .13, .34, 1, (255, 255, 255))]; A = dict(focus=5, blur=1.4, top=.8)
    if SHOT == 'nose':
        world((.10, .14, .26), .05); back(c, (.008, .010, .020), (.5, .55, .9), e=.5); people(c, 2, .16, 4)
        light('SPOT', (-.4, .2, 5.0), (H.x, H.y, RH), 1300, (1, .95, .88), .07, c, 24, .4); light('AREA', (-1.4, .6, RH + .9), H, 5, (.7, .82, 1), .6, c)
        CAM = (V((H.x - 1.0, H.y - .62, RH + .30)), H + V((.02, .02, -.02)), 34); T = [('5', .5, .13, .26, .9, (255, 255, 255))]; A = dict(focus=1.75, blur=2.2, top=.8)
    if SHOT == 'fist':
        world((.10, .14, .26), .05); back(c, (.008, .010, .020), (.4, .55, 1), e=.5); people(c, 1, .14, 4); mother(c, True)
        light('SPOT', (-.9, .3, 5.4), (HX + .1, HY + .4, RH + .1), 1500, (.88, .94, 1), .05, c, 26, .3); light('AREA', (1.0, 4.4, 3.8), (MX, MY, RH + .5), 170, (.55, .75, 1), .5, c); light('AREA', (-1.3, .8, RH + .6), J['fh'], 5, (1, .85, .7), .5, c)
        g = J['fh']; CAM = (V((g.x - .95, g.y - .62, RH + .20)), V((g.x + .02, g.y, RH + .22)), 40); T = [('9', .5, .12, .28, 1, (255, 255, 255))]; A = dict(focus=1.6, blur=2.6, top=.8)
    e = V(CAM[0]); face = (e - H).normalized() * .8 + V((0, 0, .1)); fl = V((0, 0, -1)) - F * .25
    if SHOT in ('count', 'nose', 'fist', 'echo', 'real'):
        fw = (V((-.95, -.55, .32))).normalized(); nose(c, H, fw, fl, 1); cut_brow(c, H, fw, F); q = H + fw * .2; pool(c, [(q.x, q.y, .085), (q.x - .13, q.y - .06, .028), (q.x - .20, q.y + .04, .014), (q.x - .05, q.y - .16, .018)])
else:
    exec(open(os.path.join(HERE, 'after.py')).read())
look(cam, CAM[0], CAM[1], CAM[2], CAM[3] if len(CAM) > 3 else 0)
shoot(OUT, ink=5 if RS == 1 else 9, inkz=5 if RS == 1 else 9, thin=3); air(OUT, **A); [p(OUT) for p in post]
im = __import__('PIL.Image', fromlist=['x']).open(OUT); im.save(OUT.replace('.png', '_clean.png')); words(OUT, T)
