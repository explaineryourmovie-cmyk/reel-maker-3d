"""DAD CALLING, inside his head: he is hit and falls, and the four memories rush past him like tall mirrors, one on every half beat. Then they stand together as one wall and he punches through all of them on beat 63.75.
fall: he falls down a dark shaft, camera with him, a new mirror slams in behind him on 61, 61.5, 62, 62.5.   wall: from behind him, wind-up from 63, hit on frame 42 (two flipped frames, then cracks over all four).
Q = song beat like in dad-calling-end. python join.py lays it over the finished part and lets the glass splash away from the ring."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../dad-calling-end'))
from common import *
from hitfx import *
from animefx import *
import shatter
from bloodkit import Cut
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
QQ = lambda t: 24 + (564 / 30 + t) / BEAT
NF = 10; HIT = 63.75
def memories(c, places, w, h, y):
    """four mirrors that play their memory. returns show(i) to set the picture of this frame"""
    import numpy as np
    M = []; fr = gloss('mirror_edge', (.55, .68, .78), .08, .35)
    for k, (x, z) in enumerate(places):
        im = [Image.open(os.path.join(HERE, 'm%d_%02d.jpg' % (k, j + 1))) for j in range(NF)]; m = picture('mem%d' % k, im[0], .10, .66, .6); card(c, (x, y, z), w, h, m, idx=999)
        b = Batch(c, 999); e = .012 * w; [b.box((x + sx * (w / 2 + e / 2), y - .004, z), (e, .03, h + 2 * e), fr, r=.003) for sx in (-1, 1)]; [b.box((x, y - .004, z + sz * (h / 2 + e / 2)), (w, .03, e), fr, r=.003) for sz in (-1, 1)]; b.done()
        px = [np.dstack([np.asarray(q.convert('RGB'), np.float32) / 255, np.ones((q.height, q.width), np.float32)])[::-1].ravel() for q in im]; M.append((bpy.data.images['mem%d' % k], px))
    def show(i):
        for I, px in M: I.pixels.foreach_set(px[max(0, min(7, i))]); I.update()
    return show
def boxer(c):
    h = Actor('hero', c, **HEROK); G_ = {k: Glove(c, RED_GLOVE, 'glR') for k in 'nf'}; [setattr(h.hand[k], 'hide_render', True) for k in 'nf']; ct = Cut(c, gloss('bloodw', (.42, .006, .012), .08, .02)); h.cut = lambda J, yaw, t=5.: ct(J['head'], J['neck'], yaw, t); return h, G_
def gear(G_, J): [G_[k].put(J[k + 'h'], J[k + 'e'], side=(0, -1 if k == 'n' else 1, .3)) for k in 'nf']
# ---------- falling past them ----------
def s_fall(c, cam):
    world((.05, .07, .14), .10); S.cycles.sample_clamp_indirect = 3; W_, H_ = 2.05, 3.644; GAP = 4.3; TH = (61., 61.5, 62., 62.5)
    show = memories(c, [((-.06, .10, -.10, .06)[k], -k * GAP) for k in range(4)], W_, H_, 1.35); h, G_ = boxer(c)
    rn = random.Random(5); st = gloss('streak', (.6, .75, 1), .3, .9); b = Batch(c, 999)
    for i in range(110): x = rn.choice((-1, 1)) * rn.uniform(.25, 1.5); y = rn.uniform(-2.2, 1.0); z = rn.uniform(-4.2 * GAP, 3); b.tube((x, y, z), (x, y, z + rn.uniform(.10, .5)), rn.uniform(.0015, .004), st, 6)
    b.done()
    key = light('AREA', (0, 0, 0), (0, 0, -1), 95, (1, .93, .84), .8, c); fil = light('AREA', (0, 0, 0), (0, 0, -1), 22, (.55, .68, 1), 2.0, c); fil.visible_glossy = key.visible_glossy = False
    glow = [light('AREA', (0, 1.25, -k * GAP), (0, 0, -k * GAP), 60, q, 1.8, c) for k, q in enumerate(((1, .72, .5), (1, .62, .34), (1, .90, .78), (1, .22, .16)))]; [(setattr(q, 'visible_camera', False), setattr(q, 'visible_glossy', False)) for q in glow]
    def upd(t, a):
        q = QQ(t); d = 0.
        for k, b0 in enumerate(TH):   # one mirror further in 4 frames that end just after the beat, then slow drift
            if k: d += ss(max(0, min(1, (q - b0 + .13) / .15)))
        d = d + .085 * (q - 61.) - .32 * max(0, 1 - (q - 60.98) / .20) ** 2; z = -GAP * d + .22; u = (q - 61.) / 2.
        lean = -52 - 24 * u + 3 * math.sin(q * 5); hip = (-.10, z - .66); ca, sa = math.cos(lean * D), math.sin(lean * D); nk = V((hip[0] - sa * .52 * -1 * -1, 0, hip[1] + ca * .52)); nk.x = hip[0] - sa * .52; w = .05 * math.sin(q * 6)
        J = h.pose(P(lean=lean, nk=-14 + 20 * u, nth=62 + 14 * u + 6 * math.sin(q * 4), nkn=38, fth=28 + 20 * u, fkn=62 - 10 * math.sin(q * 4)), (hip[0], 0), PI, rz=hip[1], nh=tuple(nk + V((-.34 + w, -.24, .40 + .05 * u))), fh=tuple(nk + V((.10 - w, .22, .50))), breath=0); gear(G_, J); h.cut(J, PI, .3 + (q - 60) * BEAT)
        key.location = (-1.1, -1.9, z + 2.2); fil.location = (1.2, -3.2, z - .4)
        for L_, p in ((key, (.1, 0, z - .4)), (fil, (0, 0, z - .5))): L_.rotation_euler = (V(p) - V(L_.location)).to_track_quat('-Z', 'Y').to_euler()
        n = q - max([b0 for b0 in TH if q >= b0 - .01] or [61.]); hitz = math.exp(-max(0, n) * 6); show(int(n * 11) + 1)
        cx = .10 * math.sin(q * 1.7); return dict(cam=((cx, -4.2, z - .02), (0, 0, z), 40.5 - 3.0 * hitz), roll=(-1) ** int((q - 61 + .02) / .5) * (1.5 + 3.5 * hitz), caps=[], shake=0, sub=0, air=dict(halos=[], focus=60, blur=0., top=.6, sat=1.05, gain=1.06), pre=[], post=[lambda p: smack(p, max(0, n) + .09, (.5, .42), .55)] if n < .22 else [], figs=dict(hero=h), travel=1)
    return upd
# ---------- all of them, one punch ----------
def s_wall(c, cam):
    world((.05, .07, .14), .12); S.cycles.sample_clamp_indirect = 3; w, h_ = 1.12, 1.991; g = .008; zc = 1.96
    show = memories(c, [(-w / 2 - g, zc + h_ / 2 + g), (w / 2 + g, zc + h_ / 2 + g), (-w / 2 - g, zc - h_ / 2 - g), (w / 2 + g, zc - h_ / 2 - g)], w, h_, 0.); h, G_ = boxer(c)
    rbox((0, -2, -.05), (12, 9, .1), gloss('blackfl', (.01, .012, .02), .12), c, idx=20, r=0)
    key = light('SPOT', (1.9, -3.4, 4.2), (.35, -.8, 1.2), 420, (1, .92, .82), .1, c, 50, .5); fr = light('AREA', (0, -.05, 1.9), (.3, -1.2, 1.3), 42, (1, .6, .42), 2.0, c); fr.visible_camera = fr.visible_glossy = False
    def upd(t, a):
        q = QQ(t); L_ = K(q, (62.95, 0.), (63.45, 1.)); X = K(q, (HIT - .15, 0.), (HIT - .01, 1.)); y = -1.18 - .10 * L_ + .52 * X; x = .40 - .04 * X; hz = .80 - .05 * L_ + .05 * X
        o = V((x, y, hz)); lean = 6 - 12 * L_ * (1 - X) + 20 * X; n0 = o + V((.20 + .26 * L_, -.16 - .26 * L_, .50 + .06 * L_)); FI = V((.02, -.13, 1.70)); nh = n0.lerp(FI, X); fh = o + V((-.14, .30 - .22 * X, .62 - .12 * X))
        J = h.pose(P(lean=lean, nk=-6 + 4 * X, tw=(-46 * L_) * (1 - X) + 46 * X, **legs((y, hz), (y - .34 + .20 * L_ * 0, 0.), (y + .30, 0.), 0., 1.0)), (x, y), PI / 2 + .002, rz=hz, nh=tuple(nh), fh=tuple(fh), breath=0); gear(G_, J); h.cut(J, PI / 2)
        show(int((q - 63) * 9)); fi = int(round((q - HIT) * BEAT * 30)); P0 = V(J['nh']) + V((0, .10, 0)); push = .55 * L_ + .25 * X; post, pre = [], []
        if -3 <= fi < 0: pre.append(lambda p: None)
        if fi >= 0:
            pre.append(keepz)
            if fi < 2: post.append(lambda p: manga2(p, proj(P0), 60., seed=31 + fi, flip=fi % 2, rad=.12 + .16 * fi))
            else:
                def glass(p):   # the cracks run over the mirrors, he stands in front of them
                    import numpy as np
                    A = Image.open(p).convert('RGB').copy(); cx_, cy_ = proj(P0); un = 1 / (2 * 3.35 * math.tan(26 * D) * .5625); s_ = (fi - 1) / 30.; shatter.crack(p, (cx_, cy_), un, s_ + .05, 1.2 + 1.6 * (fi - 2), .5 + .25 * (fi - 2), hits=(( 0, 60, 1.3),))
                    z = np.load(p + '.far.npy'); m = Image.fromarray(((z < (V((0, 0, 1.7)) - V(loc_[0])).length - .42) * 255).astype(np.uint8)).resize(A.size, Image.BILINEAR); B = Image.open(p).convert('RGB'); B.paste(A, (0, 0), m); B.save(p)
                post.append(glass)
            post.append(lambda p: smack(p, fi * .066 + .07, proj(P0), 1.))
        lo = (-.42 + .1 * X, -4.55 + push, 1.50); loc_ = [lo]; shk = kick(t, [42 / 30], .06, 18, 8)
        return dict(cam=(lo, (.0, 0, 1.86 - .06 * push), 52. - 2 * push), roll=-3 + 5 * X, caps=[], shake=shk, sub=1, air=dict(halos=[], focus=60, blur=0., top=.7, sat=1.05, gain=1.06), pre=pre, post=post, figs=dict(hero=h))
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
    big = Image.new('RGB', (1080, 1914), (20, 26, 34)); [big.paste(Image.open(os.path.join(HERE, 'm%d_07.jpg' % k)).convert('RGB').resize((537, 954), Image.LANCZOS), ((k % 2) * 543, (k // 2) * 960)) for k in range(4)]
    pm = picture('wallpic', big, .10, .85, .6); eg = gloss('glassedge', (.62, .80, .88), .08, .55); SH = []; T = .007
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
    TAU = [0.]; [TAU.append(TAU[-1] + d_) for d_ in [.030, .034, .024] + [.0062] * 11 + [.008, .011, .016, .023, .032, .042, .055]]
    def upd(t, a):
        j = max(0., t * 30 - 47); i = min(int(j), len(TAU) - 2); T_ = TAU[i] + (TAU[i + 1] - TAU[i]) * (j - i) + .022; u = min(1., j / 20)
        for o, X, Z, dx, dz, R, v in SH:
            pw = (.42 if v[4] > .45 else 1.) / (.32 + 1.25 * R); s_ = max(0., T_ - .012 * R); vy = (2.5 + 1.3 * v[0]) * pw; vr = (1.0 + .5 * v[1]) * pw; p = V((X + (dx / R * vr + .22 * v[2]) * s_, vy * s_, Z + (dz / R * vr + .22 * v[3]) * s_ - 2.2 * s_ * s_)); ax = V((v[2], .5 * v[5], v[3])); ax = ax.normalized() if ax.length > .05 else V((1, 0, 0))
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(7.5 * s_ * pw * (.4 + abs(v[4])) * .75, 4, ax)
        for o, a_, k, v, z in dm: sp = 5.2 * (.35 + k); o.matrix_world = Matrix.Translation(V((HX + math.cos(a_) * k * 1.5 * T_ * 3.2, (.8 + 2.2 * v[0] ** 2) * T_ * 2.6, HZ + math.sin(a_) * k * 1.5 * T_ * 3.2 - 2.2 * T_ * T_))) @ Matrix.Rotation(v[1] * 9 * T_ + v[2], 4, 'X') @ Matrix.Diagonal((z, z * .35, z * (1 + abs(v[3])), 1))
        dr = .16 * (1 - math.exp(-j / 3)) + .10 * u; y, x, hz = -.62 + dr, .34, .80; o_ = V((x, y, hz)); J = h.pose(P(lean=24 + 5 * u, nk=-14, tw=46 + 8 * u, **legs((y, hz), (y - .36, 0.), (y + .30, 0.), 0., 1.0)), (x, y), PI / 2 + .002, rz=hz, nh=(HX, .06 + dr * 1.25, HZ), fh=tuple(o_ + V((-.14, .06, .52))), breath=0); gear(G_, J); h.cut(J, PI / 2)
        lo = (-.60 + .42 * u, 2.50 - .62 * u, 1.32 + .06 * u); return dict(cam=(lo, (.12, -.2, 1.64), 47. - 3 * u), roll=5 - 7 * u, caps=[], shake=kick(t, [47 / 30], .05, 18, 8), sub=2, air=dict(halos=[], focus=60, blur=0., top=.75, sat=1.06, gain=1.08), pre=[], post=[lambda p: smack(p, j * .066 + .05, proj(V(J['nh'])), .9)] if j < 6 else [], figs=dict(hero=h))
    return upd
R = Reel(__file__, {'fall': s_fall, 'wall': s_wall, 'burst': s_burst}, max_smear=.0)
if __name__ == '__main__': R.main()
