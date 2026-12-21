#!/usr/bin/env python3
"""Make ReelMimic's plan.json from the ref's report.json: our remakes copy the ref shot for shot,
so each of our shots = the ref shot with the same times (ref_shot = its number).
    python rm_plan.py <project>/analysis/report.json <project>/plan.json [--ours-duration S]
--ours-duration: within 10% of the ref -> shot times scaled to fit (trim/speed drift);
shorter (an opening test render) -> ref times kept, shots past our end dropped, the last one clipped."""
import json, sys
rep = json.load(open(sys.argv[1]))
scale = 1.0; cut = None
if "--ours-duration" in sys.argv:
    d = float(sys.argv[sys.argv.index("--ours-duration") + 1])
    end = rep["shot_details"][-1]["end"]
    if d > 0 and end > 0 and abs(d / end - 1) <= 0.10: scale = d / end
    elif d > 0: cut = d
shots = [{"id": f"s{s['shot']}", "ref_shot": s["shot"],
          "start_s": round(s["start"] * scale, 3), "end_s": round(s["end"] * scale, 3)} for s in rep["shot_details"]]
if cut:
    shots = [x for x in shots if x["start_s"] < cut - 0.3]
    shots[-1]["end_s"] = min(shots[-1]["end_s"], round(cut - 0.05, 3))
json.dump({"shots": shots}, open(sys.argv[2], "w"), indent=1)
print(f"plan.json: {len(shots)} shots (scale {scale:.4f})")
