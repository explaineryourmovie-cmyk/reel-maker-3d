"""ADVANCE, a king's last stand. Only the pictures of the first 5 seconds so far (story v5, not animated).
stills: python3 scene.py --times 0.2,1.2,2.4,3.6,4.6 --rs 2 --spp 24 --out /tmp/s
One place for all of them. The enemy stands at +y, arrows come from up there on the right. Blue + gold = ours, black = them."""
import sys, os
sys.path.insert(0, os.environ.get('KIT') or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ('../tools', '../../tools')) if os.path.isdir(p)))
from reelkit import *
from rich import *
from warkit import *
from bloodkit import Cut
from handkit import Grip
MM = MATS
BLUE, STEEL = (.035, .13, .62), (.50, .53, .58)
AR = V((.62, .50, .72)).normalized()   # where the arrows come from
PICS = (1.17, 5., 5., 5., 7., 10., 15., 25., 31., 33., 35., 42.)       # picture 1 crown, 2 helmet, 5 the wide KNEEL., 6 they kneel and one is shot anyway, 7 the boy stands up first, 8 the charge, 9 I'M FINE., 10 the arrow goes into their king, 11 the cut, 12 the shadow, 13 all kneel for him (3 and 4 = old story, gone). Story: project memory advance-story-final
def s_field(c, cam):
    gold = metal('gold', (1., .62, .10), .24, .05); steel = metal('steel', STEEL, .34, .25); iron = metal('iron', (.06, .06, .07), .4, .2); blue = cloth('blueC', BLUE); red = cloth('redC', (.42, .015, .02)); fur = cloth('fur', (.86, .82, .74)); woodm = wood('woodA', (.34, .19, .09)); feath = mat('feather', (.92, .90, .84)); blk = mat('foe', (.012, .010, .013), 0, .85); foered = mat('foered', (.40, .012, .012), .05); blood = gloss('bloodm', (.36, .006, .008), .2); jewel = gloss('jewel', (.75, .01, .03), .1); leath = mat('leather', (.12, .06, .03))
    SUN = stormsky((.035, 1., .172), e=.92); mudm = wetmud('mudA', (.014, .0095, .0075)); field(c, mudm).location.z = -.10; n0_ = set(c.objects); churn(c, mudm); lumps = [o for o in c.objects if o not in n0_]; flagm = alpha(picture('flagp', wornflag(flagpic()), .42))
    NAVY, HIDE = (.040, .100, .43), (.80, .77, .73)
    capem = battered('capem', NAVY, rag=.42, glow=.55, dirt=.62, blood=.25); plate_ = battered('platem', (.15, .16, .185), 'steel', True, (1, 1, .52), dirt=.35, blood=.55); pad = battered('padm', (.24, .25, .285), 'steel', True, dirt=.45, blood=.75); chain = battered('chainm', (.17, .18, .21), 'mail', True, (1, 1, .52), dirt=.25, blood=.75); mail = battered('mailm', (.20, .21, .235), 'mail', dirt=.30, blood=.35); skirtm = battered('skirtm', NAVY, 'cloth', True, (1, 1, .3), rag=.55, dirt=.70, blood=.45); furm = battered('furm', (.36, .30, .235), 'fur', dirt=.45, blood=.35); skin = battered('skinm', HIDE, 'skin', dirt=.22, blood=.0); headm = battered('headm', HIDE, 'skin', True, (.155,) * 3, dirt=.40, blood=.0); handm = battered('handm', HIDE, 'skin', True, (.08,) * 3, dirt=.45, blood=.75); boots = battered('bootm', (.060, .036, .022), 'skin', dirt=.95, blood=0); wet_ = gloss('wetblood', (.34, .004, .006), .2, .05)
    litter(c, mudm, steel, woodm, battered('heapm', (.05, .075, .16), 'cloth', True, dirt=.9), clear=[(0, 0, .9), (-.9, -1.6, 1.8), (.9, -1.6, 1.4)])
    key = light('SUN', V(SUN) * 30 + V((3.5, 0, 5)), (0, 0, 0), 9., (1, .56, .25), .012, c); front = light('AREA', (-4.2, -5.5, 4.4), (0, 0, 1.2), 420, (.74, .84, 1), 2.6, c); kick = light('AREA', (3.4, 2.4, 1.9), (0, 0, 1.3), 90, (1, .42, .14), 1.2, c)
    # ---- people
    tun = dict(tee=tuple(x * 1.3 for x in BLUE), skirt=tuple(x * 1.0 for x in BLUE), shoes=(.16, .08, .04), emit=.05)
    king = Actor('hero', c, sc=1.10, **tun); kcl = Cloak(c, capem, n=60, m_=40); fur_ = Fur(c, furm); gu, gk = gridrest(kcl.o, 1.7, 1.45, 60, 40); edgeattr(kcl.o, 1 - gk); padn = obj(pauldron(pad, battered('goldworn', (.55, .34, .07), 'steel', True, dirt=.3, blood=.1)), c, idx=nid()); vam = {k: Limb(2, battered('vamb', (.085, .045, .024), 'cloth', dirt=.4, blood=.45, rough=.6), c, fid()) for k in 'nf'}; spat = Spatter(c, wet_); headwound(headm, -.92, .40, [(-.06, -.72, .120), (.30, -.12, .070)], .23); face = obj(runs(wet_, [(-.62, 1.02, 1.55), (-1.00, .92, .80), (-.25, .90, .95)]), c, idx=999); strap = Limb(6, leath, c, fid()); crown = obj(wreck(crownmesh(battered('crownm', (.95, .56, .10), 'steel', True, (.7,) * 3, dirt=.10, blood=.35), jewel=jewel)), c, idx=fid()); belt = Limb(9, leath, c, fid()); sword = obj(swordmesh(battered('bladem', (.52, .54, .60), 'steel', True, (.8,) * 3, dirt=.0, blood=.85), gold, leath), c, idx=fid())
    boy = Actor('boy', c, sc=.66, far=(.72, .72, .74), **tun); bh = helmet(c, steel, fid(), nose=True); flag = Flag(c, flagm, woodm, 1.9, 1.3)
    mt = dict(tun, tee=(.085, .085, .09), skirt=(.07, .07, .075)); men = [Actor('m%d' % i, c, sc=1., far=(.62, .62, .66), **mt) for i in range(7)]; hel = [helmet(c, steel, fid(), mail=battered('avent', (.15, .16, .18), 'mail', True, dirt=.35, blood=.3)) for _ in men]; sh = [obj(shieldmesh(battered('shcl', (.045, .10, .36), 'cloth', True, (2.,) * 3, dirt=.55, blood=.3), battered('goldworn', (.55, .34, .07), 'steel', True, dirt=.3, blood=.1), battered('helmm', (.27, .28, .31), 'steel', True, (.6,) * 3, dirt=.45, blood=.25)), c, idx=fid()) for _ in range(3)]; sp = [Limb(2, woodm, c, fid()) for _ in range(2)]
    for f in [king, boy] + men: f.skirt.pass_index = f.tee.pass_index; f.skirt.data.materials[0] = f.tee.data.materials[0]   # one tunic, no torn seam at the hips
    king.tee.data.materials[0] = chain; king.skirt.data.materials[0] = skirtm; king.skirt.pass_index = fid(); edgeattr(king.skirt, [v.co.z for v in king.skirt.data.vertices]); king.head.data.materials[0] = headm; [setattr(q.data, 'name', q.data.name) or q.data.materials.__setitem__(0, handm) for q in king.hand.values()]
    for L, m_ in [(q, skin) for q in (king.neck, king.trunk, *king.arm.values(), *king.leg.values())] + [(q, mail) for q in king.slv.values()] + [(q, boots) for q in (*king.foot.values(), *king.sole.values())]: L.o.data.materials[0] = m_
    bskin = battered('bskin', HIDE, 'skin', dirt=.45, blood=.0); bheadm = battered('bheadm', HIDE, 'skin', True, (.10,) * 3, dirt=.42, blood=0); btun = battered('btun', (.075, .17, .56), 'cloth', True, (.7, .7, .35), dirt=.60, blood=.25); bsl = battered('bsl', (.075, .17, .56), 'cloth', dirt=.6, blood=.2); helmm = battered('helmm', (.27, .28, .31), 'steel', True, (.6,) * 3, dirt=.45, blood=.25)
    boy.tee.data.materials[0] = btun; boy.skirt.data.materials[0] = btun; boy.head.data.materials[0] = bheadm; bh.data.materials[0] = helmm; [q.data.materials.__setitem__(0, bheadm) for q in boy.hand.values()]
    for L, m_ in [(q, bskin) for q in (boy.neck, boy.trunk, *boy.arm.values(), *boy.leg.values())] + [(q, bsl) for q in boy.slv.values()] + [(q, boots) for q in (*boy.foot.values(), *boy.sole.values())]: L.o.data.materials[0] = m_
    for m in men:
        m.tee.data.materials[0] = m.skirt.data.materials[0] = battered('mtun', (.075, .074, .078), 'cloth', True, (.8, .8, .4), dirt=.85, blood=.55); m.head.data.materials[0] = bheadm
        for L, m_ in [(q, bskin) for q in (m.neck, m.trunk, *m.arm.values(), *m.leg.values())] + [(q, mail) for q in m.slv.values()] + [(q, boots) for q in (*m.foot.values(), *m.sole.values())]: L.o.data.materials[0] = m_
        for q in m.hand.values(): q.data.materials[0] = bheadm
    mcm = battered('mcape', (.050, .049, .052), rag=.75, glow=.35, dirt=.85, blood=.35); mcl = [Cloak(c, mcm, n=36, m_=24) for _ in men]
    for q in mcl: gu, gk = gridrest(q.o, 1.2, .95, 36, 24); edgeattr(q.o, 1 - gk)
    for h_ in hel: h_.data.materials[0] = helmm
    for q in [q for m in men for q in m.strp.values()] + [*king.strp.values(), *boy.strp.values()]: q.scale = (0, 0, 0)
    crb, crt = crown.pass_index, nid(); swb, swt = sword.pass_index, nid(); am = arrowmesh(woodm, feath, iron); air_ = arrowmesh(blk, blk, blk, r=.010); stuck = [obj(am, c, idx=999) for _ in range(60)]; fly = [obj(air_, c, idx=999) for _ in range(150)]; big = obj(arrowmesh(woodm, feath, iron, L=.86, r=.0105), c, idx=fid()); shard = [obj(crownmesh(gold), c, s=.05, idx=999) for _ in range(9)]
    tab = Tabard(c, battered('tabm', NAVY, glow=.35, rag=.80, dirt=.75, blood=.45)); steelg = battered('greave', (.21, .22, .25), 'steel', dirt=.55, blood=.45); trimg = battered('goldworn', (.55, .34, .07), 'steel', True, dirt=.3, blood=.1); grv = {k + q: Limb(2, steelg, c, fid()) for k in 'nf' for q in 'us'}; cop = {k: obj(kneecop(pad, trimg), c, idx=fid()) for k in 'nf'}
    [sunrim(m_, SUN, k_) for m_, k_ in ((bskin, 8.), (bheadm, 9.), (btun, 4.), (MM['mtun'], 4.), (mcm, 1.6), (MM['avent'], 6.), (bsl, 6.), (helmm, 8.))]; [sunrim(m_, SUN, k_, wide=.60 if k_ > 6 else .42) for m_, k_ in [(capem, 1.6), (pad, 9.), (chain, 9.), (furm, 5.), (skin, 9.), (headm, 11.), (handm, 10.), (boots, 3.), (skirtm, 4.), (MM['tabm'], 2.5), (steelg, 9.), (MM['vamb'], 9.), (MM['bladem'], 7.)]]
    # ---- the war behind him: ours in worn blue, theirs black, fighting in the smoke
    war = coll('war'); ours = [mat('wskin', (.52, .50, .47)), battered('wcloth', (.075, .074, .078), 'cloth', True, dirt=.7, blood=.5), mat('wsteel', (.22, .23, .26), 0, .4), mat('wwood', (.09, .05, .03))]; them = [mat('fskin', (.020, .017, .020), 0, .8), mat('fcloth', (.055, .008, .008), 0, .9), mat('fsteel', (.035, .033, .038), 0, .45), mat('fwood', (.03, .018, .012))]; [sunrim(m_, SUN, 1.5, wide=.34) for m_ in ours + them]
    W_ = {(k, f): join(warrior(k, f, 3 + f), 'w%s%d' % (k, f), them if f else ours) for k in ('swing', 'lunge', 'guard', 'hit', 'run', 'dead') for f in (False, True)}
    def fighter(k, foe_, x, y, yaw, s=1., flat=0):
        i = nid(); o = obj(W_[k, foe_], war, (x, y, rise(y, x) + (.16 if flat else .02)), yaw, s, i)
        if flat: o.rotation_euler = (flat * math.pi / 2, 0, yaw)
        return o
    PI = math.pi; duel = []
    for a_ in ((('swing', 1), ('guard', 0), -2.25, 9., .0), (('lunge', 1), ('hit', 0), 2.35, 9.4, PI), (('swing', 0), ('guard', 1), -3.6, 15.5, .2), (('lunge', 1), ('guard', 0), 4.3, 15., PI)):
        (k1, f1), (k2, f2), x, y, yw = a_; up_ = .92 if y < 10 else 0; g_ = {'lunge': 1.45, 'swing': .95}[k1]; [(o_.location.__setitem__(2, o_.location.z + up_), duel.append((o_, o_.location.x)) if x > 2 and y < 10 else 0) for o_ in (fighter(k1, bool(f1), x, y, yw), fighter(k2, bool(f2), x + g_ * math.cos(yw), y + g_ * math.sin(yw) + .1, yw + PI))]
    mound(war, mudm, -1.8, 9.); mound(war, mudm, 1.7, 9.4, seed=2)
    rw = random.Random(4)
    for i in range(30): y = rw.uniform(21, 44); x = rw.uniform(-1, 1) * (1.5 + y * .26); f_ = rw.random() < .72; fighter(rw.choice(('run', 'swing', 'lunge', 'run')), f_, x, y, (-PI / 2 if f_ else PI / 2) + rw.uniform(-1.3, 1.3))
    for x, y, yw, f_, fl in ((1.75, 3.9, 2.7, 0, 1), (-2.3, 7.6, 1.2, 1, -1), (.95, 8.2, .5, 0, 1), (3.0, 8.2, 2.2, 1, 1), (-1.5, 5.6, .25, 0, 1), (.75, 5.2, 2.9, 1, -1), (2.3, 6.1, .4, 0, -1), (-.5, 6.4, 1.0, 1, 1), (-.6, 10.5, 2.9, 0, -1)): q = fighter('dead', bool(f_), x, y, yw, 1., fl); [obj(am, war, idx=999).__setattr__('matrix_world', Matrix.Translation((x + dx_, y + .1 * dx_, .22)) @ V(AR).to_track_quat('Z', 'Y').to_matrix().to_4x4()) for dx_ in (-.12, .22)]
    rids = [obj(join(horse('step', 10) + rider(True, True, .10, False, True, 0, 9 + i), 'wr%d' % i, them), war, (x, y, rise(y, x)), yw, 1.15, nid()) for i, (x, y, yw) in enumerate(((-3.4, 24., -.9), (3.9, 23., -2.2), (.6, 30., -1.4)))]
    wf = [Flag(war, alpha(picture('flagb%d' % i, wornflag(flagpic(), 5 + i, .5), .6)), woodm, 1.9, 1.25) for i in range(2)]; wf[0].put((3.05, 11.5, 0), (2.75, 11.4, 3.1), (-1, .2, 0), .3, droop=.5); wf[1].put((-2.6, 13.5, 0), (-2.95, 13.5, 3.0), (-1, .1, 0), .9, droop=.45); FIRE = [((1.00, 11.2, 1.75), .55, .24), ((1.45, 11.2, 1.60), .42, .20), ((-4.7, 13.3, 1.7), .55, .24), ((-4.2, 13.3, 1.6), .40, .2), ((-1.5, 24., .6), 1.6, .8)]
    pool_ = [Limb(2, blood, c, 999) for _ in range(6)]
    # ---- the army on the hill, hidden in the smoke until picture 4
    host = coll('host'); mats = [blk, foered, mat('foeiron', (.05, .045, .05), 0, .5)]; [sunrim(m_, SUN, k_, wide=.36) for m_, k_ in zip(mats, (1.3, 1.6, 2.2))]; rn = random.Random(11); kinds = []
    for i in range(8): pz = ('stand', 'step', 'stamp', 'step')[i % 4]; kinds.append(join(horse(pz, 8) + rider(True, i % 4 == 1, .05, False, True, 0, i), 'rd%d' % i, mats))
    y = 18.
    while y < 175:
        half = 3 + y * .34; x = -half + rn.uniform(0, 1.5); gap = 1.75 + (y - 18) * .008
        while x < half: yy = y + rn.uniform(-.7, .7); obj(rn.choice(kinds), host, (x, yy, rise(yy, x) - .02), -math.pi / 2 + rn.uniform(-.42, .42), 1.12 * rn.uniform(.95, 1.06), 999); x += gap * rn.uniform(.85, 1.2)
        y += 3.0 + (y - 18) * .045
    row6, row5 = [], []; rmat = [mat('foeR', (.016, .013, .016), 0, .7), mat('foeRr', (.30, .012, .012), .03), mat('foeRi', (.06, .055, .06), 0, .4)]; [sunrim(m_, SUN, 3.2, wide=.45) for m_ in rmat]
    for i, (x, y, yw) in enumerate(((-1.75, 15.6, -.95), (3.35, 15.7, -2.15), (-3.35, 14.6, -.75), (4.75, 14.4, -2.4), (-4.5, 12.6, -.6), (5.5, 12.4, -2.6))):   # riders on both flanks of his knoll, turned to the side so the horses read
        k_ = min(1, math.hypot(x - .8, y - 14) / 5.4); q_ = max(0, min(1, (k_ - .35) / .65)); row5.append(obj(join(horse(('stand', 'step', 'stamp')[i % 3], 12) + rider(True, i % 3 == 0, .05, False, True, 0, 20 + i), 'r5%d' % i, rmat), host, (x, y, 2.5 * (1 - q_ * q_ * (3 - 2 * q_)) - .10 * k_), yw, 1.25, nid()))
    for x, y, yw, k_ in [(-6.4, 14.6, -.5, 0), (-4.6, 13.2, -.75, 1), (-3.1, 15.6, -.35, 2), (4.9, 15.4, -2.5, 1), (6.3, 13.6, -2.75, 0), (3.6, 16.6, -2.3, 3), (-8., 15.8, -.6, 3), (8., 15.6, -2.6, 2)]: row6.append(obj(join([], 'x', rmat) if 0 else kinds[k_], host, (x, y, rise(y, x)), yw, 1.22, nid()))   # a front row of horses one can really see
    FIRE5 = [((-3.0, 10.5, .2), .8, .38), ((3.3, 11., .2), .7, .34)]; knoll5 = mound(host, mudm, .8, 14., h=2.5, r=5.4, seed=5)
    rd = random.Random(21); deadm = [(W_['dead', bool(rd.random() < .4)], rd.uniform(-1, 1) * (1.2 + .36 * y), y) for y in [rd.uniform(5.8, 13.) for _ in range(18)]] + [(W_['dead', False], -1.25, 1.0), (W_['dead', True], 1.1, .8)]
    dead5 = []
    for me_, x, y in deadm: o = obj(me_, host, (x, y, rise(y, x) + .15), 0, 1., nid()); o.rotation_euler = (rd.choice((-1, 1)) * math.pi / 2, 0, rd.uniform(0, 6.3)); y < 4 and dead5.append(o)
    # ---- their king
    foe = obj(join(horse('step', 18) + rider(False, crown=True, arm=-.0, helm=False) + [cape((-.10, 0, 2.20), .5, 1.25, .55, 2)], 'foeking', mats), c, idx=fid()); fcr = obj(crownmesh(mats[2], 7, .165, .10, .20), c, idx=fid()); fsw = obj(swordmesh(steel, mats[2], blk, 1.25), c, idx=fid())
    gripm = battered('gripm', HIDE, 'skin', dirt=.35, blood=.62); sunrim(gripm, SUN, 8., wide=.6); grips = {k: Grip('g' + k, c, gripm, r=.0235, wrap=None) for k in 'nf'}; [g_.palm.data.materials.__setitem__(0, handm) if 0 else g_.fine(True) for g_ in grips.values()]
    boylight = light('AREA', (.75, -2.2, .95), (.02, 0, 1.0), 0, (1., .86, .72), .8, c)
    broke = [o for o in c.objects if o.name.startswith('broken')]
    shot = coll('shot'); K6 = (.42, 19., 1.78); y6 = -math.pi / 2 - .80; mound(shot, mudm, K6[0], K6[1], h=1.62, r=4.2, seed=5); f6 = rider(False, crown=True, arm=-.66, helm=False); foe6 = obj(join(horse('stand', 18) + f6 + [cape((-.10, 0, 2.20), .5, 1.25, .55, 2)] + [(*sweep([(.66, -.28, 2.82, .026), (.675, -.28, 3.02, .017)], n=1, seg=8), 0)], 'foe6', mats), shot, K6, y6, 1.42, fid()); M6 = Matrix.Translation(K6) @ Matrix.Rotation(y6, 4, 'Z') @ Matrix.Scale(1.42, 4); obj(crownmesh(mats[2], 7, .165, .10, .20), shot, idx=fid()).matrix_world = M6 @ Matrix.Translation((-.02, 0, 2.60))
    bowm = join(warrior('bow', True, 4), 'bowman', them); [obj(bowm, shot, (x, y, z), yw, 1.25, nid()) for x, y, z, yw in ((2.35, 18.6, 1.42, PI + .42), (3.35, 18.2, .85, PI + .35), (-2.1, 18.4, 1.10, -.9))]
    bpy.context.view_layer.update(); shot0 = [(o, o.location.copy()) for o in shot.objects]; bpool = new(ball(), wet_, c, 999); bpool.matrix_world = Matrix.Translation((.34, 1.36, .050)) @ Matrix.Diagonal((.34, .22, .004, 1))
    ALL = lambda f: [o for o in c.objects if o.get('own') == f.name]
    def own(f, *more):
        for k in ('head', 'tee', 'skirt'):
            q = getattr(f, k); q and q.__setitem__('own', f.name)
        for L in [f.neck, f.trunk, *f.arm.values(), *f.leg.values(), *f.foot.values(), *f.sole.values(), *f.slv.values()]: L.o['own'] = f.name
        for o in list(f.hand.values()) + list(f.strp.values()) + list(more): o['own'] = f.name
    own(king, tab.o, *[q.o for q in grv.values()], *cop.values(), kcl.o, fur_.o, fur_.core.o, padn, face, *[q.o for q in vam.values()], strap.o, belt.o, sword); own(boy, bh, flag.o, flag.p.o, flag.tip); [own(m, h, k_.o) for m, h, k_ in zip(men, hel, mcl)]
    def show(f, on): [setattr(o, 'hide_render', not on) for o in ALL(f)]
    def kingly(J, yaw, wind, t, look_=1):
        """cloak, fur, belt"""
        f = V((math.cos(yaw), math.sin(yaw), 0)); hip, nk = J['hip'], J['neck']; ax = (nk - hip).normalized(); s2 = f.cross(ax).normalized(); f2 = ax.cross(s2); rr = V((f.y, -f.x, 0)); kcl.put(J, yaw, wind, t, L=1.36, sc=1.10, open_=98)
        fur_.put([nk - ax * .015 + (-f2 * math.cos(a) + s2 * math.sin(a)) * .150 - ax * .07 * abs(math.sin(a / 2)) ** 3 for a in np.linspace(-2.75, 2.75, 10)], wind); head_turn(king, yaw); face.location = (0, 0, -30); king.skirt.matrix_world = king.skirt.matrix_world @ Matrix.Diagonal((1.38, 1.38, 1.12, 1)); [setattr(q, 'matrix_world', q.matrix_world @ Matrix.Scale(0, 4)) for q in king.strp.values()]
        tab.put(J, yaw, V(wind) * .42, t, 1.10); king.skirt.matrix_world = Matrix.Translation((0, 0, -30))
        for k in 'nf':
            kn, hp, an = J[k + 'k'], J[k + 'p'], J[k + 'f']; grv[k + 'u'].put([hp.lerp(kn, .35), hp.lerp(kn, .86)], .083); grv[k + 's'].put([kn.lerp(an, .17), kn.lerp(an, .84)], .078); limbrest(grv[k + 'u'], 7.); limbrest(grv[k + 's'], 9.); z_ = (hp - an).normalized(); x_ = (kn * 2 - hp - an); x_ = f if x_.length < .05 or x_.dot(f) < 0 else x_.normalized(); x_ = (x_ - z_ * x_.dot(z_)).normalized(); cop[k].matrix_world = Matrix.Translation(kn) @ Matrix((x_, z_.cross(x_), z_)).transposed().to_4x4() @ Matrix.Scale(1.05, 4)
        belt.put([hip + ax * .075 + (f2 * math.cos(a) * .158 + s2 * math.sin(a) * .162) for a in np.linspace(0, 2 * math.pi, 9)], .036); strap.put([(0, 0, -20 - .1 * i) for i in range(6)], .01)
        a_ = (J['ne'] - J['ns']).normalized(); o_ = (J['ns'] - nk).normalized(); q = (V((0, 0, 1)) * .60 + o_ * .80 - a_ * .10).normalized(); padn.matrix_world = Matrix.Translation(J['ns'] + a_ * .075 + V((0, -.02, .004))) @ V((0, 0, 1)).rotation_difference(q).to_matrix().to_4x4() @ Matrix.Scale(1.10, 4); [vam[k].put([J[k + 'h'].lerp(J[k + 'e'], .20), J[k + 'h'].lerp(J[k + 'e'], .78)], .073) for k in 'nf']; [limbrest(vam[k], 5.) for k in 'nf']; [limbrest(L, i_ * 1.7) for i_, L in enumerate((king.neck, king.trunk, *king.arm.values(), *king.leg.values(), *king.slv.values(), *king.foot.values(), *king.sole.values()))]
    def boyly(J, yaw, t, lift=0.):
        """the boy's things: one far too big helmet. lift = radians its front is pushed up; gives the point of the front rim"""
        head_turn(boy, yaw); [limbrest(L, 3 + i_ * 1.3) for i_, L in enumerate((boy.neck, boy.trunk, *boy.arm.values(), *boy.leg.values(), *boy.slv.values(), *boy.foot.values(), *boy.sole.values()))]; H = J['head']; u = (H - J['neck']).normalized(); k = 1.95 * .66; f = V((math.cos(yaw), math.sin(yaw), 0)); f = (f - u * f.dot(u)).normalized(); s_ = u.cross(f); f2 = f * math.cos(lift) + u * math.sin(lift); u2 = f2.cross(s_)
        C = H + V((0, 0, .030)); bh.matrix_world = Matrix.Translation(C) @ Matrix((f2, s_, u2)).transposed().to_4x4() @ Matrix.Scale(k, 4); return bh.matrix_world @ V((.172, 0, .012))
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
    def clearof(cam, H, r):
        """no flying arrow may seem to touch this head from where the camera stands"""
        C = V(cam); H = V(H)
        for o in fly:
            if o.hide_render: continue
            for l in (0, .25, .5, .75, 1.): q = o.matrix_world @ V((0, 0, l)); k = (H.y - C.y) / max(.1, q.y - C.y); w = C + (q - C) * k; o.hide_render |= math.hypot(w.x - H.x, w.z - H.z) < r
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
    def man(i, x, y, dy, wind=(-.30, -.08, .05), nh=None, fh=None, **k):
        m = men[i]; show(m, True); Q = m.pose(P(**k), (x, y), math.pi / 2 + dy, breath=0, nh=nh, fh=fh); on_head(hel[i], Q, 1., up=.02, k=1.05); hel[i].matrix_world = hel[i].matrix_world @ Matrix.Rotation(math.pi / 2 + dy, 4, 'Z'); mcl[i].put(Q, math.pi / 2 + dy, wind, NOW['t'], L=.92, sc=1., open_=74, wide=.20, seed=i); [limbrest(L, i * 2.1 + i_) for i_, L in enumerate((m.neck, m.trunk, *m.arm.values(), *m.leg.values(), *m.slv.values(), *m.foot.values(), *m.sole.values()))]; return Q
    lit = bpy.data.collections.new('lit'); [lit.objects.link(o) for o in (flag.o, flag.p.o, flag.tip)]; tie = Limb(3, mat('tiem', (.09, .045, .02), 0, .8), c, 999); clod = [new(ball(), mudm, c, 999) for _ in range(34)]
    fk = Actor('foek', c, sc=1.24, body=(.045, .040, .044), far=(.030, .026, .030), tee=(.13, .012, .014), skirt=(.10, .010, .012), shoes=(.02, .018, .02), emit=0); fcl = Cloak(c, mat('fkcape', (.070, .006, .008), 0, .9), n=40, m_=30); [sunrim(m_, SUN, 5.) for m_ in bpy.data.materials if m_.name.startswith(('foek', 'fkcape'))]; own(fk, fcl.o)
    back5 = [obj(arrowmesh(woodm, feath, iron, L=.86, r=.0115), c, idx=fid()) for _ in range(5)]; drip = [Limb(3, blood, c, 999) for _ in range(5)]
    def beltcrown(B, off, rot): cw = B['hip'] + V(off); crown.pass_index = crb; crown.matrix_world = Matrix.Translation(cw) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(.54, 4); tie.put([cw + V((.02, 0, .11)), cw + V((.01, -.04, .06)), cw + V((0, -.07, .01))], .011)
    def inback(J, sg, k):
        """k arrows deep in his back, sg = the side his back is on (+1 right). They fan out, so every single one can be counted"""
        u = (J['neck'] - J['hip']).normalized(); b = V((0, 1, 0)).cross(u) * 1.; b = b if b.x * sg > 0 else -b
        for i in range(k): q = J['hip'].lerp(J['neck'], (.98, .80, .62, .42, .20)[i]) + V((0, (-.05, .06, -.09, .03, -.06)[i], 0)) + b * .10; back5[i].hide_render = False; aim(back5[i], q - b * .10, (b + u * (.42, .20, .05, -.10, -.22)[i] + V((0, (-.10, .16, -.18, .10, -.10)[i], 0))), .92); drip[i].o.hide_render = False; drip[i].put([q, q + b * .015 - u * .10, q + b * .02 - u * (.20 + .05 * (i % 3))], .012)
    dam = arrowmesh(mat('dwood', (.028, .016, .012), 0, .9), mat('dfeath', (.060, .030, .028), 0, .9), blk); stump = [obj(join([(*sweep([(0, 0, -.10, .072), (0, 0, .055, .066), (0, 0, .060, .002)], n=1, seg=18), 0)], 'stump%d' % i, [blk]), c, idx=999) for i in range(2)]; shp = [new(ball(), blk, c, 999) for _ in range(2)]
    flat = churn(c, wetmud('mudF', (.052, .056, .070)), amp=.34)   # trampled but almost level: a shadow can only be read on it. A smooth sheet would be a beach
    kn_ = join(warrior('kneel', False, 5), 'kneelman', [mat('vow%d' % i, q, 0, .8) for i, q in enumerate(((.10, .095, .095), (.030, .030, .034), (.055, .056, .064), (.03, .02, .015)))]); vow = coll('vow'); rv = random.Random(6)   # everybody kneels to him, in rings, a clear lane between him and us
    for q in range(5):
        for i in range(9 + q * 5):
            a_ = 2 * math.pi * (i + rv.uniform(-.25, .25)) / (9 + q * 5) + q; R_ = 3.0 + q * 2.3 + rv.uniform(-.3, .3); x, y = R_ * math.cos(a_) * 1.05, R_ * math.sin(a_) * 1.5
            if y > -2.6 and not (abs(x) < .55 + .10 * abs(y) and y < 0): obj(kn_, vow, (x, y, rise(y, x)), math.atan2(-y, -x), rv.uniform(.96, 1.05), nid())
    def deadking(kx, ky, t):
        """he died on his feet: both hands on the planted sword, head down, four arrows in his back (the fifth went into their king)"""
        hs = V((kx + .47, ky - .03, 1.10)); J = king.pose(P(lean=21, nk=44, nth=10, nkn=14, fth=-12, fkn=12), (kx, ky), 0, nh=hs + V((0, -.03, 0)), fh=hs + V((-.01, .05, .07)), breath=0); kingly(J, 0, (-.55, .05, .05), t); kcl.put(J, 0, (-.22, .05, .04), t, L=1.05, sc=1.05, open_=98); hold(sword, hs, (.02, 0, -1)); inback(J, -1, 4); return J
    lm = mat('bladelight', (1, .97, .93), 14.); cut = obj(swordmesh(lm, blk, blk, 1.25), c, idx=fid())
    chg = coll('chg'); ink_ = [mat('chg%d' % i, (.012, .012, .014), 0, .9) for i in range(4)]; CW = {k: join(warrior(k, False, 4), 'c' + k, ink_) for k in ('run', 'lunge', 'swing', 'hit')}; rc = random.Random(8)   # the charge: black men in white dust, all running to the right, with air between them
    for k, x, y in (('run', -3.1, 13.), ('swing', -.1, 14.), ('run', 2.9, 13.5), ('lunge', -4.6, 20.), ('run', -1.9, 21.), ('run', 1.4, 20.), ('swing', 4.2, 21.)): obj(CW[k], chg, (x, y, rise(y, x)), rc.uniform(-.2, .2), 1., 999)
    bpy.context.view_layer.update(); key0 = key.matrix_world.copy(); LD = V((-.16, 1., .62)).normalized(); low_ = Matrix.Translation(LD * 30) @ LD.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    HB = lambda k: .07 + .5385 * k   # the beats of the hook: song from 19.267 s, the arrow hits on beat 0
    alive = [(o, o.rotation_euler.copy(), o.location.copy(), i * 1.7) for i, o in enumerate(war.objects) if abs(o.rotation_euler[0]) < .1 and any(o.data is W_[q] for q in W_ if q[0] != 'dead')]
    def fight(t):
        """the war behind them goes on: everybody sways into his blow and back, each in his own time"""
        for o, r_, l_, p_ in alive: o.rotation_euler = (r_[0], r_[1] + .13 * math.sin(t * 5.2 + p_), r_[2] + .10 * math.sin(t * 3.1 + p_ * 2)); o.location = l_ + V((.07 * math.sin(t * 5.2 + p_ + .6), 0, .03 * abs(math.sin(t * 5.2 + p_))))
    def rain(t, T0, sp=9.):
        """the volley moves: every arrow flies on along its own line and stays in the ground"""
        for o in fly:
            if o.hide_render: continue
            M = o.matrix_world.copy(); d = M.to_3x3() @ V((0, 0, 1)); d.normalize(); q = M.translation - d * sp * (t - T0)
            if q.z < -.04: q = q - d * ((q.z + .04) / d.z)
            M.translation = q; o.matrix_world = M
    def upd(t, a):
        n = 1 + sum(t >= q for q in PICS); cam_ = None; caps = []; boylight.data.energy = 0; blur_ = dict(focus=9e3, blur=0); [setattr(o, 'hide_render', n != 2) for g_ in grips.values() for o in g_.objs]; host.hide_render = n < 4 or n > 7; chg.hide_render = n != 8; show(fk, n in (10, 11)); vow.hide_render = n != 13; flat.hide_render = n != 12; [setattr(o, 'hide_render', n == 12) for o in lumps]; flag.o.visible_shadow = n != 12; cut.hide_render = n != 11; [setattr(o, 'hide_render', n != 11) for o in stump + shp]; [setattr(o, 'data', dam if n > 8 else am) for o in stuck]; [setattr(o, 'hide_render', True) for o in back5 + [q.o for q in drip]]; [setattr(o, 'hide_render', n != 8) for o in clod]; tie.o.hide_render = n < 7; flag.w, flag.h = (1.9, 1.3) if n != 8 else (1.22, .84); boylight.light_linking.receiver_collection = lit if n == 8 else None; bpy.context.scene.world.node_tree.nodes['FILL'].inputs[1].default_value = {8: .035, 11: .02, 12: .75}.get(n, .30); war.hide_render = n > 2; shot.hide_render = n not in (6, 7); [setattr(o, 'location', V(l_) + V((1.45, -3., 0) if n == 7 else (0, 0, 0))) for o, l_ in shot0]; bpool.hide_render = True; knoll5.hide_render = n != 5; [setattr(o, 'hide_render', n != 5) for o in row5]; [setattr(o, 'hide_render', n < 6) for o in row6]; [setattr(o, 'hide_render', n != 5) for o in dead5]; [setattr(o_, 'location', (x_ + (.62 if n == 2 else 0), *o_.location[1:])) for o_, x_ in duel]; [setattr(o, 'hide_render', n > 1 and abs(o.location.x) < 1.9 and o.location.y < 4) for o in broke]; [setattr(o, 'hide_render', n != 5) for o in (foe, fcr, fsw)]; big.hide_render = n != 1; [setattr(o, 'hide_render', n != 1) for o in shard]; [setattr(o, 'hide_render', True) for o in sh]; [setattr(L.o, 'hide_render', True) for L in pool_ + sp]; figs = dict(hero=king); ground(0, 1, (0, 1, 0, 1)); show(king, True); show(boy, n > 1); [show(m, False) for m in men]; crown.hide_render = False; crown.pass_index = crb if n == 1 else crt; sword.pass_index = swb if n == 1 else swt
        kw = dict(key=3.4, fr=420); sm = []; strk = []; ltn = sls = None; mudk = 0; shk = 0; hz = dict(near=7., reach=30., top=.86)
        if n == 1:   # the arrow takes the crown off his head; for one beat it hangs in the air, then the camera falls into the mud with it
            fight(t); B0, B1, B2 = HB(0), HB(1), HB(2); T_ = t if t < B0 + .10 else K(t, (B0 + .10, B0 + .10), (B1, B0 + .26, 'l'), (B2, B0 + .26 + .5385, 'l'))   # T_ = slowed time: fast blow, slow hang, fast fall
            h_ = K(t, (B0, 0), (B0 + .10, 1, 'o'), (B1, .92, 'l'), (B2 + .1, .35)); yaw = -.50; J = king.pose(mix(P(lean=2, nk=6, nsh=24, nel=30, fsh=-30, fel=40, nth=20, nkn=14, fth=-14, fkn=18), P(lean=-13, nk=-19, nsh=20, nel=30, fsh=-62, fel=40, nth=26, nkn=20, fth=-14, fkn=26), h_), (.12, 0), yaw, nh=(.50, -.42, 1.02), fh=mix((-.36, .34, 1.02), (-.62, .30, 1.26), h_), breath=0); kingly(J, yaw, (-.62, .10, .20), t); hold(sword, J['nh'], (.22, -.10, -1)); H = J['head']
            u_ = (H - J['neck']).normalized(); on_ = H + u_ * .165; D1 = V((.95, .16, .34)).normalized(); GR = V((-.02, -2.62, .13)); sg_ = max(0, T_ - B0)
            C0 = H + V((-.20, -.04, .33)); C = on_ if t < B0 else on_.lerp(C0, EA['o'](min(1, sg_ / .10))) if t < B0 + .10 else C0 + V((-.07, -.16, .05)) * K(t, (B0 + .10, 0), (B1, 1, 'l')); FA = K(t, (B1 - .06, 0), (B2, 1, 'i')); C = C.lerp(GR, FA); C.z += .30 * math.sin(math.pi * FA)
            R0 = Euler((-.20, -.62, .35)); ro = K(t, (B0, 0), (B0 + .10, 1, 'o'), (B1, 1.35, 'l')); E0 = Euler((R0.x * ro, R0.y * ro, R0.z * ro)); E1 = Euler((.42 + 6.283 * .5 * (1 - FA) * 0, .50, .3)); q_ = E0.to_quaternion().slerp(E1.to_quaternion(), FA); tw = Matrix.Rotation(5.2 * FA * (1 - FA) * 2, 4, 'X')
            crown.matrix_world = Matrix.Translation(C) @ q_.to_matrix().to_4x4() @ tw @ Matrix.Scale(1.22, 4)
            aim(big, on_ + D1 * (.02 + 6 * (B0 - t)) if t < B0 else C0 + V((-.30, -.10, .035)) + (C.lerp(C0, FA) - C0) * 0 - D1 * (.35 * (T_ - B0 - .10) if t < B1 else .35 * .16 + 7 * (t - B1)) if t > B0 + .10 else C + V((-.30, -.10, .035)), D1, 1.0)
            [setattr(o, 'hide_render', t < B0) for o in spat.o]; spat.put(H + V((-.02, -.08, .13)), H + V((-.46 - .5 * sg_, -.10, .30 - .5 * sg_)), 4, .03 + .25 * min(sg_, .3))
            r = random.Random(5)
            for o in shard: v_ = V((r.uniform(-3.0, .4), r.uniform(-1.6, .6), r.uniform(-.4, 2.6))); o.hide_render = t < B0 or t > B1 + .3; o.location = on_ + V((-.1, 0, .1)) + v_ * (sg_ ** .8 * .62) - V((0, 0, 3.2 * sg_ * sg_)); o.rotation_euler = [r.uniform(0, 6) + sg_ * 9 for _ in range(3)]
            volley(.6, 7, 26, 46, 2, 3.4, .9, 4.6); rain(T_, .22); ground(16, 21, (-2., 2.6, .8, 9.), [(0, 0, .8)]); cq = K(t, (B1 - .02, 0), (B2, 1, 'i')); push = K(t, (0, 0), (B1, 1, 'l'))
            cam_ = (tuple(V((.16, -4.20 + .22 * push, 1.26)).lerp(V((.10, -3.55, .22)), cq)), tuple(V((.02, 0, 1.42)).lerp(C, K(t, (B1 - .10, 0), (B2 - .06, 1)))), mix(38, 44, cq)); kw = dict(key=9., fr=400); sm = [(.10, .43, .55, .10, 14, (92, 78, 88), .92), (.95, .46, .45, .09, 12, (104, 78, 78), .85), (.55, .60, .8, .07, 6, (120, 92, 88), .5)]
            shk = .05 * math.exp(-(t - B0) * 16) * math.cos((t - B0) * 95) if t >= B0 else 0; mudk = 0 if t < B2 - .05 else .55 if t < B2 - .015 else 1
        elif n == 2:   # the same crown in the mud. Up from it: his father pushes the far too big helmet out of his eyes. Bent, not kneeling
            fight(t); PU = K(t, (HB(3) - .10, 0), (HB(3) + .10, .42, 'o'), (HB(4) - .10, .36), (HB(4) + .14, 1, 'b')); GO = K(t, (HB(8) - .04, 0), (HB(8) + .30, 1)); GB = 0; fl = sum(math.exp(-(t - HB(k)) * 7) * (1 - math.exp(-(t - HB(k)) * 40)) for k in (6, 7) if t > HB(k))
            yaw = -.16; by = math.pi + .12; hx, bx = -.80, .03; Bp = mix(P(lean=-2, nk=0, nth=5, fth=-7, nkn=3, fkn=3), P(lean=-7, nk=-28, nth=5, fth=-7, nkn=3, fkn=3), PU); Bp['lean'] += 5 * fl; Bp['nk'] += 8 * fl; Bp = mix(Bp, P(lean=50, nk=6, nth=62, nkn=96, fth=18, fkn=84), GB)
            CR = V((-.24, -.34, .14)); B = boy.pose(Bp, (bx, .0), by, breath=0, nh=mix((bx + .15, -.14, .62), tuple(CR + V((.10, -.03, .10))), GB), fh=(bx + .19, .12, .82)); boyly(B, by, t, lift=mix(mix(-.66, .02, PU), -.18, GB) - .10 * fl); HM = bh.matrix_world; Q3 = HM.to_3x3()
            hp = {}
            for a_ in (.40, -.62):   # his hands at the front rim, the heel of the hand under it: he lifts it by the edge, the boy's face stays free
                n_ = (Q3 @ V((math.cos(a_), math.sin(a_), .25))).normalized(); f_ = (Q3 @ V((-.42, 0, .90))).normalized(); f_ = (f_ - n_ * f_.dot(n_)).normalized(); hp['n' if n_.y < 0 else 'f'] = (HM @ V((.172 * math.cos(a_), .172 * math.sin(a_), -.004)) + n_ * .032 - f_ * .035, f_, n_)
            ld = 3. * math.sin(math.pi * min(1, max(0, (t - HB(3) + .1) / .3))) + 3. * math.sin(math.pi * min(1, max(0, (t - HB(4) + .1) / .3)))
            Kp = mix(P(lean=57 - ld, nk=-10 - 6 * PU, nth=46, nkn=56, fth=-4, fkn=36), P(lean=50, nk=-34, nth=44, nkn=52, fth=-4, fkn=34), GO); wo = {k: tuple(hp[k][0] - hp[k][1] * .10) for k in 'nf'}
            J = king.pose(Kp, (hx, 0), yaw, nh=wo['n'], fh=wo['f'], breath=0); kingly(J, yaw, (-.55, .12, .20), t); hold(sword, (-1.30, .55, .92), (.10, .05, -1)); flag.put((bx + .24, .12, .02), (bx + .14, .16, 3.75), (-1, .2, 0), t)
            head_turn(king, yaw + .34 - .9 * GO); boylight.location = (.75, -2.2, .95); boylight.data.energy = 15
            for k in 'nf': dl = V(J[k + 'h']) - V(hp[k][0] - hp[k][1] * .10); grips[k].lay(hp[k][0] + dl, hp[k][1], hp[k][2], J[k + 'h'], spread=.07, thumb=-1 if k == 'n' else 1); [limbrest(L, 2.7) for L in (*grips[k].f, grips[k].th, grips[k].neck)]; king.hand[k].matrix_world = Matrix.Translation(J[k + 'h']) @ Matrix.Scale(0, 4)
            crown.pass_index = crb; crown.matrix_world = Matrix.Translation(CR) @ Euler((.42, .50, .3)).to_matrix().to_4x4() @ Matrix.Scale(1.15, 4)
            ground(26, 33, (-1.9, 1.9, -.5, 7.), [(-.55, 0, .55), (bx, 0, .45), (0, -.6, .3)]); volley(.5, 3.5, 26, 40, 8, 2.6, 1.1, 4.2); rain(t, 1.9, 7.)
            for i_, (k, p_) in enumerate(((4, (.86, -.35, .08)), (6, (-1.02, -.44, .08)), (7, (.52, -.62, .08)))):   # arrows land close to them, on the beat. He does not even look
                o = stuck[59 - i_]; hit(o, p_, AR + V((.05 - .05 * i_, 0, 0)), .06); w_ = HB(k) - t; o.hide_render = w_ > .16
                if w_ > 0: o.matrix_world = Matrix.Translation(AR * 17 * w_) @ o.matrix_world
                elif w_ > -.3: o.matrix_world = o.matrix_world @ Matrix.Rotation(.09 * math.exp(w_ * 14) * math.sin(-w_ * 80), 4, 'X')
                shk += .012 * math.exp(w_ * 14) * math.cos(w_ * 80) if w_ < 0 else 0
            up = K(t, (1.20, 0), (HB(4) - .12, 1)); dr = K(t, (HB(4), 0), (5., 1, 'l')); blur_ = dict(focus=6.2, blur=4.5)
            cam_ = (tuple(V((-.27, -1.62, .26)).lerp(V((-.22, -3.72, 1.00)), up) + V((.02, .12, .0)) * dr), tuple(V((-.22, -.30, .24)).lerp(V((-.23, 0, .99)), up)), mix(44, 34, up)); clearof(cam_[0], J['head'], .36); clearof(cam_[0], B['head'], .36)
            kw = dict(key=9., fr=430); sm = [(.10, .46, .50, .08, 14, (92, 78, 88), .8), (.95, .48, .45, .08, 12, (104, 78, 78), .75)]; figs.update(boy=boy); mudk = K(t, (1.24, 1), (1.42, 0, 'l'))
            caps = pop('"STAY BEHIND ME,', (.5, .092), 1.45, t, HB(3), 4.36) + pop('SON."', (.5, .158), 2.0, t, HB(5), 4.36)
        elif n == 5:   # the smoke opens: a handful of men, and horsemen from one edge of the world to the other. Their king stands in the sun
            up_, KX, KY = math.pi / 2, .16, 2.6; yaw = up_ - .06; J = king.pose(P(lean=5, nk=4, nsh=14, nel=10, fsh=-12, fel=12, nth=10, nkn=6, fth=-10, fkn=4), (KX, KY), yaw, nh=(KX - .40, KY - .02, .90), fh=(KX + .40, KY - .05, .96), breath=0); kingly(J, yaw, (-.50, -.10, .12), t); hold(sword, J['fh'], (.24, .02, -1))
            bx, by_ = -.86, KY - .30; B = boy.pose(P(lean=3, nk=-6, nth=5, fth=-5), (bx, by_), up_ + .10, nh=(bx - .13, by_ + .10, .72), fh=(bx + .24, by_ - .14, .56), breath=0); boyly(B, up_ + .10, t, lift=-.02); flag.put((bx - .15, by_ + .12, 0), (bx - .24, by_ + .14, 3.9), (-1, -.30, 0), t, droop=.30); crown.pass_index = crb; crown.matrix_world = Matrix.Translation(V((bx + .33, by_ - .26, .42))) @ Euler((1.0, .35, .5)).to_matrix().to_4x4() @ Matrix.Scale(1.1, 4)
            T = [(1.02, 3.6, .10, 16, 0), (1.52, 2.9, .22, 30, 1), (-1.72, 3.9, -.22, 14, 2), (2.25, 4.3, .30, 20, 4)]
            for (x, y, dy, ln, k_), m, h_ in zip(T, men, hel):
                show(m, True); yw = up_ + dy; spear = k_ == 0; Q = m.pose(P(lean=ln, nk=ln * .5, nth=12, nkn=8, fth=-12, fkn=4, nsh=20, nel=40, fsh=-14, fel=20), (x, y), yw, breath=0, nh=(x - .22, y + .16, .98) if k_ == 1 else (x - .36, y + .08, .92), fh=(x + .36, y + .08, 1.12) if spear else (x + .30, y + .10, .86)); on_head(h_, Q, 1., up=.02, k=1.05)
                [limbrest(L, k_ * 2.1 + i_) for i_, L in enumerate((m.neck, m.trunk, *m.arm.values(), *m.leg.values(), *m.slv.values(), *m.foot.values(), *m.sole.values()))]
                mcl[men.index(m)].put(Q, yw, (-.34, -.10, .06), t, L=1.02, sc=1., open_=74, wide=.20, seed=k_)
                if spear: L = sp[0]; L.o.hide_render = False; L.put([(x + .42, y - .35, .62), (x + .30, y + .95, 1.95)], .019)
                if k_ in (2, 4): shield(sh[k_ // 2 - 1], (x - .40, y + .06, .90), (-.55, -.8, .1)); sh[k_ // 2 - 1].hide_render = False
            ground(48, 12, (-4.2, 4.2, .4, 12.), [(KX, KY, .5), (bx, by_, .45), *[(x, y, .45) for x, y, *_ in T]]); hit(stuck[51], men[1].J['neck'].lerp(men[1].J['hip'], .3) + V((.02, -.12, .02)), (.35, -.75, .55), .06); volley(0, 1, 2, 0, 1)
            F = (.82, 14., 2.45); yw = -up_ - .85; s = 1.42; foe.location = F; foe.rotation_euler = (0, 0, yw); foe.scale = (s,) * 3; M = Matrix.Translation(F) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Scale(s, 4); fcr.matrix_world = M @ Matrix.Translation((-.02, 0, 2.60)); fsw.matrix_world = M @ Matrix.Translation((.36, .22, 1.86)) @ Euler((.30, .55, 0)).to_matrix().to_4x4()
            cam_ = ((.10, -7.2, 2.9), (.10, 9, 3.1), 44); sm = [(-.02, .48, .22, .09, 16, (92, 78, 88), .85), (1.03, .48, .20, .09, 16, (104, 78, 78), .8), (.30, .625, .55, .050, 12.5, (120, 74, 62), .32), (.85, .60, .45, .045, 12.5, (120, 74, 62), .28)]; hz = dict(near=14., reach=62., top=.84); kw = dict(key=9., fr=900); caps = [('KNEEL.', (.5, .115), 2.7)]; boylight.location = (-.3, -.9, 1.5); boylight.data.energy = 45; figs.update(boy=boy, **{'m%d' % i: men[i] for i in range(4)})
        elif n == 6:   # they kneel, he does not. Their king lifts one finger, and the man next to the boy is shot although he kneels
            up_ = math.pi / 2; KN = dict(nth=84, nkn=86, fth=-4, fkn=94); (KX, KY) = (-1.17, 2.55); yaw = up_ - .32; J = king.pose(P(lean=6, nk=5, nsh=12, nel=14, fsh=-14, fel=14, nth=10, nkn=6, fth=-10, fkn=4), (KX, KY), yaw, nh=(KX - .40, KY + .05, .92), fh=(KX + .42, KY - .06, .96), breath=0); kingly(J, yaw, (-.42, -.16, .12), t); hold(sword, J['fh'], (.20, .02, -1))
            bx, by_ = -.52, 1.55; B = boy.pose(P(lean=6, nk=0, **KN), (bx, by_), up_ - .62, nh=(bx - .16, by_ + .14, .52), fh=(bx + .16, by_ + .10, .34), breath=0); boyly(B, .10, t, lift=-.04); flag.put((bx - .19, by_ + .16, 0), (bx - .20, by_ + .30, 3.75), (-1, -.30, 0), t, droop=.35); crown.pass_index = crb; crown.matrix_world = Matrix.Translation((bx + .16, by_ - .26, .10)) @ Euler((.35, .30, .4)).to_matrix().to_4x4() @ Matrix.Scale(1.1, 4)
            Q = man(0, .20, 1.75, -.75, (-.20, -.30, .02), lean=-24, nk=-30, nth=-6, nkn=92, fth=8, fkn=96, nsh=136, nel=22, fsh=84, fel=30)
            mcl[0].o.hide_render = True; hold_ = Q['neck'].lerp(Q['hip'], .36); d_ = V((.90, -.16, .30)).normalized(); big.hide_render = False; aim(big, hold_ - d_ * .44 + V((0, -.07, 0)), d_, 1.26); spat.put(hold_ - d_ * .12, hold_ - d_ * .95 + V((0, 0, .10)), 7, .10)
            man(1, .02, 4.5, -.12, lean=16, nk=26, nsh=30, nel=40, fsh=20, fel=40, **KN); man(2, .98, 4.1, .12, lean=20, nk=30, nsh=30, nel=40, fsh=20, fel=40, **KN); man(3, -.62, 6.2, -.2, lean=26, nk=20, nsh=30, nel=30, fsh=30, fel=30, nth=52, nkn=70, fth=-8, fkn=60)
            sh[0].hide_render = False; shield(sh[0], (.86, 1.05, .10), (.2, -.35, 1)); ground(46, 19, (-2.6, 2.6, .5, 12.), [(KX, KY, .5), (bx, by_, .85), (.34, 1.75, .6), (.02, 4.5, .5), (.98, 4.1, .5)]); volley(0, 1, 2, 0, 1)
            cam_ = ((-.14, -2.85, 1.32), (-.44, 8., 2.0), 44); sm = [(-.02, .44, .24, .07, 21, (92, 78, 88), .8), (1.03, .46, .20, .07, 21, (104, 78, 78), .7)]; hz = dict(near=14., reach=62., top=.84); kw = dict(key=9., fr=560); boylight.location = (.5, -.9, 1.3); boylight.data.energy = 22; figs.update(boy=boy, **{'m%d' % i: men[i] for i in range(4)})
        elif n == 7:   # nobody moves. Then the smallest one stands up, his helmet right where their king was: in the sun
            up_ = math.pi / 2; KN = dict(nth=84, nkn=86, fth=-4, fkn=94); (KX, KY) = (-1.27, 3.4); yaw = up_ - .30; J = king.pose(P(lean=6, nk=5, nsh=12, nel=14, fsh=-14, fel=14, nth=10, nkn=6, fth=-10, fkn=4), (KX, KY), yaw, nh=(KX - .40, KY + .05, .92), fh=(KX + .42, KY - .06, .96), breath=0); kingly(J, yaw, (-.42, -.16, .12), t); hold(sword, J['fh'], (.20, .02, -1))
            bx, by_ = -.34, 1.5; ya = up_ - .92; f_ = V((math.cos(ya), math.sin(ya), 0)); B = boy.pose(P(lean=-5, nk=-9, nth=27, nkn=3, fth=-25, fkn=2), (bx, by_), ya, nh=V((bx, by_, .80)) + f_ * .27, fh=V((bx, by_, 1.00)) + f_ * .27, breath=0); boyly(B, ya, t, lift=.10); q_ = V((bx, by_, 0)) + f_ * .30; flag.put(q_ + V((0, 0, -.05)), q_ + V((.02, .02, 3.05)), (-1, -.22, 0), t, droop=.22)   # both feet planted, chin up, the pole driven into the mud in front of him
            cw = B['hip'] + V((.075, -.150, -.055)); crown.pass_index = crb; crown.matrix_world = Matrix.Translation(cw) @ Euler((.34, .10, .5)).to_matrix().to_4x4() @ Matrix.Scale(.54, 4); tie.put([B['hip'] + V((.05, -.10, .10)), cw + V((.0, -.05, .06)), cw + V((0, -.07, .01))], .011)
            yd = .62; hd = V((.04, 1.62, .15)); Q = men[0].pose(P(lean=-86, nk=-6, nth=122, nkn=84, fth=84, fkn=4, nsh=20, fsh=-60, nel=30, fel=6), (.86, 2.20), yd, rz=.17, breath=0, nh=(.92, 1.72, .12), fh=hd + V((.10, .04, .0))); show(men[0], True); mcl[0].o.hide_render = True; hel[0].hide_render = True   # a man, not a jar: all of him in the picture, bare head, open hand at the boy's feet, one knee up, the arrow in his chest
            [limbrest(L, i_ * 1.7) for i_, L in enumerate((men[0].neck, men[0].trunk, *men[0].arm.values(), *men[0].leg.values(), *men[0].slv.values(), *men[0].foot.values(), *men[0].sole.values()))]; g_ = grips['n']; [setattr(o, 'hide_render', False) for o in g_.objs]; g_.lay(hd, (-1, -.30, .04), (0, -.25, 1), Q['fh'], spread=.16, curl=.25); men[0].hand['f'].matrix_world = Matrix.Scale(0, 4); p_ = Q['neck'].lerp(Q['hip'], .30); big.hide_render = False; aim(big, p_ + V((0, 0, -.05)), (.30, -.05, .95), 1.15)
            KD = dict(nth=84, nkn=86, fth=-4, fkn=94, nsh=30, nel=40, fsh=20, fel=40); man(1, .36, 4.7, -1.2, lean=24, nk=50, **KD); man(2, 1.22, 4.3, -1.05, lean=28, nk=54, **KD); man(3, 1.75, 6.6, -1.2, lean=20, nk=46, **KD); [setattr(mcl[i_].o, 'hide_render', True) for i_ in (1, 2, 3)]
            ground(16, 19, (-2.6, 2.6, .9, 12.), [(KX, KY, .5), (bx, by_, .75), (.25, 1.2, .85), (.62, 3.5, .5), (1.5, 4.6, .5)]); volley(0, 1, 2, 0, 1)
            cam_ = ((-.02, -2.25, .30), (-.02, 1.5, 1.05), 47); sm = [(-.02, .45, .34, .07, 9, (128, 138, 148), .75)]; hz = dict(near=4.2, reach=38., top=.80, warm=(176, 186, 192), cool=(122, 134, 146), embers=0, rays=.10, bloom=.06); kw = dict(key=3.4, fr=620, kick=14); blur_ = dict(focus=5.2, blur=.9); boylight.location = (-.1, -.9, 1.1); boylight.data.energy = 26; figs.update(boy=boy, **{'m%d' % i: men[i] for i in range(4)})
        elif n == 8:   # the charge from the side: black men on white dust, only the flag has a colour. Three people, white between them: a man falls, the boy runs, the king leads
            kx, ky = 1.20, 5.; J = king.pose(P(lean=24, nk=-2, nth=74, nkn=66, fth=-46, fkn=14, nsh=80, fsh=100, nel=8, fel=6), (kx, ky), 0, rz=.93, fh=(kx + .70, ky - .06, 1.74), breath=0); kingly(J, 0, (-.35, .10, .30), t); kcl.put(J, 0, (-.30, .10, .30), t, L=.84, sc=1.10, open_=98); hold(sword, J['fh'], (.86, -.02, .50))
            bx, by_ = -.12, .0; B = boy.pose(P(lean=31, nk=-22, nth=88, nkn=92, fth=-40, fkn=6), (bx, by_), 0, nh=(.375, -.10, .72), fh=(.355, -.08, .93), breath=0); boyly(B, 0, t, lift=.10); flag.put((.40, -.11, .42), (.16, -.02, 2.62), (-1, .05, .10), t, droop=.16)
            cw = B['hip'] + V((-.01, -.165, -.02)); crown.pass_index = crb; crown.matrix_world = Matrix.Translation(cw) @ Euler((.10, .42, .3)).to_matrix().to_4x4() @ Matrix.Scale(.54, 4); tie.put([cw + V((.02, 0, .11)), cw + V((.01, -.04, .06)), cw + V((0, -.07, .01))], .011)
            CH = man(1, -1.24, 5.4, -math.pi / 2, wind=(-.6, .1, .5), lean=-38, nk=-30, nth=40, nkn=30, fth=4, fkn=58, nsh=150, nel=14, fsh=-120, fel=20); mcl[1].o.hide_render = True; big.hide_render = False; AF = V((.92, 0, .32)); aim(big, CH['neck'].lerp(CH['hip'], .36) + V((.06, -.10, 0)), AF, .95)
            [setattr(o, 'hide_render', True) for o in fly]; FL = ((.35, 3.2, 2.72), (1.35, 4.4, 3.55), (1.55, 2.2, 2.35), (-1.5, 6., 3.3), (1.9, 6.5, 4.6)); [(setattr(fly[i], 'hide_render', False), aim(fly[i], q, AF + V((0, 0, .02 * (i % 3))), 1.35)) for i, q in enumerate(FL)]
            for i, (x, y) in enumerate(((.92, .7), (-1.9, 6.), (2.2, 5.6))): stuck[i].hide_render = False; aim(stuck[i], (x, y, -.08), (.62, 0, .75), 1.05)
            toe = V((bx - .36, 0, .05)); rq = random.Random(12)
            for i, o in enumerate(clod): v_ = rq.random() ** .7; o.matrix_world = Matrix.Translation(toe + V((-.62 * v_ * rq.uniform(.35, 1), rq.uniform(-.12, .12), .46 * v_ * rq.uniform(.3, 1)))) @ Euler((rq.random() * 3, rq.random() * 3, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((*(rq.uniform(.010, .030) * (1.15 - .6 * v_) for _ in range(3)), 1))
            strk = [(V(q) + AF * .8, AF, 1.9, 5, .42, 1.6) for q in FL] + [((.12, -2.2, 1.03), AF, .9, 15, .75, 5)]
            cam_ = ((-.02, -3.95, .42), (-.02, 0, 1.18), 46); sm = [(.05, .80, .50, .030, 5.2, (232, 228, 220), .45), (.95, .79, .45, .030, 7.5, (232, 228, 220), .45), (.5, .585, .9, .022, 16, (240, 236, 228), .4)]; hz = dict(near=9.5, reach=34., top=.88, warm=(244, 240, 232), cool=(232, 229, 224), embers=0, rays=.0, bloom=.05); kw = dict(key=1.2, fr=5, kick=0); blur_ = dict(focus=11., blur=.8); boylight.location = (-.5, -1.9, 2.5); boylight.rotation_euler = (math.pi / 2, 0, 0); boylight.data.energy = 75; figs.update(boy=boy, m1=men[1])
        elif n == 9:   # he stood in front of the boy. We see his back, the boy only sees his chest
            [setattr(o, 'hide_render', True) for o in fly]; bx, by = -.52, 0; B = boy.pose(P(lean=-6, nk=-20, nth=8, fth=-8, nkn=3, fkn=3), (bx, .0), 0, breath=0, nh=(bx + .16, -.17, .60), fh=(bx - .215, .10, .66)); boyly(B, 0, t, lift=.02); HM = bh.matrix_world; Q3 = HM.to_3x3()
            a_ = -.34; n_ = (Q3 @ V((math.cos(a_), math.sin(a_), .25))).normalized(); f_ = (Q3 @ V((-.42, 0, .90))).normalized(); f_ = (f_ - n_ * f_.dot(n_)).normalized(); hp = HM @ V((.172 * math.cos(a_), .172 * math.sin(a_), -.004)) + n_ * .034 - f_ * .045
            kx = .27; J = king.pose(P(lean=33, nk=22, nth=34, nkn=48, fth=-6, fkn=40), (kx, 0), math.pi, nh=hp - f_ * .10, fh=(kx - .34, .26, .98), breath=0); kingly(J, math.pi, (.16, .05, .0), t); hold(sword, J['fh'], (.05, .02, -1)); head_turn(king, math.pi + .30)
            g_ = grips['n']; g_.fine(False); [setattr(o, 'hide_render', False) for o in g_.objs]; g_.lay(hp, f_, n_, J['nh'], spread=.07, thumb=-1); king.hand['n'].matrix_world = Matrix.Translation(J['nh']) @ Matrix.Scale(0, 4)
            inback(J, 1, 5); beltcrown(B, (.02, -.165, -.02), (.10, .05, .3)); flag.put((bx - .22, .12, .0), (bx - .30, .20, 3.9), (-1, .2, 0), t)
            r_ = random.Random(3)
            for i, o in enumerate(stuck):   # the volley: a forest of arrows, and one clean place where the boy stands
                x, y = r_.uniform(-2.6, 3.2), r_.uniform(.9, 9.); o.hide_render = abs(x + .1) < .75 and y < 2.4; aim(o, (x, y, -.10), (.80 + r_.uniform(-.12, .12), 0, .72 + r_.uniform(-.1, .1)), 1.12)
            for i, (x, y) in enumerate(((1.12, -.15), (1.02, .7), (.98, -.62))): stuck[i].hide_render = False; aim(stuck[i], (x, y, -.08), (.80, .05 * i, .74), 1.12)
            caps = [('"I\'M FINE."', (.5, .145), 1.7)]; cam_ = ((.09, -4.75, .78), (.09, 0, 1.18), 44); sm = [(.05, .76, .5, .05, 6., (120, 34, 28), .6), (.95, .72, .5, .05, 8., (130, 38, 30), .6), (1.0, .42, .42, .26, 7., (46, 9, 10), .75)]; hz = dict(near=6., reach=16., top=.92, warm=(196, 58, 34), cool=(84, 20, 20), embers=26, rays=.10, bloom=.12); kw = dict(key=2.4, fr=210, kick=20); blur_ = dict(focus=6.2, blur=1.6); boylight.location = (-.28, -1.9, 1.35); boylight.data.energy = 30; figs.update(boy=boy)
        elif n == 10:   # an arrow out of his own back, into their king. The boy is behind him again
            [setattr(o, 'hide_render', True) for o in fly]; fx = .98; F = fk.pose(P(lean=-9, nk=26, nth=20, nkn=14, fth=-22, fkn=10), (fx, .05), math.pi, nh=(fx + .06, -.10, 2.36), fh=(fx + .12, .08, 2.46), breath=0); fcl.put(F, math.pi, (.42, .1, .10), t, L=1.5, sc=1.24, open_=80); hold(fsw, F['nh'], (.62, -.02, .78)); fsw.hide_render = fcr.hide_render = False; h_ = (F['head'] - F['neck']).normalized(); fcr.matrix_world = Matrix.Translation(F['head'] + h_ * .125) @ V((0, 0, 1)).rotation_difference(h_).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4)
            ch = F['neck'].lerp(F['hip'], .34) + V((-.10, -.03, 0)); d_ = V((-.84, -.10, -.50)).normalized(); big.hide_render = False; aim(big, ch - d_ * .12, d_, 1.12); gr = ch + d_ * .46
            kx = -.22; J = king.pose(P(lean=34, nk=-26, nth=78, nkn=80, fth=-34, fkn=36), (kx, 0), 0, nh=gr + V((0, -.03, 0)), fh=gr + d_ * .17 + V((0, .05, 0)), breath=0); kingly(J, 0, (-.30, .08, .04), t); inback(J, -1, 4); spat.put(ch + V((-.03, -.06, 0)), ch + V((-.34, -.14, .18)), 4, .10); sword.hide_render = True
            bx = -1.18; B = boy.pose(P(lean=-30, nk=10, nth=62, nkn=74, fth=80, fkn=86), (bx, .25), 0, rz=.19, breath=0, nh=(bx - .26, .06, .10), fh=(bx - .10, .42, .62)); boyly(B, 0, t, lift=.30); beltcrown(B, (.04, -.165, .02), (.10, .05, .3)); flag.put((bx - .12, .46, .0), (bx - .20, .50, 3.9), (-1, .2, 0), t)
            r_ = random.Random(5)
            for i, o in enumerate(stuck): x, y = r_.uniform(-3., 3.4), r_.uniform(1.6, 10.); o.hide_render = i > 34; aim(o, (x, y, -.10), (.80 + r_.uniform(-.12, .12), 0, .72 + r_.uniform(-.1, .1)), 1.12)
            cam_ = ((-.05, -4.9, .62), (-.05, 0, 1.36), 45); sm = [(.05, .78, .5, .045, 7., (150, 40, 30), .6), (.95, .76, .5, .045, 9., (150, 44, 32), .6)]; hz = dict(near=7., reach=15., top=.92, warm=(232, 84, 44), cool=(110, 24, 22), embers=40, rays=.25, bloom=.2); kw = dict(key=3., fr=330, kick=30); blur_ = dict(focus=6.4, blur=1.4); boylight.location = (-1.2, -2.8, 1.5); boylight.data.energy = 26; figs.update(boy=boy)
        elif n == 11:   # the cut. A flash of lightning makes everybody black, only the blade and its path are bright. He rises with the stroke; their king's head flies off with the crown, as his own crown did in second 0
            [setattr(o, 'hide_render', True) for o in fly]; fx = 1.10; fy_ = math.pi + .80; ff = V((math.cos(fy_), math.sin(fy_), 0)); fs = V((-ff.y, ff.x, 0)); F = fk.pose(P(lean=-7, nk=0, nth=16, nkn=10, fth=-18, fkn=10), (fx, .05), fy_, nh=(fx + .50, -.16, 1.34), fh=(fx - .30, -.42, 1.16), breath=0); fcl.put(F, fy_, (.40, .1, .10), t, L=1.45, sc=1.24, open_=80); fsw.hide_render = fcr.hide_render = False; hold(fsw, V((1.72, -.12, 1.16)), (.10, 0, -.99))
            N_ = F['neck']; tl = Matrix.Rotation(.22, 4, 'Y'); stump[0].matrix_world = Matrix.Translation(N_ + V((0, 0, .02))) @ tl @ Matrix.Scale(1.0, 4); fk.neck.o.hide_render = True; [setattr(o, 'matrix_world', Matrix.Translation(N_ + fs * .125 * q + V((0, 0, -.135))) @ Matrix.Rotation(fy_, 4, 'Z') @ Matrix.Diagonal((.125, .135, .125, 1))) for o, q in zip(shp, (-1, 1))]
            kx = .0; SH = V((kx + .16, -.12, 1.46)); an = 40 * math.pi / 180; sd_ = V((math.cos(an), 0, math.sin(an))); ah = 73 * math.pi / 180; HF = SH + V((math.cos(ah), 0, math.sin(ah))) * 1.76 + V((0, -.30, 0)); sp_ = Matrix.Translation(HF) @ Euler((.10, .42, 0)).to_matrix().to_4x4(); fk.head.matrix_world = sp_ @ Matrix.Scale(.215, 4); fcr.matrix_world = sp_ @ Matrix.Translation((0, 0, .150)) @ Matrix.Scale(1.36, 4); stump[1].matrix_world = sp_ @ Matrix.Translation((0, 0, -.225)) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Scale(1.15, 4)
            ch = F['neck'].lerp(F['hip'], .36) + ff * .10; d_ = V((-.93, -.22, -.24)).normalized(); big.hide_render = False; aim(big, ch - d_ * .20, d_, 1.0)
            J = king.pose(P(lean=6, nk=-24, nth=52, nkn=46, fth=-40, fkn=10), (kx, 0), 0, nh=SH + sd_ * .57, fh=SH + sd_ * .45 + V((0, .1, 0)), breath=0); kingly(J, 0, (-.35, .08, .10), t); kcl.put(J, 0, (-.12, .08, .06), t, L=.80, sc=1.0, open_=98); inback(J, -1, 4); sword.hide_render = True; hold(cut, J['nh'], sd_)
            bx = -1.0; B = boy.pose(P(lean=2, nk=-14, nth=84, nkn=86, fth=-4, fkn=94), (bx, .0), 0, breath=0, nh=(bx + .22, -.12, .52), fh=(bx + .22, .02, .68)); boyly(B, 0, t, lift=.10); crown.hide_render = True; tie.o.hide_render = True; flag.put((bx + .23, -.05, .0), (bx + .16, .0, 5.2), (-1, .2, 0), t); spat.put(N_ + V((0, -.06, .12)), HF + V((.04, .1, -.30)), 4, .10)
            r_ = random.Random(5)
            for i, o in enumerate(stuck): x, y = r_.uniform(-3., 3.4), r_.uniform(2.6, 10.); o.hide_render = i > 22; aim(o, (x, y, -.10), (.80 + r_.uniform(-.12, .12), 0, .72 + r_.uniform(-.1, .1)), 1.12)
            sls = [SH, 1.42, 1.82, -46, 40]; ltn = ((.40, -.02), (.27, .56), 4)
            cam_ = ((.35, -7.15, .50), (.35, 0, 1.68), 45); sm = [(.5, .79, .9, .04, 8., (120, 30, 26), .6)]; hz = dict(near=8., reach=18., top=.90, warm=(210, 62, 36), cool=(96, 20, 20), embers=26, rays=.12, bloom=.15); kw = dict(key=.4, fr=3, kick=0); figs.update(boy=boy)
        elif n == 12:   # WE WON! and no answer. The boy looks down: the shadow has arrows in its back
            [setattr(o, 'hide_render', True) for o in fly]; J = deadking(-.50, .7, t); bx, by_ = .95, -.25; B = boy.pose(P(lean=6, nk=40, nth=8, fth=-8, nkn=4, fkn=4), (bx, by_), math.pi + .35, breath=0, nh=(bx - .02, by_ - .20, .50), fh=(bx - .10, by_ + .18, .50)); boyly(B, math.pi + .35, t, lift=-.10); beltcrown(B, (.03, -.150, -.02), (.10, .05, .3)); flag.put((-1.02, 1.1, 0), (-1.08, 1.12, 3.5), (-1, .1, 0), t, droop=.30)
            ground(14, 5, (-2.4, 2.4, 2.2, 9.), [(0, 0, 1.)]); cam_ = ((.18, -6.9, 3.05), (.18, 0, .34), 41); sm = []; hz = dict(near=8.2, reach=9., top=.96, warm=(112, 122, 150), cool=(62, 80, 114), embers=0, rays=.10, bloom=.08); kw = dict(key=13., fr=90, kick=0); boylight.location = (.9, -2.6, 1.5); boylight.data.energy = 12; figs.update(boy=boy)
        else:   # KNEEL. again, but this time for him. He is the only one who stands
            [setattr(o, 'hide_render', True) for o in fly]; J = deadking(-.12, .0, t); bx, by_ = .92, -.05; B = boy.pose(P(lean=10, nk=30, nth=84, nkn=86, fth=-4, fkn=94), (bx, by_), math.pi, breath=0, nh=(bx - .20, by_ - .12, .40), fh=(bx - .20, by_ + .10, .42)); boyly(B, math.pi, t, lift=-.05); beltcrown(B, (.03, -.150, -.02), (.10, .05, .3)); flag.put((-.95, .5, 0), (-1.0, .52, 3.6), (-1, .1, 0), t, droop=.34)
            cam_ = ((.05, -8.6, 1.05), (.05, 0, 2.05), 42); sm = []; hz = dict(near=9., reach=22., top=.92, warm=(240, 156, 100), cool=(50, 70, 102), embers=0, rays=.25, bloom=.18); kw = dict(key=2., fr=60, kick=0); figs.update(boy=boy)
        [setattr(q, 'matrix_world', q.matrix_world @ Matrix.Scale(0, 4)) for f_ in [boy, fk] + men for q in f_.strp.values()]
        [setattr(o, 'hide_render', n not in (1, 6, 10, 11)) for o in spat.o]
        fire_ = FIRE if n < 3 else FIRE5 if n < 8 else ()
        ashen(1. if n > 6 else 0., ((key, (1, .56, .25)), (kick, (1, .42, .14))), dust=float(n == 8), red=float(n in (9, 10, 11)), blue=float(n > 11), **(dict(edge=.12 if n == 11 else .62, cold=(1., .20, .09)) if 8 < n < 12 else dict(edge=.30, cold=(1., .62, .36)) if n > 11 else {})); key.matrix_world = low_ if n == 12 else key0; key.data.color = {12: (1., .78, .62), 13: (1., .60, .32)}.get(n, tuple(key.data.color)); kick.data.energy = kw.get('kick', 90); key.data.energy = kw['key']; front.data.energy = kw['fr']
        return dict(cam=cam_, sub=n, shake=shk, caps=caps, figs=figs, pre=[lambda p: (sls and sls.append(np.load(p + '.zf.npy')), ltn and bolt(p, *ltn), battleair(p, SUN, t, smoke=sm, fires=fire_, **hz), strk and streaks(p, strk), sls and slash(p, *sls[:5], z=sls[5]), mudlens(p, mudk))], post=[lambda p: film(p, t)], air=dict(**blur_, top=.86, sat=1.04))
    return upd
R = Reel(__file__, {'field': s_field})
if __name__ == '__main__': R.main()
