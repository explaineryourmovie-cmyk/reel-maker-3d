"""The kit's checks on ONE part of a long reel. usage: python3 dev/gate_part.py scene_grind.py 394 833 [dump.json]
The checks want a whole reel (hook on frame 1, plan.json); this makes the dump, moves its time to 0, builds the plan from the scene's own SETS and hits
and prints only what a part can answer (no hook, no ending line, no length)."""
import importlib.util, json, os, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(H, '../../tools'); os.chdir(H); sys.path[:0] = [H, K]
import run_gates
f0, f1 = int(sys.argv[2]), int(sys.argv[3]); av = sys.argv; sys.argv = [av[1]]
sp = importlib.util.spec_from_file_location('part', av[1]); m = importlib.util.module_from_spec(sp); sys.modules['part'] = m; sp.loader.exec_module(m)
if len(av) > 4 and os.path.exists(av[4]): D = json.load(open(av[4]))
else:
    D = m.R.dump(range(f0, f1 + 1))
    if len(av) > 4: json.dump(D, open(av[4], 'w'))
z = f0 / 30; D = [dict(q, t=q['t'] - z) for q in D if f0 <= round(q['t'] * 30) <= f1]
S = [[max(0, m.AT(a) - z), m.AT(b) - z, n] for a, b, n in m.SETS if m.AT(b) > z and m.AT(a) < z + len(D) / 30]
B = [m.AT(b / 2) - z for b in range(0, 70)]; P = dict(dur=len(D) / 30, max_dur=60, hero='hero', beats=[b for b in B if b >= 0], sets=S, hits=[m.AT(b) - z for b in getattr(m, 'HITS', []) if m.AT(b) >= z], size=[.1, 1.4], insert=[], closeups=[], montage=[], ramps=[], swings=[], flashes=[], fx=False, detail=0, human={})
F, A, W = run_gates.judge(*(lambda p: (json.dump(D, open(p, 'w')), p)[1:])(tempfile.mktemp('.json')), P, {'ref_cuts': ','.join('%.3f' % s[0] for s in S[1:])}, H)
no = ('UNANSWERED', 'HOOK', 'LENGTH', 'EDIT no', 'NO ENDING', 'SOUND', 'BEATS', 'FRAMING')
for f in F:
    if not f.startswith(no): print('FAIL', f)
for w in W: print(w)
print(len(D), 'pictures checked')
