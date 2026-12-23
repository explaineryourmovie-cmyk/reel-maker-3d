"""Beat numbers -> beats.json + plan.json + audio.wav of the opening. Beat 0 = first frame (song 18.868 s), beat 32 = the drop of dad's scene."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); BEAT, N = .508, 275; END = 32 - 213 / 30 / BEAT; b = lambda r: round(max(0, N / 30 + (r - END) * BEAT), 4); dur = N / 30
json.dump(dict(tempo=60 / BEAT, song_from=18.868, beats=[b(i) for i in range(21)]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=dur, max_dur=30, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, dur, 'open']], flashes=[], ramps=[], swings=[], hits=[b(q) for q in (4, 8, 10, 12)], closeups=[[0, dur]], size=[.1, .9], montage=[], max_cut=11, fx=dict(hits=[[b(1), .25], [b(2), .3], [b(3), .35], [b(4), [1.0, 1.4]], [b(8), [1.1, -1.8]], [b(10), [.7, 0]], [b(12), [.8, 1.6]], [b(13), .3], [b(14), .3], [b(15), .3], [b(16), .4]], bursts=[], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'), indent=1)
