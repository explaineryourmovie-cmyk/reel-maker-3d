"""Fits any song to GET UP!: finds its beat, its drops and its soft parts, and writes them to a small file the edit reads.
    python3 edit_song.py <song file> <out.json> [--d1 s] [--d2 s] [--soft s] [--end s] [--beat s]      (an option overrules what was found)
Then: edit_sound.py <out.json> ... and edit_join.py ... --song <out.json>. The drops are found by loudness, so listen once before a final render."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
SR = 22050; HOP = 110; FR = SR / HOP
def curve(x, lo=None, hi=None):
    if hi: x = sosfilt(butter(4, hi, fs=SR, output='sos'), x)
    n = len(x) // HOP; return np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)
def mean(e, a, z): a, z = max(0, int(a * FR)), max(1, int(z * FR)); return 20 * np.log10(e[a:z].mean() + 1e-6) if z > a and a < len(e) else -120.
def beat(x, a, z):
    """tempo from the loud part a-z: the spacing at which its attacks repeat, checked up to 32 beats away so it is exact"""
    w = 1024; y = x[int(a * SR):int(z * SR)]; k = (len(y) - w) // HOP; f = np.stack([y[i * HOP:i * HOP + w] for i in range(k)]) * np.hanning(w); m = np.log1p(30 * abs(np.fft.rfft(f))); o = np.maximum(0, np.diff(m, axis=0)).sum(1); o -= np.convolve(o, np.ones(80) / 80, 'same')
    ac = np.fft.irfft(abs(np.fft.rfft(o, 2 * len(o))) ** 2)[:len(o)]; ac /= np.arange(len(o), 0, -1); g = np.arange(60 / 175, 60 / 84, .0001); L = np.arange(len(ac))
    coarse = np.array([np.mean([np.interp(q * j * FR, L, ac) for j in (1, 2, 4, 8)]) for q in g]) * np.exp(-.5 * (np.log2(.5 / g) / .6) ** 2); b = g[int(np.argmax(coarse))]
    js = [j for j in (4, 8, 16, 24, 32) if j * b * FR < len(ac) * .7]; h = np.arange(b * .985, b * 1.015, .00005); return float(h[int(np.argmax([sum(np.interp(q * j * FR, L, ac) for j in js) for q in h]))])
def fit(path, **over):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); T = len(x) / SR; low, al = curve(x, hi=150), curve(x); top = 20 * np.log10(np.percentile(low, 95))
    # a drop = the bass was away for a moment and then stays loud
    c = []
    for t in np.arange(3, T - 7, .05):
        after = mean(low, t, t + 6)
        if after > top - 9: c.append((after - max(mean(low, t - 1.0, t - .05), top - 40) + .4 * (mean(al, t, t + 6) - mean(al, t - 8, t - 1)), t))
    c.sort(reverse=True); drops = []
    for v, t in c:
        if all(abs(t - q) > 9 for _, q in drops): drops.append((v, t))
    def edge(t):                                                                       # exact first kick
        t = max(np.arange(max(1, t - 1.2), t + 1.2, .02), key=lambda q: mean(low, q, q + .5) - max(mean(low, q - .4, q - .02), top - 25)); a = int((t - .3) * SR); y = abs(sosfilt(butter(3, 200, fs=SR, output='sos'), x[a:a + int(.7 * SR)])); return (a + int(np.argmax(y > .5 * y.max()))) / SR - .004
    dr = [(round(float(v), 1), round(float(edge(t)), 3)) for v, t in drops[:6]]; best = sorted(t for v, t in dr[:2]) if len(dr) > 1 else [dr[0][1]] * 2
    d1, d2 = over.get('d1') or best[0], over.get('d2') or best[1]; b = over.get('beat') or beat(x, d1, min(T, d1 + 30))
    soft = [(mean(al, t, t + 9.5) + (0 if t + 9.5 < d1 else 6) + (12 if t > T - 14 or mean(al, t, t + 1) < mean(al, t, t + 9.5) - 9 else 0), t) for t in np.arange(0, T - 9.5, .25) if mean(al, t, t + 9.5) > -45]; q = min(soft)[1]
    later = [(mean(al, t, t + 5), t) for t in np.arange(d2 + 6, T - 5.2, .25) if mean(al, t, t + 5) > -40]; e = min(later)[1] if later else q
    return dict(file=os.path.abspath(path), beat=round(b, 5), d1=round(d1, 3), d2=round(d2, 3), soft=round(float(over.get('soft', q)), 2), build=round(over.get('build') or d1 - .03, 3), end=round(float(over.get('end', e)), 2)), dr, T
if __name__ == '__main__':
    A = sys.argv; o = {k: float(A[A.index('--' + k) + 1]) for k in ('d1', 'd2', 'soft', 'end', 'beat', 'build') if '--' + k in A}; r, dr, T = fit(A[1], **o); json.dump(r, open(A[2], 'w'), indent=1); print('%.1f s, %.1f BPM' % (T, 60 / r['beat']), r); print('drops found (strength, second):', dr)
