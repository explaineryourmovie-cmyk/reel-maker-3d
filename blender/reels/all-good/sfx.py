"""python3 sfx.py <sound folder> <song.wav> <out.wav> [first second] [last second]
Every sound of the reel, on the same beats as the picture (timing.py). Prints how loud the sounds are against the song, scene by scene. SFX=file.wav also saves the sounds without the song.
The recorded sounds (rain, impact, paper, a woman's cough: freesound 87412, CC0) live in the project folder; everything else is made here."""
import importlib.util, os, sys, numpy as np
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
def sounds(folder, dur):
    N = int(round(dur * SR)); t = np.arange(N) / SR; R = timing.beat(t); fx = np.zeros((N, 2), np.float32); rd = lambda n: M.rd(folder + '/' + n + '.wav')
    def add(x, s, g):
        i = int(s * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
    at = lambda x, r, g: add(x, at_(r), g)
    imp, paper, splash = M.onset(rd('impact')), rd('paper_rustle'), M.onset(rd('splash')); rain = np.resize(M.onset(rd('rain_loop')), (N, 2)); cough = rd('cough_woman_cc0_freesound87412')
    # ---- rain: open in the street, behind the phone, then behind mom's window, then only the bathroom
    lev = np.interp(t, [0, 3.2, 3.5, 5.38, 5.42, 8.0, 8.1, 12.0, 12.13], [.17, .17, .12, .12, .07, .07, .05, .05, 0]); dull = np.interp(t, [3.2, 3.5, 5.38, 5.42], [0, .55, .55, 1])[:, None]; fx += (rain * (1 - dull) + M.lp(rain, 420) * 1.5 * dull) * lev[:, None]
    # ---- street
    ph = ringtone(2.95) * np.interp(T_(2.95), [0, .5, .52, .95, 1.0, 1.64, 1.67, 2.95], [.34, .34, .20, .20, .13, .15, .24, .24])[:len(T_(2.95)), None]; add(ph, 0, 1); bz = buzz(2.93); e = T_(2.93); road = (e > 1.66)[:, None]   # on the road the phone rattles on the stone
    add(M.lp(bz, 900) * np.interp(e, [0, .5, .52, .95, 1.0, 1.64, 1.67, 2.9], [.20, .20, .12, .12, .02, .02, .16, .16])[:, None], 0, 1); add(hp(bz, 1500) * road, 0, .10)
    add(engine(1.0, [64, 66, 70, 74, 71, 118, 150], 0) * np.interp(T_(1.0), [0, .05, .62, .7, .97, 1.0], [.3, .8, .8, 1.1, 1., 0])[:, None], 0, .26); add(engine(.75, [92, 70, 54, 40, 24], 0) * np.linspace(1, 0, int(.75 * SR))[:, None], .98, .12)
    add(M.whoosh(.36, 250, 3200), at_(-22.7) - .30, .16); add(splash, at_(-22.7), .42); add(squeal(.32), at_(-22.7), .20); add(M.boom(.3, 60), at_(-22.7), .28)
    at(imp, -22.1, .62); at(M.boom(.7, 50), -22.1, .60); at(M.slap(26), -22.1, .34); at(splash, -22.05, .42); add(scrape(at_(-21) - at_(-22.1)), at_(-22.1), .24); add(M.noise(.62, 260, 2600) * np.linspace(1, .1, int(.62 * SR))[:, None], at_(-22.0), .22)   # he slides on his chest
    at(imp, -21, .95); at(M.boom(1.0, 44), -21, .85); at(clang(), -21, .55); at(clang(.5, 1.7), -20.93, .22); at(splash, -21, .30); [at(clang(.22, 2.4 + .3 * k), -20.8 + .17 * k, .10) for k in range(4)]
    at(M.whoosh(.3, 500, 5000), -21.5, .14); at(click(1700), -21.15, .5); at(click(2300), -21.02, .3); at(click(1500), -20.72, .45); at(M.lp(M.slap(30), 2600), -21.15, .25)
    at(M.lp(M.slap(20), 1500), -20.5, .75); at(M.boom(.22, 88), -20.5, .30); [at(plop(), r, g) for r, g in ((-20.52, .42), (-20.46, .36), (-20.40, .42), (-20.36, .34), (-20.24, .40), (-20.10, .46))]
    at(breath(.34), -19.95, .20); at(breath(.42, 500, 2600), -19.2, .16); [at(M.lp(M.splash(.16, 24, 800), 3000), r, g) for r, g in ((-20.0, .20), (-19.45, .16), (-19.1, .12))]
    at(click(1900), -18.2, .50); [add(tone(480, .11, 6, ((1, 1.), (1.29, .8))), at_(-18.2) + .05 + .17 * k, .10) for k in range(2)]   # declined
    fx *= .74   # the song stays in front of the street
    c = chat_sound(Chat(**timing.CHAT), dur)[:N]; fx[:len(c)] += c * 1.25; add(M.whoosh(.26, 400, 5000), 3.06, .22)
    # ---- mom's table
    hum = np.interp(R, [-13.32, -13.2, -8.62, -8.56, -8.46, -8.34, -8.30, -8.22, -8.17, -8.16], [0, 1, 1, .2, 1, .9, .1, .7, .7, 0]); fx += M.st(np.sin(tau * 100 * t) * .6 + np.sin(tau * 200 * t) * .3 + np.sin(tau * 300 * t) * .18) * (hum * .012)[:, None]
    C1, C2, C3 = (cough[int(a * SR):int(b * SR)] * np.minimum(1, np.minimum(T_(b)[:int(b * SR) - int(a * SR)] * 200, (b - a - T_(b)[:int(b * SR) - int(a * SR)]).clip(0) * 40))[:, None] for a, b in ((.24, .78), (.80, 1.20), (1.27, 1.75)))
    room = lambda x: M.lp(np.concatenate([x, np.zeros((int(.35 * SR), 2), np.float32)]) + sum(np.concatenate([np.zeros((int(d * SR), 2), np.float32), x, np.zeros((int((.35 - d) * SR) + 1, 2), np.float32)])[:len(x) + int(.35 * SR)] * g for d, g in ((.013, .35), (.029, .25), (.047, .18), (.083, .12), (.13, .07))), 5200)
    at(room(C1), -13.25, .55); at(room(C2), -12.45, .60); at(room(C3), -8.78, .42)
    at(paper[int(.2 * SR):int(.75 * SR)], -11.95, .55); at(M.cloth(.4), -11.5, .12); at(paper[int(.55 * SR):int(1.0 * SR)], -10.55, .50); at(M.lp(M.slap(28), 2400), -10, .42); at(M.boom(.2, 92), -10, .28); at(M.cloth(.3), -9.9, .14)
    for r, g in ((-8.60, .30), (-8.32, .34), (-8.17, .5)): at(click(3400, .05), r, g); at(hp(M.noise(.07, 2500, 9000), 2500) * np.exp(-T_(.07) * 40)[:, None], r, g * .6)
    a = abs(fx); return np.where(a < .7, fx, np.sign(fx) * (.7 + .28 * np.tanh((a - .7) / .5))).astype(np.float32)
if __name__ == '__main__':
    fo, song, out = sys.argv[1:4]; a, b = (float(x) for x in (sys.argv[4:6] or (0, 47.577))); s = M.rd(song); D = min(len(s) / SR, max(b, 12.2)); fx = sounds(fo, D); s = np.resize(s, (len(fx), 2)) if len(s) < len(fx) else s[:len(fx)]; i, j = int(a * SR), int(b * SR)
    if os.environ.get('SFX'): M.save(os.environ['SFX'], fx[i:j])
    x = M.master((s + fx)[i:j] * float(os.environ.get('GAIN', 1)), min(.96, abs((s + fx)[i:j]).max())); k = min(len(x) // 4, 2400); x[-k:] *= np.linspace(1, 0, k)[:, None]; M.save(out, x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for u, v, n in ((0, .5, 'phone'), (.5, .96, 'ride'), (.96, 1.5, 'slide'), (1.5, 2.1, 'crash'), (2.1, 2.9, 'reach'), (3.3, 5.35, 'chat'), (5.4, 6.1, 'cough'), (6.1, 7.6, 'money'), (7.6, 8.08, 'lamp'), (8.1, 12.1, 'mirror')):
        if u >= a and v <= b: p, q = int(u * SR), int(v * SR); print('%-7s song %.1f dB, sounds %.1f dB, peak %.2f' % (n, db(s[p:q]), db(fx[p:q]), abs(fx[p:q]).max()))
