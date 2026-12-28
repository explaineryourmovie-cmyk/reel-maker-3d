"""Proof that every check catches its own mistake (2026-12-22). python3 test_gates.py [--fast = no video tests]     needs bpy for the starter dump, or --dump starter.json
Takes the starter reel (must PASS), breaks one thing at a time, and expects exactly that check to FAIL."""
import copy, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); ST = os.path.join(T, '..', 'starter'); import run_gates, video_check
tmp = tempfile.mkdtemp(); a = sys.argv; dp = a[a.index('--dump') + 1] if '--dump' in a else tmp + '/starter.json'
P0 = json.load(open(ST + '/plan.json')); G0 = json.load(open(ST + '/gates.json')); G0['src'] = os.path.abspath(ST + '/scene.py')
if not os.path.exists(dp): subprocess.run([sys.executable, 'scene.py', '--dump', dp], cwd=ST, check=True, env={**os.environ, 'KIT': T}, stdout=subprocess.DEVNULL)
D0 = json.load(open(dp)); at = lambda D, x, y: [f for f in D if x <= f['t'] < y]
def mv(J, d, ks=None):
    for k in ks or J: J[k] = [p + q for p, q in zip(J[k], d)]
def twin(D, x, y, n='riv', d=(1.2, 0, 0)):
    for f in at(D, x, y): f['figs'][n] = copy.deepcopy(f['figs']['hero']); mv(f['figs'][n], d)
def cap(D, x, y, c):
    for f in at(D, x, y): f['caps'] = c
def off_beat_steps(D, P, G):   # steps drift away from the beat: same run, every frame's pose taken a bit later as time goes on
    G['beats'] = tmp + '/off.json'; json.dump({'beats': [b + .13 for b in json.load(open(ST + '/beats.json'))['beats']]}, open(tmp + '/off.json', 'w'))
def comment(D, P, G): open(tmp + '/bad.py', 'w').write('x = 1   # note; setcam(3)\n'); G['src'] = tmp + '/bad.py'
def cut_drift(D, P, G): G['ref_cuts'] = '4,8,13'; [f['cam'].__setitem__(0, f['cam'][0] + 40) or f['tgt'].__setitem__(0, f['tgt'][0] + 40) or [mv(J, (40, 0, 0)) for J in f['figs'].values()] for f in at(D, 13.5, 17)]
C = [   # (code, what goes wrong)
 ('LENGTH', lambda D, P, G: P.update(dur=33)), ('HOOK frame 1 has no caption', lambda D, P, G: D[0].update(caps=[])), ('HOOK frame 1 has no character', lambda D, P, G: D[0].update(figs={})), ('HOOK shows', lambda D, P, G: twin(D, 0, 1)),
 ('SOUND starts', lambda D, P, G: P.update(sound_start=.6)), ('FLASHES', lambda D, P, G: P.update(flashes=[4, 8])), ('EDIT no slow-mo', lambda D, P, G: P.update(ramps=[])), ('EDIT no camera', lambda D, P, G: P.update(swings=[])),
 ('OFF BEAT', lambda D, P, G: P['hits'].append(6.2)), ('BEATS', lambda D, P, G: P.update(beats=[])), ('HERO SIZE', lambda D, P, G: [f.update(lens=f['lens'] * 1.7) for f in at(D, 4, 8)]), ('RUSHED', lambda D, P, G: P['sets'].insert(1, [3.5, 4, 'blink'])),
 ('FRAMING', lambda D, P, G: [f.update(lens=f['lens'] * .6) for f in at(D, 5, 6)]), ('CAPTION outside', lambda D, P, G: cap(D, 5, 7, [['LOW', .2, .9, .8, .95]])), ('CAPTIONS overlap', lambda D, P, G: cap(D, 5, 7, [['ONE', .2, .1, .8, .15], ['TWO', .3, .12, .7, .17]])),
 ('READING TIME', lambda D, P, G: cap(D, 7, 7.2, [['TOO FAST', .2, .1, .8, .15]])), ('MATCH CUT', lambda D, P, G: P.update(match=[8.0]) or [mv(f['figs']['hero'], (1, 0, 0)) for f in at(D, 7.9, 8)]),
 ('ELBOW', lambda D, P, G: [f['figs']['hero'].update(ne=[f['figs']['hero']['ne'][0], f['figs']['hero']['ne'][1], 1.7]) for f in at(D, 1, 2)]), ('HANDS', lambda D, P, G: [f['figs']['hero'].pop('nb') for f in D]),
 ('FROZEN', lambda D, P, G: [f.update({k: copy.deepcopy(at(D, 5, 6)[0][k]) for k in ('cam', 'tgt', 'lens', 'figs')}) for f in at(D, 5, 6)]), ('OVERLAP', lambda D, P, G: twin(D, 5, 6, d=(.05, 0, 0))), ('JERKY CAMERA', lambda D, P, G: [f['cam'].__setitem__(0, .1 * (i % 3)) for i, f in enumerate(at(D, 5, 6))]),
 ('FOOTFALLS', off_beat_steps), ('CODE IN COMMENT', comment), ('CUT DRIFT', cut_drift), ('SET CHANGE', lambda D, P, G: G.update(ref_cuts='5,9,14')),
 ('EDGE CUT', lambda D, P, G: twin(D, 5, 7, d=(-1.5, 0, 0))), ('FACE COVERED', lambda D, P, G: cap(D, 5, 7, [['ON HIS FACE', .3, .3, .7, .5]])), ('CAMERA INSIDE', lambda D, P, G: [f['cam'].__setitem__(1, -1.0) for f in at(D, 5, 6)]),
 ('FX REASON', lambda D, P, G: P.update(fx={'cuts': [[5, 'whip', .5]]})), ('POP', lambda D, P, G: [mv(f['figs']['hero'], (0, 0, -.9), ['nh', 'nb']) for f in at(D, 5, 5.5)]), ('FEET SLIDE', lambda D, P, G: [mv(f['figs']['hero'], (.05 * i, 0, 0)) for i, f in enumerate(at(D, 5, 6))]), ('UNDER FLOOR', lambda D, P, G: [mv(f['figs']['hero'], (0, 0, -.2)) for f in at(D, 5, 6)]),
 ('DEAD STRETCH', lambda D, P, G: P.update(hits=[], max_dead=2)), ('NO CLOSE-UPS', lambda D, P, G: P.update(closeups=[]) or [f.update(lens=f['lens'] * .5) for f in at(D, 13, 17)]), ('ONE PLACE', lambda D, P, G: [f.update(set='bedroom') for f in D]), ('SLOW MONTAGE', lambda D, P, G: P.update(max_cut=3)),
 ('STATIC CHAT', lambda D, P, G: cap(D, 0, 4, [['WA hello', .1, .1, .9, .3, '|1|False']])), ('FLASH COUNT', lambda D, P, G: [f.update(flash=.8) for f in at(D, 4, 4.1) + at(D, 8, 8.1)]), ('NOT HELD', lambda D, P, G: [f['held'][0][3].__setitem__(2, .1) for f in at(D, 1, 2)]), ('NO ENDING LINE', lambda D, P, G: cap(D, 13, 17, [])),
 ('OPENING MISSING', lambda D, P, G: P.pop('opening')), ('OPENING JUMPS', lambda D, P, G: P['opening'].update(one_place=2.5)), ('OPENING NO FIGHT', lambda D, P, G: P['opening'].update(tries=3, loses=2)), ('OPENING SOMEONE WAITS', lambda D, P, G: P['opening']['doing'][1].__setitem__(2, 'waits until the other has finished talking')), ('OPENING MAKES NO SENSE', lambda D, P, G: P['opening']['blind'][0].update(nonsense='why does the big man wait?')), ('OPENING NOT READ', lambda D, P, G: P['opening'].update(blind=[])),
 ('PROMISE MISSING', lambda D, P, G: P.pop('promise')), ('PROMISE LATE', lambda D, P, G: P['promise'].update(asked=6)), ('PROMISE NOT PAID AT THE TURN', lambda D, P, G: P['promise'].update(paid=[[4, 4.7, 'one hit'], [9, 16, 'the rest']])),
 ('PROMISE TOO SMALL', lambda D, P, G: P['promise'].update(paid=[[4, 5, 'one hit'], [15, 16, 'the end']])), ('PROMISE OPEN AT THE END', lambda D, P, G: P['promise'].update(paid=[[4, 9, 'all of it']]))]
def ask(P): P['human'] = {q['id']: 'answered for the test' for q in json.load(open(T + '/fixes.json'))['fixes'] if q['kind'] == 'human'}
def gate_case(c):
    code, fn = c; D, P, G = copy.deepcopy(D0), copy.deepcopy(P0), dict(G0); ask(P); fn(D, P, G); p = '%s/%d.json' % (tmp, abs(hash(code))); json.dump(D, open(p, 'w')); F, _, _ = run_gates.judge(p, P, G, ST); os.remove(p)
    return code, any(f.startswith(code) for f in F), F
def vid(name, vf='null', src='good', af='sine=f=220:r=48000,volume=8dB', dur=3, size='1080x1920', extra=()):
    o = '%s/%s.mp4' % (tmp, name); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=s=270x480:r=30:d=%s,eq=saturation=.6:brightness=-.1,%s,scale=%s' % (dur, vf, size.replace('x', ':')), '-f', 'lavfi', '-i', af, '-t', str(dur), '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', *extra, o], check=True); return o
W_ = lambda x, y: "drawbox=c=white:t=fill:enable='between(t,%s,%s)'" % (x, y); K_ = lambda x, y: "drawbox=c=black:t=fill:enable='between(t,%s,%s)'" % (x, y)
def picture_case(code, head, wall):
    import numpy as np
    from PIL import Image, ImageDraw
    fr = at(D0, 5, 5.1)[0]; from story_gates import proj
    q = proj(fr['figs']['hero']['head'], fr); r = .155 * fr['lens'] / (24 * q[2]) * 384; im = Image.new('L', (216, 384), wall); ImageDraw.Draw(im).ellipse((q[0] * 216 - r, q[1] * 384 - r, q[0] * 216 + r, q[1] * 384 + r), fill=head); return code, any(f.startswith(code) for f in video_check.picture([(np.asarray(im), fr)], {})[0]), []
V = [('SILENT START', dict(af='sine=f=220:r=48000,volume=8dB,adelay=500:all=1')), ('LOUDNESS', dict(af='sine=f=220:r=48000,volume=-40dB')), ('SOUND LENGTH', dict(af='sine=f=220:r=48000:d=1.5,volume=8dB')), ('FROZEN', dict(vf="loop=45:1:20,setpts=N/30/TB")), ('BLACK', dict(vf=K_(1, 1.4))), ('FLASHES', dict(vf=W_(.5, .6) + ',' + W_(2, 2.1))), ('GLITCH FRAME', dict(vf="negate=enable='eq(n,40)'")), ('SIZE', dict(size='540x960')), ('FILE', {})]
def video_case(c):
    code, k = c; o = vid(code.replace(' ', '_') + '_t', **k); post = None
    if code == 'FILE': post = tmp + '/big.mp4'; f = open(post, 'wb'); f.truncate(30_000_000); f.close()
    F, _ = video_check.check(o, post=post); return code, any(f.startswith(code) for f in F), F
if __name__ == '__main__':
    P = copy.deepcopy(P0); ask(P); F, _, _ = run_gates.judge(dp, P, G0, ST); res = [('the starter reel passes', not F, F)]; F, _, _ = run_gates.judge(dp, {**P, 'human': {}}, G0, ST); res.append(('UNANSWERED', any(f.startswith('UNANSWERED') for f in F), F))
    X = copy.deepcopy(D0); [mv(J, (0, 0, -.9), ['nh', 'nb']) for J in [f['figs']['hero'] for f in at(X, 5, 5.5)]]; json.dump(X, open(tmp + '/x.json', 'w'))   # same jump: fine on a planned cut-in, a glitch inside one
    for w, want in (([[5, 5.5]], False), ([[4.5, 6]], True)): F, _, _ = run_gates.judge(tmp + '/x.json', {**P, 'insert': w}, G0, ST); res.append(('POP with cut-in %s' % w, any(f.startswith('POP') for f in F) == want, F))
    acc = {**P, 'hits': P['hits'] + [6.2], 'accept': {'OFF BEAT hit at 6.20': 'late on purpose, comedy beat'}}; F, A, _ = run_gates.judge(dp, acc, G0, ST); res.append(('accept with a reason works', not F and len(A) == 1, F))
    r = subprocess.run([sys.executable, T + '/run_gates.py', tmp], capture_output=True, text=True); res.append(('NO PLAN', 'NO PLAN' in r.stdout and r.returncode == 1, [r.stdout]))
    os.makedirs(tmp + '/r'); [json.dump(x, open(tmp + '/r/' + n, 'w')) for x, n in ((P, 'plan.json'), ({}, 'gates.json'), (json.load(open(ST + '/beats.json')), 'beats.json'))]; r = subprocess.run([sys.executable, T + '/run_gates.py', tmp + '/r', '--dump', dp, '--step', '2'], capture_output=True, text=True); res.append(('STITCHED FRAMES', 'STITCHED FRAMES' in r.stdout, [r.stdout]))
    with ThreadPoolExecutor(4) as ex: res += list(ex.map(gate_case, C))
    res += [picture_case('HERO UNCLEAR', 120, 115), picture_case('TOO DARK', 30, 5)]
    if '--fast' not in a:
        F, _ = video_check.check(vid('good')); res.append(('a clean video passes', not F, F))
        with ThreadPoolExecutor(3) as ex: res += list(ex.map(video_case, V))
    bad = [x for x in res if not x[1]]
    for n, ok, F in bad: print('FAIL', n, '-> got', F[:4])
    print('%d of %d mistakes caught, SELF TEST %s' % (len(res) - len(bad), len(res), 'FAIL' if bad else 'PASS')); sys.exit(1 if bad else 0)
