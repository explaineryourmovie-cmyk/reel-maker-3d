"""DAD CALLING, inside his head: the hit sends him down, and real flashbacks come up around him, one full-screen memory at a time, each one burns away into the next (flash.py). The last one is the kiss with her NO.: his fist goes through it on beat 63.75: one memory, one hit, it breaks like a mirror.
fall: ONE shot. He falls backwards in slow motion through the memories, the camera falls with him, he catches himself just above the floor (62.7), turns to the memory, winds up in the hush, hits on frame 50.   burst: from the other side, his glove comes through the burning glass at us.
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
# ---------- one long fall, the catch, the punch ----------
def C(q, *k):
    """smooth curve through all the keys (no stop at a key, so slow motion never stutters)"""
    X = [a for a, _ in k]; Y = [b for _, b in k]; n = len(k); q = max(X[0], min(X[-1], q)); i = max(0, min(n - 2, sum(x <= q for x in X) - 1)); sl = [(Y[j + 1] - Y[j]) / (X[j + 1] - X[j]) for j in range(n - 1)]
    tg = [0.] + [0. if sl[j - 1] * sl[j] <= 0 else 2 * sl[j - 1] * sl[j] / (sl[j - 1] + sl[j]) for j in range(1, n - 1)] + [0.]; h = X[i + 1] - X[i]; u = (q - X[i]) / h; return Y[i] * (2 * u ** 3 - 3 * u * u + 1) + h * tg[i] * (u ** 3 - 2 * u * u + u) + Y[i + 1] * (3 * u * u - 2 * u ** 3) + h * tg[i + 1] * (u ** 3 - u * u)
def s_fall(c, cam):
    world((.10, .06, .05), .15); h, G_ = boxer(c); rbox((0, 0, -.05), (16, 16, .1), gloss('burntfl', (.05, .03, .028), .30), c, idx=20, r=0)
    top = light('AREA', (0, 0, 0), (0, 0, -1), 150, (1, 1, 1), 1.5, c); fil = light('AREA', (0, 0, 0), (0, 0, -1), 60, (1, 1, 1), 1.7, c); low = light('AREA', (0, 0, 0), (0, 0, -1), 60, (1, 1, 1), 1.2, c); [(setattr(q, 'visible_camera', False), setattr(q, 'visible_glossy', False)) for q in (top, fil, low)]
    COL = ((60.4, (1, .80, .54)), (61.6, (1, .80, .54)), (61.95, (1, .34, .20)), (62.4, (1, .34, .20)), (62.75, (1, .68, .40)), (64., (1, .68, .40)))
    def upd(t, a):
        q = QQ(t); L_ = K(q, (62.95, 0.), (63.42, 1.)); X = K(q, (HIT - .17, 0.), (HIT - .01, 1.)); fi = int(round((q - HIT) * BEAT * 30)); w = math.sin(q * 2.6)
        hz = C(q, (60.4, 2.74), (61.2, 2.34), (61.9, 1.72), (62.35, 1.08), (62.72, .43), (62.88, .40), (63.2, .66), (63.45, .77)) + .05 * X; x = C(q, (60.4, .40), (61.1, .10), (61.9, -.17), (62.72, -.17), (63.3, .22), (63.45, .28)) + .06 * X; y = -1.20 - .10 * L_ + .52 * X
        lean = C(q, (60.4, -28), (61.0, -56), (61.7, -80), (62.2, -84), (62.72, -56), (62.88, -46), (63.25, -2), (63.45, -8)) + 24 * X; yaw = C(q, (60.4, PI), (62.62, PI), (63.12, PI / 2 + .002), (64, PI / 2 + .002))
        air = dict(nth=C(q, (60.4, 34), (61.2, 78), (62.0, 106), (62.7, 84)) + 3 * w, nkn=C(q, (60.4, 26), (61.3, 48), (62.7, 60)) + 4 * w, fth=C(q, (60.4, 4), (61.2, 44), (62.0, 76), (62.7, 60)) - 4 * w, fkn=C(q, (60.4, 40), (61.3, 66), (62.7, 74)) - 4 * w)
        pl = legs((0, hz), (C(q, (62.4, .52), (63.0, .36), (63.4, .30)), 0.), (C(q, (62.4, -.20), (63.0, -.30), (63.4, -.36)), 0.), 0., 1.); wf, wn = K(q, (62.28, 0.), (62.68, 1.)), K(q, (62.42, 0.), (62.80, 1.)); lg = {k: air[k] + (pl[k] - air[k]) * (wn if k[0] == 'n' else wf) for k in air}
        f = V((math.cos(yaw), math.sin(yaw), 0)); s = V((math.sin(yaw), -math.cos(yaw), 0)); nk = V((x, y, hz)) + f * math.sin(lean * D) * .52 + V((0, 0, math.cos(lean * D) * .52)); R3 = lambda *k: f * C(q, *[(a_, b_[0]) for a_, b_ in k]) + s * C(q, *[(a_, b_[1]) for a_, b_ in k]) + V((0, 0, C(q, *[(a_, b_[2]) for a_, b_ in k])))
        nh = nk + R3((60.4, (.30, -.16, .22)), (61.1, (.32, -.20, .40)), (62.2, (.20, -.20, .48)), (62.72, (.34, -.18, .26)), (63.1, (.30, -.10, .04)), (63.45, (.34, -.02, .06))) + V((.02 * w, 0, 0)); fh = nk + R3((60.4, (.12, .20, .34)), (61.1, (.02, .22, .50)), (62.2, (-.10, .24, .48)), (62.45, (-.26, .28, .10)), (62.72, (-.20, .22, -.52)), (62.88, (-.18, .22, -.52)), (63.12, (-.12, .30, -.26)), (63.45, (-.30, .34, -.06))); fh = fh.lerp(V((.0, -.13, 1.66)), X)
        J = h.pose(P(lean=lean, nk=C(q, (60.4, -20), (61.2, -26), (62.2, -10), (62.8, 26), (63.3, 0)) + 4 * X, tw=46 * L_ * (1 - X) - 46 * X, **lg), (x, y), yaw, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=0); gear(G_, J); h.cut(J, yaw, .3 + (q - 60) * BEAT)
        i = max(k for k in range(len(COL)) if COL[k][0] <= q); a0, b0 = COL[i], COL[min(i + 1, len(COL) - 1)]; u = 0 if a0 is b0 else (q - a0[0]) / (b0[0] - a0[0]); col = [.25 + .75 * (p_ + (r_ - p_) * u) for p_, r_ in zip(a0[1], b0[1])]; dim = 1 - .35 * K(q, (63.0, 0.), (63.3, 1.))
        for L, p, e in ((top, (-.6, .6, hz + 2.0), 190), (fil, (1.1, -3.6, hz + 1.1), 62), (low, (-1.5, -.9, hz + .1), 60)): L.location = p; L.rotation_euler = (V((x + .1, y, hz + .2)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); L.data.color = col; L.data.energy = e * dim
        cz = C(q, (60.4, 3.06), (61.2, 2.78), (61.9, 2.20), (62.35, 1.62), (62.72, 1.10), (62.9, 1.06), (63.25, 1.46), (63.5, 1.62)); cy = C(q, (60.4, -5.35), (62.3, -5.0), (62.9, -4.55), (63.45, -3.75)) + .30 * X; P0 = V(J['fh']) + V((0, .10, 0)); post, pre = [], [behind(min(q, HIT))]
        if fi >= 0:
            pre.append(keepz)
            if fi < 2: post.append(lambda p: manga2(p, proj(P0), 60., seed=31 + fi, flip=fi % 2, rad=.12 + .16 * fi))
            else:
                def glass(p):   # the cracks run over the memory, he stands in front of it
                    import numpy as np
                    A = Image.open(p).convert('RGB').copy(); un = 1 / (2 * 3.2 * math.tan(23 * D) * .5625); s_ = (fi - 1) / 30.; shatter.crack(p, proj(P0), un, s_ + .05, 1.3 + 1.7 * (fi - 2), .5 + .25 * (fi - 2), hits=((0, 60, 1.3),))
                    z = np.load(p + '.far.npy'); m = Image.fromarray(((z < 4.6) * 255).astype(np.uint8)).resize(A.size, Image.BILINEAR); B = Image.open(p).convert('RGB'); k = (.95, .62, .34)[min(2, fi - 2)]; W, H = B.size; px, py = proj(P0); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d_ = np.hypot(xx / W - px, (yy / H - py) * H / W); ring_ = np.exp(-((d_ - .22 - .30 * (fi - 2)) / .06) ** 2) * .55 + np.exp(-d_ / .16)   # the blow lights the fire up again, a hot ring runs outwards
                    B = Image.fromarray(np.clip(np.asarray(B, np.float32) * (1 + .5 * k) + (ring_ * k)[..., None] * np.array((255, 150, 60.)), 0, 255).astype(np.uint8)); B.paste(A, (0, 0), m); B.save(p)
                post.append(glass)
            post.append(lambda p: smack(p, fi * .066 + .07, proj(P0), 1.1))
        else: post.append(front(q, 90))
        shk = kick(t, [HF / 30], .085, 18, 8) + kick(t, [((62.70 - 24) * BEAT - 556 / 30)], .03, 18, 10)
        return dict(cam=((.0 - .06 * L_, cy, cz), (.02, 0, cz + .10 * K(q, (62.8, 0.), (63.4, 1.))), 44.), roll=C(q, (60.4, 5), (61.6, 0), (62.6, -4), (63.45, -3), (64, -3)) + 7 * X, caps=[], shake=shk, sub=0, air=dict(halos=[], focus=60, blur=0., top=.35, sat=1.05, gain=1.04), pre=pre, post=post, figs=dict(hero=h), travel=1)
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
        dr = .16 * (1 - math.exp(-j / 3)) + .10 * u; y, x, hz = -.62 + dr, .34, .80; o_ = V((x, y, hz)); J = h.pose(P(lean=24 + 5 * u, nk=-14, tw=-46 - 8 * u, **legs((y, hz), (y - .36, 0.), (y + .30, 0.), 0., 1.0)), (x, y), PI / 2 + .002, rz=hz, fh=(HX, .06 + dr * 1.25, HZ), nh=tuple(o_ + V((-.16, .14, .50))), breath=0); gear(G_, J); h.cut(J, PI / 2)
        lo = (-.60 + .42 * u, 2.50 - .62 * u, 1.32 + .06 * u); return dict(cam=(lo, (.12, -.2, 1.64), 47. - 3 * u), roll=5 - 7 * u, caps=[], shake=kick(t, [BF / 30], .06, 18, 8), sub=2, air=dict(halos=[], focus=60, blur=0., top=.75, sat=1.06, gain=1.08), pre=[], post=([lambda p: smack(p, j * .066 + .05, proj(V(J['fh'])), 1.)] if j < 6 else []) + [lambda p: FL.embers(p, 61.5 + j * .035, 110, False)], figs=dict(hero=h))
    return upd
R = Reel(__file__, {'fall': s_fall, 'burst': s_burst}, max_smear=.0)
if __name__ == '__main__': R.main()
