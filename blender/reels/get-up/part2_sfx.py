"""Sound of 0:00-0:21.6 in one go: song, hook, mom's line, training, ring fight. python part2_sfx.py OUT.wav [packs folder]. Seconds = reel seconds; F_ = frame of fight2.py (0 = the drop, frame 384)"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 21.6; N = int(DUR * SR); T = np.arange(N) / SR; PK = sys.argv[2] if len(sys.argv) > 2 else '/tmp/packs'; VO = '/mnt/project-files/reels/boxing-mom/audio/'; rn = np.random.default_rng(3)
def load(p, *a): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
fil = lambda x, f, k='low': sosfilt(butter(3, f, k, fs=SR, output='sos'), x, axis=0).astype(np.float32)
G = PK + '/game-sound-effects/package/public/sounds/opengameart/'; F = PK + '/_nice2dev_assets-audio/package/files/'; C = PK + '/media-cut-workbench-sounds-sfx/package/audio/'
def s(p, rate=1., low=None):
    x = load(p); q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1).astype(np.float32); x = fil(x, low) if low else x; m = min(len(x), 1400); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x / max(1e-4, abs(x).max())
B = {k: np.zeros((N, 2), np.float32) for k in ('dry', 'ear', 'voice')}
def at(x, t, v, bus='dry'): i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; B[bus][i:i + len(x)] += x * v
def peak(x, t, v, bus='dry'): at(x, t - np.argmax(abs(x).max(1)) / SR, v, bus)
def room(x, sec, wet, low): n = int(sec * SR); h = rn.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6 / sec)[:, None]; h = fil(h, low); M = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, M, axis=0) * np.fft.rfft(h, M, axis=0), M, axis=0); y *= abs(x).max() / max(1e-6, abs(y).max()); z = np.zeros((M, 2)); z[:len(x)] = x * (1 - wet); return (z + y * wet).astype(np.float32)
peak(s(C + '001-whoosh-fast.wav', .62), .30, .8)
for p, r, v, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', .72, 1.1, None), (F + 'drums/acoustic/41.mp3', .60, 1.2, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, r, lo), .40, v)
for p, r, v, lo in ((C + '019-hit-low.wav', .62, .9, 700), (F + 'drums/acoustic/41.mp3', .5, 1.2, 200), (F + 'sfx/impact/plank-medium-2.mp3', .5, .4, 1500)): peak(s(p, r, lo), 2.0, v)
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .6, 500), 3.2, .9)
for t in (2.35, 2.62, 3.15, 3.42, 3.95): at(s(G + 'heartbeat-1.mp3', .85, 300)[:int(.42 * SR)], t, .8)                      # his heart, slower and slower
b, m, dd = load(VO + 'boy.wav'), load(VO + 'mom_young.wav'), load(VO + 'raw/boy_dad.mp3'); cut = lambda x, a, z: x[int(a * SR):int(z * SR)].copy()
def far(x, t, v, lo):      # dad hears them through water, but the word must be understood
    x[-900:] *= np.linspace(1, 0, 900)[:, None]; x = x / abs(x).max(); y = fil(fil(x, lo), 200, 'high'); at(room(y / abs(y).max(), 1.7, .45, 2200), t, v, 'voice')
far(cut(dd, .20, 1.02), 2.03, 1.0, 3200); far(cut(dd, 1.70, 2.72), 2.62, .55, 1500); far(cut(m, 0, .72), 2.78, .95, 2600); far(cut(b, 2.0, 2.75), 3.02, .6, 1600)
d = load(VO + 'dad_ill_come_back.wav'); at(room(d / abs(d).max(), 1.4, .35, 3000), 4.62, .85, 'voice')
cr = np.zeros((N, 2), np.float32); y = s(G + 'campfire-1.mp3'); y = np.tile(y, (N // len(y) + 1, 1))[:N]; cr += y / np.sqrt((y ** 2).mean()) * .16
env = np.interp(T, [0, 1.3, 1.5, 2.0, 2.3, 3.3, 3.5, 4.3, 5.0, 5.4], [0, 0, .8, 1, .15, .15, .8, 1, .4, 0])[:, None]; B['dry'] += cr * env
# ---------- 5.6 mom, 7.2 the lace, 7.6 training, 12.1-12.8 the ride: everything drops away but air and his heart, 12.57 the paper rips
bm = load(VO + 'raw/mom_bury.mp3'); bm /= abs(bm).max(); at(room(bm[int(.12 * SR):], .7, .16, 4200), 5.75, 1.05, 'voice'); peak(s(F + 'sfx/foley/drop-leather.mp3', .9), 5.733, .55); peak(s(C + '001-whoosh-fast.wav', .5), 7.18, .45); peak(s(F + 'sfx/foley/drop-leather.mp3', 1.25), 7.22, .8)
def bag(f, v, deep):      # leather, flesh, a heavy sack and its chain
    t = f / 30 + .010; peak(s(C + '001-whoosh-fast.wav', .70), t - .10, .55 * v)
    for p, r_, a, lo in ((F + 'sfx/impact/punch-heavy-2.mp3', .74, 1.0, None), (G + 'chop_food-1.mp3', .70, .6, None), (F + 'sfx/foley/drop-leather.mp3', .80, .8, None), (F + 'drums/acoustic/41.mp3', deep, 1.2, 250), (F + 'drums/acoustic/36.mp3', .75, .6, 320)): peak(s(p, r_, lo), t, a * v)
for f, v, d_ in ((228, .85, .66), (240, .85, .62), (252, .95, .60), (264, 1.05, .56)): bag(f, v, d_)
for i in range(6): bag(276 + 6 * i, .55 + .05 * i, .85)
bag(312, 1.25, .50)
for f in (318, 326, 335): at(s(G + 'heartbeat-1.mp3', .85, 300)[:int(.42 * SR)], f / 30, .9)      # he hangs there
peak(s(F + 'sfx/foley/drop-leather.mp3', .7), 341 / 30, .8)
for f in (356, 367): at(s(G + 'heartbeat-1.mp3', .80, 300)[:int(.42 * SR)], f / 30, 1.2)
peak(s(C + '001-whoosh-fast.wav', .30), 12.50, 1.2)
q_ = rn.standard_normal((int(.30 * SR), 2)).astype(np.float32); te = np.arange(len(q_)) / SR; gr = np.repeat(rn.random(len(q_) // 160 + 1), 160)[:len(q_)]; q_ = fil(fil(q_, 1300, 'high'), 8500) * (np.clip(gr * 1.7 - .5, 0, 1) * np.minimum(1, te / .006) * np.exp(-te / .13))[:, None]; at(q_ / abs(q_).max(), 377 / 30, .75)      # the paper
F_ = lambda f: 12.8 + f / 30
def hit(f, v, deep=.60, bone=.72, wet=0, song=None):      # every punch: leather slap, flesh, bone, a deep drum under it, air sucked in just before
    peak(s(C + '001-whoosh-fast.wav', .62), F_(f) - .10, .6 * v)
    for p, r, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, r, lo), F_(f) + .012, a * v)
hit(0, 1.35, .48, .62); hit(36, 1.2, .50, .62); hit(96, 1.05, .58, .66); hit(132, 1.2, .55, .78); hit(192, 1.45, .45, .58)
peak(s(F + 'sfx/impact/plank-medium-2.mp3', .5, 1500), F_(55), .7); peak(s(C + '019-hit-low.wav', .7, 700), F_(55), .8)
peak(s(C + '001-whoosh-fast.wav', .42), F_(84), 1.3); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .6, 500), F_(162), .9)
for f in (172, 182): at(s(G + 'heartbeat-1.mp3', .85, 300)[:int(.42 * SR)], F_(f), 1.0)
pl = rn.standard_normal((int(1.3 * SR), 2)).astype(np.float32); tp = np.arange(len(pl)) / SR; lo_, hi_ = fil(pl, 420), fil(fil(pl, 2600), 500, 'high'); pl = lo_ / abs(lo_).max() * np.exp(-tp / .30)[:, None] + .7 * hi_ / abs(hi_).max() * np.exp(-tp / .12)[:, None]; at(pl, F_(216), 1.1); peak(s(F + 'drums/acoustic/41.mp3', .42, 180), F_(216), 1.3)      # he breaks the surface
for i in range(70):      # air leaves him: a burst, a second one with the cramp
    tb = F_(217) + rn.exponential(.22) if i < 40 else F_(238) + rn.normal(0, .07); n_ = int(rn.uniform(.03, .08) * SR); tt = np.arange(n_) / SR; f0 = rn.uniform(260, 800); w_ = np.sin(2 * np.pi * (f0 * tt + f0 * 3.5 * tt ** 2)) * np.sin(np.pi * tt / tt[-1]) ** 2; at(np.stack([w_, w_], -1).astype(np.float32), tb, .10)
for f in (226, 240, 257): at(s(G + 'heartbeat-1.mp3', .62, 240)[:int(.60 * SR)], F_(f), 1.3)
x = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-t', '22')[:N]
kv = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])[:, None]
mu = kv((1.95, 0), (2.02, 1), (3.7, 1), (4.2, 0), (5.55, 0), (5.7, 1), (7.1, 1), (7.25, 0), (11.6, 0), (12.05, 1), (12.70, 1), (12.79, 0), (12.8 + 192 / 30, 0), (12.8 + 216 / 30, .85), (12.8 + 219 / 30, 1)); x = x * (1 - mu) + fil(x, 400) * mu * 1.2      # under water, and under mom's words
G1 = [(0, 1.5), (.36, 1.5), (.42, .5), (.9, 1.4), (2, 1.3), (2.1, .8), (3.8, .8), (4.4, .9), (4.6, .6), (5.5, .55), (5.7, .22), (7.1, .22), (7.22, .7), (7.6, .85), (10.4, .95), (10.55, .45), (11.3, .45), (11.7, .60), (12.1, .22), (12.75, .16), (12.79, .16)]
G2 = [(0, .75), (6, 1.0), (35, 1.0), (36, .55), (44, 1.0), (95, 1.0), (96, .6), (104, 1.0), (131, 1.0), (132, .55), (140, 1.0), (168, 1.0), (180, .5), (190, .12), (192, .45), (204, .8), (218, .75), (263, .8)]
g = kv(*([(a, b * .8) for a, b in G1] + [(12.8 + a / 30, b * .62) for a, b in G2]))
o = x * g + B['dry'] * .83 + B['voice']; o = np.tanh(o * 1.05) * .92; o[-900:] *= np.linspace(1, 0, 900)[:, None]
import wave; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32000).astype(np.int16).tobytes()); w.close(); print('peak %.2f' % abs(o).max(), 'rms per .4 s', ' '.join('%.2f' % np.sqrt((o[i:i + 19200] ** 2).mean()) for i in range(0, N, 19200)))
