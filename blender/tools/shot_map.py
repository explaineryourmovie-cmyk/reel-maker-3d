#!/usr/bin/env python3
"""Hard-cut detector for a reference reel (CPU only).
usage: python3 -I shot_map.py ref.mp4 out.json [--thr X]
Score per frame = HSV-histogram distance (Bhattacharyya) + mean abs grey diff (0..1), on 160 px frames.
Cut where score > adaptive threshold (local median + k*MAD over +-1 s, k = --thr, default 6) and is the local
peak and the change persists 4 frames (no flashes); shots shorter than 0.4 s are merged. Writes {"fps","duration","cuts":[sec],"shots":[{"i","start","end"}]}
and prints the cuts as one comma list (the 3rd arg of ref_camplan.py)."""
import json, sys, numpy as np, cv2
a = sys.argv[1:]; K = float(a[a.index('--thr') + 1]) if '--thr' in a else 6.0; MIN_SHOT = 0.4
cap = cv2.VideoCapture(a[0]); fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
hd, gd, hs, prev_h, prev_g = [], [], [], None, None
while True:
    ok, f = cap.read()
    if not ok: break
    f = cv2.resize(f, (160, int(160 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    if prev_h is not None:
        hd.append(cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA)); gd.append(float(np.mean(np.abs(g - prev_g))))
    prev_h, prev_g = h, g; hs.append(h)
cap.release()
n = len(hd) + 1; dur = n / fps
s = np.array(hd) + 2.0 * np.array(gd)  # score of transition into frame i+1
persist = lambda fr: cv2.compareHist(hs[fr - 1], hs[min(fr + 4, n - 1)], cv2.HISTCMP_BHATTACHARYYA)
W = max(3, int(round(fps))); cand = []
for i in range(len(s)):
    lo, hi = max(0, i - W), min(len(s), i + W + 1); win = np.delete(s[lo:hi], i - lo)
    med = np.median(win); mad = np.median(np.abs(win - med)) + 1e-3
    if s[i] > med + K * mad and s[i] > 0.15 and s[i] == s[lo:hi].max(): cand.append((i + 1, s[i]))
cand = [(fr, sc) for fr, sc in cand if persist(fr) > 0.4 * hd[fr - 1]]  # drop 1-3 frame flashes
cuts = []  # enforce min shot length, keep the stronger cut when two are too close
for fr, sc in cand:
    t = fr / fps
    if t < MIN_SHOT or dur - t < MIN_SHOT: continue
    if cuts and t - cuts[-1][0] < MIN_SHOT:
        if sc > cuts[-1][1]: cuts[-1] = (t, sc)
        continue
    cuts.append((t, sc))
cuts = [round(t, 3) for t, _ in cuts]; edges = [0.0] + cuts + [round(dur, 3)]
out = {'fps': fps, 'duration': round(dur, 3), 'cuts': cuts,
       'shots': [{'i': i, 'start': edges[i], 'end': edges[i + 1]} for i in range(len(edges) - 1)]}
json.dump(out, open(a[1], 'w'), indent=1)
print(','.join(f'{c:.3f}' for c in cuts))
