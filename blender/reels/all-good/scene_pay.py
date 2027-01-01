"""ALL GOOD, beats 31 to 50 (27.80 to 37.40 s): his first real pay on the biggest hit, the photo of it that he sends to mom, one grey tick, last seen yesterday, dad's 17 missed calls, he runs.
Two places in the street of the hook: by the scooter in the evening sun (31 to 34.6) and on the kerb under the lamp (39 on). The change happens behind the phone, in the moment it starts to leave.
r = beats, 0 = the drop. The rain is over when he is paid and comes back while he waits, so the last picture answers the first one of the reel.
film it alone: python3 pay/scene.py --beats=31,32,33.5 --rs 1 --spp 8 --out /tmp/s"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
from lightkit import *
from wetkit import Storm, Splash, ripples, clock, tick
from fogfx import Mist, source, capsules
from handkit import Grip
from live_chat import Chat
from timing import beat, time as at_, BEAT
from weight import spring, settle, hop, sprint, Flutter, legs2
from wear import Wear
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
SKY = {'gold': ((1., .30, .06), (1., .36, .12), (.50, .24, .42), (1., .52, .20), .62), 'dusk': ((.62, .26, .30), (.20, .17, .38), (.05, .07, .22), (.46, .24, .36), .7), 'night': ((.055, .07, .13), (.03, .04, .085), (.008, .012, .035), (.07, .08, .13), .6)}
def day(r):
    """0 = evening sun, 1 = dusk, 2 = night"""
    return K(r, (39.2, 0.), (40.4, 1.), (43., 1.75), (46., 2.))
def between(r, a, b, c): d = day(r); return mix(a, b, d) if d <= 1 else mix(b, c, d - 1)
def rain(r): return K(r, (40.2, 0.), (41.5, .45), (45.5, 1.))
def lamp_on(r): return 0. if r < 40.10 or 40.22 <= r < 40.31 or 40.45 <= r < 40.51 else 1.
# ---------- props ----------
class Pay:
    """the envelope FIRST PAY, thick with notes. put(p, rot, open): origin = middle of its foot, front = -y. open 0 = a few edges look out, 1 = the notes have sprung up into a fan"""
    def __init__(s, c, w=.42, n=9):
        s.w, s.h, s.n = w, w * .58, n; h, t = s.h, .044; m = pic_env('FIRST PAY', (16, 92, 44), 'envPAY'); bk = paint('envb', (.74, .68, .55), age=.05, world=False)
        def fn():
            i = nid(); card(c, (0, -t / 2, h / 2), w, h, m, idx=i); b = Batch(c, i); b.box((0, t / 2, h / 2), (w, .004, h), bk, r=.001); [b.box((q * (w / 2 - .002), 0, h / 2), (.004, t, h), bk, r=.001) for q in (-1, 1)]; b.box((0, 0, .002), (w, t, .004), bk, r=.001); b.done()
        s.e = grp(c, fn); nt = pic_note(); s.k = [card(c, (0, 0, 0), .235, .118, nt, curl=.03) for _ in range(n)]; s.fly = {}; s.dry = None; s.k_ = 0.; rn = random.Random(4); s.j = [(rn.uniform(-.012, .012), rn.uniform(-.05, .05)) for _ in range(n)]
    def put(s, p, rot=(0, 0, 0), op=0., t=None):
        """t = time: notes that were thrown (see throw) are in the air or on the water from then on"""
        s.e(p, rot); s.M = Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4()
        for i, (o, (dx, da)) in enumerate(zip(s.k, s.j)):
            u = i / (s.n - 1) * 2 - 1; up = (.012 + .006 * (i % 3)) * (1 - op) + op * (.088 - .030 * u * u); m = s.M @ Matrix.Translation((dx * (1 - op) + .060 * u * op, .016 - .032 * i / (s.n - 1), s.h - .050 + up)) @ Matrix.Rotation(da * (1 - op) + (.62 * u + da * .5) * op, 4, 'Y'); g = s.fly.get(i)
            if g and t is not None and t > g[0].t0: q, R, _ = g[0](t); m = Matrix.Translation(q) @ g[1].slerp(R.to_quaternion(), min(1., (t - g[0].t0) / .14)).to_matrix().to_4x4()
            o.matrix_world = m @ Matrix.Diagonal((1, .3, 1, 1))
    def throw(s, t, p, rot, op, who):
        """at the time t the notes who = {number: speed} leave the envelope that stands at p"""
        s.fly = {}; s.put(p, rot, op); s.fly = {i: (Flutter(t, tuple(s.k[i].matrix_world.translation), v, .012 + .0015 * i, yaw=.4 + 1.3 * i, sink=1.15, sway=.085, seed=i), s.k[i].matrix_world.to_quaternion()) for i, v in who.items()}
    def soak(s, k):
        """0 dry, 1 soaked: the paper darkens from below and the ink starts to run"""
        import numpy as np
        I = bpy.data.images['envPAY']; W, H = I.size
        if s.dry is None:
            from PIL import Image
            q = np.empty(W * H * 4, np.float32); I.pixels.foreach_get(q); s.dry = q.reshape(H, W, 4); ink = (s.dry[..., 0] < .45).astype(np.float32); run = ink.copy(); g = np.random.default_rng(2); L = np.asarray(Image.fromarray((g.random((1, 60)) * 255).astype('uint8')).resize((W, 1), Image.BICUBIC), np.float32)[0] / 255
            for d_ in range(6, 120, 6): run = np.maximum(run, np.roll(ink, -d_, 0) * np.clip(1 - d_ / (18 + 110 * L), 0, 1) * .55)
            wet = s.dry[..., :3] * np.float32((.60, .59, .60)); wet = wet * (1 - run[..., None]) + np.float32((.045, .20, .10)) * run[..., None]; s.wet = np.concatenate([wet, s.dry[..., 3:]], 2).astype(np.float32); n = np.asarray(Image.fromarray((g.random((7, 12)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), np.float32) / 255; s.front = (np.linspace(0, 1, H, dtype=np.float32)[:, None] + .5 * (n - .5))
        if abs(k - s.k_) < .004: return
        s.k_ = k; w = np.clip((k * 1.35 - s.front) * 5, 0, 1)[..., None] if k > 0 else 0.; I.pixels.foreach_set((s.dry * (1 - w) + s.wet * w).astype(np.float32).ravel()); I.update(); MATS['envPAY'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = mix(.85, .38, k)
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
# ---------- the phone conversation ----------
HERE_ = os.path.dirname(os.path.abspath(__file__)); PHOTO = os.path.join(HERE_, 'pics', 'pay_photo.jpg')
def chats():
    b = at_; pic = pic_mom(); ph = [('pic', b(35.05), PHOTO, '18:32'), ('ticks', b(35.95), 1)] if os.path.exists(PHOTO) else []; old = [('me', 'SOON, MOM.', '19:20', 3), ('them', 'PROUD OF YOU, SON ❤', '21:47'), ('day', 'Today')]
    A = Chat(pic=pic, clock='18:32', batt=.62, status='last seen yesterday, 21:47', show=(b(34.68), b(39.6)), old=old, ev=ph + [('type', b(35.5), b(37.25), 'BUY SOMETHING FOR YOU, MOM ❤'), ('send', b(38), '18:32'), ('ticks', b(38.4), 1)], cam=[(b(35.1), 1.06, 'card'), (b(35.5), 1.33, 'write'), (b(37.95), 1.36, 'write'), (b(38.45), 1.46, 'last')])
    o2 = old[1:] + ([('pic', PHOTO, '18:32', 1)] if ph else []) + [('me', 'BUY SOMETHING FOR YOU, MOM ❤', '18:32', 1)]
    B = Chat(pic=pic, clock='19:04', batt=.58, status='last seen yesterday, 21:47', show=(b(40.95), b(47.2)), wet=.75, old=o2, ev=[('type', b(41.35), b(41.85), 'MOM?'), ('send', b(42), '19:04'), ('ticks', b(42.35), 1), ('keys', b(42.7), 0), ('note', b(45.35), 'Dad', '{n} missed calls', (1, 17, .36))], cam=[(b(41.12), 1.06, 'card'), (b(41.5), 1.33, 'write'), (b(42.0), 1.36, 'write'), (b(42.5), 1.5, 'last'), (b(42.85), 1.52, 'last'), (b(43.9), 2.1, 'status'), (b(45.3), 2.2, 'status'), (b(45.75), 1.6, 'note'), (b(47), 1.64, 'note')], look=[(b(43.4), 0), (b(44.0), 1), (b(45.3), 1), (b(45.6), 0)], seed=3)
    return A, B
# ---------- the scene ----------
FX = dict(cuts=[], hits=[[round(at_(31), 3), .4], [round(at_(34), 3), .25]], pulse=[], bursts=[[round(at_(31), 3), .4]])   # edit look of this part, goes into the plan of the full reel
SP, SY = V((.30, 0, 0)), PI + .44                 # the scooter, on the spot where the grind leaves it
def sco(x, y=0., z=0.): c, s = math.cos(SY), math.sin(SY); return V((SP.x + c * x - s * y, SP.y + s * x + c * y, z))
SEATH = V((.66, .15, .88)); KERB = V((.17, 1.45, .245)); KY = -PI / 2 - .12     # hip on the seat; hip on the kerb and where he looks
LAND, OUT = V((.16, -.66, 0)), V((-.42, 1.10, .010))      # where he lands after the jump; where the envelope ends up, leaning on the kerb stone in the gutter
OFF = 32.80      # his weight leaves the seat
def bike(r):
    """the parked scooter lives: it dips and rolls with the slap, springs up when his weight leaves the seat"""
    a, b = (r - 31) * BEAT, (r - OFF) * BEAT; roll, pit = spring(a, 30, 2.1, .2) + spring(b, -52, 1.9, .2), -spring(a, 24, 2.4, .25); return Matrix.Translation(SP + V((0, 0, settle(b, -.020, .28, 0., 2.6, .22) - .006 * spring(a, 12, 2.6, .3)))), (roll * D, pit * D, SY)
SWAP = 39.10     # the phone starts to leave: behind it the picture changes from the scooter to the kerb
PHOTOCAM, PCAM = [], ((-.175, -2.55, 1.34), (-.365, -.86, 1.235), 38.)    # pay/scene.py --photo fills the first one; the camera of his phone
def s_pay(c, cam):
    world((.6, .42, .36), .5); RA = road('wetr'); city(c, -5.4, 7.0, 6.4, seed=4, lit=.42, sky_=False); SK = Sky(c); street_things(c, 1, 2.2, (-2.3, 2.5)); wires(c, 4.4, 5.4, 3); L1, P1 = lamp(c, .86, 1.75, 2.42, 1500, LAMPC, -1); L2, P2 = lamp(c, -3.6, 1.8, 3.35, 420, LAMPC, 1)
    em = lambda n: MATS[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; WIN = [(em(n), em(n).default_value) for n in MATS if n.startswith(('winl', 'wincu', 'shopin', 'farw', 'far', 'sg'))]; GL = em('lampg%s' % str(LAMPC)); GL0 = GL.default_value
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',)); WE = Wear(h, c); bo = Boss(c); ride_ = ride(c); PE = Pay(c); PH, scr_e, fl_e = handy(c); CA, CB = chats(); MI = Mist(.05, low=(.5, .22), far=16.)
    su = bpy.data.lights.new('sun', 'SUN'); su.angle = .03; SU = bpy.data.objects.new('sun', su); c.objects.link(SU); SU.visible_glossy = False
    fil = light('AREA', (-2.2, -4.2, 2.8), (.1, 0, 1.0), 100, (1, .84, .70), 2.4, c); back = light('SPOT', (-1.9, 4.4, 3.3), (.0, 1.1, .5), 0, COOL_, .25, c, 50, .5); key = light('SPOT', (2.0, -1.6, 3.0), (.0, 1.1, .5), 0, (.62, .74, 1), .3, c, 40, .6); pl = light('POINT', (0, 0, -5), None, 0, (.55, .75, 1), .05, c); HELD = []
    for L in (fil, back, key, pl): L.visible_glossy = False
    SPL = Splash(); L_ = (LAND.x, LAND.y); SPL.hit(at_(34), (L_[0] - .19, L_[1] - .07, .0), 1.7, .085, (-.25, -.20, 0), 90, 3); SPL.hit(at_(34) + .012, (L_[0] + .10, L_[1] + .03, .0), 1.5, .085, (.30, -.10, 0), 80, 4)     # both shoes in the puddle
    SPL.hit(at_(47.60), (KERB.x + .13, .99, .0), .55, .05, (1.1, -.2, .3), 40, 5); SPL.hit(at_(47.78), (-.60, 1.10, .0), .95, .075, (.55, -.25, 0), 70, 6); SPL.hit(at_(48), (OUT.x, OUT.y - .03, .0), .85, .12, (0, -.35, 0), 70, 7); SPL.hit(at_(48.23), (-1.50, 1.02, .0), .8, .07, (.6, -.2, 0), 50, 8)     # push, step, the pay, step
    # ---------- by the scooter ----------
    HL = (Matrix.Translation(SP) @ Euler((0, 0, SY)).to_matrix().to_4x4()).inverted() @ SEATH; LOW = V((.55, -.05, .69)); _, VUP, VDN = hop(0, .87, .80, BEAT)     # his place on the seat, seen from the scooter; deepest point of the crouch; speeds of the jump
    def paid(r):
        """31 to 38: sits on his scooter, the slap throws him back, he opens the pay, crouches and jumps off with both arms up, lands in his knees, takes a photo of his pay"""
        a, dn = (r - 31) * BEAT, (r - 34) * BEAT; T_, R_ = bike(r); MB = T_ @ Euler(R_).to_matrix().to_4x4(); sc = lambda x, y=0., z=0.: MB @ V((x, y, z)); rec = spring(a, 250, 1.5, .36); u = r - 33.   # rec = degrees his chest is thrown back
        if r < 33: hx = (MB @ HL + V((.0030 * rec, 0, 0))).lerp(LOW, ss((r - 32.36) / .36)); q_ = max(0., (r - 32.72) / .28); hx = LOW.lerp(V((.47, -.24, .87)), q_) - V((0, 0, .18 * (q_ - q_ * q_))) if q_ else hx
        elif u < 1: hx = V((mix(.47, LAND.x, u), mix(-.24, LAND.y, u), hop(u * BEAT, .87, .80, BEAT)[0]))
        else: hx = V((LAND.x + spring(dn, -.61, 1.4, .6), LAND.y + spring(dn, -.83, 1.4, .6), min(.872, settle(dn, .80, VDN, .872, 1.95, .52))))
        hx = tuple(hx); yaw = K(r, (32.7, SY), (33.1, PI + .75), (33.9, PI + .62), (34.45, PI + .30))
        ln = K(r, (31.0, 10.), (31.6, 5.), (32.36, 8.), (32.72, 31.), (33.0, 1., 'i'), (33.45, -12.), (33.85, -4.), (34.0, 5.), (34.6, 2.)) - (rec if r < 32.5 else 0.) + spring(dn, 300, 1.8, .55); nk = K(r, (31.0, 15.), (31.5, 21.), (32.3, 25.), (32.72, 2.), (33.0, -18.), (33.7, -24.), (34.0, -2.), (34.4, 8.)) + (spring(a, 330, 2.3, .36) if r < 32.5 else 0.) + spring(dn - .03, 200, 2.3, .5)   # the head comes after the chest
        q = P(lean=ln, nk=nk); ft = V((.52, -.42, 0)); fb = sc(.10, -.10, .30)
        if r < 33.0: q.update(legs2(hx, yaw, tuple(ft), tuple(fb), wide=1.))
        elif u < 1:
            g = legs2(hx, yaw, (LAND.x - .13, LAND.y - .05, 0), (LAND.x + .16, LAND.y + .05, 0)); w = ss((u - .62) / .38); j0 = legs2((.47, -.24, .87), PI + .75, tuple(ft), tuple(sco(.10, -.10, .30)), wide=1.); g.update(nroll=0., froll=0.); air_ = dict(nroll=K(u, (0, j0['nroll']), (.45, 0.)), froll=K(u, (0, j0['froll']), (.45, 0.)), nth=K(u, (0, j0['nth']), (.25, 16.), (.55, 40.), (1, 30.)), nkn=K(u, (0, j0['nkn']), (.25, 58.), (.55, 88.), (1, 40.)), fth=K(u, (0, j0['fth']), (.25, 4.), (.55, -14.), (1, -4.)), fkn=K(u, (0, j0['fkn']), (.25, 66.), (.55, 72.), (1, 30.))); q.update({k: mix(air_[k], g[k], w) for k in air_})
        else: q.update(legs2(hx, yaw, (LAND.x - .13, LAND.y - .05, 0), (LAND.x + .16, LAND.y + .05, 0)))
        J = h.pose(q, hx[:2], yaw, rz=hx[2]); ch = V(J['neck']).lerp(V(J['hip']), .30); F = V((math.cos(yaw), math.sin(yaw), 0)); hd = V(J['head'])
        # the envelope: its edge hits his chest, he takes it in both hands and opens it. From the jump on it hangs on his far hand
        e1 = V((ch.x - .325, ch.y - .22, ch.z - .11)); e2 = V((.31, -.25, 1.07 + .012 * math.sin(r * 5))); e = V(K(r, (31.0, tuple(e1)), (31.34, tuple(e1)), (31.74, tuple(e2)), (32.38, tuple(e2)), (32.72, tuple(e2 + V((-.10, -.04, -.13))))))
        rot = K(r, (31.0, (0., .10, -.20)), (31.34, (0., .04, -.20)), (31.74, (-.18, .04, .02))); op = max(0., spring(a, 11., 2.2, .3)) if r < 31.9 else 0. if r < 32 else settle((r - 32) * BEAT, 0., 14., 1., 2.4, .42); PE.put(e, rot, op); near, far_ = PE.at(.80, -.26, -.02), PE.at(-.42, -.30, -.01); bar_n, bar_f = sc(.44, .33, 1.0), sc(.44, -.33, 1.0)
        if bar_n.y > bar_f.y: bar_n, bar_f = bar_f, bar_n
        up_ = ss((r - 32.8) / .34); wig = .04 * math.sin((r - 33) * 9) * up_
        knee = V(hx) + V((-.24, -.15, .02)); nhp = K(r, (31.0, tuple(knee)), (31.30, tuple(knee)), (31.70, tuple(near)), (32.66, tuple(near)), (32.90, tuple(hd + V((-.43, -.16, -.10)))), (33.16, tuple(hd + V((-.30, -.10, .36 + wig)))), (33.8, tuple(hd + V((-.32, -.10, .32 - wig)))), (34.14, tuple(hd + V((-.05, -.24, -.42)))), (34.42, tuple(hd + V((-.175, -.235, -.03))), 'b'))
        fhp = K(r, (31.0, tuple(bar_f)), (31.22, tuple(bar_f)), (31.60, tuple(far_)), (32.66, tuple(far_)), (32.90, tuple(hd + V((-.40, .0, -.06)))), (33.16, tuple(hd + V((.27, .04, .33 - wig)))), (33.8, tuple(hd + V((.29, .04, .30 + wig)))), (34.12, tuple(hd + V((-.16, -.20, -.46)))), (34.44, (LAND.x - .47, LAND.y - .20, 1.13), 'b'))
        if r >= 32.7:
            J = h.pose(q, hx[:2], yaw, rz=hx[2], nh=nhp, fh=fhp); w = ss((r - 32.7) / .3); a_ = K(r, (32.7, (-.18, .04, .02)), (33.1, (-.05, .30, .10)), (33.8, (-.05, .22, .10)), (34.42, (-.10, .05, .12))); M_ = Euler(a_).to_matrix(); PE.put(mix(tuple(e), tuple(V(J['fh']) + V((0, -.004, .040)) + M_ @ V((-.02, .058, 0))), w), a_, op)
        J = h.pose(q, hx[:2], yaw, rz=hx[2], nh=nhp, fh=tuple(fhp)); on = r >= 34.2; vz = VUP - 9.81 * u * BEAT if 0 < u < 1 else 0.; WE.put(4, yaw, 0, at_(r), wind=(.15 * (0 < u < 1) - .05 * rec / 12, .2 * (0 < u < 1), -.24 * vz + .5 * max(0., 1 - abs(r - 34.12) / .25)))   # the ends of the bandage fly with the slap and the jump
        if on: hp = V(J['nh']); PH(hp + V((-.012, -.045, .075)), (0, .10, PI / 2 + .55)); fl_e.default_value = 60. if 34.47 <= r < 34.67 else .02; scr_e.default_value = 3.2; pl.location = hp + V((-.06, -.02, .08)); pl.data.color, pl.data.energy = ((1, .96, .88), 18.) if 34.47 <= r < 34.67 else ((.55, .75, 1), .6)
        else: PH((0, 0, -20)); pl.data.energy = 0
        HELD[:] = [('envelope', 'boss', 'n', PE.at(-.86, .50, .045))] if r < 31.3 else [('envelope', 'hero', 'n', PE.at(.80, -.26, -.02)), ('envelope', 'hero', 'f', PE.at(-.42, -.30, -.01))] if 31.72 <= r < 32.7 else [('envelope', 'hero', 'f', V(J['fh']))] if r >= 33.1 else []; HELD.extend([('phone', 'hero', 'n', V(J['nh']) + V((-.012, -.045, .075)))] if on else []); return J, on
    def foreman(r, chest):
        """slaps the pay on his chest, nods, throws his arms up with him, claps"""
        w = K(r, (31.0, 0.), (31.28, 0.), (31.8, 1.)); root = mix((-.40, .30), (-.53, .46), w); hz = K(r, (31.0, .80), (31.8, .868), (32.85, .84), (33.1, .872)); yaw = -.16; ln = K(r, (31.0, 19.), (31.28, 21.), (31.8, 2.), (32.9, 6.), (33.15, -8., 'o'), (34.2, -4.)) + spring((r - 31) * BEAT, 210, 1.5, .5); q = P(lean=ln, nk=K(r, (31, -6.), (31.8, 6.), (32.4, 12.), (33.1, -14.)), **legs2((*root, hz), yaw, (root[0] + .20 - .16 * w, root[1] - .06, 0), (root[0] - .24 + .10 * w, root[1] + .06, 0)))
        J = bo.pose(q, root, yaw, rz=hz); hd = V(J['head']); cl = .07 + .10 * abs(math.sin((r - 33.0) * PI)); push = V(chest)
        nh = K(r, (31.0, tuple(push)), (31.28, tuple(push)), (31.75, (root[0] + .26, root[1] - .22, 1.02)), (32.75, (root[0] + .26, root[1] - .22, 1.04)), (33.14, tuple(hd + V((-.05, -.30, .30)))), (33.7, tuple(hd + V((-.02, -.30, .30)))), (34.1, tuple(hd + V((.30, -.14 - cl, -.18)))))
        fh = K(r, (31.0, (root[0] - .10, root[1] + .20, .98)), (32.75, (root[0] + .16, root[1] + .18, .98)), (33.14, tuple(hd + V((.22, .16, .36)))), (33.7, tuple(hd + V((.22, .16, .34)))), (34.1, tuple(hd + V((.32, .02 + cl, -.18)))))
        return bo.pose(q, root, yaw, rz=hz, nh=nh, fh=fh)
    # ---------- on the kerb ----------
    BESIDE = (V((-.27, 1.325, .143)), (-.10, .0, .10))     # the pay stands next to him on the edge of the kerb
    def waits(r):
        """39 to 47: sits on the kerb and looks at one grey tick, the pay for her stands next to him. The sun goes, the lamp comes on, he feels the first drops, he stays"""
        hx = KERB; tap = max(0., math.sin((r - 38.9) * 2 * PI)) * K(r, (39.0, 1.), (39.9, 1.), (40.2, 0.)); lk = K(r, (40.35, 0.), (40.6, 1.), (40.9, 1.), (41.2, 0.)); ln = K(r, (39.0, 25.), (40., 28.), (41.2, 33.)) - 6 * lk; nk = K(r, (39.0, 10.), (40., 16.), (41.2, 22.)) - 44 * lk + 1.2 * math.sin(r * 2.1)
        q = P(lean=ln, nk=nk, nroll=-7., froll=7., **legs2(hx, KY, (hx.x + .11, 1.0, 0), (hx.x - .07, .985, 0))); q['ntoe'] = 24 * tap; g = V((hx.x - .03, .965, .585 + .010 * math.sin(r * 2.3))); PH(g, (.62, .06, PI - .10)); scr_e.default_value = 3.6; fl_e.default_value = .02; PE.put(*BESIDE, 1.)
        J = h.pose(q, hx[:2], KY, rz=hx.z, nh=tuple(g + V((.075, .004, -.050))), fh=tuple(g + V((-.075, .004, -.050)))); WE.put(4, KY, 0, at_(r), wet=K(r, (40.6, 0.), (43., .6), (46., 1.))); pl.location = g + V((0, .09, .07)); pl.data.color, pl.data.energy = (.55, .75, 1), K(r, (39.4, .4), (40.6, 2.4)); HELD[:] = [('phone', 'hero', 'n', g + V((.066, 0, -.05))), ('phone', 'hero', 'f', g + V((-.066, 0, -.05)))]; return J
    G0, KICK = 47.30, 47.47     # he starts to run; his far foot hits the pay
    N0, F0 = (KERB.x + .11, 1.0, 0.), (KERB.x - .07, .985, 0.); PE.throw(at_(KICK), *BESIDE, 1., {0: (-1.5, -1.1, 1.7), 2: (-.5, -1.9, 2.3), 4: (.5, -1.5, 2.7), 5: (-1.1, -2.4, 1.9), 7: (.9, -1.0, 2.0), 8: (.2, -2.6, 1.5)})
    def foot(r, S_):
        """one foot: stands on its place, then an arc to the next one. S_ = [(place)], then (lifts, lands, place, height of the arc)"""
        p = S_[0]
        for a_, b_, q, hi in S_[1:]:
            if r >= b_: p = q
            elif r > a_: w = (r - a_) / (b_ - a_); e = ss(w); return (mix(p[0], q[0], e), mix(p[1], q[1], e), mix(p[2], q[2], e) + hi * math.sin(PI * w) ** .8)
            else: break
        return p
    def runs(r):
        """47 to 50: he gets up in a turn, leans far in, pushes off, his foot sends the pay into the gutter. He does not look at it, he runs home to the left"""
        t = (r - G0) * BEAT; go = sprint(t, 8.6, 1.0, 7.5); yaw = K(r, (46.86, KY), (47.34, -PI + .06)); hx = V(K(r, (46.80, tuple(KERB)), (47.05, (.155, 1.33, .43)), (47.30, (.10, 1.17, .66), 'l'), (47.60, (.10, 1.13, .745)), (47.9, (.10, 1.10, .775)), (48.3, (.10, 1.08, .80)))) - V((go, 0, .040 * math.exp(-((r - 47.46) / .11) ** 2) + .05 * math.exp(-((r - 48.42) / .13) ** 2))); hx = tuple(hx)   # his left leg gives way each time it has to carry him
        q = P(lean=K(r, (46.80, 33.), (47.05, 47.), (47.32, 45.), (47.7, 37.), (48.4, 22.)), nk=K(r, (46.72, 22.), (46.92, -8., 'o'), (47.3, -30.), (47.8, -27.), (48.4, -16.)), nroll=-7. * (1 - ss((r - 46.8) / .4)), froll=7. * (1 - ss((r - 46.8) / .4)), nsh=K(r, (47.2, 20.), (47.62, 58.), (48.2, -58.)), nel=K(r, (47.2, 70.), (47.62, 88.), (48.2, 76.)), fsh=K(r, (47.2, 10.), (47.62, -62.), (48.2, 58.)), fel=K(r, (47.2, 60.), (47.62, 74.), (48.2, 90.)))
        q.update(legs2(hx, yaw, foot(r, [N0, (47.60, 48.23, (-1.52, 1.02, 0.), .40)]), foot(r, [F0, (47.29, 47.78, (-.60, 1.12, 0.), .20), (48.18, 48.72, (-2.7, 1.12, 0.), .4)])))
        J = h.pose(q, hx[:2], yaw, rz=hx[2]); hd = V(J['head']); g0 = V((KERB.x - .03, .965, .585)); g = V(K(r, (46.86, tuple(g0)), (47.24, tuple(hd + V((-.20, -.24, -.40))))))
        J = freehand(h, (q, hx[:2], yaw, dict(rz=hx[2])), K(r, (47.22, 0.), (47.58, 1.)), tuple(g + V((.075, .004, -.05))), tuple(g + V((-.075, .004, -.05)))); WE.put(4, yaw, 0, at_(r), wind=(min(1.3, .2 * max(0., 8.6 * t)), 0, .05), wet=1.); hn = V(J['nh']); k = K(r, (47.14, 0.), (47.45, 1.)); PH(mix(tuple(g), tuple(hn + V((-.03, -.045, .05))), k), (mix(.62, .1, k), .06, mix(PI - .10, PI - .9, k))); scr_e.default_value = 3.6; HELD[:] = [('phone', 'hero', 'n', mix(tuple(g + V((.066, 0, -.05))), tuple(hn + V((-.03, -.045, .05))), k))]; pl.data.energy = 2.2 * (1 - k) + .5; pl.location = g + V((0, .09, .07)) if k < .5 else hn + V((0, -.09, .05))
        # the pay: hit, half a turn in the air, lands on its lower edge on beat 48, topples back against the kerb stone
        T_ = (48 - KICK) * BEAT; b_ = max(0., min(T_, (r - KICK) * BEAT)); f = b_ / T_; p0, a0 = BESIDE; l_ = (r - 48) * BEAT; top_ = max(0., min(1., l_ / .17)) ** 2
        PE.put((mix(p0.x, OUT.x, f), mix(p0.y, OUT.y, f), hop(b_, p0.z, OUT.z, T_)[0]), (mix(mix(a0[0], -.42, f), -.79, top_) + abs(spring(l_ - .17, .9, 3.2, .3)), mix(a0[1], .04, f) + .42 * math.sin(PI * f), mix(a0[2], -.13, f) + .5 * math.sin(PI * f)), 1., at_(r)); return J
    def upd(t, a):
        r = beat(t); tick(a + 3); PE.soak(K(r, (47.95, 0.), (48.5, .45, 'o'), (50., 1.))); d = day(r); ra = rain(r); on = lamp_on(r); RA.default_value = ra; out = {}
        # the evening
        g = max(0., 1 - d); el = mix(3., 17., ss(g)) * D; az = 212 * D; sd = V((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); SU.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); su.energy = 6.5 * g ** .8; su.color = mix((1, .26, .10), (1, .58, .26), g); S_w = bpy.context.scene.world.node_tree.nodes['Background']; S_w.inputs[0].default_value = (*between(r, (.40, .40, .62), (.17, .19, .36), (.05, .07, .13)), 1); S_w.inputs[1].default_value = between(r, .48, .52, .30)
        lo, mid, hi, cl, e = between(r, SKY['gold'], SKY['dusk'], SKY['night']); SK.put(lo, mid, hi, cl, e, .8, r * .25 + 1.6 * d); L1.data.energy, L2.data.energy, GL.default_value = 760 * on, 420 * on, GL0 * on + .03; [setattr(s_, 'default_value', b_ * between(r, .42, .80, 1.)) for s_, b_ in WIN]
        fil.data.energy = between(r, 26., 60., 0.); fil.data.color = between(r, (.78, .80, 1), (.60, .70, 1), (.6, .7, 1)); n_ = max(0., d - 1); back.data.energy, key.data.energy = 900 * n_, 330 * n_
        A_ = r < SWAP; LA = []
        if A_:
            cm = (Sp(r, (31., (.10, -4.6, 1.25)), (31.35, (.16, -4.5, 1.27)), (31.9, (.12, -4.2, 1.30)), (32.55, (.10, -4.1, 1.30)), (33.25, (-.06, -3.85, .42)), (34.0, (-.06, -3.75, .50)), (34.6, (-.10, -3.6, 1.08)), (35.2, (-.08, -3.5, 1.15))), Sp(r, (31., (.12, 0, .97)), (31.35, (.18, 0, 1.03)), (31.9, (.24, 0, 1.17)), (32.55, (.26, 0, 1.20)), (33.25, (.13, -.3, 1.46)), (33.6, (.11, -.35, 1.44)), (34.0, (.02, -.5, 1.04)), (34.6, (-.12, -.6, 1.15)), (35.2, (-.13, -.6, 1.17))), Sp(r, (31., 40.), (31.35, 36.), (31.9, 26.), (32.55, 24.5), (33.25, 46.), (34.0, 45.), (34.6, 36.), (35.2, 35.))); look(cam, *(PCAM if PHOTOCAM else cm)); bpy.context.view_layer.update()   # the camera first: his plasters and the ends of the bandage turn towards it
            T_, R_ = bike(r); ride_(tuple(T_.translation), R_); ride_.lamp.default_value = 2.; J, cam_on = paid(r); BJ = foreman(r, PE.at(-.86, .50, .045)); figs = dict(hero=h, boss=bo.f)
        else:
            cm = (Sp(r, (38.5, (-.05, -2.35, .78)), (41.3, (-.02, -2.15, .74)), (46.7, (.02, -2.10, .60)), (47.2, (-.02, -2.12, .60)), (47.9, (-.24, -2.10, .60)), (48.5, (-.34, -2.05, .60)), (50., (-.38, -1.88, .70))), Sp(r, (38.5, (.10, 1.2, .72)), (41.3, (.10, 1.2, .68)), (46.7, (.06, 1.2, .72)), (47.2, (-.02, 1.2, .72)), (47.9, (-.44, 1.2, .64)), (48.6, (-.42, 1.15, .42)), (50., (-.41, 1.05, .20))), Sp(r, (38.5, 40.), (41.3, 37.), (46.7, 41.), (47.8, 41.), (48.6, 35.), (50., 25.))); look(cam, *cm); bpy.context.view_layer.update()
            ride_((0, 0, -20)); figs = dict(hero=h); bo.pose(P(), (30, 30), 0.); J = waits(r) if r < 46.72 else runs(r)
        # what the air does
        if g > .02: LA.append(source(V((.3, 0, .8)) + sd * 9, (1, .56, .24), 5. * g, to=(.3, 0, .8), ang=70, reach=22, core=2.))
        if on: LA += [source(P1 - V((0, 0, .1)), (1, .66, .36), .9 * min(1, d), to=(P1.x, P1.y - .6, 0), ang=120, reach=6), source(P2, (1, .66, .36), .4 * min(1, d), reach=5)]
        if n_ > .05: LA.append(source((-1.9, 4.4, 3.3), COOL_, .10 * n_, to=(.0, 1.1, .5), ang=50, reach=8))
        body = capsules(J); pre, post = [MI.grab], [lambda p: MI.paint(p, t, LA, body)]
        if ra > .02:
            W3 = [(P1, (1, .72, .42), 2.6 * on), (P2, (1, .72, .42), 1.6 * on), (V((0, 4.6, 1.2)), (1, .6, .3), 2.0), (V((.0, -.6, 1.6)), (.42, .52, .72), .30)]; sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=int(3000 * ra), box=(-4.5, 4.5, -2.2, 5), top=6.5); bodies = [(J['head'], .16), (J['ns'], .08), (J['fs'], .08), (PE.at(0, .5), .12)]; pre = [sm.depth] + pre; post.append(lambda p: sm.paint(p, a + 3, cm[0], bodies, speed=1.))
        if SPL.on(t): gold = V((1., .90, .76)) * .95; pre = [SPL.depth] + pre; post.append(lambda p: SPL.paint(p, t, (lambda q: gold) if A_ else (lambda q: sm.lit(q) * 1.6 + V((.16, .18, .22)))))
        if r < 32: post.append(lambda p: animefx.burst_lines(p, animefx.proj(PE.at(0, .5)), .55 * math.exp(-(t - at_(31)) * 16), 3, (255, 236, 200), 60, .30))
        sh = kick(t, [at_(31)], .022, 15, 10) + kick(t, [at_(34)], .016, 13, 9) + .0028 * math.sin(t * 7.3) + .0018 * math.sin(t * 12.7 + 1)
        cp = [('CHAT', CA, t)] if CA.show[0] <= t < CA.show[1] else [('CHAT', CB, t)] if CB.show[0] <= t < CB.show[1] else []
        fl = .20 * math.exp(-(t - at_(34.47)) * 14) if t >= at_(34.47) and A_ else 0.
        out = dict(cam=cm, shake=sh, travel=1, sub=0 if A_ else 1, caps=cp, figs={} if cp and (CA if t < CA.show[1] else CB).show[0] + .15 < t else figs, held=[] if cp and (CA if t < CA.show[1] else CB).show[0] + .15 < t else list(HELD), flash=fl, air=dict(focus=5.4 if A_ else 4.6, blur=1.6, top=between(r, 1., .92, .85), sat=between(r, 1.20, 1.10, 1.10), gain=between(r, 1.38, 1.26, 1.36), halos=[(P1, .30, (1, .74, .44), .40 * on * min(1, d))] if on else []), pre=pre, post=post)
        for C_ in (CA, CB): out['soft'] = out.get('soft') or C_.show[0] + .42 <= t < C_.show[1] - .24   # only a dim blur is left of the street then
        if PHOTOCAM: bo.pose(P(), (30, 30), 0.); out.update(cam=PCAM, caps=[], flash=0., shake=0., figs=dict(hero=h)); PH((0, 0, -20)); fl_e.default_value = 0.; pl.data.energy = 0.; [setattr(o, 'hide_render', True) for o in [h.hand['n'], h.head] + h.neck.t + h.arm['n'].t + h.slv['n'].t + [q[0] for q in WE.head] + WE.band + [WE.knot, WE.wrist] + [q.o for q in WE.tail] + WE.wrap + WE.wb]
        return out
    return upd
