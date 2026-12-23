"""Automatic reel gates (2026-12-21, from the dad-shoes v2 review: 33 hand-found flaws -> checks that run every render).
usage: python3 reel_gates.py dump.json --ref_cuts 5.467,9.33,... [--beats beats.json] [--hug dad:mom,son:dad,...]
dump.json = scene.py --dump (per frame: t, cam, lens, caps, figs{name:{joint:xyz}}). Exit 1 on any FAIL.
Gates: (1) body overlap between figures (torso cores closer than 0.2 m = melting; hug pairs allowed down to 0.14 m),
(2) cut drift: camera jumps (cuts) must sit within 0.1 s of the ref cuts, (3) camera smoothness: no acceleration spikes
inside a shot (jerky zoom = stop/start keys), (4) footfalls of running figures land within 1.5 frames of the detected beat / half-beat grid (strike = first contact after a swing)."""
import json, sys, math
import numpy as np
a = sys.argv; D = json.load(open(a[1])); arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d
REF = [float(x) for x in arg('--ref_cuts', '').split(',') if x]; HUG = set(tuple(sorted(p.split(':'))) for p in arg('--hug', '').split(',') if ':' in p)
fails, warns = [], []
def segd(p1, q1, p2, q2):
    p1, q1, p2, q2 = map(np.array, (p1, q1, p2, q2)); d1 = q1 - p1; d2 = q2 - p2; r = p1 - p2; A = d1 @ d1; E = d2 @ d2; Fv = d2 @ r
    if A < 1e-9 and E < 1e-9: return float(np.linalg.norm(r))
    c = d1 @ r; b = d1 @ d2; den = A * E - b * b
    s = np.clip((b * Fv - c * E) / den, 0, 1) if den > 1e-9 else 0.0; tt = (b * s + Fv) / E if E > 1e-9 else 0.0
    if tt < 0: tt = 0; s = np.clip(-c / A, 0, 1)
    elif tt > 1: tt = 1; s = np.clip((b - c) / A, 0, 1)
    return float(np.linalg.norm(p1 + d1 * s - p2 - d2 * tt))
# (1) overlaps
bad = {}
for fr in D:
    figs = fr['figs']; ks = sorted(figs)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            A_, B_ = figs[ks[i]], figs[ks[j]]; dd = segd(A_['hip'], A_['neck'], B_['hip'], B_['neck'])
            lim = 0.14 if tuple(sorted((ks[i], ks[j]))) in HUG else 0.2
            hd = math.dist(A_['head'], B_['head'])
            if dd < lim or hd < 0.22: bad.setdefault((ks[i], ks[j]), []).append(round(fr['t'], 2))
for k, ts in bad.items(): fails.append('OVERLAP %s/%s at %d frames, %.2f-%.2f s' % (k[0], k[1], len(ts), ts[0], ts[-1]))
# (2) cuts from camera jumps vs ref
cam = np.array([fr['cam'] for fr in D]); camb = np.array([fr.get('camb') or fr['cam'] for fr in D]); T = np.array([fr['t'] for fr in D]); v = np.linalg.norm(np.diff(cam, axis=0), axis=1)
cuts = [float(T[i + 1]) for i in range(len(v)) if v[i] > 3.0]
if REF:
    for c in cuts:
        dmin = min(abs(c - r) for r in REF)
        if dmin > 0.1: fails.append('CUT DRIFT our cut %.2f s is %.2f s from the nearest ref cut' % (c, dmin))
    for r in REF:
        if not any(abs(c - r) <= 0.1 for c in cuts): warns.append('ref cut %.2f s has no camera jump in ours (ok only if it is a flash/impact or an in-set cut)' % r)
# (3) camera smoothness inside shots: acceleration jumps (stop-start keys) above 1.2 m/s^2 per frame change
acc = np.diff(camb, 2, axis=0) * 900; jerk = np.linalg.norm(np.diff(acc, axis=0), axis=1)
cutset = set(int(round(c * 30)) for c in cuts + REF + [D[i]['t'] for i in range(1, len(D)) if D[i].get('set') != D[i - 1].get('set') or D[i].get('sub') != D[i - 1].get('sub')])   # in-set ref cuts (small camera jumps) are cuts too
spk = [round(float(T[i + 2]), 2) for i in range(len(jerk)) if jerk[i] > 25 and not any(abs(i + 2 - c) <= 3 for c in cutset)]
if len(spk) > 6: fails.append('JERKY CAMERA %d frames (first %s) - use spline keys' % (len(spk), spk[:6]))
elif spk: warns.append('camera jerk at %s' % spk)
# (4) footfalls of fast movers on the beat grid
bt = json.load(open(arg('--beats'))) if arg('--beats') else None
if bt:
    grid = np.array(bt['beats']); half = np.sort(np.concatenate([grid, (grid[:-1] + grid[1:]) / 2])); off = []
    for name in {k for fr in D for k in fr['figs']}:
        z = np.array([fr['figs'][name]['nf'][2] if name in fr['figs'] else np.nan for fr in D]); x = np.array([fr['figs'][name]['hip'][0] if name in fr['figs'] else np.nan for fr in D])
        sp = np.abs(np.gradient(x)) * 30
        for foot in ('nf', 'ff'):
            z = np.array([fr['figs'][name][foot][2] if name in fr['figs'] else np.nan for fr in D]); up = False
            z = z - max(0.0, np.nanpercentile(z, 5) - 0.012)   # stickfig ankles rest at .058, not 0: without this no strike was ever found and the check passed silently (2026-12-22)
            for i in range(1, len(z)):
                if z[i] > 0.15: up = True
                elif up and z[i] < 0.03 and sp[i] > 1.8 and not any(abs(T[i] - c) < 0.1 for c in cuts):   # strike = first contact after a swing; sub-frame by linear interp
                    tc = T[i - 1] + (T[i] - T[i - 1]) * (z[i - 1] - 0.03) / max(1e-6, z[i - 1] - z[i]); off.append(np.min(np.abs(half - tc))); up = False
                elif up and z[i] < 0.03: up = False
    if off:
        bad_ = sum(1 for o in off if o > 1.5 / 30)
        if bad_: (fails if bad_ > len(off) * 0.2 else warns).append('FOOTFALLS off the beat grid: %d of %d strikes > 1.5 frames' % (bad_, len(off)))
# (6) --src scene files: code swallowed by a trailing comment ('x = 1   # note; setcam(...)') -> that code never runs
import re
for src in [x for x in (arg('--src') or '').split(',') if x]:
    for n, line in enumerate(open(src), 1):
        if '#' in line:
            cm = line[line.index('#'):]
            if re.search(r";\s*(return\b|[A-Za-z_][\w.\[\]']*\s*(\(|=[^=]))", cm): fails.append('CODE IN COMMENT %s:%d %s' % (src, n, cm.strip()[:90]))
# (5) set changes only on ref cuts (catches a shot that silently falls through to the next set, e.g. a lost setcam/return)
if REF and 'set' in D[0]:
    for i in range(1, len(D)):
        if D[i]['set'] != D[i - 1]['set'] and min(abs(D[i]['t'] - r) for r in REF) > 0.07:
            fails.append('SET CHANGE %s -> %s at %.2f s is not on a ref cut' % (D[i - 1]['set'], D[i]['set'], D[i]['t']))
print('cuts found:', [round(c, 2) for c in cuts])
for w in warns: print('WARN', w)
for f in fails: print('FAIL', f)
print('GATES', 'FAIL' if fails else 'PASS'); sys.exit(1 if fails else 0)
