"""python3 sfx.py <song.mp3> <sound folder>: sfx.wav (sounds only, for the joined reel) + audio.wav (with the song, for the motion test). r = beats after dad's grab, this part is r 16 to 90.5. Tools come from dad-calling/mix.py, so all parts sound like one film."""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../dad-calling'))
from mix import SR, BEAT, lp, rd, song_at, onset, st, noise, boom, slap, splash, whoosh, heart, cloth, master, save
from songbed import song_bed, song_shape
D_ = json.load(open(HERE + '/plan.json'))['dur']; N = int(round(D_ * SR)); fx = np.zeros((N, 2), np.float32); CA, CB = 50.5, 58.5; R_ = np.arange(N) / SR / BEAT + 16; R_ = np.where(R_ >= CA, R_ + CB - CA, R_); bt = lambda r: (r - 16 - (CB - CA if r >= CB else max(0., r - CA))) * BEAT; rn = np.random.default_rng(8); q_ = lambda d: np.arange(int(d * SR)) / SR
def add(x, r, g, early=0.):
    if CA <= r < CB: return   # this bar is left out
    i = int((bt(r) - early) * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
def ring(fs, k, d, g=1.): t = q_(d); return st(sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate(fs)) * np.exp(-t * k) * g)
def chain(d=.45): return sum((np.pad(ring((2100 + 340 * i, 3350 + 210 * i, 5200), 32, .12), ((int((.02 + .055 * i + rn.uniform(0, .02)) * SR), int(d * SR)), (0, 0)))[:int(d * SR)] * .3 for i in range(6)))
def thud(k): return np.concatenate([lp(noise(.05, 80, 1400), 1400), np.zeros((int(.2 * SR), 2))]).astype(np.float32) * .7 + (boom(.25, 74) * .9)
K_ = os.path.join(HERE, '../../../app/vendor/sfx/new/')
def crowd(n): x = rd(K_ + 'crowd_cheer.mp3'); x = x / abs(x).max(); k = int(.4 * SR); f = np.linspace(0, 1, k)[:, None]; m = x[:-k].copy(); m[:k] = m[:k] * f + x[-k:] * (1 - f); return np.resize(m, (n, 2))   # loops without a click
def creak(d, f0, f1): t = q_(d); f = np.linspace(f0, f1, len(t)) * (1 + .03 * np.sin(2 * np.pi * 17 * t)); s = np.sin(2 * np.pi * np.cumsum(f) / SR); return st(np.tanh(3 * s) * (np.sin(np.pi * t / d) ** 2) * (.5 + .5 * np.sin(2 * np.pi * 43 * t) ** 2)) * .5
F = sys.argv[2]; imp = onset(rd(F + '/impact.wav')); rain = np.resize(onset(rd(F + '/rain_loop.wav')), (N, 2)); dull = lp(rain, 650)
fx += rain * (np.interp(R_, [29.2, 30.2, 32.9, 33.2, 34.7, 34.9, 35.5, 35.8], [0, .16, .16, .22, .22, .16, .1, 0]))[:, None] + dull * np.interp(R_, [27.9, 28.2, 29.5, 30.2, 35.5, 36], [0, .14, .14, 0, .08, 0])[:, None]
w = noise(D_, 180, 900)[:N]; w = np.pad(w, ((0, N - len(w)), (0, 0))); fx += w * (np.interp(R_, [15, 16, 20, 23, 25, 26], [.05, .05, .03, .03, .06, .02]) * (1 + .5 * np.sin(R_ * 1.3)))[:, None]
def punch(r, g, big=False):
    """whip of air, deep body, crack. big = also the low boom and a tail"""
    add(whoosh(.18, 500, 7000), r, .34 * g, .18); add(boom(.32, 66), r, .60 * g); add(slap(32), r, .36 * g); add(imp, r, (.65 if big else .36) * g)
    if big: add(boom(1.2, 42), r, .6 * g); add(noise(1.0, 60, 500) * np.exp(-q_(1.0) * 3)[:, None], r + .1, .4 * g)
# yard
for r, g in ((16, 1.2), (17, 1.), (18, 1.1), (19, 1.05), (20, 1.1), (21, 1.), (21.5, .95), (22, 1.1), (22.5, 1.), (23, 1.2)): punch(r, g); add(chain(), r + .06, .10 * g)
for r in (18, 20, 22): add(lp(slap(28), 1400), r + .02, .3)
for r in (19, 21, 23): add(noise(.35, 2500, 11000) * np.exp(-q_(.35) * 11)[:, None], r, .2)
def swell(r, d, g): n = int(d * SR); u = np.arange(n) / n; add(noise(d, 200, 5000)[:n] * (u ** 3)[:, None], r, g, d)
add(cloth(.35), 23.5, .25); [add(boom(.16, 58), r, g) for r, g in ((24, .5), (24.25, .28), (24.5, .6), (24.75, .3))]; swell(25, .55, .4); punch(25, 1.5, True); add(chain(.6), 25.3, .3); add(chain(.6), 26.6, .2); add(whoosh(.4, 200, 2500), 28, .22, .4)
# gloves, scooter
add(cloth(.3), 28.7, .2); add(noise(.12, 3000, 9000) * np.exp(-q_(.12) * 30)[:, None], 28.8, .08); add(creak(.22, 210, 260), 29.2, .10); add(ring((3100, 4700, 6900), 26, .25), 31.72, .10); add(ring((3600, 5200, 7700), 14, .5), 32, .34); add(ring((2900, 6100), 20, .3), 32.15, .14); [add(splash(.25, 18), r, g) for r, g in ((33.0, .20), (33.65, .18), (34.55, .13), (35.4, .08))]; add(creak(.25, 170, 220), 35.3, .12); add(whoosh(.24, 300, 6000), 36, .75, .24); punch(36, .7)
# fight: h = head, b = body, g = on the gloves
gasp = rd(K_ + 'crowd_gasp.mp3'); add(gasp / abs(gasp).max(), 60.3, .45); fx += crowd(N) * np.interp(R_, [35.99, 36.1, 56, 57, 59.6, 60, 61.0, 61.4, 63.7, 65.2, 65.6, 67, 67.7, 68, 68.4, 71, 73, 74, 74.6, 78, 81.5, 84, 88.4, 89.5, 89.6], [0, .14, .18, .10, .05, .2, .10, .02, .02, .10, .28, .22, .05, .45, .50, .55, .22, .30, .5, .28, .26, .45, .34, .1, 0])[:, None]
for r, g, k in ((38, 1.1, 'h'), (41, .75, 'b'), (42, .6, 'g'), (43, .7, 'h'), (43.5, .75, 'h'), (45, .85, 'b'), (47, 1.2, 'H'), (49, .75, 'h'), (49.5, .8, 'h'), (50, .95, 'b'), (52, .6, 'g'), (52.5, .6, 'g'), (53, .75, 'g'), (53.5, .65, 'g'), (60, 1.5, 'H'), (68, 1.6, 'H')):
    if k == 'g': add(slap(55), r, .3 * g); add(thud(1), r, .6 * g)
    else: punch(r, g, k == 'H')
[add(whoosh(.26, 260, 5200), r, .4, .2) for r in (40, 55)]; [add(creak(.18, 120, 150), r, .10) for r in (52.6, 53.6)]; [add(heart(), r, g) for r, g in ((56, .5), (57, .55), (58, .65), (59, .8))]; swell(60, .6, .35)
# the four memories rush past in his head (dad-calling-mind): one low hit and a rush of air each, then he winds up
def burnfx(d, n, seed):   # paper catching fire: a soft rush of air and small dry cracks
    rg = np.random.default_rng(seed); m = int(d * SR); u = np.arange(m) / m; o = noise(d, 180, 1500)[:m] * (np.sin(np.pi * u ** .6) ** 2)[:, None] * .5
    for k in range(n): a = int(rg.random() ** .8 * (m - 900)); L = int(rg.uniform(120, 700)); o[a:a + L] += (noise(.05, 1800, 9000)[:L] * np.exp(-np.arange(L) / (L * .22))[:, None]) * rg.uniform(.2, .9)
    return o.astype(np.float32)
for r, g in ((61., .75), (62., .95), (63., 1.15)): add(heart(), r, g)
add(burnfx(.55, 34, 3), 60.5, .50); add(burnfx(.62, 46, 4), 61.45, .62); add(burnfx(.75, 60, 5), 62.32, .72); add(ring((61, 92, 183), 5, .7), 60.5, .22); add(ring((55, 82, 164), 5, .7), 61.5, .24); add(ring((49, 73, 147), 4, .8), 62.35, .28); add(thud(1), 62.70, .75); add(cloth(.3), 62.45, .35)   # then nothing at all until his fist: the breath before the hit
def glass(d, n, seed, late=.5):   # hundreds of small rings, most of them at once, some trickle after
    g = np.zeros((int((d + .7) * SR), 2), np.float32); q = np.random.default_rng(seed)
    for i in range(n): a = int(min(d, q.exponential(late * .22 if i < n * .6 else late)) * SR); f = q.uniform(2300, 9800); x = ring((f, f * 1.47, f * 2.09), q.uniform(14, 48), .3, q.uniform(.02, .13)); p = q.uniform(.25, .75); g[a:a + len(x)] += x * np.array((p, 1 - p), np.float32) * 2
    return g
add(glass(.9, 230, 5, .30), 63.75, 1.); add(noise(.22, 2600, 12000) * np.exp(-q_(.22) * 20)[:, None], 63.75, 1.); add(glass(1.0, 70, 8, .5), 64.0, .55); add(whoosh(.5, 180, 3200), 65.95, .7, .42); add(slap(24), 66.0, .35)
add(imp, 63.75, .95); add(slap(30), 63.75, .8); add(boom(1.2, 42), 63.75, .85); add(ring((92, 184, 277), 5, .9), 63.75, .5); add(heart(), 66.5, .7); add(heart(), 67.1, .85); swell(68, .5, .45)
add(thud(1), 71, 1.); add(boom(1., 38), 71, .9); add(imp, 71, .5); add(lp(slap(20), 900), 71.4, .4)
# dad
add(boom(.9, 46), 74, .5); add(noise(.03, 1500, 7000), 74, .25); add(thud(1), 75, .3); [add(thud(1), r, .3) for r in (81.92, 82.34, 82.76, 83.2)]; add(thud(1), 80.9, .18); add(cloth(.35), 83.75, .5); add(boom(1.0, 48), 83.75, .5); [add(lp(slap(28), 900), r, .22) for r in (85, 86, 87)]
# the last line
add(boom(1.1, 44), 86, .45)
# he is down: the hall sinks away with the song, only his heart is left and grows, then the hit on 63.75 opens everything again
fx *= np.interp(R_, [60.4, 60.8, 62.0, 63.1, 63.35, 63.70, 63.74], [1., .34, .36, .42, .05, .05, 1.])[:, None].astype(np.float32)
pk = abs(fx).max(); a_ = abs(fx); fx = np.where(a_ < .6, fx, np.sign(fx) * (.6 + .38 * np.tanh((a_ - .6) / .6))).astype(np.float32); save(HERE + '/sfx.wav', fx)   # the biggest hits are rounded, never the whole track turned down
print('sfx peak %.2f' % pk)
s = song_bed(song_at, sys.argv[1], D_, SR) * .8; s = np.pad(s, ((0, N - len(s)), (0, 0))); d_, v_ = song_shape(R_); s = (s * (1 - d_)[:, None] + lp(s, 420) * 1.1 * d_[:, None]) * v_[:, None]; x = master(s + fx); save(HERE + '/audio.wav', x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
for a, b, n in ((16, 23, 'yard'), (25, 28, 'after'), (28, 32, 'gloves'), (32, 36, 'scooter'), (38, 50, 'fight'), (61.6, 63.7, 'fall'), (68, 72, 'knock-out'), (74, 88, 'dad')): i, j = int(bt(a) * SR), int(bt(b) * SR); print('%-10s song %.1f dB, sounds %.1f dB' % (n, db(s[i:j]), db(fx[i:j])))
print('mix, dB per beat 58.5 to 67:', ' '.join('%g:%.1f' % (b, db(x[int(bt(b) * SR):int(bt(b + .5) * SR)])) for b in np.arange(58.5, 67, .5)))
