"""What does the song say? Free, on GitHub: python song_words.py song.wav out.txt. Reads it at normal pitch, sped back up (for slowed versions) and once translated to English.
Sung and slowed vocals transcribe badly: trust a line only when both speeds agree. Times are seconds in the given file."""
import subprocess, sys, numpy as np
from faster_whisper import WhisperModel
f, out = sys.argv[1:3]; m = WhisperModel('large-v3', device='cpu', compute_type='int8'); L = []
for k in (1.0, 1.2, 1.35):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', 'aresample=48000,asetrate=%d' % (48000 * k), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    for task in ('transcribe', 'translate'):
        s, i = m.transcribe(a, task=task, beam_size=5, condition_on_previous_text=False, vad_filter=False); L.append('== speed %.2f %s, language %s %.2f, others %s' % (k, task, i.language, i.language_probability, sorted(i.all_language_probs or [], key=lambda x: -x[1])[:4])); L += ['%5.1f-%5.1f logprob %.2f no-speech %.2f |%s' % (q.start * k, q.end * k, q.avg_logprob, q.no_speech_prob, q.text) for q in s]
open(out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
