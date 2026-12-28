"""GET UP! the ring fight, second try, built from the approved punch (punch.py). Frame 0 = the drop = reel 0:12.8 (frame 384), 12 frames a beat. Five hits, each with its own camera.
slam   0- 47  the swing from the sack lands on the giant's jaw on the drop. His feet don't move. His head turns away, then slowly back
ride  48- 95  his answer (beat 4): the camera flies backwards with the son into the ropes (they take him on beat 6) and is thrown back with him
under 96-143  the long hook goes over both the son and the camera (beat 9), then the ribs, seen from the floor (beat 10)
upper 144-191 the approved uppercut (beat 13), the camera swings round them while time hangs
kill  192-263 the punch that killed dad, same ride on the glove, same angle, same fall (beat 18). This time the world turns upside down and the colour drains: he goes under
python fight2.py OUT mode i/n [frames]   |   python fight2.py check"""
import hook as hk
from hook import *
import stickfig, animefx as ax
Pu = pu; END = 264; FOE = (.050, .050, .060)
def lims(b, s, sc, y): h, n, d = pu.tor({**b, 'y': y}, s, sc); return V(h), V(n), V(d)
def mix(a, b, u): return V(a).lerp(V(b), u)
KE = lambda f: (lambda *k: K(f, *k))
def slam(f):
    q = KE(f); h = dict(y=-.10, x=q((0, -.70), (3, -.68), (8, -.60, 'o'), (22, -.62), (40, -.80)), z=q((0, .88), (8, .92), (24, .86), (44, .80)), lean=q((0, 24.), (8, 30., 'o'), (24, 24.), (40, 4.), (47, 0.)), nk=q((0, -20.), (12, -14.), (30, -26.), (47, -16.)), tw=q((0, 56.), (8, 72., 'o'), (24, 60.), (40, 6.), (47, -8.)))
    bk = q((28, 0.), (40, 1.)); h['nf'] = (-1.34 + .10 * q((0, 0.), (10, 1.)) - .02 * bk, 0.); h['ff'] = (-.60 - .14 * bk, .05 * math.sin(PI * bk)); h['ntoe'] = -34 * (1 - bk)
    g = dict(y=.15, x=q((0, .80), (3, .81), (8, .86, 'o'), (30, .82), (40, .84), (43, .78), (48, .46, 'i')), z=q((0, .98), (26, .99), (40, 1.07), (47, 1.04)), lean=q((0, 37.), (3, 36.), (8, 31., 'o'), (24, 32.), (40, 20.), (47, 27., 'i')), nk=q((0, -4.), (2, -14., 'l'), (7, -34., 'o'), (18, -30.), (36, 2.), (47, 0.)), tw=q((0, -12.), (8, 6., 'o'), (30, 0.), (43, 58.), (47, 20., 'i')), hy=q((0, 0.), (2, 14., 'l'), (7, 66., 'o'), (19, 64.), (35, 0.)))
    sp_ = q((43, 0.), (48, 1.)); g['nf'], g['ff'] = (.34 - .32 * sp_, .08 * math.sin(PI * sp_)), (1.26 - .24 * sp_, 0.); _, n, hd = lims(h, 1, 1., -.10); _, gn, gd = lims(g, -1, GSC, .15); _, _, g0 = lims(dict(x=.80, z=.98, lean=37., nk=-4.), -1, GSC, .15); C = g0 + V((-.235, -.12, -.07)); fol = C + (gd - g0) * .8
    h['nh'] = mix(fol, n + V((.27, -.16, -.10)), q((25, 0.), (40, 1.))); h['fh'] = hd + V((.24, .12, -.16)); g['nh'] = mix(gn + V((.02, -.38, -.74)), gn + V((.52, -.44, -.10)), q((30, 0.), (43, 1.))) if f < 43 else mix(gn + V((.52, -.44, -.10)), V((-.30, -.24, RH + 1.52)), q((43, 0.), (48, 1., 'i')))
    g['fh'] = gn + V((-.36, .34, -.30)); h['hit'] = (0, 3); return h, g
SX = [(48, -.84), (51, -.87, 'l'), (56, -1.24, 'l'), (65, -1.84, 'l'), (71, -1.99, 'o'), (77, -1.93), (86, -1.66), (95, -1.42)]
def ride(f):
    q = KE(f); h = dict(y=-.05, x=q(*SX), z=q((48, .84), (51, .86), (57, .98, 'o'), (67, .90), (74, .74), (84, .70), (95, .70)), lean=q((48, 2.), (51, -4., 'l'), (56, -32., 'o'), (66, -26.), (71, -14., 'o'), (80, 16.), (95, 30.)), nk=q((48, 0.), (50, -16., 'l'), (55, -58., 'o'), (65, -30.), (70, -62., 'o'), (79, 6.), (87, 22.), (95, -8.)), tw=q((48, 4.), (55, -26., 'o'), (70, 10.), (95, -30.)))
    st = q((80, 0.), (92, 1.)); lf = q((51, 0.), (55, 1., 'o'), (67, 1.), (74, 0.)); h['nf'] = (q((48, -1.20), (52, -1.18, 'l'), (66, -1.32), (74, -1.46)), .16 * lf); h['ff'] = (q((48, -.74), (52, -.74, 'l'), (67, -1.10), (76, -1.22)) + .10 * st, .24 * lf + .05 * math.sin(PI * st))
    g = dict(y=.15, x=q((48, .46), (52, .40, 'o'), (72, .46), (95, .50)), z=1.04, lean=q((48, 31.), (54, 38., 'o'), (72, 26.), (95, 22.)), nk=-2., tw=q((48, -30.), (54, -56., 'o'), (74, -20.), (95, 30.)), hy=0.); g['nf'], g['ff'] = (.02, 0.), (1.02, 0.)
    _, n, hd = lims(h, 1, 1., -.05); _, gn, gd = lims(g, -1, GSC, .15); at = lims(dict(x=-.84, z=.84, lean=2., nk=0.), 1, 1., -.05)[2]; C = at + V((.215, -.10, -.02)); w = K(f, (51, 0.), (70, 1.))
    fl = q((51, 0.), (58, 1.)); r = q((66, 0.), (72, 1., 'o'), (84, .0)); up = q((82, 0.), (94, 1.)); fly = n + V((.44 - .10 * r, -.20, .02 - .06 * r)); hang = n + V((.30, -.14, -.42))
    h['nh'] = mix(mix(n + V((.27, -.16, -.10)), fly, fl), mix(hang, n + V((.26, -.16, -.12)), up), q((72, 0.), (84, 1.))); h['fh'] = mix(mix(n + V((.30, .16, -.06)), n + V((.40, .30, .14)), fl), mix(n + V((.26, .20, -.42)), n + V((.28, .14, -.06)), up), q((72, 0.), (84, 1.)))
    g['nh'] = C + V((-.05 * q((48, 0.), (51, 1.)), 0, 0)) if f <= 51 else mix(C + V((-.05, 0, 0)), gn + V((-.40, -.34, -.28)), q((51, 0.), (54, .0), (70, 1.))); g['fh'] = gn + V((-.36, .36, -.24)); h['hit'] = None; h['got'] = (48, 51); return h, g
def under(f):
    q = KE(f); h = dict(y=-.12, x=q((96, -1.40), (104, -1.12, 'l'), (110, -.92), (117, -.84), (120, -.72, 'l'), (126, -.68, 'o'), (143, -.72)), z=q((96, .70), (106, .54), (113, .55), (120, .74, 'l'), (126, .80, 'o'), (143, .74)), lean=q((96, 30.), (107, 40.), (115, 34.), (120, 20., 'l'), (128, 24.), (143, 16.)), nk=q((96, -8.), (107, 14.), (118, -20.), (143, -14.)), tw=q((96, -30.), (112, -66.), (117, -60.), (120, 50., 'l'), (126, 70., 'o'), (143, 60.)))
    a, b = q((96, 0.), (104, 1.)), q((104, 0.), (113, 1.)); h['ff'] = (-1.10 + .62 * a, .07 * math.sin(PI * a)); h['nf'] = (-1.62 + .36 * b, .06 * math.sin(PI * b)); h['ntoe'] = -30 * q((114, 0.), (120, 1.))
    k = q((123, 0.), (131, 1., 'o')); g = dict(y=.15, x=q((96, .62), (104, .50), (120, .47), (123, .48), (131, .66, 'o'), (143, .74)), z=q((96, 1.05), (106, 1.00), (120, 1.02), (123, 1.02), (129, 1.12, 'o'), (143, .98)), lean=q((96, 14.), (108, 32.), (114, 30.), (120, 24.), (123, 26.), (131, 50., 'o'), (143, 56.)), nk=q((96, -4.), (120, -4.), (123, -2.), (128, -22., 'o'), (143, 24.)), tw=q((96, -50.), (102, -56.), (108, 6., 'l'), (114, 52., 'o'), (120, 46.), (143, 20.)), hy=0.)
    lp = q((122, 0.), (127, 1., 'o'), (138, 0., 'i')); g['nf'] = (.10 + .14 * k, .07 * lp); g['ff'] = (1.02 + .16 * k, .10 * lp); _, n, hd = lims(h, 1, 1., -.12); gh, gn, gd = lims(g, -1, GSC, .15)
    r = gn + V((.50, .46, -.04)); m = V((-1.05, -.35, RH + 1.62)); e = V((-.42, .46, RH + 1.20)); u = q((101, 0.), (107, .5, 'i'), (112, 1., 'o')); arc = r * (1 - u) ** 2 + m * 2 * u * (1 - u) * 1. + e * u * u; g['fh'] = arc if f < 120 else mix(e, gn + V((-.30, .34, -.62)), q((122, 0.), (134, 1.)))
    g0h, g0n, _ = lims(dict(x=.47, z=1.02, lean=24., nk=-4.), -1, GSC, .15); C = mix(g0h, g0n, .42) + V((-.30, -.20, 0.)); now = mix(gh, gn, .42) + V((-.30, -.20, 0.)); back = n + V((-.34, -.20, -.36)); u = q((113, 0.), (120, 1., 'i')); w = 4 * u * (1 - u)
    h['nh'] = mix(n + V((.24, -.18, -.10)), back, q((98, 0.), (112, 1.))) if f < 113 else mix(back, C, u) + V((0, -.10 * w, -.08 * w)) if f <= 120 else mix(C + V((.05 * q((120, 0.), (123, 1.)), 0, 0)), n + V((.42, -.16, -.06)), q((123, 0.), (131, 1.)))
    h['fh'] = hd + V((.22 - .16 * q((124, 0.), (134, 1.)), .14, -.10 - .14 * q((124, 0.), (134, 1.)))); g['nh'] = mix(gn + V((.40, -.46, -.36)), gn + V((.16, -.46, -.78)), q((123, 0.), (140, 1.))); h['hit'] = (120, 123); return h, g
UPW = [(144, -.30), (150, -.167), (156, 0.), (165, .012), (167, .080), (173, .150), (184, .310), (191, .455)]      # like punch.py, but the contact hangs for 9 frames: the camera needs the time
def upper(f):
    a = warp(UPW, f); h, g = pu.state(a); h['hit'] = (156, 164) if f <= 165 else None; return h, g
SEQ = [(slam, 0, 48), (ride, 48, 96), (under, 96, 144), (upper, 144, 192)]
def state(f): return next(s for s, a, b in SEQ if f < b)(max(0, f))
class Duel(pu.One):
    air = dict(focus=4.9, blur=1.5, top=.86, sat=1.22, gain=1.4)
    def __init__(s, c):
        s.ropes = []; REC.clear(); pu.REC.clear(); super().__init__(c, True); s.right = [o for o in c.objects if o.type == 'MESH' and o.pass_index in (47, 48, 49)]
        for k in range(3): s.ropes.append(stickfig.Limb(27, gloss('ropeL%d' % k, ((.10, .16, .50), (.72, .72, .74), (.62, .03, .05))[k], .35, .02), c, 60 + k))
    def pose(s, a):
        f = 0 if a < 0 else a; h, g = state(f); J = []
        for F, b, sg, sc in ((s.h, h, 1, 1.), (s.g, g, -1, GSC)):
            yaw = .002 if sg > 0 else PI - .002; p = P(lean=b['lean'], nk=b['nk'], tw=b['tw'], **legs((b['x'], b['z']), b['nf'], b['ff'], yaw, sc)); p.update({'ntoe': b['ntoe']} if b.get('ntoe') else {}); J.append(F.pose(p, (b['x'], b['y']), yaw, rz=RH + b['z'], nh=tuple(b['nh']), fh=tuple(b['fh'])))
        s.Jh, s.Jg = J; s.g.scar(J[1]['head'], J[1]['neck'], PI - .002 - g.get('hy', 0.) * D); hit, got = h.get('hit'), h.get('got')
        def press(o, c, k, d, r): M = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.matrix_world = Matrix.Translation(c) @ M @ Matrix.Diagonal((1 + .5 * k, 1 + .5 * k, 1 - k, 1)) @ M.inverted() @ (Matrix.Diagonal((r,) * 3 + (1,)) if r else Matrix.Translation(-c) @ o.matrix_world)
        if hit and hit[0] <= f <= hit[1] + 3:      # leather and bone give, then swing back
            k = 1. if f <= hit[1] else (hit[1] + 3 - f) / 3; H = V(J[0]['nh']); d = (H - V(J[0]['ne'])).normalized(); [press(o, H, .24 * k, d, 0) for o in (s.h.g['n'].f, s.h.g['n'].k)]
            if state(f) and f < 96 or f >= 144: press(s.g.a.head, V(J[1]['head']), .18 * k, V((1, .1, .12)).normalized(), .155 * GSC)
        if got and got[0] <= f <= got[1] + 3: k = 1. if f <= got[1] else (got[1] + 3 - f) / 3; press(s.h.a.head, V(J[0]['head']), .22 * k, V((1, -.1, 0)).normalized(), .155); H = V(J[1]['nh']); d = (H - V(J[1]['ne'])).normalized(); [press(o, H, .20 * k, d, 0) for o in (s.g.g['n'].f, s.g.g['n'].k)]
        return h, g, J[0], J[1]
    def rope(s, f):
        px = K(f, (62, 0.), (71, -.30, 'o'), (80, -.02), (85, .05), (91, 0.)) if f < 96 else 0.; wb = .03 * math.sin(f * 1.3) * K(f, (66, 0.), (74, 1.), (95, .1)) if 48 <= f < 96 else 0.
        for k, (L, z) in enumerate(zip(s.ropes, (.42, .82, 1.22))):
            p = [V((-2.19, -1.39, RH + z))]
            for i in range(25): y = -1.35 + 3.70 * i / 24; w = max(0., 1 - abs(y + .05) / (1.3 if y < -.05 else 2.4)); w = w * (1.25 - .25 * w); p.append(V((-2.05 + px * (1., 1.05, .75)[k] * w + wb * math.sin(PI * i / 24), y, RH + z - .05 * abs(px) * w)))
            L.put(p + [V((-2.19, 2.48, RH + z))], .023)
    def cloths(s, f, J, J0):
        for G_, Jn, Jo, sc, bu, seed, tuck in ((s.gh, J[2], J0[2], 1., 1., 1., True), (s.gg, J[3], J0[3], GSC, GB, 3., False)): c = Cloth.__new__(Cloth); c.G, c.a = G_, (sc, bu, seed, tuck); c.put(Jn, Jo, .8, .010 * math.sin(f * .7 + sc))
    def frame(s, f): J0 = s.pose(max(0, f - 1)); J = s.pose(f); s.cloths(f, J, J0); s.rope(f); [setattr(o, 'hide_render', f >= 96) for L in s.ropes for o in L.t + L.b]; [setattr(o, 'hide_render', f >= 165) for o in s.right]; s.kick.data.energy = max([28 * math.exp(-(f - t) * 1.1) for t in (0, 48, 120, 156) if 0 <= f - t < 5] or [0]); return s.cam(f)
    def cam(s, f):
        q = KE(f); sk = lambda t, a=.05, d=.3: V((a * math.exp(-(f - t) * d) * math.sin(f * 2.4), 0, a * math.exp(-(f - t) * d) * math.cos(f * 2.9))) if f >= t else V((0, 0, 0)); ht = lambda t, a=9, d=.2: a * math.exp(-(f - t) * d) if f >= t else 0.; h, g = state(f); hd = lims(h, 1, 1., h['y'])[2]; gd = lims(g, -1, GSC, g['y'])[2]
        if f < 48: u = q((5, 0.), (44, 1.)); return mix((-1.42, -2.45, RH + .52), (-1.10, -1.72, RH + .78), u), mix((-.02, 0, RH + 1.50), (.20, .1, RH + 1.66), u) + sk(0), 54 - 6 * u - ht(0, 10) + 7 * q((36, 0.), (46, 1.)), -9 + 12 * u
        if f < 96:       # pulled backwards by the same punch, then the ropes throw both forward
            u = q((49, 0.), (57, 1.)); back = q((71, 0.), (95, 1.)); lo = mix((-.62, -2.45, RH + .98), (hd.x + .92 - .06 * back, -.98 + .14 * back, RH + .98 - .22 * back), u); return lo, mix((-.70, 0, RH + 1.34), hd + V((-.02, .02, -.10)), u) + sk(48) + sk(69, .06, .22), 56 + 14 * u - ht(48, 8) - 10 * back, q((48, 4.), (56, -20.), (68, 16.), (72, 24.), (95, -8.))
        if f < 144:
            u = q((96, 0.), (112, 1.)); v = q((112, 0.), (120, 1.)); w = q((124, 0.), (143, 1.)); lo = mix(mix((-2.25, -1.55, RH + .62), (-1.55, -1.75, RH + .34), u), (-.62, -1.95, RH + .16), v); lo = mix(lo, (-.20, -2.15, RH + .20), w)
            return lo, mix(mix((-.55, 0, RH + 1.14), (-.45, 0, RH + 1.06), u), (-.10, 0, RH + 1.02), v) + V((.14 * w, 0, .10 * w)) + sk(120), 62 - 4 * v - ht(120), q((96, 6.), (108, 30.), (120, -10.), (143, -16.))
        a = q((144, -26.), (156, -20.), (168, 20.), (191, 26.)) * D; r = q((144, 3.05), (156, 2.75), (168, 2.6), (191, 2.9)); tg = mix((-.34, 0, RH + 1.12), (-.12, 0, RH + 1.38), q((150, 0.), (156, 1.))); tg = mix(tg, gd + V((-.42, 0, -.35)), q((164, 0.), (168, .75, 'o'), (178, .9), (191, 1.))); return V((tg.x + r * math.sin(a), -r * math.cos(a), RH + q((144, .30), (156, .16), (168, .34), (191, .40)))), tg + sk(156), 56 - ht(156, 9, .12), q((144, -8.), (156, 5.), (168, 12.), (191, -4.))
    def finish(s, f, p, zp):
        far_(p, zp, *((2.1, 2.9) if 55 <= f < 96 else (5.2, 6.4))); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=.55); depth_(p, zp)
        def sp(C, d, t, big=1.): C, d = V(C), V(d); spray([(C + d * .22 + V((0, 0, .08)), tuple(d + V((0, -.15, .55))), int(520 * big), 9., .38, 0), (C + V((0, 0, .16)), tuple(d * .4 + V((0, -.2, 1))), int(240 * big), 5.5, .5, 0), (C, tuple(d * .7 + V((0, -.3, .35))), int(130 * big), 6., .42, 1)], t)(p)
        if 1 <= f < 40: sp((.03, .03, RH + 1.70), (1, 0, 0), min(.012 + .010 * f, .08) + max(0, f - 7) * .009)
        if 49 <= f < 74: sp(lims(ride(48)[0], 1, 1., -.05)[2] + V((.1, 0, 0)), (-1, 0, 0), .010 + (f - 48) * .014)
        if 70 <= f < 90: sp(lims(ride(70)[0], 1, 1., -.05)[2], (-.6, 0, .5), .010 + (f - 69) * .012, .5)
        if 121 <= f < 144: C = under(120)[0]['nh']; sp(C, (.8, -.3, .1), .010 + (f - 120) * .010, .8)
        if 157 <= f < 192: C = pu.state(0.)[0]['nh']; sp(C + V((.12, 0, .05)), (1, 0, .2), warp(UPW, f) + .012)
        if f >= 144 and 154 <= f <= 156 or 117 <= f <= 119 or 46 <= f <= 48:
            w, col, r = ('nh', (196, 14, 20), .075) if f > 100 else ('nh', (22, 22, 28), .11); i = 0 if f > 100 else 1; ax.smear(p, [V(state(f - 1.3 + 1.3 * k / 12)[i][w]) for k in range(13)], col, r, .6)
class Kill(hk.Fall):
    """the same men, the same punch as in the hook, but it is the son"""
    T = [(0, -.112), (12, -.098), (20, -.040), (24, 0.), (26, .012), (29, .060), (46, .205), (60, .345), (70, .455), (90, .60)]
    def __init__(s, c):
        dd, dm = hk.DAD, hk.dress_man
        def dm2(c_, name, man, J, *a, **k): return dm(c_, name, man, J, (.62, .15, .012), (.030, .030, .042), (.70, .66, .58), (0, 0, 0), True, 0., 1., 1., .14, None, True) if name == 'dad' else dm(c_, name, man, J, *a, **k)
        hk.DAD, hk.dress_man = SON, dm2; super().__init__(c); hk.DAD, hk.dress_man = dd, dm
    def cam(s, f):
        g = f - 192; h = max(0., g - 12); s.T = hk.Fall.T; lo, tg, fv, ro = super().cam(h); del s.T; cr = K(g, (0, 0.), (12, 1.)); lo = V(lo) + V((.22 * (1 - cr), -.06 * (1 - cr), .05 * (1 - cr))); k = K(g, (30, 0.), (70, 1.)); return lo, tg, fv + 4 * math.sin(PI * k), ro + 142 * k
    def gain(s, f): return super().gain(f - 204)
    def frame(s, f): g = f - 192; a = warp(s.T, g); J0 = s.pose(a - .035); J = s.pose(a); s.cd.put(J[0], J0[0]); s.cg.put(J[1], J0[1]); return s.cam(f)
    def finish(s, f, p, zp):
        g = f - 192; a = warp(s.T, g); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=.45); depth_(p, zp)
        if a > 0: H = s.body(min(a, .06))['hd']; C = H + V((.17, -.05, -.01)); spray([(H + V((-.08, 0, .10)), (-1, -.15, .75), 520, 9., .40, 0), (H + V((0, 0, .14)), (-.4, -.2, 1), 260, 5.5, .50, 0), (C + V((-.04, -.12, -.03)), (-1, -.25, .30), 150, 6.5, .40, 1)], a + .004)(p)
        sink(p, K(g, (34, 0.), (70, 1.)), g / 30)
def sink(p, k, t):
    """the colour drains to the deep green of the drowning, the picture starts to swim"""
    if k <= 0: return
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = W / 540; dx = 5 * k * u * np.sin(yy / (34 * u) + t * 5) + 3 * k * u * np.sin(yy / (13 * u) - t * 7); dy = 4 * k * u * np.sin(xx / (40 * u) + t * 4); a = a[np.clip(yy + dy, 0, H - 1).astype(int), np.clip(xx + dx, 0, W - 1).astype(int)]
    g = a.mean(2, keepdims=True); a = a * (1 - .72 * k) + .72 * k * (g ** 1.1 * np.array((.46, .98, 1.02)) + np.array((0, .022, .030))); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
SHOTS = dict(duel=(Duel, 0, 192), kill=(Kill, 192, END)); hk.SHOTS = SHOTS; hk.END = END
def check():
    setup(54, 96, 1, 1); bad = 0; vec = lambda J: {k: V(v) for k, v in J.items() if hasattr(v, '__len__') and len(v) == 3}; seg = lambda p, a, b: (p - (a + (b - a) * max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared))))).length
    for n, (C, a0, b0) in SHOTS.items():
        o = C(coll('k' + n)); prev = None
        for f in range(a0, b0):
            r = o.pose(f)[2:] if n == 'duel' else o.pose(warp(Kill.T, f - 192)); A, B = map(vec, r); out = []
            for w, X, Y, rh, sc in (('son', A, B, .155 * GSC, 1.), ('giant', B, A, .155, GSC)):
                for q in 'nf':
                    d = seg(Y['head'], X[q + 'e'], X[q + 'h']) - rh - .04 * sc; d2 = (Y['head'] - X[q + 'h']).length - rh - .075 * sc; d3 = seg(X['head'], X[q + 'e'], X[q + 'h']) - .155 * sc - .04 * sc
                    if min(d, d2) < -.05: out.append('IN %s %s %.2f %.2f' % (w, q, d, d2))
                    if d3 < -.03: out.append('OWN %s %s %.2f' % (w, q, d3))
                if prev and f not in (48, 96, 144):
                    fast = f in range(0, 9) or f in range(43, 60) or f in range(100, 130) or f in range(152, 172) or f > 212
                    out += ['POP %s %s %.2f' % (w, k, (X[k] - prev[w][k]).length) for k in X if (X[k] - prev[w][k]).length > (.34 if fast else .13) * sc]
                out += ['FLOOR %s %s %.2f' % (w, k, v.z - RH) for k, v in X.items() if v.z < RH - .03]
            hh = (A['head'] - B['head']).length - .155 * (1 + GSC)
            if hh < 0: out.append('HEADS %.2f' % hh)
            for w, X, Y, rad in (('son head in giant', A, B, .26), ('giant head in son', B, A, .14)): d = seg(X['head'], Y['hip'], Y['neck']) - rad - .155 * (1 if X is A else GSC); d < -.03 and out.append('BODY %s %.2f' % (w, d))
            if n == 'duel' and f in (0, 48, 120, 156): t = (A['nh'] - B['head']).length - .155 * GSC if f in (0, 156) else (B['nh'] - A['head']).length - .155 if f == 48 else seg(A['nh'], B['hip'], B['neck']) - .26; print('CONTACT', f, 'gap centre of glove to skin %.3f' % t)
            prev = dict(son=A, giant=B); bad += len(out); out and print(f, '; '.join(out))
    print('findings', bad)
hk.check = check
if __name__ == '__main__': hk.main()
