#!/usr/bin/env python3
"""Edit-trick detector (CPU only, free). Finds the EDITING tricks that make a ref feel "edited, not just animated",
lines each one up with the music beats, and (with a 2nd video) lists the tricks our render is missing.

usage: python3 -I edit_tricks.py ref.mp4 out_dir [--ours our.mp4] [--beats beats.json]

Per frame (180x320 grey): global camera motion (LK + partial affine: pan x/y, zoom, roll), subject motion
(dense flow minus the camera model, 95th pct = limbs), sharpness, brightness, black/white share, colour change.
Tricks found:
  speed_ramp   subject motion drops <55 % of the shot's normal for >=0.2 s, then comes back (slow-mo then normal)
  freeze       picture stops dead (no motion) inside a moving shot (stutter / hold frame)
  impact       1-8 frames of near pure black+white (silhouette / speed-line frame)
  flash        brightness spike for <=6 frames (white flash)
  cut          hard cut (colour jump that persists)
  zoom_punch   >=7 % size change in <=3 frames (punch-in / punch-out)
  push / pull  steady zoom in / out over >=0.4 s
  whip         very fast pan (blurred), usually across a cut
  swing_back   camera pan reverses direction: it lets the subject run off, then comes back to him
  roll         camera tilts (dutch) >=3 deg inside a shot
  shake        jittery camera (high-frequency pan) for >=0.3 s
Each trick gets its nearest beat + offset (picture leads the beat when offset < 0).
Out: out_dir/tricks.json, TRICKS.md (timeline in words), tricks_sheet.jpg (a frame per trick, labelled);
with --ours also MISSING.md + missing.json (ref tricks with no same trick in ours within +-0.35 s)."""
import json, os, subprocess, sys, tempfile
import numpy as np, cv2

W, H = 180, 320
MOVING = 0.03  # subject motion of a running shot (ref race 0.035-0.068, standing/talking 0.006-0.02)


def measure(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    rows, prev, prev_h, thumbs = [], None, None, []
    while True:
        ok, fr = cap.read()
        if not ok: break
        small = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
        r = {'luma': float(g.mean()) / 255, 'sat': float(hsv[..., 1].mean()) / 255,
             'bw': float(((g < 40) | (g > 215)).mean()), 'white': float((g > 215).mean()),
             'sharp': float(cv2.Laplacian(g, cv2.CV_32F).var()),
             'tx': 0.0, 'ty': 0.0, 'sc': 1.0, 'rot': 0.0, 'subj': 0.0, 'gd': 0.0, 'hd': 0.0, 'ok': 0}
        if prev is not None:
            r['hd'] = float(cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA))
            r['gd'] = float(np.mean(cv2.absdiff(g, prev))) / 255
            p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 5)
            M = None
            if p0 is not None and len(p0) >= 12:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(15, 15), maxLevel=3)
                good = st.ravel() == 1
                if good.sum() >= 10:
                    M, inl = cv2.estimateAffinePartial2D(p0[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=1.5)
            if M is not None:
                s = float(np.hypot(M[0, 0], M[1, 0]))
                r.update(tx=float(M[0, 2] + (s - 1) * W / 2) / W, ty=float(M[1, 2] + (s - 1) * H / 2) / H, sc=s,
                         rot=float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), ok=1)
                # subject motion = dense flow minus what the camera explains
                a, b = cv2.resize(prev, (W // 2, H // 2)), cv2.resize(g, (W // 2, H // 2))
                fl = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 2, 9, 2, 5, 1.1, 0)
                yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32) * 2
                M2 = M.copy()
                px = M2[0, 0] * xx + M2[0, 1] * yy + M2[0, 2] - xx
                py = M2[1, 0] * xx + M2[1, 1] * yy + M2[1, 2] - yy
                res = np.hypot(fl[..., 0] * 2 - px, fl[..., 1] * 2 - py)
                r['subj'] = float(np.percentile(res, 97)) / W
        r['hist'] = h
        rows.append(r)
        if len(rows) % 3 == 1: thumbs.append((len(rows) - 1, small))
        prev, prev_h = g, h
    return fps, rows, dict(thumbs)


def smooth(x, n):
    if n <= 1: return np.asarray(x, float)
    k = np.ones(n) / n; return np.convolve(np.pad(x, (n // 2, n - 1 - n // 2), mode='edge'), k, mode='valid')


def runs(mask, minlen=1):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]: j += 1
            if j - i + 1 >= minlen: out.append((i, j))
            i = j + 1
        else: i += 1
    return out


def detect(fps, rows):
    n = len(rows); A = lambda k: np.array([r[k] for r in rows], float)
    luma, bw, white, hd, gd, sharp = A('luma'), A('bw'), A('white'), A('hd'), A('gd'), A('sharp')
    tx, ty, sc, rot, subj, ok = A('tx'), A('ty'), A('sc'), A('rot'), A('subj'), A('ok')
    ev = []
    add = lambda kind, f0, f1, **kw: ev.append(dict(kind=kind, t=round(f0 / fps, 3), end=round(f1 / fps, 3), **kw))
    # impact frames + flashes (short special frames)
    imp = (bw > 0.88) & ((white > 0.35) & (white < 0.97))
    imp_runs = [(i, j) for i, j in runs(imp) if j - i + 1 <= 8]
    for i, j in imp_runs: add('impact', i, j, frames=j - i + 1, look='black on white' if white[i] > 0.5 else 'white on black')
    base = np.array([np.median(luma[max(0, i - 15):i + 16]) for i in range(n)])
    fl = (luma - base > 0.18)
    for i, j in runs(fl):
        if j - i + 1 <= 8 and not any(a <= i <= b + 1 or a <= j <= b + 1 for a, b in imp_runs):
            add('flash', i, j, frames=j - i + 1, peak=round(float(luma[i:j + 1].max()), 2))
    special = np.zeros(n, bool)
    for i, j in imp_runs: special[max(0, i - 1):j + 2] = True
    for e in ev:
        if e['kind'] == 'flash': special[int(e['t'] * fps) - 1:int(e['end'] * fps) + 2] = True
    # hard cuts: colour jump that persists, not inside a special frame
    sc_ = hd + gd * 2
    cuts = []
    for i in range(1, n):
        loc = sc_[max(1, i - int(fps)):i + int(fps)]
        thr = np.median(loc) + 6 * (np.median(np.abs(loc - np.median(loc))) + 1e-3)
        if sc_[i] > max(thr, 0.25) and sc_[i] == sc_[max(1, i - 3):i + 4].max() and not special[i]:
            if not cuts or i - cuts[-1] > fps * 0.3: cuts.append(i)
    # a cut out of a special frame also counts (impact -> next shot)
    for i, j in imp_runs:
        if j + 1 < n: cuts.append(j + 1)
        if i > 0: cuts.append(i)
    # a flash that hides a scene change = flash transition; the fade back out of it is not a second cut
    flashes = [e for e in ev if e['kind'] == 'flash']
    for e in flashes:
        i, j = int(round(e['t'] * fps)), int(round(e['end'] * fps))
        b0, b1 = max(0, i - 2), min(n - 1, j + int(fps * 0.4))
        e['hides_cut'] = bool(rows[b0]['hist'] is not None and cv2.compareHist(rows[b0]['hist'], rows[b1]['hist'], cv2.HISTCMP_BHATTACHARYYA) > 0.35)
        cuts = [c for c in cuts if not (i - 2 <= c <= j + int(fps * 0.6))]
    cuts = sorted(set(cuts)); cuts = [c for k, c in enumerate(cuts) if k == 0 or c - cuts[k - 1] > fps * 0.2]
    for c in cuts: add('cut', c, c)
    bounds = sorted(set(cuts + [int(round((e['t'] + e['end']) / 2 * fps)) for e in flashes if e.get('hides_cut')]))
    shots = [0] + bounds + [n]
    shots = [(a, b) for a, b in zip(shots[:-1], shots[1:]) if b - a >= 3]
    # camera curves (camera-only frames: drop cut frames + special frames)
    good = ok.astype(bool) & ~special
    for c in cuts: good[max(0, c - 1):c + 2] = False
    z = np.where(good, np.log(np.clip(sc, 0.5, 2)), 0); pxs = np.where(good, tx, 0); rr = np.where(good, rot, 0)
    w = max(3, int(fps * 0.2))
    zs, ps = smooth(z, w), smooth(pxs, w)
    for a, b in shots:
        seg = slice(a + 1, b - 1)
        if b - a < fps * 0.3: continue
        # zoom punch: big size change in <=3 frames
        for i in range(a + 1, b - 3):
            if good[i:i + 3].all():
                d = z[i:i + 3].sum()
                if abs(d) > np.log(1.07):
                    add('zoom_punch', i, i + 2, amount=f"{(np.exp(d) - 1) * 100:+.0f}%"); break
        # steady push / pull
        for sgn, kind in ((1, 'push'), (-1, 'pull')):
            m = np.zeros(n, bool); m[seg] = sgn * zs[seg] > 0.0025
            for i, j in runs(m, int(fps * 0.4)):
                add(kind, i, j, amount=f"{(np.exp(z[i:j + 1].sum()) - 1) * 100:+.0f}%",
                    speed=f"{abs(np.exp(z[i:j + 1].sum()) - 1) * 100 / ((j - i + 1) / fps):.0f}%/s")
        # pan swing-back: smoothed pan reverses with real speed on both sides
        p = ps[a:b]; mag = 0.006
        sign = np.where(p > mag, 1, np.where(p < -mag, -1, 0))
        legs = [(i, j, sign[i]) for v in (1, -1) for i, j in runs(sign == v, max(3, int(fps * 0.2)))]
        legs.sort()
        for (i0, j0, s0), (i1, j1, s1) in zip(legs[:-1], legs[1:]):
            if s0 != s1 and i1 - j0 < fps * 0.6:
                add('swing_back', a + i0, a + j1, note='pan ' + ('left->right' if s1 > 0 else 'right->left'),
                    turn=round((a + i1) / fps, 3))
        # roll (dutch)
        cr = np.cumsum(rr[a:b]); span = float(cr.max() - cr.min())
        if span >= 3:
            k0, k1 = sorted((int(np.argmin(cr)), int(np.argmax(cr))))
            add('roll', a + k0, a + k1, amount=f"{span:.0f} deg")
        # shake: jitter = pan minus its smooth curve
        jit = np.abs(pxs - smooth(pxs, max(3, int(fps * 0.25)))) + np.abs(np.where(good, ty, 0) - smooth(np.where(good, ty, 0), max(3, int(fps * 0.25))))
        m = np.zeros(n, bool); m[seg] = smooth(jit, 5)[seg] > 0.004
        for i, j in runs(m, int(fps * 0.3)): add('shake', i, j)
        # whip: very fast pan inside the shot
        m = np.zeros(n, bool); m[seg] = np.abs(pxs[seg]) > 0.06
        for i, j in runs(m, 2): add('whip', i, j)
        # speed ramp: subject motion falls well under the shot's normal and comes back
        s = smooth(subj, max(3, int(fps * 0.15)))
        ss = s[a + 2:b - 2]
        if len(ss) > fps * 0.8 and np.median(ss) > 0.004:
            norm = np.percentile(ss, 70)
            low = ss < norm * 0.55
            for i, j in runs(low, int(fps * 0.2)):
                i0, j0 = a + 2 + i, a + 2 + j
                slow = ss[i:j + 1].min() / norm
                if slow < 0.15 or norm < MOVING: continue   # character simply stops / stands = acting pause, not slow-mo
                back = j0 < b - 4
                into = i0 > a + 4
                # still frames (picture frozen) are a freeze, not slow-mo
                if gd[i0:j0 + 1].mean() < 0.002: add('freeze', i0, j0); continue
                add('speed_ramp', i0, j0, slowest=f"{slow * 100:.0f}% speed", norm=round(float(norm), 4),
                    shape=('slows' if into else 'starts slow') + (' then back to normal' if back else ' to the cut'))
    ev.sort(key=lambda e: (e['t'], e['kind']))
    return ev, {'tx': tx, 'sc': sc, 'subj': subj, 'luma': luma}


def beats_of(path, beats_json=None):
    if beats_json and os.path.exists(beats_json):
        d = json.load(open(beats_json)); return d.get('beats', []), d.get('hits', [])
    try:
        import librosa
        with tempfile.TemporaryDirectory() as td:
            wav = os.path.join(td, 'a.wav')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '22050', wav], check=True)
            y, sr = librosa.load(wav, sr=22050)
        if np.abs(y).max() < 1e-3: return [], []
        _, bf = librosa.beat.beat_track(y=y, sr=sr); beats = librosa.frames_to_time(bf, sr=sr)
        env = librosa.onset.onset_strength(y=y, sr=sr); on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units='frames')
        st = env[on]; hits = librosa.frames_to_time(on[st >= np.percentile(st, 85)], sr=sr) if len(st) else []
        return [round(float(b), 3) for b in beats], [round(float(h), 3) for h in hits]
    except Exception as e:
        print('no beats:', e); return [], []


def tag_beats(ev, beats, hits):
    for e in ev:
        if not beats: break
        for key, t in (('', e['t']),) + ((('end_', e['end']),) if e['kind'] in ('speed_ramp', 'push', 'pull', 'swing_back') else ()):
            b = min(beats, key=lambda x: abs(x - t)); e[key + 'beat_off'] = round(t - b, 3)
            if hits:
                h = min(hits, key=lambda x: abs(x - t))
                if abs(h - t) <= 0.12: e[key + 'on_hit'] = round(h, 3)


WHY = {'speed_ramp': 'slow-mo then back to speed = feels hand-edited, gives the moment weight',
       'impact': 'one-frame silhouette punch right before a drop / finish',
       'flash': 'white flash hides a jump and hits a sound', 'cut': 'hard cut', 'zoom_punch': 'instant punch-in on a hit',
       'push': 'camera moves in', 'pull': 'camera moves out', 'whip': 'fast blurred pan',
       'swing_back': 'camera lets the subject go past, then swings back to him', 'roll': 'dutch tilt for energy',
       'shake': 'handheld / impact shake', 'freeze': 'picture holds still (stutter / freeze)'}


def write_md(path, ev, fps, beats, title):
    L = [f'# Edit tricks: {title}', '', f'{len(ev)} tricks, {len(beats)} beats found. offset = trick time minus nearest beat '
         '(negative = picture leads the sound).', '', '| time | trick | detail | beat |', '|---|---|---|---|']
    for e in ev:
        det = ', '.join(f'{k} {v}' for k, v in e.items() if k in ('amount', 'speed', 'slowest', 'shape', 'look', 'frames', 'note', 'hides_cut'))
        bt = '' if 'beat_off' not in e else f"{e['beat_off']:+.2f}s" + (' HIT' if 'on_hit' in e else '')
        if 'end_beat_off' in e: bt += f" / end {e['end_beat_off']:+.2f}s" + (' HIT' if 'end_on_hit' in e else '')
        span = f"{e['t']:.2f}" + (f"-{e['end']:.2f}" if e['end'] - e['t'] > 0.05 else '')
        L.append(f"| {span} | {e['kind']} | {det} | {bt} |")
    kinds = {}
    for e in ev: kinds.setdefault(e['kind'], []).append(e)
    L += ['', '## Summary']
    for k, es in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
        offs = [e['beat_off'] for e in es if 'beat_off' in e]
        on = sum(abs(o) <= 0.1 for o in offs)
        L.append(f"- **{k}** x{len(es)}: {WHY.get(k, '')}" + (f"; {on}/{len(offs)} within 0.1 s of a beat" if offs else ''))
    open(path, 'w').write('\n'.join(L) + '\n')


def sheet(path, ev, thumbs, fps, n):
    keep = [e for e in ev if e['kind'] != 'cut'][:40]
    if not keep: return
    tiles = []
    for e in keep:
        f = min(int(((e['t'] + e['end']) / 2) * fps), n - 1); f -= f % 3; f = min(thumbs, key=lambda k: abs(k - f))
        im = thumbs[f].copy(); cv2.rectangle(im, (0, 0), (W, 34), (0, 0, 0), -1)
        cv2.putText(im, e['kind'], (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(im, f"{e['t']:.2f}-{e['end']:.2f}s", (4, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(im)
    cols = 8
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    grid = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    cv2.imwrite(path, grid, [cv2.IMWRITE_JPEG_QUALITY, 80])


def analyse(path, beats_json=None):
    fps, rows, thumbs = measure(path)
    ev, curves = detect(fps, rows)
    for r in rows: r.pop('hist', None)
    beats, hits = beats_of(path, beats_json)
    tag_beats(ev, beats, hits)
    return fps, rows, thumbs, ev, beats, hits


SAME = {'zoom_punch': {'zoom_punch', 'push'}, 'push': {'push', 'zoom_punch'}, 'pull': {'pull'},
        'flash': {'flash', 'impact'}, 'impact': {'impact'}, 'whip': {'whip', 'swing_back'}}


def missing(ref_ev, our_ev, tol=0.35):
    out = []
    for e in ref_ev:
        if e['kind'] == 'cut': continue
        ok = SAME.get(e['kind'], {e['kind']})
        hit = [o for o in our_ev if o['kind'] in ok and o['t'] <= e['end'] + tol and o['end'] >= e['t'] - tol]
        if not hit: out.append(e)
    return out


def main():
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    src, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
    bj = a[a.index('--beats') + 1] if '--beats' in a else None
    fps, rows, thumbs, ev, beats, hits = analyse(src, bj)
    json.dump({'video': src, 'fps': fps, 'frames': len(rows), 'beats': beats, 'hits': hits, 'tricks': ev},
              open(os.path.join(out, 'tricks.json'), 'w'), indent=1)
    write_md(os.path.join(out, 'TRICKS.md'), ev, fps, beats, os.path.basename(src))
    sheet(os.path.join(out, 'tricks_sheet.jpg'), ev, thumbs, fps, len(rows))
    print(open(os.path.join(out, 'TRICKS.md')).read())
    if '--ours' in a:
        ours = a[a.index('--ours') + 1]
        ofps, orows, othumbs, oev, ob, oh = analyse(ours)
        json.dump({'video': ours, 'fps': ofps, 'tricks': oev}, open(os.path.join(out, 'ours_tricks.json'), 'w'), indent=1)
        write_md(os.path.join(out, 'OURS_TRICKS.md'), oev, ofps, ob, os.path.basename(ours))
        miss = missing(ev, oev)
        json.dump(miss, open(os.path.join(out, 'missing.json'), 'w'), indent=1)
        L = [f'# Tricks the ref has that ours misses ({len(miss)})', '']
        L += [f"- {e['t']:.2f}-{e['end']:.2f} s **{e['kind']}**: {WHY.get(e['kind'], '')}"
              + (f" ({e.get('slowest') or e.get('amount') or e.get('look') or ''})") for e in miss]
        open(os.path.join(out, 'MISSING.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
