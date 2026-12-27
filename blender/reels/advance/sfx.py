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
VOX = eval(re.search(r"^VOX = (.*?); SCREAM", c_, re.M).group(1)); SCREAM = VOX['I'] - .07
ECHO = True   # the king's scream as a memory after HE SAID ADVANCE!; False = without it
HERO = [(0, 1.0, 'm'), (2, .5, 'w'), (6, 1.1, 'm'), (17, .9, 'w'), (28, 1.2, 'w'), (29, .6, 'w'), (31, 1.0, 'c'), (32, 1.1, 'm'), (33, 1.3, 'm'), (34, 1.1, 'c'), (36, 1.1, 'w'), (37, 1.3, 'm'), (39, 1.0, 'w'), (40, 1.5, 'm'), (45.35, .8, 'c'), (46.4, 1.0, 'w'), (48, 1.6, 'w'), (63, 1.3, 'm'), (66.45, 1.2, 'c'), (69, 1.5, 'w'), (71.5, 1.5, 'm'), (76, 1.8, 'm')]
def bite(kind):
    """the part of a hit that a phone can play, 1 to 5 kHz: a hard crack, then metal, wet flesh or splinters"""
    d = .42; t = T_(d); n = M.lp(hp(M.noise(d, 900, 6000), 900), 5200)[:len(t)]; x = n * (np.exp(-t * 60) * 2.2)[:, None]
    if kind == 'm': x = x + ring(d, 1650, 7, ((1, 1.), (1.47, .8), (2.09, .7), (2.56, .5)))[:len(t)] * .55
    if kind == 'w': x = x + n * (np.exp(-np.maximum(0, t - .035) * 17) * (t > .035) * (.55 + .45 * np.sin(tau * 31 * t)))[:, None] * 1.5
    if kind == 'c': x = x + n * sum(np.exp(-np.maximum(0, t - q) * 70) * (t > q) * v for q, v in ((.03, 1.4), (.07, .9), (.12, .6)))[:, None]
    return x / abs(x).max()
mix_ = lambda a, b, k: a + (b - a) * max(0, min(1, k))
def ending(S, g, at, R, N, song):
    """from beat 43.6 (his father sees the bows) to the end, on the beats of ending.py. The loud loop has played ONCE and does not come back: heartbeat and kick for the race, the quiet middle of the song for the crying, its second build into HE SAID ADVANCE!, only kick and bass under the storm, nothing for the clang and the cut, its own outro with its real last note for the death"""
    cut = lambda a, d, f=1.: (lambda L: np.stack([np.interp(np.arange(int(d * SR)) * f, np.arange(len(L)), L[:, c]) for c in (0, 1)], -1))(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d * f + 1), '-i', song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2))
    S = S.copy(); g = g.copy(); END = N / SR; i = int(B(43.6) * SR); w = np.linspace(1, 0, int(.03 * SR)); S[i:i + len(w)] *= w[:, None]; S[i + len(w):] = 0; g[i + len(w):] = 1
    def lay(x, t, v, fi=.02, fo=.02):
        k = int(t * SR); x = x[:max(0, N - k)] * v; q = np.arange(len(x)) / SR; S[k:k + len(x)] += (x * np.minimum(1, np.minimum(q / fi, (len(x) / SR - q) / fo))[:, None]).astype(np.float32)
    t0, t1 = B(52.2), B(62.93); m_ = B(57.2); lay(cut(77., m_ - t0 + .4), t0, .50, .5, .4); r_ = cut(102.55 - (t1 - m_), t1 - m_); lay(r_ * np.interp(np.arange(len(r_)) / SR, [0, B(61.3) - m_, t1 - m_], [.42, .62, .95])[:, None], m_, 1., .4, .015)
    b_ = M.lp(cut(34.42, B(68) - B(63), FAST * 1.122), 210); lay(b_, B(63), 1.5, .002, .10)
    lay(cut(154.7 - (END - B(78.3)), END - B(78.3)), B(78.3), .92, 1.2, .05)
    beat = lambda t, v: (at(M.boom(.30, 48), t, v), at(M.boom(.26, 42), t + .15, v * .6))
    fall_ = lambda t, v, p=0: (at(pan(M.lp(M.boom(.35, 58), 700), p), t, v), at(pan(M.lp(squelch(), 1200), p), t + .02, v * .6))
    # 41.35 the boy alone: the battle goes on behind him, wind in the flag; the row of bows turns, is drawn; the finger
    for q in range(5): at(M.lp(M.noise(.12, 150, 1600), 1300) * np.exp(-T_(.12) * 30)[:, None], B(41.4) + q * .15, .5)
    for q in range(7): at(pan(creak(.42, 150 + 14 * q), .7 - .2 * q), B(42.35) + .035 * q, .22); at(pan(squelch(), .6 - .2 * q), B(42.35) + .05 * q, .20)
    at(horn(.9, 62), B(42.3), .55); at(M.whoosh(.24, 300, 5000), B(43.72) - .02, .7)      # his head whips round
    for k, v in ((43.75, .9), (44.25, .9), (44.7, 1.), (45.1, 1.), (45.8, 1.05), (46.15, 1.05), (46.7, 1.1), (47., 1.1), (47.3, 1.1)): beat(B(k), v)
    k = 44.4
    while k < 47.4: at(M.lp(M.boom(.20, 62), 480), B(k), .75); at(M.lp(squelch(), 1500), B(k) + .02, .35); k += mix_(.5, .28, (k - 44.4) / 3)      # his feet, quicker and quicker
    for k, p, kind in ((45.35, -.2, crack), (46.4, .1, squelch)): at(M.whoosh(.2, 400, 6000), B(k) - .16, .7); at(pan(kind(), p), B(k), 1.); at(M.boom(.5, 50), B(k), .9)
    at(cutfx(), B(46.4), .5); fall_(B(46.4), .6, .4); fall_(B(47.3), .5, .5)
    q = T_(B(48) - B(44.6)); n_ = hp(M.lp(M.noise(B(48) - B(44.6), 900, 7000), 5200), 900)[:len(q)]; at(n_ * ((q / q[-1]) ** 2.4)[:, None], B(44.6), .85)      # the air is full of arrows, nearer and nearer
    for q in range(10): at(pan(flyby(rn.uniform(.25, .5)), rn.uniform(-.9, .9)), B(46.6) + q * .055, .18 + .03 * q)
    at(thunk(), B(48), 1.6); at(cutfx(), B(48), 1.); at(squelch(), B(48), 1.5); at(M.boom(2.2, 27), B(48), 1.7); at(M.boom(.7, 48), B(48), 1.2)      # ONE blow
    for q in range(22): at(pan(M.lp(thunk(), 1900), rn.uniform(-.9, .9)), B(48) + rn.uniform(0, .10), .24)
    at(M.lp(ring(1.3, 3100, 2.2, ((1, 1.), (1.01, .8))), 5000), B(48.4), .10)      # the ears ring
    for q in range(5): x = M.lp(ring(.16, 880 - 40 * q, 26, ((1, 1.), (2.1, .5), (3.7, .25))), 3600); at(x, B(49.5 + .42 * (q + 1)), .30); at(M.boom(.12, 120), B(49.5 + .42 * (q + 1)), .20)      # drops on the helmet
    at(creak(.35, 120), B(50.8), .25); at(M.lp(M.whoosh(.40, 90, 1200), 1100), B(51.1), .5); fall_(B(51.85), 1.0); at(M.lp(ring(.4, 420, 9, ((1, 1.), (1.6, .7), (2.7, .4))), 2200), B(51.85) + .03, .28)
    # 52 their king walks up on foot, heavy, a little iron on every step, and speaks
    for q, k in enumerate((51.95, 52.45, 52.95)): fall_(B(k), .7 + .1 * q, .6 - .15 * q); at(pan(M.lp(ring(.22, 900, 16, ((1, 1.), (1.6, .6), (2.7, .4))), 2600), .6 - .15 * q), B(k) + .02, .12)
    at(M.lp(horn(.5, 180), 1500), B(52.7), .22); fall_(B(53.55), 1.0, .3); at(pan(M.lp(ring(.35, 700, 10, ((1, 1.), (1.6, .6), (2.7, .4))), 2600), .3), B(53.56), .22); at(M.boom(1.2, 34), B(54), .8); at(M.boom(1.4, 30), B(54.5), .9)
    # 56 the kid: helmet off, it falls, breath after breath, the crown
    at(M.lp(ring(.4, 600, 9, ((1, 1.), (1.7, .5), (2.9, .3))), 2400), B(56.15), .22); fall_(B(57.55), .6); at(M.lp(ring(.5, 760, 8, ((1, 1.), (1.6, .6), (2.5, .4))), 2600), B(57.55), .22)
    for q in range(6): d = .24; x = hp(M.lp(M.noise(d, 500, 3200), 2600), 500) * (np.sin(np.pi * T_(d) / d) ** 2)[:, None]; at(x, B(56.4) + q / 1.45 / 1. * .98, .16); at(x[:int(.10 * SR)], B(56.4) + q / 1.45 * .98 + .22, .12)      # sobs: in, in, out
    at(M.lp(crownhit(), 2400)[:int(.3 * SR)], B(58.7), .16); at(M.lp(crownhit(), 3000)[:int(.2 * SR)], B(60.45), .12)
    # 63 ADVANCE!
    at(cutfx(), B(63), .6); at(M.boom(2., 29), B(63), 1.5); at(horn(1.9, 98), B(63), .62); at(horn(1.9, 147), B(63) + .03, .30); roar = M.lp(M.noise(2.6, 180, 1900), 1600) * (np.minimum(1, T_(2.6) / .5) * np.minimum(1, (2.6 - T_(2.6)) / .5))[:, None]; at(roar, B(63.4), .50)
    for k in np.arange(64, 68, 1.): at(M.boom(.55, 58), B(k), .95); at(M.lp(M.noise(.14, 120, 1500), 1300) * np.exp(-T_(.14) * 26)[:, None], B(k), .8); at(M.boom(.35, 74), B(k + .5), .55)      # war drums
    for k in np.arange(63.8, 68.6, .12): at(pan(M.lp(M.boom(.14, rn.uniform(52, 90)), 420), rn.uniform(-.9, .9)), B(k) + rn.uniform(-.03, .03), .30)
    at(crack(), B(66.45), 1.); at(M.boom(1.2, 38), B(66.45), 1.4)      # the two lines meet
    for q in range(16): at(pan([crack, thunk, crownhit, squelch][q % 4]()[:int(.35 * SR)], rn.uniform(-.9, .9)), B(66.45) + rn.uniform(0, 1.0), rn.uniform(.18, .42))
    at(M.whoosh(.28, 200, 5000), B(69) - .24, 1.); at(thunk(), B(69), 1.3); at(M.boom(1.4, 32), B(69), 1.5); at(M.lp(M.whoosh(.40, 100, 1800), 1600), B(69) + .05, .6); fall_(B(69) + .43, 1.1, -.4)
    # 70 under the crown: only him. 71.5 the clang
    for k in (70.2, 70.75, 71.1): beat(B(k), .9)
    d = .5; at(hp(M.lp(M.noise(d, 400, 2400), 2000), 400) * (np.sin(np.pi * T_(d) / d) ** 2)[:, None], B(70.2), .20); fall_(B(70.45), .45, .4); fall_(B(70.95), .55, .3); at(M.whoosh(.16, 500, 7000), B(71.5) - .17, .7)
    at(ring(2.2, 1240, 1.7, ((1, 1.), (1.41, .8), (2.2, .7), (3.6, .5), (5.2, .35))), B(71.5), .62); at(crownhit()[:int(.3 * SR)], B(71.5), .5); at(M.boom(1.2, 40), B(71.5), 1.3)
    for q in range(3): fall_(B(72.4 + .5 * q), .3 - .05 * q, .5)      # their king steps back
    at(M.lp(M.noise(.5, 200, 1400), 1200) * (np.sin(np.pi * T_(.5) / .5) ** 2)[:, None], B(74.4), .18)
    # 75.5 thunder, nothing, the cut: the biggest blow of the reel, then silence
    n = M.lp(M.noise(1.0, 40, 2600), 2200) * (np.exp(-T_(1.0) * 5.))[:, None]; at(n[:int(.30 * SR)] * np.linspace(1, 0, int(.30 * SR))[:, None], B(75.42), .5)
    at(M.whoosh(.10, 900, 9000), B(76) - .09, .8); at(cutfx(), B(76), 1.8); at(ring(1.6, 1250, 2.4, ((1, 1.), (1.41, .8), (2.2, .7), (3.6, .5))), B(76), .42); at(M.boom(2.6, 25), B(76), 2.1); at(M.boom(.8, 50), B(76), 1.4); at(squelch(), B(76) + .03, .8); fall_(B(77.55), .8, .4)
    # 78 the end: wind, the others run, his knees, his hand
    wd = END - B(78); q = T_(wd); at(M.lp(M.noise(wd, 90, 700), 600)[:len(q)] * (np.minimum(1, q / 1.) * (.7 + .3 * np.sin(q * 1.1)))[:, None], B(78), .13)
    for k in np.arange(78, 80.4, .16): at(pan(M.lp(M.boom(.12, rn.uniform(55, 80)), 300), .5 + rn.uniform(0, .4)), B(k), .20 * (80.6 - k) / 2.6)
    for k in (78.3, 78.8): fall_(B(k), .35)
    for t_, v in ((78.35, .34), (81.4, .22), (88.9, .20)): n = M.lp(M.noise(2.6, 30, 420), 340) * (np.minimum(1, T_(2.6) / .25) * np.exp(-T_(2.6) * 1.3) * (.7 + .3 * np.sin(T_(2.6) * 11)))[:, None]; at(n, B(t_), v)      # the storm rolls away
    fall_(B(80), 1.3); at(M.boom(.9, 40), B(80), .9); at(M.lp(ring(.45, 480, 9, ((1, 1.), (1.6, .7), (2.7, .4))), 2300), B(80) + .02, .34); at(creak(.3, 150), B(81.9), .14); at(M.lp(crownhit(), 2600)[:int(.25 * SR)], B(82.3), .14)
    fall_(B(86.95), .8); beat(B(87.45), .45); fall_(B(88.2), 1.2); at(M.lp(M.whoosh(.40, 90, 1100), 1000), B(87.5), .4); at(M.lp(crownhit(), 2000)[:int(.35 * SR)], B(90.8), .24)      # his hand, one last heartbeat, his whole weight
    for q in range(4): at(M.lp(M.noise(.16, 160, 1900), 1500) * np.exp(-T_(.16) * 22)[:, None], B(88.65) + q * .24, .34); at(creak(.12, 170), B(88.65) + q * .24, .06)      # he shakes him
    for k in (81.2, 84.9, 88.5, 89.6, 91.4, 92.6): d = .26; at(hp(M.lp(M.noise(d, 500, 3000), 2400), 500) * (np.sin(np.pi * T_(d) / d) ** 2)[:, None], B(k), .10)      # the kid
    for q in range(6): at(M.lp(M.noise(.14, 150, 1400), 1100) * np.exp(-T_(.14) * 26)[:, None], B(79 + 2.6 * q), .12)      # the flag still moves
    q = T_(B(94.4) - B(93.5)); n_ = hp(M.lp(M.noise(B(94.4) - B(93.5), 1500, 8000), 6500), 1600)[:len(q)]; at(n_ * ((q / q[-1]) ** 2.2)[:, None], B(93.5), 1.8)      # the arrow of second 0
    A_ = os.environ.get('VOICES', '/mnt/project-files/reels/advance/audio'); rd = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A_ + '/' + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    on = lambda x: int(np.argmax(abs(x).max(1) > .08 * abs(x).max())) / SR
    x = rd('king_fine.mp3'); at(x, B(83.6) - on(x), 1.5); at(rd('boy_advance.mp3'), B(63) - .72, 1.7)
    if ECHO:   # his father's scream comes back once under the storm, from far away
        x = rd('king_P1.mp3')[int(2.82 * SR):int(4.50 * SR)].copy(); x *= np.minimum(1, np.minimum(np.arange(len(x)) / 1400., (len(x) - np.arange(len(x))) / 5000.))[:, None]; x = hp(M.lp(x, 2600), 260); t0 = B(65.2)
        for d, v, p in ((0, .75, 0), (.13, .28, -.5), (.27, .20, .5), (.44, .12, -.3)): at(pan(x, p), t0 + d, v)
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
    if dur > 24: g = g * np.interp(R, [0, B(32.5), B(32.52), B(33) - .004, B(33), B(35.5), B(35.52), B(36) - .004, B(36), B(37), B(37.12), B(39.5), B(39.52), B(40) - .004, B(40), dur], [1, 1, 0, 0, 1.12, 1.12, 0, 0, 1.12, 1.12, .16, .10, 0, 0, 1.15, 1.15]); fight(at, fx, R)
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
