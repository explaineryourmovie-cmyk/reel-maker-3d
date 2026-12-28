"""Sound of the hook, 6.4 s: chosen song, recorded CC0 hits, voices. python hook_sfx.py OUT.wav [packs folder]
0.40 the punch, 2.00 he lands and his ears close (all muffled), 2.1 GET UP! far away, 3.2 her hand shuts, 3.8 fire, 4.9 dad: I'll come back"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; DUR = 6.4; N = int(DUR * SR); T = np.arange(N) / SR; PK = sys.argv[2] if len(sys.argv) > 2 else '/tmp/packs'; VO = '/mnt/project-files/reels/boxing-mom/audio/'; rn = np.random.default_rng(3)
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
b, m = load(VO + 'boy.wav'), load(VO + 'mom_young.wav'); cut = lambda x, a, z: x[int(a * SR):int(z * SR)].copy()
for x, t, v in ((cut(b, 0, .72), 2.10, 1.), (cut(m, 0, .72), 2.62, 1.), (cut(b, 2.0, 2.75), 3.02, .8)): x[-600:] *= np.linspace(1, 0, 600)[:, None]; at(room(fil(fil(x, 1500), 220, 'high') / abs(x).max(), 1.9, .62, 1500), t, .95 * v, 'voice')      # dad hears them through water
d = load(VO + 'dad_ill_come_back.wav'); at(room(d / abs(d).max(), 1.4, .35, 3000), 4.75, .85, 'voice')
cr = np.zeros((N, 2), np.float32); y = s(G + 'campfire-1.mp3'); y = np.tile(y, (N // len(y) + 1, 1))[:N]; cr += y / np.sqrt((y ** 2).mean()) * .16
env = np.interp(T, [0, 2, 3.5, 3.9, 4.3, 5.3, 5.7], [.10, .10, .25, 1, .9, .35, 0])[:, None]; B['dry'] += cr * env
x = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-t', '7')[:N]; mu = np.interp(T, [0, 1.95, 2.02, 3.7, 4.2, 6.4], [0, 0, 1, 1, 0, 0])[:, None]; x = x * (1 - mu) + fil(x, 420) * mu * 1.2      # under water while he lies there
g = np.interp(T, [0, .36, .42, .9, 2, 2.1, 3.8, 4.4, 4.7, 5.6, 6.2, 6.4], [1.5, 1.5, .5, 1.4, 1.3, .8, .8, 1.0, .7, .7, 1.0, 1.0])[:, None]
o = x * g + B['dry'] * .8 + B['voice']; o = np.tanh(o * 1.05) * .92; o[-900:] *= np.linspace(1, 0, 900)[:, None]
import wave; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32000).astype(np.int16).tobytes()); w.close(); print('peak %.2f' % abs(o).max(), 'rms per .4 s', ' '.join('%.2f' % np.sqrt((o[i:i + 19200] ** 2).mean()) for i in range(0, N, 19200)))
