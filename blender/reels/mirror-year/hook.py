"""THE HOOK, one shot, no cut (31 Dec): t = 300 + seconds; pictures 5000 + frame.
0 the lighter roars, the flame fills the screen | .45 it comes to the cigarette, he pulls the fire in | 1.5 the camera flies back: him, the bottles, the wreck | 3.4 back in: the ash bends, breaks | 4.1 it falls, we fall with it | 4.95 it lands on his phone and the screen lights up: dad"""
import draft as DR
from draft import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import rich, low as LW
BRK, LAND, END_ = 4.15, 5.486, 7.5
rn_ = np.random.default_rng(3); NZ = [np.asarray(Image.fromarray(np.tile((rn_.random((q, q)) * 255).astype('uint8'), (3, 3))).resize((768, 768), Image.BICUBIC), np.float32)[256:512, 256:512] / 255 for q in (4, 8, 16)]
def nz(k, x, y):
    x, y = (x % 1) * 256, (y % 1) * 256; i, j = x.astype(int) % 256, y.astype(int) % 256; u, v = x - np.floor(x), y - np.floor(y); a = NZ[k]; i1, j1 = (i + 1) % 256, (j + 1) % 256; return (a[j, i] * (1 - u) + a[j, i1] * u) * (1 - v) + (a[j1, i] * (1 - u) + a[j1, i1] * u) * v - .5
def flame(im, base, H, t, power=1., bend=0.):
    """a real-looking flame, light added on the picture. base = wick in pixels, H = its height in pixels, bend = the draught (he inhales)"""
    if H < 3 or power <= .01: return im
    W_, H_ = im.size; q = max(1, int(H / 420)); w, h = W_ // q + 1, H_ // q + 1; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); y = (base[1] - yy * q) / H; x = (xx * q - base[0]) / H; T_ = 1.05 + .13 * math.sin(7.1 * t) + .08 * math.sin(16.3 * t + 1); y = y / T_; yc = np.clip(y, 0, 1.6)
    d1 = nz(0, x * .35 + .3, y * .55 - 1.45 * t) * .26 * yc ** 1.3 + nz(1, x * .5, y * .9 - 2.3 * t) * .10 * yc ** 1.2 + nz(2, x * .8 + .2, y * 1.3 - 3.1 * t) * .022 * yc; x1 = x - d1 - bend * yc ** 1.6 * .9
    hw = .205 * np.sqrt(np.clip(yc + .012, 0, 1)) * np.clip(1.04 - yc, 0, 1) ** .72 * 1.75 + 1e-4; d = np.abs(x1) / hw; e_ = np.clip((1 - d) * hw * 34, 0, 1) * (y > -.02) * (y < 1.05); body = np.clip(1 - d * d, 0, 1)
    core = np.clip(body * 1.5 - .25 + .35 * nz(1, x * .9 + .5, y * .8 - 1.9 * t), 0, 1) * np.clip(1.25 - yc, 0, 1); dark = np.exp(-((yc - .06) / .085) ** 2) * np.clip(1.15 - d, 0, 1); a = np.zeros((h, w, 3), np.float32)
    for k, c_ in enumerate((1.0, .36, .05)): a[..., k] = e_ * (.72 * c_ * (1 - .75 * dark) + core * (1 - dark) * ((.55, .72, .34)[k]))
    blue = np.exp(-(yc / .10) ** 2) * np.exp(-((d - .75) / .35) ** 2) * (y > -.03); a[..., 2] += blue * .75; a[..., 1] += blue * .30; a[..., 0] += blue * .10
    L = Image.fromarray((np.clip(a * power, 0, 1) * 255).astype('uint8')).resize((w * q, h * q), Image.BICUBIC).crop((0, 0, W_, H_)); S = L.resize((W_ // 6, H_ // 6), Image.BOX); g = H / 6
    im = ImageChops.screen(im, S.filter(ImageFilter.GaussianBlur(g * .30)).resize((W_, H_), Image.BICUBIC).point(lambda v: min(255, int(v * .95)))); im = ImageChops.screen(im, S.filter(ImageFilter.GaussianBlur(g * .06 + .5)).resize((W_, H_), Image.BICUBIC).point(lambda v: int(v * .5))); return ImageChops.screen(im, L)
def wisp(im, P, w, k):
    """a thread of smoke through the points P (pixels): thin and sharp below, wide and pale above"""
    if k < .02: return im
    W_, H_ = im.size; m = Image.new('L', (W_ // 2, H_ // 2), 0); d = ImageDraw.Draw(m); n = len(P)
    for i in range(n - 1): u = i / n; r = w * (.25 + 2.4 * u) / 2; d.line([P[i][0] / 2, P[i][1] / 2, P[i + 1][0] / 2, P[i + 1][1] / 2], fill=int(150 * k * (1 - u) ** .8 / (1 + 1.3 * u)), width=max(1, int(r)))
    m = m.filter(ImageFilter.GaussianBlur(max(.8, w * .30))).resize((W_, H_), Image.BICUBIC); return ImageChops.screen(im, Image.merge('RGB', [m.point(lambda v, q=q: int(v * q)) for q in (.80, .84, .95)]))
def pic_lock(on):
    im = Image.new('RGB', (740, 1520), (10, 14, 24)); d = ImageDraw.Draw(im); F = lambda n, z: ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts', n), z)
    if not on: im.paste((3, 4, 7), (0, 0) + im.size); return rich.picture('lock0', im, .10, .0)
    a = np.linspace(0, 1, 1520)[:, None, None]; g = np.array([16, 26, 48]) * (1 - a) + np.array([44, 30, 52]) * a; im = Image.fromarray(np.broadcast_to(g, (1520, 740, 3)).astype('uint8')); d = ImageDraw.Draw(im); d.text((370, 250), '23:59', font=F('Inter-SemiBold.otf', 190), fill=(236, 240, 246), anchor='mm'); d.text((370, 390), 'Thursday 31 December', font=F('Inter-Regular.otf', 50), fill=(200, 208, 220), anchor='mm')
    d.rounded_rectangle((26, 560, 714, 990), 56, fill=(236, 240, 244)); d.ellipse((66, 602, 176, 712), fill=(0, 168, 130)); d.text((121, 656), 'D', font=F('Inter-SemiBold.otf', 66), fill=(255, 255, 255), anchor='mm'); d.text((206, 656), 'Dad', font=F('Inter-SemiBold.otf', 66), fill=(16, 20, 26), anchor='lm'); d.text((672, 656), 'now', font=F('Inter-Regular.otf', 42), fill=(110, 118, 128), anchor='rm'); [d.text((66, 790 + 96 * i), s, font=F('Inter-SemiBold.otf', 86), fill=(12, 16, 22), anchor='lm') for i, s in enumerate(('Are you', 'winning, son?'))]; return rich.picture('lock1', im, .10, 1.5)
RING = 2.28   # version 2 (pictures 6000+, t = 400 + seconds): him by 1 s, no ash; the phone lights up at his feet, the camera dives to it, dad's text readable by 3.4
def warp(t): return float(np.interp(t, [0, .65, 1.85, 9], [.42, 1.42, 2.95, 3.12]))
def s_hook2(c, cam): return s_hook(c, cam, 2)
def s_hook(c, cam, ver=1):
    br = LW.beer; LW.beer = lambda c_, q=(0, 0, 0), *a_, **k_: None if abs(q[0] + .30) < .02 and q[2] < .01 else br(c_, q, *a_, **k_); s_den(c, cam, 'light'); LW.beer = br; D_ = dict(LW.SK); h, fl, zi, cg, fp, ph, G1, G2 = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph', 'G1', 'G2')); S1, S2 = D_['lamp']; fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and 10 < o.data.energy < 20][0]; ph(AWAY); f = V((math.cos(YAW), math.sin(YAW), 0)); up = V((0, 0, 1)); sd = V((f.y, -f.x, 0)); H0 = V((-.98, .66, .55)); base = P(lean=44, nk=42, nth=84, nkn=80, fth=78, fkn=68)
    ashm = gloss('ashc', (.075, .072, .068), .95, bumps=1.4, coat=0); hot = gloss('ashh', (1, .30, .06), .5, 5); AS = grp(c, lambda: (lambda b: ([b.blob((.004 * math.sin(k * 2.1), .003 * math.cos(k * 3.3), .0055 * k - .013), (.0092 - .0006 * k, .0092 - .0005 * k, .0060), ashm, 9) for k in range(6)], b.done()))(Batch(c))); EM = grp(c, lambda: (lambda b: ([b.blob((.004 * math.cos(k * 2.4), .004 * math.sin(k * 2.4), .0165), (.0042, .0042, .0025), hot, 7) for k in range(4)], b.done()))(Batch(c, 999))); CB = [grp(c, lambda k=k: (lambda b: (b.blob((0, 0, 0), (.0026 + .0011 * (k * 5 % 4), .0024 + .0008 * (k % 3), .0020), ashm, 8), b.done()))(Batch(c))) for k in range(11)]
    for o in [o for o in c.all_objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] == 'tip']: o.hide_render = True
    g_ = G('embr', (.045, .025, .015), .95, 0, 0); v_ = g_.pos(); n_ = g_.noise(v_, 260., 4, .7); g_.set('Emission Color', g_.mix(g_.ramp(n_, .40, .66), (1, .55, .16), (.75, .07, .01))); g_.set('Emission Strength', 1.); g_.bump(g_.noise(v_, 420., 4), .9, .002); MATS['embr'] = g_.m; brn = gloss('brnt', (.03, .02, .015), .95, coat=0); rnd = random.Random(7)
    EB = grp(c, lambda: (lambda b: ([b.blob((.0072 * math.cos(k * 2.4) * (k / 14) ** .5, .0072 * math.sin(k * 2.4) * (k / 14) ** .5, .001 + .003 * (1 - k / 14) + rnd.uniform(-.001, .001)), (.0046, .0046, .0040), g_.m, 8) for k in range(15)], b.done()))(Batch(c))); BR = grp(c, lambda: (lambda b: (b.tube((0, 0, -.0045), (0, 0, .0006), .01335, brn, 20), b.done()))(Batch(c)))
    LK_ = [pic_lock(0), pic_lock(1)]; PB = gloss('phb2', (.02, .02, .025), .2); PS = 1.35; PO = grp(c, lambda: (rbox((0, 0, 0), (.082 * PS, .011, .165 * PS), PB, c, r=.012), card(c, (0, -.0072, 0), .074 * PS, .152 * PS, LK_[0], idx=970))); PC = [o for o in c.all_objects if o.pass_index == 970][0]; PL = light('POINT', AWAY, None, 0, (.62, .78, 1), .06, c); PU = light('AREA', AWAY, None, 0, (.6, .75, 1), .15, c)
    hd0 = None; ST = {}
    def body_(t):
        inh = e(t, .95, 1.35) * (1 - e(t, 1.9, 2.5)); ex = e(t, 2.5, 3.1) * (1 - e(t, 3.6, 4.2)); return add(base, lean=-3.5 * inh + 3 * ex + .8 * math.sin(1.7 * t), nk=-7 * inh + 6 * ex)
    def mouth(): hd = h.J['head']; g_ = (f * .70 - up * .68).normalized(); return hd + g_ * .150 - up * .035, (f * .95 - up * .30).normalized()
    h.pose(body_(BRK), (H0.x, H0.y), YAW, rz=H0.z, bulk=1.1, breath=0); m0, cd0 = mouth(); TIP = m0 + cd0 * .152; ax0 = (cd0 - up * 1.35).normalized(); M0 = ax0.to_track_quat('Z', 'Y').to_euler(); TIP = TIP + ax0 * .012; PP = V((TIP.x + .012, TIP.y - .02, .020)); ST['tip'] = TIP; print('ash falls from', [round(q, 2) for q in TIP], flush=True)
    def upd(t, a):
        tr = t - (400 if ver == 2 else 300); t = warp(tr) if ver == 2 else tr; p = body_(t); two = ver == 2; ln = e(tr, RING + .10, RING + .75) if two else 0; p = add(p, nk=9 * ln, lean=2.5 * ln); kw = dict(rz=H0.z, bulk=1.1, breath=0); h.pose(p, (H0.x, H0.y), YAW, **kw); mo, cd = mouth(); tip = mo + cd * .152; off = 1 - e(t, .40, .98); F = tip + f * .010 - up * .022 + (f * .085 - sd * .0 - up * .040) * off + V((.0016 * math.sin(31 * t), 0, .0012 * math.sin(23 * t))); dn = e(t, 1.75, 2.5); F = F + (-f * .20 - up * .27 - sd * .03) * dn; on = t < 1.72; C = F - up * .150 + f * .006
        rest = h.J['nk'] + V((-.13, -.03, .075)); h.pose(p, (H0.x, H0.y), YAW, nh=rest, fh=C - sd * .05 - up * .07 + f * .07, **kw); G1.lay(h.J['nh'] + V((.045, -.01, -.012)), (1, -.45, -.35), (.2, -.35, 1), h.J['nh'], .10, .5); G2.wrap(C, up, f * .75 - sd * .45, sd * .8 + f * .3, .018, h.J['fh'], 1, up)
        glow = e(t, .92, 1.15); pull = e(t, 1.0, 1.25) * (1 - e(t, 1.55, 2.0)); cg(mo, (0, math.asin(-cd.z), YAW)); EB(tip, tuple(cd.to_track_quat('Z', 'Y').to_euler())); BR(tip if t > .98 else AWAY, tuple(cd.to_track_quat('Z', 'Y').to_euler())); strength('embr', (1.0 + 2.6 * pull + .25 * math.sin(5 * t)) * glow); zi(F - up * .019, (0, 0, YAW)); fl(AWAY); strength('tip', (1.5 + 1.6 * pull + .4 * math.sin(5 * t)) * glow)
        pw = (min(1, (tr + .10) / .16)) * (1 + 1.1 * math.exp(-((tr - .10) / .13) ** 2)) * (1 - e(t, 1.60, 1.72)) if on else 0; fp.location = F + up * .045 + f * .01 - V((0, .012, 0)); fp.data.energy = 2.3 * pw * (1 + .10 * math.sin(33 * tr) + .07 * math.sin(19 * tr + 1)) * (1 + 1.4 * e(t, 1.3, 1.6)); em_ = light_k = .55 * glow * (.6 + pull)
        if not on: fp.location = tip + f * .03; fp.data.energy = .018 * (.6 + pull) * (1 if t < BRK + 9 else 0)
        lk = (.16 + .84 * e(t, 1.55, 2.6)) * (.45 if 2.02 < t < 2.09 or 2.24 < t < 2.29 else 1); S1.data.energy = 58 * lk; S2.data.energy = 4.4 * lk; strength('bulbk', 9 * lk); strength('shade3', .95 * lk); fill.data.energy = 5 + 57 * e(t, 1.6, 2.7)
        # the ash
        q = t - BRK; bnd = e(t, 3.55, BRK); Td = LAND - BRK; u = max(0, min(1, q / Td)); path = V((TIP.x + .012 * u * math.sin(5 * u), TIP.y - .02 * u, mix(TIP.z, PP.z + .016, u ** 1.75)))
        if t < 2.6: AS(AWAY); EM(AWAY)
        elif q < 0: g = e(t, 2.6, 3.4); ax = (cd - up * (.25 + 1.1 * bnd)).normalized(); M = ax.to_track_quat('Z', 'Y').to_euler(); pa = tip + ax * (.002 + .010 * g); AS(pa, tuple(M)); EM(AWAY)
        elif u < 1: AS(path, (M0[0] + 2.4 * u, M0[1] + 1.5 * u, M0[2] + .8 * u)); EM(path, (M0[0] + 2.4 * u, M0[1] + 1.5 * u, M0[2] + .8 * u))
        else: AS(AWAY); EM(AWAY)
        for k, g in enumerate(CB): an = k * 2.4 + 1.3 * math.sin(k * 5.1); r_ = .006 + .036 * (1 - math.exp(-max(0, t - LAND) * 7)) * (.12 + .88 * ((k * 7 % 11) / 11) ** 1.4); z_ = .030 * max(0, math.sin(math.pi * min(1, (t - LAND) / .22))) * (k % 3) / 2; g(PP + V((r_ * math.cos(an), r_ * math.sin(an) - .012, .0105 + z_)) if t >= LAND else AWAY, (0, 0, an))
        rg_ = RING if two else LAND + .06; ringing = tr >= rg_; PC.data.materials[0] = LK_[1 if ringing else 0]; buz = .0011 * math.sin(2 * math.pi * 23 * t) * (rg_ < tr < rg_ + .56) ; PO(PP + V((buz + .006, .062, 0)), (-math.pi / 2, 0, -.10 + buz * 3)); lit = e(tr, rg_ - .01, rg_ + .10); PL.location = PP + V((.0, .06, .26)); PL.data.energy = .30 * lit; PU.location = PP + V((0, .06, .03)); PU.rotation_euler = (math.pi, 0, 0); PU.data.energy = (11 * lit * (.8 + .2 * math.cos(2 * math.pi * 23 * tr) * (tr < rg_ + .56))) if two else 0
        # one camera
        Fl = F if t < 1.5 else tip; mac = (V((F.x + .13, F.y - .62, F.z + .035)), F + up * (.046 + .012 * off), 15.2 - 1.2 * e(t, 0, 1.4)); W_ = (V((-.30, -5.0, 1.22)), V((-.50, 0, 1.02)), 35.); In = (tip + V((.10, -.62, .06)), tip + V((-.01, 0, -.012)), 17.); fa = (path + V((.06, -.50, .20)), path, 24.); La = (PP + V((.0, -.10, .60)), PP + V((0, .040, 0)), 27.); Lb = (PP + V((.010, .010, .40)), PP + V((.010, .088, 0)), 25.)
        def go(x, y, k, kt=None): kt = k if kt is None else kt; dx, dy = (x[0] - x[1]).length, (y[0] - y[1]).length; return (x[0].lerp(y[0], k), x[1].lerp(y[1], kt), math.exp(mix(math.log(x[2]), math.log(y[2]), k)))
        k1 = e(t, 1.42, 2.95) ** 1.25; mv = go(mac, W_, k1, e(t, 1.42, 2.7)); W2 = (W_[0] + V((.03, .55, -.02)), W_[1], 34.); mv = go(mv, W2, e(t, 2.5, 3.6)) if t < 3.2 else go(W2, In, e(t, 3.2, 4.12), e(t, 3.2, 3.95)) if t < BRK else go(go(In, fa, e(t, BRK - .02, BRK + .60), e(t, BRK, BRK + .30)), La, e(t, BRK + .30, LAND + .02), e(t, BRK + .7, LAND)) if t < LAND + .02 else go(La, Lb, 1 - math.exp(-(t - LAND) * 1.1))
        if 2.5 <= t < 3.2: mv = go(go(mac, W_, k1, e(t, 1.42, 2.7)), W2, e(t, 2.5, 3.2))
        if two and tr > RING + .1: q_ = e(tr, RING + .14, 3.42); mv = go(mv, La, q_, e(tr, RING + .10, 3.05)); mv = (mv[0] + V((0, 0, .45 * math.sin(math.pi * q_))), mv[1], mv[2]); mv = go(mv, Lb, e(tr, 3.2, 5.6))
        macro = 1 - e(t, 1.5, 2.1); near = t > 3.7; ex = [(mo + f * (.10 + .45 * q_) - up * (.02 - .16 * q_) + sd * .02, .035 + .16 * q_, (.60, .62, .68), .34 * math.sin(math.pi * min(1, q_)) ** .7 * e(t, 2.55, 2.8) * (1 - e(t, 3.3, 3.8))) for j in range(6) for q_ in [min(1, max(0, (t - 2.55 - .10 * j) / 1.0))] if 0 < q_ < 1]
        def after(path_):
            im = Image.open(path_).convert('RGB'); W1, H1 = im.size; bpy.context.view_layer.update(); px = lambda v: (lambda q: (q[0] * W1, q[1] * H1))(stick_stage.proj(v)); b0, b1 = px(F + up * .0), px(F + up * .100); hp = math.hypot(b1[0] - b0[0], b1[1] - b0[1])
            if on: im = flame(im, b0, hp * (.92 + .62 * math.exp(-((tr - .09) / .13) ** 2)) * min(1, (tr + .14) / .16), tr, min(1, .75 + tr * 3) * (1 - .8 * e(t, 1.60, 1.72)), -.30 * pull)
            if tr < .34:   # the flint
                d = Image.new('RGB', im.size); D2 = ImageDraw.Draw(d); r = random.Random(4)
                for k in range(34): an = r.uniform(-2.9, -.2); v = r.uniform(.5, 2.1) * hp; t0 = tr + .05 - .07 * (k % 3) * .5; x = lambda s: (b0[0] + math.cos(an) * v * s * 3.0, b0[1] + math.sin(an) * v * s * 3.0 + 3.2 * hp * s * s * 2); t0 > 0 and D2.line([x(t0), x(max(0, t0 - .035))], fill=tuple(int(q * max(0, 1 - t0 / r.uniform(.22, .42))) for q in (255, 205, 120)), width=max(1, int(W1 / 270)))
                im = ImageChops.screen(ImageChops.screen(im, d.filter(ImageFilter.GaussianBlur(W1 / 90))), d)
            tp = px(tip); s1 = px(tip + up * .1); hs = math.hypot(s1[0] - tp[0], s1[1] - tp[1])
            if t > 1.0 and u <= 0 and hs > 20 and not (two and tr > 2.9): im = wisp(im, [(tp[0] + hs * (.05 * i / 6 + (.02 + .012 * i) * math.sin(.55 * i - 3.4 * tr)), tp[1] - hs * .13 * i) for i in range(26)], hs * .035, e(t, 1.3, 1.9))
            if 0 < u < 1: q0 = px(path); im = wisp(im, [(q0[0] + hs * (.012 * i) * math.sin(.6 * i - 9 * t) * .5, q0[1] - H1 * .022 * i) for i in range(20)], H1 * .006, .7)
            im.save(path_)
        return dict(cam=(tuple(mv[0]), tuple(mv[1]), mv[2]), roll=0, shake=.0016 * math.sin(60 * t) * math.exp(-max(0, t - LAND) * 8) * (t > LAND), air=dict(halos=ex, sat=1.0 if macro > .5 else .92, top=.55, gain=1.22, blur=2.2 if macro > .4 or 3.8 < t < LAND - .1 else .3, focus=1.05 if macro > .4 or 3.8 < t < LAND - .1 else 30), figs=dict(hero=h), after=after)
    return upd
