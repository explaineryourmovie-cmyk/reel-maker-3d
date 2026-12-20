"""Free background music with ACE-Step 1.5 (MIT) on a CPU GitHub runner. DiT turbo only (no LM) = instrumental.
Run from the ACE-Step checkout: python ace_music.py request.json OUTDIR
request.json: {"tracks": [{"name": "playful", "caption": "...", "duration": 30, "bpm": 110, "seed": 7}]}"""
import json, os, sys, time, shutil
req, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.getcwd())
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music

dit = AceStepHandler()
t0 = time.time()
msg, ok = dit.initialize_service(project_root=os.getcwd(), config_path="acestep-v15-turbo", device="cpu", offload_to_cpu=False)
print("DiT init", ok, round(time.time() - t0), "s", msg, flush=True)
if not ok: sys.exit(1)
llm = LLMHandler()  # not initialised -> DiT-only
log = []
for t in json.load(open(req))["tracks"]:
    p = GenerationParams(task_type="text2music", thinking=False, caption=t["caption"], lyrics="[Instrumental]",
                         instrumental=True, bpm=t.get("bpm"), duration=t.get("duration", 30),
                         inference_steps=t.get("steps", 8), guidance_scale=1.0, seed=t.get("seed", -1))
    c = GenerationConfig(batch_size=1, audio_format="mp3", use_random_seed=t.get("seed", -1) < 0)
    t0 = time.time()
    r = generate_music(dit, llm, params=p, config=c, save_dir="/tmp/ace_out")
    dt = round(time.time() - t0)
    if not r.success:
        print("FAILED", t["name"], r.status_message, flush=True); log.append(f"{t['name']}: FAILED {r.status_message}"); continue
    src = r.audios[0]["path"]; dst = os.path.join(out, t["name"] + os.path.splitext(src)[1])
    shutil.copy(src, dst); print("OK", dst, dt, "s", flush=True); log.append(f"{t['name']}: {dst} ({dt} s on CPU)")
open(os.path.join(out, "LOG.txt"), "w").write("\n".join(log) + "\n")
sys.exit(0 if all("FAILED" not in l for l in log) else 1)
