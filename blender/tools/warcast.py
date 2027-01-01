"""People of a war reel as ready-made classes (2027-01-01, boss vs leader), so no scene has to dress them by hand again. The looks come from reels/advance/scene.py (approved there).
w = Wardrobe(SUN)                      materials, every one with the burning edge towards the sun (SUN=None: no edge)
ld = Leader(c, w); J = ld.put(P(...), (x, y), yaw, wind, t, nh=, fh=, sword=(dx, dy, dz))      our ADVANCE king: blue torn cloak, mail, steel legs, no crown
so = Soldier(c, w, 'm0', spear=True, shield=True); so.put(P(...), (x, y), yaw, wind, t)
trooper(seed)                          one man as ONE mesh for the crowd (materials w.crowd), spear or banner pole, round shield"""
from reelkit import *
from rich import *
from warkit import *
BLUE = (.035, .13, .62); NAVY, HIDE = (.040, .100, .43), (.80, .77, .73)
class Wardrobe:
    def __init__(s, sun=None, rim=1., col=(1., .36, .07), clean=False):
        b = battered; s.sun, s.k, s.c = sun, rim, col
        s.cape = b('capem', NAVY, rag=.42, glow=.55, dirt=.62, blood=.25); s.pad = b('padm', (.24, .25, .285), 'steel', True, dirt=.45, blood=.75); s.chain = b('chainm', (.17, .18, .21), 'mail', True, (1, 1, .52), dirt=.25, blood=.75); s.mail = b('mailm', (.20, .21, .235), 'mail', dirt=.30, blood=.35)
        s.fur = b('furm', (.36, .30, .235), 'fur', dirt=.45, blood=.35); s.skin = b('skinm', HIDE, 'skin', dirt=.22, blood=.0); s.head = b('headm', HIDE, 'skin', True, (.155,) * 3, dirt=.40, blood=.0); s.hand = b('handm', HIDE, 'skin', True, (.08,) * 3, dirt=.45, blood=.75); s.boot = b('bootm', (.060, .036, .022), 'skin', dirt=.95, blood=0)
        s.vamb = b('vamb', (.085, .045, .024), 'cloth', dirt=.4, blood=.45, rough=.6); s.tab = b('tabm', NAVY, glow=.35, rag=.80, dirt=.75, blood=.45); s.greave = b('greave', (.21, .22, .25), 'steel', dirt=.55, blood=.45); s.trim = b('goldworn', (.55, .34, .07), 'steel', True, dirt=.3, blood=.1); s.blade = b('bladem', (.52, .54, .60), 'steel', True, (.8,) * 3, dirt=.0, blood=.85); s.leath = mat('leather', (.12, .06, .03)); s.woodm = wood('woodA', (.34, .19, .09))
        s.bskin = b('bskin', HIDE, 'skin', dirt=.45, blood=.0); s.bhead = b('bheadm', HIDE, 'skin', True, (.10,) * 3, dirt=.42, blood=0); s.helm = b('helmm', (.27, .28, .31), 'steel', True, (.6,) * 3, dirt=.45, blood=.25); s.avent = b('avent', (.15, .16, .18), 'mail', True, dirt=.35, blood=.3); s.mtun = b('mtun', (.075, .074, .078), 'cloth', True, (.8, .8, .4), dirt=.85, blood=.35); s.mcape = b('mcape', (.050, .049, .052), rag=.75, glow=.35, dirt=.85, blood=.35); s.shcl = b('shcl', (.045, .075, .20), 'cloth', True, (2.,) * 3, dirt=.60, blood=.25)
        s.crowd = [mat('cskin', (.52, .50, .47)), b('ccloth', (.060, .062, .075), 'cloth', True, dirt=.7, blood=.3), mat('csteel', (.20, .21, .24), 0, .4), mat('cwood', (.07, .04, .025)), b('cshield', (.040, .070, .20), 'cloth', True, (2.,) * 3, dirt=.55, blood=.2)]
        headwound(s.head, -.92, .46, [(-.05, -.60, .034), (.13, -.10, .024)], .09)
        if sun:
            for m, k, wd in ((s.cape, 1.6, .42), (s.pad, 9., .6), (s.chain, 9., .6), (s.fur, 5., .42), (s.skin, 9., .6), (s.head, 11., .6), (s.hand, 10., .6), (s.boot, 3., .42), (s.tab, 2.5, .42), (s.greave, 9., .6), (s.vamb, 9., .6), (s.blade, 7., .6), (s.mail, 7., .5), (s.bskin, 8., .42), (s.bhead, 9., .42), (s.mtun, 4., .42), (s.mcape, 1.6, .42), (s.avent, 6., .42), (s.helm, 8., .42), (s.shcl, 3., .42), *[(m_, 2.2, .36) for m_ in s.crowd]): sunrim(m, sun, k * rim, col, wd)
def wear(f, tee, head, hand, skin, sleeve, boot):
    """the kit's figure gets real cloth: one tunic without a seam at the hips, no stripes on the shoes"""
    f.skirt.pass_index = f.tee.pass_index; f.tee.data.materials[0] = f.skirt.data.materials[0] = tee; f.head.data.materials[0] = head; [q.data.materials.__setitem__(0, hand) for q in f.hand.values()]; [setattr(q, 'hide_render', True) for q in f.strp.values()]
    for L, m in [(q, skin) for q in (f.neck, f.trunk, *f.arm.values(), *f.leg.values())] + [(q, sleeve) for q in f.slv.values()] + [(q, boot) for q in (*f.foot.values(), *f.sole.values())]: L.o.data.materials[0] = m
def rest(f, k=0.): [limbrest(L, k + i * 1.7) for i, L in enumerate((f.neck, f.trunk, *f.arm.values(), *f.leg.values(), *f.slv.values(), *f.foot.values(), *f.sole.values()))]
def hold(o, hand, d, view=(0, 1, 0), s=1.):
    """sword in a fist, the flat of the blade towards the lens (edge-on it reads as a stick)"""
    z = V(d).normalized(); x = V(view).cross(z).normalized(); o.matrix_world = Matrix.Translation(hand) @ Matrix((x, z.cross(x), z)).transposed().to_4x4() @ Matrix.Scale(s, 4)
class Leader:
    def __init__(s, c, w, sc=1.10):
        s.sc = sc; s.f = f = Actor('leader', c, sc=sc, tee=BLUE, skirt=BLUE, shoes=(.16, .08, .04)); wear(f, w.chain, w.head, w.hand, w.skin, w.mail, w.boot); f.skirt.hide_render = True
        s.cl = Cloak(c, w.cape, n=60, m_=40); gu, gk = gridrest(s.cl.o, 1.7, 1.45, 60, 40); edgeattr(s.cl.o, 1 - gk); s.fur = Fur(c, w.fur); s.pad = [obj(pauldron(w.pad, w.trim), c, idx=nid()) for _ in range(2)]; s.vam = {k: Limb(2, w.vamb, c, fid()) for k in 'nf'}; s.belt = Limb(9, w.leath, c, fid()); s.tab = Tabard(c, w.tab); s.grv = {k + q: Limb(2, w.greave, c, fid()) for k in 'nf' for q in 'us'}; s.cop = {k: obj(kneecop(w.pad, w.trim), c, idx=fid()) for k in 'nf'}; s.sword = obj(swordmesh(w.blade, w.trim, w.leath, 1.0), c, idx=fid())
    def put(s, p, root, yaw, wind=(0, 0, 0), t=0., sword=None, hand='f', head=0., rz=None, nh=None, fh=None, L=1.36, view=(0, 1, 0), joints=None):
        J = s.f.pose(p, root, yaw, rz=rz, nh=nh, fh=fh, breath=0, joints=joints); f = V((math.cos(yaw), math.sin(yaw), 0)); hip, nk = J['hip'], J['neck']; ax = (nk - hip).normalized(); s2 = f.cross(ax).normalized(); f2 = ax.cross(s2); k_ = s.sc / 1.10
        s.cl.put(J, yaw, wind, t, L=L, sc=s.sc, open_=98); s.fur.put([nk - ax * .015 + (-f2 * math.cos(a) + s2 * math.sin(a)) * .150 * k_ - ax * .07 * abs(math.sin(a / 2)) ** 3 for a in np.linspace(-2.75, 2.75, 10)], wind); head_turn(s.f, yaw + head); s.tab.put(J, yaw, V(wind) * .42, t, s.sc)
        for k in 'nf':
            kn, hp, an = J[k + 'k'], J[k + 'p'], J[k + 'f']; s.grv[k + 'u'].put([hp.lerp(kn, .35), hp.lerp(kn, .86)], .083); s.grv[k + 's'].put([kn.lerp(an, .17), kn.lerp(an, .84)], .078); limbrest(s.grv[k + 'u'], 7.); limbrest(s.grv[k + 's'], 9.); z_ = (hp - an).normalized(); x_ = kn * 2 - hp - an; x_ = f if x_.length < .05 or x_.dot(f) < 0 else x_.normalized(); x_ = (x_ - z_ * x_.dot(z_)).normalized(); s.cop[k].matrix_world = Matrix.Translation(kn) @ Matrix((x_, z_.cross(x_), z_)).transposed().to_4x4() @ Matrix.Scale(1.05, 4)
            s.vam[k].put([J[k + 'h'].lerp(J[k + 'e'], .20), J[k + 'h'].lerp(J[k + 'e'], .78)], .073); limbrest(s.vam[k], 5.); a_ = (J[k + 'e'] - J[k + 's']).normalized(); o_ = (J[k + 's'] - nk).normalized(); q = (V((0, 0, 1)) * .60 + o_ * .80 - a_ * .10).normalized(); s.pad['nf'.index(k)].matrix_world = Matrix.Translation(J[k + 's'] + a_ * .075 + V((0, -.02, .004))) @ V((0, 0, 1)).rotation_difference(q).to_matrix().to_4x4() @ Matrix.Scale(1.10, 4)
        s.belt.put([hip + ax * .075 + (f2 * math.cos(a) * .158 + s2 * math.sin(a) * .162) * k_ for a in np.linspace(0, 2 * math.pi, 9)], .036); rest(s.f); s.sword.hide_render = sword is None; sword and hold(s.sword, J[hand + 'h'], sword, view); return J
class Soldier:
    def __init__(s, c, w, name, sc=1., spear=True, shield=True, seed=0, mail=True):
        s.f = f = Actor(name, c, sc=sc, tee=(.1,) * 3, skirt=(.1,) * 3, shoes=(.1, .05, .03)); wear(f, w.mtun, w.bhead, w.bhead, w.bskin, w.mail, w.boot); s.sc, s.seed = sc, seed; s.h = helmet(c, w.helm, fid(), nose=True, mail=w.avent if mail else None); s.cl = Cloak(c, w.mcape, n=36, m_=24); gu, gk = gridrest(s.cl.o, 1.2, .95, 36, 24); edgeattr(s.cl.o, 1 - gk)
        s.sp = obj(join([(*sweep([(0, 0, -1.15, .025), (0, 0, 1.30, .022)], n=1, seg=8), 0), (*sweep([(0, 0, 1.28, .022), (0, 0, 1.38, .046), (0, 0, 1.66, .003)], n=1, seg=8, flat=.35), 1)], 'spear', [w.woodm, w.helm]), c, idx=fid()) if spear else None; s.sh = obj(shieldmesh(w.shcl, w.trim, w.helm, .37), c, idx=fid()) if shield else None
    def put(s, p, root, yaw, wind=(-.25, .1, .05), t=0., rz=None, nh=None, fh=None, spear=(0, 0, 1), shield=None, joints=None, head=0.):
        J = s.f.pose(p, root, yaw, rz=rz, nh=nh, fh=fh, breath=0, joints=joints); on_head(s.h, J, s.sc, up=.02, k=1.05); s.h.matrix_world = s.h.matrix_world @ Matrix.Rotation(yaw + head, 4, 'Z'); head_turn(s.f, yaw + head); s.cl.put(J, yaw, wind, t, L=.95, sc=s.sc, open_=78, wide=.20, seed=s.seed); rest(s.f, s.seed * 2.1)
        if s.sp: s.sp.matrix_world = Matrix.Translation(J['fh']) @ V(spear).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if s.sh: n = V(shield or (math.cos(yaw), math.sin(yaw), .1)); s.sh.matrix_world = Matrix.Translation(J['nh'] + n.normalized() * .07) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return J
def trooper(seed=0, step=0., shield=True, pole=1.9):
    """one man of a marching army as ONE mesh, looking along +x: 0 skin 1 cloth 2 steel 3 wood 4 shield. step = -1..1 which foot is in front"""
    r = random.Random(seed); O = warrior('stand', False, seed)[4:]; a = .20 * step
    for y, q in ((.10, a), (-.10, -a)): O.append((*sweep([(0, y * .6, .88, .075), (q * .7 + .04, y, .47, .062), (q, y, .05, .052)], n=3, seg=8), 0)); O.append((*sweep([(q - .06, y, .05, .055), (q + .05, y, .05, .062), (q + .15, y, .04, .045)], n=2, seg=8), 3))
    O = [q for i, q in enumerate(O) if i not in (len(O) - 6, len(O) - 5)]   # his sword goes, he carries a spear
    t = r.uniform(-.05, .05); O.append((*sweep([(.34, -.26, .15, .02), (.34 + t, -.26, pole + .9, .018)], n=1, seg=6), 3)); O.append((*sweep([(.34 + t, -.26, pole + .88, .02), (.34 + t, -.26, pole + .96, .045), (.34 + t, -.26, pole + 1.22, .003)], n=1, seg=6), 2))
    if shield: O.append((*sweep([(.34, .20, 1.02, .02), (.37, .20, 1.02, .33), (.40, .20, 1.02, .31), (.47, .20, 1.02, .07), (.50, .20, 1.02, .02)], side=(0, 1, 0), n=1, seg=18), 4)); O.append((*sweep([(.36, .20 + .33 * math.cos(b), 1.02 + .33 * math.sin(b), .022) for b in np.arange(21) * 2 * math.pi / 20], side=(1, 0, 0), n=1, seg=6), 2))
    return O
