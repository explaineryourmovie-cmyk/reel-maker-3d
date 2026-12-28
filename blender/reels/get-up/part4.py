"""GET UP! rough v2 (28 Dec, Anisagi: "no blood in his head, no torn clothes, like he came to party", "it doesn't feel like he gets up from something crazy", "mom teleported", "dad should be in the frame, but dead").
Reel frames R; files are numbered R-400 like part3.py. Up to R 947 the old clock. rise 942-1019 is new, then everything of part3's back() comes 60 frames (5 beats) later: its own clock is r = R - 60.
hurt()   every fighter carries wounds that only get worse: hurt_son(R), hurt_giant(R). Cut, blood running down the head, swelling, torn and bloody shirt. Painted in the head's own directions, so nothing swims
rise     out of the water, a gasp, he slips, blood drips, he drags himself up on his own knee. He stands exactly on the drop (R 1020)
back     as before; mom climbs through the ropes behind him while the giant falls, runs, his knees give in, she catches him (to R 1235)
weep     1236-1451: both on their knees, he cries; dad comes out of embers, holds them both, burns away
python part4.py OUT draft|full i/n|i/nc [files]"""
import sys
_a = sys.argv[1:]; import part3 as p3
from part3 import *
import bpy, punch as pu_, hook as hk_, drown as dr_, look as lk
OFF = 400; END = 1452 - OFF; NW = 768; D60 = 60
# ---------- wounds
def hurt_son(R): return K(R, (384, .10), (419, .10), (421, .40), (479, .40), (540, .48), (599, .48), (602, .85), (960, .85), (1010, 1.), (1500, 1.))
def hurt_giant(R): return K(R, (384, .06), (386, .22), (479, .22), (482, .30), (515, .30), (518, .55), (1067, .55), (1070, .65), (1103, .65), (1106, 1.))
_yy, _xx = np.mgrid[0:NW // 2, 0:NW].astype(np.float32); AZ = (_xx / NW - .5) * 2 * PI; EL = (.5 - _yy / (NW / 2)) * PI      # directions: AZ 0 = where he looks, + = towards the camera's side; EL + = crown
def _fn(seed, n, oct=4):
    r = np.random.default_rng(seed); a = np.zeros(AZ.shape, np.float32); w = 1.
    for o in range(oct): k = n * 2 ** o; g = r.random((k // 2 + 1, k)).astype(np.float32); g[:, -1] = g[:, 0]; a += w * np.asarray(Image.fromarray(g).resize((NW, NW // 2), Image.BICUBIC)); w *= .55
    return a / 2.1
N1, N2 = _fn(1, 12), _fn(2, 40)
def paint(d, who, tears=0.):
    """R = blood, G = swelling, B = wet (tears): what the head looks like with damage d 0..1"""
    c = np.cos(EL); sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); B = np.zeros_like(AZ); G_ = np.zeros_like(AZ); T = np.zeros_like(AZ)
    cuts = {'son': ((1.0, .58, .38, -.5, .03), (1.85, .30, .24, .9, .42)), 'giant': ((.35, -.28, .30, .2, .10), (1.30, .45, .26, -.6, .45))}[who]
    for a0, e0, L, sl, on in cuts:
        k = np.clip((d - on) / (1 - on), 0, 1)
        if k <= 0: continue
        u = (AZ - a0) * c; v = EL - e0; p, q = u * math.cos(sl) + v * math.sin(sl), -u * math.sin(sl) + v * math.cos(sl); w = (.020 + .030 * k) * np.clip(1 - (p / (L * (.5 + .5 * k))) ** 2, 0, 1); B = np.maximum(B, sm(w - np.abs(q) + .010 * (N2 - .5), -.012, .012) * (w > 0)); G_ = np.maximum(G_, k * np.exp(-((p / (L * 1.3)) ** 2 + (q / .20) ** 2)))
        smear = sm(N1 * .7 + N2 * .3 + .55 * k * np.exp(-((u / .62) ** 2 + ((v + .22) / .50) ** 2)), .86, .93); B = np.maximum(B, smear * .85)
        r = random.Random(int(a0 * 100))
        for i in range(6):      # it runs down, each stream on its own way, and ends in a drop
            x0 = a0 + (r.random() - .5) * L * 1.7; ln = (.25 + 1.55 * r.random()) * k * (1.25 if i < 2 else .8); wd = (.020 + .024 * r.random()) * (.6 + .5 * k); ph = r.random() * 9; t = (e0 - .02) - EL; path = x0 + .10 * np.sin(t * 3.1 + ph) + .035 * np.sin(t * 9 + ph * 2); dx = (AZ - path) * c
            B = np.maximum(B, sm(wd * (1 - .35 * np.clip(t / max(ln, .01), 0, 1)) - np.abs(dx), -.010, .010) * (t > 0) * (t < ln)); B = np.maximum(B, sm(wd * 1.5 - np.hypot(dx, t - ln), -.01, .01) * (ln > .15))
    if tears:      # two bright tracks from where the eyes would be, through the blood
        for x0, ph, l in ((.95, 0., 1.5), (1.45, 2., 1.25), (.40, 1., 1.3), (-.42, 4., 1.3)): t = .10 - EL; ln = l * tears; dx = (AZ - x0 - .05 * np.sin(t * 4 + ph)) * c; T = np.maximum(T, sm(.058 - np.abs(dx), -.012, .012) * (t > 0) * (t < ln)); T = np.maximum(T, sm(.085 - np.hypot(dx, t - ln), -.012, .012))
    return B, G_, T
class Wound:
    """hangs on one man: an empty that turns with his head carries the picture, the head's own skin stays under it"""
    def __init__(s, c, man, who):
        s.m, s.w = man, who; s.e = bpy.data.objects.new('wound' + who, None); c.objects.link(s.e); s.no = 0; s.im = None; s.last = None      # a new picture FILE each time and it stays on disk: Cycles shows pixels set in memory, packed and reloaded ones as black
        o = man.a.head; m = o.material_slots[0].material.copy(); o.material_slots[0].material = m; g = G.__new__(G); g.m, g.T = m, m.node_tree; g.b = g.T.nodes['Principled BSDF']; tc = g.n('TexCoord'); tc.object = s.e; tx = g.n('TexEnvironment'); tx.interpolation = 'Cubic'; s.tx = tx; g.T.links.new(tc.outputs['Object'], tx.inputs[0]); r, sw, wt = g.sep(tx.outputs[0])[:3]
        def src(k): i = g.b.inputs[k]; return i.links[0].from_socket if i.links else tuple(i.default_value)[:3] if hasattr(i.default_value, '__len__') else i.default_value
        k = g.mix(g.mul(sw, .72), src('Base Color'), (.30, .055, .085)); k = g.mix(r, k, g.mix(g.ramp(g.noise(g.pos(), 9., 3), .35, .7), (.30, .004, .006), (.075, .002, .004))); k = g.mix(g.mul(wt, .92), k, (.30, .62, .98)); g.set('Base Color', k); s.g = g
        ro = src('Roughness'); wet = g.m_('MAXIMUM', r, wt); g.set('Roughness', g.add(g.mul(g.m_('SUBTRACT', 1., wet), ro), g.mul(wet, .14)))
    def put(s, d, tears=0.):
        J, yaw = s.m.J_, s.m.yaw_; hd, nk = V(J['head']), V(J['neck']); U = (hd - nk).normalized(); F_ = V((math.cos(yaw), math.sin(yaw), 0)); F_ = (F_ - U * F_.dot(U)).normalized(); S_ = U.cross(F_); S_ = S_ if S_.y < 0 else -S_
        fl = U.cross(F_).dot(S_) > 0      # Blender's panorama: column u looks to 360 * (.5 - u) degrees
        M = Matrix((F_, U.cross(F_), U)).transposed().to_4x4(); s.e.matrix_world = Matrix.Translation(hd) @ M; key = (round(d, 3), round(tears, 3), fl)
        if key != s.last:
            s.last = key; B, G_, T = paint(d, s.w, tears); a = np.stack([B, G_, T], -1); az = 2 * PI * (.5 - (np.arange(NW) + .5) / NW); ix = ((az * (1 if fl else -1) / (2 * PI) + .5) * NW).astype(int) % NW; s.no += 1; f = '/tmp/wound_%d_%s_%d.png' % (os.getpid(), s.w, s.no); Image.fromarray((a[:, ix] * 255).astype(np.uint8)).save(f); o_ = s.im; s.im = bpy.data.images.load(f, check_existing=False); s.im.colorspace_settings.name = 'Non-Color'; s.tx.image = s.im; o_ and bpy.data.images.remove(o_)
_mp = lk.Man.pose
def _pose(s, *a, **k): s.yaw_ = a[2] if len(a) > 2 else k.get('yaw', 0.); s.J_ = J = _mp(s, *a, **k); return J
lk.Man.pose = _pose
LOOKS = dict(turn1=(.30, .34), turn2=(.38, .40), duel=(.22, .30), link=(.40, .42), kill=(.42, .46), sea=(.52, .60), deep=(.52, .60), dark=(.52, .60), wake=(.52, .60))      # how torn, how bloody his shirt is in each shot
def hurt(C, name, base=0, rof=OFF):
    """the shot C with wounds and a shirt that has been through it. File number - base = the shot's own frame F, R = F + rof"""
    rag, bl = LOOKS.get(name, (.55, .68)); lift = 60 if name in ('back',) else 0
    def go(c):
        mods = [(m, m.dress_man) for m in (pu_, hk_, dr_)]; men = {}; d0, r0 = garb.dress_man, garb.vest
        def dm(c_, nm, man, J, vc, sc_, bc, W=(.1, 0, 0), sleeves=True, rg=.35, bulk=1., seed=1., blood=.25, skin=None, tuck=False):
            if vc[0] > .5: men['son'] = man; rg, blood = rag, bl
            elif nm == 'giant': men['giant'] = man; rg, blood = max(rg, .55 + .3 * (rag > .5)), .22 + .5 * bl
            return d0(c_, nm, man, J, vc, sc_, bc, W, sleeves, rg, bulk, seed, blood, skin, tuck)
        for m, _ in mods: m.dress_man = dm
        try: o = C(c)
        finally:
            for m, f in mods: m.dress_man = f
        W_ = {k: Wound(c, m, k) for k, m in men.items()}; f0 = o.frame
        def frame(f): F = f - base; r = f0(F); R = F + rof; [w.put(hurt_son(R) if k == 'son' else hurt_giant(R), getattr(o, 'tears', lambda R: 0.)(R) if k == 'son' else 0.) for k, w in W_.items()]; return r
        for k in ('gain', 'finish'):
            if base and hasattr(o, k): setattr(o, k, lambda f, *a, q=getattr(o, k): q(f - base, *a))
        o.frame = frame; o.W_ = W_; return o
    return go
MOMSK = (('momoB', gloss, (.80, .79, .77)), ('momoF', gloss, (.46, .46, .50)))
def greyhair(m):      # under the lamp her silver hair burned out to the white of her skin
    g = gloss('momosilver', (.085, .085, .10), .6, 0.); g.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .15
    for o in [m.hair] + [q for q in m.tail.t + m.tail.b]:
        if o.material_slots: o.material_slots[0].material = g
    return m
def oldmom(c):
    n0 = set(c.objects); m = mom(c, True); [swap(c, a, gloss(a + 'c', col, .42, .02)) for a, _, col in MOMSK]; m.objs = [o for o in c.objects if o not in n0]; return greyhair(m)
# ---------- he comes back to life
E9 = back(960)
def rise(R):
    q = KE(R); e = E9[0]; tr = math.sin(R * 1.9) * (q((960, 0.), (964, 1.), (972, 1.), (976, .3), (994, .3), (999, 1.), (1012, .8), (1020, 0.)))
    cg = math.exp(-abs(R - 954) * .6) + .8 * math.exp(-abs(R - 958) * .6)      # he coughs the water out
    h = dict(y=-.10, tw=q((942, 10.), (950, 0.), (970, -12.), (977, 16., 'i'), (996, 10.), (1020, e['tw'])),
        x=q((942, -.86), (950, -.88), (960, -.86), (971, -.78), (978, -.94, 'i'), (990, -.94), (1003, -.84), (1020, e['x'])), z=q((942, .40), (949, .46, 'o'), (958, .40), (971, .60), (978, .27, 'i'), (981, .30), (990, .30), (1000, .44), (1013, .80), (1020, e['z'])) + .004 * tr,
        lean=q((942, 66.), (949, 24., 'o'), (958, 62.), (971, 44.), (978, 86., 'i'), (990, 84.), (1001, 58.), (1013, 24.), (1020, e['lean'])) + 1.3 * tr + 6 * cg, nk=q((942, 22.), (949, -52., 'o'), (957, 20.), (971, -10.), (978, 4., 'i'), (985, 14.), (997, -58.), (1008, -26.), (1020, e['nk'])) + 9 * cg)
    s1, s2, s3 = q((972, 0.), (977, 1., 'i')), q((991, 0.), (999, 1.)), q((1003, 0.), (1013, 1.)); h['nf'] = (-.62 + .30 * s1 - .30 * s2, .05 * math.sin(PI * s2)); h['ff'] = (-1.08 + .60 * s3, .08 * math.sin(PI * s3)); h['ntoe'] = 0.
    _, n, hd = lims(h, 1, 1., -.10); fl, ff = V((-.50, -.36, RH + .11)), V((-.44, .16, RH + .11)); knee = V((h['nf'][0] + .16, -.21, RH + .47 + .05 * s3)); lo1, lo2 = V((n.x + .20, -.34, RH + .09)), V((n.x + .24, .22, RH + .09)); w = q((942, 0.), (949, 1., 'o'), (956, 0., 'i'))
    nh = mix(fl, n + V((-.26, -.26, -.50)), w); nh = mix(nh, knee, q((960, 0.), (966, 1.))); nh = mix(nh, lo1, q((973, 0.), (978, 1., 'i'))); nh = mix(nh, knee, q((993, 0.), (1000, 1.))); h['nh'] = mix(nh, V(e['nh']), q((1010, 0.), (1020, 1.)))
    fh = mix(ff, n + V((-.20, .34, -.44)), w); fh = mix(fh, n + V((.20, .16, -.36)), q((964, 0.), (971, 1.))); fh = mix(fh, lo2, q((973, 0.), (978, 1., 'i'))); fh = mix(fh, n + V((.18, .18, -.44)), q((998, 0.), (1006, 1.))); h['fh'] = mix(fh, V(e['fh']), q((1010, 0.), (1020, 1.)))
    return h, back(K(R, (1006, 947. + 3 * math.sin((min(R, 1006) - 942) * .35)), (1020, 960.)))[1]
class Rise(Back):
    hits = (1020,)
    def tell(s, R): return rise(R)
    def frame(s, F): R = F + OFF; r = Tale.frame(s, F); w = K(R, (944, 1.), (1004, 0.)); s.sea.hide_render = w <= 0; s.al.default_value = .96 * w; return r
    def eye(s, R):
        hd = lims(rise(R)[0], 1, 1., -.10)[2]; sk = lambda t, a, d: a * math.exp(-(R - t) * d) if R >= t else 0.; k = sk(978, .07, .22) + sk(1020, .06, .3); z = V((k * math.sin(R * 2.4), 0, k * math.cos(R * 2.9))); q9 = Back.eye(s, 960)
        seq = [(942, (V((-1.55, -1.95, RH + .12)), hd + V((.10, 0, .06)), 58., -12.)), (958, (V((-1.18, -1.50, RH + .20)), hd + V((.04, 0, .02)), 50., -7.)), (978, (V((-.70, -1.38, RH + .15)), hd + V((.02, 0, .06)), 50., 9.)), (996, (V((-.42, -1.30, RH + .17)), hd + V((-.04, 0, .02)), 46., 5.)), (1011, (V((-1.10, -1.85, RH + .52)), hd + V((.06, 0, -.10)), 54., -6.)), (1020, tuple(q9))]
        for (r0, x), (r1, y) in zip(seq, seq[1:]):
            if R <= r1: break
        u = K(R, (r0, 0.), (r1, 1.)); return mix(V(x[0]), V(y[0]), u), mix(V(x[1]), V(y[1]), u) + z, x[2] + (y[2] - x[2]) * u, x[3] + (y[3] - x[3]) * u
    def gain(s, F): return 1.25
    def finish(s, F, p, zp):
        R = F + OFF; s.look3(p, zp); hd = lims(rise(R)[0], 1, 1., -.10)[2]
        if R < 966: W_ = V((-.80, -.10, RH + .04)); spray([(W_ + V((x, 0, .1)), (sx, -.25, 1.6), 620, 6.5, .36, 0) for x, sx in ((-.3, -.6), (.0, 0.), (.35, .6))], .012 + (R - 942) * .018, seed=9, mist=1.6)(p)
        if 978 <= R < 996: spray([(V((-.36 + x, -.25, RH + .05)), (sx, -.35, .8), 260, 3.8, .45, 0) for x, sx in ((-.25, -.7), (.2, .5))], .010 + (R - 978) * .016, seed=8, mist=1.2)(p)
        wet = K(R, (950, 34.), (1020, 14.))
        for j in range(4): g_ = (R + 2 * j) // 8; spray([(hd + V((.05, -.12, -.08)), (.1, -.2, -.5), int(wet), 1.0, .6, 0), (hd + V((.12, -.10, -.10)), (.05, -.1, -1.), 9, .8, .25, 1)], .02 + ((R + 2 * j) % 8) / 26, seed=int(g_) * 4 + j, mist=0.)(p)      # water, and more and more blood, run off his head
# ---------- the win: mom is on her way before he falls
Y0 = 1.45; RA, RB = V((-1.74, Y0, 0)), V((-.60, .42, 0)); RL = (RB - RA).length; RYAW = math.atan2(RB.y - RA.y, RB.x - RA.x)
def mompose(r):
    """old clock. 1092-1122 through the ropes, 1122-1154 four steps, 1150-1168 on her knees round him. -> pose, root, yaw, hip height, hands"""
    q = KE(r); a = q((1096, 0.), (1122, 1.)); b = q((1122, 0.), (1154, 1., 's')); k = q((1150, 0.), (1166, 1.)); mid = q((1096, 0.), (1106, 1.), (1112, 1.), (1122, 0.)); st = steps
    if r < 1122:
        x = -2.46 + (RA.x + 2.46) * a; z = .82 - .22 * mid; nf = st(r, -2.44, [(1099, 1109, -1.92, 0.)], h=.52); ff = st(r, -2.56, [(1109, 1119, -1.66, 0.)], h=.50); p = P(lean=8 + 62 * mid + 10 * q((1116, 0.), (1122, 1.)), nk=-12 - 26 * mid, **legs((x, z), nf, ff, 0., .98)); g = q((1112, 0.), (1122, 1.)); n = V((x + .52 * math.sin(p['lean'] * D), Y0, RH + z + .5 * math.cos(p['lean'] * D))); return p, (x, Y0), 0.002, z, mix(V((-2.03, Y0 - .30, RH + .92)), n + V((.34, -.16, -.10)), g), mix(V((-2.03, Y0 + .28, RH + .46 + .3 * (1 - mid))), n + V((.30, .16, -.30)), g)
    d = V((math.cos(RYAW), math.sin(RYAW), 0)); s_ = RL * b; z = .80 + .025 * abs(math.sin((r - 1122) / 8 * PI)) * (1 - k) - .32 * k; ph = (r - 1122) / 8 * PI
    nf = st(r, -.18, [(1123, 1130, .42, 0.), (1138, 1146, 1.32, 0.)], h=.14); ff = st(r, .08, [(1130, 1138, .88, 0.), (1146, 1153, 1.62, 0.)], h=.14); c0 = RA + d * s_; p = P(lean=20 - 6 * k, nk=-8 + 20 * k, **legs((s_, z), nf, ff, 0., .98))
    if k > 0: kn = P(lean=p['lean'], nk=p['nk'], nth=6., nkn=94., fth=2., fkn=90.); p = {**p, **{x_: p[x_] + (kn[x_] - p[x_]) * k for x_ in ('nth', 'nkn', 'fth', 'fkn')}}
    pos = mix(c0, V((MX, .05, 0)), k); yaw = RYAW + (-PI + .002 - RYAW) * k; f_ = V((math.cos(yaw), math.sin(yaw), 0)); sd = V((-f_.y, f_.x, 0)); n = pos + V((0, 0, RH + z + .5)) + f_ * .15; sw = math.sin(ph); reach = q((1140, 0.), (1152, 1.)); H1, H2 = momhands(fin(1168)); sg = 1 if sd.y >= 0 else -1
    A, B = n + f_ * (.24 + .14 * sw) - sd * sg * .16 + V((0, 0, -.22 + .10 * reach)), n + f_ * (.24 - .14 * sw) + sd * sg * .16 + V((0, 0, -.22 + .10 * reach)); return p, (pos.x, pos.y), yaw, z, mix(A, H1, k), mix(B, H2, k)
MX, KZ = -.47, .47
def fin(r):
    """old clock from 1112: he stands, sways, looks at his gloves, the knees give in; she is there when he falls"""
    q = KE(r); sw = q((1112, 0.), (1120, 1.), (1136, 1.), (1142, 0.)); k = q((1134, 0.), (1149, 1., 'i')); im = math.exp(-abs(r - 1158) * .20) * (r > 1150); h = dict(x=-.90 + .03 * sw * math.sin((r - 1112) * .24), y=-.10, z=.80 - (.80 - KZ) * k - .03 * sw * abs(math.sin((r - 1112) * .20)) + .02 * math.exp(-abs(r - 1150) * .5), lean=15. + 7 * sw * math.sin((r - 1112) * .17 + .4) + 6 * k - 6 * im + 2 * q((1156, 0.), (1168, 1.)), nk=14. + 10 * q((1114, 0.), (1124, 1.)) - 8 * k + 16 * q((1156, 0.), (1168, 1.)), tw=0., ntoe=0.)
    h['nf'] = (-.82 - .48 * k, .05 * math.sin(PI * k)); h['ff'] = (-1.04 - .26 * k, .0); _, n, _ = lims(h, 1, 1., -.10); h['nh'] = n + V((.03, -.20, -.50 + .02 * k)); h['fh'] = n + V((.07, .20, -.50 + .02 * k)); return h
def momhands(h): _, n, hd = lims(h, 1, 1., -.10); return V((n.x - .16, -.26, n.z - .16)), V((hd.x - .10, .10, hd.z + .02))
class Back4(Back):
    """part3's take, 60 frames later, and it goes on: nobody appears out of nowhere"""
    hits = (960, 1008, 1020, 1044)
    def __init__(s, c): super().__init__(c); s.m = oldmom(c)
    def tell(s, r):
        if r <= 1112: return back(r)
        return fin(r), back(min(r, 1127))[1]
    def frame(s, F):
        r = F + OFF - D60; cam = super().frame(F - D60); on = r >= 1088; [setattr(o, 'hide_render', not on) for o in s.m.objs]; [setattr(q, 'hide_render', not on) for L in s.ropes for q in L.t + L.b]
        if on:
            s.rope(191); w = K(r, (1097, 0.), (1105, 1.), (1113, 1.), (1120, 0.)); wb = .03 * math.exp(-max(0, r - 1118) * .10) * math.sin(r * 1.2) * (r > 1112)
            for k, (L, z) in enumerate(zip(s.ropes, (.42, .82, 1.22))): L.put([V((-2.19, -1.39, RH + z))] + [V((-2.05, y, RH + z + (-.20, .30, .06)[k] * w * max(0, 1 - abs(y - Y0) / (.9 if k else 1.1)) + wb * math.sin(PI * i / 24))) for i in range(25) for y in (-1.35 + 3.70 * i / 24,)] + [V((-2.19, 2.48, RH + z))], .023)
            p, root, yaw, z, nh, fh = mompose(max(1092, r)); s.m.pose(p, root, yaw, rz=RH + z, nh=tuple(nh), fh=tuple(fh))
        return cam
    def eye(s, r):
        if r <= 1112: return Back.eye(s, r)
        a = Back.eye(s, r); u = K(r, (1124, 0.), (1175, 1.)); return mix(V(a[0]), V((1.35, -1.30, RH + .82)), u), mix(V(a[1]), V((-.72, .10, RH + .84)), K(r, (1118, 0.), (1160, 1.))), a[2] - 9 * u, a[3] * (1 - u)
    def gain(s, F): return super().gain(F - D60)
    def finish(s, F, p, zp): super().finish(F - D60, p, zp)
# ---------- weep
TH = 1236; IN0, IN1, OUT0, OUT1, FA0, FA1 = 78, 112, 150, 194, 196, 215      # after TH: dad comes, burns, the picture fades
SOBS = (0, 36, 70, 106, 138, 168, 196)      # each one: he fights for air, his shoulders climb, then it shakes out of him in jerks that die down
def sob(R):
    """-> (air 0..1 = drawn in, held; jerk 0..1 = one shake down)"""
    t = R - TH - 10; i = max([k for k in SOBS if k <= t] or [0]); t -= i; e = 1. if i < 106 else .75 if i < 160 else .5
    if t < 0: return 0., 0.
    air = K(t, (0, 0.), (9, 1.)) * K(t, (9, 1.), (13, 0.)); j = max([math.exp(-(t - k) * .42) * min(1, (t - k + 1) / 2) * v for k, v in ((11, 1.), (16, .85), (21, .65), (26, .45)) if t >= k] or [0.]); return e * air, e * j
HOLD = ((MX + .03, -.17, .76), (MX + .035, .09, .82))      # his gloves lie on her back (they stuck out behind her while the camera went round)
def crying(R):
    q = KE(R); ai, b = sob(R); h = dict(fin(1175)); a = q((TH + 6, 0.), (TH + 26, 1.)); h.update(lean=23. + 5 * a - 5.5 * ai + 5. * b, nk=22. + 12 * a - 16 * ai + 9 * b, z=KZ + .016 * ai - .022 * b - .02 * a); _, n, hd = lims(h, 1, 1., -.10); m = V((MX, .05, RH + .80)); h['nh'] = mix(V(h['nh']), V(HOLD[0]) + V((0, 0, RH + .05 * ai - .04 * b)), a); h['fh'] = mix(V(h['fh']), V(HOLD[1]) + V((0, 0, RH + .05 * ai - .04 * b)), a); return h
class Weep(Hug):
    """on their knees, close. He won and it breaks out of him. Then dad: light and embers, his last shirt, his gloves, no shadow; they feel him and do not see him. He burns away"""
    def __init__(s, c):
        super().__init__(c); greyhair(s.m); s.w.data.energy = 290; s.w.location = (-1.9, -2.6, RH + 2.4); s.w.rotation_euler = (V((-.72, 0, RH + .9)) - s.w.location).to_track_quat('-Z', 'Y').to_euler(); REC.clear(); n0 = set(c.objects); s.dad = Man(c, 'dad', DAD); J = s.dadpose(1330); dirty(c, 'dad', DAD, 1., .9); leather(c, 'gldad', RED_GLOVE)
        dress_man(c, 'dad', s.dad, J, (.035, .20, .23), (.30, .135, .014), (.55, .52, .45), (0, 0, 0), True, .25, 1., 1., .45, None, True); s.do = [o for o in c.objects if o not in n0]; s.gd = REC[:]; s.gd[5].nocap = True; REC.clear()
        for o in s.do: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        s.do = [o for o in s.do if not o.hide_render]; [setattr(o, 'hide_render', True) for o in s.do]; s.dl = light('POINT', (-.72, .10, RH + 1.55), None, 0., (.72, .90, 1.), .25, c)
    tears = staticmethod(lambda R: K(R, (TH - 10, .25), (TH + 40, 1.)))
    def tell(s, R): return crying(R), back(1127)[1]
    def dadpose(s, R):      # he stands behind them, bent over both; his arms come round and his gloves lie on their backs, on our side
        br = math.sin(R / 30 * 1.7); a = K(R, (TH + 84, 0.), (TH + 124, 1.)); o_ = 1 - a; x = -.70
        return s.dad.pose(P(lean=6 + 15 * a + .6 * br, nk=14 + 20 * a, nth=10, nkn=22, fth=4, fkn=20), (x, .46 - .04 * a), -PI / 2, rz=RH + .80, nh=(x - .22 - .16 * o_, -.17 + .30 * o_, RH + .93 + .22 * o_ + .006 * br), fh=(x + .25 + .16 * o_, -.15 + .30 * o_, RH + .86 + .24 * o_ + .006 * br))
    def pose_head(s, R): return lims(crying(R), 1, 1., -.10)[2]
    def burn(s, R): return max(K(R, (TH + IN0, 1.15), (TH + IN1, -.25)), K(R, (TH + OUT0, -.25), (TH + OUT1, 1.15)) if R > TH + OUT0 - 20 else -1.)
    def frame(s, F):
        R = F + OFF; cam = Tale.frame(s, F); b = s.burn(R); br = math.sin(R / 30 * 2.2 + 1); ai, sb = sob(R); st_ = .055 * math.sin((R - TH) * .13); J = s.Jh; n, hd = V(J['neck']), V(J['head'])
        s.m.pose(P(lean=14 + .5 * br - 1.6 * ai + 2.2 * sb, nk=22 + .8 * br + 4 * K(R, (TH + 16, 0.), (TH + 40, 1.)) + 3 * sb, nth=6, nkn=94, fth=2, fkn=90), (MX, .05), -PI + .002, rz=RH + KZ, nh=(n.x - .17, -.25, n.z - .16 + st_), fh=(hd.x - .11, .09, hd.z + .03 - st_)); s.dadon = b < 1.1
        if s.dadon: J1, J0 = s.dadpose(R), s.dadpose(R); q = Cloth.__new__(Cloth); q.G, q.a = s.gd, (1.06, 1., 1., True); q.put({k: V(v) for k, v in J1.items() if hasattr(v, '__len__')}, {k: V(v) for k, v in J0.items() if hasattr(v, '__len__')}, .8, .006 * math.sin(R * .3)); s.Jd = J1
        s.dl.data.energy = 16. * np.clip(1 - b, 0, 1) * (1 + .15 * math.sin(R * 1.7)); s.dl.data.color = (.72, .90, 1.) if R < TH + OUT0 else (1., .62, .30); return cam
    def eye(s, R): u = K(R, (TH, 0.), (TH + 215, 1.)); v = K(R, (TH + 62, 0.), (TH + 112, 1.)); c = K(R, (TH, 0.), (TH + 55, 1.)) * (1 - v); return V((-.96 + .24 * u + .22 * c, -2.25 + .25 * u - .42 * v + .62 * c, RH + .84 + .06 * u + .14 * v + .08 * c)), V((-.71 + .13 * c, 0, RH + .86 + .02 * u + .19 * v + .05 * c)), 45. - 2 * u, -3. + 3 * u - 2 * c
    def gain(s, F): return 1.05
    def finish(s, F, p, zp):
        R = F + OFF; b = s.burn(R)
        far_(p, zp, 3.2, 4.4, .016, .35); [q(p) for q in s.A['post']]; grade(p, 1.16, 1.08, .36); clouds(p, zp, k=.30); warmth(p, .10); s.dadon and s.ghost(p, zp, R, b); hd = V(s.Jh['head'])      # dad after the blur and the smoke, or they swallow him
        tearfall(p, s, R)
        embers(p, s, R)
        if R > TH + FA0: im = np.asarray(Image.open(p).convert('RGB'), np.float32); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r_ = np.hypot(xx / W - .5, (yy / H - .46) * 1.5)[..., None]; k = K(R, (TH + FA0, 0.), (TH + FA1, 1.)); Image.fromarray((im * (1 - k * np.clip((r_ - .16) / .4, 0, 1) * .92)).astype(np.uint8)).save(p)
    def ghost(s, p, zp, R, b):
        [setattr(o, 'hide_render', False) for o in s.do]; t = p + '.gh.png'; shoot(t, ink=9 if S['W'] >= 1000 else 5, inkz=9, thin=5 if S['W'] >= 1000 else 3); [setattr(o, 'hide_render', True) for o in s.do]; z1 = np.load(t + '.zf.npy').astype(np.float32); z0 = np.load(zp).astype(np.float32); shutil.copy(t + '.zf.npy', t + '.z.npy'); air(t, **{**s.air, 'gain': 1.05}); B_ = np.asarray(Image.open(t).convert('RGB'), np.float32) / 255; [os.path.exists(t + e) and os.remove(t + e) for e in ('', '.zf.npy', '.z.npy', '.far.npy')]
        A = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; H, W = A.shape[:2]; m = Image.fromarray(((z1 < z0 - .012) * 255).astype(np.uint8)).resize((W, H), 0).filter(ImageFilter.MaxFilter(3)); sm = lambda q, r: np.asarray(q.filter(ImageFilter.GaussianBlur(r * W)), np.float32)[..., None] / 255; M = sm(m, .0018); N = burnmap(W, H); keep = np.clip((N - b) / .05, 0, 1)[..., None]; hot = np.exp(-((N - b - .03) / .045) ** 2)[..., None] * M
        lum = B_.mean(-1, keepdims=True); C = .66 * B_ + .34 * (lum ** .85) * np.array((.78, .95, 1.06)); C = C * 1.12 + .07 * np.array((.6, .9, 1.)); inner = np.clip(M - sm(m, .012), 0, 1); al = (.84 + .4 * inner) * M * keep; al = np.clip(al, 0, .94); X = A * (1 - al) + C * al + inner * keep * np.array((.55, .80, .95)) * .8; mk = Image.fromarray(((M * keep)[..., 0] * 255).astype(np.uint8)); X = 1 - (1 - np.clip(X, 0, 1)) * (1 - np.clip((sm(mk, .035) * .20 + sm(mk, .09) * .16) * np.array((.60, .86, 1.)), 0, 1)); X = X * (1 - .7 * hot) + hot * np.array((1.0, .50, .14)) * 1.25; hk_i = Image.fromarray((np.clip(hot[..., 0], 0, 1) * 255).astype(np.uint8)); X = X + sm(hk_i, .02) * np.array((.8, .32, .07)) * .9; Image.fromarray((np.clip(X, 0, 1) * 255).astype(np.uint8)).save(p)
def tearfall(p, s, R):
    """big bright drops: each hangs at the lowest edge of his head, grows, falls on her dress and bursts"""
    im = Image.open(p).convert('RGB'); W, H = im.size; S2 = 3; L = Image.new('L', (W * S2, H * S2)); d = ImageDraw.Draw(L); dt = 9
    for n, (dx, dy, ph) in enumerate(((.015, -.10, 0), (.075, -.09, 4), (-.05, -.09, 7))):
        k = (R - TH - 6 - ph) // (dt * 2 + 1); t = R - TH - 6 - ph - k * (dt * 2 + 1)
        if R - TH < 14 + ph or k < 0: continue
        r = random.Random(int(k) * 7 + n); J = s.pose_head(R - max(0, t - 6)); c = J + V((dx + r.uniform(-.015, .015), dy, -.115)); g = min(1, t / 6); f = max(0, t - 6) / 30; z = -4.2 * f * f - .15 * f; x, y = proj(c + V((0, 0, z))); q = W * (.0042 + .0040 * r.random()) * (.35 + .65 * g) * S2; st = 1 + 4.5 * f * 2; X, Y = x * W * S2, y * H * S2
        d.ellipse((X - q, Y - q * st, X + q, Y + q * 1.15), fill=255); d.polygon([(X - q * .8, Y - q * .3 * st), (X, Y - q * (1.6 + st)), (X + q * .8, Y - q * .3 * st)], fill=255)
    m = np.asarray(L.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255; e = np.asarray(L.resize((W, H), Image.LANCZOS).filter(ImageFilter.MaxFilter(3)), np.float32)[..., None] / 255; gl = np.asarray(L.resize((W, H)).filter(ImageFilter.GaussianBlur(W * .006)), np.float32)[..., None] / 255; a = np.asarray(im, np.float32) / 255; a = a * (1 - .75 * (e - m).clip(0, 1)); a = a * (1 - m * .85) + m * .85 * np.array((.78, .93, 1.)); a = 1 - (1 - a) * (1 - np.clip(gl * .5 * np.array((.6, .85, 1.)), 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
_bm = {}
def burnmap(W, H):
    """0..1: where he burns first (his edges, from below) and last (his arms round them, his head)"""
    if (W, H) not in _bm:
        from filmburn import _fbm
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = _fbm(W, H, 31, 9, 5); n = (n - n.min()) / (n.max() - n.min()); g = np.exp(-(((xx / W - .5) / .30) ** 2 + ((yy / H - .36) / .16) ** 2)); _bm[W, H] = np.clip(.62 * n + .50 * g - .05, 0, 1)
    return _bm[W, H]
def embers(p, s, R):
    """they come together into him, and he goes up in them"""
    if R < TH + IN0 - 18: return
    im = Image.open(p).convert('RGB'); W, H = im.size; r = random.Random(12); L = Image.new('RGB', (W, H)); d = ImageDraw.Draw(L); J = {k: V(v) for k, v in s.dadpose(min(max(R, TH + IN0 + 6), TH + OUT1)).items() if hasattr(v, '__len__') and len(v) == 3}; seg = [('head', 'neck'), ('neck', 'hip'), ('neck', 'hip'), ('ns', 'ne'), ('ne', 'nh'), ('fs', 'fe'), ('fe', 'fh')]; bm = burnmap(W, H)
    for i in range(420):
        a, b_ = r.choice(seg); P0 = J[a].lerp(J[b_], r.random()) + V((r.gauss(0, .07), r.gauss(0, .05), r.gauss(0, .06))); x, y = proj(P0); n = bm[int(np.clip(y * H, 0, H - 1)), int(np.clip(x * W, 0, W - 1))]; ph, v, sz = r.uniform(0, 6), r.uniform(.10, .34), r.random() ** 2
        tin = TH + IN0 + (IN1 - IN0) * (1.15 - n) / 1.4; tout = TH + OUT0 + (OUT1 - OUT0) * (n + .25) / 1.4; g_ = i % 2
        if g_ == 0: t = (tin - R) / 30; ok = 0 < t < 1.1; life = 1 - t / 1.1 if ok else 0
        else: t = (R - tout) / 30; ok = 0 < t < 2.2; life = 1 - t / 2.2 if ok else 0
        if not ok: continue
        X = (x + (.05 * math.sin(t * 2.6 + ph) + .03 * math.sin(t * 6 + ph * 2)) * min(1, t * 1.6)) * W; Y = (y - v * t * (1 + .4 * t) * (1 if g_ else -.6)) * H; q = W * (.0014 + .0042 * sz) * (.5 + .5 * life); fl = (.6 + .4 * math.sin(R * 1.3 + ph * 5)) * min(1, life * 2.2); c_ = (255, 150, 52) if g_ or sz > .5 else (190, 225, 255); d.ellipse((X - q, Y - q, X + q, Y + q), fill=tuple(int(k * fl) for k in c_))
    a = np.asarray(im, np.float32) / 255; g = lambda k: np.asarray(L.filter(ImageFilter.GaussianBlur(k * W)), np.float32) / 255; a = 1 - (1 - a) * (1 - np.clip(g(.0008) * 1.2 + g(.006) * 1.5 + g(.02) * 1.2, 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
BASE = dict(duel=(1100, 374), kill=(1300, 398), sea=(1600, 398), weep=(2000, 400))      # (all numbers of a shot have the same length, or ls sorts them wrong) part 2's shots keep their own clock: file = base + F, R = F + rof
fno = lambda n, R: R - BASE[n][1] + BASE[n][0] if n in BASE else R - OFF
SHOTS = dict(duel=(f3.Duel3, 374, 540), turn1=(Turn, 448, 464), turn2=(Turn, 494, 514), link=(Link, 540, 576), kill=(f3.Kill3, 576, 630), sea=(f3.Sea, 622, 672), deep=(Deep, 672, 732), dark=(Deep, 864, 888), wake=(Deep, 924, 948), rise=(Rise, 942, 1020), back=(Back4, 1020, TH), weep=(Weep, TH, 1452))
hk.SHOTS = SHOTS = {n: (part2.fresh(hurt(C, n, *BASE.get(n, (0, OFF)))), fno(n, a), fno(n, b)) for n, (C, a, b) in SHOTS.items()}; hk.END = END = 3100
if __name__ == '__main__': sys.argv = sys.argv[:1] + _a; hk.main()
