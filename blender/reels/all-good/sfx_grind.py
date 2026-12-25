"""Sounds of beats 0 to 31 (scene_grind.py), on the same beats as the picture. sfx.py calls it with its own tools, like sfx_pay.py:
    import sfx_grind; sfx_grind.part(globals(), at, add, fx, t, R, imp, paper, splash, rain)      (X['fo'] = the sound folder)
at(sound, beat, loudness), add(sound, second, loudness), fx = the track, t / R = seconds / beats of every sample.
song(R) -> (volume, dull share): what the picture does to the song: a blink of nothing before the four hits that hurt most, and the song goes under water with his face (17) and asleep with him (22). Multiply it with sfx.song_shape.
Alone, for a clip: python3 sfx_grind.py <folder with sfx.py> <sound folder> <song.wav> <out.wav> <first second> <last second>"""
import os, sys, numpy as np
def song(R):
    v, d = np.ones(len(R)), np.zeros(len(R))
    for b, lo in ((7, .30), (8, .22), (9, .16), (11, .16), (16, .35)): v *= np.interp(R, [b - .13, b - .085, b - .006, b, b + .10, b + .45], [1, lo, lo, .72, .72, 1])
    d = np.maximum(d, np.interp(R, [16.99, 17.03, 17.42, 17.62], [0, .95, .92, 0])); d = np.maximum(d, np.interp(R, [22.0, 22.10, 22.95, 23.0], [0, .88, .88, 0])); v *= np.interp(R, [21.99, 22.05, 22.95, 23.0], [1, .72, .72, 1]); d = np.maximum(d, np.interp(R, [9.0, 9.02, 9.20, 9.26], [0, .80, .60, 0])); return v, d
def part(X, at, add, fx, t, R, imp, paper, splash, rain):
    folder = X['fo']; at0, add0 = at, add; at, add = (lambda x, r, g: at0(x, r, g * .86)), (lambda x, s, g: add0(x, s, g * .86))
    M, SR, T_, tone, clang, click, breath, buzz, engine, squeal, plop, hp, slow = (X[k] for k in ('M', 'SR', 'T_', 'tone', 'clang', 'click', 'breath', 'buzz', 'engine', 'squeal', 'plop', 'hp', 'slow')); at_ = X['at_']; rn = np.random.default_rng(31); tau = 2 * np.pi; rd = lambda n: M.rd(folder + '/' + n + '.wav')
    cut = lambda x, a, b: x[int(a * SR):int(b * SR)] * np.minimum(1, np.minimum(np.arange(int(b * SR) - int(a * SR)), np.arange(int(b * SR) - int(a * SR))[::-1]) / 240.)[:, None]; low = lambda x, f: M.lp(x, f); env = lambda x, xs, ys: x * np.interp(np.linspace(0, 1, len(x)), xs, ys)[:, None]
    door, glass, cough = M.onset(rd('door')), M.onset(rd('glass_clink')), rd('cough_woman_cc0_freesound87412')
    def bed(x, rs, gs): fx.__iadd__(x * np.interp(R, rs, gs)[:, None])
    def crack(n=7, d=.10, f0=1400):   # something that should not break, breaks: a handful of dry ticks
        o = np.zeros((int((d + .05) * SR), 2), np.float32)
        for k in range(n): j = int(rn.uniform(0, d) ** 1. * SR) if k else 0; x = hp(M.noise(.04, f0, 7500), f0) * np.exp(-T_(.04) * 150)[:, None] * rn.uniform(.4, 1.); o[j:j + len(x)] += x[:len(o) - j]
        return o / abs(o).max()
    def ring(f, d=.5, k=6.): return tone(f, d, k, ((1, 1.), (1.007, .5)))   # the whistling in the ears after a hit
    def thump(f=1500, k=24): x = low(M.slap(k), f); return x / abs(x).max()
    def shatter():
        o = np.zeros((int(1.0 * SR), 2), np.float32)
        def mix(x, j): x = x[:max(0, len(o) - j)]; o[j:j + len(x)] += x
        mix(hp(M.noise(.16, 2200, 11000), 2200) * np.exp(-T_(.16) * 26)[:, None] * 1.0, 0)
        for _ in range(26): f = rn.uniform(1900, 6400); d = rn.uniform(.10, .34); mix(tone(f, d, rn.uniform(14, 34), ((1, 1.), (1.47, .6), (2.09, .4))) * rn.uniform(.10, .34) * np.array([rn.uniform(.4, 1), rn.uniform(.4, 1)], np.float32), int(rn.uniform(0, 1) ** 2.2 * .62 * SR))
        return o / abs(o).max()
    def horn(r0, r1, f=(233.1, 293.7, 349.2)):   # a lorry: three notes that rub, high while it comes, low once it has passed
        x = T_((r1 - r0) * X['timing'].BEAT); r = r0 + x / X['timing'].BEAT; dp = np.interp(r, [r0, 4.88, 5.02, r1], [1.10, 1.075, .90, .875]); ph = np.cumsum(dp) / SR; w = sum(np.sin(tau * q * m * ph + q) / m ** .8 for q in f for m in range(1, 9)); w = np.tanh(w / 4.); return M.st(w / abs(w).max()) * np.interp(r, [r0, r0 + .06, 4.86, 5.0, 5.1, r1], [0, .30, .8, 1, .45, 0])[:, None]
    C2, C3 = cut(cough, .80, 1.20), cut(cough, 1.27, 1.75); C1 = cut(cough, .24, .78)
    room = lambda x: low(np.concatenate([x, np.zeros((int(.30 * SR), 2), np.float32)]) + sum(np.concatenate([np.zeros((int(d * SR), 2), np.float32), x, np.zeros((int(.30 * SR) - int(d * SR), 2), np.float32)]) * g for d, g in ((.013, .35), (.029, .25), (.047, .18), (.083, .12))), 5200)
    # ---- places: rain in the street, a wind with snow, the hall of the warehouse, the tap in the kitchen, rain again but slow
    bed(rain, [1.98, 2.0, 5.74, 5.78, 7.0, 7.14, 7.17], [0, .20, .20, .17, .17, .15, 0]); bed(low(rain, 900) * 1.4, [7.14, 7.17, 7.98, 8.0, 8.03, 8.32], [0, .11, .11, .03, .03, 0]); w_ = M.noise(len(t) / SR + .01, 260, 1100)[:len(t)] * (.6 + .4 * np.sin(tau * 1.3 * t + 2 * np.sin(tau * .37 * t)))[:, None]; bed(w_, [8.30, 8.34, 8.98, 9.0, 9.24, 9.26], [0, .30, .34, .24, .20, 0])
    bed(M.st(np.sin(tau * 100 * t) * .5 + np.sin(tau * 200 * t) * .4 + np.sin(tau * 300 * t) * .2), [9.22, 9.26, 11.82, 11.84], [0, .020, .020, 0]); bed(hp(M.noise(len(t) / SR + .01, 900, 7000)[:len(t)], 900), [14.86, 14.9, 16.99, 17.02, 17.40, 17.6, 17.98, 18.0], [0, .055, .055, .0, .0, .05, .05, 0]); bed(low(rain, 700) * 1.6, [28.94, 29.0, 29.9, 30.9, 31.0], [0, .17, .15, .22, .12])
    # ---- 0 the glass is clean. The strip out of the water, round his head, and on 1 he pulls it tight
    at(M.boom(.6, 50), 0, .40); at(plop(), .16, .32); at(M.cloth(.26), .20, .28); at(M.cloth(.30), .48, .34); q = np.linspace(0, 1, int(.17 * SR)); at(hp(M.noise(.17, 1500, 6500), 1500)[:len(q)] * (q ** 2)[:, None], .655, .40)
    at(thump(3400, 40), 1, .85); at(imp, 1, .42); at(M.boom(.36, 66), 1, .50); at(hp(breath(.30, 2600, 9000), 2600), 1.04, .42); at(thump(2600), 1.60, .50); at(thump(2200), 1.645, .42); at(M.boom(.18, 92), 1.62, .22); at(plop(), 1.70, .16)
    # ---- 2 he drags the bike out of the wet, 3 it stands, 3.5 the light, the engine
    at(clang(.30, 1.6), 2.02, .16); at(hp(M.noise(.46, 1200, 5200), 1200) * np.sin(np.pi * np.linspace(0, 1, int(.46 * SR)))[:, None], 2.05, .15); at(breath(.42, 420, 2600), 2.10, .34); at(M.cloth(.35), 2.4, .18)
    at(imp, 3, .85); at(M.boom(.7, 50), 3, .72); at(clang(.7), 3, .46); at(splash, 3, .46); at(clang(.3, 1.35), 3.24, .20); at(thump(1800), 3.25, .26); at(click(1700, .04), 3.5, .60)
    at(engine(.24, [70, 150, 165, 110], 0), 3.5, .46); at(engine(.30, [90, 190, 215, 180], 0), 3.75, .56)
    # ---- 4 off he goes, front wheel up, 5 the lorry
    at(env(engine(.92, [118, 158, 176, 168, 128, 104, 128, 150], 0), [0, .04, .9, 1], [0, 1, 1, 0]), 4, .40); at(imp, 4.60, .36); at(M.boom(.3, 62), 4.60, .42); at(splash, 4.60, .30); at(horn(4.46, 5.34), 4.46, .42)
    n = int(.62 * SR); q = np.linspace(4.36, 4.36 + .62 / .50538, n); at(M.noise(.62, 70, 1500)[:n] * np.interp(q, [4.36, 4.8, 4.97, 5.1, 5.5], [0, .35, 1, .7, 0])[:, None], 4.36, .62); at(imp, 5.02, .62); at(M.boom(.7, 48), 5.02, .85); at(M.splash(.75, 6.5, 500), 5.02, .95); at(splash, 5.06, .60); at(thump(2000), 5.04, .5)
    at(M.cloth(.24), 5.40, .26); [at(plop(.8), 5.45 + .07 * k, .16) for k in range(3)]
    # ---- 6 rain. He runs into the light, 7 the door
    at(M.lp(plop(), 3600), 5.80, .30); at(splash, 6, .42); at(thump(1600, 20), 6, .62); at(M.boom(.2, 84), 6, .32); at(thump(2400, 34), 6.05, .28); at(M.cloth(.2), 6.13, .20)
    for r, g in ((6.24, .36), (6.54, .38), (6.82, .32)): at(breath(.10, 700, 3600), r, g); at(breath(.09, 1200, 5200), r + .15, g * .5)
    at(M.whoosh(.17, 180, 2400), 6.665, .30)
    def slam(b, g=1., f=16000): at(low(door, f), b, .95 * g); at(low(imp, f), b, .85 * g); at(M.boom(.75, 46), b, .95 * g); [at(thump(900, 30), b + a, .30 * g * k) for a, k in ((.10, 1.), (.17, .7), (.25, .45))]
    slam(7); at(M.whoosh(.2, 500, 4200)[::-1], 7.01, .22)
    # ---- 7 fog. He coughs, the door comes, 8 his fingers
    at(slow(C2, 1.30), 7.33, .95); at(slow(C3, 1.24), 7.53, .85); at(M.cloth(.2), 7.42, .22); at(M.whoosh(.19, 160, 2000), 7.625, .34)
    slam(8, .92, 2600); at(crack(8, .05), 8, .95); at(thump(3400, 46), 8, .60); at(hp(breath(.16, 1700, 8200), 1700), 8.05, .62); at(ring(3135), 8.02, .045)
    # ---- 8.3 snow. His teeth, a hand on his shirt, 9 his face
    [at(click(2600 + 260 * (k % 3), .012), 8.35 + .062 * k, .17) for k in range(9)]; at(breath(.16, 700, 4200), 8.42, .24); at(M.cloth(.20), 8.60, .50); at(M.whoosh(.20, 220, 3000), 8.60, .40)
    slam(9, 1.); at(M.slap(26), 9, .85); at(crack(5, .03, 900), 9, .60); at(ring(2637, .45, 5.), 9.02, .075); at(M.whoosh(.16, 300, 3200)[::-1], 9.03, .34); at(thump(1300), 9.17, .40)
    # ---- 9.3 cartons, 10 the third, 11 the fourth and his knees
    at(breath(.18, 420, 2400), 9.40, .28); at(thump(1300), 9.50, .34); carton = lambda b, g: (at(thump(1100, 17), b, 1. * g), at(M.boom(.40, 66), b, .85 * g), at(imp, b, .50 * g), at(low(cut(paper, .2, .5), 2600), b + .01, .55 * g))
    at(M.whoosh(.2, 160, 1500), 9.64, .24); carton(10, .90); at(breath(.18, 380, 2300), 10.05, .50); at(M.whoosh(.2, 160, 1500), 10.57, .26); carton(10.93, .80)
    at(imp, 11, 1.); at(slow(imp, 1.5), 11, .5); at(M.boom(1.05, 41), 11, 1.05); at(crack(12, .11, 900), 11, .80); at(thump(1700, 16), 11, .7); [at(thump(1000, 26), 11.09 + .085 * k, .40 * .78 ** k) for k in range(5)]; [at(click(1500 + 300 * k, .02), 11.12 + .09 * k, .12) for k in range(5)]
    at(breath(.24, 420, 3000), 11.13, .46); at(breath(.26, 300, 1900), 11.42, .52); at(thump(1500), 11.48, .34); at(thump(1500), 11.86, .30)
    # ---- 12 home: his plate, warm and full
    pl = lambda b, g, k=1.: (at(slow(glass, k), b, .50 * g), at(thump(2600, 34), b, .55 * g), at(M.boom(.14, 112), b, .22 * g)); at(room(low(slow(glass, 1.2), 5200)), 12, .34); at(thump(2000, 30), 12, .55); at(M.boom(.2, 96), 12, .30); at(low(glass, 4200), 13.42, .12)
    # ---- 15 a plate, 16 it breaks in his hand, 17 asleep, face first into the water
    pl(15, 1.); [at(hp(M.noise(.05, 1300, 6000), 1300) * np.sin(np.pi * np.linspace(0, 1, int(.05 * SR)))[:, None], 15.42 + .062 * k, .16) for k in range(4)]; at(splash, 15.28, .20)
    at(shatter(), 16, 1.05); at(imp, 16, .55); at(M.boom(.3, 74), 16, .45); at(hp(breath(.18, 1700, 8200), 1700), 16.05, .48); [at(tone(f, .16, 26, ((1, 1.), (1.47, .6))), r, g) for r, f, g in ((16.42, 3900, .10), (16.55, 5100, .08), (16.63, 2900, .10), (16.80, 4400, .06))]
    at(M.splash(.70, 7, 420), 17, 1.); at(splash, 17, .80); at(M.boom(.62, 46), 17, .95); at(thump(900, 14), 17, .8)
    for k in range(9): f = rn.uniform(170, 360); q = T_(.07); at(M.st(np.sin(tau * np.cumsum(f * (1 + 9 * q)) / SR) * np.sin(np.pi * q / .07)), 17.10 + .043 * k + rn.uniform(0, .015), .24)   # he breathes out under water
    at(splash, 17.44, .46); at(breath(.26, 900, 5600), 17.47, .75); [at(plop(.7), r, .16) for r in (17.62, 17.74, 17.86)]; pl(18, .5)
    # ---- 18, 19 mom coughs into the red cloth
    at(room(C1), 18, .95); at(room(C2), 19, .90); at(room(C3), 19.38, .40); at(M.whoosh(.42, 180, 1500), 19.12, .14)
    # ---- 20 his own plate is empty, 21 the book, 22 he falls asleep on it, 23 the alarm
    pl(20, .35, 1.25); at(low(M.noise(.22, 500, 3600), 3000) * np.sin(np.pi * np.linspace(0, 1, int(.22 * SR)))[:, None], 20.43, .26); at(thump(1300, 18), 21, .95); at(M.boom(.26, 78), 21, .55); at(cut(paper, .2, .45), 21.01, .30); [at(hp(M.noise(.045, 2600, 8000), 2600) * np.sin(np.pi * np.linspace(0, 1, int(.045 * SR)))[:, None], 21.14 + .10 * k, .13) for k in range(8)]
    at(imp, 22, .62); at(thump(1000, 14), 22, 1.); at(M.boom(.5, 56), 22, .85); at(slow(breath(.36, 240, 1100), 1.), 22.25, .34)
    for k in range(4): at(tone((1480., 1975.5)[k % 2], .055, 9, ((1, 1.), (2, .5), (3, .3))), 23 + .105 * k, .42)
    at(buzz(.21, 9.), 23, .30); at(thump(2600, 36), 23.40, .55); at(M.cloth(.2), 23.12, .20)
    for r, d, g in ((23.52, .24, .40), (23.92, .20, .34), (24.24, .18, .30)): x = breath(d, 480, 2900); at(x * (1 + .55 * np.sin(tau * 11 * T_(d))[:len(x)])[:, None], r, g)   # he cries without a voice
    at(hp(breath(.13, 1700, 7000), 1700), 24.42, .34); at(M.cloth(.24), 24.62, .26)
    [at(hp(cut(paper, .25 + .05 * k, .42 + .05 * k), 700), 25 + .055 * k, .85 - .15 * k) for k in range(3)]; at(crack(9, .09, 1100), 25, .50); at(thump(1300, 22), 25, .70); at(cut(paper, .6, .95), 25.5, .75); at(thump(2400, 40), 25.5, .32)
    # ---- 26 her head goes down on the table, 27 the phone falls over
    at(imp, 26, .60); at(thump(900, 12), 26, .95); at(M.boom(.8, 48), 26, .95); [at(low(slow(glass, 1. + .2 * k), 4600), 26.03 + .07 * k, .20 * .7 ** k) for k in range(3)]; at(room(breath(.30, 380, 1900)), 26.34, .20); at(M.cloth(.3), 26.3, .20); at(click(1300, .04), 27, .55); at(thump(2000, 34), 27, .50); at(buzz(.20, 5.), 27.38, .16)
    # ---- 29 the hush. Everything slow: the wheel goes, his heart, 30 his foot holds
    sk = low(slow(squeal(.42, 700, 380), 2.0), 1500); at(sk, 29.02, .26); at(low(slow(M.splash(.5, 7, 500), 2.0), 1700), 29.10, .50); [at(M.heart(), r, g) for r, g in ((29, .62), (29.5, .78), (30.5, .85), (30.95, .55))]
    at(low(slow(imp, 2.2), 1900), 30, .95); at(M.boom(1.2, 38), 30, 1.); at(low(slow(splash, 2.4), 2200), 30, .85); at(low(clang(.7, .8), 1500), 30.02, .30); at(low(breath(.50, 300, 2400), 2600), 30.18, .55); at(breath(.30, 500, 3000), 30.62, .24)
def alone(root, folder, wav, out, a, b):
    sys.path.insert(0, root); import sfx as S; M, SR = S.M, S.SR; s = M.rd(wav); N = len(s); t = np.arange(N) / SR; R = S.timing.beat(t); fx = np.zeros((N, 2), np.float32)
    def add(x, sec, g): i = int(sec * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
    rd = lambda n: M.rd(folder + '/' + n + '.wav'); part(dict(vars(S), fo=folder), lambda x, r, g: add(x, S.at_(r), g), add, fx, t, R, M.onset(rd('impact')), rd('paper_rustle'), M.onset(rd('splash')), np.resize(M.onset(rd('rain_loop')), fx.shape)); q = abs(fx); fx = np.where(q < .7, fx, np.sign(fx) * (.7 + .28 * np.tanh((q - .7) / .5))).astype(np.float32); v, d = (k[:, None] for k in song(R)); s = ((s * (1 - d) + M.lp(s, 900) * .9 * d) * v).astype(np.float32); i, j = int(a * SR), int(b * SR); os.environ.get('SFX') and M.save(os.environ['SFX'], fx[i:j]); x = M.master((s + fx)[i:j], .96); k = 1200; x[:k // 4] *= np.linspace(0, 1, k // 4)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; M.save(out, x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for r in (0, 1, 3, 3.5, 4.6, 5.02, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 29, 30):
        p, q = int(S.at_(r) * SR), int((S.at_(r) + .12) * SR); a <= S.at_(r) < b and print('beat %-5s song %.1f dB, sounds %.1f dB, peak %.2f' % (r, db(s[p:q]), db(fx[p:q]), abs(fx[p:q]).max()))
if __name__ == '__main__': r_, f_, w_, o_ = sys.argv[1:5]; alone(r_, f_, w_, o_, float(sys.argv[5]), float(sys.argv[6]))
