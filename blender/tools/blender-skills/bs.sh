#!/bin/sh
# Run any EL4CTEO/blender-skills headless tool (MIT, vendored) on pip bpy, no Blender install.
#   sh blender/tools/blender-skills/bs.sh --list
#   sh blender/tools/blender-skills/bs.sh --tool qa_check --blend my.blend -- --objects Hero
#   sh blender/tools/blender-skills/bs.sh --tool review_shots --blend my.blend -- --out sheet.png --res 512
# Needs: python with bpy==5.3.1 as $BPY_PYTHON (default python3) + libegl1 libgl1 for Workbench renders.
D=$(cd "$(dirname "$0")" && pwd)
export BLENDER_EXE="${BLENDER_EXE:-$D/../bpyshim/blender}"
exec python3 "$D/skills/blender-core/scripts/run_in_blender.py" "$@"
