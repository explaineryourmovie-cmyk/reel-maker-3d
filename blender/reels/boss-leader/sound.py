"""Sound of BOSS vs LEADER: song C (starts at 90.1 s), our king's old scream, recorded CC0 sounds (packages as in reels/advance/sfx_real.py).
    python3 sound.py <song.mp3> <folder with king_P1.mp3> <folder with the unpacked npm packages> <out.wav>"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../advance'))
import numpy as np
import song_one as O
SR = O.SR; BT = 8.585 / 16; rn = np.random.default_rng(4); DROP = 13.0; END = 43.666; S0 = 90.1
B = lambda k: DROP + k * BT
def lp(x, f): X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6)[:, None], len(x), axis=0).astype(np.float32)
def hp(x, f): X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / np.maximum(q, 1)) ** 6)[:, None], len(x), axis=0).astype(np.float32)
def main(song, vo, packs, out):
    G = packs + '/game-sound-effects/package/public/sounds/'; N_ = packs + '/_nice2dev_assets-audio/package/files/'; C = packs + '/media-cut-workbench-sounds-sfx/package/audio/'; mem = {}
    A = {'og': G + 'opengameart/', 'fs': G + 'freesound/', 'fo': N_ + 'sfx/foley/', 'im': N_ + 'sfx/impact/', 'dr': N_ + 'drums/acoustic/', 'ho': N_ + 'instruments/french-horn/', 'cu': C, 'st': N_ + 'sfx/footsteps/', 'el': os.path.join(vo, '../../boss-leader/audio/eleven/')}
    def raw(n):
        if n not in mem: a, b = n.split(':'); x = O.load(A[a] + b + ('.wav' if a == 'cu' else '.mp3')); mem[n] = x / max(1e-4, abs(x).max())
        return mem[n]
    def s(n, rate=1., a=0., b=None, low=None, high=None, fo=.03):
        x = raw(n)[int(a * SR):None if b is None else int(b * SR)]
        if rate != 1: q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1).astype(np.float32)
        x = x.copy(); x = lp(x, low) if low else x; x = hp(x, high) if high else x; m = min(len(x), int(fo * SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]; m = min(len(x), 96); x[:m] *= np.linspace(0, 1, m)[:, None]; return x / max(1e-4, abs(x).max())
    y = O.load(song)[int(S0 * SR):int((S0 + END) * SR)]; N = len(y); R = np.arange(N) / SR; g = np.interp(R, [0, .05, 11.80, 11.86, 12.985, 12.99, B(17) - .01, B(17) + .05, 29.03, 29.04, B(42) - .01, B(42) + .06, END], [0, 1, 1, 0, 0, 1.18, 1.18, 0, 0, 1.25, 1.25, 0, 0]); song_ = y * g[:, None]; voice = np.zeros((N, 2), np.float32)
    v = O.load(vo + '/king_P1.mp3')[:int(4.75 * SR)]; i = int(26.35 * SR); q = v[int(2.0 * SR):]; voice[i:i + len(q)] += q * 2.5; i = int(11.93 * SR); q = v[:int(1.12 * SR)]; voice[i:i + len(q)] += q * 3.4      # quiet "Advance." before the drop, "I SAID ADVANCE, GOD DAMMIT!" after the fall
    def say(n, t, v, a=0., b=None, low=0., clean=False, rate=1., lift=False):      # a line from ElevenLabs; its first loud moment lands on t; low = how much of an octave below is mixed under it
        x = s('el:' + n, rate, a, b, high=70, fo=.06); e = abs(x).max(1); x = x[max(0, int(np.argmax(e > .25)) - int(.02 * SR)):]
        if lift: x = x + lp(x, 260) * .5; x = x / abs(x).max(); x = np.tanh(x * 1.9) / np.tanh(1.9)      # chest and body, close to the ear
        if low: d = s_pitch(x); m = min(len(d), len(x)); x = x.copy(); x[:m] += lp(d[:m], 900) * low
        w = np.zeros((len(x) + int(.5 * SR), 2), np.float32); w[:len(x)] = x
        for d_, g_ in ((.031, .22), (.057, .16), (.093, .12), (.15, .08), (.24, .05)): k_ = int(d_ * SR); w[k_:k_ + len(x)] += x * g_      # the place answers
        w = w / max(1e-4, abs(w).max()); w = (w * .95 if clean else np.tanh(w * 1.6)) * v; i = int(t * SR); w = w[:N - i]; voice[i:i + len(w)] += w
    def s_pitch(x, f=.72):      # the same words, same length, lower: short overlapping grains played slower
        L_ = int(.06 * SR); h = L_ // 2; o = np.zeros_like(x); w_ = np.hanning(L_)[:, None].astype(np.float32); pos = np.arange(L_) * f
        for i in range(0, len(x) - L_, h): g_ = x[i:i + L_]; o[i:i + L_] += np.stack([np.interp(pos, np.arange(L_), g_[:, c]) for c in (0, 1)], -1) * w_
        return o.astype(np.float32)
    go = os.environ.get('GO', '3'); n_, a_, b_, r_ = {'1': ('boss_go_iwon_1', 0, .95, .94), '2': ('boss_go_iwon_2', 0, .95, .94), '3': ('boss_go_A', 2.96, None, .87)}[go]; say(n_, B(-22) - .01, 2.1, a_, b_, clean=True, rate=r_, lift=True)      # cut out of a whole spoken line; deeper only by playing it slower, never by grains: those sound like a robot
    say('foe_attack_1', B(-11) + .08, 1.55, 2.45, 3.85, low=.5)
    say('boy_nooo', B(39.25), 1.4)
    say('boss_go_iwon_2', 38.12, .95, 2.45, 3.5, low=.35)
    low = lp(y, 1500) * np.interp(R, [0, 37.3, 39.0, 43.0, END], [0, 0, .42, .42, .25])[:, None]; song_ = song_ + low      # never silent at the end: the song goes on far away, behind the rain
    fx = np.zeros((N, 2), np.float32); dk = np.ones(N)
    def at(x, t, v=1., p=0.):
        i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; fx[i:i + len(x)] += x * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32) * v
    def peak(x, t, v=1., p=0.): at(x, t - np.argmax(abs(x).max(1)) / SR, v, p)      # the loudest moment of the recording on the picture's contact
    def duck(t, v): i = int(t * SR); dk[i:] = np.minimum(dk[i:], 1 - v * np.exp(-((R[i:] - t) / .13) ** 2))
    pick = lambda n, k: '%s-%d' % (n, 1 + int(rn.integers(k)))
    flesh = lambda t, v=1., p=0.: (peak(s('og:chop_food-1', .8), t, v, p), peak(s(pick('im:punch-heavy', 5), .85), t, v * .9, p), at(s('og:chop_food-3', .7), t + .03, v * .5, p))
    steel = lambda t, v=1., p=0., r=1.: (peak(s('fo:sword-%d' % rn.integers(1, 12), r), t, v, p), peak(s(pick('fo:sword-metal', 7), r * .95), t, v * .7, p))
    wood = lambda t, v=1., p=0.: (peak(s('og:wood_chop-%d' % rn.integers(2, 6), .9), t, v, p), peak(s(pick('im:plank-medium', 5), .8), t, v * .6, p))
    body = lambda t, v=1., p=0.: (peak(s('fo:drop-leather', .8), t, v, p), peak(s('cu:019-hit-low', .9, low=900), t, v * .8, p), at(s(pick('fo:cloth', 4), .85), t - .10, v * .45, p))      # leather, weight, cloth
    weight = lambda t, v=1.: (peak(s('dr:41', .72, low=260), t, v), peak(s('dr:36', .8, low=300), t, v * .8))      # a real floor tom and bass drum, slowed down
    step = lambda t, v=1., p=0., r=.85: (peak(s('cu:%s' % ('019-hit-low', '020-hit-low')[int(rn.integers(2))], r, low=700), t, v, p), peak(s('st:grass-%d' % rn.integers(1, 6), r), t, v * .5, p))
    sw = lambda t, v=1., p=0., n='og:whoosh-4', r=1.: peak(s(n, r), t, v, p)
    arrow = lambda t, v=1., p=0.: (peak(s('cu:%s' % ('001-whoosh-fast', '003-whoosh-fast')[int(rn.integers(2))], 1.15), t - .07, v * .55, p), peak(s('og:wood_chop-5', 1.1), t, v, p), peak(s('cu:021-hit-low', 1.2), t, v * .5, p))
    def hero(t, v=.6): duck(t, v)
    def bed(n, t0, t1, v, fi=1., fo=1., **k):
        x = s(n, **k); c = int(.4 * SR); w = np.linspace(0, 1, c)[:, None] ** .5; m = int((t1 - t0) * SR); o = np.zeros((m + len(x), 2), np.float32); i = 0
        while i < m: y = x.copy(); y[:c] *= w if i else 1; y[-c:] *= w[::-1]; o[i:i + len(y)] += y; i += len(x) - c
        o = o[:m]; q = np.arange(m) / SR; at(o * np.minimum(1, np.minimum(q / fi, (m / SR - q) / fo))[:, None], t0, v)
    # 0 the boss (two beats shorter than the first cut)
    at(s('fo:cloth-2', .8), .05, .3, .2); peak(s('fo:helmet-set-down-1', 1.2), .25, .35, .3); sw(B(-22) - .08, .5, 0, 'og:whoosh-3', 1.1); weight(B(-22), 1.1); hero(B(-22), .4)
    at(s('fo:cloth-3', .7), 1.61, .6, .3); at(s('fo:sword-slide-1', .8), 1.83, .35, .3)
    for q in range(3): step(2.05 + q * .36, .55 + .1 * q, .3, .8); at(s(pick('im:plate-light', 5), .8), 2.06 + q * .36, .2, .3)
    peak(s('el:sfx_stone_slam', .8), B(-22), 1.3); peak(s('cu:033-explosion', .55, low=500), B(-22), 1.2); weight(B(-22), 1.6); at(s('ho:33', .8, b=1.3, fo=.6), B(-22), .45)      # his word falls like a stone
    # 2.8 the field
    bed('og:rain-2', 2.8, N / SR, .15, .1, .6, low=7000); bed('og:wind-4', 2.8, N / SR, .15, .2, .8); bed('og:crowd-1', 2.8, 8.1, .035, .3, .4, rate=.75, low=900); at(s('cu:146-thunder', .7), 2.9, .28)
    for q in range(6): step(B(q - 18), .75 - .05 * abs(q - 2), .15 * (-1) ** q, .68); weight(B(q - 18), .28); at(s(pick('im:plate-light', 5), .8), B(q - 18) + .02, .2)      # heavy, on the beat
    for q in range(4): at(s('fo:handle-small-leather', 1.1), 3.3 + .36 * q, .12, .6 * (-1) ** q)
    for q in range(8): at(s('im:plate-light-2', 1.25), 5.1 + .11 * q, .05, .3)      # the boy shakes
    at(s('og:breath-1', 1.2, high=350), 5.2, .35, .2); at(s('og:breath-1', 1.25, high=350), 5.65, .3, .2); body(B(-13) + .1, .5); at(s('og:breath-3', .95, .1, .75, high=250), 6.4, .35)
    # 7.07 their commander lifts the blade and lets it fall
    weight(B(-11), 1.5); at(s('ho:33', .75, b=1.3, fo=.5), B(-11), .5); at(s('cu:146-thunder', .8), B(-11) - .02, .6); bed('og:crowd-1', B(-11), B(-9), .16, .1, .1, rate=.65, low=1400); at(s('fo:sword-slide-1', .7), B(-10.7), .6, .2); weight(B(-10), .8)
    sw(B(-9.3), 1.1, 0, 'og:whoosh-4', .8); at(s('im:plate-light-2', .7), B(-9.4), .4)
    # 8 the arrows
    for q in range(26): at(s('fo:cloth-%d' % (1 + q % 4), 1.5, high=500), 8.05 + .012 * q, .13, rn.uniform(-.8, .8))
    for q in range(20): peak(s('cu:%s' % ('001-whoosh-fast', '003-whoosh-fast', '008-swish')[q % 3], rn.uniform(.8, 1.3)), 8.35 + .045 * q, .05 + .012 * q, rn.uniform(-.8, .8))
    for h, v in zip((-7, -6, -5.5, -5, -4, -3.5, -3), (1, .9, .7, .9, .9, .7, .8)): arrow(B(h), .9 * v, .1); wood(B(h), .7 * v); weight(B(h), .5 * v)
    for q in range(34): t = B(-7) + rn.uniform(-.1, 2.5); peak(s('og:wood_chop-%d' % rn.integers(2, 6), rn.uniform(.8, 1.2), low=2400), t, rn.uniform(.08, .2), rn.uniform(-.9, .9)); peak(s('cu:003-whoosh-fast', 1.3), t - .08, .08, rn.uniform(-.9, .9))
    for h in (-6, -4, -3): flesh(B(h) + .01, .35, .5); body(B(h) + .6, .5, .5)
    t = B(-2.15); arrow(t, 1.6); wood(t, 1.5); weight(t, 1.6); peak(s('fo:hit-helmet-1', .6), t, .5)      # the last one. then nothing
    at(s('fo:belt-handle-1', .8), 12.05, .4)
    # 13 the drop
    at(s('cu:146-thunder', 1.05), 12.98, 1.0); peak(s('cu:033-explosion', .8, low=1200), 13.0, .8); weight(13., 2.); at(s('ho:33', 1., b=1.5, fo=.6), 13., .45); at(s('ho:39', 1., b=1.5, fo=.6), 13., .3)
    for k in range(6): step(B(k * .5), .9, .1 * (-1) ** k, .8)
    bed('og:crowd-1', B(1), B(17), .30, .05, .05, rate=.82, low=3200); at(s('ho:33', 1., b=1.5, fo=.6), B(1), .4); weight(B(1), 1.2)
    for k in np.arange(1, 16.8, .25): step(B(k) + rn.uniform(-.04, .04), .17, rn.uniform(-.9, .9), 1.)
    for k in np.arange(2, 3.5, .5): step(B(k), .6, 0, .8)
    sw(B(3.3), .8, 0, 'og:whoosh-4', .9); sw(B(4.9), .9, 0, 'og:whoosh-1', 1.2)
    for k, f in ((5, flesh), (6, flesh), (7, wood), (9, flesh), (10, steel), (11, flesh), (12, wood), (13, flesh), (14, flesh), (15, flesh)): t = B(k); k not in (10,) and sw(t - .1, .8, 0, 'og:whoosh-1', 1.3); f(t, 1.3); steel(t, .8); weight(t, 1.6); hero(t, .5); body(t + .62, .7, .4)
    for q in range(40): (steel, wood, steel, body)[q % 4](B(4.5) + rn.uniform(0, 12) * BT, rn.uniform(.08, .18), rn.uniform(-.9, .9))
    body(B(13) + .17, 1.6); weight(B(13) + .17, 1.6); sw(B(14.75), .9, 0, 'og:whoosh-4', 1.2); [body(B(15) + .5 + .06 * q, .6, .5 * (-1) ** q) for q in range(4)]
    # 22.1 the arrow: everything dies
    for t, v in ((B(17), 1.7), (B(17.5), 1.5), (B(17.75), 1.3)): arrow(t, v); flesh(t, v * .9); weight(t, v)
    for q in range(14): arrow(B(17) + rn.uniform(-.05, 1.0), rn.uniform(.15, .35), rn.uniform(-.9, .9))
    t = B(18); sw(t - .09, 1.5, 0, 'og:whoosh-4', .7); peak(s('cu:033-explosion', .8, low=1500), t, 1.5); wood(t, 2.); flesh(t, 1.8); steel(t, 1., 0, .7); weight(t, 2.6); arrow(t, 1.6); at(s('og:wind-4', 1., b=1.0, fo=.3), t + .1, .5); at(s('fo:cloth-4', .6), t + .25, .6)      # the giant one; then only air
    at(s('og:breath-1', .8, high=250), t + .12, .8); peak(s('im:plank-medium-2', .6), t + .95, .8, .5)
    t = B(20); weight(t, 2.8); body(t, 2.2); peak(s('cu:033-explosion', .6, low=500), t, 1.1); peak(s('fo:hit-helmet-3', .6, low=1500), t + .02, .7); at(s('im:plate-light-2', .6), t + .1, .5); at(s('cu:020-hit-low', .7, low=700), t + .22, .7)
    t = B(20) + .17; steel(t, .9, .3, .7); wood(t, .8, .3); weight(t, .7)      # his sword sticks in the mud
    at(s('og:breath-3', .68, .1, .75, high=200), 24.22, 1.); at(s('fo:handle-small-leather', .6), 24.5, .6); at(s('fo:cloth-4', .7), 24.55, .5)
    t = 24.98; flesh(t, 1.5); peak(s('im:plank-medium-2', .8), t, 1.1); weight(t, .9); at(s('og:breath-1', .75, high=250), t + .04, 1.); wood(t + .66, .35, .5)      # he tears the big arrow out
    at(s('fo:handle-small-leather', .55), 25.22, .7); body(25.36, 1.); at(s('im:plate-light-2', .6), 25.38, .4)
    for t, v in ((25.55, .6), (25.9, .5)): at(s('og:breath-3', .72, 1.28, 1.8, high=200), t, v)
    at(s('fo:sword-slide-3', .5), 25.85, .5); step(26.08, .9, 0, .7); step(26.34, .9, 0, .7); sw(27.18, .8); at(s('cu:146-thunder', .8, b=1.6, fo=.8), 26.42, .5)
    for t, v in ((26.45, .8), (27.20, 1.5), (27.79, 1.1), (28.07, 1.5)): weight(t, 1.5 * v); peak(s('cu:033-explosion', .7, low=800), t, .8 * v); at(s('im:plank-medium-3', .5), t + .02, .35 * v)      # a word of stone slams into the sky
    bed('og:crowd-1', 27.3, 29.05, .30, .5, .02, rate=.8, low=2600)
    t = 28.86; peak(s('cu:033-explosion', .9, low=2400), t + .02, 1.); [wood(t + .02 * q, .3, rn.uniform(-.8, .8)) for q in range(8)]      # they burst
    for q in range(5): steel(28.02 + .05 * q, .14, rn.uniform(-.8, .8), .9)
    # 29 all of them
    t = 29.05; weight(t, 2.); at(s('ho:33', 1., b=1.5, fo=.7), t, .5); at(s('ho:43', 1., b=1.5, fo=.7), t, .35); at(s('cu:146-thunder', .85), t - .05, .8); bed('og:crowd-1', t, B(42) - .02, .48, .04, .02, rate=.85, low=3800)
    for k in np.arange(0, 12, .125): step(t + k * BT, .22, rn.uniform(-.9, .9), 1.)
    for k, f in ((35, wood), (36, flesh), (37, steel), (38, flesh)): t = B(k); sw(t - .1, .8); f(t, 1.4); steel(t, 1.); weight(t, 1.5); hero(t, .5)
    peak(s('cu:033-explosion', .75, low=900), B(35), 1.3); at(s('cu:146-thunder', 1.05), B(35) - .02, 1.); weight(B(35), 1.5); at(s('ho:39', 1., b=1.5, fo=.7), B(35), .45)
    for q in range(60): (steel, wood, steel, body)[q % 4](B(35) + rn.uniform(0, 6.4) * BT, rn.uniform(.15, .35), rn.uniform(-.9, .9))
    sw(B(32) + .05, .6, 0, 'og:whoosh-3', .7); at(s('ho:33', 1., b=1.5, fo=.7), B(32), .5); weight(B(32), 1.6); weight(B(33), 1.2)      # from the sky
    for k in np.arange(30, 35, .5): weight(B(k), .55)      # the whole army steps on the beat
    # 33.9 the boy
    at(s('ho:33', .8, b=1.2, fo=.5), B(38.05), .5); [(step(B(k), 1.1, .5, .6), weight(B(k), .7), at(s('im:plate-light-2', .65), B(k) + .02, .3, .5)) for k in (38.5, 39)]; at(s('fo:sword-slide-1', .7), B(38.6), .8, .4); [step(B(39.2) + .13 * q, .5, -.3, 1.2) for q in range(3)]; sw(B(39.9), 1.2, .2, 'og:whoosh-4', .8)
    t = B(40); flesh(t, 2.2); wood(t, 1.6); steel(t, 1., 0, .8); weight(t, 2.4); hero(t, .7); at(s('og:breath-1', 1.25, high=350), t + .06, .9); body(t + .55, .8, -.4); peak(s('fo:hit-helmet-1', .9), t + .50, .6, -.5)
    sw(B(41.5), 1.3, 0, 'og:whoosh-4', .65); at(s('im:plate-light-2', .7), B(41.3), .5); [step(B(41) + .13 * q, .7, -.3, .8) for q in range(3)]; sw(B(41.93), 1.2, 0, 'og:whoosh-1', 1.2)
    t = B(42); flesh(t, 2.6); steel(t, 1.6, 0, .8); steel(t + .01, 1.2, 0, 1.25); weight(t, 2.8); peak(s('cu:033-explosion', .7, low=700), t, 1.4); at(s('fo:sword-slide-3', .5), t + .05, .9, .3); at(s('og:wind-4', .6, b=1.1, fo=.4), t + .1, .55)      # the song dies with him
    t = B(42) + .84; peak(s('fo:hit-helmet-1', .55), t, 1.6); peak(s('fo:hit-helmet-3', .5), t + .01, 1.2); weight(t, 1.8); body(t + .10, 1.4)
    at(s('fo:cloth-2', .6), B(44), .7); sw(B(44.85), .9, 0, 'og:whoosh-1', .9); t = B(45); wood(t, 1.8); weight(t, 2.6); peak(s('cu:020-hit-low', .6, low=500), t, 1.4); body(t, 1.); at(s('ho:33', .8, b=1.5, fo=.9), t, .55); at(s('fo:cloth-4', .6), t + .1, .8); at(s('fo:cloth-1', .55), t + .4, .4); [steel(t + .08 + .03 * q, .14, rn.uniform(-.8, .8), .9) for q in range(6)]      # the flag
    for q, v in ((5, .5), (7, .35), (9, .5), (11, .35), (13, .55), (15, .5), ((27.2 - DROP) / BT, .35), ((28.07 - DROP) / BT, .6), (37, .5), (40, .9), (45, .6)): at(s('cu:146-thunder', rn.uniform(.85, 1.15), b=1.6, fo=.8), B(q) - .01, v, rn.uniform(-.4, .4))      # the lightning of film.py, BOLTS
    # 37.8 silence
    E0 = B(46.25); C0 = E0 + 2.1
    bed('og:rain-2', B(45), N / SR, .42, 1.2, .5, low=9000); at(s('cu:146-thunder', .7), 38.42, .35); at(s('cu:146-thunder', .75), 40.8, .5); at(s('cu:146-thunder', .65), 42.4, .45)
    for q in range(3): step(E0 + .60 + q * .67, .65, -.1, .66); at(s('im:plate-light-2', .75), E0 + .62 + q * .67, .18)
    at(s('fo:cloth-2', .8), E0 + .25, .35, .4); at(s('og:thunder-1', .8), E0 + .2, .35)
    at(s('fo:cloth-3', .6), C0 + .10, .6); body(C0 + .80, .8); at(s('fo:cloth-1', .6), C0 + 1.25, .8); at(s('og:breath-3', .68, .1, .75, high=200), C0 + 1.9, .6)
    for q in range(16): body(C0 + 1.85 + .085 * q, .12 + .014 * q, rn.uniform(-.9, .9))
    # the big ones, made for this film
    at(s('el:sfx_arrow_volley', 1., .9, 3.9, fo=.4), 7.95, .55); at(s('el:sfx_army_roar', .9, .6, 2.9, fo=.5), B(-10.6), .34)
    at(s('el:sfx_lightning', 1., 0, 2.6, fo=1.2), 12.985, .8); at(s('el:sfx_army_roar', 1.05, 1.0, 5.0, fo=.3), B(.9), .42); at(s('el:sfx_armies_crash', 1.1, .4, 8.1, fo=.2), B(4.8), .34)
    peak(s('el:sfx_giant_arrow', .9), B(18), 1.6); peak(s('el:sfx_body_slam_mud', .8), B(20), 1.5)
    for t, v, r_ in ((26.45, .8, 1.1), (27.20, 1.5, .8), (27.79, 1.1, 1.), (28.07, 1.5, .75)): peak(s('el:sfx_stone_slam', r_), t, v * .8)
    at(s('el:sfx_stone_burst', 1., 0, 1.6, fo=.9), 28.86, .95); at(s('el:sfx_lightning', .9, 0, 1.6, fo=.8), 27.18, .45)
    at(s('el:sfx_army_roar', 1., 1.0, 7.5, fo=.6), 28.95, .62); at(s('el:sfx_lightning', 1.1, 0, 2., fo=1.), 29.03, .6)
    at(s('el:sfx_armies_crash', 1., .42, 5.2, fo=.3), B(35) - .02, .8); peak(s('el:sfx_head_cut', .9), B(42), 1.7); at(s('el:sfx_lightning', .8, 0, 2.2, fo=1.4), B(45), .5)
    for k in (5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 17, 35, 37, 38, 40, 42): t = B(k) - .016; L_ = .22 if k in (35, 42) else .11; gp = np.interp(R, [t - L_ - .012, t - L_, t - .004, t], [1, .10, .10, 1]); dk *= gp; fx *= (.35 + .65 * gp)[:, None]      # a breath without music before every blow, so each one lands on its beat
    for a, b in ((B(-22) - .02, 1.85), (7.15, 8.45), (B(39.2), B(40) - .05), (38.05, 39.2)): dv = np.interp(R, [a - .05, a, b, b + .25], [1, .45, .45, 1]); dk *= dv; fx *= (.45 + .55 * dv)[:, None]      # make room for a voice
    rm = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)
    print('voice over the rest, dB:', ['%.1f:%.0f' % (a, rm(voice * .8, a, b) - rm(song_ * .72 * dk[:, None] + fx * .55, a, b)) for a, b in ((1.2, 1.7), (7.2, 8.2), (B(39.3), B(40)), (38.15, 39.1), (12.0, 12.9), (26.4, 28.9))])
    mix = song_ * .72 * dk[:, None] + voice * .80 + fx * .55; mix = np.tanh(mix * 1.05) * .97; mix[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True)
    d = lambda a, b: 20 * np.log10(np.sqrt((mix[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6); print(' '.join('%d:%.0f' % (t, d(t, t + 1)) for t in range(43)))
if __name__ == '__main__': main(*sys.argv[1:5])
