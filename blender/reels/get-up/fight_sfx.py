"""rough hit sounds for the moving draft, made from noise and sine only. python fight_sfx.py OUT.wav first_frame n_frames"""
import sys, wave, numpy as np
o, f0, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = 44100; T = n / 30; a = np.zeros(int(T * R) + R); rg = np.random.default_rng(1); at = lambda t: int((t - f0 / 30) * R)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def put(t, s, g):
    i = at(t); s = s * g
    if i < 0: s, i = s[-i:], 0
    s = s[:max(0, len(a) - i)]; a[i:i + len(s)] += s
def thump(f=70, d=.35, crack=.5): t = np.arange(int(d * R)) / R; return np.sin(2 * np.pi * (f * t + 60 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 12) + crack * lp(rg.standard_normal(len(t)), 6) * np.exp(-t * 55) * 2
def whoosh(d=.16): t = np.arange(int(d * R)) / R; return lp(rg.standard_normal(len(t)), 14) * np.sin(np.pi * t / d) ** 2
H = [(411, 1., 62, .8), (446, 1.2, 48, .3), (476, .7, 80, .5), (486, .75, 80, .5), (497, 1., 66, .6), (517, .8, 110, 1.2), (532, .7, 85, .6), (538, .7, 90, .6), (544, .75, 85, .6), (550, .75, 90, .6), (557, 1.1, 60, .8), (604, .8, 80, .7), (611, .8, 85, .7), (618, .85, 80, .7), (625, .85, 85, .7), (632, .9, 80, .7), (640, 1.1, 62, .9), (650, 1.2, 42, .2)]
for f, g, hz, c in H: f != 650 and put(f / 30 - .13, whoosh(), .5 * g); put(f / 30, thump(hz, .4, c), g)
put(22.96, thump(38, .6, .05), .5)                       # the fall, far away: his ears are gone
N = len(a); t = np.arange(N) / R + f0 / 30; cr = lp(rg.standard_normal(N), 40) * (1 + .3 * lp(rg.standard_normal(N), 9000) * 60); lv = np.interp(t, [13.3, 13.72, 14, 18.5, 18.79, 18.8, 19.99, 20.0, 21.6, 21.8, 22.38, 22.45, 24], [.2, .2, .9, 1.1, 1.1, 0, 0, 1.2, 1.3, 2.4, 2.4, 0, 0]); a += cr * lv * .35
rain = lp(rg.standard_normal(N), 3) * np.interp(t, [18.79, 18.8, 19.2, 20., 20.01], [0, .02, .05, .09, 0]); a += rain * .5   # home: only the rain
a = np.tanh(a * .9) * .8; w = wave.open(o, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a[:int(T * R)] * 32000).astype(np.int16).tobytes()); w.close()
