"""Every picture of a scene, without drawing it: poses, cameras and ALL painters (rain, dust, hits, edit look, captions) run on a grey picture with a flat depth. About 1 second a picture.
A render machine that meets a crash stops and leaves a hole of ten pictures, and the clip looks finished (all-good grind, 2026-12-25: "430 of 440 frames", the hit on beat 19 had no place yet). So run this before a clip or a render is requested.
usage: python3 dry_run.py <scene file> [first last] [--jobs 4]      exit 1 if any picture crashes"""
import importlib.util, os, subprocess, sys, tempfile, traceback
T = os.path.dirname(os.path.abspath(__file__))
def grey(dst, *a, **k):
    import numpy as np
    from PIL import Image
    Image.new('RGB', (540, 960), (70, 74, 84)).save(dst); z = np.full((960, 540), 4., np.float32); np.save(dst + '.z.npy', z[::2, ::2]); np.save(dst + '.zf.npy', z)
def part(f, frames):
    H = os.path.dirname(os.path.abspath(f)); os.chdir(H); sys.path[:0] = [H, T]; os.environ['NOBLUR'] = '1'; sys.argv = [f]; import reelkit, stick_stage
    sp = importlib.util.spec_from_file_location('dry', os.path.abspath(f)); m = importlib.util.module_from_spec(sp); sys.modules['dry'] = m; sp.loader.exec_module(m); reelkit.shoot = stick_stage.shoot = grey; R = m.R; n = int(round(R.dur * 30)); bad = {}; d = tempfile.mkdtemp()
    for k in frames:
        if k >= n: continue
        try: R.frame(k / 30, 1, 1, os.path.join(d, 'f%05d.png' % k)); [os.remove(os.path.join(d, q)) for q in os.listdir(d)]
        except Exception: e = traceback.format_exc().strip().splitlines(); w = [q.strip() for q in e if q.strip().startswith('File') and 'dry_run' not in q][-1:]; bad.setdefault((e[-1], w[0] if w else ''), []).append(k)
    for (e, w), F in bad.items(): print('CRASH in pictures %s: %s   %s' % (', '.join(map(str, F[:12])) + (' ...' if len(F) > 12 else ''), e, w))
    print('part ok' if not bad else 'part bad', len(frames), flush=True); return not bad
if __name__ == '__main__':
    av = sys.argv[1:]; J = int(av.pop(av.index('--jobs') + 1)) if '--jobs' in av else 4; av = [a for a in av if a != '--jobs']
    if '--part' in av: i = av.index('--part'); sys.exit(0 if part(av[0], [int(v) for v in av[i + 1].split(',')]) else 1)
    a, b = (int(av[1]), int(av[2])) if len(av) > 2 else (0, 99999)
    if b == 99999: b = int(subprocess.run([sys.executable, '-c', "import sys, os; f = sys.argv[1]; H = os.path.dirname(os.path.abspath(f)); os.chdir(H); sys.path[:0] = [H, sys.argv[2]]; sys.argv = [f]; import importlib.util as U; s = U.spec_from_file_location('d', os.path.abspath(f)); m = U.module_from_spec(s); sys.modules['d'] = m; s.loader.exec_module(m); print('N', int(round(m.R.dur * 30)) - 1)", os.path.abspath(av[0]), T], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(av[0]))).stdout.split('N ')[-1])
    n = -(-(b - a + 1) // J); P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), os.path.abspath(av[0]), '--part', ','.join(map(str, range(a + j * n, min(b, a + (j + 1) * n - 1) + 1)))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for j in range(J) if a + j * n <= b]; ok = True
    for p in P:
        o = p.communicate()[0]; ok &= p.returncode == 0; print('\n'.join(l for l in o.splitlines() if l.startswith(('CRASH', 'part'))) or o[-900:])
    print('DRY RUN %d pictures' % (b - a + 1), 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
