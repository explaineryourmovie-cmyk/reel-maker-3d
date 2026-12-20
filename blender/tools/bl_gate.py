#!/usr/bin/env python3
"""Motion gate for Blender stickman scenes, NO render. Input: dump.json written by the scene script per frame:
{"fps":30, "frames":[{"t":..,"cam":[x,y,z],"figs":{"hero":[[ax,ay,az,bx,by,bz,r],...], "fr":[...]}}]}
(each figure = capsule segments: torso, upper/lower limbs, head as a zero-length capsule).
Checks: (1) COLLISION: capsules of different figures closer than r1+r2-tol (bodies passing through each other);
(2) CAMERA CLEARANCE: camera within --cam_min (m) of any capsule = camera inside/hugging a body;
(3) FRAMING DISTANCE: camera-to-hero distance per frame vs --dist lo,hi band (from his framing).
usage: python3 -I bl_gate.py dump.json [--tol 0.02] [--cam_min 1.2] [--dist 4,14] -> PASS/FAIL + worst frames"""
import json, sys, numpy as np
a = sys.argv[1:]; d = json.load(open(a[0]))
tol = float(a[a.index('--tol') + 1]) if '--tol' in a else 0.02
cmin = float(a[a.index('--cam_min') + 1]) if '--cam_min' in a else 1.2
band = [float(v) for v in a[a.index('--dist') + 1].split(',')] if '--dist' in a else None
def segdist(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a_, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a_ < 1e-9 and e < 1e-9: return np.linalg.norm(r)
    if a_ < 1e-9: s, t = 0.0, np.clip(f / e, 0, 1)
    else:
        c = d1 @ r
        if e < 1e-9: t, s = 0.0, np.clip(-c / a_, 0, 1)
        else:
            b = d1 @ d2; den = a_ * e - b * b; s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-9 else 0.0
            t = (b * s + f) / e
            if t < 0: t, s = 0.0, np.clip(-c / a_, 0, 1)
            elif t > 1: t, s = 1.0, np.clip((b - c) / a_, 0, 1)
    return np.linalg.norm((p1 + d1 * s) - (p2 + d2 * t))
def ptseg(p, a_, b):
    ab = b - a_; t = np.clip((p - a_) @ ab / max(ab @ ab, 1e-9), 0, 1); return np.linalg.norm(p - (a_ + ab * t))
hits, cams, dists = [], [], []
for fr in d['frames']:
    F = {k: [np.array(s, float) for s in v] for k, v in fr['figs'].items()}; ks = list(F)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            for s1 in F[ks[i]]:
                for s2 in F[ks[j]]:
                    pen = s1[6] + s2[6] - tol - segdist(s1[:3], s1[3:6], s2[:3], s2[3:6])
                    if pen > 0: hits.append((fr['t'], ks[i], ks[j], round(float(pen), 3)))
    c = np.array(fr['cam'], float)
    m = min((ptseg(c, s[:3], s[3:6]) - s[6], k) for k, v in F.items() for s in v)
    if m[0] < cmin: cams.append((fr['t'], m[1], round(float(m[0]), 2)))
    if band and 'hero' in F:
        dd = min(ptseg(c, s[:3], s[3:6]) for s in F['hero'])
        if not band[0] <= dd <= band[1]: dists.append((fr['t'], round(float(dd), 2)))
ok = not hits and not cams and not dists
print('PASS' if ok else 'FAIL', f'| collisions {len(hits)} | camera too close {len(cams)} | framing out of band {len(dists)}')
for h in sorted(hits, key=lambda x: -x[3])[:12]: print('  collide t=%.2f %s x %s pen %.3f m' % h)
for c in cams[:12]: print('  camera t=%.2f %.2f m from %s' % (c[0], c[2], c[1]))
for c in dists[:12]: print('  distance t=%.2f %.2f m' % c)
sys.exit(0 if ok else 1)
