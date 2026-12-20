#!/usr/bin/env python3
"""Stickman motion tracker for a REF video (no ML; stickmen break MediaPipe).
Per frame: the white hero (bright, low-saturation blob) -> box, height % of frame, centre, and a thinned skeleton
(endpoints = head / hands / feet, plus lean angle); every other figure blob -> count + mean size.
usage: python3 -I stick_track.py ref.mp4 out.json [--mask 0.78,0.82] [--every 1] [--overlay out.mp4]
Output feeds: camera framing targets (hero size/pos per t), acting keys (pose endpoints per t), clarity checker."""
import cv2, numpy as np, json, sys
a = sys.argv[1:]; src, dst = a[0], a[1]
mk = [float(v) for v in a[a.index('--mask') + 1].split(',')] if '--mask' in a else [0.78, 0.82]
every = int(a[a.index('--every') + 1]) if '--every' in a else 1
ov = a[a.index('--overlay') + 1] if '--overlay' in a else None
cap = cv2.VideoCapture(src); fps = cap.get(5) or 30; W, H = 360, 640; out = []; vw = None; i = -1
while True:
    ok, fr = cap.read(); i += 1
    if not ok: break
    if i % every: continue
    fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA); hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    v, s = hsv[..., 2], hsv[..., 1]
    hero = ((v > 200) & (s < 45)).astype(np.uint8); hero[int(H * mk[0]):int(H * mk[1])] = 0
    red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (s > 120) & (v > 90)  # blindfold bands split the white body: bridge them
    hero = cv2.morphologyEx(hero, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    near = cv2.dilate(hero, np.ones((9, 9), np.uint8)) > 0; hero = (hero | (red & near)).astype(np.uint8)
    hero = cv2.morphologyEx(hero, cv2.MORPH_CLOSE, np.ones((9, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(hero)
    best = None
    for k in range(1, n):
        x, y, w, h, ar = st[k]
        if h > H * 0.05 and h > 1.6 * w and ar > 40 and (best is None or ar > st[best][4]): best = k
    row = {'t': round(i / fps, 3)}
    if best is not None:
        x, y, w, h, ar = [int(q) for q in st[best]]; m = (lab == best).astype(np.uint8) * 255
        sk = cv2.ximgproc.thinning(m); ys, xs = np.nonzero(sk); ends = []
        for yy, xx in zip(ys, xs):
            nb = sk[max(yy - 1, 0):yy + 2, max(xx - 1, 0):xx + 2]
            if (nb > 0).sum() == 2: ends.append([round(xx / W, 3), round(yy / H, 3)])
        top = [round(float(xs[ys.argmin()]) / W, 3), round(ys.min() / H, 3)] if len(ys) else None
        bot = [round(float(xs[ys.argmax()]) / W, 3), round(ys.max() / H, 3)] if len(ys) else None
        lean = float(np.degrees(np.arctan2(top[0] - bot[0], bot[1] - top[1]))) if top else 0
        ring = cv2.dilate(m, np.ones((15, 15), np.uint8)) - cv2.dilate(m, np.ones((5, 5), np.uint8))
        con = float(v[m > 0].mean()) - float(v[ring > 0].mean()) if ring.any() else 0
        row.update(hero={'con': round(con, 1), 'x': round((x + w / 2) / W, 3), 'y': round((y + h / 2) / H, 3), 'h': round(h / H, 3), 'w': round(w / W, 3),
                         'top': top, 'feet': bot, 'lean': round(lean, 1), 'ends': ends[:8]})
        if ov is not None:
            cv2.rectangle(fr, (x, y), (x + w, y + h), (0, 255, 0), 1)
            for e in ends: cv2.circle(fr, (int(e[0] * W), int(e[1] * H)), 3, (0, 0, 255), -1)
    figs = (((v > 70) & (s > 25) & (s < 140))).astype(np.uint8); figs[int(H * mk[0]):int(H * mk[1])] = 0
    n2, _, st2, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(figs, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)))
    hs = [st2[k][3] for k in range(1, n2) if st2[k][3] > H * 0.04 and st2[k][3] > 1.5 * st2[k][2]]
    row['figs'] = {'n': len(hs), 'h_med': round(float(np.median(hs)) / H, 3) if hs else 0}
    out.append(row)
    if ov is not None:
        if vw is None: vw = cv2.VideoWriter(ov, cv2.VideoWriter_fourcc(*'mp4v'), fps / every, (W, H))
        vw.write(fr)
json.dump({'src': src, 'fps': fps, 'every': every, 'frames': out}, open(dst, 'w'))
got = sum(1 for r in out if 'hero' in r); print(f'{len(out)} frames, hero found in {got}')
