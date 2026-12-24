"""python3 mix.py <song.mp3> <sound folder> : audio.wav (opening with the song, for the motion test) + sfx.wav (sounds only, for the joined reel). r = beats of moves.py, 0 = first frame.
The hall is a crowd that breathes: it sings, roars at the kiss, gasps at the slam and at the NO. Then the door takes the hall away and the rain of dad's scene comes in at dad's level."""
import sys, os, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); q_ = importlib.util.spec_from_file_location('dadmix', HERE + '/../dad-calling/mix.py'); M = importlib.util.module_from_spec(q_); q_.loader.exec_module(M)
import numpy as np
sys.path.insert(0, HERE); from timing import *
from numpy import interp
SR = 48000; b = tr; rn = np.random.default_rng(8); n = int(round(N / 30 * SR)); t = np.arange(n) / SR; B_ = RB(t); R_ = np.interp(B_, *zip(*SLOW))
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
    c = crowd(); pump = .8 + .35 * np.abs(np.cos(np.pi * R_)); lev = interp(R_, [0, .3, 3.9, 4.05, 5, 6.5, 7.9, 8.1, 9.8, 10.1, 11.4, 12.5, 14, 14.8, 16.6, 17.05, 18], [.20, .22, .22, .46, .34, .28, .20, .10, .07, .015, .015, .15, .13, .08, .05, .04, .03]); cut = interp(R_, [13.6, 14.8, 16.9, 17.05], [0, .8, .9, 1])[:, None]; fx += (c * (1 - cut) + M.lp(c, 420) * 1.4 * cut) * (lev * np.where(R_ < 7, pump, 1))[:, None]
    imp, door = f('impact'), f('door'); at = lambda x, R, g: add(x, pl(R, SLOW, 0, 1), g)   # R = beat of the song
    hb = lambda g: [(at(M.boom(.26, 54), R, g), at(M.boom(.22, 46), R + .28, g * .7)) for R in (12, 13, 14)]; hb(.85); [at(gasp(.34), R, g) for R, g in ((12.45, .22), (13.4, .26), (14.35, .20))]; at(M.whoosh(.5), 14.1, .32)   # only his heart and his breath are left
    [at(M.boom(.5, 48), R, .6) for R in (5, 6)]; at(M.whoosh(.45), 6.2, .34); at(f('impact'), 7, .5); at(M.whoosh(.22), 5.85, .32); at(M.slap(32), 6, .4)
    for r in (1, 2, 3): add(M.boom(.3, 62), r, .42); add(M.lp(M.slap(30), 1400), r, .5)   # the whole floor lands
    for R in (2, 3): at(M.whoosh(.2), R - .32, .26)
    add(M.lp(M.slap(30), 1400), 4, .5); add(imp, 4, .55); add(M.boom(1.1, 44), 4, .75); add(M.noise(.35, 700, 9000) * np.exp(-np.arange(int(.35 * SR)) / SR * 13)[:, None], 4, .5); add(M.whoosh(.34), 3.36, .3)
    add(M.cloth(.45), 4.7, .35); [add(M.lp(M.slap(34), 1600), r, .42) for r in (6.1, 6.5, 7, 7.5)]; add(M.whoosh(.4), 6.9, .24); add(clang(), 7.5, .42); add(imp, 7.5, .25)
    add(M.slap(), 8, .9); add(imp, 8, .85); add(M.boom(.9, 46), 8, .8); add(gasp(), 8.1, .30); [add(M.cloth(.26), r, g) for r, g in ((8.1, .5), (8.7, .3), (9.3, .24), (9.8, .2))]
    add(M.boom(1.5, 38), 10, .9); add(imp, 10, .35); add(gasp(.5), 10.12, .34); add(M.lp(M.slap(26), 2600), 10.08, .5)
    add(imp, 11, .8); add(M.boom(.8, 50), 11, .7); add(M.cloth(.3), 11.1, .5); add(M.whoosh(.3), 11.5, .4); add(imp, 12.5, .9); add(M.boom(.9, 46), 12.5, .85); add(M.slap(30), 12.5, .7); add(f('paper_rustle')[:int(.4 * SR)], 12.5, .7)
    [add(M.lp(M.slap(30), 1500), 13 + .5 * i, .38) for i in range(8)]; [add(M.lp(M.slap(34), 2200), 13.25 + .5 * i, .24) for i in range(7)]; [add(M.boom(.3, 60), r, .34) for r in (13, 14, 15, 16)]; [add(M.pop_() if hasattr(M, 'pop_') else M.slap(60), r, .10) for r in (13, 13.5, 14, 14.5, 15, 15.5)]
    add(clang(.5), 16, .3); add(door, 16, .4); add(M.whoosh(.45), 16.45, .42); add(M.slap(), 17, 1.0); add(imp, 17, .95); add(M.boom(.8, 44), 17, .9); add(M.cloth(.4), 17.05, .5); add(M.whoosh(.55), 17.1, .6); return fx
def song_shape(r):
    """r = beats of the whole reel (-36 .. -14). Returns (dull 0..1, gain): the song under water while the picture is slow, back on the cut"""
    B = np.asarray(r) + 36; return np.interp(B, [4.95, 5.05, 6.96, 7, 10.93, 11.03, 14.96, 15.], [0, .55, .55, 0, 0, .92, .92, 0]), np.interp(B, [10.93, 11.03, 14.96, 15.], [1, .55, .62, 1])
def song_(path):
    """the song goes under water while the picture is in slow motion, and comes back with the cut on the beat"""
    s = M.song_at(path, 18.868 - (N - N0) / 30, N / 30)[:n] * .8; k, g = [x[:, None] for x in song_shape(B_ - 36)]; return (s * (1 - k) + M.lp(s, 320) * k * 1.15) * g
if __name__ == '__main__':
    fx = scene_sfx(sys.argv[2]); s = song_(sys.argv[1]); M.save(HERE + '/song_part.wav', s); M.save(HERE + '/sfx.wav', fx / max(1, abs(fx).max())); x = M.master(s + fx); x[-4800:] *= np.linspace(1, 0, 4800)[:, None]; M.save(HERE + '/audio.wav', x); print('sfx peak %.2f' % abs(fx).max()); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for a, c in ((0, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 14), (14, 17), (17, 18)): i, j = int(max(0, b(a)) * SR), int(b(c) * SR); print(a, c, 'song %.1f dB, sounds %.1f dB' % (db(s[i:j]), db(fx[i:j])))
