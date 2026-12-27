"""python3 sfx.py <song.mp3> <out.wav> [seconds] [voice of the king, starts at 10.5 s]
The sound of the hook. Beat 0 = .07 s, then one every .5385 s; the song starts at 19.267 s, so its drop comes at 15.13 s. Everything but the song is made here. The song never goes into the repo."""
import importlib.util, os, subprocess, sys, wave, numpy as np, re
HERE = os.path.dirname(os.path.abspath(__file__)); q_ = importlib.util.spec_from_file_location('dadmix', HERE + '/../dad-calling/mix.py'); M = importlib.util.module_from_spec(q_); q_.loader.exec_module(M)
SR = 48000; START = 19.267; c_ = open(HERE + '/charge.py').read(); FAST = float(re.search(r'FAST = ([\d.]+)', c_).group(1)); B = lambda k: .07 + .5385 * (min(k, 28) + max(0, k - 28) / FAST); T_ = lambda d: np.arange(int(d * SR)) / SR; tau = 2 * np.pi; rn = np.random.default_rng(4)
hp = lambda x, f: x - M.lp(x, f); pan = lambda x, p: x * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32)
def ring(d, f, k, parts): t = T_(d); return M.st(sum(a * np.sin(tau * f * m * t + m) * np.exp(-t * k * (1 + .35 * m)) for m, a in parts) * np.minimum(1, t * 2000))
def crownhit(): x = ring(1.5, 1040, 2.2, ((1, 1.), (1.51, .7), (2.32, .6), (3.41, .4), (4.77, .3))); n = hp(M.noise(.05, 900, 12000), 1500) * np.exp(-T_(.05) * 70)[:, None]; x[:len(n)] += n * 2.2; return x / abs(x).max()
def thunk(k=1.): x = M.boom(.22, 82) * .7; n = M.lp(M.noise(.04, 200, 3200), 3000) * np.exp(-T_(.04) * 80)[:, None]; x[:len(n)] += n * 1.4; t = T_(.30); q = M.st(np.sin(tau * 46 * t) * np.sin(tau * 23 * t) * np.exp(-t * 13)) * .30; x = np.concatenate([x, np.zeros((max(0, len(q) - len(x)), 2), np.float32)]); x[:len(q)] += q; return x * k   # the shaft trembles after it lands
def flyby(d=.30): q = np.linspace(0, 1, int(d * SR)); return hp(M.noise(d, 1800, 9000), 1400)[:len(q)] * (np.exp(-((q - .72) / .16) ** 2))[:, None]
def squelch(): x = M.splash(.32, 30, 900) * .8; b = M.boom(.42, 50); n = max(len(x), len(b)); o = np.zeros((n, 2), np.float32); o[:len(x)] += x; o[:len(b)] += b * .9; return o
def creak(d=.26, f=210): t = T_(d); e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** .8; return M.st(np.tanh(2 * np.sin(tau * np.cumsum(f + 60 * np.sin(tau * 7 * t) + 90 * t / d) / SR)) * (.4 + .6 * (np.sin(tau * 38 * t) > 0)) * e) * .4
def horn(d, f=73.4, k=1.):
    """a war horn: rough brass, swells and bends up a little"""
    t = T_(d); f_ = f * (1 + .03 * np.minimum(1, t / .25) + .004 * np.sin(tau * 5 * t)); ph = tau * np.cumsum(f_) / SR; x = sum(np.sin(ph * m) / m ** .8 for m in range(1, 9)) + .6 * sum(np.sin(ph * 1.498 * m) / m for m in range(1, 6)); return M.lp(M.st(np.tanh(x * .8) * np.minimum(1, t / .07) * np.minimum(1, (d - t) / (d * .4))), 1500) * k * .5
def crack(): x = hp(M.noise(.20, 700, 9000), 700) * (np.exp(-T_(.20) * 42) + .5 * (T_(.20) > .035) * np.exp(-np.maximum(0, T_(.20) - .035) * 60))[:, None]; b = M.boom(.3, 95); o = np.zeros((max(len(x), len(b)), 2), np.float32); o[:len(x)] += x * 1.6; o[:len(b)] += b * .8; return o   # a wooden shaft breaks
def cutfx(): x = M.lp(hp(M.noise(.22, 900, 8000), 800), 7000) * np.exp(-T_(.22) * 20)[:, None]; b = M.boom(.45, 58); s_ = squelch(); o = np.zeros((max(len(x), len(b), len(s_)), 2), np.float32); o[:len(x)] += x * 1.1; o[:len(b)] += b; o[:len(s_)] += s_ * .5; return o
def fight(at, fx, R):
    """10 to 25 s: every sound belongs to a contact in charge.py, on the same beat"""
    at(M.lp(M.noise(4.6, 90, 700), 600) * np.minimum(1, T_(4.6) / 2)[:, None], 10.4, .16)      # ADVANCE., then wind
    r0 = SCREAM - 1.; at(creak(.3, 150), r0 + .02, .22); at(squelch(), r0 + .25, .40); at(squelch(), r0 + .72, .55); at(thunk(), r0 + .78, .5); None   # no sound lies over his words   # he gets up
    q = T_(1.0) ; at(M.boom(1.8, 32), B(28), 1.1); at(horn(1.55), B(28), .62); at(M.noise(.6, 200, 9000) * np.exp(-T_(.6) * 6)[:, None], B(28), .35)   # THE DROP
    [at(pan(thunk(), p), B(k), .6) or at(squelch(), B(k) + .06, .5) or at(pan(flyby(.30), p), B(k) - .24, .5) for k, p in ((29, .5), (30, -.4))]; [at(pan(flyby(.22), rn.uniform(-.8, .8)), B(28.3) + i * .24, .28) for i in range(6)]
    for k in np.arange(28, 37, .5): at(pan(M.lp(M.boom(.18, 66), 420), rn.uniform(-.3, .3)), B(k), .42)      # his feet
    for k in np.arange(28, 45, .25): at(pan(M.lp(M.boom(.14, rn.uniform(55, 95)), 300), rn.uniform(-.9, .9)), B(k) + rn.uniform(-.05, .05), .13 * (not 37 < k < 40))   # everybody else's
    at(crack(), B(31) + .13, .95); at(M.boom(.6, 46), B(31), .8); [at(M.whoosh(.26, 500, 7500), B(k) - .20, .75) for k in (32, 33)]; [at(cutfx(), B(k), 1.) for k in (32, 33)]; at(ring(.9, 1350, 4, ((1, 1.), (1.4, .7), (2.3, .5), (4.1, .3))), B(33) - .02, .22)
    at(M.lp(M.whoosh(.36, 120, 2200), 2200), B(33.55) - .20, 1.); at(M.boom(.7, 50), B(34), 1.05); at(crack(), B(34), .5); at(M.lp(ring(.5, 340, 9, ((1, 1.), (1.6, .8), (2.4, .5))), 2600), B(34), .45)   # the cape, the shield
    for i in range(5): at(pan(M.lp(M.boom(.16, 78), 600), .8 - .1 * i), B(34.1) + i * .075, .9)
    for i in range(5): at(pan(M.lp(M.boom(.16, 78), 600), -.2 * i), B(35.75) + i * .09, .8)              # the horse
    for k, v in ((32, .8), (33, 1.), (34, .8), (36, 1.1), (40, 1.3), (43, 1.1)): t = T_(.75); at(M.st(np.tanh(1.6 * np.sin(tau * np.cumsum(38 + 70 * np.exp(-t * 26)) / SR)) * np.exp(-t * 4.6)), B(k), v)   # one deep blow under each of the big hits
    t = T_(.75); f_ = 900 * np.exp(-t * .9) + 260 * np.sin(tau * 11 * t) * t; at(pan(hp(M.lp(M.st(np.tanh(2 * np.sin(tau * np.cumsum(f_) / SR) + np.sin(tau * 2 * np.cumsum(f_) / SR)) * np.sin(np.pi * t / .75) ** .6), 3200), 500), .3), B(34.6), .24)
    at(M.boom(.5, 60), B(35), .7); at(creak(.25, 170), B(35.05), .25); at(M.whoosh(.40, 150, 3000), B(36) - .36, .8); at(M.boom(1.1, 38), B(36), 1.15); at(squelch(), B(36), 1.); at(M.whoosh(.22, 600, 8000), B(37) - .18, .8); at(cutfx(), B(37), 1.1); at(M.boom(1.4, 34), B(37), .9); at(squelch(), B(37.55), .8); at(M.boom(.5, 46), B(37.55), .7); at(M.lp(M.noise(.5, 60, 1200), 1000) * np.exp(-T_(.5) * 8)[:, None], B(36), .7)   # off the saddle, down
    for i in range(5): at(pan(ring(.35, 1700 + 130 * i, 9, ((1, 1.), (1.5, .6), (2.7, .4))), (-1) ** i * .6), B(38) + i * .05, .07)      # spears come down
    for k in (38, 39): at(M.boom(.5, 55), B(k), .75); at(squelch(), B(k), .35)                              # the ring steps closer
    for k in (37.8, 38.5, 39.15): at(M.boom(.30, 48), B(k), .7); at(M.boom(.26, 42), B(k) + .15, .4)               # only his heart
    for k, p in ((38.5, -.6), (39, .6), (39.35, -.4)): at(pan(M.whoosh(.16, 700, 6000), p), B(k) - .08, .35)   # the jabs
    at(M.lp(M.noise(.7, 200, 1800), 1500) * (np.sin(np.pi * T_(.7) / .7) ** 2)[:, None], B(38.6), .14); q = T_(.45); at(ring(.45, 2300, 1.2, ((1, 1.), (1.5, .4)))[:len(q)] * (q ** 2)[:, None], B(39.6) - .45, .5)      # one breath, the blade
    at(M.whoosh(.42, 180, 8000), B(39.55), 1.1); at(M.boom(1.7, 30), B(40), 1.3); at(cutfx(), B(40), .9); at(ring(1.6, 1180, 2., ((1, 1.), (1.41, .8), (2.2, .7), (3.6, .5), (5.2, .3))), B(40), .40)
    for i in range(5): at(pan(crack(), rn.uniform(-.8, .8)), B(39.72) + i * .05, .36); at(pan(M.boom(.35, 60), rn.uniform(-.7, .7)), B(41.05) + i * .06, .45)
    at(M.whoosh(.55, 120, 3500), B(40) + .16, .8); at(pan(M.lp(ring(.5, 700, 7, ((1, 1.), (1.6, .8), (2.4, .5))), 3000), .5), B(40) + .42, .16)   # the helmet goes past our head
    at(pan(flyby(.30), .6), B(42) - .22, .7); at(thunk(), B(42), 1.); at(crack(), B(42), .5); at(squelch(), B(42.45), .8); at(M.lp(crack(), 1600), B(42.55), .5); at(M.whoosh(.32, 150, 5000), B(43) - .26, .9); at(M.boom(1.6, 33), B(43), 1.3); at(horn(1.0, 110), B(43), .55); at(thunk(), B(43), .7); at(M.lp(horn(1.0, 55), 420), B(44.5), .8); at(M.boom(1.4, 30), B(45), .7)   # and far away the other king
    for i in range(5): at(M.lp(M.noise(.12, 150, 1600), 1300) * np.exp(-T_(.12) * 30)[:, None], B(43.3) + i * .17, .5)   # the flag snaps in the wind
VOX = eval(re.search(r"^VOX = (.*?); SCREAM", c_, re.M).group(1)); SCREAM = VOX['I'] - .07
ECHO = True   # the king's scream as a memory after HE SAID ADVANCE!; False = without it
HERO = [(0, 1.0, 'm'), (2, .5, 'w'), (6, 1.1, 'm'), (17, .9, 'w'), (28, 1.2, 'w'), (29, .6, 'w'), (31, 1.0, 'c'), (32, 1.1, 'm'), (33, 1.3, 'm'), (34, 1.1, 'c'), (36, 1.1, 'w'), (37, 1.3, 'm'), (39, 1.0, 'w'), (40, 1.5, 'm'), (42, 1.0, 'c'), (43, 1.0, 'c'), (49, 1., 'w'), (50, 1., 'w'), (51, 1.05, 'w'), (52, 1.1, 'w'), (53, 1.2, 'w'), (63, 1.4, 'w'), (64, 1.1, 'w'), (66, 1.6, 'm'), (71, 1., 'w'), (85.75, .5, 'm')]   # (beat, how loud, m metal / w wet / c wood): the hits that must stick out, also on a phone speaker
def bite(kind):
    """the part of a hit that a phone can play, 1 to 5 kHz: a hard crack, then metal, wet flesh or splinters"""
    d = .42; t = T_(d); n = M.lp(hp(M.noise(d, 900, 6000), 900), 5200)[:len(t)]; x = n * (np.exp(-t * 60) * 2.2)[:, None]
    if kind == 'm': x = x + ring(d, 1650, 7, ((1, 1.), (1.47, .8), (2.09, .7), (2.56, .5)))[:len(t)] * .55
    if kind == 'w': x = x + n * (np.exp(-np.maximum(0, t - .035) * 17) * (t > .035) * (.55 + .45 * np.sin(tau * 31 * t)))[:, None] * 1.5
    if kind == 'c': x = x + n * sum(np.exp(-np.maximum(0, t - q) * 70) * (t > q) * v for q, v in ((.03, 1.4), (.07, .9), (.12, .6)))[:, None]
    return x / abs(x).max()
def ending(S, g, at, R, N, song):
    """from the volley (beat 46) to the end, on the beats of ending.py. The song jumps once, under the arrows, to its own second quiet part, so its second drop falls on beat 63"""
    cut = lambda a, d, f: (lambda L: np.stack([np.interp(np.arange(int(d * SR)) * f, np.arange(len(L)), L[:, c]) for c in (0, 1)], -1))(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d * f + 1), '-i', song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2))
    S = S.copy(); g = g.copy(); i, j, e = int(B(46) * SR), int(B(80) * SR), int(B(75) * SR); S[i:] = 0; x = cut(103.23 - (B(63) - B(46)) * FAST, B(75) - B(46), FAST)[:e - i]; S[i:i + len(x)] = x; y = M.lp(cut(72., N / SR - B(80), 1.), 700); S[j:j + len(y)] = y[:N - j]
    env = np.interp(R, [B(46), B(46.4), B(48.8), B(49), B(53.5), B(54), B(57), B(58), B(62.4), B(62.42), B(63) - .004, B(63), B(65), B(65.02), B(66) - .004, B(66), B(67.0), B(67.8), B(71) - .004, B(71), B(73.6), B(74.3), B(80), B(84), B(88), B(91), B(93), N / SR], [1, .30, .30, .16, .16, .06, .06, .22, .34, 0, 0, 1.15, 1.1, 0, 0, 1.2, 1.1, .13, .12, 1.15, 1.1, 0, 0, .30, .30, .60, .60, 0]); g[i:] = env[i:]
    for k in range(26): at(pan(flyby(rn.uniform(.22, .5)), rn.uniform(-.9, .9)), B(47.6) + rn.uniform(0, 2.4), rn.uniform(.12, .3)); at(pan(M.lp(thunk(), 1500), rn.uniform(-.9, .9)), B(48.4) + rn.uniform(0, 2.2), rn.uniform(.08, .22))       # the volley comes down all round them
    at(horn(1.1, 62), B(46), .5); [at(M.lp(M.boom(.16, 66), 420), B(46.6) + q * .245, .5) for q in range(4)]; at(M.whoosh(.35, 150, 2200), B(47.7) - .1, .6)
    for q in range(5): at(flyby(.24), B(49 + q) - .19, .5); at(thunk(), B(49 + q), 1.15); at(squelch(), B(49 + q), .95); at(M.boom(.6, 48 - 2 * q), B(49 + q), .8)                                                        # five
    for k in (54.4, 55.6, 56.9): at(M.boom(.30, 46), B(k), .5); at(M.boom(.26, 40), B(k) + .15, .3)                                                                      # his heart
    at(squelch(), B(57.3), .8); at(M.boom(.6, 44), B(57.3), .7)
    for q in range(4): at(M.boom(.6, 36), B(58 + q), .75); at(M.lp(squelch(), 900), B(58 + q) + .02, .6); at(pan(M.lp(ring(.3, 900, 12, ((1, 1.), (1.6, .6), (2.7, .4))), 2600), .4), B(58 + q) + .04, .10)      # their king, on foot
    at(ring(.7, 1900, 5, ((1, 1.), (1.5, .5), (2.4, .4))), B(61.4), .14); at(squelch(), B(62.42), 1.); at(creak(.2, 150), B(62.42), .3); at(M.whoosh(.26, 300, 7000), B(63) - .22, .9)
    at(M.boom(1.7, 31), B(63), 1.3); at(cutfx(), B(63), 1.1); at(thunk(), B(63), .8); at(squelch(), B(63) + .18, .6)
    n = M.lp(M.noise(1.6, 40, 2600), 2200) * (np.exp(-T_(1.6) * 2.6))[:, None]; at(n, B(65.5), .75); at(M.boom(1.4, 34), B(65.5), .7); at(ring(.4, 2400, 1.2, ((1, 1.), (1.5, .4))) * (T_(.4) ** 2)[:, None] * 6, B(66) - .4, .5)      # thunder, the blade
    at(M.whoosh(.24, 400, 9000), B(66) - .20, 1.); at(cutfx(), B(66), 1.3); at(M.boom(1.9, 28), B(66), 1.4); at(ring(1.5, 1250, 2.4, ((1, 1.), (1.41, .8), (2.2, .7), (3.6, .5))), B(66), .35); at(M.lp(squelch(), 1500), B(68.2), .7)
    at(horn(1.5, 98), B(71), .6); at(M.boom(1.5, 34), B(71), 1.2); r_ = M.lp(M.noise(2.2, 180, 1700), 1500) * (np.minimum(1, T_(2.2) / .1) * np.minimum(1, (2.2 - T_(2.2)) / .9))[:, None]; at(r_, B(71), .55)
    for k in np.arange(71, 74, .25): at(pan(M.lp(M.boom(.16, rn.uniform(52, 90)), 420), rn.uniform(-.9, .9)), B(k) + rn.uniform(-.04, .04), .45)
    L = lambda k: B(k + 1)
    wd = N / SR - L(73); q = T_(wd); at(M.lp(M.noise(wd, 90, 700), 600)[:len(q)] * (np.minimum(1, q / 1.5) * (.7 + .3 * np.sin(q * 1.1)))[:, None], L(73), .20)                               # only wind
    for k in np.arange(73, 75.6, .5): at(M.lp(squelch(), 1100), L(k), .28)
    for k in (79.1, 79.5, 79.9): at(M.lp(squelch(), 800), L(k), .20)
    at(M.lp(thunk(), 500), L(81.95), .45); at(ring(.35, 1300, 9, ((1, 1.), (1.51, .7), (2.32, .5))), L(82.8), .07); at(crownhit(), L(84.75), .22); at(M.lp(squelch(), 900), L(84.75), .5); at(M.lp(ring(.4, 520, 9, ((1, 1.), (1.7, .6), (2.9, .3))), 2200), L(85.8), .30); at(creak(.45, 190), L(88.05), .22)
    for q in range(16): at(pan(M.lp(squelch(), 1300), rn.uniform(-.8, .8)), L(89) + rn.uniform(0, .5), .16)
    for q in range(7): at(M.lp(M.noise(.14, 150, 1400), 1100) * np.exp(-T_(.14) * 26)[:, None], L(74.5 + 2.8 * q), .16)                                    # the flag still moves
    A_ = os.environ.get('VOICES', '/mnt/project-files/reels/advance/audio'); rd = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A_ + '/' + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    at(rd('king_fine.mp3'), B(54.2), 1.5); 
    at(rd('boy_advance.mp3'), B(69.5) - .72, 1.6)   # his held ADVANCE begins on beat 69.5
    if ECHO:   # when he is done and they all storm, his father's scream comes back once, from far away: ADVANCE GODDAMMIT. Its last word rings into the silence of the evening
        x = rd('king_P1.mp3')[int(2.82 * SR):int(4.50 * SR)].copy(); x *= np.minimum(1, np.minimum(np.arange(len(x)) / 1400., (len(x) - np.arange(len(x))) / 5000.))[:, None]; x = hp(M.lp(x, 2600), 260); t0 = B(71.1)
        for d, v, p in ((0, .95, 0), (.13, .34, -.5), (.27, .24, .5), (.44, .14, -.3)): at(pan(x, p), t0 + d, v)
    return S, g
def main(song, out, dur, voice=None):
    N = int(dur * SR); raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(START), '-t', str(dur), '-i', song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; S = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); S = np.concatenate([S, np.zeros((max(0, N - len(S)), 2), np.float32)])[:N]; R = np.arange(N) / SR; fx = np.zeros((N, 2), np.float32)
    if FAST != 1:   # from the drop on the song itself runs quicker
        i0 = int(B(28) * SR); q = i0 + (np.arange(N - i0)) * FAST; raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(START), '-t', str(dur * FAST + 1), '-i', song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; L_ = np.frombuffer(raw, np.float32).reshape(-1, 2); S[i0:] = np.stack([np.interp(q, np.arange(len(L_)), L_[:, c]) for c in (0, 1)], -1)
    if dur > 24:   # the same little bit of song four times, quicker and quicker, into the blow that brings him down
        a, e = int(B(36.5) * SR), int(B(37) * SR); src = S[a:e].copy(); i = a
        for d in (.25, .125, .0625, .0625): n = int(d * (B(37) - B(36)) * SR); w = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / 96.)[:, None]; S[i:i + n] = src[:n] * w; i += n
    def at(x, t, g): i = int(t * SR); x = np.asarray(x, np.float32); j = max(0, -i); i = max(0, i); x = x[j:][:max(0, N - i)]; fx[i:i + len(x)] += x * g
    # the war far away: a low rumble, and steel now and then
    war = M.lp(M.noise(dur, 50, 420), 420)[:N]; fx[:len(war)] += war * (.10 * (1 + .5 * np.sin(tau * .7 * R[:len(war)])))[:, None]
    for t in (.33, .86, 1.98, 2.52, 3.05, 3.60, 4.12, 4.66): at(pan(M.lp(ring(.25, rn.uniform(1500, 2600), 16, ((1, 1.), (1.6, .6), (2.7, .4))), 2600), rn.uniform(-.7, .7)), t, .045)
    at(flyby(.10), B(0) - .075, .7); at(crownhit(), B(0), .62); at(M.boom(.7, 44), B(0), .75); at(pan(hp(M.noise(.35, 2000, 9000), 2500) * np.exp(-T_(.35) * 12)[:, None], -.3), B(0) + .02, .16)   # arrow, crown, the pieces
    at(M.whoosh(.52, 160, 2600), B(1) + .02, .55)                                    # we fall with it
    at(squelch(), B(2) - .05, 1.); at(M.lp(crownhit(), 1500)[:int(.4 * SR)], B(2) - .04, .22)
    at(creak(.22, 190), B(3) - .08, .34); at(creak(.32, 230), B(4) - .10, .40); at(M.lp(ring(.3, 620, 12, ((1, 1.), (1.7, .5), (2.9, .3))), 2400), B(4) + .06, .16)   # the helmet, two pushes
    for k, p in ((4, .7), (5, -.75), (7, .6), (8, .4)): at(pan(flyby(.22), p), B(k) - .17, .26); at(pan(thunk(), p * .6), B(k), .50)
    at(ring(.5, 2100, 5, ((1, 1.), (1.62, .5), (2.4, .3))), 2.62, .06)                # the sword comes out of the mud
    at(pan(flyby(.42), .55), B(6) - .32, .55); at(M.whoosh(.26, 500, 7000), B(6) - .25, .6)   # the arrow for the boy, the blade
    at(ring(1.3, 1480, 2.6, ((1, 1.), (1.37, .8), (2.13, .7), (3.3, .5), (5.1, .3))), B(6), .42); at(crownhit()[:int(.2 * SR)], B(6), .25); at(M.boom(.5, 52), B(6), .85); at(pan(flyby(.3), -.4), B(6) + .10, .22)
    at(M.boom(1.0, 34), B(8), .45)
    for i in range(8):   # their king's horse, slow, far away: one hoof every .29 s, as in the picture
        x = M.lp(M.boom(.16, 70), 500) + M.lp(M.noise(.16, 60, 900), 700)[:len(M.boom(.16, 70))] * np.exp(-T_(.16) * 40)[:, None] * .8; at(pan(x, .25), 3.72 + i * .29, .42 + .10 * min(i, 4)); at(pan(M.lp(hp(M.noise(.05, 700, 3500), 700), 3200) * np.exp(-T_(.05) * 90)[:, None], .25), 3.72 + i * .29, .16)
    if dur > 6: at(M.boom(1.3, 38), B(11), .95); at(M.lp(M.noise(.5, 60, 700), 600) * np.exp(-T_(.5) * 7)[:, None], B(11), .5)   # KNEEL.
    at(M.lp(M.whoosh(.55, 120, 1400), 1200), 3.92, .45)                              # the cape swings round, he steps in front
    g = np.interp(R, [0, B(0), B(0) + .02, B(0) + .25, B(1), B(2) - .07, B(2) - .05, B(2) + .10, B(2) + .30, B(6) - .30, B(6) - .12, B(6), B(6) + .10, B(6) + .45, dur], [1, 1, .55, .72, .80, .80, .25, .25, 1, 1, .35, .35, .6, 1, 1])
    if dur > 24: g = g * np.interp(R, [0, B(32.5), B(32.52), B(33) - .004, B(33), B(35.5), B(35.52), B(36) - .004, B(36), B(37), B(37.12), B(39.5), B(39.52), B(40) - .004, B(40), B(42), B(42.02), B(43) - .004, B(43), dur], [1, 1, 0, 0, 1.12, 1.12, 0, 0, 1.12, 1.12, .16, .10, 0, 0, 1.15, 1.15, 0, 0, 1.15, 1.15]); fight(at, fx, R)
    if dur > 24:
        S = S * np.interp(R, [0, 10.1, 10.5, 11., 15.140, 15.147], [1, 1, .62, .18, .166, 1.03])[:, None]   # exactly as approved with the voice (audio/mix11.py): the song is only turned down, no riser, no filter; full again on the drop
        if voice: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', voice, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); fx *= (1 - .7 * ((R > VOX['I'] - .1) & (R < B(28) - .03)))[:, None]; at(x[:int(4.75 * SR)], 10.5, 1.8)
        for b, p, g_ in ((13.6, -.2, .30), (14, 0, .40), (14.5, .5, .45), (15, .2, .6), (16, -.3, .5)): at(pan(squelch(), p), B(b), g_); at(pan(M.lp(ring(.25, 1700, 14, ((1, 1.), (1.5, .6), (2.6, .4))), 2600), p), B(b) + .02, .07)   # knee after knee
        at(creak(.45, 120), B(16), .16); at(pan(M.lp(thunk(), 900), .5), B(16.62), .5); at(pan(flyby(.34), .5), B(17) - .27, .75); at(thunk(), B(17), 1.1); at(M.boom(.7, 44), B(17), .8); at(squelch(), B(17), .5); at(squelch(), B(17) + .70, .6); at(M.boom(.4, 58), B(17) + .70, .5)   # one finger, one bow, one arrow
        g = g * np.interp(R, [0, B(16.4), B(16.7), B(17) - .01, B(17) + .01, B(17.6), dur], [1, 1, .30, .22, .55, 1, 1])
    if dur > 30: S, g = ending(S, g, at, R, N, song)
    dk = np.ones(N)
    for k, v, kind in HERO:
        i = int(B(k) * SR)
        if i < N: at(bite(kind), B(k), .85 * v); q = (np.arange(N - i)) / SR; dk[i:] = np.minimum(dk[i:], 1 - min(.85, .75 * v) * np.exp(-(q / .13) ** 2))
    g = g * dk; band = lambda x: hp(M.lp(x, 4000), 1000)
    for k, v, kind in HERO:
        i = int(B(k) * SR); r = lambda x: 20 * np.log10(np.sqrt((band(x[max(0, i - 4800):i + 14400])[min(i, 4800):][:4800] ** 2).mean()) + 1e-6)
        if i < N: print('beat %5.2f %6.2f s  1-4 kHz: sounds %+5.1f dB over the song' % (k, B(k), r(fx * .80) - r(S * g[:, None] * .72)))
    mix = S * g[:, None] * .72 + fx * .80   # the song ducks under the blow and almost dies as the crown hits the mud, and again just before the blade
    f_ = np.minimum(1, (N - np.arange(N)) / (.04 * SR)); mix *= f_[:, None]; mix = np.tanh(mix * 1.05) * .97
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)
    for n, a, b in (('hit', .07, .3), ('hang', .3, .6), ('fall', .6, 1.1), ('mud', 1.1, 1.3), ('push', 1.6, 2.4), ('end', 2.8, 4.9)): print('%-5s song %6.1f  sounds %6.1f dB' % (n, rms(S * g[:, None] * .72, a, b), rms(fx * .80, a, b)))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 5., sys.argv[4] if len(sys.argv) > 4 else None)
