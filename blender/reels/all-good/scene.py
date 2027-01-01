"""ALL GOOD (2026-12-25): he crashes his delivery bike in the rain and tells mom he is all good. She is ill, puts her last money into FEES instead of MEDICINE and tells him she is all good.
r = beats, 0 = the drop (timing.py). Places: street (the fall), home (mom's table: envelopes, his childhood, the ending: one room, so the last picture answers the first), mirror.
stills: python3 scene.py --beats=-16,-10,-1.5,6 --rs 2 --spp 24 --out /tmp/s"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
from lightkit import *
from wetkit import Storm, wetstone, tick
from wetkit import Spray
from fogfx import Mist, source, capsules
from handkit import Grip
from live_chat import Chat
from bloodkit import Blood3D
from moves import legs, steps
from PIL import Image as _I
import timing
from timing import beat, time as at_
WARM_, COOL, RED = (1, .66, .34), (.50, .66, 1), (1, .12, .10)
def quiet_skin(names, rough=.45, spec=.4):   # wet or lamp-lit skin catches the light, that is what puts a figure into the scene
    for k, m in MATS.items():
        if k.startswith(names): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = rough; q['Specular IOR Level'].default_value = spec
class Trails:
    """tears: wet lines that follow the round face, a drop at the end of each. put(head, yaw, lean of the face down in radians, 0..1)"""
    def __init__(s, c, n=2, R=.155): s.R = R; m = gloss('wetline', (.52, .70, .90), .06, .04); s.l = [Limb(9, m, c, 999) for _ in range(n)]; s.d = [new(ball(), m, c, 999) for _ in range(n)]
    def put(s, hd, yaw, dip, full, side=(-.42, .40), start=.05):
        f, sd = V((math.cos(yaw), math.sin(yaw), 0)), V((-math.sin(yaw), math.cos(yaw), 0))
        for j, (L, o) in enumerate(zip(s.l, s.d)):
            on = lambda u: V(hd) + (f * math.cos(side[j]) * math.cos(start - 1.15 * u - dip) + sd * math.sin(side[j] + .05 * math.sin(u * 7)) * math.cos(start - 1.15 * u - dip) + V((0, 0, math.sin(start - 1.15 * u - dip)))) * s.R * .995
            g = max(.03, full * (1 - .22 * j)); L.put([on(g * i / 8) for i in range(9)], .0052); o.matrix_world = Matrix.Translation(on(g)) @ Matrix.Diagonal((.0115, .0115, .017, 1))
# ---------- the street ----------
class Fall:
    """the calculated fall (fallsim.py -> fall.npz): joints, front and far side at second s"""
    def __init__(s):
        import numpy as np
        Z = np.load(os.path.join(HERE, 'fall.npz')); s.J, s.n, s.f = Z['J'], [str(k) for k in Z['names']], int(Z['fps'])
    def __call__(s, t):
        i = max(0., min(len(s.J) - 1.001, t * s.f)); k = int(i); P_ = s.J[k] * (1 - (i - k)) + s.J[k + 1] * (i - k); J = {n: V([float(x) for x in p]) for n, p in zip(s.n, P_)}; up = (J['neck'] - J['hip']).normalized(); sd = J['fs'] - J['ns'] + J['fp'] - J['np']; sd = (sd - up * sd.dot(up)).normalized(); fr = sd.cross(up)
        for q in 'nf':
            u = (J[q + 'f'] - J[q + 'k']).normalized(); w = (fr - u * fr.dot(u)); w = ((w.normalized() if w.length > .05 else V((0, 0, 1))) * .95 + u * .30).normalized(); J[q + 't'] = J[q + 'f'] + w * .13; J[q + 't'].z = max(.05, J[q + 't'].z)
        J['nb'], J['fb'] = J['nh'], J['fh']; dy = V((0, -.42 * (1 - ss(t / 1.45)), 0)); return {k: v + dy for k, v in J.items()}, fr, sd   # he and the bike part: he comes nearer to us, it goes to the kerb
def toss(s, p0, p1, T1, T2, zf=0., bo=.30):
    """thrown: at p0 at s = 0, falls under gravity to the road at T1, slides on and lies still at p1 at T2. returns place, share of the slide that is left. bo = how much it bounces"""
    p0, p1 = V(p0), V(p1); v = (p1 - p0) / (T1 + (T2 - T1) / 2); v.z = 0; vz = (zf - p0.z + 4.905 * T1 * T1) / T1
    if s < T1: q = p0 + v * s; q.z = p0.z + vz * s - 4.905 * s * s; return q, 1.
    e = min(s, T2) - T1; q = p0 + v * (T1 + e - e * e / (2 * (T2 - T1))); vb = bo * abs(vz - 9.81 * T1); h = s - T1; q.z = zf + max(0., vb * h - 4.905 * h * h); return q, 1 - e / (T2 - T1)
tau = lambda t: .9325 * t if t < .505 else .471 + t - .505   # clock of the fall: his shoulder lands at .471, that is beat -23
SP, SY, sH = V((1.17, 1.05, .16)), -2.42, tau(12.129 - 21.5 * .50538)   # where and when the scooter ends: on its side against the kerb, lamp towards us
def bike(s):
    """place, turn, tilt in degrees. The back wheel has gone, it lies down, spins and slides 5.7 m, losing speed all the way, then the kerb stops it"""
    k = max(0., min(1., s / sH)); w = max(0., s - .03); ch = 12 * math.exp(-w * 9) * abs(math.sin(w * 15)); m = min(s, sH); x = SP.x - (5.92 - (5.92 + sH * sH) / sH * m + m * m); yw = SY + 2.16 * (1 - k) ** 5.5   # numbers from a search: bike and body never closer than 14 cm once he has left the saddle
    if s < sH: return V((x, 1.05 - .33 * (1 - k) ** 3 + .62 * k * (1 - k), .17 + .035 * abs(math.sin(s * 19)) * (1 - k))), yw, 78 - ch - (20 * (1 - s / .03) if s < .03 else 0) - 2.5 * math.sin(s * 31) * (1 - k)
    e = s - sH; b = math.exp(-e * 6.5); q = min(1., e / .22); return SP + V((.16, -.10, 0)) * b * math.sin(e * 15) + V((0, 0, max(0., 1.5 * e - 4.905 * e * e) * .9)), SY - .30 * b * math.sin(e * 13), mix(78., 54., q * q * (3 - 2 * q)) + 15 * b * math.sin(e * 17)
def rigid(yw, ro): return Euler((0, 0, yw)).to_matrix() @ Euler((ro * D, 0, 0)).to_matrix()
def s_street(c, cam):
    """beats -24 to -13.32. Picture 1: he is already flying off the bike, pizza in the air. He slams into the road on beat -23, slides towards us, the bike hits the kerb on -21.5, the phone stops in front of him and lights up on -21: mom calls. He reaches for it, then the chat (from second 2.96)"""
    CH = Chat(pic=pic_mom(), **timing.STREET_CHAT); FL = Fall()
    world((.05, .07, .13), .30); wetstone('wetr', (.050, .054, .07), .47); city(c, -5.4, 12.0, 6.4, seed=4, lit=.42, skyk=dict(lo=(.055, .07, .13), mid=(.03, .04, .085), hi=(.008, .012, .035), e=.6, cloud=.6, name='skn')); city(c, -13.6, -5.4, 6.4, seed=9, lit=.36, sky_=False, far=False)
    street_things(c, 1, 2.2, (-2.3, 2.5)); wires(c, 4.4, 5.4, 3); L1, P1 = lamp(c, .86, 1.75, 2.42, 1500, (1, .70, .40), -1); L2, P2 = lamp(c, -3.6, 1.8, 3.35, 620, (1, .70, .40), 1); L3, P3 = lamp(c, 6.6, 1.8, 3.35, 620, (1, .70, .40), -1); L4, P4 = lamp(c, -7.6, 1.8, 3.35, 420, (1, .70, .40), 1)
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',)); sc_ = ride(c); ph = bigphone(c, pic_call(), .185, True); g = Grip('hh', c, MATS['heroB']); bl = gloss('blood', (.42, .008, .012), .16); MI = Mist(.075, low=(.5, .30), far=16.)
    SLAM, HIT, RING = -23., -21.5, -21.   # shoulder on the road, bike on the kerb, the phone lights up
    BOX = (-.17, -1.40, .0); bx = pizza_box(c, BOX, .34, .31, 30); SL = [((-.20, -1.43, .02), 2.4, 1), ((.13, -1.74, .012), .5, -1), ((.70, -1.15, .012), -2.3, 1), ((-.80, -.62, .012), -1.2, -1), ((.80, -.30, .012), 1.4, 1), ((-.20, -1.86, .012), 2.3, -1)]; sl = [grp(c, lambda k=k: slice_(c, (0, 0, 0), 0., .23, 44, (0, 0), k)) for k in range(len(SL))]
    AIR = [((-3.55, .75, 1.72), .95, .97), ((-3.05, -.55, 1.30), .50, .98), ((-3.10, .55, 1.95), .62, 1.05), ((-5.00, 1.10, 1.30), 1.10, 1.22), ((-3.60, 1.35, 1.52), .60, 1.10), ((-5.20, -.70, .50), .44, .92)]   # where each slice is in picture 1, when it lands, when it lies still. The first flies high and drops back into the box. None may touch him or hang in front of his legs (tried out with numbers)
    back = light('SPOT', (-1.6, 2.6, 3.0), (.1, -.5, .2), 900, COOL, .25, c, 50, .5); key = light('SPOT', (1.9, -2.6, 3.2), (-.1, -.5, .2), 330, (.62, .74, 1), .3, c, 40, .6); pl = light('AREA', (.3, -1.3, .35), (.0, -.5, .35), 5, (.5, .74, 1), .2, c); hd = light('SPOT', (0, 0, 0), (1, 0, 0), 420, (1, .88, .66), .05, c, 46, .8); L0 = [(o, o.location.copy()) for o in (back, key)]
    for L in (back, key, pl, hd, L1): L.visible_glossy = False
    kn = [new(ball(), bl, c, 999) for _ in range(5)]; dr = [new(ball(), bl, c, 999) for _ in range(7)]; lampm = MATS['scohl'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    WM, SK = Spray(), Spray(hot=True)
    for k in range(int(sH / .03) + 2):   # sparks where the bar and the footboard scratch the road, water from under the body of the bike
        s_ = -.06 + k * .03; P_, yw, ro = bike(max(0, s_)); Q = rigid(yw, ro); u = 1 - max(0, s_) / sH * .5
        for q, n_ in (((.45, -.36, .95), 26), ((.10, -.20, .28), 12), ((-.86, -.24, .95), 17)): p_ = P_ + Q @ V(q); SK.burst(s_, (p_.x, p_.y, .03), (.75, -.35 + .5 * (k % 2), .62), int(n_ * u) + 1, 4.6 * u, 60 + k * 3 + int(q[0] * 9), .40)
        WM.burst(s_, (P_.x + .2, P_.y - .30, .04), (.8, -.55, .65), int(34 * u), 3.0 * u, 40 + k, .45, .0055, .12 * u if k % 2 else 0)
    WM.burst(sH, SP + V((-.75, -.35, .1)), (-.5, -.7, 1.0), 420, 3.4, 77, .5, .0065, .8); SK.burst(sH, SP + V((-.6, -.2, .15)), (-.2, -.8, 1.0), 130, 3.6, 78, .5)
    for s_, j, d, n_, v_, m_ in ((.300, 'fh', (.6, -.3, 1), 60, 1.9, .2), (.312, 'nh', (.6, -.3, 1), 60, 1.9, .2), (.462, 'fs', (.8, -.55, .9), 900, 4.0, 1.), (.466, 'neck', (-.2, .8, .9), 300, 2.8, .7), (.489, 'fp', (.3, -.9, .9), 560, 3.2, .9), (.509, 'nf', (.5, -.7, 1), 220, 2.6, .4), (.512, 'ff', (-.4, -.6, 1), 170, 2.2, .3)): p_ = FL(s_)[0][j]; WM.burst(s_, (p_.x, p_.y, .03), d, n_, v_, int(s_ * 997), .5, .0068, m_)   # hands, shoulder, hip, feet
    for k in range(20): s_ = .52 + k * .04; J_ = FL(s_)[0]; u = (1 - k / 20) ** .8; p_ = J_['neck'].lerp(J_['hip'], .2 + .5 * (k % 3) / 2); WM.burst(s_, (p_.x + .12, p_.y - .06, .03), (.8, -.45 if k % 2 else .5, .55), int(130 * u) + 4, 3.0 * u + .4, 90 + k, .42, .0055, .22 * u)   # the wave he pushes in front of him
    for (q, _, _), (p_, T1, T2) in zip(SL, AIR): v_ = (V(q) - V(p_)) / (T1 + (T2 - T1) / 2); WM.burst(T1, (p_[0] + v_.x * T1, p_[1] + v_.y * T1, .02), (.5, 0, 1), 44, 1.4, int(T1 * 1000), .8, .0045)
    BA, BT = (-3.02, -.12, 1.62), (.52, 1.0); v_ = (V(BOX) - V(BA)) / (BT[0] + (BT[1] - BT[0]) / 2); WM.burst(BT[0], (BA[0] + v_.x * BT[0], BA[1] + v_.y * BT[0], .02), (.4, -.3, 1), 160, 1.9, 131, .8, .0055, .3); PA, PT = (-3.62, .05, 1.42), (.60, 1.14); PH = V((.36, -1.30, .185)); v_ = (PH - V(PA)) / (PT[0] + (PT[1] - PT[0]) / 2); WM.burst(PT[0], (PA[0] + v_.x * PT[0], PA[1] + v_.y * PT[0], .02), (.5, -.2, 1), 80, 1.6, 132, .8, .005, .2); WM.done(); SK.done()
    dark, way = _I.new('RGB', (480, 960), (3, 5, 9)), way_screen()
    def upd(t, a):
        r = beat(t); s = tau(t); tick(s + 3); P_, yw, ro = bike(s); R_ = rigid(yw, ro); sc_(P_, tuple(R_.to_euler())); HL = P_ + R_ @ V((.66, 0, .97)); HD = (R_ @ V((1, 0, -.02))).normalized(); lit = K(r, (RING - .06, 0., 'l'), (RING + .06, 1.)); gone = K(r, (-18.6, 0.), (-18.2, 1., 'l'))
        fl_ = 1. if r < HIT else K(r, (HIT, .1, 'l'), (HIT + .1, .1), (HIT + .14, .9, 'l'), (HIT + .22, .15, 'l'), (HIT + .4, .2), (HIT + .45, 1., 'l'), (HIT + .6, .35, 'l'), (HIT + .8, .95), (99, .95)); hd.location = HL + HD * .04; hd.rotation_euler = HD.to_track_quat('-Z', 'Y').to_euler(); hd.data.energy = 420 * fl_; lampm.default_value = 9 * fl_
        puls = 1. if ((t * 1.98) % 1) < .55 else 0.; bz = math.sin(t * 160) * puls * .0035 * lit * (r < -18.6); repaint('call', call_screen(t, gone) if lit > .99 else (dark if PT[0] < s < PT[0] + .3 and int(s * 30) % 3 != 1 else way) if lit <= 0 else _I.blend(way, call_screen(t, 0.), lit)); post = []
        # ---- lying, lifting the head, reaching: keyed. Before that the calculated fall, the two melt into each other while he comes to rest
        root, yaw = V((-.52, -.10, 0)), -38 * D; f = V((math.cos(yaw), math.sin(yaw), 0)); s_ = V((f.y, -f.x, 0)); on = lambda q: root + f * q[0] + s_ * q[1] + V((0, 0, q[2])); shv = .004 * math.sin(t * 31) + .003 * math.sin(t * 47); u = r - .5 if r < -20 else -20.5 + (r + 20) * 1.25
        q = P(lean=Sp(u, (-21.5, 89.), (-20.8, 89.), (-20.4, 69.), (-20.1, 66.)), nk=Sp(u, (-21.5, 0.), (-20.85, 0.), (-20.5, -34.), (-20.2, -52.), (-19.5, -46.), (-19, -52.)), nth=Sp(u, (-21.5, -87.), (-20.2, -86.)), nkn=Sp(u, (-21.5, 6.), (-20.2, 4.)), fth=Sp(u, (-21.6, -90.), (-20.8, -88.), (-20.2, -62.)), fkn=Sp(u, (-21.6, 14.), (-20.8, 12.), (-20.2, 52.)))
        nh = on(Sp(u, (-21.5, (.84, .26, .05)), (-20.85, (.84, .26, .05)), (-20.5, (.62, .30, .06)), (-20.2, (.30, .22, .045)), (-19.95, (.252, .187, .045)))); fh = on(Sp(u, (-21.5, (.86, -.2, .05)), (-20.8, (.86, -.2, .05)), (-20.3, (.84, -.02, .12)), (-19.95, (1.0, .06, .27)), (-19.65, (.93, .08, .14)), (-19.1, (1.14, .166, .25)), (-18.8, (1.14, .166, .25)), (-18.5, (1.16, .17, .20)))) + V((0, 0, shv if u > -20.6 else 0))
        J = h.pose(q, (root.x, root.y), yaw, rz=.158, nh=tuple(nh), fh=tuple(fh), breath=.3); m_ = ss((t - 1.68) / .30); JF, fr, sd = FL(s)
        if m_ < 1:
            sk = V((-f.y, f.x, 0)); J = {k: JF[k].lerp(J[k], m_) for k in J}; [setattr(J[k], 'z', max(J[k].z, .055)) for k in ('ne', 'fe', 'nh', 'fh')]; h.draw(J, fr, sd.lerp(sk, m_).normalized())
        grip = t > 1.86; [setattr(o, 'hide_render', not grip) for o in g.objs + kn]; h.hand['f'].hide_render = grip
        if grip:
            W = V(J['fh']); w_ = ss((u + 20.7) / .6); fw = (PH + V((-.03, 0, .03)) - W).normalized(); fw = (V((f.x, f.y, -.05)) * (1 - w_) + fw * w_).normalized(); up_ = V((0, 0, 1)).lerp(V((-.25, -.35, .9)), w_); g.lay(W + fw * .06, fw, up_, W, spread=.32, curl=-.35 + .5 * K(u, (-19.95, 0.), (-19.65, 1.), (-19.2, 0.))); g.fine(True); n = up_.normalized(); sd_ = n.cross(fw).normalized()
            for o, (e, v, a_, b_) in zip(kn, ((.030, -.012, .026, .017), (.052, .006, .020, .013), (.012, .012, .016, .011), (.070, -.020, .012, .008), (-.006, -.020, .010, .016))): o.matrix_world = Matrix.Translation(W + fw * e + sd_ * v + n * .034) @ Matrix((fw, sd_, n)).transposed().to_4x4() @ Matrix.Diagonal((a_, b_, .006, 1))   # one graze over the back of the hand, not a row of beads
        hd_ = V(J['head']); view = (V((.35, -3.6, 1.0)) - hd_).normalized()
        for o, (e, v, a_, b_) in zip(dr, ((-.34, .52, .030, .017), (-.26, .47, .022, .013), (-.40, .45, .017, .012), (-.30, .40, .008, .020), (-.30, .30, .0055, .024), (-.29, .21, .005, .022), (-.285, .15, .0085, .012))):   # one scrape on the forehead, one drop runs down from it
            q = (view + V((e, 0, v))).normalized(); o.hide_render = u < -20.7; o.matrix_world = Matrix.Translation(hd_ + q * .1545) @ q.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((a_, b_, .004, 1))
        # ---- what flew off: box, slices, phone, each on its own way
        p_, k = toss(s, BA, BOX, *BT); w = max(0., 1 - s / BT[0]); bx(p_, (-2.6 * w, 1.9 * w, .34 - 2.6 * w - .9 * k * k * (s >= BT[0])))
        for q_, (q, a_, sg), (p0, T1, T2) in zip(sl, SL, AIR): p_, k = toss(s, p0, q, T1, T2, .012, .15); w = max(0., 1 - s / T1); q_(p_, (Euler((0, 0, .5 * sg * w)).to_matrix() @ Euler(((1.25 + .45 * math.sin(s * 9 + a_)) * min(1, w * 3.2), .35 * sg * math.sin(s * 7) * w, 0)).to_matrix() @ Euler((0, 0, a_ + 4.2 * sg * w + .8 * sg * k * k * (s >= T1))).to_matrix()).to_euler())
        p_, k = toss(s, PA, PH, PT[0], PT[1], PH.z); w = max(0., 1 - s / PT[0]); e = s - PT[1]; wb = .20 * math.exp(-e * 7) * math.sin(e * 26) if e > 0 else 0.; tm = s - PT[0]; ph(p_ + V((bz, 0, .010 * abs(math.sin(tm * 30)) * k * (tm > 0))), (-.20 * (1 - w) + 7.4 * w + wb * .5, .10 + 2.4 * w + wb + .25 * k * math.sin(tm * 21) * (tm > 0), .16 - (2.6 * k * k if tm > 0 else 2.6)))
        for o, l0 in L0: o.location = l0 + (V((JF['hip'].x + .52, (JF['hip'].y + .10) * .6, 0)) if s < 1.6 else V((0, 0, 0)))
        key.data.energy = 330 + 620 * max(0., 1 - s * .8); back.data.energy = 900 + 1500 * max(0., 1 - s * .8); pl.data.energy = 6 * lit * (1 + .25 * math.sin(t * 40) * puls) * (1 - .6 * gone); pl.location = (.3, -1.3, .35); pl.rotation_euler = (V((0, -.5, .35)) - V((.3, -1.3, .35))).to_track_quat('-Z', 'Y').to_euler()
        jt = kick(t, [at_(SLAM)], .075, 10, 7) + kick(t, [at_(HIT)], .030, 11, 7); w = max(0., 1 - t / 1.2); jx, jz = osc(t, 7.3, .012 * w), osc(t, 9.1, .014 * w, .3)
        path = lambda r: Sp(r, (-24, (-2.62, -2.26, .42, -4.30, .75, .82, 55.)), (-23.45, (-1.44, -2.48, .37, -2.96, .50, .63, 51.)), (-23, (-.80, -2.78, .33, -2.02, .24, .44, 49.)), (-22.2, (.02, -3.25, .42, -.82, .08, .42, 48.)), (-21.5, (.44, -3.62, .58, .15, .08, .54, 51.)), (-21, (.50, -3.72, .68, .16, .09, .61, 49.)), (-20.2, (.48, -3.80, .88, .12, .11, .67, 46.)), (-19.5, (.36, -3.72, 1.02, .02, .09, .69, 44.)), (-18.7, (.34, -3.45, .99, .05, -.08, .61, 42.)), (-17.8, (.36, -3.05, .86, .14, -.42, .49, 39.)), (-13, (.37, -2.75, .78, .18, -.55, .44, 38.)))
        way_ = lambda t_: (lambda s_, c_: [onpic(p, c_) for p in [*FL(s_)[0].values(), bike(s_)[0], toss(s_, BA, BOX, *BT)[0], toss(s_, PA, PH, PT[0], PT[1], PH.z)[0], *(toss(s_, p0, q, T1, T2, .012, .15)[0] for (q, _, _), (p0, T1, T2) in zip(SL, AIR))]])(tau(t_), (lambda c: (c[:3], c[3:6], c[6]))(path(beat(t_)))); mb = 0 if os.environ.get('NOBLUR') or t > 1.75 else subs(way_, t); cm = path(r)
        cm = (tuple(V(cm[:3]) + V((jt * .5 + jx, 0, jt + jz))), tuple(V(cm[3:6]) + V((-jt * .3 + jx * .6, 0, jt * .6 + jz * .6))), cm[6]); roll = Sp(r, (-24, -13.), (-23, -7.), (-22, -3.), (-21, -5.), (-13, -5.)) + 40 * jt
        W3 = [(P1, (1, .72, .42), 2.6), (P2, (1, .72, .42), 2.0), (P3, (1, .72, .42), 1.8), (P4, (1, .72, .42), 1.6), (V((0, 4.6, 1.2)), (1, .6, .3), 2.0), (V((-7, 4.6, 1.2)), (1, .6, .3), 1.6), (PH, (.5, .74, 1), .05 * lit)] + [(HL + HD * q, (1, .88, .66), .55 * fl_) for q in (.4, 1., 1.7)]
        x_ = cm[1][0]; sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=3000, box=(x_ - 5., x_ + 5.5, -3., 5), slant=.16, top=6.5, near=1.5 if t < 2 else 1.2); body = capsules(J); bodies = [(J['ns'], .08), (J['fs'], .08), (P_ + V((0, 0, .25)), .2), (J['head'], .16)]
        LA = [source(P1 - V((0, 0, .1)), (1, .66, .36), .9, to=(P1.x, P1.y - .6, 0), ang=120, reach=6), source(P2, (1, .66, .36), .7, to=(P2.x, P2.y - .8, 0), ang=120, reach=6), source(P3, (1, .66, .36), .6, reach=5), source(P4, (1, .66, .36), .5, reach=5), source((-1.6, 2.6, 3.0), COOL, .10, to=(.1, -.5, .2), ang=50, reach=8), source(HL + HD * .05, (1, .86, .60), (1.5 if s < 1.2 else 3.2) * fl_, to=tuple(HL + HD * 3), ang=44, reach=6, core=.35, soft=.8), source(PH + V((0, -.03, 0)), (.42, .66, 1), .006 * lit, reach=1.2)]
        rain = lambda p: sm.paint(p, s + 3, cm[0], bodies, speed=1.); wet = lambda p: (WM.paint(p, s, sm.lit, sm.z), SK.paint(p, s, None, sm.z)) if s < 2.4 else None
        return dict(cam=cm, roll=roll, sub=2, soft=t > 3.45, travel=t > 1.75, mb=mb, whip_max=160 if t > 1.75 else 0, caps=[('CHAT', CH, t)] if t >= CH.show[0] else [], air=dict(focus=5.0, blur=1.6, top=.85, sat=1.10, gain=1.34, halos=[(HL + HD * .02, .16, (1, .88, .66), .55 * fl_), (P1, .30, (1, .74, .44), .40), (P2, .28, (1, .74, .44), .32), (P3, .30, (1, .74, .44), .30)]), pre=[sm.depth, MI.grab], post=[lambda p: MI.paint(p, t, LA, body), wet, rain], figs=dict(hero=h), held=[])
    return upd
# ---------- mom's home: one table, three chairs, one window ----------
SEAT = (-.50, 0., .50)
def home(c, mood):
    """mood: 'ill' (night, one lamp), 'kid' (golden evening, years ago), 'gone' (cold night, one candle)"""
    kid, gone = mood == 'kid', mood == 'gone'; world({'ill': (.10, .11, .18), 'kid': (.45, .28, .15), 'gone': (.07, .10, .19)}[mood], {'ill': .30, 'kid': .42, 'gone': .30}[mood])
    wl = paint('wall', (.40, .29, .20), (.42, .36, .28), (.33, .22, .155), None, .5 if kid else .9); tr = wood('trim', (.42, .33, .25), 0, rough=.5, worn=.8); fl = wood('floor', (.22, .125, .075), 1, True, .4, .9, .3, 0); Y1 = 1.75; X0 = -.98   # X0 = middle of the window
    rbox((0, -1.5, -.05), (8, 7, .1), fl, c, idx=3, r=0); b = Batch(c, 1); [b.box(q, w, wl, r=.002) for q, w in (((X0 - 1.72, Y1 + .1, 1.8), (2.5, .2, 3.8)), ((1.86, Y1 + .1, 1.8), (4.72, .2, 3.8)), ((X0, Y1 + .1, .50), (.96, .2, 1.2)), ((X0, Y1 + .1, 3.05), (.96, .2, 1.3)))]; b.done()
    b = Batch(c); lo = paint('wains', (.21, .27, .26), (.4, .3, .2), age=.9); b.box((0, Y1 - .02, .48), (8, .03, .96), lo, r=.002); b.box((0, Y1 - .045, .98), (8, .07, .055), tr); [b.box((-3 + i * .44, Y1 - .04, .5), (.36, .02, .74), lo, r=.006) for i in range(15)]
    for s in (-1, 1): b.box((X0 + s * .50, Y1 - .03, 1.75), (.075, .09, 1.42), tr)
    b.box((X0, Y1 - .03, 2.44), (1.12, .1, .09), tr); b.box((X0, Y1 - .06, 1.075), (1.14, .18, .05), tr); b.box((X0, Y1 + .02, 1.75), (.035, .04, 1.35), tr); b.box((X0, Y1 + .02, 1.95), (.96, .04, .035), tr); b.done()
    if kid: sk = gloss('sunset', (1, .44, .13), .6, 1.7, var=.12); rbox((X0, Y1 + .5, 1.75), (1.6, .02, 1.8), sk, c, idx=2, r=0).visible_shadow = False
    else: card(c, (X0 + .05, Y1 + .32, 1.75), 1.25, 1.55, pic_night(), idx=2).visible_shadow = False; MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .85
    g = rbox((X0, Y1 + .06, 1.75), (.94, .008, 1.34), glass('pane', (.9, .95, 1), .02), c, idx=2, r=0); g.visible_shadow = g.visible_diffuse = False
    if not kid:   # rain on the pane
        b = Batch(c, 999); dw = glass('dew', (.8, .9, 1), .02, .12, .6); rn = random.Random(8)
        for _ in range(130): x, z = X0 + rn.uniform(-.46, .46), rn.uniform(1.1, 2.4); q = rn.uniform(.003, .0075); b.blob((x, Y1 + .05, z), (q, .003, q * 1.4), dw, 8); rn.random() < .22 and b.tube((x, Y1 + .05, z), (x + rn.uniform(-.006, .006), Y1 + .05, z + rn.uniform(.05, .2)), .0022, dw, 5)
        b.done()
    cu = cloth('curt', (.36, .15, .10)); [sheet(c, X0 + s * .66, X0 + s * .36, .98, 2.56, Y1 - .13, cu, 5, .032, .3, 2 + s) for s in (-1, 1)]; b = Batch(c); rd = metal('rodm', (.5, .34, .12), .3, .4); b.tube((X0 - .74, Y1 - .13, 2.58), (X0 + .74, Y1 - .13, 2.58), .014, rd); b.done()
    counter(c, .62, 2.3, Y1 - .33); shelf(c, 1.12, 1.95, .74, y=Y1, items='jars', empty=.7, seed=4); shelf(c, 1.12, 1.55, .74, y=Y1, items='books' if kid else 'jars', empty=.6, seed=9)
    b = Batch(c); b.box((.09, Y1 - .10, 1.56), (.56, .2, .03), wood('shelfw', (.34, .19, .1), 0)); [b.box((.09 + s * .2, Y1 - .06, 1.50), (.02, .1, .1), metal('iron', (.05, .055, .07), .45, .5)) for s in (-1, 1)]; b.done()
    table2(c, 0, 0, 1.62, .66, .76, (.36, .19, .095)); [chairf(c, x, .52) for x in SEAT]; BL = lamp_cord(c, (0, -.02, 2.16), col=(.40, .10, .06), w=.2, e={'ill': 8, 'kid': 9, 'gone': .02}[mood]); return BL
def photo(c, x=.03, y=1.63, z=1.578, gone=True, im=None):
    """her picture on the shelf above her chair. gone: a candle burns next to it"""
    from PIL import Image
    w, h = .235, .28; i = nid(); b = Batch(c, i); fr = wood('frw2', (.16, .08, .04), 0, rough=.3); t = .028; zc = z + h / 2 + t; [b.box((x + s * (w / 2 + t / 2), y, zc), (t, .03, h + 2 * t), fr) for s in (-1, 1)]; [b.box((x, y, zc + s * (h / 2 + t / 2)), (w, .03, t), fr) for s in (-1, 1)]; b.done(); im = im or picture('mompic', pic_mom(500).crop((40, 20, 460, 500)), .4, .10, .4); card(c, (x, y - .002, zc), w, h, im, idx=i)
    if not gone: return
    b = Batch(c); wx = gloss('wax', (.92, .86, .70), .4, .25, .4); cx = x + .20; b.turn((cx, y - .03, z), [(0, .045), (.012, .048), (.014, .03), (.016, .001)], metal('brass', (.7, .45, .14), .25, .1), 20); b.tube((cx, y - .03, z + .012), (cx, y - .03, z + .12), .019, wx, 16); [b.blob((cx + .018 * math.cos(q), y - .03 + .018 * math.sin(q), z + .10 - .02 * k), (.005, .005, .017), wx, 8) for k, q in enumerate((4.2, 5.1, 3.4))]; b.tube((cx, y - .03, z + .12), (cx, y - .03, z + .135), .002, gloss('blk', (.01, .01, .01)), 6); b.done()
    b = Batch(c, 999); b.turn((cx, y - .03, z + .128), [(0, .002), (.012, .0095), (.024, .0085), (.044, .003), (.055, .0003)], gloss('flame', (1, .62, .18), .5, 14), 14); b.done().visible_shadow = False; return V((cx, y - .03, z + .155))
SITF = P(nth=80, nkn=84, fth=78, fkn=84)
def s_envelopes(c, cam):
    """beats -13.32 to -8. She coughs on the boom, takes the last money out of MEDICINE (-11.7), carries it over and pushes it into FEES on beat -10, "ALL GOOD, SON.", the lamp goes out"""
    BL = home(c, 'ill'); m = Mum('mom', c, dress=TEAL_, emit=0.); bothsides(m); quiet_skin(('mom',), .5, .3); sw = Shawl(c); photo(c, x=.09, gone=False, im=pic_family()); MI = Mist(.05, far=8.)
    em = envelope(c, 'MEDICINE', (170, 22, 26), 0, .335); ef = envelope(c, 'FEES', (24, 40, 92), 3, .335, 3); pills(c, (-.405, -.25, .76)); nt = grp(c, lambda: [card(c, (.012 * k, .006 * k, .010 * k), .2, .1, pic_note(), rot=(0, .07 * k - .05, 0), curl=.05) for k in range(3)])
    b = Batch(c); tw = gloss('tissue', (.90, .90, .88), .9); rn = random.Random(5); [b.blob((.60 + rn.uniform(-.05, .05), -.02 + rn.uniform(-.05, .05), .785 + rn.uniform(-.005, .02)), (.035, .03, .024), tw, 9) for _ in range(7)]; [b.blob((.52 + rn.uniform(-.03, .03), .12 + rn.uniform(-.03, .03), .782), (.03, .028, .02), tw, 9) for _ in range(5)]; b.done()
    Lp = pool(c, (0, -.05, 2.10), (0, .02, .8), 115, (1, .74, .44), 96, .05); Lr = rim(c, (-1.0, 1.55, 2.2), (0, .3, 1.15), 260, COOL, 50); fr = light('AREA', (-1.4, -3, 2.0), (0, 0, 1.0), 46, (.55, .68, 1), 1.2, c); gh = Grip('mh', c, MATS['momB'], r=.0185)
    hk = cloth('hanky', (.42, .60, .74), (.9, .9, .9)); tis = Batch(c, fid()); [tis.blob((.030 * math.cos(k * 1.05) * (1 + .35 * (k % 2)), -.004 * (k % 3), .034 * math.sin(k * 1.05) - .012), (.036, .022, .032), hk, 14) for k in range(6)]; [tis.blob((x_, .0, z_), (.024, .016, .042), hk, 12) for x_, z_ in ((-.034, -.075), (.004, -.090), (.040, -.070))]; o = tis.done()
    rd_ = gloss('blood', (.42, .008, .012), .3); tb = Batch(c, 999); [tb.blob((x_, y_, z_), (w_, .010, h_), rd_, 14) for x_, y_, z_, w_, h_ in ((.016, -.019, -.012, .020, .015), (.030, -.017, -.022, .013, .012), (.006, -.015, -.060, .007, .010))]; o2 = tb.done()
    CO = (-13.32, -12.45, -8.75)   # she coughs: once on the boom, once more, and again when he is told that all is good
    def cough(r): return sum(math.exp(-max(0., r - k) * 2.6) * math.sin(min(1., max(0., r - k) / .10) * PI / 2) * (1 if i < 2 else .7) * (.72 + .28 * math.cos((r - k) * 21)) for i, k in enumerate(CO) if r >= k)
    def upd(t, a):
        r = beat(t); co = cough(r); br_ = .5 + .5 * math.sin(t * 3.1); tr = .0025 * math.sin(t * 37) + .002 * math.sin(t * 53); yaw = -PI / 2 + .10
        off = K(r, (-8.62, 1.), (-8.56, .25, 'l'), (-8.46, 1., 'l'), (-8.34, .9), (-8.30, .1, 'l'), (-8.22, .7, 'l'), (-8.16, .04, 'l'), (-8, .0)); BL.default_value = 8 * off; Lp.data.energy = 115 * off; fr.data.energy = 46 * (.25 + .75 * off)
        NT = V(Sp(r, (-13.32, (-.165, -.2195, .975)), (-11.95, (-.165, -.2195, .975)), (-11.38, (-.158, -.215, 1.075)), (-10.80, (.03, -.245, 1.09)), (-10.34, (.205, -.225, 1.10)), (-9.98, (.215, -.2035, .985)), (-8, (.215, -.2035, .985)))) + V((tr, 0, tr)); H = NT + V((.065, .03, .06)); go = K(r, (-11.9, 0.), (-10.9, 1.)); lean = mix(23., 13.5, go) + 7 * co + 1.2 * br_ + K(r, (-10.35, 0.), (-10, 3., 'i'), (-9.6, 0.)); q = add(SITF, lean=lean, nk=mix(11., 15., go) + 10 * co + K(r, (-9.7, 0.), (-9.2, -6.), (-8.8, -6.), (-8.6, 2.)))
        J = m.pose(q, (0, .46), yaw, rz=.60, nh=(-.075, .10, 1.11), fh=tuple(H)); hd = V(J['head']); J = m.pose(q, (0, .46), yaw, rz=.60, nh=tuple(hd + V((-.035, -.165, -.105 + .006 * co))), fh=tuple(H)); sw.put(J, yaw); nt(NT, (0, -.10 + .10 * math.sin((r + 11.4) * 2) * (0 < r + 11.4 < 1.4), -.10)); q_ = V(J['nh']) + V((.050, -.030, .012)); o.location = q_; o2.location = q_; o2.hide_render = r < -12.40
        pull = K(r, (-12.0, 0.), (-11.7, -.06), (-11.4, .05), (-11.0, 0.)); push = K(r, (-10.1, 0.), (-9.98, .07, 'i'), (-9.7, 0.)); sag = K(r, (-11.35, 0.), (-10.9, 1.)); em((-.165, -.24, .76), (-.10 - pull - .09 * sag, 0, .05)); ef((.215, -.22, .76), (-.10 - push, 0, -.07)); [setattr(k, 'hide_render', True) for k in gh.objs]
        sh = kick(t, [at_(-13.32)], .018, 9, 7) + kick(t, [at_(-10)], .010, 11, 9); w = Sp(r, (-13.32, (-.20, -3.35, 1.72, .02, .08, 1.18, 24.)), (-12.3, (-.23, -3.42, 1.78, .0, .04, 1.13, 26.2)), (-11.2, (-.28, -3.5, 1.86, -.02, 0, 1.085, 29.)), (-10, (-.27, -3.48, 1.85, .0, 0, 1.085, 28.6)), (-8, (-.22, -3.42, 1.80, .02, 0, 1.095, 26.8))); cm = (tuple(V(w[:3]) + V((sh * .4, 0, sh))), tuple(V(w[3:6]) + V((sh * .2, 0, sh * .6))), w[6])
        LA = [source((0, -.02, 2.10), (1, .70, .40), .50 * off, to=(0, 0, .7), ang=92, reach=3.2), source((-.98, 1.6, 1.8), COOL, .20, to=(0, -.6, .9), ang=80, reach=4)]
        return dict(cam=cm, travel=1, caps=pop('"ALL GOOD, SON."', (.5, .755), 1.7, t, at_(-9.6)), air=dict(focus=4.4, blur=1.5, top=.85, sat=1.1, gain=1.12), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J, .94))], figs=dict(hero=m))
    return upd
def people(c, kid):
    d = Actor('dad', c, **DADK); bothsides(d); quiet_skin(('dad',), .5, .3); return d
CAMT = ((0., -5.0, 1.72), (0., 0, 1.16), 29.)
def s_kid(c, cam):
    """what he sees in the wiped glass: the same table, three full plates, him between them"""
    home(c, 'kid'); d = people(c, 1); m = Mum('mom', c, dress=TEAL_, emit=0.); h = Actor('hero', c, sc=.66, **{**HERO, 'emit': 0.}); bothsides(m); bothsides(h); quiet_skin(('mom', 'hero'), .5, .3); [dinner(c, (x, -.10, .76), .34, True, k + 1) for k, x in enumerate(SEAT)]; b = Batch(c); wd = wood('cush', (.5, .2, .1), 0); b.box((0, .44, .57), (.36, .34, .16), cloth('cushc', (.2, .3, .5), (.6, .5, .4)), r=.03); b.done()
    pool(c, (0, -.05, 2.10), (0, .1, .8), 120, (1, .78, .48), 100, .06); beam(c, (-1.05, 2.6, 2.3), (.2, -.2, .7), 700, (1, .66, .32), 40); light('AREA', (0, -3.4, 2.2), (0, 0, 1), 46, (1, .80, .58), 1.6, c); MI = Mist(.05, far=8.)
    def upd(t, a):
        up = .5 + .5 * math.sin(t * 6); la = math.sin(t * 8); mo = math.sin(t * 4.5); y1, y2 = -PI / 2 + .55, -PI / 2 - .55; DJ = d.pose(add(SITF, lean=9 + 2.2 * la, nk=8 - 6 * la), (-.52, .46), y1, rz=.60, nh=(-.62, .02, .84), fh=(-.17, .30, 1.10)); MJ = m.pose(add(SITF, lean=12 + 1.5 * mo, nk=12 + 4 * mo), (.50, .46), y2, rz=.60, nh=(.13, .30, 1.12), fh=(.52, .04, .86)); J = h.pose(add(SITF, lean=4 + 3 * math.sin(t * 6), nk=-10 + 6 * math.sin(t * 6 + .6)), (0, .42), -PI / 2, rz=.72 + .018 * up, nh=(-.21, .20, 1.36 + .03 * up), fh=(.21, .20, 1.38 - .03 * up))
        LA = [source((0, -.02, 2.10), (1, .74, .44), .30, to=(0, 0, .7), ang=100, reach=3.2), source((-1.0, 1.9, 2.1), (1, .60, .26), 1.1, to=(.2, -.4, .7), ang=50, reach=4)]
        return dict(cam=((.34, -5.0, 1.72), (.34, 0, 1.12), 45.), air=dict(focus=6.2, blur=1.2, top=1., sat=1.15, gain=1.06, halos=[(V((x, -.1, .98)), .05, (1, .9, .75), .18) for x in SEAT]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA)], figs=dict(hero=h, mom=m, dad=d))
    return upd
def s_plates(c, cam):
    home(c, 'gone'); d = people(c, 0); h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .45, .35); [dinner(c, (x, -.12, .76), .34, True, k + 1) for k, x in enumerate(SEAT)]; shawl_on_chair(c, 0, .52); CN = photo(c); T1, T2 = Trails(c), Trails(c, 2, .155 * 1.06); MI = Mist(.055, far=8.)
    cl = light('POINT', tuple(CN + V((0, -.03, .01))), None, 9, (1, .60, .25), .02, c); pool(c, (.10, .9, 2.35), (0, .30, .9), 46, (1, .66, .34), 74, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.0), 330, COOL, 60); ke = light('AREA', (-1.7, -1.8, 2.3), (.1, .1, 1.0), 30, (.46, .60, 1), .9, c); wm = light('AREA', (.2, -1.0, 1.75), (0, .1, .8), 5, (1, .72, .42), .5, c); wm.data.energy = 13
    gd, gh = Grip('gd', c, MATS['dadB']), Grip('gh', c, MATS['heroB']); gf = Grip('gf', c, MATS['dadB'])
    def upd(t, a):
        sob = math.sin(t * 4.2) + .4 * math.sin(t * 9); y1, y2 = -PI / 2 + .42, -PI / 2 - .50; C = V((-.02, .13, .872))
        DJ = d.pose(add(SITF, lean=15 + .8 * sob, nk=12 + sob), (-.50, .46), y1, rz=.60, nh=(-.60, .06, 1.0), fh=tuple(C + V((-.03, .01, -.012)))); hd = V(DJ['head']); fc = hd + V((-.045, -.150, -.055)); DJ = d.pose(add(SITF, lean=15 + .8 * sob, nk=12 + sob), (-.50, .46), y1, rz=.60, nh=tuple(fc + V((.02, -.03, .035))), fh=tuple(C + V((-.03, .01, -.012))))
        J = h.pose(add(SITF, lean=19, nk=14), (.47, .44), y2, rz=.60, nh=tuple(C + V((.018, -.012, .040))), fh=(.60, .02, .845)); T1.put(J['head'], y2, .25, .85); [setattr(k, 'hide_render', True) for g in (gd, gh, gf) for k in g.objs]
        T2.put(DJ['head'], y1, .45, .85, start=.0)
        LA = [source(CN, (1, .62, .28), .10, reach=2.2, core=.02), source((-.98, 1.6, 1.9), COOL, .34, to=(.1, -.6, .8), ang=80, reach=4.5)]
        return dict(cam=CAMT, caps=pop('GO HOME FOR DINNER.', (.5, .745), 1.6, t, at_(3)), air=dict(focus=6.2, blur=.9, top=.85, sat=1.06, gain=1.14), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J) + capsules(DJ, 1.06))], figs=dict(hero=h, dad=d))
    return upd
# ---------- the mirror ----------
GW, GH, GZ = 1.36, 1.86, 1.86   # the glass: width, height, middle
def glass_picture(n=1., k_=(0, 0)):
    """the foggy mirror as one picture: fog, his blurred reflection behind it, and the wiped stripe with the memory in it. n = how far the third wipe has come"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 1360, 1860; X = lambda x: (x / GW + .5) * W; Z = lambda z: (.5 - (z - GZ) / GH) * H; rf = Image.new('RGB', (W, H), (18, 26, 40)); d = ImageDraw.Draw(rf)
    d.rounded_rectangle((X(-.02), Z(1.42), X(.42), Z(.9)), 90, fill=(176, 78, 16)); d.ellipse((X(.03), Z(1.80), X(.37), Z(1.46)), fill=(196, 200, 206)); d.line((X(.03), Z(1.34), X(-.20), Z(1.62), X(-.10), Z(1.9)), fill=(150, 154, 162), width=95, joint='curve'); d.rectangle((X(-.35), Z(2.80), X(.35), Z(2.72)), fill=(190, 220, 235))
    rf = np.asarray(rf.filter(ImageFilter.GaussianBlur(46)), np.float32); r = np.random.default_rng(6); nz = lambda a, b: np.asarray(Image.fromarray((r.random((a, b)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255
    fog = np.array((168, 186, 196), np.float32) * (.62 + .5 * nz(9, 7) * .6 + .25 * nz(40, 30)); A = rf * .62 + fog * .55
    A += (np.asarray(Image.fromarray((r.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] - 128) * .07
    mem = Image.open(os.path.join(HERE, 'pics', 'mem.png')).convert('RGB'); mw, mh = mem.size; bw, bh = W, int(W * mh / mw); M = Image.new('RGB', (W, H), (60, 34, 18)); zc = Z(1.955); M.paste(mem.resize((bw, bh), Image.LANCZOS), (0, int(zc - bh / 2))); M = np.asarray(M, np.float32) * 1.12
    s = Image.new('L', (W, H), 0); d = ImageDraw.Draw(s); rn = random.Random(3); N = 60   # the stripe: a wide sweep of the forearm, from the left up to his hand on the right
    P0 = [(X(-.60 + 1.22 * i / N * n), zc + (52 * math.cos(i / N * PI) + 10 * math.sin(i * .5))) for i in range(N + 1)]
    for x, y in P0: q = 262 + 14 * math.sin(x * .02) + 8 * math.sin(x * .071); d.ellipse((x - 150, y - q, x + 150, y + q), fill=255)
    for i in range(26): y = zc - 285 + i * 22; x = P0[-1][0] + 118 + rn.uniform(-26, 30); d.line((x - 120, y, x + rn.uniform(0, 40), y - rn.uniform(0, 14)), fill=235, width=rn.randint(7, 17))
    runs = []
    for i in range(17):   # water runs down from the lower edge
        x = X(-.62 + 1.24 * n * rn.random()); y0 = zc + 235; L = rn.uniform(60, 420) * (1 if rn.random() < .6 else .4); w = rn.uniform(5, 11); pts = [(x + 5 * math.sin(j * .8 + i), y0 + L * j / 12) for j in range(13)]; d.line(pts, fill=230, width=int(w), joint='curve'); runs.append((pts[-1], w))
    m = np.asarray(s.filter(ImageFilter.GaussianBlur(5)), np.float32)[..., None] / 255; ed = np.asarray(s.filter(ImageFilter.GaussianBlur(16)), np.float32)[..., None] / 255; A = A * (1 + .55 * np.clip(ed * (1 - m) * 2, 0, 1)); out = A * (1 - m) + M * m; im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    def bead(x, y, q): d.ellipse((x - q, y - q * 1.25, x + q, y + q * 1.25), fill=(24, 34, 46, 120)); d.ellipse((x - q * .8, y - q * .2, x + q * .8, y + q * 1.1), fill=(196, 214, 224, 90)); q > 5 and d.ellipse((x - q * .45, y - q * .8, x, y - q * .3), fill=(255, 255, 255, 230))
    [bead(x, y, w * 1.15) for (x, y), w in runs]
    for _ in range(420): x, y = rn.uniform(0, W), rn.uniform(0, H); bead(x, y, rn.uniform(1.6, 5.5)) if m[int(y), int(x), 0] < .1 else None
    return im
W1, W2, W3 = -6, -4, -2   # the beats on which the hand is fastest
class Glass:
    """the foggy mirror, alive: call(r, hand x, his x, lamp 0-1, memory 0-1) -> picture. Three wipes (-6 to the right, -4 to the left, -2 to the right), each clears one memory, the fog grows back from the edges before the next hand comes, water runs down from the lower edge"""
    A_, B_ = (-6.42, -4.42, -2.42), (-5.60, -3.60, -1.60); DIR = (1, -1, 1); BG = ((16, 18, 26), (12, 16, 20), (60, 34, 18)); W, H = 1360, 1860
    X = staticmethod(lambda x: (x / GW + .5) * 1360); Z = staticmethod(lambda z: (.5 - (z - GZ) / GH) * 1860)
    def __init__(s):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        W, H, X, Z = s.W, s.H, s.X, s.Z; r = np.random.default_rng(6); nz = lambda a, b: np.asarray(Image.fromarray((r.random((a, b)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255
        n1 = nz(9, 7); s.fog = np.array((168, 186, 196), np.float32) * (.62 + .5 * n1 * .6 + .25 * nz(40, 30)) * .55; s.fog += (np.asarray(Image.fromarray((r.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] - 128) * .07; s.nz = nz(26, 19)[..., 0]
        zc = s.zc = Z(1.955); s.F, s.D, s.R, s.mem = [], [], [], {}
        for k in range(3):
            im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); ph = (1.3, 2.6, 0.)[k]
            for i in range(-6, 67):
                u = i / 60; x = X(-.60 + 1.22 * u); y = zc + ((46 * math.cos(u * PI + .5) + 11 * math.sin(i * .42 + 1)) if k == 0 else (-44 * math.cos(u * PI) + 10 * math.sin(i * .47 + 2) + 6) if k == 1 else (52 * math.cos(u * PI) + 10 * math.sin(i * .5))); q = 262 + 14 * math.sin(x * .02 + ph) + 8 * math.sin(x * .071 + 2 * ph); d.ellipse((x - 150, y - q, x + 150, y + q), fill=255)
            s.F.append(np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255); lo = im.resize((W // 8, H // 8), Image.BOX).filter(ImageFilter.GaussianBlur(15)); s.D.append(np.clip(np.asarray(lo.resize((W, H), Image.BICUBIC), np.float32) / 255 * 2 - 1, 0, 1) + .22 * (s.nz - .5))
            rn = random.Random(3 + 9 * k); s.R.append([(X(-.62 + 1.24 * rn.random()), rn.uniform(60, 420) * (1 if rn.random() < .6 else .4), rn.uniform(5, 11), i) for i in range(15)])
        s.edge = np.interp(np.arange(H), np.arange(0, H + 22, 22), np.random.default_rng(4).uniform(-34, 34, len(np.arange(0, H + 22, 22)))).astype(np.float32); s.xx = np.arange(W, dtype=np.float32)[None, :]
        B = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(B); rn = random.Random(3); [s.bead(d, rn.uniform(0, W), rn.uniform(0, H), rn.uniform(1.6, 5.5)) for _ in range(420)]; B = np.asarray(B, np.float32); s.bd, s.ba = B[..., :3], B[..., 3:] / 255
    def bead(s, d, x, y, q): d.ellipse((x - q, y - q * 1.25, x + q, y + q * 1.25), fill=(24, 34, 46, 120)); d.ellipse((x - q * .8, y - q * .2, x + q * .8, y + q * 1.1), fill=(196, 214, 224, 90)); q > 5 and d.ellipse((x - q * .45, y - q * .8, x, y - q * .3), fill=(255, 255, 255, 230))
    def memory(s, k, n):
        import numpy as np
        from PIL import Image
        n = max(0, min(44, n)); W, H = s.W, s.H; f = os.path.join(HERE, 'pics', 'mem', '%d_%02d.jpg' % (k + 1, n))
        if f not in s.mem: s.mem.clear(); im = Image.open(f).convert('RGB'); bh = int(W * im.size[1] / im.size[0]); M = Image.new('RGB', (W, H), s.BG[k]); M.paste(im.resize((W, bh), Image.LANCZOS), (0, int(s.zc - bh / 2))); s.mem[f] = np.asarray(M, np.float32) * 1.12
        return s.mem[f]
    def gate(s, k, r, hx):
        """how much of the glass this wipe has passed: up to a little beyond the hand"""
        import numpy as np
        if r < s.A_[k]: return None
        if r > s.B_[k] + .25: return 1.
        d = s.DIR[k]; xe = s.X(hx) + d * (96 + s.edge); return np.clip((xe[:, None] - s.xx) * d / 11, 0, 1)
    def __call__(s, r, hx, rx, lamp, glow):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
        W, H, X, Z = s.W, s.H, s.X, s.Z; q = 8; lo = Image.new('RGB', (W // q, H // q), (18, 26, 40)); d = ImageDraw.Draw(lo); e = rx - .23; Q = lambda *a: [v / q for v in a]
        d.rounded_rectangle(Q(X(-.02 + e), Z(1.42), X(.42 + e), Z(.9)), 11, fill=(176, 78, 16)); d.ellipse(Q(X(.03 + e), Z(1.80), X(.37 + e), Z(1.46)), fill=(196, 200, 206)); d.line(Q(X(.03 + e), Z(1.34), X((hx + e) / 2 - .10), Z(1.62), X(hx), Z(1.88)), fill=(150, 154, 162), width=11, joint='curve'); d.rectangle(Q(X(-.35), Z(2.80), X(.35), Z(2.72)), fill=(190, 220, 235))
        A = (np.asarray(lo.filter(ImageFilter.GaussianBlur(5.8)).resize((W, H), Image.BICUBIC), np.float32) * .62 + s.fog) * lamp; tot = np.zeros((H, W), np.float32); G = [s.gate(k, r, hx) for k in range(3)]; beads = []
        for k in range(3):
            if G[k] is None: break
            m = s.F[k] * G[k]; nx = s.A_[k + 1] if k < 2 else 9.; a = (r - s.B_[k] - .30) / (nx - s.B_[k] - .30)   # the fog comes back from the edges, a thin rest is left when the next hand arrives
            if k < 2 and a > 0: m = m * np.clip((s.D[k] - .80 * min(1, a) ** 1.2 + .16) / .16, 0, 1) * (1 - .25 * min(1, a))
            if k < 2 and G[k + 1] is not None: m = m * (1 - s.F[k + 1] * G[k + 1])
            dr = Image.new('L', (W, H), 0); d = ImageDraw.Draw(dr); out_ = 0
            for x, L, w, i in s.R[k]:
                u = (x / W) if s.DIR[k] > 0 else 1 - x / W; g = r - (s.A_[k] + (s.B_[k] - s.A_[k]) * u) - .15 - .35 * (i % 3) / 2
                if g <= 0: continue
                ln = L * (1 - math.exp(-g * 1.5)); y0 = s.zc + 235; pt = [(x + 5 * math.sin(j * .8 + i), y0 + ln * j / 12) for j in range(13)]; d.line(pt, fill=230, width=int(w), joint='curve'); (k == 2 or r < s.A_[k + 1] + .3) and beads.append((pt[-1], w)); out_ = 1
            if out_: dm = np.asarray(dr.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255; m = np.maximum(m, dm * (1 if k == 2 else max(0, 1 - max(0, r - s.A_[k + 1]) * 1.6)))
            n = int((r - s.A_[k]) * .50538 * 30); A = A * (1 - m[..., None]) + s.memory(k, n) * (glow * m)[..., None]; tot = np.maximum(tot, m)
        ed = np.asarray(Image.fromarray((tot * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC), np.float32) / 255; A *= (1 + .55 * np.clip(ed * (1 - tot) * 2, 0, 1))[..., None]; ba = s.ba * (1 - np.clip(tot * 3, 0, 1))[..., None]; A = A * (1 - ba) + s.bd * ba * max(lamp, .15); im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        if max(lamp, glow) > .3: [s.bead(d, x, y, w * 1.15) for (x, y), w in beads]
        return im, float(tot[::8, ::8].mean())
def s_mirror(c, cam):
    """beats -8 to 0. The tube light flickers on, he hangs over the basin, then his hand wipes the glass three times, one memory per wipe, on the beat. On -.6 the light and the memory die: black, the drop"""
    world((.07, .10, .18), .22); b = Batch(c, 1); rn = random.Random(5); T = [gloss('tl%d' % k, mul((.085, .16, .22), q), .14) for k, q in enumerate((1, .8, 1.18, .65))]; gr = wood('grt', (.03, .05, .07), 0); b.box((0, .10, 1.8), (4.4, .1, 4.4), gr); [b.box((-1.9 + x * .2 + (z % 2) * .1, .04, .1 + z * .2), (.19, .03, .19), T[min(3, int(rn.random() ** 2 * 4))], r=.01) for x in range(20) for z in range(18)]; b.done()
    GL = Glass(); mp = picture('mirr', _I.new('RGB', (GL.W, GL.H), (20, 26, 34)), .5, .85, .15); card(c, (0, -.012, GZ), GW, GH, mp, idx=2); F = wood('mfr', (.16, .085, .045), 2, worn=.9); [rbox(p, q, F, c, idx=4, r=.02) for p, q in (((-GW / 2 - .04, -.03, GZ), (.09, .07, GH + .17)), ((GW / 2 + .04, -.03, GZ), (.09, .07, GH + .17)), ((0, -.03, GZ + GH / 2 + .04), (GW + .17, .07, .09)), ((0, -.03, GZ - GH / 2 - .04), (GW + .17, .07, .09)))]
    b = Batch(c); ce, st = gloss('cer', (.62, .66, .68), .1), metal('stl', (.6, .62, .65), .2, .15); b.box((0, -.24, .82), (2.6, .5, .08), ce, r=.03); b.path([(-.38, -.10, .86), (-.38, -.10, 1.0), (-.38, -.24, 1.02), (-.38, -.28, .97)], .018, st); b.turn((-.60, -.16, .86), [(0, .04), (.11, .045), (.11, .038), (.01, .036), (.01, .0005)], gloss('cupb', (.6, .3, .08), .15), 24); b.done()
    b = Batch(c, 999); b.tube((-.36, -.10, 2.96), (.36, -.10, 2.96), .026, gloss('mtube', (.8, .92, 1), .3, 5.), 12); b.done(); tube_ = MATS['mtube'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .4, .45); g = Grip('gw', c, MATS['heroB'], r=.031); MI = Mist(.09, far=6.)
    tb = light('AREA', (0, -.16, 2.93), (.1, -.9, 1.3), 16, (.62, .80, 1), .6, c); mem = light('AREA', (-.08, -.03, 1.95), (.15, -1.0, 1.55), 26, (1, .66, .32), .9, c); mem.data.shape = 'RECTANGLE'; mem.data.size, mem.data.size_y = 1.1, .45; bk = light('SPOT', (-1.7, -2.6, 2.7), (.2, -.8, 1.3), 95, COOL, .2, c, 40, .6); mem.visible_glossy = False
    COLS, POW = ((.62, .76, 1), (.60, .78, .82), (1, .66, .32)), (17, 9, 26)
    def upd(t, a):
        r = beat(t); lamp = K(r, (-7.96, 0., 'l'), (-7.90, .8, 'l'), (-7.80, .06, 'l'), (-7.64, .12, 'l'), (-7.58, .95, 'l'), (-7.50, .30, 'l'), (-7.36, 1., 'l'), (-.62, 1.), (-.50, .22, 'l'), (-.42, .60, 'l'), (-.34, .0, 'l')) * (1 - .10 * (math.sin(t * 57) > .93)); glow = K(r, (-.86, 1.), (-.30, 0.))
        hx = Sp(r, (-8, -.50), (-6.42, -.50), (-6.30, -.485), (-6.0, -.10), (-5.76, .245), (-5.55, .295), (-4.42, .30), (-4.30, .285), (-4.0, -.10), (-3.76, -.45), (-3.55, -.50), (-2.42, -.50), (-2.30, -.485), (-2.0, -.10), (-1.76, .245), (-1.55, .295), (0, .30))
        hz = 1.90 + Sp(r, (-8, .0), (-6.4, -.02), (-6.0, .065), (-5.6, .0), (-4.4, -.02), (-4., .05), (-3.6, -.02), (-2.4, -.03), (-2., .065), (-1.6, .035), (-.9, .10), (0, .10)) - .09 * ss((r + .95) / .75); up = K(r, (-6.95, 0.), (-6.50, 1.))   # up: the hand leaves the basin and lands on the glass
        rx = Sp(r, (-8, -.16), (-7.0, -.17), (-6.35, -.30), (-6.0, -.13), (-5.68, .20), (-5.4, .235), (-4.45, .25), (-4.0, .04), (-3.68, -.25), (-3.4, -.275), (-2.45, -.285), (-2., -.13), (-1.68, .20), (-1.3, .232), (0, .23));
        bow = K(r, (-7.15, 1.), (-6.55, 0.)); sh_ = Sp(r, (-5.2, 0.), (-4.5, 2.), (-3.5, 9.), (-2.9, 13.), (-2.45, 6.), (-1.9, 0.), (-1.2, -5.), (0, -5.)); br_ = math.sin(t * 3.4) * (1 + bow); tw = Sp(r, (-8, 0.), (-6.4, -10.), (-6., 9.), (-5.5, 3.), (-4.45, 9.), (-4., -10.), (-3.5, -3.), (-2.45, -10.), (-2., 9.), (-1.4, 0.), (0, 0.))
        yaw = PI / 2 + .12 - .10 * (1 - K(r, (-1.7, 0.), (-1., 1.))) * (1 if rx < 0 else 0); W = V((hx - .02, -.075, hz + .06)); LN = V((rx - .20, -.36, .90)); W = LN.lerp(W, up) + V((0, -.14 * math.sin(up * PI), 0))
        J = h.pose(P(lean=9 + 21 * bow + .8 * br_ + .4 * sh_, nk=6 + 30 * bow + sh_ + .8 * br_, nth=4, nkn=4, fth=-6, fkn=4, tw=tw), (rx, -.80 + .02 * bow), yaw, rz=.80 - .03 * bow, nh=tuple(W + V((.02, -.05, -.06))), fh=(rx - .21 + .43 * (1 - K(r, (-7.0, 0.), (-6.4, 1.))), -.34, .93)); w = V(J['nh']); on = up > .55   # the hand stays open to the end (a fist seen from behind sat on his head like a bun); while the light dies the fingers claw at the glass and slide down
        h.hand['n'].hide_render = on; [setattr(o, 'hide_render', not on) for o in g.objs]
        if on: ti = Sp(r, (-6.4, -.30), (-6., .30), (-5.5, .10), (-4.4, .25), (-4., -.35), (-3.5, -.12), (-2.4, -.30), (-2., .30), (-1.5, .10), (0, .10)); u = ss((up - .55) / .45); g.lay(V((w.x, mix(w.y + .06, -.045, u), w.z + .07)), (ti, .0, 1), (0, -1, 0), w, spread=.24 + .06 * abs(ti), curl=.9 * K(r, (-1.25, 0.), (-.75, 1.))); g.fine(True)
        im, cov = GL(r, hx, rx, .05 + .95 * lamp, glow); repaint('mirr', im); k = 0 if r < -4.1 else 1 if r < -2.1 else 2; tube_.default_value = 5 * lamp; tb.data.energy = 16 * lamp; vis = min(1, cov * 3.2) * glow; mem.data.energy = POW[k] * vis; mem.data.color = COLS[k]; mem.location.x = -.08 if k != 1 else .12; bk.data.energy = 95 * (.35 + .65 * lamp) * (1 - .75 * K(r, (-.7, 0.), (-.3, 1.)))
        jt = kick(t, [at_(W1), at_(W2)], .010, 10, 8) + kick(t, [at_(W3)], .016, 10, 7)
        cm = Sp(r, (-8, (.02, -3.80, 1.50, .0, 0, 1.60)), (-6.9, (-.04, -3.52, 1.56, -.06, 0, 1.67)), (-6.3, (-.02, -3.40, 1.60, -.05, 0, 1.70)), (-5.6, (-.22, -3.16, 1.62, -.14, 0, 1.73)), (-4.5, (-.25, -3.02, 1.64, -.16, 0, 1.75)), (-3.6, (.08, -3.14, 1.62, .02, 0, 1.73)), (-2.5, (.11, -2.99, 1.64, .035, 0, 1.75)), (-1.6, (-.21, -3.14, 1.62, -.12, 0, 1.72)), (-.7, (-.24, -2.98, 1.63, -.14, 0, 1.735)), (0, (-.22, -3.15, 1.62, -.12, 0, 1.72)))
        LA = [source((0, -.12, 2.93), (.62, .82, 1), .25 * lamp, reach=2.2), source((-.05 if k != 1 else .12, -.06, 1.95), COLS[k], .28 * vis * POW[k] / 26, to=(.0, -2, 1.7), ang=140, reach=2.2)]
        return dict(cam=((cm[0] + jt * .6, cm[1], cm[2] + jt), (cm[3] + jt * .3, cm[4], cm[5] + jt * .5), 40.), air=dict(focus=3.6, blur=.0, top=.85, sat=1.08, gain=1.04), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J))], figs=dict(hero=h))
    return upd
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(at_(float(v)) * 30) / 30) for v in q[8:].split(','))]
R = Reel(__file__, dict(street=s_street, envelopes=s_envelopes, mirror=s_mirror, plates=s_kid if os.environ.get('KID') else s_plates), max_smear=.0)
if __name__ == '__main__': R.main()
