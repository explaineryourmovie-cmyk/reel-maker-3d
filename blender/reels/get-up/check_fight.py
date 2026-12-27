"""glitch check without rendering: poses every frame and measures it. python check_fight.py first last
IN = a glove or elbow is deeper in the other man's head/body than a soft hit allows, SLIDE = a planted foot moves, POP = a joint jumps for one frame and comes back, FLOOR = under the canvas, REACH = the arm is too short for its target"""
import sys; A = sys.argv[1:]; from fight import *
cam = setup(270, 480, 1, 1); s = Scene(coll('b')); T = {}; bad = {}
def say(k, n, sh, txt): bad.setdefault((k, sh, txt.split(':')[0]), []).append((n, txt.split(':')[1]))
def seg(p, a, b): u = max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared))); return (p - a.lerp(b, u)).length
prev = []
for n in range(int(A[0]), int(A[1])):
    t = n / 30 + 1e-6; sh = shot_at(t)
    if sh in (None, 'mom'): prev = []; continue
    q = s.put(t); h, g = q[4], q[5]; M = dict(h=h['J'], g=g['J']); vis = not (sh == 'glove' and t < 13.68)
    for w, o in (('h', 'g'), ('g', 'h')):
        a, b, sa, sb = M[w], M[o], E[w], E[o]; bs = h if w == 'h' else g
        for k in 'nf':
            H, el = a[k + 'h'], a[k + 'e']; R = .10 * sa
            if vis:
                d = (H - b['head']).length - R - .155 * sb
                if d < -.075: say('IN', n, sh, '%s fist %s in head:%.2f' % (w, k, d))
                d = seg(H, b['hip'], b['neck']) - R - .125 * sb
                if d < -.20: say('IN', n, sh, '%s fist %s in body:%.2f' % (w, k, d))
                d = (el - b['head']).length - .054 * sa - .155 * sb
                if d < -.05: say('IN', n, sh, '%s elbow %s in head:%.2f' % (w, k, d))
                d = seg(b['head'], el, H) - .054 * sa - .155 * sb
                if d < -.07: say('IN', n, sh, '%s forearm %s in head:%.2f' % (w, k, d))
            d = (H - a['head']).length - R - .155 * sa
            if d < -.05: say('IN', n, sh, '%s own fist %s in own head:%.2f' % (w, k, d))
            if k + 'h' in bs and not ('fk' in bs and k == 'f'):
                d = (V(bs[k + 'h']) - H).length
                if d > .06: say('REACH', n, sh, '%s fist %s misses:%.2f' % (w, k, d))
                for q_ in bs['hits']:
                    if q_['k'] == k and abs(q[1] - q_['t']) < .017 and sh != 'ropes':
                        d = min((H - b['head']).length - R - .155 * sb, seg(H, b['hip'], b['neck']) - R - .125 * sb)
                        if d > .02: say('MISS', n, sh, '%s fist %s in the air:%.2f' % (w, k, d))
            if min(a[k + 'f'].z, a[k + 't'].z, a[k + 'k'].z) < RH + .02: say('FLOOR', n, sh, '%s leg %s:%.2f' % (w, k, min(a[k + 'f'].z, a[k + 't'].z, a[k + 'k'].z) - RH))
            if prev and prev[-1][0] == sh:
                p = prev[-1][1][w]; f0, f1 = p[k + 'f'], a[k + 'f']
                if max(f0.z, f1.z) < RH + .085 * sa and (f0 - f1).length > .02: say('SLIDE', n, sh, '%s foot %s:%.2f' % (w, k, (f0 - f1).length))
        if vis:
            d = (a['head'] - b['head']).length - .155 * (sa + sb)
            if d < -.01 and w == 'h': say('IN', n, sh, 'head in head:%.2f' % d)
            d = seg(a['head'], b['hip'], b['neck']) - .155 * sa - .11 * sb
            if d < -.04: say('IN', n, sh, '%s head in body:%.2f' % (w, d))
            for kk in 'nf':
                for x, y in ((kk + 'p', kk + 'k'), (kk + 'k', kk + 'f')):
                    for j2 in 'nf':
                        d = min(seg(a[x].lerp(a[y], i / 6), b[j2 + z0], b[j2 + z1]) for i in range(7) for z0, z1 in (('p', 'k'), ('k', 'f'))) - .054 * (sa + sb)
                        if d < -.04 and w == 'h': say('IN', n, sh, 'legs through each other:%.2f' % d)
        if len(prev) > 1 and prev[-2][0] == sh:
            for j in ('ne', 'fe', 'nk', 'fk', 'nh', 'fh', 'head', 'hip'):
                x0, x1, x2 = prev[-2][1][w][j], prev[-1][1][w][j], a[j]; v, u = x1 - x0, x2 - x1
                if v.length > .10 and u.length > .10 and v.dot(u) < -.5 * v.length * u.length: say('POP', n, sh, '%s %s:%.2f' % (w, j, v.length))
    prev.append((sh, {w: {j: V(p) for j, p in M[w].items()} for w in M}))
    if sh == 'elbow' and n in (515, 516, 517, 518): print(n, 'elbow gap', round((M['g']['fe'] - M['h']['head']).length - .08 - .155, 3), [round(x, 2) for x in M['g']['fe']], [round(x, 2) for x in M['h']['head']])
for (k, sh, w), v in sorted(bad.items()): print('%-6s %-6s %-26s %3d frames %d-%d  %s' % (k, sh, w, len(v), v[0][0], v[-1][0], ' '.join(x[1] for x in v[:9])))
print('PASS' if not bad else 'LOOK AT %d' % len(bad))
