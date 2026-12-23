"""Renders frames of a reel on the person's Kaggle account (two free T4 cards, 30 h a week), waits, fetches them. Runs inside a GitHub job with the secret KAGGLE_API_TOKEN.
python3 kaggle_push.py --reel blender/reels/x --ranges "0-120 300-360" --spp 12 --out frames [--sha COMMIT] [--per_card 2]
The reel, its kit and this folder are fetched from this public repo by commit, so everything must be pushed first. FRAME_STEP and FRAME_KEEP are passed on."""
import argparse, json, os, pathlib, subprocess, sys, tarfile, time
from kaggle.api.kaggle_api_extended import KaggleApi

A = argparse.ArgumentParser()
A.add_argument('--reel', required=True)
A.add_argument('--ranges', required=True)
A.add_argument('--spp', type=int, default=12)
A.add_argument('--out', default='frames')
A.add_argument('--sha', default='')
A.add_argument('--per_card', type=int, default=2)
A.add_argument('--piece', type=int, default=60)
A.add_argument('--name', default='reel gpu render')  # another name = its own machine next to a running render
A.add_argument('--hours', type=float, default=4.5)
A.add_argument('--queue', type=float, default=0)  # minutes to wait for a free card before GitHub renders instead: 60 for a whole video (still faster), 15 for a few frames
A.add_argument('--whole', action='store_true')  # the whole video, not a few frames for a video that exists
a = A.parse_args()
a.queue = a.queue or (60 if a.whole else 15)
here = pathlib.Path(__file__).resolve().parent
head = subprocess.check_output(['git', '-C', str(here), 'rev-parse', 'HEAD'], text=True).strip()
made = pathlib.Path(a.reel, 'out', 'machine.txt')
if not a.whole and made.exists() and made.read_text().strip() == 'github':  # GitHub draws touching surfaces black (awnings, rug), Kaggle clean: mixed frames change the look
    raise SystemExit('This video was rendered on GitHub. One machine per video: patch it on GitHub or render all of it on Kaggle')
ranges = [[int(x) for x in r.split('-')] for r in a.ranges.split()]
env = {k: os.environ[k] for k in ('FRAME_STEP', 'FRAME_KEEP') if os.environ.get(k)}
job = dict(repo=os.environ['GITHUB_REPOSITORY'], tool_sha=head, sha=a.sha or head, reel=a.reel.strip('/'), ranges=ranges, spp=a.spp, per_card=a.per_card, piece=a.piece, env=env)

api = KaggleApi()
api.authenticate()
user = api.get_config_value('username')
if not user:
    raise SystemExit('Kaggle did not say which account this token belongs to')
d, slug = pathlib.Path('/tmp/kernel'), user + '/' + a.name.replace(' ', '-')
d.mkdir(exist_ok=True)
os.makedirs(a.out, exist_ok=True)
code = (here / 'kaggle_render.py').read_text()
assert code.count('JOB = {}') == 1
(d / 'run.py').write_text(code.replace('JOB = {}', 'JOB = ' + repr(job)))
(d / 'kernel-metadata.json').write_text(json.dumps(dict(id=slug, title=a.name, code_file='run.py', language='python', kernel_type='script', is_private=True,
                                                        enable_gpu=True, enable_internet=True, machine_shape='NvidiaTeslaT4')))


def k(*c):
    return subprocess.run(['kaggle', *c], capture_output=True, text=True)


p = k('kernels', 'push', '-p', str(d), '-t', str(int(a.hours * 3600)))
print(p.stdout, p.stderr)
if p.returncode or 'successfully' not in p.stdout:
    raise SystemExit('Kaggle refused the job')
time.sleep(20)  # the status of the version before is shown for a moment
t0, end, old = time.time(), time.time() + a.hours * 3600 + a.queue * 60, ''
while time.time() < end:
    s = (k('kernels', 'status', slug).stdout or '').strip().lower()
    if s != old:
        print(time.strftime('%H:%M:%S'), s, flush=True)
    old = s
    if any(w in s for w in ('complete', 'error', 'cancel')):
        break
    if 'queued' in s and time.time() - t0 > a.queue * 60:
        print(k('kernels', 'delete', slug, '-y').stdout)  # or it would start later and use up free hours
        raise SystemExit('No free card at Kaggle for %d minutes' % a.queue)
    time.sleep(30)
print(k('kernels', 'logs', slug).stdout[-6000:])
print(k('kernels', 'output', slug, '-p', a.out, '-o').stderr[-500:])
print(k('quota').stdout)
t = pathlib.Path(a.out, 'frames.tar')
if t.exists():
    with tarfile.open(t) as f:
        f.extractall(a.out, filter='data')
    t.unlink()
rep = pathlib.Path(a.out, 'report.json')
rep = json.loads(rep.read_text()) if rep.exists() else {}
print(rep.get('frames'), 'of', rep.get('wanted'), 'frames')
sys.exit(0 if rep and rep['frames'] == rep['wanted'] else 1)
