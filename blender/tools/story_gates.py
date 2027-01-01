"""Gates 2 of 2 on the scene dump (2026-12-22): the reel notes that were only written down until now.
usage: python3 story_gates.py dump.json plan.json     exit 1 on FAIL. Normally called by run_gates.py, which also runs reel_gates + first_render_gates.
Codes: EDGE CUT, FACE COVERED, CAMERA INSIDE, POP, VANISH, FEET SLIDE, UNDER FLOOR, DEAD STRETCH, NO CLOSE-UPS, ONE PLACE, SLOW MONTAGE, STATIC CHAT, CHAT TOO SMALL, FLASH COUNT, NOT HELD, NO ENDING LINE, PROMISE.
python3 story_gates.py --paper plan.json     checks only the promise, before any scene exists.
plan.json keys used here (all optional): insert [[t0,t1]] = shots where framing rules rest, closeups [[t0,t1]] = object close-ups (no body in view), montage [[t0,t1]], max_cut 3.5, max_dead 5,
cta "text", floor_free [[t0,t1]] = no feet on the ground on purpose (jump, bike, bed),
hidden [[t0,t1]] = figures swap pose in the dark or behind something."""
import json, math, sys

def promise(Pn):
    """What the hook promises has to be paid (ADVANCE, 2026-12-27: a battle cry, then under 1 s of fighting; 63 % still watching became 49 % in 4 s).
    plan.json "promise": {"ask": "the question in the viewer's head", "asked": 2.0, "turn": 14.0, "paid": [[14, 19, "what is seen"], [44, 48, "..."]]}
    asked = second the question is clear, turn = second the hero hits back (drop, battle cry), paid = seconds that SHOW the promised thing (a run-up or a talk doesn't count)."""
    p, d = Pn.get('promise') or {}, Pn['dur']
    if len(str(p.get('ask', '')).split()) < 4 or not p.get('paid') or 'asked' not in p or 'turn' not in p: return ['PROMISE MISSING plan.json "promise" needs ask, asked, turn and paid (see story_gates.promise)']
    F, t, pay = [], p['turn'], sorted(p['paid']); near = sum(max(0, min(b, t + 4) - max(a, t)) for a, b, *_ in pay); total = sum(b - a for a, b, *_ in pay)
    if p['asked'] > 5: F.append('PROMISE LATE the question is clear at %.1f s, must be by 5 s' % p['asked'])
    if near < 2.4: F.append('PROMISE NOT PAID AT THE TURN only %.1f of the 4 s after %.1f s show the promised thing, needs 2.4' % (near, t))
    if total < .15 * d: F.append('PROMISE TOO SMALL %.1f s of %.0f s show the promised thing, needs %.1f' % (total, d, .15 * d))
    if max(b for a, b, *_ in pay) < d - 3: F.append('PROMISE OPEN AT THE END the last payment stops at %.1f s, it has to reach the last 3 s' % max(b for a, b, *_ in pay))
    return F
def segs(flags, D, dt):
    """[(t0, t1)] runs of True"""
    out, a = [], None
    for f, fr in zip(flags + [False], D + [None]):
        if f and a is None: a = fr['t']
        if not f and a is not None: out.append((a, last + dt)); a = None
        if fr: last = fr['t']
    return out
def proj(p, fr):
    """world point -> (x, y) in 0-1 of the frame (y down) and depth"""
    c, g = fr['cam'], fr['tgt']; f = [g[i] - c[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in f)) or 1; f = [v / L for v in f]
    r = [f[1], -f[0], 0]; n = math.hypot(r[0], r[1]) or 1; r = [v / n for v in r]; u = [r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [p[i] - c[i] for i in range(3)]; z = sum(d[i] * f[i] for i in range(3))
    if z < .05: return None
    k = fr['lens'] / (24 * z); return .5 + sum(d[i] * r[i] for i in range(3)) * k * 16 / 9, .5 - sum(d[i] * u[i] for i in range(3)) * k, z
def height(J, fr):
    """standing height of a figure as a share of the frame, whatever the pose"""
    h = sum(math.dist(J[a], J[b]) for a, b in (('head', 'neck'), ('neck', 'hip'), ('np', 'nk'), ('nk', 'nf'))) + .155; q = proj(J['hip'], fr); return h * fr['lens'] / (24 * q[2]) if q else 0
BONES = (('head', 'neck'), ('neck', 'hip'), ('ns', 'ne'), ('ne', 'nh'), ('fs', 'fe'), ('fe', 'fh'), ('np', 'nk'), ('nk', 'nf'), ('fp', 'fk'), ('fk', 'ff'))
def seen(J, fr):
    """is any bit of this figure in the picture? Looks along the limbs: an arm can cross a corner of the picture while shoulder and elbow are both outside"""
    return any(v and 0 < v[0] < 1 and 0 < v[1] < 1 for a, b in BONES if a in J and b in J for v in (proj([p + (q - p) * k / 6 for p, q in zip(J[a], J[b])], fr) for k in range(7)))
def check(D, Pn):
    F, W = [], []; dt = D[1]['t'] - D[0]['t']; end = D[-1]['t'] + dt; H = Pn.get('hero', 'hero')
    win = lambda k: (lambda t: any(a <= t < b for a, b in Pn.get(k, []))); ins, free, dark = win('insert'), win('floor_free'), win('hidden')
    names = sorted({n for fr in D for n in fr['figs']}); same = lambda a, b: a['set'] == b['set'] and math.dist(a['cam'], b['cam']) < 1.5
    P = [{n: {j: proj(J[j], fr) for j in ('head', 'hip')} for n, J in fr['figs'].items()} for fr in D]
    # nobody parked half out of the frame (dad-shoes v3: the rival at 27-31 s)
    for n in names:
        fl = []
        for fr, p in zip(D, P): q = p.get(n, {}).get('head'); r = .155 * (fr['lens'] / (24 * q[2])) * 16 / 9 if q else 0; fl.append(bool(q) and not ins(fr['t']) and 0 < q[1] < 1 and (abs(q[0]) < r or abs(q[0] - 1) < r))
        for a, b in segs(fl, D, dt):
            if b - a > .8: F.append('EDGE CUT %s is cut by the side of the frame %.2f-%.2f s' % (n, a, b))
    # captions never sit on the hero's face
    fl = []
    for fr, p in zip(D, P):
        q = p.get(H, {}).get('head'); r = .13 * fr['lens'] / (24 * q[2]) if q else 0
        fl.append(bool(q) and any(isinstance(c, list) and c[1] - r * 1.78 < q[0] < c[3] + r * 1.78 and c[2] - r < q[1] < c[4] + r for c in fr['caps']))
    for a, b in segs(fl, D, dt):
        if b - a > .2: F.append('FACE COVERED a caption sits on the hero face %.2f-%.2f s' % (a, b))
    # camera never inside or hugging a body
    fl = [not ins(fr['t']) and any(math.dist(fr['cam'], p) < 1.2 for J in fr['figs'].values() for p in J.values()) for fr in D]
    for a, b in segs(fl, D, dt): F.append('CAMERA INSIDE camera is under 1.2 m from a body %.2f-%.2f s' % (a, b))
    # teleporting limbs, sliding feet, feet under the floor
    edge = [e for k in ('insert', 'closeups') for w in Pn.get(k, []) for e in w[:2]]   # a planned cut-in swaps the picture there, that is a cut and not a glitch
    slide = {n: [False] * len(D) for n in names}; pops, under, gone = {}, {}, {}
    for i in range(1, len(D)):
        a, b = D[i - 1], D[i]
        for n, J in a['figs'].items():   # taken away (or put somewhere else) while an arm or the head is still in the picture (all-good: his arm filled a third of it)
            if not same(a, b) or dark(b['t']) or any(isinstance(c, list) and c[0].startswith(('WA ', 'CHAT')) for c in b['caps']) or any(abs(b['t'] - e) < .07 for e in edge) or n in b['figs'] and math.dist(J['hip'], b['figs'][n]['hip']) < .42 + math.dist(a['cam'], b['cam']): continue
            q = P[i].get(n, {}).get('hip')
            if not (q and 0 < q[0] < 1 and 0 < q[1] < 1) and seen(J, a): gone.setdefault(n, []).append(b['t'])
        for n, J in b['figs'].items():
            q = P[i][n]['hip']; vis = q and -.2 < q[0] < 1.2 and -.2 < q[1] < 1.2
            if not vis: continue
            lo = min(J['nf'][2], J['ff'][2])
            if lo < -.04: under.setdefault(n, []).append(b['t'])
            if n not in a['figs'] or not same(a, b) or dark(b['t']): continue
            I = a['figs'][n]; dc = [b['cam'][q] - a['cam'][q] for q in range(3)]; rel = lambda A, j: [A[j][q] - A['hip'][q] for q in range(3)]
            m = max([math.dist(rel(I, j), rel(J, j)) for j in J if j in I] + [min(math.dist([I['hip'][q] + dc[q] for q in range(3)], J['hip']), math.dist(I['hip'], J['hip']))])
            if m > .42 and not any(abs(b['t'] - e) < .07 for e in edge): pops.setdefault(n, []).append(b['t'])
            g = [math.dist(I[k][:2], J[k][:2]) for k in ('nf', 'ff') if J[k][2] < .085 and I[k][2] < .085]
            slide[n][i] = bool(g) and min(g) > .03 and math.hypot(*dc) < .2 and not free(b['t'])
    for n, ts in pops.items(): F.append('POP a hand, foot or the body of %s jumps over 0.4 m in one frame, %d times, first %.2f s' % (n, len(ts), ts[0]))
    for n, ts in gone.items(): F.append('VANISH %s is taken away while a part of them is still in the picture, first %.2f s: let the camera pass them first, and keep them in figs until then' % (n, ts[0]))
    for n, ts in under.items(): F.append('UNDER FLOOR feet of %s sink into the ground on %d frames, first %.2f s' % (n, len(ts), ts[0]))
    for n in names:
        s = [x for x in segs(slide[n], D, dt) if x[1] - x[0] > .2]
        if s: F.append('FEET SLIDE %s skates over the floor %d times, first %.2f-%.2f s: use gait() so the foot stays planted' % (n, len(s), *s[0]))
    fx = Pn.get('fx') or {}   # v4: strong effects on cuts where nothing moved looked off
    for c in fx.get('cuts', []):
        if len(c) < 4 or len(str(c[3])) < 8: F.append('FX REASON the %s at %.2f s says no movement that carries it: [t, kind, strength, "what moves"]' % (c[1], c[0]))
        if c[2] > .6: F.append('FX REASON the %s at %.2f s has strength %.2f, max 0.60' % (c[1], c[0], c[2]))
    # something new at least every max_dead seconds (crowd reel sagged at 10-22 s)
    ev = {0.0, end} | set(Pn.get('hits', [])) | {a for a, b in Pn.get('insert', [])}; prev = set()
    for i, fr in enumerate(D):
        now = {c[0] if isinstance(c, list) else c for c in fr['caps']}
        if now - prev or (i and fr['set'] != D[i - 1]['set']): ev.add(fr['t'])
        prev = now
    ev = sorted(ev); mx = Pn.get('max_dead', 5)
    for a, b in zip(ev, ev[1:]):
        if b - a > mx: F.append('DEAD STRETCH nothing new happens %.1f-%.1f s (no cut, caption or hit), max %.0f s' % (a, b, mx))
    # shot variety: close-ups and enough places
    tight = segs([win('closeups')(fr['t']) or max([height(J, fr) for J in fr['figs'].values()] or [0]) > .5 for fr in D], D, dt); need = max(1, int(end // 15)); tight = [x for x in tight if x[1] - x[0] >= .4]
    if len(tight) < need: F.append('NO CLOSE-UPS %d close shots, needs %d for %.0f s: face, hands or the key object filling the frame' % (len(tight), need, end))
    pl = len({fr['set'] for fr in D}); need = max(1, math.ceil(end / 8))
    if pl < need: F.append('ONE PLACE only %d places in %.0f s, needs %d' % (pl, end, need))
    cuts = [0.0] + [b['t'] for a, b in zip(D, D[1:]) if not same(a, b)] + [end]
    for a, b in Pn.get('montage', []):
        q = [c for c in cuts if a <= c <= b]; q = [a] + q + [b]; g = max(y - x for x, y in zip(q, q[1:]))
        if g > Pn.get('max_cut', 3.5): F.append('SLOW MONTAGE one shot lasts %.1f s inside the montage %.1f-%.1f s, max %.1f' % (g, a, b, Pn.get('max_cut', 3.5)))
    # a chat must be alive: it slides in, and something changes in it. A still card reads as a screenshot
    ch = [next((c for c in fr['caps'] if isinstance(c, list) and c[0].startswith(('WA ', 'CHAT'))), None) for fr in D]
    for a, b in segs([bool(c) for c in ch], D, dt):
        i, j = [next(k for k, fr in enumerate(D) if abs(fr['t'] - x) < dt / 2) for x in (a, b - dt)]; k = min(j, i + int(.5 / dt)); mv = max(abs(ch[q][2] - ch[k][2]) for q in range(i, k + 1))
        if mv < .004 and (ch[i][0], ch[i][5:6]) == (ch[k][0], ch[k][5:6]): F.append('STATIC CHAT the chat at %.2f s just appears, slide it in and type it live' % a)
    big = {}   # words of a living chat (live_chat.py) at their biggest
    for c in ch:
        if c and len(c) > 6 and c[0] not in ('WA chat', 'WA photo'): big[c[0]] = max(big.get(c[0], 0), c[6])
    for w, px in big.items():
        if px < 62: F.append('CHAT TOO SMALL "%s" is %d pixels high at its biggest, needs 62: go close with cam=[(t, 1.35, "write")]' % (w[3:], px))
    fl = segs([(fr.get('flash') or 0) > .25 for fr in D], D, dt)
    if len(fl) > 1: F.append('FLASH COUNT the scene makes %d white flashes, max 1' % len(fl))
    # props in a hand are really in that hand (a phone sits inside the fist, propkit.grip): fr['held'] = [[prop, figure, 'n' or 'f', [x,y,z]]]
    bad = {}
    for fr in D:
        for pr, n, k, p in fr.get('held', []):
            if n in fr['figs'] and math.dist(fr['figs'][n][k + 'h'], p) > (.13 if pr == 'phone' else .3): bad.setdefault((pr, n), []).append(fr['t'])
    for (pr, n), ts in bad.items(): F.append('NOT HELD %s floats away from the hand of %s on %d frames, first %.2f s' % (pr, n, len(ts), ts[0]))
    if not any(fr['caps'] for fr in D if fr['t'] > end - 2.5): F.append('NO ENDING LINE no words in the last 2.5 s: end on a question or a line people answer')
    return F + promise(Pn), W
if __name__ == '__main__':
    if sys.argv[1] == '--paper': F = promise(json.load(open(sys.argv[2]))); print('\n'.join(['FAIL ' + f for f in F] or ['PROMISE PASS'])); sys.exit(1 if F else 0)
    F, W = check(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    for w in W: print('WARN', w)
    for f in F: print('FAIL', f)
    print('STORY GATES', 'FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
