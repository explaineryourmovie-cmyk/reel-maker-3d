"""python3 sfx.py <song.mp3> <out.wav> [seconds]
The sound of the hook. Beat 0 = .07 s, then one every .5385 s; the song starts at 19.267 s, so its drop comes at 15.13 s. Everything but the song is made here. The song never goes into the repo."""
import importlib.util, os, subprocess, sys, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); q_ = importlib.util.spec_from_file_location('dadmix', HERE + '/../dad-calling/mix.py'); M = importlib.util.module_from_spec(q_); q_.loader.exec_module(M)
SR = 48000; START = 19.267; B = lambda k: .07 + .5385 * k; T_ = lambda d: np.arange(int(d * SR)) / SR; tau = 2 * np.pi; rn = np.random.default_rng(4)
hp = lambda x, f: x - M.lp(x, f); pan = lambda x, p: x * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32)
def ring(d, f, k, parts): t = T_(d); return M.st(sum(a * np.sin(tau * f * m * t + m) * np.exp(-t * k * (1 + .35 * m)) for m, a in parts) * np.minimum(1, t * 2000))
def crownhit(): x = ring(1.5, 1040, 2.2, ((1, 1.), (1.51, .7), (2.32, .6), (3.41, .4), (4.77, .3))); n = hp(M.noise(.05, 900, 12000), 1500) * np.exp(-T_(.05) * 70)[:, None]; x[:len(n)] += n * 2.2; return x / abs(x).max()
def thunk(k=1.): x = M.boom(.22, 82) * .7; n = M.lp(M.noise(.04, 200, 3200), 3000) * np.exp(-T_(.04) * 80)[:, None]; x[:len(n)] += n * 1.4; t = T_(.30); q = M.st(np.sin(tau * 46 * t) * np.sin(tau * 23 * t) * np.exp(-t * 13)) * .30; x = np.concatenate([x, np.zeros((max(0, len(q) - len(x)), 2), np.float32)]); x[:len(q)] += q; return x * k   # the shaft trembles after it lands
def flyby(d=.30): q = np.linspace(0, 1, int(d * SR)); return hp(M.noise(d, 1800, 9000), 1400)[:len(q)] * (np.exp(-((q - .72) / .16) ** 2))[:, None]
def squelch(): x = M.splash(.32, 30, 900) * .8; b = M.boom(.42, 50); n = max(len(x), len(b)); o = np.zeros((n, 2), np.float32); o[:len(x)] += x; o[:len(b)] += b * .9; return o
def creak(d=.26, f=210): t = T_(d); e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** .8; return M.st(np.tanh(2 * np.sin(tau * np.cumsum(f + 60 * np.sin(tau * 7 * t) + 90 * t / d) / SR)) * (.4 + .6 * (np.sin(tau * 38 * t) > 0)) * e) * .4
def main(song, out, dur):
    N = int(dur * SR); raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(START), '-t', str(dur), '-i', song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; S = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); S = np.concatenate([S, np.zeros((max(0, N - len(S)), 2), np.float32)])[:N]; R = np.arange(N) / SR; fx = np.zeros((N, 2), np.float32)
    def at(x, t, g): i = int(t * SR); x = np.asarray(x, np.float32); j = max(0, -i); i = max(0, i); x = x[j:][:max(0, N - i)]; fx[i:i + len(x)] += x * g
    # the war far away: a low rumble, and steel now and then
    war = M.lp(M.noise(dur, 50, 420), 420)[:N]; fx[:len(war)] += war * (.10 * (1 + .5 * np.sin(tau * .7 * R[:len(war)])))[:, None]
    for t in (.33, .86, 1.98, 2.52, 3.05, 3.60, 4.12, 4.66): at(pan(M.lp(ring(.25, rn.uniform(1500, 2600), 16, ((1, 1.), (1.6, .6), (2.7, .4))), 2600), rn.uniform(-.7, .7)), t, .045)
    at(flyby(.10), B(0) - .075, .7); at(crownhit(), B(0), .62); at(M.boom(.7, 44), B(0), .75); at(pan(hp(M.noise(.35, 2000, 9000), 2500) * np.exp(-T_(.35) * 12)[:, None], -.3), B(0) + .02, .16)   # arrow, crown, the pieces
    at(M.whoosh(.52, 160, 2600), B(1) + .02, .55)                                    # we fall with it
    at(squelch(), B(2) - .05, 1.); at(M.lp(crownhit(), 1500)[:int(.4 * SR)], B(2) - .04, .22)
    at(creak(.22, 190), B(3) - .08, .34); at(creak(.32, 230), B(4) - .10, .40); at(M.lp(ring(.3, 620, 12, ((1, 1.), (1.7, .5), (2.9, .3))), 2400), B(4) + .06, .16)   # the helmet, two pushes
    for k, p in ((4, .7), (5, -.75), (7, .6), (8, .4)): at(pan(flyby(.22), p), B(k) - .17, .26); at(pan(thunk(), p * .6), B(k), .50)
    at(ring(.5, 2100, 5, ((1, 1.), (1.62, .5), (2.4, .3))), 2.62, .06)                # the sword comes out of the mud
    at(pan(flyby(.42), .55), B(6) - .32, .55); at(M.whoosh(.26, 500, 7000), B(6) - .25, .6)   # the arrow for the boy, the blade
    at(ring(1.3, 1480, 2.6, ((1, 1.), (1.37, .8), (2.13, .7), (3.3, .5), (5.1, .3))), B(6), .42); at(crownhit()[:int(.2 * SR)], B(6), .25); at(M.boom(.5, 52), B(6), .85); at(pan(flyby(.3), -.4), B(6) + .10, .22)
    at(M.boom(1.0, 34), B(8), .45)
    for i in range(8):   # their king's horse, slow, far away: one hoof every .29 s, as in the picture
        x = M.lp(M.boom(.16, 70), 500) + M.lp(M.noise(.16, 60, 900), 700)[:len(M.boom(.16, 70))] * np.exp(-T_(.16) * 40)[:, None] * .8; at(pan(x, .25), 3.72 + i * .29, .20 + .07 * min(i, 4))
    if dur > 6: at(M.boom(1.3, 38), B(11), .95); at(M.lp(M.noise(.5, 60, 700), 600) * np.exp(-T_(.5) * 7)[:, None], B(11), .5)   # KNEEL.
    at(M.lp(M.whoosh(.55, 120, 1400), 1200), 3.92, .45)                              # the cape swings round, he steps in front
    g = np.interp(R, [0, B(0), B(0) + .02, B(0) + .25, B(1), B(2) - .07, B(2) - .05, B(2) + .10, B(2) + .30, B(6) - .30, B(6) - .12, B(6), B(6) + .10, B(6) + .45, dur], [1, 1, .55, .72, .80, .80, .25, .25, 1, 1, .35, .35, .6, 1, 1]); mix = S * g[:, None] * .72 + fx * .80   # the song ducks under the blow and almost dies as the crown hits the mud, and again just before the blade
    f_ = np.minimum(1, (N - np.arange(N)) / (.04 * SR)); mix *= f_[:, None]; mix = np.tanh(mix * 1.05) * .97
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)
    for n, a, b in (('hit', .07, .3), ('hang', .3, .6), ('fall', .6, 1.1), ('mud', 1.1, 1.3), ('push', 1.6, 2.4), ('end', 2.8, 4.9)): print('%-5s song %6.1f  sounds %6.1f dB' % (n, rms(S * g[:, None] * .72, a, b), rms(fx * .80, a, b)))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 5.)
