"""THE WHOLE REEL: cut_join.py up to WIN!, then the story (story.py). python3 story_join.py PICDIR OUT.mp4 from,to | MY_SND=1 python3 story_join.py PICDIR OUT.wav | MY_W=540 small.
The trick: what he just did (the running picture itself) closes into a piece of glass, flies into the broken mirror and slams in on the beat; then another hole lights up with what he does next and we go through it."""
import sys, os
import cut_join as CJ
from cut_join import *
import glass as GL, story_need as SN
from glass import BT
import tricks as TK
W, H, FPS = CJ.W, CJ.H, CJ.FPS; WIN = CJ.WIN + CJ.EXT; S0 = WIN + 1.5 * BT; END = WIN + 63.95 * BT; BV = lambda v: (v - WIN) / BT
def grab(n):
    im = CJ.load(n); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
CUTS = (1.5, 5, 7, 9, 10, 11, 12, 13.5, 18, 25, 26, 27, 28, 29.5, 31, 32, 33.5, 37, 41, 51)
def scene(b): c = max([q for q in CUTS if q <= b + 1e-6] or [1.5]); return grab(max(SN.num(b), 4000 + math.ceil(c * BT * 30 - 1e-3)))   # never the last picture of the shot before
def mirror(b):
    """between two pictures when it runs slower than drawn, so nothing stands still or steps"""
    x = 5000 + (GL.TM(b) - 300) * 30; n = int(x + 1e-6); f = x - n; cut = [5000 + math.ceil((GL.TM(q) - 300) * 30 - 1e-3) for q in (13, 13.98, 17, 17.05, 17.12, 17.25, 29, 29.98, 33, 33.98, 36, 37)]
    return grab(n) if f < .06 or n + 1 in cut or not CJ.isin(n + 1) else grab(n + 1) if f > .94 else Image.blend(grab(n), grab(n + 1), f)
DADPIC = 2035
# from 25 on the reel has its own clock (B): fewer, longer shots. MB: B -> beat of the mirror pictures
MB = lambda B: float(np.interp(B, [0, 14.05, 17, 18, 30.38, 31, 32.95, 35.38, 36, 37, 37.98, 38, 41], [0, 14.05, 17, 18, 28.38, 29, 30.04, 32.38, 33, 34, 34.04, 36.0, 36.96]))
run2 = lambda B: grab(6750 + min(90, max(0, math.ceil((26 if B >= 26 else 25) * BT * 30 - 25 * BT * 30 - 1e-3), int((B - 25) * BT * 30 + .5)))); push2 = lambda B: scene(min(32.97, max(29.5, B - 3)))
FLY = {13: (.62, lambda b: scene(min(b, 12.97))), 31: (.62, lambda b: run2(min(b, 30.97))), 36: (.62, lambda b: push2(min(b, 35.97))), 41: (1.9, lambda b: grab(DADPIC + int((b - 39.1) * BT * 30)))}   # the last piece shows who he does it for
HITB = {13: 13, 31: 29, 36: 33, 41: 37}; DIVEB = {13.5: (13.5, lambda b: scene(max(b, 13.5))), 32.4: (29.5, push2)}
def easeio(x): return CJ.SM(x)
def piece(base, foot, ids, b, k, al=1., spin=0.):
    """k = 0: the footage fills the screen, 1: it sits in its place in the mirror"""
    P = [(x * W, y * H) for x, y in GL.screen(GL.poly(ids), GL.cam(MB(b)))]; xs, ys = [p[0] for p in P], [p[1] for p in P]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; bw, bh = max(xs) - min(xs), max(ys) - min(ys); h1 = max(bh, bw * 16 / 9) * 1.04
    hh = math.exp(math.log(H) * (1 - k) + math.log(h1) * k); X, Y = W / 2 * (1 - k) + cx * k, H / 2 * (1 - k) + cy * k; g = hh / h1; m = 1 + 2.6 * (1 - k) ** 1.6; ro = spin * math.sin(math.pi * k); c, s = math.cos(ro), math.sin(ro); Q = [(X + ((x - cx) * c - (y - cy) * s) * g * m, Y + ((x - cx) * s + (y - cy) * c) * g * m) for x, y in P]
    z = H / hh; pw, ph = W // 2, H // 2; big = Image.fromarray(np.pad(np.asarray(foot), ((ph, ph), (pw, pw), (0, 0)), 'reflect')); f = big.transform((W, H), Image.AFFINE, (z * c, z * s, pw + W / 2 - z * (c * X + s * Y), -z * s, z * c, ph + H / 2 - z * (-s * X + c * Y)), Image.BICUBIC); q2 = 2; M = Image.new('L', (W * q2, H * q2), 0); ImageDraw.Draw(M).polygon([(x * q2, y * q2) for x, y in Q], fill=255); M = M.resize((W, H), Image.LANCZOS)
    if al < 1: return Image.composite(f, base, M.point(lambda v: int(v * al)))
    sh = ImageChops.offset(M.filter(ImageFilter.GaussianBlur(W / 40)), int(W * .02 * (1 - k)), int(W * .05 * (1 - k))); o = Image.composite(Image.new('RGB', (W, H)), base, sh.point(lambda v: int(v * .7))); o = Image.composite(f, o, M); E_ = Image.new('L', (W * q2, H * q2), 0); ImageDraw.Draw(E_).line([(x * q2, y * q2) for x, y in Q + Q[:2]], fill=255, width=max(2, int(W * .0055 * q2 * (1 + .8 * (1 - k)))), joint='curve'); E_ = E_.resize((W, H), Image.LANCZOS)
    return Image.composite(Image.new('RGB', (W, H), (214, 238, 246)), o, E_.point(lambda v: int(v * .9)))
def flash(im, f): return Image.eval(im, lambda q: int(q + (255 - q) * f)) if f > .01 else im
def dim(im, k): return Image.eval(im, lambda q: int(q * k)) if k < .995 else im
zoomed = lambda im, u: TK.zoom(im, 1.15 + .1 * u)
def base(b):
    if 8.5 <= b < 9:   # DRAIN
        u = (b - 8.5) / .42
        if u >= 1: return Image.new('RGB', (W, H), (3, 4, 6))
        im = scene(8.5 + .3 * u); a = u ** 2; return dim(TK.zoom(im, 1 + 5.5 * a, .50, .56, rot=300 * a), 1 - u ** 4)
    if 23.9 <= b < 25:   # REWIND: dad's tear, the missed calls, he comes back up off the floor
        u = b - 23.9
        if u >= .86: return Image.new('RGB', (W, H), (3, 4, 6))
        k = .5 + .5 * math.cos(2 * math.pi * min(1, u / .26 if u < .26 else (u - .26) / .24 if u < .5 else 0)); im = grab(2062 - int(u * BT * 60)) if u < .26 else scene(6.9 - (u - .26) * 3) if u < .5 else scene(max(13.9, 16.25 - (u - .5) / .36 * 2.3)); im = TK.zoom(im, 1.0 + .16 * (u % .25) / .25); return TK.split(TK.smear(im, 0, .10 * k if u < .5 else .012), .012)
    if False: return TK.triptych([scene(30 + (b - 31)), scene(27.5 + (b - 31) * 1.0), scene(b)], (31, 31.25, 31.5), b, dim(zoomed(scene(b), b - 31), .45))
    if False: k = 1 - ((b - 34.45) / .55) ** 3; return TK.shards([scene(b), scene(b - .30), scene(9 + (b - 34.45) * 2), scene(b - .55), scene(11.2 + (b - 34.45))], .15 + .85 * k * min(1, (b - 34.45) / .08))
    im = base0(b)
    if 28.3 <= b < 30.38: q = SMs((b - 28.3) / .4); im = TK.echo([im, run2(b - .14), run2(b - .28)], (.34 * q, .18 * q))
    return im
def base0(b):
    hits = [h for h in FLY if h <= b]; last = max(hits) if hits else None; nxt = min([h for h in FLY if h > b] or [99]); mir = lambda: mirror(MB(b))
    if nxt < 99 and b >= nxt - FLY[nxt][0]:
        L, src = FLY[nxt]; k = (b - nxt + L) / L; k = k ** 1.7 if nxt < 41 else easeio(k * .92) * .90 + .10 * k ** 6
        return piece(mir(), src(b), GL.HIT[HITB[nxt]], b, min(1, k), spin=.22 if nxt != 41 else -.18)
    d = next((d for d in DIVEB if d - .12 <= b < d + .5), None)
    if d: q = (b - d + .12) / .62; return piece(mir(), DIVEB[d][1](b), (GL.DIVE[DIVEB[d][0]],), b, 1 - max(0, (q - .22) / .78) ** 1.9, al=min(1, q / .2) if q < .2 else 1.)
    if last and (last <= b < last + .5 and last < 41 or 31 <= b < 32.4 or 36 <= b < 41):
        im = mir(); u = b - last; return piece(im, FLY[last][1](last - .03), GL.HIT[HITB[last]], b, 1., al=max(0, 1 - u / .42)) if u < .42 else im
    if 17 <= b < 18: return mir()
    if b < 25: return scene(b)
    if b < 31: return run2(b)
    if b < 36: return push2(b)
    if b < 55: return scene(b - 4)
    if b < 57: return grab(6900 + min(30, int((b - 55) * BT * 30 + .5)))
    return scene(b - 6)
TXT = [(45.15, 47.2, 'one year later', 44, .10), (17.35, 20.55, 'ARE YOU ALREADY\nTIRED?', 60, .13), (21.0, 23.85, 'DID YOU\nFORGET?', 66, .13), (47.4, 49.9, 'Are you\nwinning, son?', 60, .12), (50.35, 52.3, 'Yes, dad.', 66, .12)]
SMs = CJ.SM
# beat, zoom kick, shake, turn, colour split
HITS = [(5, 0, .35, 0, 0), (6, 0, .35, 0, 0), (7, .05, .3, 0, 0), (8, .06, .3, 0, 0), (9, .14, 1, 1.6, .016), (10, .06, .7, -1.2, .006), (11, .07, .3, 1.0, .010), (12, .06, .4, -1.0, .006), (13, .05, 1, 0, .010), (14, .05, .4, .8, .004), (16, .13, 2.2, -1.6, .018), (25, .18, 1.6, -2.0, .020), (28, .10, .8, -1.2, .012), (28.5, .015, .3, 0, 0), (29, .03, .4, 0, 0), (29.5, .015, .3, 0, 0), (30, .03, .4, 0, 0), (31, .05, 1, 0, .010), (33, .05, .5, 0, 0), (34, .05, .5, 0, 0), (35, .06, .6, 0, 0), (36, .06, 1, 0, .010), (37, .03, .6, 0, 0), (38, .03, .6, 0, 0), (41, .14, 1.4, 0, .018), (43, .03, .15, 0, 0), (53, .02, 0, 0, 0)] + [(q, k, .25, 0, 0) for q, k in ((57, .04), (58, .025), (59, .03), (60, .025), (61, .07))]
def frame(v):
    if v < S0: return CJ.frame(v)
    b = BV(v)
    if 16 <= b < 16.22: b = 16 + (b - 16) * .25   # HIT STOP: the hit hangs in the air
    elif 16.22 <= b < 16.8: b = 16.055 + (b - 16.22) / .58 * .745
    im = base(b); b = BV(v); z, cx, cy, ro, sp_ = 1., 0., 0., 0., 0.
    for h, z_, s_, r_, c_ in HITS:
        u = (b - h) * BT
        if 0 <= u < 1.2: z += z_ * math.exp(-u * 9); cx += .016 * s_ * math.sin(95 * u + .6) * math.exp(-u * 10); cy += .010 * s_ * math.cos(83 * u) * math.exp(-u * 10); ro += r_ * math.exp(-u * 7); sp_ += c_ * math.exp(-u * 12)
    if 15 <= b < 16: t_ = SMs((b - 15) / .5); im = TK.tunnel(im, t_, math.exp(-((b * 2) % 1) * 5)); z += .05 * t_
    if 28 <= b < 28.3: im = TK.smear(im, .07 * (1 - (b - 28) / .3) ** 2)
    if z > 1.002 or abs(cx) + abs(cy) > .0006 or ro: im = TK.zoom(im, z + .010 + abs(ro) * .012, .5, .48, rot=ro, dx=cx, dy=cy)
    im = TK.split(im, sp_)
    if 53 <= b < 57: im = TK.bloom(im, .55 * SMs((b - 53) / 3))
    for h, inv in ((9, 0), (16, 1), (25, 0), (41, 0)):
        if h <= b < h + .062: im = TK.ink(im, inv)
    fl = sum(a * math.exp(-(b - h) * BT * 17) for h, a in ((9.06, .55), (13, .22), (25.06, .75), (31, .22), (36, .20), (41.06, .85)) if b >= h); im = flash(im, fl)
    if b < 2.1: im = dim(im, CJ.SM((b - 1.45) / .6))
    if b > 63.45: im = dim(im, 1 - CJ.SM((b - 63.45) / .55))
    return CJ.words(im, v)
CJ.WORDS += [(WIN + a * BT, WIN + z * BT, s, q, y) for a, z, s, q, y in TXT]
def audio():
    a0 = CJ.audio(); n0 = int((WIN + .62) * SR); N = int(END * SR); o = np.zeros((N, 2)); T_ = np.arange(N) / SR; bb = BV(T_); rg = np.random.default_rng(11); G = PK + '/game-sound-effects-0.2.6/package/public/sounds/'; M = PK + '/media-cut-workbench-sounds-sfx-0.1.0/package/audio/'; im = G + 'impact-sounds/'; OG = G + 'opengameart/'; SD = '/mnt/project-files/reels/did-you-eat/sound/'; RAW = '/mnt/project-files/reels/mirror-year/audio/raw/'
    rd = lambda p, ch=2: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
    def put(f, b, g, L=None, at=0., rate=1., lp=None):
        try: x = rd(f)[int(at * SR):]
        except subprocess.CalledProcessError: print('NO SOUND', f); return
        x = x if L is None else x[:int(L * SR)]; x = x / max(1e-3, abs(x).max())
        if rate != 1: x = np.stack([np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        if lp: F_ = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(np.fft.rfft(x, axis=0) / (1 + (F_ / lp) ** 4)[:, None], len(x), axis=0)
        q = min(len(x), int(.06 * SR)); x = x.copy(); x[-q:] *= np.linspace(1, 0, q)[:, None]; i = int((WIN + b * BT) * SR); 
        if i < N: x = x[:N - i]; o[i:i + len(x)] += np.tanh(x * 1.6) * g
    def band(lo, hi, tilt=0): Fq = np.fft.rfft(rg.standard_normal(N)); f = np.fft.rfftfreq(N, 1 / SR); x = np.fft.irfft(Fq / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4) * np.maximum(f, 20) ** tilt, N); return x / np.std(x)
    E = lambda *k: np.interp(bb, [q[0] for q in k], [q[1] for q in k])
    def boom(b, f0, f1, d, L, g): q = np.arange(int(L * SR)) / SR; x = np.sin(2 * np.pi * np.cumsum(f0 + f1 * np.exp(-q * 14)) / SR) * np.exp(-q * d) * np.minimum(1, q * 200); i = int((WIN + b * BT) * SR); x = x[:N - i]; o[i:i + len(x)] += (np.tanh(x * 1.6) * g)[:, None]
    # silence: a ring in his ears, his breath, fireworks far away
    o += (np.sin(2 * np.pi * 3150 * T_) * E((1.2, 0), (1.6, .022), (4, .008), (6, 0)))[:, None] + (band(60, 300, -.4) * E((1.2, 0), (2, .012), (9, .010), (9.05, 0)))[:, None]
    put(M + '185-fireworks.wav', 1.9, .30, lp=900); [boom(b, 46, 60, 6, .8, .20) for b in (1.55, 2.2, 2.95, 3.5, 4.3)]; put(OG + 'breath-2.mp3', 1.8, .30, L=1.2); put(im + 'impactGlass_light_002.mp3', 3.75, .34)
    for b in (5.0, 5.99): q = np.arange(int(.28 * SR)) / SR; z = np.sin(2 * np.pi * 160 * q) + .5 * np.sin(2 * np.pi * 320 * q); i = int((WIN + b * BT) * SR); o[i:i + len(q)] += (z * .17)[:, None]
    put(M + '161-water-pour.wav', 7.5, .42, L=.85); put(im + 'impactGlass_light_001.mp3', 7.1, .25)
    # rain, steps, breath
    rain = np.stack([band(500, 7000, -.35) for _ in 'lr'], 1); o += rain * (E((8.95, 0), (9, 1), (12.6, 1), (13, .1), (13.4, 0), (24.95, 0), (25, 1), (30.6, 1), (31, .1), (31.4, 0)) * .040)[:, None]; put(M + '146-thunder.wav', 25, .45, L=2.2)
    for k, b in enumerate([9, 10, 11, 12, 25, 26, 27, 28, 28.5, 29, 29.5, 30, 30.5]): put(OG + ('splash-2.mp3', 'splash-3.mp3')[k % 2], b, .42, L=.45); put(im + 'footstep_concrete_00%d.mp3' % (k % 4), b, .50)
    for b in (14.5, 15.5): put(OG + 'breath-2.mp3', b, .22, L=.5)
    for b in (33, 34, 35): put(im + 'impactPunch_medium_00%d.mp3' % (b % 3), b, .40); put(OG + 'breath-2.mp3', b - .4, .24, L=.35, rate=1.15)
    put(im + 'impactPunch_heavy_002.mp3', 16, 1.1); put(im + 'impactSoft_heavy_001.mp3', 16, .7); put(im + 'impactPlank_medium_002.mp3', 16.01, .6); boom(16, 34, 75, 4.5, 1.2, .85); put(im + 'impactPlank_medium_003.mp3', 16.3, .3); put(OG + 'breath-2.mp3', 16.45, .22, L=.6, rate=.8)
    [boom(b, 50, 30, 15, .25, .55) for b in (15, 15.17, 15.5, 15.67)]; o += (np.sin(2 * np.pi * 2600 * T_) * E((15.98, 0), (16.02, .035), (17, .010), (17.4, 0)))[:, None]
    # tricks: drain, gap, drop | rewind, gap, bigger drop
    put(M + '140-riser.wav', 7.1, .20, L=.92); put(M + '012-reverse-whoosh.wav', 8.05, .45, L=.42); put(M + '142-downlifter.wav', 8.45, .22, L=.22)
    for b, g in ((9, 1.), (25, 1.25), (41, 1.15)): boom(b, 38, 95, 4.0, 1.4, .60 * g); put(M + '023-hit-cinematic.wav', b, .50 * g, L=1.6); put(im + 'impactPunch_heavy_003.mp3', b, .55 * g)
    for b, g in ((10, .35), (11, .32), (12, .35), (26, .30), (27, .30), (28, .55), (14, .32), (33, .28), (34, .28), (35, .32)): put(M + '0%d-punch.wav' % (25 + int(b * 4) % 4), b, g); boom(b, 46, 60, 9, .4, g * .7)
    put(M + '002-whoosh-fast.wav', 27.7, .45); put(im + 'impactSoft_medium_001.mp3', 43, .35)
    x = rd(M + '153-footsteps.wav'); tp = np.concatenate([rd(M + '161-water-pour.wav')[:int(.3 * SR)], rd(im + 'impactGlass_heavy_001.mp3')[:int(.5 * SR)]])[::-1]; tp = tp / abs(tp).max(); q = np.arange(int(.86 * BT * SR)); tp = tp[np.clip((q * 1.7).astype(int), 0, len(tp) - 1)] * (.3 + .7 * np.sin(2 * np.pi * 27 * (q / SR) ** 1.2) ** 2)[:, None] * np.linspace(.3, 1, len(q))[:, None]; i = int((WIN + 23.9 * BT) * SR); o[i:i + len(tp)] += tp * .40; put(M + '138-riser.wav', 23.55, .30, L=.6); put(M + '011-reverse-whoosh.wav', 24.0, .45, L=.38)
    # the pieces
    for h, g in ((13, .8), (31, .9), (36, 1.), (41, 1.15)): put(M + '011-reverse-whoosh.wav', h - .9, .20, L=.45) if h != 41 else None; put(M + '002-whoosh-fast.wav', h - .55, .34) if h != 41 else None; put(im + 'impactGlass_heavy_00%d.mp3' % (h % 5), h, .62 * g); put(im + 'impactPunch_heavy_00%d.mp3' % (h % 4), h, .55 * g); boom(h, 44, 80, 6, .9, .42 * g)
    [(put(im + 'impactGlass_medium_00%d.mp3' % k, b, .5), boom(b, 44, 60, 8, .5, .4)) for k, b in ((1, 37), (3, 38))]
    for d in (13.5, 32.4): put(M + '001-whoosh-fast.wav', d, .40)
    put(M + '031-glass-break.wav', 17.05, .60); put(M + '032-glass-break.wav', 17.5, .40, lp=5000); [put(im + 'impactGlass_light_00%d.mp3' % (k % 5), 17.6 + .31 * k, .20) for k in range(4)]
    put(im + 'impactGlass_light_003.mp3', 24.1, .35); put(M + '139-riser.wav', 23.2, .16, L=.9)
    # voice in the piece of glass
    def voice(f, s, e, b, g, wet, dr=1.3):
        x = rd(RAW + f, 1)[int(s * SR):int(e * SR), 0]; q = int(.012 * SR); x = x.copy(); x[:q] *= np.linspace(0, 1, q); x[-q * 3:] *= np.linspace(1, 0, q * 3); x = np.pad(np.tanh(x / abs(x).max() * dr) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * wet * x[:-q]
        i = int((WIN + b * BT) * SR); o[i:i + len(y)] += y[:N - i][:, None]
    voice('tired_a.mp3', .12, 1.85, 17.35, .85, .6); voice('tired_a.mp3', 2.42, 3.82, 21.0, .90, .6); voice('yesdad_a.mp3', 1.66, 2.70, 50.4, .85, .2, 1.1)
    # silence before the last piece: only the ring and his heart
    o += (np.sin(2 * np.pi * 2100 * T_) * E((38.1, 0), (38.6, .016), (40.95, .030), (41, 0)))[:, None]; [boom(b, 48, 30, 14, .3, .55) for b in (38.5, 38.75, 39.5, 39.75, 40.4, 40.62)]; put(M + '139-riser.wav', 39.4, .12, L=.78)
    put(G + 'rpg-audio/cloth1.mp3', 42.4, .40); put(G + 'rpg-audio/cloth2.mp3', 43.0, .40)
    # dad
    put(M + '159-knock.wav', 44.55, .40, L=.7); put(M + '147-door-open.wav', 45.4, .45, L=1.2); [put(im + 'footstep_wood_00%d.mp3' % (k % 4), b, .28) for k, b in enumerate((47.1, 47.9, 49.6, 50.4, 51.2, 51.5))]; put(G + 'rpg-audio/cloth3.mp3', 52.6, .45)
    import firesky as FS
    for sh in FS.END: bb_ = 57 + sh['t0'] / BT; far = sh.get('far', 0); boom(bb_, 40, 70, 4.5, 1.1, .16 + .42 * (sh['r'] - .15) * (1 - .5 * far)); (put(M + '185-fireworks.wav', bb_, .26, L=1.6) if not far else None)
    # song: hidden splices where it is muffled or silent
    S_ = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); sg = np.zeros((N, 2))
    for b0, b1, at in ((7, 17.4, 51.31 - 2 * BT), (17.4, 23, 35.13 + 36.4 * BT), (23, 38, 67.48 - 2 * BT), (40.99, 45, 51.31 - .01 * BT), (45, 49, 4.80), (49, 53, 33.11), (53, 64.2, 35.13)):
        i, j = int((WIN + b0 * BT) * SR), min(N, int((WIN + b1 * BT) * SR)); x = S_[int(at * SR):][:j - i].copy(); q = int(.012 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-q:] *= np.linspace(1, 0, q)[:, None]; sg[i:i + len(x)] += x
    f = np.fft.rfftfreq(N, 1 / SR); lo = np.fft.irfft(np.fft.rfft(sg, axis=0) / (1 + (f / 380) ** 4)[:, None], N, axis=0); op = E((7, 0), (8.4, .35), (8.45, 0), (8.97, 0), (8.98, 1), (14.9, 1), (15.1, .12), (15.9, 0), (24.95, 0), (24.97, 1), (70, 1))[:, None]; g = E((1.5, 0), (6.95, 0), (7.1, .26), (8.4, .40), (8.55, 0), (8.97, 0), (8.985, .58), (15, .52), (15.9, .40), (15.98, .30), (16.0, 0), (17.6, 0), (18.5, .10), (22.9, .11), (23.1, .22), (24.3, .34), (24.74, .36), (24.77, 0), (24.97, 0), (24.985, .62), (31, .60), (32.4, .50), (33, .58), (37.95, .58), (38, 0), (40.98, 0), (41, .58), (44.6, .46), (45, .62), (47.4, .50), (50, .46), (52.4, .48), (52.97, .5), (53, .52), (62.8, .50), (63.95, 0))
    o += (lo * (1 - op) + sg * op) * g[:, None]; o = np.tanh(o * .98) * .70; c = int(.05 * SR); i = n0; o[:i] = a0[:i]; 
    if len(a0) > i: j = min(len(a0), i + c); w = np.linspace(1, 0, j - i)[:, None]; o[i:j] = a0[i:j] * w + o[i:j] * (1 - w)
    k = int(.15 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
if __name__ == '__main__':
    if os.environ.get('MY_SND'): a = audio(); a.astype(np.float32).tofile(OUT + '.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', OUT + '.f32', OUT]); os.remove(OUT + '.f32'); print('per second', [round(20 * math.log10(np.sqrt((a[i:i + SR] ** 2).mean()) + 1e-6)) for i in range(0, len(a), SR)], 'peak', round(float(abs(a).max()), 2)); sys.exit()
    I0, I1 = [int(q) for q in sys.argv[3].split(',')]; I1 = min(I1, int(END * FPS)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(I0, I1): p.stdin.write(frame(i / FPS + 1e-9).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
