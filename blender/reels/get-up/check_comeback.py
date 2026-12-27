"""Contact check for comeback.py without rendering: bodies and gloves inside each other, anything under the canvas, sliding feet, popping joints.
python check_comeback.py"""
import comeback as C
from comeback import *
def seg(a, b, c, d):
    """shortest distance between two segments"""
    u, v, w = b - a, d - c, a - c; A, B, C_, D_, E_ = u.dot(u), u.dot(v), v.dot(v), u.dot(w), v.dot(w); best = 9.
    cl = lambda x: max(0., min(1., x)); den = A * C_ - B * B
    for s in ([cl((B * E_ - C_ * D_) / den)] if den > 1e-9 else []) + [0., 1.]: t = cl((B * s + E_) / C_) if C_ > 1e-9 else 0.; s = cl((B * t - D_) / A) if A > 1e-9 else 0.; best = min(best, (a + u * s - c - v * t).length)
    return best
def parts(J, sc, g):
    k = 1.245 if g else 1.; R = .054 * sc; o = {'head': (J['head'], J['head'], .153 * sc), 'trunk': (J['hip'], J['neck'], .19 if g else .115)}
    for q in 'nf': o[q + 'glove'] = (J[q + 'h'], J[q + 'h'], .100 * sc); o[q + 'uparm'] = (J[q + 's'], J[q + 'e'], R * k); o[q + 'lowarm'] = (J[q + 'e'], J[q + 'h'], R * k); o[q + 'thigh'] = (J[q + 'p'], J[q + 'k'], R); o[q + 'shin'] = (J[q + 'k'], J[q + 'f'], R); o[q + 'shoe'] = (J[q + 'f'], J[q + 't'], R)
    return o
setup(64, 64, 1, 1); c = coll('b'); fh, fg = Man(c, 'son', SON), giant(c, old=True); bad = []; last = {}
for n in range(945, 1125):
    t = n / 30 + 1e-6; sh = shot_at(t); a = act(sh, t); b = state(sh, a); PP = []
    for F, m, g in ((fh, b[0], 0), (fg, b[1], 1)):
        yaw = .002 if m['s'] > 0 else PI - .002; J = F.pose(P(lean=m['lean'], nk=m['nk'], tw=m['tw'], **legs((m['x'], m['z']), m['nf'], m['ff'], yaw, m['sc'])), (m['x'], m['y']), yaw, rz=RH + m['z'], nh=tuple(m['nh']), fh=tuple(m['fh']), bend=m.get('bend', 1)); p = parts(J, m['sc'], g); PP.append(p); w = 'g' if g else 'h'
        for k, (x, y, r) in p.items():
            z = min(x.z, y.z) - r - RH
            if z < -.03: bad.append((sh, w + ' ' + k + ' under the floor', n, -z))
        for q in 'nf':
            if (V(m[q + 'h']) - J[q + 'h']).length > .06: bad.append((sh, w + ' ' + q + ' arm too short', n, (V(m[q + 'h']) - J[q + 'h']).length))
            fx = m[q + 'f']; got = J[q + 'f'].x
            if abs(got - fx[0]) > .06: bad.append((sh, w + ' ' + q + ' leg too short', n, abs(got - fx[0])))
            for tgt in ('head', 'trunk', 'nthigh', 'fthigh'):
                d = p[q + 'glove'][2] + p[tgt][2] - seg(*p[q + 'glove'][:2], *p[tgt][:2])
                if d > .05: bad.append((sh, w + ' own glove in own ' + tgt, n, d))
            for j in 'hekft':
                key = (w, q + j); v = J[q + j]
                if key in last and last[key][0] == sh:
                    d = (v - last[key][1]).length
                    if d > (.75 if j in 'he' else .30) * m['sc']: bad.append((sh, w + ' ' + q + j + ' jumps', n, d))
                    if j == 'f' and min(v.z, last[key][1].z) < RH + .075 * m['sc'] and abs(v.x - last[key][1].x) > .03 and abs(v.z - last[key][1].z) < .008: bad.append((sh, w + ' ' + q + ' foot slides', n, abs(v.x - last[key][1].x)))
                last[key] = (sh, v.copy())
    for k, (x, y, r) in PP[0].items():
        for l, (u, v, s) in PP[1].items():
            d = r + s - seg(x, y, u, v)
            if d > .035: bad.append((sh, 'son %s in giant %s' % (k, l), n, d))
G = {}
for sh, k, n, d in bad: q = G.setdefault((sh, k), [n, n, 0, 0]); q[1] = n; q[2] = max(q[2], d); q[3] += 1
for k, q in G.items(): print('%-8s %-36s frames %d-%d (%d)  %.0f cm' % (*k, q[0], q[1], q[3], q[2] * 100))
print('problems:', len(G))
