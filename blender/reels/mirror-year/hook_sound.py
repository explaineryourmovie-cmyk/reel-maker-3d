"""sound of the hook (hook.py): python3 hook_sound.py PICTURES_DIR OUT.mp4 [fps]. Song: its drop at DROP_ s, so its beat lands on the camera flying out (2.0) and on dad's text (5.04)."""
import os, sys, subprocess, numpy as np
SR = 48000; N = int(7.5 * SR); PK = '/tmp/packs'; M = PK + '/media-cut-workbench-sounds-sfx-0.1.0/package/audio/'; G = PK + '/game-sound-effects-0.2.6/package/public/sounds/'; VER = int(os.environ.get('HOOK', 1)); DROP_ = 17.446 if VER == 2 else 18.18   # HOOK=2: version 2 (no ash, phone at 2.28)
if VER == 2: N = int(5.5 * SR)
def rd(p, ch=2, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-'], capture_output=True).stdout, np.float32).reshape(-1, ch).astype(float)
mix = np.zeros((N, 2)); T = np.arange(N) / SR; rg = np.random.default_rng(5)
def put(a, t, v, L=None):
    a = rd(a) if isinstance(a, str) else a; a = a / (abs(a).max() + 1e-9) * v; i = max(0, int(t * SR)); a = a[int(max(0, -t) * SR):][:N - i] if L is None else a[:int(L * SR)][:N - i]; f = min(len(a), 480); a = a.copy(); a[len(a) - f:] *= np.linspace(1, 0, f)[:, None]; mix[i:i + len(a)] += a
def band(n, lo, hi, tilt=0):
    F = np.fft.rfft(rg.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); F *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) / (1 + (f / hi) ** 4) * np.maximum(f, 20) ** tilt; x = np.fft.irfft(F, n); return x / np.std(x)
E = lambda *k: np.interp(T, [q[0] for q in k], [q[1] for q in k])
def ver1():
    global mix
    # fire: the roar when it catches, then a low flutter; it dies with the lid
    fl = band(N, 70, 520, -.5) * (.55 + .45 * np.clip(band(N, 2, 9), -1, 1)); mix += (fl * E((0, .30), (.09, 1), (.35, .42), (1.0, .30), (1.25, .55), (1.58, .35), (1.70, 0), (8, 0)) * .13)[:, None] + np.stack([band(N, 900, 5200, -.3) for _ in 'lr'], 1) * (E((0, .5), (.08, 1), (.4, .12), (1.65, .08), (1.72, 0), (8, 0)) * .05)[:, None]
    b = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-T * 9)) / SR) * np.exp(-T * 5) * np.minimum(1, T * 200); mix += b[:, None] * .5
    put(G + 'interface-sounds/click_001.mp3', 0, .7); put(G + 'impact-sounds/impactMetal_light_000.mp3', 0, .28); put(G + 'impact-sounds/impactMetal_light_000.mp3', 1.70, .4); put(G + 'interface-sounds/click_003.mp3', 1.70, .4)
    # the paper burns: crackles, most while he pulls
    for t in np.sort(rg.uniform(.95, 4.2, 210)):
        k = np.interp(t, [.95, 1.2, 1.7, 2.1, 4.2], [.4, 1, .9, .15, .05])
        if rg.random() < k: n = int(rg.uniform(.001, .005) * SR); put(np.repeat((rg.standard_normal(n) * np.exp(-np.linspace(0, 6, n)))[:, None], 2, 1) * [rg.uniform(.6, 1), rg.uniform(.6, 1)], t, rg.uniform(.05, .22) * k ** .5)
    # breath in, breath out
    mix += (band(N, 1100, 3600) * E((.98, 0), (1.3, .5), (1.75, 1), (1.9, 0), (8, 0)) * .022)[:, None] + (band(N, 350, 1900, -.3) * E((2.45, 0), (2.62, 1), (3.1, .5), (3.7, 0), (8, 0)) * .05)[:, None]
    put(M + '005-whoosh-slow.wav', 1.45, .22)
    # the ash: a soft tick, the air as we fall, the tap on the glass
    put(G + 'impact-sounds/impactGeneric_light_001.mp3', 4.15, .10); mix += (band(N, 120, 900, -.4) * E((4.15, 0), (5.44, 1), (5.48, 0), (8, 0)) ** 1.5 * .16)[:, None]; put(G + 'impact-sounds/impactGlass_light_000.mp3', 5.486, .34)
    z = np.sin(2 * np.pi * 160 * T) + .5 * np.sin(2 * np.pi * 320 * T) + .25 * np.sin(2 * np.pi * 480 * T); mix += (z * E((0, 0), (5.535, 0), (5.55, 1), (6.03, 1), (6.07, 0), (8, 0)) * .20)[:, None]; put(np.repeat((np.sin(2 * np.pi * np.cumsum(34 + 50 * np.exp(-T * 12)) / SR) * np.exp(-T * 4))[:, None], 2, 1), 5.546, .55, 1.4)
    for f, t in ((1318.5, 5.566), (1760., 5.676)): u = np.arange(int(1.1 * SR)) / SR; put(np.repeat(((np.sin(2 * np.pi * f * u) + .3 * np.sin(4 * np.pi * f * u)) * np.exp(-u * 6))[:, None], 2, 1), t, .20)
def ver2():
    global mix
    fl = band(N, 70, 520, -.5) * (.55 + .45 * np.clip(band(N, 2, 9), -1, 1)); mix += (fl * E((0, .30), (.09, 1), (.35, .5), (.45, .6), (.75, .4), (.87, 0), (8, 0)) * .13)[:, None] + np.stack([band(N, 900, 5200, -.3) for _ in 'lr'], 1) * (E((0, .5), (.08, 1), (.4, .12), (.8, .08), (.87, 0), (8, 0)) * .05)[:, None]
    b = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-T * 9)) / SR) * np.exp(-T * 5) * np.minimum(1, T * 200); mix += b[:, None] * .5
    put(G + 'interface-sounds/click_001.mp3', 0, .7); put(G + 'impact-sounds/impactMetal_light_000.mp3', 0, .28); put(G + 'impact-sounds/impactMetal_light_000.mp3', .87, .35); put(G + 'interface-sounds/click_003.mp3', .87, .35); put(M + '005-whoosh-slow.wav', .62, .22)
    for t in np.sort(rg.uniform(.3, 2.2, 140)):
        k = np.interp(t, [.3, .45, .9, 1.2, 2.2], [.4, 1, .9, .15, .05])
        if rg.random() < k: n = int(rg.uniform(.001, .005) * SR); put(np.repeat((rg.standard_normal(n) * np.exp(-np.linspace(0, 6, n)))[:, None], 2, 1) * [rg.uniform(.6, 1), rg.uniform(.6, 1)], t, rg.uniform(.05, .22) * k ** .5)
    mix += (band(N, 1100, 3600) * E((.35, 0), (.55, .5), (.9, 1), (1.0, 0), (8, 0)) * .022)[:, None] + (band(N, 350, 1900, -.3) * E((1.4, 0), (1.55, 1), (1.95, .5), (2.25, 0), (8, 0)) * .05)[:, None] + (band(N, 120, 900, -.4) * E((2.4, 0), (3.0, 1), (3.4, 0), (8, 0)) * .09)[:, None]
    z = np.sin(2 * np.pi * 160 * T) + .5 * np.sin(2 * np.pi * 320 * T) + .25 * np.sin(2 * np.pi * 480 * T); mix += (z * E((0, 0), (2.27, 0), (2.285, 1), (2.82, 1), (2.86, 0), (8, 0)) * .20)[:, None]; put(np.repeat((np.sin(2 * np.pi * np.cumsum(34 + 50 * np.exp(-T * 12)) / SR) * np.exp(-T * 4))[:, None], 2, 1), 2.281, .5, 1.4)
    for f, t in ((1318.5, 2.30), (1760., 2.41)): u = np.arange(int(1.1 * SR)) / SR; put(np.repeat(((np.sin(2 * np.pi * f * u) + .3 * np.sin(4 * np.pi * f * u)) * np.exp(-u * 6))[:, None], 2, 1), t, .20)
(ver2 if VER == 2 else ver1)()
song = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3')[int((35.13 - DROP_) * SR):][:N].copy(); F = np.fft.rfft(song, axis=0); f = np.fft.rfftfreq(N, 1 / SR); low = np.fft.irfft(F / (1 + (f / 420) ** 4)[:, None], N, axis=0); o = E((0, 0), (.6, 0), (1.27, 1), (2.2, 1), (2.28, .5), (3.3, 1), (8, 1))[:, None] if VER == 2 else E((0, 0), (1.5, 0), (2.02, 1), (4.12, 1), (4.2, .12), (5.486, .12), (5.546, 1), (8, 1))[:, None]; song = low * (1 - o) + song * o; g = E((0, .7), (.6, .75), (1.27, 1), (2.2, 1), (2.28, .6), (3.3, 1), (8, 1)) if VER == 2 else E((0, .7), (1.5, .75), (2.02, 1), (4.12, 1), (4.2, .55), (5.486, .5), (5.546, 1), (8, 1)); r = np.sqrt((song[3 * SR:4 * SR] ** 2).mean()); mix += song * (g * .11 / r)[:, None]
mix[-4800:] *= np.linspace(1, 0, 4800)[:, None]; mix = np.tanh(mix * 1.15) * .93; w = '/tmp/s/hook.f32'; mix.astype(np.float32).tofile(w); D, O = sys.argv[1:3]
print('loudness per half second', [round(20 * np.log10(np.sqrt((mix[i:i + SR // 2] ** 2).mean()) + 1e-6)) for i in range(0, N, SR // 2)], 'peak', round(abs(mix).max(), 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', '6000' if VER == 2 else '5000', '-i', D + '/f%04d.png', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', O])
