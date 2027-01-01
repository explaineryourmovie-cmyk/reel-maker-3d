"""Every sound of ADVANCE from RECORDINGS (CC0), nothing made by code. Song and voices come from song_one.py.
    python3 sfx_real.py <song> <folder with the voices> <folder with the unpacked npm packages> <out.wav>
Packages (registry.npmjs.org, all CC0 sounds): game-sound-effects 0.2.6, @nice2dev/assets-audio 1.1.0, media-cut-workbench-sounds-sfx 0.1.0.
Left out because their spectrum is clean sine waves, so made by a machine: weapons/arrow-hit, weapons/bow-release, ambience/rain and wind of nice2dev."""
import os, subprocess, sys
import numpy as np
import song_one as O
SR = O.SR; BT = O.BT; rn = np.random.default_rng(4)
B = lambda k: .07 + .5385 * k if k < 28 else O.DROP + (k - 28) * BT      # the approved hook keeps its beats, from the drop on the song's own
SETS = {}
def lp(x, f): X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6)[:, None], len(x), axis=0).astype(np.float32)
def hp(x, f): X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / np.maximum(q, 1)) ** 6)[:, None], len(x), axis=0).astype(np.float32)
def main(song, vo, packs, out):
    G = packs + '/game-sound-effects/package/public/sounds/'; N_ = packs + '/_nice2dev_assets-audio/package/files/'; C = packs + '/media-cut-workbench-sounds-sfx/package/audio/'; mem = {}
    A = {'og': G + 'opengameart/', 'fs': G + 'freesound/', 'fo': N_ + 'sfx/foley/', 'im': N_ + 'sfx/impact/', 'dr': N_ + 'drums/acoustic/', 'ho': N_ + 'instruments/french-horn/', 'cu': C, 'st': N_ + 'sfx/footsteps/'}
    def raw(n):
        if n not in mem: a, b = n.split(':'); x = O.load(A[a] + b + ('.wav' if a == 'cu' else '.mp3')); mem[n] = x / max(1e-4, abs(x).max())
        return mem[n]
    def s(n, rate=1., a=0., b=None, low=None, high=None, fo=.03):
        x = raw(n)[int(a * SR):None if b is None else int(b * SR)]
        if rate != 1: q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1).astype(np.float32)
        x = x.copy(); x = lp(x, low) if low else x; x = hp(x, high) if high else x; m = min(len(x), int(fo * SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]; m = min(len(x), 96); x[:m] *= np.linspace(0, 1, m)[:, None]; return x / max(1e-4, abs(x).max())
    song_, voice = O.build(song, vo); N = len(song_); R = np.arange(N) / SR; fx = np.zeros((N, 2), np.float32); dk = np.ones(N)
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
    # 0-15 the approved hook, contact for contact
    bed('og:wind-4', 0, B(28), .13, .1, .3); bed('og:crowd-1', 0, 5.2, .05, .3, .8, rate=.8, low=1500)
    peak(s('cu:001-whoosh-fast', 1.1), B(0) - .02, .5); peak(s('fo:hit-helmet-1', .95), B(0), .9); steel(B(0), .8); weight(B(0), .7); hero(B(0), .4)
    sw(B(1) + .2, .45, 0, 'og:whoosh-1', 1.2); peak(s('cu:021-hit-low', .8), B(2), .8); peak(s('fo:hit-helmet-3', .8), B(2), .4)
    at(s('fo:handle-small-leather', .9), B(3) - .1, .6); at(s('fo:handle-small-leather-2', .9), B(4) - .1, .6); at(s('fo:helmet-pickup-1'), B(4), .45)
    for k, p in ((4, .7), (5, -.75), (7, .6), (8, .4)): arrow(B(k), .55, p * .6)
    at(s('fo:sword-slide-1'), 2.6, .3); sw(B(6) - .12, .5, 0, 'cu:002-whoosh-fast'); steel(B(6), 1.); wood(B(6) + .01, .7); hero(B(6), .45); weight(B(8), .4)
    for q in range(8): step(3.72 + q * .29, .22 + .04 * min(q, 4), .25, 1.)
    sw(4.2, .3, 0, 'og:whoosh-3', 1.3); weight(B(11), .8)
    for k, p, v in ((13.6, -.2, .4), (14, 0, .5), (14.5, .5, .5), (15, .2, .6), (16, -.3, .5)): body(B(k), v * .8, p); at(s(pick('im:plate-light', 5), .9), B(k) + .02, v * .3, p)
    at(s('fo:handle-small-leather', .6), B(16), .4); arrow(B(17), 1., .3); flesh(B(17), .7, .3); hero(B(17), .5); body(B(18.3), .8, .2)
    for q in (.25, .72): at(s('fo:cloth-%d' % (1 + int(q * 3)), .85), 12.2 + q, .22)
    # 28 the drop: the charge. ONE event every second beat, each with room
    bed('og:crowd-1', B(28), B(35.2), .20, .05, .5, rate=.82, low=3200); at(s('ho:33', 1., b=1.5, fo=.6), B(28), .40); at(s('ho:39', 1., b=1.5, fo=.6), B(28), .25); weight(B(28), 1.3); at(s('cu:146-thunder', .9), B(28), .35)
    for k in np.arange(28, 33, .5): step(B(k), .34, rn.uniform(-.3, .3))
    for k in np.arange(28, 35, .25): step(B(k) + rn.uniform(-.04, .04), .10, rn.uniform(-.9, .9), 1.)
    body(B(29), .6, .4); wood(B(31), 1.2); weight(B(31), .5); hero(B(31)); sw(B(32) - .1, .8); flesh(B(32), 1.2); steel(B(32), .5); weight(B(32), .8); hero(B(32))
    sw(B(33) - .1, .7, 0, 'og:whoosh-1', 1.4); flesh(B(33), 1.3); steel(B(33), .6); weight(B(33), 1.1); hero(B(33)); step(B(33.5), .8, 0, .75); at(s('og:breath-3', .85, .1, .75, high=250), B(33.9), .6); peak(s('fo:hit-helmet-1', .6, low=1800), B(34.05), .35); body(B(34.05), .45)      # hit in the back; the sword goes into the mud, he stays on his feet
    # 35 the kid alone, their king points at him; the archers; 40 his father sees it and the war goes dull; 41.4 the race
    bed('og:crowd-1', B(34.8), B(40.4), .07, .4, .2, rate=.8, low=1500); bed('og:wind-4', B(34.9), B(43.9), .14, .4, .1); at(s('og:horse-1', .95), B(34.95), .32, .4); at(s('fo:sword-slide-1', .8), B(35.5), .55, .3); weight(B(36), .8); at(s('fo:cloth-2', .8), B(36.6), .22, -.4)
    for q in range(5): at(s(pick('fo:cloth', 4)), B(37.75) + .035 * q, .26, .2 + .1 * q); step(B(37.95) + .03 * q, .20, .2 + .1 * q, .9)
    for q in range(7): at(s('fo:handle-small-leather', .52 + .03 * q), B(38.25) + .10 * q, .22 + .03 * q, .7 - .15 * q)      # the bows creak, one after the other
    steel(B(39.95), .9); body(B(40.1), .4); at(s('og:breath-3', .8, 1.28, 1.8, high=250), B(40.45), .75); at(s('fo:cloth-3'), B(40.36), .45)
    weight(B(41.4), .6); [at(s('fo:cloth-%d' % (1 + q % 4), 1.4, high=600), B(41.36) + .012 * q, .16, rn.uniform(-.2, .8)) for q in range(6)]      # they let go
    for q in range(5): t = B(41.4) + .2 * (q + .5); step(t, .75 + .05 * q, .1 * (-1) ** q, .85); at(s(pick('im:plate-light', 5), .9), t + .02, .16)      # he runs, armour and all
    for q in range(22): peak(s('cu:%s' % ('001-whoosh-fast', '003-whoosh-fast', '008-swish')[q % 3], rn.uniform(.9, 1.35)), B(41.7) + q * .052, .07 + .010 * q, rn.uniform(-.8, .8))      # the arrows over his head, more and more
    at(s('og:breath-1', 1.15, high=350), B(43.2), .5); step(B(43.35), .5, 0, .8); step(B(43.7), .8, 0, .75)
    # 44 ONE blow, then almost nothing: his breath, his hand slides off, the helmet drops over the kid's eyes, one dull fall. No ringing ears, no heartbeat
    t = B(44); hero(t, .9); arrow(t, 1.5); flesh(t, 1.4); weight(t, 1.5)
    for q in range(12): peak(s('og:wood_chop-%d' % rn.integers(2, 6), rn.uniform(.8, 1.1), low=2600), t + rn.uniform(0, .07), .22, rn.uniform(-.9, .9))
    at(s('og:breath-3', .72, .1, .75, high=200), B(45.2), .60); at(s('og:breath-3', .68, 1.28, 1.8, high=200), B(46.5), .50); at(s('fo:handle-small-leather', .6), B(47.4), .38); peak(s('fo:helmet-set-down-1', .85), B(48.6), .55); body(B(49.45), 1.05); weight(B(49.45), .4)
    bed('og:rain-1', B(49.7), B(59.6), .10, 1.5, .4, low=5000)
    for k in (50.35, 50.8): at(s('fo:cloth-2', 1.), B(k) - .12, .50); at(s('im:plate-light-2', .8), B(k), .20)      # he shakes him: nothing
    at(s('og:breath-1', 1.15, high=350), B(51.05), .34)
    # their king on foot, he speaks; the kid and the crown
    for q, k in enumerate((51.8, 52.1, 52.4)): step(B(k), .55 + .08 * q, .5 - .1 * q, .75); at(s('fo:belt-handle-1', .9), B(k), .22, .4)
    weight(B(52.7), .7); at(s('fo:sword-slide-1', .75), B(52.75), .40, .3); weight(B(53.2), .9); at(s('fo:handle-small-leather-2', .8), B(54.9), .35); at(s('fo:helmet-set-down-1', .9), B(55.6), .40)
    for k, v in ((55.3, .28), (56.2, .32), (57.3, .30), (58.2, .24)): at(s('og:breath-1' if k < 57 else 'og:breath-2', 1.15, high=350), B(k), v)      # the kid's breath
    at(s('fo:helmet-pickup-3', .95), B(56.6), .42); at(s('fo:cloth-1', .9), B(58.4), .30); at(s('fo:helmet-pickup-2', 1.05), B(58.9), .35)
    # 60 HE SAID ADVANCE!: a few metres, 62 the armies meet, a blow on every beat
    t = B(60); weight(t, 1.4); at(s('ho:33', 1., b=1.5, fo=.7), t, .45); at(s('ho:43', 1., b=1.5, fo=.7), t, .30); at(s('cu:146-thunder', .85), t, .45); bed('og:rain-2', t, B(74), .13, .1, .02, low=7000); bed('og:crowd-1', t, B(67.6), .30, .05, .8, rate=.85, low=3500)
    for k in np.arange(60.5, 68, .25): step(B(k) + rn.uniform(-.03, .03), .20, rn.uniform(-.9, .9), 1.)
    at(s('fo:handle-small-leather', .55), B(61.42), .95); at(s('fo:sword-slide-3', .5), B(61.55), .45); weight(B(61.6), .9); hero(B(61.35), .5)      # his fingers close
    for k, f, p in ((62, steel, -.2), (63, wood, .3), (64, flesh, .4)): sw(B(k) - .1, .5, p); f(B(k), 1.2, p); weight(B(k), .7); hero(B(k), .5)
    for q in range(22): (steel, wood, steel, body)[q % 4](B(62) + rn.uniform(0, 3.4) * BT, rn.uniform(.12, .30), rn.uniform(-.9, .9))
    sw(B(66) - .12, .9, 0, 'og:whoosh-1', 1.3); wood(B(66), 1.3); peak(s('im:plate-heavy-3', .75), B(66), 1.); weight(B(66), 1.3); hero(B(66), .7); body(B(66.8), 1.1, -.3)
    at(s('fo:handle-small-leather', .7), B(67.25), .5); at(s('fo:sword-slide-1', .55), B(67.5), .55); at(s('og:breath-3', .75, .1, .75, high=200), B(67.75), .8); at(s('fo:sword-slide-3', .5), B(68.38), .75); body(B(68.45), .6); at(s('fo:sword-slide-2', .5), B(68.8), .6); step(B(69.35), .8, 0, .75)      # he grinds himself up on his sword, slips once, stands
    t = B(70); sw(t - .1, .8); steel(t, 1.5, 0, .88); steel(t + .012, 1., .2, 1.05); at(s('fo:sword-slide-2', .8), t + .10, .6); weight(t, 1.2); hero(t, .8)      # the clang
    # 74 the cut: step, swing, contact, silence
    step(B(72.6), .7, 0, .75); at(s('fo:cloth-4', .8), B(73.1), .45); sw(B(74) - .06, 1.1, 0, 'og:whoosh-1', 1.); t = B(74); flesh(t, 1.6); steel(t, .8, 0, .9); weight(t, 1.7); body(B(75.45), .9, .3)
    # 76 the end: rain, his knees, the kid, the army on its knees
    bed('og:rain-2', B(75.3), N / SR, .13, 1.2, .5, low=5500); bed('og:wind-4', B(75.3), N / SR, .16, 1.5, .4)
    body(B(79.5), 1.1); at(s('og:breath-3', .7, .1, .75, high=200), B(80.3), .45); at(s('fo:helmet-pickup-4', .95), B(81), .35); at(s('fo:cloth-2', .75), B(85.4), .45); body(B(85.8), 1.1)
    for k, v in ((84.8, .18), (87., .26), (88.2, .22), (89.6, .2)): at(s('og:breath-1', 1.15, high=350), B(k), v)
    weight(B(92) + .03, 1.6); peak(s('cu:020-hit-low', .6, low=500), B(92) + .03, 1.2); [body(B(92) + .03 + rn.uniform(-.03, .05), .22, rn.uniform(-.9, .9)) for q in range(14)]; [steel(B(92) + rn.uniform(0, .06), .06, rn.uniform(-.9, .9), .6) for q in range(6)]      # the whole army goes down on its knees, one thud
    at(s('og:thunder-1', .85), B(77.5), .35); peak(s('cu:001-whoosh-fast', .8), N / SR - .05, .5)      # the arrow of second 0
    fx *= (1 - .75 * ((R > 11.9) & (R < O.DROP - .03)))[:, None]      # nothing on his scream
    dk *= np.interp(R, [0, B(40.3), B(40.5), B(41.3), B(41.5), B(44) - .01, B(44), B(49.6), B(52.), B(54.6), B(57), N / SR], [1, 1, .40, .40, 1, 1, .28, .28, .45, .55, 1, 1])      # after the volley the song only gets quieter, it goes on underneath
    # their king speaks: FOE = take. Pieces of his own lines (file, from, to, lands at, loudness, far away 0-1): only the pauses are shorter, his speed is never touched. Song and sounds step back only while he speaks
    foe = np.zeros((N, 2), np.float32); FOE = os.environ.get('FOE', '')
    CUT = {'1': [('kneel', 0, .84, 5.83, 1.7, .3), ('kneel', .84, 1.86, 6.67, 2.5, .3), ('dead', .08, .53, 27.98, 1.9, .15), ('dead', .53, 1.14, 28.41, 1.15, .15), ('dead', 1.60, 2.02, 29.04, 1.15, .15), ('dead', 2.12, 2.70, 29.34, 1.15, .15), ('laugh', .06, 1.62, 29.84, .80, .55)],
           '2': [('kneel', 0, 1.02, 5.61, 1.9, .3), ('kneel', 1.02, 2.10, 6.63, 2.2, .3), ('dead', .10, .53, 27.98, 1.9, .15), ('dead', .53, 1.14, 28.41, 1.15, .15), ('dead', 1.66, 2.02, 29.04, 1.15, .15), ('dead', 2.18, 2.66, 29.34, 1.15, .15), ('laugh', .06, 1.62, 29.84, .80, .55)]}.get(FOE, [])
    low = np.zeros(N); raw = {}
    for n, a, b, at, v, far in CUT:
        if n not in raw: x = hp(O.load('%s/foe%s_%s.wav' % (vo, FOE, n)), 90); e = abs(x).max(1); raw[n] = x / (np.sqrt((x[e > .15 * e.max()] ** 2).mean()) + 1e-9) * .20
        x = raw[n][int(a * SR):int(b * SR)].copy(); f = int((.22 if n == 'laugh' else .012) * SR); g = int(.012 * SR); x[:g] *= np.linspace(0, 1, g)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; x = np.tanh(x * 1.2) * v; i = int(at * SR); foe[i:i + len(x)] += x
        for d, g in ((.083, .11), (.171, .06)): k = i + int(d * SR); foe[k:k + len(x)] += lp(x, 2600)[:, ::-1] * g * (.4 + far)      # an open field answers, darker than he is
        low = np.maximum(low, np.interp(R, [at - .08, at, at + len(x) / SR, at + len(x) / SR + .30], [0, 1, 1, 0]))
    dk *= 1 - .62 * low; fx *= (1 - .62 * low)[:, None]
    mix = song_ * dk[:, None] * .72 + voice * .80 + fx * .86 + foe; mix = np.tanh(mix * 1.05) * .97
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True)
    db = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6); mid = lambda x: hp(lp(x, 4000), 1000); m1 = mid(song_ * dk[:, None] * .72); m2 = mid(fx * .86)
    for n, k in (('crown', 0), ('parry', 6), ('shot', 17), ('drop', 28), ('arrow', 30), ('cut', 32), ('back', 33), ('clash', 39.95), ('VOLLEY', 44), ('dad falls', 49.45), ('fist', 61.6), ('ADVANCE', 60), ('meet', 62), ('blow', 64), ('smash', 66), ('CLANG', 70), ('THE CUT', 74), ('knees', 79.5), ('dies', 85.8), ('KNEEL', 92.06)): t = B(k); print('%-9s beat %5.1f  %6.2f s  sounds %+5.1f dB over the song (1-4 kHz)' % (n, k, t, db(m2, t, t + .1) - db(m1, t, t + .1)))
    if FOE:
        for w, a, b in (('NEVER', 43.62, 44.1), ('KNEEL', 44.52, 44.88), ('SON', 44.93, 45.45)): print('%-8s voice %.0f dB, the rest %.0f dB' % (w, db(mid(voice * .80), a, b), db(mid(song_ * dk[:, None] * .72 + fx * .86), a, b)))
        for w, a, b in (('KNEEL', 6.0, 6.5), ('chuckle', 6.7, 7.6), ('YOUR', 28.02, 28.38), ('KING', 28.46, 28.95), ('IS', 29.06, 29.36), ('DEAD', 29.42, 29.80), ('laugh', 29.9, 31.2)): bed = mid(song_ * dk[:, None] * .72 + voice * .80 + fx * .86); print('%-8s voice %.0f dB, the rest %.0f dB' % (w, db(mid(foe), a, b), db(bed, a, b)))
    print('after the volley 26.5-27.6 s: song %.0f, sounds %.0f dB' % (db(song_ * dk[:, None] * .72, 26.5, 27.6), db(fx * .86, 26.5, 27.6)))
if __name__ == '__main__': main(*sys.argv[1:5])
