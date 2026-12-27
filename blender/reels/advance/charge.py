"""ADVANCE, 15.13 to 25 s: the drop and the king's fight. One hit on every beat, black people on white dust, only king, boy and flag have a colour.
setup(locals of s_field) gives act(t) -> what upd needs. Time: inside every beat the picture is slow right after the hit and fast into the next one (tau), so contacts sit exactly on the beat."""
import math, random, types
from reelkit import *
from rich import *
from warkit import *
import hitfx as H
BT = .5385; B = lambda k: .07 + BT * k; PI = math.pi
# where his words fall (s). The roar lies in the quiet part BEFORE the drop (Anisagi, 27 Dec); J1 = the mix of the voice, its quiet word is laid .45 s earlier. Everything from 10 to 15.13 s hangs on these numbers
VOX = {'J1': dict(say=10.17, I=11.88, SAID=12.45, ADV=13.04, GOD=14.06, DAM=14.55)}['J1']; SCREAM = VOX['I'] - .07
def tau(t, slow=.34):
    k = math.floor((t - .07) / BT); u = (t - .07) / BT - k; return B(k + slow * u + (1 - slow) * u ** 2.7)
def run(ph, lean=24, amp=1.):
    """a full sprint: ph in radians, one round = one beat, a foot lands on every half beat"""
    leg = lambda a: (14 + 50 * amp * math.sin(a), 16 + 74 * amp * max(0, math.cos(a)) ** 1.2 + 14 * max(0, -math.sin(a)))
    (a, b), (c, d) = leg(ph), leg(ph + PI); return dict(lean=lean, nk=-8, nth=a, nkn=b, fth=c, fkn=d)
def near(x, w): return math.exp(-(x / w) ** 2)
def setup(q):
    N = types.SimpleNamespace(**q); N.kx = [0.]; c = N.c; king, boy, men, hel, fk = N.king, N.boy, N.men, N.hel, N.fk
    [N.lit.objects.link(o) for o in (N.kcl.o, N.tab.o, king.head, N.sword, N.fur_.o, boy.tee, boy.head, bpy.data.objects[N.bh.name]) if o.name not in N.lit.objects]
    blk = mat('fightblk', (.014, .014, .017), 0, .85); spear = [Limb(2, blk, c, fid()) for _ in range(9)]; tipm = [obj(join([(*sweep([(0, 0, 0, .042), (0, 0, .30, .003)], n=1, seg=6), 0)], 'tip%d' % i, [blk]), c, idx=fid()) for i in range(9)]
    esw = [obj(swordmesh(blk, blk, blk), c, idx=fid()) for _ in range(3)]; esh = obj(shieldmesh(blk, blk, blk), c, idx=fid()); runm = {f: [join(warrior('run', f, 4, run=2 * PI * i / 10), 'cr%d%d' % (f, i), [blk] * 4) for i in range(10)] for f in (False, True)}
    gal = [join(horse(None, 14, walk=i / 16), 'gal%d' % i, [blk]) for i in range(16)]; hrs = obj(gal[0], c, idx=fid()); kn_ = [join(warrior('kneel', False, i), 'crk%d' % i, [blk] * 4) for i in range(3)]; crowd = [obj(runm[False][0], c, idx=999) for _ in range(26)]
    n = 60; vs = []; R0, R1 = 1.12, 1.62
    for i in range(n + 1): a = 2 * PI * .92 * i / n; w = (i / n) ** 1.3; vs += [(R1 * math.cos(a), R1 * math.sin(a), .02 * w), ((R1 - (R1 - R0) * w) * math.cos(a), (R1 - (R1 - R0) * w) * math.sin(a), -.02 * w)]
    me = bpy.data.meshes.new('sweepring'); me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); me.materials.append(mat('ringm', (.45, .62, 1.), 3.2)); ringo = obj(me, c, idx=999)
    mine = [o.o for o in spear] + tipm + esw + [esh, hrs, ringo] + crowd
    def off(): [setattr(o, 'hide_render', True) for o in mine]
    off()
    def lance(i, hand, d, back=.75, fore=1.35):
        d = V(d).normalized(); a, b = V(hand) - d * back, V(hand) + d * fore; spear[i].o.hide_render = tipm[i].hide_render = False; spear[i].put([a, b], .020); tipm[i].matrix_world = Matrix.Translation(b) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    def blade(i, hand, ang): esw[i].hide_render = False; N.hold(esw[i], hand, (math.cos(ang), 0, math.sin(ang)))
    def man(m, h, x, y, yaw, p, rz=None, nh=None, fh=None):
        """a black soldier: pose, helmet, no cloak"""
        N.show(m, True); Q = m.pose(p, (x, y), yaw, rz=rz, nh=nh, fh=fh, breath=0); on_head(h, Q, 1., up=.02, k=1.05); h.matrix_world = h.matrix_world @ Matrix.Rotation(yaw, 4, 'Z'); return Q
    def fallen(m, h, x, y, yaw, s, vx=3.2, vz=2.6, spin=1., z0=.95, vy=0.):
        """thrown by a blow: s = seconds since the contact. A real throw (gravity), bends round the blow first, arms and legs come after, lands on his back, bounces once and lies"""
        T = (vz + math.sqrt(vz * vz + 2 * 9.8 * (z0 - .17))) / 9.8; u = min(1, s / T); z = z0 + vz * s - 4.9 * s * s if s < T else .17 + max(0, .75 * (s - T) - 4.9 * (s - T) ** 2); f = V((math.cos(yaw), math.sin(yaw), 0)); w = vx * (min(s, T) + .22 * (1 - math.exp(-max(0, s - T) * 6)))
        bend_ = math.sin(PI * min(1, u * 1.3)) if u < .77 else 0; fl = math.sin(9 * min(s, T) + 1)
        p = P(lean=-88 * ss(u * 1.15) * spin + 30 * near(s, .07), nk=34 * bend_ - 10, nth=72 * bend_ + 24, nkn=30 + 46 * bend_, fth=52 * bend_ + 6, fkn=16 + 30 * abs(fl) * bend_, nsh=60 + 80 * u, nel=26, fsh=40 + 95 * u, fel=34)
        return man(m, h, x - f.x * w, y - f.y * w + vy * min(s, T), yaw, p, rz=z)
    def kg(t, p, x, y, yaw, ho, ang, wind=(-.6, .1, .3), rz=None, out=-.10, far=False, d3=None):
        """the king: ho = both hands from his neck (forward, up), ang = where the blade points, degrees"""
        N.show(king, True); J = king.pose(p, (x, y), yaw, rz=rz, breath=0); f = V((math.cos(yaw), math.sin(yaw), 0)); s_ = V((f.y, -f.x, 0)); a = ang * PI / 180; d = V(d3).normalized() if d3 is not None else (f * math.cos(a) + V((0, 0, math.sin(a))) + s_ * .06).normalized(); h = J['neck'] + f * ho[0] + V((0, 0, ho[1])) + s_ * -out
        J = king.pose(p, (x, y), yaw, rz=rz, breath=0, nh=h, fh=h - d * .11); N.kingly(J, yaw, wind, t); N.kcl.put(J, yaw, wind, t * 1.6, L=.98, sc=1.08, open_=98); N.hold(N.sword, J['nh'], d); N.sword.matrix_world = N.sword.matrix_world @ Matrix.Scale(1.12, 4); N.kx[0] = J['neck'].x; return J, d
    def mob(t, x0, v, y=(4., 15.), n=26, foe=0, seed=1, span=11., back=False):
        """the others, far behind him, running. foe = how many of them come from the other side"""
        r = random.Random(seed)
        for i, o in enumerate(crowd):
            o.hide_render = i >= n
            if i >= n: continue
            e = i < foe; w = -1 if e else 1; yy = r.uniform(*y); sp = v * r.uniform(.85, 1.1); x = x0 + ((r.uniform(0, 2 * span) + w * sp * t) % (2 * span)) - span; o.data = runm[e][int((t / BT + r.random()) * 10) % 10]; o.location = (x, yy, rise(yy, x)); o.rotation_euler = (0, 0, (PI if e else 0) + r.uniform(-.15, .15)); o.scale = (1.02,) * 3
    def boyrun(t, x, y, ph, lean=26, flagd=(-.14, .03, 1.), dip=0., rz=None, p=None, lift=.10):
        N.show(boy, True); Bp = p or P(**run(ph, lean)); J = boy.pose(Bp, (x, y), 0, rz=rz, breath=0); g = J['neck'] + V((.24, -.09, -.16)); d = V(flagd).normalized(); J = boy.pose(Bp, (x, y), 0, rz=rz, breath=0, nh=g, fh=g + d * .20); N.boyly(J, 0, t, lift=lift); N.flag.w, N.flag.h = 1.22, .84; N.flag.put(g - d * .55, g + d * 1.55, (-1, .05, .10), t * 1.3, droop=.16); N.beltcrown(J, (-.01, -.165, -.02), (.10, .42, .3)); return J
    kd = lambda *ks: lambda x: K(x, *ks)
    def shot1(t, o):
        """the roar, while the music is gone: grey, only him. Head down, sword low; it goes up on ADVANCE; the camera jumps closer on every word; behind him his men get off their knees"""
        I_, S_, A_, G_, D_ = (VOX[k] for k in ('I', 'SAID', 'ADV', 'GOD', 'DAM')); up = K(t, (S_ - .10, 0), (S_ + .05, .16, 'o'), (A_ - .16, .20), (A_ + .02, 1, 'o')); br = 1 + .5 * (t > G_) + .5 * (t > D_)
        p = mix(P(lean=26, nk=26, nth=34, nkn=26, fth=-24, fkn=10), P(lean=-9 - 3 * br, nk=-24 - 4 * br, nth=30, nkn=16, fth=-22, fkn=6), up); p['lean'] += .8 * br * math.sin(t * 46) * up; kg(t, p, 0, 0, 0, mix((.16, -.36), (.20, .52), up), mix(-38, 82, up) + 2.5 * br * math.sin(t * 40) * up, wind=(-.5 - .15 * br, .15, .25 + .1 * br))
        boyrun(t, -1.35, 1.5, 0, p=P(lean=-4, nk=-8, nth=16, nkn=4, fth=-14, fkn=2)); mob(.001, -5.2, 3.6, y=(3.2, 12.), n=22, seed=3, span=5.2)
        for i, o_ in enumerate(crowd): u = (t - A_ - .30 - .10 * (i % 9)) / .16; o_.data = kn_[i % 3] if u < 0 else runm[False][2]; o_.scale = (1.02, 1.02, 1.02 if u < 0 else .72 + .30 * ss(u))
        z, zz = [K(t, (I_, a0), (I_ + .10, a1, 'o'), (S_ - .03, a1 * .98, 'l'), (S_ + .05, a1 * .84, 'o'), (A_ - .04, a1 * .81, 'l'), (A_ + .05, a2, 'o'), (G_ - .02, a2 * .93, 'l'), (G_ + .06, a3, 'o'), (D_ - .02, a3 * .99, 'l'), (D_ + .06, a4, 'o'), (B(28), a4 * .96, 'l')) for a0, a1, a2, a3, a4 in ((.92, .84, 1.02, .66, .44), (1.32, 1.32, 1.56, 1.72, 1.78))]
        hs = sum(a * math.exp(-(t - k) * 8) for k, a in ((S_, .022), (A_, .055), (G_, .035), (D_, .05)) if t >= k); o.update(cam=((-.1, -5.0 * z, .42 + .25 * (1 - z)), (.02, 0, zz), 44), roll=K(t, (A_ - .02, 0), (A_ + .05, -2.5, 'o'), (G_ - .02, -2.5), (G_ + .05, 3, 'o'), (D_ - .02, 3), (D_ + .05, -5, 'o')), shake=hs * math.cos(t * 92) + .009 * br * up * math.sin(t * 70))
        o['caps'] = pop('I', (.5, .815), 1.8, t, I_, S_ - .03) + pop('I SAID', (.5, .815), 2., t, S_ - .03, A_ - .03) + pop('ADVANCE,', (.5, .815), 2.5, t, A_ - .03, G_ - .03) + pop('GOD', (.5, .815), 2.4, t, G_ - .03, D_ - .03) + pop('DAMMIT!', (.5, .815), 2.7, t, D_ - .03, B(28) - .02)
    def shot1b(t, o):
        """THE DROP: white, and everybody runs. The king first, the boy with the flag right behind him, arrows from the front; a man falls beside them on each beat"""
        T = tau(t); go = T - B(28); x = -2.7 + 3.4 * go * (go + .10) / (go + .22); ph = 2 * PI * (T - B(27.75)) / BT; kg(t, P(**run(ph, 32)), x, 0, 0, (-.22, -.10), 198 + 6 * math.sin(ph), wind=(-.9, .15, .35)); hit_ = lambda k: T - B(k)
        boyrun(t, x - 1.02 + .10 * math.sin(T * 3), .55, ph + 2.2, lean=24, flagd=(-.10 + .10 * math.sin(ph), .03, 1.)); mob(T, x - 1.5, .35, y=(3., 11.), n=26, seed=3, span=4.2)
        for i, (k, dx, y_) in enumerate(((29, .92, 1.15), (30, -.55, 1.5))):
            s_ = hit_(k); xh = -2.7 + 3.4 * (B(k) - B(28)) * .93 + dx; h_ = V((xh + .12, y_ - .1, 1.28)); a_ = V((-1, -.05, -.16)).normalized()
            if s_ < 0: Q = man(men[i], hel[i], xh + 3.4 * s_, y_, 0, P(**run(ph + 1 + i, 20))); blade(i, Q['nh'], .9)
            else: fallen(men[i], hel[i], xh, y_, 0, s_, -.9, 1.7); blade(i, V((xh - .3 - 1.5 * s_, y_, 1.4 + 2 * s_ - 4.9 * s_ * s_)), .9 + 9 * s_)
            if s_ < .02: lance(i, h_ - a_ * (22 * max(0, -s_)), a_, .5, .3)
        for i in range(5):   # arrows past the lens, always some
            u = (T * 2.1 + i * .37) % 1; a_ = V((-1, .02 * i, -.14)).normalized(); lance(i + 2, V((x + 4.2 - 8.4 * u, (-1.5, .9, -1.0, 2.2, 3.4)[i], (1.95, 2.2, .75, 1.7, 2.3)[i] - .9 * u)), a_, .35, .35)
        k2 = t - B(28); cx = x - .28; o.update(cam=((cx + K(t, (B(28), .9), (B(31), -.2)), K(t, (B(28), -3.2), (B(28) + .16, -5.0, 'o'), (B(29), -4.7), (B(30), -4.4), (B(31), -4.0)), K(t, (B(28), .75), (B(31), .42))), (cx, 0, 1.38), 48), roll=2.5 * math.sin(PI * (T - B(28)) / BT / 2)); o['flash'] = 1 - (k2 + .02) / .12
        o['hits'] = [(B(28), V((-2.7, -.1, .10)), (0, 0, 1), 3)] + [(B(k), V((-2.7 + 3.4 * (B(k) - B(28)) * .93 + dx, y_, 1.25)), (-1, 0, .4), 0) for k, dx, y_ in ((29, .92, 1.15), (30, -.55, 1.5))]
    def shot2(t, o):
        """beside him: a spear breaks on his shoulder, two men go down, he doesn't slow"""
        T = tau(t); D0 = -2.7; x = D0 + 3.3 * (T - B(31)); ph = 2 * PI * (T - B(31)) / BT; p = P(**run(ph, 27)); l_ = max(near(T - B(32), .10), near(T - B(33), .12)); p = mix(p, P(lean=30, nk=-10, nth=66, nkn=56, fth=-46, fkn=10), l_); r_ = near(T - B(31), .13); p = mix(p, P(lean=42, nk=-22, nth=50, nkn=44, fth=-44, fkn=12), r_); p['tw'] = 26 * r_
        ang = kd((B(31), 208), (B(31.45), 226), (B(31.8), 222), (B(32), 372, 'i'), (B(32.35), 452, 'o'), (B(32.72), 470), (B(33), 368, 'i'), (B(33.3), 306, 'o'), (B(34), 262))(T); ho = (kd((B(31), -.24), (B(31.8), -.20), (B(32), .40, 'i'), (B(32.4), .10), (B(32.72), -.04), (B(33), .42, 'i'), (B(33.4), .24), (B(34), -.2))(T), kd((B(31), -.22), (B(31.8), -.42), (B(32), -.04, 'i'), (B(32.4), .42), (B(32.72), .46), (B(33), -.02, 'i'), (B(33.4), -.38), (B(34), -.28))(T)); J, d = kg(t, p, x, 0, 0, ho, ang, wind=(-.95, .12, .42))
        X0 = D0 + 3.3 * BT + 1.06; s = T - B(32); q_ = max(0, -s); sh = V((x + .30, -.06, 1.30)) if T < B(31) else V((D0 + .34, -.06, 1.30))
        if s < 0:
            br = max(0, T - B(31)); Q = P(lean=10 - 26 * ss(br / .12), nk=-8, nth=34, nkn=24, fth=-38, fkn=10); hx = X0 + 1.5 * max(0, B(31) - T) + .10 * ss(br / .1); hnd = V((hx - .52, -.10, 1.18 + .16 * ss(br / .15))); man(men[0], hel[0], hx, .05, PI, Q, nh=hnd, fh=hnd + V((.42, .06, -.02)))
            if br == 0: lance(0, hnd, (-1, 0, .07), .8, max(.4, hnd.x - (x + .34)))
            else:
                lance(0, hnd, (-1, 0, .55), .8, .42); tipm[0].hide_render = True
                for i, (v, w) in enumerate(((V((-1.2, -1.3, 2.6)), 13), (V((.4, -2.0, 3.3)), -17), (V((-.3, .9, 2.0)), 9))): a = V((math.cos(w * br + i), .2, math.sin(w * br + i))); P0 = V((D0 + .62 + .3 * i, -.1, 1.30)) + v * br - V((0, 0, 4.9 * br * br)); spear[i + 1].o.hide_render = False; spear[i + 1].put([P0 - a * .24, P0 + a * .24], .021)
        else: fallen(men[0], hel[0], X0, .05, PI, s, .5, 5.4, vy=.5)
        X1 = D0 + 3.3 * 2 * BT + 1.05; s = T - B(33)
        if s < 0: u = K(T, (B(32), 0), (B(32.7), 1)); hh = V((X1 - .10 + 2.2 * -s - .22, -.12, 1.62 + .22 * u)); man(men[1], hel[1], X1 - 2.2 * s, .12, PI, mix(P(**run(-ph, 16)), P(lean=-6, nk=-6, nth=44, nkn=20, fth=-30, fkn=10), u), nh=hh, fh=hh + V((.08, .1, -.08))); blade(0, hh, PI - 1.2 + 2.2 * u)
        else: fallen(men[1], hel[1], X1, .12, PI, s, 1.7, .4, z0=.9)
        mob(T - B(31), x + 1., 3.3, y=(5., 16.), n=24, foe=11, seed=5); boyrun(t, x - 2.0, 2.4, ph, lean=22) if T > B(32.3) else N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t)
        cx = x + .50; o.update(cam=((cx - .30, K(T, (B(31), -4.2), (B(32), -3.7, 'i'), (B(32.5), -4.3), (B(33), -3.7, 'i'), (B(34), -4.2)), .62), (cx, 0, 1.22), 47), roll=2.2 * math.sin(PI * (T - B(31)) / BT / 2)); C = J['neck'] + V((ho[0], 0, ho[1]))
        for k_, a0, a1 in ((32, -118, 52), (33, 104, -42)):
            s = t - B(k_)
            if -.03 < s < .16: e = min(1, (s + .05) / .08); o['slash'].append((C, .60, 1.30, a0, a0 + (a1 - a0) * e, (30, 60, 170), 1. * (1 - max(0, s) / .16)))
        o['hits'] = [(B(31), V((D0 + .62, -.1, 1.30)), (.3, 0, 1), 0), (B(32), V((X0 - .15, -.1, 1.25)), (.8, 0, .7), 1), (B(33), V((X1 - .1, -.1, 1.35)), (.6, 0, .5), 1)]
    def shot3(t, o):
        """a shield is kicked in, then a rider is pulled off his horse and slammed into the mud"""
        T = tau(t); x = kd((B(33.9), -1.3), (B(34), -.92, 'l'), (B(34.5), -.70), (B(35.3), .0), (B(36), .15), (B(37), .32))(T); ph = 2 * PI * (T - B(33.75)) / BT; kc = near(T - B(34), .12) if T < B(34) else near(T - B(34), .17); p = P(**run(ph, 14)); st = K(T, (B(34.2), 0), (B(34.8), 1)); p = mix(p, P(lean=2, nk=-20, nth=40, nkn=40, fth=-36, fkn=14), st); p = mix(p, P(lean=-24, nk=22, nth=98, nkn=4, fth=-14, fkn=10), kc)
        pl = K(T, (B(35), 0), (B(36), 1, 'i')); rc = K(T, (B(34.6), 0), (B(35), 1, 'i')); p = mix(p, P(lean=-10, nk=-20, nth=34, nkn=20, fth=-30, fkn=8), rc); p = mix(p, P(lean=46, nk=6, nth=66, nkn=66, fth=-40, fkn=22), pl * ss((B(37.6) - T) / .5))
        J, d = kg(t, p, x, 0, 0, mix((-.10, -.30), (-.2, -.44), st), mix(214, 236, st), wind=(-.8, .10, .35)); X2 = x + .95 if T < B(34) else .05; s = T - B(34)
        if s < 0: hh = V((X2 + .02 - .4 * s - .34, -.05, 1.0)); man(men[2], hel[2], X2 + .10 - .6 * s, .05, PI, P(lean=20, nk=-4, nth=46, nkn=46, fth=-34, fkn=20), nh=hh, fh=hh + V((.1, .1, .1))); esh.hide_render = False; N.shield(esh, hh + V((-.07, -.02, 0)), (-1, -.42, .05))
        else: fallen(men[2], hel[2], .15, .05, PI, s, 3.6, 2.4); esh.hide_render = s > .9; esh.matrix_world = Matrix.Translation(V((-.05, -.3, 1.0)) + V((2.6, -1.2, 3.3)) * s - V((0, 0, 4.9 * s * s))) @ Euler((s * 7, s * 15, .4)).to_matrix().to_4x4()
        hx = kd((B(34), 6.2), (B(35), .95, 'l'), (B(36), -2.6, 'l'), (B(37), -6., 'l'))(T); hrs.hide_render = T > B(36.9); hrs.data = gal[int(T * 38) % 16]; hrs.matrix_world = Matrix.Translation((hx, .62, .05 + .10 * abs(math.sin(T * 13)))) @ Matrix.Rotation(PI, 4, 'Z') @ Matrix.Rotation(-.07 * math.sin(T * 13), 4, 'Y') @ Matrix.Scale(1.12, 4)
        s = T - B(35); RY = P(lean=6, nk=0, nth=78, nkn=70, fth=78, fkn=70)
        if s < 0: hh = V((hx - .55, .30, 2.45)); man(men[3], hel[3], hx + .05, .62, PI, RY, rz=1.86, nh=hh, fh=hh + V((.1, .2, -.3))); lance(8, hh, (-1, -.05, -.22), .7, 1.2)
        else:   # his hand has him by the collar: off the saddle, high, and down on his back on the beat. The horse runs on without him
            z = 1.86 + 2.5 * pl * (1 - pl) - 1.69 * pl; af = max(0, T - B(36)); z += .20 * math.sin(min(PI, af * 9)) * (af > 0); L_ = near(af, .16) if pl >= 1 else pl; px = mix(1.0, x + .42, pl)
            Q = man(men[3], hel[3], px, .62 * (1 - pl) - .05 * pl, PI, P(lean=6 - 94 * ss(pl), nk=-24 * pl, nth=78 + 22 * L_ - 50 * (pl - L_), nkn=70 - 40 * L_, fth=78 + 8 * L_ - 70 * (pl - L_), fkn=70 - 30 * L_, nsh=70 + 40 * pl, nel=40, fsh=60 + 70 * pl, fel=40), rz=z)
            if T < B(36.45): J = king.pose(p, (x, 0), 0, breath=0, nh=Q['neck'] + V((-.03, -.10, -.02)), fh=J['fh'])
            N.kingly(J, 0, (-.8, .1, .35), t); N.kcl.put(J, 0, (-.8, .10, .35), t * 1.6, L=.98, sc=1.08, open_=98); N.hold(N.sword, J['fh'], d)
        mob(T - B(31), x + 1., 3., y=(5., 16.), n=24, foe=13, seed=8); N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t)
        cx = K(T, (B(33.9), -.45), (B(34.4), -.20), (B(35), .20), (B(36), .55), (B(37), .75)); o.update(cam=((cx + .45, K(T, (B(33.9), -4.7), (B(34), -4.1, 'i'), (B(35), -5.2), (B(36), -4.5, 'i'), (B(37), -4.7)), .34), (cx, 0, K(T, (B(34), 1.10), (B(35), 1.45), (B(36), .95, 'i'))), 45), roll=-2.5 * near(T - B(34), .2) + 3 * near(T - B(36), .2))
        o['hits'] = [(B(34), V((-.1, -.15, 1.05)), (1, 0, .3), 0), (B(36), V((x + 1.0, -.1, .15)), (0, 0, 1), 2)]
    def cape(p, k):
        """his cape sweeps over the lens: k -1 .. 0 comes in from the right and covers everything, 0 .. 1 leaves to the left"""
        if abs(k) >= 1: return
        import numpy as np
        from PIL import Image, ImageFilter
        im = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; H_, W_ = im.shape[:2]; Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32); X /= W_; Y /= H_; e = X + .05 * np.sin(Y * 5 + 1) + .035 * np.abs(np.sin(Y * 19)) + .55 * (Y - .5); q = -k * 1.5
        m = np.clip((e - q) / .10 + .5, 0, 1) if k < 0 else np.clip((q + 1. - e) / .10 + .5, 0, 1); f_ = e * 15 + k * 9 + .35 * np.sin(Y * 4); sh = .30 + .34 * (.5 + .5 * np.sin(f_)) ** 1.5 + .16 * (.5 + .5 * np.sin(f_ * 2.3 + 2)); c_ = np.stack([.10 * sh, .17 * sh, .62 * sh], -1) + .02
        o_ = Image.fromarray((np.clip(im * (1 - m[..., None]) + c_ * m[..., None], 0, 1) * 255).astype(np.uint8)); s_ = o_.resize((max(8, W_ // 24), H_)).resize((W_, H_), Image.BICUBIC); Image.composite(s_, o_, Image.fromarray((m * 150).astype(np.uint8))).save(p)
    ANG = [a * PI / 180 for a in (192, 152, 114, 62, 28, -12)]
    def shot4(t, o):
        """the music holds its breath. Spears close round him, he bends his knees; one full turn on the beat and the whole ring falls"""
        sl = K(t, (B(37), 0), (B(39), 1.6 * BT, 'o'), (B(41.6), 2.35 * BT, 'l'), (B(42), 3. * BT, 'i'), (B(42.35), 3.15 * BT, 'o'), (B(44), 5. * BT, 'i')); st_ = lambda *v: K(t, (B(37), v[0]), *[q for k, a_, b_ in ((38, v[0], v[1]), (39, v[1], v[2]), (40, v[2], v[3])) for q in ((B(k) - .07, a_, 'l'), (B(k) + .05, b_, 'o'))], (B(41.7), v[4], 'l')); cl = st_(0, .45, .78, .95, 1.); wu = K(t, (B(40), 0), (B(41.6), 1)); sp = K(t, (B(41.72), 0), (B(42.12), 1, 'l')); a = 2 * PI * sp; yaw = -.55 - 1.0 * wu * (1 - sp) + a
        p = mix(P(lean=10, nk=-6, nth=34, nkn=30, fth=-26, fkn=16), P(lean=20, nk=-22, nth=62, nkn=74, fth=-40, fkn=46), wu * (1 - ss(max(0, t - B(42)) / .5))); p['lean'] += 2.2 * math.sin(t * 6.5) * (1 - wu); dv = V((math.cos(yaw - .5 + .5 * sp), math.sin(yaw - .5 + .5 * sp), -.02 + .25 * (1 - wu) * -1)); J, d = kg(t, p, 0, 0, yaw, mix((.12, -.42), (.30, -.18), wu), 0, wind=(-.5 * math.cos(yaw) - .3 * math.sin(yaw) * sp, -.5 * math.sin(yaw), .15 + .45 * math.sin(PI * sp)), d3=dv)
        for i, an in enumerate(ANG):
            u = V((math.cos(an) * .74, math.sin(an) * 1.05, 0)); hit_ = B(41.80) + .30 * ((an + .55 + 1.0) % (2 * PI)) / (2 * PI); s = 0 if t < hit_ else (min(t - hit_, .10) + max(0, min(t - hit_ - .10, .24)) * .55 + max(0, t - hit_ - .34) * 1.1); R_ = 3.3 - 1.62 * cl + .05 * math.sin(t * 9 + i); yw = math.atan2(-u.y, -u.x); m, h = men[i], hel[i]
            if s == 0: st = math.sin(sl * 11 + i) * (1 - cl); hh = u * (R_ - .42) + V((0, 0, 1.12)); man(m, h, u.x * R_, u.y * R_, yw, P(lean=16, nk=-4, nth=40 + 16 * st, nkn=34, fth=-30 + 16 * st, fkn=16), nh=hh, fh=hh + u * .40); lance(i, hh, V((-u.x, -u.y, .10 + .03 * math.sin(i * 2.))), .75, .95)
            else: q_ = ss(s / .12); yf = math.atan2(-u.y * .30, -math.copysign(max(abs(u.x), .7), u.x)); yw += ((yf - yw + PI) % (2 * PI) - PI) * q_; fallen(m, h, u.x * R_, u.y * R_, yw, s, 1.35 + .3 * math.sin(i * 3.), 3.3 + .5 * math.cos(i * 5.)); hh = V((u.x, u.y, 0)) * (R_ - .4 + 2.6 * s) + V((0, 0, 1.12 + 3.2 * s - 4.9 * s * s)); lance(i, V((hh.x, hh.y, max(.05, hh.z))), (math.cos(s * 11 + i), .3, math.sin(s * 11 + i)), .6, .6); 
        ringo.hide_render = not B(41.80) < t < B(42.12) + .09; ringo.matrix_world = Matrix.Translation(J['neck'] + V((0, 0, -.20))) @ Matrix.Rotation(.34, 4, 'X') @ Matrix.Rotation(yaw - 2 * PI * .92, 4, 'Z') @ Matrix.Scale(1.0, 4)
        mob(sl, 0, 1.4, y=(8., 18.), n=22, foe=12, seed=9); N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t); pu = K(t, (B(37), 0), (B(41.7), 1, 'l')); k2 = max(0, t - B(42))
        dd = st_(6.6, 5.2, 4.0, 2.9, 2.35); out_ = K(t, (B(41.74), 0), (B(41.95), 1, 'o')); dd = mix(dd, 6.6 + .5 * k2, out_); px = st_(-1.5, -.9, -.4, .1, .35) * (1 - out_); o.update(cam=((px, -dd, mix(.70, .95, pu) * (1 - out_) + .62 * out_), (0, 0, mix(st_(1.12, 1.18, 1.26, 1.38, 1.46), 1.35, out_)), 45), roll=st_(0, -1.5, 1.5, -2, -3.5) * (1 - out_)); o['shake'] += sum(.022 * math.exp(-(t - B(k)) * 12) * math.cos((t - B(k)) * 90) for k in (38, 39, 40) if t >= B(k)); o['hits'] = [(B(42), V((0, -.3, .10)), (0, 0, 1), 3)]
    def shot5(t, o):
        """the flag goes down with the boy. A hand takes the pole. Up again, both of them in one picture"""
        fa = K(t, (B(43.65), 0), (B(44.35), 1, 'i')); up = K(t, (B(44.62), 0), (B(45), 1, 'i')); T = tau(t); x = kd((B(43), -1.7), (B(44.1), -.30, 'o'))(t); ph = 2 * PI * (t - B(43)) / BT; w = ss(fa * 1.4)
        fd = mix(mix((-.14, .03, 1.), (.90, -.05, .26), fa), (.05, .02, 1.), up); fd = (fd[0], fd[1], fd[2] + .06 * math.exp(-max(0, t - B(45)) * 6) * math.sin(max(0, t - B(45)) * 30)); down = P(lean=44, nk=10, nth=78, nkn=96, fth=6, fkn=84); stand = P(lean=-6, nk=-14, nth=26, nkn=6, fth=-24, fkn=4); Bp = mix(mix(P(**run(ph, 26)), down, w), stand, up); BJ = boyrun(t, x, 0, ph, flagd=fd, p=Bp, lift=.10 - .3 * w * (1 - up))
        kx = kd((B(44.1), 2.6), (B(44.6), .52, 'o'))(t); g = BJ['neck'] + V((.24, -.09, -.16)) + V(fd).normalized() * .58; p = mix(P(lean=34, nk=-10, nth=50, nkn=54, fth=-34, fkn=20), P(lean=-5, nk=-14, nth=18, nkn=6, fth=-24, fkn=4), up); N.show(king, t > B(44)); N.kx[0] = .2; J = king.pose(p, (kx, .30), PI * (1 - up) if 0 else 0, breath=0, nh=tuple(g) if t > B(44.45) else None, fh=(kx + .55, .55, .95 + .9 * up)); wd = (-.75, .1, .30); N.kingly(J, 0, wd, t); N.kcl.put(J, 0, wd, t * 1.6, L=.98, sc=1.08, open_=98); N.hold(N.sword, J['fh'], (.5, .1, -.2 + 1.3 * up)); [setattr(o_, 'hide_render', t <= B(44)) for o_ in (N.sword,)]
        mob(T - B(43), 0, 3.2, y=(4.5, 15.), n=26, foe=0, seed=12); k2 = max(0, t - B(45)); o.update(cam=((K(t, (B(43), -.6), (B(44.3), .05), (B(45), .12)), K(t, (B(43), -4.4), (B(44.5), -3.6), (B(45), -4.3, 'i'), (25., -3.95, 'l')), K(t, (B(43), .7), (B(44.4), .45), (B(45), .30))), (.16, 0, K(t, (B(43), 1.15), (B(44.4), .85), (B(45), 1.55, 'i'))), 45), roll=-3 * fa * (1 - up)); o['flash'] = .6 - k2 / .16 if k2 > 0 else 0; o['hits'] = [(B(45), V((.1, -.2, .08)), (0, 0, 1), 2)]
    def act(t):
        o = dict(shake=0, caps=[], roll=0, slash=[], hits=[], flash=0); off(); [N.show(m, False) for m in men]; [setattr(q.o, 'hide_render', True) for q in N.mcl]; N.show(fk, False); [setattr(q, 'hide_render', True) for q in N.fly]
        N.crown.hide_render = t >= B(31) and t < B(43.5) and not B(32.3) < t < B(33.9)
        if t < B(28): shot1(t, o)
        elif t < B(31): shot1b(t, o)
        elif t < B(33.88): N.show(boy, tau(t) > B(32.3)); shot2(t, o)
        elif t < B(37): N.show(boy, False); shot3(t, o)
        elif t < B(43.5): N.show(boy, False); shot4(t, o)
        else: shot5(t, o)
        for h, *_ in o['hits']: s = t - h; o['shake'] += .055 * math.exp(-s * 11) * math.cos(s * 95) if s >= 0 else 0
        return o
    def paint(p, t, o):
        """on the finished picture: dust from every blow, a few dark drops, splinters, the white flash of a cut"""
        for h, P_, d, kind in o['hits']:
            s = t - h
            if s < 0: continue
            if kind < 2: H.dust(p, P_, s, (.7, .8)[kind], d, (.30, .29, .29), T=.42, seed=int(h * 10))
            else: [H.dust(p, V(P_) + V((i * .34, .02 * i, 0)), s + .13, 1.15 - .12 * abs(i), (i * .8, 0, 1), (.66, .64, .62), T=.9, seed=int(h * 10) + i) for i in ((-2, -1, 0, 1, 2) if kind == 2 else (-3, -2, -1, 0, 1, 2, 3))]
            kind == 1 and H.drops(p, P_, s, 1.6, d, (70, 4, 8), T=.5)
        cape(p, (t - B(33.88)) / .15); 
        if o['flash'] > 0:
            from PIL import Image
            im = Image.open(p).convert('RGB'); Image.blend(im, Image.new('RGB', im.size, (255, 252, 246)), min(1, o['flash'])).save(p)
    return act, paint, N.kx
