"""phone, words, firework sky and rough sound on the pictures of draft.py. python3 draft_join.py PICDIR OUT.mp4 PACKDIR"""
import sys, os, subprocess, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../tools')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from live_chat import Chat, chat_sound
D, OUT, PK = sys.argv[1:4]; FPS, W, H, SR = 24, 720, 1280, 48000; DROP = 18.2; B_ = 60 / 118.69
CH = Chat(name='Dad', heart=False, status='online', clock='23:59', batt=.04, show=(1.32, 6.4), size=.98, old=[('them', 'Call me when you can.', '18:20'), ('them', 'Happy New Year in advance ❤', '21:05')],
          ev=[('in', 1.55, 'Are you winning, son?', '23:59'), ('type', 2.2, 3.35, 'no dad, im not okay'), ('del', 4.05, 4.5), ('type', 4.65, 4.95, 'Yes dad.'), ('send', 5.1, '23:59'), ('ticks', 5.2, 2), ('ticks', 5.3, 3), ('dots', 5.42, 6.1)], cam=[(1.32, 1., 'card')])
from times import OLD, at, vid, black, CUT, BACK, L as DADL, DX, END, DUR
FINAL = os.environ.get('MY_FINAL') == '1'   # 1080 pictures, one per video frame
if FINAL: W, H = 1080, 1920
F = lambda z: ImageFont.truetype(HERE + '/../../tools/fonts/MontserratXB.ttf', int(z * W / 720))
WORDS = [(12.55, 14.5, 'YOU TOLD\nYOUR FATHER', 62, .78), (14.72, 16.0, "YOU'RE WINNING.", 66, .80), (18.2, 18.66, 'THEN', 170, .80), (18.7, 19.17, 'F**KING', 135, .80), (19.2, 19.71, 'WIN!', 225, .80), (22.93, 23.72, 'MY TURN.', 80, .86)] + [(DROP - k * B_, DROP - k * B_ + .42, str(k), 230, .17) for k in (3, 2, 1)]
def words(im, t):
    for a, b, s, z, y in WORDS:
        if a <= t < b:
            k = 1.18 - .18 * min(1, (t - a) / .10); f = F(int(z * k)); d = ImageDraw.Draw(im); L = s.split('\n')
            for i, q in enumerate(L): d.text((W / 2, H * y + i * z * 1.1 * W / 720), q, font=f, fill=(255, 255, 255), stroke_width=int(max(5, z // 12) * W / 720), stroke_fill=(8, 8, 12), anchor='mm')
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
    [put(im + 'footstep_%s_00%d.mp3' % ('wood' if os.path.exists(im + 'footstep_wood_000.mp3') else 'grass', k % 4), 9.45 + .17 * k, .5) for k in range(9)]; put(SD + 'door.wav', 10.15, .8); put(im + 'impactPunch_heavy_000.mp3', 11.03, .9); put(im + 'impactPlate_heavy_001.mp3', 11.03, .4); put(SD + 'splash.wav', 11.3, .35, L=.7); put(SD + 'splash.wav', 11.85, .25, L=.5)
    r = np.random.default_rng(1)
    for t in (12.2, 13.55, 14.1, 15.9): n = int(.12 * SR); q = np.arange(n) / SR; o[int(t * SR):int(t * SR) + n] += (np.sin(2 * np.pi * (900 + 2600 * q) * q) * np.exp(-q * 45) * .16)[:, None]   # tap drips
    RAW = '/mnt/project-files/reels/mirror-year/audio/raw/'
    def voice(f, s, e, t, g, dr=2.2, wet=1.):   # tiled-room echo
        x = rd(RAW + f, 1)[int(s * SR):int(e * SR), 0]; q = int(.01 * SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); x = np.pad(np.tanh(x / abs(x).max() * dr) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * wet * x[:-q]
        i = int(t * SR); y = y[:N - i]; o[i:i + len(y)] += y[:, None] * .9
    voice('told_father.mp3', .02, 3.12, 12.55, .95); voice('then_fwin_a.mp3', .05, .42, DROP - .02, 1.25, 3.5, .7); voice('then_fwin_a.mp3', .57, 1.20, 18.69, 1.3, 3.5, .7); voice('then_fwin_a.mp3', 1.21, 1.95, 19.2, 1.4, 4., .9)
    rng = np.random.default_rng(5); c3 = rd(RAW + 'count_321.mp3', 1)[:, 0]   # the city outside: one shout, 14 people (other pitch, time, side), muffled by the wall
    for k, (s, e) in ((3, (.08, .66)), (2, (1.08, 1.66)), (1, (1.92, 2.55))):
        for j in range(14):
            x = c3[int(s * SR):int(e * SR)]; p = rng.uniform(.80, 1.45); x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x); w_ = 26; x = np.convolve(x, np.ones(w_) / w_, 'same'); x = x / abs(x).max() * .15 * (1.25 - .15 * k); i = int((DROP - k * B_ - .03 + rng.uniform(0, .07)) * SR); pan = rng.uniform(.25, .75)
            for d, g in ((0, 1), (.09, .4), (.19, .22)): h = i + int(d * SR); y = x[:N - h]; o[h:h + len(y)] += np.stack([y * (1 - pan), y * pan], 1) * 2 * g
    for k, g in ((3, .6), (2, .75), (1, .9)):
        n = int(1.0 * SR); t = np.arange(n) / SR; f = 52 + 70 * np.exp(-t * 28); x = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)) * g; i = int((DROP - k * B_) * SR); x = x[:N - i]; o[i:i + len(x)] += x[:, None] * .8
    for k, t in enumerate((18.2, 18.705, 19.21)): put(im + 'impactPunch_heavy_00%d.mp3' % k, t, .9); put(im + 'impactGlass_heavy_00%d.mp3' % k, t, .5 + .15 * k); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', t, .35, L=.5)
    put(M + '001-whoosh-fast.wav', 20.2, .7); put(im + 'impactPunch_heavy_001.mp3', 20.72, 1.); put(im + 'impactPlate_heavy_002.mp3', 20.74, .5); put(M + '032-glass-break.wav', 19.71, 1.); put(M + '031-glass-break.wav', 19.73, .7); put(im + 'impactGlass_heavy_004.mp3', 19.71, .8); put(im + 'impactPunch_heavy_003.mp3', 19.71, 1.)
    for k, (t, g) in enumerate(((21.232, .55), (21.737, .65), (22.243, .8), (22.495, .9), (22.748, 1.))):   # every flash = one hit, closer each time
        put(G + 'sci-fi-sounds/lowFrequency_explosion_00%d.mp3' % (k % 2), t, g, L=.45); put(im + 'impactPunch_heavy_00%d.mp3' % (k % 4), t, g * .8); n = int(.05 * SR); o[int(t * SR):int(t * SR) + n] += (np.random.default_rng(k).normal(0, .12, n) * np.linspace(1, 0, n))[:, None]
    q = np.arange(int(1.5 * SR)) / SR; x = np.sin(2 * np.pi * (41 + 9 * q) * q) * (q / 1.5) ** 1.5 * .45; o[int(21.232 * SR):int(21.232 * SR) + len(q)] += x[:, None]
    d1 = rd(RAW + 'my_turn_b.mp3', 1)[:, 0]
    x = d1[int(2.26 * SR):int(3.30 * SR)].copy(); f_ = int(.02 * SR); x[:f_] *= np.linspace(0, 1, f_); x[-f_:] *= np.linspace(1, 0, f_); x = np.tanh(x / abs(x).max() * 2.6); lo = np.interp(np.arange(0, len(x) - 1, .80), np.arange(len(x)), x) * .5; i = int(22.90 * SR); o[i:i + len(x)] += np.stack([x, x * .6], 1); lo = lo[:int(.86 * SR)]; o[i:i + len(lo)] += np.stack([lo * .55, lo], 1)   # right at the ear
    o[int(23.76 * SR):int(24.262 * SR)] *= 0   # nothing at all before the date
    for k, t in enumerate((24.266, 24.771)): put(im + 'impactPunch_heavy_00%d.mp3' % k, t, 1.); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', t, .8, L=.8); put(im + 'impactPlate_heavy_001.mp3', t, .5)
    n = int(.13 * SR); q = np.arange(n) / SR; o[int(16.18 * SR):int(16.18 * SR) + n] += (np.sign(np.sin(2 * np.pi * 100 * q)) * .10 * np.random.default_rng(2).uniform(.3, 1, n))[:, None]
    c = chat_sound(CH, DUR, SR); c = c[:N] if c.ndim > 1 else c[:N, None]; c = c[:int(CUT * SR)]; o[:len(c)] += c * 1.3
    dd = np.zeros((int((DADL + 1.2) * SR), 2), np.float32); keep = o; o = dd; N = len(dd)   # dad: thumb, breath, the drop on the glass
    put(M + '001-whoosh-fast.wav', .0, .28); [put(G + 'interface-sounds/click_00%d.mp3' % (1 + k % 3), t, .16, L=.06) for k, t in enumerate(list(np.arange(.95, 1.75, .085)) + [3.12, 3.20, 3.29])]; put(M + '001-whoosh-fast.wav', 1.95, .16)
    for t, g, up in ((1.18, .10, 1), (1.40, .13, 1), (1.66, .10, -1), (2.75, .09, 1)):   # he pulls air in through the nose, lets it go shaking
        n = int((.17 if up > 0 else .30) * SR); z = np.random.default_rng(int(t * 99)).normal(0, 1, n); z = z - np.convolve(z, np.ones(14) / 14, 'same') if up > 0 else np.convolve(z, np.ones(24) / 24, 'same') * 3; q = np.arange(n) / n; ev = (q ** .8 * (1 - q) ** .35 if up > 0 else np.sin(math.pi * q) * (.6 + .4 * np.sin(2 * math.pi * 5 * q))); o[int(t * SR):int(t * SR) + n] += (z * ev * g)[:, None]
    n = int(.22 * SR); q = np.arange(n) / SR; o[int(2.57 * SR):int(2.57 * SR) + n] += (np.sin(2 * np.pi * (700 + 1900 * q) * q) * np.exp(-q * 26) * .42)[:, None]; put(im + 'impactGlass_light_000.mp3' if os.path.exists(im + 'impactGlass_light_000.mp3') else G + 'interface-sounds/click_001.mp3', 2.57, .25)
    o = keep; NV = int((END + DX) * SR); v = np.zeros((NV, 2), np.float32); a_ = int(CUT * SR); v[:a_] = o[:a_]; i = a_; v[i:i + len(dd)] += dd; j = int(BACK * SR); i = int((CUT + DADL) * SR); y = o[j:j + NV - i]; v[i:i + len(y)] += y; o = v; N = NV; T = np.arange(N) / SR
    song = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); s0 = int((35.13 - DROP - DX) * SR); m = song[s0:s0 + N].copy(); k_ = int((24.266 + DX) * SR); m[k_:] = song[int(35.13 * SR):][:N - k_]
    X = [0, 1, 5.6, CUT + .2, CUT + 2.4, CUT + 2.62, CUT + 3.3, CUT + DADL + .1] + [q + DX for q in (9, 9.1, 10.9, 11.05, 12.2, 16.0, 16.5, 18.19, 18.2, 19.70, 19.72, 24.26, 24.27, 26.2)]; Y = [.40, .34, .30, .42, .42, .18, .22, .40, .38, .22, .42, .10, .13, .13, .07, .07, .5, .55, .0, .0, .66, .66]; o += m * np.interp(T, X, Y)[:, None]
    o = np.tanh(o * .95) * .66; k = int(.03 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
wav = OUT + '.f32'; audio().astype(np.float32).tofile(wav)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav, '-c:v', 'libx264', '-crf', '17' if FINAL else '24', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
def pic(n): return Image.open(D + '/f%04d.png' % max([q for q in have if q <= n] or have[:1])).convert('RGB')
def zoom(im, z, cx=.5, cy=.5, rot=0):
    """point (cx, cy) of the picture moves to the middle and grows z times"""
    w, h = im.size; im = im.rotate(rot, Image.BICUBIC, center=(cx * w, cy * h)) if rot else im; cw, ch = w / z, h / z; k = 1 if z < 1.02 else min(1, (z - 1) / .5); x = min(max(0, (w - cw) / 2 + k * (cx * w - w / 2)), w - cw); y = min(max(0, (h - ch) / 2 + k * (cy * h - h / 2)), h - ch); return im.crop((x, y, x + cw, y + ch))
R = 24 if FINAL else 12; DP = 2000 if FINAL else 900
dadpic = lambda a: pic(DP + int(min(max(a, 0), DADL - .01) * R + 1e-6))
fpic = lambda t: pic(int(t * R + 1e-6) if FINAL else int(OLD(t) * 12 + 1e-6))
SM = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
# the date: his whole year cut to the beat behind it. (picture, middle, size)
YEAR = [('t', .55, .62, .32, 1.7), ('t', 19.35, .5, .3, 1.35), ('t', 7.4, .3, .45, 1.9), ('dad', 1.9, .5, .4, 1.3), ('t', 19.95, .5, .42, 1.15), ('t', 9.05, .5, .5, 1.6), ('dad', 2.85, .5, .5, 1.1), ('t', 18.35, .4, .3, 1.5), ('t', 22.26, .5, .4, 1.2), ('t', 11.4, .5, .45, 1.6), ('t', 20.4, .5, .45, 1.1), ('t', 22.78, .5, .4, 1.15)]
def date(t):
    u = t - 24.266; k = int(u / (B_ / 4)); im = Image.new('RGB', (W, H))
    if u < 3 * B_:
        s_, a, cx, cy, z = YEAR[min(k, 11)]; p_ = fpic(a) if s_ == 't' else dadpic(a); f = u / (B_ / 4) - k; im = zoom(p_, z + .12 * f, cx, cy).resize((W, H), Image.LANCZOS); g = np.asarray(im, np.float32); l = g.mean(2, keepdims=True); g = (l + (g - l) * .55); g = np.clip((g / 255) ** .85 * 1.25, 0, 1) * np.array([(1., .42, .34), (.55, .75, 1.)][(k // 4) % 2]) * 255 * (.62 if k % 4 else .9); im = Image.fromarray(g.astype(np.uint8))
    d = ImageDraw.Draw(im); b = [x for x in (0, B_, 3 * B_) if u >= x - 1e-6][-1]; q = u - b; sh = 16 * math.exp(-q * 9) * W / 720; dx, dy = sh * math.sin(95 * t), sh * math.cos(77 * t); zz = 1 + .55 * math.exp(-q * 16) + .03 * u
    d.text((W / 2 + dx, H * .42 + dy), '31', font=F(330 * (zz if b != B_ else 1 + .03 * u)), fill=(255, 255, 255), stroke_width=int(14 * W / 720), stroke_fill=(6, 6, 10), anchor='mm')
    if u >= B_: d.text((W / 2 - dx, H * .585 + dy), 'DECEMBER', font=F(94 * (zz if b == B_ else 1 + .03 * u)), fill=(255, 255, 255), stroke_width=int(10 * W / 720), stroke_fill=(6, 6, 10), anchor='mm')
    return im
for i in range(int(DUR * FPS)):
    v = i / FPS; kind, t = at(v)
    if kind == 'dad':
        im = dadpic(t); u = max(0, (t - 3.28) / (DADL - 3.28)); im = zoom(im, 1 + 1.5 * u ** 2.2, .72, .35)   # into the dark glass, out in the son's dark room
        im = im.resize((W, H), Image.LANCZOS)
        if u > 0: im = Image.eval(im, lambda q, k=1 - .75 * u ** 2: int(q * k))
        if t < .13: im = Image.blend(prev, im, min(1, (t + 1 / FPS) / .167))
        p.stdin.write(im.tobytes()); continue
    if t >= 24.26: p.stdin.write(date(t).tobytes()); continue
    im = fpic(t)
    if t < .6: im = Image.eval(im, lambda v, k=1 + .45 * (1 - t / .6): int(min(255, v * k)))   # the flame flares
    if BACK <= t < 7.0: u = SM((t - BACK) / .6); im = Image.eval(zoom(im, 1.55 - .55 * u, .42, .62), lambda q, k=.25 + .75 * min(1, (t - BACK) / .3): int(q * k))   # same move goes on, now away from him
    if 14.72 < t < 17.6:   # slow push on him while he talks, lets go when he shrinks
        k = np.interp(t, [14.72, 15.2, 16.6, 17.6], [0, .06, .15, 0]); w, h = im.size; z = 1 + k; cw, ch = w / z, h / z; x, y = (w - cw) * .25, (h - ch) * .30; im = im.crop((x, y, x + cw, y + ch))
    if DROP <= t < 20.7:   # the scream shakes the camera, never still
        u = min(t - q for q in (18.2, 18.705, 19.21, 19.71) if t >= q - 1e-6); w, h = im.size; z = 1.05 + .07 * math.exp(-u * 9); a = (2.0 * (t < 19.7) + .6 + 7 * math.exp(-u * 7)) * w / 360; cw, ch = w / z, h / z; x = min(max(0, (w - cw) / 2 + a * math.sin(91 * t)), w - cw); y = min(max(0, (h - ch) / 2 + a * math.cos(73 * t)), h - ch); im = im.crop((x, y, x + cw, y + ch))
    im = im.resize((W, H), Image.LANCZOS)
    if t < CUT: im = CH.paint(im, t)
    if 5.42 < t < CUT: u = (t - 5.42) / (CUT - 5.42); im = zoom(im, 2.2 ** (u ** 2.0), .5 + (.622 - .5) * SM(u * 1.6), .5 + (.456 - .5) * SM(u * 1.6), -2.2 * SM(u)).resize((W, H), Image.LANCZOS); prev = im   # through the glass, faster and faster
    if black(t): im = Image.new('RGB', (W, H))
    elif 16.17 < t < 16.30: im = Image.eval(im, lambda v: v // 5)
    im = words(im, t); p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); os.remove(wav)
