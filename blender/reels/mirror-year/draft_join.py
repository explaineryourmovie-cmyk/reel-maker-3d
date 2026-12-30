"""phone, words, firework sky and rough sound on the pictures of draft.py. python3 draft_join.py PICDIR OUT.mp4 PACKDIR"""
import sys, os, subprocess, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../tools')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from live_chat import Chat, chat_sound
D, OUT, PK = sys.argv[1:4]; FPS, W, H, DUR, SR = 24, 720, 1280, 21.6, 48000; DROP = 18.2; B_ = 60 / 118.69
CH = Chat(name='Dad', heart=False, status='online', clock='23:59', batt=.04, show=(1.32, 6.4), size=.98, old=[('them', 'Call me when you can.', '18:20'), ('them', 'Happy New Year in advance ❤', '21:05')],
          ev=[('in', 1.55, 'Are you winning, son?', '23:59'), ('type', 2.2, 3.35, 'no dad, im not okay'), ('del', 4.05, 4.5), ('type', 4.65, 4.95, 'Yes dad.'), ('send', 5.1, '23:59'), ('ticks', 5.2, 2), ('ticks', 5.3, 3), ('dots', 5.42, 6.1)], cam=[(1.32, 1., 'card')])
OLD = lambda t: float(np.interp(t, [0, .5, 1.32, 6.4, 8.2, 8.55], [1.05, 1.28, 2.42, 7.0, 8.2, 8.55])) if t < 8.55 else t   # which rendered picture: starts on the burning flame, fast pull-back, longer drink
F = lambda z: ImageFont.truetype(HERE + '/../../tools/fonts/MontserratXB.ttf', z)
WORDS = [(12.55, 14.5, 'YOU TOLD\nYOUR FATHER', 62, .78), (14.72, 16.0, "YOU'RE WINNING.", 66, .80), (18.2, 18.66, 'THEN', 170, .80), (18.7, 19.17, 'F**KING', 135, .80), (19.2, 19.76, 'WIN!', 225, .80)] + [(DROP - k * B_, DROP - k * B_ + .42, str(k), 230, .17) for k in (3, 2, 1)]
def words(im, t):
    for a, b, s, z, y in WORDS:
        if a <= t < b:
            k = 1.18 - .18 * min(1, (t - a) / .10); f = F(int(z * k)); d = ImageDraw.Draw(im); L = s.split('\n')
            for i, q in enumerate(L): d.text((W / 2, H * y + i * z * 1.1), q, font=f, fill=(255, 255, 255), stroke_width=max(5, z // 12), stroke_fill=(8, 8, 12), anchor='mm')
    return im
have = sorted(int(f[1:5]) for f in os.listdir(D) if len(f) == 9)
def audio():
    def rd(f, ch=2, a=()): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *a, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
    N = int(DUR * SR); o = np.zeros((N, 2), np.float32); T = np.arange(N) / SR
    song = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); s0 = int((35.13 - DROP) * SR); m = song[s0:s0 + N].copy(); env = np.interp(T, [0, 1, 9, 9.1, 10.9, 11.05, 12.2, 16.0, 16.5, 18.19, 18.2, 19.74, 19.80, 21.6], [.40, .34, .38, .22, .42, .10, .13, .13, .07, .07, .5, .55, .0, .0]); o += m * env[:, None]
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
    put(M + '032-glass-break.wav', 19.74, .8); fwk = rd(M + '185-fireworks.wav', 2); q = np.stack([np.convolve(fwk[:, j], np.ones(30) / 30, 'same') for j in (0, 1)], 1); q = q / abs(q).max() * .55   # New Year outside, only heard
    for t0, g in ((19.95, 1.), (20.45, .7)): i = int(t0 * SR); y = q[:N - i] * g; o[i:i + len(y)] += y
    [put(G + 'sci-fi-sounds/lowFrequency_explosion_00%d.mp3' % (k % 2), t, .4, L=1.) for k, t in enumerate((20.0, 20.45, 20.8))]
    c = chat_sound(CH, DUR, SR); c = c[:N] if c.ndim > 1 else c[:N, None]; o[:len(c)] += c * 1.3; o = np.tanh(o * .95) * .66; k = int(.03 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; o[int(20.9 * SR):] *= np.linspace(1, 0, N - int(20.9 * SR))[:, None]; return o
wav = OUT + '.f32'; audio().astype(np.float32).tofile(wav)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav, '-c:v', 'libx264', '-crf', '24', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS; n = max([q for q in have if q <= int(OLD(t) * 12 + 1e-6)] or have[:1]); im = Image.open(D + '/f%04d.png' % n).convert('RGB')
    if t < .6: im = Image.eval(im, lambda v, k=1 + .45 * (1 - t / .6): int(min(255, v * k)))   # the flame flares
    if t >= DROP:   # the scream shakes the camera, never still
        u = min(t - q for q in (18.2, 18.705, 19.21) if t >= q - 1e-6); w, h = im.size; z = 1.05 + .07 * math.exp(-u * 9) + (.16 * (t - 19.21) if t > 19.21 else 0); a = 2.2 + 7 * math.exp(-u * 7); cw, ch = w / z, h / z; x = min(max(0, (w - cw) / 2 + a * math.sin(91 * t)), w - cw); y = min(max(0, (h - ch) / 2 + a * math.cos(73 * t)), h - ch); im = im.crop((x, y, x + cw, y + ch))
    im = im.resize((W, H), Image.LANCZOS); im = CH.paint(im, t); im = words(im, t); im = Image.new('RGB', (W, H)) if t >= 19.76 else im; p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); os.remove(wav)
