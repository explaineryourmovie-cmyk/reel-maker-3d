"""Writes plan.json from the beat numbers below, so a new song only needs a new beats.json (and other beat numbers)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/beats.json'))['beats']; DUR = 46.5
def bt(b): i = min(int(b), len(B) - 2); return round(B[i] + (b - i) * (B[i + 1] - B[i]), 3) if b > 0 else 0
SETS = [(0, 'room'), (10, 'mom'), (18, 'roomdark'), (29, 'office'), (35, 'rain'), (42, 'wait'), (47, 'low'), (56, 'again'), (60, 'study'), (64, 'hired'), (69, 'salary'), (76, 'momend')]
p = dict(dur=DUR, max_dur=47, hero='hero', hook_caption='Did you eat? / Yes mom, chicken today', hook_figs=1, min_read=.85, min_chat=1.2, beats='beats.json')
p['sets'] = [[bt(a), bt(b[0]) if b else DUR, n] for (a, n), b in zip(SETS, SETS[1:] + [None])]
p['flashes'] = [bt(24)]; p['ramps'] = [[bt(37.4), bt(39), .3, bt(39.6)]]; p['swings'] = [bt(39)]
p['hits'] = [bt(b) for b in (20, 24, 33, 39, 40, 44, 56, 61, 62, 63, 67, 69, 77, 88)]
p['insert'] = [[bt(a) - .02, bt(b) + .02] for a, b in ((4.4, 6.3), (9.0, 10), (13.4, 14.6), (16.4, 20.4), (23.2, 24.9), (32, 36.15), (46, 47.8), (50.3, 55.8), (73.6, 75.4), (60.95, 65.3), (66.9, 67.8), (76, 77.9), (83.7, 85.7), (86.2, 88))]
p['closeups'] = p['insert'][:]
p['size'] = [.18, .43]; p['montage'] = [[bt(24), bt(76)]]; p['max_cut'] = 5
# every effect continues a movement that is already on screen. Match cuts (18, 64) and the calm ones (76) stay clean: the matching shape is the transition
p['fx'] = dict(cuts=[[bt(a), k, s, why] for a, k, s, why in (
    (10, 'zoom', .5, 'the push into his phone goes on into her kitchen'), (29, 'whip', .5, 'he runs out to the right, the world runs left'), (35, 'drop', .55, 'the camera falls after his CV into the bin and lands with his shoe in the rain'),
    (42, 'zoom', .22, 'same sitting pose, the camera creeps in on him'), (47, 'drop', .45, 'his tie falls out of the picture and lands on the floor'), (56, 'zoom', .55, 'he jumps up off the chair on the second drop'),
    (60, 'whip', .35, 'the pizza goes from his hand to the right'), (69, 'rise', .45, 'both fists fly up, the same arm is up in his room'))],
    hits=[[bt(b), k] for b, k in ((24, 1.0), (33, .5), (39, [.9, 2]), (40, .4), (44, .5), (56, .9), (61, [.6, -1.2]), (62, [.7, 1.2]), (62.5, [.6, -1.2]), (63, [1.0, 1.6]), (67, .8), (69, .3))],
    pulse=[[bt(24), bt(42), .02], [bt(56), bt(76), .02]], bursts=[[bt(24), 1.0], [bt(56), .7]])   # no pulse at rock bottom
p['human'] = json.load(open(H + '/human.json')) if os.path.exists(H + '/human.json') else {}
p['accept'] = json.load(open(H + '/accept.json')) if os.path.exists(H + '/accept.json') else {}
json.dump(p, open(H + '/plan.json', 'w'), indent=1)
