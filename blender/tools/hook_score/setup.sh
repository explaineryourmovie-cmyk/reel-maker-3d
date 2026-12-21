#!/usr/bin/env bash
# Hook scorer setup (SnapUGC ECR model, Snap / ECCV 2024). Python 3.8 env, CPU or GPU. Usage: bash setup.sh <workdir>
# Clones the model code at a pinned commit, downloads its weights from the authors' Google Drive, patches it for CPU.
set -euo pipefail
W=${1:-$HOME/hookscore}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W"; cd "$W"
if [ ! -d r ]; then
  git clone -q https://github.com/dasongli1/SnapUGC_Engagement.git r
  git -C r checkout -q 4e0ce3154225cfdf1d036e5b8b1d3874615a04f7
fi
python -m pip install -q --upgrade "pip<24.1"
python -m pip install -q torch==1.11.0+cpu torchvision==0.12.0+cpu -f https://download.pytorch.org/whl/torch_stable.html
python -m pip install -q -r "$HERE/requirements.txt"
C=r/ECR_inference/checkpoints
if [ ! -f "$C/EVQA.pth" ]; then
  gdown -q --folder https://drive.google.com/drive/folders/19_s6Z4R-iTaQHkRWFRn2Aby1FOy2cHes -O "$C" --remaining-ok || true
  [ -f "$C/mPLUG2_MSRVTT_Caption.pth" ] || { echo "Google Drive refused the weights (download limit, resets within ~24 h). Re-run later."; exit 1; }
  # gdown may nest the folder: flatten
  find "$C" -mindepth 2 -type f -exec mv -n {} "$C"/ \;
fi
# the mPLUG-2 checkpoint is 11 GB (optimizer state inside): keep only the weights once, so it fits RAM + the Actions cache
if [ ! -f "$C/.mplug_stripped" ]; then
  python - "$C/mPLUG2_MSRVTT_Caption.pth" <<'PY'
import sys, torch, gc
p = sys.argv[1]; ck = torch.load(p, map_location='cpu'); sd = ck.get('model', ck.get('module', ck)) if isinstance(ck, dict) else ck
sd = {k: v for k, v in sd.items() if hasattr(v, 'dtype')}; del ck; gc.collect()
torch.save({'model': sd}, p + '.tmp'); print('kept', len(sd), 'tensors')
PY
  mv "$C/mPLUG2_MSRVTT_Caption.pth.tmp" "$C/mPLUG2_MSRVTT_Caption.pth"; touch "$C/.mplug_stripped"
fi
ls -la "$C"
python "$HERE/patch.py" r/ECR_inference
[ -f "$C/effv2s_21k_ft1k_from_timm.pth" ] || (cd r/ECR_inference && python "$HERE/effv2_convert.py" .)
