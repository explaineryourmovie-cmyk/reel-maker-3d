"""DAD CALLING, inside his head: the hit sends him down, and real flashbacks come up around him, one full-screen memory at a time, each one burns away into the next (flash.py). The last one, the kiss with her NO., holds its breath, he comes up in front of it and his fist goes through it on beat 63.75: one memory, one hit, it breaks like a mirror.
fall: he sinks through the memories, slow, and drops out of the picture.   wall: he rises from below, wind-up in the hush, hit on frame 50.   burst: from the other side, his glove comes through the burning glass at us.
Q = song beat like in dad-calling-end, frame 0 here = frame 556 there. join.py burns the ring away into the first memory."""
import sys, os
os.environ['ZFULL'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../dad-calling-end'))
from common import *
from hitfx import *
from animefx import *
import shatter, flash
from bloodkit import Cut
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
QQ = lambda t: 24 + (556 / 30 + t) / BEAT
HIT = 63.75; HF = 50; BF = 55; N = 84; FL = flash.Flash(HERE)
def behind(q): return lambda p: FL.paint(p, q)
def front(q, n=70): return lambda p: FL.embers(p, q, n)
def boxer(c):
    h = Actor('hero', c, **HEROK); G_ = {k: Glove(c, RED_GLOVE, 'glR') for k in 'nf'}; [setattr(h.hand[k], 'hide_render', True) for k in 'nf']; ct = Cut(c, gloss('bloodw', (.42, .006, .012), .08, .02)); h.cut = lambda J, yaw, t=5.: ct(J['head'], J['neck'], yaw, t); return h, G_
def gear(G_, J): [G_[k].put(J[k + 'h'], J[k + 'e'], side=(0, -1 if k == 'n' else 1, .3)) for k in 'nf']
# ---------- sinking through them ----------
def s_fall(c, cam):
    world((.10, .06, .05), .16); h, G_ = boxer(c)
    key = light('AREA', (-.5, 1.5, 3.1), (0, 0, 1.0), 170, (1, .66, .36), 1.6, c); fil = light('AREA', (1.4, -3.0, 2.4), (0, 0, .9), 46, (1, .74, .56), 1.6, c); rim = light('AREA', (1.8, 1.4, .2), (0, 0, .8), 90, (1, .42, .16), 1.2, c); [(setattr(q, 'visible_camera', False), setattr(q, 'visible_glossy', False)) for q in (key, fil, rim)]
    def upd(t, a):
        q = QQ(t); u = (q - 60.5) / 1.9; z = 1.02 - .62 * u - 3.4 * max(0, u - .30) ** 2; lean = -58 - 30 * u; x = .02 + .05 * u; sa = math.sin(lean * D); ca = math.cos(lean * D); nk = V((x - sa * .52, 0, z + ca * .52)); w = .05 * math.sin(q * 3)
        J = h.pose(P(lean=lean, nk=-16 + 14 * u, nth=58 + 16 * u + 5 * math.sin(q * 2.2), nkn=40, fth=26 + 18 * u, fkn=58 - 8 * math.sin(q * 2.2)), (x, 0), PI, rz=z, nh=tuple(nk + V((-.36 + w, -.22, .42 + .06 * u))), fh=tuple(nk + V((.06 - w, .22, .52))), breath=0); gear(G_, J); h.cut(J, PI, .3 + (q - 60) * BEAT)
        return dict(cam=((.05 * u, -4.7, 1.5), (.05 * u, 0, 1.5), 40.), roll=2 - 3 * u, caps=[], shake=0, sub=0, air=dict(halos=[], focus=60, blur=0., top=.35, sat=1.05, gain=1.04), pre=[behind(q)], post=[front(q)], figs=dict(hero=h), travel=1)
    return upd
# ---------- the last one, one punch ----------
def s_wall(c, cam):
    world((.10, .06, .05), .14); h, G_ = boxer(c)
    key = light('SPOT', (1.9, -3.4, 4.2), (.35, -.8, 1.3), 330, (1, .88, .74), .1, c, 50, .5); fr = light('AREA', (-.2, .2, 1.9), (.35, -1.2, 1.4), 95, (1, .52, .22), 2.0, c); fr.visible_camera = fr.visible_glossy = False
    def upd(t, a):
        q = QQ(t); L_ = K(q, (62.95, 0.), (63.45, 1.)); X = K(q, (HIT - .17, 0.), (HIT - .01, 1.)); up = 1 - (1 - max(0., min(1., (q - 62.55) / .62))) ** 2.4; y = -1.18 - .12 * L_ + .54 * X; x = .33 - .02 * X; hz = .84 - .05 * L_ + .05 * X - 1.75 * (1 - up)
        o = V((x, y, hz)); lean = 16 - 10 * up - 13 * L_ * (1 - X) + 20 * X; n0 = o + V((.20 + .20 * L_, -.16 - .30 * L_, .50 + .08 * L_)); FI = V((.0, -.13, 1.66)); nh = n0.lerp(FI, X); fh = o + V((-.14, .30 - .22 * X, .62 - .12 * X))
        J = h.pose(P(lean=lean, nk=-6 + 4 * X + 16 * (1 - up), tw=(-46 * L_) * (1 - X) + 46 * X, nth=-14 - 8 * X, nkn=16, fth=24 + 6 * X, fkn=30), (x, y), PI / 2 + .002, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=0); gear(G_, J); h.cut(J, PI / 2)
        fi = int(round((q - HIT) * BEAT * 30)); P0 = V(J['nh']) + V((0, .10, 0)); push = .35 * L_ + .30 * X; post, pre = [], [behind(min(q, HIT))]
        if fi >= 0:
            pre.append(keepz)
            if fi < 2: post.append(lambda p: manga2(p, proj(P0), 60., seed=31 + fi, flip=fi % 2, rad=.12 + .16 * fi))
            else:
                def glass(p):   # the cracks run over the memory, he stands in front of it
                    import numpy as np
                    A = Image.open(p).convert('RGB').copy(); un = 1 / (2 * 3.2 * math.tan(23 * D) * .5625); s_ = (fi - 1) / 30.; shatter.crack(p, proj(P0), un, s_ + .05, 1.3 + 1.7 * (fi - 2), .5 + .25 * (fi - 2), hits=((0, 60, 1.3),))
                    z = np.load(p + '.far.npy'); m = Image.fromarray(((z < 40) * 255).astype(np.uint8)).resize(A.size, Image.BILINEAR); B = Image.open(p).convert('RGB'); k = (.95, .62, .34)[min(2, fi - 2)]; W, H = B.size; px, py = proj(P0); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d_ = np.hypot(xx / W - px, (yy / H - py) * H / W); ring_ = np.exp(-((d_ - .22 - .30 * (fi - 2)) / .06) ** 2) * .55 + np.exp(-d_ / .16)   # the blow lights the fire up again, a hot ring runs outwards
                    B = Image.fromarray(np.clip(np.asarray(B, np.float32) * (1 + .5 * k) + (ring_ * k)[..., None] * np.array((255, 150, 60.)), 0, 255).astype(np.uint8)); B.paste(A, (0, 0), m); B.save(p)
                post.append(glass)
            post.append(lambda p: smack(p, fi * .066 + .07, proj(P0), 1.1))
        else: post.append(front(q))
        shk = kick(t, [HF / 30], .085, 18, 8)
        return dict(cam=((-.10, -4.05 + push, 1.62), (.0, 0, 1.72), 46. - 2 * push), roll=-3 * L_ + 6 * X, caps=[], shake=shk, sub=1, air=dict(halos=[], focus=60, blur=0., top=.4, sat=1.05, gain=1.04), pre=pre, post=post, figs=dict(hero=h))
    return upd
def smack(path, q, pt, k):
    """edges of the frame pulled out of the contact point, thin light streaks (same as in ring.py)"""
    import numpy as np
    from PIL import ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H_ = im.size; x, y = pt[0] * W, pt[1] * H_; e = math.exp(-q * 7) * k; a = np.asarray(im, np.float32); n = max(4, int(W * .034 * e) + 4); acc = np.zeros_like(a)
    for i in range(n): z = 1 + .11 * e * i / n; acc += np.asarray(im.transform((W, H_), Image.AFFINE, (1 / z, 0, x - x / z, 0, 1 / z, y - y / z), Image.BILINEAR), np.float32)
    yy, xx = np.mgrid[0:H_, 0:W]; m = np.clip((np.hypot(xx - x, yy - y) / W - .16) / .28, 0, 1)[..., None]; Image.fromarray(np.clip(a * (1 - m) + acc / n * m, 0, 255).astype(np.uint8)).save(path)
# ---------- from the other side: his glove comes through the glass at us, every piece still carries its memory ----------
def s_burst(c, cam):
    world((.05, .07, .14), .10); S.cycles.sample_clamp_indirect = 3; HX, HZ = .02, 1.70; WW, WH, ZB = 2.256, 3.998, -.039; rn = random.Random(12)
    big = FL.full(HIT, 1080, 1914); big = big.point([min(255, int(v_ * 1.10)) for v_ in range(256)] * 3)
    pm = picture('wallpic', big, .10, .52, .6); eg = gloss('glassedge', (1, .52, .20), .10, 1.3); SH = []; T = .007
    for R, Pp in shatter.cells(4):
        mx, my = sum(p[0] for p in Pp) / len(Pp), sum(p[1] for p in Pp) / len(Pp); X, Z = HX + mx, HZ - my
        if abs(X) > WW / 2 or not ZB < Z < ZB + WH or len(Pp) < 3 or R < .02: continue
        n = len(Pp); vs = [(p[0] - mx, T / 2, my - p[1]) for p in Pp] + [(p[0] - mx, -T / 2, my - p[1]) for p in Pp]; me = bpy.data.meshes.new('shard'); me.from_pydata(vs, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        me.materials.append(pm); me.materials.append(eg); U = me.uv_layers.new()
        for f in me.polygons:
            f.material_index = 0 if f.index < 2 else 1
            for l in f.loop_indices: p = Pp[me.loops[l].vertex_index % n]; U.data[l].uv = (1 - (HX + p[0] + WW / 2) / WW, (HZ - p[1] - ZB) / WH)   # turned round, so NO. can still be read from this side
        o = bpy.data.objects.new('shard', me); o.pass_index = 999; c.objects.link(o); v = [rn.uniform(-1, 1) for _ in range(6)]; SH.append((o, X, Z, mx, -my, max(R, .03), v))
    BIT = bpy.data.meshes.new('bit'); BIT.from_pydata([(-1, 0, -.6), (1, .3, -.8), (.3, -.3, 1), (-.4, .8, .1)], [], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]); dm = []
    for i in range(120): o = new(BIT, eg, c, 999); a = rn.uniform(0, 2 * PI); k = rn.random() ** .5; dm.append((o, a, k, [rn.uniform(-1, 1) for _ in range(4)], rn.uniform(.003, .012)))
    bg = Image.open(os.path.join(HERE, 'ringbg.jpg')).convert('RGB'); card(c, (.55, -7.5, 2.55), 6.7, 6.7 * bg.height / bg.width, picture('ringbg', bg, 1., .8), rot=(0, 0, PI), idx=999)
    h, G_ = boxer(c); key = light('SPOT', (-1.6, 2.2, 3.6), (.3, -.6, 1.6), 330, (1, .93, .84), .12, c, 50, .5); rim = light('SPOT', (1.6, -3.2, 4.0), (.2, -.5, 1.6), 900, (1, .90, .74), .1, c, 48, .4); rim2 = light('SPOT', (-1.9, -2.8, 3.0), (.2, -.5, 1.5), 420, (.45, .62, 1), .1, c, 50, .4)
    TAU = [0.]; [TAU.append(TAU[-1] + d_) for d_ in [.030, .034, .024] + [.0062] * 15 + [.008, .010, .013, .017, .022, .028, .034, .040, .046, .050, .052, .054, .056]]
    def upd(t, a):
        j = max(0., t * 30 - BF); i = min(int(j), len(TAU) - 2); T_ = TAU[i] + (TAU[i + 1] - TAU[i]) * (j - i) + .022; u = min(1., j / 28)
        for o, X, Z, dx, dz, R, v in SH:
            pw = (.42 if v[4] > .45 else 1.) / (.32 + 1.25 * R); s_ = max(0., T_ - .012 * R); vy = (2.5 + 1.3 * v[0]) * pw; vr = (1.0 + .5 * v[1]) * pw; p = V((X + (dx / R * vr + .22 * v[2]) * s_, vy * s_, Z + (dz / R * vr + .22 * v[3]) * s_ - 2.2 * s_ * s_)); ax = V((v[2], .5 * v[5], v[3])); ax = ax.normalized() if ax.length > .05 else V((1, 0, 0))
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(7.5 * s_ * pw * (.4 + abs(v[4])) * .75, 4, ax)
        for o, a_, k, v, z in dm: sp = 5.2 * (.35 + k); o.matrix_world = Matrix.Translation(V((HX + math.cos(a_) * k * 1.5 * T_ * 3.2, (.8 + 2.2 * v[0] ** 2) * T_ * 2.6, HZ + math.sin(a_) * k * 1.5 * T_ * 3.2 - 2.2 * T_ * T_))) @ Matrix.Rotation(v[1] * 9 * T_ + v[2], 4, 'X') @ Matrix.Diagonal((z, z * .35, z * (1 + abs(v[3])), 1))
        dr = .16 * (1 - math.exp(-j / 3)) + .10 * u; y, x, hz = -.62 + dr, .34, .80; o_ = V((x, y, hz)); J = h.pose(P(lean=24 + 5 * u, nk=-14, tw=46 + 8 * u, **legs((y, hz), (y - .36, 0.), (y + .30, 0.), 0., 1.0)), (x, y), PI / 2 + .002, rz=hz, nh=(HX, .06 + dr * 1.25, HZ), fh=tuple(o_ + V((-.14, .06, .52))), breath=0); gear(G_, J); h.cut(J, PI / 2)
        lo = (-.60 + .42 * u, 2.50 - .62 * u, 1.32 + .06 * u); return dict(cam=(lo, (.12, -.2, 1.64), 47. - 3 * u), roll=5 - 7 * u, caps=[], shake=kick(t, [BF / 30], .06, 18, 8), sub=2, air=dict(halos=[], focus=60, blur=0., top=.75, sat=1.06, gain=1.08), pre=[], post=([lambda p: smack(p, j * .066 + .05, proj(V(J['nh'])), 1.)] if j < 6 else []) + [lambda p: FL.embers(p, 61.5 + j * .035, 110, False)], figs=dict(hero=h))
    return upd
R = Reel(__file__, {'fall': s_fall, 'wall': s_wall, 'burst': s_burst}, max_smear=.0)
if __name__ == '__main__': R.main()
