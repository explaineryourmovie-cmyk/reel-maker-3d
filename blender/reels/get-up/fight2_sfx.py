"""Sound of the ring fight, .4 s of black + 8.8 s from the drop: chosen song from 12.8 s, recorded CC0 hits. python fight2_sfx.py OUT.wav [packs folder]
frames (30 a second): 0 slam, 48 the giant hits back, 74 ropes, 108 his swing misses over the head, 120 body shot, 156 uppercut, 216 the killing punch, 234-263 under water"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; LEAD = .4; DUR = LEAD + 8.8; N = int(DUR * SR); T = np.arange(N) / SR; PK = sys.argv[2] if len(sys.argv) > 2 else '/tmp/packs'; VO = '/mnt/project-files/reels/boxing-mom/audio/'; rn = np.random.default_rng(3)
def load(p, *a): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
fil = lambda x, f, k='low': sosfilt(butter(3, f, k, fs=SR, output='sos'), x, axis=0).astype(np.float32)
G = PK + '/game-sound-effects/package/public/sounds/opengameart/'; F = PK + '/_nice2dev_assets-audio/package/files/'; C = PK + '/media-cut-workbench-sounds-sfx/package/audio/'
def s(p, rate=1., low=None):
    x = load(p); q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1).astype(np.float32); x = fil(x, low) if low else x; m = min(len(x), 1400); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x / max(1e-4, abs(x).max())
B = {k: np.zeros((N, 2), np.float32) for k in ('dry', 'ear', 'voice')}
def at(x, t, v, bus='dry'): i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; B[bus][i:i + len(x)] += x * v
def peak(x, t, v, bus='dry'): at(x, t - np.argmax(abs(x).max(1)) / SR, v, bus)
def room(x, sec, wet, low): n = int(sec * SR); h = rn.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 6 / sec)[:, None]; h = fil(h, low); M = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, M, axis=0) * np.fft.rfft(h, M, axis=0), M, axis=0); y *= abs(x).max() / max(1e-6, abs(y).max()); z = np.zeros((M, 2)); z[:len(x)] = x * (1 - wet); return (z + y * wet).astype(np.float32)
F_ = lambda f: LEAD + f / 30
def hit(f, v, deep=.60, bone=.72, wet=0, song=None):      # every punch: leather slap, flesh, bone, a deep drum under it, air sucked in just before
    peak(s(C + '001-whoosh-fast.wav', .62), F_(f) - .10, .6 * v)
    for p, r, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, r, lo), F_(f) + .012, a * v)
hit(0, 1.15, .55); hit(48, 1.2, .50, .62); hit(120, 1.05, .58, .66); hit(156, 1.2, .55, .78); hit(216, 1.45, .45, .58)
peak(s(F + 'sfx/impact/plank-medium-2.mp3', .5, 1500), F_(74), .7); peak(s(C + '019-hit-low.wav', .7, 700), F_(74), .8)      # ropes and post
peak(s(C + '001-whoosh-fast.wav', .42), F_(108), 1.3); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .6, 500), F_(186), .9)      # the miss, his knee on the canvas
for f in (196, 206): at(s(G + 'heartbeat-1.mp3', .85, 300)[:int(.42 * SR)], F_(f), 1.0)
for f in (232, 247, 260): at(s(G + 'heartbeat-1.mp3', .7, 260)[:int(.42 * SR)], F_(f), 1.1)
x = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-ss', '%.3f' % (12.8 - LEAD), '-t', '%.2f' % (DUR + .1))[:N]
kf = lambda *k: np.interp(T, [F_(a) for a, _ in k], [b for _, b in k])[:, None]
mu = kf((217, 0), (236, 1)); x = x * (1 - mu) + fil(x, 380) * mu * 1.25                                                                     # he goes under: the song too
g = kf((-12, 0), (-1, 0), (0, .75), (6, 1.0), (47, 1.0), (48, .55), (56, 1.0), (119, 1.0), (120, .6), (128, 1.0), (155, 1.0), (156, .55), (164, 1.0), (192, 1.0), (204, .5), (214, .12), (216, .5), (226, .95), (263, .9))
o = x * g * .62 + B['dry'] * .85 + B['voice']; o = np.tanh(o * 1.05) * .92; o[-900:] *= np.linspace(1, 0, 900)[:, None]
import wave; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32000).astype(np.int16).tobytes()); w.close(); print('peak %.2f' % abs(o).max(), 'rms per .4 s', ' '.join('%.2f' % np.sqrt((o[i:i + 19200] ** 2).mean()) for i in range(0, N, 19200)))
