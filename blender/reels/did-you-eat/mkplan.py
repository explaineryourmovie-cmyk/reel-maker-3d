"""Writes plan.json from the beat numbers below, so a new song only needs a new beats.json (and other beat numbers)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/beats.json'))['beats']; DUR = 45.5
def bt(b): i = min(int(b), len(B) - 2); return round(B[i] + (b - i) * (B[i + 1] - B[i]), 3) if b > 0 else 0
SETS = [(0, 'room'), (10, 'mom'), (18, 'roomdark'), (29, 'office'), (35, 'rain'), (42, 'cart'), (47, 'low'), (56, 'again'), (60, 'queue'), (67, 'shop'), (75, 'momend')]
p = dict(dur=DUR, max_dur=46, hero='hero', hook_caption='Did you eat? / Yes mom, chicken today', hook_figs=1, min_read=.85, min_chat=1.2, beats='beats.json')
p['sets'] = [[bt(a), bt(b[0]) if b else DUR, n] for (a, n), b in zip(SETS, SETS[1:] + [None])]
p['flashes'] = [bt(24)]; p['ramps'] = [[bt(37.4), bt(39), .3, bt(39.6)]]; p['swings'] = [bt(39)]
p['hits'] = [bt(b) for b in (24, 33, 39, 40, 44, 56, 63, 69, 81)]
p['insert'] = [[bt(a) - .02, bt(b) + .02] for a, b in ((4.34, 6.24), (13.4, 14.9), (20, 21.7), (23.2, 24.9), (32, 34), (43.4, 44.6), (54.2, 55.2), (62, 63), (83.7, 85.9), (86.6, 88.2))]
p['closeups'] = p['insert'][:]
p['size'] = [.18, .43]; p['montage'] = [[bt(24), bt(75)]]; p['max_cut'] = 5
# transitions only where the movement on screen carries them (person on v4: some felt like over-trying): he runs right, the camera whips right; the rest are clean cuts on the beat
p['fx'] = dict(cuts=[[bt(29), 'whip', .45], [bt(35), 'whip', .3], [bt(60), 'whip', .3], [bt(67), 'zoom', .3]], bursts=[[bt(24), 1.0], [bt(56), .6]])
p['human'] = json.load(open(H + '/human.json')) if os.path.exists(H + '/human.json') else {}
p['accept'] = json.load(open(H + '/accept.json')) if os.path.exists(H + '/accept.json') else {}
json.dump(p, open(H + '/plan.json', 'w'), indent=1)
