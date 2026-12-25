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
PARTS = (('sfx_open', -24), ('sfx_grind', 2), ('sfx_pay', 31), ('sfx_home', 44))   # which file makes the sounds, from which beat
def sounds(folder, dur):
    N = int(round(dur * SR)); t = np.arange(N) / SR; R = timing.beat(t); fx = np.zeros((N, 2), np.float32); rd = lambda n: M.rd(folder + '/' + n + '.wav')
    def add(x, s, g):
        i = int(s * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * g
    at = lambda x, r, g: add(x, at_(r), g)
    imp, paper, splash = M.onset(rd('impact')), rd('paper_rustle'), M.onset(rd('splash')); rain = np.resize(M.onset(rd('rain_loop')), (N, 2)); cough = rd('cough_woman_cc0_freesound87412')
    laugh = rd('kid_laugh_cc0_freesound164243'); clink = M.onset(rd('glass_clink'))
    # ---- every part brings its own sounds: part(...) names what it needs: X or G = this module, at, add, fx, t, R, imp, paper, splash, rain, door
    for n, first in PARTS:
        if dur > at_(first) and os.path.exists(HERE + '/' + n + '.py'):
            m = importlib.import_module(n); have = dict(X=dict(globals(), fo=folder), G=dict(globals(), fo=folder), at=at, add=add, fx=fx, t=t, R=R, imp=imp, paper=paper, splash=splash, rain=rain, door=M.onset(rd('door'))); m.part(*(have[k] for k in inspect.signature(m.part).parameters)); hasattr(m, 'chat') and m.chat(fx)
    a = abs(fx); return np.where(a < .7, fx, np.sign(fx) * (.7 + .28 * np.tanh((a - .7) / .5))).astype(np.float32)
if __name__ == '__main__':
    fo, song, out = sys.argv[1:4]; a, b = (float(x) for x in (sys.argv[4:6] or (0, 47.577))); s = M.rd(song); D = min(len(s) / SR, max(b, 13.2)); fx = sounds(fo, D); s = np.resize(s, (len(fx), 2)) if len(s) < len(fx) else s[:len(fx)]; i, j = int(a * SR), int(b * SR); v_, d_ = np.ones(len(s)), np.zeros(len(s)); R_ = timing.beat(np.arange(len(s)) / SR)
    for n, _ in PARTS:   # a part may also shape the song: song(R) = (volume, dull share)
        m = importlib.import_module(n) if os.path.exists(HERE + '/' + n + '.py') else None
        if hasattr(m, 'song'): q = m.song(R_); v_, d_ = v_ * q[0], np.maximum(d_, q[1])
    v_, d_ = v_[:, None], d_[:, None]; s = ((s * (1 - d_) + M.lp(s, 900) * .9 * d_) * v_).astype(np.float32)
    if os.environ.get('SFX'): M.save(os.environ['SFX'], fx[i:j])
    x = M.master((s + fx)[i:j] * float(os.environ.get('GAIN', 1)), min(.96, abs((s + fx)[i:j]).max())); k = min(len(x) // 4, 2400); x[-k:] *= np.linspace(1, 0, k)[:, None]; M.save(out, x); db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6)
    for u, v, n in ((0, .5, 'sparks'), (.5, 1.9, 'flame'), (1.95, 2.8, 'buzz'), (2.96, 5.0, 'chat'), (5.39, 6.4, 'cough'), (6.4, 6.9, 'money'), (6.9, 7.5, 'PAID'), (8.0, 8.4, 'crushed'), (8.4, 11.5, 'wipes'), (11.5, 12.1, 'the boy'), (12.13, 13.1, 'BURST'), (13.1, 20, 'grind 1'), (20, 27.8, 'grind 2'), (27.8, 34.3, 'pay'), (34.4, 37.3, 'gutter'), (37.4, 42, 'home 1'), (42, 47.5, 'home 2')):
        if u >= a and v <= b: p, q = int(u * SR), int(v * SR); print('%-7s song %.1f dB, sounds %.1f dB, peak %.2f' % (n, db(s[p:q]), db(fx[p:q]), abs(fx[p:q]).max()))
