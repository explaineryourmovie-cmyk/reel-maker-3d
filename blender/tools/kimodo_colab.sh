#!/bin/bash
# Kimodo text -> motion on free Google Colab (T4 16 GB VRAM, only ~12.7 GB RAM).
# Llama-3-8B text encoder in bf16 (16 GB) fits neither the RAM nor the T4, so this script patches Kimodo to load it
# in 8-bit on the GPU (~9 GB) + the motion model (~3 GB). Run from ONE Colab cell (Runtime > Change runtime type > T4 GPU):
#   from google.colab import userdata; import os
#   os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')
#   !curl -sL https://raw.githubusercontent.com/explaineryourmovie-cmyk/reel-maker-3d/claude/project-thread-ouzdfy/blender/tools/kimodo_colab.sh | bash
#   from google.colab import files; files.download('/content/motion.npz')
# Optional before the curl line: os.environ['PROMPT'] = "..."; os.environ['DUR'] = "3 2.5 3.5" (one duration per sentence).
# HF_TOKEN needs access to meta-llama/Meta-Llama-3-8B-Instruct (gated, free). Never put the token in this file.
set -e
set -o pipefail
# on any error: re-print the last log lines wrapped to phone width so the full path/message is readable
trap 'echo; echo "===== ERROR (last lines, wrapped) ====="; tail -n 12 /content/kimodo_run.log 2>/dev/null | fold -w 55' ERR
cd /content
: "${PROMPT:=A tired person sits slumped forward with their head down. The person slowly stands up. The person walks forward slowly and stops.}"
: "${DUR:=3.0 2.5 3.5}"
[ -n "$HF_TOKEN" ] || { echo "HF_TOKEN missing: tap the key icon (Secrets) on the left, add HF_TOKEN and switch Notebook access ON"; exit 1; }
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || { echo "No GPU: Runtime > Change runtime type > T4 GPU, then run again"; exit 1; }
echo "== installing kimodo + bitsandbytes (~3 min)"
# No package build (pip fails to build the kimodo wheel on Colab's Python 3.13): clone + PYTHONPATH, deps installed directly.
# Colab's own torch is kept. torch>=2.16 removed torch.jit.script -> the one decorator is commented out.
rm -rf /content/kimodo && git clone -q --depth 1 https://github.com/nv-tlabs/kimodo.git /content/kimodo
grep -rl "torch.jit.script" --include=*.py /content/kimodo/kimodo | xargs -r sed -i 's/^\(\s*\)@torch\.jit\.script\s*$/\1# @torch.jit.script/' || true
pip install -q hydra-core omegaconf scipy "transformers==5.1.0" peft einops tqdm pydantic filelock trimesh pillow av bvhio boto3 bitsandbytes 2>&1 | tail -3 || true
export PYTHONPATH=/content/kimodo:$PYTHONPATH
python - <<'E'
# patch the text encoder: 8-bit on GPU, fp16 compute (T4 has no fast bf16)
import kimodo.model.llm2vec.llm2vec_wrapper as w, pathlib
p = pathlib.Path(w.__file__); s = p.read_text()
if 'KIMODO_COLAB_8BIT' not in s:
    s = s.replace('torch_dtype = getattr(torch, dtype)',
                  'torch_dtype = torch.float16  # KIMODO_COLAB_8BIT')
    s = s.replace('            cache_dir=cache_dir,\n        )',
                  '            cache_dir=cache_dir,\n'
                  '            quantization_config=__import__("transformers").BitsAndBytesConfig(load_in_8bit=True),\n'
                  '            device_map={"": 0},\n        )')
    s = s.replace('        if device is not None:\n            self.model = self.model.to(device)',
                  '        self._device = "cuda"  # 8-bit model already on the GPU; .to() is not allowed')
    assert s.count('KIMODO_COLAB_8BIT') == 1 and 'load_in_8bit' in s and 'already on the GPU' in s, 'patch failed: kimodo changed'
    p.write_text(s); print('patched', p)
E
echo "== generating (first run downloads ~17 GB of models, ~10-15 min)"
python -m kimodo.scripts.generate "$PROMPT" --duration "$DUR" --num_samples 1 --seed 7 --bvh --output motion 2>&1 | tee /content/kimodo_run.log
python - <<'E'
import numpy as np; d = np.load('motion.npz'); print({k: d[k].shape for k in d.files})
E
echo "== DONE: motion.npz is downloading (or Files panel on the left > motion.npz > Download). Send it in the Claude thread."
