"""Free CPU voiceover backup with Kokoro-82M (Apache-2.0). python kokoro_tts.py request.json OUTDIR
request.json: {"lines": [{"name": "vo", "text": "...", "voice": "am_michael", "speed": 1.1}]}  (lang 'a' = US English)
Voices: am_michael, am_adam, am_puck, am_fenrir, af_heart, af_bella, bm_george, bm_lewis (see Kokoro-82M VOICES.md)."""
import json, os, sys, time
import numpy as np, soundfile as sf
from kokoro import KPipeline
req, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
pipes, log = {}, []
for ln in json.load(open(req))["lines"]:
    lang = ln.get("lang", ln.get("voice", "am_michael")[0])
    pipe = pipes.setdefault(lang, KPipeline(lang_code=lang))
    t0 = time.time()
    audio = [a for _, _, a in pipe(ln["text"], voice=ln.get("voice", "am_michael"), speed=ln.get("speed", 1.0), split_pattern=r"\n+")]
    wav = np.concatenate(audio); path = os.path.join(out, ln["name"] + ".wav")
    sf.write(path, wav, 24000)
    log.append(f"{ln['name']}: {path} {len(wav)/24000:.1f} s audio in {time.time()-t0:.1f} s"); print(log[-1], flush=True)
open(os.path.join(out, "LOG.txt"), "w").write("\n".join(log) + "\n")
