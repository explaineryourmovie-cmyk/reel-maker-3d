"""Hook score: predicted share of viewers who keep watching past 5 s (ECR, SnapUGC model, Snap / ECCV 2024, SROCC ~0.66).
usage: python hook_score.py <workdir from setup.sh> video1.mp4 [video2.mp4 ...] [--secs 0,6] [--title "..."] [--out score.md]
--secs: 0 = whole video, N = only the first N seconds (default 0,6). Use it to RANK versions (ours vs ref, hook A vs B):
the model learned on real Snapchat clips, so treat the number as relative, not as exact views.
Videos are pre-scaled to 256x452 portrait 30 fps (the model resizes to that anyway; full-size frames would need 30 GB RAM)."""
import sys, os, csv, subprocess, hashlib, time
a = sys.argv[1:]; arg = lambda k, d: a[a.index(k) + 1] if k in a else d
W = os.path.abspath(a[0]); vids = [x for i, x in enumerate(a[1:], 1) if not x.startswith('--') and not a[i - 1].startswith('--')]
secs = [float(x) for x in arg('--secs', '0,6').split(',')]; title = arg('--title', ''); out = arg('--out', 'hook_score.md')
E = os.path.join(W, 'r', 'ECR_inference'); vd = os.path.join(W, 'clips'); os.makedirs(vd, exist_ok=True)
rows = []
for v in vids:
    for s in secs:
        vid = hashlib.md5(('%s|%s' % (os.path.abspath(v), s)).encode()).hexdigest()
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', v] + (['-t', str(s)] if s > 0 else []) + ['-vf', 'scale=256:452,fps=30', '-c:v', 'libx264', '-crf', '16', '-c:a', 'aac', '-ar', '16000', os.path.join(vd, vid + '.mp4')]
        subprocess.check_call(cmd); rows.append((vid, os.path.basename(v), 'whole' if s == 0 else 'first %g s' % s))
with open(os.path.join(W, 'clips.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Id', 'Title', 'Description', 'Download_link']); [w.writerow([r[0], title, '', '']) for r in rows]
res = os.path.join(W, 'ecr_out.csv'); t0 = time.time()
subprocess.check_call([sys.executable, 'test_SnapUGC_baseline.py', '--videos_dir', vd, '--csv_file', os.path.join(W, 'clips.csv')], cwd=E, env=dict(os.environ, HOOK_OUT=res))
ecr = {r['Id']: float(r['ECR']) for r in csv.DictReader(open(res))}
lines = ['# Hook score (ECR = predicted share who watch past 5 s; higher is better; compare versions, not absolute)', '',
         '| video | part | ECR |', '|---|---|---|'] + ['| %s | %s | %.3f |' % (r[1], r[2], ecr.get(r[0], float('nan'))) for r in rows]
lines += ['', 'Model: SnapUGC ECR baseline (github.com/dasongli1/SnapUGC_Engagement @4e0ce31). Run time %.0f s.' % (time.time() - t0)]
open(out, 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
