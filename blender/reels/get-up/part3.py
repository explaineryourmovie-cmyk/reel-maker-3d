"""GET UP! second build of the fight joins + 0:22.4-0:43.8 (28 Dec). All numbers are REEL frames R (12 a beat); picture files are numbered R - 400.
From 540 on everything is one 24 frames later than in part2: the giant needs that time to catch himself.
turn1  448-463  ropes -> under the hook, turn2 494-513 ribs -> uppercut: the pose of one move runs into the next, only the camera cuts
link   540-575  (Anisagi 28 Dec: "u cutted a frame where the opp fells and directly showed him punching") after the uppercut he staggers, a foot catches him, one glove on the canvas, his head comes round, he pushes up and pulls the arm back. The camera goes with him into the ride on the glove
deep   672-731  he sinks down beside dad, the camera goes into dad's head | dark 864-887 heart stops | wake 924-935 his glove hits the ground | surge 936-947 the drop, up
echo   756-863  inside dad's head: every scream closer and clearer, young mom turns grey, the boy fades | real 888-923 the real mom, same place, same camera
back   942-1127 one take without a cut: up on his feet, the giant hears it, winds up, the punch that killed dad, he steps inside, ribs, ribs, jaw (1044), down (1116)
hug    1128-1199, give 1200-1247, top 1248-1313
python part3.py OUT draft|full i/n|i/nc [files]     python part3.py joins = continuity check of the whole fight"""
import fight3 as f3, fight2 as f2, train2 as t2, part2
from fight3 import *
OFF = 400; END = 1314 - OFF
def mst(a, b, u):
    """two body states -> one in between: this is what connects two moves"""
    if u <= 0: return a
    if u >= 1: return b
    o = {}
    for k in {**a, **b}:
        x, y = a.get(k), b.get(k)
        if k in ('hit', 'got'): o[k] = None
        elif x is None or y is None: o[k] = (y if x is None else x) if not isinstance(x if y is None else y, (int, float)) else (x or 0.) * (1 - u) + (y or 0.) * u
        elif isinstance(x, tuple): o[k] = tuple(p + (q - p) * u for p, q in zip(x, y))
        else: o[k] = x + (y - x) * u if isinstance(x, (int, float)) else V(x).lerp(V(y), u)
    return o
base = f3._state
def joined(o):
    """fight2.state without the seams at 96 and 144 (old fight frames)"""
    if o < 0: return pre(o)
    if 88 <= o < 106: u = K(o, (88, 0.), (106, 1.)); A, B = f2.ride(min(o, 95)), f2.under(max(o, 96)); return mst(A[0], B[0], u), mst(A[1], B[1], u)
    if 134 <= o < 152: u = K(o, (134, 0.), (151, 1.)); A, B = f2.under(min(o, 143)), f2.upper(max(o, 144)); return mst(A[0], B[0], u), mst(A[1], B[1], u)
    return base(o)
f2.state = f3.state3 = joined
class Turn(Duel3):
    def frame(s, F): return super().frame(F + OFF - 384 + f3.OFF)
    def finish(s, F, p, zp): return super().finish(F + OFF - 384 + f3.OFF, p, zp)
# ---------- link: from the uppercut to the wind-up
KB, KG = hk.Fall.body(None, -.112), hk.Fall.big(None, -.112); KB, KG = dict(KB), dict(KG)
_n = V(pu.tor({**KG, 'y': .16}, -1, GSC)[1]); KG.update(y=.16, nh=_n + V((.80, -.40, -.06)), fh=V((KG['x'] + .06, .62, RH + 1.62)), hy=0.); GL0 = V(KG['nh'])
_n = V(pu.tor({**KB, 'y': 0.}, 1, 1.)[1]); KB = dict(x=KB['x'], z=KB['z'], lean=KB['lean'], nk=KB['nk'], tw=0., y=0., nh=_n + V((.22, -.24, -.26)), fh=_n + V((.26, .20, -.18)), nf=(-.30, 0.), ff=(-.80, 0.))
def link(R):
    q = KE(R); u0 = base(min(191, 180 + (R - 540) * .75)); h, g = u0
    c = dict(y=.15, x=q((540, 1.02), (552, 1.12), (566, 1.02), (576, .80)), z=q((540, .96), (551, .74), (558, .70), (568, .86), (576, 1.02)), lean=q((540, -10.), (552, 44.), (560, 54.), (568, 34.), (576, 16.)), nk=q((540, -10.), (551, 26., 'o'), (560, 4.), (567, -34.), (576, -6.)), hy=q((540, 60.), (552, 40.), (561, 0.)), tw=q((540, 10.), (556, -6.), (576, 52.)))
    s1 = q((541, 0.), (550, 1.)); s2 = q((562, 0.), (573, 1.)); c['ff'] = (1.36 + .30 * s1 - .40 * s2, .08 * math.sin(PI * s1) + .10 * math.sin(PI * s2)); c['nf'] = (.86 - .30 * q((566, 0.), (576, 1.)), .05 * math.sin(PI * q((566, 0.), (576, 1.))))
    _, n, hd = lims(c, -1, GSC, .15); c['nh'] = mix(n + V((-.30, -.40, -.30)), V((n.x - .18, -.42, RH + .15)), q((544, 0.), (555, 1.))).lerp(n + V((.55, -.48, -.18)), q((562, 0.), (575, 1.))); c['fh'] = mix(n + V((-.30, .34, -.45)), n + V((-.42, .34, .02)), q((558, 0.), (572, 1.)))
    g = mst(mst(g, c, q((540, 0.), (550, 1.))), KG, q((566, 0.), (576, 1.))); h = mst(h, KB, q((546, 0.), (566, 1.))); w = q((546, 0.), (566, 1.)); h['nf'] = (h['nf'][0], h['nf'][1] + .06 * math.sin(PI * w)); h['z'] -= .02 * math.sin(R * .5) * math.sin(PI * w); return h, g
KC = (GL0 + V((.88, -.56, .27)), V((-.62, 0, RH + 1.42)), 90., -16.)      # where Kill3 begins
class Tale(Duel):
    """any run of the ring fight told by one function of R: state(R) -> son, giant; camera(R)"""
    def tell(s, R): return link(R)
    def pose(s, R):
        if s.first: f2.state = lambda _: s.tell(540 if type(s) is Link else 960); J = super().pose(0); s.first = False; f2.state = joined; return J
        f2.state = lambda _: s.tell(R); J = super().pose(200); f2.state = joined; return J
    first = True
    def squash(s, h, g): pass
    def frame(s, F):
        R = F + OFF; J0 = s.pose(R - 1); J = s.pose(R); s.cloths(R, J, J0); [setattr(q, 'hide_render', True) for q in s.right]; [setattr(q, 'hide_render', True) for L in s.ropes for q in L.t + L.b]; s.kick.data.energy = max([28 * math.exp(-(R - t) * 1.1) for t in s.hits if 0 <= R - t < 5] or [0]); return s.eye(R)
    hits = ()
    def look3(s, p, zp, k=.55): far_(p, zp, 5.2, 6.4); [q(p) for q in s.A['post']]; grade(p, 1.22, 1.16, .40); clouds(p, zp, k=k); depth_(p, zp)
class Link(Tale):
    def eye(s, R):
        a = f2.Duel.cam(s, min(191, 180 + (R - 540) * .75)) if False else None; q = KE(R); h, g = link(R); gd = lims(g, -1, GSC, g['y'])[2]; f2.state = joined; c0 = f2.Duel.cam(s, 180); u = q((540, 0.), (556, 1.)); w = q((561, 0.), (576, 1., 'i')); lo = mix(c0[0], (-.30, -2.55, RH + .34), u); tg = mix(c0[1], gd + V((-.30, 0, -.28)), u); fv = c0[2] + (54 - c0[2]) * u; ro = c0[3] + (6 - c0[3]) * u
        gl = V(g['nh']); lo2 = gl + (KC[0] - GL0); lo = mix(lo, lo2, w); lo.y -= .35 * math.sin(PI * w); k = .03 * math.exp(-max(0, R - 555) * .35) * (R >= 555); return lo, mix(tg, KC[1], w) + V((0, 0, k * math.cos(R * 2.9))), fv + (KC[2] - fv) * w, ro + (KC[3] - ro) * w
    def gain(s, F): return 1.4 - .4 * K(F + OFF, (566, 0.), (575, 1.))
    def finish(s, F, p, zp):
        R = F + OFF; s.look3(p, zp, .55 - .10 * K(R, (560, 0.), (575, 1.))); hd = lims(link(R)[1], -1, GSC, .15)[2]
        for j in range(3): spray([(hd + V((-.10, -.18, -.16)), (-.4, -.2, .2), 22, 1.6, .5, 1), (hd + V((0, -.1, .1)), (-.3, -.2, .5), 30, 1.8, .7, 0)], .02 + ((R + 3 * j) % 9) / 30, seed=int((R + 3 * j) // 9) * 3 + j, mist=0.)(p)
# ---------- back: up, inside the punch, ribs, ribs, jaw, down. One take
def bigx(a):
    """the approved fall of the giant, on to the canvas"""
    g = pu.big(min(a, .47)); e = K(a, (.47, 0.), (.80, 1., 'i')); g['x'] += -.22 * e; g['z'] += (.245 - .56) * e; g['lean'] += (-90. + 44.) * e; g['nk'] += 4. * e; g['hy'] = g.get('hy', 48.) * (1 - .6 * e); g['nf'] = (g['nf'][0] - 1.12 * e, g['nf'][1] + .12 * math.sin(PI * e)); g['ff'] = (g['ff'][0] - 1.30 * e, g['ff'][1] + .10 * math.sin(PI * e)); return g
AJ = [(1024, -.60), (1036, -.167), (1044, 0.), (1047, .012), (1049, .080), (1056, .170), (1074, .310), (1092, .470), (1116, .800)]
def jaw(R):
    a = warp(AJ, R); h, g = pu.state(min(a, .47)); h, g = dict(h), dict(g); g.update(bigx(a)); g['y'] = .15; _, n, hd = lims(g, -1, GSC, .15); e = K(a, (.40, 0.), (.80, 1.)); g['nh'] = V(g['nh']).lerp(V((n.x + .10, -.62, max(RH + .13, n.z - .05))), e); g['fh'] = V(g['fh']).lerp(V((n.x + .02, .80, max(RH + .13, n.z))), e); w = K(R, (1040, 1.), (1052, 0.)); g['fh'] = V(g['fh']).lerp(n + V((-.26, .22, -.52)), w); w = K(R, (1078, 0.), (1112, 1.))
    if w > 0: st = K(R, (1096, 0.), (1112, 1.)); t = dict(x=-.90, z=.80, lean=15., nk=14., tw=0., y=-.10, nf=(-.80 - .02 * st, .05 * math.sin(PI * st)), ff=(-1.02, .05 * math.sin(PI * w)), ntoe=0.); _, m, _ = lims(t, 1, 1., -.10); t['nh'] = m + V((-.01, -.20, -.50)); t['fh'] = m + V((.05, .20, -.50)); h = mst(h, t, w)
    return h, g
def arm_back(R, gn, thru, q):
    """the arm that missed goes back over his own head and hangs behind him, so that the camera SEES the red glove go into the ribs"""
    e = q((996, 0.), (1007, 1.)); p = mix(thru, gn + V((.50, -.42, -.40)), e) + V((0, -.10, .62)) * math.sin(PI * e); return mix(p, gn + V((-.10, -.52, -.62)), q((1024, 0.), (1036, 1.)))
def back(R):
    q = KE(R)
    if R >= 1036: return jaw(R)
    h = dict(y=-.10, x=q((942, -.86), (956, -.80), (972, -.74), (978, -.76), (984, -.67, 'i'), (996, -.66), (1008, -.70, 'l'), (1020, -.70), (1026, -.78)), z=q((942, .40), (950, .56), (960, .86), (974, .84), (984, .655, 'i'), (996, .66), (1008, .76, 'l'), (1014, .70), (1020, .78, 'l'), (1026, .74)), lean=q((942, 66.), (950, 50.), (960, 6.), (974, 4.), (984, 35., 'i'), (998, 37.), (1008, 22., 'l'), (1014, 27.), (1020, 22., 'l')), nk=q((942, 22.), (952, -30.), (962, -6.), (976, -10.), (984, -14.), (1008, -18.), (1020, -18.)), tw=q((942, 10.), (962, -10.), (984, -34.), (1000, -66.), (1008, 50., 'i'), (1011, 58., 'l'), (1020, -54., 'i'), (1023, -60., 'l')))
    st = q((978, 0.), (984, 1.)); h['ff'] = (-1.08 + .60 * q((950, 0.), (960, 1.)) + .10 * st, .08 * math.sin(PI * q((950, 0.), (960, 1.)))); h['nf'] = (-.62 - .52 * q((962, 0.), (972, 1.)) - .06 * st, .06 * math.sin(PI * q((962, 0.), (972, 1.)))); h['ntoe'] = -26 * q((1000, 0.), (1008, 1.))
    tw = 1.6 * math.sin(R * .55) * q((956, 0.), (962, 1.), (974, .3), (980, 0.)); h['lean'] += tw
    g = dict(y=q((960, .15), (984, .16), (1000, .15)), x=q((942, .74), (956, .76), (966, .70), (976, .66), (984, .34, 'i'), (994, .30), (1008, .46), (1011, .47, 'l'), (1018, .56, 'o'), (1023, .58, 'l'), (1032, .72)), z=q((942, 1.13), (960, 1.11), (976, 1.06), (984, 1.05), (1008, 1.03), (1020, 1.00), (1032, .98)), lean=q((942, -10.), (954, -8.), (964, 6.), (976, 12.), (984, 28., 'i'), (994, 34.), (1008, 25.), (1011, 27., 'l'), (1017, 42., 'o'), (1020, 40.), (1023, 42., 'l'), (1032, 46.)), nk=q((942, -14.), (954, -16.), (962, 8.), (976, -4.), (994, -2.), (1008, -4.), (1011, -2., 'l'), (1016, -26., 'o'), (1023, -10., 'l'), (1028, -24.)), tw=q((942, 0.), (964, 10.), (976, 62.), (984, -28., 'i'), (994, -58., 'o'), (1008, -46.), (1018, -20.), (1032, -30.)), hy=q((942, 74.), (955, 70.), (961, -6., 'o'), (966, 0.)))
    l1, l2 = q((976, 0.), (983, 1.)), q((1010, 0.), (1016, 1., 'o')); g['nf'] = (.52 - .50 * l1 + .14 * l2 + .20 * q((1022, 0.), (1030, 1.)), .10 * math.sin(PI * l1) + .06 * math.sin(PI * l2)); g['ff'] = (1.10 - .08 * l1 + .14 * q((1022, 0.), (1032, 1.)), .06 * math.sin(PI * q((1022, 0.), (1032, 1.))))
    _, n, hd = lims(h, 1, 1., h['y']); gh, gn, gd = lims(g, -1, GSC, g['y']); C = mix(gh, gn, .42)
    guard = n + V((.25, -.17, -.06)); gf = n + V((.27, .16, -.04)); fl = q((948, 0.), (960, 1.)); h['nh'] = mix(V((-.52, -.36, RH + .11)), guard, fl); h['fh'] = mix(V((-.46, .16, RH + .11)), gf, fl); bk = n + V((-.32, -.20, -.34)); bf = n + V((-.26, .24, -.32))
    P1, P2 = C + V((-.30, -.20, 0.)), C + V((-.30, .02, -.02))
    if R >= 984: h['nh'] = mix(mix(guard, bk, q((986, 0.), (1000, 1.))), P1, q((1001, 0.), (1008, 1., 'i'))) if R <= 1011 else mix(P1, bk, q((1011, 0.), (1022, 1.))); h['fh'] = mix(mix(gf, bf, q((1006, 0.), (1013, 1.))), P2, q((1014, 0.), (1020, 1., 'i'))) if R <= 1023 else mix(P2, hd + V((.25, .10, -.06)), q((1023, 0.), (1032, 1.)))
    up = q((953, 1.), (963, 0.)); wind = gn + V((.72, -.42, -.02)); low = gn + V((-.24, -.42, -.36)); THRU = V((-1.02, -.06, RH + 1.46)); u = q((977, 0.), (985, 1., 'i')); w = 4 * u * (1 - u)
    ar = gn + V((-.10, -.46, .74 + .03 * math.sin(R * .7))); g['nh'] = mix(mix(low, ar, up), wind, q((965, 0.), (976, 1.))) if R < 977 else mix(wind, THRU, u) + V((0, -.16 * w, .10 * w)) if R < 986 else arm_back(R, gn, THRU + V((-.03 * q((985, 0.), (996, 1.)), 0, 0)), q)
    af = gn + V((-.06, .50, .72 - .03 * math.sin(R * .7))); g['fh'] = mix(mix(gn + V((-.36, .26, -.12)), af, up), mix(gn + V((-.10, .50, -.20)), gn + V((-.26, .22, -.52)), q((1010, 0.), (1020, 1.))), q((978, 0.), (990, 1.)))
    if R >= 1022: u = q((1022, 0.), (1036, 1.)); j = jaw(R); h, g = mst(h, j[0], u), mst(g, j[1], u); h['nf'] = (h['nf'][0], h['nf'][1] + .07 * math.sin(PI * u))
    h['hit'] = None; return h, g
class Back(Tale):
    hits = (1008, 1020, 1044)
    def __init__(s, c):
        super().__init__(c); g = G('seab', (.004, .012, .018), .13, .5); s.al = g.m.node_tree.nodes['Principled BSDF'].inputs['Alpha']; g.pos(True); me = bpy.data.meshes.new('seab'); me.from_pydata([(-4, -4, RH + .006), (4, -4, RH + .006), (4, 4, RH + .006), (-4, 4, RH + .006)], [], [(0, 1, 2, 3)]); me.materials.append(g.m); s.sea = bpy.data.objects.new('seab', me); s.sea.pass_index = 999; c.objects.link(s.sea)
    def tell(s, R): return back(R)
    def frame(s, F): R = F + OFF; w = K(R, (944, 1.), (962, 0.)); s.sea.hide_render = w <= 0; s.al.default_value = .96 * w; return super().frame(F)
    def eye(s, R):
        q = KE(R); h, g = back(R); hd = lims(h, 1, 1., h['y'])[2]; gd = lims(g, -1, GSC, g['y'])[2]; sk = lambda t, a=.05, d=.3: V((a * math.exp(-(R - t) * d) * math.sin(R * 2.4), 0, a * math.exp(-(R - t) * d) * math.cos(R * 2.9))) if R >= t else V((0, 0, 0)); ht = lambda t, a=9, d=.2: a * math.exp(-(R - t) * d) if R >= t else 0.
        A = (V((-1.55, -1.95, RH + .10 + .10 * q((942, 0.), (950, 1.)))), hd + V((.10, 0, .06)), 58., -12.)
        B = (V((-1.72, -1.05, RH + 1.62)), V((.10, .02, RH + 1.62)), 58., 5.)      # over his shoulder: the giant hears it
        C = (V((-1.18, -.98, RH + 1.02)), V((-.10, .02, RH + 1.52)), 80., -14.)      # dips with him, the glove goes through over the lens
        E = (V((-1.05, -2.05, RH + .62)), V((-.34, 0, RH + 1.36)), 56., -8.)      # hanging in the air: the arm over his back
        L = (V((-.55, -2.25, RH + .16)), V((-.26, 0, RH + 1.08)), 60., -13.)      # ribs from the floor
        a = t2.ridecam(384 - (1044 - R) * 1.6); H = (V((-1.32, -2.45, RH + .46)), V((-.10, 0, RH + 1.44)), 52., 9.); J = (V((-.55, -2.70, RH + .30)), V((gd.x - .50, 0, max(RH + .62, gd.z - .40))), 56., -4.); Z = (V((2.95, -.95, RH + .72)), V((.25, .02, RH + .72)), 55., 4.)
        seq = [(942, A), (956, A), (968, B), (977, B), (985, C), (999, E), (1007, L), (1023, L), (1036, a), (1046, a), (1053, H), (1062, H), (1084, J), (1108, Z), (1128, Z)]
        for (r0, x), (r1, y) in zip(seq, seq[1:]):
            if R <= r1: break
        u = K(R, (r0, 0.), (r1, 1.)); lo, tg = mix(x[0], y[0], u), mix(x[1], y[1], u); lo.y -= (.45 * math.sin(PI * u) if r0 in (1023, 1046) else 0)
        return lo, tg + sk(985, .03) + sk(1008) + sk(1020) + sk(1044, .07) + sk(1116, .07, .2), x[2] + (y[2] - x[2]) * u - ht(1008, 7) - ht(1020, 7) - ht(1044, 9, .3), x[3] + (y[3] - x[3]) * u
    def gain(s, F): return 1.4 * K(F + OFF, (1034, 1.), (1040, .70), (1048, .70), (1054, 1.))
    def finish(s, F, p, zp):
        R = F + OFF; s.look3(p, zp); T = lambda t: .010 + (R - t) * .011
        def sp(C, d, t, big=1., bl=1.): C, d = V(C), V(d); spray([(C + d * .22 + V((0, 0, .08)), tuple(d + V((0, -.15, .55))), int(520 * big), 9., .38, 0), (C + V((0, 0, .16)), tuple(d * .4 + V((0, -.2, 1))), int(240 * big), 5.5, .5, 0), (C, tuple(d * .7 + V((0, -.3, .35))), int(130 * big * bl), 6., .42, 1)], t)(p)
        if R < 966: W_ = V((-.80, -.10, RH + .04)); spray([(W_ + V((x, 0, .1)), (sx, -.25, 1.6), 620, 6.5, .36, 0) for x, sx in ((-.3, -.6), (.0, 0.), (.35, .6))], .012 + (R - 942) * .018, seed=9, mist=1.6)(p)      # the water he comes out of
        hd = lims(back(R)[0], 1, 1., -.10)[2]; [spray([(hd + V((.04, -.12, -.06)), (.1, -.2, -.2), 26, 1.2, .7, 0), (hd + V((.13, -.10, -.05)), (.3, -.2, -.2), 5, .9, .5, 1)], .02 + ((R + 3 * j) % 9) / 30, seed=int((R + 3 * j) // 9) * 3 + j, mist=0.)(p) for j in range(3) if R < 1040]
        if 984 <= R < 1000: sp(V((-.52, -.08, RH + 1.52)), (-1, 0, .2), T(984) + .01, .35, 0.)
        if 1009 <= R < 1030: sp(back(1008)[0]['nh'], (.8, -.3, .1), T(1008), .8)
        if 1021 <= R < 1040: sp(V(back(1020)[0]['fh']) + V((0, -.12, 0)), (.8, -.3, .1), T(1020), .8)
        if 1045 <= R < 1100: sp(pu.state(0.)[0]['nh'] + V((.12, 0, .05)), (1, 0, .25), min(.10, .010 + (R - 1044) * .010) + max(0, R - 1054) * .007, 1.3, 1.5)
        if R >= 1117: spray([(V((x, -.2, RH + .05)), (sx, -.3, .55), 220, 3.2, .5, 0) for x, sx in ((.9, -.6), (1.5, 0.), (1.95, .7))], .010 + (R - 1116) * .016, seed=4, mist=1.5)(p)
        if 1041 <= R <= 1044: ax.smear(p, [V(back(R - 1.3 + 1.3 * k / 12)[0]['nh']) for k in range(13)], (196, 14, 20), .075, .5)
# ---------- the bottom of the sea
LAND = 292; YS = -.50
def ypos(f): return YS * K(f, (262, 0.), (LAND, 1.)) * K(f, (520, 1.), (532, .6))
def sink2(f):
    """sink() to 263, then he comes to rest beside dad, in dad's own pose. 456 the heart stops, 516 the glove hits the ground, 528 up"""
    b, r, nh, fh = _sink(min(f, 263)); 
    if f <= 263: return b, r, nh, fh
    q = lambda *k: K(f, *k); u = q((263, 0.), (LAND, 1.)); b = {**b}; t = dict(lean=-88., nk=-3., tw=4., nth=90., nkn=10., fth=94., fkn=14., ntoe=20, ftoe=26); b = {k: b[k] + (t[k] - b[k]) * u for k in b}; r = V((r.x + (.06 - r.x) * u, 0, r.z + (RH + .13 - r.z) * q((258, 0.), (LAND, 1., 'o'))))
    up = q((527, 0.), (547, 1., 'i')); kn = q((516, 0.), (522, .10), (528, .16))
    if f >= 500: t = dict(lean=2., nk=-26., tw=8., nth=16., nkn=20., fth=-10., fkn=26., ntoe=50, ftoe=50); w = q((523, 0.), (533, 1.)); b = {k: b[k] + (t[k] - b[k]) * w for k in b}; r = V((r.x + .10 * w, 0, r.z + 3.1 * up + .55 * w * (1 - up)))
    _, n, hd = pu.tor(dict(x=r.x, y=0., z=r.z - RH, lean=b['lean'], nk=b['nk']), 1, 1.); a = n + V((.10, -.34, -.02 + .55 * (1 - q((270, 0.), (LAND + 10, 1.))))); a.z = max(a.z, RH + .11); c = n + V((.16, .30, -.03)); c.z = max(c.z, RH + .11); nh, fh = V(nh).lerp(a, u), V(fh).lerp(c, u)
    if f >= 500: p = q((516, 0.), (519, 1.), (522, 0., 'i')); nh = nh + V((0, 0, .26 * p)); w = q((524, 0.), (531, 1.)); nh, fh = nh.lerp(n + V((.12, -.20, .56)), w), fh.lerp(n + V((.04, .18, -.50)), w)
    return b, r, nh, fh
_sink = f3.sink; f3.sink = sink2
class Deep(Sea):
    def __init__(s, c): super().__init__(c); s.hd = V(s.dad.a.head.matrix_world.translation)
    def pose(s, f): b, r, nh, fh = sink2(f); y = ypos(f); return (s.h.pose(P(**b), (r.x, y), 0, rz=r.z, nh=tuple(nh + V((0, y, 0))), fh=tuple(fh + V((0, y, 0)))),)
    def frame(s, F): f = F + OFF - 408; J0 = s.pose(max(214, f - 1)); P0 = {k: V(v) for k, v in J0[0].items() if hasattr(v, '__len__') and len(v) == 3}; s.J = s.pose(f)[0]; s.ch.put(s.J, P0, .8, .02); return s.cam(f)
    def cam(s, f):
        if f < 400:
            lo, tg, fv, ro = Sea.cam(s, min(f, 263)); u = K(f, (258, 0.), (290, 1.)); v = K(f, (286, 0.), (323, 1., 'i')); sw = V((.02 * math.sin(f * .05), 0, .02 * math.sin(f * .07))); lo = mix(mix(lo, (-.05, -3.0, RH + 1.15), u), s.hd + V((0, -.36, .42)), v) + V((0, 0, .55 * math.sin(PI * v))) + sw * (1 - v); return lo, mix(mix(tg, (-.12, -.1, RH + .30), u), s.hd, K(f, (284, 0.), (306, 1.))), fv + 2 * v, ro + (0 - ro) * u - 26 * v
        if f < 500: u = K(f, (456, 0.), (480, 1.)); return V((-.10, -2.55 + .12 * u, RH + 1.95 - .05 * u)), V((-.14, -.12, RH + .10)), 50., -2. + 2 * u
        if f < 528: g = V(sink2(290)[2]) + V((0, YS, 0)); u = K(f, (516, 0.), (528, 1.)); return g + V((.55 - .10 * u, -1.55 + .15 * u, .30)), g + V((-.12, .1, .14)), 40., 6. - 4 * u
        h = V(s.J['head']); return V((.30, -1.65, max(RH + .10, h.z - 1.15))), h + V((0, 0, .25)), 72., 10. * math.sin(f * .6)
    def finish(s, F, p, zp):
        f = F + OFF - 408; water(p, zp, f, s.J); k = K(f, (296, 1.), (323, .62)) if f < 400 else K(f, (456, .80), (478, .34)) if f < 500 else K(f, (516, .30), (520, .42), (522, 1.05, 'i'), (528, 1.0)) if f < 528 else 1.18
        if k != 1: im = np.asarray(Image.open(p).convert('RGB'), np.float32); Image.fromarray(np.clip(im * k, 0, 255).astype(np.uint8)).save(p)
        if 522 <= f < 530: g = V(sink2(290)[2]) + V((0, YS, 0)); spray([(g + V((0, 0, -.05)), (0, -.2, .8), 200, 1.6, .9, 0)], .02 + (f - 522) * .02, seed=3, mist=1.4)(p)
# ---------- inside dad's head
SCR = (756, 780, 804, 828)
class Echo(hk.Dream):
    real = False
    def __init__(s, c):
        super().__init__(c); [swap(c, a, gloss(a + 'cl', q, .42, .02)) for a, q in (('momyBg', (.80, .78, .75)), ('momyFg', (.58, .57, .57)), ('boyBg', (.80, .78, .75)), ('boyFg', (.58, .57, .57)))]; s.hair = [o.data.materials[0] for o in (s.m.hair,)]; s.ba = []
        for o in c.objects:
            for sl in getattr(o, 'material_slots', []):
                if sl.material and sl.material.name.startswith('boy') and sl.material.use_nodes: s.ba.append(sl.material.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
        [setattr(o, 'hide_render', True) for o in c.objects if o.pass_index == 90 and o.type == 'MESH' and len(o.data.vertices) and (lambda p: -4.2 < p.x < -2.9 and -.6 < p.y < 1.5)(o.matrix_world @ (sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)))]; s.en = {o: o.data.energy for o in c.objects if o.type == 'LIGHT'}; s.warm = [(o, V(o.data.color)) for o in c.objects if o.type == 'LIGHT' and o.data.energy in (5200, 520, 160)]
        if s.real: [setattr(o.data, 'energy', o.data.energy * .42) for o, _ in s.warm]; light('SPOT', (-4.6, 1.5, 3.2), (-3.2, 0, 1.6), 700, (.42, .60, 1), .10, c, 36); [setattr(o, 'hide_render', True) for o in c.objects if o.type == 'MESH' and any(m and m.name.startswith('boy') for m in o.data.materials)]
    def pose(s, R):
        q = KE(R); b = s.F.body(.455); n = b['hd']; rc = q((756, .1), (790, 1.), (850, .9), (872, 0.)) if not s.real else 0.; tr = .006 * math.sin(R * 2.3)
        Jd = s.d.pose(P(lean=b['lean'], nk=b['nk'], nth=90, nkn=6, fth=126, fkn=86, ntoe=10, ftoe=20), (b['x'], 0), 0, rz=RH + b['z'], nh=tuple(n + V((.10 - .36 * rc, -.52 - .02 * rc, -.04 + .06 * rc + tr * rc))), fh=tuple(n + V((.42, .42, -.05))))
        sc = SCR if not s.real else (889, 906); y = max([math.exp(-(R - t) * .10) * min(1., (R - t + 4) / 4) if R >= t - 4 else 0. for t in sc]); r = math.sin(R * .5); bx, by = -2.88, -.34; bt = math.sin((R - 756) * PI / 6); sk = q((812, 0.), (842, 1., 'i')) if not s.real else 1.5
        J = s.b.pose(P(lean=16 + 9 * y, nk=-18 * y, **IDLE), (bx - .25 * sk, by), 0, rz=BZ - 1.1 * sk, nh=(-2.38 - .3 * sk, -.54, 1.09 + .13 * max(0, bt) - 1.0 * sk), fh=(-2.40 - .3 * sk, -.14, 1.09 + .13 * max(0, -bt) - 1.0 * sk), breath=0)
        t = q((816, 0.), (850, 1.)); mp = (-3.36 + .06 * y, .06 - .16 * t); yw = -.75
        if s.real: lu = q((885, 0.), (889, 1., 'l')); M = P(lean=10 + 20 * lu + 8 * y, nk=-6 - 16 * lu - 8 * y, **IDLE); Jm = s.m.pose(M, (mp[0] + .10 * lu, mp[1]), -.95, nh=tuple(V((-2.95, -.40, 1.45)).lerp(V((-2.50, -.42, 1.08)), lu)), fh=tuple(V((-3.0, .22, 1.45)).lerp(V((-2.50, .20, 1.08)), lu))); return Jd, J, Jm
        M = P(lean=8 + 14 * y, nk=-14 * y, **IDLE); Jm = s.m.pose(M, mp, yw, nh=(-3., -.2, 1.6), fh=(-3., .3, 1.6)); A = V(Jm['head']) + V((.12, -.10, -.14)); Jm = s.m.pose(M, mp, yw, nh=tuple(A + V((-.09, -.12, 0))), fh=tuple(A + V((.10, .10, 0)))); return Jd, J, Jm
    def cam(s, R):
        q = KE(R); e = q((756, 0.), (762, .10), (778, .14), (784, .36), (802, .40), (808, .62), (826, .66), (834, .92), (863, 1.)) if not s.real else .92 + .30 * q((886, 0.), (890, .55, 'o'), (923, 1.)); k = max([math.exp(-(R - t) * .25) if R >= t else 0. for t in (SCR if not s.real else (889, 906))]) * (.030 if not s.real else .050)
        lo = V((-.92 - .62 * e, -.32 - .10 * e + .05 * math.sin(R * .055), RH + .40 + .06 * e)); A = s.pose(R)[2]['head']; tg = V((-3.0, -.26, 1.36)).lerp(V((A[0], A[1] - .03, A[2] - .16)), min(1., e)); tg.z -= .16 * s.real; return lo, tg + V((0, k * math.sin(R * 2.4), k * math.cos(R * 2.9))), 46 - 5 * e + 9 * s.real, 9 * math.sin((R - 756) * .045) * (1 - min(1, e) * .8) - 3 * (1 - min(1, e))
    def frame(s, F):
        R = F + OFF; g = K(R, (812, 0.), (850, 1.)); al = K(R, (812, 1.), (842, 0.)); [setattr(a, 'default_value', al) for a in s.ba]
        for m in s.hair:
            i = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']; [m.node_tree.links.remove(l) for l in list(i.links)]; c_ = tuple(a + (b - a) * g for a, b in zip(YOUNG, GREY)); i.default_value = (*c_, 1)
        for o, c0 in s.warm: o.data.color = V(c0).lerp(V((.86, .92, 1.)), .85 * g); o.data.energy = s.en[o] * (.42 if s.real else 1 - .52 * g)
        J = s.pose(R); s.cd.put(J[0], J[0]); return s.cam(R)
    def finish(s, F, p, zp):
        R = F + OFF; far_(p, zp, 2.75 if R < 800 else 2.3, 3.6, .030 - .012 * s.real, .55); grade(p, 1.12, 1.0, .3)
        if s.real:
            standsoff(p, zp, R); grade(p, 1.08, 1.04, .35); hd = V(s.pose(R)[2]['head'])
            for t in (889, 906):
                if 0 < R - t < 20: spray([(hd + V((.20, -.05, -.08)), (1, -.1, .15), 90, 3.2, .5, 0)], .01 + (R - t) * .012, seed=t, mist=.5)(p)
            return
        a0 = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; dream(p, zp, K(R, (756, 50.), (780, 62.), (863, 74.))); a = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; cl = K(R, (776, 0.), (806, .28), (830, .55), (863, .80)); g = K(R, (812, 0.), (850, 1.)); a = a * (1 - cl) + a0 * cl; y = a.mean(2, keepdims=True); a = a * (1 - .55 * g) + .55 * g * y * np.array((.90, 1., 1.08))
        Hh, W = a.shape[:2]; yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32); dx, dy = xx - .52 * W, yy - .36 * Hh; d = np.hypot(dx, dy) + 1e-3; w = np.zeros_like(d)
        for t in SCR:
            u = R - t
            if 0 <= u < 16: rr_ = (.06 + .10 * u) * W; w += np.exp(-((d - rr_) / (.085 * W)) ** 2) * .055 * W * math.exp(-u * .16)      # the scream goes through the picture like a ring through water
        if w.max() > .1: a = a[np.clip(yy - dy / d * w, 0, Hh - 1).astype(int), np.clip(xx - dx / d * w, 0, W - 1).astype(int)] * (1 + (w / W * 5))[..., None]
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
class Real(Echo): real = True; air = dict(focus=60, blur=0, top=1., sat=1.05, gain=.80)
def standsoff(p, zp, R):
    """the hall behind her: cold haze, a deep row of lamps out of focus, dark heads in front of them. The wall itself is black"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.asarray(Image.fromarray(((z > 2.55) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 600)), np.float32)[..., None] / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H; rn = random.Random(5); sh = (R - 888) * .0006
    b = np.exp(-(((x - .80) / .55) ** 2 + ((y - .18) / .40) ** 2))[..., None] * np.array((.13, .18, .28)) + np.exp(-(((x - .1) / .5) ** 2 + ((y - .5) / .3) ** 2))[..., None] * np.array((.10, .07, .07)); L = Image.new('RGB', (W, H)); d = ImageDraw.Draw(L)
    for i in range(34): X, Y, q = (rn.random() * 1.2 - .1 - sh * (1 + i % 3)) * W, (.05 + .42 * rn.random()) * H, W * rn.uniform(.010, .034); c = rn.choice(((255, 214, 150), (190, 214, 255), (255, 236, 205))); k = rn.uniform(.18, .75); d.ellipse((X - q, Y - q, X + q, Y + q), fill=tuple(int(v * k) for v in c))
    b = b + np.asarray(L.filter(ImageFilter.GaussianBlur(W / 180)), np.float32) / 255 * .8; D_ = Image.new('L', (W, H)); d = ImageDraw.Draw(D_)
    for i in range(15): X, Y, q = (i / 14 * 1.15 - .08 - sh * 5) * W, (.47 + .05 * rn.random()) * H, W * rn.uniform(.045, .06); d.ellipse((X - q, Y - q, X + q, Y + q), fill=255); d.rounded_rectangle((X - q * 1.9, Y + q * 1.05, X + q * 1.9, H), q * 1.3, fill=255)
    s_ = np.asarray(D_.filter(ImageFilter.GaussianBlur(W / 55)), np.float32)[..., None] / 255; b = b * (1 - .82 * s_); Image.fromarray((np.clip(a * (1 - m) + (a * .5 + b) * m, 0, 1) * 255).astype(np.uint8)).save(p)
# ---------- quiet
class Hug(Tale):
    first = True; topv = False; giveaway = False
    def __init__(s, c):
        super().__init__(c); s.m = mom(c, True); swap(c, 'momoB', gloss('momoBc', (.80, .79, .77), .42, .02)); swap(c, 'momoF', gloss('momoFc', (.46, .46, .50), .42, .02)); L = [o for o in c.objects if o.type == 'LIGHT']; s.base = [(o, o.data.energy) for o in L]
        [setattr(o.data, 'energy', e * (.40 if e < 6000 else 1.)) for o, e in s.base]; s.w = light('SPOT', (-1.9, -2.6, RH + 2.6), (-.75, 0, RH + 1.1), 420, (1, .80, .56), .25, c, 34, .6)
        if s.giveaway: s.loose = Glove(c, RED_GLOVE, 'glson'); [setattr(o.material_slots[0], 'material', s.h.g['n'].f.material_slots[0].material) for o in (s.loose.f, s.loose.k)]; s.lace = Lace(c); [setattr(o, 'hide_render', True) for k in 'nf' for o in s.h.g[k].objs]; [setattr(s.h.a.hand[k], 'hide_render', False) for k in 'nf']
        if s.topv:
            n0 = set(c.objects); s.dad = Man(c, 'dad', DAD); _, m_, hd = lims(dict(x=-1.42, z=.86, lean=3., nk=6.), 1, 1.06, .02); s.dad.pose(P(lean=3, nk=6, nth=4, nkn=2, fth=-5, fkn=3), (-1.42, .02), .002, rz=RH + .86, nh=(-1.52, -.14, RH + .92), fh=(-1.02, .10, RH + 1.34))
            for o in set(c.objects) - n0: o.visible_camera = False
            [setattr(o.data, 'energy', 0.) for o, e in s.base]; s.w.data.energy = 5200; s.w.location = (-1.0, -4.4, RH + 5.6); s.w.data.spot_size = 34 * D; s.w.data.shadow_soft_size = .05; s.w.rotation_euler = (V((-1.0, .35, RH)) - s.w.location).to_track_quat('-Z', 'Y').to_euler()
    def tell(s, R):
        q = KE(R); _, g = back(1127); br = math.sin(R / 30 * 2.2)
        if s.giveaway: b = dict(x=-1.04, z=.82, lean=6. + .4 * br, nk=22., tw=0., y=-.10); _, n, hd = lims(b, 1, 1., -.10); G_ = s.glove(R); b.update(nh=V(G_) + V((-.05, -.035, .10)) + V((-.12, -.02, .05)) * q((1222, 0.), (1234, 1.)), fh=n + V((.10, .18, -.50)), nf=(-.92, 0.), ff=(-1.20, 0.)); return b, g
        im = math.exp(-max(0, R - 1134) * .16) * (R >= 1134); a = q((1150, 0.), (1168, 1.)); b = dict(x=-.92 - .05 * im, z=.80 - .02 * a, lean=14. - 12 * im - 3 * a + .5 * br, nk=12. + 10 * a, tw=0., y=-.19, nf=(-.82, 0.), ff=(-1.04, 0.)); _, n, hd = lims(b, 1, 1., -.19); m = V((-.56, .03, n.z)); b['nh'] = mix(n + V((-.01, -.18, -.50)), V((m.x + .10, -.20, n.z - .22)), a); b['fh'] = mix(n + V((.05, .20, -.50)), V((m.x + .13, .16, n.z - .10)), a); return b, g
    def glove(s, R): u = K(R, (1222, 0.), (1240, 1.)); return V((-.70 + .16 * u, -.24 + .04 * u, RH + 1.00 + .10 * u + .003 * math.sin(R * 1.9)))
    def frame(s, F):
        R = F + OFF; cam = super().frame(F); q = KE(R); br = math.sin(R / 30 * 2.2 + 1)
        if s.giveaway:
            G_ = s.glove(R); s.loose.put(tuple(G_), tuple(G_ + V((.03, .0, .30))), side=(0, -1, 0)); s.lace.put(tuple(G_), tuple(G_ + V((.03, 0, .30)))); u = q((1204, 0.), (1218, 1.)); sg = q((1224, 0.), (1244, 1.))
            s.m.pose(P(lean=6 + .4 * br, nk=16 + 14 * sg, nth=4, nkn=3, fth=-6, fkn=4), (-.36, -.04), PI - .002, nh=tuple(V((-.52, -.24, RH + .72)).lerp(G_ + V((.075, -.075, -.075)), u)), fh=tuple(V((-.50, .10, RH + .72)).lerp(G_ + V((.06, .085, -.06)), u)), rz=RH + .82); return cam
        u = q((1128, 0.), (1134, 1., 'l')); h = s.Jh; n = V(h['neck']); x = -.20 - .37 * u; s.m.pose(P(lean=16 - 6 * u + .5 * br, nk=4 + 16 * q((1134, 0.), (1150, 1.)), nth=16 - 10 * u, nkn=8, fth=-22 + 14 * u, fkn=8), (x, .08), PI - .002, rz=RH + .82, nh=tuple(V((x - .40, -.22, RH + 1.32)).lerp(V((n.x - .11, -.30, n.z - .24)), u)), fh=tuple(V((x - .42, .18, RH + 1.36)).lerp(V((n.x - .13, .04, n.z - .06)), u))); return cam
    def eye(s, R):
        q = KE(R)
        if s.topv: u = q((1248, 0.), (1313, 1.)); return V((-.98, -.65 - .1 * u, RH + 4.3 + .6 * u)), V((-.98, .62, RH)), 46., -5. + 5 * u
        if s.giveaway: u = q((1200, 0.), (1247, 1.)); return V((-.72 + .05 * u, -2.75 + .22 * u, RH + 1.22)), V((-.70 + .03 * u, 0, RH + 1.17)), 37., 2. - 2 * u
        u = q((1128, 0.), (1199, 1.)); k = .035 * math.exp(-max(0, R - 1134) * .3) * (R >= 1134); return V((-1.15 + .50 * u, -2.75 + .55 * u, RH + .86 + .22 * u)), V((-.70, 0, RH + 1.06 + .18 * u + k * math.cos(R * 2.9))), 47. - 5 * u, -4. + 4 * u
    def gain(s, F): return .95 if s.topv else 1.10
    def finish(s, F, p, zp):
        R = F + OFF; z = (7., 8.) if s.topv else (3.5, 4.6); far_(p, zp, *z, .016, .35); [q(p) for q in s.A['post']] if not s.topv else 0; grade(p, 1.16, 1.06, .36); clouds(p, zp, k=.30) if not s.topv else 0; warmth(p, .16)
class Give(Hug): giveaway = True
class Top(Hug): topv = True
SHOTS = dict(turn1=(Turn, 448 - OFF, 464 - OFF), turn2=(Turn, 494 - OFF, 514 - OFF), link=(Link, 540 - OFF, 576 - OFF), back=(Back, 942 - OFF, 1128 - OFF), deep=(Deep, 672 - OFF, 732 - OFF), dark=(Deep, 864 - OFF, 888 - OFF), wake=(Deep, 924 - OFF, 948 - OFF), echo=(Echo, 756 - OFF, 864 - OFF), real=(Real, 888 - OFF, 924 - OFF),
             hug=(Hug, 1128 - OFF, 1200 - OFF), give=(Give, 1200 - OFF, 1248 - OFF), top=(Top, 1248 - OFF, 1314 - OFF))
hk.SHOTS = SHOTS = {n: (part2.fresh(C), a, b) for n, (C, a, b) in SHOTS.items()}; hk.END = END
def joins():
    """the whole fight frame by frame, across every cut: does each move start where the last one ended? Nothing is rendered"""
    vec = lambda b, sg, sc: dict(zip(('hip', 'neck', 'head'), lims(b, sg, sc, b['y']))) | {'nh': V(b['nh']), 'fh': V(b['fh']), 'nf': V((b['nf'][0], b['y'], RH + b['nf'][1])), 'ff': V((b['ff'][0], b['y'], RH + b['ff'][1]))}
    seg = lambda p, a, b: (p - (a + (b - a) * max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared))))).length
    def st_(R):
        if R < 540: return f3.state3(old(R - 384))
        if R < 576: return link(R)
        if R < 630: a = warp(KT, R - 576); return None
        return back(R) if 942 <= R < 1128 else None
    prev = None; n = 0; fast = [(384, 392), (415, 430), (470, 520), (545, 552), (565, 577), (976, 986), (1001, 1024), (1036, 1052), (1096, 1112)]
    for R in range(384, 1128):
        s_ = st_(R)
        if s_ is None: prev = None; continue
        A, B = vec(s_[0], 1, 1.), vec(s_[1], -1, GSC); out = []; F_ = any(a <= R <= b for a, b in fast)
        for w, X, Y, rh, sc in (('son', A, B, .155 * GSC, 1.), ('giant', B, A, .155, GSC)):
            if prev: out += ['%s %s %s %.2f' % ('JOIN' if R in (456, 504, 540) else 'POP', w, k, (X[k] - prev[w][k]).length) for k in X if (X[k] - prev[w][k]).length > (.40 if F_ and k in ('nh', 'fh') else .20 if F_ else .14) * sc]
            for q in ('nh', 'fh'):
                d = (Y['head'] - X[q]).length - rh - .075 * sc; d < -.04 and out.append('IN %s %s in head %.2f' % (w, q, d)); d = (X['head'] - X[q]).length - .155 * sc - .075 * sc; d < -.05 and out.append('OWN %s %s %.2f' % (w, q, d)); X[q].z < RH + .06 * sc and out.append('FLOOR %s %s' % (w, q))
            d = seg(X['head'], Y['hip'], Y['neck']) - rh / 1. * 0 - .155 * sc - (.26 if w == 'son' else .14); d < -.04 and out.append('BODY %s head %.2f' % (w, d))
        prev = dict(son=A, giant=B); n += len(out); out and print(R, '; '.join(out))
    print('findings', n)
if __name__ == '__main__': joins() if sys.argv[1] == 'joins' else hk.main()
