"""python3 mix.py <song.mp3> <sound folder> : audio.wav (this scene with the song, for the motion test) + sfx.wav (sounds only, for the joined reel). r = beats, 0 = the drop.
Street rain all through. He hits the stone (-13), the door slams (-12), the phone rings (-10), dad's message (-8), the scooter (-6), the heel (-4.5); slow motion: everything dull, a heartbeat per shot, dad's running steps, a held tenth of silence.
The grab (0), the body against the wall (1), two heaves (2, 3), into dad's arms (4), three turns of tape that snap tight (12, 13, 14), the fist (15)."""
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
    # 8 to 12: the song sinks while he cries on dad's shoulder and rises again into the first turn of tape (person, 2026-12-24: song rise where it feels flat)
    return np.interp(r, [-4.7, -4.45, -.02, 0, 7.9, 8.4, 10.2, 11.95], [0, .85, .85, 0, 0, .7, .7, 0]), np.interp(r, [-.26, -.2, -.005, 0, 7.9, 8.4, 10.2, 11.95], [1, .04, .04, 1, 1, .58, .62, 1])
def scene_sfx(folder, dur):
    N = int(round(dur * SR)); t = np.arange(N) / SR; fx = np.zeros((N, 2), np.float32); R_ = (t - DROP) / BEAT; f = lambda n: folder + '/' + n + '.wav'
    def add(x, r, g):
        i = int(b(r) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; fx[i:i + len(x)] += x * g
    rain = np.resize(onset(rd(f('rain_loop'))), (N, 2)); dull = lp(rain, 700); u = np.interp(R_, [-4.7, -4.3, -.1, 0], [0, 1, 1, 0])[:, None]; fx += (rain * (1 - u) * .115 + dull * u * .10) * np.interp(R_, [-.3, -.2, -.01, 0], [1, .1, .1, 1])[:, None]
    imp, door = onset(rd(f('impact'))), onset(rd(f('door')))
    tone = lambda f0, d, k: st(np.sin(2 * np.pi * f0 * np.arange(int(d * SR)) / SR) * np.exp(-np.arange(int(d * SR)) / SR * k))
    add(whoosh(.40), -13.95, .4); add(imp, -13.05, .7); add(boom(.6, 52), -13.05, .5); add(slap(), -13.05, .3); add(cloth(.4), -13.0, .35); [add(splash(.3, 14), r, g) for r, g in ((-13.02, .35), (-12.7, .25), (-11.3, .14))]
    add(door, -12.02, .8); add(boom(.7, 50), -12, .6); add(imp, -12, .4)
    ph = (t * 1.25) % 1; bz = np.tanh(2.5 * np.sin(2 * np.pi * 158 * t)) + .35 * np.sin(2 * np.pi * 1318 * t) * (ph < .27) + .35 * np.sin(2 * np.pi * 1568 * t) * (ph >= .27); bz *= np.clip(np.minimum(ph / .02, (.55 - ph) / .03), 0, 1); bz = st(bz)
    e = np.interp(R_, [-11, -10.6, -10, -8.3, -8.2], [0, .3, 1, 1, 0])[:, None]; fx += lp(bz, 2600) * .13 * e; add(tone(1174, .3, 14) + 0, -8, .20); add(tone(1568, .5, 9), -7.82, .20)
    n = int(2.6 * SR); q = np.arange(n) / SR; mo = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(74 - 12 * q) / SR) * (.7 + .3 * np.sin(2 * np.pi * 19 * q))); mo = lp(st(mo), 420) * np.interp(q, [0, .28, 1.0, 1.2], [0, 1, .5, 0])[:, None]; add(mo, -6.3, .30); add(whoosh(.3), -6.45, .25)
    [add(splash(.2, 24), r, .16) for r in (-5.4, -5.0, -4.62)]; q = np.arange(int(.22 * SR)) / SR; add(st(np.sin(2 * np.pi * np.cumsum(1500 - 3200 * q) / SR) * np.exp(-q * 14)) * .6, -4.6, .22); add(splash(.6, 8, 700), -4.5, .5); add(boom(1.4, 36), -4.5, .6)
    for r, g in ((-4, .5), (-3, .66), (-2, .8), (-1, .95)): add(heart(), r, g); add(boom(.5, 40), r, .22 * g)
    [(add(lp(slap(22), 1500), r, g), add(lp(splash(.2, 22), 2600), r, g * .5)) for r, g in ((-2.95, .55), (-2.5, .6), (-2, .6), (-1.5, .5), (-1.05, .5))]   # dad's running steps
    n = int(.62 * SR); q = np.arange(n) / n; add(noise(.62, 300, 6000) * (q ** 3)[:, None], -1.44, .40)
    add(slap(), 0, 1.); add(imp, 0, 1.); add(boom(1.3, 42), 0, 1.); add(splash(.5, 12), 0, .3); add(whoosh(.42), .12, .35)
    add(imp, 1, .95); add(boom(.8, 48), 1, .8); add(door, 1, .3); add(slap(30), 1, .4); add(cloth(.3), .62, .4); [add(lp(slap(30), 1800), r, .28) for r in (1.36, 1.62, 1.9)]
    for r, g in ((2.1, .8), (3.05, 1.1)): add(whoosh(.26), r - .3, .38 * g); add(cloth(.36), r - .05, .5 * g); add(imp, r, .45 * g); add(boom(.5, 60), r, .45 * g); add(slap(), r, .3)
    add(whoosh(.40), 3.2, .4); add(imp, 4, .75); add(boom(.7, 52), 4, .7); add(cloth(.5), 3.97, .5); add(slap(26), 4, .4); [add(lp(slap(), 900), r, .55) for r in (5, 6, 7, 9, 11)]; [add(cloth(.5), r, .14) for r in (4.6, 8.2)]
    for r, g in ((12, .8), (13, .9), (14, 1.)): add(noise(.26, 1400, 7500) * (np.linspace(0, 1, int(.26 * SR)) ** 2)[:, None], r - .5, .24 * g); add(slap(40), r, .6 * g); add(imp, r, .35 * g); add(boom(.4, 66), r, .4 * g)
    add(cloth(.2), 14.9, .3); add(slap(20), 15.02, .7); add(imp, 15.02, .7); add(boom(.7, 50), 15.02, .8); n = int(.5 * SR); q = np.arange(n) / n; add(noise(.5, 300, 6000) * (q ** 3)[:, None], 15.02, .3)
    return fx
def master(x, peak=.96): x = np.tanh(x / 1.25) * 1.25; return x * peak / abs(x).max()
def save(p, x): w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
if __name__ == '__main__':
    J = json.load(open(HERE + '/beats.json')); D_ = json.load(open(HERE + '/plan.json'))['dur']; fx = scene_sfx(sys.argv[2], D_); s = song_at(sys.argv[1], J['song_from'], D_) * .8; r = (np.arange(len(s)) / SR - DROP) / BEAT; d, v = song_shape(r); s = (s * (1 - d)[:, None] + lp(s, 900) * .8 * d[:, None]) * v[:, None]
    save(HERE + '/sfx.wav', fx / max(1, abs(fx).max())); x = master(s + fx); x[-4800:] *= np.linspace(1, 0, 4800)[:, None]; save(HERE + '/audio.wav', x)
    print('sfx peak %.2f' % abs(fx).max()); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for a, c, n in ((-14, -13.1, 'flight'), (-13.1, -11, 'landing'), (-9.8, -6.5, 'phone'), (-4.4, -.3, 'fall'), (-.2, -.01, 'gap'), (0, 1, 'drop'), (1, 3, 'pulls'), (4, 12, 'hug'), (12, 16, 'tape')): i, j = int(b(a) * SR), int(b(c) * SR); print('%-7s song %.1f dB, sounds %.1f dB' % (n, db(s[i:j]), db(fx[i:j])))
