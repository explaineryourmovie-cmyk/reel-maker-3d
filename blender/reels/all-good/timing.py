"""ALL GOOD: every time of the reel in beats, 0 = the drop. The song edit (all_good_song_v1) starts exactly on beat -24, so nothing has to be shifted.
python3 timing.py writes beats.json and plan.json"""
import json, os
BEAT, DROP = .50538, 12.129
HERE = os.path.dirname(os.path.abspath(__file__))
time = lambda b: DROP + b * BEAT
beat = lambda t: (t - DROP) / BEAT
# first 12 seconds, fitted to the song (script v1 had the drop at the same second, but 9-12 s was a dinner table; the mirror needs that place now)
FALL, CALL, CHAT, MOM, FOG, W1, W2, W3 = -24, -21, -18, -13.32, -8, -6, -4, -2   # W1-W3 = mirror wipes, MOM = first boom (5.40 s)
HUSH, PAY, DIES, END = 29, 31, 44, 70
CHAT = dict(clock='23:41', batt=.14, show=(3.28, 5.75), wet=.8, blood=4.68, old=[('them', 'ARE YOU OK?', '23:40')], ev=[('type', 3.54, 3.80, 'I fell'), ('del', 4.0, 4.12), ('type', 4.16, 4.60, 'ALL GOOD, MOM.'), ('send', 4.68, '23:41'), ('ticks', 4.78, 1), ('ticks', 4.88, 2), ('ticks', 5.05, 3)])   # seconds; used by the picture and by sfx.py
# places on screen. The grind (0 to 44) is not built yet, so the ending follows the mirror for now
SETS = [(FALL, MOM, 'street'), (MOM, FOG, 'envelopes'), (FOG, 0, 'mirror'), (0, 14, 'plates')]
if __name__ == '__main__':
    json.dump(dict(bpm=60 / BEAT, beats=[round(time(b), 4) for b in range(-24, 72)]), open(os.path.join(HERE, 'beats.json'), 'w'))
    json.dump(dict(dur=round(time(14), 3), max_dur=50, hero='hero', beats='beats.json', sets=[[0. if a == FALL else round(time(a), 3), round(time(b), 3), n] for a, b, n in SETS], flashes=[], ramps=[], swings=[], hits=[], closeups=[], size=[.1, .5], montage=[], fx=False, detail=0, human={}), open(os.path.join(HERE, 'plan.json'), 'w'), indent=1)
    json.dump({}, open(os.path.join(HERE, 'gates.json'), 'w'))
