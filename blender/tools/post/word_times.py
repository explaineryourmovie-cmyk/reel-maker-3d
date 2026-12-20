"""Word-level timings from a voiceover (faster-whisper, MIT, CPU) -> JSON for captions / acting keys / beat sync.
python word_times.py vo.wav out.json [--model small.en]
out.json: {"words": [{"w": "He", "s": 0.12, "e": 0.30}, ...], "text": "..."}  (seconds). Give it the real script
with --prompt "..." to keep spelling of names right."""
import json, sys, argparse
from faster_whisper import WhisperModel
ap = argparse.ArgumentParser(); ap.add_argument('audio'); ap.add_argument('out')
ap.add_argument('--model', default='small.en'); ap.add_argument('--prompt', default=None)
a = ap.parse_args()
import subprocess, numpy as np
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.float32)  # decode with ffmpeg (PyAV version clashes)
m = WhisperModel(a.model, device='cpu', compute_type='int8')
segs, _ = m.transcribe(audio, word_timestamps=True, initial_prompt=a.prompt, vad_filter=False)
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
json.dump({'words': words, 'text': ' '.join(x['w'] for x in words)}, open(a.out, 'w'), indent=0)
print(len(words), 'words ->', a.out)
