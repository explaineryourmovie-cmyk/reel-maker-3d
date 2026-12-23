"""python3 mix.py <song.mp3> <sound folder> : audio.wav (this scene with the song, for the motion test) + sfx.wav (sounds only, for the joined reel). r = beats, 0 = the drop.
Street rain all through, the shove, the slammed door, a phone that keeps ringing, the heel, then slow motion: everything dull, a heartbeat on every step of the bars, a pulled-in breath, a held tenth of silence. The grab: slap + hit + boom. Two pulls, the hug. No glass."""
import json, os, subprocess, sys, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR, BEAT, DROP = 48000, .508, 213 / 30; rn = np.random.default_rng(3)
b = lambda r: DROP + r * BEAT
def lp(x, f): n = len(x); m = 2 ** int(np.ceil(np.log2(n + 4096))); F = np.fft.rfft(x, m, axis=0); k = np.fft.rfftfreq(m, 1 / SR)[:, None]; return np.fft.irfft(F / (1 + (k / f) ** 2) ** 1.5, m, axis=0)[:n].astype(np.float32)
def rd(p):
    q = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout; return np.frombuffer(q, np.float32).reshape(-1, 2).copy()
def song_at(p, t0, d):
    q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.5f' % t0, '-t', '%.5f' % d, '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout; q = np.frombuffer(q, np.float32).reshape(-1, 2); o = np.zeros((int(round(d * SR)), 2), np.float32); o[:len(q)] = q[:len(o)]; return o
def onset(a): a = a / abs(a).max(); e = abs(a).max(1); return a[max(0, int(np.argmax(e > .35)) - 200):]
st = lambda x: np.stack([x, x], 1).astype(np.float32)
def noise(d, f0, f1=None): x = rn.normal(size=(int(d * SR), 2)).astype(np.float32); x = x - lp(x, f0); x = lp(x, f1) if f1 else x; return x / abs(x).max()
def boom(d=.9, f=46): q = np.arange(int(d * SR)) / SR; return st(np.sin(2 * np.pi * np.cumsum(f + 120 * np.exp(-q * 26)) / SR) * np.exp(-q * 4.2))
def slap(k=48): q = np.arange(int(.14 * SR)) / SR; return noise(.14, 500, 5000) * np.exp(-q * k)[:, None]
def splash(d, k, f=900): q = np.arange(int(d * SR)) / SR; return noise(d, f, 7000) * np.exp(-q * k)[:, None] * .7 + noise(d, 60, 500) * np.exp(-q * k * .7)[:, None] * .8
def whoosh(d, f0=300, f1=4500): q = np.linspace(0, 1, int(d * SR)); return noise(d, f0, f1) * (np.sin(np.pi * q ** 2.2) ** 1.6)[:, None]   # loudest near its end
def heart():
    d_ = np.arange(int(.5 * SR)) / SR; k = lambda t0, f, a: a * np.where(d_ >= t0, np.sin(2 * np.pi * f * (d_ - t0) * (1 + .5 * np.exp(-(d_ - t0).clip(0) * 40))) * np.exp(-(d_ - t0).clip(0) * 17), 0); return st(np.tanh(1.8 * (k(0, 58, 1.) + k(.17, 50, .75))))
def cloth(d=.3): q = np.linspace(0, 1, int(d * SR)); return noise(d, 900, 3800) * (np.sin(np.pi * q) ** 2 * (.6 + .4 * np.sin(q * 90)))[:, None]
def song_shape(r):
    """what the scene does to the song: (share that is dull, volume) at beat r"""
    return np.interp(r, [-4.7, -4.45, -.02, 0], [0, .85, .85, 0]), np.interp(r, [-.26, -.2, -.005, 0], [1, .04, .04, 1])
def scene_sfx(folder, dur):
    N = int(round(dur * SR)); t = np.arange(N) / SR; fx = np.zeros((N, 2), np.float32); R_ = (t - DROP) / BEAT; f = lambda n: folder + '/' + n + '.wav'
    def add(x, r, g):
        i = int(b(r) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; fx[i:i + len(x)] += x * g
    rain = np.resize(onset(rd(f('rain_loop'))), (N, 2)); dull = lp(rain, 700); u = np.interp(R_, [-4.7, -4.3, -.1, 0], [0, 1, 1, 0])[:, None]; fx += (rain * (1 - u) * .115 + dull * u * .10) * np.interp(R_, [-.3, -.2, -.01, 0], [1, .1, .1, 1])[:, None]
    imp, door = onset(rd(f('impact'))), onset(rd(f('door')))
    add(whoosh(.36), -13.85, .3); add(imp, -13.12, .5); add(cloth(), -13.1, .3); [add(splash(.3, 16), r, g) for r, g in ((-12.95, .22), (-12.35, .18), (-11.65, .2), (-11.1, .12))]
    add(door, -10, .6); add(boom(.5, 58), -10, .4); add(imp, -10, .25)
    ph = (t * 1.25) % 1; bz = np.tanh(2.5 * np.sin(2 * np.pi * 158 * t)) + .35 * np.sin(2 * np.pi * 1318 * t) * (ph < .27) + .35 * np.sin(2 * np.pi * 1568 * t) * (ph >= .27); bz *= np.clip(np.minimum(ph / .02, (.55 - ph) / .03), 0, 1); bz = st(bz)
    e = np.interp(R_, [-10.75, -10.6, -9.6, -7.2, -6.2, -4.7, -2.2, -.4, -.3], [0, .5, 1, 1, .6, .5, .3, .2, 0])[:, None]; fx += (lp(bz, 2600) * (1 - u) + lp(bz, 420) * 1.3 * u) * .10 * e
    [add(splash(.2, 24), r, .1) for r in (-5.6, -5.3)]; q = np.arange(int(.22 * SR)) / SR; add(st(np.sin(2 * np.pi * np.cumsum(1500 - 3200 * q) / SR) * np.exp(-q * 14)) * .6 + slap(30)[:1] * 0, -4.68, .16); add(splash(.6, 8, 700), -4.6, .5); add(boom(1.4, 36), -4.55, .5)
    for r, g in ((-4, .5), (-3, .62), (-2, .74), (-1, .9)): add(heart(), r, g)
    [add(lp(slap(26), 900), r, .35) for r in (-3.3, -2.2, -1.35)]   # dad's running steps, far away
    n = int(.62 * SR); q = np.arange(n) / n; add(noise(.62, 300, 6000) * (q ** 3)[:, None], -1.44, .34)
    add(slap(), 0, .85); add(imp, 0, .9); add(boom(1.2, 42), 0, .85); add(splash(.5, 12), 0, .3)
    for r, g in ((1, 1.), (2, 1.15)): add(whoosh(.24), r - .47, .34 * g); add(cloth(.34), r - .1, .42 * g); add(imp, r, .5 * g); add(boom(.5, 60), r, .42 * g); add(slap(), r, .3)
    add(splash(.4, 12), 2.35, .3); add(slap(30), 3.02, .4); add(boom(.4, 70), 3.02, .5); add(cloth(.5), 3.0, .3); [add(lp(slap(), 900), r, .55) for r in (4, 5, 6)]
    return fx
def master(x, peak=.96): x = np.tanh(x / 1.25) * 1.25; return x * peak / abs(x).max()
def save(p, x): w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
if __name__ == '__main__':
    J = json.load(open(HERE + '/beats.json')); D_ = json.load(open(HERE + '/plan.json'))['dur']; fx = scene_sfx(sys.argv[2], D_); s = song_at(sys.argv[1], J['song_from'], D_) * .8; r = (np.arange(len(s)) / SR - DROP) / BEAT; d, v = song_shape(r); s = (s * (1 - d)[:, None] + lp(s, 900) * .8 * d[:, None]) * v[:, None]
    save(HERE + '/sfx.wav', fx / max(1, abs(fx).max())); x = master(s + fx); x[-4800:] *= np.linspace(1, 0, 4800)[:, None]; save(HERE + '/audio.wav', x)
    print('sfx peak %.2f' % abs(fx).max()); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for a, c, n in ((-13.9, -13.1, 'before'), (-13.1, -11, 'shove'), (-9.5, -7, 'phone'), (-4.4, -.3, 'fall'), (-.2, -.01, 'gap'), (0, 1, 'drop'), (1, 3, 'pulls'), (4, 6.8, 'hug')): i, j = int(b(a) * SR), int(b(c) * SR); print('%-7s song %.1f dB, sounds %.1f dB' % (n, db(s[i:j]), db(fx[i:j])))
