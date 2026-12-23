"""python3 mix.py <song.mp3> <sound folder> : audio.wav (opening with the song, for the motion test) + sfx.wav (sounds only, for the joined reel). r = beats of moves.py, 0 = first frame.
The hall is a crowd that breathes: it sings, roars at the kiss, gasps at the slam and at the NO. Then the door takes the hall away and the rain of dad's scene comes in at dad's level."""
import sys, os, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); q_ = importlib.util.spec_from_file_location('dadmix', HERE + '/../dad-calling/mix.py'); M = importlib.util.module_from_spec(q_); q_.loader.exec_module(M)
import numpy as np
from numpy import interp
SR, BEAT, N = 48000, .508, 275; END = 32 - 213 / 30 / BEAT; b = lambda r: N / 30 + (r - END) * BEAT; rn = np.random.default_rng(8); n = int(round(N / 30 * SR)); t = np.arange(n) / SR; R_ = END + (t - N / 30) / BEAT
def crowd(k=46):
    """many small voices: own pitch, own glide, own vowel, spread left to right"""
    o = np.zeros((n, 2), np.float32)
    for i in range(k):
        f = rn.uniform(190, 640) * (1 + .10 * np.interp(t, np.linspace(0, t[-1], 14), rn.normal(size=14))); ph = 2 * np.pi * np.cumsum(f) / SR; a = np.clip(np.interp(t, np.linspace(0, t[-1], 22), rn.normal(.35, .55, 22)), 0, 1); v = sum(np.sin(ph * h + rn.uniform(0, 6)) * np.exp(-((h * f.mean() - 850) / 700) ** 2) for h in range(1, 6)); p = rn.uniform(.15, .85); x = v * a; o[:, 0] += x * (1 - p); o[:, 1] += x * p
    z = M.noise(t[-1] + 1 / SR, 500, 2600); z = np.resize(z, (n, 2)); return o / abs(o).max() * .55 + z * .5
def clang(d=.7): q = np.arange(int(d * SR)) / SR; return M.st(sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * k) for f, a, k in ((412, .8, 7), (988, .7, 9), (1547, .6, 11), (2310, .4, 15), (3275, .3, 20)))) * .5
def gasp(d=.42): q = np.linspace(0, 1, int(d * SR)); return M.noise(d, 900, 4200) * (np.sin(np.pi * q ** .7) ** 1.5)[:, None]
def scene_sfx(folder):
    fx = np.zeros((n, 2), np.float32); f = lambda x: M.onset(M.rd(folder + '/' + x + '.wav'))
    def add(x, r, g): i = int(b(r) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:n - i]; fx[i:i + len(x)] += x * g
    c = crowd(); pump = .8 + .35 * np.abs(np.cos(np.pi * R_)); lev = interp(R_, [0, .3, 3.9, 4.05, 5, 6.5, 7.9, 8.1, 9.8, 10.1, 11.4, 12.5, 14, 14.8, 16.6, 17.05, 18], [.16, .19, .19, .42, .36, .24, .20, .10, .07, .05, .06, .13, .12, .07, .04, .004, 0]); cut = interp(R_, [13.6, 14.8, 16.9, 17.05], [0, .8, .9, 1])[:, None]; fx += (c * (1 - cut) + M.lp(c, 420) * 1.4 * cut) * (lev * np.where(R_ < 7, pump, 1))[:, None]
    imp, door = f('impact'), f('door'); rain = np.resize(M.onset(M.rd(folder + '/rain_loop.wav')), (n, 2)); fx += rain * (interp(R_, [14.2, 15.0, 16, 17], [0, .05, .10, .115]))[:, None]
    for r in (1, 2, 3): add(M.boom(.3, 62), r, .42); add(M.lp(M.slap(30), 1400), r, .5)   # the whole floor lands
    add(M.lp(M.slap(30), 1400), 4, .5); add(imp, 4, .55); add(M.boom(1.1, 44), 4, .75); add(M.noise(.35, 700, 9000) * np.exp(-np.arange(int(.35 * SR)) / SR * 13)[:, None], 4, .5); add(M.whoosh(.34), 3.36, .3)
    add(M.cloth(.45), 4.7, .35); [add(M.lp(M.slap(34), 1600), r, .42) for r in (6.15, 6.5, 6.85, 7.2, 7.55)]; add(M.whoosh(.4), 6.9, .24); add(clang(), 7.42, .42); add(imp, 7.42, .25)
    add(M.slap(), 8, .9); add(imp, 8, .85); add(M.boom(.9, 46), 8, .8); add(gasp(), 8.1, .30); [add(M.cloth(.26), r, g) for r, g in ((8.1, .5), (8.7, .3), (9.3, .24), (9.8, .2))]
    add(M.boom(1.5, 38), 10, .9); add(imp, 10, .35); add(gasp(.5), 10.12, .34); add(M.lp(M.slap(26), 2600), 10.35, .5)
    add(M.cloth(.3), 11.45, .5); add(M.whoosh(.3), 11.5, .4); add(imp, 12, .7); add(M.boom(.7, 52), 12, .65); add(M.slap(36), 12.45, .55); add(f('paper_rustle')[:int(.4 * SR)], 12.45, .5)
    [add(M.lp(M.slap(30), 1500), r, .34) for r in [12.6] + [12.85 + .42 * i for i in range(9)]]; [add(M.lp(M.slap(34), 2200), 13 + .42 * i, .26) for i in range(9)]; [add(M.boom(.3, 60), r, .3) for r in (13, 14, 15, 16)]
    add(M.whoosh(.5, 200, 3000), 14.1, .34); add(door, 17.0, .55); add(M.boom(.4, 60), 17.0, .4); [add(M.splash(.28, 18), r, g) for r, g in ((17.1, .22), (17.26, .2), (17.5, .25), (17.72, .2), (17.84, .18))]; return fx
if __name__ == '__main__':
    fx = scene_sfx(sys.argv[2]); s = M.song_at(sys.argv[1], 18.868, N / 30) * .8; s = s[:n]; M.save(HERE + '/sfx.wav', fx / max(1, abs(fx).max())); x = M.master(s + fx); x[-4800:] *= np.linspace(1, 0, 4800)[:, None]; M.save(HERE + '/audio.wav', x); print('sfx peak %.2f' % abs(fx).max()); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for a, c in ((0, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 14), (14, 17), (17, 18)): i, j = int(max(0, b(a)) * SR), int(b(c) * SR); print(a, c, 'song %.1f dB, sounds %.1f dB' % (db(s[i:j]), db(fx[i:j])))
