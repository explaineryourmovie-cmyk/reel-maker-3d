"""python3 sfx.py <song.mp3> <sound folder>: audio.wav of the 5 second test, with the song. Every punch = whip of air before the beat, deep body and crack on it, chain after it; the memories slam in with a dull hit and break with a splash of glass-like splinters"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../dad-calling'))
from mix import SR, BEAT, lp, rd, song_at, onset, st, noise, boom, slap, whoosh, cloth, master, save
R0 = 15.5; N = int(6.3333 * SR); fx = np.zeros((N, 2), np.float32); rn = np.random.default_rng(8); q_ = lambda d: np.arange(int(d * SR)) / SR; F = sys.argv[2]; imp = onset(rd(F + '/impact.wav'))
def add(x, r, g, early=0.): i = int(((r - R0) * BEAT - early) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
def ring(fs, k, d): t = q_(d); return st(sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate(fs)) * np.exp(-t * k))
HIT = [(17, 1.2), (18, 1.05), (19, 1.2), (20, 1.15), (21, 1.1), (21.5, 1.), (22, 1.2), (22.5, 1.05), (23, 1.3), (25, 2.)]
for r, g in HIT:
    add(whoosh(.18, 500, 7000), r, .34 * g, .18); add(boom(.32, 66), r, .62 * g); add(slap(32), r, .34 * g); add(imp, r, .40 * g); [add(ring((2100 + 340 * i, 3350 + 210 * i, 5200), 32, .12), r + .07 + .11 * i, .03 * g) for i in range(5)]
for r in (18, 20, 22): add(lp(slap(28), 1400), r, .35)
for r in (19, 21, 23): add(noise(.35, 2500, 11000) * np.exp(-q_(.35) * 11)[:, None], r, .22)
add(boom(.4, 60), 16, .8); add(noise(.3, 300, 3000) * np.exp(-q_(.3) * 12)[:, None], 16, .3); add(cloth(.35), 23.5, .25); [add(boom(.16, 58), r_, g_) for r_, g_ in ((24, .5), (24.25, .28), (24.5, .6), (24.75, .3))]; n_ = int(.55 * SR); u_ = np.arange(n_) / n_; add(noise(.55, 200, 5000)[:n_] * (u_ ** 3)[:, None], 25, .4, .55); add(noise(1.0, 60, 500) * np.exp(-q_(1.0) * 3)[:, None], 25.1, .6); add(boom(1.3, 40), 25, .7); add(whoosh(.4, 200, 2500), 27.9, .22, .4)
a = abs(fx); fx = np.where(a < .6, fx, np.sign(fx) * (.6 + .38 * np.tanh((a - .6) / .6))).astype(np.float32); s = song_at(sys.argv[1], 35.135 + R0 * BEAT, N / SR)[:N] * .8; save(HERE + '/audio.wav', master(s + fx)); print('ok', a.max())
