"""Does this beat length really fit the song? python3 beat_drift.py <song> <beat in s> <second of the drop> [from] [to]
Prints the best beat length, then where the hi-hats sit on your grid, 8 beats at a time. Equal numbers = the grid fits; growing numbers = it drifts."""
import subprocess, sys, numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 22050


def onsets(song):
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', song, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
    y = sosfiltfilt(butter(4, [4000, 10000], 'band', fs=SR, output='sos'), x)
    e = np.log(np.sqrt(np.convolve(y ** 2, np.ones(110) / 110, 'same'))[::55] + 3e-3)
    o = np.zeros(len(e)); o[2:-2] = np.maximum(0, e[4:] - e[:-4]); return np.arange(len(o)) * 55 / SR, o


def fold(t, o, beat):
    h = np.bincount(((t / beat) % 1 * 50).astype(int) % 50, o, 50); return h + .6 * np.roll(h, 1) + .6 * np.roll(h, -1)


if __name__ == '__main__':
    song, beat, drop = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); t, o = onsets(song)
    a, b = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (drop, min(t[-1], drop + 45))
    m = (t >= a) & (t < b); grid = np.arange(beat * .985, beat * 1.015, .0001)
    print('best beat length %.4f s (yours %.4f)' % (max(grid, key=lambda p: fold(t[m] - a, o[m], p).max()), beat))
    for k in range(0, int((b - a) / beat) - 7, 8):
        t0 = a + k * beat; q = (t >= t0) & (t < t0 + 8 * beat); i = int(fold(t[q] - drop, o[q], beat).argmax())
        print('beat %3d: %+4d ms' % (round((t0 - drop) / beat), ((i + .5) / 50 - (i > 25)) * beat * 1000))
