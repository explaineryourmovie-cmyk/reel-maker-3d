"""second half of the film: 16.2 - 38.5 s, the fight, the fall, the scream, the army, the silence"""
from filmkit import *
from filmkit import R_
import copy
def warpt(t, hits, A=.055):
    """the picture sticks on a blow for a moment and then catches up"""
    return t - sum(A * ss((t - h) / .07) * (1 - ss((t - h - .07) / .26)) for h in hits)
class Foes:
    """black men with red shields, seen from near"""
    def __init__(s, N, n, seed=0):
        w = copy.copy(N.w); w.trim = mat('ftrim', (.05, .045, .045), 0, .5); cr = N.w.crowd if N.w.foe else foecrowd(N); w.mtun = battered('ftun', (.085, .078, .076), 'cloth', True, (.8, .8, .4), dirt=.5, blood=.2); w.mcape = battered('fcape', (.040, .036, .038), rag=.6, glow=.3, dirt=.5, blood=.1); w.bskin = mat('fskin1', (.13, .12, .125), 0, .7); w.bhead = mat('fhead1', (.15, .14, .145), 0, .6); w.helm = battered('fhelm', (.20, .20, .22), 'steel', True, (.6,) * 3, dirt=.3, blood=.3); w.shcl = battered('fsh', (.50, .43, .32), 'cloth', True, (2.,) * 3, dirt=.5, blood=.2); w.mail = w.bskin
        for m, k in ((w.mtun, 4.), (w.mcape, 2.), (w.bskin, 7.), (w.bhead, 8.), (w.helm, 8.), (w.shcl, 3.)): sunrim(m, N.SUN, k, G3, .42)
        s.N = N; s.m = [Soldier(N.c, w, 'fo%d' % i, sc=1.04 + .03 * (i % 3), spear=i % 2 == 0, shield=True, seed=i + seed) for i in range(n)]; s.R = RUN(); s.ax = [None if m.sp else obj(swordmesh(w.helm, w.helm, w.leath, .9), N.c, idx=fid()) for m in s.m]
    def arm_(s, i, J, r_, d):
        if s.ax[i]: hold(s.ax[i], J[r_ + 'h'], d)
    def hide(s, i, h=True):
        m = s.m[i]; s.N.hide = None
        for o in allof(m) + ([s.ax[i]] if s.ax[i] else []): o.hide_render = h
    def run(s, i, t, xy, yaw, raise_=1.):
        """running at somebody, weapon up; xy = where his hips are now"""
        m = s.m[i]; q = s.R.at(t + i * .31 + 4, (0, 0), yaw); q = shift(q, (xy[0] - q['hip'][0], xy[1] - q['hip'][1], 0)); f = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((f.y, -f.x, 0)); h = V(q['hip'].tolist()); q = RM.arm(q, 'r', h + rt * .30 + f * mix(.1, -.05, raise_) + V((0, 0, mix(.3, .92, raise_))), 1., 1.10); q = RM.arm(q, 'l', h - rt * .22 + f * .34 + V((0, 0, .32)), 1., 1.10)
        return s._p(m, i, q, yaw, t, tuple(f * .9 + V((0, 0, .35))), tuple(f + V((0, 0, .1))))
    def _p(s, m, i, q, yaw, t, sp, sh):
        r, l = R_(yaw); J = m.put(P(), None, yaw, tuple(-V((math.cos(yaw), math.sin(yaw), 0)) * .5 + V((0, 0, .2))), t, joints=RM.fig(q, yaw, m.sc), spear=sp, shield=sh)
        if m.sh: n = V(sh).normalized(); m.sh.matrix_world = Matrix.Translation(J[l + 'h'] + n * .07) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if m.sp: m.sp.matrix_world = Matrix.Translation(J[r + 'h']) @ V(sp).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        s.arm_(i, J, r, sp); return J
    def fly(s, i, t, h, xy, yaw, vx=3.2, vz=2.6, vy=0., limp=12, spin=1.):
        """thrown by a blow at the time h (gravity, one bounce, lies), from reels/advance/charge.py"""
        m = s.m[i]; z0 = .95; s_ = max(0, t - h); T = (vz + math.sqrt(vz * vz + 2 * 9.8 * (z0 - .17))) / 9.8; u = min(1, s_ / T); z = z0 + vz * s_ - 4.9 * s_ * s_ if s_ < T else .17 + max(0, .75 * (s_ - T) - 4.9 * (s_ - T) ** 2); f = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((f.y, -f.x, 0)); w = vx * (min(s_, T) + .22 * (1 - math.exp(-max(0, s_ - T) * 6))); nr = lambda x, w_: math.exp(-(x / w_) ** 2)
        bd = 1.35 * math.sin(PI * min(1, u * 1.3) ** .7) if u < .77 else 0; fl = math.sin(9 * min(s_, T) + 1); p = P(lean=-88 * ss(u * 1.15) * spin + 30 * nr(s_, .07), nk=34 * bd - 10, nth=72 * bd + 24, nkn=30 + 46 * bd, fth=52 * bd + 6, fkn=16 + 30 * abs(fl) * bd, nsh=46 * nr(s_, .10) + limp - 26 * math.sin(7 * min(s_, T) + limp) + 150 * ss((u - .45) / .5), nel=14 + 26 * abs(fl), fsh=60 * nr(s_, .10) - limp + 30 * math.sin(6 * min(s_, T) + 2 + limp) + 130 * ss((u - .50) / .5), fel=20 + 30 * abs(math.sin(5 * s_)))
        x, y = xy[0] - f.x * w + rt.x * vy * min(s_, T), xy[1] - f.y * w + rt.y * vy * min(s_, T); J = m.put(p, (x, y), yaw, (.2, .1, .3 * (1 - u)), t, rz=z, spear=tuple(f * math.cos(3 * u) + V((0, 0, math.sin(3 * u) + .1))), shield=tuple(f * (1 - u) + V((0, .2, .1 + u)))); s.arm_(i, J, R_(yaw)[0], tuple(f * .8 + V((0, .3, .5 - u)))); return J
def cut(path, C, r0, r1, a0, a1, k=1., tilt=0., col=(232, 240, 255)):
    """the light a blade leaves, lying in the plane of the cut: round C, angles in degrees on the ground plane (0 = +x, 90 = away), tilt lifts the end"""
    from PIL import Image, ImageDraw, ImageFilter
    if k <= .02: return
    im = Image.open(path).convert('RGB'); W, H_ = im.size; m = Image.new('L', (W, H_), 0); D_ = ImageDraw.Draw(m); n = 40; q = lambda a, R, u: H._px(V(C) + V((math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R, tilt * (u - .5))), W, H_)
    for i in range(n): u, v = i / n, (i + 1) / n; A = lambda x: a0 + (a1 - a0) * x; f = lambda x: r1 - (r1 - r0) * x ** 1.6; D_.polygon([q(A(u), r1, u), q(A(v), r1, v), q(A(v), f(v), v), q(A(u), f(u), u)], fill=int(255 * u ** 1.6))
    g = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 400)), np.float32) / 255 * k; gl = np.asarray(m.resize((W // 4, H_ // 4)).filter(ImageFilter.GaussianBlur(W / 60)).resize((W, H_)), np.float32) / 255 * k * .5; a = np.asarray(im, np.float32); c_ = np.array(col, np.float32); Image.fromarray(np.clip(a + (c_ - a) * (g * .75)[..., None] + c_ * gl[..., None], 0, 255).astype(np.uint8)).save(path)
def allof(m):
    """every object of a Soldier"""
    O = []; f = m.f
    for v in (*vars(f).values(), m.cl, m.h, m.sh, m.sp):
        for q in (v.values() if isinstance(v, dict) else v if isinstance(v, (list, tuple)) else [v]):
            q = getattr(q, 'o', q)
            if isinstance(q, bpy.types.Object): O.append(q)
    return [o for o in O if o not in f.strp.values()]
def foecrowd(N):
    if not hasattr(N, 'fc'): N.fc = [mat('fskin', (.10, .09, .09)), mat('fcloth', (.022, .018, .020), 0, .85), mat('fsteel', (.10, .10, .12), 0, .35), mat('fwood', (.03, .02, .016)), battered('fshield', (.42, .36, .27), 'cloth', True, (2.,) * 3, dirt=.5, blood=.2)]; [sunrim(m_, N.SUN, 2.6, G3, .36) for m_ in N.fc]
    return N.fc
def place(foe, **k):
    def f(c, cam): N = s_mud(c, cam, foe=foe, raw=True, **k); N.w.foe = foe; return N
    return f
def foemats(N):
    if not hasattr(N, 'fmt'): N.fmt = list(N.w.crowd if N.w.foe else foecrowd(N)); N.fmt[1] = battered('fred', (.085, .078, .075), 'cloth', True, (.8, .8, .4), dirt=.5, blood=.1); sunrim(N.fmt[1], N.SUN, 3., G3, .42)
    return N.fmt
def mesh10(N, foe): M = foemats(N) if foe else [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]; return [join(warrior('run', foe, 3 + i % 4, run=2 * PI * i / 10), ('fr%d' if foe else 'or%d') % i, M) for i in range(10)]
class Mob:
    """runners made of ten meshes; L = [(x, y)], yaw, v = speed"""
    def __init__(s, N, M, L, yaw, v, seed=1): r = random.Random(seed); s.M, s.yaw, s.v = M, yaw, v; s.O = [(obj(M[0], N.c, idx=fid()), x, y, r.random(), r.uniform(.94, 1.06)) for x, y in L]; s.f = (math.cos(yaw), math.sin(yaw))
    def put(s, t, s_):
        for o, x, y, f, k in s.O: q = (t - DROP) / BT + round(f) * .5 + .10 * (f - .5); o.data = s.M[int(q * 10) % 10]; d = s.v * k * s_; o.location = (x + s.f[0] * d, y + s.f[1] * d, .09 * abs(math.sin(2 * PI * q)) * min(1, s.v)); o.rotation_euler = (0, .16 * min(1, s.v), s.yaw); o.scale = (1.03 * k,) * 3
EA = dict(s=ss, i=lambda u: u ** 2.6, o=lambda u: 1 - (1 - u) ** 2.4, l=lambda u: u)
def act(he, t, yaw, xy, keys, g=0., wind=None, head=0., L=1.3, view=(0, 1, 0), z=0.):
    """keys: (time, ease, along, pose, right hand, left hand, blade, shield), all vectors (forward, right, up), hands measured from the hips"""
    i = max(0, min(len(keys) - 2, sum(t >= k[0] for k in keys) - 1)); a, b = keys[i], keys[i + 1]; u = EA[b[1]](max(0, min(1, (t - a[0]) / max(1e-6, b[0] - a[0])))); m = lambda n: V(a[n]).lerp(V(b[n]), u); f = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((f.y, -f.x, 0)); W = lambda q: f * q.x + rt * q.y + V((0, 0, q.z)); al = mix(a[2], b[2], u); p = mix(a[3], b[3], u); X = (xy[0] + f.x * al, xy[1] + f.y * al); J = lr(he.ld.f.pose(p, X, yaw, breath=.8), yaw); h = V(J['hip'].tolist()) + V((0, 0, z)); wd = wind or tuple(-f * .45 + V((0, 0, .15))); he.put(t, yaw, J=J, z=z, rh=h + W(m(4)), lh=h + W(m(5)), sword=tuple(W(m(6))), shield=tuple(W(m(7))), wind=wd, head=head, L=L, view=view); return V(he.J['neck'])
PW = P(lean=-6, nk=6, nth=34, nkn=34, fth=-22, fkn=20); PS = P(lean=26, nk=-10, nth=52, nkn=56, fth=-34, fkn=14); PF = P(lean=34, nk=-8, nth=56, nkn=66, fth=-36, fkn=20); PG = P(lean=12, nk=-4, nth=34, nkn=40, fth=-26, fkn=26); PB = P(lean=20, nk=0, nth=46, nkn=40, fth=-36, fkn=10)
AIR = P(lean=6, nk=0, nth=78, nkn=92, fth=-30, fkn=66)
def fight1(c, cam):
    """from the side: he comes down out of the jump, the blade lands on beat 7, the shield throws the next one on beat 9"""
    N = place(True, hump=0., host_y=24., n_men=0)(c, cam); he = Hero(N); F = Foes(N, 4); r = random.Random(3); own = Mob(N, mesh10(N, False), [(-3.2 - .55 * (i % 9) - r.random(), 3.6 + .62 * (i // 3) + r.random() * .4) for i in range(36)], 0., 3.4); foe = Mob(N, mesh10(N, True), [(3.6 + .55 * (i % 9) + r.random(), 3.8 + .62 * (i // 3) + r.random() * .4) for i in range(36)], PI, 2.6, 2); H7, H8, H9 = B(7), B(8), B(9); hi = [H7, H8, H9]; T0 = B(6)
    keys = [(T0, 's', -1.55, AIR, (-.20, .22, .95), (.34, -.24, .40), (-.75, .1, .75), (.9, -.3, .2)), (H7 - .10, 's', -.30, AIR, (-.18, .20, 1.02), (.30, -.26, .36), (-.85, .1, .6), (.8, -.4, .2)), (H7, 'i', 0., PS, (.52, .12, .42), (-.05, -.34, .30), (.95, 0, .12), (.5, -.8, .1)), (H7 + .16, 'o', .06, PF, (.42, .05, -.10), (-.15, -.36, .30), (.72, 0, -.68), (.4, -.9, .1)), (H8 - .13, 's', .22, PG, (-.20, .30, .02), (.14, -.28, .40), (-.45, .2, -.85), (.8, -.5, .1)), (H8, 'i', .55, PS, (.54, .06, .66), (-.10, -.34, .32), (.82, -.05, .55), (.3, -.9, .1)), (H8 + .14, 'o', .60, PB, (.18, .05, 1.08), (-.12, -.34, .32), (-.10, 0, 1), (.3, -.9, .1)), (H9 - .15, 's', .68, PW, (-.20, .30, .50), (.02, -.14, .44), (-.5, .2, .8), (1, -.1, .1)), (H9, 'i', 1.25, PB, (-.34, .28, .12), (.58, -.04, .50), (-.3, .3, -.8), (1, 0, .15)), (H9 + .2, 'o', 1.36, PB, (-.30, .30, .16), (.56, -.02, .56), (-.3, .3, -.8), (1, 0, .3)), (B(10) + .1, 's', 1.5, PG, (-.1, .32, .4), (.3, -.2, .4), (.1, .2, .9), (1, -.2, .1))]
    def upd(t):
        w = warpt(t, hi); z = .95 * (1 - ss((t - T0) / (H7 - T0)) ** 1.6) if t < H7 else 0; act(he, w, 0., (-.35, 0), keys, z=z)
        x1 = .60 + 3.2 * max(0, H7 - w); F.run(0, w, (x1 + .18, .06), PI) if w < H7 else F.fly(0, w, H7, (.78, .06), PI, 2.6, 1.9)
        x2 = 1.84 + 3.3 * max(0, H9 - w); F.run(1, w, (x2, .0), PI) if w < H9 else F.fly(1, w, H9, (1.84, 0), PI, 4.6, 3.4)
        x3 = 1.20 + 3.3 * max(0, H8 - w); F.run(2, w, (x3, -.05), PI) if w < H8 else F.fly(2, w, H8, (1.20, -.05), PI, 3.2, 4.4, -.9); F.run(3, w, (3.5 + 3.0 * (B(10) - w), -.25), PI); own.put(w, w - T0); foe.put(w, w - T0); cx = K(t, (T0, -1.45), (H7, .05), (B(8), .22), (H9 - .14, .62), (H9 + .14, 1.25), (B(10), 1.5)); imp = hitk(t, [(H7, 1.3), (H8, 1.1), (H9, 1.4)], .05, 8, 13); a_ = []
        if H7 - .09 <= t < H7 + .12: a_.append(lambda p: slash(p, (-.05, 0, 1.35), .95, 1.22, 120, mix(20, -40, ss((t - H7 + .09) / .18)), k=.5 * (1 - ss((t - H7) / .12))))
        if H8 - .08 <= t < H8 + .14: a_.append(lambda p: slash(p, (.30, 0, 1.25), .95, 1.22, -60, mix(-40, 95, ss((t - H8 + .08) / .18)), k=.5 * (1 - ss((t - H8 - .02) / .12))))
        for h, P_ in ((H7, (.62, -.1, 1.25)), (H8, (1.05, -.15, 1.35)), (H9, (1.5, -.1, 1.2))): a_ += [lambda p, h=h, P_=P_: sparks(p, P_, t - h, 40, 3, .36, (.8, .4))] if 0 <= t - h < .6 else []
        return dict(cam=((cx - .55, -3.9, .34), (cx, 0, 1.28 + .3 * z), 50 - 4 * sum(math.exp(-(t - h) * 9) * (t >= h) for h in hi)), roll=3 * imp / .05 * .3, shake=imp, rain=1.1, after=a_)
    return upd, N
def fight2(c, cam):
    """from low behind him: a wall of them, one wide cut on beat 11 takes two, beat 12 steel on steel on his shield, beat 13 he answers"""
    N = place(True, hump=0., host_y=9., n_men=0)(c, cam); he = Hero(N); F = Foes(N, 5, 4); foe = Mob(N, mesh10(N, True), [((i % 9 - 4) * .8 + .3 * math.sin(i * 7), 5.0 + .8 * (i // 9)) for i in range(45)], DN, 1.5, 5); T0 = B(10); H = [B(11), B(12), B(13)]; XY = [(-.30, 1.02), (.46, 1.08), (-.10, .95), (1.5, 1.9), (-1.5, 2.1)]
    keys = [(T0, 's', 0., PG, (.1, .46, .40), (.30, -.28, .40), (-.3, .9, .5), (.9, -.3, .1)), (H[0] - .14, 's', .12, PW, (-.12, .50, .50), (.20, -.36, .40), (-.55, .85, .3), (.7, -.7, .1)), (H[0], 'i', .28, PS, (.58, .10, .48), (-.05, -.44, .36), (.95, .1, .12), (.2, -1, .1)), (H[0] + .13, 'o', .32, PS, (.32, -.38, .44), (-.20, -.40, .30), (.2, -.95, .12), (.1, -1, .1)), (H[1] - .10, 's', .34, PG, (.0, .10, .30), (.34, -.16, .80), (-.3, .6, -.6), (.8, 0, .6)), (H[1], 'i', .36, P(lean=4, nk=8, nth=50, nkn=70, fth=-20, fkn=50), (-.12, .30, .28), (.34, -.06, .84), (-.3, .6, -.6), (.75, 0, .7)), (H[1] + .2, 's', .30, P(lean=8, nk=4, nth=46, nkn=62, fth=-20, fkn=46), (-.2, .36, .22), (.34, -.08, .82), (-.2, .6, -.7), (.8, 0, .6)), (H[2] - .10, 's', .34, PG, (-.26, .34, .12), (.30, -.34, .50), (.5, .3, -.8), (.7, -.6, .2)), (H[2], 'i', .52, PS, (.52, .08, .62), (.0, -.46, .34), (.6, -.05, .85), (.2, -1, .1)), (B(13.6), 'o', .56, PB, (.36, .04, 1.02), (-.1, -.44, .30), (.2, -.1, .98), (.2, -1, .1))]
    def upd(t):
        w = warpt(t, H); act(he, w, UP, (0, -.25), keys, wind=(.25 * math.sin(w * 5), -.55, .25), view=(0, -1, 0)); foe.put(w, w - T0)
        for i, (x, y) in enumerate(XY[:3]):
            h = (H[0], H[0] + .04, H[2])[i]
            if w < h: y_ = y + 3.4 * max(0, (H[1] if i == 2 else h) - w); F.run(i, w, (x, y_ + (.3 * (w - H[1]) if i == 2 and w > H[1] else 0)), DN)
            else: F.fly(i, w, h, (x, y), DN, *((2.2, 2.2, 2.4), (2.6, 2.6, 3.2), (3.6, 3.8, .3))[i])
        for i in (3, 4): F.run(i, w, (XY[i][0], XY[i][1] + 2.2 * (B(14) - w)), DN)
        imp = hitk(t, [(h, 1.3) for h in H], .05, 8, 13); a_ = []
        if H[0] - .08 <= t < H[0] + .14: a_.append(lambda p: cut(p, (.0, .05, 1.30), .75, 1.30, 10, mix(40, 175, ss((t - H[0] + .08) / .18)), .9 * (1 - ss((t - H[0] - .02) / .14)), .2))
        for h, P_ in zip(H, ((.15, .8, 1.3), (.42, .6, 1.95), (.25, .7, 1.45))): a_ += [lambda p, h=h, P_=P_: sparks(p, P_, t - h, 60, 5, .42, (.2, .8))] if 0 <= t - h < .42 else []
        u = (t - T0) / (B(13.6) - T0); return dict(cam=((mix(1.60, 1.35, ss(u)), mix(-2.25, -2.50, u), .50), (mix(-.05, .0, u), .55, 1.38), 54 - 4 * sum(math.exp(-(t - h) * 9) * (t >= h) for h in H)), roll=mix(3, -3, u), shake=imp, rain=1.1, after=a_)
    return upd, N
def fight3(c, cam):
    """round him: the spin on beat 15 throws three at once, then he stands alone among them and lifts the sword"""
    N = place(False, hump=0., n_men=0, host_y=70.)(c, cam); he = Hero(N); F = Foes(N, 4, 9); r = random.Random(6); own = Mob(N, mesh10(N, False), [((i % 10 - 4.5) * .75 + r.uniform(-.2, .2), 3.6 + .8 * (i // 10)) for i in range(60)], DN, .25, 7); T0 = B(13.6); H1 = B(15); A = [(-.92, -.42), (.95, -.30), (-.62, .95), (.70, .95)]; AN = [math.atan2(-y, -x) for x, y in A]
    def upd(t):
        w = warpt(t, [B(14), H1]); th = math.exp(-((w - B(14)) / .11) ** 2); HH = (B(14), H1, H1, H1); sp = K(w, (B(14), 0), (B(14.7), -.10), (B(15.35), 1, 'o')); yaw = DN + .25 + 2 * PI * sp; yy = (yaw + PI) % (2 * PI) - PI; lift = K(w, (B(15.6), 0), (B(16.3), 1)); dn = K(w, (T0, .5), (B(14.6), 1), (B(15.3), .8), (B(15.9), 0)); p = mix(P(lean=2, nk=-12, nth=16, nkn=10, fth=-14, fkn=8), P(lean=16, nk=-2, nth=52, nkn=70, fth=-26, fkn=44), dn); J = lr(he.ld.f.pose(p, (0, 0), yy, breath=1.), yy); h = V(J['hip'].tolist()); f = V((math.cos(yy), math.sin(yy), 0)); rt = V((f.y, -f.x, 0)); rh = (h + f * (.10 + .30 * th) + rt * (.30 + .28 * th) + V((0, 0, .36 + .10 * th))).lerp(h + f * .05 + rt * .30 + V((0, 0, 1.18)), lift); sw = V(tuple(f * .25 + rt * .95 + V((0, 0, .08)))).lerp(V((.05, -.1, 1)), lift)
        he.put(t, yy, J=J, rh=rh, lh=h - rt * .40 + f * .18 + V((0, 0, .30)), sword=tuple(sw), shield=tuple(-rt * .8 + f * .5), wind=tuple(-rt * .9 * math.sin(PI * sp) - f * .35 + V((0, .15, .30 * math.sin(PI * max(0, min(1, sp))) + .08))), L=1.25)
        for i, ((x, y), a) in enumerate(zip(A, AN)):
            if w < HH[i]: F.run(i, w, (x * (1 + 2.9 * (HH[i] - w)), y * (1 + 2.9 * (HH[i] - w))), a)
            else: F.fly(i, w, HH[i] + .02 * i, (x, y), a, (3.6, 3.8, 3., 3.)[i], (2.6, 3.0, 2.8, 3.)[i])
        own.put(w, w - T0); imp = hitk(t, [(B(14), 1.), (H1, 1.7)], .05, 7, 13); a_ = ([lambda p: sparks(p, (-.85, -.35, 1.35), t - B(14), 50, 4, .4, (-.8, .5))] if 0 <= t - B(14) < .4 else []) + ([lambda p: sparks(p, (-.5, -.5, 1.3), t - H1, 70, 8, .45, (0, .8))] if 0 <= t - H1 < .45 else []) + ([lambda p: cut(p, (0, 0, 1.25), .8, 1.35, math.degrees(yaw) - 90 - 200 * ss((t - B(14.7)) / .2), math.degrees(yaw) - 90, .8 * ss((t - B(14.7)) / .1) * (1 - ss((t - H1 - .05) / .15)), .0)] if B(14.7) < t < H1 + .2 else []); u = (t - T0) / (B(17) - T0); k = ss(u); an = mix(-PI / 2 - .55, -PI / 2 + .30, k); d = mix(3.3, 2.9, k); return dict(cam=((math.cos(an) * d, math.sin(an) * d, mix(.95, .42, k)), (0, 0, mix(1.05, 1.52, k)), 54 - 5 * math.exp(-max(0, t - H1) * 7) * (t >= H1)), fire=0, roll=mix(-4, 2, k), shake=imp, rain=1.1, after=a_)
    return upd, N
KN = P(lean=22, nk=24, nth=88, nkn=92, fth=-6, fkn=96)
def stuck(N, n=3): return [obj(N.am, N.c, idx=998) for _ in range(n)]
def pin(A, J, t, hits, yaw):
    """the arrows in him: shoulder and thigh, they move with him"""
    f = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((f.y, -f.x, 0)); nk, hp = V(J['neck']), V(J['hip']); Q = [(nk.lerp(hp, .22) + rt * .13 + f * .12, f * .40 + V((0, 0, .06)) + rt * .9), (nk.lerp(hp, .60) - rt * .10 + f * .13, f * .55 + V((0, 0, .02)) - rt * .75), (nk.lerp(hp, .84) + rt * .11 + f * .13, f * .8 + V((0, 0, .30)) + rt * .25)]
    for o, (q, d), h in zip(A, Q, hits): s = h - t; o.hide_render = s > .26; d = d.normalized(); aim(o, q + d * 24 * max(0, s), d + V((.05 * math.exp(-max(0, -s) * 9) * math.sin(-s * 70) if s < 0 else 0, 0, 0)), 1.0)
HA = (B(17), B(17.5), B(17.75))
def fall(c, cam):
    """the song dies with the arrow. He sinks to one knee, behind him the whole army stops"""
    N = place(False, hump=.15, n_men=6)(c, cam); he = Hero(N); A = stuck(N); M = mesh10(N, False); st = join(warrior('stand', False, 2), 'stm', [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]); T0 = B(17) - .20; by = Boy(N)
    def upd(t):
        d = K(t, (B(17), 0), (B(17) + .12, .18, 'o'), (B(17) + .30, .22), (B(17) + .42, .40, 'o'), (23.35, 1, 'i')); hd = K(t, (23.3, 0), (23.45, 1, 'o')); j = hitk(t, [(B(17), 1), (B(17) + .30, .8)], .05, 9, 5); up = P(lean=2 - 240 * j, nk=-12, nth=16, nkn=10, fth=-14, fkn=8); br = .5 + .5 * math.sin((t - 23.4) * 3.6); p = mix(up, KN, d); p['lean'] += 5 * math.sin(PI * hd) + 2.5 * br * hd; p['nk'] += 10 * hd - 14 * K(t, (24.45, 0), (24.7, 1), (25.2, .2)); yaw = DN + .20; X = (0, .05 - .18 * d); g = N.ground(0, 0) * .9; J = lr(he.ld.f.pose(p, X, yaw, breath=0), yaw); h = V(J['hip'].tolist()); pl = V((-.34, -.52, 0)); rk = K(t, (B(17) + .3, 0), (23.2, 1)); rh = (h + V((-.30, -.05, 1.18))).lerp(V((pl.x, pl.y, 1.02)), rk); sw = V((.05, -.1, 1)).lerp(V((.02, -.02, -1)), ss(rk * 1.2))
        he.put(t, yaw, J=J, z=g, rh=rh + V((0, 0, g * .3)), lh=(h + V((.42, .0, .05))).lerp(h + V((.16, -.40, .10)), d), sword=tuple(sw), wind=(.30, .22, .06), head=0.); pin(A, he.J, t, HA, yaw)
        sf = max(0., min(1., (t - B(17) - .04) / .42)); l_ = R_(yaw)[1]; P0 = V(he.J[l_ + 'h']) + V((.10, -.06, 0)); P1 = V((.78, -.30, .13 + g * .2)); hp = .10 * math.sin(PI * max(0, min(1, (sf - .72) / .28))); nn = V((.75, -.65, .1)).lerp(V((.12, -.35, 1)), ss(sf)).normalized(); he.sh.hide_render = False      # the shield slips off his arm and stays in the mud
        he.sh.matrix_world = Matrix.Translation(V((mix(P0.x, P1.x, sf), mix(P0.y, P1.y, sf), mix(P0.z, P1.z, sf ** 2) + hp))) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for i, ((x, y), m) in enumerate(zip(((-1.05, 2.1), (1.15, 2.0), (-.62, 3.1), (.75, 3.3), (1.95, 3.0), (-1.9, 3.2)), N.men)):
            s = K(t, (B(17) + .1 + .07 * i, 0), (B(17) + .8 + .07 * i, 1)); sd = -1 if x < 0 else 1; lo = K(t, (23.4 + .1 * i, 0), (24.5 + .1 * i, 1)); m.put(P(lean=mix(22, 6, s) + 4 * lo, nk=mix(-6, 4, s) + 12 * lo, nth=mix(44, 12, s), nkn=mix(40, 10, s), fth=mix(-30, -12, s), fkn=mix(30, 10, s)), (x, y + .5 * (1 - s)), DN - sd * .12, (.25, .25, .06), t, nh=(x - .12, y - .34 + .4 * (1 - s), 1.10 - .26 * lo), fh=(x + .34, y - .18 + .4 * (1 - s), 1.08 - .08 * lo), spear=(.04 * sd + .25 * lo * sd, -.35 * (1 - s) - .05, 1), shield=(-.2, -1, .1 - .5 * lo))
        by.put(t, DN + .1, (.52, 1.55), P(lean=6, nk=-4, nth=10, nkn=10, fth=-8, fkn=8), rh=(.34, 1.24, .84), lh=(.68, 1.28, .80), spear=(.05, 0, 1))
        k = K(t, (B(17), 0), (25.3, 1)); return dict(cam=((mix(-.55, -.30, k), mix(-3.1, -2.45, k), mix(.42, .55, k)), (mix(.05, .02, k), .3, mix(1.52, 1.02, K(t, (B(17) + .4, 0), (23.6, 1)))), mix(54, 48, k)), shake=j * 1.1 + hitk(t, [(23.35, .6)]), rain=.75)
    return upd, N
SY = [26.45, 26.91, 27.20, 27.79, 28.07]      # I SAID ADVANCE GOD DAMMIT
def scream(c, cam):
    """he pulls himself up on the sword and screams"""
    N = place(False, hump=.15, n_men=6)(c, cam); he = Hero(N, False); A = stuck(N); by = Boy(N); fr = [light('SUN', (4, -8, 6), (0, 0, 1), 0, (.72, .82, 1.), .02, c)]
    def upd(t):
        r_ = K(t, (25.45, 0), (25.75, .18), (25.95, .14), (26.42, 1)); ex = K(t, (26.42, 0), (27.12, .2), (27.26, 1, 'i')); sh = sum(a * math.exp(-(t - q) * 5) * (t >= q) for q, a in zip(SY, (.4, .5, 1., .8, 1.))); tr = .010 * math.sin(t * 64) * (K(t, (25.4, 0), (25.7, 1), (26.4, .5)) + .6 * sh); ST = P(lean=12 - 20 * sh * .5, nk=-10 - 12 * sh, nth=24, nkn=16, fth=-22, fkn=10); p = mix(KN, ST, r_); p['lean'] += tr * 120; p['nk'] += 10 * (1 - r_); yaw = DN - .28; X = (0, -.13 - .05 * r_); g = N.ground(0, 0) * .9; J = lr(he.ld.f.pose(p, X, yaw, breath=0), yaw); h = V(J['hip'].tolist()); pl = V((-.34, -.52, 1.02)); rh = (pl + V((tr, 0, 0))).lerp(h + V((-.24, -.46, .84)), ex); sw = V((.02, -.02, -1)).lerp(V((-.22, -.72, .66)), ex)
        he.put(t, yaw, J=J, z=g, rh=rh + V((0, 0, g * .4)), lh=(h + V((.16, -.40, .10))).lerp(h + V((.44, .02 , .06)), r_), sword=tuple(sw), wind=(.42, .30, .10 + .1 * sh), head=0.); pin(A, he.J, t, HA, yaw)
        for i, ((x, y), m) in enumerate(zip(((-1.05, 2.1), (1.15, 2.0), (-.62, 3.1), (.75, 3.3), (1.95, 3.0), (-1.9, 3.2)), N.men)):
            sd = -1 if x < 0 else 1; u = K(t, (27.20 + .05 * i, 0), (27.5 + .05 * i, 1)); rs_ = K(t, (28.0 + .05 * i, 0), (28.3 + .05 * i, 1)); m.put(P(lean=10 + 8 * rs_, nk=16 - 26 * u, nth=12 + 18 * rs_, nkn=10 + 20 * rs_, fth=-12 - 8 * rs_, fkn=10), (x, y), DN - sd * .12, (.25, .25, .06 + .1 * rs_), t, nh=(x - .12, y - .34, .84 + .30 * u), fh=(x + .34, y - .18 - .1 * rs_, 1.0 + .55 * rs_), spear=(.29 * sd * (1 - u), -.05 - .5 * rs_, 1), shield=(-.2, -1, -.4 + .5 * u))
        by.put(t, DN + .1, (.62, 1.55), P(lean=6, nk=6 - 14 * K(t, (27.2, 0), (27.5, 1)), nth=10, nkn=10, fth=-8, fkn=8), rh=(.44, 1.24, .84 + .3 * K(t, (28, 0), (28.3, 1))), lh=(.78, 1.28, .80), spear=(.05, 0, 1))
        k = K(t, (25.3, 0), (29.05, 1, 'l')); q = K(t, (25.5, 0), (26.5, 1)); z_ = sum(.10 * i_ * ss((t - s_) / .09) for i_, s_ in zip((.5, .5, 1.6, .9, 1.3), SY)); loc = V((.62, -2.05, .42)).lerp(V((.34, -2.75, .62)), q); tg = V((-.02, 0, .95)).lerp(V((-.02, 0, 1.62)), q); return dict(cam=(tuple(loc + (tg - loc) * z_ * .22), tuple(tg), 48), fire=0, roll=-2 * q, shake=.028 * sh * math.sin(t * 75) + hitk(t, [(SY[2], .6), (SY[4], .6)], .05, 9, 15), rain=.9)
    return upd, N
def flood(c, cam):
    """the whole army breaks loose past him and over us"""
    N = place(False, hump=.0, n_men=6, host_y=40.)(c, cam); he = Hero(N, False); A = stuck(N); R = RUN(); T0 = 29.05; noarrows(N, -2, 4, -2, 9); r = random.Random(4); N.flags[0].o.hide_render = False; v = R.speed
    own = Mob(N, mesh10(N, False), [(x + r.uniform(-.2, .2), 8.0 + .8 * j + r.uniform(-.3, .3)) for j in range(20) for x in np.arange(-(1.2 + .30 * j), 1.3 + .30 * j, .66) if (abs(x) > .45 or j > 3) and (x < .4 or j > 3 + 2 * x)], DN, v * 1.07, 8); lamp = light('AREA', (0, 0, 3), (0, 0, 0), 900, (1., .84, .66), 2.6, c)
    def upd(t):
        s = t - T0; Y = 7.0; J = R.at(s, (0, Y), DN); h = V(J['hip'].tolist()); lamp.matrix_world = Matrix.Translation((1.6, h.y - 4.2, 3.0)) @ (V((0, h.y + .6, 1.2)) - V((1.6, h.y - 4.2, 3.0))).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); he.put(t, DN, J=RM.drunk(J, DN, 17, 0, -20), rh=h + V((-.36, -.30, .86)), lh=h + V((.40, .05 + .18 * math.sin(2 * PI * s / R.T), .28)), sword=(-.12, -.72, .68), wind=(.1, .85, .40), L=1.15); pin(A, he.J, t, HA, DN); own.put(t, s)
        for i, m in enumerate(N.men): x = (-.95, .55, -1.6, 1.2, -.55, .2)[i]; y = Y + (.75, 2.2, 1.3, 3.4, 1.9, 3.0)[i] - v * (1.02 + .02 * (i % 3)) * s; q = R.at(t - 29.05 + 4 * BT + (i % 2) * .5 * BT + .03 * i, (0, 0), DN); q = shift(q, (x - q['hip'][0], y - q['hip'][1], 0)); m.put(P(), None, DN, (.1, .6, .25), t, joints=RM.fig(q, DN, m.sc), spear=(.05, -.75, .6), shield=(.2, -1, .1))
        for i, F_ in enumerate(N.flags[:2]): x = (-1.35, .9)[i]; y = Y + (2.0, 4.0)[i] - v * 1.04 * s; F_.put((x, y, .7), (x - .1, y - .6, 3.5), (.3, 1, .05), t, droop=.1, amp=.16)
        u = ss(s / 1.66); return dict(cam=((mix(2.3, 1.5, u), h.y - mix(2.2, 2.9, u), mix(.40, .50, u)), (.0, h.y + .2, 1.28), mix(52, 62, u)), fire=0, roll=mix(4, -3, u), shake=hitk(t, [(T0, 1.2), (B(31), .6), (B(32), .6)], .05, 7, 13) + .020 * abs(math.sin(s * 2 * PI / BT)), rain=1.2, after=splashes(R, t, T0, (0, Y), DN))
    return upd, N
def wedge(c, cam):
    """from the sky: our army is one blue arrow with him at the point, before it the whole red army"""
    N = place(True, hump=0., n_men=0, host_y=300.)(c, cam); N.skyfrom = 38; he = Hero(N, False); A = stuck(N); R = RUN(); T0 = B(32); T1 = B(34); r = random.Random(31); v = R.speed; YS = -1.5
    L = [(sd * (.62 * i + r.uniform(-.12, .12)), YS - .55 * i - .80 * j - 1.0 + r.uniform(-.12, .12)) for i in range(17) for j in range(7) for sd in (-1, 1) if i or sd > 0]; own = Mob(N, mesh10(N, False), L, UP, v, 3); foe = Mob(N, mesh10(N, True), [(.72 * i + r.uniform(-.15, .15), 14.5 + .80 * j + r.uniform(-.15, .15)) for i in range(-17, 18) for j in range(13)], DN, 4.4, 4)
    for mb in (own, foe): mb.O = [(o, x, y, f, 1.) for o, x, y, f, k in mb.O]
    lamp = light('AREA', (0, 0, 9), (0, 0, 0), 4600, (.90, .92, 1.), 5., c); red_ = light('AREA', (0, 14, 12), (0, 14, 0), 5200, (1., .62, .45), 12., c); top = light('SUN', (2, -6, 30), (0, 4, 0), 1.5, (.74, .84, 1.), .1, c)
    def upd(t):
        s = t - T0; J = R.at(s, (0, YS), UP); h = V(J['hip'].tolist()); ph = 2 * PI * s / BT; he.put(t, UP, J=RM.drunk(J, UP, 17, 0, -18), rh=h + V((.34, .34, .86)), lh=h + V((-.34, .1 - .2 * math.sin(ph), .30)), sword=(.05, .8, .6), wind=(.1, -.95, .40), L=1.2); pin(A, he.J, t, HA, UP); own.put(t, s); foe.put(t, s); lamp.location = (0, h.y - 1, 9)
        k = K(t, (T0, 0), (T1, 1, 'o')); return dict(cam=((mix(1.6, .2, k), h.y - mix(3.6, 8.5, k), mix(3.0, 17.0, k)), (0, h.y + mix(2.5, 2.2, k), mix(1.0, 0, k)), mix(56, 52, k)), roll=mix(-9, 0, k), shake=hitk(t, [(B(33), .5)], .05, 7, 13), rain=.8)
    return upd, N
def wave(c, cam):
    """PAYOFF: from above, two whole armies run into each other on beat 33, lightning hits at that moment, he is the point of the blue wave"""
    N = place(True, hump=0., n_men=0, host_y=90.)(c, cam); N.skyfrom = 58; he = Hero(N, False); A = stuck(N); R = RUN(); r = random.Random(21); T0 = B(34); H = B(35); T1 = B(36); Y0 = 1.9
    def G(sd, n, rows): return [(sd * (i * .78 + abs(j - rows * .32) * (.34 if sd < 0 else .04) + r.uniform(-.2, .2)), Y0 - .9 + .74 * j + r.uniform(-.2, .2)) for i in range(n) for j in range(rows)]
    V1, V2 = 6.2, 4.8; D1, D2 = V1 * (H - T0) + .3, V2 * (H - T0) + .3; own = Mob(N, mesh10(N, False), [(x - D1 - .9, y) for x, y in G(-1, 15, 19) if abs(y - Y0) > .55 and y > Y0 or x < -1.6], 0., V1); foe = Mob(N, mesh10(N, True), [(x + D2, y) for x, y in G(1, 15, 19) if y > Y0 + .75 or x > 3.6], PI, V2, 2); blue = [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]; hm = [join(warrior('hit', q, 5 + i), 'wv%d%d' % (q, i), foemats(N) if q else blue) for q in (1, 0) for i in range(2)]; fy = [(obj(hm[0 if i % 5 else 2], c, idx=fid()), r.uniform(.0, .8), r.uniform(Y0 + .6, 11.), r.uniform(0, .25), r.uniform(1., 5.), r.uniform(4.2, 9.5), r.uniform(-3, 3)) for i in range(40)] + [(obj(hm[i % 2], c, idx=fid()), .5 + .42 * i, Y0 + (-.35, .35, .0)[i % 3], .13 * (.5 + .42 * i) - .05, r.uniform(1.5, 4.), r.uniform(3.6, 6.2), r.uniform(-2, 2)) for i in range(8)]; rn_ = [(obj(foe.M[0], c, idx=fid()), q[1], q[2], i * .13) for i, q in enumerate(fy[-8:])]; sky = light('SUN', (-6, -14, 26), (0, 6, 0), 0, (.76, .86, 1.), .03, c)
    fl_ = [Flag(c, N.flags[0].o.data.materials[0], N.w.woodm, 1.9, 1.3, n=20, k=12) for _ in range(0)]
    def upd(t):
        w = warpt(t, [H], .07); s = w - T0; a_, q0 = max(0, w - H), 0
        for mb, sd in ((own, -1), (foe, 1)):
            for o, x, y, f, k in mb.O: d = mb.v * k; go = d * min(s, H - T0) + (a_ * 2.6 if sd < 0 else -a_ * 1.9 * math.exp(-abs(x) * .05)); dens = .55 if a_ else 1; xx = x + go if sd < 0 else x - go; pile = ss(a_ / .5) * .30; xx = xx * (1 - pile) + sd * .2 * pile; q_ = (t - DROP) / BT + round(f) * .5 + .10 * (f - .5); o.data = mb.M[int(q_ * 10) % 10]; o.location = (xx, y, rise(y, xx) + .09 * abs(math.sin(2 * PI * q_))); o.rotation_euler = (0, .16 * (a_ <= 0), mb.yaw + .25 * math.sin(f * 30) * (a_ > 0)); o.scale = (1.03 * k,) * 3
        for o, x, y, d, vx, vz, sp in fy: q = w - H - d; z = .5 + vz * q - 4.9 * q * q; o.hide_render = q < 0 or z < -.2; o.location = (x + vx * max(0, q), y, z); o.rotation_euler = (sp * max(0, q), -3.4 * max(0, q), PI)
        for (o, x, y, f), q in zip(rn_, fy[-8:]): go = V2 * (H + q[3] - w); o.hide_render = w >= H + q[3]; o.data = foe.M[int((t * 1.9 + f) * 10) % 10]; o.location = (x + go, y, 0); o.rotation_euler = (0, 0, PI); o.scale = (1.03,) * 3
        rt_ = s - .55 * a_; J = R.at(rt_, (-R.speed * (H - T0) - .55, Y0), 0.); h = V(J['hip'].tolist()); jm = math.sin(PI * K(w, (H - .30, 0), (H + .22, 1, 'l'))); u = K(w, (H - .34, 0), (H - .10, 1), (H + .06, 2, 'i'), (H + .20, 2), (H + .36, .9), (H + .48, 2, 'i')); ang = mix(mix(.9, 2.2, min(1, u)), -.3, max(0, u - 1)); he.put(t, 0., J=RM.drunk(J, 0., 17, 0, -18), z=.55 * jm, rh=h + V((mix(.1, -.1, min(1, u)) + .6 * max(0, u - 1), -.24, mix(.75, 1.05, min(1, u)) - .5 * max(0, u - 1) + .55 * jm)), lh=h + V((.30, .30, .35 + .55 * jm)), sword=(math.cos(ang), -.08, math.sin(ang)), wind=(-.95, .05, .38), L=1.25); pin(A, he.J, t, HA, 0.)
        e = t - H; fl = sum(a * math.exp(-(e - q) * 7) * (e >= q) for q, a in ((0, 1.), (.13, .7), (.40, .5))); sky.data.energy = 9 * fl; imp = hitk(t, [(H, 2.4)], .05, 5, 12); k = K(t, (T0, 0), (H, 1)); k2 = K(t, (H, 0), (T1, 1, 'o')); loc = V((-3.0, -2.6, .75)).lerp(V((-.5, -3.3, .60)), k).lerp(V((.55, -3.8, .50)), k2); tg = V((-2.3, Y0, 1.45)).lerp(V((.15, Y0, 1.60)), k).lerp(V((.9, Y0, 2.05)), k2)
        mid = [lambda p: bolt(p, (.60, .0), (.50, .46), 9, (225, 235, 255), 1.2)] if 0 <= e < .30 and int(e * 30 + .5) % 4 != 3 else []; aft = [flashp(.75 * (1 - e / .09))] if 0 <= e < .09 else []; aft += [lambda p: sparks(p, (.35, Y0 - .1, 1.3), e, 110, 3, .5, (.3, .9))] if 0 <= e < .5 else []
        return dict(cam=(tuple(loc), tuple(tg), 54 - 7 * math.exp(-max(0, e) * 7) * (e >= 0)), roll=mix(-4, 3, k2), shake=imp, skyflash=min(1., fl), rain=1.3, mid=mid, after=aft)
    return upd, N
def crash(c, cam):
    """in the middle of it: three blows on beats 35, 36, 37"""
    N = place(True, hump=0., n_men=0, host_y=36.)(c, cam); he = Hero(N, False); A = stuck(N); F = Foes(N, 6, 2); R = RUN(); r = random.Random(8); T0 = B(36); H = B(37); H2 = B(38); H3 = B(39); G = lambda sd: [(sd * (1.5 + .62 * i + r.uniform(0, .4)), 2.9 + .66 * j + r.uniform(-.2, .2)) for i in range(11) for j in range(9)]; own = Mob(N, mesh10(N, False), G(-1), 0., 5.); foe = Mob(N, mesh10(N, True), G(1), PI, 4.4, 2); fm = [join(warrior('hit', q, 5 + i), 'hm%d%d' % (q, i), foemats(N) if q else [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]) for q in (True, False) for i in range(2)]; fy = [(obj(fm[i % 3 == 2 and 2 or i % 2], c, idx=fid()), r.uniform(-.3, 1.2), r.uniform(2.2, 5.), r.uniform(0, 1.2), r.uniform(1.5, 4), r.uniform(2.8, 5), r.uniform(-7, 7)) for i in range(26)]
    own.O, foe.O = [q for q in own.O], [q for q in foe.O]
    def upd(t):
        w = warpt(t, [H, H2, H3]); s = w - T0; xs = lambda x0, v, sd: sd * max(.28 + .18 * abs(x0) * 0, abs(x0) - v * s); 
        for mb, sd in ((own, -1), (foe, 1)):
            for o, x, y, f, k in mb.O: lim = .25 + (abs(x) - 1.5) * .52 - .5 * max(0, w - H) * (sd == 1) * -1 - .9 * max(0, w - H) * (sd == -1); q = max(lim, abs(x) - mb.v * k * s); o.data = mb.M[int((t * (1.9 if q > lim else 1.1) * k + f) * 10) % 10]; o.location = (sd * q, y, .03 * math.sin(t * 20 + f * 9) * (q <= lim)); o.rotation_euler = (0, 0, mb.yaw + .2 * math.sin(f * 30)); o.scale = (1.03 * k,) * 3
        for o, x, y, d, vx, vz, sp in fy: q = w - H - d; o.hide_render = q < 0 or q > 1.1; z = max(.1, .5 + vz * q - 4.9 * q * q); o.location = (x + vx * .6 * q, y, z); o.rotation_euler = (0, -2.2 * min(1, max(0, q) * 1.4), PI + sp * .1)
        keys = [(T0, 's', -1.9, PG, (-.1, .30, .80), (.2, -.3, .3), (-.3, 0, .95), (1, 0, 0)), (H - .10, 'l', -.55, PW, (-.20, .26, .98), (.2, -.3, .4), (-.75, 0, .7), (1, 0, 0)), (H, 'i', 0., PS, (.54, .10, .40), (-.1, -.34, .3), (.95, 0, .15), (1, 0, 0)), (H + .14, 'o', .06, PF, (.36, .0, -.05), (-.2, -.34, .3), (.6, 0, -.75), (1, 0, 0)), (H2 - .12, 's', .45, PW, (-.34, .24, .10), (.3, -.3, .4), (-.7, .1, -.6), (1, 0, 0)), (H2, 'i', .75, PS, (.48, .10, .70), (-.1, -.34, .3), (.75, 0, .7), (1, 0, 0)), (H2 + .15, 'o', .80, PB, (.14, .05, 1.05), (-.1, -.34, .3), (.0, 0, 1), (1, 0, 0)), (H3 - .12, 's', 1.15, PW, (-.20, .26, 1.0), (.2, -.3, .4), (-.75, 0, .7), (1, 0, 0)), (H3, 'i', 1.5, PS, (.54, .10, .40), (-.1, -.34, .3), (.95, 0, .15), (1, 0, 0)), (H3 + .15, 'o', 1.6, PF, (.36, .0, -.05), (-.2, -.34, .3), (.6, 0, -.75), (1, 0, 0)), (B(40.1), 's', 1.72, PB, (.16, .10, 1.10), (-.1, -.34, .3), (.05, 0, 1), (1, 0, 0))]
        if w < H - .10: pass
        act(he, w, 0., (-.55, 0), keys); pin(A, he.J, t, HA, 0.)
        for i, (h, x) in enumerate(((H, .42), (H2, 1.15), (H3, 1.9))): F.run(i, w, (x + 3.6 * (h - w), .05), PI) if w < h else F.fly(i, w, h, (x, .05), PI, (3., 1.8, 3.4)[i], (2.4, 4.2, 3.)[i])
        for i, (h, x, y) in enumerate(((H + .04, .7, -.7), (H2 + .03, 1.5, .8), (H3 + .02, 2.3, -.6))): F.run(i + 3, w, (x + 3.6 * (h - w), y), PI) if w < h else F.fly(i + 3, w, h, (x, y), PI, 3.6, 3.2)
        imp = hitk(t, [(H, 2.), (H2, 1.2), (H3, 1.4)], .05, 7, 13); a_ = []
        for h, P_ in ((H, (.3, -.1, 1.3)), (H2, (1.0, -.1, 1.4)), (H3, (1.75, -.1, 1.3))): a_ += [lambda p, h=h, P_=P_: sparks(p, P_, t - h, 80, 3, .42, (.6, .6))] if 0 <= t - h < .42 else []
        if 0 <= t - H < .07: a_.append(flashp(.25 * (1 - (t - H) / .07)))
        cx = K(t, (T0, -1.9), (H, .0), (B(40), 1.75)); return dict(cam=((cx - .9, mix(-3.5, -3.1, K(t, (H, 0), (B(40), 1))), .42), (cx, .3, 1.30), 54 - 6 * sum(math.exp(-(t - h) * 8) * (t >= h) for h in (H, H2, H3))), roll=-2, shake=imp, rain=1.2, after=a_)
    return upd, N
# ------------------------------------------------------------------ the silence
DEAD = [(-1.5, 1.7, .6, 0), (1.35, 1.1, 2.2, 1), (-.75, 3.0, -1.2, 1), (1.9, 2.9, .2, 0), (.5, 4.2, 2.8, 1), (-2.3, 3.9, 1.6, 0), (2.7, 4.8, -.6, 1), (-1.2, 5.4, .1, 1), (1.3, 6.1, 1.1, 0), (-3.0, 6.0, 2., 1), (3.3, 6.6, .4, 0), (.1, 7.2, -.9, 1), (-2., 8., .7, 0), (2.2, 8.6, 2.5, 1)]
def graves(N, skip=()):
    """the dead, whole figures lying on their backs, shields and spears beside them"""
    M = {0: [mobskin(N), mobblue(N), N.w.helm, N.w.woodm], 1: foecrowd(N)}; T = [join(warrior('dead', k == 1, 3 + i), 'dd%d%d' % (k, i), M[k]) for k in (0, 1) for i in range(3)]; sh = [shieldmesh(m, N.w.trim, N.w.helm, .36) for m in (N.w.shcl, foecrowd(N)[4])]
    for i, (x, y, a, k) in enumerate(DEAD):
        if i in skip: continue
        o = obj(T[3 * k + i % 3], N.c, idx=nid()); o.matrix_world = Matrix.Translation((x, y, .17)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-PI / 2 + .12, 4, 'Y') @ Matrix.Translation((.05, 0, -.85)); q = obj(sh[k], N.c, (x + .55, y - .30, .10), 0, 1, nid()); q.rotation_euler = (.35, .2, a)
        for j in range(2): aim(obj(N.am, N.c, idx=999), (x + .12 * j - .05, y + .1 * j, .22), (.35 - .2 * j, -.55, .8), 1.05)
def banner(c, cam):
    """we won: the red army lies in the mud, he rams our flag into the ground on beat 42, and the song dies with it"""
    N = place(False, hump=.12, n_men=6)(c, cam); he = Hero(N, False); A = stuck(N); T0 = B(40); H42 = B(42); F_ = N.flags[0]; r = random.Random(17); red = [join(warrior('dead', True, 3 + i), 'rd%d' % i, foemats(N)) for i in range(3)]; sh = shieldmesh(foemats(N)[4], N.w.trim, N.w.helm, .36)
    for i, (x, y, a) in enumerate(((-.95, -.55, .5), (1.0, -.25, 2.5), (-1.55, .9, -.8), (1.6, .9, .9), (-.5, 1.5, 2.1), (.75, 1.35, -.4), (2.2, 1.9, 1.), (-2.3, 1.9, .2))): o = obj(red[i % 3], c, idx=nid()); o.matrix_world = Matrix.Translation((x, y, .17)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-PI / 2 + .12, 4, 'Y') @ Matrix.Translation((.05, 0, -.85)); q = obj(sh, c, (x + .4, y - .35, .10), 0, 1, nid()); q.rotation_euler = (.35, .2, a)
    own = Mob(N, mesh10(N, False), [], DN, 0.); st = join(warrior('stand', False, 2), 'stb', [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]); [obj(st, c, (x + r.uniform(-.2, .2), 4.0 + .9 * j + r.uniform(-.2, .2), 0), DN + r.uniform(-.1, .1), 1.03, fid()) for j in range(8) for x in np.arange(-(1.6 + .5 * j), 1.7 + .5 * j, .85)]
    def upd(t):
        up = K(t, (T0, .35), (H42 - .22, 1)); dn = K(t, (H42 - .22, 0), (H42, 1, 'i')); g = N.ground(0, 0) * .9; im = hitk(t, [(H42, 1.)], .05, 9, 4); p = mix(mix(P(lean=10, nk=2, nth=20, nkn=16, fth=-16, fkn=12), P(lean=-7, nk=-8, nth=22, nkn=14, fth=-20, fkn=10), up), P(lean=20, nk=6, nth=46, nkn=52, fth=-26, fkn=26), dn); ri = K(t, (H42 + .25, 0), (H42 + .85, 1)); p = mix(p, P(lean=2, nk=-7, nth=14, nkn=8, fth=-12, fkn=8), ri); yaw = DN + .15; J = lr(he.ld.f.pose(p, (.10, .15), yaw, breath=.9), yaw); h = V(J['hip'].tolist()); z = mix(mix(.25, .95, up), -.25, dn) + g; foot = V((-.34, -.42, z)); tp = V((-.34 + .18 * (1 - dn), -.42 + .15 * (1 - dn), z + 3.35)); ax = (tp - foot).normalized(); a_ = foot + ax * (mix(.62, .98, dn) + (.0 if dn < 1 else 0)); b_ = foot + ax * (mix(1.12, 1.52, dn)); 
        he.put(t, yaw, J=J, z=g, rh=b_, lh=a_.lerp(h + V((.42, .02, .08)), ri), wind=(.30, .22, .08), head=0.); pin(A, he.J, t, HA, yaw); F_.put(foot, tp, (1, .25, .05), t, droop=.12, amp=.15)
        for i, ((x, y), m) in enumerate(zip(((-1.25, 2.5), (1.35, 2.4), (-.72, 3.2), (.85, 3.3), (2.15, 3.1), (-2.1, 3.2)), N.men)): q = K(t, (H42 + .03 * i, 0), (H42 + .25 + .03 * i, 1, 'o')); m.put(P(lean=6 - 8 * q, nk=6 - 14 * q, nth=10, nkn=8, fth=-10, fkn=8), (x, y), DN, (.25, .2, .06), t, nh=(x - .12, y - .34, .95), fh=(x + .34, y - .16, 1.02 + .55 * q), spear=(.04, -.05, 1), shield=(-.2, -1, .1))
        e = t - H42; k = K(t, (T0, 0), (H42, 1)); k2 = K(t, (H42, 0), (36.75, 1, 'o')); aft = [lambda p: H.drops(p, V((-.34, -.42, .08)), e, 1.6, (0, -.3, 1.3), (46, 38, 32), .5, 7)] if 0 <= e < .5 else []; return dict(cam=((mix(.95, .35, k) - .1 * k2, mix(-2.9, -3.3, k) - .5 * k2, mix(.45, .40, k) + .1 * k2), (-.05, .2, mix(1.45, 1.60, k) + .15 * k2), mix(56, 58, k2)), roll=mix(4, 0, k), shake=hitk(t, [(H42, 2.)], .05, 7, 13), rain=mix(1.1, .7, k2), after=aft)
    return upd, N
class Boss:
    """the boss on his feet: spotless, red, gold"""
    def __init__(s, N):
        from hallkit import gloss
        s.N = N; c = N.c; red = gloss('bred', (.50, .012, .016), .40, var=.12, coat=.2); wht = mat('bwht', (.86, .84, .80), .03); gold = mat('bgold', (1., .66, .18), .10, .22); gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; erm = battered('berm', (.86, .83, .76), 'fur', dirt=0., blood=0.); s.f = f = Actor('boss2', c, sc=1.18, tee=(.5, .02, .02), skirt=(.5, .02, .02), shoes=(.35, .02, .03)); f.tee.data.materials[0] = f.skirt.data.materials[0] = red; f.head.data.materials[0] = wht; [q.data.materials.__setitem__(0, wht) for q in f.hand.values()]
        for L in (f.neck,): L.o.data.materials[0] = wht
        for L in f.slv.values(): L.o.data.materials[0] = red
        for L in f.arm.values(): L.o.data.materials[0] = red
        s.robe = obj(join([(*sweep([(0, 0, .02, .37), (0, 0, .09, .36), (0, 0, .50, .27), (0, 0, .92, .19), (0, 0, 1.15, .17)], n=4, seg=40), 0), (*sweep([(.37 * math.cos(a), .37 * math.sin(a), .06, .045) for a in np.linspace(0, 2 * PI, 33)], side=(0, 0, 1), n=1, seg=8), 1), (*sweep([(.375, 0, .08, .030), (.285, 0, .50, .028), (.205, 0, .92, .026), (.190, 0, 1.15, .024)], side=(0, 1, 0), n=4, seg=8), 2), (*sweep([(.20 * math.cos(a), .20 * math.sin(a), .98, .032) for a in np.linspace(0, 2 * PI, 33)], side=(0, 0, 1), n=1, seg=8), 2)], 'robe', [red, erm, gold]), c, idx=fid()); me = s.robe.data; cz = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', cz); cz = cz.reshape(-1, 3); an = np.arctan2(cz[:, 1], cz[:, 0]); k_ = 1 + (.085 * np.cos(an * 11) + .03 * np.sin(an * 23 + 1)) * np.clip(1 - cz[:, 2] / 1.0, 0, 1) ** .7; cz[:, 0] *= k_; cz[:, 1] *= k_; me.vertices.foreach_set('co', cz.ravel()); me.update(); s.done = False; s.gold = gold
        s.cl = Cloak(c, red, n=48, m_=30); s.fur = Limb(9, erm, c, fid()); s.cr = obj(crownmesh(gold, 8, .158, .115, .125, name='bcr2'), c, idx=nid()); s.ch = Limb(9, gold, c, fid())
    def put(s, t, xy, yaw, p, rh, lh, head=0.):
        r, l = R_(yaw); q = {r + 'h': rh, l + 'h': lh}; J = s.f.pose(p, xy, yaw, nh=q['nh'], fh=q['fh'], breath=0); s.cl.put(J, yaw, (.10, .08, .0), t, L=1.42, sc=1.18, open_=112, wide=.30); nk = J['neck']; f = V((math.cos(yaw), math.sin(yaw), 0)); rt = V((f.y, -f.x, 0)); ring = lambda R, z: [nk + (f * math.cos(a) + rt * math.sin(a)) * R + V((0, 0, z - .05 * math.cos(a))) for a in np.linspace(-PI, PI, 9)]; s.fur.put(ring(.17, -.07), .115); s.ch.put(ring(.20, -.23), .026); s.robe.location = (J['hip'].x, J['hip'].y, 0); s.robe.rotation_euler = (0, 0, yaw); head_turn(s.f, yaw + head); on_head(s.cr, J, 1.18, up=.10)
        if not s.done:      # the same ermine and gold he wears on his throne; he stands, so it is laid on once
            from hall import ermine; s.done = True; c = s.N.c; w_, k_ = mat('erm', (.90, .87, .80), .06), mat('ermb', (.02, .015, .015)); hp = J['hip']; RG = lambda R, z, n=25: [(hp.x + R * math.cos(a), hp.y + R * math.sin(a), z) for a in np.linspace(0, 2 * PI, n)]; ermine(c, w_, k_, RG(.405, .07), .060, 7, 2200, 22); ermine(c, w_, k_, [nk + (f * math.cos(a) * .165 + rt * math.sin(a) * .205) + V((0, 0, -.075 - .05 * math.cos(a))) for a in np.linspace(-PI, PI, 21)], .088, 3, 2600, 16); ermine(c, w_, k_, [nk + f * (.20 + .012 * i) + V((0, 0, -.18 - .036 * i)) for i in range(10)], .050, 5, 900, 8); s.fur.o.hide_render = True
            q_ = RG(.345, .20, 45); obj(join([(*sweep([(*q, .016) for q in RG(r_, z_, 45)], side=(0, 0, 1), n=1, seg=8), 0) for r_, z_ in ((.352, .19), (.338, .25))], 'hemg', [s.gold]), c, idx=nid())
        return J
def ending1(c, cam):
    """the boss among the dead, spotless. The leader walks past him and does not even look"""
    N = place(False, hump=0., n_men=4, host_y=16.)(c, cam); he = Hero(N, False); A = stuck(N); graves(N, (1, 0)); bo = Boss(N); W_ = WALK(); T0 = 36.75; ex = light('AREA', (1.9, -2.6, 2.8), (.7, 0, 1.3), 60, (1., .86, .70), 1., c)
    def upd(t):
        s = t - T0; op = K(t, (T0 + .55, 0), (T0 + 1.05, 1), (T0 + 2.1, 1), (T0 + 2.7, .55)); bx = (.60, .55); bo.put(t, bx, DN - .30, P(lean=-3, nk=-6 * op, nth=7, nkn=3, fth=-7, fkn=3), (bx[0] - mix(.22, .56, op), bx[1] - mix(.34, .36, op), 1.12 + .22 * op), (bx[0] + mix(.22, .50, op), bx[1] - mix(.34, .36, op), 1.12 + .22 * op), head=-.55 * K(t, (T0 + 1.6, 0), (T0 + 2.3, 1)))
        J, _ = heavy(W_.at(s * .80 + .3, (-.42, 2.55), DN), DN, (-.42, 0), wide=.085, lean=9., roll=1.4, head=14.); h = V(J['hip'].tolist()); he.put(t, DN, J=J, rh=h + V((-.33, .06, -.03)), lh=h + V((.27, -.20, .26)), sword=(-.10, .50, -.85), wind=(.14, .30, .03), head=0.); pin(A, he.J, t, HA, DN)
        for i, m in enumerate(N.men): x, y = ((-1.5, 5.), (1.6, 5.2), (-.5, 6.), (2.6, 6.4))[i]; m.put(P(lean=10, nk=18, nth=8, nkn=6, fth=-8, fkn=6), (x, y), DN, (.2, .2, .03), t, nh=(x - .12, y - .3, .9), fh=(x + .34, y - .15, 1.), spear=(.05, 0, 1), shield=(-.2, -1, -.3))
        k = s / 2.75; return dict(cam=((mix(.05, -.08, k), mix(-2.95, -2.7, k), .98), (mix(.20, .15, k), .6, .98 + 3.4 * math.tan(math.radians(15.5))), 42), rain=1.7)
    return upd, N
def clothover(N, m, n=64, k=40):
    """his cape as a sheet: put(z0, u) lays it over the boy, u = 0 in his hands, 1 = down"""
    me = bpy.data.meshes.new('sheet'); me.from_pydata([(0, 0, 0)] * ((n + 1) * (k + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); me.materials.append(m); me.shade_smooth(); o = obj(me, N.c, idx=fid()); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .012; gu, gk = gridrest(o, 1.9, 1.3, n, k); I_ = np.arange((n + 1) * (k + 1)); u_, v_ = I_ % (n + 1) / n, I_ // (n + 1) / k; edgeattr(o, np.clip(np.minimum(np.minimum(u_, 1 - u_), np.minimum(v_, 1 - v_)) * 9, 0, 1)); return o, n, k
def ending2(c, cam):
    """he kneels by the youngest, the same one, and lays his own cape over him. Behind them the army goes down on its knees"""
    N = place(False, hump=0., n_men=6, host_y=200.)(c, cam); N.skyfrom = 48; he = Hero(N, False); A = stuck(N); graves(N, (0, 1, 2)); by = Boy(N); T0 = 39.3; [setattr(o, 'hide_render', True) for o in N.host.objects if (o.matrix_basis @ V(o.bound_box[0])).y > 80 and len(o.data.vertices) <= 110]; [setattr(o, 'hide_render', True) for F_ in N.flags[2:] for o in (F_.o, F_.p.o, F_.tip)]; sh, n, kk = clothover(N, battered('sheetb', (.020, .050, .25), 'cloth', False, mudc=(.016, .026, .085), rag=.45, dirt=.30, blood=.45)); vow, sta = [join(warrior(q, False, 2), q + 'm', [mobskin(N), mobblue(N), N.w.helm, N.w.woodm]) for q in ('vow', 'stand')]; va, vb = [np.array([v.co[:] for v in q.vertices], np.float32) for q in (sta, vow)]; r = random.Random(3); G = []
    for j in range(16):
        me = sta.copy(); G.append((me, j))
    men = []
    for j in range(13):
        for x in np.arange(-(1.3 + .55 * j), 1.4 + .55 * j, .95 + .02 * j):
            y = 3.3 + 1.05 * j + r.uniform(-.2, .2); x += r.uniform(-.2, .2); g = min(15, max(0, int(j * 1.05 + r.uniform(0, 2)))); men.append(obj(G[g][0], c, (x, y, rise(y, x)), DN + r.uniform(-.1, .1), 1.03, fid() if j < 6 else 999))
    light('AREA', (-.3, -2.2, 3.0), (.1, -.3, .2), 110, (.70, .82, 1.), 1.3, c); BX = V((.10, -.35, 0)); cape0 = he.ld.cl.o; X, Y = np.meshgrid(np.linspace(-.5, .5, n + 1), np.linspace(-.5, .5, kk + 1)); wr = .018 * np.sin(X * 31 + 3 * np.sin(Y * 9)) + .014 * np.sin(Y * 27 + X * 11)
    def lie(t):      # he lies along x, his head to the left, a bit turned to us
        m = by.s; J = m.put(P(lean=-87, nk=-2, nth=89, nkn=3, fth=86, fkn=6, nsh=78, nel=6, fsh=74, fel=10), (BX.x + .10, BX.y), 0., (0, 0, 0), t, rz=.20); M = m.h.matrix_world; m.h.matrix_world = Matrix.Translation((BX.x - .86, BX.y - .34, .17)) @ Matrix.Rotation(1.9, 4, 'Y') @ Matrix.Scale(1.15, 4); m.cl.o.hide_render = m.f.skirt.hide_render = True; by.sh.hide_render = False; by.sh.matrix_world = Matrix.Translation((BX.x + .95, BX.y - .30, .12)) @ Matrix.Rotation(.3, 4, 'X'); by.sp.matrix_world = Matrix.Translation((BX.x + .2, BX.y - .66, .14)) @ Matrix.Rotation(PI / 2 + .02, 4, 'Y'); return J
    def upd(t):
        J_ = lie(t); dn = K(t, (T0, .0), (T0 + .85, 1)); la = K(t, (T0 + 1.0, 0), (T0 + 1.95, 1)); rl = K(t, (T0 + 2.1, 0), (T0 + 2.7, 1)); yaw = DN; X0 = (.02, .32); p = mix(P(lean=14, nk=22, nth=14, nkn=12, fth=-10, fkn=10), P(lean=34 - 6 * rl, nk=26 + 10 * rl, nth=84, nkn=96, fth=-4, fkn=98), dn); J = lr(he.ld.f.pose(p, X0, yaw, breath=.9), yaw); h = V(J['hip'].tolist()); hz = mix(.95, .42, la); hy = mix(-.02, -.30, la); ha = V((-.42, hy, hz)); hb = V((.50, hy, hz)); he.put(t, yaw, J=J, rh=ha.lerp(V((-.28, -.14, .40)), rl), lh=hb.lerp(V((.20, -.18, .46)), rl), sword=None, wind=(0, 0, 0), head=0.); pin(A, he.J, t, HA, yaw); cape0.hide_render = True
        nx = J_['neck'].x; gx = nx + .03 + (X + .5) * 1.45; gy = BX.y + Y * 1.05; body = lambda ax, ay, bx, by_, rad: (lambda s_: rad * np.sqrt(np.clip(1 - (np.hypot(gx - (ax + (bx - ax) * s_), gy - (ay + (by_ - ay) * s_)) / (rad * 1.45)) ** 2, 0, 1)))(np.clip(((gx - ax) * (bx - ax) + (gy - ay) * (by_ - ay)) / ((bx - ax) ** 2 + (by_ - ay) ** 2), 0, 1)); Q = [(V(J_['neck']), V(J_['hip']), .17), (V(J_['hip']), V(J_['nf']), .125), (V(J_['hip']), V(J_['ff']), .125)]; z = np.zeros_like(gx)
        for a, b, rad in Q: z = np.maximum(z, body(a.x, a.y, b.x, b.y, rad) * 1.55)
        for _ in range(3): z = np.maximum(z, (np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 4 - .004)
        flat = z + .045 + wr * (1 - .4 * (z > .05)); fr = np.clip((Y + .5), 0, 1); hang = hz + .02 - (1 - fr) * (.55 * (1 - la)) + wr * 2; u = ss(la); lag = np.clip(u * 1.9 - fr * .9, 0, 1); lag = lag * lag * (3 - 2 * lag); zz = np.maximum(flat, hang * (1 - lag) + flat * lag); yy = gy * lag + (hy - .02 - (1 - fr) * .5 + .0) * (1 - lag); xx = .04 + (gx - .04) * lag + (X * 1.30) * (1 - lag); sh.data.vertices.foreach_set('co', np.stack([xx, yy, zz], -1).astype(np.float32).ravel()); sh.data.update(); sh.hide_render = t < T0 - .5
        for me, j in G: q = ss((t - (T0 + 1.75) - .07 * j) / .55); me.vertices.foreach_set('co', (va + (vb - va) * q).ravel()); me.update()
        for i, m in enumerate(N.men): x, y = ((-1.25, 1.7), (1.3, 1.6), (-.7, 2.5), (.8, 2.6), (2.1, 2.4), (-2.1, 2.5))[i]; q = ss((t - (T0 + 1.6) - .08 * i) / .6); m.put(P(lean=8 + 12 * q, nk=16 + 14 * q, nth=8 + 76 * q, nkn=6 + 86 * q, fth=-8 + 4 * q, fkn=6 + 90 * q), (x, y), DN, (.1, .1, .0), t, nh=(x - .16, y - .34, .92 - .26 * q), fh=(x + .30, y - .18, 1. - .14 * q), spear=(.04, 0, 1), shield=(-.2, -1, -.2))
        fg = N.flags[1]; fg.put((.98, .55, -.2), (1.0, .60, 2.75), (1, .2, .05), t, droop=.20, amp=.08)
        k = ss((t - T0) / 3.6); return dict(cam=((mix(-.55, .05, k), mix(-2.55, -4.3, k), mix(.95, 2.1, k)), (.05, mix(.1, 1.6, k), mix(.62, .62, k)), 50), rain=2.3)
    return upd, N
END = 43.9
SHOTS2 = [(B(6), B(10), fight1), (B(10), B(13.6), fight2), (B(13.6), B(17) - .034, fight3), (B(17) - .034, 25.3, fall), (25.3, 29.05, scream), (29.05, B(32), flood), (B(32), B(34), wedge), (B(34), B(36), wave), (B(36), B(40), crash), (B(40), 36.75, banner), (36.75, 39.3, ending1), (39.3, END, ending2)]
