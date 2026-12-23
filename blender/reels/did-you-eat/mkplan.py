"""Writes plan.json from the beat numbers below, so a new song only needs a new beats.json (and other beat numbers)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/beats.json'))['beats']; DUR = 48.533
def bt(b): i = min(int(b), len(B) - 2); return round(B[i] + (b - i) * (B[i + 1] - B[i]), 3) if b > 0 else 0
SETS = [(0, 'room'), (10, 'mom'), (22, 'roomdark'), (26, 'mirror'), (33, 'office'), (39, 'rain'), (46, 'wait'), (51, 'low'), (60, 'again'), (64, 'study'), (68, 'hired'), (73, 'salary'), (80, 'momend')]
p = dict(dur=DUR, max_dur=49, hero='hero', hook_caption='Did you eat? / Yes mom, chicken today', hook_figs=1, min_read=.85, min_chat=1.2, beats='beats.json')
p['sets'] = [[bt(a), bt(b[0]) if b else DUR, n] for (a, n), b in zip(SETS, SETS[1:] + [None])]
p['flashes'] = [bt(28)]; p['ramps'] = [[bt(41.4), bt(43), .3, bt(43.6)]]; p['swings'] = [bt(43)]
p['hits'] = [bt(b) for b in (24, 28, 33, 34, 35, 36, 37, 38, 43, 44, 48, 60, 65, 66, 67, 71, 73, 81, 92)]
p['insert'] = [[bt(a) - .02, bt(b) + .02] for a, b in ((4.4, 6.3), (8.7, 10), (14.4, 24.4), (26, 33), (33.4, 40.15), (50, 53.25), (54.3, 59.8), (77.6, 79.4), (64.95, 69.3), (70.9, 71.8), (80, 81.9), (87.7, 89.7), (90.2, 92))]
p['closeups'] = p['insert'][:]
p['size'] = [.18, .43]; p['montage'] = [[bt(28), bt(80)]]; p['max_cut'] = 5
# every effect continues a movement that is already on screen. The drive into his phone (10) is one camera move over the cut (captions.phone_open). Match cuts (22, 68) and the calm ones (80), and everything on mom stay clean: the matching shape is the transition
p['fx'] = dict(cuts=[[bt(a), k, s, why] for a, k, s, why in (
    (33, 'shatter', .5, 'his last punch goes through the glass, it flies past while he already runs in with his application'), (39, 'drop', .6, 'the camera falls after his application into the bin and lands with his shoe in the rain'),
    (46, 'zoom', .4, 'the camera keeps pushing in on him while he sits there, street or waiting room, same pose'), (51, 'drop', .6, 'his tie falls out of the picture and lands on the floor beside the falling bottle'), (60, 'zoom', .6, 'he jumps up off the chair on the second drop'),
    (64, 'whip', .5, 'the pizza goes from his hand to the right'), (68, 'zoom', .55, 'his poster slams the door and the push goes on through it to the application on the boss his desk'), (73, 'rise', .6, 'both fists fly up, the same arm is up in his room'))],
    hits=[[bt(b), k] for b, k in ((28, [1., -1.5]), (29, [.7, 1.4]), (29.5, [.8, -1.5]), (30, [.95, 1.7]), (30.5, [1.2, -2.]), (33, 1.3), (34, [1., -1.4]), (35, [.7, 1.2]), (36, [.8, -1.3]), (37, [.9, 1.5]), (37.5, [.9, -1.6]), (38, [1.1, 1.8]), (43, [.9, 2]), (44, .4), (48, .5), (60, .9), (65, [.6, -1.2]), (65.5, [.6, 1.2]), (66, [.7, -1.2]), (67, [1.1, 1.8]), (71, .8), (73, .3))],
    pulse=[[bt(33), bt(46), .02], [bt(60), bt(80), .02]], bursts=[[bt(28), .45], [bt(60), .7]])   # no pulse at rock bottom, none on mom
p['human'] = json.load(open(H + '/human.json')) if os.path.exists(H + '/human.json') else {}
p['accept'] = json.load(open(H + '/accept.json')) if os.path.exists(H + '/accept.json') else {}
json.dump(p, open(H + '/plan.json', 'w'), indent=1)
