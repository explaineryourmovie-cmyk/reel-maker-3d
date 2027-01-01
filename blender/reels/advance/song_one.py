"""The song of ADVANCE as ONE song: its own speed, its own order, two joins, both on a phrase line (16 beats = 8.585 s). Only turned down under the lines, never stopped, sped up or pitched.
    python3 song_one.py <song> <folder with the voices> <out.wav>        prints where every phrase starts and how well the joins fit"""
import os, subprocess, sys
import numpy as np
SR = 48000; D = 34.447; BT = 8.585 / 16; START = 19.267; DROP = D - START      # the first drop of the song and of the reel
P = lambda k: D + k * 16 * BT      # phrase k after the first drop: 0-4 loud, 4-8 quiet and build, 8-12 loud, 12-14 the outro with its last note
PARTS = [(START, P(1)), (P(7), P(9)), (P(13), P(14) + 1.0)]      # to the end of the first loud phrase | the build and the second drop in one piece | the end
R1 = P(1) - START; R2 = R1 + 16 * BT; R3 = R2 + 16 * BT; END = R3 + 16 * BT + 2.4; KILL = R3 - 2 * BT; FINE = R3 + 6 * BT
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def fit(x, a, b, w=.030):
    """move the start of the next part by a few ms until its beat falls exactly where the beat of the part before would have come"""
    m = lambda t: np.abs(x[int(t * SR):int((t + 2 * BT) * SR)].mean(1)); smooth = lambda q: np.convolve(q, np.ones(240) / 240, 'same')[::24]; u = smooth(m(a)); u = np.maximum(0, np.diff(u)); best = max((float((u * np.maximum(0, np.diff(smooth(m(b + d))))[:len(u)]).sum()), d) for d in np.arange(-w, w, .001)); return best[1]
def song(x):
    n = int(END * SR); y = np.zeros((n, 2), np.float32); t = 0.; f = int(.012 * SR); prev = None
    for a, b in PARTS:
        i = int(round(t * SR)); s = x[int(a * SR) - (f if prev else 0):int(b * SR) + f].copy(); j = i - (f if prev else 0)
        if prev: s[:2 * f] *= np.linspace(0, 1, 2 * f)[:, None] ** .5
        s[-2 * f:] *= np.linspace(1, 0, 2 * f)[:, None] ** .5; s = s[:n - j]; y[j:j + len(s)] += s; t += b - a; prev = b
    return y
def build(f, vo):
    """the song with its volume curve, and the voices: two tracks of the same length"""
    x = load(f)
    for i in (1, 2): a, b = PARTS[i]; d = fit(x, PARTS[i - 1][1], a); print('join %d: next part moved %+.0f ms' % (i, d * 1000)); PARTS[i] = (a + d, b + d)
    y = song(x); T = np.arange(len(y)) / SR; lin = lambda *k: np.interp(T, [q[0] for q in k], [q[1] for q in k])
    # dad's last line: dad_last.wav replaces the old "I'm fine, son." if it is there; he puts the crown right 43.5-45.5 s, then his head sinks
    new = os.path.exists(vo + '/dad_last.wav'); last = load(vo + ('/dad_last.wav' if new else '/king_fine.mp3')); SAY = 43.60 if new else FINE; act = lambda q: np.sqrt((q[abs(q).max(1) > .15 * abs(q).max()] ** 2).mean()); last = last * (act(load(vo + '/king_fine.mp3')) / act(last) if new else 1.)      # as loud as the old line
    e = abs(last).max(1); e = np.where(e > .08 * e.max())[0]; ln = (e[-1] - e[0]) / SR if new else 1.; print('last line %.2f-%.2f s' % (SAY, SAY + ln))
    g = lin((0, 1), (10.1, 1), (10.5, .62), (11., .18), (DROP - .04, .166), (DROP - .033, 1.03), (R2 - 1.15, 1), (R2 - .85, .42), (R2 - .02, .42), (R2, .80), (R2 + .75, .80), (R2 + 1., 1), (KILL - .12, 1), (KILL, .16), (R3 - .10, .16), (R3, 1.2), (SAY - .3, 1.2), (SAY, .42 if new else .72), (SAY + ln, .42 if new else .72), (SAY + ln + .4, 1.2), (R3 + 16 * BT + .7, 1.2), (R3 + 16 * BT + .98, 0))
    mix = np.zeros_like(y)
    def at(v, t, k): i = int(t * SR); v = v[:len(mix) - i]; mix[i:i + len(v)] += v * k * .80
    on = lambda v: int(np.argmax(abs(v).max(1) > .08 * abs(v).max())) / SR
    at(load(vo + '/king_P1.mp3')[:int(4.75 * SR)], 10.5, 1.8); at(load(vo + '/boy_advance.mp3'), R2 - .72, 1.7); at(last, SAY - on(last), 2.3 if new else 1.5)
    return y * g[:, None], mix / .80
def main(f, vo, out):
    y, v = build(f, vo); mix = y * .72 + v * .80
    mix[:] = np.tanh(mix * 1.05) * .97; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True)
    print('drop %.2f | join, quiet build %.2f | HE SAID ADVANCE, second drop %.2f | the cut %.2f | outro %.2f | I\'M FINE %.2f | end %.2f' % (DROP, R1, R2, KILL, R3, FINE, END))
    for t, n in ((R1, 'join 1'), (R3, 'join 2')): e = [20 * np.log10(np.sqrt((y[int((t + a) * SR):int((t + a + .1) * SR)] ** 2).mean()) + 1e-6) for a in (-.4, -.3, -.2, -.1, 0, .1, .2, .3)]; print(n, ['%.0f' % v for v in e])
if __name__ == '__main__': main(*sys.argv[1:4])
