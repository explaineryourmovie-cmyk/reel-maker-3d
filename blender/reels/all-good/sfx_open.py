"""Sounds of the opening, beats -24 to 2 (scene_open.py), on the same beats as the picture. sfx.py calls part(...) with its own tools.
song(R) -> (volume, dull share): the song has almost no bass before the first boom (5.4 s) and must feel big from the first second, so it is 3.5 dB louder until then; it sinks for a blink while the light in the bathroom is out."""
import numpy as np, timing
from live_chat import Chat, chat_sound
def song(R):
    v = np.interp(R, [-24, -14.2, -13.5], [1.5, 1.5, 1.]); d = np.zeros(len(R)); v *= np.interp(R, [-1.62, -1.59, -1.50, -1.475], [1, .30, .30, 1]); return v, d
def part(X, at, add, fx, t, R, imp, paper, splash, rain):
    M, SR, T_, tone, clang, click, breath, buzz, plop, hp, slow, squeak, drip, braam, engine = (X[k] for k in ('M', 'SR', 'T_', 'tone', 'clang', 'click', 'breath', 'buzz', 'plop', 'hp', 'slow', 'squeak', 'drip', 'braam', 'engine')); at_ = X['at_']; folder = X['fo']; rn = np.random.default_rng(41); tau = 2 * np.pi; N = len(t); dur = N / SR; rd = lambda n: M.rd(folder + '/' + n + '.wav'); B_ = timing.BEAT
    cough, laugh, clink = rd('cough_woman_cc0_freesound87412'), rd('kid_laugh_cc0_freesound164243'), M.onset(rd('glass_clink')); low = lambda x, f: M.lp(x, f); pan = lambda x, p: x * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32)   # p -1 left .. 1 right
    cut = lambda x, a, b: x[int(a * SR):int(b * SR)] * np.minimum(1, np.minimum(np.arange(int(b * SR) - int(a * SR)), np.arange(int(b * SR) - int(a * SR))[::-1]) / 240.)[:, None]
    def bed(x, rs, gs): fx.__iadd__(x[:N] * np.interp(R, rs, gs)[:, None])
    room = lambda x: low(np.concatenate([x, np.zeros((int(.35 * SR), 2), np.float32)]) + sum(np.concatenate([np.zeros((int(d * SR), 2), np.float32), x, np.zeros((int((.35 - d) * SR) + 1, 2), np.float32)])[:len(x) + int(.35 * SR)] * g for d, g in ((.013, .35), (.029, .25), (.047, .18), (.083, .12), (.13, .07))), 5200)
    def flint(d=.085):
        """the wheel of a lighter over the flint: a short dry scrape in small teeth, then the click of the lever"""
        x = T_(d); y = hp(M.noise(d, 1700, 11000), 1700) * (np.minimum(1, x * 260) * np.exp(-x * 26) * (.55 + .45 * np.sign(np.sin(tau * 260 * x))))[:, None]; o = np.zeros((int(.16 * SR), 2), np.float32); o[:len(y)] += y; c = click(2300, .05); j = int(.05 * SR); o[j:j + len(c)] += c * .9; c = click(980, .06); o[j:j + len(c)] += c * .5; return o / abs(o).max()
    def flame(d):
        x = T_(d); xs = np.arange(0, d + .06, .045); e = np.interp(x, xs, rn.uniform(.35, 1, len(xs))); q = np.minimum(1, x * 60) * (.26 + 1. * np.exp(-x * 15)) * np.minimum(1, (d - x) * 26); return (M.noise(d, 70, 700) + M.noise(d, 1800, 6500) * .16) * (e * q)[:, None]
    def crackle(d, n, seed=1):
        o = np.zeros((int(d * SR) + 900, 2), np.float32); r_ = np.random.default_rng(seed)
        for k in range(n): j = int(r_.uniform(0, d) * SR); x = click(r_.uniform(2600, 6200), .012) * r_.uniform(.15, 1.); o[j:j + len(x)] += pan(x, r_.uniform(-.5, .5))[:len(o) - j]
        return o
    def glass(d, n, seed, f0=1700, f1=7200, late=2.4):
        """n pieces of glass that ring: most at once, some trickle after, left and right"""
        o = np.zeros((int(d * SR), 2), np.float32); r_ = np.random.default_rng(seed)
        for _ in range(n):
            f = r_.uniform(f0, f1); u = r_.uniform(.08, .36); x = tone(f, u, r_.uniform(13, 36), ((1, 1.), (1.47, .6), (2.09, .4), (2.9, .2))) * r_.uniform(.08, .34); j = int(r_.uniform(0, 1) ** late * d * .8 * SR); x = pan(x, r_.uniform(-.9, .9))[:max(0, len(o) - j)]; o[j:j + len(x)] += x
        return o / abs(o).max()
    def swell(d, a, b, k=3.): q = np.linspace(0, 1, int(d * SR)); return M.noise(d, a, b)[:len(q)] * (q ** k)[:, None]
    bz = lambda d: buzz(d, .01) * np.minimum(1, np.minimum(T_(d) * 120, (d - T_(d)) * 90))[:, None]
    # ---- rain: behind the window of his room, behind mom's, in the bathroom only as long as the first memory shows it; behind the mirror it is loud, and we fly into it
    bed(low(rain, 420) * 1.5, [-24, -18.9, -18.2, -14.2, -13.4, -10.6, -9.4, -7.9, -7.6, -.9, -.2, 0], [.075, .075, .05, .05, .07, .07, .06, .06, .03, .03, 0, 0]); bed(rain * .65 + low(rain, 420) * .5, [-6.2, -5.9, -4.6, -4.3], [0, .17, .15, 0]); bed(low(rain, 900) * 1.4, [.25, .9, 1.45, 1.66], [0, .06, .17, 0]); bed(rain, [1.35, 1.60, 1.98, 2.0], [0, .20, .21, 0])
    # ---- the hook, pitch black: two sparks, the flame, the smoke, the paper, the phone
    at(flint(), -24, .95); at(crackle(.13, 9, 2), -23.93, .20); at(flint(), -23.5, .95); at(crackle(.13, 9, 3), -23.43, .18); at(flint(), -23.06, .55); at(M.boom(.34, 58), -23, .34); d = at_(-20.15) - at_(-23); at(flame(d), -23, .58)
    at(crackle(.40, 26, 4), -22.92, .30); at(hp(breath(.36, 900, 6000), 700), -22.95, .30); at(breath(.72, 450, 3400, 1.2), -21.95, .30)   # he draws, the paper of the cigarette crackles, the smoke goes out
    at(M.boom(1.0, 41.2), -21, .55); at(braam(1.3), -21, .20)   # FEES DUE
    at(click(1500, .05), -20.15, .50); at(click(3100, .03), -20.12, .22)   # the lid
    for r, d in ((-20, .278), (-19.2, .252)): at(low(bz(d), 900), r, .34); at(hp(bz(d), 1500), r, .13); [at(low(M.slap(60), 1500), r + k * .11, .10) for k in range(5)]
    at(M.whoosh(.40, 260, 6500), -18.95, .60)
    # ---- his phone, mom's phone, his phone again
    for k_, (C, a, b, g) in enumerate(((timing.CHAT1, 2.9, 5.2, 1.25), (timing.CHM, 6.2, 6.85, .55), (timing.CHAT2, 6.86, 7.6, 1.35))): c = chat_sound(Chat(**C), dur, kinds={'up': 0, 'buzz': 0, 'key': .27, 'space': .30, 'del': .26})[:N]; i, j = int(a * SR), int(b * SR); fx[i:min(j, len(c))] += c[i:j] * g
    at(M.whoosh(.36, 300, 6000), -14.0, .62)
    # ---- mom's table: she coughs on the boom, the money goes into FEES on -11
    hum = np.interp(R, [-14.0, -13.4, -10.7, -10.3], [0, 1, 1, 0]); fx += M.st(np.sin(tau * 100 * t) * .6 + np.sin(tau * 200 * t) * .3 + np.sin(tau * 300 * t) * .18) * (hum * .010)[:, None]
    C1, C2, C3 = cut(cough, .24, .78), cut(cough, .80, 1.20), cut(cough, 1.27, 1.75); at(room(C1), -13.25, .66); at(room(C2), -12.58, .60); at(room(C3), -10.68, .40)
    at(cut(paper, .20, .60), -12.30, .42); at(M.cloth(.34), -11.85, .16); at(cut(paper, .55, .90), -11.36, .46); at(low(M.slap(28), 2400), -11, .55); at(M.boom(.26, 84), -11, .45); at(low(imp, 1200), -11, .30)
    at(M.whoosh(.32, 300, 6000), -10.85, .55); at(M.boom(.5, 52), timing.beat(6.90), .30); at(M.whoosh(.32, 300, 5200), -9.36, .52)
    # ---- he looks at the cigarette and stubs it out on DUE
    at(breath(.34, 500, 2800), -9.05, .20); at(M.whoosh(.16, 300, 2600), -8.32, .20); at(low(M.slap(22), 2600), -8, .85); at(imp, -8, .42); at(M.boom(.5, 60), -8, .55); q = T_(.55); at(hp(M.noise(.55, 2600, 12000), 2600) * (np.minimum(1, q * 220) * np.exp(-q * 8.5) * (.7 + .3 * np.sin(tau * 17 * q)))[:, None], -7.99, .62); at(crackle(.30, 26, 6), -7.98, .42); at(cut(paper, .30, .46), -7.98, .30); at(low(M.slap(34), 2200), -7.70, .36); at(crackle(.16, 10, 7), -7.69, .26)
    # ---- the mirror: the tube flickers on, three wipes, one memory each
    lamp = np.interp(R, [-7.56, -7.50, -7.40, -7.27, -7.20, -7.12, -6.98, -1.72, -1.68, -1.63, -1.60, -1.495, -1.475, -1.41, -1.35, -.1, 0], [0, .8, .06, .12, .95, .3, 1, 1, .25, .8, 0, 0, 1.2, .45, 1, 1, 0]) * (R < 0); fx += M.st(np.sin(tau * 100 * t) * .5 + np.sin(tau * 200 * t) * .35 + np.sin(tau * 400 * t) * .16) * (lamp * .017)[:, None]
    for r, g in ((-7.53, .30), (-7.42, .20), (-7.23, .34), (-7.14, .22), (-7.02, .48), (-1.70, .34), (-1.65, .26), (-1.60, .60), (-1.485, .60)): at(click(3100, .04), r, g); at(hp(M.noise(.06, 1800, 8000), 1800) * np.exp(-T_(.06) * 46)[:, None], r, g * .5)
    [at(room(drip(f)), r, g) for r, f, g in ((-6.75, 1150, .13), (-5.05, 980, .10), (-3.05, 1210, .11), (-1.55, 1040, .08))]; at(room(breath(.55, 300, 2000, 1.1)), -7.30, .30); at(low(M.slap(26), 1700), -6.5, .20)
    for r, f in ((-6, 1.), (-4, .90), (-2, 1.14)): at(room(squeak(.40, f)), r - .42, .30); at(M.whoosh(.32, 250, 2600), r - .56, .16); at(M.boom(.6, 52), r, .32)
    at(low(imp, 1800), -5.92, .30); at(low(clang(.6), 2400), -5.90, .20); at(low(bz(.5), 700), -5.3, .05); at(room(low(clink, 5200)), -3.62, .20); at(room(breath(.62, 900, 5200, 1.)), -3.35, .12)
    l_ = cut(laugh, .09, 1.05); l_ = l_ * np.interp(np.linspace(0, 1, len(l_)), [0, .04, .55, 1], [0, 1, .9, 0])[:, None]; at(room(low(cut(laugh, .09, .47), 5200)), -2.34, .56); at(room(low(slow(clink, .6), 6000)), -2.0, .07)   # the light cuts his laugh off
    # ---- the light goes out, the boy stands there. GET UP: two blows from his side, in the silence before the drop
    def sub(d, f0, f1, k=7.): x = T_(d); y = np.sin(tau * np.cumsum(f1 + (f0 - f1) * np.exp(-x * 11)) / SR) * np.exp(-x * k); return M.st(np.tanh(y * 1.8))   # a blow you feel: the tone falls from f0 to f1
    def pane(d, g): return room(sum(tone(f, d, k_, ((1, 1.), (2.76, .5), (5.4, .25))) * a for f, k_, a in ((148, 9, 1.), (236, 11, .7), (391, 15, .5))) * g)   # the big glass booms like a drum
    def snap(d, k): return hp(M.noise(d, 2000, 13000), 2000) * np.exp(-T_(d) * k)[:, None]
    q = T_(.30); at(M.st(np.sin(tau * np.cumsum(180 * np.exp(-q * 7) + 34) / SR) * np.exp(-q * 6)), -1.60, .50); at(M.boom(.7, 43), -1.475, .42); at(braam(.8, (55., 82.4, 110.)), -1.475, .10); at(M.heart(), -1.42, .26); at(M.whoosh(.12, 260, 4200), -1.22, .40)
    at(imp, -1, .85); at(sub(.5, 130, 44), -1, .80); at(low(M.slap(20), 3000), -1, .60); at(pane(.5, 1.), -1, .42); at(snap(.12, 34), -1, .55); at(glass(.42, 60, 21, 1500, 6200, 3.), -.995, .55); at(crackle(.30, 34, 9), -.98, .42)
    at(M.whoosh(.11, 300, 5200), -.71, .46); at(hp(breath(.16, 900, 6400), 800), -.76, .22)
    at(imp, -.5, 1.); at(slow(imp, 1.3), -.5, .50); at(sub(.6, 150, 38, 6.), -.5, 1.); at(M.slap(18), -.5, .60); at(pane(.6, 1.), -.5, .60); at(snap(.20, 20), -.5, .85); at(glass(.70, 150, 22, 1500, 7000, 2.6), -.495, .90); at(crackle(.40, 60, 10), -.48, .55); at(click(3100, .04), -.47, .5)
    at(crackle(.30, 9, 11), -.30, .16); at(glass(.30, 9, 23, 2800, 7800, 1.), -.32, .12); at(swell(.17, 300, 9000, 2.4), -.36, .42); at(M.whoosh(.09, 260, 5200), -.17, .60)
    # ---- 0 he comes through the glass, .5 the rest of the mirror bursts out of its frame
    at(imp, 0, 1.); at(slow(imp, 1.5), 0, .75); at(sub(.9, 170, 33, 4.2), 0, 1.15); at(M.slap(18), 0, .70); at(M.boom(1.5, 41.2), 0, .85); at(snap(.30, 13), 0, 1.10); at(glass(1.1, 260, 5, late=2.8), 0, 1.10); at(glass(.7, 60, 6, 900, 3200), .02, .60); at(crackle(.35, 60, 8), .01, .45)
    [at(pan(M.whoosh(.13, 600, 9500), p), r, g) for r, p, g in ((.10, -.8, .40), (.17, .8, .42), (.27, -.5, .36), (.62, .8, .40), (.70, -.8, .38))]
    at(imp, .5, .85); at(sub(.7, 150, 36, 5.), .5, .85); at(M.slap(20), .5, .5); at(snap(.24, 15), .5, .85); at(glass(1.0, 220, 7, late=2.4), .5, .95); at(low(clang(.5), 3000), .5, .30)
    # only now time slows down: the pieces hang in the air, his memories go by
    at(slow(glass(.9, 70, 9, 2600, 7600, 1.), 1.7), .74, .30); q = np.linspace(0, 1, int(.9 * B_ * SR)); at(M.noise(.9 * B_, 90, 520)[:len(q)] * (np.sin(np.pi * q) ** 1.4)[:, None], .62, .34); at(pan(room(low(slow(l_, 1.25), 3600)), -.5), .60, .32); at(pan(room(low(slow(clang(.6), 1.5), 2600)), .6), .80, .22); at(pan(room(low(slow(cut(cough, .80, 1.20), 1.3), 3000)), .5), .92, .20); g_ = tone(1046, .4, 9, ((1, 1.), (1.5, .6))); at(pan(room(g_), 0), 1.0, .06); at(pan(M.whoosh(.24, 160, 5200), .5), 1.12, .50)   # the boy shoots past us
    # through the hole: the pieces rush past left and right, the rain opens up
    [at(pan(M.whoosh(.17, 500, 9000), p) , r, g) for r, p, g in ((1.12, -.8, .30), (1.22, .85, .34), (1.33, -.6, .34), (1.42, .7, .36))]; at(M.whoosh(.46, 200, 7500), 1.02, .62); at(slow(M.whoosh(.30, 120, 1800), 1.3), 1.16, .50); at(M.boom(.5, 48), 1.62, .34); at(glass(.5, 26, 12, 2400, 7600), 1.58, .22)
