#!/bin/bash
# Kimodo text -> motion on a free Kaggle notebook (GPU T4 + ~30 GB RAM). Run from a Kaggle cell:
#   from kaggle_secrets import UserSecretsClient; import os
#   os.environ['HF_TOKEN'] = UserSecretsClient().get_secret('HF_TOKEN')
#   !curl -sL https://raw.githubusercontent.com/explaineryourmovie-cmyk/reel-maker-3d/claude/project-thread-ouzdfy/blender/tools/kimodo_kaggle.sh | bash
# Optional before the curl line: os.environ['PROMPT'] = "..."; os.environ['DUR'] = "3 2.5 3.5" (one duration per sentence).
# Output: /kaggle/working/motion.npz (+ motion.bvh). Download it and send it to Claude -> blender/tools/kimodo_stick.py.
# HF_TOKEN needs access to meta-llama/Meta-Llama-3-8B-Instruct (gated, free). Never put the token in this file.
set -e
cd /kaggle/working
: "${PROMPT:=A tired person sits slumped forward with their head down. The person slowly stands up. The person walks forward slowly and stops.}"
: "${DUR:=3.0 2.5 3.5}"
[ -n "$HF_TOKEN" ] || { echo "HF_TOKEN missing: add it in Add-ons > Secrets and attach it to this notebook"; exit 1; }
echo "== installing kimodo (~3 min)"
pip install -q "git+https://github.com/nv-tlabs/kimodo.git" 2>&1 | grep -v "dependency conflicts\|^ \|which is incompatible" || true
python - <<'E'
import torch; print('GPU:', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')
E
echo "== generating (first run downloads ~17 GB of models, ~10-15 min)"
# text encoder (Llama-3-8B, bf16 ~16 GB) on CPU RAM so the motion model fits the 16 GB T4
TEXT_ENCODER_DEVICE=cpu kimodo_gen "$PROMPT" --duration "$DUR" --num_samples 1 --seed 7 --bvh --output motion
ls -la motion*
python - <<'E'
import numpy as np; d = np.load('motion.npz'); print({k: d[k].shape for k in d.files})
E
echo "== DONE: open the Output panel (right side), download motion.npz and send it in the Claude thread"
