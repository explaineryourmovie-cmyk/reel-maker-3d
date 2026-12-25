"""The three memories he wipes free in the mirror, 45 pictures each in the shape of the wiped stripe (1080 x 740). m1 = he lies in the rain, m2 = the low point, m3 = the table with three full plates.
python3 scene.py --write     writes plan.json          render through the clip workflow, then: python3 scene.py --bake <folder with f*.png>   -> ../pics/mem/<1-3>_<nn>.jpg, used by s_mirror"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import scene as SC, stick_stage
from scene import *
N = 45
def band(): S = stick_stage.S; S['W'], S['H'] = 1080, 740; S.render.resolution_x, S.render.resolution_y = 1080, 740
def chat_pic():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (480, 960), (14, 26, 34)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 480, 110), fill=(30, 46, 56)); d.ellipse((24, 24, 86, 86), fill=(210, 200, 190)); d.rounded_rectangle((26, 200, 330, 310), 30, fill=(44, 58, 68)); d.rounded_rectangle((90, 350, 454, 480), 30, fill=(20, 132, 96)); d.rectangle((120, 396, 400, 424), fill=(226, 244, 236)); d.rectangle((56, 240, 280, 268), fill=(190, 204, 212)); return im
def m1(c, cam):
    """from above: he lies on the wet road and does not get up. rain falls past the lens onto him"""
    band(); world((.05, .07, .13), .26); g = wetstone('wetm', (.050, .054, .07), .47); b = Batch(c, 1); b.box((0, 0, -.05), (9, 7, .1), g); b.done(); b = Batch(c, 4); ln = paint('line', (.52, .50, .44), age=1.4); [b.box((x, 1.02, .003), (.95, .13, .004), ln, r=.001) for x in (-2.0, -.1, 1.8)]; b.done()
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',)); bl = gloss('blood', (.42, .008, .012), .16); dr = [new(ball(), bl, c, 999) for _ in range(3)]; ph = bigphone(c, picture('memchat', chat_pic(), .3, 1.6, .5), .13); MI = Mist(.06, low=(.4, .25), far=6.)
    ph((-.34, .62, .02), (-PI / 2, 0, -.5)); [slice_(c, p, a, .22, 44, (0, 0), k) for k, (p, a) in enumerate((((.42, .30, .012), 2.2), ((-1.45, -.45, .012), .4), ((.62, -.55, .012), -1.), ((1.05, .1, .012), .3)))]
    L1 = V((.9, 1.75, 2.5)); light('SPOT', tuple(L1), (-.5, 0, 0), 620, (1, .70, .40), .10, c, 74, .6); light('SPOT', (-2.4, -1.2, 2.8), (-.5, 0, .1), 210, COOL, .3, c, 50, .6); pl = light('AREA', (-.34, .62, .09), (-.34, .62, 1), 3.2, (.5, .74, 1), .2, c)
    a_ = V((-.80, .56, 0)).normalized(); sd = V((-a_.y, a_.x, 0)); hip = V((-.52, -.10, .135))
    def upd(t, a):
        s = t % 1.5; tick(s + 3); br = math.sin(s * 5.2); up = V((0, 0, 1)); nk = hip + a_ * .52 + up * (.012 + .010 * br); w = .10 * math.sin(s * 2.1 - .6); hd = nk + (a_ * .97 + sd * w).normalized() * .205 + up * .012; J = dict(hip=hip, neck=nk, head=hd)
        # arms: one flung out towards the phone, one hand on his ribs that lifts with every breath; one knee up, tipping
        S1, S2 = nk - a_ * .06 + sd * -.13, nk - a_ * .06 + sd * .13; kn = .05 * math.sin(s * 1.7)
        for k, sh, e, hn in (('n', S1, S1 + V((.16, .22, -.08)), S1 + V((.33, .42, -.10))), ('f', S2, S2 + V((-.02, -.27, -.04)), hip + a_ * .24 + up * (.115 + .014 * br))): J[k + 's'] = sh; J[k + 'e'] = e; J[k + 'h'] = hn
        for k, q, kx, fx in (('n', -.07, V((.33, -.13, .13)), V((.68, -.34, -.07))), ('f', .07, V((.20 + kn, -.30, .30)), V((.42, -.52, -.07)))): J[k + 'p'] = hip + sd * q; J[k + 'k'] = J[k + 'p'] + kx; J[k + 'f'] = J[k + 'p'] + fx; J[k + 't'] = J[k + 'f'] + V((.05, -.03, .12))
        J['nb'], J['fb'] = J['nh'], J['fh']; h.draw(J, up, sd)
        for o, (x, y, p, q) in zip(dr, ((.12, .30, .036, .021), (.25, .22, .021, .013), (.02, .42, .011, .030))): q_ = (up * .85 + a_ * y - sd * x).normalized(); o.matrix_world = Matrix.Translation(hd + q_ * .1545) @ q_.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((p, q, .004, 1))
        cm = (( -.02, -.95 + .10 * s, 2.72 - .16 * s), (.03, .0, .02), 47.); sm = Storm([(L1, (1, .72, .42), 3.4), (V((-.34, .62, .1)), (.5, .74, 1), .10)], lambda x, y: 0., n=1500, box=(-2.2, 2.2, -1.8, 1.9), slant=.16, top=5.0, near=1.25, amb=(.42, .52, .70))
        LA = [source(L1, (1, .66, .36), .55, to=(-.4, 0, 0), ang=80, reach=5)]
        return dict(cam=cm, roll=-2 + 3 * s, sub=1, air=dict(focus=9., blur=0., top=1., sat=1.05, gain=1.5), pre=[sm.depth, MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J)), lambda p: sm.paint(p, s + 3, cm[0], [(J['head'], .16), (J['neck'], .10)])], figs=dict(hero=h))
    return upd
def smoke(path, P0, t, k=1.):
    """one thin thread of smoke that rises from the cigarette, curls and tears"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    im = Image.open(path).convert('RGB'); W, H = im.size; L = Image.new('L', (W, H)); d = ImageDraw.Draw(L)
    for q in (0, 1):
        P_ = []
        for i in range(46): u = i / 45; z = u * .95; w = .012 + .10 * u ** 1.5; P_.append(proj_(V(P0) + V((w * math.sin(7 * u - t * 3.1 + q * 1.1) + .05 * u * math.sin(2.2 * u - t * 1.3 + q * 2), 0, z))))
        for i in range(45): u = i / 45; d.line((P_[i][0] * W, P_[i][1] * H, P_[i + 1][0] * W, P_[i + 1][1] * H), fill=int(150 * k * (1 - u) ** 1.2 * (.6 + .4 * math.sin(i * .7 + t * 5 + q))), width=int(2 + 15 * u))
    g = np.asarray(L.filter(ImageFilter.GaussianBlur(3.2)), np.float32)[..., None] / 255; a = np.asarray(im, np.float32); Image.fromarray(np.clip(255 - (255 - a) * (1 - g * np.array((.72, .80, .90))), 0, 255).astype(np.uint8)).save(path)
def proj_(p): return stick_stage.proj(p)
def m2(c, cam):
    """the low point, short and never cool: a dark rented room, he sits on the floor, empty bottle, cigarette, empty plate, rain on the window"""
    band(); world((.05, .08, .12), .20); setd = rich_room(c, wall=(.13, .16, .17), stripe=(.10, .125, .14), floor=(.15, .095, .065), trim=(.22, .21, .22), door=(.13, .07, .04), age=1.5, curtain=(.07, .10, .13), wains=False, win_e=.55, hall=(1, .62, .30), hall_e=.12, under=(.30, .28, .25))
    b = Batch(c); w = wood('cupb2', (.20, .115, .065), 2, worn=1.2); b.box((.86, .92, .62), (.74, .56, 1.24), w, r=.012); b.box((.50, .92, .62), (.012, .50, 1.12), wood('cupb3', (.15, .085, .05), 2, worn=1.2), r=.006); b.done()
    beer(c, (-.42, .42, 0), 1.45, 'green', level=0, seed=2); plate2(c, (-.86, .50, .004), .40); ashtray(c, (-.06, .34, .0), 4)
    b = Batch(c, 10); b.box((.0, .72, .012), (1.5, .84, .024), cloth('matt', (.20, .22, .24), (.30, .30, .30), True), r=.01); b.done()
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .5, .4); cg = grp(c, lambda: cigarette(c)); MI = Mist(.10, far=6.)
    win = light('SPOT', (-1.75, 3.9, 3.35), (-.10, .55, .25), 1500, (.55, .72, 1), .10, c, 34, .5); em = light('POINT', (0, 0, 0), None, .5, (1, .40, .10), .01, c); fl = light('AREA', (-1.6, -1.2, 1.6), (.1, .8, .4), 7, (.50, .66, .92), .9, c)
    def upd(t, a):
        s = t % 1.5; br = math.sin(s * 3.6); yaw = PI + .42; f = V((math.cos(yaw), math.sin(yaw), 0)); near = V((f.y, -f.x, 0)); near = near if near.y < 0 else -near; root = V((.30, .80, 0)); at__ = lambda a_, b_, z: tuple(root + f * a_ + near * b_ + V((0, 0, z)))
        J = h.pose(P(lean=-9 + 1.2 * br, nk=62 + 2.5 * br, nth=94, nkn=5, fth=141, fkn=126), (root.x, root.y), yaw, rz=.125, nh=at__(.16, .24, .062), fh=at__(.47, -.05, .505 + .006 * br)); W = V(J['fh']); d_ = (f * .9 + V((0, 0, -.25))).normalized(); q = d_.to_track_quat('X', 'Z').to_euler(); cg(W + d_ * .035 + V((0, 0, .02)), tuple(q)); tip = W + d_ * .19 + V((0, 0, .02)); em.location = tip + V((0, -.02, .01)); em.data.energy = .45 + .25 * math.sin(s * 5)
        cm = ((-.40 + .10 * s, -2.25 + .16 * s, .84), (-.30, .8, .435), 37.); LA = [source((-1.35, 2.9, 2.7), (.50, .70, 1), 1.0, to=(-.1, .5, .2), ang=42, reach=5.5), source(tip, (1, .4, .1), .006, reach=.8)]
        return dict(cam=cm, sub=2, air=dict(focus=9., blur=0., top=1., sat=.95, gain=2.0), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J)), lambda p: smoke(p, tip, s + 2)], figs=dict(hero=h))
    return upd
def m3(c, cam):
    u = SC.s_kid(c, cam); band()
    def upd(t, a): r = u(t, a); s = t % 1.5; r['cam'] = ((.34 - .05 * s, -5.0 + .22 * s, 1.72), (.34, 0, 1.10), 18.4); r['sub'] = 3; return r
    return upd
if __name__ == '__main__':
    D0 = os.path.dirname(os.path.abspath(__file__))
    if '--write' in sys.argv:
        json.dump(dict(bpm=118.72, beats=[round(k * .50538, 4) for k in range(10)]), open(os.path.join(D0, 'beats.json'), 'w')); json.dump({}, open(os.path.join(D0, 'gates.json'), 'w'))
        json.dump(dict(dur=4.5, max_dur=50, hero='hero', beats='beats.json', sets=[[0., 1.5, 'm1'], [1.5, 3., 'm2'], [3., 4.5, 'm3']], flashes=[], ramps=[], swings=[], hits=[], closeups=[], size=[.1, .5], montage=[], fx=False, detail=0, human={}), open(os.path.join(D0, 'plan.json'), 'w'), indent=1); sys.exit()
    if '--bake' in sys.argv:
        from PIL import Image
        src = sys.argv[sys.argv.index('--bake') + 1]; out = os.path.join(D0, '..', 'pics', 'mem'); os.makedirs(out, exist_ok=True)
        for f in range(3 * N): Image.open(os.path.join(src, 'f%05d.png' % f)).convert('RGB').save(os.path.join(out, '%d_%02d.jpg' % (f // N + 1, f % N)), quality=90)
        sys.exit()
R = Reel(__file__, dict(m1=m1, m2=m2, m3=m3), max_smear=.0)
if __name__ == '__main__': R.main()
