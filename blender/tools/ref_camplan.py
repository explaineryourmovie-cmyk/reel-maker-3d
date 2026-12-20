#!/usr/bin/env python3
"""Ref camera plan: per shot (cuts) -> camera rotation rates (cam_solve json) + hero framing curve (stick_track json).
usage: python3 -I ref_camplan.py ref_cam.json ref_track.json cuts(comma s) out.json [--lead 0.07]
Each shot: list of 0.5 s keys {t, yaw_dps, pitch_dps, roll, hero_x, hero_y, hero_h, hero_con}. --lead shifts our targets
earlier (s) so our camera arrives a touch BEFORE his, never lagging. bl_camkit.solve() turns keys into Blender camera keys."""
import json, sys, numpy as np
cam, trk, cuts, dst = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), [0] + [float(c) for c in sys.argv[3].split(',')], sys.argv[4]
lead = float(sys.argv[sys.argv.index('--lead') + 1]) if '--lead' in sys.argv else 0.07
fps = cam['fps']; F = cam['frames']
def eul(q):  # small dq -> yaw(about y), pitch(about x), roll(z) in deg, three.js camera axes
    x, y, z, w = q; return np.degrees(2 * y), np.degrees(2 * x), np.degrees(2 * z)
rot = np.array([eul(f['dq']) for f in F]) * fps  # deg/s
T = [r['t'] for r in trk['frames']]; H = [r.get('hero') for r in trk['frames']]
shots = []
for a, b in zip(cuts, cuts[1:] + [len(F) / fps]):
    keys = []; t = a
    while t < b - 0.01:
        i0, i1 = int(t * fps) + 2, min(int(min(t + 0.5, b) * fps) - 1, len(rot))
        r = rot[i0:i1].mean(0) if i1 > i0 else np.zeros(3)
        hs = [h for tt, h in zip(T, H) if t <= tt < t + 0.5 and h]
        k = {'t': round(t - lead, 2), 'yaw_dps': round(float(r[0]), 2), 'pitch_dps': round(float(r[1]), 2), 'roll_dps': round(float(r[2]), 2)}
        if hs: k.update(hero_x=round(float(np.median([h['x'] for h in hs])), 3), hero_y=round(float(np.median([h['y'] for h in hs])), 3),
                        hero_h=round(float(np.median([h['h'] for h in hs])), 3), hero_con=round(float(np.median([h.get('con', 0) for h in hs])), 1))
        keys.append(k); t += 0.5
    shots.append({'from': a, 'to': round(b, 2), 'keys': keys})
json.dump({'lead': lead, 'shots': shots}, open(dst, 'w'), indent=1)
for s in shots:
    ky = s['keys']; yaw = sum(abs(k['yaw_dps']) for k in ky) * 0.5; pit = sum(abs(k['pitch_dps']) for k in ky) * 0.5
    hh = [k['hero_h'] for k in ky if 'hero_h' in k]
    print(f"shot {s['from']:6.2f}-{s['to']:6.2f}: yaw total {yaw:5.1f} deg, pitch {pit:5.1f} deg, hero h {min(hh) if hh else 0:.2f}-{max(hh) if hh else 0:.2f}")
