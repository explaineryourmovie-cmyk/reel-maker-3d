"""Sounds of beats 50 to 70 (scene_home.py), on the same beats as the picture. sfx.py calls part(...) with its own tools:
    import sfx_home; sfx_home.part(globals(), at, add, fx, t, R, imp, paper, splash, rain, M.onset(rd('door')))      (door.wav lies in the sound folder)
at(sound, beat, loudness), add(sound, second, loudness), fx = the track, t / R = seconds / beats of every sample.
The door is the last loud thing in the reel. After it only small, near sounds: the phone on the floor, two men breathing, a clock on the beat, his limping steps, one hand on the other."""
import numpy as np
def part(X, at, add, fx, t, R, imp, paper, splash, rain, door=None):
    M, SR, click, breath, hp, T_ = (X[k] for k in ('M', 'SR', 'click', 'breath', 'hp', 'T_')); fade = lambda x, a=.004, b=.03: x * np.minimum(1, np.minimum(np.arange(len(x)) / (a * SR), (len(x) - np.arange(len(x))) / (b * SR)))[:, None]
    def room(x, top=4200, wet=1.):
        """a small room answers"""
        o = np.concatenate([x, np.zeros((int(.40 * SR), 2), np.float32)]); y = o.copy()
        for d, g in ((.013, .34), (.027, .26), (.043, .20), (.071, .15), (.109, .10), (.163, .06), (.231, .035)): k = int(d * SR); y[k:] += o[:-k] * g * wet
        return M.lp(y, top)
    def wood(k=1., wet_=.5):
        """a wet shoe on floorboards"""
        x = np.zeros((int(.30 * SR), 2), np.float32); a = M.lp(M.slap(26), 1500) * .8; b_ = M.boom(.22, 88) * .55; c = M.splash(.16, 30, 1300) * .22 * wet_
        for y in (a, b_, c): x[:len(y)] += y
        return room(x * k, 3000)
    def shaky(d, lo, hi, f=8.5, a=.55): x = breath(d, lo, hi); q = T_(d)[:len(x)]; return x * (1 - a * (.5 + .5 * np.sin(2 * np.pi * f * q * (1 + .12 * q))))[:, None]
    def modes(d, l): q = T_(d); return M.st(sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * k) for f, a, k in l))
    if door is None: door = np.zeros((SR // 2, 2), np.float32); door[:len(imp[:SR // 2])] += M.lp(imp[:SR // 2], 1800) * .8
    # ---- the rain outside, then only through the walls
    lev = np.interp(R, [50, 52.3, 53.4, 54.5, 57, 66, 69, 70], [.22, .24, .22, .24, .20, .18, .15, .08]) * (R >= 50) * (R < 70.05); dull = np.interp(R, [50, 52.4, 53.8], [.12, .25, 1.])[:, None]; fx += (rain * (1 - dull) + (M.lp(rain, 420) * 1.5 + M.lp(rain, 2400) * .95) * dull) * lev[:, None]   # the brighter half too: a phone speaker has no 420 Hz
    # ---- he bursts through the door: his shoulder, the leaf hits the wall inside and shivers
    at(M.whoosh(.16, 200, 2600), 49.70, .22); at(M.lp(M.slap(22), 2200), 50, .62); at(click(1500, .05), 50.01, .40); at(imp, 50.17, .92); at(M.boom(.8, 52), 50.17, .74); at(door[:int(.5 * SR)], 50.17, .80)
    for k in range(5): at(modes(.10, ((190, .8, 60), (430, .5, 75))), 50.42 + .115 * k, .22 * .68 ** k)
    at(wood(1.), 50.62, .85); at(wood(.9), 51.0, .70); at(M.lp(M.slap(30), 1700), 50.98, .42); at(M.cloth(.25), 50.8, .16); at(wood(.6), 51.35, .48)
    # ---- he sees it. Breath, then none
    at(breath(.30, 500, 3000), 50.70, .30); at(breath(.34, 600, 3400), 51.35, .28); at(breath(.36, 450, 2600), 52.55, .24); at(shaky(.40, 700, 3600), 53.35, .20)
    ph = modes(.16, ((760, .9, 46), (1390, .6, 60), (2480, .32, 85))) * .55; ph[:len(click(1700))] += click(1700) * .5
    for r, g in ((51.80, .66), (52.08, .32), (52.36, .15)): at(room(ph), r, g); at(M.boom(.12, 130), r, g * .45)   # it slips at 51.05 and falls .38 s
    # ---- the clock goes on, on the beat of the song that has died
    for i, r in enumerate(range(54, 70, 2)): g = np.interp(r, [54, 58, 62, 66, 68], [.16, .20, .26, .26, .20]); at(room(click(2150 if i % 2 == 0 else 1720, .03) * .9 + modes(.03, ((620, .4, 130),)), 5200, 1.3), r, g)
    # ---- dad: small sobs behind his hand, he hears somebody, looks up
    for r, g in ((54.75, .14), (54.98, .12), (55.22, .14), (56.10, .13), (56.34, .11)): at(breath(.10, 900, 3800, 1.1), r, g)
    at(M.cloth(.35), 56.95, .12); at(shaky(.52, 900, 3600, 9.5, .7), 57.35, .27); at(shaky(.80, 380, 2000, 6.5, .6), 58.45, .24)
    # ---- the son walks to his chair, one leg drags, he sits down
    drag = fade(M.noise(.26, 350, 1900), .05, .12)
    for r, g, d_ in ((58.55, .40, 0), (59.10, .30, 1), (59.62, .44, 0), (60.10, .30, 1)): at(wood(.8), r, g); d_ and at(room(drag), r - .42, .07)
    q = T_(.30); at(room(fade(M.noise(.30, 260, 1300) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 46 * q * (1 + .3 * q))))[:, None], .03, .06), 2400), 60.32, .15)
    q = T_(.34); f = 310 + 90 * np.sin(np.pi * q / .34); s = np.sin(2 * np.pi * np.cumsum(f) / SR); at(room(fade(M.st(np.tanh(2.2 * s) * (np.sin(2 * np.pi * 27 * q * (1 + q)) > -.2)), .04, .10), 1900), 60.72, .030)
    # ---- his hand on dad's. Dad's hand turns and closes: skin on skin, the lowest thump of the song
    at(M.cloth(.30), 61.05, .07); at(M.lp(M.slap(34), 1000), 61.6, .60); at(M.boom(.42, 56), 61.6, .34)
    at(M.lp(M.cloth(.46), 1700), 62.05, .20); at(M.lp(M.slap(26), 700), 62.92, .42); at(M.boom(.50, 48), 62.92, .30)
    at(shaky(.46, 850, 3300, 9., .7), 63.35, .22); at(M.cloth(.40), 63.95, .11); at(shaky(.85, 360, 1900, 6., .6), 64.35, .22)
