"""Beat numbers -> beats.json + plan.json for the hand-grab clip. Beat 0 = the drop = song time 35.135 s = frame 152 exactly. One beat = .508 s (measured on the kick drum)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); BEAT, PRE, POST, DROP = .508, 10, 7, 152 / 30
b = lambda r: round(max(0, DROP + r * BEAT), 4); dur = 258 / 30
json.dump(dict(tempo=60 / BEAT, song_from=35.135 - DROP, beats=[b(i - PRE) for i in range(PRE + POST + 3)]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=dur, max_dur=30, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, dur, 'grab']], flashes=[b(0)], ramps=[], swings=[], hits=[b(q) for q in (0, 1, 2, 3, 4, 5, 6)], closeups=[[0, dur]], size=[.1, .9], montage=[], max_cut=9,
    fx=dict(hits=[[b(0), [1.3, -2.5]], [b(1), [.8, 1.8]], [b(2), [1.0, -1.6]], [b(3), [.6, 1.2]], [b(4), .7], [b(5), .35], [b(6), .35]], bursts=[[b(1), .3]], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'), indent=1)
