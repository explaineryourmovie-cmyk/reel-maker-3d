#!/usr/bin/env python3
"""Readable SUMMARY.md from ReelMimic outputs in <out_dir> (analysis/report.json, out/check/style_distance.json)."""
import json, os, sys
P = sys.argv[1]
r = json.load(open(os.path.join(P, "analysis", "report.json")))
L = ["# ReelMimic check", "", "## Reference (measured)"]
v = r["video"]; L.append(f"- {v.get('width')}x{v.get('height')} {v.get('fps')} fps, {round(v.get('duration', 0), 2)} s")
a = r.get("audio") or {}
if a.get("bpm") or a.get("tempo"): L.append(f"- tempo {a.get('bpm') or a.get('tempo')} bpm")
L.append(f"- flash frames: {r.get('flashes')}")
L += ["", "| shot | start | end | camera | pace | bright | dark |", "|---|---|---|---|---|---|---|"]
for s in r["shot_details"]:
    c, k = s["camera"], s["look"]
    L.append(f"| {s['shot']} | {s['start']} | {s['end']} | {'/'.join(c['kind'])} | {c.get('pace')} | {k['brightness']} | {k['dark_ratio']} |")
fp = os.path.join(P, "analysis", "fingerprint.json")
if os.path.exists(fp):
    f = json.load(open(fp))
    L += ["", "Camera eases per shot (fitted):"]
    for s in f.get("shots", []):
        m = s.get("move") or {}; e = m.get("ease") or {}
        if m: L.append(f"- shot {s['id']}: {'/'.join(m.get('kind', []))}, starts {m.get('start')} s, lasts {m.get('duration')} s, ease {e.get('named')} bezier {e.get('bezier')}{' SNAP' if m.get('snap') else ''}")
    rh = f.get("rhythm") or {}
    if rh: L.append(f"- cuts vs beat: mean offset {rh.get('mean_offset_frames')} frames (negative = before the beat), on-beat ratio {rh.get('on_beat_ratio')}")
sd = os.path.join(P, "out", "check", "style_distance.json")
if os.path.exists(sd):
    d = json.load(open(sd))
    L += ["", "## Ours vs reference", f"- overall {d['overall']} (style {d['style']}, structure {d['structure']}) out of 100",
          "- " + "  ".join(f"{k} {v['score']}" for k, v in d["components"].items() if isinstance(v, dict) and "score" in v),
          "- side by side: out/check/compare_all.jpg, per shot compare_<shot>.jpg", "", "Findings:"]
    for x in d["findings"]:
        L.append(f"- [{x['severity']}] {x['component']} {x['where']}: {x['text']}")
print("\n".join(L))
