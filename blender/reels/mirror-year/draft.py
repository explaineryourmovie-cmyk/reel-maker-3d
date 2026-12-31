"""MIRROR YEAR, cheapest moving draft of the 18 s teaser (30 Dec). python3 draft.py OUTDIR first last  -> small pictures at 12 a second; draft_join.py adds phone, words, sky, sound.
Times in seconds: drop = 18.2"""
import low
from low import *
import numpy as np, times, low as LW, reelkit, stick_stage, stickfig
from mathutils import Matrix
FP = int(os.environ.get('MY_FPS', 12)); W_, H_, SPP = [int(q) for q in os.environ.get('MY_SIZE', '360,640,4').split(',')]; FINAL = FP >= 24; GOOD = reelkit.gait
import realmove as RM
PENV = ['ELECTRICITY', 'BANK', 'LANDLORD']
def envelope(i):
    from PIL import ImageDraw
    im = rich._im(440, 340, (208, 200, 178), 20 + i, .8); d = ImageDraw.Draw(im); d.rectangle((60, 150, 270, 250), fill=(232, 230, 222), outline=(120, 112, 100), width=4); [d.line((78, y, 230, y), fill=(110, 104, 100), width=6) for y in (178, 200, 222)]; d.line((0, 0, 220, 120, 440, 0), fill=(150, 140, 118), width=5); d.rectangle((300, 40, 410, 90), outline=(180, 30, 22), width=7); return picture('env%d' % i, im, .85)
LW.pic_bill = lambda i: envelope(i % 3)
def wallnotice(c, p, w, h, m, *a, **k):   # nobody pins his own bills inside: only the calendar stays on the wall
    if m.name.startswith('env'): return
    PIN(c, p, w, h, m, *a, **k)
PIN = LW.pinned; LW.pinned = wallnotice; WC = LW.wallclock; LW.wallclock = lambda c, x, z, **k: WC(c, x, z, **{**k, 'hour': 8.07})
def strength(name, v):
    for m in bpy.data.materials:
        if m.name.split('.')[0] == name: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v
def lerpp(a, b, k): return mix(a, b, max(0, min(1, k)))
def e(t, a, b): return ss((t - a) / (b - a))
AWAY = (0, 0, -9)
def staggering(u, A=1.05):
    """drunk hurry: long uneven steps, one foot always carries him, body falls ahead and the head follows late. u = steps"""
    p = P(lean=27 + 7 * math.sin(2 * math.pi * u - .6), nk=12 + 7 * math.sin(2 * math.pi * u - 1.7))
    for s_, o in (('n', 0), ('f', .5)): q = u / 2 + o; p[s_ + 'th'] = reelkit.cyc(q, reelkit.WK, reelkit.WT) * A + 9; p[s_ + 'kn'] = reelkit.cyc(q, reelkit.WK, reelkit.WN) * 1.2 + 10; p[s_ + 'sh'] = -reelkit.cyc(q - .04, reelkit.WK, reelkit.WT) * 1.5 + 8; p[s_ + 'el'] = 38
    return p
def planted(pose, head, t0, t1, p0, n=300):
    """where the hips must be so that the foot on the floor NEVER slides (Anisagi 30 Dec: "running like he's glitched": the old run took 6 steps a second and slid). pose(t), head(t, distance) = yaw"""
    ft = lambda p: [(.42 * math.sin(a) + .39 * math.sin(a - b), .42 * math.cos(a) + .39 * math.cos(a - b)) for a, b in ((p[k + 'th'] * D, p[k + 'kn'] * D) for k in 'nf')]
    T = [t0 + (t1 - t0) * i / n for i in range(n + 1)]; q = ft(pose(t0)); x, y = p0; s_ = 0.; R = [(x, y, head(t0, 0))]
    for t in T[1:]:
        k = ft(pose(t)); j = 0 if k[0][1] + q[0][1] > k[1][1] + q[1][1] else 1; dx = q[j][0] - k[j][0]; s_ += dx; w = head(t, s_); x += dx * math.cos(w); y += dx * math.sin(w); R.append((x, y, w)); q = k
    return lambda t: tuple(float(np.interp(t, T, [r[i] for r in R])) for i in range(3))
def s_move(c, cam):
    s_den(c, cam, 'wide'); D_ = dict(LW.SK); h, fl, zi, cg, fp, ph = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph')); S1, S2 = D_['lamp']; E1, E2 = S1.data.energy, S2.data.energy; [setattr(o, 'hide_render', True) for q in (D_['G1'], D_['G2']) for o in q.objs]; [setattr(h.hand[k], 'hide_render', False) for k in 'nf']; [setattr(o, 'scale', o.scale * 1.0) for o in []]
    fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and o.data.energy > 50][0]; HB = grp(c, lambda: beer(c, (0, 0, 0), 1.25, 'green', .3, seed=40)); spark = light('POINT', AWAY, None, 0, (1, .72, .4), .01, c); hall = light('AREA', (.5, 2.5, 1.5), (.3, .3, .9), 0, (.70, .92, .78), .8, c); LA = V((.06, -.42, .62))
    rn = random.Random(3); envs = [card(c, (.30 + rn.uniform(-.16, .16), -.86 + rn.uniform(-.13, .10), .02 + .012 * i), .22, .17, envelope(i % 3), rot=(-1.35 + rn.uniform(-.1, .25), 0, rn.uniform(-.9, .9)), curl=.05) for i in range(15)]
    cr = gloss('glassb', (.03, .30, .08), .1, .3); SH = [(grp(c, lambda: rbox((0, 0, 0), (rn.uniform(.02, .05), .008, rn.uniform(.02, .05)), cr, c)), V((rn.uniform(-1.4, 1.8), rn.uniform(-1.5, .6), rn.uniform(.3, 2.4)))) for _ in range(16)]
    f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); H0 = V((-.98, .66, .55)); sit = P(lean=44, nk=42, nth=84, nkn=80, fth=78, fkn=68); drink = P(lean=4, nk=-28, nth=84, nkn=80, fth=78, fkn=68); thr = P(lean=30, nk=-10, nth=80, nkn=82, fth=70, fkn=70); gag = P(lean=52, nk=40, nth=30, nkn=50, fth=6, fkn=34)
    # 31 Dec: a real person who stumbles, gets up and goes (tools/realmove.py). He falls forward off the sofa on one knee, comes up, hits the door
    TU, Y1 = 9.05, .74; MV = RM.Move('stumble', .10, 2.30, 1.42, turn=lambda q: (Y1 - YAW) * float(ss((q - .10) / .75)), soft=1.6); MU = lambda t: max(0., t - TU - .10); gag = P(lean=40, nk=34, nth=60, nkn=74, fth=34, fkn=66)
    def lr(J, yaw): return {k: np.array(J[k if len(k) > 2 else (('n' if k[0] == 'r' else 'f') + k[1])]) for k in ('hip', 'neck', 'head') + tuple(q + w for q in 'lr' for w in 'pkftseh')}
    def flee(t): kt = e(t, 8.2, 8.5) * (1 - e(t, 9.0, 9.3)); return mix(mix(sit, thr, kt), gag, e(t, 9.06, 9.34))
    def upj(t, w=None):   # sitting pose melts into the recording, then only the recording
        Jr, yw = MV.at(MU(t), (-.86, .56), YAW); Jr = RM.drunk(Jr, yw, lean=11 + 5 * math.sin(4.1 * t), roll=5 * math.sin(5.3 * t + .6), head=16 + 6 * math.sin(4.1 * t - .9)); k = e(t, 9.10, 9.42)
        if k < 1: Jr = RM.blend(lr(h.pose(flee(t), (H0.x + .10 * e(t, 9.05, 9.3), H0.y - .06 * e(t, 9.05, 9.3)), YAW, rz=mix(H0.z, .50, e(t, 9.05, 9.35)), bulk=1.1), YAW), Jr, k)
        f_ = np.array([math.cos(yw), math.sin(yw), 0]); hd = Jr['head']; Jr = RM.arm(Jr, 'r', hd + f_ * .16 + np.array([0, 0, -.10]), e(t, 9.05, 9.3)); Jr = RM.arm(Jr, 'l', (.10, 1.50, 1.22), e(t, 9.78, 10.0) * (1 - e(t, 10.14, 10.34))); return Jr, yw   # one hand on his mouth, the other catches the door frame
    def upd(t, a):
        lampk = 0 if t < 1.05 else (.25 + .75 * e(t, 1.3, 2.0)) * (.35 if 1.12 < t < 1.2 or 1.42 < t < 1.5 else 1); lampk *= 3.2 if 8.95 <= t < 9.03 else (0 if t >= 9.03 else 1); S1.data.energy = E1 * lampk; S2.data.energy = E2 * lampk; strength('bulbk', 9 * lampk); strength('shade3', .95 * lampk); fill.data.energy = 8 + 54 * e(t, 1.0, 2.2) + 25 * e(t, 9.0, 9.1)
        # body: sits, drinks, throws, gags, runs
        kd = e(t, 7.0, 7.5) * (1 - e(t, 8.15, 8.45)); kt = e(t, 8.2, 8.5) * (1 - e(t, 9.0, 9.3)); p = mix(sit, drink, kd); p = mix(p, thr, kt); sh = .012 * math.sin(47 * t) + .008 * math.sin(31 * t); root = (H0.x, H0.y); yaw = YAW; rz = H0.z; nh = fh = None
        if t < 9.05:
            h.pose(p, root, yaw, rz=rz, bulk=1.1); hd = h.J['head']; g_ = (f * .70 - up * .68).normalized(); mo = hd + g_ * .150 - up * .035; cd = (f * .95 - up * .30).normalized(); tip = mo + cd * .15; F = tip + V((sh * .5, 0, -.035 + sh)) + f * .012; C = F - up * .115 + f * .012
            rest = h.J['nk'] + V((.13, -.02, -.10)); hold = h.J['nk'] + V((.10, -.06, .20)); nh = V(lerpp(tuple(rest), tuple(hold), e(t, 2.2, 2.7) * (1 - e(t, 6.95, 7.2)))); fh = V(lerpp(tuple(C), tuple(h.J['fk'] + V((.10, 0, .10))), e(t, 1.75, 2.3)))
            m_ = hd + V((.10, -.10, .05)); dr_ = m_ + V((.24, -.03, .14)); fh = V(lerpp(tuple(fh), tuple(dr_), kd)); fh = V(lerpp(tuple(fh), tuple(hd + V((-.22, -.1, .28))), e(t, 8.2, 8.5) * (1 - e(t, 8.58, 8.7)))); fh = V(lerpp(tuple(fh), tuple(hd + V((.42, -.25, .0))), e(t, 8.58, 8.70) * (1 - e(t, 9.05, 9.25))))
            h.pose(p, root, yaw, rz=rz, bulk=1.1, nh=nh, fh=fh)
        else:
            Jr, yr = upj(t); h.pose(sit, None, yr, bulk=1.1, joints=RM.fig(Jr, yr)); hd = h.J['head']; mo = hd; cd = f; F = C = hd; tip = mo
        N, G_ = h.J['nh'], h.J['fh']; lit = t >= .95; on = lit and t < 1.75
        cg(mo if t < 7.0 else AWAY, (0, math.asin(-cd.z), YAW)); zi((C + up * .085) if t < 2.0 else AWAY, (0, 0, YAW)); fl((C + up * .098) if on else AWAY, (0, .25 * math.sin(19 * t), 0)); fp.location = C + up * .135 - V((0, .03, 0)); fp.data.energy = (2.6 * (.8 + .2 * math.sin(33 * t)) * (1 - .7 * e(t, 1.2, 2))) if on else 0
        sp = max(0, 1 - abs(t - .27) / .06) + max(0, 1 - abs(t - .60) / .06); spark.location = C + up * .14 - V((0, .03, 0)); spark.data.energy = 4 * min(1, sp); strength('tip', 9 if t > 1.2 else 0)
        ph((N + V((.03, -.07, .05))) if 2.35 < t < 7.05 else V((.20, -.36, .385)), (0, 20 * D, .1) if 2.35 < t < 7.05 else (0, 75 * D, .2)); strength('scr', 1)
        if 7.1 < t < 8.64: th = K(t, (7.45, -118 * D), (8.2, -124 * D), (8.4, 20 * D)); HB(G_ - Euler((0, th, 0)).to_matrix() @ V((0, 0, .14)), (0, th, 0))
        elif 8.64 <= t < 8.96: q = (t - 8.64) / .32; HB(V(lerpp(tuple(G_), tuple(LA), q)) + up * .22 * math.sin(math.pi * q), (0, 14 * q, 0))
        else: HB(AWAY)
        for g, v in SH: q = t - 8.96; pz = LA.z + v.z * q - 4.9 * q * q; g((LA.x + v.x * min(q, .6), LA.y + v.y * min(q, .6), max(.01, pz)) if q > 0 else AWAY, (9 * min(q, .6), 7 * min(q, .6), 0))
        op = -.8 * e(t, 9.96, 10.12); D_['door'](op); D_['panel'].hide_render = op < -.01; hl = e(t, 10.10, 10.36); hall.location = (.5 - .42 * hl, 2.5 - .25 * hl, 1.5 + .62 * hl); hall.data.energy = -105 * op; strength('strip', 1.6 + 2.5 * e(t, 9.0, 9.2))
        A = ((.12, -2.9, 1.10), (-.53, 0, .90), 17.5)
        if t < 2.4:
            h_ = V(hd); q = e(t, 1.15, 2.4); A = ((.12, -2.9, 1.10), (tip.x - .09, 0, tip.z + .03), 17.5); cm = tuple(mix(x, y, q) for x, y in zip(A, ((-.52, Y, 1.40), (-.52, 0, 1.20), 25.0)))
        else:
            cm = Sp(t, (2.4, (-.52, Y, 1.40)), (7.0, (-.56, -7.6, 1.30)), (8.4, (-.45, -6.7, 1.15)), (9.1, (-.35, -6.5, 1.15)), (9.8, (-.20, -5.0, 1.22)), (10.2, (-.02, -2.9, 1.34)), (10.6, (.40, -.6, 1.40))), Sp(t, (2.4, (-.52, 0, 1.20)), (7.0, (-.56, 0, 1.12)), (8.4, (-.42, 0, 1.02)), (9.1, (-.35, 0, 1.00)), (9.8, (-.02, .8, 1.06)), (10.2, (.30, 1.6, 1.18)), (10.6, (.5, 2.4, 1.30))), Sp(t, (2.4, 25.0), (7.0, 23.0), (8.4, 24), (9.1, 25.), (9.8, 30.), (10.2, 37.), (10.6, 44.))
        roll = 3.2 * math.sin(2.4 * t) * e(t, 7.3, 7.9) * (1 - e(t, 9.0, 9.3)) + 4 * math.sin(16 * t) * e(t, 9.45, 9.7)
        return dict(cam=cm, roll=roll, shake=.03 * math.sin(60 * t) * (8.95 < t < 9.2) + .03 * math.sin(30 * t) * (t > 9.45), air=dict(halos=[(fp.location, .04, (1, .45, .14), .30)] if on else [], sat=.9, top=.75, gain=1.2, blur=.3, focus=30), figs=dict(hero=h))
    return upd
def s_mirror(c, cam):
    """he hangs over the sink, the big one in the mirror stands up and talks. On 3, 2, 1 he wipes his mouth and gets up BY HIMSELF, the big one shrinks to a normal reflection, the two match, fireworks behind him"""
    s_sink(c, cam); D_ = dict(LW.SK); h, w, HD, SY, SZ, WY, C0, W0, YB = (D_[k] for k in ('h', 'w', 'HD', 'SY', 'SZ', 'WY', 'C0', 'W0', 'YB')); Ls = [o for o in c.objects if o.type == 'LIGHT']; fw = [(o, o.data.energy) for o in Ls if o.data.color[0] > .95 and o.data.color[2] < .3]; m = MATS['firesky4']; b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0
    MZ, MW, MH = 1.86, 1.30, 1.30; HIT = (18.2, 18.705, 19.21); rc = random.Random(11); ck, ck2 = MATS['ckl'], MATS['ckd']; CR = []   # new cracks, one star per slam
    for O, n_, Lm in (((-.33, 2.02), 13, .62), ((.30, 1.72), 13, .62), ((-.02, 1.98), 22, 1.1)):
        q = Batch(c, 999)
        for k in range(n_):
            a_ = k / n_ * 6.283 + rc.uniform(-.2, .2); p0 = V((O[0], WY - .008, O[1])); L = rc.uniform(.35, 1) * Lm
            for j in range(6):
                p1 = p0 + V((math.cos(a_) * L / 6, 0, math.sin(a_) * L / 6)); a_ += rc.uniform(-.3, .3)
                if abs(p1.x) > MW / 2 - .02 or abs(p1.z - MZ) > MH / 2 - .02: break
                q.tube(p0, p1, .0032, ck, 4); q.tube(p0 + V((.005, 0, -.004)), p1 + V((.005, 0, -.004)), .0032, ck2, 4); p0 = p1
        CR.append(q.done())
    b.inputs['Emission Strength'].default_value = 0
    gl = gloss('burst', (.30, .40, .40), .05, .35); BU = []
    for k in range(46):
        x0, z0, sz = rc.uniform(-.6, .6), MZ + rc.uniform(-.6, .6), rc.uniform(.05, .17); me = bpy.data.meshes.new('bu'); me.from_pydata([V((sz * math.cos(a_), 0, sz * rc.uniform(.5, 1.3) * math.sin(a_))) for a_ in (rc.uniform(0, 1), rc.uniform(2, 3), rc.uniform(4, 5))], [], [(0, 1, 2)]); me.materials.append(gl); o = bpy.data.objects.new('bu', me); o.pass_index = 900 + k; c.objects.link(o); BU.append((o, V((x0, WY, z0)), V((x0 * 2.2 + rc.uniform(-1, 1) - .8, rc.uniform(-9, -3.5), (z0 - MZ) * 2.5 + rc.uniform(-.5, 1.5))), [rc.uniform(-14, 14) for _ in range(3)]))
    BT = 19.71; DV = lambda t: float(np.interp(t, [BT, 19.83, 20.45, 20.73], [0, .22, .72, 1.62])); burstL = light('SPOT', (-2.4, -1.6, 3.0), (0, .7, 1.8), 0, (.80, .88, 1), .04, c, 60, .5); burstR = light('SPOT', (1.3, 1.6, 2.7), (-.2, 0, 1.9), 0, (1, .25, .12), .04, c, 80, .5)
    under = [(o, o.data.energy) for o in Ls if abs(o.data.energy - 17) < .1]; tube_ = [(o, o.data.energy) for o in Ls if abs(o.data.energy - 62) < .1]; R0 = w.R / 1.42
    bend = P(lean=60, nk=38, nth=22, nkn=44, fth=-4, fkn=26); half = P(lean=40, nk=22, nth=14, nkn=30, fth=-6, fkn=18); proud = P(lean=-3, nk=0, nth=3, nkn=2, fth=-3, fkn=2, nsh=6, fsh=6, nel=14, fel=14); loom = P(lean=27, nk=30); wb = P(lean=66, nk=40); L3 = lambda a, b, k: V(lerpp(tuple(a), tuple(b), k))
    RUN = RM.Move('run2stop', .02, 1.1, 1.05, soft=1.6); q_ = RUN.at(11.04 - 10.38, (0, 0), math.pi / 2)[0]['hip']; RP = (-q_[0], .02 - q_[1]); LRJ = lambda J: {k: np.array(J[k if len(k) > 2 else (('n' if k[0] == 'r' else 'f') + k[1])]) for k in ('hip', 'neck', 'head') + tuple(q + w for q in 'lr' for w in 'pkftseh')}
    def entj(t):
        Jr = RUN.at(t - 10.38, RP, math.pi / 2)[0]; k = e(t, 10.86, 11.06); Jr = RM.drunk(Jr, math.pi / 2, lean=20 + 18 * e(t, 10.8, 11.04), roll=6 * math.sin(7 * t), head=14); Jb = LRJ(h.pose(bend, (0, .06), math.pi / 2, bulk=1.12)); Jr = RM.blend(Jr, Jb, k); hd = Jr['head']
        Jr = RM.arm(Jr, 'r', mix(np.array(hd) + np.array([.02, .15, -.10]), np.array([.265, SY - .06, SZ + .05]), e(t, 10.74, 10.98)), 1); return RM.arm(Jr, 'l', (-.265, SY - .06, SZ + .05), e(t, 10.66, 10.94))
    def upd(t, a):
        q = e(t, 10.5, 10.98); sk = .010 * math.sin(41 * t) * (t < 16.6); hv = (.5 - .5 * math.cos(2 * math.pi * (t - 11.05) / .55)) * (11.05 < t < 12.15); br = .5 - .5 * math.cos(2 * math.pi * (t - 12.2) / 1.25); br *= 12.2 < t < 15.9
        u = .45 * e(t, 15.75, 16.3) + .55 * e(t, 16.75, 17.75); p = mix(add(bend, lean=9 * hv - 5 * br, nk=8 * hv - 3 * br), half, min(1, u / .45)) if u <= .45 else mix(half, proud, (u - .45) / .55); y_ = mix(.06, .20, u)
        if t < 11.04:
            Jr = entj(t); h.pose(bend, None, math.pi / 2, bulk=1.12, joints=RM.fig(Jr, math.pi / 2))
        else:
            J = h.pose(p, (0, y_), math.pi / 2, bulk=1.12); fr = {s: V(J[s + 'h']) for s in 'nf'}; hd = V(J['head']); wipe = e(t, 16.05, 16.4) * (1 - e(t, 16.95, 17.35)); down = e(t, 17.0, 17.6); G0 = {'n': V((.265, SY - .06 + sk, SZ + .05)), 'f': V((-.265, SY - .06 - sk, SZ + .05))}
            nh = L3(G0['n'], fr['n'], down); fh = L3(L3(G0['f'], hd + V((-.10 + .10 * e(t, 16.45, 16.8), .15, -.07)), wipe), fr['f'], down); h.pose(p, (0, y_), math.pi / 2, bulk=1.12, nh=nh, fh=fh)
        r = e(t, 12.35, 13.35); sm = e(t, 16.75, 17.75); w.sc = mix(1.42, 1., sm); w.R = R0 * w.sc; pw = mix(mix(wb, loom, r), proud, sm); HT = L3((.05, WY + .55, 1.02), HD + V((0, -.12, -.02)) * e(t, 14.2, 15.0), r); sp_ = sum(math.exp(-((t - q) / .13) ** 2) for q in (12.95, 13.45, 14.85, 15.35)); HT = HT + V((.045 * math.sin(2.3 * (t - 12.4)), -.07 * sp_, -.05 * sp_)) * r * (1 - sm); w.pose(pw, (0, 2), -math.pi / 2, rz=1.0, bulk=1.25, breath=0); d = HT - w.J['head']
        x_, yy, z_ = d.x * (1 - sm), mix(2 + d.y, 2 * WY - y_, sm), 1.0 + d.z; J = w.pose(pw, (x_, yy), -math.pi / 2, rz=z_ if sm < .001 else None, bulk=mix(1.25, 1.12, sm), breath=0); zz = mix(z_, J['hip'].z, sm); J = w.pose(pw, (x_, yy), -math.pi / 2, rz=zz, bulk=mix(1.25, 1.12, sm), breath=0); n_, f_ = V(J['nh']), V(J['fh']); k = e(t, 16.75, 17.4)
        w.pose(pw, (x_, yy), -math.pi / 2, rz=zz, bulk=mix(1.25, 1.12, sm), breath=0, nh=L3((-.44, WY + .26, 1.10), n_, k), fh=L3((.48, WY + .26, 1.10), f_, k))
        [setattr(o.data, 'energy', x * (.02 + .5 * max([0] + [math.exp(-(t - q) * 7) for q in HIT if t >= q - .04]))) for o, x in fw]; [setattr(o, 'hide_render', t < q - .02) for o, q in zip(CR, HIT)]; yell = t >= 18.12
        if yell:   # he breaks out of the match: three slams with both hands on the glass, the head in front, bigger every time
            n = sum(t >= q - .05 for q in HIT); u_ = min((abs(t - q) for q in HIT)); wind = min(1, max(0, u_ - .06) / .12) if n < 3 else 0; g_ = min(1, (t - 18.10) / .10); w.sc = 1. + g_ * (.42 + .14 * (n > 1) + .22 * (n > 2)); w.R = R0 * w.sc
            jx, jz = .022 * math.sin(83 * t), .018 * math.cos(97 * t); HT = L3((.0, WY + 1.0, 1.95), (.02 + jx, WY + .30 + .22 * wind, 1.98 + .10 * wind - .05 * (n > 2) + jz), g_); pw = P(lean=30 - 16 * wind, nk=6 - 26 * wind, nth=10, nkn=20)
            w.pose(pw, (0, 2), -math.pi / 2, rz=1.0, bulk=1.4, breath=0); d = HT - w.J['head']; w.pose(pw, (d.x, 2 + d.y), -math.pi / 2, rz=1.0 + d.z, bulk=1.4, breath=0, nh=(-.42 + jx, WY + .07 + .40 * wind, 2.02 + .16 * wind), fh=(.42 + jx, WY + .07 + .40 * wind, 1.96 + .16 * wind))
            if t >= BT:   # fast out of the wall, slow motion in front of us, then right into the lens
                q = DV(t); g = e(t, BT, BT + .25); w.sc = 1.78; w.R = R0 * w.sc; dv = P(lean=30 + 48 * g, nk=6 - 40 * g, nth=10 + 10 * g, nkn=20, fth=-10, fkn=40); HT = V((-.05 - .55 * q, WY + .10 - 2.35 * q, 1.98 - .16 * q)); w.pose(dv, (0, 2), -math.pi / 2, rz=1.0, bulk=1.4, breath=0); d = HT - w.J['head']; hx = HT + V((-.72, -.40 - .30 * g, -.10 + .30 * g)); fx = HT + V((.62, -.35 - .45 * g, -.12)); w.pose(dv, (d.x, 2 + d.y), -math.pi / 2, rz=1.0 + d.z, bulk=1.4, breath=0, nh=hx, fh=fx)
            f_ = e(t, 18.18, 18.34); h.pose(add(proud, lean=-13 * f_, nk=-8 * f_, nth=10 * f_, nkn=14 * f_, nsh=26 * f_, fsh=26 * f_, nel=50 * f_, fel=50 * f_), (0, .20 - .16 * f_ - .05 * e(t, 19.2, 19.35)), math.pi / 2, bulk=1.12)
        [(setattr(o, 'hide_render', t < BT), setattr(o, 'location', p0 + v0 * .55 * max(0, DV(t) + .02) - V((0, 0, 1.6)) * max(0, DV(t)) ** 2), setattr(o, 'rotation_euler', [q * DV(t) * .8 for q in r0])) for o, p0, v0, r0 in BU]; [setattr(o, 'hide_render', t >= BT) for o in [D_['dirt']] + [o for o in c.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('ckl', 'ckd')] if t >= BT]
        fb = (t >= BT) * (1 + 1.2 * math.exp(-max(0, t - BT) * 9)); burstL.data.energy = 330 * fb; burstR.data.energy = 420 * fb
        fli = .35 if 12.3 < t < 12.42 or 12.55 < t < 12.62 or 14.2 < t < 14.28 or 16.62 < t < 16.7 else 1; [setattr(o.data, 'energy', x * fli) for o, x in tube_]; [setattr(o.data, 'energy', x * (.1 + .9 * r + .6 * e(t, 14.2, 15.) - .9 * sm) + x * 3.2 * yell) for o, x in under]
        cm = Sp(t, (10.5, (-1.9, -5.6, 1.60)), (11.0, tuple(C0)), (13.5, (-2.62, -3.9, 1.60)), (16.2, (-2.45, -3.6, 1.62)), (18.1, (-2.30, -3.3, 1.60)), (18.7, (-2.0, -2.9, 1.62)), (19.2, (-1.55, -2.3, 1.66)), (19.71, (-1.35, -2.05, 1.68)), (20.0, (-1.3, -2.9, 1.62)), (20.45, (-1.25, -3.3, 1.60)), (20.73, (-1.2, -3.35, 1.58))), Sp(t, (10.5, (.22, .4, 1.15)), (11.0, (.10, .8, 1.34)), (13.5, (.12, .8, 1.50)), (16.2, (.10, .85, 1.52)), (18.1, (.03, .9, 1.55)), (18.7, (.13, .95, 1.66)), (19.2, (-.02, 1.0, 1.78)), (19.71, (-.02, 1.0, 1.82)), (20.73, (-.10, 1.0, 1.84))), Sp(t, (10.5, 36.), (11.0, 30.5), (13.5, 29.), (16.2, 27.), (18.1, 26.), (18.7, 25.), (19.2, 25.), (19.71, 24.), (20.0, 34.), (20.45, 40.), (20.73, 42.))
        return dict(cam=cm, roll=3 * math.sin(16 * t) * (t < 11), shake=.05 * math.sin(60 * t) * max(0, 1 - abs(t - 11.05) / .18) + .07 * math.sin(55 * t) * max([0] + [math.exp(-(t - q) * 6) for q in HIT if t >= q - .04]), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.15), figs=dict(hero=h, mirror=w))
    return upd
def s_bath(c, cam):
    """the same bathroom on the clock of the cut-down reel. 31 Dec: he left the door open, so hard cold light falls in behind him and throws his shadow on the tiles; the tube burns stronger"""
    import cutclock as CC; U = s_mirror(c, cam); LW.SK['dirt'].pass_index = 999; door_ = light('SPOT', (1.40, -2.3, 1.42), (-.28, .95, 1.22), 0, (.72, .93, .88), .02, c, 50, .16); rim = light('AREA', (-1.5, .75, 2.5), (.1, .1, 1.2), 0, (.55, .72, 1.), .4, c); TB = [o for o in c.objects if o.type == 'LIGHT' and abs(o.data.energy - 62) < .1]
    def upd(t, a):
        v = CC.BATH + t - 710; i = CC.inner(v); r = U(i, i); k = 1 - .55 * e(v, 14.9, 16.0) - .25 * e(v, 17.9, 19.3); door_.data.energy = 0; rim.data.energy = 5; [setattr(o.data, 'energy', o.data.energy * 1.9) for o in TB]   # Anisagi 31 Dec: ONE light only, the tube above the mirror
        w = 1 - e(v, 13.94, 14.5); L, T_, F_ = r['cam']; r['cam'] = (L, tuple(V(T_) + V((.62 * w, 0, 0))), F_ + 3 * w); r['air'] = {**r['air'], 'gain': 1.24, 'halos': [((0, .9, 2.66), .30, (.55, .80, .72), .30)]}; return r
    return upd
def s_out(c, cam):
    """after the scream: the glass is gone. Flash 1: the hole in the wall, nobody in it. Flash 2: two shadows on the tiles, the second one far too big. Only light from outside, never a firework in the picture"""
    bf = LW.bottle_on_floor; LW.bottle_on_floor = lambda *a, **k: None; s_sink(c, cam); LW.bottle_on_floor = bf; D_ = dict(LW.SK); h, w, SY, SZ, WY = (D_[k] for k in ('h', 'w', 'SY', 'SZ', 'WY')); MZ, MW, MH = 1.86, 1.30, 1.30; rc = random.Random(4); strength('firesky4', 0); strength('tubeL', 0)
    m = MATS['firesky4']; b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    [setattr(o.data, 'energy', 0) for o in c.objects if o.type == 'LIGHT']; world((.05, .08, .13), .10)
    WM = [o for o in c.objects if o.type == 'MESH' and any(q and q.name.startswith('mirror') and 'dirt' not in q.name for q in o.data.materials)]; D_['dirt'].hide_render = True
    for o in c.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('ckl', 'ckd'): o.hide_render = True
    gl = gloss('rim', (.30, .42, .42), .06, .10); vs, fs = [], []
    for k in range(34):   # teeth of glass left in the frame
        a = k / 34 * 6.283; u, v_ = math.cos(a), math.sin(a); q = max(abs(u), abs(v_)); u, v_ = u / q * MW / 2, v_ / q * MH / 2; L = rc.uniform(.05, .26); T_ = V((-v_, 0, u)).normalized() * rc.uniform(.05, .10); p = V((u, WY - .01, MZ + v_)); i = len(vs); vs += [p + T_, p - T_, p + V((-u, 0, -v_)).normalized() * L + T_ * rc.uniform(-.9, .9)]; fs.append((i, i + 1, i + 2))
    me = bpy.data.meshes.new('teeth'); me.from_pydata(vs, [], fs); me.materials.append(gl); o = bpy.data.objects.new('teeth', me); o.pass_index = 950; c.objects.link(o)
    for k in range(40):   # the rest lies on the floor and in the sink
        x0, y0, sz = rc.uniform(-1.3, .9), rc.uniform(-1.6, .8), rc.uniform(.03, .10); me = bpy.data.meshes.new('fl'); me.from_pydata([(x0 + sz * math.cos(a_), y0 + sz * math.sin(a_), .012 + rc.uniform(0, .02)) for a_ in (rc.uniform(0, 1), rc.uniform(2, 3), rc.uniform(4, 5))], [], [(0, 1, 2)]); me.materials.append(gl); o = bpy.data.objects.new('fl', me); o.pass_index = 951; c.objects.link(o)
    rbox((-.5, WY - .1, 4.1), (9, .5, 1.02), gloss('ceil', (.006, .008, .010), 1.0, coat=0), c, r=0, idx=960)
    F1 = light('SPOT', (-1.5, -3.0, 2.5), (0, .9, 1.5), 0, (.80, .88, 1), .05, c, 70, .5); F1b = light('SPOT', (-.4, WY + .4, 2.9), (.1, 2.6, 1.2), 0, (.80, .88, 1), .1, c, 100, .6); F2 = light('SPOT', (1.6, -2.9, 1.5), (-1.1, .95, 1.6), 0, (.80, .88, 1), .012, c, 75, .4); base = P(lean=-3, nk=0, nth=3, nkn=2, fth=-3, fkn=2, nsh=6, fsh=6, nel=14, fel=14); cover = P(lean=22, nk=18, nth=16, nkn=30, fth=2, fkn=22)
    def upd(t, a):
        two = t >= 21.95; [setattr(o, 'visible_camera', False) for o in WM]; [setattr(o, 'hide_render', not two) for o in WM]
        f1 = sum(g * math.exp(-(t - q) * d) for q, g, d in ((21.233, 1., 2.8), (21.486, .8, 3.0)) if t >= q - .01) * (not two); f2 = .25 * (t >= 22.23) + sum(g * math.exp(-(t - q) * d) for q, g, d in ((22.244, 1., 1.8), (22.75, .7, 2.0), (23.255, .9, 1.6)) if t >= q - .01); F1.data.energy = 950 * f1; F1b.data.energy = 150 * f1; F2.data.energy = 1150 * f2; rd_ = e(t, 22.72, 22.78) * (1 - .55 * e(t, 23.2, 23.3)); F2.data.color = lerpp((.80, .88, 1), (1, .24, .13), rd_); rd1 = e(t, 21.46, 21.5); F1.data.color = lerpp((.80, .88, 1), (1, .34, .20), rd1)
        if not two:
            q = e(t, 21.35, 21.9); h.pose(mix(cover, base, q), (.27, .02 - .1 * (1 - q)), math.pi / 2, bulk=1.12); hd = V(h.J['head']); n_, g_ = V(h.J['nh']), V(h.J['fh'])
            h.pose(mix(cover, base, q), (.27, .02 - .1 * (1 - q)), math.pi / 2, bulk=1.12, nh=V(lerpp(tuple(hd + V((.10, .20, .02))), tuple(n_), q)), fh=V(lerpp(tuple(hd + V((-.12, .20, .04))), tuple(g_), q)))
            return dict(cam=((-1.7 + .1 * (t - 21), -3.4 + .25 * (t - 21), 1.62), (.10, 1.0, 1.60), 35), shake=.03 * math.sin(60 * t) * math.exp(-(t - 21) * 5), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.15), figs=dict(hero=h))
        tr = e(t, 23.36, 23.76); h.pose(add(base, lean=3 * tr, nk=4 * tr), (-.40, .10), math.pi / 2 + .9 * tr, bulk=1.12); lo = e(t, 22.3, 23.25); w.sc = 1.42; w.R = R1 * w.sc; yw = 51 * D; pw = P(lean=16 + 9 * lo, nk=16 + 15 * lo, nth=10, nkn=8, fth=-12, fkn=8); w.pose(pw, (-.62, -.50), yw, bulk=1.05); hip = V(w.J['hip'])
        w.pose(pw, (-.62, -.50), yw, bulk=1.05, nh=V(lerpp((-.66, -.46, 1.45), (-.42, -.20, 1.37), e(t, 22.75, 23.3))), fh=hip + V((-.05, -.05, .12)))   # one hand comes down on his shoulder, the other stays inside the outline
        return dict(cam=((-2.05, -3.75, 1.50), (-.80 + .03 * lo, .95, 1.50), 48 - 2 * lo), shake=.02 * math.sin(60 * t) * math.exp(-(t - 22.24) * 5), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.15), figs=dict(hero=h))
    R1 = w.R / 1.42; bpy.context.view_layer.update()
    for o in c.objects:   # the lamp of the second flash stands outside the right wall
        if o.type == 'MESH' and min((o.matrix_world @ V(q)).x for q in o.bound_box) > 1.5: o.visible_shadow = False
    return upd
FL = (21.232, 21.737, 22.243, 22.495, 22.748)   # flashes on the beat, the last one stays
def s_strobe(c, cam):
    """seen from the broken mirror: our guy faces us. Every flash the big one stands closer behind him, the last one is the hand slamming on his shoulder"""
    bf = LW.bottle_on_floor; LW.bottle_on_floor = lambda *a, **k: None; s_sink(c, cam); LW.bottle_on_floor = bf; D_ = dict(LW.SK); h, w, WY, m = (D_[k] for k in ('h', 'w', 'WY', 'm')); keep = set(id(o) for f_ in (h, w) for o in c.objects if o.type == 'MESH' and any(q and q.name.startswith(f_.name) and 'dirt' not in q.name for q in o.data.materials)); strobe_hide = [o for o in c.objects if id(o) not in keep]; [setattr(o, 'hide_render', True) for o in strobe_hide]; world((.03, .05, .09), .05)
    rbox((0, -3.0, 1.8), (7, .1, 3.8), m, c, r=0, idx=1); rbox((1.75, -1, 1.8), (.1, 5, 3.8), m, c, r=0, idx=3); rbox((-1.75, -1, 1.8), (.1, 5, 3.8), m, c, r=0, idx=4); rbox((0, -1, -.03), (5, 6, .06), MATS['ftile'], c, r=0, idx=2); dk = gloss('doork', (.012, .010, .010), 1., coat=0); rbox((.0, -2.93, 1.05), (.95, .06, 2.1), dk, c, r=0, idx=7); ir = MATS['pipeb']; b = Batch(c); [b.box((s_ * .52, -2.92, 1.08), (.09, .08, 2.2), ir) for s_ in (-1, 1)]; b.box((0, -2.92, 2.2), (1.13, .08, .09), ir); b.tube((-1.75, -2.9, 2.75), (1.75, -2.9, 2.75), .03, ir, 12); b.done()
    rbox((0, -1, 3.75), (7, 6, .1), gloss('ceil', (.006, .008, .010), 1., coat=0), c, r=0, idx=960)
    gl = gloss('rim2', (.30, .42, .42), .06, .16); rc = random.Random(9); SH = []
    for k in range(26):   # splinters still falling between us and him
        sz = rc.uniform(.012, .040); me = bpy.data.meshes.new('sp'); me.from_pydata([V((sz * math.cos(a_), 0, sz * math.sin(a_))) for a_ in (rc.uniform(0, 1), rc.uniform(2, 3), rc.uniform(4, 5))], [], [(0, 1, 2)]); me.materials.append(gl); o = bpy.data.objects.new('sp', me); o.pass_index = 900 + k; c.objects.link(o); SH.append((o, V((rc.uniform(-.7, .7), rc.uniform(-.1, .7), rc.uniform(1.4, 3.4))), rc.uniform(.5, 1.0), [rc.uniform(-9, 9) for _ in range(3)]))
    KY = light('SPOT', (-1.5, .9, 2.7), (0, -.5, 1.3), 0, (.80, .88, 1), .03, c, 70, .5); RM = light('SPOT', (1.5, -2.6, 2.9), (0, -.4, 1.6), 0, (1, .22, .10), .03, c, 75, .5); BG = light('SPOT', (-1.2, -1.3, 3.2), (.1, -3, 1.2), 0, (.45, .60, 1), .1, c, 90, .7); R1 = w.R / 1.42; base = P(lean=6, nk=4, nth=6, nkn=8, fth=-6, fkn=8, nsh=-4, fsh=-4, nel=12, fel=12)
    # where he stands at each flash: y, side, size of the lean, arms
    ST = ((None,), (-2.45, .30, 2), (-1.60, -.42, 10), (-1.05, .38, 18), (-.66, .30, 26))
    def upd(t, a):
        k = max([0] + [i for i, q in enumerate(FL) if t >= q - .01]); T0 = FL[k]; u = t - T0; last = k == 4; f_ = math.exp(-u * (9 if not last else 2.6)); en = f_ if not last else .42 + .85 * f_ + .5 * math.exp(-max(0, t - 23.254) * 6) * (t >= 23.245); red = k in (2,)
        KY.data.energy = 230 * en; KY.data.color = (1, .30, .18) if red else (.80, .88, 1); RM.data.energy = 520 * en; RM.data.color = (.80, .88, 1) if red else (1, .22, .10); BG.data.energy = 130 * en
        hit = math.exp(-u * 7) if last else 0; br = math.sin(2 * math.pi * 2.1 * t); jolt = -.10 * hit; tw = e(t, 23.25, 23.5)
        p = add(base, lean=4 * br + 16 * hit, nk=3 * br + 14 * hit - 6 * tw, nkn=18 * hit, fkn=18 * hit, nsh=10 * hit, fsh=10 * hit); h.pose(p, (.02 * math.sin(50 * t) * hit, -.12 + .10 * hit), math.pi / 2 + .30 * tw, bulk=1.12); hd, sh_ = V(h.J['head']), V(h.J['nk'])
        [setattr(o, 'hide_render', k == 0) for o in WM]
        if k:
            y, x, ln = ST[k]; w.sc = 1.42; w.R = R1 * w.sc; step = .16 * u if not last else 0; lo = e(t, 22.75, 23.1) if last else 0; pw = P(lean=ln + 20 * lo + 2 * br, nk=ln * .8 + 22 * lo, nth=16, nkn=14, fth=-12, fkn=12, nsh=12, fsh=12, nel=30, fel=30); rt = (x + .05 * lo, y + step - .10 * lo); w.pose(pw, rt, math.pi / 2, bulk=1.3)
            if last: n_ = V(lerpp((-.20, -.10, 2.25), tuple(sh_ + V((-.17, .12, .00))), min(1, (u + .02) / .07))); w.pose(pw, rt, math.pi / 2, bulk=1.3, nh=n_, fh=V((.62, -.35, 1.05 + .03 * br)))
            elif k == 3: w.pose(pw, rt, math.pi / 2, bulk=1.3, nh=V((.55, -.45, 2.35)), fh=V((-.62, -.70, 1.05)))
        q = t - 21.1; [(setattr(o, 'location', p0 - V((0, 0, vz * q))), setattr(o, 'rotation_euler', [x_ * q for x_ in r0])) for o, p0, vz, r0 in SH]
        z = (0, .06, .14, .24, .50)[k] + (.30 * u if last else .5 * u); cy = mix(3.2, 1.75, min(1, z)); tz = (1.30, 1.42, 1.52, 1.62, 1.62)[k]
        return dict(cam=((-.10 + .04 * math.sin(3 * t), cy, 1.42), (.10 * (k > 0), -.5, tz), 40), roll=(0, 2.5, -4, 5, -3)[k] + 3 * hit, shake=.05 * math.sin(60 * t) * math.exp(-u * 8) * (1.6 if last else .6), air=dict(halos=[], sat=1.08, top=.75, blur=0, focus=30, gain=1.2), figs=dict(hero=h))
    WM = [o for o in c.objects if o.type == 'MESH' and any(q and q.name.startswith('mirror') and 'dirt' not in q.name for q in o.data.materials)]
    return upd
def pic_dadphone(txt):
    """what stands on dad's phone: he knows"""
    from PIL import ImageDraw, ImageFont, Image as PI
    F = lambda z: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/Inter560.ttf'), z); W, H = 740, 1520; im = PI.new('RGB', (W, H), (8, 16, 20)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 170), fill=(26, 38, 45)); d.ellipse((40, 45, 130, 135), fill=(120, 135, 142)); d.text((165, 90), 'Son', font=F(62), fill=(240, 245, 246), anchor='lm')
    d.rounded_rectangle((90, 330, 705, 540), 34, fill=(0, 92, 75)); [d.text((128, 392 + 82 * i), s, font=F(56), fill=(240, 245, 246), anchor='lm') for i, s in enumerate(('i made your', 'favourite food today'))]; d.rounded_rectangle((35, 580, 560, 790), 34, fill=(38, 52, 60)); [d.text((73, 642 + 82 * i), s, font=F(62), fill=(240, 245, 246), anchor='lm') for i, s in enumerate(('cant make it.', 'sorry dad'))]
    d.rounded_rectangle((25, 850, 715, 990), 60, fill=(38, 52, 60), outline=(90, 110, 118), width=4); d.text((60, 920), txt, font=F(64), fill=(255, 255, 255), anchor='lm'); d.rectangle((0, 1040, W, H), fill=(20, 28, 33))
    for y, n in ((1075, 10), (1185, 9), (1295, 7)): [d.rounded_rectangle((W / 2 - n * 36 + k * 72 + 5, y, W / 2 - n * 36 + k * 72 + 67, y + 92), 12, fill=(62, 76, 84)) for k in range(n)]
    d.rounded_rectangle((190, 1405, 550, 1490), 12, fill=(62, 76, 84)); return picture('dadphone' + txt, im, .25, 1.0)
def food(c, p, k=1.):
    """his son's favourite food: rice, dark red curry, coriander"""
    r = random.Random(int(p[0] * 100)); b = Batch(c); ri, cu, ch, gr = gloss('rice', (.85, .78, .62), .6, bumps=.9, coat=0), gloss('curry', (.36, .075, .012), .12), gloss('chunk', (.50, .20, .06), .3, bumps=.4), gloss('cori', (.07, .26, .04), .6, coat=0); x, y, z = p; z += .012
    b.blob((x - .024 * k, y + .026, z + .012), (.055 * k, .050 * k, .034 * k), ri, 24); b.blob((x + .018 * k, y - .034, z + .006), (.068 * k, .050 * k, .018 * k), cu, 24)
    for i in range(46): a, q = r.uniform(0, 6.283), r.random() ** .5; b.blob((x - .024 * k + .052 * k * q * math.cos(a), y + .026 + .047 * k * q * math.sin(a), z + .012 + .034 * k * math.sqrt(max(0, 1 - q * q))), (.0052, .0024, .0022), ri, 6)
    for i in range(6): b.blob((x + .018 * k + r.uniform(-.045, .045), y - .036 + r.uniform(-.028, .028), z + .021), (r.uniform(.009, .014), r.uniform(.008, .012), .009), ch, 10)
    for i in range(9): b.box((x + r.uniform(-.05, .07), y + r.uniform(-.04, .04), z + .024 + (.018 if i % 2 else 0) * (r.random() < .4)), (.008, .005, .0015), gr, rot=(r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 3)), r=.0004)
    return b.done()
def s_dad(c, cam):
    """dad at the table he laid for two, only the phone lights him. a = 0-3 s: thumb types, stops, a tear runs down and drops on the glass"""
    import importlib.util as iu; sp = iu.spec_from_file_location('dcend', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../dad-calling-end/common.py')); cm_ = iu.module_from_spec(sp); sp.loader.exec_module(cm_)
    world((.10, .07, .05), .10); wp = wallpaper('dadwall', (.20, .15, .10), (.12, .085, .055)); rbox((0, 1.75, 1.6), (7, .1, 3.4), wp, c, r=0, idx=1); rbox((0, .5, -.03), (6, 6, .06), wood('dadfl', (.12, .07, .04)), c, r=0, idx=2)
    rich.frame(c, (.50, 1.68, 1.86), .42, .34, rich.pic_family(), 3); WC(c, -.22, 2.05, y=1.69, hour=8.07); table2(c, .72, .42, w=.86, d=.80); [rich.plate2(c, (x, y, .765), .25, False) for x, y in ((.94, .42), (.52, .16))]; [food(c, (x, y, .765)) for x, y in ((.94, .42), (.52, .16))]; rich.chair2(c, 1.38, .46, -1); rich.chair2(c, -.02, .42, 1); beer(c, (.80, .68, .76), 1.0, 'green', .6, seed=8)
    ruined('dad', tee=(.05, .13, .14), k=.25); d_ = Actor('dad', c, sc=1.06, tee=(.05, .13, .14), shorts=(.06, .055, .06), pants=True, shoes=(.16, .09, .05), cap=(.22, .14, .08), emit=0); hunch(d_, .10); TE = cm_.Tears(c, .1530 * 1.06); body = gloss('phb', (.02, .02, .025), .2); scr = gloss('phs', (.55, .75, .85), .2, 3.0); PS = {k: pic_dadphone(k) for k in ('', 'its|', 'its okay|', 'its okay, son|', 'its okay, son')}; PH = grp(c, lambda: (rbox((0, 0, 0), (.082, .010, .165), body, c), card(c, (0, -.0066, 0), .074, .152, PS[''], idx=970))); PC = [o_ for o_ in c.all_objects if o_.pass_index == 970][0]; DR = new(ball(), gloss('dropg', (.60, .81, 1.), .05, .25), c, 999)
    GL = light('SPOT', AWAY, None, 0, (.62, .82, 1), .05, c, 120, .8); WR = light('SPOT', (-1.3, 1.3, 2.4), (.0, .4, 1.1), 190, (1, .58, .26), .05, c, 60, .6); light('SPOT', (1.9, -.8, 2.8), (1.1, .9, .9), 130, (1, .6, .3), .1, c, 70, .8); sit = P(lean=14, nk=20, nth=86, nkn=84, fth=82, fkn=82); yw = -.22
    def upd(t, a):
        a = t - 75; sob = max(0, math.sin(2 * math.pi * 1.9 * a)) * e(a, 1.0, 1.7); PC.data.materials[0] = PS['' if a < 1.0 else 'its|' if a < 1.25 else 'its okay|' if a < 1.6 else 'its okay, son|' if a < 2.45 or (a * 1.9) % 1 < .5 else 'its okay, son']; p = add(sit, lean=3.5 * sob + 5 * e(a, 1.2, 2.6), nk=3 * sob + 5 * e(a, 1.2, 2.6)); d_.pose(p, (.0, .42), yw, rz=.52, bulk=1.08); hd = V(d_.J['head']); f = V((math.cos(yw), math.sin(yw), 0)); sd = V((-f.y, f.x, 0)); q = hd + f * .43 - V((0, 0, .31)); q0 = V((q.x, q.y, 1.0 if False else q.z))
        pup = f * math.sin(.75) + V((0, 0, math.cos(.75))); tap = .012 * max(0, math.sin(2 * math.pi * 5 * a)) * (a < .9 or a > 3.05); d_.pose(p, (.0, .42), yw, rz=.52, bulk=1.08, nh=q + sd * (.128 - tap * 2) - pup * .075 - V((0, 0, .03)), fh=q - sd * .128 - pup * .075 - V((0, 0, .03))); PH(q, (-.75, 0, yw - math.pi / 2)); GL.location = q + V((0, 0, .03)) + f * .02; GL.rotation_euler = (V(hd) - GL.location).to_track_quat('-Z', 'Y').to_euler(); GL.data.energy = 17 * (1 + .06 * math.sin(37 * a))
        TE(hd, yw, (a - .80) / .45, .75 < a < 2.6, tip=-.12); up = V((0, 0, 1)); n = -f * math.cos(.75) + up * math.sin(.75); q_ = q - sd * .021 + pup * .0215; st = hd + f * .135 - up * .125 - sd * .03; pt = q_ + n * .012 + V((0, 0, -.004)) - (-f * math.sin(.75) * -1 + up * math.cos(.75)) * .012; k = max(0, min(1, (a - 2.02) / .56)); dp = st.lerp(pt, k ** 1.7); DR.matrix_world = Matrix.Translation(dp if a > 1.98 else V((0, 0, -9))) @ Matrix.Diagonal((.0062, .0062, .0062 * (1.7 if k < 1 else .45), 1))
        A = (V((.66, -3.1, 1.24)), V((.62, .42, 1.12)), 40.); B = (V((.40, -1.02, 1.10)), V((.20, .38, 1.12)), 33.); C_ = (q + n * .25 + up * .02 - sd * .06, q, 46.); D_ = (q + n * .215, q, 44.)
        bp = q + sd * .018 + pup * .004; S_ = (bp + n * .215, bp, 21.); M_ = (V((.64, -2.35, 1.20)), V((.52, .42, 1.10)), 40.)   # his son's words, back out to the table for two, in on the tear, down with it
        go = lambda x, y, k, ka=None, arc=V((0, 0, 0)): (x[0].lerp(y[0], k) + arc * math.sin(math.pi * k), x[1].lerp(y[1], k if ka is None else ka), mix(x[2], y[2], k)); mv = go(S_, D_, e(a, 0, .5)); mv = go(mv, M_, e(a, .22, 1.12) ** 1.3, e(a, .22, .95), V((.10, -.10, .12))); mv = go(mv, B, e(a, .95, 1.95)); k2 = e(a, 1.85, 2.62); mv = go(mv, C_, k2, min(1, k2 * 1.25), V((0, -.16, 0))); mv = go(mv, D_, e(a, 2.4, 3.1))
        return dict(cam=(tuple(mv[0]), tuple(mv[1]), mv[2]), shake=0, air=dict(halos=[], sat=1.05, top=.7, blur=0, focus=30, gain=1.25), figs=dict(hero=d_))
    return upd
SETS = ((0, 10.5, s_move), (10.5, 20.9, s_mirror), (20.9, 70, s_strobe), (70, 99, s_dad), (99, 120, lambda c, cam: __import__('date31').s_date(c, cam)))
if __name__ == '__main__' and any(int(q) >= 4000 for q in sys.argv[2].split(',') if q):
    sys.modules['draft'] = sys.modules['__main__']; import full, story, hook, opening, throw, dash, vomit; SETS = SETS + story.SETS + ((300, 320, hook.s_hook), (400, 420, hook.s_hook2), (500, 520, opening.s_open), (600, 620, throw.s_throw), (700, 710, dash.s_dash), (710, 730, s_bath), (730, 740, vomit.s_vomit))
if __name__ == '__main__':
    out = sys.argv[1]; NS = [int(q) for q in sys.argv[2].split(',') if q] if ',' in sys.argv[2] else [n for n in range(int(sys.argv[2]), int(sys.argv[3])) if not (30 < n < 82 and n % 5)];   # under the phone every 5th picture is enough
    os.makedirs(out, exist_ok=True); cur = None; reelkit.NOW['act'] = lambda t: t; import shutil, time
    for n in NS:
        t = 730 + (n - 9700) / FP if n >= 9700 else 710 + (n - 9100) / FP if n >= 9100 else 700 + (n - 9000) / FP if n >= 9000 else 600 + (n - 8000) / FP if n >= 8000 else 500 + (n - 7000) / FP if n >= 7000 else 400 + (n - 6000) / FP if n >= 6000 else 300 + (n - 5000) / FP if n >= 5000 else 200 + (n - 4000) / FP if n >= 4000 else 100 + (n - 3000) / FP if n >= 3000 else (75 + (n - 2000) / FP if n >= 2000 else times.OLD(n / FP)) if FINAL else n / FP; i = next(k for k, s in enumerate(SETS) if s[0] <= t + 1e-6 < s[1]); T0 = time.time(); dst = os.path.join(out, 'f%04d.png' % n)
        if os.path.exists(dst): continue
        if i != cur:
            for q in (stickfig._me, MATS): q.clear()
            stickfig._id[0], stickfig._fid[0] = 100, 1000; cm = setup(W_, H_, 1, SPP); fn = SETS[i][2](coll('b'), cm); cur = i
        NOW['t'] = t; r = fn(t, t); loc, tgt, fov = r['cam']; s = r.get('shake', 0); d = V((s * .5, 0, s)); look(cm, V(loc) + d, V(tgt) + d, fov, r.get('roll', 0)); tmp = dst + '.w.png'; shoot(tmp, **(dict(ink=9, inkz=11, thin=3) if FINAL else dict(ink=3, inkz=9, thin=3)))
        air(tmp, **r['air']); r.get('after', lambda q: 0)(tmp); os.replace(tmp, dst); print(n, '%.1f' % (time.time() - T0), flush=True)
