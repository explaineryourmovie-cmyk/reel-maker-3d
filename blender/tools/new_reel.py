"""Start a new reel with every fix already in it (2026-12-22).
usage: python3 blender/tools/new_reel.py <name> <song.mp3> [--from 19.9] [--dur 28]      makes blender/reels/<name>/ from blender/starter
Cuts the song so it is loud on frame 1, finds the real beats, copies the starter. Then: write the story into plan.json + scene.py, run_gates.py, render workflow."""
import json, os, shutil, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__)); a = sys.argv; arg = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
name, song = a[1], a[2]; st, dur = arg('--from', 0.0), arg('--dur', 16.0); R = os.path.join(T, '..', 'reels', name)
if os.path.exists(R): sys.exit('%s exists already, pick another name' % R)
if dur > 60: sys.exit('longer than 60 s')
shutil.copytree(os.path.join(T, '..', 'starter'), R, ignore=shutil.ignore_patterns('__pycache__', 'out'))
trim = 'silenceremove=start_periods=1:start_threshold=-48dB'   # sound from frame 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(st), '-i', song, '-af', '%s,atrim=0:%s,afade=t=out:st=%s:d=0.5' % (trim, dur, max(0, dur - .5)), '-ar', '48000', '-ac', '2', R + '/audio.wav'], check=True)
subprocess.run([sys.executable, T + '/beat_map.py', R + '/audio.wav', R + '/beats.json'], check=True)
B = json.load(open(R + '/beats.json'))['beats']; p = json.load(open(R + '/plan.json')); sn = lambda t: min(B, key=lambda b: abs(b - t)) if B else t
k = dur / p['dur']; end = dur   # stretch the starter's times over this song and snap every one onto a real beat
p['sets'] = [[0 if i == 0 else sn(x * k), sn(y * k) if i < len(p["sets"]) - 1 else end, n] for i, (x, y, n) in enumerate(p['sets'])]; p['hits'] = sorted({sn(h * k) for h in p['hits']}); p['swings'] = [sn(h * k) for h in p['swings']]
p['ramps'] = [[round(sn(h * k) - .9, 3), sn(h * k), q, round(sn(h * k) + .3, 3)] for _, h, q, _ in p['ramps']]; p['closeups'] = [p['sets'][-1][:2]]; p['montage'] = []; p['dur'] = dur; p['max_dur'] = max(30, dur); p['human'] = {}
json.dump(p, open(R + '/plan.json', 'w'), indent=1); print('made', os.path.normpath(R), '| beats:', len(B), '| next: plan.json (answer "human"), scene.py, then run_gates.py')
