#!/usr/bin/env python3
"""Visuals clarity checker: OUR frames vs the REF per time window, numbers only (no AI).
For each frame pair at the same t: hero height % of frame, hero contrast vs its surroundings (brightness gap),
hero screen position, and frame clutter (edge density). Uses stick_track's detector on both, so it works for any
white-hero stickman ref; for another style pass --hero_v/--hero_s thresholds.
usage: python3 -I clarity_check.py ours.mp4 ref.mp4 [--win 1.0] [--size_tol 0.25] -> per-window table + PASS/FAIL
FAIL rows: hero smaller OR bigger than ref by more than size_tol (bigger = zoomed in / cramped, dad-shoes 2026-12-21: ours
28% of frame height vs his 21% read as zoomed in), contrast lower than ref, hero lost while ref shows him,
or clutter > 1.3x ref."""
import cv2, numpy as np, sys
a = sys.argv[1:]; win = float(a[a.index('--win') + 1]) if '--win' in a else 1.0; tol = float(a[a.index('--size_tol') + 1]) if '--size_tol' in a else 0.25
HV = int(a[a.index('--hero_v') + 1]) if '--hero_v' in a else 200; HS = int(a[a.index('--hero_s') + 1]) if '--hero_s' in a else 45
W, H = 360, 640
def measure(path):
    cap = cv2.VideoCapture(path); fps = cap.get(5) or 30; rows = []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % 3 == 0:
            fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA); hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV); v, s = hsv[..., 2], hsv[..., 1]
            m = ((v > HV) & (s < HS)).astype(np.uint8); m[int(H * .78):int(H * .82)] = 0
            n, lab, st, _ = cv2.connectedComponentsWithStats(m); best = None
            for k in range(1, n):
                x, y, w, h, ar = st[k]
                if h > H * 0.05 and h > 1.6 * w and ar > 40 and (best is None or ar > st[best][4]): best = k
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); clutter = float((cv2.Canny(g, 60, 140) > 0).mean())
            r = {'t': i / fps, 'clutter': clutter}
            if best is not None:
                hm = (lab == best).astype(np.uint8); ring = cv2.dilate(hm, np.ones((15, 15), np.uint8)) - cv2.dilate(hm, np.ones((5, 5), np.uint8))
                r.update(h=st[best][3] / H, x=(st[best][0] + st[best][2] / 2) / W, con=float(v[hm > 0].mean() - v[ring > 0].mean()))
            rows.append(r)
        i += 1
    return rows
O, R = measure(a[0]), measure(a[1]); T = max(r['t'] for r in R); t = 0; fails = 0
print(' window | hero h ours/ref | contrast ours/ref | clutter ours/ref | verdict')
while t < T:
    o = [r for r in O if t <= r['t'] < t + win]; f = [r for r in R if t <= r['t'] < t + win]
    def med(rs, k): v = [r[k] for r in rs if k in r]; return float(np.median(v)) if v else None
    oh, rh, oc, rc = med(o, 'h'), med(f, 'h'), med(o, 'con'), med(f, 'con'); ocl, rcl = med(o, 'clutter'), med(f, 'clutter')
    bad = []
    if rh and not oh: bad.append('hero lost')
    if rh and oh and oh < rh * (1 - tol): bad.append('hero small')
    if rh and oh and oh > rh * (1 + tol): bad.append('hero big (zoomed in, pull camera back %d%%)' % round(100 * (1 - rh / oh)))
    if rc and oc is not None and oc < rc - 5: bad.append('low contrast')
    if rcl and ocl and ocl > rcl * 1.3: bad.append('cluttered')
    fails += bool(bad)
    fmt = lambda x, p='%.2f': (p % x) if x is not None else '-'
    print(f' {t:5.1f}s | {fmt(oh)}/{fmt(rh)} | {fmt(oc, "%.0f")}/{fmt(rc, "%.0f")} | {fmt(ocl, "%.3f")}/{fmt(rcl, "%.3f")} | {"FAIL " + ", ".join(bad) if bad else "ok"}')
    t += win
print('PASS' if not fails else f'FAIL ({fails} windows)'); sys.exit(1 if fails else 0)
