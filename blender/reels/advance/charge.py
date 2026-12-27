"""ADVANCE, 15.13 to 25 s: the drop and the king's fight. One hit on every beat, black people on white dust, only king, boy and flag have a colour.
setup(locals of s_field) gives act(t) -> what upd needs. Time: inside every beat the picture is slow right after the hit and fast into the next one (tau), so contacts sit exactly on the beat."""
import math, random, types
from reelkit import *
from rich import *
from warkit import *
import hitfx as H
BT = .5385; BT2 = 8.585 / 16; DROP = 15.18; PI = math.pi       # BT = a beat of the hook, BT2 = a beat of the song (one_song_v7, song_one.py), DROP = the first drop
T_ = lambda k: DROP + (k - 28) * BT2      # beat k of the SONG in seconds
# the moments of the staging (left) and the beat of the song they fall on (right). Everything is written in moments, so a new song or another pace only changes this table
MAP = ((28, 28), (32.7, 32.7), (36.5, 32.72), (37, 33), (37.7, 33.7), (38, 34.9), (44.4, 41.4), (48, 44), (49.5, 45.5), (50.2, 47.4), (50.9, 48.5), (51.5, 49.6), (51.6, 49.7), (52, 51.7), (53.7, 52.5), (54, 52.7), (54.5, 53.2), (55.3, 54.0), (55.5, 55.1), (57.1, 57.5), (57.95, 58.1), (58.4, 58.4), (59, 58.8), (59.45, 59.1), (61.2, 59.25), (61.4, 59.35), (61.9, 59.65), (63, 60), (64.1, 60.6), (65, 62), (66, 64.2), (66.5, 64.5), (69, 66), (69.4, 66.3), (70.1, 67.2), (71.2, 69.7), (71.5, 70), (72.2, 70.3), (72.6, 70.5), (73.2, 71), (73.5, 71.2), (75, 72.6), (76, 74), (77.1, 74.9), (78, 76), (79.3, 78.6), (80, 79.5), (80.5, 79.8), (81.7, 80.8), (83.2, 81.7), (83.6, 82), (84.7, 82.9), (86.2, 84.4), (87, 85.1), (88, 85.8), (89, 86.5), (90.3, 87.4), (94, 95.4), (94.4, 96.4))
def B(k):
    if k < 28: return .07 + BT * k
    for (a, u), (b, v) in zip(MAP, MAP[1:]):
        if k <= b: return T_(u + (v - u) * (k - a) / (b - a))
    return T_(k - MAP[-1][0] + MAP[-1][1])
END = B(46)
# where his words fall (s). The roar lies in the quiet part BEFORE the drop (Anisagi, 27 Dec); P1 = the voice Anisagi picked, audio/king_P1.mp3. Everything from 10 to 15.13 s hangs on these numbers
VOX = {'P1': dict(say=10.62, I=12.60, SAID=13.06, ADV=13.35, GOD=13.94, DAM=14.22)}['P1']; SCREAM = VOX['I'] - .07
def tau(t, slow=.34):
    q = (t - .07) / BT if t < B(28) else 28 + (t - B(28)) / BT2; k = math.floor(q); u = q - k; k += slow * u + (1 - slow) * u ** 2.7; return B(k) if t < B(28) else T_(k)
KICK = {28: 1., 29: .4, 31: .7, 32: 1.1, 37: 1.3}      # how hard the camera is thrown back by a blow
SOFT = .75      # the rain of the last scene (Anisagi, 27 Dec). 0 switches it off, only the last scene has to be rendered again then
def wet(t):
    """how hard it rains: the first drops when he goes down, it pours while the armies fight, and turns into soft() when the wind dies with him"""
    return K(t, (T_(49.7), 0), (T_(52.6), .70), (B(62.5), .70), (B(66), 1), (B(78), 1), (T_(80.5), .75), (T_(85.6), 0))
def soft(p, t):
    """the last rain: thin, straight down, lit by the low sun. A second rain, because a lean that changes in the middle would make every drop jump"""
    rain(p, t, SOFT * K(t, (T_(83.5), 0), (T_(86.5), 1)), lean=.02, col=(236, 204, 178), v=2.1, seed=33)
def rain(path, t, k, lean=.22, col=(206, 206, 216), v=2.6, seed=21, splash=True):
    """rain in three depths, driven by the wind (lean = sideways per down). With a big lean and a warm colour it is dust that a gust carries past"""
    if k <= .01: return
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W_, H_ = im.size; r = random.Random(seed); n_ = math.hypot(1, lean); dx, dy = lean / n_, 1 / n_
    for m_, ln, w, sp, al, bl in ((150, .030, .0011, .75, .30, 0), (70, .062, .0020, 1.05, .36, 0), (12, .150, .0055, 1.6, .20, .0022)):
        m = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(m)
        for i in range(int(m_ * (.35 + .65 * k))):
            a, b, q = r.random(), r.random(), r.uniform(.8, 1.25); s = (b + v * sp * q * t) * 1.0; x, y = ((a + dx * s) % 1.3 - .15) * W_, ((dy * s) % 1.3 - .15) * H_; L = ln * q * H_; d.line((x, y, x + dx * L, y + dy * L), fill=int(255 * al * q * min(1, k * 1.3)), width=max(1, round(w * W_)))
        if splash and ln < .05:
            for i in range(int(46 * k)):
                g = random.Random(int(t * 15) * 97 + i); x, y = g.random() * W_, (.70 + .30 * g.random() ** .8) * H_; e = (.004 + .010 * (y / H_ - .68) / .32) * W_; d.arc((x - e, y - e * .8, x + e, y + e * .5), 190, 350, fill=int(150 * k), width=max(1, W_ // 500))
        if bl: m = m.filter(ImageFilter.GaussianBlur(bl * W_))
        im.paste(col, (0, 0), m)
    im.save(path)
def warp(t):
    """time in the picture: it slows down before a contact, leaps into it, stands still for two pictures on it, then catches up. The contact itself stays on the beat"""
    for k in (29, 31, 32, 37):
        s = t - B(k)
        if -.20 < s < 0: return B(k) - .20 * (-s / .20) ** .72
        if 0 <= s < .24: return B(k) + (.006 * s / .075 if s < .075 else .006 + (.234) * (s - .075) / .165)
    return t
import skyfx
STILL = T_(85.1)      # his hand falls: the wind dies with him
GUSTS = [5.99, 9.22, DROP] + [T_(k) for k in (32, 36, 40, 44, 60, 66, 70, 74)]; DR_ = [0.]
while len(DR_) < 60 * 54: DR_.append(DR_[-1] + skyfx.gust(5 + len(DR_) / 60., GUSTS, STILL) / 60.)
def weather(t):
    """sky and air of every second: the clouds shut when his father falls, lightning in them at the kill, they open a little at the end"""
    g = skyfx.gust(t, GUSTS, STILL); fl = sum(a * math.exp(-max(0, t - q) * 9) * (t >= q) for q, a in ((T_(44), .5), (T_(52.7), .5), (T_(60), .8), (T_(70), .6), (T_(73.45), 1.), (T_(74), 1.3), (T_(74) + .16, .7)))
    cl = K(t, (T_(41), 0), (T_(44.5), .55), (T_(59.5), .55), (T_(60.2), .1), (T_(65), .15), (T_(67), .55), (T_(72.4), .6), (T_(73.4), .25), (T_(74), .0), (T_(76), .0), (T_(78), .2), (T_(88), 0)); k = K(t, (5., 0), (7.2, .9))
    return dict(g=g, sky=dict(k=k, flash=fl, close=cl, wind=1.6, wound=(-.10, .34) if t < T_(72.6) else (.16, .44) if t < T_(76) else (.10, .26), size=.24 if T_(72.6) <= t < T_(76) else .15, dark=.55 if t < T_(41.4) or T_(59.5) <= t < T_(64) else .30, far=900 if t > T_(76) or t < 10 else 42), air=dict(g=g, k=K(t, (5., .15), (8., .7), (DROP, 1.)), drift=DR_[min(len(DR_) - 1, max(0, int((t - 5) * 60)))], embers=1. if t > T_(41.4) else .5, smoke=(116, 104, 96) if T_(28) <= t < T_(41.4) or T_(59.5) <= t < T_(65) else (92, 82, 92) if t > T_(77) else (84, 40, 34) if t > T_(41.4) else (120, 104, 92)))
def light(t):
    """(dust in the sky, is the sun through) : white in the charge, dark while the spears close, the sun breaks through with the flag"""
    return (mix(.35, 1., ss((t - B(62.95)) / .25)), 1 if t > B(63) else 0) if t > B(50) else (0, 0) if t < B(28) else (1., 0) if t < B(37) else (mix(1., .42, ss((t - B(37)) / .35)), 0) if t < B(38) else (mix(.42, .60, ss((t - B(40)) / .4)), 0) if t < B(41.35) else (.62, 0) if t < B(43) - .03 else (1., 1)
def run(ph, lean=24, amp=1.):
    """a full sprint: ph in radians, one round = one beat, a foot lands on every half beat"""
    leg = lambda a: (14 + 50 * amp * math.sin(a), 16 + 74 * amp * max(0, math.cos(a)) ** 1.2 + 14 * max(0, -math.sin(a)))
    (a, b), (c, d) = leg(ph), leg(ph + PI); return dict(lean=lean, nk=-8, nth=a, nkn=b, fth=c, fkn=d)
def near(x, w): return math.exp(-(x / w) ** 2)
EXTRA = []   # what ending.py brings along and nobody may see here
def setup(q):
    N = types.SimpleNamespace(**q); N.kx = [0.]; c = N.c; king, boy, men, hel, fk = N.king, N.boy, N.men, N.hel, N.fk
    [N.lit.objects.link(o) for o in (N.kcl.o, N.tab.o, king.head, N.sword, N.fur_.o, boy.tee, boy.head, bpy.data.objects[N.bh.name]) if o.name not in N.lit.objects]
    blk = mat('fightblk', (.014, .014, .017), 0, .85); spear = [Limb(2, blk, c, fid()) for _ in range(9)]; tipm = [obj(join([(*sweep([(0, 0, 0, .042), (0, 0, .30, .003)], n=1, seg=6), 0)], 'tip%d' % i, [blk]), c, idx=fid()) for i in range(9)]
    esw = [obj(swordmesh(blk, blk, blk), c, idx=fid()) for _ in range(3)]; esh = obj(shieldmesh(blk, blk, blk), c, idx=fid()); runm = {f: [join(warrior('run', f, 4, run=2 * PI * i / 10), 'cr%d%d' % (f, i), [blk] * 4) for i in range(10)] for f in (False, True)}
    gal = [join(horse(None, 14, walk=i / 16), 'gal%d' % i, [blk]) for i in range(16)]; hrs = obj(gal[0], c, idx=fid()); fo = obj(N.arm6[3], c, idx=fid()); fo.location = (5.6, 21., -.3); fo.rotation_euler = (0, 0, PI + .30); fo.scale = (2.1,) * 3; bpy.context.view_layer.update(); foc = obj(crownmesh(blk, 7, .165, .10, .20), c, idx=fid()); foc.matrix_world = fo.matrix_basis @ Matrix.Translation((-.02, 0, 2.60)); kn_ = [join(warrior('kneel', False, i), 'crk%d' % i, [blk] * 4) for i in range(3)]; crowd = [obj(runm[False][0], c, idx=999) for _ in range(26)]
    n = 60; vs = []; R0, R1 = 1.12, 1.62
    for i in range(n + 1): a = 2 * PI * .92 * i / n; w = (i / n) ** 1.3; vs += [(R1 * math.cos(a), R1 * math.sin(a), .02 * w), ((R1 - (R1 - R0) * w) * math.cos(a), (R1 - (R1 - R0) * w) * math.sin(a), -.02 * w)]
    me = bpy.data.meshes.new('sweepring'); me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); me.materials.append(mat('ringm', (.45, .62, 1.), 3.2)); ringo = obj(me, c, idx=999)
    mine = [o.o for o in spear] + tipm + esw + [esh, hrs, ringo, fo, foc] + crowd
    def off(): [setattr(o, 'hide_render', True) for o in mine]
    off()
    def lance(i, hand, d, back=.75, fore=1.35):
        d = V(d).normalized(); a, b = V(hand) - d * back, V(hand) + d * fore; spear[i].o.hide_render = tipm[i].hide_render = False; spear[i].put([a, b], .020); tipm[i].matrix_world = Matrix.Translation(b) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    def blade(i, hand, ang): esw[i].hide_render = False; N.hold(esw[i], hand, (math.cos(ang), 0, math.sin(ang)))
    def man(m, h, x, y, yaw, p, rz=None, nh=None, fh=None):
        """a black soldier: pose, helmet, no cloak"""
        N.show(m, True); N.mcl[men.index(m)].o.hide_render = True; Q = m.pose(p, (x, y), yaw, rz=rz, nh=nh, fh=fh, breath=0); on_head(h, Q, 1., up=.02, k=1.05); h.matrix_world = h.matrix_world @ Matrix.Rotation(yaw, 4, 'Z'); return Q
    def fallen(m, h, x, y, yaw, s, vx=3.2, vz=2.6, spin=1., z0=.95, vy=0., limp=12):
        """thrown by a blow: s = seconds since the contact. A real throw (gravity), bends round the blow first, arms and legs come after, lands on his back, bounces once and lies"""
        T = (vz + math.sqrt(vz * vz + 2 * 9.8 * (z0 - .17))) / 9.8; u = min(1, s / T); z = z0 + vz * s - 4.9 * s * s if s < T else .17 + max(0, .75 * (s - T) - 4.9 * (s - T) ** 2); f = V((math.cos(yaw), math.sin(yaw), 0)); w = vx * (min(s, T) + .22 * (1 - math.exp(-max(0, s - T) * 6)))
        bend_ = 1.35 * math.sin(PI * min(1, u * 1.3) ** .7) if u < .77 else 0; fl = math.sin(9 * min(s, T) + 1)
        p = P(lean=-88 * ss(u * 1.15) * spin + 30 * near(s, .07), nk=34 * bend_ - 10, nth=72 * bend_ + 24, nkn=30 + 46 * bend_, fth=52 * bend_ + 6, fkn=16 + 30 * abs(fl) * bend_, nsh=46 * near(s, .10) + limp - 26 * math.sin(7 * min(s, T) + limp) + 150 * ss((u - .45) / .5), nel=14 + 26 * abs(fl), fsh=60 * near(s, .10) - limp + 30 * math.sin(6 * min(s, T) + 2 + limp) + 130 * ss((u - .50) / .5), fel=20 + 30 * abs(math.sin(5 * s)))
        return man(m, h, x - f.x * w, y - f.y * w + vy * min(s, T), yaw, p, rz=z)
    def kg(t, p, x, y, yaw, ho, ang, wind=(-.6, .1, .3), rz=None, out=-.10, far=False, d3=None):
        """the king: ho = both hands from his neck (forward, up), ang = where the blade points, degrees"""
        N.show(king, True); J = king.pose(p, (x, y), yaw, rz=rz, breath=0); f = V((math.cos(yaw), math.sin(yaw), 0)); s_ = V((f.y, -f.x, 0)); a = ang * PI / 180; d = V(d3).normalized() if d3 is not None else (f * math.cos(a) + V((0, 0, math.sin(a))) + s_ * .06).normalized(); h = J['neck'] + f * ho[0] + V((0, 0, ho[1])) + s_ * -out
        J = king.pose(p, (x, y), yaw, rz=rz, breath=0, nh=h, fh=h - d * .11); N.kingly(J, yaw, wind, t); N.kcl.put(J, yaw, wind, t * 1.6, L=.98, sc=1.08, open_=98); N.hold(N.sword, J['nh'], d); N.sword.matrix_world = N.sword.matrix_world @ Matrix.Scale(1.12, 4); N.kx[0] = J['neck'].x; N.crown.pass_index = N.crt; on_head(N.crown, J, 1., up=.105, k=1.02); return J, d
    def mob(t, x0, v, y=(4., 15.), n=26, foe=0, seed=1, span=11., back=False):
        """the others, far behind him, running. foe = how many of them come from the other side"""
        r = random.Random(seed)
        for i, o in enumerate(crowd):
            o.hide_render = i >= n
            if i >= n: continue
            e = i < foe; w = -1 if e else 1; yy = r.uniform(*y); sp = v * r.uniform(.85, 1.1); x = x0 + ((r.uniform(0, 2 * span) + w * sp * t) % (2 * span)) - span; o.data = runm[e][int((t / BT + r.random()) * 10) % 10]; o.location = (x, yy, rise(yy, x)); o.rotation_euler = (0, 0, (PI if e else 0) + r.uniform(-.15, .15)); o.scale = (1.02,) * 3
    def boyrun(t, x, y, ph, lean=26, flagd=(-.14, .03, 1.), dip=0., rz=None, p=None, lift=.10, fw=(-1, .05, .10)):
        N.show(boy, True); Bp = p or P(**run(ph, lean)); J = boy.pose(Bp, (x, y), 0, rz=rz, breath=0); g = J['neck'] + V((.24, -.09, -.16)); d = V(flagd).normalized(); J = boy.pose(Bp, (x, y), 0, rz=rz, breath=0, nh=g, fh=g + d * .20); N.boyly(J, 0, t, lift=lift); N.flag.w, N.flag.h = 1.22, .84; N.flag.put(g - d * .55, g + d * 1.55, fw, t * 1.3, droop=.16); return J
    kd = lambda *ks: lambda x: K(x, *ks)
    def shot1(t, o):
        """the roar, while the music is gone: grey, only him. Head down, sword low; it goes up on ADVANCE; the camera jumps closer on every word; behind him his men get off their knees"""
        I_, S_, A_, G_, D_ = (VOX[k] for k in ('I', 'SAID', 'ADV', 'GOD', 'DAM')); HG = 14.95; ts = t if t < A_ else A_ + (min(t, HG) - A_) * .22   # from ADVANCE on the picture runs at a fifth of its speed, in the last breath before the drop it stands still
        up = K(t, (S_ - .10, 0), (S_ + .05, .16, 'o'), (A_ - .10, .20), (A_ + .55, .92, 'o'), (D_ + .1, 1.)); br = 1 + .5 * (t > G_) + .5 * (t > D_); stp = K(t, (D_ + .10, 0), (HG, 1)); lo_ = K(t, (D_ + .30, 0), (HG - .03, 1))
        p = mix(P(lean=26, nk=26, nth=34, nkn=26, fth=-24, fkn=10), P(lean=-9 - 3 * br, nk=-24 - 4 * br, nth=30, nkn=16, fth=-22, fkn=6), up); p = mix(p, P(lean=14, nk=-22, nth=74, nkn=64, fth=-26, fkn=8), stp); p['lean'] += 1.2 * math.sin(ts * 30) * up; J, _d = kg(ts, p, 0, 0, 0, mix((.16, -.36), (.20, .52), up), mix(-38, 82, up) - 26 * stp + 3 * math.sin(ts * 26) * up, wind=(-.5 - .15 * br, .15, .25 + .1 * br), rz=None)
        boyrun(ts, -1.35, 1.5, 0, p=mix(P(lean=-4, nk=-8, nth=16, nkn=4, fth=-14, fkn=2), P(lean=18, nk=-10, nth=58, nkn=56, fth=-24, fkn=8), stp)); mob(.001, -5.2, 3.6, y=(3.2, 12.), n=22, seed=3, span=5.2)
        for i, o_ in enumerate(crowd): u = (t - A_ - .10 - .09 * (i % 9)) / .75; o_.data = kn_[i % 3] if u < 0 else runm[False][2]; o_.scale = (1.02, 1.02, 1.02 if u < 0 else .72 + .30 * ss(u))
        z, zz = [K(t, (I_, a0), (I_ + .10, a1, 'o'), (S_ - .03, a1 * .98, 'l'), (S_ + .05, a1 * .84, 'o'), (A_ - .04, a1 * .81, 'l'), (A_ + .05, a2, 'o'), (G_ - .02, a2 * .90, 'l'), (G_ + .06, a3, 'o'), (D_ - .02, a3 * .97, 'l'), (D_ + .07, a4, 'o'), (D_ + .30, a4 * .93, 'l')) for a0, a1, a2, a3, a4 in ((.92, .84, .98, .72, .47), (1.32, 1.32, 1.56, 1.70, 1.80))]
        hs = sum(a * math.exp(-(t - k) * 8) for k, a in ((S_, .022), (A_, .045), (G_, .035), (D_, .080)) if t >= k); lx = -.20 * K(t, (D_ - .02, 0), (D_ + .07, .55, 'o'), (B(28), 1, 'l')); q0, q1 = V((-.1 + lx, -5.0 * z, .42 + .25 * (1 - z))), V((.95, -3.55, .16)); a0, a1 = V((.02 + lx, 0, zz)), V((.10, 0, 1.02))   # last: the camera drops to the mud, under the foot that hangs in the air
        o.update(cam=(tuple(q0.lerp(q1, lo_)), tuple(a0.lerp(a1, lo_)), mix(44, 50, lo_)), roll=K(t, (A_ - .02, 0), (A_ + .05, -2.5, 'o'), (G_ - .02, -2.5), (G_ + .05, 3, 'o'), (D_ - .02, 3), (D_ + .05, -5, 'o'), (HG, -7)), shake=hs * math.cos(t * 92))
        if t > A_: o['mouth'] = (J['head'] + V((.17, -.05, .04)), [((t - k) * .45, i) for i, k in enumerate((A_, G_, D_))])
        o['caps'] = pop('I SAID', (.5, .815), 2., t, I_, A_ - .03) + pop('ADVANCE,', (.5, .815), 2.5, t, A_ - .03, G_ - .03) + pop('GOD', (.5, .815), 2.4, t, G_ - .03, D_ - .03) + pop('DAMMIT!', (.5, .815), 2.7, t, D_ - .03, HG + .02)
    def shot1b(t, o):
        """THE DROP: white, and everybody runs. The king first, the boy with the flag right behind him, arrows from the front; a man falls beside them on each beat"""
        T = tau(t); go = T - B(28); x = -2.7 + 3.7 * go * (go + .10) / (go + .13); ph = 2 * PI * (T - B(27.75)) / BT2; kg(t, P(**run(ph, 30, 1.28)), x, 0, 0, (-.22, -.10), 198 + 6 * math.sin(ph), wind=(-.9, .15, .35)); hit_ = lambda k: T - B(k)
        boyrun(t, x - 1.28 - .75 * ss((go - .15) / 1.05) + .08 * math.sin(T * 3), .75 + 1.9 * ss((go - .15) / 1.05), ph + 2.2, lean=22, flagd=(-.10 + .10 * math.sin(ph), .03, 1.)); mob(T, x - 1.5, .30, y=(4.6, 13.), n=22, seed=3, span=4.6); [setattr(o_, 'hide_render', True) for o_ in crowd if -1.15 < o_.location.x - x < 1.0 and o_.location.y < 9.5]
        for i, (k, dx, y_) in enumerate(((29, -2.05, 1.5),)):
            s_ = hit_(k); xh = -2.7 + 3.7 * (B(k) - B(28)) * .93 + dx; h_ = V((xh + .12, y_ - .1, 1.28)); a_ = V((-1, -.05, -.16)).normalized()
            if s_ < 0: Q = man(men[i], hel[i], xh + 3.7 * s_, y_, 0, P(**run(ph + 1 + i, 20))); blade(i, Q['nh'], .9)
            else: fallen(men[i], hel[i], xh, y_, 0, s_, -.9, 1.7); blade(i, V((xh - .3 - 1.5 * s_, y_, 1.4 + 2 * s_ - 4.9 * s_ * s_)), .9 + 9 * s_)
            if s_ < .02: lance(i, h_ - a_ * (22 * max(0, -s_)), a_, .5, .3)
        for i in range(5):   # arrows past the lens, always some
            u = (T * 2.1 + i * .37) % 1; a_ = V((-1, .02 * i, -.14)).normalized(); lance(i + 2, V((x + 4.2 - 8.4 * u, (-1.5, 1.4, -1.0, 2.2, 3.4)[i], (2.5, 2.9, .75, 2.6, 3.2)[i] - .9 * u)), a_, .35, .35)
        k2 = t - B(28); cx = x - .40; o.update(cam=((cx + K(t, (B(28), .9), (B(31), -.1)), K(t, (B(28), -3.4), (B(28) + .16, -5.2, 'o'), (B(29), -4.8), (B(29.6), -4.9), (B(30.4), -6.1)), K(t, (B(28), .75), (B(31), .42))), (cx, 0, 1.38), 48), roll=2.5 * math.sin(PI * (T - B(28)) / BT2 / 2)); o['flash'] = 1 - (k2 + .02) / .12
        o['hits'] = [(B(28), V((-2.7, -.1, .10)), (0, 0, 1), 3)] + [(B(k), V((-2.7 + 3.7 * (B(k) - B(28)) * .93 + dx, y_, 1.25)), (-1, 0, .4), 0) for k, dx, y_ in ((29, -2.05, 1.5),)]
    def shot2(t, o):
        """beside him: a spear breaks on his shoulder, two men go down, he doesn't slow"""
        T = tau(t); D0 = -2.2; x = D0 + 3.3 * (T - B(31)); ph = 2 * PI * (T - B(31)) / BT2; p = P(**run(ph, 27)); l_ = max(near(T - B(32), .10), near(T - B(33), .12)); p = mix(p, P(lean=30, nk=-10, nth=66, nkn=56, fth=-46, fkn=10), l_); r_ = near(T - B(31), .13); p = mix(p, P(lean=42, nk=-22, nth=50, nkn=44, fth=-44, fkn=12), r_); p['tw'] = 26 * r_
        ang = kd((B(31), 208), (B(31.45), 226), (B(31.8), 222), (B(32), 372, 'i'), (B(32.30), 486, 'o'), (B(32.72), 500), (B(33), 368, 'i'), (B(33.3), 306, 'o'), (B(34), 262))(T); ho = (kd((B(31), -.24), (B(31.8), -.20), (B(32), .40, 'i'), (B(32.4), .10), (B(32.72), -.04), (B(33), .42, 'i'), (B(33.4), .24), (B(34), -.2))(T), kd((B(31), -.22), (B(31.8), -.42), (B(32), -.04, 'i'), (B(32.4), .42), (B(32.72), .46), (B(33), -.02, 'i'), (B(33.4), -.38), (B(34), -.28))(T)); J, d = kg(t, p, x, 0, 0, ho, ang, wind=(-.95, .12, .42))
        X0 = D0 + 3.3 * BT2 + 1.06; s = T - B(32); q_ = max(0, -s); sh = J['ns'] + V((.06, -.17, -.07))
        if s < 0:
            br = max(0, T - B(31) - .05); bw = min(1, max(0, T - B(31)) / .05); Q = P(lean=10 - 26 * ss(br / .12), nk=-8, nth=34, nkn=24, fth=-38, fkn=10); hx = X0 + 1.5 * max(0, B(31) - T) + .10 * ss(br / .1); hnd = V((hx - .52, -.10, 1.18 + .16 * ss(br / .15))); man(men[0], hel[0], hx, .05, PI, Q, nh=hnd, fh=hnd + V((.42, .06, -.02)))
            if br == 0:
                lance(0, hnd, sh - hnd, .8, min(1.40, max(.4, (sh - hnd).length))) if bw == 0 else None
                if bw: a_, b_ = hnd + V((.8, 0, -.05)), sh; spear[0].o.hide_render = False; spear[0].put([a_, hnd] + [hnd.lerp(b_, q_) + V((0, 0, .30 * bw * math.sin(PI * q_))) for q_ in (.25, .5, .75)] + [b_], .024)
            else:
                lance(0, hnd, (-1, 0, .55), .8, .42); tipm[0].hide_render = True
                for i, (v, w, l_) in enumerate(((V((-.8, -1.6, 2.4)), 9, .42), (V((1.2, -1.0, 3.0)), -11, .30), (V((-1.6, .4, 3.4)), 17, .09), (V((.9, -2.2, 1.6)), -21, .07), (V((-.2, -1.2, 4.0)), 25, .06))): a = V((math.cos(w * br + i), .2, math.sin(w * br + i))); P0 = V((D0 + .46 + .14 * i, -.15, 1.20)) + v * br - V((0, 0, 4.9 * br * br)); spear[i + 1].o.hide_render = False; spear[i + 1].put([P0 - a * l_, P0 + a * l_], .024)
        else: fallen(men[0], hel[0], X0, .05 + .55 * ss(s / .1), PI, s, 2.9, 6.3, vy=.5)
        X1 = D0 + 90.; s = T - B(33)
        if s < 0: u = K(T, (B(32), 0), (B(32.7), 1)); hh = V((X1 - .10 + 2.2 * -s - .22, -.12, 1.62 + .22 * u)); man(men[1], hel[1], X1 - 2.2 * s, .12, PI, mix(P(**run(-ph, 16)), P(lean=-6, nk=-6, nth=44, nkn=20, fth=-30, fkn=10), u), nh=hh, fh=hh + V((.08, .1, -.08))); blade(0, hh, PI - 1.2 + 2.2 * u)
        else: fallen(men[1], hel[1], X1, .12, PI, s, 1.9, .4, z0=.9, limp=-20)
        mob(T - B(31), x + 1., 3.3, y=(5., 16.), n=24, foe=11, seed=5); boyrun(t, x - 1.35 - .35 * (T - B(31)), 3.0 + 2.2 * (T - B(31)), ph, lean=22 + 9 * math.sin(T * 7), flagd=(-.10 + .28 * math.sin(T * 5.), .03, 1.))
        wd_ = K(T, (B(31.15), 1), (B(32), 0)); wh_ = K(t, (B(32.55), 0), (B(33), 1, 'i')); cx = x + .50 + .45 * wd_ + 1.15 * wh_; o.update(cam=((cx - .30, -1.1 * wd_ + K(T, (B(30.4), -3.5), (B(31), -4.0, 'l'), (B(32), -2.7, 'i'), (B(32.5), -4.3), (B(33), -4.6, 'i'), (B(34), -4.9)) + .9 * wh_, .62 - .2 * wh_), (cx, 0, 1.22 + .22 * wh_), 47), roll=2.2 * math.sin(PI * (T - B(31)) / BT2 / 2)); C = J['neck'] + V((ho[0], 0, ho[1]))
        for k_, a0, a1 in ((32, -118, 52),):
            s = t - B(k_)
            if -.004 < s < .16: e = min(1, (s + .05) / .08); o['slash'].append((C, .60, 1.30, a0, a0 + (a1 - a0) * e, (30, 60, 170), 1. * (1 - max(0, s) / .16)))
        o['hits'] = [(B(31), V((D0 + .42, -.15, 1.18)), (.3, 0, 1), 0), (B(32), V((X0 - .15, -.1, 1.25)), (.8, 0, .7), 1)]
    def shot3(t, o):
        """a shield is kicked in, then a rider is pulled off his horse and slammed into the mud"""
        T = tau(t); x = kd((B(33), -2.9), (B(33.5), -1.75, 'l'), (B(33.8), -1.25, 'l'), (B(34), -.92, 'l'), (B(34.5), -.70), (B(35.3), .0), (B(36), .10), (B(37), .25))(T); ph = 2 * PI * (T - B(33.75)) / BT2; kc = K(T, (B(33.45), 0), (B(33.82), 1), (B(34.12), 1), (B(34.55), 0)); kn = kd((B(33.82), 112), (B(34), 8, 'i'), (B(34.10), 12), (B(34.45), 92, 'o'))(T); p = P(**run(ph, 14)); st = K(T, (B(34.2), 0), (B(34.8), 1)); p = mix(p, P(lean=2, nk=-20, nth=40, nkn=40, fth=-36, fkn=14), st); p = mix(p, P(lean=kd((B(33.8), 6), (B(34), -24, 'i'), (B(34.4), -6))(T), nk=16, nth=kd((B(33.8), 116), (B(34), 98, 'i'), (B(34.4), 84))(T), nkn=kn, fth=-14, fkn=14), kc)
        pl = K(t, (B(35), 0), (B(35.45), .38, 'o'), (B(36), 1, 'i')); rc = K(T, (B(34.6), 0), (B(35), 1, 'i')); p = mix(p, P(lean=-10, nk=-20, nth=34, nkn=20, fth=-30, fkn=8), rc); p = mix(p, P(lean=46, nk=6, nth=66, nkn=66, fth=-40, fkn=22), pl * ss((B(36.9) - T) / .5))
        J, d = kg(t, p, x, 0, 0, mix((-.10, -.30), (-.2, -.44), st), mix(214, 236, st), wind=(-.8, .10, .35)); X2 = x + .95 if T < B(34) else .05; s = T - B(34)
        if s < 0: hh = V((X2 + .02 - .4 * s - .34, -.05, 1.0)); man(men[2], hel[2], X2 + .10 - .6 * s, .05, PI, P(lean=20, nk=-4, nth=46, nkn=46, fth=-34, fkn=20), nh=hh, fh=hh + V((.1, .1, .1))); esh.hide_render = False; N.shield(esh, hh + V((-.07, -.02, 0)), (-1, -.42, .05))
        else: fallen(men[2], hel[2], .15, .05, PI, s, 3.6, 2.6, limp=20); esh.hide_render = s > .9; esh.matrix_world = Matrix.Translation(V((-.05, -.3, 1.0)) + V((-.7 * min(s, .45), -.4 * min(s, .45), -min(.92, .4 * s + 4.9 * s * s)))) @ Euler((1.4 * min(1, s * 3), 5 * min(s, .3), .4)).to_matrix().to_4x4()
        hx = K(t, (B(34.05), 6.2), (B(34.75), 1.75, 'l'), (B(35.05), 1.30, 'o'), (B(35.4), 1.15), (B(36.3), -3.6, 'i')); rr = K(t, (B(34.55), 0), (B(34.98), 1, 'o'), (B(35.3), .9), (B(35.8), 0, 'i')); hrs.hide_render = t > B(36.4); hrs.data = gal[int(t * 38) % 16 if rr < .1 else 3]; hrs.matrix_world = Matrix.Translation((hx, 1.05, .05 + .08 * abs(math.sin(t * 13)) * (1 - rr))) @ Matrix.Rotation(PI, 4, 'Z') @ Matrix.Scale(1.12, 4) @ Matrix.Translation((-.62, 0, .1)) @ Matrix.Rotation(-.72 * rr + .05 * math.sin(t * 21) * rr, 4, 'Y') @ Matrix.Translation((.62, 0, -.1))   # it rears up in front of him
        s = t - B(35); RY = P(lean=6 - 30 * rr, nk=0, nth=78, nkn=70, fth=78, fkn=70)
        rn = V((hx - .98 + .45 * rr, 1.0, 2.05 + .75 * rr)); rein = lambda h_: (setattr(spear[7].o, 'hide_render', False), spear[7].put([h_, h_.lerp(rn, .5) - V((0, 0, .10)), rn], .012))
        if s < 0: hh = V((hx - .36 + .30 * rr, .92, 2.08 + .45 * rr)); man(men[3], hel[3], hx + .05 + .30 * rr, 1.05, PI, RY, rz=1.86 + .28 * rr, nh=hh, fh=hh + V((.0, .2, .0))); rein(hh)
        else:   # his hand has him by the collar: off the saddle, high, and down on his back on the beat. The horse runs on without him
            z = 2.14 + 1.6 * pl * (1 - pl) - 1.83 * pl; af = max(0, t - B(36)); z += .20 * math.sin(min(PI, af * 9)) * (af > 0); L_ = near(af, .16) if pl >= 1 else pl; px = mix(1.55, x + .46, pl)
            Q = man(men[3], hel[3], px, 1.05 * (1 - ss(pl * 1.6)) - .05, PI, P(lean=-24 - 64 * ss(pl), nk=-24 * pl, nth=78 + 22 * L_ - 50 * (pl - L_), nkn=70 - 40 * L_, fth=78 + 8 * L_ - 70 * (pl - L_), fkn=70 - 30 * L_, nsh=70 - 60 * min(1, pl * 3) + 170 * ss((pl - .55) / .4), nel=34, fsh=60 - 80 * min(1, pl * 3) + 190 * ss((pl - .5) / .4), fel=40), rz=z)
            if t < B(36.5): J = king.pose(p, (x, 0), 0, breath=0, nh=Q['neck'] + V((-.03, -.10, -.02)), fh=J['fh'])
            N.kingly(J, 0, (-.8, .1, .35), t); N.kcl.put(J, 0, (-.8, .10, .35), t * 1.6, L=.98, sc=1.08, open_=98); N.hold(N.sword, J['fh'], d)
        mob(T - B(31), x + 1., 3., y=(5., 16.), n=24, foe=13, seed=8); bk_ = K(t, (B(34.15), 0), (B(35.1), 1)); boyrun(t, -.42 - 1.7 * bk_, .62 + .5 * bk_, ph * .8, p=P(lean=-24 + 1.6 * math.sin(t * 41) + 12 * bk_, nk=-22, nth=46, nkn=40, fth=-26, fkn=34), flagd=(-.30, .06, 1.)); head_turn(king, PI * .85 * near(t - B(34.62), .11)) if t < B(34.95) else None
        cx = K(T, (B(33.9), -.45), (B(34.4), .15), (B(34.75), .75), (B(35.2), .75), (B(36), .55), (B(37), .70)); o.update(cam=((cx + .45, K(T, (B(33.9), -3.7), (B(34), -2.9, 'i'), (B(34.5), -5.4), (B(34.8), -5.7), (B(35.25), -5.7), (B(36), -3.6, 'i'), (B(37), -3.2)), .30), (cx, 0, K(T, (B(34), 1.10), (B(35), 1.55), (B(36), .95, 'i'), (B(37), .95))), 45 + K(T, (B(34.1), 0), (B(34.75), 11), (B(35.3), 11), (B(36), 0, 'i'))), roll=-2.5 * near(T - B(34), .2) + 3 * near(T - B(36), .2))
        o['hits'] = [(B(34), V((-.1, -.15, 1.05)), (1, 0, .3), 0), (B(36), V((x + 1.0, -.1, .10)), (0, 0, 1), 4)]
    KNEE = P(lean=30, nk=34, nth=84, nkn=86, fth=-4, fkn=94); STAG = P(lean=33, nk=24, nth=46, nkn=44, fth=-30, fkn=10)
    def shot3b(t, o):
        """the one that gets through: a man comes from behind while he is still bent over the other one. The blade goes across his back on the beat, he sways, drives the sword into the mud and stays on his feet: a king never kneels"""
        s = t - B(37); h = ss(s / .07); dn_ = K(t, (B(37) + .05, 0), (B(37.55), 1, 'i')); up = K(t, (B(36.5), 0), (B(36.95), 1)); p = mix(P(lean=40, nk=6, nth=60, nkn=60, fth=-38, fkn=22), P(lean=8, nk=-8, nth=26, nkn=16, fth=-24, fkn=10), up); p = mix(p, P(lean=-26, nk=-34, nth=40, nkn=34, fth=-20, fkn=26), h); p = mix(p, STAG, dn_); p['lean'] += 1.6 * math.sin(t * 9) * dn_
        J, d = kg(t, p, .25 + .16 * h, 0, 0, mix(mix((.10, -.40), (.36, .06), h), (.36, -.34), dn_), mix(mix(-40, 40, h), -82, dn_), wind=(-.5, .10, .10 + .25 * h * (1 - dn_)))
        xm = K(t, (B(36.3), -3.0), (B(37), -.62, 'l'), (B(37.7), 1.5, 'o')); sw_ = K(t, (B(36.5), 0), (B(36.88), 1), (B(37.06), 2, 'i')); an = kd((0, 1.9), (1, 2.5), (2, -.7))(sw_); hh = V((xm + .30 + .16 * (sw_ > 1) * (sw_ - 1), .02, 1.42 + .24 * min(1, sw_) - .60 * max(0, sw_ - 1))); man(men[4], hel[4], xm, .24 + .5 * ss(s / .3), 0, mix(P(**run(2 * PI * (t - B(36.75)) / BT2, 20)), P(lean=26, nk=-6, nth=60, nkn=46, fth=-44, fkn=14), near(s, .14)), nh=hh, fh=hh + V((-.06, .10, -.06))); blade(0, hh, an)
        mob(t - B(31), .8, 1.2, y=(5., 16.), n=22, foe=16, seed=8); N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t); c_ = K(t, (B(37.1), 0), (B(38), 1)); o.update(cam=((mix(.05, .75, c_), mix(-4.4, -3.5, c_), mix(.55, .75, c_)), (mix(-.05, .66, c_), 0, mix(1.15, 1.02, c_)), 45), roll=K(t, (B(37) - .02, 0), (B(37) + .06, 5, 'o'), (B(38), 1)), mirror=True)
        if -.03 < s < .16: e = min(1, (s + .05) / .08); o['slash'].append((V((-.55, 0, 1.35)), .55, 1.18, 130, 130 - 170 * e, (30, 30, 36), .9 * (1 - max(0, s) / .16)))
        o['hits'] = [(B(37), J['neck'].lerp(J['hip'], .3) + V((-.06, -.14, 0)), (.6, 0, .8), 1), (B(37.55), V((.45, -.1, .06)), (0, 0, 1), 0)]
    def cape(p, k):
        """his cape sweeps over the lens: k -1 .. 0 comes in from the right and covers everything, 0 .. 1 leaves to the left"""
        if abs(k) >= 1: return
        import numpy as np
        from PIL import Image, ImageFilter
        im = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; H_, W_ = im.shape[:2]; Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32); X /= W_; Y /= H_; e = X + .05 * np.sin(Y * 5 + 1) + .035 * np.abs(np.sin(Y * 19)) + .55 * (Y - .5); q = -k * 1.5
        m = np.clip((e - q) / .10 + .5, 0, 1) if k < 0 else np.clip((q + 1. - e) / .10 + .5, 0, 1); f_ = e * 15 + k * 9 + .35 * np.sin(Y * 4); sh = .30 + .34 * (.5 + .5 * np.sin(f_)) ** 1.5 + .16 * (.5 + .5 * np.sin(f_ * 2.3 + 2)); c_ = np.stack([.10 * sh, .17 * sh, .62 * sh], -1) + .02
        o_ = Image.fromarray((np.clip(im * (1 - m[..., None]) + c_ * m[..., None], 0, 1) * 255).astype(np.uint8)); s_ = o_.resize((max(8, W_ // 24), H_)).resize((W_, H_), Image.BICUBIC); Image.composite(s_, o_, Image.fromarray((m * 150).astype(np.uint8))).save(p)
    def stuckarrow(J, yaw, t):
        """beat 39: an arrow goes into his back and stays there until the end. He gets worse, everybody sees it"""
        s = B(39) - t; f = V((math.cos(yaw), math.sin(yaw), 0)); u = (J['neck'] - J['hip']).normalized(); b = (-f + u * f.dot(u)).normalized(); sd_ = V((-f.y, f.x, 0)); d = (b + u * .02 + sd_ * .55).normalized(); o_ = N.back5[0]; o_.hide_render = s > .25; aim(o_, J['hip'].lerp(J['neck'], .62) + sd_ * .07 + b * .0 + d * 17 * max(0, s), d, .92)
        if s <= 0: q = J['hip'].lerp(J['neck'], .62) + sd_ * .07 + b * .10; N.drip[0].o.hide_render = False; N.drip[0].put([q, q + b * .015 - u * .10, q + b * .02 - u * .22], .012)
    ANG = [a * PI / 180 for a in (168, 120, 58, 14, -42)]; THR = ((2.3, 2.4), (1.5, 5.0), (1.0, 3.6), (2.5, 3.4), (2.2, 1.5))
    def shot4(t, o):
        """one breath without music: five spears round him, two jabs, his head snaps from one to the other; then one full turn. The blade goes through the lens, a helmet flies at it, everybody falls another way"""
        A0 = 1.25; sp = K(t, (B(39.68), 0), (B(40.18), 1, 'l')); wu = K(t, (B(39.1), 0), (B(39.64), 1)); cl = K(t, (B(38), .45), (B(38) + .12, .72, 'o'), (B(38.95), .76, 'l'), (B(39.05), 1., 'o')); k2 = max(0, t - B(40)); T2 = min(k2, .12) + max(0, min(k2 - .12, .55)) * .42 + max(0, k2 - .67) * 1.05
        rise_ = K(t, (B(39.02), 0), (B(39.5), 1, 'i')); look_ = K(t, (B(38), -.35), (B(39.05), -.45), (B(39.2), -.2, 'o')); hd_ = K(t, (B(38), 0), (B(38.55), .25), (B(38.95), .3), (B(39.08), 1, 'o')); A = mix(look_ - .5, A0, wu) - 8.03 * sp; yaw = A + .5
        k_ = dict(KNEE); k_['nk'] = 34 - 62 * hd_; k_['lean'] = 30 - 10 * hd_ + 1.6 * math.sin(t * 9); k_['lean'] += 16 * near(t - B(39.03), .09) * (t > B(39)); k_['nk'] -= 26 * near(t - B(39.03), .09) * (t > B(39)); p = mix(k_, P(lean=22, nk=-20, nth=62, nkn=74, fth=-40, fkn=46), rise_); p = mix(p, P(lean=12, nk=-6, nth=38, nkn=36, fth=-28, fkn=20), ss(k2 / .6)); dv = V((math.cos(A), math.sin(A), -.02 - 3.0 * (1 - rise_))); lift_ = math.sin(PI * sp); J, d = kg(t, p, 0, 0, yaw, mix(mix((.36, -.34), (.12, -.42), ss(k2 / .5)), (.34, -.12), wu * (1 - ss(k2 / .6))), 0, wind=(-.6 * math.cos(yaw), -.6 * math.sin(yaw), .15 + .55 * lift_), d3=dv); stuckarrow(J, yaw, t)
        for i, an in enumerate(ANG):
            u = V((math.cos(an) * .78, math.sin(an) * 1.05, 0)); hit_ = B(39.68) + .27 * ((A0 - an) % (2 * PI)) / 8.03; s = 0 if t < hit_ else min(t - hit_, .10) + max(0, min(t - hit_ - .10, .55)) * .42 + max(0, t - hit_ - .65) * 1.05; R_ = 3.0 - 1.35 * cl; yw = math.atan2(-u.y, -u.x); m, h = men[i], hel[i]
            if s == 0: jab = sum(.24 * near(t - B(k), .07) for k, who in ((38.5, (0, 3)), (39., (1, 4)), (39.35, (2, 0))) if i in who); st = math.sin(t * 13 + i) * (1 - cl); hh = u * (R_ - .42 - jab) + V((0, 0, 1.12)); man(m, h, u.x * (R_ - jab * .5), u.y * (R_ - jab * .5), yw, P(lean=16 + 40 * jab, nk=-4, nth=40 + 16 * st + 50 * jab, nkn=34, fth=-30 + 16 * st, fkn=16), nh=hh, fh=hh + u * .40); lance(i, hh, V((-u.x, -u.y, -.10 - .12 * (1 - rise_) + .05 * math.sin(i * 2.))), .95, .62)
            else:
                yf = (0, -.55, PI + .5, PI, PI + .25)[i]; q_ = ss(s / .10); yw += ((yf - yw + PI) % (2 * PI) - PI) * q_; vx, vz = THR[i]; Q = fallen(m, h, u.x * R_, u.y * R_, yw, s, vx, vz, limp=(10, -25, 30, -10, 20)[i]); hh = V((u.x, u.y, 0)) * (R_ - .4 + (2.0 + .5 * i) * s) + V((0, 0, 1.12 + (3.4 + .5 * (i % 3)) * s - 4.9 * s * s)); lance(i, V((hh.x, hh.y, max(.05, hh.z))), (math.cos(s * 11 + i), .3, math.sin(s * 11 + i)), .6, .6)
                if i == 4: h.hide_render = True
        mob(t * .4, 0, 1.4, y=(8., 18.), n=18, foe=10, seed=9); N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t)
        bl = ss((sp - .43) / .30); dd = mix(K(t, (B(38), 4.9), (B(38) + .12, 4.2, 'o'), (B(38.95), 4.0, 'l'), (B(39.05), 3.0, 'o'), (B(39.6), 2.1, 'l')), 5.7 + .35 * k2, bl); px = K(t, (B(38), -.6), (B(39.6), .30)) * (1 - bl); C = V((px, -dd, mix(.72, .60, bl))); o.update(cam=(tuple(C), (0, 0, mix(K(t, (B(38), 1.0), (B(39.05), 1.02), (B(39.5), 1.38)), 1.42, bl)), 45), roll=K(t, (B(38), -2), (B(38.95), 2), (B(39.05), -3, 'o'), (B(39.6), -5)) * (1 - bl) - 24 * math.sin(PI * min(1, max(0, sp))) ** 2); o['shake'] += sum(.022 * math.exp(-(t - B(k)) * 12) * math.cos((t - B(k)) * 90) for k in (38, 39) if t >= B(k))
        a = (k2 - .03) / .40
        if 0 < a < 1.02: h = hel[5]; h.hide_render = False; h.matrix_world = Matrix.Translation(V((.62, -1.0, 1.35)).lerp(C + V((.36, .50, .22)), a) + V((0, 0, .5 * math.sin(PI * min(1, a))))) @ Euler((k2 * 24, k2 * 15, 1.)).to_matrix().to_4x4() @ Matrix.Scale(.72, 4)
        o['hits'] = [(B(40), V((0, -.3, .10)), (0, 0, 1), 4)]; o['mb'] = 19 if 0 < sp < 1 else 5 if .2 < a < 1.02 else 0
    bows = [obj(join(warrior('bow', True, 4 + i), 'bowm%d' % i, [blk] * 4), c, idx=999) for i in range(7)]; mine += bows; armym = [obj(runm[False][i % 10], c, idx=999) for i in range(150)]; mine += armym; tearm = mat('tearm', (.62, .78, .92), .50, .08); trs = [Limb(4, tearm, c, 999) for _ in range(2)]; trd = [new(ball(), tearm, c, 999) for _ in range(4)]; off_ = [q.o for q in trs] + trd; mine += off_; r_ = random.Random(8); PLACE = []
    while len(PLACE) < 150: k_ = len(PLACE); y = 1.5 + 34 * (k_ / 150.) ** 1.25; x = r_.uniform(-1, 1) * (1.2 + .62 * y); PLACE.append((x + (.75 if x > 0 else -.75) * (y < 9), y, r_.random()))
    off()   # everything made for the charge stays out of the pictures before it
    def hidekid(): [setattr(o_, 'hide_render', True) for o_ in off_]
    def kidcrown(J, yaw, t, up, cry=1.):
        """his father's crown on the kid: far too big. up 0 = it hangs over his eyes, 1 = held up. Tears run out from under the rim, cry = how many. Gives the point of the rim in front"""
        N.bh.hide_render = True; N.tie.o.hide_render = True; N.crown.hide_render = False; Hd = J['head']; u = (Hd - J['neck']).normalized(); f = V((math.cos(yaw), math.sin(yaw), 0)); f = (f - u * f.dot(u)).normalized(); s_ = u.cross(f); R_ = .155 * boy.sc; tl = mix(.16, -.20, up); f2 = f * math.cos(tl) - u * math.sin(tl); u2 = f2.cross(s_); C = Hd + u * mix(.012, .052, up)
        N.crown.pass_index = N.crb; N.crown.matrix_world = Matrix.Translation(C) @ Matrix((f2, s_, u2)).transposed().to_4x4() @ Matrix.Scale(.86, 4); pt = lambda a, e, k=1.02: Hd + (f * math.cos(e) * math.cos(a) + s_ * math.cos(e) * math.sin(a) + u * math.sin(e)) * R_ * k
        for i, q in enumerate(trs):
            q.o.hide_render = cry <= 0; a = (.50, -.50)[i]; ln = min(1, cry) * (.92 + .08 * math.sin(t * 3 + i)); q.put([pt(a * (1 - .10 * w), .22 - 1.05 * ln * w) for w in (0, .33, .66, 1)], .0064)
        for i, q in enumerate(trd): w = (t * 1.5 + i * .27 + .1 * (i % 2)) % 1; a = (.50, -.50)[i % 2]; P_ = pt(a * .9, .2 - 1.1 * min(1, w / .5), 1.04) - V((0, 0, 4.9 * (max(0, w - .5) / 1.5) ** 2)); q.hide_render = cry < .5; q.matrix_world = Matrix.Translation(P_) @ Matrix.Diagonal((.0062, .0062, .0095, 1))
        return N.crown.matrix_world @ V((.150, 0, 0))
    def clash(t, t0, X):
        """two lines run into each other at X, second t0: ours from the left. The front men go down, the others are pushed back a few steps, but the line holds"""
        r = random.Random(11); s = t - t0; push = 1.3 * ss(s / 1.1)
        for i, o_ in enumerate(armym[:64]):
            foe_ = i % 2; rank = i // 16; y = 2.3 + r.random() * 9.; q = r.random(); sd = 1 if foe_ else -1; w = .32 + .95 * rank + .5 * q; near = rank == 0 and i % 5 < 2; v = 4.2 + q
            x = X + sd * (w + v * max(0, -s)) + push * (1 if foe_ or rank else .8); u = max(0, s - .08 * q) if near else 0; tilt = -min(1, u / .42) ** 1.6 * 1.45
            o_.hide_render = False; o_.data = runm[bool(foe_)][int((t / BT2 * (1 if s < .15 * rank else .55) + q) * 10) % 10]; o_.location = (x + (.5 * min(1, u / .4) * sd), y, rise(y, x) + .32 * math.sin(PI * min(1, u / .42))); o_.rotation_euler = (0, tilt, PI if foe_ else 0); o_.scale = (1.02,) * 3
    def melee(t, box, n=30, seed=5):
        """men who fight on behind the two that matter: pairs inside box (x0, x1, y0, y1), they push each other to and fro"""
        r = random.Random(seed); x0, x1, y0, y1 = box
        for i, o_ in enumerate(armym[100:100 + n]):
            if i % 2 == 0: cx, cy, q, a = r.uniform(x0, x1), r.uniform(y0, y1), r.random(), r.uniform(-.5, .5)
            s_ = 1 if i % 2 else -1; d_ = .42 + .16 * abs(math.sin(t * 5.2 + q * 6)); sw = .22 * math.sin(t * 2.3 + q * 9); x, y = cx + (s_ * d_ + sw) * math.cos(a), cy + (s_ * d_ + sw) * math.sin(a)
            o_.hide_render = False; o_.data = runm[i % 2 == 1][int((t / BT2 * .7 + q) * 10) % 10]; o_.location = (x, y, rise(y, x)); o_.rotation_euler = (0, .12 * math.sin(t * 5.2 + q * 6), a + (PI if i % 2 else 0)); o_.scale = (1.02,) * 3
    def flee(t, t0):
        """their king is dead: the others break and run, to the left in the scene (the last pictures are mirrored)"""
        r = random.Random(4)
        for i, o_ in enumerate(armym[:34]): y = r.uniform(6., 15.); q = r.random(); x = r.uniform(-3., 7.) - (4.6 + q) * (t - t0); o_.hide_render = x < -9; o_.data = runm[True][int((t / BT2 + q) * 10) % 10]; o_.location = (x, y, rise(y, x)); o_.rotation_euler = (0, 0, PI); o_.scale = (1.02,) * 3
    def shot5(t, o):
        """the kid stands alone with the flag. Their king points, a row of bows turns to him. His father, far away in the crowd, sees it"""
        if t < B(43.6):
            u = K(t, (B(41.35), 0), (B(42.3), 1, 'l')); wp = K(t, (B(42.25), 0), (B(42.6), 1)); dr = K(t, (B(42.5), 0), (B(43.1), 1)); N.show(king, False); [setattr(o_, 'hide_render', True) for o_ in (N.sword, N.kcl.o, N.tab.o, N.fur_.o)]
            boyrun(t, 0, 0, 0, p=P(lean=-3 + 1.2 * math.sin(t * 33), nk=-10 + 12 * math.sin(t * 6), nth=14, nkn=8, fth=-14, fkn=6), lift=.10); fo.data = N.arm6[min(7, int(8 * K(t, (B(41.7), 0), (B(42.7), 1))))]; fo.location = (9.0, 8.5, -.1); fo.rotation_euler = (0, 0, PI + .35); fo.scale = (1.35,) * 3; bpy.context.view_layer.update(); foc.matrix_world = fo.matrix_basis @ Matrix.Translation((-.02, 0, 2.60)); fo.hide_render = foc.hide_render = False
            for i, o_ in enumerate(bows): o_.hide_render = False; y_ = 1.2 + .95 * i; q = ss((t - B(42.35) - .035 * i) / .22); o_.location = (6.1 + .34 * i + .12 * (i % 2), y_, rise(y_, 6.)); o_.rotation_euler = (0, -.16 * dr, mix(PI * .45, PI + .08, q)); hh = V(o_.location) + V((-.48, 0, 1.42)); lance(i, hh, (-1, 0, .16), .42, .42) if i < 7 and q >= 1 else None
            mob(t, 2., .6, y=(9., 17.), n=24, foe=12, seed=16); ca = mix((.9 - .5 * u, -6.4 + .5 * u, .95), (3.9 + .5 * dr, -3.3 + .5 * dr, .85), wp); ta = mix((.55, 0, 1.22), (7.0, 4.2, 1.60), wp); o.update(cam=(ca, ta, 46), roll=-3 * wp); o['mb'] = 9 if 0 < wp < 1 else 0; N.kx[0] = 4. * wp; o['focus'] = mix(6., 9., wp); o['blur'] = .5
        else:
            N.show(boy, False); N.flag.put((0, 0, -30), (0, 0, -28), (1, 0, 0), t); hw = K(t, (B(43.72), 0), (B(43.92), 1, 'o')); yaw = -.15 + (PI + .15) * hw; x = 4.3; zi = K(t, (B(43.9), 0), (B(44.12), 1, 'o')); J, d = kg(t, P(lean=mix(20, -4, hw), nk=mix(16, -12, hw), nth=30, nkn=30, fth=-26, fkn=18), x, 0, yaw, mix((.30, -.30), (.05, -.42), hw), mix(-20, -58, hw), wind=(.5 * math.sin(PI * hw) - .2, .5 * hw, .15)); stuckarrow(J, yaw, t); mob(t, x, .8, y=(4., 14.), n=26, foe=17, seed=31); H_ = J['head']
            o.update(cam=((x - .55 + .15 * zi, mix(-3.6, -1.75, zi), 1.42), (H_.x - .05, H_.y, H_.z - .10), 44), roll=mix(0, 5, zi)); o['mb'] = 9 if 0 < hw < 1 else 0; o['focus'] = mix(3.6, 1.8, zi); o['blur'] = 1.6
    def shot6(t, o):
        """the kid. He takes the helmet off, he cries, his father's crown falls over his eyes, he holds it up with one hand. HE SAID ADVANCE!: the camera flies back in one move, and behind him there is an army"""
        N.show(king, False); [setattr(q, 'hide_render', True) for q in (N.sword, N.kcl.o, N.tab.o, N.fur_.o, *N.back5, *[d.o for d in N.drip])]; N.kx[0] = 0; HA = B(63); s = t - HA; yaw = -PI / 2 + .30; f = V((math.cos(yaw), math.sin(yaw), 0)); sd = V((f.y, -f.x, 0)); go = max(0, t - HA - .05); y = -2.1 * go * (go + .05) / (go + .3); g = ss((t - HA) / .25); ph = 2 * PI * (t - HA) / BT2
        cr = 1 - ss((t - B(61.2)) / .4); sob = (math.sin(t * 24) + .5 * math.sin(t * 37)) * (.55 + .45 * math.sin(t * 4.4)) * cr; sh = K(t, (B(61.4), 0), (B(61.9), .45, 'o'), (HA - .05, .5), (HA + .06, 1, 'o')); p = mix(mix(P(lean=13 + 2.6 * sob, nk=32 - 27 * K(t, (B(59.0), 0), (B(59.6), 1)) + 3.2 * sob, nth=6, nkn=6, fth=-6, fkn=5), P(lean=-7 + 1.2 * math.sin(t * 46) * sh, nk=-24 * sh, nth=18, nkn=8, fth=-18, fkn=5), sh), P(**run(ph, 20)), g)
        J = boy.pose(p, (0, y), yaw, breath=0); Hd = J['head']; he = K(t, (B(56.1), 0), (B(56.75), 1)); ha = max(0, t - B(56.75)); on = K(t, (B(57.1), 0), (B(57.95), 1)); up = K(t, (B(57.95), .92), (B(59.0), .92), (B(59.45), 1, 'o')); rimh = K(t, (B(58.6), 0), (B(59.05), 1)); pole = (J['neck'] - sd * .22 + f * .16 + V((0, 0, -.30))).lerp(J['neck'] - sd * .20 + f * .20 + V((0, 0, .34)), K(t, (HA - .10, 0), (HA + .05, 1, 'o')))
        top = Hd + V((0, 0, .06)) + f * .06; low = J['hip'] + f * .22 + V((0, 0, .12)); two = low.lerp(top, 1 - K(t, (B(56.75), 0), (B(57.1), 1))) if t < B(57.1) else low * (1 - on) ** 2 + (Hd + f * .42 + V((0, 0, .47))) * (2 * on * (1 - on)) + top * on * on; nh = (two + sd * .13).lerp(J['neck'] + sd * .24 + f * .12 + V((0, 0, -.24)), K(t, (B(58), 0), (B(58.5), 1))).lerp(Hd + f * .10 + sd * .13 + V((0, 0, .05)), rimh); fh = (two - sd * .13).lerp(pole, K(t, (B(58), 0), (B(58.6), 1))); J = boy.pose(p, (0, y), yaw, breath=0, nh=tuple(nh), fh=tuple(fh)); lift = N.boyly(J, yaw, t, lift=.10 * he); hidekid()
        if t < B(57.1):   # the helmet comes off and drops out of the picture
            M = N.bh.matrix_world.copy(); fl = V((0, 0, .16 * he)) + f * .10 * he - V((0, 0, 4.9 * ha * ha)) + f * .9 * ha; N.bh.matrix_world = Matrix.Translation(fl) @ M; N.crown.hide_render = True
        else:
            rim = kidcrown(J, yaw, t, up, K(t, (B(56.9), 0), (B(57.8), 1)))
            if on < 1: M = N.crown.matrix_world.copy(); N.crown.matrix_world = Matrix.Translation(two - Hd + V((0, 0, .05)) * (1 - on) - V((0, 0, .06)) - f * .06) @ M
        N.flag.w, N.flag.h = 1.5, 1.03; N.flag.put((.66, .75, 0), (.70, .80, 3.3), (1, .3, .1), t, droop=.24)
        for i, (o_, (x, yy, q)) in enumerate(zip(armym, PLACE)): rn_ = max(0, t - HA - (.10 + .12 * i if i < 2 else .28 + .16 * q)); v = 6.6 + 1.2 * q; r_ = min(1, rn_ / .2); st = 2 * PI * (t / BT2 * 1.3 + q); w = yy - v * rn_ * rn_ / (rn_ + .30); o_.data = runm[False][int((t / BT2 * 1.3 + q) * 10) % 10 if rn_ > 0 else 2 + 5 * (i % 2)]; o_.location = (x * (1 + .10 * r_ * (w < 0)), w, rise(max(1., w), x) + .10 * r_ * abs(math.sin(st))); o_.rotation_euler = (.10 * r_ * math.sin(st), .30 * r_, -PI / 2 + .25 * (q - .5)); o_.scale = (1.02,) * 3; o_.hide_render = False
        z = K(t, (HA - .03, 0), (HA + .10, .10, 'i'), (T_(60.5), .30, 'l'), (T_(61.7), 1)); a = K(t, (B(56), 0), (B(61.5), 1)); C0 = V((.16, -1.62 + .30 * a, 1.0)); C1 = V((.25, -6.4, 1.35)); o.update(cam=(tuple(C0.lerp(C1, z)), tuple(V((.05, y, 1.02 + .02 * a)).lerp(V((.05, y + 2., 1.10)), z)), mix(38, 47, z)), roll=1.5 * math.sin(t * 1.3) * (1 - z)); o['shake'] += .008 * sh * (1 - g) * math.sin(t * 70) + .05 * (math.exp(-s * 8) * math.cos(s * 92) if s >= 0 else 0)
        if s < 0: o['lamp'] = ((-.45, -1.75, 1.25), 24)
        if s >= 0: o['lamp'] = ((.35, y - 1.9, 1.3), 44)      # the light runs with him
        o['breath'] = (Hd + f * .20 - V((0, 0, .06)), t, cr); o['caps'] = pop('"HE SAID', (.5, .100), 1.7, t, B(61.6), B(65)) + pop('ADVANCE!"', (.5, .165), 2.3, t, HA, B(65)); o['flash'] = .75 - s / .14 if s >= 0 else 0; o['hits'] = [(HA + .30 + .26 * k_, V((x_ * (1 - .1 * k_), 1.2 - 1.1 * k_, .1)), (0, 0, 1), 0) for k_ in range(5) for x_ in (-1.6, 1.6)]; o['red'] = 1 - K(t, (B(56), 0), (B(59.5), 1)); o['focus'] = mix(1.6, 11., z); o['blur'] = mix(2.6, .6, z)
    def act(t):
        [setattr(q, 'hide_render', True) for q in EXTRA]; o = dict(shake=0, caps=[], roll=0, slash=[], hits=[], flash=0); off(); [N.show(m, False) for m in men]; [setattr(q.o, 'hide_render', True) for q in N.mcl]; N.show(fk, False); [setattr(q, 'hide_render', True) for q in N.fly]
        N.crown.hide_render = B(41.35) <= t < B(43.6); N.tie.o.hide_render = True      # his father wears it again: the boy gave it back before the roar
        hel[5].hide_render = True
        r = t; t = warp(t)
        if r < B(28): shot1(r, o)
        elif r < B(30.4): shot1b(t, o)
        elif r < B(33): N.show(boy, True); shot2(t, o)
        elif r < B(38): N.show(boy, False); shot3b(t, o)
        elif r < B(41.35): N.show(boy, False); shot4(t, o)
        elif r < B(50): shot5(r, o)
        else: shot6(r, o)
        t = r
        if any(-.07 < t - B(k) < .0 for k in (31, 32, 37)) or B(32.7) < t < B(33): o['mb'] = 9
        if t >= B(28):
            (c0, c1, fv) = o['cam']
            for i, (k, w) in enumerate(KICK.items()):
                s = t - B(k); e = math.exp(-s * 9) if 0 <= s < .5 else 0; fv += w * (3. * ss((s + .16) / .16) if -.16 < s < 0 else 0) - 6.5 * w * e; o['roll'] += (-1) ** i * 4.2 * w * e * math.cos(s * 17)   # wide before the blow, thrown into it, then it swings out
            o['cam'] = (c0, c1, fv)
        for h, *_ in o['hits']: s = t - h; o['shake'] += .075 * math.exp(-s * 11) * math.cos(s * 95) if s >= 0 else 0
        return o
    X2_ = -2.2 + 3.3 * BT2 + 1.06; X3_ = -2.2 + 6.6 * BT2 + 1.05
    def BLOOD(t):
        """(beat, where, which way, how much) of every blow that draws blood. Black, like ink"""
        L = [(29, V((-2.7 + 3.7 * BT2 * .93 - 2.05, 1.4, 1.25)), (-1, 0, .5), .6), (32, V((X2_ - .12, -.12, 1.30)), (.55, -.10, .85), 1.2), (37, V((-.16, .12, 1.34)), (-.75, .05, .55), 1.3)] if t < B(38) else []
        L += [(39, V((-.10, .0, 1.05)), (-.8, -.2, .6), .8)] if B(39) <= t < B(39.62) else []; cut_ = {29: 30.4, 32: 32.97, 37: 38, 39: 39.62}; L = [q for q in L if B(q[0]) <= t < B(cut_[q[0]])]
        if B(39.6) < t < B(41.35):
            for an in ANG: u = V((math.cos(an) * .78, math.sin(an) * 1.05, 0)); L.append((100 + B(39.68) + .27 * ((1.25 - an) % (2 * PI)) / 8.03, u * 1.55 + V((0, -.1, 1.30)), (u.x, u.y - .1, .55), 1.15))
        return L
    def paint(p, t, o):
        """on the finished picture: dust from every blow, a few dark drops, splinters, the white flash of a cut"""
        if o.get('breath') and o['breath'][2] > .05:   # his breath in the cold, one cloud per sob
            P_, tb, cr = o['breath']; q = (tb * 1.45) % 1; H.dust(p, V(P_), q / 1.45, .16 * cr, (.5, -1, .15), (.80, .82, .84), T=.62, seed=int(tb * 1.45) + 3)
        for h, P_, d, kind in o['hits']:
            s = t - h
            if s < 0: continue
            if kind < 2: H.dust(p, P_, s, (.7, .8)[kind], d, (.30, .29, .29), T=.42, seed=int(h * 10))
            else: [H.dust(p, V(P_) + V((i * .34, .02 * i, 0)), s + .13, 1.15 - .12 * abs(i), (i * .8, 0, 1), (.66, .64, .62), T=.9, seed=int(h * 10) + i) for i in ((-2, -1, 0, 1, 2) if kind == 2 else (-4, -3, 3, 4) if kind == 4 else (-3, -2, -1, 0, 1, 2, 3))]
        for k, P_, d, w in BLOOD(t): H.ink(p, P_, t - B(k) if k < 100 else t - (k - 100), d, w, seed=int(k * 10) % 97, z=o.get('z'), m_=.02 if k == 37 else .55)
        if 'mouth' in o:
            for a, i in o['mouth'][1]:
                if a > 0: H.dust(p, o['mouth'][0], a, .5, (1, -.1, .5), (.80, .83, .87), T=.50, spread=.28, seed=i + 3, grains=0); H.drops(p, o['mouth'][0], a, .7, (1, -.2, .5), (226, 230, 236), T=.45, seed=i + 5)
        if o.get('mirror'):   # the camera jumps to his other side
            from PIL import Image, ImageOps; ImageOps.mirror(Image.open(p).convert('RGB')).save(p)
        cape(p, (t - B(33)) / .11); H.inklens(p, (t - B(40) - .03) / .5)
        if any(0 <= t - B(k) < 1 / 30. - .001 for k in (37, 40)): H.flip(p)
        rain(p, t, wet(t)); rain(p, t, .55 * K(t, (B(28), 1), (B(43), .8), (B(45), 0)) if B(28) <= t < B(45) else 0, lean=-3.2, col=(236, 226, 206), v=2.2, seed=5, splash=False)
        if o['flash'] > 0:
            from PIL import Image
            im = Image.open(p).convert('RGB'); Image.blend(im, Image.new('RGB', im.size, (255, 252, 246)), min(1, o['flash'])).save(p)
    def leave(): off(); [N.show(m, False) for m in men]; [setattr(h, 'hide_render', True) for h in hel]
    act.leave = leave; act.tools = types.SimpleNamespace(run=run, kidcrown=kidcrown, hidekid=hidekid, mob=mob, man=man, fallen=fallen, blade=blade, lance=lance, hrs=hrs, gal=gal, wind=lambda: None, flee=flee, clash=clash, melee=melee, boyrun=boyrun, tears=off_, bows=bows, kg=kg)
    return act, paint, N.kx
