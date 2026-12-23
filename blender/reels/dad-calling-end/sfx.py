"""python3 sfx.py <song.mp3> <sound folder>: sfx.wav (sounds only, for the joined reel) + audio.wav (with the song, for the motion test). r = beats after dad's grab, this part is r 7 to 59.5. Tools come from dad-calling/mix.py, so all parts sound like one film."""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../dad-calling'))
from mix import SR, BEAT, lp, rd, song_at, onset, st, noise, boom, slap, splash, whoosh, heart, cloth, master, save
D_ = json.load(open(HERE + '/plan.json'))['dur']; N = int(round(D_ * SR)); fx = np.zeros((N, 2), np.float32); R_ = np.arange(N) / SR / BEAT + 7; rn = np.random.default_rng(8); q_ = lambda d: np.arange(int(d * SR)) / SR
def add(x, r, g, early=0.): i = int(((r - 7) * BEAT - early) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
def ring(fs, k, d, g=1.): t = q_(d); return st(sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate(fs)) * np.exp(-t * k) * g)
def chain(d=.45): return sum((np.pad(ring((2100 + 340 * i, 3350 + 210 * i, 5200), 32, .12), ((int((.02 + .055 * i + rn.uniform(0, .02)) * SR), int(d * SR)), (0, 0)))[:int(d * SR)] * .3 for i in range(6)))
def thud(k): return np.concatenate([lp(noise(.05, 80, 1400), 1400), np.zeros((int(.2 * SR), 2))]).astype(np.float32) * .7 + (boom(.25, 74) * .9)
K_ = os.path.join(HERE, '../../../app/vendor/sfx/new/')
def crowd(n): x = rd(K_ + 'crowd_cheer.mp3'); x = x / abs(x).max(); k = int(.4 * SR); f = np.linspace(0, 1, k)[:, None]; m = x[:-k].copy(); m[:k] = m[:k] * f + x[-k:] * (1 - f); return np.resize(m, (n, 2))   # loops without a click
def creak(d, f0, f1): t = q_(d); f = np.linspace(f0, f1, len(t)) * (1 + .03 * np.sin(2 * np.pi * 17 * t)); s = np.sin(2 * np.pi * np.cumsum(f) / SR); return st(np.tanh(3 * s) * (np.sin(np.pi * t / d) ** 2) * (.5 + .5 * np.sin(2 * np.pi * 43 * t) ** 2)) * .5
F = sys.argv[2]; imp = onset(rd(F + '/impact.wav')); rain = np.resize(onset(rd(F + '/rain_loop.wav')), (N, 2)); dull = lp(rain, 650)
fx += rain * (np.interp(R_, [7, 12.4, 13.8, 27.8, 28.3, 30.8, 31.1], [.11, .11, 0, 0, .15, .15, 0]))[:, None] + dull * np.interp(R_, [25.9, 26.2, 28, 28.4, 30.8, 31.1, 31.9, 32], [0, .14, .14, 0, 0, .14, .1, 0])[:, None]
w = noise(D_, 180, 900)[:N]; w = np.pad(w, ((0, N - len(w)), (0, 0))); fx += w * (np.interp(R_, [13, 14, 18, 19.5], [0, .05, .05, 0]) * (1 + .5 * np.sin(R_ * 1.3)))[:, None]
# yard
for r, g in ((8, .55), (9, .5), (10, .6), (11, .35), (14, .7), (15, .9), (16, .75), (17, 1.), (17.5, .7), (18, 1.05), (19, .85), (20, 1.15), (21, .85), (21.5, 1.1), (22, .85), (22.5, 1.15), (23, .9), (23.5, 1.2), (24, 1.)):
    add(thud(1), r, .62 * g); add(slap(40), r, .26 * g); add(whoosh(.16, 700, 6500), r, .30 * g, .16); add(chain(), r + .06, .10 * g); g > .95 and add(imp, r, .28 * g)
for i in range(3): t = q_(.42); add(noise(.42, 500, 2600) * (np.sin(np.pi * t / .42) ** 2)[:, None], 11.35 + .62 * i, .07)
add(cloth(.2), 12, .22); add(cloth(.35), 24.3, .25); add(whoosh(.32, 250, 5200), 25, .6, .32); add(imp, 25, .95); add(boom(1.3, 40), 25, .8); add(thud(1), 25, .8); add(chain(.6), 25.05, .3); add(chain(.6), 25.75, .22); [add(lp(slap(28), 1100), r, .3) for r in (25.12, 25.35, 25.55)]; add(whoosh(.4, 200, 2500), 26, .22, .4)
# bedroom and street
add(cloth(.3), 26.6, .2); add(noise(.12, 3000, 9000) * np.exp(-q_(.12) * 30)[:, None], 26.65, .08); add(creak(.22, 210, 260), 27.1, .10); add(ring((3100, 4700, 6900), 26, .25), 28.72, .10); add(ring((3600, 5200, 7700), 14, .5), 29, .24); add(ring((2900, 6100), 20, .3), 29.1, .12); [add(splash(.25, 18), r, g) for r, g in ((29.62, .20), (30.06, .18), (30.66, .13), (31.24, .08))]; add(creak(.25, 170, 220), 31.3, .12); add(whoosh(.24, 300, 6000), 32, .75, .24)
# fight
gasp = rd(K_ + 'crowd_gasp.mp3'); add(gasp / abs(gasp).max(), 45.1, .4)
add(imp, 32, .75); add(boom(.8, 48), 32, .6); fx += crowd(N) * np.interp(R_, [31.99, 32.1, 45, 45.5, 48, 48.4, 50, 51, 52.5, 54, 54.6, 57.8, 58, 58.3], [0, .14, .18, .03, .03, .24, .20, .55, .30, .22, .45, .32, .15, 0])[:, None]
for r, g, k in ((33, 1., 'h'), (35, .7, 'b'), (36, .6, 'g'), (37, .6, 'h'), (37.5, .65, 'h'), (38, .75, 'b'), (39, 1., 'h'), (40, .6, 'h'), (40.5, .65, 'h'), (41, .8, 'b'), (42, .55, 'g'), (42.5, .55, 'g'), (43, .7, 'g'), (43.5, .6, 'g'), (45, 1.25, 'h')):
    add(whoosh(.15, 600, 6500), r, .36 * g, .15); add(slap(34 if k == 'h' else 55), r, (.55 if k == 'h' else .3) * g); add(thud(1), r, (.45 if k == 'h' else .7) * g); g >= 1 and (add(imp, r, .7 * g), add(boom(.6, 52), r, .5 * g))
[add(whoosh(.26, 260, 5200), r, .4, .2) for r in (34, 44)]; [add(creak(.18, 120, 150), r, .10) for r in (42.6, 43.6)]
for r, g in ((45.6, .6), (46.2, .7), (46.9, .85), (47.4, 1.)): add(heart(), r, g)
n = int(.5 * SR); u = np.arange(n) / n; add(noise(.5, 300, 6000) * (u ** 3)[:, None], 47.75, .3, .5)
add(imp, 48, .95); add(slap(30), 48, .8); add(boom(1.2, 42), 48, .85); add(ring((92, 184, 277), 9, .5), 48, .45); add(creak(.5, 90, 190), 48.15, .32); t = q_(.6); add(st(np.sin(2 * np.pi * (118 + 26 * np.exp(-t * 5)) * t) * np.exp(-t * 6) * (1 + .5 * np.sin(2 * np.pi * 9 * t))), 49.3, .55); add(whoosh(.33, 250, 6000), 50, .7, .33)
add(imp, 50, 1.1); add(slap(30), 50, .9); add(boom(1.2, 44), 50, .95); add(ring((2700, 4100), 18, .3), 50.5, .04); add(thud(1), 51, 1.); add(boom(1., 38), 51, .9); add(imp, 51, .5); add(lp(slap(20), 900), 51.45, .4)
add(whoosh(.45, 200, 1800), 53, .16, .3); add(noise(.03, 1500, 7000), 53.93, .25); add(thud(1), 54.5, .35); add(cloth(.25), 54.4, .25); add(cloth(.2), 55.9, .15); add(boom(1.1, 40), 58, .7)
pk = abs(fx).max(); a_ = abs(fx); fx = np.where(a_ < .6, fx, np.sign(fx) * (.6 + .38 * np.tanh((a_ - .6) / .6))).astype(np.float32); save(HERE + '/sfx.wav', fx)   # the biggest hits are rounded, never the whole track turned down
print('sfx peak %.2f' % pk)
SONG = sys.argv[1]; n1 = int(round((40 - 7) * BEAT * SR)); s = np.concatenate([song_at(SONG, 38.691, n1 / SR), song_at(SONG, 63.583, (N - n1) / SR)])[:N] * .8
from assemble import shape
d, v = shape(R_); s = (s * (1 - d)[:, None] + lp(s, 900) * .85 * d[:, None]) * v[:, None]; x = master(s + fx); save(HERE + '/audio.wav', x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
for a, b, n in ((8, 12, 'rain'), (14, 18, 'snow'), (20, 25, 'sun'), (26, 28, 'gloves'), (28.5, 31, 'scooter'), (33, 45, 'fight'), (45.6, 47.7, 'fall'), (48, 49, 'rope'), (50, 52, 'knock-out'), (54, 58, 'sign')): i, j = int((a - 7) * BEAT * SR), int((b - 7) * BEAT * SR); print('%-10s song %.1f dB, sounds %.1f dB' % (n, db(s[i:j]), db(fx[i:j])))
