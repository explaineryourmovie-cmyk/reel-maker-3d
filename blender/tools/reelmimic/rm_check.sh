#!/usr/bin/env bash
# ReelMimic analysis + compare (free, CPU only, no Claude/agents). Uses ONLY analyze.py, compare.py, fingerprint.py
# from github.com/edenfunf/reelmimic (MIT), pinned below. Never runs its build/production/agent steps.
#   rm_check.sh <ref.mp4> <out_dir> [our_render.mp4]
# out_dir/analysis/   report.json, fingerprint.json/png, sheet_1fps.jpg, sheet_scenes.jpg  (the ref, measured)
# out_dir/out/check/  compare.json, compare_all.jpg, compare_<shot>.jpg, style_distance.json, fingerprint_overlay.png (ours vs ref)
# out_dir/tricks/    TRICKS.md, tricks.json, tricks_sheet.jpg (+ MISSING.md with our render) from edit_tricks.py
# out_dir/SUMMARY.md  readable summary of both
set -euo pipefail
REF="$1"; OUT="$2"; OURS="${3:-}"
RM_COMMIT="${RM_COMMIT:-0c3bfa108fbd1eb096756d7e863c85240aec08fa}"
RM_DIR="${RM_DIR:-/tmp/reelmimic}"
HERE="$(cd "$(dirname "$0")" && pwd)"
if [ ! -d "$RM_DIR/.git" ]; then
  git clone -q --filter=blob:none --no-checkout https://github.com/edenfunf/reelmimic "$RM_DIR"
  git -C "$RM_DIR" sparse-checkout set .claude/skills/video-clone/scripts
  git -C "$RM_DIR" checkout -q "$RM_COMMIT"
fi
S="$RM_DIR/.claude/skills/video-clone/scripts"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
export PYTHONPATH="$S" PYTHONIOENCODING=utf-8
# --no-cache: a cached run made without scenedetect gave 0 cuts and a fake 20.6 score
python3 "$S/analyze.py" "$REF" --out "$OUT/analysis" --no-cache | tee "$OUT/analysis.log"
if [ -n "$OURS" ]; then
  mkdir -p "$OUT/out"; cp "$OURS" "$OUT/out/video.mp4"
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/out/video.mp4")
  python3 "$HERE/rm_plan.py" "$OUT/analysis/report.json" "$OUT/plan.json" --ours-duration "$D"
  python3 "$S/compare.py" "$OUT" | tee "$OUT/compare.log"
fi
python3 "$HERE/rm_summary.py" "$OUT" > "$OUT/SUMMARY.md"
# edit tricks (speed ramps, swing-backs, flashes, impacts, punches, beat sync) + what ours is missing
ET=(python3 -I "$HERE/../edit_tricks.py" "$REF" "$OUT/tricks")
[ -n "$OURS" ] && ET+=(--ours "$OURS")
if "${ET[@]}" > "$OUT/tricks.log" 2>&1; then
  { echo; echo "## Edit tricks (edit_tricks.py)"; sed -n '/^## Summary/,$p' "$OUT/tricks/TRICKS.md" | tail -n +2
    [ -f "$OUT/tricks/MISSING.md" ] && { echo; sed 's/^# /### /' "$OUT/tricks/MISSING.md"; }; } >> "$OUT/SUMMARY.md"
else echo "edit_tricks failed (see tricks.log)" >> "$OUT/SUMMARY.md"; fi
cat "$OUT/SUMMARY.md"
