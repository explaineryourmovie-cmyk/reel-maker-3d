# ReelMimic check (free, no Claude)
Only the measuring half of github.com/edenfunf/reelmimic (MIT, commit pinned in rm_check.sh): analyze.py, compare.py,
fingerprint.py. Its build/production steps (up to 6 Claude agents) are never used.

- Automatic: the "Blender reel" workflow runs it after the render (job `reelmimic`).
- By hand (phone): Actions -> "ReelMimic check" -> reel folder, ref with audio, video (empty = <reel>/out/final_1080.mp4).
- Local: `bash blender/tools/reelmimic/rm_check.sh ref.mp4 out_dir [ours.mp4]` (~25 s ref only, ~1 min with compare).

Output in <reel>/out/reelmimic/: SUMMARY.md (ref shot table, fitted camera eases, cut-vs-beat offset, our score 0-100 per
component + findings in words), out/check/compare_all.jpg + compare_s<N>.jpg (ref top, ours bottom), style_distance.json.
Our shots are mapped 1:1 to the ref's shots (remakes copy shot for shot); a short opening test is compared on the shots it covers.
ReelMimic measures, it doesn't judge taste: use the findings as a fix list, eyes + Gemini still decide.
Tested 2026-12-21 on the dad-shoes ref: its cut list matched the hand-fixed real cuts; v2 render scored 60.8 (camera 22, look 22).

## Edit tricks (blender/tools/edit_tricks.py, runs inside rm_check.sh)
Finds the editing tricks that make a ref feel EDITED, not just animated, with their beat offsets:
speed ramps (slow-mo then back to speed), swing-backs (runner passes, camera comes back to him), flash transitions
(hides_cut), impact frames, zoom punches, push/pull, roll, shake, whip, freeze. With our render it writes
tricks/MISSING.md = every ref trick with no matching trick in ours within +-0.35 s (that is the fix list).
Local: `python3 -I blender/tools/edit_tricks.py ref.mp4 out_dir [--beats beats.json] [--ours ours.mp4]` (~15 s per video).
Tuned on the dad-shoes ref: found all 9 real cuts/flash cuts, the rain->race slow-down into the impact (23.57),
race ramps 26.5/28.1/32.4/33.1 and the camera swing-back after he passes the rival (28.6-29.9). Standing/talking
pauses are not counted as slow-mo (subject must be running: MOVING = 0.03).
