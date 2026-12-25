"""python3 sfx.py <sound folder> <song.wav> <out.wav> [first second] [last second]
Every sound of the reel, on the same beats as the picture (timing.py). Prints how loud the sounds are against the song, scene by scene. SFX=file.wav also saves the sounds without the song.
The recorded sounds (rain, impact, splash, paper, glass, a woman's cough: freesound 87412, a child's laugh: freesound 164243, both CC0) live in the project folder; everything else is made here."""
import importlib, importlib.util, inspect, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
q_ = importlib.util.spec_from_file_location('dadmix', HERE + '/../dad-calling/mix.py'); M = importlib.util.module_from_spec(q_); q_.loader.exec_module(M)
import timing
from live_chat import Chat, chat_sound
SR = 48000; at_ = timing.time; rn = np.random.default_rng(11); T_ = lambda d: np.arange(int(d * SR)) / SR; tau = 2 * np.pi
def hp(x, f): return x - M.lp(x, f)
def tone(f, d, k, h=((1, 1.),)): t = T_(d); return M.st(sum(a * np.sin(tau * f * m * t) for m, a in h) * np.exp(-t * k) * np.minimum(1, t * 900))
def clang(d=.8, f=1.): t = T_(d); return M.st(sum(a * np.sin(tau * f * v * t + v) * np.exp(-t * k) for v, a, k in ((318, .8, 6), (742, .7, 8), (1187, .6, 10), (1893, .5, 13), (2741, .35, 17), (3920, .25, 24)))) * .4
def click(f=2400, d=.03): t = T_(d); return M.st(np.sin(tau * f * t) * np.exp(-t * 210) + .7 * rn.normal(size=len(t)) * np.exp(-t * 520))
def breath(d, lo=700, hi=3600, a=1.6): q = np.linspace(0, 1, int(d * SR)); return M.noise(d, lo, hi) * (np.sin(np.pi * q ** .7) ** a)[:, None]
def ringtone(d):
    """our own little marimba tune in the song's key (E major), four notes a beat, so the ringing sits on the song"""
    o = np.zeros((int(d * SR) + SR, 2), np.float32); st_ = timing.BEAT / 4
    for i in range(int(d / st_) + 1):
        f = (987.8, 1318.5, 1661.2, 1318.5, 987.8, 1318.5, 1661.2, 0)[i % 8]
        if f: x = tone(f, .34, 13, ((1, 1.), (3.98, .28), (9.1, .06))); j = int(i * st_ * SR); o[j:j + len(x)] += x * (1. if i % 4 == 0 else .72)
    return hp(o[:int(d * SR)], 520)
def buzz(d, rate=1.98, f=162): t = T_(d); on = ((t * rate) % 1 < .55).astype(np.float32); k = np.ones(700) / 700; e = np.convolve(on, k, 'same'); return M.st(np.tanh(2.4 * np.sin(tau * f * t) * (1 + .3 * np.sin(tau * 23 * t))) * e)
def engine(d, f0, f1, k=1.):
    t = T_(d); f = np.interp(t, np.linspace(0, d, len(f0)), f0) if hasattr(f0, '__len__') else np.linspace(f0, f1, len(t)); ph = tau * np.cumsum(f) / SR; x = np.tanh(1.8 * (np.sin(ph) + .6 * np.sin(2 * ph + .4) + .35 * np.sin(3.02 * ph)) * (.65 + .35 * np.sin(ph / 2))); return M.lp(M.st(x), 900) + M.lp(M.noise(d, 80, 1200), 700) * .25
def scrape(d):
    """metal over wet asphalt: grinding that jumps, with two ringing tones in it"""
    t = T_(d); e = np.interp(t, np.linspace(0, d, 40), rn.uniform(.35, 1., 40)); x = M.noise(d, 1500, 7000) * .7 + M.st(sum(np.sin(tau * (f + 60 * np.sin(tau * 9 * t)) * t) * .22 for f in (1310, 2140, 3275))); return x * (e * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 30))[:, None]
def squeal(d, f0=980, f1=640): t = T_(d); f = np.linspace(f0, f1, len(t)) * (1 + .02 * np.sin(tau * 31 * t)); ph = tau * np.cumsum(f) / SR; return M.st((np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.sin(np.pi * t / d) ** .6) * .5 + M.noise(d, 700, 4000) * (np.sin(np.pi * t / d) ** .8)[:, None] * .5
def plop(k=1.): x = M.splash(.18, 26, 1100) * .5 * k; y = M.lp(M.slap(26), 1900) * .8; x[:len(y)] += y; return x
def slow(x, k): i = np.arange(0, len(x) - 1, 1 / k); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)   # k times longer and deeper
def braam(d=1.9, notes=(55., 82.4, 110., 138.6, 164.8, 207.7)):
    """one low brass hit in the song's own notes (A, E, C sharp, G sharp). Its overtones up to 5 kHz keep it big on a phone speaker, they close quickly"""
    t = T_(d); L = [0, 0]
    for k, f in enumerate(notes):
        for c, de in ((0, -.004), (1, .0045), (0, .0012), (1, -.0012)):
            for m in range(1, int(5000 / f) + 1): L[c] = L[c] + np.sin(tau * f * m * (1 + de) * t + k * 1.7 + m * .3) / m * np.exp(-t * (1.1 + f * m / 420)) * (1. if k < 3 else .7)
    x = np.stack(L, 1) * (np.minimum(1, t * 160) * np.minimum(1, (d - t) * 4))[:, None]; x = np.tanh(x / abs(x).max() * 2.2); return (x / abs(x).max()).astype(np.float32)
def squeak(d, f=1.):
    """a wet palm over glass: it sticks and slips"""
    t = T_(d); q = t / d; j = np.interp(t, np.linspace(0, d, 26), rn.uniform(-.05, .05, 26)); ph = tau * np.cumsum(f * (600 + 430 * np.sin(np.pi * q) ** .8) * (1 + j)) / SR; am = np.convolve(np.sin(tau * 71 * t + 3 * np.sin(tau * 9 * t)) > -.2, np.ones(120) / 120, 'same')
    return M.st((np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph) + .2 * np.sin(4.02 * ph)) * am * np.sin(np.pi * q) ** .8) * .42 + M.noise(d, 1500, 7000) * (np.sin(np.pi * q) ** 1.2 * .30)[:, None]
def drip(f): t = T_(.16); return M.st(np.sin(tau * np.cumsum(f * (1 + .5 * t / .16)) / SR) * np.exp(-t * 34) * np.minimum(1, t * 700))
def song_shape(t):
    """what the street does to the song: (volume, dull share). A blink of nothing before he hits the road, dull like his ears after it, open and 3 dB louder from the bike's crash to the end of the chat (the song has no bass before 5.3 s and must feel big from the first second)"""
    return np.interp(t, [0, .42, .47, .498, .52, .70, 1.0, 1.24, 1.27, 4.7, 5.3], [1.5, 1.6, .20, .20, .55, .70, .95, 1.1, 1.55, 1.5, 1.]), np.interp(t, [.498, .505, .85, 1.24, 1.27], [0, .85, .85, .5, 0])
def sounds(folder, dur):
    N = int(round(dur * SR)); t = np.arange(N) / SR; R = timing.beat(t); fx = np.zeros((N, 2), np.float32); rd = lambda n: M.rd(folder + '/' + n + '.wav')
    def add(x, s, g):
        i = int(s * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
    at = lambda x, r, g: add(x, at_(r), g)
    imp, paper, splash = M.onset(rd('impact')), rd('paper_rustle'), M.onset(rd('splash')); rain = np.resize(M.onset(rd('rain_loop')), (N, 2)); cough = rd('cough_woman_cc0_freesound87412')
    laugh = rd('kid_laugh_cc0_freesound164243'); clink = M.onset(rd('glass_clink'))
    # ---- the street: thrown off at 0, shoulder on the road on beat -23, the bike on the kerb on -21.5, the phone rings on -21. of(s) = second of the calculated fall -> second of the reel
    of = lambda s: s / .9325 if s < .471 else s + .034; SL, KB, RG = at_(-23), at_(-21.5), at_(-21); e = T_(KB)
    add(imp, 0, .60); add(clang(), 0, .40); add(M.boom(.42, 58), 0, .55); add(splash, 0, .28); add(squeal(.26, 1150, 700), .01, .20); add(M.whoosh(.47, 300, 6500), .0, .40); add(M.lp(M.slap(22), 2600), .322, .50); add(plop(), .335, .40); add(plop(.8), of(.44), .16)
    fx *= np.interp(t, [.43, .47, .496, .5], [1, .10, .10, 1])[:, None]   # the blink of nothing
    add(engine(1.45, [105, 152, 168, 140, 88, 50, 25], 0) * np.interp(T_(1.45), [0, .42, .47, .50, .56, 1.45], [1, 1, .15, .15, .6, 0])[:, None], 0, .20); add(scrape(KB) * np.interp(e, [0, .42, .47, .50, .55, KB], [1, .9, .1, .1, .75, .35])[:, None], 0, .26)
    q = SL - .005; add(imp, q, .92); add(slow(imp, 1.7), q, .62); add(M.slap(20), q, .66); add(M.boom(1.7, 41.2), q, .88); add(braam(), q, .52); add(splash, q, .85); add(M.splash(.9, 6, 420), q, .55)   # his shoulder: the biggest hit before the drop
    add(M.lp(M.slap(20), 1400), of(.489), .50); [add(M.lp(M.slap(24), 2000), of(a), g) or add(plop(), of(a), g * .8) for a, g in ((.50, .34), (.655, .30), (.845, .36))]   # hip, then his feet
    add(breath(.26, 350, 1900, 1.2), .57, .30); add(M.st(np.sin(tau * 3951 * T_(1.2)) * np.interp(T_(1.2), [0, .05, .5, 1.2], [0, 1, .7, 0])), .56, .013); add(M.noise(1.15, 240, 2400) * (np.linspace(1, 0, int(1.15 * SR)) ** 1.4)[:, None], .55, .30)   # the air goes out of him, his ears ring, he slides
    add(M.lp(M.slap(30), 1800), of(.52), .36); add(paper[int(.2 * SR):int(.5 * SR)], of(.52), .22); [add(plop(.8), of(a), g) for a, g in ((.50, .16), (.60, .12), (.62, .14))]; add(M.lp(M.slap(34), 1500), of(.95), .34); add(plop(), of(.95), .30)   # pizza box, slices, the last one falls back into the box
    add(click(1700), of(.60), .50); add(M.lp(M.slap(30), 2600), of(.60), .26); [add(click(2300 - 130 * k), of(a), .30 * .82 ** k) for k, a in enumerate((.655, .72, .79, .87, .96, 1.06, 1.14))]   # the phone skips over the stones
    add(imp, KB, .80); add(slow(imp, 1.4), KB, .34); add(M.boom(1.0, 46), KB, .62); add(clang(), KB, .56); add(clang(.6, 1.7), KB + .02, .26); add(splash, KB, .42); [add(clang(.22, 2.3 + .3 * k), KB + .09 + .062 * k, .13 * .8 ** k) for k in range(6)]
    [at(hp(M.noise(.05, 1800, 8000), 1800) * np.exp(-T_(.05) * 60)[:, None], -21.5 + a, .13) or at(M.st(np.tanh(3 * np.sin(tau * 120 * T_(.05)))), -21.5 + a, .035) for a in (.14, .22, .45, .60, .80)]   # its lamp flickers
    ph = ringtone(1.32); add(ph[:int((at_(-18.52) - RG) * SR)], RG, .34); bz = buzz(3.)[int(RG * SR):int(at_(-18.6) * SR)]; add(M.lp(bz, 900), RG, .16); add(hp(bz, 1500), RG, .10)   # it lies on stone: the buzz rattles with the shaking in the picture
    add(breath(.44, 500, 2600), 1.66, .22); add(plop(), 2.06, .26); add(M.lp(M.splash(.16, 24, 800), 3000), 2.17, .22); add(breath(.40, 500, 2600), 2.30, .18); add(plop(.8), 2.58, .20); add(click(1500), 2.60, .14)
    at(click(1900), -18.5, .55); [add(tone(480, .11, 6, ((1, 1.), (1.29, .8))), at_(-18.5) + .05 + .17 * k, .11) for k in range(2)]   # declined
    # ---- rain: open in the street, behind the phone, then behind mom's window, then in the bathroom only as long as the first memory shows it
    lev = np.interp(t, [0, .45, .5, .9, 1.25, 2.9, 3.1, 5.38, 5.42, 8.0, 8.1, at_(-6.2), at_(-5.9), at_(-4.6), at_(-4.3), 12.13], [.17, .17, .05, .06, .17, .17, .12, .12, .07, .07, .035, .035, .17, .15, .035, 0]); dull = np.interp(t, [.498, .505, .9, 1.25, 2.9, 3.1, 5.38, 5.42, at_(-6.2), at_(-5.9), at_(-4.6), at_(-4.3)], [0, .9, .9, 0, 0, .55, .55, 1, 1, .35, .35, 1])[:, None]; fx += (rain * (1 - dull) + M.lp(rain, 420) * 1.5 * dull) * lev[:, None]
    c = chat_sound(Chat(**timing.CHAT), dur)[:N]; fx[:len(c)] += c * 1.25; add(M.whoosh(.26, 400, 5000), 2.72, .20)
    # ---- mom's table
    hum = np.interp(R, [-13.32, -13.2, -8.62, -8.56, -8.46, -8.34, -8.30, -8.22, -8.17, -8.16], [0, 1, 1, .2, 1, .9, .1, .7, .7, 0]); fx += M.st(np.sin(tau * 100 * t) * .6 + np.sin(tau * 200 * t) * .3 + np.sin(tau * 300 * t) * .18) * (hum * .012)[:, None]
    C1, C2, C3 = (cough[int(a * SR):int(b * SR)] * np.minimum(1, np.minimum(T_(b)[:int(b * SR) - int(a * SR)] * 200, (b - a - T_(b)[:int(b * SR) - int(a * SR)]).clip(0) * 40))[:, None] for a, b in ((.24, .78), (.80, 1.20), (1.27, 1.75)))
    room = lambda x: M.lp(np.concatenate([x, np.zeros((int(.35 * SR), 2), np.float32)]) + sum(np.concatenate([np.zeros((int(d * SR), 2), np.float32), x, np.zeros((int((.35 - d) * SR) + 1, 2), np.float32)])[:len(x) + int(.35 * SR)] * g for d, g in ((.013, .35), (.029, .25), (.047, .18), (.083, .12), (.13, .07))), 5200)
    at(room(C1), -13.25, .55); at(room(C2), -12.45, .60); at(room(C3), -8.78, .42)
    at(paper[int(.2 * SR):int(.75 * SR)], -11.95, .55); at(M.cloth(.4), -11.5, .12); at(paper[int(.55 * SR):int(1.0 * SR)], -10.55, .50); at(M.lp(M.slap(28), 2400), -10, .42); at(M.boom(.2, 92), -10, .28); at(M.cloth(.3), -9.9, .14)
    for r, g in ((-8.60, .30), (-8.32, .34), (-8.17, .5)): at(click(3400, .05), r, g); at(hp(M.noise(.07, 2500, 9000), 2500) * np.exp(-T_(.07) * 40)[:, None], r, g * .6)
    # ---- the mirror: the tube flickers on, he breathes on the glass, three wipes, one memory each, his fingers slide down, dark
    lamp = np.interp(R, [-8, -7.96, -7.9, -7.8, -7.64, -7.58, -7.5, -7.36, -.62, -.5, -.42, -.34], [0, 0, .8, .06, .12, .95, .3, 1, 1, .22, .6, 0]) * (R < 0); fx += M.st(np.sin(tau * 100 * t) * .5 + np.sin(tau * 200 * t) * .35 + np.sin(tau * 400 * t) * .16) * (lamp * .016)[:, None]
    for r, g in ((-7.94, .26), (-7.80, .18), (-7.60, .32), (-7.50, .20), (-7.38, .46), (-.60, .30), (-.44, .26), (-.36, .50)): at(click(3100, .04), r, g); at(hp(M.noise(.06, 1800, 8000), 1800) * np.exp(-T_(.06) * 46)[:, None], r, g * .5)
    [at(room(drip(f)), r, g) for r, f, g in ((-7.15, 1150, .13), (-5.05, 980, .10), (-3.05, 1210, .11), (-1.25, 1040, .08))]; at(room(breath(.70, 300, 2000, 1.1)), -7.10, .34); at(M.lp(M.slap(26), 1700), -6.5, .20)
    for r, f in ((W_, f_) for W_, f_ in ((-6, 1.), (-4, .90), (-2, 1.14))): at(room(squeak(.40, f)), r - .42, .30); at(M.whoosh(.32, 250, 2600), r - .56, .16); at(M.boom(.6, 52), r, .30)
    at(M.lp(buzz(.7), 700), -5.4, .05); at(room(M.lp(clink, 5200)), -3.62, .20); at(room(breath(.62, 900, 5200, 1.)), -3.35, .12); [at(click(4200 + 300 * k, .02), -3.9 + a, .05) for k, a in enumerate((.1, .16, .3, .34, .47, .6, .66, .8))]; dr = T_(1.0); at(M.st(np.tanh(1.5 * (np.sin(tau * 55 * dr) + .5 * np.sin(tau * 82.4 * dr) + .3 * np.sin(tau * 116.5 * dr)))) * (np.sin(np.pi * dr) ** 1.2)[:, None], -3.95, .10)   # rain and his phone, a bottle, the slow smoke
    l_ = laugh[int(.09 * SR):int(1.05 * SR)]; q = np.linspace(0, 1, len(l_)); l_ = l_ * np.interp(q, [0, .04, .55, 1], [0, 1, .9, 0])[:, None]; at(room(M.lp(l_, 5200)), -2.02, .52); at(room(M.lp(slow(clink, .6), 6000)), -1.55, .07)   # he laughs at the full table
    at(room(squeak(.30, .62)), -.98, .11); at(M.heart(), -1., .42); at(M.heart(), -.5, .30)   # his fingers claw at the glass while the light dies, his heart
    # ---- the other parts bring their own sounds: part(...) names what it needs: X or G = this module, at, add, fx, t, R, imp, paper, splash, rain, door
    for n in ('sfx_grind', 'sfx_pay', 'sfx_home'):
        if dur > at_(1) and os.path.exists(HERE + '/' + n + '.py'):
            m = importlib.import_module(n); have = dict(X=dict(globals(), fo=folder), G=dict(globals(), fo=folder), at=at, add=add, fx=fx, t=t, R=R, imp=imp, paper=paper, splash=splash, rain=rain, door=M.onset(rd('door'))); m.part(*(have[k] for k in inspect.signature(m.part).parameters)); hasattr(m, 'chat') and m.chat(fx)
    a = abs(fx); return np.where(a < .7, fx, np.sign(fx) * (.7 + .28 * np.tanh((a - .7) / .5))).astype(np.float32)
if __name__ == '__main__':
    fo, song, out = sys.argv[1:4]; a, b = (float(x) for x in (sys.argv[4:6] or (0, 47.577))); s = M.rd(song); D = min(len(s) / SR, max(b, 12.2)); fx = sounds(fo, D); s = np.resize(s, (len(fx), 2)) if len(s) < len(fx) else s[:len(fx)]; i, j = int(a * SR), int(b * SR); v_, d_ = song_shape(np.arange(len(s)) / SR); R_ = timing.beat(np.arange(len(s)) / SR)
    for n in ('sfx_grind', 'sfx_pay', 'sfx_home'):   # a part may also shape the song: song(R) = (volume, dull share)
        m = importlib.import_module(n) if os.path.exists(HERE + '/' + n + '.py') else None
        if hasattr(m, 'song'): q = m.song(R_); v_, d_ = v_ * q[0], np.maximum(d_, q[1])
    v_, d_ = v_[:, None], d_[:, None]; s = ((s * (1 - d_) + M.lp(s, 900) * .9 * d_) * v_).astype(np.float32)
    if os.environ.get('SFX'): M.save(os.environ['SFX'], fx[i:j])
    x = M.master((s + fx)[i:j] * float(os.environ.get('GAIN', 1)), min(.96, abs((s + fx)[i:j]).max())); k = min(len(x) // 4, 2400); x[-k:] *= np.linspace(1, 0, k)[:, None]; M.save(out, x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for u, v, n in ((0, .46, 'thrown'), (.5, .9, 'SLAM'), (.9, 1.26, 'slide'), (1.264, 1.5, 'kerb'), (1.52, 2.7, 'ring'), (2.96, 5.35, 'chat'), (5.4, 6.1, 'cough'), (6.1, 7.6, 'money'), (7.6, 8.08, 'lamp'), (8.1, 12.1, 'mirror'), (12.13, 20, 'grind 1'), (20, 27.8, 'grind 2'), (27.8, 34.3, 'pay'), (34.4, 37.3, 'gutter'), (37.4, 42, 'home 1'), (42, 47.5, 'home 2')):
        if u >= a and v <= b: p, q = int(u * SR), int(v * SR); print('%-7s song %.1f dB, sounds %.1f dB, peak %.2f' % (n, db(s[p:q]), db(fx[p:q]), abs(fx[p:q]).max()))
