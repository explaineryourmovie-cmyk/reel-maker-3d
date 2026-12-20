#!/usr/bin/env python3
"""Beat syncer. (1) audio -> beat grid + strong hits (drops). (2) snap named action events to the nearest beat/hit.
usage: python3 -I beat_map.py song_synced.wav beats.json [--events events.json] [--max_snap 0.15]
events.json = {"punch": 25.0, "fall": 25.2, ...} (rough times from the ref / stick_track) -> beats.json gets
"events": {"punch": {"t": 25.10, "on": "hit"}} ; scene scripts key actions at these times so hits land ON the drops."""
import json, sys, numpy as np, librosa
a = sys.argv[1:]; y, sr = librosa.load(a[0], sr=22050, mono=True)
tempo, bf = librosa.beat.beat_track(y=y, sr=sr); beats = librosa.frames_to_time(bf, sr=sr)
env = librosa.onset.onset_strength(y=y, sr=sr); on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units='frames')
str_ = env[on]; thr = np.percentile(str_, 85) if len(str_) else 0
hits = librosa.frames_to_time(on[str_ >= thr], sr=sr)
out = {'tempo': float(np.atleast_1d(tempo)[0]), 'beats': [round(float(b), 3) for b in beats], 'hits': [round(float(h), 3) for h in hits]}
if '--events' in a:
    ms = float(a[a.index('--max_snap') + 1]) if '--max_snap' in a else 0.15; ev = json.load(open(a[a.index('--events') + 1])); out['events'] = {}
    for k, t in ev.items():
        h = min(out['hits'], key=lambda x: abs(x - t)) if out['hits'] else 1e9; b = min(out['beats'], key=lambda x: abs(x - t))
        out['events'][k] = {'t': h, 'on': 'hit'} if abs(h - t) <= ms else ({'t': b, 'on': 'beat'} if abs(b - t) <= ms else {'t': t, 'on': 'none'})
json.dump(out, open(a[1], 'w'), indent=1); print(f"tempo {out['tempo']:.1f}, {len(out['beats'])} beats, {len(out['hits'])} hits")
