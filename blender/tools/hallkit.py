"""A throne hall (2027-01-01, boss vs leader): gothic stone, tall windows that really stand open to the sky, so the low sun throws their tracery on the floor and streams through (battleair), and gold by the ton.
Everything is swept or lathed, no downloads. hall(c, sky side at +y) builds the room, throne(c, p) the seat, hoard(c, x, y, z, r, h) a heap of coins with treasure in it, candles(c, p) a stand, chandelier(c, p).
FL collects the flames [(place, size)]: give them to glow() in post."""
from reelkit import *
from rich import *
from warkit import *
PI = math.pi; FL = []
@cached
def stone(name, col, bw=.95, bh=.46, rough=.8, blocks=True):
    """big cut blocks, worn edges, soot and damp; blocks=False for columns"""
    g = G(name, col, rough, .3); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; a, b = g.noise(v, 1.3, 5, .6, .3), g.noise(v, 11., 5, .65); c = g.mix(a, mul(col, .55), mul(col, 1.45)); c = g.mix(g.mul(g.ramp(b, .5, .72), .4), c, mul(col, 1.8)); h = g.mul(b, .5)
    if blocks:
        U = g.add(X, Y); i = g.m_('FLOOR', g.m_('DIVIDE', Z, bh)); x = g.add(U, g.mul(g.m_('MODULO', g.m_('ABSOLUTE', i), 2.), bw / 2)); j = g.m_('FLOOR', g.m_('DIVIDE', x, bw)); r = g.rnd(g.vec(i, j, 2.)); fx = g.mul(g.m_('FRACT', g.m_('DIVIDE', x, bw)), bw); fz = g.mul(g.m_('FRACT', g.m_('DIVIDE', Z, bh)), bh); d = g.m_('MINIMUM', g.m_('MINIMUM', fx, g.m_('SUBTRACT', bw, fx)), g.m_('MINIMUM', fz, g.m_('SUBTRACT', bh, fz))); f = g.ramp(g.add(d, g.mul(g.m_('SUBTRACT', b, .5), .02)), .006, .026); c = g.mix(g.mul(r, .6), c, mul(col, .55)); c = g.mix(f, mul(col, .22), c); h = g.add(h, g.mul(f, 1.4))
    c = g.mix(g.mul(g.ramp(g.noise(g.vec(X, Y, g.mul(Z, .22)), 1.7, 4), .52, .75), .55), c, mul(col, .30)); g.set('Base Color', c); g.set('Roughness', g.add(rough - .2, g.mul(a, .3))); g.bump(h, .6, .02); return g.m
@cached
def marble(name, a=(.055, .050, .060), b=(.20, .175, .15), s=.9):
    """polished floor: dark and light slabs laid on the point, veins, worn to a mirror where people walk"""
    g = G(name, a, .12, .5); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; U, W = g.m_('DIVIDE', g.add(X, Y), s * 1.414), g.m_('DIVIDE', g.m_('SUBTRACT', X, Y), s * 1.414); fu, fw = g.m_('FRACT', U), g.m_('FRACT', W); k = g.m_('ABSOLUTE', g.m_('MODULO', g.add(g.m_('FLOOR', U), g.m_('FLOOR', W)), 2.)); n = g.noise(v, 2.6, 7, .68, 1.6); vein = g.ramp(g.m_('ABSOLUTE', g.add(n, -.5)), .030, .0); r = g.rnd(g.vec(g.m_('FLOOR', U), g.m_('FLOOR', W), 1.))
    c = g.mix(k, a, b); c = g.mix(g.mul(r, .5), c, mul(a, .6)); c = g.mix(g.mul(vein, .45), c, (.34, .28, .20)); e = g.m_('MINIMUM', g.m_('MINIMUM', fu, g.m_('SUBTRACT', 1., fu)), g.m_('MINIMUM', fw, g.m_('SUBTRACT', 1., fw))); j = g.ramp(e, .012, .004); c = g.mix(j, c, (.012, .010, .010)); g.set('Base Color', c); g.set('Roughness', g.add(.07, g.add(g.mul(g.ramp(g.noise(v, 1.6, 5), .42, .7), .26), g.mul(j, .4)))); g.bump(g.add(g.mul(g.noise(v, 2.2, 2), .16), g.mul(j, -.6)), .2, .012); return g.m
@cached
def velvet(name, col, sheen=1., rough=.75, glow=0.):
    g = G(name, col, rough, .15); v = g.pos(True); lw = g.n('LayerWeight'); lw.inputs['Blend'].default_value = .42; a = g.noise(v, 7., 5, .6); c = g.mix(a, mul(col, .6), mul(col, 1.25)); g.set('Base Color', g.mix(g.mul(lw.outputs['Facing'], .55 * sheen), c, tuple(min(1, x * 2.4 + .03) for x in col))); g.set('Sheen Weight', .5 * sheen); g.bump(g.add(g.mul(a, .5), g.mul(g.noise(v, 90., 2), .12)), .25, .008); g.set('Emission Strength', glow); return g.m
@cached
def goldm(name, col=(1., .58, .13), rough=.20, age=.4, emit=0.):
    """old gold: bright where hands touch it, brown in the hollows, hammered"""
    g = G(name, col, rough, .5, emit); g.set('Metallic', 1.); v = g.pos(True); a, b = g.noise(v, 6., 5, .6), g.noise(v, 38., 3, .6); c = g.mix(g.ramp(a, .3, .7), mul(col, .78), mul(col, 1.1)); c = g.mix(g.mul(g.ramp(a, .55, .78), age), c, (.22, .095, .025)); g.set('Base Color', c); g.set('Roughness', g.add(rough - .05, g.mul(a, .22))); g.bump(g.add(g.mul(b, .35), g.mul(a, .4)), .22, .006); return g.m
@cached
def jewel_(name, col, e=.25): g = G(name, col, .06, .8, e); g.set('Coat Weight', 1.); g.set('Coat Roughness', .02); return g.m
def lathe_(prof, seg=20, n=3, p=(0, 0, 0), s=1.): v, f = sweep([(p[0], p[1], p[2] + z * s, r * s) for z, r in prof], n=n, seg=seg); return v, f
def lancet(w, z0, h, n=26):
    """outline of a pointed window: [(x, z)] from the left foot over the point to the right foot. h = height up to the point"""
    a = w / 2; rise_ = a * 1.732; zs = z0 + h - rise_; L = [(-a, z0), (-a, zs)]; arc = [(a - 2 * a * math.cos(q), zs + 2 * a * math.sin(q)) for q in np.linspace(0, PI / 3, n)[1:]]; return L + arc + [(-x, z) for x, z in arc[-2::-1]] + [(a, zs), (a, z0)]
def wall_open(c, m, y, X, Z, wins, depth=.8, frame_=None, rot=0., p0=(0, 0)):
    """a wall with pointed openings cut through it. wins = [(centre x, width, foot z, height)]"""
    x0, x1 = X; N = int((x1 - x0) / .05); v, f = [], []; xs = np.linspace(x0, x1, N + 1)
    def span(x):
        for cx, w, z0, h in wins:
            d = abs(x - cx); a = w / 2
            if d < a: zs = z0 + h - a * 1.732; return z0, zs + math.sqrt(max(0, 4 * a * a - (d + a) ** 2))
        return None
    for i in range(N):
        sp = span((xs[i] + xs[i + 1]) / 2); S_ = [span(xs[i]), span(xs[i + 1])] if sp else None; S_ = [q or (sp[0], sp[0] + (wz(wins, x) if 0 else q0(wins, x))) for q, x in zip(S_, (xs[i], xs[i + 1]))] if sp else None
        for a, b in ([((Z[0], Z[1]),) * 2] if not sp else [((Z[0], S_[0][0]), (Z[0], S_[1][0])), ((S_[0][1], Z[1]), (S_[1][1], Z[1]))]): o = len(v); v += [(xs[i], y, a[0]), (xs[i + 1], y, b[0]), (xs[i + 1], y, b[1]), (xs[i], y, a[1])]; f.append((o, o + 1, o + 2, o + 3))
        if sp:
            for k in (0, 1): o = len(v); v += [(xs[i], y, S_[0][k]), (xs[i + 1], y, S_[1][k]), (xs[i + 1], y + depth, S_[1][k]), (xs[i], y + depth, S_[0][k])]; f.append((o, o + 1, o + 2, o + 3))
    for cx, w, z0, h in wins:
        for s in (-1, 1): o = len(v); zs = z0 + h - w * .866; v += [(cx + s * w / 2, y, z0), (cx + s * w / 2, y + depth, z0), (cx + s * w / 2, y + depth, zs), (cx + s * w / 2, y, zs)]; f.append((o, o + 1, o + 2, o + 3))
    o_ = obj(join([(v, f, 0)], 'wall', [m]), c, idx=1); o_.data.shade_flat(); P = []
    for cx, w, z0, h in wins:
        for dy, r, gw in ((-.02, .085, .20), (.16, .060, .06)): P.append((*sweep([(cx + x, y + dy, z, r) for x, z in lancet(w + gw, z0 - gw / 2, h + gw)], side=(0, 1, 0), n=1, seg=8), 0))
    obj(join(P, 'mould', [frame_ or m]), c, idx=nid()); return o_
def q0(wins, x):   # height of the opening at its very edge: where the arch starts
    for cx, w, z0, h in wins:
        if abs(abs(x - cx) - w / 2) < .06: return h - w * .866
    return 0.
def tracery(c, m, y, win, lights=2, bars=.95, r=.040):
    """the stone net in a window: uprights, little pointed arches, a ring in the head, iron bars"""
    cx, w, z0, h = win; P = []; zs = z0 + h - w * .866; lw = w / lights; B_ = lambda a, b, q=r: P.append((*sweep([(*a, q), (*b, q)], n=1, seg=6), 0))
    for i in range(1, lights): B_((cx - w / 2 + i * lw, y, z0), (cx - w / 2 + i * lw, y, zs + .05))
    for i in range(lights): P.append((*sweep([(cx - w / 2 + (i + .5) * lw + x, y, z, r * .9) for x, z in lancet(lw, zs - .3, .3 + lw * .866)[1:-1]], side=(0, 1, 0), n=1, seg=6), 0))
    R_ = w * .215; zc = zs + w * .50; P.append((*sweep([(cx + R_ * math.cos(a), y, zc + R_ * math.sin(a), r) for a in np.linspace(0, 2 * PI, 33)], side=(0, 1, 0), n=1, seg=6), 0))
    for k in range(6): a = k * PI / 3 + PI / 6; P.append((*sweep([(cx + R_ * .52 * math.cos(a) + R_ * .40 * math.cos(b), y, zc + R_ * .52 * math.sin(a) + R_ * .40 * math.sin(b), r * .55) for b in np.linspace(0, 2 * PI, 15)], side=(0, 1, 0), n=1, seg=5), 0))
    z = z0 + bars
    while z < zs: B_((cx - w / 2, y, z), (cx + w / 2, y, z), r * .45); z += bars
    return obj(join(P, 'tracery', [m]), c, idx=nid())
def stained(c, y, win, seed=1, k=1.):
    """thin leaded panes, amber and honey in the middle, ruby and blue along the edge. The sun goes through and colours the floor"""
    cx, w, z0, h = win; nm = 'stained%d' % seed; g = G(nm, (1, 1, 1), .2, .2); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; q = g.vec(g.mul(X, 5.2), 0., g.mul(Z, 3.4)); e = g.edge(q, 1.); vr = g.n('TexVoronoi'); g.put(vr, 'Vector', q); R_ = g.sep(vr.outputs['Color'])[0]; d = g.m_('DIVIDE', g.m_('ABSOLUTE', g.add(X, -cx)), w / 2); edge_ = g.ramp(g.add(d, g.mul(g.add(R_, -.5), .5)), .55, .80)
    c1 = g.mix(g.ramp(R_, .2, .8), (1., .90, .66), (1., .66, .28)); c2 = g.mix(g.m_('GREATER_THAN', R_, .5), (.80, .10, .05), (.14, .22, .62)); col = g.mix(g.mul(edge_, k), c1, c2); col = g.mix(g.ramp(e, .018, .030), (.01, .01, .012), col); tp = g.n('BsdfTransparent'); g.T.links.new(col, tp.inputs[0]); out = next(n for n in g.T.nodes if n.type == 'OUTPUT_MATERIAL'); g.T.links.new(tp.outputs[0], out.inputs[0])
    L = lancet(w, z0, h); me = bpy.data.meshes.new('pane'); me.from_pydata([(cx + x, y, z) for x, z in L], [], [tuple(range(len(L)))]); me.materials.append(g.m); return obj(me, c, idx=0)
def column(c, m, x, y, h=6.6, r=.30, idx=None, gold=None):
    """a bundle of eight shafts on a high foot, leaves in the capital"""
    P = [(*lathe_([(0, r * 2.1), (.30, r * 2.1), (.34, r * 1.75), (.48, r * 1.85), (.56, r * 1.5), (.66, r * 1.6), (.74, r * 1.3)], 24), 0), (*sweep([(0, 0, .6, r), (0, 0, h, r)], n=1, seg=20), 0)]
    P += [(*sweep([(r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), .66, r * .30), (r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), h, r * .30)], n=1, seg=10), 0) for a in np.arange(8) * PI / 4]
    P += [(*lathe_([(h - .55, r * 1.35), (h - .48, r * 1.5), (h - .40, r * 1.32), (h - .1, r * 1.7), (h + .02, r * 2.05), (h + .16, r * 2.1), (h + .18, r * 1.5)], 24), 1)]
    for a in np.arange(14) * 2 * PI / 14: P.append((*sweep([(r * q * math.cos(a), r * q * math.sin(a), h + z, w) for q, z, w in ((1.35, -.42, .04), (1.6, -.22, .075), (2.0, -.06, .06), (2.15, -.14, .02))], n=3, seg=6), 1))
    return obj(join(P, 'column', [m, gold or m]), c, (x, y, 0), idx=idx)
def rib(P, a, b, zs, top, r=.11, n=22):
    """a pointed arch from a to b (x, y)"""
    a, b = V((*a, 0)), V((*b, 0)); L = []
    for i in range(n + 1): u = i / n; k = abs(u * 2 - 1); z = zs + (top - zs) * math.sqrt(max(0, 1 - k ** 1.75)) ; p = a.lerp(b, u); L.append((p.x, p.y, z, r))
    P.append((*sweep(L, side=((b - a).normalized().cross(V((0, 0, 1)))), n=1, seg=8), 0))
def vault(c, m, web, X=3.1, ys=(), zs=6.7, top=10.6):
    P = []; W = []
    for i, y in enumerate(ys):
        rib(P, (-X, y), (X, y), zs, top, .17)
        if i + 1 < len(ys): y2 = ys[i + 1]; rib(P, (-X, y), (X, y2), zs, top + .1, .10); rib(P, (X, y), (-X, y2), zs, top + .1, .10); [rib(P, (q, y), (q, y2), zs, zs + 2.9, .13) for q in (-X, X)]
    obj(join(P, 'ribs', [m]), c, idx=nid()); n = 24; v = [(x_ * X, y, zs + (top + .22 - zs) * math.sqrt(max(0, 1 - abs(x_) ** 1.75)) + .05) for y in (ys[0], ys[-1]) for x_ in np.linspace(-1, 1, n + 1)]; obj(join([(v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 0)], 'web', [web]), c, idx=1)
# ---------- gold ----------
def coins(c, m, P, seed=1, r=.036, name='coins'):
    """P = [(place, normal, tilt)]: thousands of coins as one mesh, each with a rim"""
    n = 12; a = np.arange(n) * 2 * PI / n; R_ = np.random.default_rng(seed); ring = lambda q, z: np.stack([q * np.cos(a), q * np.sin(a), np.full(n, z)], 1); U = np.vstack([ring(1., -.10), ring(1., .10), ring(.80, .10), ring(.78, .055)]); F0 = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]; C, N, T = (np.array([list(q[k]) if k < 2 else [q[k]] * 3 for q in P], float) for k in range(3)); N = N + R_.normal(0, 1, N.shape) * T; N /= np.linalg.norm(N, axis=1)[:, None]; A = np.cross(N, R_.normal(0, 1, N.shape)); A /= np.linalg.norm(A, axis=1)[:, None]; B_ = np.cross(N, A); s = r * R_.uniform(.8, 1.2, len(P))
    v = C[:, None] + s[:, None, None] * (U[None, :, :1] * A[:, None] + U[None, :, 1:2] * B_[:, None] + U[None, :, 2:] * N[:, None]); k = len(U); o = (np.arange(len(P)) * k)[:, None, None]; F = (np.array(F0)[None] + o).reshape(-1, 4); cap = (np.arange(3 * n, 4 * n)[None] + o[:, 0]); me = bpy.data.meshes.new(name); me.from_pydata(v.reshape(-1, 3).tolist(), [], F.tolist() + cap.tolist()); me.materials.append(m); return obj(me, c, idx=999)
def goblet(s=1.): return [lathe_([(0, .055), (.012, .05), (.03, .014), (.09, .012), (.105, .022), (.12, .014), (.14, .035), (.19, .058), (.25, .060), (.252, .052), (.20, .046)], 18, s=s)]
def vase(s=1.): return [lathe_([(0, .07), (.02, .075), (.06, .05), (.16, .13), (.30, .15), (.42, .09), (.50, .045), (.56, .05), (.60, .075)], 22, s=s), sweep([(.05 * s, 0, .52 * s, .012 * s), (.17 * s, 0, .50 * s, .012 * s), (.19 * s, 0, .36 * s, .012 * s), (.13 * s, 0, .30 * s, .012 * s)], seg=6), sweep([(-.05 * s, 0, .52 * s, .012 * s), (-.17 * s, 0, .50 * s, .012 * s), (-.19 * s, 0, .36 * s, .012 * s), (-.13 * s, 0, .30 * s, .012 * s)], seg=6)]
def plate(s=1.): return [lathe_([(0, .02), (.005, .12), (.02, .17), (.028, .20), (.032, .195), (.022, .165)], 26, s=s)]
def chest(c, p, yaw, woodm, gold, coin, s=1., seed=1):
    """open chest full of coins"""
    w, d, h = .62 * s, .40 * s, .30 * s; i = nid(); M = Matrix.Translation(V(p)) @ Matrix.Rotation(yaw, 4, 'Z'); B_ = Batch(c, i)
    for q, sz in (((0, -d / 2, h / 2), (w, .035, h)), ((0, d / 2, h / 2), (w, .035, h)), ((-w / 2, 0, h / 2), (.035, d, h)), ((w / 2, 0, h / 2), (.035, d, h))): B_.box(q, sz, woodm)
    for x in (-w * .36, 0, w * .36): B_.box((x, -d / 2 - .012, h / 2), (.045, .03, h * 1.03), gold)
    B_.box((0, -d / 2 - .02, h * .97), (w * 1.03, .035, .035), gold); B_.box((0, -d / 2 - .03, h * .68), (.10, .03, .12), gold); o = B_.done(); o = o or c.objects[-1]; o.matrix_world = M
    lid = []; n = 9
    for j in range(n + 1): a = PI * j / n; lid += [(x, d / 2 + .03 + .20 * s * math.sin(a) * .9, h + .02 + d * .5 - d * .5 * math.cos(a)) for x in (-w / 2, w / 2)]
    me = join([(lid, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], 0)] + [(*sweep([(x, d / 2 + .03 + .205 * s * math.sin(a) * .9, h + .02 + d * .5 - d * .51 * math.cos(a), .016) for a in np.linspace(0, PI, 12)], n=1, seg=6), 1) for x in (-w / 2, 0, w / 2)], 'lid', [woodm, gold]); L_ = obj(me, c, idx=i); L_.matrix_world = M; r = random.Random(seed)
    coins(c, coin, [(M @ V((x, y, h * .80 + .16 * s * (1 - (x / w * 2) ** 2) * (1 - (y / d * 2) ** 2) + r.uniform(-.02, .02))), (0, 0, 1), .55) for x, y in ((r.uniform(-.47, .47) * w, r.uniform(-.46, .46) * d) for _ in range(int(620 * s)))], seed)
def hoard(c, x, y, z, rx, ry, h, coin, gold, gems, seed=1, n=3600, stuff=10, avoid=None):
    """a heap of coins: cups, plates, crowns and stones stick out of it"""
    r = random.Random(seed); q = np.random.default_rng(seed).uniform(0, 6, 8); H = lambda u, v: h * max(0, 1 - (u * u + v * v)) ** .85 * (1 + .18 * math.sin(4 * u + q[0]) * math.cos(3.4 * v + q[1]) + .10 * math.sin(9 * u + q[2] + 6 * v)); N_ = 30; G_ = np.linspace(-1, 1, N_ + 1); obj(join([([(x + a * rx, y + b * ry, z + H(a, b) - .03) for b in G_ for a in G_], [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(N_) for i in range(N_) if (G_[i] ** 2 + G_[j] ** 2) < 1.05], 0)], 'heap', [coin]), c, idx=999); P = []
    def nrm(a, b): e = .03; return V((-(H(a + e, b) - H(a - e, b)) / (2 * e * rx), -(H(a, b + e) - H(a, b - e)) / (2 * e * ry), 1)).normalized()
    for _ in range(n): t = r.uniform(0, 2 * PI); k = math.sqrt(r.random()) * (1.0 if r.random() < .93 else r.uniform(1, 1.25)); a, b = k * math.cos(t), k * math.sin(t); P.append((V((x + a * rx, y + b * ry, z + H(a, b) + r.uniform(.0, .02))), nrm(a, b), .27))
    coins(c, coin, P, seed)
    for i in range(stuff):
        t = r.uniform(PI * .95, PI * 2.05); k = r.uniform(.2, .85); a, b = k * math.cos(t), k * math.sin(t); p = V((x + a * rx, y + b * ry, z + H(a, b) - .02)); nn = (nrm(a, b) + V([r.gauss(0, .45) for _ in range(3)])).normalized(); M = Matrix.Translation(p) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'); kd = ('goblet', 'plate', 'crown', 'vase', 'goblet', 'plate')[i % 6]
        o = obj(crownmesh(gold, 6, jewel=r.choice(gems)) if kd == 'crown' else join([(*w, 0) for w in dict(goblet=goblet, plate=plate, vase=vase)[kd](r.uniform(.95, 1.3))], kd, [gold]), c, idx=nid()); o.matrix_world = M
    for i in range(stuff * 2):
        t = r.uniform(PI, 2 * PI); k = r.uniform(.1, .98); a, b = k * math.cos(t), k * math.sin(t); s = r.uniform(.022, .042); o = new(ball(), r.choice(gems), c, 999); o.data.shade_flat(); o.matrix_world = Matrix.Translation((x + a * rx, y + b * ry, z + H(a, b) + s * .5)) @ Matrix.Diagonal((s, s, s * .7, 1))
    return H
# ---------- fire light ----------
def flame(c, p, s=1.):
    m = MATS.get('flamem') or (lambda g: (g.set('Emission Color', (1., .56, .18, 1)), g.set('Emission Strength', 16.), g.m)[-1])(G('flamem', (1, .6, .2))); o = obj(join([(*lathe_([(0, .006), (.018, .016), (.045, .013), (.085, .002)], 10, s=s), 0)], 'flame', [m]), c, p, idx=999); o.visible_shadow = False; FL.append((V(p) + V((0, 0, .04 * s)), s))
def wax(P, x, y, z, h, r, seed=1):
    q = random.Random(seed); P.append((*lathe_([(0, r * 1.15), (.02, r), (h - .02, r * .96), (h, r * .8), (h - .006, r * .5)], 12, p=(x, y, z)), 1)); [P.append((*sweep([(x + r * math.cos(a), y + r * math.sin(a), z + h * .98, r * .22), (x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a), z + h * q.uniform(.3, .75), r * .26)], n=2, seg=6), 1)) for a in (q.uniform(0, 6), q.uniform(0, 6))]; P.append((*sweep([(x, y, z + h, .003), (x, y, z + h + .02, .002)], n=1, seg=4), 1))
def candles(c, p, gold, waxm, h=1.5, arms=5, w=.34, e=26, seed=1):
    """tall gold stand with a fan of candles and a lamp in the middle of the flames"""
    r = random.Random(seed); x, y, z = p; P = [(*lathe_([(0, .17), (.03, .16), (.06, .07), (.12, .05), (.16, .075), (.2, .03), (h * .5, .022), (h * .52, .05), (h * .56, .05), (h * .58, .022), (h * .9, .020), (h * .92, .045), (h, .03)], 16, p=p), 0)]
    for i in range(arms):
        u = (i / (arms - 1) * 2 - 1) if arms > 1 else 0; X, Zt = x + u * w, z + h + .16 * (1 - u * u) * 1.2; P.append((*sweep([(x, y, z + h * .93, .016), (x + u * w * .6, y, z + h * .86 + .05 * abs(u), .016), (X, y, z + h * .98, .014), (X, y, Zt, .014)], seg=8), 0)); P.append((*lathe_([(0, .012), (.01, .05), (.03, .055), (.035, .045)], 14, p=(X, y, Zt)), 0)); ch = r.uniform(.10, .22); wax(P, X, y, Zt + .02, ch, .024, seed * 9 + i); flame(c, (X, y, Zt + .035 + ch), 1.15)
    obj(join(P, 'candles', [gold, waxm]), c, idx=nid()); return light('POINT', (x, y - .12, z + h + .34), None, e, (1, .56, .22), .12, c)
def chandelier(c, p, gold, waxm, R_=.95, n=12, e=70, top=12.):
    x, y, z = p; P = [(*sweep([(x + R_ * math.cos(a), y + R_ * math.sin(a), z, .038) for a in np.linspace(0, 2 * PI, 41)], side=(0, 0, 1), n=1, seg=8), 0), (*sweep([(x + R_ * .5 * math.cos(a), y + R_ * .5 * math.sin(a), z + .5, .028) for a in np.linspace(0, 2 * PI, 31)], side=(0, 0, 1), n=1, seg=8), 0), (*lathe_([(-.12, .01), (-.05, .07), (.05, .1), (.15, .05), (.5, .03), (1., .05), (1.1, .02)], 16, p=p), 0), (*sweep([(x, y, z + 1.05, .016), (x, y, top, .016)], n=1, seg=6), 0)]
    for k in range(6): a = k * PI / 3; P.append((*sweep([(x + R_ * math.cos(a), y + R_ * math.sin(a), z, .018), (x + R_ * .5 * math.cos(a), y + R_ * .5 * math.sin(a), z + .5, .018), (x, y, z + 1.05, .018)], n=3, seg=6), 0))
    for k in range(n): a = 2 * PI * k / n + .1; X, Y = x + R_ * math.cos(a), y + R_ * math.sin(a); P.append((*lathe_([(0, .02), (.03, .055), (.05, .05)], 12, p=(X, Y, z + .02)), 0)); wax(P, X, Y, z + .05, .15, .024, k); flame(c, (X, Y, z + .215), 1.2)
    obj(join(P, 'chandelier', [gold, waxm]), c, idx=nid()); return light('POINT', (x, y, z + .15), None, e, (1, .58, .24), .5, c)
def glow(path, k=1., col=(255, 160, 70)):
    """post: every flame gets a small warm halo, hidden when somebody stands in front of it (zf = depth before battleair, kept in glow.z)"""
    from PIL import Image
    from stick_stage import S, proj
    im = Image.open(path).convert('RGB'); W, H = im.size; z = glow.z; z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.NEAREST)); w, h = W // 2, H // 2; A = np.zeros((h, w), np.float32); yy, xx = np.mgrid[0:h, 0:w]; C = S.camera.matrix_world.translation; T = 12 / S.camera.data.lens
    for p, s in FL:
        x, y = proj(p); d = (p - C).length
        if not (-.1 < x < 1.1 and -.1 < y < 1.1): continue
        on = z[int(min(H - 1, max(0, y * H))), int(min(W - 1, max(0, x * W)))] > d - .25
        if on: q = s * h / (2 * d * T); r2 = (xx - x * w) ** 2 + (yy - y * h) ** 2; A += .85 * np.exp(-r2 / (.055 * q) ** 2) + .20 * np.exp(-r2 / (.22 * q) ** 2)
    a = np.asarray(im, np.float32); A = np.asarray(Image.fromarray(A).resize((W, H), Image.BICUBIC), np.float32)[..., None] * k; a = a + np.array(col, np.float32) * A * (1 - np.clip(a, 0, 255) / 255 * .7); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def throne(c, p, gold, vel, gems, H=3.5, w=1.15):
    """tall gold seat: pointed back with a fan of blades, lion feet, buttoned velvet. p = middle of its front edge on the floor; seat height .56. Looks along -y"""
    x, y, z = p; a = w / 2; P = []; T = lambda L, n=3, seg=10, k=0, **q: P.append((*sweep(L, n=n, seg=seg, **q), k))
    for s in (-1, 1):
        P.append((*lathe_([(0, .10), (.05, .11), (.10, .06), (.2, .075), (.34, .055), (.5, .07), (.60, .05), (.66, .085), (.74, .06), (.80, .04), (.86, .085), (.95, .095), (1.03, .055), (1.06, .004)], 16, p=(x + s * a, y, z)), 0))      # front posts with a ball on top
        P.append((*lathe_([(0, .11), (.1, .10), (.2, .07), (H * .30, .065), (H * .33, .10), (H * .36, .065), (H * .60, .06), (H * .63, .10), (H * .66, .055), (H * .76, .05), (H * .79, .095), (H * .83, .07), (H * .95, .004)], 16, p=(x + s * (a + .03), y + .95, z)), 0))
        T([(x + s * a, y - .02, z + .80, .055), (x + s * a, y + .4, z + .84, .050), (x + s * a, y + .9, z + .86, .050)]); T([(x + s * a, y - .03, z + .80, .05), (x + s * a, y - .13, z + .78, .065), (x + s * a, y - .15, z + .70, .055), (x + s * a, y - .09, z + .68, .03)])
        for k in range(5): T([(x + s * a, y + .12 + .17 * k, z + .50, .018), (x + s * a, y + .12 + .17 * k, z + .82, .018)], 1, 6)
    for q, t in ((.0, .10), (.95, .07)): T([(x - a, y + q, z + .46, t), (x + a, y + q, z + .46, t)], 1)
    for s in (-1, 1): T([(x + s * a, y, z + .46, .08), (x + s * a, y + .95, z + .46, .08)], 1)
    bw = w * .96; L = lancet(bw, z + .5, H * .80 - .5)
    for dy, r in ((0., .060), (-.04, .030)): T([(x + u * (1 - .10 * (dy < 0)), y + .93 + dy, v - .05 * (dy < 0), r) for u, v in L], 1, 8, side=(0, 1, 0))
    tp = z + H * .80; top = V((x, y + .95, tp - .55))
    for k in range(17):   # the fan of blades behind the point
        b = (k / 16 - .5) * PI * 1.16; u = V((math.sin(b), 0, math.cos(b))); l = (1.32 if k % 2 == 0 else 1.02) * (1 - .10 * abs(b)); T([(*(top + V((0, .08, 0)) + u * .45), .045), (*(top + V((0, .08, 0)) + u * l * .9), .036), (*(top + V((0, .08, 0)) + u * l * 1.05), .002)], 1, 4)
    T([(x + .17 * math.cos(b), y + .86, tp - .16 + .17 * math.sin(b), .035) for b in np.linspace(0, 2 * PI, 25)], 1, 8, side=(0, 1, 0))
    for k in range(9): b = PI * (k + .5) / 9; T([(x + bw / 2 * 1.0 * math.cos(b) * (1 - .0), y + .90, z + .55 + (H * .80 - .5) * (.55 + .40 * math.sin(b)), .032)] * 2, 1, 8) if 0 else None
    o = obj(join(P, 'throne', [gold]), c, idx=nid()); g = new(ball(), gems[0], c, nid()); g.matrix_world = Matrix.Translation((x, y + .85, tp - .16)) @ Matrix.Diagonal((.135, .07, .135, 1))
    for s in (-1, 1): q = new(ball(), gems[1], c, nid()); q.matrix_world = Matrix.Translation((x + s * a, y - .085, z + .955)) @ Matrix.Diagonal((.04, .03, .04, 1))
    nx, nz = 40, 90; z0, z1 = z + .55, z + H * .80 - .03; v, f = [], []      # buttoned velvet in the back
    for j in range(nz + 1):
        zz = z0 + (z1 - z0) * j / nz; zs = z + .5 + H * .80 - .5 - bw * .866; hw = bw / 2 if zz < zs else max(.001, math.sqrt(max(0, bw * bw - (zz - zs) ** 2)) - bw / 2)
        for i in range(nx + 1): u = (i / nx * 2 - 1) * hw; A_, B_ = (u + zz * .62) / .27, (u - zz * .62) / .27; pf = (abs(math.sin(PI * A_)) * abs(math.sin(PI * B_))) ** .55; v.append((x + u, y + .93 - .075 * pf * (1 - abs(i / nx * 2 - 1) ** 6), zz))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]; obj(join([(v, f, 0)], 'back', [vel]), c, idx=nid())
    obj(join([(*sweep([(x - a + .07, y + .45, z + .50, .30), (x, y + .45, z + .52, .33), (x + a - .07, y + .45, z + .50, .30)], side=(0, 0, 1), flat=.28, n=4, seg=16), 0)], 'cushion', [vel]), c, idx=nid()); return z + .60
