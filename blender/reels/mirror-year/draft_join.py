"""phone, words, firework sky and rough sound on the pictures of draft.py. python3 draft_join.py PICDIR OUT.mp4 PACKDIR"""
import sys, os, subprocess, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../tools')
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from live_chat import Chat, chat_sound
D, OUT, PK = sys.argv[1:4]; FPS, W, H, SR = int(os.environ.get('MY_FPS', 24)), 720, 1280, 48000; DROP = 18.2; B_ = 60 / 118.69
CH = Chat(name='Dad', heart=False, status='online', clock='23:59', batt=.04, show=(1.32, 6.4), size=.98, old=[('them', 'Call me when you can.', '18:20'), ('them', 'Happy New Year in advance ❤', '21:05')],
          ev=[('in', 1.55, 'Are you winning, son?', '23:59'), ('type', 2.2, 3.35, 'no dad, im not okay'), ('del', 4.05, 4.5), ('type', 4.65, 4.95, 'Yes dad.'), ('send', 5.1, '23:59'), ('ticks', 5.2, 2), ('ticks', 5.3, 3), ('dots', 5.42, 6.1)], cam=[(1.32, 1., 'card'), (5.42, 1.045, 'card')])
from times import OLD, at, vid, black, CUT, BACK, L as DADL, DX, END, DUR, BURST
FINAL = os.environ.get('MY_FINAL', '0') != '0'   # 1080 pictures, one per video frame
if FINAL: W, H = (540, 960) if os.environ['MY_FINAL'] == '540' else (1080, 1920)
F = lambda z: ImageFont.truetype(HERE + '/../../tools/fonts/MontserratXB.ttf', int(z * W / 720))
VO = os.environ.get('MY_VOICE', '4')   # 1 disgusted whisper -> raw scream, 2 demon + 'He knows', 3 hurt, close to tears, 4 = 3 with 'You have to fucking win' (Anisagi's pick)
WORDS = [(12.55, 14.5, 'YOU TOLD\nYOUR FATHER', 62, .78), (14.72, 16.0, "YOU'RE WINNING.", 66, .80), (18.2, 18.66, 'THEN', 170, .80), (18.7, 19.17, 'F**KING', 135, .80), (19.2, 19.71, 'WIN!', 225, .80)] + [(DROP - k * B_, DROP - k * B_ + .42, str(k), 230, .17) for k in (3, 2, 1)]
if VO == '2': WORDS[0] = (12.6, 14.0, 'HE KNOWS', 78, .80); WORDS[1] = (14.72, 16.0, "YOU'RE NOT\nWINNING.", 66, .78)
if VO == '4': WORDS[2] = (18.0, 18.66, 'YOU HAVE TO', 84, .80); WORDS[-1] = (DROP - B_, 17.93, '1', 230, .17)
LAY = {}
def words(im, t):
    """every word is drawn once, big, and then moved in parts of a pixel: comes up in .2 s with a small overshoot, keeps growing slowly, goes out in .08 s. Nothing jumps, nothing stands still"""
    for a, b, s, z, y in WORDS:
        if a <= t < b:
            if s not in LAY:
                f = F(z * 1.25); L = s.split('\n'); q = Image.new('RGBA', (int(W * 1.25), int((len(L) + .8) * z * 1.1 * 1.25 * W / 720)), (8, 8, 12, 0)); d = ImageDraw.Draw(q); [d.text((q.width / 2, (i + .9) * z * 1.1 * 1.25 * W / 720), l, font=f, fill=(255, 255, 255), stroke_width=int(max(5, z // 12) * 1.25 * W / 720), stroke_fill=(8, 8, 12), anchor='mm') for i, l in enumerate(L)]; LAY[s] = q.convert('RGBa')
            q = LAY[s]; u = min(1, (t - a + .012) / .20); k = 1 - (1 - u) ** 3 * .34 + .035 * math.sin(math.pi * u) + .05 * (t - a); al = min(1, (t - a + .034) / .067) * min(1, (b - t) / .08); g = 1.25 / k; cy = H * y; p = q.transform((W, H), Image.AFFINE, (g, 0, q.width / 2 - g * W / 2, 0, g, .9 * z * 1.1 * 1.25 * W / 720 - g * cy), Image.BICUBIC)
            if al < 1: p = Image.blend(Image.new('RGBa', p.size), p, al)
            im = ImageChops.add(ImageChops.multiply(im, Image.merge('RGB', [p.split()[3].point(lambda v: 255 - v)] * 3)), Image.merge('RGB', p.split()[:3]))
    return im
have = sorted(int(f[1:5]) for f in os.listdir(D) if len(f) == 9)
def audio():
    DUR = END
    def rd(f, ch=2, a=()): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *a, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
    N = int(DUR * SR); o = np.zeros((N, 2), np.float32); T = np.arange(N) / SR
    def put(f, t, g, ch=2, L=None, a=()):
        x = rd(f, 2, a); x = x if L is None else x[:int(L * SR)]; x = np.tanh(x / max(1e-3, abs(x).max()) * 3.2) * g; q = min(len(x), int(.05 * SR)); x[-q:] *= np.linspace(1, 0, q)[:, None]; i = int(t * SR); x = x[:N - i]; o[i:i + len(x)] += x
    M = PK + '/media-cut-workbench-sounds-sfx-0.1.0/package/audio/'; G = PK + '/game-sound-effects-0.2.6/package/public/sounds/'; SD = '/mnt/project-files/reels/did-you-eat/sound/'; im = G + 'impact-sounds/'
    put(G + 'interface-sounds/click_001.mp3', 0, .8); put(M + '001-whoosh-fast.wav', .0, .4); put(M + '001-whoosh-fast.wav', .62, .3); put(M + '001-whoosh-fast.wav', 8.55, .3); put(M + '032-glass-break.wav', 8.95, .8); put(M + '031-glass-break.wav', 8.98, .4)
    [put(im + 'footstep_%s_00%d.mp3' % ('wood' if os.path.exists(im + 'footstep_wood_000.mp3') else 'grass', k % 4), t_, .6) for k, t_ in enumerate((9.49, 9.79, 10.08, 10.37, 10.57, 10.82))]; put(im + 'impactPunch_heavy_001.mp3', 9.96, .8); put(SD + 'door.wav', 9.98, .8); put(im + 'impactPunch_heavy_000.mp3', 11.03, .9); put(im + 'impactPlate_heavy_001.mp3', 11.03, .4); put(SD + 'splash.wav', 11.3, .35, L=.7); put(SD + 'splash.wav', 11.85, .25, L=.5)
    r = np.random.default_rng(1)
    for t in (12.2, 13.55, 14.1, 15.9): n = int(.12 * SR); q = np.arange(n) / SR; o[int(t * SR):int(t * SR) + n] += (np.sin(2 * np.pi * (900 + 2600 * q) * q) * np.exp(-q * 45) * .16)[:, None]   # tap drips
    RAW = '/mnt/project-files/reels/mirror-year/audio/raw/'
    def voice(f, s, e, t, g, dr=2.2, wet=1.):   # tiled-room echo
        x = rd(RAW + f, 1)[int(s * SR):int(e * SR), 0]; q = int(.01 * SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); x = np.pad(np.tanh(x / abs(x).max() * dr) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * wet * x[:-q]
        i = int(t * SR); y = y[:N - i]; o[i:i + len(y)] += y[:, None] * .9
    if VO == '0':
        voice('told_father.mp3', .02, 3.12, 12.55, .95); voice('then_fwin_a.mp3', .05, .42, DROP - .02, 1.25, 3.5, .7); voice('then_fwin_a.mp3', .57, 1.20, 18.69, 1.3, 3.5, .7); voice('then_fwin_a.mp3', 1.21, 1.95, 19.2, 1.4, 4., .9)
    rng = np.random.default_rng(5); c3 = rd(RAW + 'count_321.mp3', 1)[:, 0]   # the city outside: one shout, 14 people (other pitch, time, side), muffled by the wall
    for k, (s, e) in ((3, (.08, .66)), (2, (1.08, 1.66)), (1, (1.92, 2.55))):
        for j in range(14):
            x = c3[int(s * SR):int(e * SR)]; p = rng.uniform(.80, 1.45); x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x); w_ = 26; x = np.convolve(x, np.ones(w_) / w_, 'same'); x = x / abs(x).max() * .15 * (1.25 - .15 * k); i = int((DROP - k * B_ - .03 + rng.uniform(0, .07)) * SR); pan = rng.uniform(.25, .75)
            for d, g in ((0, 1), (.09, .4), (.19, .22)): h = i + int(d * SR); y = x[:N - h]; o[h:h + len(y)] += np.stack([y * (1 - pan), y * pan], 1) * 2 * g
    for k, g in ((3, .6), (2, .75), (1, .9)):
        n = int(1.0 * SR); t = np.arange(n) / SR; f = 52 + 70 * np.exp(-t * 28); x = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)) * g; i = int((DROP - k * B_) * SR); x = x[:N - i]; o[i:i + len(x)] += x[:, None] * .8
    if VO != '0': o[int((17.93 if VO != '4' else 17.86) * SR):int(18.185 * SR)] *= 0   # the room stops breathing before the scream
    for k, t in enumerate((18.2, 18.705, 19.21)): put(im + 'impactPunch_heavy_00%d.mp3' % k, t, .9); put(im + 'impactGlass_heavy_00%d.mp3' % k, t, .5 + .15 * k); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', t, .35, L=.5)
    put(M + '032-glass-break.wav', 19.71, 1.); put(M + '031-glass-break.wav', 19.73, .7); put(im + 'impactGlass_heavy_004.mp3', 19.71, .8); put(im + 'impactPunch_heavy_003.mp3', 19.71, 1.)
    gb = rd(M + '031-glass-break.wav', 2); gb = gb / abs(gb).max(); rg = np.random.default_rng(8)
    for k in range(16):   # time stands still: single pieces ringing in the dark
        t = 19.98 + .045 * k + rg.uniform(0, .03); n = int(.5 * SR); q = np.arange(n) / SR; fr = rg.uniform(2300, 6200); p_ = rg.uniform(.2, .8); x = (np.sin(2 * np.pi * fr * q) + .5 * np.sin(2 * np.pi * fr * 2.76 * q)) * np.exp(-q * rg.uniform(9, 18)) * .035; o[int(t * SR):int(t * SR) + n] += np.stack([x * (1 - p_), x * p_], 1) * 2
    n = min(len(gb), int(.62 * SR)); y = gb[:n][::-1] * (np.linspace(0, 1, n) ** 2.2)[:, None] * .75; i = int(21.225 * SR) - n; o[i:i + n] += y   # the glass rushes back
    for t, g in ((20.42, .5), (20.60, .32)): n = int(.22 * SR); q = np.arange(n) / SR; o[int(t * SR):int(t * SR) + n] += (np.sin(2 * np.pi * (48 + 40 * np.exp(-q * 40)) * q) * np.exp(-q * 16) * g)[:, None]   # one heartbeat while time stands still
    for t_, m, c_ in ((21.233, 20, 5200), (21.738, 9, 6400), (22.244, 7, 7200)):   # every piece locks with its own tick
        for k in range(m):
            t = t_ - .17 * (1 - (k / m) ** .7); n = int(.09 * SR); q = np.arange(n) / SR; fr = rg.uniform(.6, 1.2) * c_; p_ = rg.uniform(.15, .85); x = (np.sin(2 * np.pi * fr * q) + rg.normal(0, .5, n) * np.exp(-q * 200)) * np.exp(-q * 55) * (.05 + .10 * k / m); o[int(t * SR):int(t * SR) + n] += np.stack([x * (1 - p_), x * p_], 1) * 2
    t = 21.233 + 6 * B_; put(M + '032-glass-break.wav', t, 1.1); put(M + '031-glass-break.wav', t + .02, .8); put(im + 'impactPunch_heavy_003.mp3', t, 1.1); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', t, 1., L=.6); put(M + '001-whoosh-fast.wav', t, .7)   # the date blows into the lens
    q = np.arange(int(.50 * SR)) / SR; x = np.sin(2 * np.pi * (60 + 500 * q * q) * q) * (q / .5) ** 2.5 * .4; i = int(21.225 * SR) - len(q); o[i:i + len(q)] += x[:, None]
    H_ = [21.233 + k * B_ for k in range(6)]
    for k, t in enumerate(H_[:3]): put(im + 'impactPunch_heavy_00%d.mp3' % k, t, (1.1, 1., .7)[k]); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', t, (1., .8, .5)[k], L=.9); put(im + 'impactGlass_heavy_00%d.mp3' % k, t, .6); put(im + 'impactPlate_heavy_00%d.mp3' % (k + 1), t, .5)
    for t, g in zip(H_[2:], (.6, .45, .5, .95)):   # no fireworks any more: a deep hit in a big empty hall, like a film trailer
        put(G + 'sci-fi-sounds/lowFrequency_explosion_001.mp3', t, g, L=1.); n = int(1.1 * SR); q = np.arange(n) / SR; x = (np.sin(2 * np.pi * 41 * q) + .35 * np.sin(2 * np.pi * 61.5 * q) + .12 * np.sin(2 * np.pi * 123 * q)) * np.exp(-q * 3.2) * np.minimum(1, q / .006) * .55 * g; i = int(t * SR); x = x[:N - i]; o[i:i + len(x)] += x[:, None]
    if VO != '0':   # main take in the middle, second take wide and a little late, a lower twin under both; laid on last so nothing covers it
        f, q1, q2, g1, main, wide, low = {'1': ('v1_volatile.mp3', (.20, 1.95, 12.6), (3.18, 4.35, 14.62), 1.0, ((5.74, 6.22), (6.57, 7.27), (7.47, 8.15)), ((9.28, 9.62), (9.78, 10.40), (10.47, 11.15)), .45),
            '2': ('v2_demon.mp3', (.20, 1.45, 12.6), (2.45, 4.0, 14.62), .95, ((5.08, 5.72), (6.17, 6.86), (10.0, 11.0)), ((8.88, 9.30), (9.44, 9.76), (7.08, 7.9)), .55),
            '3': ('v3_hurt.mp3', (.20, 2.05, 12.55), (2.40, 3.45, 14.62), .85, ((4.93, 5.38), (5.98, 6.62), (6.88, 7.62)), ((8.88, 9.22), (9.38, 10.0), (10.05, 10.95)), .30),
            '4': ('v3_haveto_b.mp3', None, None, .85, ((4.89, 5.84), (6.165, 6.77), (10.52, 11.38)), ((8.84, 9.72), (9.95, 10.52), (6.83, 7.46)), .30)}[VO]
        for (s_, e_, t) in ((q1, q2) if q1 else ((.20, 2.05, 12.55), (2.40, 3.45, 14.62))): voice(f if q1 else 'v3_hurt.mp3', s_, e_, t, g1, 1.6, .55)
        if VO in '34': voice('v3_hurt.mp3', 4.36, 4.92, 17.42, .40, 1.5, .4)   # the sob he swallows right before it breaks out
        X_ = rd(RAW + f, 1)[:, 0]
        def cut(s_, e_, dr): x = X_[int(s_ * SR):int(e_ * SR)].copy(); q = int(.008 * SR); x[:q] *= np.linspace(0, 1, q); q = int(.06 * SR); x[-q:] *= np.linspace(1, 0, q); return np.tanh(x / np.percentile(abs(x), 99) * dr)
        def fast(x, k): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'atempo=%.3f' % k, '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
        def lay(x, t, gl, gr):
            y = np.pad(x, (0, int(.9 * SR))); z = y.copy()
            for d, k in ((.023, .22), (.041, .18), (.083, .13), (.17, .11), (.31, .07), (.47, .04)): q = int(d * SR); z[q:] += k * y[:-q]
            i = int(t * SR); o[i:i + len(z)] += np.stack([z * gl, z * gr], 1)
        for k, t in enumerate((18.2, 18.705, 19.21)):
            i = int(t * SR); n = int(.42 * SR); o[i + int(.05 * SR):i + n] *= .45   # the hit opens, then makes room
            m_ = cut(*main[k], 2.6); w_ = cut(*wide[k], 2.0); t0 = t
            if VO == '4' and k == 0: m_, w_ = fast(m_, 1.30), fast(w_, 1.30); t -= .18   # 'you' runs in, HAVE lands on the drop
            if VO == '4' and k == 2: t -= .06
            a_ = 1.0 + .12 * k; lay(m_, t - .02, a_, a_); lay(w_, t - .005, .40 * a_, .12 * a_); lay(np.interp(np.arange(0, len(w_) - 1, .97), np.arange(len(w_)), w_), t + .006, .12 * a_, .40 * a_); lay(np.interp(np.arange(0, len(m_) - 1, .62), np.arange(len(m_)), m_)[:int(.62 * SR)], t - .015, low * a_, low * a_)
    n = int(.13 * SR); q = np.arange(n) / SR; o[int(16.18 * SR):int(16.18 * SR) + n] += (np.sign(np.sin(2 * np.pi * 100 * q)) * .10 * np.random.default_rng(2).uniform(.3, 1, n))[:, None]
    c = chat_sound(CH, DUR, SR); c = c[:N] if c.ndim > 1 else c[:N, None]; c = c[:int(CUT * SR)]; o[:len(c)] += c * 1.3
    dd = np.zeros((int((DADL + 1.2) * SR), 2), np.float32); keep = o; o = dd; N = len(dd)   # dad: thumb, breath, the drop on the glass
    put(M + '001-whoosh-fast.wav', .0, .28); [put(G + 'interface-sounds/click_00%d.mp3' % (1 + k % 3), t, .16, L=.06) for k, t in enumerate(list(np.arange(.95, 1.75, .085)) + [3.12, 3.20, 3.29])]; put(M + '001-whoosh-fast.wav', 1.95, .16)
    for t, g, up in ((1.18, .10, 1), (1.40, .13, 1), (1.66, .10, -1), (2.75, .09, 1)):   # he pulls air in through the nose, lets it go shaking
        n = int((.17 if up > 0 else .30) * SR); z = np.random.default_rng(int(t * 99)).normal(0, 1, n); z = z - np.convolve(z, np.ones(14) / 14, 'same') if up > 0 else np.convolve(z, np.ones(24) / 24, 'same') * 3; q = np.arange(n) / n; ev = (q ** .8 * (1 - q) ** .35 if up > 0 else np.sin(math.pi * q) * (.6 + .4 * np.sin(2 * math.pi * 5 * q))); o[int(t * SR):int(t * SR) + n] += (z * ev * g)[:, None]
    n = int(.22 * SR); q = np.arange(n) / SR; o[int(2.57 * SR):int(2.57 * SR) + n] += (np.sin(2 * np.pi * (700 + 1900 * q) * q) * np.exp(-q * 26) * .42)[:, None]; put(im + 'impactGlass_light_000.mp3' if os.path.exists(im + 'impactGlass_light_000.mp3') else G + 'interface-sounds/click_001.mp3', 2.57, .25)
    o = keep; NV = int((END + DX) * SR); v = np.zeros((NV, 2), np.float32); a_ = int(CUT * SR); v[:a_] = o[:a_]; i = a_; v[i:i + len(dd)] += dd; j = int(BACK * SR); i = int((CUT + DADL) * SR); y = o[j:j + NV - i]; v[i:i + len(y)] += y; o = v; N = NV; T = np.arange(N) / SR
    song = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); s0 = int((35.13 - DROP - DX) * SR); m = song[s0:s0 + N].copy(); k_ = int((21.233 + DX) * SR); m[k_:] = song[int(35.13 * SR):][:N - k_]
    SIL = .07 * (VO == '0'); X = [0, 1, 5.6, CUT + .2, CUT + 2.4, CUT + 2.62, CUT + 3.3, CUT + DADL + .1] + [q + DX for q in (9, 9.1, 10.9, 11.05, 12.2, 16.0, 16.5, 17.84, 17.87, 18.19, 18.2, 19.70, 19.72, 21.22, 21.23, 24.64, 24.67, 25.4)]; Y = [.40, .34, .30, .42, .42, .18, .22, .40, .38, .22, .42, .10, .13, .13, .07, .07, SIL, SIL, .5 - .1 * (VO != '0'), .55 - .1 * (VO != '0'), .0, .0, .72, .72, .0, .0]; o += m * np.interp(T, X, Y)[:, None]
    z = int((24.66 + DX) * SR); y = o[:z][-int(.35 * SR):].copy()   # cut dead: only the echo of the room is left
    o[z:] = 0
    for d, g in ((.0, .22), (.11, .14), (.23, .09), (.36, .05)): i = z + int(d * SR); w_ = (y[::-1] * np.linspace(1, 0, len(y))[:, None] ** 2 * g)[:N - i]; o[i:i + len(w_)] += w_
    o = np.tanh(o * .95) * .66; k = int(.03 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
I0, I1 = [int(q) for q in os.environ.get('MY_PART', '0,99999').split(',')]   # only these frames, no sound: parts run side by side, then concat
wav = OUT + '.f32'; (audio() if I1 > 9999 else np.zeros((SR, 2))).astype(np.float32).tofile(wav)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav, '-c:v', 'libx264', '-crf', '17' if FINAL else '24', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', *(['-shortest'] if I1 > 9999 else ['-an']), OUT], stdin=subprocess.PIPE)
def pic(n): return Image.open(D + '/f%04d.png' % max([q for q in have if q <= n] or have[:1])).convert('RGB')
def zoom(im, z, cx=.5, cy=.5, rot=0):
    """point (cx, cy) of the picture moves to the middle and grows z times"""
    w, h = im.size; im = im.rotate(rot, Image.BICUBIC, center=(cx * w, cy * h)) if rot else im; cw, ch = w / z, h / z; k = 1 if z < 1.02 else min(1, (z - 1) / .5); x = min(max(0, (w - cw) / 2 + k * (cx * w - w / 2)), w - cw); y = min(max(0, (h - ch) / 2 + k * (cy * h - h / 2)), h - ch); return im.crop((x, y, x + cw, y + ch))
R = FPS if FINAL else 12; DP = 2000 if FINAL else 900
dadpic = lambda a: pic(DP + int(min(max(a, 0), DADL - .01) * R + 1e-6))
fpic = lambda t: pic(int(t * R + 1e-6) if FINAL else int(OLD(t) * 12 + 1e-6))
SM = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
for i in range(I0, min(I1, int(DUR * FPS))):
    v = i / FPS; kind, t = at(v)
    if kind == 'dad':
        im = dadpic(t); u = max(0, (t - 3.28) / (DADL - 3.28)); im = zoom(im, 1 + 1.5 * u ** 2.2, .72, .35)   # into the dark glass, out in the son's dark room
        im = im.resize((W, H), Image.LANCZOS)
        if u > 0: im = Image.eval(im, lambda q, k=1 - .75 * u ** 2: int(q * k))
        if t < .13: im = Image.blend(prev, im, min(1, (t + 1 / FPS) / .167))
        p.stdin.write(im.tobytes()); continue
    if BURST <= t:
        a = t - BURST; im = pic(3000 + int(a * R + .5)).resize((W, H), Image.LANCZOS) if not black(t) else Image.new('RGB', (W, H)); f = max(math.exp(-(a - h) * 22) * g for h, g in ((0, .45), (1.523, .5), (2.028, .12), (2.533, .08), (4.05, .22), (4.557, .5)) if a >= h - .01)
        if FINAL and a < .4: im = Image.eval(im, lambda q, g=.84 + .16 * a / .4: int(255 * (q / 255) ** g))
        if f > .02 and not black(t): im = Image.eval(im, lambda q, f=f: int(q + (255 - q) * f))
        p.stdin.write(im.tobytes()); continue
    im = fpic(t)
    if t < .6: im = Image.eval(im, lambda v, k=1 + .45 * (1 - t / .6): int(min(255, v * k)))   # the flame flares
    if BACK <= t < 7.0: u = SM((t - BACK) / .6); im = Image.eval(zoom(im, 1.55 - .55 * u, .42, .62), lambda q, k=.25 + .75 * min(1, (t - BACK) / .3): int(q * k))   # same move goes on, now away from him
    if 14.72 < t < 17.6:   # slow push on him while he talks, lets go when he shrinks
        k = np.interp(t, [14.72, 15.2, 16.6, 17.6], [0, .06, .15, 0]); w, h = im.size; z = 1 + k; cw, ch = w / z, h / z; x, y = (w - cw) * .25, (h - ch) * .30; im = im.crop((x, y, x + cw, y + ch))
    if DROP <= t < 20.7:   # the scream shakes the camera, never still
        u = min(t - q for q in (18.2, 18.705, 19.21, 19.71) if t >= q - 1e-6); w, h = im.size; z = 1.05 + .07 * math.exp(-u * 9); a = (2.0 * (t < 19.7) + .6 + 7 * math.exp(-u * 7)) * w / 360; cw, ch = w / z, h / z; x = min(max(0, (w - cw) / 2 + a * math.sin(91 * t)), w - cw); y = min(max(0, (h - ch) / 2 + a * math.cos(73 * t)), h - ch); im = im.crop((x, y, x + cw, y + ch))
    if FINAL and 10.45 < t < 19.71: im = Image.eval(im, lambda q: int(255 * (q / 255) ** .84))   # phones are dim: open the shadows of the bathroom a little
    im = im.resize((W, H), Image.LANCZOS)
    if t < CUT: im = CH.paint(im, t)
    if 5.42 < t < CUT: u = (t - 5.42) / (CUT - 5.42); im = zoom(im, 2.2 ** (u ** 2.0), .5 + (.622 - .5) * SM(u * 1.6), .5 + (.456 - .5) * SM(u * 1.6), -2.2 * SM(u)).resize((W, H), Image.LANCZOS); prev = im   # through the glass, faster and faster
    if black(t): im = Image.new('RGB', (W, H))
    elif 16.17 < t < 16.30: im = Image.eval(im, lambda v: v // 5)
    im = words(im, t); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); (os.rename(wav, os.environ['MY_SOUND']) if os.environ.get('MY_SOUND') else os.remove(wav))   # MY_SOUND=file keeps the whole raw sound (48 kHz stereo f32) for joining parts
