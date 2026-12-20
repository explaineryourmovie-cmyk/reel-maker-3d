#!/usr/bin/env python3
"""Video clarity checker: BLIND Gemini A/B per time window, both orders (Gemini favours whatever is labelled
'reference', so neither clip is named; each window is scored twice with A/B swapped and averaged).
usage: python3 -I gem_windows.py ours.mp4 ref.mp4 [--win 2] [--from 0 --to 43] > windows.md
Key: ~/.gemini_key only (never in files). Model: env GEMINI_MODEL (default gemini-3-flash-preview).
PASS = ours > ref on 'readability' and 'overall' in EVERY window."""
import json, os, re, subprocess, sys, tempfile, base64, urllib.request
a = sys.argv[1:]; ours, ref = a[0], a[1]; win = float(a[a.index('--win') + 1]) if '--win' in a else 2.0
t0 = float(a[a.index('--from') + 1]) if '--from' in a else 0.0
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', ref]).decode())
t1 = float(a[a.index('--to') + 1]) if '--to' in a else dur
KEY = open(os.path.expanduser('~/.gemini_key')).read().strip(); MODEL = os.environ.get('GEMINI_MODEL', 'gemini-3-flash-preview')
P = """Two short clips (same moment of two different stickman animations of the same story). Neither is the original; judge blind.
CLIP A is first, CLIP B second. For each: can a first-time viewer understand in 1 second what is happening and who matters?
Is any body passing through another, any camera move confusing, anything unreadable? Be strict.
Then end with exactly: SCORES A/B: readability=X/Y motion=X/Y camera=X/Y look=X/Y overall=X/Y (out of 10) and one line 'FIX B:' with the single biggest fix for clip B."""
def clip(src, t, d, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-t', str(d), '-vf', 'scale=360:640', '-an', '-c:v', 'libx264', '-crf', '28', out], check=True)
def ask(pa, pb):
    parts = [{'text': P}] + [{'inline_data': {'mime_type': 'video/mp4', 'data': base64.b64encode(open(p, 'rb').read()).decode()}} for p in (pa, pb)]
    r = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json.dumps({'contents': [{'parts': parts}]}).encode(), {'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    txt = ''.join(p.get('text', '') for p in json.loads(urllib.request.urlopen(r, timeout=300).read())['candidates'][0]['content']['parts'])
    sc = dict((k, (float(x), float(y))) for k, x, y in re.findall(r'(\w+)=([\d.]+)/([\d.]+)', txt.split('SCORES')[-1]))
    fx = re.findall(r'FIX B:(.*)', txt); return sc, (fx[-1].strip() if fx else '')
tmp = tempfile.mkdtemp(); t = t0; fails = 0
print('| window | readability ours/ref | overall ours/ref | camera ours/ref | verdict | fix for ours |\n|---|---|---|---|---|---|')
while t < t1 - 0.2:
    d = min(win, t1 - t); po, pr = f'{tmp}/o.mp4', f'{tmp}/r.mp4'; clip(ours, t, d, po); clip(ref, t, d, pr)
    s1, f1 = ask(pr, po); s2, _ = ask(po, pr)  # order 1: ours = B ; order 2: ours = A
    avg = {k: ((s1[k][1] + s2[k][0]) / 2, (s1[k][0] + s2[k][1]) / 2) for k in s1 if k in s2}
    ok = all(avg.get(k, (0, 9))[0] > avg.get(k, (0, 9))[1] for k in ('readability', 'overall')); fails += not ok
    g = lambda k: '%.1f/%.1f' % avg[k] if k in avg else '-'
    print(f"| {t:.1f}-{t + d:.1f} | {g('readability')} | {g('overall')} | {g('camera')} | {'WIN' if ok else 'LOSE'} | {f1} |"); sys.stdout.flush(); t += win
print(f"\n{'PASS' if not fails else 'FAIL'}: {fails} losing windows")
