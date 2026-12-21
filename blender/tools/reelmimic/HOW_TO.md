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
