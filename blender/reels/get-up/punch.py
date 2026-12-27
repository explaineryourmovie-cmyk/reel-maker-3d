"""GET UP! ONE punch until it hits (28 Dec). 50 frames, contact on frame 19. Hall, light, cloth and grit of killshot.py.
python punch.py OUT mode i/n [frames]   mode draft = small, no finish; full = 540x960 with the whole finish
He ducks under the long arm, coils, and goes through the jaw. Order of a hit: hips, shoulders, arm, CONTACT (3 frames held), head, shoulders, hips, feet. Every part starts later than the one before."""
import look, stickfig, garb
REC = []; _G = garb.Garb
class GarbR(_G):
    def __init__(s, *a, **k): super().__init__(*a, **k); REC.append(s)
garb.Garb = GarbR
from killshot import *
from garb import vest, shortleg, pelvis, sleeve
import animefx as ax, hitfx as hf, shutil
def arm_ik(a, tgt, l1, l2, f, sd, bend, out=None):
    d = V(tgt) - a; L = max(1e-4, min(d.length, (l1 + l2) * .995)); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); q = math.sqrt(max(0, l1 * l1 - x * x)); po = V((0, 0, -1)) + (out if out is not None else sd * 0) * .8 - f * .25; n = po - u * po.dot(u); n = n.normalized() if n.length > 1e-3 else -f
    return a + u * x + n * q, a + u * L
stickfig.ik = arm_ik
N, FC = 50, 19
WA = [(0, -1.), (14, -.167), (19, 0.), (22, .012), (24, .080), (29, .150), (40, .310), (50, .470)]      # film frame -> acting seconds: creep, strike, held contact, snap, slow motion
def act(f):
    for (a, u), (b, v) in zip(WA, WA[1:]):
        if f <= b: return u + (v - u) * (f - a) / (b - a)
    return WA[-1][1]
R3 = lambda x, y, z: (x, y, RH + z)
def damp(a, f, d): return math.exp(-a * d) * math.cos(a * f * 2 * PI)
def son(a):
    b = dict(x=K(a, (-1., -1.12), (-.167, -1.20, 'o'), (-.10, -1.10, 'i'), (0., -.72, 'l'), (.08, -.56, 'o'), (.43, -.36)), z=K(a, (-1., .68), (-.167, .57, 'o'), (-.10, .60), (0., .86, 'l'), (.08, .90, 'o'), (.43, .82)), lean=K(a, (-1., 20.), (-.167, 30., 'o'), (-.08, 26.), (0., 24., 'l'), (.10, 22., 'o'), (.43, 13.)), nk=K(a, (-1., -8.), (-.167, -14.), (0., -20.), (.43, -8.)),
             tw=K(a, (-1., -48.), (-.167, -74., 'o'), (-.10, -60., 'i'), (-.045, 0., 'l'), (0., 58., 'l'), (.10, 76., 'o'), (.43, 60.)))
    st = K(a, (-.13, 0.), (0., 1.)); st2 = K(a, (.12, 0.), (.40, 1.)); b['nf'] = (-1.60 + .20 * st + .62 * st2, .03 * st * (1 - st2) + .10 * math.sin(PI * st2)); b['ntoe'] = -34 * st * (1 - st2); lf = K(a, (-.16, 0.), (-.03, 1.)); b['ff'] = (-.88 + .24 * lf, .07 * math.sin(PI * lf)); return b
def big(a):
    b = dict(x=K(a, (-1., .92), (-.167, .81), (.03, .80), (.12, .88, 'o'), (.25, 1.00), (.36, 1.06), (.47, 1.06)), z=K(a, (-1., 1.08), (0., .98), (.03, .98), (.07, 1.05, 'o'), (.18, 1.00), (.34, .78), (.47, .56, 'i')), lean=K(a, (-1., 24.), (-.167, 38.), (0., 38.), (.03, 35.), (.13, 0., 'o'), (.25, -24.), (.47, -44.)), nk=K(a, (-1., -2.), (0., -4.), (.012, -16., 'l'), (.045, -64., 'o'), (.085, -78., 'o'), (.20, -62.), (.34, -22.), (.47, -6.)),
             tw=K(a, (-1., -10.), (-.167, -34.), (.02, -34.), (.14, 26., 'o'), (.43, 44.)), hy=K(a, (0., 0.), (.012, 10., 'l'), (.06, 62., 'o'), (.25, 74.), (.43, 48.)))
    l1 = K(a, (.13, 0.), (.31, 1.)); sk = K(a, (.05, 0.), (.22, 1.), ); l2 = K(a, (.28, 0.), (.43, 1.)); b['nf'] = (.36 + .62 * l1, .09 * math.sin(PI * l1)); b['ff'] = (1.20 + .10 * sk + .36 * l2, .07 * math.sin(PI * l2)); return b
def tor(b, s, sc):
    f = V((s, 0, 0)); u = V((0, 0, 1)); L = b['lean'] * D; hip = V((b['x'], b['y'], RH + b['z'])); n = hip + (f * math.sin(L) + u * math.cos(L)) * .52 * sc; q = L + b['nk'] * D; return hip, n, n + (f * math.sin(q) + u * math.cos(q)) * .2 * sc
def state(a):
    h, g = son(a), big(a); h['y'], g['y'] = -.10, .15; T = tor(g, -1, GSC)[2]; T0 = {**big(0.), 'y': .15}; C0 = tor(T0, -1, GSC)[2] + V((-.225, -.12, -.115)); hip, n, hd = tor(h, 1, 1.)
    sh = n + V((0, -.09, -.06)); back = sh + V((K(a, (-1., -.26), (-.167, -.44, 'o')), -.17, K(a, (-1., -.20), (-.167, -.27, 'o')))); u = K(a, (-.10, 0.), (0., 1., 'i')); w = 4 * u * (1 - u)
    p = back.lerp(C0, u) + V((0, -.16 * w, -.10 * w)); aft = C0 + V((K(a, (0., 0.), (.012, .035, 'l'), (.07, .22, 'o'), (.43, .10)), K(a, (.012, 0.), (.10, .10), (.43, .34)), K(a, (.012, 0.), (.08, .05), (.43, -.42)))); h['nh'] = p if a <= 0 else aft; h['C'] = C0
    h['fh'] = hd + V((.26, .10, K(a, (-1., -.02), (0., -.16), (.43, -.12)))) if a < 0 else hd + V((K(a, (0., .26), (.12, .10), (.43, .24)), .14, K(a, (0., -.16), (.12, -.26), (.43, -.14))))
    gh, gn, gd = tor(g, -1, GSC); gh0, gn0, gd0 = tor(T0, -1, GSC); j = K(a, (-1., .2), (-.5, 1.)); jab = V((-.46, .22, RH + 1.56)); r1 = K(a, (.04, 0.), (.22, 1.)); r2 = K(a, (.02, 0.), (.17, 1.), ); g['fh'] = (gd + V((-.36, .16, -.02))).lerp(jab, j).lerp(gn + V((-.72 + .30 * K(a, (.20, 0.), (.45, 1.)), .36, .10 - .62 * K(a, (.20, 0.), (.45, 1., 'i')))), r1)
    lo = gn0 + V((.02, -.36, -.72)); g['nh'] = (gn + V((-.02 - .04 * math.sin(a * 6), -.36, -.72)) if a < 0 else lo.lerp(gn + V((-.66 + .34 * K(a, (.24, 0.), (.47, 1.)), -.36, -.30 + .22 * K(a, (.10, 0.), (.24, 1.)) - .56 * K(a, (.24, 0.), (.47, 1., 'i')))), r2)); return h, g
def camera(f, a):
    u = K(f, (0, 0.), (14, 1., 'l')); s = K(f, (14, 0.), (19, 1.)); r = K(f, (22, 0.), (27, 1., 'o')); e = K(f, (27, 0.), (50, 1.)); hit = math.exp(-max(0, f - 19) * .16) if f >= 19 else 0.
    lo = V((-1.66 + .08 * u + .38 * s + .74 * r + .48 * e, -3.20 + .22 * u + .10 * s - .30 * r - .15 * e, RH + .30 - .04 * u - .10 * s)); tg = V((-.62 - .02 * u + .44 * s + .74 * r + .50 * e, 0, RH + 1.05 + .10 * s + .06 * r - .28 * e)); fv = 57 - 4 * u - 2 * s - 11 * hit + 3 * r - 2 * e; ro = -5 - 1.5 * u + 9 * s + 4.5 * r - 3 * e
    tg = tg.lerp(V((-.16, 0, RH + 1.52)), .42 * hit)
    am = .050 * math.exp(-(f - 19) * .30) if f >= 19 else 0.; tg = tg + V((am * math.sin(f * 2.4), 0, am * math.cos(f * 2.9))); return tuple(lo), tuple(tg), fv, ro
class One:
    def __init__(s, c, full=True):
        me = dc_hall(c); canvas_(dict(canvas=me)); s.h, s.g = Man(c, 'son', SON), giant(c); s.full = full; h, g, *_ = s.pose(-1.)
        dirty(c, 'son', SON, 1.2, .35); dirty(c, 'giant', GIANT, 1.2, .40); leather(c, 'glson', RED_GLOVE); leather(c, 'glgiant', (.022, .022, .028))
        dress_man(c, 'son', s.h, s.Jh, (.62, .15, .012), (.030, .030, .042), (.70, .66, .58), (0, 0, 0), True, 0., 1., 1., .10, None, True); s.gh = REC[:]; REC.clear()
        dress_man(c, 'giant', s.g, s.Jg, (.050, .050, .060), (.23, .012, .022), (.55, .33, .06), (0, 0, 0), False, .50, GB, 3., .22); s.gg = REC[:]; REC.clear()
        light('SPOT', (-3.0, 1.8, RH + 2.6), (-.5, 0, RH + 1.2), 2200, (.45, .62, 1), .12, c, 40); light('SPOT', (2.6, 2.0, RH + 2.8), (.2, 0, RH + 1.4), 2200, (1, .42, .26), .12, c, 40); s.kick = light('AREA', (-1.0, -3.2, RH + 1.0), (.1, 0, RH + 1.5), 0, (1, .95, .88), .8, c); s.A = finish_air(lamps=False) if full else None
    def pose(s, a):
        h, g = state(a); J = []
        for F, b, sg, sc in ((s.h, h, 1, 1.), (s.g, g, -1, GSC)):
            yaw = .002 if sg > 0 else PI - .002; p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **legs((b['x'], b['z']), b['nf'], b['ff'], yaw, sc)); 
            if 'ntoe' in b and b['ntoe']: p['ntoe'] = b['ntoe']
            J.append(F.pose(p, (b['x'], b['y']), yaw, rz=RH + b['z'], nh=tuple(b['nh']), fh=tuple(b['fh'])))
        s.Jh, s.Jg = J; s.g.scar(J[1]['head'], J[1]['neck'], PI - .002 - g['hy'] * D, side=1 if False else None)
        q = 0. if a < 0 else (min(1, a / .006) if a < .012 else damp(a - .012, 9., 14.)); hd = J[1]['head']; dr = V((1, .1, .12)).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); o = s.g.a.head
        if abs(q) > .01: k = .20 * q; o.matrix_world = Matrix.Translation(hd) @ dr @ Matrix.Diagonal((1 + .5 * k, 1 + .5 * k, 1 - k, 1)) @ dr.inverted() @ Matrix.Diagonal((.155 * GSC,) * 3 + (1,))
        if 0 <= a < .03:   # the leather gives on the bone
            G_ = s.h.g['n']; d = (V(J[0]['nh']) - V(J[0]['ne'])).normalized(); dq = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); H = V(J[0]['nh']); k = .26 * (1 if a < .012 else 1 - (a - .012) / .018); M = Matrix.Translation(H) @ dq @ Matrix.Diagonal((1 + .5 * k, 1 + .5 * k, 1 - k, 1)) @ dq.inverted() @ Matrix.Translation(-H)
            for q_ in (G_.f, G_.k): q_.matrix_world = M @ q_.matrix_world
        return h, g, J[0], J[1]
    def dress(s, a):
        """cloth trails the body: it shows where the body was a moment ago"""
        J0 = s.pose(a - .035); P0 = [V(J0[2]['hip']), V(J0[2]['neck']), V(J0[3]['hip']), V(J0[3]['neck'])]; J = s.pose(a); P1 = [V(J[2]['hip']), V(J[2]['neck']), V(J[3]['hip']), V(J[3]['neck'])]
        for G_, Jn, sc, bu, i, seed, tuck in ((s.gh, J[2], 1., 1., 0, 1., True), (s.gg, J[3], GSC, GB, 2, 3., False)):
            W = (P0[i] - P1[i]) * .8; W = W * min(1., .16 * sc / max(W.length, 1e-6)); W.z += .012 * math.sin(a * 23 + i)
            vest(G_[0], Jn, sc, bu, W * (0. if tuck else 1.), seed, (.060 / .52) if tuck else -.14)
            for k, q in enumerate('nf'): shortleg(G_[1 + k], Jn, q, sc, bu, W * .6, seed + 2 + k * 1.9)
            pelvis(G_[3], Jn, sc, bu, .045, -.12, .128, seed, .5, .12); pelvis(G_[4], Jn, sc, bu, .085, .025, (.158 if tuck else .139), seed, .4)
            for k, q in enumerate('nf'):
                if len(G_) > 5 + k: sleeve(G_[5 + k], Jn, q, sc, bu, W * .3, seed + 5 + k)
        return J
    def shot(s, f, dst, rs, spp):
        a = act(f); NOW['t'] = f / 30; h, g, Jh, Jg = s.dress(a); lo, tg, fv, ro = camera(f, a); look_(s.cam, lo, tg, fv, ro); s.kick.data.energy = 28 * math.exp(-(f - 19) * 1.1) if 19 <= f < 24 else 0.; shoot(dst, ink=5 if rs >= 1 else 3, inkz=9); zp = '/tmp/pz_%d.npy' % os.getpid()
        C = h['C']
        if not s.full: os.remove(dst + '.z.npy'); os.path.exists(dst + '.zf.npy') and os.remove(dst + '.zf.npy'); return
        shutil.copy(dst + '.zf.npy', dst + '.z.npy'); shutil.copy(dst + '.zf.npy', zp); shutil.copy(dst + '.zf.npy', dst + '.far.npy'); [q(dst) for q in s.A['pre']]; air(dst, focus=4.9, blur=1.5, top=.86, sat=1.22, gain=1.4); far_(dst, zp); [q(dst) for q in s.A['post']]; grade(dst, 1.22, 1.16, .40); clouds(dst, zp, k=.75)
        if a > 0: S0 = C + V((.40, -.02, .10)); spray([(S0, (1., -.15, .62), 560, 9., .38, 0), (C + V((.24, 0, .26)), (.5, -.2, 1), 260, 5.5, .5, 0), (C + V((.06, -.14, .0)), (.7, -.3, .35), 120, 6., .42, 1)], a + .012)(dst)
        if 16 <= f <= 19: ax.smear(dst, [state(act(f - 1.3 + 1.3 * k / 14))[0]['nh'] for k in range(15)][:13 if f == 19 else 15], (196, 14, 20), .075, .75 if f < 19 else .45)      # one stroke of leather, not four ghosts
        if f == 23: ax.smear(dst, [tor(state(act(f - .9 + .9 * k / 14))[1], -1, GSC)[2] for k in range(13)], (206, 204, 204), .15 * GSC, .3)
        for p in (zp, dst + '.far.npy', dst + '.zf.npy', dst + '.z.npy'): os.path.exists(p) and os.remove(p)
look_ = globals()['look'] if callable(globals().get('look')) else __import__('stick_stage').look
def check():
    """poses every frame, renders nothing: what sinks into a head, slides, pops, or misses"""
    setup(54, 96, 1, 1); s = One(coll('b'), False); prev = None; bad = 0
    seg = lambda p, a, b: (p - (a + (b - a) * max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared))))).length
    for f in range(N):
        a = act(f); h, g, A, B = s.pose(a); A = {k: V(v) for k, v in A.items() if hasattr(v, '__len__') and len(v) == 3}; B = {k: V(v) for k, v in B.items() if hasattr(v, '__len__') and len(v) == 3}; out = []
        for n, X, Y, rh, sc in (('son', A, B, .155 * GSC, 1.), ('giant', B, A, .155, GSC)):
            for q in 'nf':
                d = seg(Y['head'], X[q + 'e'], X[q + 'h']) - rh - .04 * sc; d2 = (Y['head'] - X[q + 'h']).length - rh - .075 * sc
                if min(d, d2) < -.03: out.append('IN %s arm %s %.3f %.3f' % (n, q, d, d2))
                d3 = seg(X['head'], X[q + 'e'], X[q + 'h']) - .155 * sc - .04 * sc
                if d3 < -.03: out.append('OWN %s arm %s %.3f' % (n, q, d3))
            if prev and not 15 <= f <= 25:
                for k in X:
                    m = (X[k] - prev[n][k]).length
                    if m > .16 * sc: out.append('POP %s %s %.3f' % (n, k, m))
        if f == FC: print('CONTACT glove to jaw %.3f m' % ((A['nh'] - B['head']).length - .155 * GSC - .075))
        prev = dict(son=A, giant=B); bad += len(out)
        if out: print(f, '; '.join(out))
    print('findings', bad)
def main():
    if sys.argv[1] == 'check': return check()
    out, mode, im = sys.argv[1], sys.argv[2], sys.argv[3]; i, n = map(int, im.split('/')); full = mode == 'full'; rs = 1 if full else .5; spp = 6 if full else 2; os.makedirs(out, exist_ok=True); os.environ['ZFULL'] = '1'; F = [float(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(range(N))
    cam = setup(int(540 * rs), int(960 * rs), 1, spp); S.render.threads_mode = 'FIXED'; S.render.threads = max(1, 4 // n); s = One(coll('b'), full); s.cam = cam
    for f in F[i::n]:
        d = '%s/p_%02d.png' % (out, int(f))
        if os.path.exists(d): continue
        t = '%s/t%d_%02d.png' % (out, i, int(f)); s.shot(f, t, rs, spp); os.replace(t, d)
    print('done', flush=True)
if __name__ == '__main__': main()
