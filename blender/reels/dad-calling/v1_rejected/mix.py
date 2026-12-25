"""python3 mix.py <song.mp3> <folder with impact/rain_loop/glass_clink.wav> out.wav : the song from beat -10 to +7 with sounds on the beats. Everything not in the folder is made here.
Street: rain, phone buzzing on the wet road. Under water: all of it dull, a heartbeat on every closing step of the bars, a breath of suction, nothing for the last tenth. Drop: song wide open + hit + glass + water."""
import json, os, subprocess, sys, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; J = json.load(open(H + '/beats.json')); DUR = json.load(open(H + '/plan.json'))['dur']; N = int(DUR * SR); DROP, BEAT = 152 / 30, .508
b = lambda r: DROP + r * BEAT; t = np.arange(N) / SR; rn = np.random.default_rng(3)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(J['song_from']), '-t', str(DUR), '-i', sys.argv[1], '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout
song = np.zeros((N, 2), np.float32); q = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N]; song[:len(q)] = q; song *= .8; fx = np.zeros_like(song)
def lp(x, f): F = np.fft.rfft(x, axis=0); k = np.fft.rfftfreq(len(x), 1 / SR)[:, None]; return np.fft.irfft(F / (1 + (k / f) ** 2) ** 1.5, len(x), axis=0).astype(np.float32)
def rd(n): w = wave.open('%s/%s.wav' % (sys.argv[2], n)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768; return a / abs(a).max()
def add(x, r, g):
    i = int(b(r) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; fx[i:i + len(x)] += x * g
def onset(a): e = abs(a).max(1); return a[max(0, int(np.argmax(e > .35)) - 200):]
def st(x): return np.stack([x, x], 1).astype(np.float32)
def noise(d, f0, f1=None): x = rn.normal(size=(int(d * SR), 2)).astype(np.float32); x = x - lp(x, f0); x = lp(x, f1) if f1 else x; return x / abs(x).max()
under = np.interp(t, [b(-4.62), b(-4.5), b(-.02), b(0)], [0, 1, 1, 0])[:, None]; song = song * (1 - under) + (lp(song, 900) * .75 + song * .25) * under   # his ears go under with him
gap = np.interp(t, [b(-.26), b(-.2), b(-.005), b(0)], [1, .06, .06, 1])[:, None]; song *= gap   # the held breath
rain = np.resize(rd('rain_loop'), (N, 2)) * .12; up = np.interp(t, [0, .06, b(-4.62), b(-4.5), b(.8), b(.9), DUR - .3, DUR], [0, 1, 1, 0, 0, 1.2, .9, 0])[:, None]; fx += rain * up
ph = (t * 1.25) % 1; bz = np.tanh(2.5 * np.sin(2 * np.pi * 158 * t)) * np.clip(np.minimum(ph / .02, (.55 - ph) / .03), 0, 1); bz = st(bz); env = np.interp(t, [b(-6), b(-5.9), b(-4.6), b(-2.05), b(-2)], [1, .5, .34, .2, 0])[:, None]; w_ = np.interp(t, [b(-6.05), b(-5.95)], [0, 1])[:, None]; fx += (lp(bz, 1600) * (1 - w_) + lp(bz, 260) * 1.6 * w_) * .15 * env
def splash(d, k, f=900): n = int(d * SR); q = np.arange(n) / SR; x = noise(d, f, 7000) * np.exp(-q * k)[:, None]; lo = noise(d, 60, 500) * np.exp(-q * k * .7)[:, None]; return x * .7 + lo * .8
add(splash(.5, 11), -6, .3); add(splash(.8, 6, 500), -5.4, .22)
q = np.arange(int(1.1 * SR)) / SR; gulp = np.sin(2 * np.pi * np.cumsum(190 * np.exp(-q * 3) + 40) / SR) * np.exp(-q * 3.2); add(st(gulp), -4.62, .3)
for i in range(26): d_ = np.arange(int(.09 * SR)) / SR; f = rn.uniform(300, 900); add(st(np.sin(2 * np.pi * (f + 2600 * d_) * d_) * np.exp(-d_ * 45)), rn.uniform(-4.5, -1.2), rn.uniform(.02, .06))   # bubbles
def heart(g):   # lub-dub
    d_ = np.arange(int(.5 * SR)) / SR; k = lambda t0, f, a: a * np.where(d_ >= t0, np.sin(2 * np.pi * f * (d_ - t0) * (1 + .5 * np.exp(-(d_ - t0).clip(0) * 40))) * np.exp(-(d_ - t0).clip(0) * 17), 0); return st(np.tanh(1.8 * (k(0, 58, 1.) + k(.17, 50, .75)))) * g
for r, g in ((-4, .5), (-3, .6), (-2, .72), (-1, .85)): add(heart(1), r, g)
n = int(.62 * SR); q = np.arange(n) / n; suck = noise(.62, 300, 6000) * (q ** 3)[:, None]; add(suck, -1.42, .3)   # air is pulled in, then nothing
def shatter():
    L = int(1.0 * SR); q = np.arange(L) / SR; o = noise(1.0, 3500) * np.exp(-q * 13)[:, None] * .8
    for _ in range(70): d = int(rn.uniform(0, 1) ** 2 * .5 * SR); f = rn.uniform(2600, 9500); e = np.exp(-q[:L - d] * rn.uniform(14, 40)) * np.sin(2 * np.pi * f * q[:L - d]) * rn.uniform(.1, .45); p = rn.uniform(.25, .75); o[d:, 0] += e * (1 - p); o[d:, 1] += e * p
    return o / abs(o).max()
def boom(d=.9, f=46): q = np.arange(int(d * SR)) / SR; return st(np.sin(2 * np.pi * np.cumsum(f + 120 * np.exp(-q * 26)) / SR) * np.exp(-q * 4.2))
def slap(): q = np.arange(int(.12 * SR)) / SR; return noise(.12, 500, 5000) * np.exp(-q * 48)[:, None]
imp = onset(rd('impact')); add(slap(), 0, .75); add(imp, 0, .8); add(boom(), 0, .7); add(shatter(), 0, .55)
n = int(.42 * SR); q = np.arange(n) / n; add(noise(.42, 400, 5000) * (np.sin(np.pi * q ** 1.6) ** 1.5)[:, None], .12, .34)   # rushing up
add(splash(1.0, 4.5, 700), .93, .75); add(imp, 1, .5); add(boom(.5, 60), 1, .35)
add(splash(.7, 7, 900), 2, .6); add(imp, 2, .55); add(slap(), 3, .5); add(imp, 3, .22); add(boom(.35, 70), 4, .4); add(slap() * .5, 4, .5)
for r in (4.5, 5.5, 6.5): add(lp(slap(), 900), r, .5)
x = song + fx; x = np.tanh(x / 1.25) * 1.25; x *= .96 / abs(x).max(); x[-9600:] *= np.linspace(1, 0, 9600)[:, None]
w = wave.open(sys.argv[3], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
for a, c, n in ((-9, -7, 'street'), (-4.4, -.3, 'under'), (-.2, 0, 'gap'), (0, 1, 'drop'), (1, 2, 'burst'), (5, 7, 'end')): u = lambda z: 20 * np.log10(np.sqrt((z[int(b(a) * SR):int(b(c) * SR)] ** 2).mean()) + 1e-6); print('%-7s song %.1f dB, sounds %.1f dB' % (n, u(song), u(fx)))
