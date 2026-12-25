"""Sounds of beats 2 to 31 (scene_grind.py), on the same beats as the picture. sfx.py calls it with its own tools, like sfx_pay.py:
    import sfx_grind; sfx_grind.part(globals(), at, add, fx, t, R, imp, paper, splash, rain)      (X['fo'] = the sound folder)
at(sound, beat, loudness), add(sound, second, loudness), fx = the track, t / R = seconds / beats of every sample.
song(R) -> (volume, dull share): what the picture does to the song: a blink of nothing before the hits that hurt most, dull for a moment when his face meets the door, when he is down on the hill, and asleep with him (23). Multiply it with sfx.song_shape.
Alone, for a clip: python3 sfx_grind.py <folder with sfx.py> <sound folder> <song.wav> <out.wav> <first second> <last second>"""
import os, sys, numpy as np
L1 = 1.0 / .50538; LATER = lambda b: b + L1   # shots that were built two beats earlier: fingers, face, cartons, dinner table
def song(R):
    v, d = np.ones(len(R)), np.zeros(len(R))
    for b, lo in ((9, .20), (LATER(9), .16), (LATER(11), .16), (19, .12), (22, .20)): v *= np.interp(R, [b - .13, b - .085, b - .006, b, b + .10, b + .45], [1, lo, lo, .72, .72, 1])
    d = np.maximum(d, np.interp(R, [LATER(9), LATER(9.02), LATER(9.36), LATER(9.60)], [0, .80, .60, 0])); d = np.maximum(d, np.interp(R, [20.08, 20.20, 20.78, 20.98], [0, .80, .74, 0])); v *= np.interp(R, [20.08, 20.20, 20.78, 20.98], [1, .74, .74, 1]); d = np.maximum(d, np.interp(R, [23.0, 23.10, 23.95, 24.0], [0, .88, .88, 0])); v *= np.interp(R, [22.99, 23.05, 23.95, 24.0], [1, .72, .72, 1]); return v, d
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
    def suck(d=.16, g=1.): q = np.linspace(0, 1, int(d * SR)); return hp(M.noise(d, 1500, 9000), 1500)[:len(q)] * (q ** 3)[:, None] * g   # air is pulled in before a blow
    def whip_(b, g=.30): at(M.whoosh(.24, 200, 3400), b - .26, g)   # the picture is thrown into the next one
    def knock(b, g=1.): at(thump(1500, 34), b, .80 * g); at(tone(196., .12, 34, ((1, 1.), (2.7, .4))), b, .34 * g); at(M.boom(.12, 120), b, .22 * g)
    def step(b, g=1.): at(splash, b, .34 * g); at(thump(1500, 20), b, .52 * g); at(M.boom(.2, 82), b, .30 * g)
    def slam(b, g=1., f=16000): at(low(door, f), b, .95 * g); at(low(imp, f), b, .85 * g); at(M.boom(.75, 46), b, .95 * g); [at(thump(900, 30), b + a, .30 * g * k) for a, k in ((.10, 1.), (.17, .7), (.25, .45))]
    q2 = lambda x, a_, b_: env(x, [0, .04, .9, 1], [0, 1, 1, 0]); swell = lambda d, lo, hi: M.noise(d, lo, hi) * np.sin(np.pi * np.linspace(0, 1, len(M.noise(d, lo, hi))))[:, None]
    # ---- places: rain in the street, rain from inside the porch, a wind with snow, the hall of the warehouse, the hill with water running down it, rain again but slow
    bed(rain, [1.98, 2.0, 5.56, 5.60, 6.4, 6.6, 9.42, 9.46], [0, .20, .20, .20, .17, .15, .17, 0]); bed(low(rain, 900) * 1.4, [9.46, 9.50, LATER(7.98), LATER(8.0), LATER(8.03), LATER(8.30)], [0, .11, .11, .03, .03, 0]); w_ = M.noise(len(t) / SR + .01, 260, 1100)[:len(t)] * (.6 + .4 * np.sin(tau * 1.3 * t + 2 * np.sin(tau * .37 * t)))[:, None]; bed(w_, [LATER(8.30), LATER(8.34), LATER(8.98), LATER(9.0), LATER(9.58), LATER(9.64)], [0, .30, .34, .24, .20, 0])
    bed(M.st(np.sin(tau * 100 * t) * .5 + np.sin(tau * 200 * t) * .4 + np.sin(tau * 300 * t) * .2), [LATER(9.62), LATER(9.66), LATER(11.82), LATER(11.84)], [0, .020, .020, 0]); bed(low(rain, 700) * 1.6, [27.98, 28.2, 29.9, 30.9, 31.0], [0, .17, .15, .22, .12])
    bed(low(M.noise(len(t) / SR + .01, 90, 620)[:len(t)], 620) + M.st(np.sin(tau * 196 * t) * .30 + np.sin(tau * 247 * t) * .22 + np.sin(tau * 294 * t) * .18) * (.7 + .3 * np.sin(tau * .9 * t))[:, None], [20.14, 20.44, 20.92, 20.99], [0, .085, .085, 0]); bed(rain, [16.44, 16.48, 20.0, 20.3, 20.9, 21.05, 22.5, 22.58], [0, .22, .22, .12, .12, .22, .22, 0]); bed(low(w_, 700), [16.44, 16.6, 22.4, 22.56], [0, .22, .22, 0]); bed(rain, [27.48, 27.53, 27.96, 28.06], [0, .24, .24, 0])
    # ---- 2 time runs again: he drags the bike out of the wet, 3 it stands, 3.5 the light, the engine
    at(M.boom(.5, 54), 2, .62); at(splash, 2, .34); at(clang(.30, 1.6), 2.02, .16); at(hp(M.noise(.46, 1200, 5200), 1200) * np.sin(np.pi * np.linspace(0, 1, int(.46 * SR)))[:, None], 2.05, .15); at(breath(.42, 420, 2600), 2.10, .34); at(M.cloth(.35), 2.4, .18)
    at(imp, 3, .85); at(M.boom(.7, 50), 3, .72); at(clang(.7), 3, .46); at(splash, 3, .46); at(clang(.3, 1.35), 3.24, .20); at(thump(1800), 3.25, .26); at(click(1700, .04), 3.5, .60)
    at(engine(.24, [70, 150, 165, 110], 0), 3.5, .46); at(engine(.30, [90, 190, 215, 180], 0), 3.75, .56)
    # ---- 4 off he goes, front wheel up, 5 the lorry
    at(env(engine(.82, [118, 158, 176, 168, 128, 104, 128, 150], 0), [0, .04, .9, 1], [0, 1, 1, 0]), 4, .40); at(imp, 4.60, .36); at(M.boom(.3, 62), 4.60, .42); at(splash, 4.60, .30); at(horn(4.46, 5.34), 4.46, .42)
    n = int(.62 * SR); q = np.linspace(4.36, 4.36 + .62 / .50538, n); at(M.noise(.62, 70, 1500)[:n] * np.interp(q, [4.36, 4.8, 4.97, 5.1, 5.5], [0, .35, 1, .7, 0])[:, None], 4.36, .62); at(imp, 5.02, .62); at(M.boom(.7, 48), 5.02, .85); at(M.splash(.75, 6.5, 500), 5.02, .95); at(splash, 5.06, .60); at(thump(2000), 5.04, .5)
    at(M.cloth(.24), 5.40, .26); [at(plop(.8), 5.43 + .06 * k, .16) for k in range(3)]; whip_(5.62)
    # ---- 5.6 one delivery: his running feet, two knocks, 7 the latch and the warm house, 8 the box is torn away, 9 the door
    [step(b, g) for b, g in ((5.72, .62), (5.98, .74), (6.22, .74), (6.42, 1.0))]; [at(breath(.10, 700, 3600), r, g) for r, g in ((5.84, .30), (6.10, .34), (6.58, .36), (6.90, .32), (7.25, .30), (8.25, .34), (8.60, .30))]
    knock(6.5); knock(6.75, .9); at(click(1500, .03), 6.98, .50); at(slow(clang(.10, 1.9), 1.2), 6.99, .14); at(low(slow(squeal(.16, 420, 610), 1.4), 2600), 7.02, .10); at(M.whoosh(.2, 160, 1500), 7.02, .22)
    bed(low(M.noise(len(t) / SR + .01, 90, 620)[:len(t)], 620) + M.st(np.sin(tau * 196 * t) * .30 + np.sin(tau * 247 * t) * .22 + np.sin(tau * 294 * t) * .18) * (.7 + .3 * np.sin(tau * .9 * t))[:, None], [7.0, 7.3, 8.6, 8.95, 9.0], [0, .050, .050, .030, 0])   # their evening: a low warm hum that stops with the door
    at(cut(paper, .2, .42), 7.30, .40); at(M.cloth(.2), 7.34, .22); at(M.whoosh(.15, 300, 3000), 7.86, .40); at(cut(paper, .1, .34), 8.0, 1.0); at(thump(1700, 26), 8, .95); at(imp, 8, .42); at(M.boom(.3, 70), 8, .46); at(M.cloth(.16), 8.02, .50); at(M.whoosh(.19, 180, 2400), 8.68, .36)
    slam(9); at(M.whoosh(.2, 500, 4200)[::-1], 9.01, .22); at(splash, 9.10, .20)
    # ---- 9.5 the next night, his fingers
    whip_(9.50, .22); at(slow(C3, 1.24), 9.52, .80); at(M.whoosh(.19, 160, 2000), LATER(7.625), .34)
    slam(LATER(8), .92, 2600); at(crack(8, .05), LATER(8), .95); at(thump(3400, 46), LATER(8), .60); at(hp(breath(.16, 1700, 8200), 1700), LATER(8.05), .62); at(ring(3135), LATER(8.02), .045)
    # ---- 10.3 snow. His teeth, a hand on his shirt, his face
    [at(click(2600 + 260 * (k % 3), .012), LATER(8.35 + .062 * k), .17) for k in range(9)]; at(breath(.16, 700, 4200), LATER(8.42), .24); at(M.cloth(.20), LATER(8.60), .50); at(M.whoosh(.20, 220, 3000), LATER(8.60), .40)
    slam(LATER(9), 1.); at(M.slap(26), LATER(9), .85); at(crack(5, .03, 900), LATER(9), .60); at(ring(2637, .45, 5.), LATER(9.02), .075); at(M.whoosh(.16, 300, 3200)[::-1], LATER(9.03), .34); at(low(thump(900, 14), 1200), LATER(9.54), .85); at(M.boom(.4, 58), LATER(9.54), .45); at(low(hp(M.noise(.26, 500, 4200), 500), 3600) * np.exp(-T_(.26) * 11)[:, None], LATER(9.54), .34); at(hp(breath(.16, 900, 5000), 900), LATER(9.56), .34)   # he lands on his back in the snow
    # ---- 11.2 cartons, 12 the third, 13 the fourth and his knees
    whip_(11.64, .26); at(breath(.16, 420, 2400), LATER(9.74), .26); carton = lambda b, g: (at(thump(1100, 17), b, 1. * g), at(M.boom(.40, 66), b, .85 * g), at(imp, b, .50 * g), at(low(cut(paper, .2, .5), 2600), b + .01, .55 * g))
    at(M.whoosh(.2, 160, 1500), LATER(9.70), .22); carton(LATER(10), .90); at(breath(.18, 380, 2300), LATER(10.05), .50); at(M.whoosh(.2, 160, 1500), LATER(10.57), .26); carton(LATER(10.93), .80); K_ = LATER(11)
    at(imp, K_, 1.); at(slow(imp, 1.5), K_, .5); at(M.boom(1.05, 41), K_, 1.05); at(crack(12, .11, 900), K_, .80); at(thump(1700, 16), K_, .7); [at(thump(1000, 26), K_ + .09 + .085 * k, .40 * .78 ** k) for k in range(5)]; [at(click(1500 + 300 * k, .02), K_ + .12 + .09 * k, .12) for k in range(5)]
    at(breath(.24, 420, 3000), K_ + .13, .46); at(breath(.26, 300, 1900), K_ + .42, .52); at(thump(1500), K_ + .48, .34)
    # ---- 13.8 home: his plate, warm and full
    at(room(low(slow(glass, 1.2), 5200)), LATER(12), .34); at(thump(2000, 30), LATER(12), .55); at(M.boom(.2, 96), LATER(12), .30); at(low(glass, 4200), LATER(13.42), .12)
    # ---- 16.5 the hill. The engine spits and dies, every step is work, 18.5 the foot slips
    whip_(16.50, .26); [at(engine(d_, f_, 0), r, g) for r, d_, f_, g in ((16.46, .09, [88, 60, 40], .50), (16.62, .06, [70, 40], .42), (16.72, .07, [64, 34], .34))]; at(hp(M.noise(.9, 2600, 9000), 2600) * np.exp(-T_(.9) * 3.2)[:, None], 16.78, .15)
    for k, b in enumerate((16.5, 17., 17.5, 18., 18.5)): step(b, .95); at(breath(.17, 260 + 20 * k, 1500 + 160 * k), b + .06, .52); at(low(clang(.22, .7 + .05 * (k % 2)), 2400), b + .04, .16); at(low(slow(squeal(.10, 250, 210 + 30 * (k % 2)), 1.7), 1300), b + .16, .13); [at(click(1900 + 200 * (j % 2), .010), b + .08 + .075 * j, .085) for j in range(5)]
    at(hp(M.noise(.18, 900, 6000), 900) * np.linspace(1, 0, int(.18 * SR) + 1)[:len(M.noise(.18, 900, 6000)), None], 18.53, .34); at(M.whoosh(.2, 160, 1900), 18.60, .34)
    def hit4(b, g=1.): at(suck(), b - .32, .46 * g); at(imp, b, 1. * g); at(slow(imp, 1.45), b, .5 * g); at(M.boom(.9, 43), b, 1.05 * g); at(M.slap(24), b, .5 * g); at(hp(M.noise(.12, 3000, 12000), 3000) * np.exp(-T_(.12) * 34)[:, None], b, .32 * g)
    # ---- 19 both knees on the road, the load comes down on him, the bike pushes him back down the hill
    hit4(19); at(crack(12, .10, 900), 19, .85); at(M.splash(.6, 7, 420), 19, .85); at(splash, 19, .6); carton(19.14, .55); at(hp(breath(.2, 900, 5200), 900), 19.06, .60)
    n = int(.46 * SR); q = np.linspace(0, 1, n); at(M.noise(.46, 260, 2600)[:n] * (.25 + .75 * q ** 1.4)[:, None] * (.75 + .25 * np.sin(tau * 31 * q))[:, None], 19.10, .52); at(low(M.splash(.46, 7, 500), 5200), 19.14, .42); [at(click(1500 + 250 * (j % 3), .012), 19.16 + .78 * (j / 13) ** .72, .13) for j in range(14)]; at(clang(.4, .8), 19.12, .20)
    # ---- 20 hand and foot into the road: it stops. A carton breaks loose. Then only rain, his breath, his heart, and her name
    hit4(20, .92); at(M.slap(30), 20, .7); at(splash, 20, .7); at(clang(.5, .75), 20, .34); at(M.whoosh(.3, 180, 1700), 20.02, .34); [at(low(thump(1100, 17), 2600), b, g) for b, g in ((20.62, .46), (20.86, .26))]; [at(M.heart(), r, g) for r, g in ((20.22, .55), (20.60, .78))]; [at(room(tone(f_, .42, 7., ((1, 1.), (2, .35), (3, .12)))), r, g) for f_, r, g in ((987.8, 20.12, .30), (1318.5, 20.27, .34))]; at(breath(.26, 300, 2300), 20.26, .55); at(breath(.20, 420, 3000), 20.66, .40)
    # ---- 21 a foot, a hand on the bar, up. 22 he throws everything into it, the engine catches
    hit4(21, .74); at(splash, 21, .6); at(thump(2600, 34), 21.0, .5); at(clang(.32, 1.2), 21.0, .52); at(M.slap(30), 21.0, .55); n = int(.44 * SR); x = breath(.44, 240, 1900)[:n]; at(x * np.linspace(.3, 1, len(x))[:, None], 21.10, .75); at(low(slow(squeal(.14, 230, 330), 2.2), 1300), 21.28, .15); at(click(1500, .03), 21.72, .30); at(engine(.07, [60, 80, 40], 0), 21.76, .26)
    hit4(22); at(engine(.34, [70, 190, 250, 235, 260], 0), 22.0, .95); at(click(1700, .04), 22, .5); at(M.splash(.5, 7, 500), 22, .7); [step(b, .7) for b in (22.36, 22.62)]; at(hp(M.noise(.30, 1800, 9000), 1800) * np.linspace(0, 1, int(.30 * SR) + 1)[:len(M.noise(.30, 1800, 9000)), None] ** 2, 22.0 + .02, .20)
    # ---- 22.6 the lamp, his pen, 23 he falls asleep on the book, 24 the alarm
    at(click(1700, .03), 22.58, .45); [at(hp(M.noise(.040, 2600, 8000), 2600) * np.sin(np.pi * np.linspace(0, 1, int(.040 * SR)))[:, None], 22.62 + .085 * k, .15) for k in range(4)]
    at(imp, 23, .62); at(thump(1000, 14), 23, 1.); at(M.boom(.5, 56), 23, .85); at(slow(breath(.36, 240, 1100), 1.), 23.25, .34)
    for k in range(4): at(tone((1480., 1975.5)[k % 2], .055, 9, ((1, 1.), (2, .5), (3, .3))), 24 + .085 * k, .42)
    at(buzz(.17, 9.), 24, .30); at(thump(2600, 36), 24.32, .55); at(M.cloth(.2), 24.10, .20)
    for r, d, g in ((24.40, .20, .40), (24.68, .17, .34)): x = breath(d, 480, 2900); at(x * (1 + .55 * np.sin(tau * 11 * T_(d))[:len(x)])[:, None], r, g)   # he cries without a voice
    at(hp(breath(.10, 1700, 7000), 1700), 24.92, .32); at(cut(paper, .25, .48), 25.06, .50); at(cut(paper, .6, .95), 25.5, .95); at(thump(2400, 40), 25.5, .60); at(M.boom(.34, 70), 25.5, .55); at(imp, 25.5, .22)
    # ---- 26.5 her head goes down on the table
    whip_(25.80, .16); at(room(C2), 25.84, .50); H_ = 26.5; at(imp, H_, .60); at(thump(900, 12), H_, .95); at(M.boom(.8, 48), H_, .95); [at(low(slow(glass, 1. + .2 * k), 4600), H_ + .03 + .07 * k, .20 * .7 ** k) for k in range(3)]; at(click(1300, .03), H_ + .42, .42); at(thump(2200, 40), H_ + .42, .30); at(low(slow(squeal(.12, 210, 170), 1.6), 1200), H_ + .16, .26); at(M.cloth(.24), H_ + .20, .34); at(room(breath(.24, 380, 1900)), H_ + .30, .24)
    # ---- 27.5 he rides, 28 the wheel breaks out and time slows down, sparks, his heart, 30 his foot holds
    whip_(27.54, .34); at(env(engine(.25, [185, 205, 214, 200], 0), [0, .05, .9, 1], [0, 1, 1, .2]), 27.52, .62); at(squeal(.16, 760, 520), 27.98, .30); at(imp, 28, .50); at(M.boom(.6, 52), 28, .62); sk = low(slow(squeal(.60, 640, 300), 2.0), 1500); at(sk, 28.04, .26); at(low(slow(M.splash(.6, 7, 500), 2.0), 1700), 28.10, .50); at(low(slow(engine(.5, [150, 110, 84, 70], 0), 2.0), 900), 28.06, .30)
    n = int(.70 * SR); q = np.linspace(0, 1, n); g_ = (rn.random(n // 96 + 2) ** 5)[np.arange(n) // 96]; at(hp(M.noise(.70, 1700, 7000), 1700)[:n] * (np.sin(np.pi * q) ** .7 * (.22 + .78 * g_))[:, None], 28.62, .20)
    [at(M.heart(), r, g) for r, g in ((29, .62), (29.5, .78), (30.5, .85), (30.95, .55))]
    at(low(slow(imp, 2.2), 1900), 30, .95); at(M.boom(1.2, 38), 30, 1.); at(low(slow(splash, 2.4), 2200), 30, .85); at(low(clang(.7, .8), 1500), 30.02, .30); at(low(breath(.50, 300, 2400), 2600), 30.18, .55); at(breath(.30, 500, 3000), 30.62, .24); at(low(thump(1500, 26), 1500), 30.92, .34)
def alone(root, folder, wav, out, a, b):
    sys.path.insert(0, root); import sfx as S; M, SR = S.M, S.SR; s = M.rd(wav); N = len(s); t = np.arange(N) / SR; R = S.timing.beat(t); fx = np.zeros((N, 2), np.float32)
    def add(x, sec, g): i = int(sec * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
    rd = lambda n: M.rd(folder + '/' + n + '.wav'); part(dict(vars(S), fo=folder), lambda x, r, g: add(x, S.at_(r), g), add, fx, t, R, M.onset(rd('impact')), rd('paper_rustle'), M.onset(rd('splash')), np.resize(M.onset(rd('rain_loop')), fx.shape)); q = abs(fx); fx = np.where(q < .7, fx, np.sign(fx) * (.7 + .28 * np.tanh((q - .7) / .5))).astype(np.float32); v, d = (k[:, None] for k in song(R)); s = ((s * (1 - d) + M.lp(s, 900) * .9 * d) * v).astype(np.float32); i, j = int(a * SR), int(b * SR); os.environ.get('SFX') and M.save(os.environ['SFX'], fx[i:j]); x = M.master((s + fx)[i:j], .96); k = 1200; x[:k // 4] *= np.linspace(0, 1, k // 4)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; M.save(out, x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for r in (2, 3, 3.5, 4.6, 5.02, 5.72, 6.5, 7, 8, 9, LATER(8), LATER(9), LATER(10), LATER(11), LATER(12), 16.5, 17, 18, 19, 19.5, 20, 20.6, 21, 22, 23, 24, 25.5, 26, 26.5, 28, 29, 30):
        p, q = int(S.at_(r) * SR), int((S.at_(r) + .12) * SR); a <= S.at_(r) < b and print('beat %-5s song %.1f dB, sounds %.1f dB, peak %.2f' % (r, db(s[p:q]), db(fx[p:q]), abs(fx[p:q]).max()))
if __name__ == '__main__': r_, f_, w_, o_ = sys.argv[1:5]; alone(r_, f_, w_, o_, float(sys.argv[5]), float(sys.argv[6]))
