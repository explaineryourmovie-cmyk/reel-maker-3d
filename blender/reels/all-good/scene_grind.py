"""ALL GOOD, part B: the grind, beats 0 to 31 (12.13 to 27.80 s). One endless night: he gets up, rides, delivers, carries, washes, studies, and between the hits the same table at home, his plate waiting, mom weaker each time.
r = beats, 0 = the drop (timing.py). SHOTS + SETS + FX at the bottom are what the lead joins into scene.py.
stills: python3 scene_grind.py --beats=.1,1,2.5 --rs 1 --spp 8 --out /tmp/g"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as LEAD
from reelkit import onpic
from scene import *
from hitfx import dust, _px, _unit, _front, _far
from animefx import burst_lines, ring as shock_ring, keepz, manga2, whip
from liquid import Liquid, thrown, fan, drops
from wear import Wear, Ribbon, disc, stain, plain, GAUZE, cloth_
from grind_clock import DOOR, HILL
AT = at_
TAU = 2 * PI; UP = V((0, 0, 1)); CAPY = (.5, .745)
def night(n, t, a, b): return pop('NIGHT %d' % n, (.5, .15), 1.7, t, AT(a), AT(b))   # one month: night 1 .. night 30, then the first pay
def soon(t): return pop('"SOON, MOM."', (.5, .15), 1.95, t, AT(21.08), AT(22.74))   # his answer to the photo: it lands as he gets up and stays while the light takes the picture over to the desk
def hitk(r, beats, d=7.): return max([math.exp(-(r - b) * d) for b in beats if b <= r] or [0.])   # 1 on the beat, gone after about half a beat
def bump(t, beats, a=.02, f=15, d=9): return kick(t, [AT(b) for b in beats], a, f, d)
def Mx(p, yaw=0., tilt=0., pitch=0.): return Matrix.Translation(V(p)) @ Euler((0, 0, yaw)).to_matrix().to_4x4() @ Euler((0, pitch, 0)).to_matrix().to_4x4() @ Euler((tilt, 0, 0)).to_matrix().to_4x4()
def put_m(put, M): put(tuple(M.to_translation()), tuple(M.to_3x3().to_euler()))
def legs3(hip, nf, ff, yaw, sc=1.):
    """thigh and knee angles that bring both ankles to world points, forward knees"""
    f = V((math.cos(yaw), math.sin(yaw), 0)); o = {}; A, B = .42 * sc, .39 * sc
    for k, q in (('n', nf), ('f', ff)):
        d = V(q) - V(hip); dx, dz = d.dot(f), d.z; L = min(math.hypot(dx, dz), (A + B) * .998); ph = math.atan2(dx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); o[k + 'th'], o[k + 'kn'] = (ph + al) / D, (al + be) / D
    return o
def rigid(h, M):
    """turn a posed figure as one stiff body (rider and bike lean together). Limb skins live in world points, everything else has its own matrix"""
    L = [h.neck, h.trunk] + [q[k] for q in (h.arm, h.leg, h.foot, h.sole, h.slv, h.sho) for k in q]
    for q in L:
        if hasattr(q, 'o'): q.o.matrix_world = M
    for o in [h.head] + list(h.hand.values()) + list(h.strp.values()) + [q for q in (h.tee, h.pel) if q]: o.matrix_world = M @ o.matrix_world
    h.J = {k: M @ v for k, v in h.J.items()}; return h.J
def loose(h):   # back to normal posing after rigid()
    for q in [h.neck, h.trunk] + [q[k] for q in (h.arm, h.leg, h.foot, h.sole, h.slv, h.sho) for k in q]:
        if hasattr(q, 'o'): q.o.matrix_world = Matrix()
def hero(c, **k): h = Actor('hero', c, **{**HERO, 'emit': 0., **k}); bothsides(h); quiet_skin(('hero',)); return h
class Scrape:
    """the graze on his forehead from the fall. put(head, yaw, nod): sits on the face side"""
    S = ((-.34, .52, .030, .017), (-.26, .47, .022, .013), (-.40, .45, .017, .012), (-.30, .40, .008, .020), (-.30, .30, .0055, .024), (-.285, .19, .008, .012))
    def __init__(s, c, sc=1.): m = gloss('blood', (.42, .008, .012), .16); s.o = [new(ball(), m, c, 999) for _ in s.S]; s.sc = sc
    def put(s, hd, yaw, nod=0., side=1):
        f = V((math.cos(yaw) * math.cos(nod), math.sin(yaw) * math.cos(nod), -math.sin(nod))); sd = V((-math.sin(yaw), math.cos(yaw), 0)); u_ = sd.cross(f) * -1
        for o, (u, v, w, h) in zip(s.o, s.S): q = (f - sd * u * side + u_ * abs(v) * (1 if u_.z > 0 else -1)).normalized(); o.matrix_world = Matrix.Translation(V(hd) + q * .1545 * s.sc) @ q.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w, h, .004, 1))
# ---------- 0-2 the mirror is clean: him, now ----------
def s_gmirror(c, cam):
    world((.07, .10, .18), .20); rn = random.Random(5); T = [gloss('tl%d' % k, mul((.085, .16, .22), q), .14) for k, q in enumerate((1, .8, 1.18, .65))]; gr = wood('grt', (.03, .05, .07), 0); b = Batch(c, 1); x0, z0, z1 = GW / 2 + .03, GZ - GH / 2 - .03, GZ + GH / 2 + .03
    for q, w in (((-x0 - 1., .10, 1.8), (2., .1, 4.4)), ((x0 + 1., .10, 1.8), (2., .1, 4.4)), ((0, .10, (z0 - .4) / 2), (2 * x0, .1, z0 + .4)), ((0, .10, (z1 + 4.) / 2), (2 * x0, .1, 4. - z1))): b.box(q, w, gr, r=.001)
    for x in range(20):
        for z in range(18):
            px, pz = -1.9 + x * .2 + (z % 2) * .1, .1 + z * .2; k = T[min(3, int(rn.random() ** 2 * 4))]
            if abs(px) > GW / 2 + .055 or abs(pz - GZ) > GH / 2 + .055: b.box((px, .04, pz), (.19, .03, .19), k, r=.01)
    b.done(); F = wood('mfr', (.16, .085, .045), 2, worn=.9); [rbox(p, q, F, c, idx=4, r=.02) for p, q in (((-GW / 2 - .04, -.03, GZ), (.09, .07, GH + .17)), ((GW / 2 + .04, -.03, GZ), (.09, .07, GH + .17)), ((0, -.03, GZ + GH / 2 + .04), (GW + .17, .07, .09)), ((0, -.03, GZ - GH / 2 - .04), (GW + .17, .07, .09)))]
    b = Batch(c); ce, st = gloss('cer', (.62, .66, .68), .1), metal('stl', (.6, .62, .65), .2, .15); b.box((0, -.24, .82), (2.6, .5, .08), ce, r=.03); b.path([(-.38, -.10, .86), (-.38, -.10, 1.0), (-.38, -.24, 1.02), (-.38, -.28, .97)], .018, st); b.turn((-.60, -.16, .86), [(0, .04), (.11, .045), (.11, .038), (.01, .036), (.01, .0005)], gloss('cupb', (.6, .3, .08), .15), 24); b.done()
    # the room as the mirror shows it: his twin stands behind the hole in the wall
    wl = paint('bwall', (.085, .135, .175), (.2, .22, .22), age=.9); Y2 = 2.7; rbox((0, Y2 + .05, 1.8), (6, .1, 4.4), wl, c, idx=2, r=0); b = Batch(c, 3); dr = wood('door', (.17, .085, .045), 2, worn=.9); b.box((-.62, Y2 - .03, 1.05), (.92, .05, 2.1), dr); [b.box((-.62 + s * .50, Y2 - .04, 1.08), (.08, .08, 2.2), F) for s in (-1, 1)]; b.box((-.62, Y2 - .04, 2.17), (1.1, .08, .09), F); [b.box((-.62 + s * .21, Y2 - .065, z), (.32, .02, h_), wood('door2', (.21, .11, .06), 2), r=.01) for s in (-1, 1) for z, h_ in ((.55, .72), (1.45, .85))]; b.blob((-.24, Y2 - .10, 1.02), .035, metal('brass', (.7, .45, .14), .25, .1), 12); b.done()
    tw = cloth('towel', (.55, .52, .46), (.40, .12, .08)); sheet(c, .52, .98, 1.02, 1.72, Y2 - .09, tw, 4, .018, .0, 3); b = Batch(c); b.tube((.44, Y2 - .09, 1.74), (1.06, Y2 - .09, 1.74), .013, st); b.done(); b = Batch(c, 999); tb_ = gloss('mtube', (.8, .92, 1), .3, 5.); b.tube((-.36, -.10, 2.96), (.36, -.10, 2.96), .026, tb_, 12); b.done()
    dw = Batch(c, 999); dm = glass('dew', (.8, .9, 1), .02, .10, .6)
    for _ in range(150):   # water left on the clean glass, thicker at the rim
        x, z = rn.uniform(-.66, .66), rn.uniform(GZ - .9, GZ + .9)
        if max(abs(x) / .66, abs(z - GZ) / .9) < rn.uniform(.35, 1.05): continue
        q = rn.uniform(.003, .0085); dw.blob((x, -.012, z), (q, .003, q * 1.35), dm, 8)
        if rn.random() < .22: l_ = rn.uniform(.05, .20); w_ = rn.uniform(.002, .005); dw.path([(x + w_ * math.sin(j * 1.3 + q * 900) * (j > 0), -.012, z + l_ * j / 6) for j in range(7)], .0015, dm)   # a thin crooked trail, not a pin
    dw.done()
    h = hero(c); w = Actor('twin', c, **{**HERO, 'emit': 0.}); bothsides(w); quiet_skin(('twin',), .4, .45); scr_ = Scrape(c); W1, W2 = Wear(h, c), Wear(w, c, mirror=True); GZ1 = cloth_('gauze1', *GAUZE[1]); RB = [Ribbon(c, GZ1, fid(), 14) for _ in (0, 1)]; MI = Mist(.07, far=6.)
    a1 = light('AREA', (0, -.16, 2.93), (.1, -.9, 1.3), 18, (.62, .80, 1), .6, c); a2 = light('AREA', (0, .22, 2.93), (.14, .9, 1.45), 34, (.72, .86, 1), .6, c); bk = light('SPOT', (-1.7, -2.6, 2.7), (.2, -.8, 1.3), 150, COOL, .2, c, 40, .6); rm = light('SPOT', (-1.5, 2.4, 2.6), (.2, .8, 1.4), 300, (1, .60, .30), .12, c, 44, .6); [setattr(L_, 'visible_glossy', False) for L_ in (a1, a2, bk, rm)]
    W0 = V((.30, -.125, 1.94)); G0 = V((.02, -.34, .93)); S1, S2 = V((-.03, -.40, .915)), V((.51, -.40, .915))
    def upd(t, a):
        r = beat(t); loose(h); loose(w); yaw = PI / 2 + .12; hit = hitk(r, (1,), 6)
        # the strip comes up from the sink, lies round his head, and on beat 1 he pulls it tight with both arms: the red comes through
        ten = K(r, (.52, 0.), (.90, .55), (1.0, 1., 'i')); trb = (.004 + .007 * (1 <= r < 1.32)) * math.sin(t * 92); HC = V((.235, -.785, 1.525)); out_ = .235 + .115 * ten; pl = lambda s_: HC + V((s_ * out_, .02, .035 - .02 * ten + trb * s_))
        nh = Sp(r, (0, tuple(W0)), (.14, (.02, -.20, 1.62)), (.26, (.06, -.48, 1.22)), (.42, tuple(HC + V((-.19, .20, .08)))), (.52, tuple(pl(-1)))) if r < .52 else pl(-1); fh = Sp(r, (0, tuple(G0)), (.22, (.40, -.46, 1.16)), (.42, tuple(HC + V((.19, .20, .08)))), (.52, tuple(pl(1)))) if r < .52 else pl(1); dn = K(r, (1.30, 0.), (1.62, 1.)); nh, fh = V(nh).lerp(S1, dn), V(fh).lerp(S2, dn)
        br = .5 + .5 * math.sin((r - 1.1) * 3.2); ln = Sp(r, (0, 9), (.42, 5), (.9, 3), (1.0, -3), (1.08, 5), (1.32, 5), (1.62, 21), (2.1, 23)); nk = Sp(r, (0, 6), (.42, 4), (.9, 7), (1.0, -16), (1.10, 10), (1.32, 8), (1.62, -8), (2.1, -17)); q = P(lean=ln, nk=nk, nth=14, nkn=12, fth=-10, fkn=8); rz = .80 - .02 * hit
        J = h.pose(q, (.23, -.80), yaw, rz=rz, nh=tuple(nh), fh=tuple(fh)); mi = lambda v: (v[0], -v[1], v[2]); JW = w.pose(q, (.23, .80), -yaw, rz=rz, nh=mi(J['fh']), fh=mi(J['nh'])); scr_.put(JW['head'], -yaw, (ln + nk) * D * .9)
        lv = 1 if r >= .44 else 0; tied = r >= 1.32; fr_ = K(r, (.99, .0), (1.04, .42), (1.5, 1.0), (2.1, 1.35)); [setattr(o, 'hide_render', bool(lv)) for o in scr_.o]
        for W_, J_, y_, f_ in ((W1, J, yaw, 1), (W2, JW, -yaw, -1)):
            a_, b_ = V(J_['nh']), V(J_['fh']); lh_, rh_ = (a_, b_) if f_ > 0 else (b_, a_); W_.put(lv, y_, 0, t, tails=None if tied or not lv else (lh_, rh_), fresh=fr_, wrap=False)
        for o_, J_ in zip(RB, (J, JW)):
            o_.o.hide_render = bool(lv) or r < .20; a_, b_ = V(J_['nh']), V(J_['fh']); up_ = K(r, (.24, 0.), (.42, 1.)); o_.put([a_.lerp(b_, k_ / 14) + V((0, 0, (-.16 * (1 - up_) + .02 * up_) * math.sin(PI * k_ / 14))) + V((0, (.05 if J_ is J else -.05) * up_ * math.sin(PI * k_ / 14), 0)) for k_ in range(15)], .034, V((0, -1, .15)))
        fl = 1 + 1.6 * hitk(r, (0,), 6) - .7 * (.17 < r < .24) - .45 * (.98 < r < 1.08) + .25 * hit; a1.data.energy, a2.data.energy = 26 * fl, 54 * fl; tb_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5 * min(1.6, fl)
        go = K(r, (1.05, 0.), (2.0, 1., 'i')); k0 = K(r, (0, 0.), (.62, 1.), (1.05, 1.)); lc = mix(mix((-.22, -3.15, 1.62), (-1.02, -1.86, 1.60), k0), (-.56, -1.20, 1.60), go); tg = mix(mix((-.12, 0, 1.72), (.17, .70, 1.47), k0), (.215, .80, 1.50), go); fv = mix(mix(40., 37., k0), 32., go) * punch(t, [AT(0), AT(1)], .07)
        LA = [source((0, -.12, 2.93), (.62, .82, 1), .22 * fl, reach=2.2), source((0, .14, 2.93), (.62, .82, 1), .30 * fl, reach=2.4), source((-1.5, 2.4, 2.6), (1, .6, .3), .10, to=(.2, .8, 1.4), ang=44, reach=3)]
        wet_ = [lambda p: drops(p, V((-.2, -.10, 1.36)), (r - .2) * timing.BEAT, 1.6, (-.8, -.6, .3), (205, 226, 240), T=.55, seed=3)] if .2 < r < 1.2 else []; wet_ += [lambda p, q_=q_: drops(p, q_, (r - 1.6) * timing.BEAT, 1.0, (0, -.3, 1), (205, 226, 240), T=.3, seed=7) for q_ in (S1, S2)] if 1.60 <= r < 1.95 else []; wet_ += [lambda p: drops(p, tuple(V(JW['head']) + V((.05, -.16, .06))), (r - 1) * timing.BEAT, 1.2, (.2, -.7, .3), (150, 8, 12), T=.4, seed=9), lambda p: burst_lines(p, proj(JW['head']), .55 * hit, 3, (226, 238, 255), 60, .36), lambda p: redden(p, .30 * hit)] if 1 <= r < 1.6 else []
        return dict(cam=(lc, tg, fv), shake=bump(t, (0, 1), .016), sub=0, air=dict(focus=9, blur=.4, top=.85, sat=1.14, gain=1.42 + .55 * hitk(r, (0,), 9) + .16 * hit), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J) + capsules(JW))] + wet_, figs=dict(hero=h, twin=w))
    return upd
# ---------- bodies from world points ----------
def body(h, hip, yaw, lean=0., nk=0., LH=None, RH=None, LF=None, RF=None, breath=.4, tw=0., flat=True, **k):
    """pose a figure from where things really are: hip, both hands, both feet in world points, LEFT and RIGHT are his own. May turn all the way round, nothing swaps"""
    sc = h.sc; hip = V(hip); f = V((math.cos(yaw), math.sin(yaw), 0)); left = V((-f.y, f.x, 0)); flip = math.cos(yaw) < 0; s = -1 if flip else 1; p = P(lean=lean, nk=nk); A, B = .42 * sc, .39 * sc; NL = 'n' if flip else 'f'; NR = 'f' if flip else 'n'
    if tw: p['tw'] = tw * s
    for key, q, sg in ((NL, LF, 1), (NR, RF, -1)):
        if q is None: continue
        d = V(q) + V((0, 0, .062 * sc)) - hip - left * .0525 * sc * sg; out, dx, dz = d.dot(left), d.dot(f), d.z; hh = math.hypot(dz, out); L = min(math.hypot(dx, hh), (A + B) * .998); ph = math.atan2(dx, hh); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); p[key + 'th'], p[key + 'kn'] = (ph + al) / D, (al + be) / D; p[key + 'roll'] = math.atan2(-out * s, -dz) / D
        if flat is True or flat and 'LR'[sg < 0] in flat: p[key + 'toe'] = k.get('toe', 0.)   # flat = 'L' or 'R': only that shoe stands flat, the other hangs from its shin (kneeling)
    T = {NL: LH, NR: RH}; return h.pose(p, (hip.x, hip.y), yaw, rz=hip.z, nh=None if T['n'] is None else tuple(T['n']), fh=None if T['f'] is None else tuple(T['f']), breath=breath)
def side_head(h, d, k):
    """the head leans to one side (d = direction, k metres): pose() only knows nodding"""
    H = V(h.J['head']); n = V(h.J['neck']); L = (H - n).length; q = n + (H + V(d) * k - n).normalized() * L; at(h.head, q, .155 * h.sc); h.neck.put([n, n.lerp(q, .5)], h.R * .8); h.J['head'] = q; return q
BIKE_HIP, BARS, FLOORB = V((-.27, 0, .875)), V((.44, .33, 1.0)), V((.13, .11, .33))
def rider(h, M, lean=35., nk=-20., LF=None, RF=None, LH=None, RH=None, up=0., back=0., breath=.3):
    """sits on the scooter whose place in the world is M, leans and tips with it. LF, RF = world point of a foot that is on the road instead of on the board"""
    loose(h); I = M.inverted(); g = lambda q, d: d if q is None else I @ V(q); fl = lambda s: V((FLOORB.x, s * FLOORB.y, FLOORB.z)); br = lambda s: V((BARS.x, s * BARS.y, BARS.z + .03)); hp, HL, HR = BIKE_HIP + V((-back, 0, up)), g(LH, br(1)), g(RH, br(-1)); k = grips(hp, lean, HL, HR, h.sc)
    body(h, hp + V((.12 * k, 0, 0)), 0., lean + 30 * k, nk - 22 * k, HL, HR, g(LF, fl(1)), g(RF, fl(-1)), breath=breath, flat=False); return rigid(h, M)
def grips(hip, lean, LH, RH, sc=1.):
    """0 to 1: how far he has to slide forward and bend down until BOTH hands really hold the bar. An arm is .55 long: sitting upright he never reached it, his hands closed on air next to the grips"""
    def far(k): L = (lean + 30 * k) * D; T = V((math.sin(L), 0, math.cos(L))) * .46 * sc; return max((V(q) - hip - V((.12 * k, s * .0805 * sc, 0)) - T).length for q, s in ((LH, 1), (RH, -1))) - .545 * sc
    if far(0) <= 0: return 0.
    a, b = 0., 1.2
    for _ in range(24): m = (a + b) / 2; a, b = (m, b) if far(m) > 0 else (a, m)
    return b
# ---------- the street ----------
def street(c, x0=-5.4, x1=7.0, seed=4, l1=1500, l2=420, puddle=.47, world_=.30, dull=False):
    """the same street as the fall (scene.py s_street): same houses, same two lamps"""
    world((.05, .07, .13), world_); wetstone('wetr', (.050, .054, .07), puddle); city(c, x0, x1, 6.4, seed=seed, lit=.42, skyk=dict(lo=(.055, .07, .13), mid=(.03, .04, .085), hi=(.008, .012, .035), e=.6, cloud=.6, name='skn')); street_things(c, 1, 2.2, (-2.3, 2.5)); wires(c, 4.4, 5.4, 3)
    q = lamp(c, .86, 1.75, 2.42, l1, (1, .70, .40), -1), lamp(c, -3.6, 1.8, 3.35, l2, (1, .70, .40), 1); [setattr(L_, 'visible_glossy', not dull) for L_, _ in q]; return q[0][1], q[1][1]   # dull: from some places the light of a lamp lies on the wet road like a sheet of yellow sand
def headlight(c, e=420): L_ = light('SPOT', (0, 0, 0), (1, 0, 0), e, (1, .88, .66), .05, c, 46, .8); L_.visible_glossy = False; return L_
def aim(L_, M):   # puts the lamp into the headlight of the bike at M, returns place and direction
    p = M @ V((.66, 0, .97)); d = (M.to_3x3() @ V((1, 0, -.05))).normalized(); L_.location = p + d * .04; L_.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return p, d
def splash(path, p, age, k=1., d=(0, 0, 1), seed=1, T=.62, col=(176, 196, 224), wide=.62, n=30, warm=.25, ring=1.):
    """water thrown up from the road: a low see-through crown, tongues with a round head that thin out, loose drops, a ring on the ground. p = where it was hit, d = the way it is thrown, k = size (1 = knee high)"""
    from PIL import Image, ImageDraw, ImageFilter
    from hitfx import _px, _unit, _front, _far
    p, d = V(p), V(d).normalized()
    if not 0 <= age < T or not _front(p) or not _far(p, .5): return
    im = Image.open(path).convert('RGB'); W, H = im.size; q = 2; L0, L1, L2, L3 = (Image.new('L', (W * q, H * q), 0) for _ in range(4)); D0, D1, D2, D3 = (ImageDraw.Draw(l) for l in (L0, L1, L2, L3)); rn = random.Random(seed); f = 1 - age / T; u = _unit(p, W, H) * q; pp = lambda c: tuple(v * q for v in _px(c, W, H))
    if age < .34 and ring:   # ring on the road
        R = .10 * k + 1.3 * k * age; a_ = 1 - age / .34; P = [pp(p + V((math.cos(i / 48 * TAU) * R * (1 + .05 * math.sin(i * 2.3 + seed)), math.sin(i / 48 * TAU) * R, .004))) for i in range(49)]; D0.line(P, fill=int(70 * a_ * ring), width=max(2, int(.016 * u * a_)), joint='curve')
    crown = []
    for i in range(int(n * min(1.8, .6 + .5 * k))):
        an = rn.uniform(0, TAU); s_ = (d * 1.2 + V((math.cos(an), math.sin(an), 0)) * wide * rn.uniform(.5, 1.5) + V((0, 0, rn.uniform(.0, .8)))).normalized(); v = rn.uniform(.9, 2.9) * k ** .5; r0 = rn.uniform(.007, .019) * k ** .4; at = lambda t: p + s_ * v * t + V((0, 0, .012 - 4.9 * t * t)); tail = min(age, rn.uniform(.03, .075)); hd = at(age); warm_ = rn.random() < warm
        if hd.z < p.z: continue
        x, y = pp(hd); w = r0 * u * (.55 + .45 * f); crown.append((x, y)); Q = []
        for j in range(1, 8): e = j / 7; c = at(max(0, age - tail * e)); c.z = max(c.z, p.z); X_, Y_ = pp(c); Q.append((X_, Y_, w * .80 * (1 - e) ** .9))
        L, R_ = [], []; Q = [(x, y, w * .95)] + Q
        for j, (X_, Y_, w_) in enumerate(Q): x2, y2, _ = Q[min(7, j + 1)]; x1, y1, _ = Q[max(0, j - 1)]; g = math.hypot(x2 - x1, y2 - y1) or 1; nx, ny = -(y2 - y1) / g, (x2 - x1) / g; L.append((X_ + nx * w_, Y_ + ny * w_)); R_.append((X_ - nx * w_, Y_ - ny * w_))
        D1.polygon(L + R_[::-1], fill=int(rn.uniform(110, 170))); D1.ellipse((x - w, y - w, x + w, y + w), fill=190); (D3 if warm_ else D2).ellipse((x - w * .5, y - w * .62, x + w * .12, y), fill=int(255 * (.5 + .5 * f)))
        for _ in range(rn.choice((1, 1, 2))):   # loose drops ahead of it
            c = p + (s_ + V((rn.gauss(0, .2), rn.gauss(0, .2), rn.gauss(.1, .16)))) * v * rn.uniform(.8, 1.45) * age - V((0, 0, 4.9 * age * age - .01))
            if c.z > p.z and _far(c, .5): x, y = pp(c); w = max(1., rn.uniform(.0022, .0062) * u * f ** .4); (D3 if rn.random() < warm else D1).ellipse((x - w, y - w * 1.2, x + w, y + w * 1.2), fill=210)
    if len(crown) > 5 and age < .3:   # thin sheet of water under the tongues
        b_ = pp(p); hull = sorted(crown, key=lambda c: math.atan2(c[1] - b_[1], c[0] - b_[0])); D0.polygon([(b_[0] + (x - b_[0]) * .55, b_[1] + (y - b_[1]) * .55) for x, y in hull] + [b_], fill=int(80 * (1 - age / .3)))
    im.paste(col, (0, 0), L0.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 360))); body_ = L1.resize((W, H), Image.LANCZOS); im.paste(tuple(int(v * .62) for v in col), (0, 0), body_.point(lambda v: int(v * .8))); im.paste((236, 244, 255), (0, 0), L2.resize((W, H), Image.LANCZOS)); im.paste((255, 222, 170), (0, 0), L3.resize((W, H), Image.LANCZOS)); im.save(path)
def sweat(path, hd, age, seed=1, n=9, T=.5, R=.165):
    """drops shaken off a head: they start at its edge, never on the face"""
    from PIL import Image, ImageDraw
    from hitfx import _px, _unit, _front, _far
    if not 0 <= age < T or not _front(hd): return
    im = Image.open(path).convert('RGB'); W, H = im.size; q = 2; L = Image.new('L', (W * q, H * q), 0); d = ImageDraw.Draw(L); rn = random.Random(seed); M = S.camera.matrix_world.to_3x3().normalized(); X, Y = M @ V((1, 0, 0)), M @ V((0, 1, 0)); f = 1 - age / T
    for i in range(n):
        a = rn.uniform(-.5, PI + .5); dr = X * math.cos(a) + Y * math.sin(a); p0 = V(hd) + dr * R; v = dr * rn.uniform(.7, 1.9) + V((0, 0, .5)); at = lambda t: p0 + v * t - V((0, 0, 4.9 * t * t)); g_ = age - rn.uniform(.03, .13); c, b = at(max(0, g_)), at(max(0, g_ - .022))
        if g_ < .012 or not _far(c, .5): continue
        (x, y), (x2, y2) = _px(c, W, H), _px(b, W, H); w = rn.uniform(.0035, .0075) * _unit(c, W, H) * q * (.5 + .5 * f); g = math.hypot(x2 - x, y2 - y) * q or 1; nx, ny = -(y2 - y) * q / g * w * .8, (x2 - x) * q / g * w * .8; d.polygon([(x * q + nx, y * q + ny), (x2 * q, y2 * q), (x * q - nx, y * q - ny)], fill=200); d.ellipse((x * q - w, y * q - w, x * q + w, y * q + w), fill=235)
    im.paste((214, 232, 250), (0, 0), L.resize((W, H), Image.LANCZOS)); im.save(path)
def water(path, E, f=1., seed=1, closed=False, col=(150, 172, 204), warm=.22, drops_=1., taper=0):
    """a sheet of water thrown up from the road. E = [(where it left the ground, its speed, seconds since)] side by side; the top edge is ragged, thin threads run up in it, drops fly off the edge. f = 1 fresh .. 0 gone"""
    from PIL import Image, ImageDraw, ImageFilter
    from hitfx import _px, _unit, _front, _far
    E = [(V(p), V(v), max(0., t_)) for p, v, t_ in E if _front(p) and _far(p, .45)]
    if f <= .02 or len(E) < 3 or max(e[2] for e in E) < .012: return
    im = Image.open(path).convert('RGB'); W, H = im.size; q = 2; rn = random.Random(seed); u = _unit(E[len(E) // 2][0], W, H) * q; LL = [Image.new('L', (W * q, H * q), 0) for _ in range(4)]; DD = [ImageDraw.Draw(l) for l in LL]
    def at(e, s_, k=1.): p, v, t_ = e; t_ *= k; c = p + v * s_ * t_ - V((0, 0, 4.9 * t_ * t_)); c.z = max(c.z, p.z); return c
    pp = lambda c: tuple(v * q for v in _px(c, W, H)); jag = [.80 + .17 * math.sin(i * .62 + seed) + .06 * math.sin(i * 1.7 + 2 * seed) for i in range(len(E))]
    if closed: m_ = len(E) - 1; jag = [.80 + .16 * math.sin(i / m_ * TAU * 4 + seed) + .10 * math.sin(i / m_ * TAU * 7 + 2 * seed) for i in range(m_ + 1)]
    if taper: jag = [j_ * min(1., (i + .3) / taper) ** .8 for i, j_ in enumerate(jag)]   # the oldest end sinks back into the road: seen from the front it stood there like a pane of glass
    def curve(P):   # round tongues, no glass splinters
        o = []
        for i in range(len(P) - 1):
            a, b, c, d = P[i - 1] if i else (P[-2] if closed else P[0]), P[i], P[i + 1], P[i + 2] if i + 2 < len(P) else (P[1] if closed else P[-1])
            for k in range(4): x = k / 4; o.append(tuple(.5 * (2 * b[z] + (c[z] - a[z]) * x + (2 * a[z] - 5 * b[z] + 4 * c[z] - d[z]) * x * x + (3 * b[z] - a[z] - 3 * c[z] + d[z]) * x ** 3) for z in (0, 1)))
        return o + [P[-1]]
    top, mid, low, hz = (curve([pp(at(e, j_ * k)) for e, j_ in zip(E, jag)]) for k in (1., .55, 0., 1.14)); M_ = Image.new('L', (W * q // 4, H * q // 4), 0); ImageDraw.Draw(M_).polygon([(x / 4, y / 4) for x, y in hz + low[::-1]], fill=int(104 * f))   # haze of fine drops round the sheet
    DD[0].polygon(top + low[::-1], fill=int(74 * f)); DD[0].polygon(mid + low[::-1], fill=int(136 * f)); DD[1].line(top, fill=int(105 * f), width=max(2, int(.006 * u)), joint='curve')
    for _ in range(int(len(E) * 1.1)):   # threads
        i = rn.randrange(len(E)); e = E[i]; a, b = rn.uniform(.05, .45), rn.uniform(.6, .98); DD[1].line([pp(at(e, jag[i] * (a + (b - a) * k / 5))) for k in range(6)], fill=int(rn.uniform(26, 84) * f), width=max(1, int(rn.uniform(.004, .013) * u)), joint='curve')
    for _ in range(int(len(E) * 5.5 * drops_)):   # drops off the edge: many fine ones, a few big ones
        i = rn.randrange(len(E)); p, v, t_ = E[i]; big = rn.random() < .22; v2 = v * jag[i] * rn.uniform(.55, 1.32) + V((rn.gauss(0, .34), rn.gauss(0, .34), rn.gauss(.12, .34))); c = p + v2 * t_ - V((0, 0, 4.9 * t_ * t_))
        if c.z <= p.z + .005 or not _far(c, .45): continue
        tb = max(0, t_ - (.007 if big else .012)); b = p + v2 * tb - V((0, 0, 4.9 * tb * tb)); (x, y), (x2, y2) = pp(c), pp(b); w = max(1., (rn.uniform(.0055, .0100) if big else rn.uniform(.0016, .0040)) * u * (.55 + .45 * f)); g = math.hypot(x2 - x, y2 - y) or 1; nx, ny = -(y2 - y) / g * w * .9, (x2 - x) / g * w * .9; L = DD[3 if rn.random() < warm * .6 else 2]; al = 1. if big else rn.uniform(.45, .95); L.polygon([(x + nx, y + ny), (x2, y2), (x - nx, y - ny)], fill=int(190 * al * f)); L.ellipse((x - w, y - w, x + w, y + w), fill=int(235 * al * f ** .5))
    im.paste(tuple(min(255, int(v * 1.12)) for v in col), (0, 0), M_.filter(ImageFilter.GaussianBlur(max(1, .030 * u / 4))).resize((W, H), Image.BILINEAR)); im.paste(col, (0, 0), LL[0].resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 420))); im.paste((224, 236, 250), (0, 0), LL[1].resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 1080))); im.paste((214, 228, 246), (0, 0), LL[2].resize((W, H), Image.LANCZOS)); im.paste((255, 216, 160), (0, 0), LL[3].resize((W, H), Image.LANCZOS)); im.save(path)
def crown(p, age, k=1., seed=1, T=.5, lean=(0, 0, 0)):   # something heavy lands in the wet: a ring of water stands up and falls back
    p = V(p); L = V(lean); return lambda path: age >= 0 and water(path, [(p + V((math.cos(a) * .10 * k, math.sin(a) * .10 * k, 0)), V((math.cos(a) * 1.5, math.sin(a) * 1.5, 2.15)) * k ** .5 + L, age) for a in (TAU * i / 26 for i in range(27))], 1 - max(0., age / T), seed, True)
def wings(where, now, t0, dur, v=(0, 1.3, 2.3), k=1., seed=1, T=.55):
    """a wheel ploughs through a puddle: where(time) = the wheel on the road, between t0 and t0 + dur it is in the water. One sheet to each side"""
    def go(path):
        n = 34; te = [t0 + dur * i / n for i in range(n + 1) if t0 + dur * i / n <= now]
        if len(te) < 3: return
        for s_ in (1, -1): water(path, [(where(q_), V((v[0], v[1] * s_, v[2])) * k * (math.sin(PI * min(1, (q_ - t0) / dur * .86 + .14)) ** .5), now - q_) for q_ in te], max(0., 1 - max(0., now - t0 - dur * .5) / T), seed + s_)
    return go
def spray(p, age, k=1., d=(0, 0, 1), seed=1, T=.62, **kw): return lambda path: splash(path, p, age, k, d, seed, T, **kw)
RL = V((-.66, .75, 0)); LY = PI + .62   # how the bike lies: nose to the left and towards us, top away from us
def s_glift(c, cam):
    P1, P2 = street(c); h = hero(c); wr = Wear(h, c); sc_ = ride(c); hd = headlight(c, 0); MI = Mist(.075, low=(.5, .30), far=16.); pizza_box(c, (-.80, -1.05, .0), 1.1, .31, 30); [slice_(c, q, a_, .23, 44, (0, 0), k) for k, (q, a_) in enumerate((((-.62, -1.30, .012), 2.4), ((.62, -1.25, .012), .5), ((.86, -.72, .012), -2.3)))]
    back = light('SPOT', (-1.6, 2.6, 3.0), (.0, .3, .8), 1100, COOL, .25, c, 50, .5); key = light('SPOT', (1.9, -2.6, 3.2), (.0, .4, .9), 420, (.66, .78, 1), .3, c, 40, .6); wm = light('SPOT', (.45, .9, 2.4), (-.1, .3, .9), 60, (1, .70, .40), .15, c, 70, .6); [setattr(L_, 'visible_glossy', False) for L_ in (back, key, wm)]
    B0 = V((.16, .10, 0)); f = V((math.cos(LY), math.sin(LY), 0)); s_ = V((-f.y, f.x, 0))   # s_ points to us
    def upd(t, a):
        r = beat(t); tick(a + 3); hit = hitk(r, (3,), 6); ph = Sp(r, (2.0, 54), (2.16, 56), (2.30, 52.5), (2.40, 53.5), (2.60, 41), (2.80, 19), (3.0, 0), (3.11, -7), (3.25, 2.6), (3.38, -1.2), (3.5, 0)); u = 1 - ph / 54; M = Mx(B0 + V((0, 0, .16 * max(0, ph) / 54 + (-.030 * math.sin((r - 3) * 17) * math.exp(-(r - 3) * 6.5) if r > 3 else 0.))), LY, ph * D); put_m(sc_, M); loose(h)
        w = lambda x, y, z=0.: B0 + f * x + s_ * y + V((0, 0, z)); hy = Sp(r, (2, -1.16), (2.2, -1.20), (2.6, -.92), (3.0, -.60), (3.2, -.55), (3.5, -.60)); hz = Sp(r, (2, .50), (2.2, .46), (2.6, .60), (3.0, .82), (3.2, .845), (3.5, .85)); ln = Sp(r, (2, 47), (2.2, 53), (2.38, 45), (2.6, 46), (3.0, 31), (3.12, 37), (3.3, 19), (3.5, 14)); nk = Sp(r, (2, -20), (2.38, -40), (2.6, -30), (3.0, -10), (3.14, 6), (3.34, -28), (3.5, -30))
        J = body(h, w(Sp(r, (2, .06), (2.6, .0), (3.0, -.14), (3.5, -.17)), hy, hz), math.atan2(s_.y, s_.x), ln, nk, LH=M @ V((-.27, -.12, .80)), RH=M @ V((.44, -.29, 1.02)), LF=w(-.13, Sp(r, (2, -1.05), (2.5, -1.05), (2.9, -.55), (3.5, -.55)), .11 * math.sin(PI * K(r, (2.5, 0.), (2.9, 1.)))), RF=w(.26, -1.32)); wr.put(1, math.atan2(s_.y, s_.x), 0, t, wet=1., wrap=False)
        x_ = K(r, (2, 0.), (3.5, 1., 'l')); cm = (mix((.36, -3.40, .50), (.62, -3.52, .62), x_), mix((.05, .3, .62), (.08, .3, .86), K(r, (2, 0.), (3.0, 1.))), mix(42., 40., x_) * punch(t, [AT(3)], .08)); hd.data.energy = 0
        W3 = [(P1, (1, .72, .42), 2.6), (P2, (1, .72, .42), 1.6), (V((0, 4.6, 1.2)), (1, .6, .3), 2.0), (V((-1.2, 2, 2.4)), COOL, 1.2)]; sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=2600, box=(-4.5, 4.5, -2.6, 5), top=6.5); LA = [source(P1 - V((0, 0, .1)), (1, .66, .36), .9, to=(P1.x, P1.y - .6, 0), ang=120, reach=6), source(P2, (1, .66, .36), .4, reach=5), source((-1.6, 2.6, 3.0), COOL, .14, to=(0, .3, .8), ang=50, reach=8)]
        sh = []; sp_ = [crown(w(x, .06, .0), (r - 3) * timing.BEAT, 1.15, 3 + k) for k, x in enumerate((.60, -.62))] if 3 <= r else []
        return dict(cam=cm, roll=mix(-5., 0., K(r, (2, 0.), (3, 1.))), shake=bump(t, (3,), .045) + bump(t, (2,), .02), air=dict(focus=5.6, blur=1.6, top=.85, sat=1.12, gain=1.36, halos=[(P1, .30, (1, .74, .44), .35)]), pre=[sm.depth, MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J))] + sp_ + [lambda p: sm.paint(p, a + 3, cm[0], [(J['head'], .16), (J['ns'], .08), (J['fs'], .08)], shock=sh)], figs=dict(hero=h))
    return upd
def s_glight(c, cam):
    """3.5: dark, and then the headlight, straight into the lens"""
    P1, P2 = street(c, l1=700); h = hero(c); wr = Wear(h, c); sc_ = ride(c); hd = headlight(c, 0); MI = Mist(.075, low=(.5, .28), far=16.); back = light('SPOT', (-1.7, 3.0, 2.8), (.0, .2, 1.0), 1500, COOL, .25, c, 46, .5); bk2 = light('SPOT', (1.9, 2.4, 2.6), (.0, .2, 1.1), 900, (1, .62, .32), .2, c, 46, .5); key = light('SPOT', (.8, -2.8, 3.0), (0, 0, 1.1), 150, (.62, .74, 1), .3, c, 40, .6); [setattr(L_, 'visible_glossy', False) for L_ in (back, bk2, key)]
    def upd(t, a):
        r = beat(t); tick(a + 3); on = 1. if r >= 3.5 else 0.; rev = hitk(r, (3.5, 3.75), 9); M = Mx((.0 + .004 * math.sin(t * 160), .1 - .9 * K(r, (3.86, 0.), (4.05, 1., 'i')), .004 * math.sin(t * 190)), -PI / 2 + .10, 3 * D * math.sin(t * 9) * .4); put_m(sc_, M); J = rider(h, M, 38 + 5 * rev, -24); p, d = aim(hd, M); sc_.lamp.default_value = 26 * on; hd.data.energy = 900 * on; wr.put(1, -PI / 2 + .10, 0, t, wind=(0, .25 * rev, 0), wet=1., wrap=False)
        k = K(r, (3.5, 0.), (4., 1., 'l')); cm = (mix((.34, -2.75, .74), (.22, -2.35, .80), k), (.02, 0, 1.08), mix(42., 40., k) * punch(t, [AT(3.5)], .07)); W3 = [(p + d * q, (1, .88, .66), 1.5) for q in (.3, .8, 1.5)] + [(P1, (1, .72, .42), 1.4), (V((-1.2, 2, 2.4)), COOL, 1.6)]; sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=2600, box=(-3.5, 3.5, -1.8, 5), top=6.)
        LA = [source(p + d * .05, (1, .84, .56), 1.05 * on * (1 + 1.2 * rev), to=tuple(p + d * 3), ang=60, reach=5, core=.22, soft=.9), source((-1.7, 3.0, 2.8), COOL, .20, to=(0, .2, 1), ang=46, reach=8), source((1.9, 2.4, 2.6), (1, .62, .32), .12, to=(0, .2, 1.), ang=46, reach=7)]
        fl = [lambda q: burst_lines(q, proj(p), .55 * rev, 3, (255, 236, 196), 60, .30)] if rev > .1 else []
        return dict(cam=cm, shake=bump(t, (3.5,), .03) + .003 * math.sin(t * 150), air=dict(focus=5.2, blur=1.6, top=.85, sat=1.18, gain=1.26, halos=[(p, .22 + .14 * rev, (1, .90, .70), 1.0 * on), (p, .60, (1, .74, .42), .30 * on * (.4 + rev))]), pre=[sm.depth, MI.grab], post=[lambda q: MI.paint(q, t, LA, capsules(J))] + fl + [lambda q: sm.paint(q, a + 3, cm[0], [(J['head'], .16), (J['ns'], .08), (J['fs'], .08)])], figs=dict(hero=h))
    return upd
def truck_picture(L=6.4, H=2.9):
    """a lorry at speed, seen from the side: everything smeared along its way, only the height tells what it is. The ends fade, that is its motion blur"""
    from PIL import Image, ImageDraw, ImageFilter
    W, Q = 1536, 696; im = Image.new('RGBA', (W, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); z = lambda v: Q - v / H * Q; x = lambda v: v / L * W
    d.rectangle((x(.15), z(2.80), x(4.55), z(.78)), fill=(116, 24, 22, 255)); [d.rectangle((x(.15), z(a_), x(4.55), z(b_)), fill=c_) for a_, b_, c_ in ((2.80, 2.70, (58, 12, 12, 255)), (2.02, 1.86, (226, 214, 192, 255)), (1.80, 1.74, (226, 214, 192, 255)), (1.02, .92, (64, 14, 14, 255)), (.92, .78, (20, 20, 24, 255)))]
    d.rectangle((x(4.62), z(2.30), x(6.10), z(.62)), fill=(150, 34, 28, 255)); d.rectangle((x(5.10), z(2.16), x(6.02), z(1.55)), fill=(150, 176, 196, 255)); d.rectangle((x(4.62), z(.82), x(6.25), z(.55)), fill=(24, 24, 28, 255)); d.rectangle((x(6.02), z(1.10), x(6.24), z(.86)), fill=(255, 244, 206, 255)); d.rectangle((x(.12), z(1.22), x(.30), z(.98)), fill=(255, 40, 24, 255)); [d.rectangle((x(a_), z(.96), x(a_ + .10), z(.90)), fill=(255, 168, 50, 255)) for a_ in (1., 1.9, 2.8, 3.7)]
    d.rectangle((x(.4), z(.78), x(5.9), z(.50)), fill=(16, 16, 20, 255)); [(d.ellipse((x(a_ - .46), z(.92), x(a_ + .46), z(.0)), fill=(14, 14, 18, 255)), d.ellipse((x(a_ - .22), z(.68), x(a_ + .22), z(.24)), fill=(92, 96, 104, 255))) for a_ in (.95, 1.95, 5.35)]
    a = im.split()[3]; bg = Image.new('RGB', (W, Q), (30, 26, 30)); bg.paste(im.convert('RGB'), (0, 0), a); k = 150; f = lambda q: q.resize((W // 6, Q), Image.BILINEAR).filter(ImageFilter.Kernel((3, 3), (0, 0, 0, 1, 1, 1, 0, 0, 0), 3))
    import numpy as np; A = np.asarray(bg, np.float32); B = np.asarray(a, np.float32)
    def smear(M):   # box blur along x
        P = np.pad(M, [(0, 0), (k // 2, k // 2)] + [(0, 0)] * (M.ndim - 2), mode='edge' if M.ndim > 2 else 'constant'); C = np.cumsum(np.concatenate([np.zeros_like(P[:, :1]), P], 1), 1); return (C[:, k:] - C[:, :-k])[:, :W] / k
    A, B = smear(A), smear(B); return Image.merge('RGBA', [Image.fromarray(np.clip(A[..., j], 0, 255).astype(np.uint8)) for j in range(3)] + [Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))])
def truck_(c, L=6.4, H=2.9):
    im = truck_picture(L, H); o = card(c, (0, 0, 0), L, H, picture('truck', im, .5, .10), idx=999); m = MATS['truck']; t = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; m.node_tree.links.new(t.outputs['Alpha'], m.node_tree.nodes['Principled BSDF'].inputs['Alpha']); o.visible_shadow = False; return o
def s_gride(c, cam):
    """4-6: he rides. Front wheel up on the first beat; on the second a lorry comes the other way and drowns him in the gutter's water"""
    P1, P2 = street(c, -13.5, 6.5); P3 = lamp(c, -7.4, 1.8, 3.0, 700, (1, .70, .40), 1)[1]; h = hero(c); wr = Wear(h, c); sc_ = ride(c); hd = headlight(c, 700); MI = Mist(.07, low=(.5, .30), far=16.); back = light('SPOT', (0, 2.6, 3.0), (0, 0, .9), 1200, COOL, .25, c, 50, .5); key = light('SPOT', (0, -2.6, 3.2), (0, 0, .9), 380, (.66, .78, 1), .3, c, 44, .6); wm = light('SPOT', (0, 1.0, 2.6), (0, 0, 1), 130, (1, .66, .36), .12, c, 70, .6); [setattr(L_, 'visible_glossy', False) for L_ in (back, key, wm)]; sc_.lamp.default_value = 24
    lq = Liquid(c, 'mudw', gloss('mudwater', (.125, .092, .064), .10, .0, 1.), .030); wl_ = light('SPOT', (0, -3.6, 2.6), (0, -.6, .7), 0, (.90, .94, 1), .16, c, 62, .7); wl2 = light('SPOT', (0, -2.4, .5), (0, -.6, .9), 0, (1, .78, .50), .10, c, 80, .7); tk = truck_(c); tl_ = light('SPOT', (0, -1.9, .9), (1, -1.0, .6), 0, (1, .92, .74), .1, c, 80, .7); tl_.visible_glossy = False; X = lambda r: Sp(r, (3.8, 3.1), (4.0, 2.2), (5.0, -2.0), (6.0, -6.4), (6.2, -7.3)); TY = -1.45; TX = lambda r: -2.0 + (r - 4.965) * 26.   # middle of the lorry: it crosses the picture in about a third of a beat
    def upd(t, a):
        r = beat(t); tick(a + 3); x = X(r); pt = Sp(r, (3.9, -15), (4.12, -17), (4.50, -3), (4.60, 3.2), (4.72, -1.6), (4.86, .8), (5.0, -1), (5.12, 1), (6.1, 0)); by = .02 * math.sin(r * 5) + Sp(r, (4.9, 0.), (5.06, .16), (5.3, .05), (5.7, .0)); wo = Sp(r, (4.86, 0.), (5.0, -4.), (5.10, -17.), (5.28, 13.), (5.46, -9.), (5.64, 4.), (5.9, 0.)); M = Mx((x, by, .55 * math.sin(max(0, -pt) * D) + .02 * abs(math.sin(r * 11))), PI + .05 + .10 * math.sin(max(0, r - 5) * 13) * math.exp(-max(0, r - 5) * 3), (5 * math.sin(r * 2.4) * (r < 4.9) - 2 + wo) * D, pt * D); put_m(sc_, M)
        J = rider(h, M, Sp(r, (3.8, 24), (4.0, 27), (4.5, 35), (4.68, 44), (4.86, 36), (4.96, 30), (5.06, 60), (5.26, 56), (5.44, 34), (5.6, 40), (6.1, 38)), Sp(r, (3.8, -12), (4.5, -18), (4.70, -34), (4.9, -22), (5.0, -6), (5.08, 34), (5.26, 26), (5.44, -34), (5.54, -6), (5.62, -32), (6.1, -24)), back=.05 * max(0, -pt / 15), up=Sp(r, (4.5, 0.), (4.62, -.02), (4.8, 0.), (6., 0.))); wet_ = r >= 5.02; wr.put(2 if wet_ else 1, PI + .05, 0, t, wind=(2.4, .2, .35), wet=1., wrap=False, left='f', mud=K(r, (5.09, .24), (5.22, 1.), (5.42, 1.), (5.80, .86)) if wet_ else None); p, d = aim(hd, M)
        for L_, o in ((back, -.8), (key, .9), (wm, .0)): L_.location.x = x + o
        cm_ = Sp(r, (3.8, (-1.75, -3.35, .40)), (4.0, (-1.65, -3.42, .42)), (5.0, (-.50, -4.10, .60)), (5.4, (.40, -3.55, .74)), (6.0, (1.25, -3.05, .95)), (6.2, (1.5, -2.95, 1.0))); tg_ = Sp(r, (3.8, (.02, 0, 1.0)), (4.0, (.04, 0, 1.0)), (5.0, (.10, 0, .86)), (5.4, (.02, 0, .96)), (6.0, (-.04, 0, 1.02)), (6.2, (-.04, 0, 1.02))); cm = ((x + cm_[0], cm_[1], cm_[2]), (x + tg_[0], tg_[1], tg_[2]), 43. * punch(t, [AT(4), AT(5)], .05)); W3 = [(q, (1, .72, .42), 2.2) for q in (P1, P2, P3)] + [(p + d * q, (1, .88, .66), .9) for q in (.4, 1., 1.8)] + [(V((x - 1, 2, 2.4)), COOL, 1.4)]; sm = Storm(W3, lambda x_, y: 0. if y < 1.35 else .13, n=2600, box=(x - 4.5, x + 4, -2.4, 4.5), top=6., slant=-.62)
        tx = TX(r); tk.location = (tx, TY, 1.45); on = abs(tx - x) < 6.5 and 4.5 < r < 5.6; tk.hide_render = not on; fl_ = max(0., 1 - abs(tx + 3.2 - x + .4) / 3.4) if r < 5.05 else 0.; tl_.location = (tx + 3.3, TY - .1, .95); tl_.rotation_euler = V((1, .35, -.05)).to_track_quat('-Z', 'Y').to_euler(); tl_.data.energy = 620 if 4.55 < r < 5.05 else 0
        LA = [source(q, (1, .66, .36), .7, reach=5) for q in (P1, P2, P3)] + [source(p + d * .05, (1, .86, .60), 3.4, to=tuple(p + d * 3), ang=40, reach=6, core=.3, soft=.8), source((x - .8, 2.6, 3.0), COOL, .14, to=(x, 0, .9), ang=50, reach=8)] + ([source((tx + 3.3, TY, .95), (1, .92, .74), 3.0, to=(tx + 6, TY + .6, .7), ang=50, reach=6, core=.3, soft=.8)] if 4.55 < r < 5.05 else [])
        wh = lambda dx: (lambda q_: V((X(beat(q_)) - dx, by, .002))); sp_ = [lambda p_, k=k: water(p_, [(wh(-.55)(t - .20 * j / 14), V((-3.2, k * .34, 1.75 + .25 * math.sin(j * 2.1 + t * 60))) * (1 - .25 * j / 14), .20 * j / 14) for j in range(15)], .62, int(t * 30) * 3 + k, drops_=1.4) for k in (-1, 1)]
        B_ = []   # its wheels throw the gutter over him: sheets of dirty water that stand up behind the lorry and break on him
        if 4.93 < r < 5.9:
            for n_, (o_, k_) in enumerate(((2.15, 1.18), (-1.25, .92), (-2.25, 1.05))):
                ex = lambda u: X(5.16) - 1.30 + 2.5 * u; B_ += fan(lambda u: V((ex(u), TY + .5, .0)), 40, 14, lambda u: (1.6 + 1.6 * math.sin(u * 9 + n_), 5.6, (10. + 6.5 * abs(math.sin(u * 14 + 2 * n_)) ** 3) * k_ * (.25 + .75 * max(0., math.sin(PI * min(1., max(0., u)))) ** .6)), lambda u: (r - (4.965 + (ex(u) - o_ + 2.0) / 26.)) * timing.BEAT, .062, 5 + n_, rag=.30)
            hx_ = X(5.17); B_ = [(V((q.x, min(q.y, -.26 - .08 * math.sin(q.z * 9 + q.x * 7)) if abs(q.x - hx_) < .50 and q.z < 1.72 else q.y, q.z)), R_) for q, R_ in B_]
            if r > 5.10: rg = random.Random(3); ag_ = (r - 5.10) * timing.BEAT; bc = V((hx_, by - .20, 1.18)); B_ += [(thrown(bc + V((math.cos(an) * .14, 0, math.sin(an) * .30)), V((math.cos(an) + .15, -.30, math.sin(an) * .9 + .35)) * sp_v, ag_, 5.), .052 * k_ * max(0., 1 - max(0., ag_ - .10) / .16)) for an, sp_v, k_ in ((TAU * rg.random(), rg.uniform(2., 9.), rg.uniform(.5, 1.2)) for _ in range(70))]
        lq.put(B_); wl_.location.x, wl_.data.energy = x - 1.2, 420 * (4.93 < r) * K(r, (5.22, 1.), (5.38, 0.)); wl_.rotation_euler = (V((x + .1, -.5, .8)) - wl_.location).to_track_quat('-Z', 'Y').to_euler(); wl2.location.x, wl2.data.energy = x + 1.3, 150 * (4.93 < r) * K(r, (5.22, 1.), (5.38, 0.)); wl2.rotation_euler = (V((x - .1, -.4, .9)) - wl2.location).to_track_quat('-Z', 'Y').to_euler()
        if 4.98 < r < 5.7: sp_ += [lambda p_, q_=q_, b_=b_, sd=sd, c_=c_: drops(p_, q_, (r - b_) * timing.BEAT, 3.0, (.5, .3, 1.), c_, T=.5, seed=sd) for q_, b_, sd, c_ in (((X(5.) - .5, -.5, .5), 4.98, 61, (178, 168, 154)), ((X(5.) + .4, -.5, .7), 5.02, 62, (214, 212, 206)), ((X(5.12), -.2, 1.3), 5.10, 63, (150, 134, 116))) if r >= b_]
        if r >= 5.42: ag3 = (r - 5.42) * timing.BEAT; sp_.append(lambda p_: drops(p_, tuple(V(J['head']) + V((-.10, -.10, .05))), ag3, 2.2, (.3, -.5, .7), (200, 206, 214), T=.4, seed=44))   # he shakes it off
        from animefx import whip
        return dict(cam=cm, roll=Sp(r, (4, -2.5), (5, 1.), (5.08, 5.), (5.4, -1.), (6, 1.5)), shake=bump(t, (5,), .085, 15, 7) + bump(t, (4.55,), .02), caps=night(1, t, 4.05, 5.72), air=dict(focus=max(2.6, (V(cm[0]) - V(cm[1])).length), blur=1.2, top=.85, sat=1.14, gain=1.36, halos=[(p, .14, (1, .88, .66), .6)] + [(q, .30, (1, .74, .44), .3) for q in (P1, P2, P3)] + ([(V((tx + 3.2, TY, .95)), .34, (1, .92, .74), 1.1)] if 4.55 < r < 5.03 else [])), pre=[sm.depth, MI.grab, lambda q: whip(q, .085, 0, far=4.7, shutter=.8, hero=.04)], post=[lambda q: MI.paint(q, t, LA, capsules(J))] + sp_ + [lambda q: sm.paint(q, a + 3, cm[0], [(J['head'], .16), (J['ns'], .08)])], figs=dict(hero=h))
    return upd
# ---------- 6-9 three doors, and each one costs him something: the light, his fingers, his face ----------
def pic_pizza(name='pzl'):
    from PIL import Image, ImageDraw, ImageFont
    n = 512; im = Image.new('RGB', (n, n), (186, 130, 74)); d = ImageDraw.Draw(im); rn = random.Random(2)
    for _ in range(500): x, y = rn.randrange(n), rn.randrange(n); v = rn.randint(-9, 9); d.line((x, y, x + rn.randint(4, 24), y + rn.randint(-1, 1)), fill=(186 + v, 130 + v, 74 + v))
    d.ellipse((46, 46, n - 46, n - 46), fill=(196, 28, 20)); d.ellipse((66, 66, n - 66, n - 66), outline=(250, 236, 208), width=9); d.polygon([(256, 408), (142, 172), (370, 172)], fill=(250, 190, 70)); d.pieslice((122, 112, 390, 232), 180, 360, fill=(214, 128, 46)); d.rectangle((136, 160, 376, 180), fill=(214, 128, 46)); [d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(176, 26, 18)) for x, y, r_ in ((214, 222, 24), (290, 236, 26), (252, 300, 22))]
    return picture(name, im, .55, .03)
def pizza_(c, s=.40):   # a closed pizza box in the hands, the picture on the lid
    def fn():
        b = Batch(c); m, ed = cloth('cardp', (.50, .32, .17)), cloth('cardq', (.34, .21, .11)); b.box((0, 0, 0), (s, s, .052), m, r=.004); b.box((0, 0, .012), (s + .006, s + .006, .004), ed, r=0); b.done(); fi = b.idx; card(c, (0, 0, .0275), s * .94, s * .94, pic_pizza(), (-PI / 2, 0, 0), fi)
    return grp(c, fn)
def leaf_(c, k, col):
    """a house door, panels on both faces. local: hinge line at 0, the leaf runs along +x, outer face -y"""
    def fn():
        b = Batch(c); m, m2, ms = paint('dl%d' % k, col, (.5, .4, .3), age=.8, world=False), paint('dl2%d' % k, mul(col, 1.35), (.5, .4, .3), age=.6, world=False), metal('brass', (.7, .45, .14), .25, .1); b.box((.5, 0, 1.06), (1.0, .05, 2.08), m, r=.008)
        for s_ in (-1, 1): [b.box((.5 + sx * .23, s_ * .028, z), (.34, .016, h_), m2, r=.008) for sx in (-1, 1) for z, h_ in ((.52, .66), (1.46, .92))]; b.blob((.91, s_ * .075, 1.05), .034, ms, 14); b.tube((.91, s_ * .02, 1.05), (.91, s_ * .06, 1.05), .014, ms, 10); b.box((.91, s_ * .035, 1.05), (.055, .012, .20), ms, r=.004)
        b.box((.5, -.036, 1.02), (.26, .010, .055), ms, r=.004); b.done()
    return grp(c, fn)
def gore(e, fresh, dry=(.16, .012, .010)): return tuple(a + (b - a) * e for a, b in zip(fresh, dry))
class Porch:
    """a front door seen from the street, at an angle. The wall is x = 0, the street x > 0, he comes from the right and faces -x, so his left side is towards us. Warm light only comes out of the open door: when it slams, the light is really gone"""
    def __init__(s, c, k, brick_, col, snow=False, glow=300, seed=5):
        s.c, s.k, s.snow = c, k, snow; wet = wetstone('wetp%d' % k, (.050, .054, .07), .42) if not snow else gloss('snowg', (.62, .70, .82), .8, bumps=1.); wl = brick('pbr%d' % k, brick_, wet=.0 if snow else .7); st = brick('pst%d' % k, mul(brick_, .45), w=.42, h=.20, wet=.0 if snow else .6); fr = wood('pfr', (.20, .11, .055), 2, worn=.9); lt = gloss('pwin%d' % k, (1, .74, .36), .4, 1.6); dk = metal('piron', (.05, .06, .07), .35, .3)
        b = Batch(c, 1); b.box((3.4, 4, -.06), (7., 16, .1), wet, r=0); b.done(); b = Batch(c, 1); [b.box((-.1, y, 2.6), (.2, w, 5.2), wl, r=0) for y, w in ((-2.59, 4.0), (6.59, 12.0))]; b.box((-.1, 0, 3.72), (.2, 1.18, 2.96), wl, r=0); b.done(); b = Batch(c, 1); [b.box((.02, y, .20), (.06, w, .40), st, r=.01) for y, w in ((-2.60, 4.0), (6.60, 12.0))]; b.done()
        b = Batch(c); [b.box((-.05, y, 1.08), (.24, .09, 2.16), fr, r=.012) for y in (-.545, .545)]; b.box((-.05, 0, 2.16), (.24, 1.18, .09), fr, r=.012); b.box((-.02, 0, .02), (.34, 1.02, .05), st, r=.01)
        ro = gloss('proof', (.10, .11, .14) if not snow else (.66, .74, .86), .35 if not snow else .85, bumps=.3); b.box((.26, 0, 2.42), (.62, 1.5, .07), ro, rot=(0, .20, 0), r=.02); [b.tube((.02, y, 2.05), (.44, y, 2.36), .020, dk, 10) for y in (-.66, .66)]
        for y in (2.35, 5.2): b.box((.0, y, 1.62), (.10, .92, 1.16), fr, r=.01); [b.box((.05, y + sy * .21, 1.62 + sz * .27), (.02, .37, .49), lt, r=.004) for sy in (-1, 1) for sz in (-1, 1)]; b.box((.10, y, 1.02), (.24, 1.02, .07), st if not snow else ro, r=.015)
        b.tube((.07, 1.42, 0), (.07, 1.42, 5.2), .042, dk, 14); [b.box((.05, 1.42, z), (.10, .12, .04), dk, r=.006) for z in (.6, 1.9, 3.3)]; b.box((.03, -.80, 1.30), (.05, .20, .28), gloss('pbox%d' % k, (.55, .10, .06) if not snow else (.10, .22, .40), .35), r=.012); b.done()
        # inside: a small warm hall
        w2, fl, gw = paint('phw%d' % k, ((.46, .23, .12), (.4, .3, .2), (.42, .25, .16))[k], (.4, .35, .28), stripe=(.56, .30, .15), age=.2), wood('phf', (.24, .13, .06), 0), gloss('phg', (1, .78, .44), .5, 2.2); b = Batch(c, 1); b.box((-1.4, 0, .01), (2.4, 2.0, .04), fl, r=0); [b.box((-1.4, y, 1.3), (2.4, .06, 2.6), w2, r=0) for y in (-1.0, 1.0)]; b.box((-2.6, 0, 1.3), (.06, 2.0, 2.6), w2, r=0); b.box((-1.4, 0, 2.62), (2.4, 2.0, .05), w2, r=0); b.done(); b = Batch(c); b.box((-2.55, .15, 1.62), (.04, .50, .66), fr, r=.01); b.box((-2.52, .15, 1.62), (.03, .40, .56), gw, r=.004); b.blob((-1.5, 0, 2.36), .13, gw, 18); b.done()
        s.leaf = leaf_(c, k, col); s.ins = [light('AREA', (-1.25, 0, 2.30), (.9, 0, .55), glow, (1, .66, .36), .45, c), light('AREA', (-.55, .25, 1.55), (1.4, .1, .9), glow * .42, (1, .70, .40), .4, c)]; [setattr(q, 'visible_glossy', False) for q in s.ins]
        s.cu = Actor('cust%d' % k, c, tee=((.10, .22, .42), (.40, .34, .28), (.30, .10, .26))[k], shorts=(.05, .055, .07), emit=0.); bothsides(s.cu)
    def door(s, op, shake=0.): s.leaf((-.01 + shake, -.5, 0), (0, 0, PI / 2 + PI / 2 * op))   # hinge on the side near us: open = we look into the warm hall, shut = the leaf swings into the picture
    def box(s, q, tl, yaw=PI, roll=0.):
        """the pizza box at q, his two hands on its sides"""
        M = Matrix.Translation(V(q)) @ Euler((0, 0, yaw + PI / 2)).to_matrix().to_4x4() @ Euler((tl, roll, 0)).to_matrix().to_4x4(); return M, [M @ V((x, .03, -.012)) for x in (.215, -.215)]
def walk(r, p0, *S_):
    """one foot: stands, then goes in an arc to its next place. S_ = (lifts, lands, place, height of the arc)"""
    p = V(p0)
    for a_, b_, q, hi in S_:
        if r >= b_: p = V(q); continue
        if r > a_: w_ = (r - a_) / (b_ - a_); e_ = w_ * w_ * (3 - 2 * w_); return p.lerp(V(q), e_) + V((0, 0, hi * math.sin(PI * w_) ** .8))
        break
    return p
def s_gdeliver(c, cam):
    """5.6 to 11.7, one delivery from start to end: he runs up out of the rain with the box, stops, knocks twice (7, 7.5), on 8 the door opens and there is light, he holds the box out, the customer takes hold, on 10 it is torn out of his hands, he holds out his palm, on 11 the door slams and he stands in the dark. The keys below are the first, faster version; DOOR (grind_clock.py) says when they are on. ag(k) = real seconds since key k"""
    PO = Porch(c, 0, (.17, .085, .062), (.34, .06, .045), glow=165); h = hero(c); w = Wear(h, c); bx = pizza_(c); sc_ = ride(c); MI = Mist(.075, low=(.4, .35), far=14.); BM = Mx((1.05, 3.1, 0), -PI / 2 + .12, 6 * D); put_m(sc_, BM); sc_.lamp.default_value = 16; hp = BM @ V((.68, 0, .97))
    back = light('SPOT', (3.2, 3.6, 3.2), (1.5, 0, .9), 2300, COOL, .25, c, 74, .5); fill = light('SPOT', (3.0, -3.8, 2.8), (1.7, 0, .9), 520, (.55, .70, 1), .5, c, 66, .6); bk = light('SPOT', tuple(hp), (1.0, -.4, .6), 260, (1, .86, .62), .08, c, 60, .7); [setattr(L_, 'visible_glossy', False) for L_ in (back, fill, bk)]; KN = (6.5, 6.75)
    def upd(t, a):
        rr = beat(t); r = DOOR(rr); ag = lambda k: (rr - DOOR.at(k)) * timing.BEAT; tick(a + 5); op = Sp(r, (6.98, 0.), (7.06, .30), (7.20, .90), (7.34, 1.0), (8.50, 1.0), (8.72, .90), (8.88, .45), (9.0, 0.)) if 6.98 < r < 9 else 0.; dk = max(0., rr - DOOR.at(9)); PO.door(op, .006 * math.sin(dk * 60) * math.exp(-dk * 14) if dk else .010 * sum(math.sin((rr - DOOR.at(q_)) * 50) * math.exp(-(rr - DOOR.at(q_)) * 16) for q_ in KN if r > q_)); loose(h)
        hx = Sp(r, (5.55, 3.18), (5.75, 2.62), (6.0, 1.86), (6.25, 1.14), (6.42, .84), (6.55, .72), (6.95, .71), (7.16, .80), (7.5, .76), (7.94, .70), (8.03, .60), (8.20, .68), (8.6, .70), (8.95, .66), (9.0, .64), (9.05, .76), (9.18, .86), (9.5, .85)); hz = Sp(r, (5.55, .83), (5.72, .775), (5.85, .83), (5.98, .775), (6.10, .83), (6.22, .78), (6.32, .81), (6.44, .745), (6.6, .79), (7.1, .80), (7.6, .77), (7.94, .765), (8.05, .75), (8.4, .775), (8.95, .78), (9.06, .74), (9.3, .755)); br = .5 + .5 * math.sin((r - .2) * TAU / .42); pant = K(r, (6.5, .25), (7.2, .6), (8.3, 1.))
        ln = Sp(r, (5.55, 27), (6.0, 25), (6.26, 18), (6.42, -4), (6.56, 9), (7.0, 8), (7.14, 0), (7.5, 24), (7.92, 25), (8.02, 33), (8.18, 20), (8.6, 17), (8.95, 21), (9.0, 22), (9.045, 1), (9.18, 10), (9.5, 14)) + 5 * pant * (br - .5); nk = Sp(r, (5.55, -22), (6.26, -18), (6.42, 8), (6.6, -6), (7.0, -8), (7.12, -24), (7.5, -20), (8.02, -22), (8.3, -16), (8.95, -22), (9.0, -22), (9.04, 26), (9.09, -24), (9.3, 2), (9.5, 14)) - 6 * pant * (br - .5)
        # the box: in front of his belly while he runs, the picture on its lid turned to us; out to the customer; gone
        run = K(r, (6.2, 1.), (6.5, 0.)); bob = run * .03 * math.sin((r - 5.72) * TAU / .25); held = V((hx - .37, -.03, hz + .27 + bob)); out_ = V((.15, -.01, 1.10)); g_ = K(r, (7.18, 0.), (7.55, 1.)); q = held.lerp(out_, g_); q = q if r < 7.98 else V(Sp(r, (7.98, tuple(out_)), (8.10, (-.20, 0, 1.12)), (8.4, (-.58, 0, 1.07)), (8.8, (-1.05, 0, 1.0)))); tl = Sp(r, (5.6, .10), (7.1, .12), (7.5, .06), (7.98, .02), (8.1, -.10), (8.5, 0.)); M, E = PO.box(q, tl, roll=Sp(r, (5.6, .74), (6.5, .72), (7.15, .64), (7.5, .50), (8.0, .44), (8.4, .20))); put_m(bx, M)
        let = 8.0; kn = sum(math.exp(-((r - q_) / .055) ** 2) for q_ in KN); kn_ = K(r, (6.30, 0.), (6.44, 1.), (6.84, 1.), (7.06, 0.)); fist = V((.17 - .135 * kn, .13, 1.30 + .015 * kn)); RH = E[1].lerp(fist, kn_); LH = E[0] + (M.to_3x3() @ V((-.05, 0, -.03))) * kn_
        if r >= let: s_ = K(r, (8.10, 0.), (8.40, 1.)); LH = V((.06, -.21, 1.10)).lerp(V((hx - .17, -.14, .52)), s_); RH = V((.06, .20, 1.10)).lerp(V((hx - .50, .05, 1.07 + .010 * math.sin(t * 60))), K(r, (8.14, 0.), (8.42, 1.))).lerp(V((hx - .30, .12, 1.20)), K(r, (9.0, 0.), (9.06, 1., 'o')))
        LF = walk(r, (3.5, -.09, .22), (5.55, 5.98, (1.70, -.09, 0), .16), (6.08, 6.42, (.50, -.09, 0), .16), (9.01, 9.14, (.60, -.10, 0), .05)); RF = walk(r, (2.50, .09, 0), (5.84, 6.22, (1.12, .09, 0), .17), (6.34, 6.60, (.86, .10, 0), .07), (9.03, 9.18, (1.08, .11, 0), .06))
        J = body(h, (hx, 0, hz), PI, ln, nk, LH=tuple(LH), RH=tuple(RH), LF=tuple(LF), RF=tuple(RF), breath=.5); w.put(2, PI, 0, t, wind=(1.6 * K(r, (6.1, 1.), (6.6, .05)) + .9 * math.exp(-dk * 9) * (dk > 0), 0, 0), wet=1., wrap=False, mud=.84)   # he still wears the lorry's mud, that is what the customer sees
        # the customer stands in the warm light, takes hold of the box, tears it away and goes back in
        cx = Sp(r, (6.9, -.46), (7.2, -.34), (7.55, -.24), (7.94, -.22), (8.08, -.34), (8.4, -.62), (8.75, -1.0), (9.0, -1.2)); ce = [M @ V((x, -.13, -.02)) for x in (.225, -.225)]; rc = K(r, (7.46, 0.), (7.78, 1.)); cl = Sp(r, (6.9, -2), (7.3, 0), (7.76, 15), (7.94, 13), (8.08, -8), (8.4, 2)); body(PO.cu, (cx, 0, .88), 0., cl, Sp(r, (6.9, 2), (7.7, 10), (8.08, 4), (8.5, 8)), LH=tuple(V((cx + .10, .27, .92)).lerp(ce[1], rc)), RH=tuple(V((cx + .10, -.27, .92)).lerp(ce[0], rc)), LF=(cx + .07, .09, .03), RF=(cx - .07, -.09, .03))
        cm = (Sp(r, (5.5, (3.55, -3.15, .86)), (6.0, (2.85, -3.15, .98)), (6.45, (2.12, -3.05, 1.12)), (7.2, (1.86, -2.98, 1.22)), (8.0, (1.66, -2.74, 1.20)), (8.95, (1.52, -2.46, 1.12)), (9.5, (1.58, -2.52, 1.10))), Sp(r, (5.5, (2.62, .05, .90)), (6.0, (1.55, .05, .95)), (6.45, (.66, .05, 1.0)), (7.2, (.28, .05, 1.02)), (7.6, (.16, .05, 1.03)), (8.1, (.12, .05, 1.03)), (8.95, (.32, .05, 1.03)), (9.04, (.44, .06, 1.04)), (9.5, (.52, .06, 1.03))), Sp(r, (5.5, 47.), (6.45, 44.), (8.0, 42.), (8.95, 40.), (9.04, 43.), (9.5, 42.)))
        W3 = [(V((.55, 0, 1.3)), (1, .72, .42), 2.4 * op), (V((.9, 0, .5)), (1, .72, .42), 1.4 * op), (hp, (1, .88, .66), 1.6), (V((2.4, 2.4, 2.4)), COOL, 1.6)]; sm = Storm(W3, lambda x, y: 0., n=2400, box=(.45, 5.4, -1.5, 4.5), top=5.); LA = [source((-1.2, 0, 1.9), (1, .66, .34), 2.4 * op, to=(1.5, 0, .55), ang=66, reach=5, soft=.5), source(hp, (1, .84, .58), 1.0, to=(1.0, -.4, .6), ang=50, reach=5, core=.2), source((3.2, 3.6, 3.2), COOL, .16, to=(.6, 0, .9), ang=44, reach=8)]
        hd = V(J['head']); post = [lambda p: MI.paint(p, t, LA, capsules(J))]
        for b_, x_, y_, k_ in ((5.72, 2.50, .09, .55), (5.98, 1.70, -.09, .7), (6.22, 1.12, .09, .55), (6.42, .50, -.09, .9)):
            if 0 <= ag(b_) < .6: post += [spray((x_, y_, .01), ag(b_), k_, (-.7, -.3, .7), int(b_ * 100)), crown((x_, y_, .0), ag(b_), .5 * k_ + .1, int(b_ * 90))]
        for q_ in KN:
            if 0 <= ag(q_) < .3: post.append(lambda p, q_=q_: drops(p, (.05, .10, 1.30), ag(q_), .9, (1, -.5, .2), (206, 226, 244), T=.30, seed=int(q_ * 100)))
        if r > 6.6: post += [lambda p, q_=q_, n_=n_: drops(p, q_, ((rr * 2.3 + n_ * .41) % 1) * .34, .8, (0, 0, -1), (206, 226, 244), T=.36, seed=int(rr * 2.3 + n_ * .41) * 5 + n_) for n_, q_ in enumerate((hd - V((.04, 0, .15)), hd - V((-.05, .02, .14)), V(J['nb']) - V((0, 0, .07))))]
        if 0 <= ag(8.) < .36: post.append(lambda p: drops(p, (.0, -.05, 1.12), ag(8.), 1.3, (-.6, -.5, .5), (206, 226, 244), T=.32, seed=88))
        if r >= 9: post += [lambda p, y_=y_, z_=z_, n_=n_: dust(p, (.06, y_, z_), dk * timing.BEAT, .30, (1, 0, .2), (.62, .74, .92), T=.42, spread=.7, seed=7 + n_, grains=.8) for n_, (y_, z_) in enumerate(((-.46, 1.75), (.46, 1.6), (-.48, .8), (.46, .5), (0, 2.12)))] + [lambda p: dust(p, tuple(hd + V((.10, 0, -.10))), dk * timing.BEAT, .34, (.8, 0, .5), (.66, .78, .95), T=.40, spread=.9, seed=21, grains=1.6)]; post.append(lambda p: burst_lines(p, proj(V((.03, 0, 1.15))), .5 * math.exp(-dk * 9), 5, (190, 214, 255), 46, .42))
        return dict(cam=cm, roll=Sp(r, (5.5, -4.), (6.45, -1.), (8.95, 1.), (9.04, 3.5), (9.5, 2.)), shake=bump(t, (DOOR.at(6.42),), .020) + bump(t, [DOOR.at(q_) for q_ in KN], .012) + bump(t, (10,), .024) + bump(t, (11,), .080, 17, 8), caps=night(3, t, 5.90, 11.40), air=dict(focus=max(2.6, (V(cm[0]) - V((hx, 0, 1.0))).length), blur=1.0, top=.85, sat=1.14, gain=1.36, halos=[(hp, .16, (1, .88, .66), .7)]), pre=[sm.depth, MI.grab], post=post + [lambda p: sm.paint(p, a + 3, cm[0], [(J['head'], .16), (J['ns'], .08)])], figs=dict(hero=h, customer=PO.cu))
    return upd
def s_gd2(c, cam):
    """fog, from inside. He hangs on the door frame and coughs, somebody takes the box, the door sweeps across the picture and shuts on his fingers"""
    k, B = 1, 7; world((.07, .06, .06), .30); b = Batch(c, 1); wet = wetstone('wetd1', (.050, .054, .07), .5); Y = 3.1; br = brick('dbr1', (.16, .12, .085), wet=.5); b.box((0, 2.2, -.06), (7, 5.2, .1), wet, r=0); b.box((0, Y + .1, 2.2), (7, .2, 5), br, r=0); b.done(); b = Batch(c); fr = wood('dfr', (.20, .11, .055), 2, worn=.9); wn = gloss('wing1', (1, .74, .36), .4, 1.5); X_ = -.95; b.box((X_, Y - .02, 1.9), (.74, .06, 1.0), fr); [b.box((X_ + sx * .165, Y - .05, 1.9 + sz * .22), (.29, .02, .40), wn, r=.004) for sx in (-1, 1) for sz in (-1, 1)]; b.done(); L_ = lamp(c, .95, 2.55, 2.62, 900, (1, .56, .24), -1)[1]
    wl = paint('dwl1', (.13, .20, .19), (.4, .35, .28), age=.6); b = Batch(c, 2); [b.box((s_ * 1.52, 0, 1.4), (2., .16, 2.8), wl, r=0) for s_ in (-1, 1)]; b.box((0, 0, 2.62), (1.06, .16, 1.0), wl, r=0); b.done(); b = Batch(c); [b.box((s_ * .545, -.02, 1.06), (.09, .22, 2.12), fr, r=.012) for s_ in (-1, 1)]; b.box((0, -.02, 2.15), (1.18, .22, .09), fr, r=.012); b.box((0, .05, .015), (1.02, .30, .05), fr, r=.01); b.done()
    lf = leaf_(c, 1, (.030, .165, .115)); h = hero(c); w = Wear(h, c); bx = pizza_(c); MI = Mist(.26, low=(.4, .5), far=8.); ins = light('AREA', (.15, -1.7, 2.3), (.25, .1, 1.2), 34, (1, .76, .50), .6, c); bk = light('SPOT', (-1.4, 2.2, 2.6), (0, .4, 1.2), 420, (1, .56, .28), .2, c, 48, .5); ky = light('SPOT', (-.45, -1.5, 2.0), (.5, 0, 1.38), 60, (1, .82, .58), .06, c, 34, .6); [setattr(q, 'visible_glossy', False) for q in (ins, bk, ky)]
    sk = plain('fingr', (.93, .92, .90), .5); Z = (1.475, 1.418, 1.361, 1.306); F_ = [Limb(3, sk, c, fid()) for _ in Z]; nl = [new(ball(), plain('nailr', (.98, .80, .76), .3), c, 999) for _ in Z]; bl = [new(disc(lambda x, y: (x, y, .02 * (1 - x * x - y * y)), 3 + n, .22), stain('wblood', (.44, .008, .010), .98, .30, 3.4), c, 999) for n in (0, 1)]; cs, ch = Limb(3, MATS['heroB'], c, fid()), new(ball(), MATS['heroB'], c, fid()); csl = Limb(2, mat('custs', (.40, .34, .28)), c, fid())
    def upd(t, a):
        r = beat(t) - B; tick(a + 12); cr = max(0., r - 1); hit = math.exp(-cr * 9) if r >= 1 else 0.; op = Sp(r, (.1, 1.0), (.58, .99), (.70, .88), (.84, .50), (1.0, .034), (1.04, .075), (1.10, .040), (1.3, .040)); lf((-.5, -.02, 0), (0, 0, -op * 1.62)); loose(h)
        cg = max(hitk(r, (.36,), 9), hitk(r, (.55,), 9)) * (r < .75); y = Sp(r, (.1, .60), (.24, .44), (.6, .42), (.9, .40), (1.0, .38), (1.05, .46), (1.25, .50)); ln = Sp(r, (.1, 10), (.24, 30), (.60, 34), (.84, 22), (1.0, 20), (1.04, 4), (1.25, 10)) + 9 * cg; nk = Sp(r, (.1, 30), (.24, 6), (.60, 14), (.84, -12), (1.0, -16), (1.04, -46), (1.25, -36)) + 16 * cg
        sh = V((.006 * math.sin(t * 88), 0, .005 * math.sin(t * 71 + 1))); q = Sp(r, (.1, (-.12, .06, .82)), (.24, (-.10, -.34, 1.03)), (.40, (-.12, -.36, 1.03)), (.62, (-.62, -.98, .74))); q = q if isinstance(q, V) else V(q); tl = Sp(r, (.1, .3), (.24, .80), (.62, .35)); q = q + sh * (r < .42); Rm = Euler((tl, 0, .06)).to_matrix(); bx(tuple(q), (tl, 0, .06)); P1 = V((-.10, -.34, 1.03)); hold = (q if r < .40 else P1) + Rm @ V((-.09, .20, -.05)); rel = K(r, (.40, 0.), (.62, 1.)); RH = hold.lerp(V((-.24, y - .02, .78)), rel)
        up_ = K(r, (.1, 0.), (.17, 1., 'o')); LHp = V((.62, .34, 1.20)).lerp(V((.418, .055, 1.392)), up_) + V((0, .02 * hit, 0)); J = body(h, (-.02, y, .80 - .03 * cg), -PI / 2 + .26, ln, nk, LH=tuple(LHp), RH=tuple(RH), LF=(.15, y - .04, 0), RF=(-.16, y + .14, 0), breath=.6); w.put(2, -PI / 2 + .26, 0, t, wet=.5, wrap=False)
        red = K(r, (.985, 0.), (1.02, 1.), (1.3, .85)); sk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*mix((.93, .92, .90), (.62, .07, .06), red), 1); cu_ = K(r, (.10, 0.), (.18, 1., 'o')); tr = hit * .010
        for n, (z, L, o) in enumerate(zip(Z, F_, nl)):
            sp = (1.5 - n) * .012 * (red + 2 * hit); e = V((.468, .03, z)), V((.471 + .004 * red, -.160, z + sp * .4)), V((mix(.50, .572, cu_) + .010 * math.sin(t * 60 + n) * red, mix(-.24, -.162, cu_) - .030 * hit * (1 + .4 * math.sin(n * 2.)), z + sp + tr * math.sin(t * 90 + n * 2))); L.put([q_ for q_ in e], .0265 * (1 + .16 * red)); d = (e[2] - e[1]).normalized(); o.matrix_world = Matrix.Translation(e[2] + d * .010 + V((0, -.0245 * (1 + .16 * red), 0))) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((.016, .0065, .014, 1))
        for n, o in enumerate(bl): e = K(cr, (0, 0.), (.10 + .05 * n, 1., 'o')); o.hide_render = r < 1; o.matrix_world = Matrix.Translation((.545 + .02 * n, -.1325 - .001 * n, Z[1 + n] - .02 - .06 * n * e)) @ Euler((PI / 2, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((.05 * e + .002, (.075 + .05 * n) * e + .002, .05, 1))
        E = q + Rm @ V((-.17, -.17, .02)); cp = V((-.62, -1.62, .60)); ce = V((-.40, -1.10, .72)); gr = K(r, (.20, 0.), (.38, 1., 'o')); h_ = cp.lerp(E, gr) if r < .40 else E; cs.put([cp, ce.lerp((cp + h_) / 2 + V((0, 0, -.10)), .5), h_], .054); csl.put([cp, cp.lerp((cp + h_) / 2, .7)], .074); ch.matrix_world = Matrix.Translation(h_) @ Matrix.Scale(.0767, 4)
        x_ = K(r, (.1, 0.), (.66, .35), (1.0, 1.)); p_in = V((.53, -.15, 1.39)); cm = (mix((-.06, -1.62, 1.36), (.30, -1.13, 1.42), x_), mix((.20, .1, 1.24), (.50, -.08, 1.385), x_), mix(56., 41., x_) * (1 - .10 * hit)); LA = [source(L_, (1, .52, .22), 2.0, to=(L_.x, 1.2, 0), ang=120, reach=5), source((-1.4, 2.2, 2.6), (1, .5, .2), .22, to=(0, .4, 1.2), ang=48, reach=5)]; hd = V(J['head']); mo = hd + V((-.03, -.19, -.05)); post = [lambda p: MI.paint(p, t, LA, capsules(J))]
        post += [lambda p, b_=b_: dust(p, tuple(mo), (r - b_) * timing.BEAT, .16, (0, -.8, .10), (.92, .80, .66), T=.34, spread=.34, seed=int(b_ * 10), grains=0.) for b_ in (.34, .53) if 0 <= (r - b_) * timing.BEAT < .34]
        if r >= 1: ag = cr * timing.BEAT; post += [lambda p: drops(p, (.52, -.15, 1.36), ag, 1.1, (.2, -.8, .35), (128, 6, 10), T=.45, seed=4), lambda p: dust(p, (.40, -.10, 2.0), ag, .22, (0, -.3, -.4), (.70, .62, .50), T=.5, spread=.8, seed=6, grains=.5), lambda p: burst_lines(p, proj(p_in), 1.0 * hit, 3, (255, 236, 214), 70, .30), lambda p: redden(p, .42 * hit)]
        return dict(cam=cm, shake=bump(t, (B + 1,), .070, 18, 9), roll=mix(-3.5, 2.5, x_) - 3. * hit, caps=night(6, t, 7.16, 8.29), air=dict(focus=mix(1.9, 1.05, x_), blur=.9, top=.85, sat=1.14, gain=1.30, halos=[(L_, .34, (1, .66, .34), .5 * op)]), pre=[MI.grab], post=post, figs=dict(hero=h))
    return upd
def redden(path, k):   # pain: the edge of the picture goes red for two or three pictures
    from PIL import Image
    if k <= .02: return
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.radial_gradient('L').resize((W, H)).point(lambda v: int(max(0, v - 90) / 165 * 255 * min(1, k))); im.paste((150, 6, 6), (0, 0), m); im.save(path)
def s_gd3(c, cam):
    """snow. He can hardly stand. The box is torn out of his hands, he tips forward after it, and the door hits him in the face"""
    PO = Porch(c, 2, (.12, .14, .19), (.10, .16, .26), True, 180); h = hero(c); w = Wear(h, c); bx = pizza_(c); MI = Mist(.06, low=(.4, .35), far=14.); b = Batch(c); sm_ = gloss('snowm', (.70, .78, .90), .85, bumps=.6); [b.blob(q, r_, sm_, 18) for q, r_ in (((.0, -1.5, 0), (.34, .9, .26)), ((.0, 1.6, 0), (.36, .8, .24)), ((1.9, 1.2, -.02), (.8, .6, .16)), ((.1, 4.4, 0), (.5, 1.6, .3)), ((1.7, -.7, -.03), (.6, .5, .10)))]; b.done(); L2 = lamp(c, 2.35, 4.6, 3.0, 700, (1, .74, .48), 1)[1]
    back = light('SPOT', (3.0, 3.4, 3.2), (.6, 0, .9), 1300, (.66, .80, 1), .25, c, 44, .5); fill = light('SPOT', (2.4, -3.8, 2.4), (.6, 0, .9), 260, (.60, .74, 1), .5, c, 40, .6); [setattr(L_, 'visible_glossy', False) for L_ in (back, fill)]
    sq = gloss('snowl', (.86, .91, .98), .8, bumps=.5); O = [new(disc(lambda x, y: (x, y, .50 * max(0., 1 - x * x - y * y) ** .5 - .10), 3 + n, .05, 0, 0., False, 7, 30), sq, c, fid()) for n in range(3)]
    def upd(t, a):
        r = beat(t) - 8; tick(a + 19); cr = max(0., r - 1); hit = math.exp(-cr * 10) if r >= 1 else 0.; op = Sp(r, (.2, 1.0), (.70, .98), (.80, .80), (.90, .40), (1.0, 0.)) if r < 1 else 0.; PO.door(op, -.010 * math.sin(cr * 60) * math.exp(-cr * 14)); loose(h)
        cold = V((.006 * math.sin(t * 92), 0, .006 * math.sin(t * 75 + 1))) * (1 if r < .95 else 0.); hx = Sp(r, (.2, .74), (.40, .70), (.56, .64), (.66, .56), (.80, .50), (.95, .47), (1.0, .50), (1.06, .66), (1.14, .84), (1.28, 1.12), (1.42, 1.48), (1.56, 1.78), (1.72, 1.90)); hz = Sp(r, (.2, .78), (.56, .78), (.80, .77), (.95, .76), (1.0, .77), (1.08, .84), (1.16, .86), (1.28, .80), (1.42, .52), (1.54, .17), (1.60, .21), (1.70, .17)); ln = Sp(r, (.2, 22), (.40, 24), (.56, 22), (.68, 36), (.84, 36), (.96, 37), (1.0, 30), (1.05, 2), (1.12, -24), (1.28, -44), (1.42, -68), (1.54, -88), (1.72, -88)); nk = Sp(r, (.2, 24), (.40, 26), (.56, 8), (.70, 20), (.86, 26), (.96, 22), (1.0, 4), (1.035, -62), (1.12, -46), (1.28, -6), (1.54, 10), (1.60, -20), (1.72, -6))
        q = Sp(r, (.2, (.40, 0, 1.06)), (.40, (.38, 0, 1.06)), (.54, (.07, 0, 1.12)), (.60, (.06, 0, 1.12)), (.70, (-.22, 0, 1.10)), (.86, (-.95, 0, 1.0))); q = V(q) + cold * 1.6; tl = Sp(r, (.2, .55), (.40, .50), (.54, .10), (.86, .0)); M, E = PO.box(q, tl); put_m(bx, M); g = .70   # he lets go here
        re = [V((-.10, y_, 1.10)) for y_ in (-.17, .17)]; fl = K(r, (1.0, 0.), (1.10, 1., 'o'), (1.28, 1.1)); dr = K(r, (g, 0.), (.98, 1.)); hs = [(e_ if r < g else r0.lerp(V((.13, y_ * .9, .98)), dr)) for e_, r0, y_ in zip(E, re, (-.17, .17))]; f_ = [V((hx - .30, -.42, hz + .74)), V((hx - .12, .46, hz + .80))]; LH, RH = (V(p_).lerp(f2, fl) for p_, f2 in zip(hs, f_))
        LF = Sp(r, (.2, (.62, -.10, 0)), (.56, (.62, -.10, 0)), (.70, (.40, -.10, .03)), (.78, (.36, -.10, 0)), (1.0, (.36, -.10, 0)), (1.08, (.42, -.12, .16)), (1.28, (.52, -.16, .42)), (1.42, (.90, -.16, .68)), (1.56, (1.16, -.16, .50)), (1.72, (1.24, -.16, .12))); RF = Sp(r, (.2, (.86, .10, 0)), (1.0, (.86, .10, 0)), (1.12, (.95, .11, .03)), (1.28, (1.02, .12, .16)), (1.42, (1.06, .12, .52)), (1.56, (1.20, .12, .64)), (1.72, (1.28, .12, .22)))
        J = body(h, tuple(V((hx, 0, hz)) + cold), PI, ln, nk, LH=tuple(LH), RH=tuple(RH), LF=tuple(LF), RF=tuple(RF), breath=.6, flat=r < 1.02); w.put(2, PI, 0, t, wind=(-2.2 * hit - .15, 0, .3 * hit), wrap=True); hd = V(J['head'])
        for n_, (o_, p_) in enumerate(zip(O, (hd + V((.02, 0, .146)), V(J['ns']) + V((0, 0, .066)), V(J['fs']) + V((0, 0, .066))))): o_.hide_render = r > 1.0; o_.matrix_world = Matrix.Translation(p_) @ Euler((0, 0, 1.2 * n_)).to_matrix().to_4x4() @ (Matrix.Diagonal((.098, .092, .11, 1)) if n_ == 0 else Matrix.Diagonal((.066, .056, .075, 1)))
        cx = Sp(r, (.2, -.62), (.60, -.60), (.72, -.86), (.86, -1.30)); ce = [M @ V((x, -.12, -.02)) for x in (.225, -.225)]; rc = K(r, (.40, 0.), (.55, 1.)); body(PO.cu, (cx, 0, .86), 0., 12, 4, LH=tuple(V((cx + .3, .16, 1.0)).lerp(ce[1], rc)), RH=tuple(V((cx + .3, -.16, 1.0)).lerp(ce[0], rc)), LF=(cx + .05, .09, .03), RF=(cx - .06, -.09, .03))
        x_ = K(r, (.2, 0.), (1.0, 1., 'l')); cm = (mix((1.30, -2.72, 1.16), (1.02, -2.52, 1.02), x_) if r < 1 else tuple(V((1.02, -2.52, 1.02)) + V((.12, -.10, -.03)) * K(cr, (0, 0.), (.28, 1., 'o')) + V((.40, -.10, -.40)) * K(cr, (.28, 0.), (.72, 1.))), Sp(r, (.2, (.50, 0, 1.03)), (.7, (.36, 0, 1.08)), (1.0, (.36, 0, 1.08)), (1.05, (.50, 0, 1.12)), (1.14, (.93, 0, 1.15)), (1.28, (1.36, 0, 1.12)), (1.44, (1.72, 0, .74)), (1.60, (1.90, 0, .42)), (1.72, (1.96, 0, .38))), Sp(r, (.2, 44.), (1.0, 38.), (1.06, 44.), (1.28, 51.)))
        LA = [source((-1.2, 0, 1.9), (1, .66, .34), 2.4 * op, to=(1.5, 0, .55), ang=66, reach=5, soft=.5), source(L2, (1, .72, .44), .8, to=(L2.x, 3.8, 0), ang=110, reach=5), source((3.0, 3.4, 3.2), (.66, .80, 1), .16, to=(.6, 0, .9), ang=44, reach=8)]; post = [lambda p: MI.paint(p, t, LA, capsules(J))]; mo = hd + V((-.17, 0, -.05))
        post += [lambda p, b_=b_: dust(p, tuple(mo), (r - b_) * timing.BEAT, .12, (-1, 0, .14), (.86, .92, 1.), T=.34, spread=.30, seed=int(b_ * 10), grains=0.) for b_ in (.10, .40, .68) if 0 <= (r - b_) * timing.BEAT < .34 and r < 1]
        pre = [lambda p: DCG().keep(p), MI.grab]; post.append(lambda p: DCG().flakes(p, a + 2, cm[0], 560, lambda q_: (.86, .92, 1.), 4, 1.1, .011, (.35, 4., -2., 4., 3.6)))
        if r >= 1: ag = cr * timing.BEAT; C = V((.10, -.05, 1.30)); post += [lambda p: dust(p, tuple(C), ag, .95, (1, 0, .3), (.90, .95, 1.), T=.6, spread=1.0, seed=3, grains=2.2), lambda p: dust(p, (.62, .05, 1.35), ag, .80, (.8, 0, .7), (.90, .95, 1.), T=.6, spread=1.3, seed=8, grains=2.4), lambda p: drops(p, tuple(hd + V((-.12, -.06, 0))), ag, 1.6, (.9, -.3, .5), (128, 6, 10), T=.45, seed=5), lambda p: burst_lines(p, proj(C), 1.0 * hit, 7, (255, 244, 230), 74, .26), lambda p: redden(p, .45 * hit)]
        return dict(cam=cm, roll=Sp(r, (.2, 3.), (1.0, 5.), (1.05, -3.), (1.28, -1.)), shake=bump(t, (9,), .085, 18, 8), caps=night(9, t, 8.34, 9.52), air=dict(focus=2.75, blur=1.0, top=.85, sat=1.12, gain=1.24, halos=[(L2, .24, (1, .78, .50), .5)]), pre=pre, post=post, figs=dict(hero=h))
    return upd
class DCG:   # the snow of the DAD CALLING reel
    m = None
    def __init__(s):
        if DCG.m is None:
            import importlib.util as U; f = os.path.join(HERE, '..', 'dad-calling-end', 'grind.py'); src = open(f).read(); i = src.index('def flakes('); j = src.index('\ndef ', i + 5) if '\ndef ' in src[i + 5:] else len(src); g = dict(globals()); g['np'] = __import__('numpy'); exec(compile(src[i:j].split('\nclass ')[0], f, 'exec'), g); DCG.m = g['flakes']
    def keep(s, path): DCG.z = __import__('numpy').load(path + '.z.npy')   # the air pass deletes the depth picture
    def flakes(s, path, *a, **k): __import__('numpy').save(path + '.z.npy', DCG.z); DCG.m(path, *a, **k); os.remove(path + '.z.npy')
class Boss_:
    """the foreman of the payday scene (scene_pay.py, class Boss): hi-vis yellow with two grey bands"""
    def __init__(s, c):
        from stickfig import lathe
        s.f = Actor('boss', c, tee=(.62, .60, .05), shorts=(.05, .055, .07), pants=True, shoes=(.10, .07, .05), emit=0.); bothsides(s.f); quiet_skin(('boss',), .3, .4); m = gloss('hvis', (.66, .68, .70), .3, .05); s.b = [new(lathe('hv', [(0, 1.0), (1, 1.0)], 32), m, c, s.f.tee.pass_index) for _ in range(2)]; s.sc = s.f.sc
    def pose_body(s, *a, **k):
        J = body(s.f, *a, **k); M = s.f.tee.matrix_world
        for o, (z, q) in zip(s.b, ((.20, .1255), (.50, .1265))): o.matrix_world = M @ Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((q, q, .10, 1))
        return J
# ---------- 9-12 the warehouse at night ----------
def pic_carton(seed=0):
    from PIL import Image, ImageDraw
    rn = random.Random(seed); W, H = 460, 320; im = Image.new('RGB', (W, H), (168, 116, 66)); d = ImageDraw.Draw(im)
    for _ in range(420): x, y = rn.randrange(W), rn.randrange(H); v = rn.randint(-10, 8); d.line((x, y, x + rn.randint(6, 40), y), fill=(168 + v, 116 + v, 66 + v))
    d.rectangle((W * .44, 0, W * .56, H), fill=(206, 164, 104)); d.rectangle((W * .44, 0, W * .445, H), fill=(140, 94, 52)); d.rectangle((W * .555, 0, W * .56, H), fill=(140, 94, 52)); k = (74, 40, 22)
    if seed % 2: [(d.polygon([(x, 200), (x + 22, 232), (x + 9, 232), (x + 9, 280), (x - 9, 280), (x - 9, 232), (x - 22, 232)], fill=k)) for x in (62, 122)]; d.rectangle((40, 288, 146, 295), fill=k)
    else: d.polygon([(66, 196), (118, 196), (106, 240), (96, 248), (96, 276), (114, 284), (70, 284), (88, 276), (88, 248), (78, 240)], fill=k)
    d.rectangle((300, 34, 424, 118), fill=(236, 232, 220)); [d.rectangle((310 + i * 9, 44, 310 + i * 9 + rn.choice((2, 4, 6)), 92), fill=(20, 20, 22)) for i in range(12)]; d.rectangle((310, 98, 400, 104), fill=(90, 90, 90)); return picture('ctn%d' % seed, im, .8, .02)
def carton_(c, w=.46, d=.40, h=.32, seed=0):
    k, tp = paint('kraftb', (.36, .19, .080), (.5, .3, .16), age=.4, world=False), gloss('tape', (.60, .38, .16), .25, .02)
    i = nid()   # box and picture share one ink number, else the ink line breaks into dashes
    def fn(): b = Batch(c, i); b.box((0, 0, 0), (w, d, h), k, r=.010); b.box((0, 0, h / 2 + .001), (w * .12, d + .004, .003), tp, r=.0005); b.box((0, 0, h / 2 - .0), (w - .02, .006, .004), paint('kraftd', (.20, .10, .045), age=.4, world=False), r=.0005); b.done(); card(c, (0, -d / 2 - .0015, 0), w * .985, h * .97, pic_carton(seed), idx=i)
    return grp(c, fn)
def pic_clock(txt='03:12'):
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 640, 240; im = Image.new('RGB', (W, H), (8, 3, 3)); d = ImageDraw.Draw(im); SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abfgcd'}; x = 50
    for ch in txt:
        if ch == ':': [d.rectangle((x + 4, y, x + 26, y + 22), fill=(255, 44, 26)) for y in (84, 140)]; x += 52; continue
        w, h, t_ = 96, 164, 20; G_ = dict(a=((x + 12, 38), (x + w - 12, 38 + t_)), g=((x + 12, 38 + h / 2 - t_ / 2), (x + w - 12, 38 + h / 2 + t_ / 2)), d=((x + 12, 38 + h - t_), (x + w - 12, 38 + h)), f=((x, 50), (x + t_, 38 + h / 2 - 6)), b=((x + w - t_, 50), (x + w, 38 + h / 2 - 6)), e=((x, 38 + h / 2 + 6), (x + t_, 38 + h - 12)), c=((x + w - t_, 38 + h / 2 + 6), (x + w, 38 + h - 12)))
        [d.rectangle((*G_[s_][0], *G_[s_][1]), fill=(255, 44, 26) if s_ in SEG[ch] else (34, 8, 7)) for s_ in 'abcdefg']; x += w + 28
    return picture('clk' + txt.replace(':', ''), Image.blend(im, im.filter(ImageFilter.GaussianBlur(10)), .35), .3, 2.2, .3)
def s_gware(c, cam):
    """he is the table: the foreman slams carton after carton on his bent back. The third one bends his knees, the fourth breaks them. He gets up again, with all four"""
    world((.05, .075, .11), .30); b = Batch(c, 1); fl = gloss('wfl', (.075, .085, .095), .22, coat=.4, bumps=.3); b.box((0, 3.4, -.05), (9, 12, .1), fl, r=0); b.box((0, 8.2, 2.6), (9, .2, 5.4), paint('wwl', (.075, .10, .12), (.2, .2, .2), age=.9), r=0); yl = gloss('ylw', (.62, .42, .04), .5); [b.box((x, 3.4, .002), (.07, 11, .004), yl, r=0) for x in (-1.72, 1.86)]; b.done()
    up, bm = metal('rup', (.05, .11, .20), .4, .4), metal('rbm', (.52, .20, .035), .4, .4); K_ = [paint('kr%d' % i, q, (.5, .3, .16), age=.5, world=False) for i, q in enumerate(((.36, .19, .08), (.28, .145, .06), (.42, .235, .11)))]; tp = gloss('tape', (.60, .38, .16), .25, .02); rn = random.Random(4); b = Batch(c, 3); g_ = Batch(c)
    for s_ in (-1, 1):
        for y in (1.6, 3.2, 4.9, 6.7): [g_.box((s_ * x, y, 1.85), (.07, .07, 3.7), up, r=.004) for x in (2.15, 3.05)]
        for z in (.55, 1.65, 2.75):
            [g_.box((s_ * x, 4.15, z), (.05, 5.2, .10), bm, r=.004) for x in (2.13, 3.07)]; y = 1.75
            while y < 6.5: w = rn.uniform(.42, .74); h = rn.uniform(.34, .72); rn.random() < .88 and (b.box((s_ * 2.55, y + w / 2, z + .06 + h / 2), (.70, w * .94, h), rn.choice(K_), r=.012), b.box((s_ * 2.197, y + w / 2, z + .06 + h / 2), (.004, w * .12, h), tp, r=.001)); y += w + .03
    b.done(); g_.done()
    # the loading ramp on the right, the foreman stands on it, his supply behind him
    RZ = .62; b = Batch(c); rs_, hz_, dk_ = paint('ramp', (.17, .18, .19), (.3, .2, .1), age=1.), gloss('hzy', (.70, .46, .03), .5), gloss('hzb', (.02, .02, .022), .5); b.box((1.62, .62, RZ / 2), (1.75, 1.5, RZ), rs_, r=.01); [b.box((.78 + .175 * j, -.137, RZ - .075), (.176, .012, .13), hz_ if j % 2 else dk_, r=0) for j in range(10)]; [b.box((.741, -.05 + .175 * j, RZ - .075), (.012, .176, .13), dk_ if j % 2 else hz_, r=0) for j in range(9)]; b.done()
    W_, D_, H_ = .46, .40, .32; st = [carton_(c, W_, D_, H_, k % 2) for k in range(5)]; [q((x, y, RZ + H_ * (n + .5)), (0, 0, a_)) for q, (x, y, n, a_) in zip(st, ((1.78, .42, 0, .05), (1.80, .40, 1, -.06), (2.28, .50, 0, -.1), (2.26, .48, 1, .08), (2.05, .86, 0, .2)))]
    bx = [carton_(c, W_, D_, H_, (k + 1) % 2) for k in range(4)]   # the tower on his back
    ck = Batch(c); ck.box((.80, 8.02, 3.0), (1.24, .10, .54), gloss('blk', (.01, .01, .01)), r=.02); ck.done(); card(c, (.80, 7.965, 3.0), 1.16, .435, pic_clock('03:12'), idx=999)
    b = Batch(c); sh = metal('lsh', (.05, .09, .08), .4, .3); bl = gloss('bulbw', (1, .86, .62), .3, 14.); LP = [V((-.35, .75, 3.05)), V((-.1, 3.4, 3.3)), V((0, 6.2, 3.3))]; [(b.turn(tuple(q), [(.26, .02), (.22, .06), (.06, .27), (.0, .28), (.0, .26), (.05, .25)], sh, 24), b.tube(tuple(q + V((0, 0, .24))), (q.x, q.y, 5.), .010, sh, 6)) for q in LP]; b.done(); b = Batch(c, 999); [b.blob(tuple(q + V((0, 0, .02))), .075, bl, 14) for q in LP]; b.done()
    k0 = light('SPOT', tuple(LP[0] - V((0, 0, .06))), (-.05, .0, .4), 460, (1, .80, .54), .10, c, 92, .6); [light('SPOT', tuple(q - V((0, 0, .06))), (q.x, q.y, 0), 420, (.80, .90, 1), .12, c, 100, .7) for q in LP[1:]]; ky = light('SPOT', (-2.3, -2.6, 2.2), (.0, .1, .8), 330, (.70, .82, 1), .4, c, 46, .6); rm = light('SPOT', (1.5, 3.2, 2.9), (.0, .1, 1.1), 760, COOL, .2, c, 42, .6); [setattr(q, 'visible_glossy', False) for q in (ky, rm)]
    # the floor breaks under his knees
    b = Batch(c, 999); cm_ = gloss('crackm', (.012, .013, .015), .9); rn = random.Random(11)
    for q in range(9):
        a_ = q * .72 + rn.uniform(-.2, .2); P_ = [V((0, 0, 0))]
        for j in range(4): a_ += rn.uniform(-.5, .5); P_.append(P_[-1] + V((math.cos(a_), math.sin(a_) * .9, 0)) * rn.uniform(.05, .12))
        [b.tube(tuple(p_ + V((0, 0, .001))), tuple(q_ + V((0, 0, .001))), .0052 * (1 - j / 5), cm_, 6) for j, (p_, q_) in enumerate(zip(P_, P_[1:]))]
    ckr = [b.done()]; ckr.append(ckr[0].copy()); c.objects.link(ckr[1]); [setattr(o, 'location', p_) for o, p_ in zip(ckr, ((.03, -.10, .001), (.06, .13, .001)))]; ckr[1].rotation_euler = (0, 0, 2.)
    h = hero(c); w = Wear(h, c); f = Boss_(c); MI = Mist(.055, far=9.); BT = (10, 11); LAND = (-9, -9, 10, 10.93)
    def upd(t, a):
        r = beat(t); tick(a + 7); cr = max(0., r - 11); loose(h); tq = (math.sin(t * 83), math.sin(t * 67 + 1)); shk = .006 * K(r, (9.2, .4), (10, 1.), (10.9, 1.6), (11.0, .2), (11.3, 1.8), (11.84, 1.2))
        hx = Sp(r, (9.2, .40), (9.5, .30), (10., .26), (10.92, .24), (11.0, .20), (11.2, .19), (11.5, .24), (11.9, .22)); hz = Sp(r, (9.2, .73), (9.42, .76), (9.52, .72), (9.95, .745), (10.02, .71), (10.10, .60), (10.30, .665), (10.92, .635), (10.96, .60), (11.0, .44, 'i'), (11.04, .455), (11.12, .43), (11.28, .44), (11.55, .60), (11.70, .585), (11.92, .72))
        ln = Sp(r, (9.2, 74), (10.0, 74), (10.1, 82), (10.35, 78), (10.92, 78), (11.0, 87), (11.08, 91), (11.3, 88), (11.6, 78), (11.92, 73)); nk = Sp(r, (9.2, -34), (9.5, -26), (10.0, -30), (10.09, 6), (10.4, -22), (10.9, -16), (11.0, 14), (11.08, 32), (11.26, 20), (11.42, -48), (11.65, -40), (11.92, -34))
        LF = Sp(r, (9.2, (.36, -.10, .10)), (9.5, (-.02, -.11, 0)), (10.93, (-.02, -.11, 0)), (11.0, (.52, -.11, .035)), (11.22, (.52, -.11, .035)), (11.40, (-.02, -.12, .09)), (11.48, (-.06, -.12, 0)), (12, (-.06, -.12, 0))); RF = Sp(r, (9.2, (.24, .10, 0)), (9.62, (.24, .10, 0)), (9.78, (.36, .10, .05)), (9.9, (.36, .10, 0)), (10.93, (.36, .10, 0)), (11.0, (.56, .12, .035)), (11.62, (.56, .12, .035)), (11.78, (.40, .12, .05)), (11.86, (.32, .12, 0)))
        S_ = V((tq[0], 0, tq[1])) * shk; hip = V((hx, 0, hz)) + S_; tor = V((-math.sin(ln * D), 0, math.cos(ln * D))); nkp = hip + tor * .52; dn = K(r, (10.94, 0.), (11.0, 1., 'i'), (11.34, 1.), (11.55, 0.)); ups = V((tor.z, 0, -tor.x)); ups = ups if ups.z > 0 else -ups
        kL, kR = V((LF[0] - .24, -.12, hz * .60)), V((RF[0] - .28, .12, hz * .60)); LH = kL.lerp(V((nkp.x - .20, -.17, .080)), dn) + S_ * 1.5; RH = kR.lerp(V((nkp.x - .16, .18, .080)), dn) + S_
        J = body(h, tuple(hip), PI, ln, nk, LH=tuple(LH), RH=tuple(RH), LF=tuple(LF), RF=tuple(RF), breath=.5, flat=not 10.97 < r < 11.3); w.put(3, PI, 0, t, wrap=True)
        # tower: rides on his back, every slam runs through it from the top down
        B0 = hip + tor * .27 + ups * .128; dir_ = ups.lerp(V((0, 0, 1)), .90).normalized(); wob = .020 * math.sin(r * 5.1) + .5 * shk * tq[0]; top = []
        for n, q in enumerate(bx):
            on = LAND[n]; lag = 0.
            for b_, e_ in ((10., .016), (11., .040)):
                x = (r - b_) - .035 * n
                if x > 0 and r >= on: lag += e_ * (n + .4) * math.sin(x * 15) * math.exp(-x * 4.2)
            hop = max(0., .050 * (n + 1) * math.sin(min(1., max(0., cr - .02) / .20) * PI)) if n < 3 else max(0., .02 * math.sin(min(1., max(0., cr - .02) / .16) * PI)) + .05 * 3 * math.sin(min(1., max(0., cr - .02) / .20) * PI)
            pos = B0 + dir_ * (H_ * (n + .5)) + V((wob * (n + .5) ** 1.5 * .55 + lag, 0, 0)) + V((.012, -.01, 0)) * ((n % 2) * 2 - 1) + V((0, 0, hop)); rt = Euler((0, .5 * wob * n + lag * .9 + (PI / 2 - ln * D) * .10, (.05, -.07, .06, -.04)[n])); top.append((pos, rt))
        yb = Sp(r, (9.2, PI + .2), (9.50, PI + .35), (9.80, PI + .15), (10.0, PI), (10.12, PI), (10.42, PI - 1.9), (10.55, PI - 1.9), (10.80, PI - .1), (10.93, PI), (11.1, PI), (11.4, PI + .15), (12, PI + .15)); bxp = []
        for n in (2, 3):
            l_ = LAND[n]; tg = top[n][0]
            if r >= l_: bx[n](tuple(tg), tuple(top[n][1])); bxp.append(tg); continue
            q = V(Sp(r, (l_ - .80, (1.42, .34, 1.26)), (l_ - .56, (1.18, .26, 1.70)), (l_ - .28, (.62, .12, tg.z + .52)), (l_ - .14, (.30, .04, tg.z + .50)), (l_, tuple(tg), 'i'))); bx[n](tuple(q), (0, .22 * math.sin(max(0, min(1, (r - l_ + .8) / .8)) * PI), .5 * (1 - K(r, (l_ - .6, 0.), (l_ - .1, 1.))))); bxp.append(q)
        for n in (0, 1): bx[n](tuple(top[n][0]), tuple(top[n][1]))
        i = 0 if r < 10.12 else 1; q = bxp[i]; oth = lambda s_: q + V((.03, s_ * .245, .04)); go = K(r, (10.08, 1.), (10.28, 0.), (10.34, 0.)) if r < 10.34 else 1.; rest_ = V((1.0, 0, 1.75)); aft = K(r, (11.03, 0.), (11.30, 1.)); bh = lambda s_: (V((1.45, .30 + s_ * .24, 1.52)).lerp(top[2][0] + V((.03, s_ * .245, .04)), go) if 10.12 < r < 10.13 + .21 and i else oth(s_)); BL, BR = bh(-1), bh(1); BL, BR = BL.lerp(V((1.00, .185, 1.50)), aft), BR.lerp(V((1.00, .615, 1.50)), aft)
        JB = f.pose_body((1.02 + .16 * K(r, (10.12, 0.), (10.42, 1.), (10.6, 1.), (10.85, 0.)), .40, RZ + .855 - .03 * hitk(r, (10, 10.93), 6)), yb, Sp(r, (9.2, 2), (9.6, -10), (10.0, 24), (10.14, 14), (10.45, 26), (10.70, -10), (10.93, 28), (11.1, 16), (11.4, 8)), Sp(r, (9.2, 0), (10, 12), (10.4, 10), (10.93, 14), (11.4, 20)), LH=tuple(BL), RH=tuple(BR), LF=(.92, .30, RZ), RF=(1.14, .54, RZ))
        for o in ckr: o.hide_render = r < 11; o.scale = (1, 1, 1) if r >= 11.06 else (.7, .7, 1)
        cm = (Sp(r, (9.2, (-1.42, -1.55, .60)), (9.55, (-1.34, -1.90, .56)), (10.0, (-1.10, -2.75, .55)), (10.6, (-1.02, -3.15, .62)), (10.92, (-.98, -3.10, .58)), (11.03, (-1.0, -2.72, .30), 'o'), (11.3, (-1.04, -2.80, .34)), (11.92, (-1.16, -3.05, .62))), Sp(r, (9.2, (-.20, 0, .84)), (9.55, (-.12, 0, .96)), (10., (.10, 0, 1.14)), (10.6, (.18, 0, 1.24)), (10.92, (.18, 0, 1.20)), (11.03, (-.08, 0, .90), 'o'), (11.3, (-.05, 0, .92)), (11.92, (.06, 0, 1.18))), Sp(r, (9.2, 47.), (10., 49.), (10.6, 50.), (11.03, 51.), (11.92, 50.)) * punch(t, [AT(10), AT(11)], .05))
        LA = [source(LP[0] - V((0, 0, .02)), (1, .80, .52), .60, to=(-.05, .0, 0), ang=92, reach=4.5)] + [source(q_ - V((0, 0, .02)), (.76, .88, 1), .42, to=(q_.x, q_.y, 0), ang=100, reach=5) for q_ in LP[1:]] + [source((1.5, 3.2, 2.9), COOL, .10, to=(0, .1, 1.1), ang=42, reach=5)]; hd = V(J['head'])
        ds = [lambda p, b_=b_, n=n, z_=top[n][0].z - H_ / 2, j=j: dust(p, (top[n][0].x - .22 + .15 * j, -.20, z_), (r - b_) * timing.BEAT + .012, .38, ((j - 1.5) * .8, -.9, .10), (.80, .68, .52), T=.6, spread=.62, seed=int(b_) * 5 + j, grains=.9) for b_, n in ((10., 2), (10.93, 3)) for j in range(4) if 0 <= (r - b_) * timing.BEAT < .58]
        if r >= 11: ag = cr * timing.BEAT + .01; ds += [lambda p, j=j: dust(p, (.05 + .16 * math.cos(j * 1.05), -.05 + .2 * math.sin(j * 1.05), .03), ag, .62, (math.cos(j * 1.05), math.sin(j * 1.05) - .3, .32), (.62, .60, .56), T=.75, spread=.55, seed=30 + j, grains=1.6) for j in range(6)] + [lambda p: burst_lines(p, proj(V((.02, 0, .30))), .85 * math.exp(-cr * 8), 5, (255, 240, 214), 72, .36), lambda p: redden(p, .40 * math.exp(-cr * 7))]
        sw = [lambda p, b_=b_: sweat(p, J['head'], (r - b_) * timing.BEAT, int(b_ * 10)) for b_ in (9.5, 10., 10.5, 11., 11.45) if 0 <= (r - b_) * timing.BEAT < .5]
        return dict(cam=cm, shake=bump(t, (10,), .035) + bump(t, (11,), .095, 16, 7) + bump(t, (9.5,), .014), roll=Sp(r, (9.2, -3.), (10, -1.), (10.9, 1.), (11.03, -3.5), (11.9, 0.)), caps=night(12, t, 9.72, 10.92), air=dict(focus=3.0, blur=1.2, top=.9, sat=1.12, gain=1.40, halos=[(q_, .26, (1, .84, .60), .45) for q_ in LP]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J) + capsules(JB))] + ds + sw, figs=dict(hero=h, boss=f.f))
    return upd
# ---------- home: the same table three times, his plate waits, she gets weaker ----------
def pic_chat(name='chat2'):   # her phone from far away: a dark chat, one green bubble
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (300, 560), (10, 24, 30)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 300, 74), fill=(26, 52, 60)); d.ellipse((16, 14, 62, 60), fill=(236, 150, 70)); d.rounded_rectangle((76, 26, 190, 48), 10, fill=(220, 232, 236)); d.rounded_rectangle((20, 120, 200, 186), 18, fill=(40, 62, 70)); d.rounded_rectangle((90, 230, 282, 304), 18, fill=(0, 118, 92)); [d.rounded_rectangle(q, 5, fill=(224, 238, 236)) for q in ((36, 142, 170, 154), (106, 252, 250, 264), (106, 276, 200, 286))]; d.rounded_rectangle((16, 500, 230, 544), 20, fill=(34, 54, 62)); d.ellipse((242, 498, 288, 544), fill=(0, 168, 132)); return picture(name, im, .3, 1.1, .5)
def pic_call():   # the phone he drops: mom is still on the line
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (360, 728), (16, 26, 36)); d = ImageDraw.Draw(im); [d.line((0, y, 360, y), fill=(14 + y // 40, 30 + y // 26, 44 + y // 18)) for y in range(728)]; F = lambda z: ImageFont.truetype(FONT, z); d.ellipse((96, 110, 264, 278), fill=(18, 112, 118)); d.ellipse((136, 134, 224, 222), fill=(240, 240, 238)); d.pieslice((108, 214, 252, 360), 180, 360, fill=(150, 30, 34)); d.rectangle((96, 279, 264, 362), fill=(23, 41, 58)); d.text((180, 330), 'MOM', font=F(96), fill=(255, 255, 255), anchor='mm'); d.text((180, 408), '02:14', font=F(44), fill=(150, 232, 170), anchor='mm'); d.ellipse((124, 540, 236, 652), fill=(226, 34, 34)); d.rounded_rectangle((148, 584, 212, 606), 10, fill=(255, 255, 255)); return picture('call', im, .6, 1.5, 0.)
def pic_photo():   # the message that gets him up (dev/photo.py): the table, two plates, his own under a steel bowl with mom's hand on it, dad waves
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(os.path.join(HERE, 'pic_photo_home.jpg')).convert('RGB').resize((540, 1092), Image.LANCZOS).point(lambda v: int(255 * (v / 255) ** 1.6 * .88)); d = ImageDraw.Draw(im, 'RGBA'); [d.line((0, y, 540, y), fill=(12, 18, 26, int(240 * min(1., max(0., (236 - y) / 100))))) for y in range(236)]; d.ellipse((30, 44, 134, 148), fill=(18, 112, 118)); d.ellipse((56, 60, 108, 112), fill=(240, 240, 238)); d.pieslice((40, 110, 124, 190), 200, 340, fill=(150, 30, 34)); d.text((160, 98), 'MOM', font=ImageFont.truetype(FONT, 84), fill=(255, 255, 255), anchor='lm')
    q = [(462 + 3.1 * 16 * math.sin(k / 30 * PI) ** 3, 96 - 3.1 * (13 * math.cos(k / 30 * PI) - 5 * math.cos(2 * k / 30 * PI) - 2 * math.cos(3 * k / 30 * PI) - math.cos(4 * k / 30 * PI))) for k in range(60)]; d.polygon(q, fill=(238, 36, 58)); return picture('photo_home', im, .6, .95, 0.)
def vapour(p, t, k=1., n=3, T=1.5, seed=1, col=(.80, .84, .90), up=(0, 0, 1)):   # steam that never stops: puffs of different age
    return [lambda path, i=i: dust(path, V(p) + V((.05 * math.sin(i * 2.4), 0, .02)), ((t / T + i / n) % 1.) * T * .98 + .02, .55 * k, up, col, T=T, spread=.24, seed=seed + i + 10 * int(t / T + i / n), grains=0.) for i in range(n)]
def ear(o, J, s_, yaw, k=.195, tilt=.16):   # phone held at the ear, its back to us. s_ = -1 left of the picture
    H = V(J['head']); q = H + V((s_ * k, -.055, -.03)); o(tuple(q), (0, s_ * tilt, PI if s_ < 0 else 0)); return q + V((s_ * .035, -.02, -.06))
MATCH = dict(loc=V((.0, -1.32, .66)), tgt=V((0, .02, .055)), fov=27.)   # his plate at home and his empty plate on the desk stand in the same place of the picture
def s_ghome(n):
    def fn(c, cam):
        B0 = (12, 18, 26)[n]; BL = home(c, 'ill'); d = people(c, 0); m = Mum('mom', c, dress=TEAL_, emit=0.); bothsides(m); quiet_skin(('mom', 'dad'), .5, .3); photo(c, x=.09, gone=False, im=pic_family()); MI = Mist(.05, far=8.); sw = Shawl(c) if n else None; yM, yD = -PI / 2 + .10, -PI / 2 + .42
        Lp = pool(c, (0, -.05, 2.10), (.05, .02, .8), (172, 104, 84)[n], ((1, .66, .30), (1, .74, .44), (1, .74, .44))[n], 100, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.1), (260, 300, 360)[n], COOL, 56); light('AREA', (-1.4, -3.4, 2.0), (0, 0, 1.0), (62, 48, 44)[n], ((1, .72, .46), (.55, .68, 1), (.55, .68, 1))[n], 1.3, c)
        PL = V((.50, -.12, .76)); dinner(c, (-.50, -.12, .76), .34, True, 1); n < 2 and dinner(c, (.0, -.13, .76), .34, True, 2); mine = grp(c, lambda: dinner(c, (0, 0, 0), .34, True, 3)); ph, pe, pl_ = phone(c, 3., 58) if n == 0 else (bigphone(c, pic_chat(), .125), None, None); spoon = grp(c, lambda: (lambda b, st: (b.tube((0, 0, 0), (0, 0, .15), .006, st, 8), b.blob((0, 0, .165), (.018, .007, .026), st, 12), b.done()))(Batch(c), metal('steelf', (.78, .79, .82), .16, 0)))
        if n: hk = cloth('hanky', (.42, .60, .74), (.9, .9, .9)); tis = Batch(c, fid()); [tis.blob((.030 * math.cos(k * 1.05) * (1 + .35 * (k % 2)), -.004 * (k % 3), .034 * math.sin(k * 1.05) - .012), (.036, .022, .032), hk, 14) for k in range(6)]; [tis.blob((x_, .0, z_), (.024, .016, .042), hk, 12) for x_, z_ in ((-.034, -.075), (.004, -.090), (.040, -.070))]; o = tis.done(); rd_ = gloss('blood', (.42, .008, .012), .3); tb = Batch(c, 999); [tb.blob((x_, y_, z_), (w_, .010, h_), rd_, 14) for x_, y_, z_, w_, h_ in ((.016, -.019, -.012, .020, .015), (.030, -.017, -.022, .013, .012), (.006, -.015, -.060, .007, .010))]; o2 = tb.done()
        def upd(t, a):
            r = beat(t); br = .5 + .5 * math.sin(t * 2.6); fl = 1. - (.35 * hitk(r, (18.55, 19.3), 9) if n == 1 else .6 * hitk(r, (26, 27.4), 7) if n == 2 else 0.); BL.default_value = 8 * fl; Lp.data.energy = (172, 104, 84)[n] * fl; caps = []; post = []
            if n == 0:
                land = K(r, (11.80, .17), (12.0, 0., 'i')); jit = .006 * math.sin((r - 12) * 40) * math.exp(-max(0, r - 12) * 9) * (r > 12); mine(tuple(PL + V((-.05 * land / .17, .02 * land / .17, land + abs(jit)))), (jit * 4, 0, .3)); hd_ = V(Sp(r, (11.8, tuple(PL + V((-.17, .10, .045 + land)))), (12.0, (.335, -.03, .80)), (12.25, (.335, -.03, .80)), (12.75, (.16, .06, .95)), (13.1, (.12, .02, .80)), (15, (.12, .02, .80)))); nod = .5 * hitk(r, (13, 14), 5)
                J = m.pose(add(SITF, lean=Sp(r, (11.8, 16), (12.3, 15), (12.9, 7), (14.2, 6), (15, 9)) + .8 * br, nk=Sp(r, (11.8, 6), (12.6, -2), (14, 0), (15, 6)) + 9 * nod), (0, .46), yM + Sp(r, (11.8, .28), (13., .16), (14, .34), (15, .30)), rz=.60, nh=(-.24, .20, 1.30), fh=tuple(hd_)); q = ear(ph, J, -1, yM); J = m.pose(add(SITF, lean=Sp(r, (11.8, 16), (12.3, 15), (12.9, 7), (14.2, 6), (15, 9)) + .8 * br, nk=Sp(r, (11.8, 6), (12.6, -2), (14, 0), (15, 6)) + 9 * nod), (0, .46), yM + Sp(r, (11.8, .28), (13., .16), (14, .34), (15, .30)), rz=.60, nh=tuple(q), fh=tuple(hd_))
                sp_ = V(Sp(r, (11.8, (-.36, -.02, .93)), (12.9, (-.36, -.02, .95)), (13.4, (-.33, -.02, .82)), (15, (-.33, -.02, .82)))); DJ = d.pose(add(SITF, lean=9 + .6 * br, nk=Sp(r, (11.8, 13), (12.7, 12), (13.2, 0), (15, 3))), (-.50, .46), yD + Sp(r, (11.8, -.1), (12.7, -.1), (13.3, .30), (15, .34)), rz=.60, nh=(-.66, .04, .83), fh=tuple(sp_)); spoon(tuple(sp_ + V((.0, -.03, .02))), (.9, -.5, 0))
                caps = pop('"COME HOME', (.5, .670), 1.6, t, AT(12.35), AT(14.96)) + pop('FOR ONE DINNER?"', (.5, .728), 1.6, t, AT(12.80), AT(14.96)); post = vapour(PL + V((0, 0, .07)), t, .8, 3, 1.3, 3); x = K(r, (11.8, 0.), (15, 1., 'l')); cm = (mix(CAMT[0], (.16, -4.3, 1.60), x), mix(CAMT[1], (.05, 0, 1.09), x), mix(CAMT[2], 28., x)); sh = bump(t, (12,), .012)
            elif n == 1:
                co = sum(math.exp(-max(0., r - k) * 2.6) * math.sin(min(1., max(0., r - k) / .10) * PI / 2) * (.72 + .28 * math.cos((r - k) * 21)) for k in (18, 19) if r >= k); mine(tuple(PL), (0, 0, .3)); q0 = add(SITF, lean=20 + 9 * co + 1.2 * br, nk=20 + 12 * co); J = m.pose(q0, (0, .46), yM, rz=.585, nh=(-.075, .10, 1.11), fh=(.13, .02, .83)); hd = V(J['head']); J = m.pose(q0, (0, .46), yM, rz=.585, nh=tuple(hd + V((-.035, -.165, -.105 + .006 * co))), fh=(.13, .02, .83 + .02 * co)); q_ = V(J['nh']) + V((.050, -.030, .012)); o.location = q_; o2.location = q_; o2.hide_render = r < 18.06; ph((.20, -.20, .772), (-PI / 2 + .06, 0, .35)); spoon((-.32, -.16, .775), (1.45, 0, .5))
                BK = V(J['ns']).lerp(V(J['fs']), .30) + V((0, .04, .03)); DJ = d.pose(add(SITF, lean=15 + 3 * co, nk=14 + 4 * co), (-.44, .45), yD + .32, rz=.60, nh=(-.42, .02, .83), fh=tuple(BK)); g = K(r, (19.05, 0.), (20.0, 1.)); w0 = (mix(CAMT[0], (.10, -4.6, 1.66), (r - 18) / 2), mix(CAMT[1], (.06, 0, 1.12), (r - 18) / 2), 28.4); cm = (mix(w0[0], tuple(PL + MATCH['loc']), g), mix(w0[1], tuple(PL + MATCH['tgt']), min(1., g * 1.15)), mix(w0[2], MATCH['fov'], g)); sh = bump(t, (18, 19), .010)
            else:
                f = K(r, (25.78, 0.), (26.0, 1., 'i')); bo = .035 * abs(math.sin((r - 26) * 9)) * math.exp(-max(0, r - 26) * 6) * (r > 26); mine(tuple(PL + V((0, 0, .012 * bo / .035))), (0, 0, .3)); pre = Sp(r, (25.2, .15), (25.50, .95), (25.60, .45), (25.78, 1.)); q0 = add(SITF, lean=mix(mix(10., 24., pre), 58., f) - 60 * bo + 1.4 * br, nk=mix(mix(-2., 26., pre), 14., f) - 20 * bo); J = m.pose(q0, (0, .46), yM, rz=.585, nh=(-.24, -.10, .80), fh=(.27, -.10, .80)); o.location = (-.29, -.20, .80); o2.location = (-.29, -.20, .80)
                pr = Sp(r, (25.7, 0.), (26.36, 0.), (26.42, .02), (26.52, .05), (26.7, .055), (29, .055)); tp_ = K(r, (26.30, 0.), (26.42, 1., 'i')); ph((.30 + pr * .6, -.20 - pr, .772 + .05 * (1 - tp_)), (-PI / 2 + .06 + .5 * (1 - tp_) * (r > 26), 0, .35 + 2 * pr)); rub = .03 * math.sin(max(0, r - 26.6) * 7); BK = V(J['ns']).lerp(V(J['fs']), .5) + V((-.02 + rub, .05, .06)); go = K(r, (26.1, 0.), (26.6, 1.)); DJ = d.pose(add(SITF, lean=mix(12., 27., go) + br, nk=mix(6., 22., go)), (mix(-.50, -.36, go), .47), yD + .30 * go, rz=mix(.60, .64, go), nh=tuple(V((-.52, .0, .84)).lerp(V(J['head']) + V((-.13, -.03, .085)), go)), fh=tuple(V((-.30, .02, .84)).lerp(BK, go))); spoon((-.32, -.16, .775), (1.45, 0, .5))
                x = K(r, (25.8, 0.), (29, 1., 'l')); cm = (mix(CAMT[0], (.10, -3.55, 1.38), x), mix(CAMT[1], (.08, 0, .98), x), mix(CAMT[2], 29., x)); sh = bump(t, (26,), .020)
            if sw: sw.put(J, yM)
            LA = [source((0, -.02, 2.10), (1, .70, .40), .50 * fl, to=(0, 0, .7), ang=92, reach=3.2), source((-.98, 1.6, 1.8), COOL, .22, to=(0, -.6, .9), ang=80, reach=4)]
            return dict(cam=cm, travel=1, shake=sh, caps=caps, air=dict(focus=max(1.2, (V(cm[0]) - V(cm[1])).length), blur=.9, top=.85, sat=(1.20, 1.0, .88)[n], gain=(1.32, 1.28, 1.30)[n]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J, .94) + capsules(DJ, 1.06))] + post, figs=dict(hero=m, dad=d))
        return upd
    return fn
# ---------- 15-18 the restaurant kitchen ----------
def s_gdish(c, cam):
    """the night job after the night job: phone between ear and shoulder, and every beat costs him"""
    world((.06, .085, .10), .30); rn = random.Random(6); T = [gloss('ktl%d' % k, mul((.24, .33, .30), q), .16) for k, q in enumerate((1, .82, 1.12, .6))]; gr = wood('grk', (.10, .11, .10), 0); b = Batch(c, 1); Y = 1.35; b.box((0, Y + .08, 1.8), (6, .1, 3.8), gr, r=0); [b.box((-2.3 + x * .15 + (z % 2) * .0, Y + .02, .1 + z * .15), (.142, .03, .142), T[min(3, int(rn.random() ** 2.4 * 4))], r=.006) for x in range(31) for z in range(20)]; b.done()
    st, sd = metal('sink', (.50, .54, .57), .25, .15), metal('sinkd', (.16, .18, .20), .35, .3); b = Batch(c); ZT = .90; [b.box(q, w, st, r=.012) for q, w in (((-1.10, -.02, ZT - .03), (1.5, .72, .06)), ((1.10, -.02, ZT - .03), (1.5, .72, .06)), ((0, -.34, ZT - .03), (.76, .09, .06)), ((0, .29, ZT - .03), (.76, .10, .06)))]; b.box((0, -.02, ZT - .30), (.72, .56, .02), sd, r=0); [b.box(q, w, st, r=.004) for q, w in (((-.355, -.02, ZT - .16), (.02, .58, .30)), ((.355, -.02, ZT - .16), (.02, .58, .30)), ((0, .25, ZT - .16), (.72, .02, .30)))]; b.box((0, -.375, .52), (3.7, .02, .72), st, r=.004); [b.box((x, -.388, .52), (.015, .006, .70), sd, r=0) for x in (-1.2, -.4, .4, 1.2)]; b.path([(-.24, .32, ZT), (-.24, .32, ZT + .30), (-.24, .26, ZT + .38), (-.24, .12, ZT + .40), (-.24, .05, ZT + .35)], .016, st); b.done()
    fo = gloss('foam', (.86, .92, .96), .3, .03, .3); b = Batch(c, 999); b.box((0, -.02, ZT - .075), (.70, .54, .03), gloss('suds', (.70, .80, .84), .5, .02, .2, .9), r=0)
    for _ in range(620):   # suds: many small bubbles in low hills, not a row of eggs
        x, y = rn.uniform(-.34, .34), rn.uniform(-.28, .23); hill = .5 + .5 * math.sin(x * 11 + 1.2) * math.cos(y * 13 + .4); hill > .3 and b.blob((x, y, ZT - .068 + .050 * hill * rn.uniform(.7, 1)), (lambda q: (q * 1.3, q * 1.3, q))(rn.uniform(.008, .022)), fo, 8)
    b.done(); wt = glass('wjet', (.8, .92, 1), .02, .25, .5); wj = Batch(c, 999); wj.tube((-.24, .05, ZT + .35), (-.24, .045, ZT - .06), .007, wt, 10, .009); wj.done()
    for k in range(9): plate2(c, (-.56 + rn.uniform(-.022, .022), .02 + rn.uniform(-.02, .02), ZT + .024 * k), .30)
    for k in range(13): plate2(c, (-1.02 + rn.uniform(-.02, .02), .12 + rn.uniform(-.02, .02), ZT + .024 * k), .28)
    for k in range(11): plate2(c, (1.0 + rn.uniform(-.012, .012), .14 + rn.uniform(-.01, .01), ZT + .024 * k), .28)
    dt = gloss('stew', (.52, .17, .035), .12, .02, bumps=.35); b = Batch(c); [b.blob((-.56 + rn.uniform(-.08, .08), .02 + rn.uniform(-.07, .07), ZT + .024 * 9 + .010), (.03, .024, .006), dt, 9) for _ in range(6)]; b.done()
    for k in range(7): plate2(c, (.56 + rn.uniform(-.006, .006), .03 + rn.uniform(-.006, .006), ZT + .024 * k), .30)
    b = Batch(c); b.box((0, -1.42, .70), (1.7, .46, .03), st, r=.01); [b.tube((x, -1.62, 0), (x, -1.62, .70), .012, st, 8) for x in (-.80, .80)]; b.done(); f_ = Batch(c)   # what still waits for him: a trolley full of dirty plates close to the lens
    for x, y, n_, w_ in ((-.60, -1.42, 11, .30), (-.33, -1.50, 6, .27), (.40, -1.48, 8, .30), (.70, -1.40, 13, .28)): [plate2(c, (x + rn.uniform(-.014, .014), y + rn.uniform(-.012, .012), .717 + .024 * k), w_) for k in range(n_)]; [f_.blob((x + rn.uniform(-.09, .09), y + rn.uniform(-.09, .09), .717 + .024 * n_ + .010), (rn.uniform(.018, .040), rn.uniform(.016, .030), .007), dt, 9) for _ in range(7)]
    f_.done()
    b = Batch(c); sh = wood('kshelf', (.30, .18, .10), 0); b.box((0, Y - .14, 2.02), (2.6, .26, .035), sh); b.done(); [setattr(o_, 'location', V(o_.location) + V((x, Y - .15, 2.04))) for x, w_ in ((-.86, .34), (-.38, .28), (.52, .32), (.95, .26)) for o_ in [pot(c, w_)] if o_]
    b = Batch(c); rl = metal('rail', (.5, .52, .55), .25, .1); b.tube((-1.4, .62, 2.36), (1.4, .62, 2.36), .012, rl, 8); pp_ = paint('tick', (.80, .78, .70), age=.2, world=False); ik = gloss('blk', (.01, .01, .01)); [(b.box((x, .612, 2.26), (.10, .003, .19), pp_, rot=(rn.uniform(-.1, .1), 0, rn.uniform(-.06, .06)), r=0), [b.box((x + rn.uniform(-.01, .01), .608, 2.31 - .024 * j), (rn.uniform(.04, .075), .002, .005), ik, r=0) for j in range(6)]) for x in (-.95, -.80, -.62, .46, .60, .78, .92)]; b.done()
    b = Batch(c, 999); tm = gloss('ktube', (.86, 1, .94), .3, 6.); b.tube((-.55, .75, 2.86), (.55, .75, 2.86), .024, tm, 12); b.done(); light('AREA', (0, .60, 2.82), (0, .1, .9), 44, (.82, 1, .93), .9, c); wm = light('SPOT', (-1.9, .9, 1.9), (.1, .3, 1.15), 460, (1, .58, .26), .25, c, 50, .6); ke = light('AREA', (1.3, -2.2, 2.3), (0, .2, 1.1), 36, (.70, .86, 1), 1., c); [setattr(q, 'visible_glossy', False) for q in (wm,)]
    h = hero(c); ph = bigphone(c, pic_call(), .118); MV = [grp(c, lambda: plate2(c, (0, 0, 0), .30)) for _ in range(4)]; MI = Mist(.05, low=(.0, .3), far=6.); BT = (15, 16, 17, 18); SX, SY = .56, .03; zt = lambda i: ZT + .024 * (7 + i); DP = V((-.56, .02, ZT + .024 * 9 + .02)); W0 = V((.02, .0, ZT + .10))
    DR, TL = V((-.105, .105, .002)), V((.03, .140, .004)); SR, SL_ = V((-.150, -.01, .004)), V((.145, -.045, -.004))   # where his hands hold a plate: back rim on the piles, side rims in the water
    def way(i, r):   # one plate: off the dirty pile, round the water, up, down on the clean pile exactly on the beat
        k = 15 + i; T_ = V((SX, SY, zt(i)))
        if r < k - .72: return DP, 0.
        if r >= k: x = r - k; return T_ + V((0, 0, .010 * math.exp(-x * 9) * abs(math.sin(x * 22)))), 0.
        w = V((.035 * math.cos(r * 24), 0, .028 * math.sin(r * 24))) * K(r, (k - .54, 0.), (k - .47, 1.), (k - .41, 1.), (k - .35, 0.)); p = V(Sp(r, (k - .72, tuple(DP)), (k - .48, tuple(W0)), (k - .36, tuple(W0)), (k - .20, (.36, -.04, ZT + .42)), (k - .08, (SX - .03, SY, ZT + .36)), (k, tuple(T_)))); return p + w, K(r, (k - .72, 0.), (k - .48, 1.05), (k - .34, 1.05), (k - .10, .25), (k, 0.))
    WT = V((-.05, -.08, ZT + .17)); PR = W0 + Euler((1.05, 0, 0)).to_matrix() @ SR
    w = Wear(h, c); shr = Shards(c, 13, 6); lq = Liquid(c, 'soapw', gloss('soapwater', (.60, .74, .80), .05, .03, .9), .020)
    def suds(n, seed, w_, h_):   # foam that hangs on his face: many small bubbles, like in the sink
        rn_ = random.Random(seed); b = Batch(c, 999)
        for _ in range(n): u, v = rn_.gauss(0, .42) * w_, rn_.gauss(0, .42) * h_; q = rn_.uniform(.007, .017); d_ = V((u, v, 1)).normalized() * .158; b.blob(tuple(d_), (q, q, q), fo, 8)
        return b.done()
    FO = [suds(34, 5, .52, .40), suds(26, 7, .40, .36), suds(16, 9, .3, .3)]; pk_ = [new(disc(lambda x, y: (x, y, 0), 31 + n, .24), stain('wpink', (.62, .05, .06), .85, .3, 3.), c, 999) for n in (0, 1)]; W0_ = V((0, -.09, .885)); CR = V((SX - .05, SY - .03, zt(1) + .02))
    FACE = ((-.10, -.62), (.55, .55), (-.75, .05))   # suds on his face: to his left, up
    def upd(t, a):
        """15 the plate slams down, 16 the next one breaks in his hand, he nods off on his feet, 17 his face drops into the dishwater, and he goes on"""
        r = beat(t); hit = hitk(r, (15, 18), 8); loose(h); after = r >= 17.30; i, k = (0, 15) if r < 15.001 else (1, 16) if not after else (2, 18); u = r - k + 1; jx = .006 * math.sin((r - 15) * 30) * math.exp(-(r - 15) * 6) if r > 15 else 0.; Q = lambda j, r_: way(j, r_ if j < 2 else r_ - 1)   # the last plate has the path of number 2 one beat later
        for j, o_ in enumerate(MV): p, tl = Q(j, r) if j < 3 else (DP, 0.); hid = j > i or j == 3 or (j == 1 and r >= 16); p = p - V((0, 0, .024)) * (j == 2) * K(r, (17.6, 0.), (17.9, 1.)); o_((0, 0, -5) if hid else tuple(p + V((jx * (j < i), 0, 0))), (tl, 0, 0))
        trm = lambda s_: V((.007 * math.sin(t * 84 + s_), .003 * math.sin(t * 63), .008 * math.sin(t * 71 + s_ * 2))) * (1. if r > 15.1 else .5); DG = DP + DR
        p, tl = Q(i, r); Rm = Euler((tl, 0, 0)).to_matrix(); hR = p + Rm @ DR.lerp(SR, K(u, (.28, 0.), (.50, 1.))); hL = p + Rm @ SL_.lerp(TL, K(u, (.66, 0.), (.92, 1.))); TG = V((SX, SY, zt(0))) + TL
        RH = WT.lerp(DG, K(u, (-.22, 0.), (.27, 1.))) if u < .28 else hR if u < .62 else PR.lerp(WT, K(u, (.62, 0.), (.82, 1.))).lerp(DG, K(u, (.78, 0.), (1.27, 1.))); e = K(u, (.03, 0.), (.48, 1.)); LH = TG.lerp(hL, e) + V((0, 0, .07 * math.sin(e * PI))) if u < .48 else hL
        ln = Sp(r, (14.28, 14), (14.56, 19), (14.84, 5), (15, 20), (15.08, 16), (15.28, 15), (15.56, 22), (15.84, 6), (16., 21), (16.07, -6), (16.22, -9), (16.45, 10), (16.62, 34), (16.70, 30), (16.86, 50), (17.0, 66, 'i'), (17.18, 64), (17.30, 14), (17.38, -13), (17.56, 14), (17.84, 6), (18, 20), (18.1, 16)); nk = Sp(r, (14.28, 2), (16., 0), (16.07, -16), (16.25, -8), (16.45, 26), (16.62, 38), (16.70, 20), (16.86, 34), (17.0, 38), (17.18, 34), (17.30, -30), (17.40, -34), (17.6, 4), (18, 0))
        hx = Sp(r, (14.28, -.11), (14.56, 0.), (14.90, .12), (15.01, .14), (15.28, -.11), (15.56, 0.), (15.90, .12), (16.01, .13), (16.3, .08), (16.7, .03), (17.0, .0), (17.3, .0), (17.56, .0), (17.90, .12), (18.01, .14)); hy = Sp(r, (14.2, .46), (16.4, .46), (17.0, .64, 'i'), (17.18, .64), (17.36, .47), (18, .46)); hz = Sp(r, (14.2, .84), (16., .82), (16.4, .83), (16.66, .80), (17.0, .785, 'i'), (17.18, .79), (17.36, .85), (18, .82)); yw = -PI / 2 + Sp(r, (14.28, -.30), (14.56, 0.), (14.96, .31), (15.01, .32), (15.28, -.30), (15.56, 0.), (15.96, .31), (16.05, .10), (16.3, .20), (16.7, .05), (17.0, .02), (17.28, .0), (17.56, .0), (17.96, .31), (18.1, .32))
        if 16 <= r < 17.5:   # the cut hand jerks away, then both sink into the water, then they grab the next plate
            sh_ = V((.045 * math.sin((r - 16) * 46), 0, .02 * math.cos((r - 16) * 46))) * math.exp(-(r - 16) * 5); a_ = V(Sp(r, (16, tuple(hL)), (16.07, (.52, -.12, 1.42)), (16.34, (.44, -.16, 1.36)), (16.62, (.20, -.10, .98)), (16.9, (.21, -.05, .90)), (17.16, (.21, -.05, .90)), (17.28, (.36, -.06, 1.05)), (17.5, (.12, -.09, 1.06)))) + sh_; b_ = V(Sp(r, (16, tuple(DG)), (16.10, (-.30, -.02, 1.24)), (16.36, (-.24, -.04, 1.14)), (16.62, (-.18, -.08, .97)), (16.9, (-.21, -.04, .90)), (17.16, (-.21, -.04, .90)), (17.30, tuple(DG)), (17.5, tuple(DG)))); LH = a_.lerp(LH, K(r, (17.30, 0.), (17.48, 1.))); RH = b_ if r < 17.29 else RH
        J = body(h, (hx, hy, hz), yw, ln, nk if r > 15.9 else 8 - .5 * ln, LH=tuple(V(LH) + trm(0)), RH=tuple(V(RH) + trm(2)), LF=(.16, .40, 0), RF=(-.16, .48, 0), breath=1.); tel = K(r, (15.98, 1.), (16.08, 0.)); tel > 0 and side_head(h, V((1, 0, -.25)), .085 * tel); H = V(J['head']); w.put(3, yw, 0, t, bleed=1 + .5 * K(r, (16., 0.), (16.8, 1.)), wet=.4)
        # the phone sits between ear and shoulder until the plate breaks, then it is gone
        E0 = H + V((.150, -.045, -.085)); fl_ = max(0., (r - 16.02) * timing.BEAT); P_ = V((.30, .02, 1.33)) + V((.55, -2.3, .9)) * fl_ - V((0, 0, 4.9 * fl_ * fl_)); ph(*((tuple(E0), (0, .62, PI)) if r < 16.02 else (tuple(P_ if P_.z > -.2 else V((0, 0, -5))), (.30 * math.sin(fl_ * 11), .62 + 1.1 * fl_, PI + (PI + .45) * min(1., fl_ / .13)))))
        shr.put(CR, (r - 16) * timing.BEAT, lambda q: ZT - .055 if abs(q.x) < .35 and -.29 < q.y < .24 else ZT + .008 if -.40 < q.y < .35 else .01)
        for n, o_ in enumerate(pk_): e_ = K(r, (16.55 + .1 * n, 0.), (17.3, 1.)); o_.hide_render = r < 16.5; o_.matrix_world = Matrix.Translation(((.15, .05)[n], (-.14, -.18)[n], ZT - .020 + .002 * n)) @ Matrix.Diagonal(((.13, .10)[n] * e_ + .003, (.07, .06)[n] * e_ + .003, 1, 1))
        fw = V((math.cos(yw), math.sin(yw), 0)); lf_ = V((-fw.y, fw.x, 0)); upv = (H - V(J['neck'])).normalized(); fw2 = (fw - upv * fw.dot(upv)).normalized()
        for o_, (u_, v_) in zip(FO, FACE): d_ = (fw2 + lf_ * u_ + upv * (v_ - .10 * K(r, (17.3, 0.), (18, 1.)))).normalized(); o_.hide_render = r < 17.04; o_.matrix_world = Matrix.Translation(H) @ d_.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        cm = (Sp(r, (14.8, (1.42, -2.52, 1.62)), (16, (1.52, -2.30, 1.54)), (16.6, (1.30, -2.14, 1.44)), (17, (1.12, -2.02, 1.38)), (17.4, (1.16, -2.10, 1.40)), (18.1, (1.30, -2.34, 1.50))), Sp(r, (14.8, (.12, .12, 1.16)), (16, (.16, .10, 1.16)), (16.6, (.10, .08, 1.10)), (17, (.05, .06, 1.02)), (17.12, (.05, .06, 1.02)), (17.4, (.06, .10, 1.16)), (18.1, (.14, .10, 1.14))), Sp(r, (14.8, 42.), (16, 41.), (17, 38.), (18.1, 42.)) * punch(t, [AT(q) for q in (15, 16, 17, 18)], .05)); LA = [source((0, .75, 2.84), (.84, 1, .94), .40, reach=3.), source((-1.9, .9, 1.9), (1, .58, .26), .22, to=(.1, .3, 1.15), ang=50, reach=4)]
        tw = [lambda path, B_=B_: drops(path, V((SX, SY - .10, zt(0) + .02)), (r - B_) * timing.BEAT, 1.5, (.2, -.6, .8), (206, 228, 244), T=.45, seed=B_) for B_ in (15, 18) if 0 <= (r - B_) * timing.BEAT < .45]
        if 16 <= r < 17: ag = (r - 16) * timing.BEAT; tw += [lambda p: drops(p, tuple(CR), ag, 2.2, (.1, -.6, .6), (140, 6, 10), T=.5, seed=6), lambda p: burst_lines(p, proj(CR), .8 * math.exp(-(r - 16) * 8), 9, (255, 250, 236), 70, .28), lambda p: redden(p, .40 * math.exp(-(r - 16) * 7)), lambda p: dust(p, tuple(CR), ag, .30, (0, -.4, .6), (.94, .95, .93), T=.4, spread=1., seed=12, grains=2.2)]
        B_ = []
        if 17 <= r < 18:   # his face hits the dishwater: a crown that stands up all round, and a second one when he tears his head out again
            ag = (r - 17) * timing.BEAT + .012; ri = lambda u: V((math.cos(u * TAU), math.sin(u * TAU) * .8, 0)); B_ = fan(lambda u: W0_ + ri(u) * .13 - V((0, 0, .03)), 34, 7, lambda u: ri(u) * 1.9 + V((0, -.3, 4.4 + 1.1 * math.sin(u * 31))), lambda u: ag, .034, 8, 2.5, (.16, .36), .5, (.15, .34))
            if r > 17.22: ag2 = (r - 17.22) * timing.BEAT; rg = random.Random(9); B_ += [(thrown(H + V((math.cos(an) * .15, .02, math.sin(an) * .15)), (math.cos(an) * v_, .5, math.sin(an) * v_ + .8), ag2, 3.), .017 * k_ * max(0., 1 - max(0., ag2 - .08) / .16)) for an, v_, k_ in ((rg.uniform(.1, .9) * PI, rg.uniform(1.6, 5.), rg.uniform(.6, 1.3)) for _ in range(60))]
            tw += [lambda p: drops(p, tuple(W0_), ag, 3.0, (0, -.4, 1.1), (222, 238, 246), T=.5, seed=15), lambda p: dust(p, tuple(W0_ + V((0, -.05, .05))), ag, .34, (0, -.5, 1), (.94, .97, 1.), T=.5, spread=.7, seed=17, grains=0.)]
        lq.put(B_)
        if 17.24 <= r < 18: ag3 = (r - 17.24) * timing.BEAT; tw += [lambda p: drops(p, tuple(H + V((0, -.12, .05))), ag3, 2.4, (.2, -.5, .9), (206, 228, 244), T=.4, seed=18)]
        return dict(cam=cm, shake=bump(t, (15, 18), .014) + bump(t, (16,), .040) + bump(t, (17,), .055, 14, 8), roll=Sp(r, (15, 2.), (16, 3.5), (17, -1.5), (18, 1.2)), caps=pop('"SOON, MOM."', (.5, .757), 1.7, t, AT(14.98), AT(16.55)) + night(18, t, 16.60, 17.95), air=dict(focus=2.75, blur=1.0, top=.9, sat=1.12, gain=1.24, halos=[(V((x, .75, 2.86)), .22, (.86, 1, .95), .35) for x in (-.4, 0, .4)]), pre=[MI.grab], post=vapour((-.16, .10, ZT + .02), t, .42, 4, 1.5, 5, up=(-.25, .1, 1)) + vapour((.22, .12, ZT + .02), t + .5, .34, 3, 1.5, 9, up=(.2, .1, 1)) + [lambda p: MI.paint(p, t, LA, capsules(J))] + tw, figs=dict(hero=h))
    return upd
# ---------- 16.5-22.5 the bike is dead, he pushes it up the hill ----------
TH = 16.5; UP = V((-math.sin(TH * D), 0, math.cos(TH * D)))   # the hill rises to the left. The road stays z = 0 (water, rain, feet and wheels need no change); houses, lamps and the camera lean instead. UP = straight up in the real world
def level(cm):
    """how far the camera has to roll so that the houses stand upright in the picture"""
    q = (V(cm[1]) - V(cm[0])).to_track_quat('-Z', 'Y'); return math.atan2(-UP.dot(q @ V((1, 0, 0))), UP.dot(q @ V((0, 1, 0)))) / D
def hill(c, x0=-8.5, x1=8.5, seed=4, y=5.1):
    """a steep wet street: every house stands upright on its own stone foot, so the row climbs like stairs"""
    from rich import BLK, block, brick, ground, sky, wires, stick_stage
    world((.05, .07, .13), .30); wetstone('wetr', (.050, .054, .07), .52); sky(c, lo=(.055, .07, .13), mid=(.03, .04, .085), hi=(.008, .012, .035), e=.6, cloud=.6, name='skn'); ground(c, 1.35, y); rn = random.Random(seed); Rt = (0, -TH * D, 0); x, k = x0, seed; st = paint('stone', (.3, .28, .33), (.2, .18, .2), age=.7)
    while x < x1:
        col, kind, _, _ = BLK[k % len(BLK)]; w, h_ = rn.uniform(1.75, 2.35), rn.uniform(4.0, 5.8); kind == 'brick' and brick('bk%s' % str(col), col, world=False)
        def fn(): block(c, 0, w - .03, h_, y, k, col, kind, None, .46, fire=k % 4 == 0, idx=20 + k % 30); b = Batch(c, 20 + k % 30); b.box((0, y + .46, -.55), (w + .03, 1.06, 1.3), st, r=.01); b.done()
        grp(c, fn)((x + w / 2, 0, .12), Rt); x += w / math.cos(TH * D); k += 1
    def far():
        for L, (yy, cc, e) in enumerate(((11.5, (.2, .1, .25), .30), (9.6, (.13, .075, .18), .22))):
            b = Batch(c, 3); m = gloss('hfar%d' % L, cc, 1, e, var=.12); w1 = gloss('hfarw%d' % L, (1, .6, .35), 1, .75 - .2 * L); xx = x0 - 4
            while xx < x1 + 5:
                w, h_ = rn.uniform(.8, 1.8), rn.uniform(6.0, 10.) - 1.2 * L; b.box((xx + w / 2, yy, h_ / 2 - 2), (w, .4, h_ + 4), m); [b.box((xx + .13 + i * .16, yy - .21, .8 + j * .24), (.07, .01, .11), w1, r=.001) for i in range(int((w - .15) / .16)) for j in range(int((h_ - 1) / .24)) if rn.random() < .3]; xx += w + rn.uniform(0, .25)
            b.done()
    grp(c, far)((0, 0, 0), Rt); wires(c, 4.2, 5.2, 3); P_ = []
    for xl, e, sd in ((-1.45, 1050, 1), (2.75, 620, -1)):
        q = []; g_ = grp(c, lambda: q.append(lamp(c, 0, 0, 2.75, e, (1, .70, .40), sd))); g_((xl, 1.75, 0), Rt); q[0][0].visible_glossy = False; P_.append(Matrix.Translation((xl, 1.75, 0)) @ Euler(Rt).to_matrix().to_4x4() @ q[0][1])
    return P_
def rills(path, sm, t, cam, x, n=110, v=2.6, seed=4):
    """rain water runs down the hill over the road, most of it in the gutter: thin bright threads on the ground, hidden behind everything that stands on it"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; o = Image.new('RGB', (W, H)); d = ImageDraw.Draw(o); cl = V(cam); zh, zw = sm.z.shape[:2]; foc = .5 / math.tan(S.camera.data.angle_y / 2) * H; M = S.camera.matrix_world.normalized().inverted()
    def pr(p): q = M @ p; return (W / 2 + q.x / -q.z * foc, H / 2 - q.y / -q.z * foc, -q.z) if q.z < -.3 else None
    for i in range(n):
        rn = random.Random(seed * 977 + i); y0 = rn.uniform(-1.7, 1.30) if i % 3 else rn.uniform(1.0, 1.28); vi = v * rn.uniform(.7, 1.35); Ln = rn.uniform(.18, .62); x_ = x - 4 + (rn.random() * 8 + vi * t) % 8; P_ = []
        for j in range(7): xx = x_ + Ln * j / 6; P_.append(V((xx, y0 + .035 * math.sin(xx * 3.1 + i) + .012 * math.sin(xx * 11 + 2 * i), .005)))
        Q = [pr(p) for p in P_]
        if None in Q: continue
        m = Q[3]
        if not (0 <= m[0] < W and 0 <= m[1] < H) or float(sm.z[int(m[1] / H * zh), int(m[0] / W * zw)]) < (P_[3] - cl).length * .96: continue
        c_ = sm.lit(P_[3] + V((0, 0, .1))); wd = max(1, int(.011 * foc / m[2]))
        for j in range(6): e = math.sin(PI * (j + 1) / 7); d.line(Q[j][:2] + Q[j + 1][:2], fill=tuple(int(min(255, 210 * v_ * e)) for v_ in c_), width=wd)
    o = o.filter(ImageFilter.GaussianBlur(W * .0007)); Image.fromarray(np.minimum(255, np.asarray(im, np.uint16) + np.asarray(o, np.uint16)).astype(np.uint8)).save(path)
def smoke(path, zm, p0, t, k=1., up=(0, 0, 1), wind=(.5, 0, 0), T=1.35, rate=10., seed=3, R=(.07, .33), lo=(.20, .20, .235), hi=(.88, .83, .76), lit=(-.7, -.7)):
    """smoke of a dead engine: every puff is born at p0, rises, grows and thins out, bright on the side of the lamp, dark below. Hidden pixel by pixel behind whatever stands in front (zm = depth picture)"""
    import numpy as np
    from PIL import Image, ImageFilter
    if k <= .02: return
    im = Image.open(path).convert('RGB'); W, H = im.size; w, h = W // 3, H // 3; M = S.camera.matrix_world.normalized().inverted(); foc = .5 / math.tan(S.camera.data.angle_y / 2) * h; Z = np.asarray(Image.fromarray(np.minimum(zm, 60).astype(np.float32)).resize((w, h), Image.BILINEAR), np.float32)
    g = np.random.default_rng(seed); N_ = sum(a_ * np.asarray(Image.fromarray((g.random((q, q)) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC), np.float32) / 255 for q, a_ in ((9, .6), (21, .4))); A = np.zeros((h, w), np.float32); C = np.zeros((h, w, 3), np.float32); lo, hi = np.array(lo), np.array(hi); j1 = int(t * rate)
    for j in range(j1 - int(T * rate), j1 + 1):   # the oldest first
        rn = random.Random(seed * 131 + j); age = t - j / rate
        if not 0 <= age < T: continue
        u = age / T; e = (1 - math.exp(-2.2 * age)) / 2.2; p = V(p0) + V(up) * (1.55 * e * rn.uniform(.8, 1.2) + .1 * age) + V(wind) * age * rn.uniform(.6, 1.3) + V((rn.uniform(-1, 1), rn.uniform(-.6, .6), 0)) * .16 * u; q = M @ p
        if q.z > -.4: continue
        x, y = w / 2 + q.x / -q.z * foc, h / 2 - q.y / -q.z * foc; r_ = (R[0] + (R[1] - R[0]) * u ** .7) * rn.uniform(.75, 1.2) * foc / -q.z; x0, x1, y0, y1 = [int(v_) for v_ in (max(0, x - 1.5 * r_), min(w, x + 1.5 * r_ + 1), max(0, y - 1.5 * r_), min(h, y + 1.5 * r_ + 1))]
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = (xx - x) / r_, (yy - y) / r_; n = N_[((yy - y) * 34 / r_ + 97 * (j % 7)).astype(int) % 256, ((xx - x) * 34 / r_ + 53 * (j % 11)).astype(int) % 256]; d2 = dx * dx + dy * dy; a = k * .95 * (1 - u) ** .9 * min(1., .3 + age * 9) * np.clip(1.25 - d2 * (1.05 + 1.3 * n), 0, 1) ** 1.2 * (Z[y0:y1, x0:x1] > -q.z - .10); a = np.clip(a, 0, .9)[..., None]; b_ = np.clip(.42 + .55 * (dx * lit[0] + dy * lit[1]) + .5 * (n[..., None][..., 0] - .5), 0, 1)[..., None]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - a) + (lo + (hi - lo) * b_) * a; A[y0:y1, x0:x1] = A[y0:y1, x0:x1] * (1 - a[..., 0]) + a[..., 0]
    U_ = lambda m: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; al = U_(A)[..., None]; x_ = np.asarray(im, np.float32) * (1 - al) + U_(C) * 255; Image.fromarray(np.clip(x_, 0, 255).astype(np.uint8)).save(path)
def no_mirror(c, side=1):
    """the mirror on our side stood right in front of the phone: the crash of the first night took it"""
    import bmesh
    for o in c.objects:
        if o.type == 'MESH' and 'scoch' in [m.name for m in o.data.materials if m]:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > 1.03 and v.co.y * side > .15], context='VERTS'); b.to_mesh(o.data); b.free()
class Pack_:
    """a carton that has come off: flies, lands on its edge, bounces and tumbles on down the hill"""
    def fall(s, a):
        M0 = s.at0; p, v, g = M0.to_translation(), V((3.0, -.75, 0)) + UP * 2.0, UP * -9.8; T1 = .40
        for i in range(60):
            if (p + v * (i / 60) + g * .5 * (i / 60) ** 2).z < .19: T1 = i / 60; break
        q = p + v * min(a, T1) + g * .5 * min(a, T1) ** 2
        if a > T1: b = a - T1; v2 = V((2.6, -.5, 0)) + UP * 1.5; q = q + v2 * b + g * .5 * b * b; q.z = max(.17, q.z)
        return Matrix.Translation(q) @ Euler((.9 * a, 10.5 * a, .6 * a)).to_matrix().to_4x4() @ M0.to_3x3().to_4x4()
class Pack(Pack_):
    """three cartons on a wooden porter's frame, roped to his back. put(hip, lean, hop): follows his spine, hop = how far the load has jumped off his back"""
    D_, H_ = .34, .30
    def __init__(s, c):
        s.bx = [carton_(c, .46, s.D_, s.H_, k % 2) for k in range(3)]; s.pl = ((0, .375, .125), (.012, .375, .430), (-.015, .452, .738))
        def fn():
            b = Batch(c); wd, rp = wood('porter', (.30, .17, .08), 2), cloth('strapb', (.055, .06, .075)); [b.tube((x, .185, -.06), (x, .185, .68), .017, wd, 10) for x in (-.15, .15)]; [b.tube((-.19, .185, z), (.19, .185, z), .014, wd, 10) for z in (-.02, .30, .62)]; b.box((0, .37, -.040), (.42, .38, .022), wd, r=.004); b.done(); b = Batch(c)
            for x in (-.105, .105): b.path([V((x, y, z)) for y, z in ((.178, .47), (.10, .545), (.0, .560), (-.080, .525), (-.122, .43), (-.130, .32), (-.112, .21), (-.03, .14), (.08, .10), (.178, .08))], .0150, rp, 10)
            b.done()
        s.fr = grp(c, fn)
        def ro(k):
            def g(): b = Batch(c); rp = cloth('strapb', (.055, .06, .075)); [b.box((0, 0, z), (.468, s.D_ + .008, .020), rp, r=.002) for z in (-.055, .065)]; b.done()
            return grp(c, g)
        s.ro = [ro(k) for k in range(3)]
    def put(s, hip, lean, hop=0., sway=0., lost=None):
        """lost = seconds since the top carton broke loose, thrown down the hill"""
        L = (lean + sway) * D; tor, ups = V((-math.sin(L), 0, math.cos(L))), V((math.cos(L), 0, math.sin(L))); R_ = Matrix((V((0, -1, 0)), ups, tor)).transposed().to_4x4(); M = Matrix.Translation(V(hip)) @ R_; put_m(s.fr, M)
        for k, (q, r_, p) in enumerate(zip(s.bx, s.ro, s.pl)): m = Matrix.Translation(UP * hop * (.55 + .45 * k)) @ M @ Matrix.Translation(p) @ Euler((.02 * (k - 1) + .5 * hop * k, 0, (.03, -.045, .06)[k])).to_matrix().to_4x4(); m = m if k < 2 or lost is None else s.fall(lost); put_m(q, m); put_m(r_, m)
        return M @ V((0, .40, .45))
def pk_at(hip, lean, k=2, p=(-.015, .452, .738)):
    L = lean * D; tor, ups = V((-math.sin(L), 0, math.cos(L))), V((math.cos(L), 0, math.sin(L))); return Matrix.Translation(hip) @ Matrix((V((0, -1, 0)), ups, tor)).transposed().to_4x4() @ Matrix.Translation(p)
def s_gpush(c, cam):
    """14.4 to 22.5: the engine is dead, mom is calling on the phone in front of him, he has no hand free. One heavy step on every beat (15, 16, 17) up the hill with the load on his back. 17.5 his foot slips, 18 both knees on the road, the bike pushes him back down and he does not let go, 19 he rams a foot into the road and it stops, a photo lands on the phone: the table, three plates, his own covered. Time almost stands still while he looks at it. 21 his bandaged hand slams back on the bar and he gets up: "SOON, MOM.", 22 he shoves, the engine catches, light. The keys below are the first, faster version; HILL (grind_clock.py) says when they are on. ag(k) = real seconds since key k"""
    P1, P2 = hill(c); h = hero(c); w = Wear(h, c); sc_ = ride(c); hd = headlight(c, 0); ph, ph2 = bigphone(c, pic_call(), .150), bigphone(c, pic_photo(), .150); pk = Pack(c); MI = Mist(.07, low=(.5, .30), far=16.); BY = -.47
    back = light('SPOT', (0, 2.6, 3.0), (0, 0, .9), 2300, COOL, .25, c, 54, .5); key = light('SPOT', (0, -2.6, 3.2), (0, 0, .9), 680, (.66, .78, 1), .3, c, 48, .6); wm = light('SPOT', (0, 1.4, 2.6), (0, 0, 1), 260, (1, .66, .36), .12, c, 74, .6); gl = light('SPOT', (0, 0, 1), (1, 0, 1), 9, (.66, .94, 1), .05, c, 110, .8); [setattr(L_, 'visible_glossy', False) for L_ in (back, key, wm, gl)]
    ST, SL = (16.0, 16.5, 17.0, 17.5, 18.0), .40; ss_ = lambda u: (lambda q: q * q * (3 - 2 * q))(max(0., min(1., u))); HIT = (19, 20, 21, 22); no_mirror(c)
    def X(r):
        x = 1.15 - SL * sum(ss_((r - b) / .46) for b in ST)
        if r > 18.95: x += Sp(r, (18.95, 0.), (19.2, .05), (19.5, .25), (19.8, .56), (20.0, .74), (20.06, .775), (20.2, .755), (21.0, .755), (21.5, .72), (21.92, .70), (22.1, .52), (22.3, .02), (22.6, -.92), (22.8, -1.60))
        return x
    HX = lambda r: Sp(r, (16.4, .45), (18.5, .45), (19.0, .40), (19.1, .42), (19.8, .42), (20.0, .36), (20.08, .30), (20.9, .29), (21.0, .33), (21.2, .43), (21.65, .43), (21.88, .32), (22.05, .47), (22.8, .47)); hipx = lambda r: X(r) + HX(r)
    def upd(t, a):
        rr = beat(t); r = HILL(rr); ag = lambda k: (rr - HILL.at(k)) * timing.BEAT; tick(a + 3); x = X(r); ph_ = (r * 2) % 1.; push = r < 18.52
        jl = sum(e_ * math.sin((rr - HILL.at(b_)) * 22) * math.exp(-(rr - HILL.at(b_)) * 7) for b_, e_ in ((19, 5.), (20, 6.), (22, 3.)) if r > b_); M = Mx((x, 0, .012 * abs(math.sin((r - 22) * 20)) * math.exp(-max(0, r - 22) * 4) if r > 22 else 0.), PI + .03 * math.sin(r * 3) + .05 * jl / 5, (-9. - Sp(r, (18.5, 0.), (19.05, 5.), (20., 6.), (21., 5.), (21.6, 0.)) + jl + .8 * math.sin(r * 2 * PI)) * D, Sp(r, (21.9, 0.), (22.05, -11.), (22.3, -4.), (22.6, 0.)) * D); put_m(sc_, M); GN, GF = M @ V((.452, .345, 1.005)), M @ V((.462, .150, 1.005))
        # hip, back, head. He pushes with his whole length: hands, back and the far leg are one line
        wv = math.sin(PI * ph_) if push else 0.; hz = (.690 - .030 * wv) if push else Sp(r, (18.52, .690), (18.66, .675), (18.80, .62), (18.92, .52), (19.0, .435), (19.08, .420), (19.2, .455), (19.5, .445), (19.85, .450), (20.02, .395), (20.2, .425), (20.6, .430), (20.93, .42), (21.0, .47), (21.14, .585), (21.4, .655), (21.65, .665), (21.88, .565), (22.05, .735), (22.3, .70), (22.8, .71))
        ln = (62 + 5 * wv) if push else Sp(r, (18.52, 62), (18.8, 61), (19.0, 60), (19.07, 72), (19.25, 63), (19.8, 62), (20.0, 74), (20.07, 84), (20.3, 78), (20.7, 74), (20.93, 76), (21.05, 66), (21.3, 58), (21.65, 61), (21.88, 74), (22.05, 60), (22.4, 61), (22.8, 62)); br = math.sin(t * 9.5)
        nk = (-36 + 16 * wv) if push else Sp(r, (18.52, -36), (18.8, -46), (19.0, -38), (19.07, 14), (19.2, -6), (19.4, -26), (19.85, -34), (20.0, -20), (20.07, 24), (20.30, 30), (20.46, 22), (20.66, -42), (20.93, -46), (21.05, -18), (21.3, -34), (21.88, -6), (22.06, -48), (22.8, -42)); ln += .9 * br; hip = V((hipx(r), BY, hz)) + V((math.sin(t * 77), 0, math.cos(t * 61))) * .004 * (r > 18.5)
        # feet: they land on the half beats and stay until the leg is long; on 18.5 the near one finds only water
        pl = lambda b, y: (hipx(b) - .10, y, 0.); YN, YF = BY - .075, BY + .075; kn = lambda r_, o_: hipx(r_) + o_
        LF = walk(r, pl(15.5, YN), (16.20, 16.5, pl(16.5, YN), .10), (17.20, 17.5, pl(17.5, YN), .10), (18.20, 18.5, pl(18.5, YN), .10)); RF = walk(r, pl(16., YF), (16.70, 17., pl(17., YF), .10), (17.70, 18., pl(18., YF), .10))
        S0, S1 = kn(20., .56), kn(21., -.24)   # where he rams the near foot behind him on 20, the far one in front on 21
        if r > 18.52:
            q0, q1 = V(pl(18.5, YN)), V(pl(18., YF))
            LF = V(Sp(r, (18.52, tuple(q0)), (18.66, (q0.x + .22, YN, .01)), (18.84, (q0.x + .50, YN, .06)), (19.0, (kn(19., .37), YN - .01, .035)))) if r < 19 else V((kn(r, .37), YN - .01, .035)) if r < 19.80 else V(Sp(r, (19.80, (kn(19.8, .37), YN - .01, .035)), (19.90, (kn(19.9, .46), YN - .02, .13)), (20.0, (S0, YN - .04, 0.)), (20.05, (S0 + .03, YN - .04, 0.)), (22.06, (S0 + .03, YN - .03, 0.)), (22.16, (kn(22.16, .30), YN, .20)), (22.26, (kn(22.26, -.22), YN, .17)), (22.36, (kn(22.36, -.34), YN, 0.)), (22.62, (kn(22.36, -.34), YN, 0.)), (22.76, (kn(22.76, .1), YN, .15))))
            RF = V(Sp(r, (18.52, tuple(q1)), (18.75, (q1.x + .06, YF, .05)), (19.0, (kn(19., .33), YF + .01, .035)))) if r < 19 else V((kn(r, .33), YF + .01, .035)) if r < 20.78 else V(Sp(r, (20.78, (kn(20.78, .33), YF + .01, .035)), (20.90, (kn(20.9, .08), YF + .02, .14)), (21.0, (S1, YF + .02, 0.)), (22.34, (S1, YF + .02, 0.)), (22.46, (kn(22.46, .34), YF, .20)), (22.56, (kn(22.56, -.20), YF, .17)), (22.66, (kn(22.66, -.34), YF, 0.)), (22.9, (kn(22.66, -.34), YF, 0.))))
        # 20: his bandaged hand slams on the road and holds him, 21: it closes on the bar again
        gd = V((kn(20., -.42), BY - .13, .035)); up2 = K(r, (20.86, 0.), (21.0, 1., 'i')); LH = GN if r < 19.84 or r >= 21 else GN.lerp(gd, K(r, (19.84, 0.), (20.0, 1., 'i'))) if r < 20 else gd.lerp(GN, up2) + V((0, -.06, .05)) * math.sin(PI * up2)
        J = body(h, tuple(hip), PI, ln, nk, LH=tuple(LH), RH=tuple(GF), LF=tuple(LF), RF=tuple(RF), breath=.2, flat=True if r < 18.9 or r >= 21.0 else 'L' if r >= 19.96 else False)
        w.put(4 if r >= 19 else 3, PI, 0, t, wind=(1.1 + .8 * math.exp(-max(0., r - 22) * 3) * (r > 22), 0, .1), wet=1., wrap=True, mud=.95 if r >= 19 else .60)
        hop = sum(e_ * math.sin(PI * min(1., (r - b_) / .15)) for b_, e_ in ((19., .085), (20., .06)) if 0 <= r - b_ < .15); sw = 2.2 * math.sin(r * 2 * PI + .8) if push else sum(e_ * math.sin((r - b_ - .15) * 15) * math.exp(-(r - b_ - .15) * 5) for b_, e_ in ((19, 7.), (20, -6.), (22, 5.)) if r > b_ + .15); pk.at0 = pk_at(V((hipx(20.), BY, .405)), 74.); mid = pk.put(hip, ln, hop, sw, ag(20) if r >= 20 else None)
        # the phone in its holder, turned to him and to us. Its light is on his face
        new_ = r >= 20.08; bz = .05 * math.sin((r - 20.08) * 60) * math.exp(-(r - 20.08) * 7) if new_ else 0.; PM = M @ Matrix.Translation((.470, .02, 1.205)) @ Euler((0, bz, -142 * D)).to_matrix().to_4x4() @ Euler((-14 * D, 0, 0)).to_matrix().to_4x4(); put_m(ph2 if new_ else ph, PM); put_m(ph if new_ else ph2, Matrix.Translation((0, 0, -9))); fc = PM.to_3x3() @ V((0, -1, 0)); gl.location = PM.to_translation() + fc * .03; gl.rotation_euler = (V(J['head']) - gl.location).to_track_quat('-Z', 'Y').to_euler(); gw = K(r, (20.08, 0.), (20.20, 1.), (21.0, 1.), (21.5, .3)); gl.data.color = (1, .70, .36) if new_ else (.66, .94, 1); gl.data.energy = 9 + 26 * gw
        on = (1. if math.sin(r * 61) > -.2 and r < 16.62 or 16.70 < r < 16.76 else 0.) if r < 18 else (1. if r >= 22 else 0.); fl = hitk(r, (22,), 4); p, d = aim(hd, M); sc_.lamp.default_value = 24 * on * (1 + fl); hd.data.energy = 1100 * on * (1 + fl)
        for L_, o in ((back, .9), (key, .5), (wm, -.7)): L_.location.x = x + o; L_.rotation_euler = (V((x + .15, BY * .6, .95)) - L_.location).to_track_quat('-Z', 'Y').to_euler()
        cm = (Sp(r, (16.4, (1.42, -2.25, 1.20)), (16.85, (.98, -2.45, 1.16)), (17.4, (.30, -4.95, .74)), (18.0, (-.06, -6.45, .66)), (18.5, (-.42, -6.3, .56)), (18.95, (-.58, -5.2, .50)), (19.1, (-.56, -4.65, .36)), (19.5, (-.36, -4.35, .36)), (20.0, (.10, -3.75, .42)), (20.14, (.06, -3.45, .50)), (20.44, (-.32, -1.78, .98)), (20.98, (-.37, -1.56, 1.01)), (21.07, (-.33, -1.72, .95)), (21.34, (.16, -3.85, .40)), (21.88, (.02, -4.45, .32)), (22.1, (-.52, -4.45, .34)), (22.35, (-1.50, -3.95, .42)), (22.7, (-3.05, -2.65, .56))),
              Sp(r, (16.4, (.66, -.30, 1.09)), (16.85, (.26, -.28, 1.07)), (17.4, (-.02, 0, .56)), (18.0, (-.38, 0, .62)), (18.5, (-.72, 0, .60)), (18.95, (-.74, 0, .74)), (19.1, (-.68, 0, .62)), (19.5, (-.50, 0, .62)), (20.0, (-.10, 0, .60)), (20.14, (-.20, -.10, .72)), (20.44, (-.50, -.34, .985)), (20.98, (-.51, -.34, .995)), (21.07, (-.46, -.25, .98)), (21.34, (-.16, 0, .93)), (21.88, (-.16, 0, .98)), (22.1, (-.44, 0, .96)), (22.35, (-.78, 0, .95)), (22.7, (-1.35, 0, .95))), Sp(r, (16.4, 38.), (17.45, 42.), (18.5, 42.), (20.0, 42.), (20.14, 41.), (20.44, 35.), (20.98, 34.), (21.34, 43.), (22.1, 43.), (22.7, 46.)) * punch(t, [AT(HILL.at(b)) for b in HIT], .05))
        slow = 1.; W3 = [(P1, (1, .72, .42), 2.6), (P2, (1, .72, .42), 1.6), (V((x + 1, 2, 2.4)), COOL, 1.6), (gl.location.copy(), (1, .72, .40) if new_ else (.7, .95, 1), .10 + .5 * gw)] + [(p + d * q, (1, .88, .66), 1.4 * on) for q in (.4, 1., 1.8)]; sm = Storm(W3, lambda x_, y: 0. if y < 1.35 else .13, n=2800, box=(x - 4.5, x + 4.5, -2.6, 4.5), top=6.5, slant=-.62)
        LA = [source(q, (1, .66, .36), .8, reach=5) for q in (P1, P2)] + [source((x + .9, 2.6, 3.0), COOL, .16, to=(x, 0, .9), ang=54, reach=8), source(gl.location, (1, .72, .40) if new_ else (.7, .95, 1), .10 + .35 * gw, to=tuple(J['head']), ang=100, reach=.9)] + ([source(p + d * .05, (1, .86, .60), 3.4, to=tuple(p + d * 3), ang=42, reach=6, core=.3, soft=.8)] if on else [])
        B = timing.BEAT; ps = []   # smoke from the dead engine, water under every step, two waves of water when he slides on his knees
        if r < 20.2: ps += [lambda q_: smoke(q_, sm.z, M @ V((-.86, .26, .44)), t, K(r, (16.4, 1.), (18.6, .9), (19.6, .2)), UP * 1.9, (.42, 0, 0), T=1.25, rate=13., R=(.10, .40))]
        for b_ in (16.5, 17., 17.5, 18., 18.5):
            q_ = pl(b_, YN if b_ % 1 else YF); g0 = ag(b_)
            if 0 <= g0 < .6: ps += [crown(q_, g0, .50, int(b_ * 10)), spray(q_, g0, .8, (.4, -.3, .8), int(b_ * 20))]
        if 18.52 < r < 19.2: ps += [lambda q_, b_=b_: drops(q_, (pl(18.5, YN)[0] + .3 * (b_ - 18.52) / .3, YN, .04), ag(b_), 1.6, (1, -.2, .6), (206, 226, 244), T=.36, seed=int(b_ * 100)) for b_ in (18.56, 18.64, 18.74) if r >= b_]
        K0 = V((hipx(19.) - .04, BY, 0))
        if r >= 19:
            g0 = ag(19); ps += [crown(K0 + V((0, -.09, 0)), g0, 1.35, 31), crown(K0 + V((.05, .10, 0)), g0, 1.15, 32), spray(K0 + V((-.05, -.1, 0)), g0, 1.6, (-.5, -.5, .8), 33), spray(K0 + V((.1, -.1, 0)), g0, 1.3, (.6, -.4, .8), 34)] if g0 < .62 else []
            if r < 20.8: ps += [wings(lambda q_: V((hipx(HILL(beat(q_))) + .05, BY - .1, .002)), t, AT(HILL.at(19.1)), .88 * B, (2.2, 1.0, 1.7), .72, 41, .40)]
        if r >= 20: g0 = ag(20); F0 = V((S0 + .02, YN - .04, 0)); ps += [crown(F0, g0, 1.2, 51), spray(F0, g0, 1.6, (.9, -.3, .8), 52), crown(gd, g0, 1.0, 53), spray(gd, g0, 1.4, (-.5, -.5, .8), 54)] if g0 < .62 else []
        if r >= 21: g0 = ag(21); ps += [crown((S1, YF, 0), g0, 1.0, 61), spray((S1, YN + .06, 0), g0, 1.3, (-.5, -.5, .8), 62)] if g0 < .62 else []
        if r >= 22: g0 = ag(22); ps += [spray((x + .60, -.05, .0), g0, 1.8, (1., -.3, .7), 71), wings(lambda q_: V((X(HILL(beat(q_))) + .55, 0, .002)), t, AT(HILL.at(22.02)), .34, (2.6, .9, 1.9), .9, 72, .5)] if g0 < .62 else []
        ps += [lambda q_, b_=b_: sweat(q_, J['head'], ag(b_), int(b_ * 10)) for b_ in (17., 17.5, 18., 19.04, 20.04, 21., 22.) if 0 <= ag(b_) < .5]
        # the four hits: black, white and orange for three pictures
        fi = [(b_, int(round((t - AT(HILL.at(b_))) * 30 + .49))) for b_ in HIT]; hit = [(b_, f_) for b_, f_ in fi if 0 <= f_ < 3 and not os.environ.get('NOMANGA')]; mg = []
        if hit: b_, f_ = hit[0]; q_ = {19: K0, 20: gd, 21: GN - V((0, 0, .06)), 22: p}[b_]; mg = [lambda q, q_=q_, b_=b_, f_=f_: manga2(q, proj(V(q_) + V((0, 0, .06))), (V(cm[0]) - V((x, 0, .8))).length + 1.05, mid=(240, 104, 16), seed=int(b_) * 7 + f_, flip=(f_ + int(b_)) % 2, rad=.09 + .12 * f_)]
        else: mg = [lambda q, b_=b_: burst_lines(q, proj(V((x, BY, .5))), .7 * math.exp(-(rr - HILL.at(b_)) * 7), int(b_), (255, 240, 214), 70, .36) for b_ in HIT if .15 < rr - HILL.at(b_) < .7]
        return dict(cam=cm, roll=level(cm) + sum(e_ * math.sin((rr - HILL.at(b_)) * 13) * math.exp(-(rr - HILL.at(b_)) * 6) for b_, e_ in ((19, 4.), (20, -4.), (21, 2.), (22, -3.)) if r > b_), shake=bump(t, (18,), .090, 16, 7) + bump(t, (19,), .075, 16, 7) + bump(t, (21,), .035) + bump(t, (22,), .050) + bump(t, (15, 16, 17, 17.5), .014), caps=night(18, t, 14.95, 17.75) + soon(t), air=dict(focus=(V(cm[0]) - PM.to_translation()).length if 20.25 < r < 21.1 else max(1.6, (V(cm[0]) - V((x, BY, 1.0))).length), blur=1.2, top=.85, sat=1.12, gain=1.50, halos=[(q, .30, (1, .74, .44), .35) for q in (P1, P2)] + ([(p, .15 + .08 * fl, (1, .90, .70), .9), (p, .55, (1, .74, .42), .30 * fl)] if on else [])), pre=[sm.depth, MI.grab] + ([keepz] if hit else []), post=[lambda q: MI.paint(q, t, LA, capsules(J)), lambda q: rills(q, sm, t, cm[0], x)] + ps + [lambda q: sm.paint(q, a + 3, cm[0], [(J['head'], .16), (J['ns'], .08), (tuple(mid), .30)])] + mg + ([lambda q: flood(q, proj(p), K(r, (22.26, 0.), (22.54, 1., 'i')))] if r > 22.26 else []), figs=dict(hero=h))
    return upd
def flood(path, c, k, col=(255, 226, 168)):
    """a light grows until it is the whole picture (k 0 to 1), so one lamp can turn into the next one"""
    import numpy as np
    from PIL import Image
    if k <= .01: return
    im = np.asarray(Image.open(path).convert('RGB'), np.float32); H, W = im.shape[:2]; yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32); d = np.hypot(xx / W - c[0], (yy / W - c[1] * H / W)); m = np.clip(k * 1.05 * np.exp(-(d / (.10 + 1.5 * k ** 1.5)) ** 2) + max(0., k - .62) * 2.4, 0, 1); m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255
    Image.fromarray(np.clip(im + (np.array(col, np.float32) - im) * m, 0, 255).astype(np.uint8)).save(path)
class Shards:
    """a plate that breaks: flat pieces that fly, turn, fall and slide"""
    def __init__(s, c, n=13, seed=6, R=.15):
        rn = random.Random(seed); m = gloss('shard', (.86, .87, .84), .12, .02); s.o = []; an = sorted(rn.uniform(0, TAU) for _ in range(n)); s.d = []
        for j in range(n):
            a0, a1 = an[j], an[(j + 1) % n] + (TAU if j == n - 1 else 0); a1 = min(a1, a0 + 1.3); q = [V((R * f_ * math.cos(a_), R * f_ * math.sin(a_), 0)) for f_, a_ in ((rn.uniform(.05, .45), a0), (1., a0 + .03), (1., (a0 + a1) / 2), (1., a1 - .03), (rn.uniform(.15, .5), a1))]; ce = sum(q, V((0, 0, 0))) / 5; k = len(q); me = mesh_([(p - ce)[:2] + (z,) for z in (-.008, .008) for p in q], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)])
            s.o.append(new(me, m, c, nid())); s.d.append((ce, V((ce.x * rn.uniform(9, 17) + rn.uniform(-.4, .4), ce.y * rn.uniform(6, 13) - rn.uniform(.2, 1.1), rn.uniform(.5, 1.7))), V([rn.uniform(-1, 1) for _ in range(3)]).normalized(), rn.uniform(9, 22)))
    def put(s, p0, age, floor):
        for o, (ce, v, ax, w) in zip(s.o, s.d):
            o.hide_render = age < 0
            if age < 0: continue
            q = V(p0) + ce + v * age - V((0, 0, 4.9 * age * age)); T = age; lo = floor(q)
            if q.z < lo:   # where it met the ground it slides on a little
                T = (v.z + math.sqrt(max(0, v.z ** 2 + 19.6 * (V(p0).z - lo)))) / 9.8; g = V(p0) + ce + v * T; q = V((g.x, g.y, lo)) + V((v.x, v.y, 0)) * .05 * (1 - math.exp(-(age - T) * 9)); o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(w * T * .3, 4, 'Z'); continue
            o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(w * age, 4, ax)
def mesh_(vs, fs): me = bpy.data.meshes.new('shard'); me.from_pydata(vs, [], fs); return me
# ---------- 20-26 his own table: empty plate, books, asleep, crying, MOM ----------
def pic_page(seed=1):
    from PIL import Image, ImageDraw
    rn = random.Random(seed); W, H = 360, 460; im = Image.new('RGB', (W, H), (232, 226, 206)); d = ImageDraw.Draw(im); y = 40; d.rectangle((40, y, 40 + rn.randint(120, 220), y + 14), fill=(60, 50, 60)); y += 40
    while y < H - 50:
        if rn.random() < .12 and y < H - 170: d.rectangle((60, y, W - 60, y + 100), outline=(90, 90, 110), width=4); d.line((80, y + 80, 150, y + 40, 210, y + 60, W - 80, y + 18), fill=(180, 50, 40), width=6); y += 122; continue
        d.rectangle((40, y, W - 40 - rn.choice((0, 0, 20, 90)), y + 7), fill=(112, 106, 110)); y += 21
    return picture('page%d' % seed, im, .8, .02)
def pic_alarm(txt='05:00'):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (360, 720), (12, 22, 46)); d = ImageDraw.Draw(im); [d.line((0, y, 360, y), fill=(12 + y // 26, 22 + y // 16, 46 + y // 9)) for y in range(720)]; f = ImageFont.truetype(FONT, 118); d.text((180, 250), txt, font=f, fill=(255, 255, 255), anchor='mm'); d.ellipse((120, 420, 240, 540), fill=(255, 150, 50)); d.pieslice((152, 444, 208, 506), 180, 360, fill=(255, 255, 255)); d.rectangle((152, 474, 208, 500), fill=(255, 255, 255)); d.ellipse((172, 496, 188, 514), fill=(255, 255, 255)); return picture('alarm', im, .3, 2.2, .4)
def pic_cig():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (280, 400), (238, 234, 226)); d = ImageDraw.Draw(im); d.polygon([(0, 0), (280, 0), (280, 150), (140, 232), (0, 150)], fill=(190, 24, 22)); f = ImageFont.truetype(FONT, 46); d.text((140, 290), 'SMOKES', font=f, fill=(40, 30, 34), anchor='mm'); d.rectangle((40, 326, 240, 334), fill=(190, 24, 22)); return picture('cigp', im, .5, .03, .3)
def s_gdesk(c, cam):
    """22.6-25.75: he studies, on 23 his head falls on the book, on 24 the alarm, he cries, and on 25.5 the money goes into the envelope MOM. The keys below are on an older clock, DK turns the new beats into it"""
    DK = lambda q: K(q, (22.4, 21.08, 'l'), (23., 22., 'l'), (24., 23., 'l'), (24.62, 24.05, 'l'), (24.84, 24.72, 'l'), (25.10, 25., 'l'), (25.5, 25.5, 'l'), (26., 26., 'l'))
    world((.07, .09, .17), .26); Y1 = 1.55; b = Batch(c, 1); wl = paint('dwall', (.13, .17, .21), (.28, .27, .25), age=1.); XW = .74; [b.box(q, w, wl, r=.002) for q, w in (((XW - 2.0, Y1 + .1, 1.8), (3.0, .2, 3.8)), ((XW + 1.62, Y1 + .1, 1.8), (2.24, .2, 3.8)), ((XW, Y1 + .1, .60), (1.0, .2, 1.4)), ((XW, Y1 + .1, 3.10), (1.0, .2, 1.2)))]; b.done(); rbox((0, -1.5, -.05), (8, 7, .1), wood('dfloor', (.11, .075, .055), 1, True, .4, .9, .3, 0), c, idx=3, r=0)
    tr = wood('trim', (.42, .33, .25), 0, rough=.5, worn=.8); b = Batch(c); [b.box((XW + s_ * .52, Y1 - .03, 1.90), (.075, .09, 1.26), tr) for s_ in (-1, 1)]; b.box((XW, Y1 - .03, 2.50), (1.14, .1, .09), tr); b.box((XW, Y1 - .06, 1.29), (1.18, .18, .05), tr); b.box((XW, Y1 + .02, 1.90), (.035, .04, 1.2), tr); b.box((XW, Y1 + .02, 2.04), (1.0, .04, .035), tr); b.done(); card(c, (XW + .02, Y1 + .32, 1.86), 1.30, 1.50, pic_night(), idx=2).visible_shadow = False; MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .85
    b = Batch(c, 999); dw = glass('dew', (.8, .9, 1), .02, .12, .6); rn = random.Random(8)
    for _ in range(110): x, z = XW + rn.uniform(-.48, .48), rn.uniform(1.34, 2.46); q = rn.uniform(.003, .0075); b.blob((x, Y1 + .05, z), (q, .003, q * 1.4), dw, 8); rn.random() < .25 and b.tube((x, Y1 + .05, z), (x + rn.uniform(-.006, .006), Y1 + .05, z + rn.uniform(.05, .2)), .0022, dw, 5)
    b.done(); card(c, (-.62, Y1 - .012, 2.0), .46, .55, pic_calendar(27, 'calg', 'MARCH'), idx=4, curl=.04); shelf(c, -.60, 1.36, .80, y=Y1, items='books', seed=5)
    TZ = .76; table2(c, 0, 0, 1.62, .66, TZ, (.27, .14, .075)); chairf(c, 0, .60); BZ = TZ + .034
    # open book: two bent stacks of pages on a dark cover
    def book_():
        b = Batch(c); b.box((0, 0, .006), (.50, .34, .012), gloss('bkcov', (.10, .16, .34), .5), r=.004); pg = gloss('pages', (.85, .8, .68), .9); [b.box((s_ * .118, 0, .022), (.226, .315, .022), pg, rot=(0, s_ * -.06, 0), r=.004) for s_ in (-1, 1)]; b.done(); [card(c, (s_ * .118, 0, .0345), .216, .30, pic_page(2 + s_), rot=(-PI / 2, s_ * -.06, 0), idx=999) for s_ in (-1, 1)]
    bk = grp(c, book_); books(c, -.64, .14, TZ, 7, 3); books(c, -.40, .24, TZ, 4, 8); books(c, .74, .22, TZ, 5, 11); plate = grp(c, lambda: plate2(c, (0, 0, 0), .34)); P2 = V((.0, -.16, TZ))
    pen = grp(c, lambda: (lambda b: (b.tube((0, 0, 0), (0, 0, .15), .0065, gloss('pcl', (.75, .42, .05), .35), 8), b.tube((0, 0, 0), (0, 0, -.022), .0063, gloss('pclw', (.80, .62, .42), .6), 8, .001), b.done()))(Batch(c)))
    LX = V((.50, .20, TZ)); mt = metal('dlamp', (.16, .30, .26), .3, .25); b = Batch(c); b.turn(tuple(LX), [(0, .075), (.018, .07), (.022, .012)], mt, 24); b.path([LX + V((0, 0, .02)), LX + V((.03, .0, .22)), LX + V((-.02, -.02, .44))], .0085, mt); b.turn(tuple(LX + V((-.10, -.05, .37))), [(.0, .092), (.055, .072), (.105, .030), (.115, .001)], mt, 24); b.done(); b = Batch(c, 999); BU = gloss('dbulb', (1, .80, .50), .3, 9.); LP = LX + V((-.10, -.05, .385)); b.blob(tuple(LP), .035, BU, 14); b.done()
    env = envelope(c, 'MOM', (170, 22, 26), 2, .30, 5); nt = grp(c, lambda: [card(c, (.010 * k, .005 * k, .008 * k), .2, .1, pic_note(), rot=(0, .07 * k - .05, 0), curl=.05) for k in range(2)]); EV = V((.33, -.20, TZ))
    def cigs(): b = Batch(c); b.box((0, 0, 0), (.075, .034, .112), paint('cgb', (.80, .78, .74), age=.1, world=False), r=.004); [b.tube((-.024 + .012 * i, .004, .05), (-.024 + .012 * i, .004, .072 + .012 * (i % 2)), .0052, gloss('cgf', (.80, .46, .16), .6) if i % 2 else gloss('cgw', (.92, .90, .86), .7), 8) for i in range(5)]; b.done(); card(c, (0, -.0178, 0), .074, .110, pic_cig(), idx=999)
    cg = grp(c, cigs); cov = grp(c, lambda: card(c, (0, -.0122, 0), .115 * .92, .115 * 1.84, gloss('phoff', (.012, .014, .020), .08), idx=999)); ph = bigphone(c, pic_alarm(), .115); am = MATS['alarm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    key = light('SPOT', tuple(LP - V((0, 0, .01))), (.0, -.06, TZ), 34, (1, .74, .42), .03, c, 118, .6); up = light('POINT', tuple(LP + V((-.02, -.03, -.03))), None, 5, (1, .72, .42), .05, c); rm = light('SPOT', (XW + .1, 1.75, 2.2), (.0, .3, 1.1), 330, COOL, .15, c, 52, .6); fl = light('AREA', (-1.5, -2.6, 2.0), (0, .1, 1.0), 26, (.52, .66, 1), 1.2, c); al = light('POINT', (-.42, -.06, .98), None, 0, (.50, .68, 1), .06, c); [setattr(q, 'visible_glossy', False) for q in (rm, up)]
    h = hero(c); wr = Wear(h, c); TR = Trails(c); MI = Mist(.05, far=7.)
    NB = [((.070, -.140), .030, 21.5), ((.125, -.185), .021, 21.76), ((.038, -.190), .014, 21.76)]; bm_ = stain('wblood', (.44, .008, .010), .98, .30, 3.4); bs_ = [new(disc(lambda x, y: (x, y, 0), 41 + n, .24), bm_, c, 999) for n in range(3)]; bd_ = new(ball(), gloss('blood', (.42, .008, .012), .16), c, 999)   # he bleeds on the page
    def upd(t, a):
        rn_ = beat(t); r = DK(rn_); br = math.sin(t * 2.8); yaw = -PI / 2 + .10; dn = Sp(r, (20, 0.), (21.25, .0), (21.5, .30), (21.62, .06), (21.86, .16), (22.0, 1.), (22.8, 1.), (22.96, 1.), (23.12, -.10), (23.4, .06), (26, .06)); bo = .035 * abs(math.sin((r - 22) * 9)) * math.exp(-max(0, r - 22) * 6) * (22 < r < 23); cry = K(rn_, (24.15, 0.), (24.45, 1.), (24.9, 1.), (25.2, .5), (26, .3)); so = (math.sin(t * 15) * .6 + math.sin(t * 9.3)) * cry
        ln = Sp(r, (20, 17), (20.7, 24), (21.0, 26), (21.25, 21), (21.5, 25), (21.6, 17), (21.74, 19), (21.95, 26), (23.12, 24), (23.3, 1), (23.7, 13), (24.3, 17), (24.6, 11), (25.0, 23), (25.4, 17), (25.8, 21)); nk = Sp(r, (20, 30), (20.7, 22), (21.25, 24), (21.5, 25), (21.6, 34), (21.95, 24), (23.1, 22), (23.3, -14), (23.7, 14), (24.3, 20), (24.62, -6), (25., 14), (25.8, 16)); ln = mix(ln, 58., max(0, dn)) - 60 * bo + .7 * br + 1.0 * so; nk = mix(nk, 12., max(0, dn)) - 20 * bo + 2.2 * so; q0 = add(SITF, lean=ln, nk=nk)
        # plate out, book in: his left forearm sweeps the plate away, the book lands on 21
        pl = V(Sp(r, (20, tuple(P2)), (20.42, tuple(P2)), (20.86, (.60, -.13, TZ)), (26, (.60, -.13, TZ)))); plate((0, 0, -9), (0, 0, 0)); bp = V(Sp(r, (20.35, (-.80, .06, TZ + .20)), (20.62, (-.52, -.04, TZ + .34)), (20.84, (-.18, -.08, TZ + .28)), (21.0, (-.02, -.10, TZ)), (21.1, (-.02, -.10, TZ + .012)), (21.2, (-.02, -.10, TZ)), (26, (-.02, -.10, TZ)))) + V((0, 0, .004 * hitk(r, (22,), 8))); up_ = min(1, max(0, bp.z - TZ) / .3); bk(tuple(bp), (.45 * up_, -.25 * up_, .06 + .35 * up_))
        rw = K(r, (20, 20., 'l'), (21.5, 21.5, 'l'), (21.72, 21.5, 'l'), (22, 21.78, 'l'), (27, 26.78, 'l')); PW = V((-.13 + .035 * math.sin(rw * 9.) + .05 * ((rw * 1.3) % 1) + .0035 * math.sin(t * 88), -.13, BZ + .035 + .003 * math.sin(t * 71))); REST = V((-.20, -.13, BZ + .055)); f1 = K(r, (21.9, 0.), (22.0, 1.)); wp = 0.
        RH = V(Sp(r, (20, (-.24, -.10, TZ + .05)), (20.35, (-.34, -.02, TZ + .20)), (20.62, (-.36, -.10, TZ + .36)), (20.84, (-.26, -.13, TZ + .30)), (21.0, (-.24, -.12, TZ + .06)), (21.2, tuple(PW)), (26, tuple(PW)))) if r < 21.2 else PW.lerp(REST, f1); LH = V(Sp(r, (20, (.24, -.12, TZ + .05)), (20.42, (.20, -.14, TZ + .06)), (20.86, (.42, -.06, TZ + .06)), (21.05, (.20, -.10, TZ + .06)), (22, (.20, -.13, TZ + .06)), (23.05, (.20, -.13, TZ + .06)), (23.3, (.22, -.02, TZ + .12)), (23.7, (.17, -.12, TZ + .06)), (24.6, (.17, -.12, TZ + .06)), (24.86, (.13, -.24, TZ + .06)), (25.0, (.12, -.24, TZ + .07)), (25.28, (.20, -.18, TZ + .36)), (25.42, tuple(EV + V((.0, .0, .33)))), (25.5, tuple(EV + V((.0, .0, .245)))), (25.6, tuple(EV + V((.0, .0, .262)))), (25.8, tuple(EV + V((.0, .0, .255))))))
        CG = V((-.30, -.235, TZ + .058))
        if r > 23.05: RH = V(Sp(r, (23.05, tuple(REST)), (23.3, (-.24, -.02, TZ + .16)), (23.7, (-.17, -.12, TZ + .06)), (24.3, (-.17, -.12, TZ + .06)), (24.80, (-.17, -.12, TZ + .06)), (25.8, (-.17, -.13, TZ + .06))))
        # the note sits in his right hand from 24.92, the pack under his left fist
        J = h.pose(q0, (0, .44), yaw, rz=.60 - .01 * bo, nh=tuple(RH), fh=tuple(LH)); hd = V(J['head']); F_ = V((math.cos(yaw), math.sin(yaw), 0))
        if wp > .01: x = K(r, (24.36, 0.), (24.74, 1.)); fc = hd + F_ * (.165 + .02) + V((mix(.10, -.17, x), 0, -.045 - .03 * x)); RH = RH.lerp(fc, wp); J = h.pose(q0, (0, .44), yaw, rz=.60, nh=tuple(RH), fh=tuple(LH)); hd = V(J['head'])
        wr.put(4, yaw, 0, t); TR.put(hd, yaw, (ln + nk) * D * .40, max(.0, K(r, (23.18, 0.), (23.95, 1.), (24.45, 1.05), (24.7, .10), (25.2, .30), (26, .5)))); [setattr(o_, 'hide_render', r < 23.2) for o_ in TR.d + [l_.o for l_ in TR.l if hasattr(l_, 'o')]]
        ch_ = hd + F_ * .150 + V((0, 0, -.075)); on_ = 0
        for (x_, y_), R_, b_ in NB[:2]:   # a drop leaves his face, falls, and is a red spot on the beat between
            q0_ = V((x_ - .01, y_ + .02, ch_.z)); T_ = math.sqrt(max(.01, (q0_.z - BZ) / 4.9)); d_ = (r - b_) * timing.BEAT + T_
            if 0 <= d_ < T_: bd_.matrix_world = Matrix.Translation(V((mix(ch_.x, x_, min(1, d_ / T_ * 1.6)), mix(ch_.y, y_, min(1, d_ / T_ * 1.6)), q0_.z - 4.9 * d_ * d_))) @ Matrix.Diagonal((.0085, .0085, .0105 + .035 * d_, 1)); on_ = 1
        bd_.hide_render = not on_
        for o_, ((x_, y_), R_, b_) in zip(bs_, NB): e_ = R_ * K(r, (b_, .45), (b_ + .10, .92, 'o'), (b_ + 1., 1.12)); o_.hide_render = r < b_; o_.matrix_world = Matrix.Translation((x_, y_, BZ + .0045 - .06 * abs(x_ - .1))) @ Matrix.Diagonal((max(.001, e_), max(.001, e_), 1, 1))
        roll_ = K(r, (22.0, 0.), (22.7, 1.)); pen(*(((RH.x + .02, RH.y - .03, RH.z - .035), (.5, .45, 0)) if 21.05 < r < 21.95 else ((.13 + .20 * roll_, -.27, TZ + .009), (0, PI / 2, .5 + 6 * roll_)) if r >= 21.95 else ((.24, -.27, TZ + .009), (0, PI / 2, .4))))
        N0 = V((.12, -.285, TZ + .008)); NT = N0 if r < 24.92 else V(LH) + V((-.005, -.035, -.075)); nin = EV + V((.0, .010, .165)); nd = r >= 25.5; NT = nin if nd else NT; lift_ = K(r, (24.88, 0.), (25.05, 1.)); nt(tuple(NT if lift_ >= 1 or r < 24.92 else N0.lerp(NT, lift_)), (-PI / 2 * (1 - lift_), 0, .10 * (1 - K(r, (25.2, 0.), (25.5, 1.)))))
        cr = K(r, (24.93, 0.), (25.0, 1., 'i')); cg((0, 0, -9)); env(tuple(EV), (-.10 - .10 * hitk(r, (25.5,), 7), 0, -.10))
        on = 1. if 23 <= r < 23.42 else 0.; vb = .004 * math.sin(t * 190) * on; am.default_value = 2.6 * on * (.7 + .3 * math.sin(t * 40)); al.data.energy = 5.5 * on; ph((-.36 + vb, .10, TZ + .125), (-.14, 0, .34 + vb * 4)); cov((-.36, .10, TZ + .125 - 9 * on), (-.14, 0, .34)); fk = 1 - .6 * hitk(r, (22,), 9) * (.5 + .5 * math.sin(t * 90)); key.data.energy = 34 * fk; up.data.energy = 5 * fk; BU.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9 * fk
        cm = (Sp(rn_, (22.5, (.20, -2.18, 1.47)), (23.0, (.13, -2.0, 1.40)), (23.9, (.08, -1.88, 1.30)), (24.22, (.06, -2.0, 1.34)), (24.75, (.02, -1.80, 1.34)), (25.12, (.10, -1.88, 1.30)), (25.5, (.25, -1.64, 1.17)), (25.85, (.31, -1.36, 1.08))), Sp(rn_, (22.5, (.02, .06, 1.02)), (23.0, (.02, .02, .97)), (23.9, (-.03, .02, .95)), (24.22, (-.02, .14, 1.12)), (24.75, (.0, .26, 1.22)), (25.12, (.10, .05, 1.06)), (25.5, (.21, -.10, .95)), (25.85, (.315, -.17, .90))), Sp(rn_, (22.5, 41.), (23.0, 40.), (23.9, 38.), (24.22, 37.), (24.75, 32.), (25.12, 36.), (25.5, 34.), (25.85, 29.)))
        LA = [source(LP, (1, .72, .40), .20 * fk, to=(0, -.05, TZ), ang=112, reach=1.6, core=.05), source((XW, 1.6, 1.95), COOL, .24, to=(-.1, -.6, .9), ang=70, reach=4)] + ([source((-.36, .06, .92), (.5, .68, 1), .22, reach=1.3, core=.06)] if on else [])
        du = [lambda p, q_=q_, b_=b_: dust(p, q_, (r - b_) * timing.BEAT, .38, (0, -.8, .5), (.72, .66, .56), T=.8, spread=.7, seed=b_, grains=1.2) for q_, b_ in ((V((0, -.26, TZ + .02)), 21), (V((0, -.22, BZ + .03)), 22)) if 0 <= (r - b_) * timing.BEAT < .8]
        return dict(cam=cm, travel=1 if r < 21.2 else 0, shake=bump(t, (23,), .024) + bump(t, (24,), .010) + bump(t, (25.5,), .012) + .0014 * so, caps=soon(t) + night(24, t, 22.80, 25.20), air=dict(focus=max(.9, (V(cm[0]) - hd).length if r > 21 else (V(cm[0]) - pl).length), blur=1.3, top=.85, sat=1.05, gain=1.30, halos=[(LP, .13, (1, .80, .50), .5 * fk)]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J))] + du + ([lambda p: flood(p, proj(LP), 1 - K(rn_, (22.5, 0.), (22.95, 1., 'o')))] if rn_ < 22.95 else []), figs=dict(hero=h))
    return upd
# ---------- 29-31 the hush: the wheel goes again, and he holds it ----------
END_CAM = ((.10, -4.6, 1.25), (.12, 0, .97), 40.); END_BIKE = ((.30, 0, 0), PI + .44)
def sparks(path, where, aa, r, r0, r1, n=190, seed=6):
    """the edge of the footboard scrapes over the road: sparks fly off backwards, each one a short bright line along its own way. where(r) = the scraping point"""
    from PIL import Image, ImageDraw, ImageFilter
    if not r0 < r < r1 + 1.2: return
    im = Image.open(path).convert('RGB'); W, H = im.size; o = Image.new('RGB', (W, H)); d = ImageDraw.Draw(o); M = S.camera.matrix_world.normalized().inverted(); foc = .5 / math.tan(S.camera.data.angle_y / 2) * H; G_ = V((0, 0, -4.9))
    for i in range(n):
        rn = random.Random(seed * 401 + i); rb = r0 + (r1 - r0) * i / n; ag = aa(r) - aa(rb); T = rn.uniform(.10, .30)
        if not 0 <= ag < T: continue
        p0 = V(where(rb)); p0.z = .015; v = V((rn.uniform(1.4, 5.2), rn.uniform(-2.2, .6), rn.uniform(.5, 3.2))); at_ = lambda q: p0 + v * q + G_ * q * q; Q = [M @ at_(max(0., ag - q)) for q in (0, .010, .022)]
        if any(q.z > -.3 for q in Q) or at_(ag).z < 0: continue
        P_ = [(W / 2 + q.x / -q.z * foc, H / 2 - q.y / -q.z * foc) for q in Q]; f = (1 - ag / T) ** .7; w = max(1, int(.0085 * foc / -Q[0].z)); d.line(P_[1:], fill=(int(255 * f), int(110 * f), int(20 * f)), width=w); d.line(P_[:2], fill=(255, int(226 * f + 20), int(150 * f)), width=w)
    from PIL import ImageChops
    gl_ = o.filter(ImageFilter.GaussianBlur(W * .010)); ImageChops.add(ImageChops.add(im, o), gl_).save(path)
def s_gslide(c, cam):
    P1, P2 = street(c, -5.4, 8.5, dull=True); h = hero(c); wr = Wear(h, c); sc_ = ride(c)
    hd = headlight(c, 700); sc_.lamp.default_value = 24; MI = Mist(.075, low=(.5, .30), far=16.); back = light('SPOT', (1.9, 2.6, 3.0), (.3, .2, .9), 1250, COOL, .25, c, 50, .5); key = light('SPOT', (-1.6, -2.8, 3.2), (.3, 0, .9), 560, (.66, .78, 1), .3, c, 46, .6); [setattr(L_, 'visible_glossy', False) for L_ in (back, key)]
    SL = .34; aa = lambda r_: AT(r_) if r_ < 28 else AT(28) + (AT(r_) - AT(28)) * SL   # 28: the wheel breaks out and time slows down, rain and water run at a third of their speed
    X = lambda r: Sp(r, (27.3, 5.05), (28.0, 2.74), (28.35, 2.05), (28.8, 1.50), (29.4, 1.04), (30.0, .74), (30.4, .50), (30.8, .33), (31.0, .30), (31.4, .30))
    Yw = lambda r: PI + Sp(r, (27.3, .02), (28.0, .07), (28.35, .26), (28.8, .56), (29.3, .72), (30.0, .72), (30.35, .54), (30.7, .42), (31.0, .44), (31.4, .44)); Th = lambda r: Sp(r, (27.3, 2), (27.7, -2), (28.0, -4), (28.35, -20), (28.8, -36), (29.2, -44), (29.6, -46), (30.0, -44), (30.25, -33), (30.5, -27), (30.75, -22.5), (31.0, -24), (31.4, -24))
    def upd(t, a):
        r = beat(t); ac = aa(r); tick(ac + 3); x, yw, th = X(r), Yw(r), Th(r); hp = .018 * math.sin(max(0, r - 30) * 13) * math.exp(-max(0, r - 30) * 4) * (r > 30); M = Mx((x, 0, .0 + .05 * math.sin(-th * D) + hp), yw, th * D, 1.5 * D * math.sin(max(0, r - 30) * 12) * math.exp(-max(0, r - 30) * 4)); put_m(sc_, M); loose(h); back.location.x, key.location.x = x + 1.6, x - 1.9   # the two lamps travel with him, else he starts in the dark
        ct = Sp(r, (27.9, 0.), (28.3, .10), (28.9, .42), (29.5, .50), (30.0, .46), (30.4, .62), (31.0, .80)); hw = M @ BIKE_HIP; R_ = Mx((0, 0, 0), yw, th * (1 - ct) * D).to_3x3(); M2 = Matrix.Translation(hw - R_ @ BIKE_HIP) @ R_.to_4x4()   # his trunk stays more upright than the bike
        ft = K(r, (28.75, 0.), (30.0, 1., 'i')); G1 = V((.52 + .42 * (X(max(r, 30.)) - .30), -.42, 0)); F0 = M @ V((FLOORB.x, FLOORB.y, FLOORB.z)); mid = V((x + .12, -.70, .30)); LFw = F0.lerp(mid, ft * 2) if ft < .5 else mid.lerp(G1, ft * 2 - 1)
        gl_, gr_ = M @ V((BARS.x, BARS.y, BARS.z + .03)), M @ V((BARS.x, -BARS.y, BARS.z + .03)); pose_ = lambda lh: rider(h, M2, Sp(r, (27.3, 40), (27.9, 38), (28.3, 34), (28.8, 22), (29.4, 18), (30.0, 26), (30.12, 40), (30.4, 24), (31.0, 14)), Sp(r, (27.3, -24), (28.0, -24), (28.4, -8), (29.0, -12), (29.8, -14), (30.0, -4), (30.14, 20), (30.45, -8), (31.0, -4)), LF=tuple(LFw), RF=tuple(M @ V((FLOORB.x, -FLOORB.y, FLOORB.z))), LH=tuple(lh), RH=tuple(gr_), breath=.6)
        J = pose_(gl_); lt = K(r, (30.42, 0.), (30.94, 1.))   # it is over: the bandaged hand lets go and drops on his knee, just as the payday shot begins
        if lt > 0: kp = V(J['fk']) + V((0, -.02, .10)); J = pose_(gl_.lerp(kp, lt) + V((.03, -.10, .02)) * math.sin(PI * lt))
        wr.put(4, yw, 0, ac, wind=tuple(V((1.7, .2, .1)) * K(r, (28.0, 1.), (29.6, .1))), wet=1., left='f'); p, d = aim(hd, M)
        g = K(r, (29.5, 0.), (30.95, 1.)); g0 = K(r, (27.5, 0.), (29.6, 1.)); az = Sp(r, (27.3, 13.), (28.0, 15.), (28.65, 40.), (29.4, 46.), (30.0, 40.)) * D; dd = Sp(r, (27.3, 4.6), (28.0, 4.5), (28.8, 3.85), (29.6, 3.70)); tz = V((x + .05 + .05 * g0, 0, .82 - .06 * g0)).lerp(Mx((x, 0, .05), yw, th * D) @ V((-.02, 0, .86)) + V((0, 0, .06)), K(r, (27.95, 0.), (28.6, 1.))); cm = (mix(tuple(tz + V((-math.sin(az) * dd, -math.cos(az) * dd, Sp(r, (27.3, -.32), (28.0, -.34), (28.7, -.28), (29.6, -.22))))), END_CAM[0], g), mix(tuple(tz), END_CAM[1], g), mix(43., 40., g)); W3 = [(q, (1, .72, .42), 2.4) for q in (P1, P2)] + [(p + d * q, (1, .88, .66), 1.1) for q in (.4, 1., 1.8)] + [(V((1.5, 2, 2.4)), COOL, 1.5)]; slow = 1. if r < 28 else SL; sm = Storm(W3, lambda x_, y: 0. if y < 1.35 else .13, n=2600, box=(min(-4., x - 5), max(5., x + 4), -2.8, 5), top=6., slant=mix(-.55, .16, K(r, (27.9, 0.), (28.6, 1.))))
        LA = [source(q, (1, .66, .36), .7, reach=5) for q in (P1, P2)] + [source(p + d * .05, (1, .86, .60), 3.2, to=tuple(p + d * 3), ang=42, reach=6, core=.3, soft=.8), source((x + 1.6, 2.6, 3.0), COOL, .15, to=(x, .2, .9), ang=50, reach=8)]
        wh = lambda r_: Mx((X(r_), 0, 0), Yw(r_)) @ V((-.55, 0, 0)); wf = lambda r_: Mx((X(r_), 0, 0), Yw(r_)) @ V((.60, 0, 0)); ws = []
        for wheel, r0, r1, kk, sd in ((wh, 28.0, 30.4, 1.0, 3), (wf, 28.25, 30.2, .55, 8)):
            rr = [r0 + (r1 - r0) * i / 44 for i in range(45) if r0 + (r1 - r0) * i / 44 <= r]
            if len(rr) > 3: sp = lambda r_: abs(X(r_ + .02) - X(r_ - .02)) / .04; ws += [lambda q, E=[(wheel(r_), V((-.5, s_ * 1.7, 2.6)) * kk * min(1.15, .35 + .62 * sp(r_)), aa(r) - aa(r_)) for r_ in rr], s_=s_, sd=sd: water(q, E, max(0., 1 - max(0., aa(r) - aa(r1 - .5)) / .34), sd + s_, taper=14) for s_ in (1, -1)]
        ws += [crown(G1 + V((0, -.02, 0)), aa(r) - aa(30.), .95, 12)] if r >= 30 else []
        sk = [lambda q: sparks(q, lambda r_: Mx((X(r_), 0, .05 * math.sin(-Th(r_) * D)), Yw(r_), Th(r_) * D) @ V((.02, .20, .20)), aa, r, 28.62, 30.0)]
        return dict(cam=cm, roll=Sp(r, (27.5, -2.), (28.0, -1.), (29.2, 3.6), (30.1, 2.4), (30.8, 0.), (31, 0.)), shake=bump(t, (28,), .050, 16, 7) + bump(t, (30,), .024), caps=night(30, t, 27.62, 30.80), air=dict(focus=4.8, blur=1.2, top=.85, sat=1.02, gain=1.34, halos=[(p, .15, (1, .88, .66), .6)] + [(q, .30, (1, .74, .44), .3) for q in (P1, P2)]), pre=[sm.depth, MI.grab], post=[lambda q: MI.paint(q, t, LA, capsules(J))] + ws + sk + [lambda q: sm.paint(q, ac + 3, cm[0], [(J['head'], .16), (J['ns'], .08)], speed=slow)], figs=dict(hero=h))
    return upd
# ---------- the end of the file: what the lead joins ----------
OPEN = .3
def seen(fn):
    """wear.py turns bandage ends, plasters and raw knuckles towards the camera, but the engine moves the camera only after upd(). On the render machines, which draw every 18th picture, the marks would jump. So: work out the picture, set the camera, pose again.
    And real motion blur (mb) wherever he moves more than 40 points of a full picture while the shutter is open (OPEN of a frame): slams, the crash on his knees, his hands at the plates"""
    def go(c, cam):
        up = fn(c, cam)
        def seat(t, a): d = up(t, a); look(cam, *d['cam'], d.get('roll', 0)); bpy.context.view_layer.update(); return up(t, a)
        def spots(t, a): d = up(t, a); J = d['figs']['hero'].J; return [onpic(J[k], d['cam']) for k in ('head', 'nh', 'fh', 'nb', 'fb', 'hip')]
        def upd(t, a):
            h_ = OPEN / 60; m = max([math.hypot((p[0] - q[0]) * 1080, (p[1] - q[1]) * 1920) for p, q in zip(spots(t - h_, a - h_), spots(t + h_, a + h_)) if p and q and any(-.05 < o[0] < 1.05 and -.05 < o[1] < 1.05 for o in (p, q))], default=0); d = seat(t, a)
            if m > 40 and not d.get('travel') and 'mb' not in d and not os.environ.get('NOBLUR'): d['mb'] = min(14, math.ceil(m / 8) + 1)
            return d
        return upd
    return go
def later(fn, n=30):
    """the same shot n pictures later: every key inside it keeps its old beat, so nothing in it changes"""
    def go(c, cam): up = fn(c, cam); return lambda t, a: up(t - n / 30, a - n / 30)
    return go
SHOTS = dict(g_mirror=s_gmirror, g_lift=s_glift, g_light=s_glight, g_ride=s_gride, g_deliver=s_gdeliver, g_home1=s_ghome(0), g_push=s_gpush, g_desk=s_gdesk, g_home3=later(s_ghome(2), .5 * timing.BEAT * 30), g_slide=s_gslide)   # nights 6, 9 and 12 (s_gd2, s_gd3, s_gware) are out since 25 Dec: "it is hard to catch up". Their two seconds went to the delivery and the hill
SHOTS = {k: seen(v) for k, v in SHOTS.items()}
CUT = lambda f: ((f - .5) / 30 - timing.DROP) / timing.BEAT   # the beat just before picture f
SETS = [(2, 3.5, 'g_lift'), (3.5, 4, 'g_light'), (4, CUT(449), 'g_ride'), (CUT(449), CUT(543), 'g_deliver'), (CUT(543), CUT(584), 'g_home1'), (CUT(584), CUT(706), 'g_push'), (CUT(706), CUT(754), 'g_desk'), (CUT(754), CUT(781), 'g_home3'), (CUT(781), 31, 'g_slide')]
# edit look on the finished picture. cuts: the movement that ends one shot carries the eye into the next one. hits: the blow snaps the picture in, tips it and splits its colours for 4 frames
FX = dict(cuts=[[CUT(449), 'whipl', .85, 'he rides left into the rain, he runs in from the right'], [CUT(543), 'zoom', .50, 'through the door that shut him out into the warm room at home'], [CUT(584), 'zoom', .60, 'into her phone, out of his'], [CUT(754), 'zoom', .45, 'into the word MOM, there she sits'], [CUT(781), 'whipl', .70, 'her head falls, he rides']],
          hits=[[3, (.50, .8)], [5.16, (.70, 1.4)], [7, .22], [7.5, .22], [8, .26], [10, (.60, 1.0)], [11, (.95, -2.2)], [15, .22], [16, .22], [17, .22], [17.5, .16], [18, (1., -2.0)], [19, (.90, 1.8)], [21, (.70, -1.2)], [22, (1., 2.0)], [23, (.60, 1.)], [24, .40], [25.5, .45], [26.5, (.45, .8)], [28, (.60, -1.2)], [30, (.50, 1.0)]],
          pulse=[[4, 11.6, .013], [23, 25.7, .010]], bursts=[[11, .30], [22, .40]])
class Part(Reel):
    """this part alone, on the clock of the whole reel (frame 364 = the drop)"""
    def __init__(s, sets, shots, fx):
        s.dir = HERE; B = json.load(open(os.path.join(HERE, 'beats.json')))['beats']; s.plan = dict(dur=AT(sets[-1][1]), beats='beats.json', sets=[[AT(a), AT(b), n] for a, b, n in sets], fx={k: [[AT(q[0])] + list(q[1:]) if k != 'pulse' else [AT(q[0]), AT(q[1])] + list(q[2:]) for q in v] for k, v in fx.items()}, detail=0); s.B = B; s.shots = shots; s.sm = 0.; DETAIL['amount'] = 0; s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; s.dur = s.plan['dur']
        s.act = Ramps([], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, B); s.fx.dir = HERE
    def blur(s, draw, t, n, ink): Reel.blur(s, draw, t, n, ink, OPEN)
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (math.ceil((AT(float(v)) - .017) * 30) / 30) for v in q[8:].split(','))]
R = Part(SETS, SHOTS, FX)
if __name__ == '__main__': R.main()
