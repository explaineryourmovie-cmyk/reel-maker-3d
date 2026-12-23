"""Renders frames of a reel on Modal graphics cards. Started by the workflow "GPU render test" (needs MODAL_TOKEN_ID / MODAL_TOKEN_SECRET).
GPU=L4 BOXES=10 SRC=<repo checkout with the reel> modal run blender/gpu/modal_render.py --reel blender/reels/x --first 0 --last 59 --spp 12 --out DIR
Limits: one machine stops after 30 minutes and nothing is retried, so a broken run cannot eat the month's credit."""
import json, os, pathlib, subprocess, sys, time
import modal

GPU, BOXES, SRC = os.environ.get('GPU', 'L4'), int(os.environ.get('BOXES', '10')), os.environ.get('SRC', '.')
CORES, MEM_GB = 2, 8
PER_HOUR = dict(T4=.54, L4=.74, A10=.99, L40S=1.99)  # modal.com/pricing 2026-12-22, dollars
PER_SEC = PER_HOUR[GPU] / 3600 + CORES * .0000131 + MEM_GB * .00000222
APT = ['libxrender1', 'libxxf86vm1', 'libxfixes3', 'libxi6', 'libxkbcommon0', 'libsm6', 'libgl1', 'libegl1']

image = modal.Image.debian_slim(python_version='3.13').apt_install(*APT).pip_install('bpy==5.3.1', 'OpenEXR', 'numpy', 'pillow')
if modal.is_local():
    here = pathlib.Path(__file__).resolve().parent
    image = (image.add_local_dir(os.path.join(SRC, 'blender/tools'), '/w/blender/tools')
             .add_local_dir(os.path.join(SRC, os.environ['REEL']), '/w/' + os.environ['REEL'], ignore=['out/**'])
             .add_local_file(str(here / 'gpu_run.py'), '/w/gpu_run.py'))
app = modal.App('reel-render', image=image)


@app.function(gpu=GPU, cpu=CORES, memory=MEM_GB * 1024, max_containers=BOXES, timeout=1800, retries=0, scaledown_window=5)
def render(reel, first, last, spp):
    t0 = time.time()
    cmd = [sys.executable, '/w/gpu_run.py', '/w/blender/tools', '/w/%s/scene.py' % reel, '--frames', str(first), str(last), '--rs', '2', '--spp', str(spp), '--out', '/tmp/f']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    done, device, tail = {}, '?', []
    for line in p.stdout:
        tail = (tail + [line.rstrip()])[-25:]
        if line.startswith('DEVICE'):
            device = line[7:].strip()
        if line.startswith('frame '):
            done[int(line.split()[1])] = round(time.time() - t0, 2)
    code = p.wait()
    pngs = {q.name: q.read_bytes() for q in pathlib.Path('/tmp/f').glob('f?????.png')}
    return dict(code=code, device=device, done=done, sec=time.time() - t0, tail=tail, pngs=pngs)


@app.local_entrypoint()
def main(reel: str, first: int, last: int, spp: int, out: str):
    n = last - first + 1
    boxes = min(BOXES, n)
    cuts = [first + n * i // boxes for i in range(boxes + 1)]
    jobs = [(reel, a, b - 1, spp) for a, b in zip(cuts, cuts[1:])]
    os.makedirs(out, exist_ok=True)
    t0, got, busy, steady, device, bad = time.time(), 0, 0., [], '?', 0
    for r in render.starmap(jobs, return_exceptions=True, wrap_returned_exceptions=False):
        if isinstance(r, Exception):
            bad += 1
            print('MACHINE FAILED', repr(r)[:400])
            continue
        for name, data in r['pngs'].items():
            pathlib.Path(out, name).write_bytes(data)
        got += len(r['pngs'])
        busy += r['sec']
        device = r['device']
        at = [r['done'][k] for k in sorted(r['done'])]
        steady += [b - a for a, b in zip(at, at[1:])]  # without the start-up of each machine
        if r['code']:
            bad += 1
            print('SCENE FAILED\n' + '\n'.join(r['tail']))
    rep = dict(gpu=GPU, device=device, machines=boxes, frames=got, wanted=n, wall_sec=round(time.time() - t0), machine_sec=round(busy),
               sec_per_frame=round(sum(steady) / len(steady), 2) if steady else None, est_dollars=round(busy * PER_SEC, 3),
               est_dollars_per_frame=round(busy * PER_SEC / got, 5) if got else None)
    print('REPORT', json.dumps(rep))
    with open(os.path.join(out, 'report.jsonl'), 'a') as f:
        f.write(json.dumps(rep) + '\n')
    if bad or got != n:
        raise SystemExit('%d of %d frames, %d failed machines' % (got, n, bad))
