"""Starts kaggle_render.py on the person's Kaggle account, waits, fetches the frames. python3 kaggle_push.py <repo> <tool sha> <sha> <reel> <first> <last> <spp> <out dir>"""
import json, os, pathlib, subprocess, sys, tarfile, time
from kaggle.api.kaggle_api_extended import KaggleApi

repo, tool, sha, reel, first, last, spp, out = sys.argv[1:]
api = KaggleApi()
api.authenticate()
user = api.get_config_value('username')
if not user:
    raise SystemExit('Kaggle did not say which account this token belongs to')
here, d, slug = pathlib.Path(__file__).resolve().parent, pathlib.Path('kernel'), user + '/reel-gpu-render'
d.mkdir(exist_ok=True)
os.makedirs(out, exist_ok=True)
job = dict(repo=repo, tool_sha=tool, sha=sha, reel=reel, first=int(first), last=int(last), spp=int(spp))
code = (here / 'kaggle_render.py').read_text()
assert code.count('JOB = {}') == 1
(d / 'run.py').write_text(code.replace('JOB = {}', 'JOB = ' + repr(job)))
(d / 'kernel-metadata.json').write_text(json.dumps(dict(id=slug, title='reel gpu render', code_file='run.py', language='python', kernel_type='script', is_private=True,
                                                        enable_gpu=True, enable_internet=True, machine_shape='NvidiaTeslaT4')))
k = lambda *a: subprocess.run(['kaggle', *a], capture_output=True, text=True)
p = k('kernels', 'push', '-p', str(d), '-t', '5400')
print(p.stdout, p.stderr)
if p.returncode or 'successfully pushed' not in p.stdout:
    raise SystemExit('Kaggle refused the job (phone number not verified?)')
time.sleep(20)  # the status of the version before is shown for a moment
end, s = time.time() + 5700, ''
while time.time() < end:
    s = (k('kernels', 'status', slug).stdout or '').strip().lower()
    print(time.strftime('%H:%M:%S'), s, flush=True)
    if any(w in s for w in ('complete', 'error', 'cancel')):
        break
    time.sleep(30)
print(k('kernels', 'logs', slug).stdout[-5000:])
print(k('kernels', 'output', slug, '-p', out, '-o').stderr[-500:])
print(k('quota').stdout)
t = pathlib.Path(out, 'frames.tar')
if t.exists():
    with tarfile.open(t) as f:
        f.extractall(out, filter='data')
    t.unlink()
got, want = len(list(pathlib.Path(out).glob('f?????.png'))), int(last) - int(first) + 1
print(got, 'of', want, 'frames')
sys.exit(0 if got == want else 1)
