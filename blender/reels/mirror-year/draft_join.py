"""phone, words, firework sky and rough sound on the pictures of draft.py. python3 draft_join.py PICDIR OUT.mp4 PACKDIR"""
import sys, os, subprocess, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../tools')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from live_chat import Chat, chat_sound
D, OUT, PK = sys.argv[1:4]; FPS, W, H, DUR, SR = 24, 720, 1280, 19.4, 48000; DROP = 18.2; B_ = 60 / 118.69
CH = Chat(name='Dad', heart=False, status='online', clock='23:59', batt=.04, show=(2.45, 7.0), size=.98, old=[('them', 'Call me when you can.', '18:20'), ('them', 'Happy New Year in advance ❤', '21:05')],
          ev=[('in', 2.75, 'Are you okay, son?', '23:59'), ('type', 3.25, 4.35, 'no dad, im not okay'), ('del', 4.8, 5.2), ('type', 5.35, 5.65, 'Yes dad.'), ('send', 5.8, '23:59'), ('ticks', 5.9, 2), ('ticks', 6.0, 3), ('dots', 6.1, 6.62)], cam=[(2.45, 1., 'card')])
F = lambda z: ImageFont.truetype(HERE + '/../../tools/fonts/MontserratXB.ttf', z)
WORDS = [(12.35, 13.75, 'YOU LIED TO HIM.', 62, .80), (14.3, 15.8, 'YOU WASTED THIS YEAR.', 54, .80)] + [(DROP - k * B_, DROP - k * B_ + .42, str(k), 230, .17) for k in (3, 2, 1)]
rng = np.random.default_rng(7); w, h = 360, 640
SHELL = [(180, 250, 210, (1, .62, .22), 260, 18.02), (80, 140, 130, (1, .22, .14), 170, 18.35), (290, 430, 150, (.35, .55, 1), 170, 18.55), (270, 110, 140, (.45, 1, .5), 170, 18.8), (100, 470, 160, (1, .75, .4), 200, 19.0)]
PT = [(lambda d: d / np.linalg.norm(d, axis=1)[:, None])(rng.normal(size=(q[4], 3))) for q in SHELL]; SPD = [q[2] * rng.uniform(.8, 1.05, q[4]) for q in SHELL]; fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
def sky(t):
    a = np.zeros((h, w, 3)); sm = np.zeros((h, w, 3)); yy, xx = np.mgrid[0:h, 0:w]
    for (x0, y0, R, col, n, ts), d, sp in zip(SHELL, PT, SPD):
        u1 = (t - ts) / 1.3; col = np.array(col)
        if u1 <= 0: continue
        for u in np.linspace(max(0, u1 - .28), u1, 60):
            e = 1 - (1 - min(1, u * 1.15)) ** 3; x = x0 + d[:, 0] * sp * e; y = y0 + d[:, 1] * sp * e + R * .22 * u * u; k = (.25 + .75 * (u - u1 + .28) / .28) * max(0, 1.15 - u1); i, j = x.astype(int), y.astype(int); ok = (i >= 0) & (i < w) & (j >= 0) & (j < h); np.add.at(a, (j[ok], i[ok]), col * k * .9)
        r2 = ((xx - x0) ** 2 + (yy - y0) ** 2) / R ** 2; sm += (np.exp(-r2 * 1.5) * .22 * max(0, 1 - .5 * u1))[..., None] * col + (np.exp(-r2 * 9) * 1.0 * max(0, 1 - u1 * 6))[..., None]
    bl = lambda s: np.stack([np.fft.irfft2(np.fft.rfft2(a[..., k]) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), s=(h, w)) for k in range(3)], -1).clip(0)
    o = bl(.7) * 1.6 + bl(3) * 2 + bl(14) * 2.6 + sm + np.array((.012, .016, .04)); return ((1 - np.exp(-o)) ** (1 / 1.8) * 255).clip(0, 255).astype(np.uint8)
def words(im, t):
    for a, b, s, z, y in WORDS:
        if a <= t < b:
            k = 1.18 - .18 * min(1, (t - a) / .10); f = F(int(z * k)); d = ImageDraw.Draw(im); L = [s] if d.textlength(s, font=f) < W * .92 else [' '.join(s.split()[:2]), ' '.join(s.split()[2:])]
            for i, q in enumerate(L): d.text((W / 2, H * y + i * z * 1.1), q, font=f, fill=(255, 255, 255), stroke_width=max(5, z // 12), stroke_fill=(8, 8, 12), anchor='mm')
    return im
have = sorted(int(f[1:5]) for f in os.listdir(D) if len(f) == 9)
def audio():
    def rd(f, ch=2, a=()): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *a, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
    N = int(DUR * SR); o = np.zeros((N, 2), np.float32); T = np.arange(N) / SR
    song = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3'); s0 = int((35.13 - DROP) * SR); m = song[s0:s0 + N].copy(); env = np.interp(T, [0, 1, 9, 9.1, 10.9, 11.05, 12.2, 16.6, 18.19, 18.2, 19.4], [.25, .30, .38, .22, .42, .10, .16, .30, .30, .75, .75]); o += m * env[:, None]
    def put(f, t, g, ch=2, L=None, a=()):
        x = rd(f, 2, a); x = x if L is None else x[:int(L * SR)]; x = np.tanh(x / max(1e-3, abs(x).max()) * 3.2) * g; q = min(len(x), int(.05 * SR)); x[-q:] *= np.linspace(1, 0, q)[:, None]; i = int(t * SR); x = x[:N - i]; o[i:i + len(x)] += x
    M = PK + '/media-cut-workbench-sounds-sfx-0.1.0/package/audio/'; G = PK + '/game-sound-effects-0.2.6/package/public/sounds/'; SD = '/mnt/project-files/reels/did-you-eat/sound/'; im = G + 'impact-sounds/'
    [put(G + 'interface-sounds/click_00%d.mp3' % k, t, g) for k, t, g in ((1, .24, .5), (2, .57, .5), (1, .92, .6))]; put(M + '001-whoosh-fast.wav', 8.55, .3); put(M + '032-glass-break.wav', 8.95, .8); put(M + '031-glass-break.wav', 8.98, .4)
    [put(im + 'footstep_%s_00%d.mp3' % ('wood' if os.path.exists(im + 'footstep_wood_000.mp3') else 'grass', k % 4), 9.45 + .17 * k, .5) for k in range(9)]; put(SD + 'door.wav', 10.15, .8); put(im + 'impactPunch_heavy_000.mp3', 11.03, .9); put(im + 'impactPlate_heavy_001.mp3', 11.03, .4); put(SD + 'splash.wav', 11.3, .35, L=.7); put(SD + 'splash.wav', 11.85, .25, L=.5)
    r = np.random.default_rng(1)
    for t in (12.2, 13.55, 14.1, 15.9): n = int(.12 * SR); q = np.arange(n) / SR; o[int(t * SR):int(t * SR) + n] += (np.sin(2 * np.pi * (900 + 2600 * q) * q) * np.exp(-q * 45) * .16)[:, None]   # tap drips
    v = rd('/mnt/project-files/reels/mirror-year/audio/raw/b_rugged.mp3', 1)[:, 0]
    for s, e, t, g in ((.0, 1.30, 12.4, .9), (1.88, 3.29, 14.3, 1.15)):
        x = v[int(s * SR):int(e * SR)].copy(); x = np.pad(np.tanh(x / abs(x).max() * 2.2) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * x[:-q]
        i = int(t * SR); y = y[:N - i]; o[i:i + len(y)] += y[:, None] * .9
    for k, g in ((3, .6), (2, .75), (1, .9)):
        n = int(1.0 * SR); t = np.arange(n) / SR; f = 52 + 70 * np.exp(-t * 28); x = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)) * g; i = int((DROP - k * B_) * SR); x = x[:N - i]; o[i:i + len(x)] += x[:, None] * .8
    put(M + '002-whoosh-fast.wav', 17.70, .6); [put(G + 'sci-fi-sounds/lowFrequency_explosion_00%d.mp3' % (k % 2), t, .7, L=1.2) for k, t in enumerate((18.2, 18.55, 18.95))]; put(M + '185-fireworks.wav', 18.25, .5)
    c = chat_sound(CH, DUR, SR); c = c[:N] if c.ndim > 1 else c[:N, None]; o[:len(c)] += c * 1.3; o = np.tanh(o * .95) * .80; k = int(.03 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; o[int(19.2 * SR):] *= np.linspace(1, 0, N - int(19.2 * SR))[:, None]; return o
wav = OUT + '.f32'; audio().astype(np.float32).tofile(wav)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav, '-c:v', 'libx264', '-crf', '24', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS; n = max([q for q in have if q <= i // 2] or have[:1]); im = Image.open(D + '/f%04d.png' % n).convert('RGB')
    if t >= DROP:
        z = D + '/f%04d_z.npy' % n; s = sky(t)
        if os.path.exists(z): k = np.asarray(Image.fromarray(np.load(z).astype(np.uint8) * 255).resize((w, h), Image.BILINEAR), float)[..., None] / 255; im = Image.fromarray((np.asarray(im) * .9 * k + s * (1 - k)).astype(np.uint8))
    elif t > 18.05: q = (t - 18.05) / .15; im = Image.blend(im, Image.new('RGB', im.size, (255, 232, 200)), .75 * q)
    im = im.resize((W, H), Image.LANCZOS); im = CH.paint(im, t); im = words(im, t); im = Image.new('RGB', (W, H)) if t >= 19.25 else im; p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); os.remove(wav)
