"""MIRROR YEAR, cheapest moving draft of the 18 s teaser (30 Dec). python3 draft.py OUTDIR first last  -> small pictures at 12 a second; draft_join.py adds phone, words, sky, sound.
Times in seconds: drop = 18.2"""
import low
from low import *
import numpy as np, times, low as LW, reelkit, stick_stage, stickfig
FP = int(os.environ.get('MY_FPS', 12)); W_, H_, SPP = [int(q) for q in os.environ.get('MY_SIZE', '360,640,4').split(',')]; FINAL = FP == 24; GOOD = reelkit.gait
PENV = ['ELECTRICITY', 'BANK', 'LANDLORD']
def envelope(i):
    from PIL import ImageDraw
    im = rich._im(440, 340, (208, 200, 178), 20 + i, .8); d = ImageDraw.Draw(im); d.rectangle((60, 150, 270, 250), fill=(232, 230, 222), outline=(120, 112, 100), width=4); [d.line((78, y, 230, y), fill=(110, 104, 100), width=6) for y in (178, 200, 222)]; d.line((0, 0, 220, 120, 440, 0), fill=(150, 140, 118), width=5); d.rectangle((300, 40, 410, 90), outline=(180, 30, 22), width=7); return picture('env%d' % i, im, .85)
LW.pic_bill = lambda i: envelope(i % 3)
def wallnotice(c, p, w, h, m, *a, **k):   # nobody pins his own bills inside: only the calendar stays on the wall
    if m.name.startswith('env'): return
    PIN(c, p, w, h, m, *a, **k)
PIN = LW.pinned; LW.pinned = wallnotice; WC = LW.wallclock; LW.wallclock = lambda c, x, z, **k: WC(c, x, z, **{**k, 'hour': 11.985})
def strength(name, v):
    for m in bpy.data.materials:
        if m.name.split('.')[0] == name: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = v
def lerpp(a, b, k): return mix(a, b, max(0, min(1, k)))
def e(t, a, b): return ss((t - a) / (b - a))
AWAY = (0, 0, -9)
def s_move(c, cam):
    s_den(c, cam, 'wide'); D_ = dict(LW.SK); h, fl, zi, cg, fp, ph = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph')); S1, S2 = D_['lamp']; E1, E2 = S1.data.energy, S2.data.energy; [setattr(o, 'hide_render', True) for q in (D_['G1'], D_['G2']) for o in q.objs]; [setattr(h.hand[k], 'hide_render', False) for k in 'nf']; [setattr(o, 'scale', o.scale * 1.0) for o in []]
    fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and o.data.energy > 50][0]; HB = grp(c, lambda: beer(c, (0, 0, 0), 1.25, 'green', .3, seed=40)); spark = light('POINT', AWAY, None, 0, (1, .72, .4), .01, c); hall = light('AREA', (.5, 2.5, 1.5), (.3, .3, .9), 0, (.70, .92, .78), .8, c); LA = V((.06, -.42, .62))
    rn = random.Random(3); envs = [card(c, (.30 + rn.uniform(-.16, .16), -.86 + rn.uniform(-.13, .10), .02 + .012 * i), .22, .17, envelope(i % 3), rot=(-1.35 + rn.uniform(-.1, .25), 0, rn.uniform(-.9, .9)), curl=.05) for i in range(15)]
    cr = gloss('glassb', (.03, .30, .08), .1, .3); SH = [(grp(c, lambda: rbox((0, 0, 0), (rn.uniform(.02, .05), .008, rn.uniform(.02, .05)), cr, c)), V((rn.uniform(-1.4, 1.8), rn.uniform(-1.5, .6), rn.uniform(.3, 2.4)))) for _ in range(16)]
    f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); H0 = V((-.98, .66, .55)); sit = P(lean=44, nk=42, nth=84, nkn=80, fth=78, fkn=68); drink = P(lean=4, nk=-28, nth=84, nkn=80, fth=78, fkn=68); thr = P(lean=30, nk=-10, nth=80, nkn=82, fth=70, fkn=70); gag = P(lean=52, nk=40, nth=30, nkn=50, fth=6, fkn=34)
    def upd(t, a):
        lampk = 0 if t < 1.05 else (.25 + .75 * e(t, 1.3, 2.0)) * (.35 if 1.12 < t < 1.2 or 1.42 < t < 1.5 else 1); lampk *= 3.2 if 8.95 <= t < 9.03 else (0 if t >= 9.03 else 1); S1.data.energy = E1 * lampk; S2.data.energy = E2 * lampk; strength('bulbk', 9 * lampk); strength('shade3', .95 * lampk); fill.data.energy = 8 + 54 * e(t, 1.0, 2.2) + 25 * e(t, 9.0, 9.1)
        # body: sits, drinks, throws, gags, runs
        kd = e(t, 7.0, 7.5) * (1 - e(t, 8.15, 8.45)); kt = e(t, 8.2, 8.5) * (1 - e(t, 9.0, 9.3)); p = mix(sit, drink, kd); p = mix(p, thr, kt); sh = .012 * math.sin(47 * t) + .008 * math.sin(31 * t); root = (H0.x, H0.y); yaw = YAW; rz = H0.z; nh = fh = None
        if t < 9.45:
            if t > 9.1: q = e(t, 9.1, 9.4); p = mix(sit, gag, q); root = lerpp((H0.x, H0.y), (-.45, .05), q); rz = mix(H0.z, .74, q)
            h.pose(p, root, yaw, rz=rz, bulk=1.1); hd = h.J['head']; g_ = (f * .70 - up * .68).normalized(); mo = hd + g_ * .150 - up * .035; cd = (f * .95 - up * .30).normalized(); tip = mo + cd * .15; F = tip + V((sh * .5, 0, -.035 + sh)) + f * .012; C = F - up * .115 + f * .012
            rest = h.J['nk'] + V((.13, -.02, -.10)); hold = h.J['nk'] + V((.10, -.06, .20)); nh = V(lerpp(tuple(rest), tuple(hold), e(t, 2.2, 2.7) * (1 - e(t, 6.95, 7.2)))); fh = V(lerpp(tuple(C), tuple(h.J['fk'] + V((.10, 0, .10))), e(t, 1.75, 2.3)))
            m_ = hd + V((.10, -.10, .05)); dr_ = m_ + V((.24, -.03, .14)); fh = V(lerpp(tuple(fh), tuple(dr_), kd)); fh = V(lerpp(tuple(fh), tuple(hd + V((-.22, -.1, .28))), e(t, 8.2, 8.5) * (1 - e(t, 8.58, 8.7)))); fh = V(lerpp(tuple(fh), tuple(hd + V((.42, -.25, .0))), e(t, 8.58, 8.70) * (1 - e(t, 9.05, 9.25))))
            if t > 9.05: nh = V(lerpp(tuple(nh), tuple(hd + g_ * .19), e(t, 9.05, 9.25)))
            h.pose(p, root, yaw, rz=rz, bulk=1.1, nh=nh, fh=fh)
        else:
            u = (t - 9.45) / .17; gp, x, z = GOOD(u); d = V((.95, 1.15, 0)); yr = math.atan2(d.y, d.x); k = min(1.15, (t - 9.45) / .95); pos = V((-.45, .05, 0)) + d * k; gp = add(gp, lean=20 + 6 * math.sin(9 * t), nk=14); h.pose(gp, (pos.x + .05 * math.sin(11 * t), pos.y), yr, bulk=1.1); hd = h.J['head']; h.pose(gp, (pos.x + .05 * math.sin(11 * t), pos.y), yr, bulk=1.1, nh=hd + d.normalized() * .17 - up * .05); mo = hd; cd = f; F = C = hd; tip = mo
        N, G_ = h.J['nh'], h.J['fh']; lit = t >= .95; on = lit and t < 1.75
        cg(mo if t < 7.0 else AWAY, (0, math.asin(-cd.z), YAW)); zi((C + up * .085) if t < 2.0 else AWAY, (0, 0, YAW)); fl((C + up * .098) if on else AWAY, (0, .25 * math.sin(19 * t), 0)); fp.location = C + up * .135 - V((0, .03, 0)); fp.data.energy = (2.6 * (.8 + .2 * math.sin(33 * t)) * (1 - .7 * e(t, 1.2, 2))) if on else 0
        sp = max(0, 1 - abs(t - .27) / .06) + max(0, 1 - abs(t - .60) / .06); spark.location = C + up * .14 - V((0, .03, 0)); spark.data.energy = 4 * min(1, sp); strength('tip', 9 if t > 1.2 else 0)
        ph((N + V((.03, -.07, .05))) if 2.35 < t < 7.05 else V((.20, -.36, .385)), (0, 20 * D, .1) if 2.35 < t < 7.05 else (0, 75 * D, .2)); strength('scr', 1)
        if 7.1 < t < 8.64: th = K(t, (7.45, -118 * D), (8.2, -124 * D), (8.4, 20 * D)); HB(G_ - Euler((0, th, 0)).to_matrix() @ V((0, 0, .14)), (0, th, 0))
        elif 8.64 <= t < 8.96: q = (t - 8.64) / .32; HB(V(lerpp(tuple(G_), tuple(LA), q)) + up * .22 * math.sin(math.pi * q), (0, 14 * q, 0))
        else: HB(AWAY)
        for g, v in SH: q = t - 8.96; pz = LA.z + v.z * q - 4.9 * q * q; g((LA.x + v.x * min(q, .6), LA.y + v.y * min(q, .6), max(.01, pz)) if q > 0 else AWAY, (9 * min(q, .6), 7 * min(q, .6), 0))
        op = .75 * e(t, 10.12, 10.32); D_['door'](op); D_['panel'].hide_render = op > .01; hall.data.energy = 170 * op; strength('strip', 1.6 + 2.5 * e(t, 9.0, 9.2))
        A = ((.12, -2.9, 1.10), (-.53, 0, .90), 17.5)
        if t < 2.4:
            h_ = V(hd); q = e(t, 1.15, 2.4); A = ((.12, -2.9, 1.10), (tip.x - .09, 0, tip.z + .03), 17.5); cm = tuple(mix(x, y, q) for x, y in zip(A, ((-.52, Y, 1.40), (-.52, 0, 1.20), 25.0)))
        else:
            cm = Sp(t, (2.4, (-.52, Y, 1.40)), (7.0, (-.56, -7.6, 1.30)), (8.4, (-.45, -6.7, 1.15)), (9.1, (-.35, -6.5, 1.15)), (9.8, (-.42, -3.4, 1.30)), (10.2, (-.40, -1.3, 1.36)), (10.6, (.38, .1, 1.36))), Sp(t, (2.4, (-.52, 0, 1.20)), (7.0, (-.56, 0, 1.12)), (8.4, (-.42, 0, 1.02)), (9.1, (-.35, 0, 1.00)), (9.8, (.05, 1.0, 1.10)), (10.2, (.35, 1.6, 1.20)), (10.6, (.5, 2.4, 1.30))), Sp(t, (2.4, 25.0), (7.0, 23.0), (8.4, 24), (9.1, 25.), (9.8, 34.), (10.2, 42.), (10.6, 46.))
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
    BT = 19.71
    under = [(o, o.data.energy) for o in Ls if abs(o.data.energy - 17) < .1]; tube_ = [(o, o.data.energy) for o in Ls if abs(o.data.energy - 62) < .1]; R0 = w.R / 1.42
    bend = P(lean=60, nk=38, nth=22, nkn=44, fth=-4, fkn=26); half = P(lean=40, nk=22, nth=14, nkn=30, fth=-6, fkn=18); proud = P(lean=-3, nk=0, nth=3, nkn=2, fth=-3, fkn=2, nsh=6, fsh=6, nel=14, fel=14); loom = P(lean=27, nk=30); wb = P(lean=66, nk=40); L3 = lambda a, b, k: V(lerpp(tuple(a), tuple(b), k))
    def upd(t, a):
        q = e(t, 10.5, 10.98); sk = .010 * math.sin(41 * t) * (t < 16.6); hv = (.5 - .5 * math.cos(2 * math.pi * (t - 11.05) / .55)) * (11.05 < t < 12.15); br = .5 - .5 * math.cos(2 * math.pi * (t - 12.2) / 1.25); br *= 12.2 < t < 15.9
        u = .45 * e(t, 15.75, 16.3) + .55 * e(t, 16.75, 17.75); p = mix(add(bend, lean=9 * hv - 5 * br, nk=8 * hv - 3 * br), half, min(1, u / .45)) if u <= .45 else mix(half, proud, (u - .45) / .55); y_ = mix(.06, .20, u)
        if t < 10.95: gp, _, _ = GOOD((t - 10.5) / .17); h.pose(add(gp, lean=18), (.15 * (1 - q), mix(-1.7, .06, q)), math.pi / 2, bulk=1.12)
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
            if t >= BT:
                q = (t - BT); HT = V((jx - .05, WY + .10 - 2.6 * q, 1.95 + jz)); w.pose(pw, (0, 2), -math.pi / 2, rz=1.0, bulk=1.4, breath=0); d = HT - w.J['head']; w.pose(pw, (d.x, 2 + d.y), -math.pi / 2, rz=1.0 + d.z, bulk=1.4, breath=0, nh=(-.50, WY - .35 - 3 * q, 1.95), fh=(.40, WY - .35 - 3 * q, 1.80))
            f_ = e(t, 18.18, 18.34); h.pose(add(proud, lean=-13 * f_, nk=-8 * f_, nth=10 * f_, nkn=14 * f_, nsh=26 * f_, fsh=26 * f_, nel=50 * f_, fel=50 * f_), (0, .20 - .16 * f_ - .05 * e(t, 19.2, 19.35)), math.pi / 2, bulk=1.12)
        [(setattr(o, 'hide_render', t < BT), setattr(o, 'location', p0 + v0 * max(0, t - BT + .02) - V((0, 0, 4.9)) * max(0, t - BT) ** 2), setattr(o, 'rotation_euler', [q * (t - BT) for q in r0])) for o, p0, v0, r0 in BU]; [setattr(o, 'hide_render', t >= BT) for o in [D_['dirt']] + [o for o in c.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('ckl', 'ckd')] if t >= BT]
        fli = .35 if 12.3 < t < 12.42 or 12.55 < t < 12.62 or 14.2 < t < 14.28 or 16.62 < t < 16.7 else 1; [setattr(o.data, 'energy', x * fli) for o, x in tube_]; [setattr(o.data, 'energy', x * (.1 + .9 * r + .6 * e(t, 14.2, 15.) - .9 * sm) + x * 3.2 * yell) for o, x in under]
        cm = Sp(t, (10.5, (-1.0, -6.2, 1.55)), (11.0, tuple(C0)), (13.5, (-2.62, -3.9, 1.60)), (16.2, (-2.45, -3.6, 1.62)), (18.1, (-2.30, -3.3, 1.60)), (18.7, (-2.0, -2.9, 1.62)), (19.2, (-1.55, -2.3, 1.66)), (19.8, (-1.35, -2.0, 1.68))), Sp(t, (10.5, (.1, .8, 1.2)), (11.0, (.10, .8, 1.36)), (13.5, (.12, .8, 1.50)), (16.2, (.10, .85, 1.52)), (18.1, (.03, .9, 1.55)), (18.7, (.13, .95, 1.66)), (19.2, (-.02, 1.0, 1.78)), (19.8, (-.02, 1.0, 1.82))), Sp(t, (10.5, 34.), (11.0, 29.5), (13.5, 29.), (16.2, 27.), (18.1, 26.), (18.7, 25.), (19.2, 25.), (19.8, 24.))
        return dict(cam=cm, roll=3 * math.sin(16 * t) * (t < 11), shake=.05 * math.sin(60 * t) * max(0, 1 - abs(t - 11.05) / .18) + .07 * math.sin(55 * t) * max([0] + [math.exp(-(t - q) * 6) for q in HIT if t >= q - .04]), air=dict(halos=[], sat=1.0, top=.75, blur=0, focus=30, gain=1.15), figs=dict(hero=h, mirror=w))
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
SETS = ((0, 10.5, s_move), (10.5, 20.5, s_mirror), (20.5, 99, s_out))
if __name__ == '__main__':
    out = sys.argv[1]; NS = [int(q) for q in sys.argv[2].split(',') if q] if ',' in sys.argv[2] else [n for n in range(int(sys.argv[2]), int(sys.argv[3])) if not (30 < n < 82 and n % 5)];   # under the phone every 5th picture is enough
    os.makedirs(out, exist_ok=True); cur = None; reelkit.NOW['act'] = lambda t: t; import shutil, time
    for n in NS:
        t = times.OLD(n / FP) if FINAL else n / FP; i = next(k for k, s in enumerate(SETS) if s[0] <= t + 1e-6 < s[1]); T0 = time.time(); dst = os.path.join(out, 'f%04d.png' % n)
        if os.path.exists(dst): continue
        if i != cur:
            for q in (stickfig._me, MATS): q.clear()
            stickfig._id[0], stickfig._fid[0] = 100, 1000; cm = setup(W_, H_, 1, SPP); fn = SETS[i][2](coll('b'), cm); cur = i
        NOW['t'] = t; r = fn(t, t); loc, tgt, fov = r['cam']; s = r.get('shake', 0); d = V((s * .5, 0, s)); look(cm, V(loc) + d, V(tgt) + d, fov, r.get('roll', 0)); tmp = dst + '.w.png'; shoot(tmp, **(dict(ink=9, inkz=11, thin=3) if FINAL else dict(ink=3, inkz=9, thin=3)))
        air(tmp, **r['air']); os.replace(tmp, dst); print(n, '%.1f' % (time.time() - T0), flush=True)
