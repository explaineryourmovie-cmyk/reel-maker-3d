"""The boss on his gold: he points at the door, the men he sends out walk past us with their heads down. y = towards the window, the door is behind the camera."""
from warcast import *
from hallkit import *
import hallkit, skyfx
from stick_stage import *
PI = math.pi; DZ = 1.32; TH = (0., 3.25, DZ)
def tubecloth(c, m, P, folds=11, amp=.07, seed=1, n=72, seg=10, idx=None, squash=1., grow=1.3, hem=None, band=0):
    """cloth round a body: rows (x, y, z, radius) from the waist down, folds get deeper towards the hem. hem = (material, rows): a border of another cloth at the end"""
    R = smooth(P, seg); C, r = R[:, :3], R[:, 3]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; v = []; k_ = len(C); s = np.array((1., 0, 0))
    for j, (q, t, w) in enumerate(zip(C, T, r)):
        u = j / (k_ - 1); a = s - t * s.dot(t); a /= np.linalg.norm(a); b = np.cross(t, a)
        for i in range(n): th = 2 * PI * i / n; f = 1 + amp * u ** grow * (math.sin(th * folds + seed + 1.1 * math.sin(u * 4)) + .45 * math.sin(th * (folds * 2 - 3) + 2 * seed)); v.append(q + (a * math.cos(th) + b * math.sin(th) * squash) * w * f)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i, ) for j in range(k_ - 1) for i in range(n)]; me = bpy.data.meshes.new('gown'); me.from_pydata([tuple(q) for q in v], [], F); me.materials.append(m)
    if hem: me.materials.append(hem[0]); [setattr(q, 'material_index', 1) for q in me.polygons if q.index >= (k_ - 1 - hem[1]) * n]
    if band:      # a gold border down the front
        i0 = min(range(n), key=lambda i: v[-n + i][1]); [setattr(q, 'material_index', 1) for q in me.polygons if min((q.index % n - i0) % n, (i0 - q.index % n) % n) <= band]
    me.shade_smooth(); return obj(me, c, idx=fid() if idx is None else idx)
def mantle(c, m, fur, rows, folds=6, amp=.05, seed=1, n=44, idx=None):
    """a heavy cloak piece: rows = list of paths (each a list of points) from the neck to the floor, blended into one sheet; fur runs along the first path"""
    L = [smooth(np.array(q, float), 8) for q in rows]; A = np.array([[L_[min(len(L_) - 1, int(round(u * (len(L_) - 1))))] for u in np.linspace(0, 1, n * 2)] for L_ in L]); B_ = np.array([smooth(A[:, i], 8) for i in range(n * 2)]).transpose(1, 0, 2); h, w, _ = B_.shape; N = np.cross(np.gradient(B_, axis=0), np.gradient(B_, axis=1)); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; u = np.linspace(0, 1, w)[None]; q = np.linspace(0, 1, h)[:, None]; B_ = B_ + N * (amp * u ** .8 * (np.sin(q * folds * 2 * PI + seed + 1.2 * np.sin(u * 5)) + .4 * np.sin(q * folds * 4.3 * PI + seed)))[..., None]
    o = obj(join([(B_.reshape(-1, 3).tolist(), [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)], 0)], 'mantle', [m]), c, idx=fid() if idx is None else idx); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .018; return o, [tuple(p) for p in B_[0]], [tuple(p) for p in B_[-1]]
def ermine(c, white, black, P, r=.062, seed=1, n=1300, spots=16):
    f = Fur(c, white, n=n, seed=seed, r=r, l=r * .85); P = [V(p) for p in P]; f.put(P); f.o.pass_index = f.core.o.pass_index = 999; q = random.Random(seed); k = len(P) - 1
    for i in range(spots): t = (i + .5) / spots * k; j = int(t); p = P[j].lerp(P[min(k, j + 1)], t - j); a = q.uniform(-.6, .6); d = V((math.sin(a) * .6, -1, .45)).normalized(); at_ = p + d * r * 1.05; e = Limb(2, black, c, 999); e.put([at_, at_ + V((.0, -.004, -r * .55))], r * .16)
    return f
def s_hall(c, cam, raw=False):
    FL.clear(); SUN = stormsky((.0, 1., .385), e=1.25, fill=(.30, .36, .52), fe=.16); w = Wardrobe(SUN, .8, (1., .55, .20)); col_ = (1., .60, .24)
    st, sc_, sf = stone('hallst', (.105, .090, .085)), stone('colst', (.135, .115, .105), blocks=False), stone('stepst', (.17, .145, .125), 1.3, .22, .55); gold = goldm('goldA'); goldd = goldm('goldB', (.80, .42, .08), .30, .8); coin = goldm('coinm', (1., .60, .14), .17, .25); red = velvet('redv', (.115, .002, .005), .35); dark = velvet('throv', (.20, .004, .012), .6); carpet = velvet('carpet', (.15, .005, .008), .4, .9); gems = [jewel_('ruby', (.70, .006, .02)), jewel_('saph', (.02, .07, .70)), jewel_('emer', (.01, .42, .12))]; waxm = mat('waxm', (.86, .76, .56), .10); flo = marble('floorm')
    box((0, 1, -.05), (16, 26, .1), flo, c, idx=1)
    WIN = [(0., 2.3, 2.5, 7.3), (-2.45, 1.35, 2.5, 5.6), (2.45, 1.35, 2.5, 5.6)]; yw = 8.2; wall_open(c, st, yw, (-9, 9), (0, 14), WIN, 1.0, sc_)
    for i, q in enumerate(WIN): tracery(c, sc_, yw + .45, q, 3 if i == 0 else 2, .86, .050 if i == 0 else .042); stained(c, yw + .52, q, i + 1)
    for s in (-1, 1):
        q = box((s * 5.2, 0, 5), (.4, 18, 12), st, c, idx=1)
        for y in (-2.2, 1.2, 4.6, 7.7): column(c, sc_, s * 2.75, y, 6.3, .27, gold=sc_)
    vault(c, sc_, st, 2.75, (-5.6, -2.2, 1.2, 4.6, 7.7), 6.5, 10.4)
    n = 6
    for i in range(n): y0 = .15 + i * .36; hw = 2.55 - i * .05; rbox((0, (y0 + 8.) / 2, .22 * i + .11), (hw * 2, 8. - y0, .22), sf, c, idx=nid(), r=.022); box((0, y0 - .002, .22 * i + .165), (hw * 2 - .1, .012, .022), goldd, c, idx=999)
    # the red carpet runs down the steps and out past us
    L = [(3.2, DZ + .012)]; [L.extend([(.15 + i * .36 - .014, .22 * (i + 1) + .012), (.15 + i * .36 - .014, .22 * i + .012)]) for i in range(n - 1, -1, -1)]; L += [(-7., .012)]
    for w_, m_, d in ((.74, carpet, 0), (.80, goldd, -.004)):
        v = [(x, y + d * -1, z + d) for y, z in L for x in (-w_, w_)]; o = obj(join([(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(L) - 1)], 0)], 'carpet', [m_]), c, idx=nid()); o.data.shade_flat()
    zs = throne(c, TH, gold, dark, gems, 3.5, 1.30)
    box((0, TH[1] + .52, DZ + .22), (1.16, .84, .44), dark, c, idx=nid())
    # gold, far more than anybody needs
    H1 = hoard(c, -1.72, 3.5, DZ, .98, 1.0, 1.55, coin, gold, gems, 1, 5200, 13); H2 = hoard(c, 1.78, 3.6, DZ, 1.0, 1.0, 1.85, coin, gold, gems, 2, 5600, 13); hoard(c, -1.75, 1.55, .66, .66, .72, .78, coin, gold, gems, 3, 2600, 7); hoard(c, 1.80, 1.35, .66, .66, .70, .70, coin, gold, gems, 4, 2400, 7); hoard(c, -1.95, .05, 0, .80, .62, .55, coin, gold, gems, 5, 2200, 6); hoard(c, 2.0, -.15, 0, .80, .62, .52, coin, gold, gems, 6, 2200, 6)
    woodm = wood('chestw', (.20, .085, .035)); chest(c, (-1.14, 2.52, DZ), .28, woodm, gold, coin, 1.05, 3); chest(c, (1.20, 2.42, DZ), -.32, woodm, gold, coin, 1.0, 4); chest(c, (-1.25, .42, .44), .35, woodm, gold, coin, .8, 5)
    r = random.Random(3); P = []
    for _ in range(620):      # coins that rolled down the steps
        i = r.randrange(-3, n); x = r.choice((-1, 1)) * r.uniform(.5, 2.0) ; y = .15 + i * .36 + r.uniform(.03, .33) if i >= 0 else r.uniform(-2.2, .1); P.append((V((x, y, .22 * (i + 1) + .010 if i >= 0 else .010)), (0, 0, 1), .05))
    coins(c, coin, P, 9)
    lamps = [candles(c, (-.98, 2.95, DZ), gold, waxm, 1.55, 5, .30, 30, 1), candles(c, (1.02, 2.95, DZ), gold, waxm, 1.55, 5, .30, 30, 2), candles(c, (-1.45, .62, .44), gold, waxm, 1.25, 5, .28, 16, 3), candles(c, (2.25, .62, .44), gold, waxm, 1.25, 5, .28, 16, 4), chandelier(c, (0, 1.1, 5.6), goldd, waxm, .95, 14, 90, 10.3)]
    bm = picture('bannerp', flagpic(False, 620, 1400, (16, 38, 120), (214, 158, 40)), .9, .03)
    for s in (-1, 1): hang(c, (s * 2.05, 4.35, 5.70), .95, 2.3, bm, s * -.25, s); along(new(tube(), goldd, c, nid()), (s * 2.05 - .56, 4.33 + s * .14, 5.72), (s * 2.05 + .56, 4.33 - s * .14, 5.72), .03)
    [light('AREA', (x_ * .55, 1.3, 4.3), (x_, 3.2, DZ + .6), 75, (1., .78, .46), .5, c) for x_ in (-1.75, 1.8)]; sun = light('SUN', V(SUN) * 30, (0, 0, 0), 4.5, (1, .66, .34), .010, c); key = light('AREA', (-1.9, .2, 4.6), (0, 3.4, DZ + 1.2), 85, (1, .80, .58), .9, c); cool = light('AREA', (1.6, -4.8, 3.4), (0, 0, 1.), 120, (.52, .66, 1.), 2.4, c)
    # ---- the boss: as fat, clean and golden as the men are wrecked
    wht = mat('bwhite', (.74, .72, .69), .03); cream = gloss('creamsilk', (.72, .55, .30), .38, var=.18, coat=.2); bo = Actor('boss', c, sc=1.25, tee=(.7, .5, .2), skirt=None, shoes=(.35, .02, .03)); bo.tee.data.materials[0] = cream; bo.head.data.materials[0] = wht; [q.data.materials.__setitem__(0, wht) for q in bo.hand.values()]; bo.neck.o.data.materials[0] = wht
    for q in bo.slv.values(): q.o.data.materials[0] = red
    far_ = [bo.arm['f'], bo.leg['f']]; [q.o.data.materials.__setitem__(0, wht) for q in far_]; bo.hand['f'].data.materials[0] = wht; bo.hand['f'].pass_index = bo.arm['f'].o.pass_index; [setattr(q, 'hide_render', True) for q in bo.strp.values()]
    hip = (0., TH[1] + .46); yaw = -PI / 2 + .10; Z_ = zs + .10; tgt = V((.86, TH[1] - .34, Z_ + .56)); cup = V((-.66, TH[1] - .06, DZ + .98))
    ermw, ermk = mat('erm', (.90, .87, .80), .10), mat('ermb', (.02, .015, .015)); SP = P_(lean=-10, nk=4, nth=84, nkn=78, fth=86, fkn=70); L2_ = {k: Limb(3, red, c, bo.slv[k].o.pass_index) for k in 'nf'}; CF = {k: ermine(c, ermw, ermk, [V((0, 0, .1 * i)) for i in range(9)], .045, 5, 420, 0) for k in 'nf'}; fg = Limb(3, wht, c, bo.arm['f'].o.pass_index); th_ = Limb(2, wht, c, bo.arm['f'].o.pass_index)
    cr = obj(crownmesh(gold, 8, .158, .115, .125, jewel=gems[0], name='bosscrown'), c, idx=nid()); cap = new(ball(), red, c, cr.pass_index); gb = obj(join([(*q, 0) for q in goblet(1.25)], 'cup', [gold]), c, idx=fid())
    def boss(nh=cup, fh=tgt, nod=0., point=1., tip=0.):
        """nh / fh = his hands (cup, pointing hand), nod = head (degrees), point = finger out 0-1, tip = the cup tilts to his mouth (radians)"""
        sp = dict(SP); sp['nk'] += nod; J = bo.pose(sp, hip, yaw, rz=Z_, nh=nh, fh=fh, bulk=1.55, breath=.3); [bo.slv[k].put([J[k + 's'], J[k + 'e'], J[k + 'e'].lerp(J[k + 'h'], .45)][:2], .125) for k in 'nf']
        for k in 'nf': L2_[k].put([J[k + 's'], J[k + 'e'], J[k + 'e'].lerp(J[k + 'h'], .50)], .118); e_ = J[k + 'e'].lerp(J[k + 'h'], .55); CF[k].put([e_ + d for d in ring(J[k + 'h'] - J[k + 'e'], .100)])
        fd = (J['fh'] - J['fe']).normalized(); l = .10 + .20 * point; fg.put([J['fh'] + fd * .05, J['fh'] + fd * (.05 + l * .4), J['fh'] + fd * l + V((0, 0, -.01))], .036); th_.put([J['fh'] + V((0, -.02, .05)), J['fh'] + fd * .07 + V((0, -.02, .05 + .06 * point))], .028)
        on_head(cr, J, 1.25, up=.066, k=1.02, tilt=(0, .0)); hu = (J['head'] - J['neck']).normalized(); cap.matrix_world = Matrix.Translation(J['head'] + hu * .15) @ Matrix.Diagonal((.165, .165, .15, 1)); gb.matrix_world = Matrix.Translation(J['nh'] + V((-.01, -.06, -.02))) @ Matrix.Rotation(-tip, 4, 'X'); return J
    J = boss()
    kn = (J['nk'] + J['fk']) / 2; hp = J['hip']; ft = (J['nf'] + J['ff']) / 2; tubecloth(c, red, [(hp.x, hp.y + .05, hp.z + .16, .30), (hp.x, hp.y - .10, hp.z + .06, .31), (kn.x, kn.y + .10, kn.z + .05, .29), (kn.x, kn.y - .08, kn.z - .10, .29), (ft.x, ft.y - .05, ft.z + .20, .31), (ft.x, ft.y - .08, DZ + .07, .36)], 8, .15, 2, squash=.78, grow=.75, hem=(goldd, 3), band=2)
    erm, ermb = MATS['erm'], MATS['ermb']; ermine(c, erm, ermb, [(ft.x + .375 * math.cos(a), ft.y - .08 + .30 * math.sin(a), DZ + .055) for a in np.linspace(0, 2 * PI, 17)], .055, 7, 1500, 18)
    nk = J['neck']; belt = Limb(13, gold, c, fid()); belt.put([hp + V((.245 * math.cos(a), .03 - .20 * math.sin(a), .20)) for a in np.linspace(0, 2 * PI, 13)], .030); bk = new(ball(), gems[0], c, fid()); bk.matrix_world = Matrix.Translation(hp + V((.02, -.21, .20))) @ Matrix.Diagonal((.055, .03, .045, 1))
    for s in (-1, 1):      # the cloak over both arms of the throne and down to the steps
        sh = J['ns'] if s < 0 else J['fs']; X = lambda x, y, z: (s * x, y, z); y0 = TH[1]
        o_, e1, e2 = mantle(c, red, erm, [[(nk.x + s * .07, nk.y - .10, nk.z - .03), X(.20, nk.y - .16, nk.z - .26), X(.36, y0 + .22, Z_ + .22), X(.58, y0 + .10, DZ + .97), X(.82, y0 + .0, DZ + .74), X(.90, y0 - .12, DZ + .36), X(.98, y0 - .34, DZ + .05), X(1.08, y0 - .74, DZ + .03)],
            [(nk.x + s * .10, nk.y, nk.z + .00), X(.34, nk.y - .04, nk.z - .16), X(.46, y0 + .40, Z_ + .28), X(.70, y0 + .30, DZ + .93), X(.92, y0 + .24, DZ + .60), X(1.03, y0 + .10, DZ + .05), X(1.20, y0 - .36, DZ + .03)],
            [(nk.x + s * .10, nk.y + .08, nk.z + .01), X(.34, nk.y + .10, nk.z - .12), X(.52, y0 + .72, Z_ + .40), X(.74, y0 + .66, DZ + .93), X(.94, y0 + .60, DZ + .5), X(1.08, y0 + .50, DZ + .05), X(1.28, y0 + .25, DZ + .03)]], 3, .030, 1 + s); q_ = e1[10::4]; gl = Limb(len(q_), goldd, c, nid()); gl.put(q_, .020)
    ermine(c, erm, ermb, [nk + V((math.sin(a) * .215, -math.cos(a) * .175 - .02, -.045 - .05 * math.cos(a))) for a in np.linspace(-PI, PI, 21)], .090, 3, 2600, 16); ch = Limb(9, gold, c, fid()); ch.put([nk + V((math.sin(a) * .20, -.235 - .02 * math.cos(a), -.10 - .19 * math.cos(a * .62) ** 2)) for a in np.linspace(-1.5, 1.5, 9)], .017); md = new(ball(), gold, c, fid()); md.matrix_world = Matrix.Translation(nk + V((0, -.275, -.30))) @ Matrix.Diagonal((.058, .022, .058, 1)); m2 = new(ball(), gems[1], c, 999); m2.matrix_world = Matrix.Translation(nk + V((0, -.292, -.30))) @ Matrix.Diagonal((.030, .018, .030, 1))
    # ---- the men he sends: wrecked, on his clean carpet. Only the leader stays on his feet
    ld = Leader(c, w); ld.cl.o['dirt'] = .42; ld.cl.o['blood'] = .30; men = [Soldier(c, w, 'h%d' % i, spear=True, shield=False, seed=i, mail=False) for i in range(4)]; mudp = mat('mudprint', (.030, .018, .012), 0, .6); r = random.Random(4)
    for i in range(13):
        x, y = -.26 + (.11 if i % 2 else -.11), -3.4 + i * .19; [setattr(q, 'matrix_world', Matrix.Translation((x + .01 * dy, y + dy, .016)) @ Matrix.Diagonal((a_, b_, .002, 1))) for q, dy, a_, b_ in ((new(ball(), mudp, c, 999), .07, .050, .085), (new(ball(), mudp, c, 999), -.07, .040, .048))]
    for _ in range(60): q = new(ball(), mudp, c, 999); k = r.uniform(.006, .022); q.matrix_world = Matrix.Translation((-.26 + r.gauss(0, .24), r.uniform(-3.4, -.5), .014)) @ Matrix.Diagonal((k, k * 1.3, .002, 1))
    def upd(t):
        up_ = PI / 2; ld.put(P_(lean=2, nk=-9, nth=9, nkn=5, fth=-9, fkn=4, nsh=8, nel=14, fsh=-8, fel=12), (-.30, -.95), up_ - .16, (.10, -.30, .02), t, sword=(.16, -.06, -1.), hand='f' if math.cos(up_ - .16) > 0 and 0 else 'n', nh=(.14, -1.00, .99), fh=(-.74, -.92, 1.00), L=1.40)
        for (x, y, dy), m in zip(((1.02, -.62, .10), (-1.45, -.42, -.12), (1.30, .02 - .35, .16), (-2.15, .0 - .2, -.1)), men):
            m.put(P_(lean=9, nk=5, nth=84, nkn=86, fth=-4, fkn=94), (x, y), up_ + dy, (.06, -.22, .0), t, nh=(x + .10, y + .34, .62), fh=(x + .30, y + .22, .84), spear=(.03, .04, 1))
        return dict(cam=((-1.32, -3.25, 1.05), (.30, 3.2, 2.50), 50))
    def post(p, t):
        z = np.load(p + '.zf.npy'); hallkit.glow.z = z.copy(); np.save(p + '.zf.npy', z); battleair(p, SUN, t, near=5., reach=30., top=.55, warm=(255, 170, 88), cool=(64, 52, 54), smoke=[(.15, .52, .30, .10, 10, (150, 110, 78), .28), (.9, .45, .30, .10, 10, (150, 110, 78), .28)], rays=.95, bloom=.30, embers=34, seed=12); glow(p, .5)
    if raw: import types; return types.SimpleNamespace(c=c, w=w, ld=ld, men=men, boss=boss, cup=cup, tgt=tgt, DZ=DZ, TH=TH, post=post, mudp=mudp, air=dict(focus=9.6, blur=.5, top=.92, sat=1.06), inkz=5.2)
    return upd, post, dict(focus=9.6, blur=.5, top=.92, sat=1.06, inkz=5.2)
def hang(c, p, w, h, m, yaw, seed):
    """a banner that hangs in soft folds from its pole"""
    n, k = 40, 30; v = [((i / n - .5) * w, .055 * (j / k) ** .6 * math.sin(i / n * 15 + seed + .5 * math.sin(j / k * 3)) + .02 * math.sin(i / n * 33 + seed), -j / k * h - .03 * math.sin(i / n * PI) * (j / k)) for j in range(k + 1) for i in range(n + 1)]
    me = bpy.data.meshes.new('banner'); me.from_pydata(v, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); U = me.uv_layers.new()
    for l in me.loops: U.data[l.index].uv = ((l.vertex_index % (n + 1)) / n, 1 - (l.vertex_index // (n + 1)) / k)
    me.materials.append(m); me.shade_smooth(); return obj(me, c, p, yaw, 1, nid())
def ring(ax, r, n=9):
    a = V(ax).normalized(); x = a.orthogonal().normalized(); y = a.cross(x); return [(x * math.cos(q) + y * math.sin(q)) * r for q in np.linspace(0, 2 * PI, n)]
P_ = P
