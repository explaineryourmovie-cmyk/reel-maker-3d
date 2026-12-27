"""rough sound for punch.py (noise and sine only). python punch_sfx.py OUT.wav   contact at 19/30 s, then his ears close"""
import sys, wave, numpy as np
R = 44100; T = 50 / 30; N = int(T * R); g = np.random.default_rng(4); t = np.arange(N) / R; c = 19 / 30
lp = lambda x, k: np.convolve(x, np.ones(k) / k, 'same'); u = np.maximum(0, t - c); on = t >= c
crowd = lp(g.standard_normal(N), 30) * np.interp(t, [0, .45, .60, .632, .70, 1.0, T], [.5, .7, .15, 0, .10, .35, .75]); far = lp(crowd, 60) * 2.2; a = np.where(t < c + .1, crowd, far)
a += lp(g.standard_normal(N), 10) * np.exp(-((t - .60) / .035) ** 2) * .9 * ~on                                   # the arm through the air
a += on * (1.5 * np.sin(2 * np.pi * (44 * u + 2.6 * (1 - np.exp(-u * 26)))) * np.exp(-u * 6.5) + 1.6 * lp(g.standard_normal(N), 4) * np.exp(-u * 60) + .7 * lp(g.standard_normal(N), 18) * np.exp(-u * 14))   # weight, leather, meat
a = np.tanh(a * 1.1) * .85 * np.minimum(1, (T - t) / .06); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a * 32000).astype(np.int16).tobytes()); w.close()
