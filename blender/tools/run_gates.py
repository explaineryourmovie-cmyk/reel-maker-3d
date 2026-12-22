"""ONE command, every check before a render (2026-12-22). The render workflow calls this and stops on any FAIL.
usage: python3 run_gates.py <reel folder> [--dump dump.json] [--save_dump F] [--step N] [--stills DIR]     without --dump it makes the dump itself (needs bpy)
Runs reel_gates + first_render_gates + story_gates, then the plan questions a program cannot judge (fixes.json, kind "human"): each needs a written answer
in plan.json "human", so nobody forgets them. The answer is read by people, the program does NOT claim it is true.
--stills renders one small still per place (about 6 s each) and checks that the hero is readable and nothing is too dark, before the long render.
Accept one FAIL on purpose: plan.json "accept": {"EDGE CUT riv": "he leaves the frame, story beat"}. Key = start of the FAIL line, reason needed.
A reel without plan.json + gates.json FAILS. Only the three reels made before the kit (LEGACY) may skip the plan; they still run reel_gates when their gates.json has settings."""
import json, os, subprocess, sys, tempfile
T = os.path.dirname(os.path.abspath(__file__)); LEGACY = ('crowd-cliff', 'crowd-test', 'dad-shoes')
def judge(dump, plan, gates, reel):
    """returns (fails, accepted, other lines)"""
    pl = dict(plan); pl['insert'] = plan.get('insert', []) + plan.get('closeups', []); B = pl.get('beats'); fails, notes = [], []
    if isinstance(B, str): pl['beats'] = json.load(open(os.path.join(reel, B)))['beats']
    fd, tmp = tempfile.mkstemp('.json'); os.close(fd); json.dump(pl, open(tmp, 'w')); args = []
    for k, v in gates.items(): args += ['--' + k, str(v)]
    try:
        for cmd in ([sys.executable, T + '/reel_gates.py', dump] + args, [sys.executable, T + '/first_render_gates.py', dump, tmp], [sys.executable, T + '/story_gates.py', dump, tmp]):
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=reel); L = r.stdout.splitlines(); bad = [l[5:] for l in L if l.startswith('FAIL ')]; fails += bad; notes += [l for l in L if l.startswith('WARN')]
            if r.returncode and not bad: fails.append('CRASH %s: %s' % (os.path.basename(cmd[1]), (r.stderr or r.stdout).strip()[-300:]))
    finally: os.remove(tmp)
    for q in json.load(open(T + '/fixes.json'))['fixes']:
        if q['kind'] == 'human' and len(str(plan.get('human', {}).get(q['id'], '')).split()) < 3: fails.append('UNANSWERED %s: %s' % (q['id'], q['ask']))
    acc = {k: v for k, v in plan.get('accept', {}).items() if len(str(v).split()) >= 3}; ok = [(f, next(k for k in acc if f.startswith(k))) for f in fails if any(f.startswith(k) for k in acc)]
    return [f for f in fails if f not in [o[0] for o in ok]], ['ACCEPTED %s  <- %s' % (f, acc[k]) for f, k in ok], notes
def stills(reel, plan, D, out):
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    from PIL import Image
    from video_check import picture
    os.makedirs(out, exist_ok=True); ts = [a + (b - a) * .6 for a, b, _ in plan['sets']]; env = {**os.environ, 'KIT': T}
    def one(t): r = subprocess.run([sys.executable, 'scene.py', '--times', '%.3f' % t, '--rs', '1', '--spp', '4', '--out', os.path.abspath(out)], cwd=reel, capture_output=True, text=True, env=env); return r.returncode and r.stderr[-300:]
    with ThreadPoolExecutor(2) as ex: err = [e for e in ex.map(one, [0.0] + ts) if e]
    if err: return ['SCENE CRASH while rendering a still: ' + err[0]], []
    pairs, ims = [], []
    for t in [0.0] + ts: i = int(round(t * 30)); im = Image.open(os.path.join(out, 'f%05d.png' % i)).convert('RGB'); ims.append(im.resize((270, 480))); pairs.append((np.asarray(im.convert('L').resize((216, 384))), D[min(i, len(D) - 1)]))
    n = 6; sh = Image.new('RGB', (270 * min(n, len(ims)), 480 * ((len(ims) - 1) // n + 1))); [sh.paste(m, (270 * (i % n), 480 * (i // n))) for i, m in enumerate(ims)]; sh.save(os.path.join(out, 'stills.jpg'), quality=88); return picture(pairs, plan)
def main():
    a = sys.argv; reel = os.path.abspath(a[1]); arg = lambda k: a[a.index(k) + 1] if k in a else None; J = lambda n: json.load(open(os.path.join(reel, n))) if os.path.exists(os.path.join(reel, n)) else None
    g, p = J('gates.json'), J('plan.json')
    if p is None and os.path.basename(reel) in LEGACY:
        if not g: print('SKIPPED old reel from before the kit'); return 0
        d = arg('--dump') or os.path.join(tempfile.mkdtemp(), 'dump.json'); r = 0 if arg('--dump') else subprocess.run([sys.executable, 'scene.py', '--dump', d], cwd=reel, env={**os.environ, 'KIT': T}, stdout=subprocess.DEVNULL).returncode
        return r or subprocess.run([sys.executable, T + '/reel_gates.py', d] + [x for k, v in g.items() for x in ('--' + k, str(v))], cwd=reel).returncode
    if g is None or p is None: print('FAIL NO PLAN %s needs plan.json and gates.json, start with new_reel.py' % reel); return 1
    d = arg('--dump')
    if not d:
        d = os.path.join(tempfile.mkdtemp(), 'dump.json'); r = subprocess.run([sys.executable, 'scene.py', '--dump', d, '--frames', '0', str(int(round(p['dur'] * 30)) - 1)], cwd=reel, capture_output=True, text=True, env={**os.environ, 'KIT': T})
        if r.returncode or not os.path.exists(d): print('FAIL SCENE CRASH', r.stderr[-1500:]); return 1
    if arg('--save_dump'): import shutil; shutil.copy(d, arg('--save_dump'))
    F, A, N = judge(d, p, g, reel)
    if int(arg('--step') or 1) > 1: F.append('STITCHED FRAMES step %s: filled-in frames double the captions and smear limbs, render every frame (step 1)' % arg('--step'))
    if arg('--stills') and not F: f, n = stills(reel, p, json.load(open(d)), arg('--stills')); F += f; N += n
    for l in N + A + ['FAIL ' + f for f in F]: print(l)
    print('ALL GATES', 'FAIL (%d)' % len(F) if F else 'PASS'); return 1 if F else 0
if __name__ == '__main__': sys.exit(main())
