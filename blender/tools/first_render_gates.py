"""Story/edit gates from the dad-shoes post-mortem (2026-12-22): lessons that used to be found AFTER a render.
usage: python3 first_render_gates.py dump.json plan.json     exit 1 on FAIL. Runs next to reel_gates.py, before any render.
plan.json: {"dur":28,"hook_caption":"...","sets":[[t0,t1,"live"],...],"flashes":[t],"ramps":[[in,hit,k,out]],"swings":[t],
 "hits":[t],"beats":"beats.json","hero":"hero","insert":[[t0,t1]],"size":[0.18,0.36],"sound_start":0.0,"flashback_sets":["live"]}
dump frames need: t, cam, tgt, lens(12/tan(vfov/2)), set, caps (list of text or [text,x0,y0,x1,y1] in 0-1), figs{name:{joint:xyz}}"""
import json, sys, math, os
D = json.load(open(sys.argv[1])); Pn = json.load(open(sys.argv[2])); F, Wn = [], []
bt = Pn.get('beats'); B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), bt)))['beats'] if isinstance(bt, str) else (bt or [])
near = lambda t: min((abs(t - b) for b in B), default=9)
MX = Pn.get('max_dur', 30)   # 30 s unless the person agreed to a longer story
if D[-1]['t'] > MX + .5 or Pn['dur'] > MX: F.append('LENGTH %.1f s, must be under %d s' % (max(D[-1]['t'], Pn['dur']), MX))
if not D[0]['caps']: F.append('HOOK frame 1 has no caption: the stakes must be readable on frame 1')
if len(D[0]['figs']) < 1: F.append('HOOK frame 1 has no character')
hf = max(len(fr['figs']) for fr in D if fr['t'] < 1.5)   # one thing at a time in the hook (2026-12-22: texting + kissing at once confused people)
if 'hook_figs' in Pn and hf > Pn['hook_figs']: F.append('HOOK shows %d characters in the first 1.5 s, plan says %d' % (hf, Pn['hook_figs']))
if Pn.get('sound_start', 0) > .04: F.append('SOUND starts at %.2f s, must be on frame 1' % Pn['sound_start'])
if len(Pn.get('flashes', [])) > 1: F.append('FLASHES %d, max 1 white flash per reel' % len(Pn['flashes']))
if not Pn.get('ramps'): F.append('EDIT no slow-mo ramp')
if not Pn.get('swings'): F.append('EDIT no camera swing-back')
if B:
    for n, ts in (('ramp hit', [r[1] for r in Pn.get('ramps', [])]), ('hit', Pn.get('hits', [])), ('set change', [s[0] for s in Pn['sets'][1:]])):
        for t in ts:
            if near(t) > .07: F.append('OFF BEAT %s at %.2f s is %.2f s from the nearest beat' % (n, t, near(t)))
else: F.append('BEATS missing: run beat_map.py on the final song first')
ins = lambda t: any(a <= t < b for a, b in Pn.get('insert', []))
lo, hi = Pn.get('size', [.18, .36]); H = Pn.get('hero', 'hero'); bad = []; q = .155
SEG = [('head', 'neck'), ('neck', 'hip'), ('np', 'nk'), ('nk', 'nf')]
for fr in D:
    if H in fr['figs'] and not ins(fr['t']):
        J = fr['figs'][H]; Ls = sum(math.dist(J[a], J[b]) for a, b in SEG) + q; h = Ls * fr['lens'] / (24 * math.dist(fr['cam'], J['hip']))   # standing height share of the frame, whatever the pose
        if not lo <= h <= hi: bad.append((round(fr['t'], 2), round(h, 2)))
if bad: F.append('HERO SIZE outside %.0f-%.0f%% of frame height on %d frames, first %s' % (lo * 100, hi * 100, len(bad), bad[:3]))
for a, b, n in Pn['sets']:
    if b - a < .8 and not ins(a): F.append('RUSHED %s holds only %.2f s' % (n, b - a))
    seg = [fr for fr in D if a <= fr['t'] < b and not ins(fr['t'])]   # planned close-ups (insert) don't count
    if seg and not ins(a):
        k = [fr['lens'] / math.dist(fr['cam'], fr.get('tgt', [0, 0, 0])) for fr in seg]
        if max(k) / min(k) > 1.45: F.append('FRAMING in %s changes %.0f%% inside one place, keep one steady wide' % (n, (max(k) / min(k) - 1) * 100))
last = 0.0
for fr in D:
    if fr['caps'] or ins(fr['t']): last = fr['t']
    elif fr['t'] - last > 6.0: Wn.append('no words on screen from %.1f to %.1f s: picture must be obvious alone' % (last, fr['t'])); last = fr['t']
for fr in D:
    bx = [c for c in fr['caps'] if isinstance(c, list)]
    if any(c[1] < .03 or c[3] > .97 or c[2] < .05 or c[4] > .80 for c in bx): F.append('CAPTION outside the safe area at %.2f s' % fr['t']); break
    if any(p[1] < r[3] and r[1] < p[3] and p[2] < r[4] and r[2] < p[4] for i, p in enumerate(bx) for r in bx[i + 1:]): F.append('CAPTIONS overlap at %.2f s' % fr['t']); break
# reading time: every caption / chat message stays long enough
dt = D[1]['t'] - D[0]['t']; run = {}; done = []
for fr in D + [dict(caps=[], t=D[-1]['t'] + dt)]:
    now = {(c[0] if isinstance(c, list) else c) for c in fr['caps']}
    for c in list(run):
        if c not in now: done.append((c, run.pop(c), fr['t']))
    for c in now: run.setdefault(c, fr['t'])
for c, a, b in done:
    if c == 'WA typing': continue
    need = Pn.get('min_chat', 1.2) if c.startswith(('WA ', 'CHAT')) else Pn.get('min_read', .8)
    if b - a < need: F.append('READING TIME "%s" is up %.2f s, needs %.2f s' % (c, b - a, need))
# match cuts: the hero stays in the same spot of the frame across the cut
def spot(fr): J = fr['figs'][H]; hb = 24 / fr['lens'] * math.dist(fr['cam'], fr['tgt']); return (J['hip'][0] - fr['tgt'][0]) / (hb * .5625), (J['hip'][2] - fr['tgt'][2]) / hb
for t in Pn.get('match', []):
    a = [fr for fr in D if fr['t'] < t - .017][-1]; b = [fr for fr in D if fr['t'] >= t - .017][0]; pa, pb = spot(a), spot(b); d = math.dist(pa, pb)
    if d > .12: F.append('MATCH CUT at %.2f s: hero jumps %.2f of the frame (x %.2f -> %.2f)' % (t, d, pa[0], pb[0]))
# elbows: with the hand in front of the body the elbow hangs down, it never pokes up above the shoulder and the hand
el = {}
for fr in D:
    for n, J in fr['figs'].items():
        fx = J['nt'][0] - J['nf'][0]
        if abs(fx) < .08 * .7: continue
        for k in 'nf':
            if (J[k + 'h'][0] - J[k + 's'][0]) * (1 if fx > 0 else -1) > .15 and J[k + 'e'][2] > max(J[k + 's'][2], J[k + 'h'][2]) + .03: el.setdefault(n, []).append(round(fr['t'], 2))
for n, ts in el.items(): F.append('ELBOW of %s pokes up on %d frames, first %.2f s' % (n, len(ts), ts[0]))
nob = sorted({n for fr in D for n, J in fr['figs'].items() if 'nb' not in J})
if nob: F.append('HANDS missing on %s: arms end in a stump, use stickfig.Fig' % ', '.join(nob))
fly = {}
for fr in D:
    for n, d in fr.get('stray', []): fly.setdefault(n, []).append((round(fr['t'], 2), d))
for n, q in fly.items(): F.append('BODY PART FLIES: %s is %.2f m away from the body on %d frames, first %.2f s. Posed in the wrong space?' % (n, max(d for _, d in q), len(q), q[0][0]))
# a hand that stops short of what it should hold: a warning, because an arm may also just point at something far away
ms = {}
for fr in D:
    for n, k, d in fr.get('miss', []): ms.setdefault((n, k), []).append((fr['t'], d))
for (n, k), q in ms.items():
    if len(q) >= 3: Wn.append('HAND MISSES: %s hand of %s ends up to %.2f m short of what it should hold on %d frames, first %.2f s. Bend him, step closer or move the thing (the arm is .55 m)' % ({'n': 'near', 'f': 'far'}[k], n, max(d for _, d in q), len(q), q[0][0]))
# frozen picture: camera and every character hold perfectly still
still = 0; first = 0
for x, y in zip(D, D[1:] + [None]):
    mv = 1 if y is None else max([math.dist(x['cam'], y['cam']), math.dist(x['tgt'], y['tgt']), abs(x['lens'] - y['lens']) / 40] + [math.dist(p, y['figs'][n][k]) for n, J in x['figs'].items() if n in y['figs'] for k, p in J.items()])
    if mv < 3e-4:
        if not still: first = x['t']
        still += 1
    else:
        if still * dt > Pn.get('max_still', .5): F.append('FROZEN for %.2f s from %.2f s: keep breathing, sway or a slow camera push' % (still * dt, first))
        still = 0
for w in Wn: print('WARN', w)
for f in F: print('FAIL', f)
print('FIRST-RENDER GATES', 'FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
