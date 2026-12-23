"""Renders frames of a reel on Kaggle's two free T4 cards, one half per card. The workflow "GPU render test" fills in JOB and starts it.
Leaves frames.tar and report.json in /kaggle/working."""
import json, os, pathlib, subprocess, sys, threading, time

JOB = {}  # filled in: repo, tool_sha, sha, reel, first, last, spp
W, OUT = '/tmp/w', '/kaggle/working'
APT = 'libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1'


def sh(c):
    print('$', c, flush=True)
    subprocess.run(c, shell=True, check=True)


def checkout(sha, folder):
    sh(f'git init -q {folder} && cd {folder} && git fetch -q --depth 1 https://github.com/{JOB["repo"]} {sha} && git checkout -q FETCH_HEAD')


def half(card, a, b, res):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(card))
    cmd = [f'{W}/py/bin/python', f'{W}/tool/blender/gpu/gpu_run.py', f'{W}/src/blender/tools', f'{W}/src/{JOB["reel"]}/scene.py',
           '--frames', str(a), str(b), '--rs', '2', '--spp', str(JOB['spp']), '--out', f'{W}/frames']
    t0, at, device, tail = time.time(), [], '?', []
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        tail = (tail + [line.rstrip()])[-25:]
        if line.startswith('DEVICE'):
            device = line[7:].strip()
        if line.startswith('frame '):
            at.append(time.time() - t0)
            print(f'card {card}: {line.strip()} at {at[-1]:.0f} s', flush=True)
    res[card] = dict(code=p.wait(), device=device, at=at)
    if res[card]['code']:
        print(f'card {card} FAILED\n' + '\n'.join(tail), flush=True)


def main():
    t0 = time.time()
    sh('nvidia-smi -L')  # stops here when Kaggle gave no card
    cards = len(subprocess.check_output(['nvidia-smi', '-L'], text=True).strip().splitlines())
    sh(f'apt-get update -qq && apt-get install -y -qq {APT} > /dev/null')
    sh(f'pip install -q uv && uv venv -q -p 3.13 {W}/py && uv pip install -q -p {W}/py/bin/python bpy==5.3.1 OpenEXR numpy pillow')  # bpy 5.3 needs python 3.13
    checkout(JOB['sha'], W + '/src')
    checkout(JOB['tool_sha'], W + '/tool')
    ready = time.time() - t0
    a, n, res = JOB['first'], JOB['last'] - JOB['first'] + 1, {}
    cuts = [a + n * i // cards for i in range(cards + 1)]
    T = [threading.Thread(target=half, args=(i, cuts[i], cuts[i + 1] - 1, res)) for i in range(cards) if cuts[i + 1] > cuts[i]]
    [t.start() for t in T]
    [t.join() for t in T]
    got = len(list(pathlib.Path(W, 'frames').glob('f?????.png')))
    gaps = [y - x for r in res.values() for x, y in zip(r['at'], r['at'][1:])]  # without the start-up
    rep = dict(cards=cards, device=[r['device'] for r in res.values()], frames=got, wanted=n, install_sec=round(ready), total_sec=round(time.time() - t0),
               sec_per_frame_per_card=round(sum(gaps) / len(gaps), 2) if gaps else None)
    print('REPORT', json.dumps(rep), flush=True)
    json.dump(rep, open(OUT + '/report.json', 'w'))
    if got:
        sh(f'tar -cf {OUT}/frames.tar -C {W}/frames $(cd {W}/frames && ls f?????.png)')
    sys.exit(0 if got == n else 1)


if __name__ == '__main__':
    main()
