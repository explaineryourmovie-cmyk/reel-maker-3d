"""No picture needed: every joint of him, the guard, the pair and the crowd, frame by frame. Lists joints that jump (acceleration), feet that slide while they carry weight, feet under the floor, bodies inside each other."""
import sys; from scene import *
import scene, stick_stage
def run():
    figs = []; keep_ = Fig.__init__
    def ini(s, *a, **k): keep_(s, *a, **k); figs.append(s)
    Fig.__init__ = ini; setup(540, 960, 1, 1); upd = s_open(coll('b'), bpy.context.scene.camera); T = []
    for i in range(N): upd(i / 30, i / 30); T.append({q.name: {k: np.array(v) for k, v in q.J.items()} for q in figs if q.name not in upd.extra and (i / 30 < tr(17.1) or q.name in ('hero', 'boun'))})
    bad = []
    for i in range(1, N - 1):
        for n in T[i]:
            if n not in T[i + 1]: continue
            for k in T[i][n]:
                a = np.linalg.norm(T[i + 1][n][k] - 2 * T[i][n][k] + T[i - 1][n][k]); v = np.linalg.norm(T[i + 1][n][k] - T[i][n][k])
                if a > (.13 if n in ('hero', 'boun', 'girl', 'star') else .17): bad.append((round(float(a), 2), i, round(rt(i / 30), 2), n, k))
    print('sudden:', len(bad)); seen = {}
    for a, i, r, n, k in sorted(bad, reverse=True): seen.setdefault((n, k[1:] if n[0] == 'p' else k), []).append((a, i, r))
    for q, L in sorted(seen.items(), key=lambda e: -e[1][0][0])[:26]: print(q, len(L), L[:4])
    for nm, fn, sc in (('hero', hero, 1), ('boun', guard, 1.3)):
        for i in range(1, N):
            d0, d1 = fn(rt((i - 1) / 30)), fn(rt(i / 30))
            for k in 'nf':
                if d0['down'][k] and d1['down'][k]:
                    m = np.linalg.norm((T[i][nm][k + 'f'] - T[i - 1][nm][k + 'f'])[:2]); e = np.linalg.norm((T[i][nm][k + 'f'] - np.array(d1['F'][k]) - np.array(O))[:2])
                    if m > .02 or e > .12: print('foot', nm, k, i, round(rt(i / 30), 2), 'slides', round(float(m), 3), 'off its place', round(float(e), 3))
    for i in range(N):
        a, b = T[i]['hero'], T[i]['boun']
        for p in ('head', 'neck', 'hip'):
            for q in ('head', 'neck', 'hip'):
                d = np.linalg.norm(a[p] - b[q])
                if d < .27: print('inside', i, round(rt(i / 30), 2), p, q, round(float(d), 2))
run()
