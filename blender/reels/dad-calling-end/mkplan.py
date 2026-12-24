"""Comeback + ending of DAD CALLING. r = beats after dad's grab (song 35.135 s), this part starts at r 7 = song 38.691 s. One beat = .508 s = 15.24 frames. Local time t = (r - 7) * .508.
Song: straight on to r 40, then jump 16 beats ahead (8.128 s), so the second hush lands on r 45.6-47.75 and the hit on r 48."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); BEAT, R0, R1 = .508, 7, 59.5
b = lambda r: round((r - R0) * BEAT, 4); N = round(b(R1) * 30); dur = N / 30
json.dump(dict(tempo=60 / BEAT, song_from=38.691, beats=[b(i + R0) for i in range(56)]), open(H + '/beats.json', 'w'))
json.dump(dict(dur=dur, max_dur=30, hero='hero', hook_caption='', hook_figs=1, beats='beats.json', sets=[[0, b(26), 'grind'], [b(26), b(32), 'bedroom'], [b(32), b(58), 'ring'], [b(58), dur, 'card']], flashes=[], ramps=[], swings=[], hits=[b(q) for q in (32, 48, 50, 51)], closeups=[[0, dur]], size=[.1, .95], montage=[], max_cut=14, fx=dict(hits=[], bursts=[], pulse=[], cuts=[]), human={}), open(H + '/plan.json', 'w'), indent=1); print(N, 'frames')
