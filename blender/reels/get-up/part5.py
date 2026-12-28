"""GET UP! rough v3 (28 Dec, Anisagi: "he's just coughing there, he didn't even punch him when the beat drops", "the last hit ... should feel like he actually crushed his ribs"). Everything from R 1020 on; before that part4.py stands.
R <= 1083 part4's take (r = R - 60). The song drops on the FIRST RIB PUNCH, R 1068.
crush  1083-1134 he loads from the floor, 1104 the glove sinks into the ribs, the giant folds round it, his bones show for 6 frames and break, his feet leave the canvas, everything hangs
jaw    contact 1140 (rj = R - 96: 1044), he lands 1188 (rj 1092), the ring shakes
after  rp = R - 72 (1116 = landed): mom's climb, run, catch of part4
weep   1248-1433: dad bends down, his head on theirs; the camera goes round the three
python part5.py OUT draft|full i/n|i/nc [files]      (files: back R - 400, weep R + 1600)"""
import sys
_a = sys.argv[1:]; import part4 as p4
from part4 import *
import part3 as p3, bpy
TH4 = p4.TH; TH = 1248; END5 = 1434; HIT, JAW, LAND_ = 1104, 1140, 1188
# ---------- the giant does not wait: he beats his gloves together, rolls his neck, then loads
_g0 = p3.back
def threat(r, g):
    q = KE(r); w = q((960, 0.), (964, 1.), (972, 1.), (977, 0.))
    if w <= 0: return g
    g = dict(g); b = abs(math.sin((r - 960) / 5 * PI)) if r < 971 else 0.; g['nk'] += w * 11 * math.sin((r - 958) * .42); g['lean'] += w * (4 * math.sin((r - 958) * .55) + 4 * (1 - b)); g['z'] -= w * .035 * b; _, n, _ = lims(g, -1, GSC, g['y']); m = n + V((-.44, 0, -.22)); u = q((960, 0.), (963, 1.), (971, 1.), (977, 0.)); d = .13 + .24 * b; g['nh'] = mix(V(g['nh']), m + V((0, -d - .02, .05 * b)), u); g['fh'] = mix(V(g['fh']), m + V((0, d + .02, .05 * b)), u); return g
# ---------- crush
def crush(R):
    q = KE(R); h0, g0 = _g0(1023); y = q((1083, .15), (1104, .20), (1112, .30), (1126, .30), (1136, .15)); sw = K(R, (1112, 0.), (1126, 1.))      # sw: they hang in the air
    g = dict(y=y, x=q((1083, .58), (1095, .60), (1103, .56), (1106, .52, 'o'), (1113, .47), (1126, .50), (1132, .66)), z=q((1083, 1.00), (1096, 1.03), (1103, 1.02), (1106, 1.09, 'o'), (1115, 1.30, 'o'), (1121, 1.30), (1129, 1.0, 'i'), (1132, .94)), lean=q((1083, 41.8), (1094, 24.), (1103, 26.), (1106, 52., 'o'), (1114, 72., 'o'), (1126, 64.), (1134, 40.)), nk=q((1083, -9.9), (1092, -30.), (1103, -22.), (1105, -38., 'o'), (1110, 18.), (1116, 34.), (1126, 26.), (1134, 0.)), tw=q((1083, -22.9), (1096, -8.), (1103, -10.), (1107, 20., 'o'), (1126, 12.), (1134, -30.)))
    up = q((1104, 0.), (1114, 1., 'o'), (1120, 1.), (1129, 0., 'i')); g['nf'] = (mix(V((.17, 0, 0)), V((.62, 0, 0)), up).x + .08 * sw * up, .27 * up); g['ff'] = (1.03 + .12 * up, .20 * up + .05 * sw * up); _, n, hd = lims(g, -1, GSC, y); gh = lims(g, -1, GSC, y)[0]
    hug = q((1083, 0.), (1094, 1.), (1103, .8)); fall = q((1104, 0.), (1113, 1., 'o')); g['nh'] = mix(mix(V(g0['nh']), n + V((.42, -.46, -.36)), hug), n + V((.26 + .22 * sw, -.46, .52 - .34 * sw)), fall); g['fh'] = mix(mix(V(g0['fh']), n + V((-.34, .34, -.10)), hug), n + V((-.42, .40, -.62 - .06 * sw)), fall)
    h = dict(y=-.10, x=q((1083, -.75), (1096, -.88), (1101, -.80), (1104, -.58, 'i'), (1112, -.46), (1126, -.48), (1134, -.90)), z=q((1083, .76), (1095, .54), (1100, .53), (1104, .70, 'i'), (1112, .90, 'o'), (1122, .92), (1134, .70)), lean=q((1083, 22.), (1095, 40.), (1101, 40.), (1104, 24., 'i'), (1112, 10., 'o'), (1126, 10.), (1134, 24.)), nk=q((1083, -18.), (1095, -30.), (1104, -20.), (1112, -26.), (1126, -20.), (1134, -14.)), tw=q((1083, -60.), (1096, -86.), (1101, -88.), (1104, 48., 'i'), (1110, 66., 'o'), (1126, 60.), (1134, -60.)), ntoe=-26 * q((1100, 0.), (1105, 1.), (1122, 1.), (1132, 0.)))
    st = q((1088, 0.), (1096, 1.)); s2 = q((1100, 0.), (1105, 1.)); h['nf'] = (-1.21 - .06 * st + .16 * s2, .05 * math.sin(PI * st) + .04 * math.sin(PI * s2)); h['ff'] = (-.39 + .16 * s2, .06 * math.sin(PI * s2)); _, m, d = lims(h, 1, 1., -.10)
    C = mix(gh, n, .56) + V((-.235 + .09 * q((1104, 0.), (1108, 1., 'o')), -.21 - .85 * (y - .15), -.06)); lo = m + V((-.34, -.22, -.46)); bk0 = V(h0['nh']); h['nh'] = mix(mix(bk0, lo, q((1083, 0.), (1096, 1.))), C, q((1100, 0.), (1104, 1., 'i'))) if R <= 1118 else mix(C, m + V((-.40, -.24, -.30)), q((1119, 0.), (1131, 1.)))
    h['fh'] = mix(V(h0['fh']), m + V((.26, .16, .10)), q((1083, 0.), (1093, 1.))); h['hit'] = None; return h, g
AJ5 = [(1024, -.60), (1036, -.167), (1044, 0.), (1047, .012), (1049, .080), (1054, .170), (1066, .300), (1079, .470), (1092, .800)]
def jaw5(R):
    """part3's jaw with a harder fall: lifted off his feet, over backwards, 1.6 s instead of 2.4"""
    a = warp(AJ5, R); h, g = pu.state(min(a, .47)); h, g = dict(h), dict(g); g.update(p3.bigx(a)); g['y'] = .15; q = KE(R); up = q((1047, 0.), (1058, 1., 'o'), (1064, 1.), (1078, 0.)); g['z'] += .17 * up; g['nf'] = (g['nf'][0], g['nf'][1] + .22 * up); g['ff'] = (g['ff'][0], g['ff'][1] + .15 * up)
    bo = K(R, (1092, 0.), (1096, 1., 'o')) * K(R, (1096, 1.), (1102, 0., 'i')); b2 = K(R, (1102, 0.), (1105, 1.)) * K(R, (1105, 1.), (1109, 0.)); g['z'] += .11 * bo + .03 * b2; g['lean'] += 7 * bo; g['nk'] += 16 * bo; g['nf'] = (g['nf'][0], g['nf'][1] + .10 * bo); g['ff'] = (g['ff'][0], g['ff'][1] + .07 * bo)
    _, n, hd = lims(g, -1, GSC, .15); e = K(a, (.40, 0.), (.80, 1.)); fly = V((0, 0, .16 * bo)); g['nh'] = V(g['nh']).lerp(V((n.x + .10, -.62, max(RH + .13, n.z - .05))) + fly, e); g['fh'] = V(g['fh']).lerp(V((n.x + .02, .80, max(RH + .13, n.z))) + fly * .8, e); w = K(R, (1040, 1.), (1052, 0.)); g['fh'] = V(g['fh']).lerp(n + V((-.26, .22, -.52)), w); w = K(R, (1062, 0.), (1086, 1.))
    if w > 0: st = K(R, (1074, 0.), (1086, 1.)); t = dict(x=-.90, z=.80, lean=15., nk=14., tw=0., y=-.10, nf=(-.80 - .02 * st, .05 * math.sin(PI * st)), ff=(-1.02, .05 * math.sin(PI * w)), ntoe=0.); _, m, _ = lims(t, 1, 1., -.10); t['nh'] = m + V((-.01, -.20, -.50)); t['fh'] = m + V((.05, .20, -.50)); h = mst(h, t, w)
    return h, g
def fight(R):
    if R <= 1083: h, g = _g0(R - 60); return h, threat(R - 60, g)
    if R < 1122: return crush(R)
    a, b = crush(min(R, 1136)) if R < 1136 else None, jaw5(R - 96)
    if a: u = K(R, (1120, 0.), (1136, 1.)); return mst(a[0], b[0], u), mst(a[1], b[1], u)
    return b
def wine(m_, k):
    """one wine red dress all the way through: the ring lamps made it shout pink"""
    done = set(); g = (m_.skirt, m_.tee, m_.trunk, m_.pel, m_.slv, m_.sho)
    def walk(o):
        if isinstance(o, dict): o = list(o.values())
        if isinstance(o, (list, tuple)): [walk(x) for x in o]; return
        if hasattr(o, 't') and hasattr(o, 'b') and not hasattr(o, 'material_slots'): walk(o.t); walk(o.b); return
        for sl in getattr(o, 'material_slots', []) or []:
            m = sl.material; n = m and m.node_tree.nodes.get('Principled BSDF')
            if not n or m.name in done or m.name.endswith('Bc'): continue
            for i in ('Base Color', 'Emission Color'): b = n.inputs[i]; c = tuple(b.default_value)[:3]; c[0] > 3 * c[1] and c[0] > c[2] and setattr(b, 'default_value', (*[v * k for v in c], 1.))
            done.add(m.name)
    walk(g); print('dress', done)
class Back5(Back4):
    hits = (1068, 1080, HIT, JAW, LAND_)
    def __init__(s, c):
        super().__init__(c); wine(s.m, .22)
    def tell(s, R):
        if R < 1020: return _g0(960)
        rp = R - 72; h, g = fight(R); return (fin(rp), g) if rp > 1112 else (h, g)
    def frame(s, F):
        R = F + OFF; rp = R - 72; cam = Back.frame(s, F); on = rp >= 1088; [setattr(o, 'hide_render', not on) for o in s.m.objs]; [setattr(q, 'hide_render', not on) for L in s.ropes for q in L.t + L.b]
        if on:
            s.rope(191); w = K(rp, (1097, 0.), (1105, 1.), (1113, 1.), (1120, 0.)); wb = .03 * math.exp(-max(0, rp - 1118) * .10) * math.sin(rp * 1.2) * (rp > 1112); t = R - LAND_; wh = .15 * math.exp(-t * .10) * math.sin(t * .95 + .5) if t >= 0 else 0.      # the whole ring jumps when he lands
            for k, (L, z) in enumerate(zip(s.ropes, (.42, .82, 1.22))): L.put([V((-2.19, -1.39, RH + z))] + [V((-2.05 + .5 * wh * math.sin(PI * i / 24) * (-1) ** k, y, RH + z + (-.20, .30, .06)[k] * w * max(0, 1 - abs(y - p4.Y0) / (.9 if k else 1.1)) + (wb + wh * (1, .8, 1.2)[k]) * math.sin(PI * i / 24) + .4 * wh * math.sin(3 * PI * i / 24))) for i in range(25) for y in (-1.35 + 3.70 * i / 24,)] + [V((-2.19, 2.48, RH + z))], .023)
            p, root, yaw, z, nh, fh = mompose(max(1092, rp)); s.m.pose(p, root, yaw, rz=RH + z, nh=tuple(nh), fh=tuple(fh))
        return cam
    def eye(s, R):
        if R <= 1083: return Back.eye(s, R - 60)
        sk = lambda t, a=.05, d=.3: V((a * math.exp(-(R - t) * d) * math.sin(R * 2.4), 0, a * math.exp(-(R - t) * d) * math.cos(R * 2.9))) if R >= t else V((0, 0, 0)); ht = lambda t, a=9, d=.2: a * math.exp(-(R - t) * d) if R >= t else 0.; rj = R - 96; rp = R - 72
        L = (V((-.55, -2.25, RH + .16)), V((-.26, 0, RH + 1.08)), 60., -13.); L = tuple(Back.eye(s, 1023)); g = fight(R)[1]; gd = lims(g, -1, GSC, g['y'])[2]
        LO = (V((-1.30, -1.72, RH + .30)), V((-.42, 0, RH + .98)), 54., -10.)      # down with him: the glove he pulls from the floor
        C0 = (V((-.50, -1.95, RH + .70)), V((-.04, .05, RH + 1.24)), 52., -6.); C1 = (V((.30, -2.95, RH + .20)), V((.10, .10, RH + 1.02)), 56., 6.)      # beside the glove; round them while they hang
        a = t2.ridecam(384 - (1044 - rj) * 1.6); H = (V((-1.32, -2.45, RH + .40)), V((-.05, 0, RH + 1.52)), 56., 9.); J = (V((-.35, -2.75, RH + .22)), V((gd.x - .50, 0, max(RH + .62, gd.z - .40))), 58., -6.); Z = (V((2.95, -.95, RH + .72)), V((.25, .02, RH + .72)), 55., 4.)
        seq = [(1083, L), (1098, LO), (1104, C0), (1109, C0), (1117, C1), (1126, C1), (1133, a), (1142, a), (1148, H), (1156, H), (1168, J), (1181, Z), (1250, Z)]
        for (r0, x), (r1, y) in zip(seq, seq[1:]):
            if R <= r1: break
        u = K(R, (r0, 0.), (r1, 1.)); lo, tg = mix(V(x[0]), V(y[0]), u), mix(V(x[1]), V(y[1]), u); lo.y -= (.40 * math.sin(PI * u) if r0 in (1126, 1142) else 0); fv, ro = x[2] + (y[2] - x[2]) * u, x[3] + (y[3] - x[3]) * u
        tg = tg + sk(HIT, .10, .22) + sk(JAW, .09, .22) + sk(LAND_, .13, .13); fv -= ht(HIT, 11, .16) + ht(JAW, 11, .25) + ht(LAND_, 6, .2); ro += 5 * math.exp(-(R - LAND_) * .16) * math.sin((R - LAND_) * 1.1) if R >= LAND_ else 0
        if rp > 1112: u = K(rp, (1124, 0.), (1175, 1.)); lo = mix(lo, V((1.35, -1.30, RH + .82)), u); tg = mix(tg, V((-.72, .10, RH + .84)), K(rp, (1118, 0.), (1160, 1.))); fv -= 9 * u; ro *= 1 - u
        return lo, tg, fv, ro
    def gain(s, F): R = F + OFF; return 1.4 * K(R - 96 if R > 1083 else 0, (1034, 1.), (1040, .70), (1048, .70), (1054, 1.)) * (1 - .30 * K(R, (1096, 0.), (1104, 1.), (1112, 1.), (1124, 0.)))
    def finish(s, F, p, zp):
        R = F + OFF
        if R <= 1083: return Back.finish(s, F - 60, p, zp)
        s.look3(p, zp)
        def sp(C, d, t, big=1., bl=1.): C, d = V(C), V(d); spray([(C + d * .22 + V((0, 0, .08)), tuple(d + V((0, -.15, .55))), int(520 * big), 9., .38, 0), (C + V((0, 0, .16)), tuple(d * .4 + V((0, -.2, 1))), int(240 * big), 5.5, .5, 0), (C, tuple(d * .7 + V((0, -.3, .35))), int(130 * big * bl), 6., .42, 1)], t)(p)
        if R <= 1100: sp(V(_g0(1020)[0]['fh']) + V((0, -.12, 0)), (.8, -.3, .1), .010 + (R - 1080) * .011, .8)
        if HIT < R < 1136: t = .010 + min(R - HIT, 8) * .011 + max(0, R - HIT - 8) * .004; C_ = V(crush(HIT)[0]['nh']) + V((.10, -.06, .02)); sp(C_, (.9, -.5, .3), t, 1.5, 1.); md = lims(crush(HIT)[1], -1, GSC, .2)[2]; spray([(md + V((-.22, -.16, -.10)), (-1., -.35, -.1), 170, 5., .45, 1), (md + V((-.22, -.16, -.10)), (-1., -.3, .1), 130, 5.5, .4, 0)], t)(p)      # it comes out of his mouth
        rj = R - 96
        if JAW < R < 1200: sp(pu.state(0.)[0]['nh'] + V((.12, 0, .05)), (1, 0, .25), min(.10, .010 + (R - JAW) * .010) + max(0, R - JAW - 10) * .007, 1.6, 1.8)
        if JAW - 3 <= R <= JAW: ax.smear(p, [V(jaw5(rj - 1.3 + 1.3 * k / 12)[0]['nh']) for k in range(13)], (196, 14, 20), .075, .5)
        if HIT - 3 <= R <= HIT: ax.smear(p, [V(crush(R - 1.3 + 1.3 * k / 12)[0]['nh']) for k in range(13)], (196, 14, 20), .075, .5)
        if R >= LAND_: t = .012 + (R - LAND_) * .016; spray([(V((x, -.2, RH + .05)), (sx, -.3, .75), 420, 4.6, .5, 0) for x, sx in ((.7, -.7), (1.3, 0.), (1.95, .7))] + [(V((x, y, RH + .03)), (0, 0, 1.), 90, 2.4, .35, 0) for x in (-1.2, -.5, .2) for y in (-.6, .5)], t, seed=4, mist=1.5)(p); dust(p, R - LAND_)
        if HIT < R <= HIT + 7: xray(p, s, R)
def dust(p, t):
    """what lay on the canvas jumps up under him, a ring of it runs outwards"""
    if t > 40: return
    im = Image.open(p).convert('RGB'); W, H = im.size; r = random.Random(3); L = Image.new('L', (W // 2, H // 2)); d = ImageDraw.Draw(L); g = 1 - math.exp(-t * .16)
    for i in range(70):
        th = r.uniform(0, 2 * PI); v = r.uniform(.5, 1.); P_ = V((1.25 + math.cos(th) * (.45 + 1.5 * g * v), math.sin(th) * (.3 + 1.3 * g * v), RH + .03 + .32 * g * r.random())); x, y = proj(P_); x1, _ = proj(P_ + V((0, .10 + .16 * g, 0))); q = min(abs(x1 - x) * W / 2 + W * .01, W * .16)
        if -.3 < x < 1.3 and -.3 < y < 1.3: d.ellipse((x * W / 2 - q, y * H / 2 - q * .55, x * W / 2 + q, y * H / 2 + q * .55), fill=int(60 + 70 * r.random()))
    m = np.asarray(L.filter(ImageFilter.GaussianBlur(W * .012)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255 * math.exp(-t * .075) * .95; a = np.asarray(im, np.float32) / 255; a = a * (1 - m * .55) + m * np.array((.60, .58, .60)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def xray(p, s, R):
    """six frames: the light goes through him. Spine, cage, and the ribs under the glove snap inwards"""
    t = R - HIT; im = Image.open(p).convert('RGB'); W, H = im.size; g = s.Jg; hip, nk, hd = V(g['hip']), V(g['neck']), V(g['head']); ax_ = (nk - hip); Ln = ax_.length; up = ax_ / Ln; side = V((0, 1, 0)); fr = up.cross(side).normalized(); fr = fr if fr.x < 0 else -fr; gl = V(s.Jh['nh']) + V((.10, .05, 0)); S2 = 2; L = Image.new('L', (W * S2, H * S2)); d = ImageDraw.Draw(L); bend = lambda u: hip + up * (Ln * u) - fr * .10 * math.sin(PI * u)
    pr = lambda q: (lambda x, y: (x * W * S2, y * H * S2))(*proj(q)); px = abs(pr(hip + V((0, 0, .1)))[1] - pr(hip)[1]) / .1      # pixels a metre
    def bone(A, B, w, f=235):
        a, b = pr(A), pr(B); q = w * px; d.line((a, b), fill=f, width=max(2, int(q))); [d.ellipse((c[0] - q * .72, c[1] - q * .72, c[0] + q * .72, c[1] + q * .72), fill=f) for c in (a, b)]
    for i in range(15): u = .04 + .062 * i; c = bend(u); bone(c - side * .012 - up * .012, c + side * .012 + up * .012, .027, 215)
    r = random.Random(5); br = K(t, (1, 0.), (3, 1.)); sh = []
    for i in range(8):
        u = .40 + .075 * i; R1 = (.19, .24, .27, .28, .27, .25, .21, .15)[i]
        for sd in (1, -1):
            P_ = [bend(u) + side * (sd * R1 * 1.05 * math.sin(th)) + fr * (R1 * (.32 - math.cos(th))) - up * (.07 * th / PI) for th in [PI * k / 12 for k in range(12)]]; f = 105 if sd > 0 else 255; Q = []
            for k, a in enumerate(P_):
                e = a - gl; dd = e.length; w = br * max(0, 1 - dd / .34); Q.append(a + V((.13 * w, .03 * w, .02 * w * math.sin(i * 2.1 + k))))
            for k in range(11):
                w = br * max(0, 1 - (P_[k] - gl).length / .30)
                if sd < 0 and w > .25 and (i + k) % 3 == 0: sh.append((Q[k], Q[k + 1])); continue      # here it is broken
                bone(Q[k], Q[k + 1], .013, f)
    for (a, b) in sh:
        for _ in range(3): v = V((r.uniform(.2, 1.2), r.uniform(-.8, .2), r.uniform(-.8, .8))) * (.045 * t); a1 = a + v; dr = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.012, .035); bone(a1 - dr, a1 + dr, .012, 255)
    J = s.Jh; bone(V(J['ns']), V(J['ne']), .026, 235); bone(V(J['ne']) + V((0, 0, .012)), V(J['nh']) + V((0, 0, .012)), .018, 235); bone(V(J['ne']) - V((0, 0, .014)), V(J['nh']) - V((0, 0, .014)), .016, 235); [bone(V(J['nh']) + V((.02, 0, .045 - .03 * k)), V(J['nh']) + V((.105, 0, .055 - .036 * k)), .020, 255) for k in range(4)]
    if t <= 4:      # the crack runs out from the knuckles
        c = pr(gl)
        for i in range(11):
            th = i * 2 * PI / 11 + r.uniform(-.2, .2); x, y = c; ln = r.uniform(.07, .16) * W * S2
            for k in range(4): x1, y1 = x + math.cos(th + r.uniform(-.5, .5)) * ln / 3, y + math.sin(th + r.uniform(-.5, .5)) * ln / 3; d.line((x, y, x1, y1), fill=255, width=max(1, int((4 - k) * W * S2 / 700))); x, y = x1, y1
    m = np.asarray(L.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255; f = lambda q: np.asarray(L.resize((W, H)).filter(ImageFilter.GaussianBlur(q * W)), np.float32)[..., None] / 255; a = np.asarray(im, np.float32) / 255; k = K(R, (HIT + 1, 1.), (HIT + 5, 1.), (HIT + 7, .35)); lum = a.mean(-1, keepdims=True); X = lum ** .8 * np.array((.10, .22, .34)) + np.array((.004, .012, .026)); X = X + m * np.array((.88, .97, 1.)) + f(.005) * np.array((.18, .45, .65)) * .7 + f(.03) * np.array((.06, .24, .42)) * .9
    if t == 1: X = X * .8 + .24
    a = a * (1 - k) + X * k; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
# ---------- weep
p4.TH = TH; p4.IN0, p4.IN1, p4.OUT0, p4.OUT1, p4.FA0, p4.FA1 = 60, 92, 126, 166, 168, 185; p4.SOBS = (0, 34, 66, 98, 128, 156)
def dadw(R): return K(R, (TH + 66, 0.), (TH + 108, 1.))
class Weep5(Weep):
    def __init__(s, c): super().__init__(c); wine(s.m, .50)
    tears = staticmethod(lambda R: K(R, (TH - 10, .25), (TH + 36, 1.)))
    def dadpose(s, R):      # he bends down over them, his head comes to rest on his son's
        br = math.sin(R / 30 * 1.7); a = dadw(R); h = crying(R); sh = lims(h, 1, 1., -.10)[2]; x = sh.x - .10; l0, l1 = 8., 33.; ln = l0 + (l1 - l0) * a + .5 * br; y = .50 - .04 * a; z = .84 - .07 * a; o_ = 1 - a
        return s.dad.pose(P(lean=ln, nk=12 + 30 * a, nth=12 + 6 * a, nkn=20 + 6 * a, fth=4 + 6 * a, fkn=14 + 8 * a), (x, y), -PI / 2, rz=RH + z, nh=(sh.x - .34 - .20 * o_, -.20 + .32 * o_, RH + .80 + .34 * o_ + .006 * br), fh=(sh.x + .24 + .18 * o_, -.20 + .32 * o_, RH + .72 + .38 * o_ + .006 * br))
    def eye(s, R):      # round the three, never still
        u = K(R, (TH, 0.), (TH + 40, 1.)); v = K(R, (TH + 48, 0.), (TH + 92, 1.)); c = u * (1 - v); th = (-14 + 62 * K(R, (TH - 6, 0.), (TH + 190, 1., 'l')) - 90 - 6) * D; d = 2.28 - .55 * c + .30 * v; T_ = V((-.68 + .10 * c, 0, RH + .87 + .05 * c + .14 * v)); return V((T_.x + math.cos(th) * d, math.sin(th) * d, RH + .84 + .08 * c + .20 * v)), T_, 45. - 1.5 * K(R, (TH, 0.), (TH + 185, 1.)), -3. + 4 * K(R, (TH, 0.), (TH + 185, 1.))
BASE = dict(weep=(2000, 400))
SHOTS = dict(back=(Back5, 1020, TH), weep=(Weep5, TH, END5)); fno = lambda n, R: R - BASE[n][1] + BASE[n][0] if n in BASE else R - OFF
hk.SHOTS = SHOTS = {n: (part2.fresh(hurt(C, n, *BASE.get(n, (0, OFF)))), fno(n, a), fno(n, b)) for n, (C, a, b) in SHOTS.items()}; hk.END = 3100
if __name__ == '__main__': sys.argv = sys.argv[:1] + _a; hk.main()
