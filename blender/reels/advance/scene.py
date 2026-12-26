"""ADVANCE, a king's last stand. Only the pictures of the first 5 seconds so far (story v5, not animated).
stills: python3 scene.py --times 0.2,1.2,2.4,3.6,4.6 --rs 2 --spp 24 --out /tmp/s
One place for all of them. The enemy stands at +y, arrows come from up there on the right. Blue + gold = ours, black = them."""
import sys, os
sys.path.insert(0, os.environ.get('KIT') or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ('../tools', '../../tools')) if os.path.isdir(p)))
from reelkit import *
from rich import *
from warkit import *
from bloodkit import Cut
BLUE, STEEL = (.035, .13, .62), (.50, .53, .58)
AR = V((.62, .50, .72)).normalized()   # where the arrows come from
PICS = (.7, 1.9, 3.0, 4.2)             # seconds at which picture 2, 3, 4, 5 begins
def s_field(c, cam):
    gold = metal('gold', (1., .62, .10), .24, .05); steel = metal('steel', STEEL, .34, .25); iron = metal('iron', (.06, .06, .07), .4, .2); blue = cloth('blueC', BLUE); red = cloth('redC', (.42, .015, .02)); fur = cloth('fur', (.86, .82, .74)); woodm = wood('woodA', (.34, .19, .09)); feath = mat('feather', (.92, .90, .84)); blk = mat('foe', (.012, .010, .013), 0, .85); foered = mat('foered', (.40, .012, .012), .05); blood = gloss('bloodm', (.36, .006, .008), .2); jewel = gloss('jewel', (.75, .01, .03), .1); leath = mat('leather', (.12, .06, .03))
    redsky(); field(c, mud('mudA', puddle=.68)); flagm = alpha(picture('flagp', flagpic(), .85))
    key = light('SUN', (14, 10, 9), (0, 0, 0), 3.4, (1, .60, .34), .03, c); front = light('AREA', (-3.4, -6.5, 5.0), (0, 0, 1.1), 420, (1, .90, .84), 3., c)
    # ---- people
    tun = dict(tee=tuple(x * 1.3 for x in BLUE), skirt=tuple(x * 1.0 for x in BLUE), shoes=(.16, .08, .04), emit=.05)
    king = Actor('hero', c, sc=1.10, **tun); kcl = Cloak(c, blue, fur=fur); crown = obj(crownmesh(gold, jewel=jewel), c, idx=fid()); belt = Limb(9, leath, c, fid()); sword = obj(swordmesh(mat('blade', (.74, .77, .83), .10, .35), gold, leath), c, idx=fid())
    boy = Actor('boy', c, sc=.66, far=(.72, .72, .74), **tun); bh = helmet(c, steel, fid()); flag = Flag(c, flagm, woodm, 1.9, 1.3)
    mt = dict(tun, tee=(.09, .17, .38), skirt=(.07, .13, .30)); men = [Actor('m%d' % i, c, sc=1., far=(.62, .62, .66), **mt) for i in range(7)]; hel = [helmet(c, steel, fid()) for _ in men]; sh = [obj(shieldmesh(blue, gold, steel), c, idx=fid()) for _ in range(3)]; sp = [Limb(2, woodm, c, fid()) for _ in range(2)]
    for f in [king, boy] + men: f.skirt.pass_index = f.tee.pass_index; f.skirt.data.materials[0] = f.tee.data.materials[0]   # one tunic, no torn seam at the hips
    crb, crt = crown.pass_index, nid(); swb, swt = sword.pass_index, nid(); am = arrowmesh(woodm, feath, iron); air_ = arrowmesh(blk, blk, blk, r=.010); stuck = [obj(am, c, idx=999) for _ in range(60)]; fly = [obj(air_, c, idx=999) for _ in range(150)]; big = obj(arrowmesh(woodm, feath, iron, L=.86, r=.0105), c, idx=fid()); shard = [obj(crownmesh(gold), c, s=.05, idx=999) for _ in range(9)]
    pool_ = [Limb(2, blood, c, 999) for _ in range(6)]
    # ---- the army on the hill, hidden in the smoke until picture 4
    host = coll('host'); mats = [blk, foered, mat('foeiron', (.05, .045, .05), 0, .5)]; rn = random.Random(11); kinds = []
    for i in range(8): pz = ('stand', 'step', 'stamp', 'step')[i % 4]; kinds.append(join(horse(pz, 8) + rider(True, i % 4 == 1, .05, False, True, 0, i), 'rd%d' % i, mats))
    y = 18.
    while y < 175:
        half = 3 + y * .34; x = -half + rn.uniform(0, 1.5); gap = 1.75 + (y - 18) * .008
        while x < half: yy = y + rn.uniform(-.7, .7); obj(rn.choice(kinds), host, (x, yy, rise(yy, x) - .02), -math.pi / 2 + rn.uniform(-.42, .42), 1.12 * rn.uniform(.95, 1.06), 999); x += gap * rn.uniform(.85, 1.2)
        y += 3.0 + (y - 18) * .045
    # ---- their king
    foe = obj(join(horse('step', 18) + rider(False, crown=True, arm=-.0, helm=False) + [cape((-.10, 0, 2.20), .5, 1.25, .55, 2)], 'foeking', mats), c, idx=fid()); fcr = obj(crownmesh(mats[2], 7, .165, .10, .20), c, idx=fid()); fsw = obj(swordmesh(steel, mats[2], blk, 1.25), c, idx=fid())
    ALL = lambda f: [o for o in c.objects if o.get('own') == f.name]
    def own(f, *more):
        for k in ('head', 'tee', 'skirt'):
            q = getattr(f, k); q and q.__setitem__('own', f.name)
        for L in [f.neck, f.trunk, *f.arm.values(), *f.leg.values(), *f.foot.values(), *f.sole.values(), *f.slv.values()]: L.o['own'] = f.name
        for o in list(f.hand.values()) + list(f.strp.values()) + list(more): o['own'] = f.name
    own(king, kcl.o, kcl.fur.o, belt.o, sword); own(boy, bh, flag.o, flag.p.o, flag.tip); [own(m, h) for m, h in zip(men, hel)]
    def show(f, on): [setattr(o, 'hide_render', not on) for o in ALL(f)]
    def kingly(J, yaw, wind, t, look_=1):
        """cloak, fur, belt"""
        f = V((math.cos(yaw), math.sin(yaw), 0)); u = (J['head'] - J['neck']).normalized(); H = J['head']; kcl.put(J, yaw, wind, t, L=1.36, sc=1.10)
        hip, nk = J['hip'], J['neck']; ax = (nk - hip).normalized(); s2 = f.cross(ax).normalized(); belt.put([hip + ax * .10 + (f * math.cos(a) * .125 + s2 * math.sin(a) * .148) for a in np.linspace(0, 2 * math.pi, 9)], .020)
    def hold(o, hand, d, view=(0, 1, 0)):
        """sword in a fist, the flat of the blade towards the lens (edge-on it reads as a stick)"""
        z = V(d).normalized(); x = V(view).cross(z).normalized(); o.matrix_world = Matrix.Translation(hand) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    def lying(m, h, x, y, yaw, back=False, arm=70):
        """a man on the ground, on his belly or on his back"""
        s = -1 if back else 1; J = m.pose(P(lean=86 * s, nk=6 * s, nth=-84 * s, nkn=8 if not back else 0, fth=-80 * s, fkn=16 if not back else 0, nsh=(arm - 10) * s, fsh=(arm - 24) * s, nel=6, fel=24), (x, y), yaw, rz=.10, breath=0); on_head(h, J, .97, up=.0, k=.98); return J
    def shield(o, p, n): o.matrix_world = Matrix.Translation(p) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    def volley(cx, y0, y1, n, seed, w=4., z0=1.8, z1=8., s=1.):
        r = random.Random(seed)
        for i, o in enumerate(fly):
            o.hide_render = i >= n
            if i < n: yy = y0 + (y1 - y0) * r.random() ** .8; k = 1 + (yy - y0) / 9; aim(o, (cx + r.uniform(-w, w) * k, yy, r.uniform(z0, z1) * k), AR + V((r.uniform(-.04, .04),) * 3), s * 1.25)
    def ground(n, seed, zone, skip=()):
        r = random.Random(seed)
        for i, o in enumerate(stuck):
            o.hide_render = i >= n
            if i >= n: continue
            for _ in range(30):
                x, yy = r.uniform(*zone[:2]), r.uniform(*zone[2:])
                if all((x - a) ** 2 + (yy - b) ** 2 > q * q for a, b, q in skip): break
            aim(o, (x, yy, -.10), AR + V((r.uniform(-.16, .16), r.uniform(-.16, .16), .1)), 1.05)
    def hit(o, p, d=AR, deep=.10): o.hide_render = False; d = V(d).normalized(); aim(o, V(p) - d * deep, d, 1.0)
    def upd(t, a):
        n = 1 + sum(t >= q for q in PICS); cam_ = None; caps = []; host.hide_render = n < 4; [setattr(o, 'hide_render', n < 5) for o in (foe, fcr, fsw)]; big.hide_render = n != 1; [setattr(o, 'hide_render', n != 1) for o in shard]; [setattr(o, 'hide_render', True) for o in sh]; [setattr(L.o, 'hide_render', True) for L in pool_ + sp]; figs = dict(hero=king); ground(0, 1, (0, 1, 0, 1)); show(king, True); show(boy, n > 1); [show(m, False) for m in men]; crown.hide_render = False; crown.pass_index = crb if n == 1 else crt; sword.pass_index = swb if n == 1 else swt
        kw = dict(key=3.4, fr=420); sm = []; hz = dict(near=6., reach=26.)
        if n == 1:   # the arrow takes the crown off his head
            yaw = -.52; J = king.pose(P(lean=-7, nk=-13, nsh=20, nel=30, fsh=-12, fel=16), (0, 0), yaw, nh=(.30, -.42, 1.10), fh=(-.25, .32, 1.02)); kingly(J, yaw, (-.55, .15, .12), t); hold(sword, J['nh'], (.25, -.2, -1)); H = J['head']
            C = H + V((-.13, -.02, .30)); crown.matrix_world = Matrix.Translation(C) @ Euler((-.20, -.62, .35)).to_matrix().to_4x4() @ Matrix.Scale(1.22, 4); aim(big, C + V((-.30, -.10, .035)), (.95, .16, .34), 1.0)
            r = random.Random(5)
            for o in shard: q = C + V((r.uniform(-.30, .22), r.uniform(-.2, .1), r.uniform(-.10, .26))); o.location = q; o.rotation_euler = [r.uniform(0, 6) for _ in range(3)]
            volley(.6, 7, 26, 60, 2, 3.4, .6, 4.2); cam_ = ((.20, -3.55, 1.60), (-.02, 0, 1.72), 33); kw = dict(key=4.2, fr=150); sm = [(.3, .38, .6, .11, 16, (128, 42, 32), .9), (.85, .42, .5, .12, 18, (150, 54, 34), .9), (.5, .92, .9, .22, 5, (190, 70, 38), .5)]
        elif n == 2:   # everything is being lost, one wide look
            ground(34, 6, (-3.4, 3.4, -2.6, 10.), [(.3, 0, .7), (-.9, -.6, .6), (.75, -1.9, .6), (-1.2, -1.6, .8), (1.5, .3, .6)]); yaw = -.45; J = king.pose(P(lean=5, nk=10, nsh=24, nel=20, fsh=-22, fel=14, nth=13, nkn=6, fth=-13, fkn=4), (.30, 0), yaw, nh=(.60, -.42, .96), fh=(-.09, .30, .98)); kingly(J, yaw, (-.60, .1, .16), t); hold(sword, J['nh'], (.16, -.05, -1)); crown.matrix_world = Matrix.Translation((.72, -1.95, .085)) @ Euler((.42, .52, .3)).to_matrix().to_4x4() @ Matrix.Scale(1.25, 4)
            B = boy.pose(P(lean=-4, nk=-6, nth=6, fth=-6), (-.92, -.55), -.35, nh=(-.73, -.80, .74), fh=(-.70, -.66, .92)); on_head(bh, B, .66, up=.012, k=1.74, tilt=(0, .12)); flag.put((-.76, -.78, .0), (-.64, -.60, 3.15), (-1, .12, 0), t)
            m = men; [show(q, True) for q in m[:6]]
            Q = m[0].pose(P(lean=-34, nk=-26, nsh=128, nel=14, fsh=88, fel=26, nth=44, nkn=30, fth=6, fkn=40), (1.42, -.25), -.20, rz=.70, breath=0); on_head(hel[0], Q, 1., up=.03, k=1.05); hit(stuck[59], Q['neck'].lerp(Q['hip'], .34) + V((.10, -.09, .02)), (.80, -.12, .58), .05)   # hit in the chest, thrown backwards
            Q = lying(m[2], hel[2], -1.45, -2.5, .08); hit(stuck[57], (-1.15, -2.48, .20)); hit(stuck[56], (-1.35, -2.46, .18), AR + V((.1, 0, .1)))
            Q = lying(m[3], hel[3], -1.9, 2.6, .25, True); hit(stuck[55], Q['neck'].lerp(Q['hip'], .4) + V((0, 0, .1)))
            [show(q, False) for q in (m[1], m[4])]; lying(m[5], hel[5], 2.35, -2.2, math.pi - .06); hit(stuck[52], (2.0, -2.2, .2)); hit(stuck[51], (1.8, -2.18, .2)); volley(.4, 1.0, 34, 135, 4, 2.7, 2.7, 6.4); cam_ = ((.05, -10.5, 1.75), (.05, 0, 1.95), 37); sm = [(.25, .37, .6, .10, 24, (128, 42, 32), .92), (.82, .40, .5, .12, 22, (150, 54, 34), .92), (.5, .52, .9, .08, 20, (226, 92, 44), .6)]; figs.update(boy=boy, **{'m%d' % i: q for i, q in enumerate(m[:6]) if i not in (1, 4)})
        elif n == 3:   # one man is the shield of the boy
            ground(24, 9, (-2.4, 2.6, -1.1, 8.), [(-.4, 0, 1.), (.4, 0, 1.)]); king.pose(P(), (0, -30), 0); show(king, False); crown.hide_render = True
            B = boy.pose(P(lean=16, nk=16, nth=30, nkn=112, fth=12, fkn=100), (-.42, 0), .12, rz=.27, nh=(-.62, -.16, .50), fh=(-.60, .12, .62)); on_head(bh, B, .66, up=.012, k=1.74, tilt=(0, .16)); flag.put((-.72, -.10, .0), (-.26, .45, 2.55), (-.80, .60, 0), t); m = men[0]; show(m, True)
            Q = m.pose(P(lean=50, nk=18, nth=52, nkn=62, fth=-14, fkn=36), (.42, .02), math.pi, nh=(-.42, -.26, .56), fh=(-.44, .24, .74), breath=0); on_head(hel[0], Q, 1., up=.03, k=1.05, tilt=(0, 0)); ax = (Q['hip'] - Q['neck']); bk = V((.55, 0, .83))
            for i, (k, yy, dx) in enumerate(((.02, -.06, .05), (.24, .06, -.05), (.44, -.04, .10), (.66, .05, 0.), (.86, -.05, .12))): hit(stuck[59 - i], Q['neck'] + ax * k + bk * .10 + V((0, yy, 0)), AR + V((dx + .10, -.42 + yy, .08)), .10)
            volley(.5, 3, 30, 95, 7, 2.6, 1.6, 6.); cam_ = ((-.05, -5.3, 1.05), (-.05, 0, 1.15), 35); sm = [(.3, .36, .6, .10, 20, (128, 42, 32), .9), (.85, .38, .5, .12, 18, (150, 54, 34), .92), (.5, .52, .9, .08, 16, (226, 92, 44), .6)]; figs = dict(boy=boy, m0=m); kw = dict(key=3.6, fr=230)
        else:   # the smoke opens: horsemen up to the horizon; then their king rides out of them
            yaw = math.pi / 2 - .10; x0 = -.10; bx = x0 - (.80 if n == 4 else .92); ground(26, 12, (-3.4, 3.4, -1.4, 9.), [(x0, 0, .7), (bx, 0, .6), (.5, -1.7, .5)]); J = king.pose(P(lean=2, nk=2, nsh=10, nel=8, fsh=-10, fel=8, nth=6, nkn=2, fth=-6, fkn=2), (x0, 0), yaw, nh=(x0 - .36, -.05, .92), fh=(x0 + .36, -.08, .92)); kingly(J, yaw, (-.42, -.25, .10), t); hold(sword, J['fh'], (.28, -.05, -.9)); crown.matrix_world = Matrix.Translation((.50, -1.5 if n == 4 else -.95, .085)) @ Euler((.42, .52, .3)).to_matrix().to_4x4() @ Matrix.Scale(1.25, 4)
            B = boy.pose(P(lean=0, nk=-4, nth=4, fth=-4), (bx, -.12), yaw, nh=(bx + .30, .06, .76), fh=(bx + .28, .10, .95)); on_head(bh, B, .66, up=.012, k=1.74); flag.put((bx + .34, .08, 0), (bx + .26, .10, 2.55), (-1, -.45, 0), t); m = men
            [show(q, True) for q in m[2:4]]; lying(m[2], hel[2], -1.45, 1.1, .5); lying(m[3], hel[3], 1.9, 2.2, math.pi + .3); hit(stuck[59], (-1.2, 1.15, .2)); hit(stuck[58], (1.65, 2.2, .2)); volley(0, 1, 2, 0, 1); figs.update(boy=boy)
            if n == 4: cam_ = ((.0, -7.2, 3.3), (.0, 9, 3.1), 44); sm = [(-.04, .44, .26, .15, 9, (150, 54, 34), .85), (1.04, .46, .26, .15, 9, (150, 54, 34), .85)]; hz = dict(near=14., reach=62., top=.90); kw = dict(key=3.4, fr=300)
            else:
                F = (1.35, 4.5, 0); yw = -math.pi / 2 - .55; s = 1.36; foe.location = F; foe.rotation_euler = (0, 0, yw); foe.scale = (s,) * 3; M = Matrix.Translation(F) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Scale(s, 4); fcr.matrix_world = M @ Matrix.Translation((-.02, 0, 2.60)); fsw.matrix_world = M @ Matrix.Translation((.36, .22, 1.86)) @ Euler((.30, .55, 0)).to_matrix().to_4x4()
                cam_ = ((-.05, -6.7, 1.0), (.02, 6, 2.35), 41); sm = [(.5, .60, .9, .10, 15, (226, 92, 44), .6)]; hz = dict(near=8., reach=48., top=.90); kw = dict(key=3.4, fr=300); caps = [('KNEEL.', (.5, .11), 2.5)]
        key.data.energy = kw['key']; front.data.energy = kw['fr']
        return dict(cam=cam_, sub=n, caps=caps, figs=figs, pre=[lambda p: haze(p, t, smoke=sm, **hz)], air=dict(focus=9e3, blur=0, top=.78, sat=1.10))
    return upd
R = Reel(__file__, {'field': s_field})
if __name__ == '__main__': R.main()
