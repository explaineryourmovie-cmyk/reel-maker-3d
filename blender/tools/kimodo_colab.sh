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
trap 'rc=$?; echo; echo "===== ERROR (exit $rc) ====="; tail -n 8 /content/kimodo_run.log 2>/dev/null | fold -w 55; [ $rc -eq 137 ] && echo ">> KILLED: out of RAM"; echo ">> REAL ERROR:"; grep -E "Error|Exception|Killed" /content/kimodo_run.log 2>/dev/null | grep -v "Warning" | tail -n 2 | fold -w 55' ERR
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
# motion_correction (foot-contact cleanup Kimodo's postprocess needs): build the C++ ext with cmake, no pip wheel.
echo "== building motion_correction (~2 min)"
NOPP=""
pip install -q cmake pybind11 2>&1 | tail -1 || true
if cmake -S /content/kimodo/MotionCorrection -B /content/mcb -DCMAKE_BUILD_TYPE=Release -DPython_EXECUTABLE=$(which python) -DPYTHON_EXECUTABLE=$(which python) > /content/mcb.log 2>&1 \
   && cmake --build /content/mcb -j4 >> /content/mcb.log 2>&1 \
   && cp /content/mcb/_motion_correction*.so /content/kimodo/MotionCorrection/python/motion_correction/; then
  export PYTHONPATH=/content/kimodo/MotionCorrection/python:$PYTHONPATH
  python -c "from motion_correction import motion_postprocess" && echo "motion_correction OK" || NOPP="--no-postprocess"
else
  echo "motion_correction build failed (see /content/mcb.log): generating without postprocess"; NOPP="--no-postprocess"
fi
echo "== building the motion clean-up module (foot-slide fix, ~1 min)"
POST=""
if pip install -q /content/kimodo/MotionCorrection > /content/mc_build.log 2>&1 && python -c "import motion_correction.motion_postprocess" 2>>/content/mc_build.log; then
  echo "clean-up module OK"
else
  echo "!! clean-up module did not build; generating without it (motion is still usable)"; tail -n 4 /content/mc_build.log | fold -w 55; POST="--no-postprocess"
fi
# text encoder: merge Llama-3-8B + both LoRAs into one fp16 checkpoint on disk (kimodo_merge.py, embedded below),
# then load THAT in 8-bit on the GPU without peft (8-bit + peft LoRA load crashes with "...base_layer.CB").
cat > /content/kimodo_merge.py <<'PYEOF'
# Merge Kimodo's LLM2Vec text encoder (Llama-3-8B + mntp LoRA + supervised LoRA) into ONE plain fp16 checkpoint on disk,
# shard by shard (fits Colab's ~12.7 GB RAM). The merged model then loads in 8-bit on a T4 WITHOUT peft
# (bitsandbytes 8-bit + peft LoRA load fails: "...q_proj.base_layer.CB is neither a parameter, buffer, nor extra state").
# Math = what LLM2Vec does: W' = W + (alpha/r) * B@A for each adapter (mntp merged, supervised kept as LoRA = same output).
import json, os, shutil
import torch
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file, save_file

def _resolve(p, patterns=None):
    return p if os.path.isdir(p) else snapshot_download(repo_id=p, allow_patterns=patterns)

def _adapter(d):
    cfg = json.load(open(os.path.join(d, 'adapter_config.json')))
    assert not cfg.get('use_dora') and not cfg.get('use_rslora') and not cfg.get('fan_in_fan_out'), 'unsupported LoRA type'
    f = os.path.join(d, 'adapter_model.safetensors')
    sd = load_file(f) if os.path.exists(f) else torch.load(os.path.join(d, 'adapter_model.bin'), map_location='cpu')
    r = cfg['r']; alpha = cfg['lora_alpha']; rp = cfg.get('rank_pattern') or {}; ap = cfg.get('alpha_pattern') or {}
    mods = {}
    for k, v in sd.items():
        if '.lora_A.' in k or '.lora_B.' in k:
            ab = 'A' if '.lora_A.' in k else 'B'
            path = k.split('.lora_' + ab + '.')[0]
            mods.setdefault(path, {})[ab] = v.float()
    out = {}
    for path, m in mods.items():
        short = path.split('.layers.', 1)[-1]  # "0.self_attn.q_proj"
        rr = next((v for p, v in rp.items() if path.endswith(p)), r); aa = next((v for p, v in ap.items() if path.endswith(p)), alpha)
        out['layers.' + short] = (m['B'], m['A'], aa / rr)  # delta computed per tensor at merge time (full deltas = ~28 GB)
    return cfg, out

def merged_dir(base_id, peft_id, out='/content/llm2vec_merged'):
    if os.path.exists(os.path.join(out, 'DONE')):
        return out
    mntp = _resolve(base_id); sup = _resolve(peft_id)
    c1, d1 = _adapter(mntp); c2, d2 = _adapter(sup)
    llama = _resolve(c1['base_model_name_or_path'], ['*.safetensors', '*.json'])
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out, exist_ok=True)
    idx_f = os.path.join(llama, 'model.safetensors.index.json')
    shards = sorted(set(json.load(open(idx_f))['weight_map'].values())) if os.path.exists(idx_f) else ['model.safetensors']
    used = set(); wmap = {}; part = []; size = 0; n = 0
    def flush():
        nonlocal part, size, n
        if not part: return
        n += 1; name = f'merged-{n:05d}.safetensors'
        save_file(dict(part), os.path.join(out, name), metadata={'format': 'pt'})
        for k, _ in part: wmap[k] = name
        print('merged', name, f'({size / 1e9:.1f} GB)', flush=True); part = []; size = 0
    for sh in shards:  # stream tensor by tensor (mmap) and write ~1.5 GB files: peak RAM ~2-3 GB
        with safe_open(os.path.join(llama, sh), framework='pt') as f:
            for k in f.keys():
                v = f.get_tensor(k)
                key = k[:-len('.weight')] if k.endswith('.weight') else k
                key = key.split('.layers.', 1); key = 'layers.' + key[1] if len(key) == 2 else None
                if key is not None and (key in d1 or key in d2):
                    w = v.float()
                    for d in (d1, d2):
                        if key in d: B, A, sc = d[key]; w += (B @ A) * sc; used.add(key)
                    v = w
                v = v.to(torch.float16).contiguous(); part.append((k, v)); size += v.numel() * 2
                if size > 1.5e9: flush()
    flush()
    missing = (set(d1) | set(d2)) - used
    assert not missing, f'LoRA targets not found in base: {sorted(missing)[:5]}'
    json.dump({'metadata': {}, 'weight_map': wmap}, open(os.path.join(out, 'model.safetensors.index.json'), 'w'))
    for f in os.listdir(mntp):  # config + tokenizer from the mntp repo (what LLM2Vec loads)
        if f.endswith(('.json', '.model', '.txt')) and not f.startswith('adapter') and f != 'model.safetensors.index.json':
            shutil.copy(os.path.join(mntp, f), out)
    if os.path.exists(os.path.join(sup, 'llm2vec_config.json')):
        shutil.copy(os.path.join(sup, 'llm2vec_config.json'), out)
    for f in os.listdir(llama):  # fallback: anything the mntp repo lacks (config, tokenizer) comes from the Llama base
        if f.endswith('.json') and f != 'model.safetensors.index.json' and not os.path.exists(os.path.join(out, f)):
            shutil.copy(os.path.join(llama, f), out)
    cfg = json.load(open(os.path.join(out, 'config.json')))
    cfg.pop('auto_map', None)
    cfg['_name_or_path'] = c1['base_model_name_or_path']; cfg.pop('quantization_config', None); cfg['torch_dtype'] = 'float16'
    json.dump(cfg, open(os.path.join(out, 'config.json'), 'w'), indent=1)
    open(os.path.join(out, 'DONE'), 'w').write('ok')
    return out

if __name__ == '__main__':  # own step before kimodo (nothing else in RAM): python kimodo_merge.py
    print('== merged text encoder at', merged_dir('McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp',
                                                  'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised'), flush=True)
PYEOF
python - <<'E'
import kimodo.model.llm2vec.llm2vec_wrapper as w, pathlib
p = pathlib.Path(w.__file__); s = p.read_text()
if 'KIMODO_COLAB_MERGED8' not in s:
    old = '''        self.model = LLM2Vec.from_pretrained(
            base_model_name_or_path=base_model_name_or_path,
            peft_model_name_or_path=peft_model_name_or_path,
            torch_dtype=torch_dtype,
            cache_dir=cache_dir,
        )'''
    assert old in s, 'patch failed: kimodo changed (from_pretrained call)'
    s = s.replace(old, '''        import sys, transformers  # KIMODO_COLAB_MERGED8
        sys.path.insert(0, "/content"); from kimodo_merge import merged_dir
        md = merged_dir(base_model_name_or_path, peft_model_name_or_path)
        self.model = LLM2Vec.from_pretrained(
            base_model_name_or_path=md,
            peft_model_name_or_path=None,
            torch_dtype=torch.float16,
            quantization_config=transformers.BitsAndBytesConfig(load_in_8bit=True),
            device_map={"": 0},
        )''')
    old2 = '''        if device is not None:
            self.model = self.model.to(device)'''
    assert old2 in s, 'patch failed: kimodo changed (.to device)'
    s = s.replace(old2, '''        self._device = "cuda"  # 8-bit model already on the GPU; .to() is not allowed''')
    p.write_text(s); print('patched', p)
E
echo "== merging the text encoder (one time, ~5-8 min)"
: > /content/kimodo_run.log
python /content/kimodo_merge.py 2>&1 | tee -a /content/kimodo_run.log
echo "== generating (first run downloads ~17 GB of models, ~10-15 min)"
GEN() { python -m kimodo.scripts.generate "$PROMPT" --duration "$DUR" --num_samples 1 --seed 7 --bvh $NOPP --output motion "$@" 2>&1 | tee -a /content/kimodo_run.log; }
# if the clean-up step crashes at the very end, redo once without it so a finished generation is never lost
GEN $POST || { [ -z "$POST" ] && echo "!! clean-up crashed; regenerating without it" && GEN --no-postprocess; }
python - <<'E'
import numpy as np; d = np.load('motion.npz'); print({k: d[k].shape for k in d.files})
E
echo "== DONE: motion.npz is downloading (or Files panel on the left > motion.npz > Download). Send it in the Claude thread."
