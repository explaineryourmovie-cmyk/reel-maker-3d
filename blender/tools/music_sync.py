#!/usr/bin/env python3
"""Find how a song sits inside a ref reel's audio, and render it on the ref timeline (CPU only).
usage: python3 -I music_sync.py ref.mp4 song.(mp3|wav) out.wav out.json
Speed search 0.80..1.20 step 0.005, then 0.001 around the best (speed = resample, pitch changes, like ffmpeg
asetrate) x waveform cross-correlation (scipy.signal.correlate, 8 kHz mono, normalised) on 5 ref windows.
ref(t) = song(speed * (t - offset)). out.wav = song at that speed on the ref timeline, 44.1 kHz stereo.
RULE sound from frame 1: trim = first time (floored to a ref frame) the ref audio or the aligned song gets above
-40 dBFS; out.wav already has that lead cut (length = ref duration - trim) -> CUT THE VIDEO BY THE SAME trim.
out.json: {"speed","offset","trim","ref_lead","song_lead","duration","windows":[{"t","lag_ms","corr"}],"ok"}
ok = every window corr > 0.6 and lag spread < 10 ms."""
import json, subprocess, sys, numpy as np
from scipy.signal import correlate
a = sys.argv[1:]; SR = 8000; OSR = 44100; WIN = 3.0

def load(path, sr, ch=1, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vn'] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, ch) if ch > 1 else x

def probe(path, entry):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', entry, '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return r.split('\n')[0]

def lead(x, sr):  # first time a 20 ms frame gets above -40 dBFS (RMS)
    n = int(sr * 0.02); m = len(x) // n
    if m == 0: return 0.0
    db = 20 * np.log10(np.sqrt(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1)) + 1e-9)
    hit = np.nonzero(db > -40)[0]
    return float(hit[0] * n / sr) if len(hit) else 0.0

ref = load(a[0], SR); song = load(a[1], SR); rdur = len(ref) / SR
try: num, den = probe(a[0], 'stream=r_frame_rate').split('/'); fps = float(num) / float(den)
except Exception: fps = 30.0
L = int(WIN * SR)
def place(t_lo):  # 5 windows spread over [t_lo, end of ref]
    return [(t0, ref[int(t0 * SR):int(t0 * SR) + L]) for t0 in np.linspace(t_lo, rdur - WIN - 0.3, 5)]
wins = place(0.5)
ts = np.arange(len(song)) / SR

def match(speed):  # per window: (window start t, offset s, normalised corr)
    y = np.interp(np.arange(0, len(song) / speed) * speed / SR, ts, song).astype(np.float32)
    e = np.concatenate([[0], np.cumsum(y.astype(np.float64) ** 2)]); loc = np.sqrt(e[L:] - e[:-L]) + 1e-6
    res = []
    for t0, w in wins:
        c = correlate(y, w, mode='valid', method='fft') / (loc[:len(y) - L + 1] * (np.linalg.norm(w) + 1e-6))
        k = int(np.argmax(c)); d = 0.0
        if 0 < k < len(c) - 1:  # parabolic sub-sample peak
            den_ = c[k - 1] - 2 * c[k] + c[k + 1]; d = 0.5 * (c[k - 1] - c[k + 1]) / den_ if den_ else 0.0
        res.append((t0, t0 - (k + d) / SR, float(c[k])))
    return res

def score(r):
    offs = np.array([o for _, o, _ in r]); return np.mean([c for _, _, c in r]) - 2.0 * min(np.ptp(offs), 0.2)

best = max(np.arange(0.80, 1.2001, 0.005), key=lambda s: score(match(s)))
best = max(np.arange(best - 0.005, best + 0.0051, 0.001), key=lambda s: score(match(s)))
# windows again, spread over the part of the ref where the song plays; then fix residual drift (lag slope vs t)
wins = place(max(0.3, float(np.median([o for _, o, _ in match(best)])) + 0.3))
for _ in range(2):
    r = match(best); t_, o_ = np.array([[t0, o] for t0, o, _ in r]).T
    best = float(best * (1 - np.polyfit(t_, o_, 1)[0])) if np.ptp(o_) < 0.05 else best
r = match(best); offs = np.array([o for _, o, _ in r]); offset = float(np.median(offs)); spread = float(np.ptp(offs)) * 1000

# render: song at speed (asetrate = resample, pitch follows), placed at offset on the ref timeline
y = load(a[1], OSR, 2, af=f'aresample={OSR},asetrate={OSR * best:.3f},aresample={OSR}')
n = int(round(rdur * OSR)); out = np.zeros((n, 2), np.float32); k = int(round(offset * OSR))
src = y[max(0, -k):]; dst0 = max(0, k); m = max(0, min(len(src), n - dst0)); out[dst0:dst0 + m] = src[:m]
ref_lead = lead(ref, SR); song_lead = lead(out.mean(axis=1), OSR)
trim = np.floor(max(ref_lead, song_lead) * fps + 1e-6) / fps
out = out[int(round(trim * OSR)):]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(OSR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', a[2]],
               input=np.clip(out, -1, 1).tobytes(), check=True)
ws = [{'t': round(t0, 3), 'lag_ms': round(o * 1000, 2), 'corr': round(c, 3)} for t0, o, c in r]
ok = bool(all(w['corr'] > 0.6 for w in ws) and spread < 10)
res = {'speed': round(float(best), 5), 'offset': round(offset, 4), 'trim': round(float(trim), 4), 'ref_lead': round(ref_lead, 3),
       'song_lead': round(song_lead, 3), 'duration': round(len(out) / OSR, 3), 'fps': fps, 'lag_spread_ms': round(spread, 2), 'windows': ws, 'ok': ok}
json.dump(res, open(a[3], 'w'), indent=1)
print(f"speed {res['speed']} offset {res['offset']} s trim {res['trim']} s (cut the video by it) spread {res['lag_spread_ms']} ms ok={ok}")
for w in ws: print(f"  t={w['t']:6.2f}  lag {w['lag_ms']:8.2f} ms  corr {w['corr']:.3f}")
