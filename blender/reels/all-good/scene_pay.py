"""ALL GOOD, beats 31 to 50 (27.80 to 37.40 s): his first real pay on the biggest hit, the photo of it that he sends to mom, one grey tick, last seen yesterday, dad's 17 missed calls, he runs.
Two places in the street of the hook: by the scooter in the evening sun (31 to 34.6) and on the kerb under the lamp (39 on). The change happens behind the phone, in the moment it starts to leave.
r = beats, 0 = the drop. The rain is over when he is paid and comes back while he waits, so the last picture answers the first one of the reel.
film it alone: python3 pay/scene.py --beats=31,32,33.5 --rs 1 --spp 8 --out /tmp/s"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
from lightkit import *
from wetkit import Storm, ripples, clock, tick
from fogfx import Mist, source, capsules
from handkit import Grip
from live_chat import Chat
from timing import beat, time as at_
from bloodkit import Blood3D
import hitfx, animefx
GOLD_, COOL_, LAMPC = (1, .60, .28), (.50, .66, 1), (1, .70, .40)
B0, B1 = 31, 50
def quiet_skin(names, rough=.45, spec=.4):
    for k, m in MATS.items():
        if k.startswith(names): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = rough; q['Specular IOR Level'].default_value = spec
# ---------- what the evening does: every light is a number that runs with the beat ----------
def road(name, col=(.050, .054, .07), puddle=.47):
    """wetstone (wetkit) with a tap: the rings in the puddles only run while it rains. returns the value node, 0 = still water"""
    g = G(name, col, .4, .5); v = g.pos(True); gr = g.noise(v, 70.0, 3); big = g.noise(v, 2.3, 4); T = clock(g); am = g.n('Value').outputs[0]; am.default_value = 0.; c = g.mix(gr, mul(col, .5), mul(col, 1.5)); c = g.mix(g.mul(g.ramp(big, .45, .7), .6), c, mul(col, .45))
    p = g.ramp(g.noise(v, .8, 4, .5, .4), puddle - .06, puddle + .05); g.set('Base Color', g.mix(p, c, mul(col, .3))); g.set('Roughness', g.mix(p, (.3,) * 3, (.035,) * 3)); g.set('Coat Weight', p); g.set('Coat Roughness', .02)
    h = g.add(g.mul(g.mul(gr, .45), g.m_('SUBTRACT', 1.0, g.mul(p, .95))), g.add(g.mul(g.noise(v, 6.0, 2), g.mul(p, .16)), g.mul(am, g.mul(ripples(g, v, T), g.add(.08, g.mul(p, .42)))))); g.bump(h, .55, .012); return am
class Sky:
    """the painted sky of rich.py whose three colours, clouds and brightness can be changed while the film runs"""
    def __init__(s, c, y=14., w=60):
        g = G('skpay', (0, 0, 0), 1, 0, 1.); v = g.pos(True); X, Y, Z = g.sep(v)[:3]; s.c = [g.n('RGB').outputs[0] for _ in range(4)]; s.x = g.n('Value').outputs[0]; s.k = g.n('Value').outputs[0]; lo, mi, hi, cl = s.c
        col = g.mix(g.ramp(Z, .5, 5.0), lo, mi); col = g.mix(g.ramp(Z, 3.5, 11.0), col, hi); n = g.noise(g.vec(g.mul(g.add(X, s.x), .16), 0.0, g.mul(Z, .55)), 1.0, 6, .6, .5); col = g.mix(g.mul(g.ramp(n, .46, .66), s.k), col, cl); g.set('Emission Color', col); s.b = g.b.inputs['Emission Strength']; o = rbox((0, y, 7), (w, .02, 16), g.m, c, idx=2, r=0); o.visible_shadow = False
    def put(s, lo, mid, hi, cloud, e, k=.8, x=0.):
        for q, v in zip(s.c, (lo, mid, hi, cloud)): q.default_value = (*v, 1)
        s.b.default_value, s.k.default_value, s.x.default_value = e, k, x
SKY = {'gold': ((1., .52, .20), (1., .56, .28), (.55, .40, .62), (1., .80, .52), 1.15), 'dusk': ((.62, .26, .30), (.20, .17, .38), (.05, .07, .22), (.46, .24, .36), .7), 'night': ((.055, .07, .13), (.03, .04, .085), (.008, .012, .035), (.07, .08, .13), .6)}
def day(r):
    """0 = evening sun, 1 = dusk, 2 = night"""
    return K(r, (39.0, 0.), (40.15, 1.), (43., 1.75), (46., 2.))
def between(r, a, b, c): d = day(r); return mix(a, b, d) if d <= 1 else mix(b, c, d - 1)
def rain(r): return K(r, (40.2, 0.), (41.5, .45), (45.5, 1.))
def lamp_on(r): return 0. if r < 39.95 or 40.07 <= r < 40.16 or 40.30 <= r < 40.36 else 1.
# ---------- props ----------
SPILL = {0: (.34, -.20, .5), 4: (.10, -.34, -.35), 7: (-.36, -.16, .9)}   # note: where it floats to, how it turns
class Pay:
    """the envelope FIRST PAY, thick with notes. put(p, rot, open): origin = middle of its foot, front = -y. open 0 = a few edges look out, 1 = the notes have sprung up into a fan"""
    def __init__(s, c, w=.42, n=9):
        s.w, s.h, s.n = w, w * .58, n; h, t = s.h, .044; m = pic_env('FIRST PAY', (16, 92, 44), 'envPAY'); bk = paint('envb', (.74, .68, .55), age=.05, world=False)
        def fn():
            i = nid(); card(c, (0, -t / 2, h / 2), w, h, m, idx=i); b = Batch(c, i); b.box((0, t / 2, h / 2), (w, .004, h), bk, r=.001); [b.box((q * (w / 2 - .002), 0, h / 2), (.004, t, h), bk, r=.001) for q in (-1, 1)]; b.box((0, 0, .002), (w, t, .004), bk, r=.001); b.done()
        s.e = grp(c, fn); nt = pic_note(); s.k = [card(c, (0, 0, 0), .235, .118, nt, curl=.03) for _ in range(n)]; rn = random.Random(4); s.j = [(rn.uniform(-.012, .012), rn.uniform(-.05, .05)) for _ in range(n)]
    def put(s, p, rot=(0, 0, 0), op=0., spill=0.):
        """spill 0..1: three notes slide out over the wet ground"""
        s.e(p, rot); s.M = Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4()
        for i, (o, (dx, da)) in enumerate(zip(s.k, s.j)):
            u = i / (s.n - 1) * 2 - 1; up = (.012 + .006 * (i % 3)) * (1 - op) + op * (.088 - .030 * u * u); m = s.M @ Matrix.Translation((dx * (1 - op) + .060 * u * op, .016 - .032 * i / (s.n - 1), s.h - .050 + up)) @ Matrix.Rotation(da * (1 - op) + (.62 * u + da * .5) * op, 4, 'Y'); g = SPILL.get(i)
            if spill > 0 and g:   # it leaves the envelope sideways and lies on the water
                q0 = m.translation; q1 = V((p[0] + g[0], p[1] + g[1], .012 + .002 * i)); k = 1 - (1 - spill) ** 2; R1 = (Euler((0, 0, g[2] * k)).to_matrix() @ Euler((-PI / 2 + .02, 0, 0)).to_matrix()).to_quaternion(); m = Matrix.Translation(mix(tuple(q0), tuple(q1), k)) @ m.to_quaternion().slerp(R1, min(1., k * 1.6)).to_matrix().to_4x4()
            o.matrix_world = m @ Matrix.Diagonal((1, .3, 1, 1))
    def at(s, u, v, y=0.): return s.M @ V((u * s.w / 2, y, v * s.h))
def handy(c, w=.128):
    """his phone: lit screen on -y, on the back two camera eyes and the little flash lamp. returns put(p, rot), strength of the screen, strength of the flash"""
    k, sc_, fl, ln = gloss('hyb', (.03, .034, .045), .22), gloss('hys', (.62, .80, 1), .3, 3.2, var=.02), gloss('hyf', (1, .97, .9), .3, .02), gloss('hyl', (.10, .12, .16), .08)
    def fn():
        i = nid(); rbox((0, 0, 0), (w, .019, w * 2.02), k, c, idx=i, r=.014); rbox((0, -.0098, 0), (w * .90, .002, w * 1.88), sc_, c, idx=i, r=.001); b = Batch(c, i); [b.tube((w * .24, .008, w * q), (w * .24, .0155, w * q), w * .12, ln, 16) for q in (.74, .42)]; b.done(); b = Batch(c, i); b.tube((-.0 * w, .008, w * .74), (-.0 * w, .0135, w * .74), w * .05, fl, 12); b.done()
    p = grp(c, fn); e = lambda m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; return p, e(sc_), e(fl)
class Boss:
    """the foreman: hi-vis yellow with two grey bands. pose(..) like a figure"""
    def __init__(s, c):
        s.f = Actor('boss', c, tee=(.62, .60, .05), shorts=(.05, .055, .07), pants=True, shoes=(.10, .07, .05), emit=0.); bothsides(s.f); quiet_skin(('boss',)); m = gloss('hvis', (.66, .68, .70), .3, .05); s.b = [new(lathe('hv', [(0, 1.0), (1, 1.0)], 32), m, c, s.f.tee.pass_index) for _ in range(2)]
    def pose(s, *a, **k):
        J = s.f.pose(*a, **k); M = s.f.tee.matrix_world
        for o, (z, q) in zip(s.b, ((.20, .1255), (.50, .1265))): o.matrix_world = M @ Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((q, q, .10, 1))
        return J
# ---------- legs from the places of the feet ----------
def legs2(hip, yaw, n=None, f=None, sc=1.):
    """angles that put the ankles on world points (x, y, height of the sole). Works for every yaw because it measures along the way he faces"""
    o = {}; F = V((math.cos(yaw), math.sin(yaw), 0)); A, B = .42 * sc, .39 * sc
    for k, p in (('n', n), ('f', f)):
        if p is None: continue
        d = V((p[0], p[1], 0)) - V((hip[0], hip[1], 0)); dx = d.dot(F); dz = p[2] + .062 * sc - hip[2]
        for _ in range(3):
            L = max(.12, min(math.hypot(dx, dz), (A + B) * .998)); ph = math.atan2(dx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; toe = math.sin((th - kn) * .55) * .13 * sc; dz = p[2] + .062 * sc + max(0, -toe) - hip[2]
        o[k + 'th'], o[k + 'kn'] = th / D, kn / D
    return o
# ---------- the phone conversation ----------
HERE_ = os.path.dirname(os.path.abspath(__file__)); PHOTO = os.path.join(HERE_, 'pics', 'pay_photo.jpg')
def chats():
    b = at_; pic = pic_mom(); ph = [('pic', b(35.0), PHOTO, '18:32'), ('ticks', b(35.45), 1)] if os.path.exists(PHOTO) else []; old = [('me', 'SOON, MOM.', '19:20', 3), ('them', 'PROUD OF YOU, SON ❤', '21:47'), ('day', 'Today')]
    A = Chat(pic=pic, clock='18:32', batt=.62, status='last seen yesterday, 21:47', show=(b(34.55), b(39.25)), old=old, ev=ph + [('type', b(35.75), b(37.55), 'BUY SOMETHING FOR YOU, MOM ❤'), ('send', b(38), '18:32'), ('ticks', b(38.4), 1)], cam=[(b(35.0), 1.06, 'card'), (b(35.6), 1.33, 'write'), (b(37.95), 1.36, 'write'), (b(38.45), 1.46, 'last')])
    o2 = old[1:] + ([('pic', PHOTO, '18:32', 1)] if ph else []) + [('me', 'BUY SOMETHING FOR YOU, MOM ❤', '18:32', 1)]
    B = Chat(pic=pic, clock='19:04', batt=.58, status='last seen yesterday, 21:47', show=(b(40.75), b(47.2)), wet=.75, old=o2, ev=[('type', b(41.2), b(41.8), 'MOM?'), ('send', b(42), '19:04'), ('ticks', b(42.35), 1), ('keys', b(42.7), 0), ('note', b(45.35), 'Dad', '{n} missed calls', (1, 17, .36))], cam=[(b(40.95), 1.06, 'card'), (b(41.4), 1.33, 'write'), (b(42.0), 1.36, 'write'), (b(42.5), 1.5, 'last'), (b(42.85), 1.52, 'last'), (b(43.9), 2.2, 'status'), (b(45.3), 2.28, 'status'), (b(45.75), 1.6, 'note'), (b(47), 1.64, 'note')], seed=3)
    return A, B
# ---------- the scene ----------
FX = dict(cuts=[], hits=[[round(at_(31), 3), .4], [round(at_(34), 3), .25]], pulse=[], bursts=[[round(at_(31), 3), .4]])   # edit look of this part, goes into the plan of the full reel
SP, SY = V((.30, 0, 0)), PI + .44                 # the scooter, on the spot where the grind leaves it
def sco(x, y=0., z=0.): c, s = math.cos(SY), math.sin(SY); return V((SP.x + c * x - s * y, SP.y + s * x + c * y, z))
SEATH = V((.66, .15, .88)); KERB = V((.17, 1.45, .245)); KY = -PI / 2 - .12     # hip on the seat; hip on the kerb and where he looks
LAND, OUT = V((.16, -.66, 0)), V((-.20, 1.02, .010))      # where he lands after the jump; where the envelope ends up, leaning on the kerb stone in the gutter
SWAP = 38.80     # the phone starts to leave: behind it the picture changes from the scooter to the kerb
PHOTOCAM = []    # pay/scene.py --photo fills this
def s_pay(c, cam):
    world((.6, .42, .36), .5); RA = road('wetr'); city(c, -5.4, 7.0, 6.4, seed=4, lit=.42, sky_=False); SK = Sky(c); street_things(c, 1, 2.2, (-2.3, 2.5)); wires(c, 4.4, 5.4, 3); L1, P1 = lamp(c, .86, 1.75, 2.42, 1500, LAMPC, -1); L2, P2 = lamp(c, -3.6, 1.8, 3.35, 420, LAMPC, 1)
    em = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; WIN = [(em(n), em(n).default_value) for n in MATS if n.startswith(('winl', 'wincu', 'shopin', 'farw', 'far', 'sg'))]; GL = em('lampg%s' % str(LAMPC)); GL0 = GL.default_value
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',)); bo = Boss(c); ride_ = ride(c); PE = Pay(c); PH, scr_e, fl_e = handy(c); CA, CB = chats(); MI = Mist(.05, low=(.5, .22), far=16.)
    su = bpy.data.lights.new('sun', 'SUN'); su.angle = .03; SU = bpy.data.objects.new('sun', su); c.objects.link(SU); SU.visible_glossy = False
    fil = light('AREA', (-2.2, -4.2, 2.8), (.1, 0, 1.0), 100, (1, .84, .70), 2.4, c); back = light('SPOT', (-1.9, 4.4, 3.3), (.0, 1.1, .5), 0, COOL_, .25, c, 50, .5); key = light('SPOT', (2.0, -1.6, 3.0), (.0, 1.1, .5), 0, (.62, .74, 1), .3, c, 40, .6); pl = light('POINT', (0, 0, -5), None, 0, (.55, .75, 1), .05, c)
    for L in (fil, back, key, pl): L.visible_glossy = False
    WM = Blood3D(c, gloss('wdropp', (.80, .88, 1.), .04, .30), .0, (0, 0, 0, 0)); WM.burst(at_(31), (.40, -.10, 1.30), (-.3, -.6, .55), 34, 1.9, 5, .8, .009); WM.burst(at_(34), (LAND.x, LAND.y - .04, .02), (0, -.25, 1), 130, 2.5, 7, .75, .017); WM.burst(at_(48), (OUT.x, OUT.y - .06, .03), (0, -.35, 1), 70, 1.7, 9, .8, .012)
    for r_, x_ in ((47.95, -.30), (48.38, -.95)): WM.burst(at_(r_), (x_, 1.10, .02), (.5, -.35, .9), 46, 2.1, int(r_ * 10), .6, .013)
    WM.done()
    # ---------- by the scooter ----------
    def paid(r):
        """31 to 38: sits on his scooter, gets the envelope, opens it, jumps off with both arms up, lands, takes a photo of his pay"""
        hx = K(r, (32.62, tuple(SEATH)), (32.86, (.60, .02, .80)), (33.0, (.47, -.24, .87), 'i')); u = (r - 33.0)
        if 0 < u < 1: hx = (mix(.47, LAND.x, u), mix(-.24, LAND.y, u), .87 - .05 * u + .47 * (1 - (2 * u - 1) ** 2) ** .92)
        elif u >= 1: hx = (LAND.x, LAND.y, K(r, (34.0, .82), (34.17, .60, 'o'), (34.5, .872, 'b')))
        yaw = K(r, (32.7, SY), (33.1, PI + .75), (33.9, PI + .62), (34.45, PI + .30)); hit = r - 31.0; rock = -13 * math.exp(-2.6 * hit) * math.cos(5.2 * hit) if hit >= 0 else 0.
        ln = K(r, (31.0, 0.), (31.5, 2.), (32.62, 5.), (32.86, 26.), (33.12, -6., 'o'), (33.6, -11.), (34.0, 8.), (34.17, 24., 'o'), (34.5, 2.)) + (rock if r < 32.6 else 0.); nk = K(r, (31.0, -4.), (31.45, 20.), (32.5, 24.), (32.8, 4.), (33.1, -20.), (33.7, -24.), (34.1, 14.), (34.4, 8.)) - .7 * (rock if r < 32.6 else 0.)
        q = P(lean=ln, nk=nk); ft = V((.52, -.42, 0)); fb = sco(.10, -.10, .30)
        if r < 33.0: q.update(legs2(hx, yaw, tuple(ft), tuple(fb)))
        elif u < 1: q.update(dict(nth=K(u, (0, -14.), (.25, 20.), (.6, 34.), (1, 14.)), nkn=K(u, (0, 6.), (.25, 62.), (.6, 84.), (1, 22.)), fth=K(u, (0, 24.), (.25, -4.), (.6, -16.), (1, -8.)), fkn=K(u, (0, 60.), (.25, 74.), (.6, 66.), (1, 16.))))
        else: q.update(legs2(hx, yaw, (LAND.x - .13, LAND.y - .05, 0), (LAND.x + .16, LAND.y + .05, 0)))
        J = h.pose(q, hx[:2], yaw, rz=hx[2]); ch = V(J['neck']).lerp(V(J['hip']), .30); F = V((math.cos(yaw), math.sin(yaw), 0)); hd = V(J['head'])
        # the envelope: its edge hits his chest, he takes it in both hands and opens it. From the jump on it hangs on his far hand
        e1 = V((ch.x - .325, ch.y - .22, ch.z - .11)); e2 = V((.31, -.25, 1.07 + .012 * math.sin(r * 5))); e = V(K(r, (31.0, tuple(e1)), (31.34, tuple(e1)), (31.74, tuple(e2)), (32.62, tuple(e2)), (32.8, tuple(e2 + V((0, 0, -.05))))))
        rot = K(r, (31.0, (0., .10, -.20)), (31.34, (0., .04, -.20)), (31.74, (-.18, .04, .02))); op = K(r, (31.96, 0.), (32.16, 1.14, 'o'), (32.34, .95), (32.55, 1.)); PE.put(e, rot, op); near, far_ = PE.at(.86, -.15, -.03), PE.at(-.34, -.17, -.02); bar_n, bar_f = sco(.44, .33, 1.0), sco(.44, -.33, 1.0)
        if bar_n.y > bar_f.y: bar_n, bar_f = bar_f, bar_n
        up_ = ss((r - 32.8) / .34); wig = .04 * math.sin((r - 33) * 9) * up_
        nhp = K(r, (31.0, tuple(bar_n)), (31.34, tuple(bar_n)), (31.72, tuple(near)), (32.7, tuple(near)), (33.12, tuple(hd + V((-.30, -.10, .36 + wig))), 'o'), (33.8, tuple(hd + V((-.32, -.10, .32 - wig)))), (34.14, tuple(hd + V((-.05, -.24, -.42)))), (34.40, tuple(hd + V((-.175, -.235, -.03))), 'b'))
        fhp = K(r, (31.0, tuple(bar_f)), (31.22, tuple(bar_f)), (31.60, tuple(far_)), (32.7, tuple(far_)), (33.12, tuple(hd + V((.27, .04, .33 - wig))), 'o'), (33.8, tuple(hd + V((.29, .04, .30 + wig)))), (34.12, tuple(hd + V((-.16, -.20, -.46)))), (34.42, (LAND.x - .47, LAND.y - .20, 1.13), 'b'))
        if r >= 32.7:
            J = h.pose(q, hx[:2], yaw, rz=hx[2], nh=nhp, fh=fhp); w = ss((r - 32.7) / .3); a_ = K(r, (32.7, (-.18, .04, .02)), (33.1, (-.05, .30, .10)), (33.8, (-.05, .22, .10)), (34.42, (-.10, .05, .12))); M_ = Euler(a_).to_matrix(); PE.put(mix(tuple(e), tuple(V(J['fh']) + V((0, -.004, .040)) + M_ @ V((-.02, .058, 0))), w), a_, op)
        J = h.pose(q, hx[:2], yaw, rz=hx[2], nh=nhp, fh=tuple(fhp)); on = r >= 34.2
        if on: hp = V(J['nh']); PH(hp + V((-.012, -.045, .075)), (0, .10, PI / 2 + .55)); fl_e.default_value = 60. if 34.42 <= r < 34.62 else .02; scr_e.default_value = 3.2; pl.location = hp + V((-.06, -.02, .08)); pl.data.color, pl.data.energy = ((1, .96, .88), 34.) if 34.42 <= r < 34.62 else ((.55, .75, 1), .6)
        else: PH((0, 0, -20)); pl.data.energy = 0
        return J, on
    def foreman(r, chest):
        """slaps the pay on his chest, nods, throws his arms up with him, claps"""
        w = K(r, (31.0, 0.), (31.28, 0.), (31.8, 1.)); root = mix((-.40, .30), (-.62, .44), w); hz = K(r, (31.0, .80), (31.8, .868), (32.85, .84), (33.1, .872)); yaw = -.16; ln = K(r, (31.0, 21.), (31.25, 24.), (31.8, 2.), (32.9, 6.), (33.15, -8., 'o'), (34.2, -4.)); q = P(lean=ln, nk=K(r, (31, -6.), (31.8, 6.), (32.4, 12.), (33.1, -14.)), **legs2((*root, hz), yaw, (root[0] + .20 - .16 * w, root[1] - .06, 0), (root[0] - .24 + .10 * w, root[1] + .06, 0)))
        J = bo.pose(q, root, yaw, rz=hz); hd = V(J['head']); cl = .07 + .10 * abs(math.sin((r - 33.0) * PI)); push = V(chest)
        nh = K(r, (31.0, tuple(push)), (31.28, tuple(push)), (31.75, (root[0] + .26, root[1] - .22, 1.02)), (32.75, (root[0] + .26, root[1] - .22, 1.04)), (33.1, tuple(hd + V((-.05, -.30, .30))), 'o'), (33.7, tuple(hd + V((-.02, -.30, .30)))), (34.1, tuple(hd + V((.30, -.14 - cl, -.18)))))
        fh = K(r, (31.0, (root[0] - .10, root[1] + .20, .98)), (32.75, (root[0] + .16, root[1] + .18, .98)), (33.1, tuple(hd + V((.22, .16, .36))), 'o'), (33.7, tuple(hd + V((.22, .16, .34)))), (34.1, tuple(hd + V((.32, .02 + cl, -.18)))))
        return bo.pose(q, root, yaw, rz=hz, nh=nh, fh=fh)
    # ---------- on the kerb ----------
    BESIDE = (V((-.27, 1.325, .143)), (-.10, .0, .10))     # the pay stands next to him on the edge of the kerb
    def waits(r):
        """39 to 47: sits on the kerb and looks at one grey tick, the pay for her stands next to him. The sun goes, the lamp comes on, he feels the first drops, he stays"""
        hx = KERB; tap = max(0., math.sin((r - 38.9) * 2 * PI)) * K(r, (39.0, 1.), (39.9, 1.), (40.2, 0.)); lk = K(r, (40.35, 0.), (40.6, 1.), (40.9, 1.), (41.2, 0.)); ln = K(r, (39.0, 25.), (40., 28.), (41.2, 33.)) - 6 * lk; nk = K(r, (39.0, 10.), (40., 16.), (41.2, 22.)) - 44 * lk + 1.2 * math.sin(r * 2.1)
        q = P(lean=ln, nk=nk, nroll=9., froll=-9., **legs2(hx, KY, (hx.x - .07, .985, 0), (hx.x + .11, 1.0, 0))); q['ntoe'] = 24 * tap; g = V((hx.x - .03, .965, .585 + .010 * math.sin(r * 2.3))); PH(g, (.62, .06, PI - .10)); scr_e.default_value = 3.6; fl_e.default_value = .02; PE.put(*BESIDE, 1.)
        J = h.pose(q, hx[:2], KY, rz=hx.z, nh=tuple(g + V((-.075, .004, -.050))), fh=tuple(g + V((.075, .004, -.050)))); pl.location = g + V((0, .09, .07)); pl.data.color, pl.data.energy = (.55, .75, 1), K(r, (39.4, .4), (40.6, 2.4)); return J
    G0, KICK = 47.55, 47.60     # first step; his foot knocks the pay off the kerb
    def runs(r):
        """47 to 50: he is up, his foot sends the pay into the gutter, he does not look at it, he runs home to the left"""
        up = K(r, (47.0, 0.), (47.5, 1.)); yaw = K(r, (47.05, KY), (47.6, -PI + .10)); u = max(0., r - G0); st_ = 1.95 * u + .55 * u * u; p, dist, hz = gait(st_ + .30, True, 1.); s_ = (dist - gait(.30, True, 1.)[1]) * 1.15; w = K(r, (G0 - .16, 0.), (G0 + .16, 1.))
        x, y = KERB.x - .10 * up - s_, mix(KERB.y, 1.16, up); hx = (x, y, mix(mix(KERB.z, .84, up), hz + .0, w)); st = P(lean=mix(33., 16., up), nk=K(r, (46.72, 22.), (46.92, -10., 'o'), (47.2, -4.), (47.8, -8.)), nroll=9. * (1 - up), froll=-9. * (1 - up), **legs2(hx, yaw, (KERB.x - .07, .985, 0), (KERB.x + .11, 1.0, 0)))
        q = {k: mix(st.get(k, 0.), p.get(k, st.get(k, 0.)), w) for k in st}; J = h.pose(q, (x, y), yaw, rz=hx[2]); hd = V(J['head']); g0 = V((KERB.x - .03, .965, .585)); g = V(K(r, (46.95, tuple(g0)), (47.35, tuple(hd + V((-.10, -.26, -.44))))))
        J = freehand(h, (q, (x, y), yaw, dict(rz=hx[2])), K(r, (47.3, 0.), (47.75, 1.)), tuple(g + V((-.075, .004, -.05))), tuple(g + V((.075, .004, -.05)))); hn = V(J['nh']); k = K(r, (47.2, 0.), (47.6, 1.)); PH(mix(tuple(g), tuple(hn + V((-.03, -.045, .05))), k), (mix(.62, .1, k), .06, mix(PI - .10, PI - .9, k))); scr_e.default_value = 3.6; pl.data.energy = 2.2 * (1 - k) + .5; pl.location = g + V((0, .09, .07)) if k < .5 else hn + V((0, -.09, .05))
        f = max(0., min(1., (r - KICK) / (48.0 - KICK))); p0, a0 = BESIDE; bob = math.exp(-(r - 48.) * 3.2) * math.sin((r - 48.) * 9) if r > 48 else 0.; PE.put((mix(p0.x, OUT.x, f), mix(p0.y, OUT.y, f), mix(p0.z, OUT.z, f * f) + .05 * math.sin(PI * f) + .004 * bob), (mix(a0[0], -1.10, ss(f)) + .05 * bob, mix(a0[1], .05, f) + .35 * math.sin(PI * f), mix(a0[2], .16, f)), 1., K(r, (48., 0.), (49.4, 1., 'o'))); return J
    def upd(t, a):
        r = beat(t); tick(a + 3); WM(t); d = day(r); ra = rain(r); on = lamp_on(r); RA.default_value = ra; out = {}
        # the evening
        g = max(0., 1 - d); el = mix(3., 17., ss(g)) * D; az = 212 * D; sd = V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); SU.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); su.energy = 6.5 * g ** .8; su.color = mix((1, .26, .10), (1, .58, .26), g); S_w = bpy.context.scene.world.node_tree.nodes['Background']; S_w.inputs[0].default_value = (*between(r, (.40, .40, .62), (.17, .19, .36), (.05, .07, .13)), 1); S_w.inputs[1].default_value = between(r, .48, .52, .30)
        lo, mid, hi, cl, e = between(r, SKY['gold'], SKY['dusk'], SKY['night']); SK.put(lo, mid, hi, cl, e, .8, r * .25 + 1.6 * d); L1.data.energy, L2.data.energy, GL.default_value = 950 * on, 420 * on, GL0 * on + .03; [setattr(s_, 'default_value', b_ * between(r, .42, .80, 1.)) for s_, b_ in WIN]
        fil.data.energy = between(r, 26., 60., 0.); fil.data.color = between(r, (.78, .80, 1), (.60, .70, 1), (.6, .7, 1)); n_ = max(0., d - 1); back.data.energy, key.data.energy = 900 * n_, 330 * n_
        A_ = r < SWAP; LA = []
        if A_:
            ride_(tuple(SP), (0, 0, SY)); ride_.lamp.default_value = 2.; J, cam_on = paid(r); BJ = foreman(r, PE.at(-.86, .50, .045)); figs = dict(hero=h, boss=bo.f); cm = (Sp(r, (31., (.10, -4.6, 1.25)), (31.35, (.16, -4.5, 1.27)), (31.9, (.12, -4.2, 1.30)), (32.55, (.10, -4.1, 1.30)), (33.25, (-.06, -3.85, .42)), (34.0, (-.06, -3.75, .50)), (34.6, (-.10, -3.6, 1.08)), (35.2, (-.08, -3.5, 1.15))), Sp(r, (31., (-.05, 0, .95)), (31.35, (.15, 0, 1.03)), (31.9, (.24, 0, 1.17)), (32.55, (.26, 0, 1.20)), (33.25, (.23, -.3, 1.46)), (33.6, (.24, -.35, 1.44)), (34.0, (.10, -.5, 1.02)), (34.6, (-.02, -.6, 1.16)), (35.2, (-.02, -.6, 1.18))), Sp(r, (31., 40.), (31.35, 36.), (31.9, 26.), (32.55, 24.5), (33.25, 45.), (34.0, 44.), (34.6, 34.), (35.2, 32.)))
        else:
            ride_((0, 0, -20)); figs = dict(hero=h); bo.pose(P(), (30, 30), 0.); J = waits(r) if r < 46.72 else runs(r); cm = (Sp(r, (38.5, (-.05, -2.35, .78)), (41.3, (-.02, -2.15, .74)), (46.7, (.02, -2.10, .60)), (47.6, (-.10, -2.10, .60)), (48.3, (-.14, -2.05, .58)), (50., (-.16, -1.90, .66))), Sp(r, (38.5, (.10, 1.2, .72)), (41.3, (.10, 1.2, .68)), (46.7, (.06, 1.2, .72)), (47.55, (-.14, 1.2, .74)), (48.1, (-.20, 1.2, .68)), (48.9, (-.18, 1.1, .42)), (50., (-.18, 1.0, .22))), Sp(r, (38.5, 40.), (41.3, 37.), (46.7, 41.), (47.9, 41.), (48.8, 33.), (50., 25.)))
        # what the air does
        if g > .02: LA.append(source(V((.3, 0, .8)) + sd * 9, (1, .56, .24), 5. * g, to=(.3, 0, .8), ang=70, reach=22, core=2.))
        if on: LA += [source(P1 - V((0, 0, .1)), (1, .66, .36), .9 * min(1, d), to=(P1.x, P1.y - .6, 0), ang=120, reach=6), source(P2, (1, .66, .36), .4 * min(1, d), reach=5)]
        if n_ > .05: LA.append(source((-1.9, 4.4, 3.3), COOL_, .10 * n_, to=(.0, 1.1, .5), ang=50, reach=8))
        body = capsules(J); pre, post = [MI.grab], [lambda p: MI.paint(p, t, LA, body)]
        if ra > .02:
            W3 = [(P1, (1, .72, .42), 2.6 * on), (P2, (1, .72, .42), 1.6 * on), (V((0, 4.6, 1.2)), (1, .6, .3), 2.0), (V((.0, -.6, 1.6)), (.42, .52, .72), .30)]; sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=int(3000 * ra), box=(-4.5, 4.5, -2.2, 5), top=6.5); bodies = [(J['head'], .16), (J['ns'], .08), (J['fs'], .08), (PE.at(0, .5), .12)]; pre = [sm.depth] + pre; post.append(lambda p: sm.paint(p, a + 3, cm[0], bodies, speed=1.))
        if r < 34.6: post.append(lambda p: animefx.burst_lines(p, animefx.proj(PE.at(0, .5)), .55 * math.exp(-(t - at_(31)) * 16), 3, (255, 236, 200), 60, .30))
        sh = kick(t, [at_(31)], .022, 15, 10) + kick(t, [at_(34)], .016, 13, 9) + .0028 * math.sin(t * 7.3) + .0018 * math.sin(t * 12.7 + 1)
        cp = [('CHAT', CA, t)] if CA.show[0] <= t < CA.show[1] else [('CHAT', CB, t)] if CB.show[0] <= t < CB.show[1] else []
        fl = .32 * math.exp(-(t - at_(34.42)) * 14) if t >= at_(34.42) and A_ else 0.
        out = dict(cam=cm, shake=sh, travel=1, sub=0 if A_ else 1, caps=cp, figs={} if cp and (CA if A_ else CB).show[0] + .15 < t else figs, held=[], flash=fl, air=dict(focus=5.4 if A_ else 4.6, blur=1.6, top=between(r, 1., .92, .85), sat=between(r, 1.10, 1.08, 1.10), gain=between(r, 1.22, 1.20, 1.34), halos=[(P1, .30, (1, .74, .44), .40 * on * min(1, d))] if on else []), pre=pre, post=post)
        for C_ in (CA, CB): out['soft'] = out.get('soft') or C_.show[0] + .42 <= t < C_.show[1] - .24   # only a dim blur is left of the street then
        if PHOTOCAM: bo.pose(P(), (30, 30), 0.); out.update(cam=((-.12, -2.55, 1.34), (-.31, -.86, 1.235), 38.), caps=[], flash=0., shake=0., figs=dict(hero=h)); PH((0, 0, -20)); fl_e.default_value = 0.; pl.data.energy = 0.; [setattr(o, 'hide_render', True) for o in [h.hand['n'], h.head] + h.arm['n'].t + h.slv['n'].t]
        return out
    return upd
