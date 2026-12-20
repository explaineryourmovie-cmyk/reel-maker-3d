#!/bin/bash
# Video -> timed sound effects (HunyuanVideo-Foley XL, Tencent Hunyuan community licence: free commercial use under
# 100M monthly users, NOT for EU/UK/South Korea). Free Colab T4 (8 GB with offload). ONE Colab cell (Runtime > T4 GPU):
#   import os; os.environ['VIDEO'] = 'https://raw.githubusercontent.com/<repo>/<commit>/path/clip.mp4'   # or /content/clip.mp4
#   os.environ['PROMPT'] = 'footsteps on gravel, crowd murmur'                                            # what you hear
#   !curl -sL <raw url of this file at a COMMIT sha> | bash
#   from google.colab import files; files.download('/content/foley_out/sfx.wav')
# Optional: STEPS (default 50), SECONDS_CAP (cap audio length). Clips <= 10 s work best: split longer reels.
# shared by the *_colab.sh scripts: wrapped error print, GPU check, work dir. REHEARSE=1 = CPU run on a GitHub runner.
set -e; set -o pipefail
W=${WORK:-/content}; [ -d /content ] || W=${WORK:-$HOME/gpuwork}; mkdir -p "$W"; LOG="$W/run.log"; : > "$LOG"
trap 'rc=$?; echo; echo "===== ERROR (exit $rc) ====="; tail -n 8 "$LOG" 2>/dev/null | fold -w 55; [ $rc -eq 137 ] && echo ">> KILLED: out of RAM"; echo ">> REAL ERROR:"; grep -E "Error|Exception|Killed|No such file" "$LOG" 2>/dev/null | grep -v Warning | tail -n 2 | fold -w 55' ERR
if [ "$REHEARSE" = 1 ]; then DEV=cpu; echo "== REHEARSAL on CPU"; else
  nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || { echo "No GPU: Runtime > Change runtime type > T4 GPU, then run again"; exit 1; }
  DEV=cuda; fi
run() { echo "== $1"; shift; "$@" >> "$LOG" 2>&1; }   # quiet step, full log in $LOG
# torch >= 2.16 removed torch.jit.script; old repos still decorate with it -> identity fallback via sitecustomize
mkdir -p "$W/pyshim"; cat > "$W/pyshim/sitecustomize.py" <<'PY'
try:
    import torch
    if not hasattr(torch.jit, "script"): torch.jit.script = lambda f=None, *a, **k: f
except Exception: pass
PY
export PYTHONPATH="$W/pyshim:$PYTHONPATH"
fetch() { case "$1" in http*) curl -sfL "$1" -o "$2";; *) cp "$1" "$2";; esac; }
: "${VIDEO:?set VIDEO (url or path)}"; : "${PROMPT:=}"; : "${STEPS:=50}"
cd "$W"
[ -d HunyuanVideo-Foley ] || run "clone" git clone -q --depth 1 https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley
cd HunyuanVideo-Foley
# requirements.txt pins numpy 1.26 + a transformers git tag that do not build on Python 3.13 (Colab) -> plain versions that have SigLIP2 + CLAP
run "installing (~3 min)" pip install -q "transformers>=4.51,<4.58" diffusers timm accelerate sentencepiece \
  "git+https://github.com/descriptinc/audiotools" pillow av einops pyyaml omegaconf easydict loguru tqdm pandas pyarrow huggingface_hub soundfile
run "downloading XL weights (~10 GB, a few min)" python -c "
from huggingface_hub import snapshot_download
p=snapshot_download('tencent/HunyuanVideo-Foley', local_dir='$W/foley_ckpt', allow_patterns=['hunyuanvideo_foley_xl.pth','vae_128d_48k.pth','synchformer_state_dict.pth','*.json','*.yaml','*.md'])
import os; print(sorted(os.listdir(p)))"
fetch "$VIDEO" "$W/in.mp4"
[ -n "$SECONDS_CAP" ] && ffmpeg -v error -y -i "$W/in.mp4" -t "$SECONDS_CAP" -c copy "$W/in_cut.mp4" && mv "$W/in_cut.mp4" "$W/in.mp4"
# new torchaudio saves through torchcodec, which breaks against Colab/newest torch -> write the wav with soundfile
sed -i 's/"ffmpeg",$/"ffmpeg", "-nostdin",/' hunyuanvideo_foley/utils/media_utils.py   # never wait on stdin
sed -i 's/torchaudio.save(output_audio_path, audio, sample_rate)/__import__("soundfile").write(output_audio_path, audio.float().cpu().numpy().T, sample_rate)/' infer.py
OFF=--enable_offload; [ "$DEV" = cpu ] && OFF=""
# CPU rehearsal only: the sync encoder hard-codes .cuda() + CUDA autocast (Colab GPU path stays untouched)
[ "$DEV" = cpu ] && sed -i 's/torch.stack(segments, dim=1).cuda()/torch.stack(segments, dim=1).to(next(model_dict.syncformer_model.parameters()).device)/; s/torch.autocast(device_type="cuda", enabled=True, dtype=torch.half)/torch.autocast(device_type="cpu", enabled=True, dtype=torch.bfloat16)/' hunyuanvideo_foley/utils/feature_utils.py
free -m | head -2 | tee -a "$LOG"; nproc | tee -a "$LOG"
echo "== generating sound ($STEPS steps; T4 ~2-4 min per 5 s clip)"
timeout 3600 python infer.py --model_path "$W/foley_ckpt" --model_size xl --single_video "$W/in.mp4" --single_prompt "$PROMPT" \
  --output_dir "$W/foley_out" --num_inference_steps "$STEPS" --device "$DEV" $OFF < /dev/null 2>&1 | tee -a "$LOG" | grep --line-buffered -v -E "it/s\]|s/it\]" | tail -n 5
W2=$(find "$W/foley_out" -name "*.wav" | head -1); [ -n "$W2" ] || { echo "no wav produced"; false; }
cp "$W2" "$W/foley_out/sfx.wav"; ls -la "$W/foley_out"; echo "DONE: $W/foley_out/sfx.wav (+ mp4 with sound in the same folder)"
