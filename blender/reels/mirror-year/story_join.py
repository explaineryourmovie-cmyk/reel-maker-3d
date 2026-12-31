"""THE WHOLE REEL: cut_join.py up to WIN!, then the story (story.py). python3 story_join.py PICDIR OUT.mp4 from,to | MY_SND=1 python3 story_join.py PICDIR OUT.wav | MY_W=540 small.
The trick: what he just did (the running picture itself) closes into a piece of glass, flies into the broken mirror and slams in on the beat; then another hole lights up with what he does next and we go through it."""
import sys, os
import cut_join as CJ
from cut_join import *
import glass as GL, story_need as SN
from glass import BT
W, H, FPS = CJ.W, CJ.H, CJ.FPS; S0 = WIN + 1.5 * BT; END = WIN + 56.95 * BT; BV = lambda v: (v - WIN) / BT
def grab(n):
    im = CJ.load(n); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
scene = lambda b: grab(SN.num(b)); mirror = lambda b: grab(SN.num(b, True)); DADPIC = 2035
FLY = {13: (.62, lambda b: scene(min(b, 12.97))), 29: (.62, lambda b: scene(min(b, 28.97))), 33: (.62, lambda b: scene(min(b, 32.97))), 36: (.62, lambda b: scene(min(b, 35.97))), 37: (.86, lambda b: grab(DADPIC + int((b - 36.1) * BT * 30)))}   # the last piece shows who he does it for
def easeio(x): return CJ.SM(x)
def piece(base, foot, ids, b, k, al=1., spin=0.):
    """k = 0: the footage fills the screen, 1: it sits in its place in the mirror"""
    P = [(x * W, y * H) for x, y in GL.screen(GL.poly(ids), GL.cam(b))]; xs, ys = [p[0] for p in P], [p[1] for p in P]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; bw, bh = max(xs) - min(xs), max(ys) - min(ys); h1 = max(bh, bw * 16 / 9) * 1.04
    hh = math.exp(math.log(H) * (1 - k) + math.log(h1) * k); X, Y = W / 2 * (1 - k) + cx * k, H / 2 * (1 - k) + cy * k; g = hh / h1; m = 1 + 2.6 * (1 - k) ** 1.6; ro = spin * math.sin(math.pi * k); c, s = math.cos(ro), math.sin(ro); Q = [(X + ((x - cx) * c - (y - cy) * s) * g * m, Y + ((x - cx) * s + (y - cy) * c) * g * m) for x, y in P]
    z = H / hh; pw, ph = W // 2, H // 2; big = Image.fromarray(np.pad(np.asarray(foot), ((ph, ph), (pw, pw), (0, 0)), 'reflect')); f = big.transform((W, H), Image.AFFINE, (z * c, z * s, pw + W / 2 - z * (c * X + s * Y), -z * s, z * c, ph + H / 2 - z * (-s * X + c * Y)), Image.BICUBIC); q2 = 2; M = Image.new('L', (W * q2, H * q2), 0); ImageDraw.Draw(M).polygon([(x * q2, y * q2) for x, y in Q], fill=255); M = M.resize((W, H), Image.LANCZOS)
    if al < 1: return Image.composite(f, base, M.point(lambda v: int(v * al)))
    sh = ImageChops.offset(M.filter(ImageFilter.GaussianBlur(W / 40)), int(W * .02 * (1 - k)), int(W * .05 * (1 - k))); o = Image.composite(Image.new('RGB', (W, H)), base, sh.point(lambda v: int(v * .7))); o = Image.composite(f, o, M); E_ = Image.new('L', (W * q2, H * q2), 0); ImageDraw.Draw(E_).line([(x * q2, y * q2) for x, y in Q + Q[:2]], fill=255, width=max(2, int(W * .0055 * q2 * (1 + .8 * (1 - k)))), joint='curve'); E_ = E_.resize((W, H), Image.LANCZOS)
    return Image.composite(Image.new('RGB', (W, H), (214, 238, 246)), o, E_.point(lambda v: int(v * .9)))
def flash(im, f): return Image.eval(im, lambda q: int(q + (255 - q) * f)) if f > .01 else im
def dim(im, k): return Image.eval(im, lambda q: int(q * k)) if k < .995 else im
def base(b):
    hits = [h for h in FLY if h <= b]; last = max(hits) if hits else None; nxt = min([h for h in FLY if h > b] or [99])
    if nxt < 99 and b >= nxt - FLY[nxt][0]:
        L, src = FLY[nxt]; k = (b - nxt + L) / L; k = k ** 1.7 if nxt < 37 else easeio(k * .9) * .86 + .14 * k ** 6 * 1.0; 
        return piece(mirror(b), src(b), GL.HIT[nxt], b, min(1, k), spin=.22 if nxt != 37 else -.30)
    d = next((d for d in GL.DIVE if d - .12 <= b < d + .5), None)
    if d: q = (b - d + .12) / .62; im = mirror(b); return piece(im, scene(max(b, {13.5: 13.5, 29.5: 29.5, 33.5: 33.5}[d])), (GL.DIVE[d],), b, 1 - max(0, (q - .22) / .78) ** 1.9, al=min(1, q / .2) if q < .2 else 1.)
    if last and last < 37 and (b < last + .5 or 36 <= b < 37): 
        im = mirror(b); u = b - last; return piece(im, FLY[last][1](last - .03), GL.HIT[last], b, 1., al=max(0, 1 - u / .42)) if u < .42 else im
    if 17 <= b < 18: return mirror(b)
    return scene(b)
TXT = [(41.15, 43.2, 'one year later', 44, .10), (17.35, 20.55, 'ARE YOU ALREADY\nTIRED?', 60, .13), (21.5, 24.35, 'DID YOU\nFORGET?', 66, .13), (43.4, 45.9, 'Are you\nwinning, son?', 60, .12), (46.35, 48.3, 'Yes, dad.', 66, .12)]
def frame(v):
    if v < S0: return CJ.frame(v)
    b = BV(v); im = base(b); z, cx, cy = 1., .5, .5
    for h in (9, 13, 25, 29, 33, 36, 37, 49): u = (b - h) * BT; z += (.075 if h in (9, 25, 37) else .045 if h < 40 else 0) * math.exp(-u * 8) if u >= 0 else 0
    for h in (13, 16.62, 29, 33, 36, 37): u = (b - h) * BT; cx += .010 * math.sin(95 * u) * math.exp(-u * 11) if u >= 0 else 0; cy += .007 * math.cos(83 * u) * math.exp(-u * 11) if u >= 0 else 0
    if z > 1.002 or cx != .5: im = CJ.pan(im, z + .012, cx, cy)
    fl = sum(a * math.exp(-(b - h) * BT * 17) for h, a in ((9, .28), (13, .22), (25, .34), (29, .22), (33, .22), (36, .18), (37, .75)) if b >= h); im = flash(im, fl)
    if b < 2.1: im = dim(im, CJ.SM((b - 1.45) / .6))
    if b > 56.45: im = dim(im, 1 - CJ.SM((b - 56.45) / .55))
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
    put(M + '185-fireworks.wav', 1.9, .30, lp=900); [boom(b, 46, 60, 6, .8, .16) for b in (1.55, 2.2, 2.95, 3.5, 4.3)]; put(OG + 'breath-2.mp3', 1.8, .30, L=1.2); put(im + 'impactGlass_light_002.mp3', 3.75, .34)
    for b in (5.0, 5.99): q = np.arange(int(.28 * SR)) / SR; z = np.sin(2 * np.pi * 160 * q) + .5 * np.sin(2 * np.pi * 320 * q); i = int((WIN + b * BT) * SR); o[i:i + len(q)] += (z * .17)[:, None]
    put(M + '161-water-pour.wav', 7.5, .42, L=.85); put(im + 'impactGlass_light_001.mp3', 7.1, .25)
    # rain, steps, breath
    rain = np.stack([band(500, 7000, -.35) for _ in 'lr'], 1); o += rain * (E((8.95, 0), (9, 1), (12.6, 1), (13, .1), (13.4, 0), (24.95, 0), (25, 1), (28.6, 1), (29, .1), (29.4, 0), (33.5, 0), (33.7, 1), (35.7, 1), (36, 0)) * .040)[:, None]; put(M + '146-thunder.wav', 25, .45, L=2.2)
    for b0, b1 in ((9, 13), (25, 29), (33.5, 36)):
        for k in range(12):
            b = b0 + k / 1.5
            if b < b1 - .1: put(OG + ('splash-2.mp3', 'splash-3.mp3')[k % 2], b, .26, L=.35); put(im + 'footstep_concrete_00%d.mp3' % (k % 4), b, .30)
    for b in (14.5, 15.5): put(OG + 'breath-2.mp3', b, .22, L=.5)
    for b in (30, 31, 32): put(im + 'impactPunch_medium_00%d.mp3' % (b % 3), b, .40); put(OG + 'breath-2.mp3', b - .4, .24, L=.35, rate=1.15)
    put(im + 'impactPunch_heavy_002.mp3', 16.62, .85); boom(16.62, 40, 60, 6, .9, .5)
    # the pieces
    for h, g in ((13, .8), (29, .9), (33, 1.), (36, .8), (37, 1.15)): put(M + '011-reverse-whoosh.wav', h - .9, .20, L=.45) if h != 37 else None; put(M + '002-whoosh-fast.wav', h - .55, .34) if h != 37 else None; put(im + 'impactGlass_heavy_00%d.mp3' % (h % 5), h, .62 * g); put(im + 'impactPunch_heavy_00%d.mp3' % (h % 4), h, .55 * g); boom(h, 44, 80, 6, .9, .42 * g)
    for d in (13.5, 29.5, 33.5): put(M + '001-whoosh-fast.wav', d, .40)
    put(M + '031-glass-break.wav', 17.05, .60); put(M + '032-glass-break.wav', 17.5, .40, lp=5000); [put(im + 'impactGlass_light_00%d.mp3' % (k % 5), 17.6 + .31 * k, .20) for k in range(4)]
    put(im + 'impactGlass_light_003.mp3', 24.1, .35); put(M + '139-riser.wav', 23.2, .16, L=.9)
    # voice in the piece of glass
    def voice(f, s, e, b, g, wet, dr=1.3):
        x = rd(RAW + f, 1)[int(s * SR):int(e * SR), 0]; q = int(.012 * SR); x = x.copy(); x[:q] *= np.linspace(0, 1, q); x[-q * 3:] *= np.linspace(1, 0, q * 3); x = np.pad(np.tanh(x / abs(x).max() * dr) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * wet * x[:-q]
        i = int((WIN + b * BT) * SR); o[i:i + len(y)] += y[:N - i][:, None]
    voice('tired_a.mp3', .12, 1.85, 17.35, .85, .6); voice('tired_a.mp3', 2.42, 3.82, 21.5, .90, .6); voice('yesdad_a.mp3', 1.66, 2.70, 46.4, .85, .2, 1.1)
    # silence before the last piece: only the ring and his heart
    o += (np.sin(2 * np.pi * 2100 * T_) * E((36.1, 0), (36.4, .020), (36.95, .030), (37, 0)))[:, None]; [boom(b, 48, 30, 14, .3, .55) for b in (36.25, 36.5)]
    put(G + 'rpg-audio/cloth1.mp3', 38.4, .40); put(G + 'rpg-audio/cloth2.mp3', 39.0, .40)
    # dad
    put(M + '159-knock.wav', 40.55, .40, L=.7); put(M + '147-door-open.wav', 41.4, .45, L=1.2); [put(im + 'footstep_wood_00%d.mp3' % (k % 4), b, .28) for k, b in enumerate((43.1, 43.9, 45.6, 46.4, 47.2, 47.5))]; put(G + 'rpg-audio/cloth3.mp3', 48.6, .45)
    import firesky as FS
    for sh in FS.END: bb_ = 51 + sh['t0'] / BT; far = sh.get('far', 0); boom(bb_, 40, 70, 4.5, 1.1, .16 + .42 * (sh['r'] - .15) * (1 - .5 * far)); (put(M + '185-fireworks.wav', bb_, .26, L=1.6) if not far else None)
    # song: hidden splices where it is muffled or silent
    S_ = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); sg = np.zeros((N, 2))
    for b0, b1, at in ((1.5, 24.98, 35.13 + 4.5 * BT), (24.98, 36, 53.33 - .02 * BT), (36.99, 41, 59.39 - .01 * BT), (41, 45, 4.80), (45, 49, 33.11), (49, 57, 35.13)):
        i, j = int((WIN + b0 * BT) * SR), min(N, int((WIN + b1 * BT) * SR)); x = S_[int(at * SR):][:j - i].copy(); q = int(.012 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-q:] *= np.linspace(1, 0, q)[:, None]; sg[i:i + len(x)] += x
    f = np.fft.rfftfreq(N, 1 / SR); lo = np.fft.irfft(np.fft.rfft(sg, axis=0) / (1 + (f / 380) ** 4)[:, None], N, axis=0); op = E((8.95, 0), (9, 1), (16.55, 1), (16.7, 0), (24.95, 0), (25, 1), (60, 1))[:, None]; g = E((1.5, 0), (5, 0), (7, .16), (8.6, .30), (8.7, .02), (8.97, 0), (9, .47), (16.6, .47), (16.7, .30), (17.3, .15), (24.3, .16), (24.6, .03), (24.96, 0), (25, .50), (35.97, .50), (36, 0), (36.98, 0), (37, .46), (40.8, .40), (41, .62), (43.4, .50), (46, .46), (48.4, .48), (48.97, .5), (49, .48), (55.8, .48), (56.95, 0))
    o += (lo * (1 - op) + sg * op) * g[:, None]; o = np.tanh(o * .98) * .70; c = int(.05 * SR); i = n0; o[:i] = a0[:i]; 
    if len(a0) > i: j = min(len(a0), i + c); w = np.linspace(1, 0, j - i)[:, None]; o[i:j] = a0[i:j] * w + o[i:j] * (1 - w)
    k = int(.15 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
if __name__ == '__main__':
    if os.environ.get('MY_SND'): a = audio(); a.astype(np.float32).tofile(OUT + '.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', OUT + '.f32', OUT]); os.remove(OUT + '.f32'); print('per second', [round(20 * math.log10(np.sqrt((a[i:i + SR] ** 2).mean()) + 1e-6)) for i in range(0, len(a), SR)], 'peak', round(float(abs(a).max()), 2)); sys.exit()
    I0, I1 = [int(q) for q in sys.argv[3].split(',')]; I1 = min(I1, int(END * FPS)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(I0, I1): p.stdin.write(frame(i / FPS + 1e-9).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
