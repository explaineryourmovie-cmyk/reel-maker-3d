"""Renders frames of a reel on Kaggle's two free T4 cards. kaggle_push.py fills in JOB and starts it.
The frames are cut into short pieces that the cards take one after the other, so a slow scene never leaves a card idle; a piece that fails is tried once more.
Leaves frames.tar and report.json in /kaggle/working."""
import json, os, pathlib, queue, subprocess, sys, threading, time

JOB = {}  # filled in: repo, tool_sha, sha, reel, ranges, spp, per_card, piece, env
W, OUT = '/tmp/w', '/kaggle/working'
APT = 'libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1'


def sh(c):
    print('$', c, flush=True)
    subprocess.run(c, shell=True, check=True)


def checkout(sha, folder):
    sh(f'git init -q {folder} && cd {folder} && git fetch -q --depth 1 https://github.com/{JOB["repo"]} {sha} && git checkout -q FETCH_HEAD')


def piece(card, a, b, slot, log):
    """Renders frames a..b on one card, True when all are there."""
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(card), **JOB['env'])
    cmd = [f'{W}/py/bin/python', f'{W}/tool/blender/gpu/gpu_run.py', f'{W}/src/blender/tools', f'{W}/src/{JOB["reel"]}/scene.py',
           '--frames', str(a), str(b), '--rs', '2', '--spp', str(JOB['spp']), '--out', f'{W}/frames']
    last, tail = None, []
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    beat = [time.time()]

    def watch():  # a piece without a sign of life for 15 minutes is stopped and tried again
        while p.poll() is None:
            if time.time() - beat[0] > 900:
                p.kill()
            time.sleep(5)

    threading.Thread(target=watch, daemon=True).start()
    for line in p.stdout:
        beat[0] = time.time()
        tail = (tail + [line.rstrip()])[-25:]
        if line.startswith('DEVICE'):
            log['device'] = line[7:].strip()
        if line.startswith('frame '):
            now = time.time()
            if last:
                log['gaps'].append(now - last)  # without the start-up
                log['sec'][int(line.split()[1])] = round(now - last, 2)
            last = now
    if p.wait():
        print(f'card {card} slot {slot}: {a}-{b} FAILED\n' + '\n'.join(tail), flush=True)
        return False
    print(f'card {card} slot {slot}: {a}-{b} done', flush=True)
    return True


def worker(card, slot, q, log):
    while True:
        try:
            a, b, again = q.get_nowait()
        except queue.Empty:
            return
        if not piece(card, a, b, slot, log) and not again:
            q.put((a, b, True))


def main():
    t0 = time.time()
    sh('nvidia-smi -L')  # stops here when Kaggle gave no card
    cards = len(subprocess.check_output(['nvidia-smi', '-L'], text=True).strip().splitlines())
    sh(f'apt-get update -qq && apt-get install -y -qq {APT} > /dev/null')
    sh(f'pip install -q uv && uv venv -q -p 3.13 {W}/py && uv pip install -q -p {W}/py/bin/python bpy==5.3.1 OpenEXR numpy pillow')  # bpy 5.3 needs python 3.13
    checkout(JOB['sha'], W + '/src')
    checkout(JOB['tool_sha'], W + '/tool')
    ready = time.time() - t0
    q, log = queue.Queue(), dict(device='?', gaps=[], sec={})
    for a, b in JOB['ranges']:
        n = b - a + 1
        k = min(n, max(cards * JOB['per_card'], round(n / JOB['piece'])))
        for i in range(k):
            q.put((a + n * i // k, a + n * (i + 1) // k - 1, False))
    T = [threading.Thread(target=worker, args=(c, s, q, log)) for s in range(JOB['per_card']) for c in range(cards)]
    [t.start() for t in T]
    [t.join() for t in T]
    step, keep = int(JOB['env'].get('FRAME_STEP') or 1), {int(x) for x in JOB['env'].get('FRAME_KEEP', '').split(',') if x}
    want = sum(f % step == 0 or f in keep for a, b in JOB['ranges'] for f in range(a, b + 1))
    got, spent = len(list(pathlib.Path(W, 'frames').glob('f?????.png'))), time.time() - t0
    rep = dict(cards=cards, per_card=JOB['per_card'], device=log['device'], frames=got, wanted=want, install_sec=round(ready), total_sec=round(spent),
               sec_per_frame=round((spent - ready) / got, 2) if got else None, sec_per_frame_one_process=round(sum(log['gaps']) / len(log['gaps']), 2) if log['gaps'] else None)
    print('REPORT', json.dumps(rep), flush=True)
    json.dump(dict(rep, sec=log['sec']), open(OUT + '/report.json', 'w'))
    if got:
        sh(f'tar -cf {OUT}/frames.tar -C {W}/frames $(cd {W}/frames && ls | grep -E "^f[0-9]+.png$")')
    sys.exit(0 if got == want else 1)


if __name__ == '__main__':
    main()
