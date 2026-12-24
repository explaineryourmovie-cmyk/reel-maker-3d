"""The memories in his head while he falls (person 2026-12-24 05:51 UTC): 68 frames laid over frames 564 to 631 of dad-calling-end. Song beat Q = 24 + frame / 30 / .508."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 68
json.dump(dict(tempo=60 / .508, beats=[i * .508 for i in range(8)]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=N / 30, max_dur=40, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, 1., 'fall'], [1., 47 / 30, 'wall'], [47 / 30, N / 30, 'burst']], flashes=[], ramps=[], swings=[], hits=[42 / 30], closeups=[[0, N / 30]], size=[.1, .95], montage=[], max_cut=14, fx=dict(hits=[], bursts=[], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'))
