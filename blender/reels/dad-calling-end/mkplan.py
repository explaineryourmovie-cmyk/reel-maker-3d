"""Comeback + ending of DAD CALLING, version 2. r = beats after dad's grab (song 35.135 s), this part is r 16 to 90.5, song straight on from 43.263 s, the bars 50.5-58.5 are left out in song and picture. One beat = .508 s = 15.24 frames. Local time t = (r - 16) * .508.
Bass gone r 29.7-31.9 (scooter, the key lands on 32) and 61.6-63.7 (he falls, catches the rope himself on 63.75)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); BEAT, R0, R1 = .508, 16, 90.5
CA, CB = 50.5, 58.5   # the two bars left out, see common.py
b = lambda r: round((r - R0 - (CB - CA if r >= CB else max(0, r - CA))) * BEAT, 4); N = round(b(R1) * 30); dur = N / 30
json.dump(dict(tempo=60 / BEAT, song_from=43.263, beats=[b(i + R0) for i in range(78) if not CA <= i + R0 < CB]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=dur, max_dur=40, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, b(28), 'grind'], [b(28), b(36), 'bedroom'], [b(36), b(88), 'ring'], [b(88), dur, 'card']], flashes=[], ramps=[], swings=[], hits=[b(q) for q in (32, 38, 47, 60, 68)], closeups=[[0, dur]], size=[.1, .95], montage=[], max_cut=14, fx=dict(hits=[], bursts=[], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'), indent=1); print(N, 'frames')
