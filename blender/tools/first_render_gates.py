"""Story/edit gates from the dad-shoes post-mortem (2026-12-22): lessons that used to be found AFTER a render.
usage: python3 first_render_gates.py dump.json plan.json     exit 1 on FAIL. Runs next to reel_gates.py, before any render.
plan.json: {"dur":28,"hook_caption":"...","sets":[[t0,t1,"live"],...],"flashes":[t],"ramps":[[in,hit,k,out]],"swings":[t],
 "hits":[t],"beats":"beats.json","hero":"hero","insert":[[t0,t1]],"size":[0.18,0.36],"sound_start":0.0,"flashback_sets":["live"]}
dump frames need: t, cam, tgt, lens(12/tan(vfov/2)), set, caps (list of text or [text,x0,y0,x1,y1] in 0-1), figs{name:{joint:xyz}}"""
import json, sys, math, os
D = json.load(open(sys.argv[1])); Pn = json.load(open(sys.argv[2])); F, Wn = [], []
bt = Pn.get('beats'); B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), bt)))['beats'] if isinstance(bt, str) else (bt or [])
near = lambda t: min((abs(t - b) for b in B), default=9)
if D[-1]['t'] > 30.5 or Pn['dur'] > 30: F.append('LENGTH %.1f s, must be under 30 s' % max(D[-1]['t'], Pn['dur']))
if not D[0]['caps']: F.append('HOOK frame 1 has no caption: the stakes must be readable on frame 1')
if len(D[0]['figs']) < 1: F.append('HOOK frame 1 has no character')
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
    seg = [fr for fr in D if a <= fr['t'] < b]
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
for w in Wn: print('WARN', w)
for f in F: print('FAIL', f)
print('FIRST-RENDER GATES', 'FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
