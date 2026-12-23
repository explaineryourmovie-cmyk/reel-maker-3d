"""Beat numbers -> beats.json + plan.json for the hand-grab scene, round 2. Beat 0 = the drop = song time 35.135 s = frame 213 exactly. One beat = .508 s (measured on the kick drum)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); BEAT, PRE, POST, DROP = .508, 13, 7, 213 / 30
b = lambda r: round(max(0, DROP + r * BEAT), 4); dur = 320 / 30
json.dump(dict(tempo=60 / BEAT, song_from=35.135 - DROP, beats=[b(i - PRE) for i in range(PRE + POST + 3)]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=dur, max_dur=30, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, dur, 'steps']], flashes=[], ramps=[[b(-4.55), b(-.04), .2, b(.1)]], swings=[], hits=[b(q) for q in (0, 1, 2, 3, 4)], closeups=[[0, dur]], size=[.1, .9], montage=[], max_cut=11, fx=dict(hits=[[b(-13), .5], [b(-10), .35], [b(0), [1.2, -2.0]], [b(1), [.7, 1.4]], [b(2), [.9, -1.4]], [b(3), .6], [b(4), .4]], bursts=[], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'), indent=1)
