"""Is every fix in fixes.json really automatic? (2026-12-22)     python3 fix_audit.py [--md FIXES.md]     exit 1 if one is only written down.
auto: the code that does it still exists. gate/video: its check exists AND test_gates.py proves it catches the mistake. human: has a question for the plan."""
import json, os, sys
T = os.path.dirname(os.path.abspath(__file__)); R = lambda f: open(os.path.join(T, f)).read()
def audit():
    X = json.load(open(T + '/fixes.json'))['fixes']; bad = []; test = R('test_gates.py'); src = {'gate': ''.join(map(R, ('reel_gates.py', 'first_render_gates.py', 'story_gates.py', 'run_gates.py'))), 'video': R('video_check.py')}; ids = [x['id'] for x in X]
    bad += ['%s is listed twice' % i for i in sorted(set(ids)) if ids.count(i) > 1]
    for x in X:
        k = x['kind']
        if k == 'auto' and x['proof'] not in R(x['file']): bad.append('%s: "%s" is gone from %s' % (x['id'], x['proof'], x['file']))
        elif k in src:
            for c in x['codes']:
                if c.split(' %')[0] not in src[k]: bad.append('%s: no check prints "%s"' % (x['id'], c))
                if "'%s'" % c not in test: bad.append('%s: test_gates.py never proves "%s"' % (x['id'], c))
        elif k == 'human' and not x.get('ask'): bad.append('%s: no question' % x['id'])
        elif k not in ('auto', 'human', 'gate', 'video'): bad.append('%s: only written down' % x['id'])
    return X, bad
if __name__ == '__main__':
    X, bad = audit(); names = {'auto': 'Built into the kit', 'gate': 'Checked before every render', 'video': 'Checked on the picture and the finished video', 'human': 'Only a person can judge (the plan must answer it)'}
    if '--md' in sys.argv:
        L = ['# Every reel fix and how it is enforced', '', 'Made by `fix_audit.py --md` from `fixes.json`, do not edit by hand.']
        for k, n in names.items(): L += ['', '## %s (%d)' % (n, sum(x['kind'] == k for x in X)), ''] + ['- %s _(%s)_' % (x.get('ask', x['fix']), x['src']) for x in X if x['kind'] == k]
        open(sys.argv[sys.argv.index('--md') + 1], 'w').write('\n'.join(L) + '\n')
    for k, n in names.items(): print('%3d  %s' % (sum(x['kind'] == k for x in X), n))
    for b in bad: print('FAIL', b)
    print('FIX AUDIT', 'FAIL' if bad else 'PASS'); sys.exit(1 if bad else 0)
