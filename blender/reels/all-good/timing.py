"""ALL GOOD: every time of the reel in beats, 0 = the drop. The song edit (all_good_song_v1) starts exactly on beat -24, so nothing has to be shifted.
python3 timing.py writes beats.json and plan.json"""
import json, os
BEAT, DROP = .50538, 12.129
HERE = os.path.dirname(os.path.abspath(__file__))
time = lambda b: DROP + b * BEAT
beat = lambda t: (t - DROP) / BEAT
# first 12 seconds, fitted to the song (script v1 had the drop at the same second, but 9-12 s was a dinner table; the mirror needs that place now)
START, FEES, CHAT, MOM, FOG, W1, W2, W3 = -24, -21, -18.2, -13.32, -7.6, -6, -4, -2   # FEES = the lighter shows the paper, W1-W3 = mirror wipes, MOM = first boom (5.40 s)
HUSH, PAY, DIES, END = 29, 31, 44, 70
# the chats of the opening, in seconds; used by the pictures (scene_open.py) and by the sounds (sfx_open.py). CHAT1 = his phone, CHM = the same chat in mom's phone, CHAT2 = his phone again
CHAT1 = dict(clock='23:41', batt=.14, show=(2.93, 5.11), rise=False, H=1740, at=(540, 960), tilt=-.4, blood=4.66, old=[('them', 'ARE YOU OK?', '23:40')], cam=[(3.10, 1.03, 'card'), (3.36, 1.9, 'bar'), (3.90, 1.95, 'bar'), (4.22, 1.35, 'write'), (4.80, 1.5, 'last'), (5.04, .965, 'card')], ev=[('type', 3.24, 3.38, 'NO'), ('del', 3.92, 4.04), ('type', 4.14, 4.55, 'ALL GOOD, MOM.'), ('send', 4.66, '23:41'), ('ticks', 4.76, 1), ('ticks', 4.86, 2), ('ticks', 5.03, 3)])
CHM = dict(name='Son', clock='23:58', batt=.52, rise=False, H=1740, old=[('me', 'ARE YOU OK?', '23:40', 3), ('them', 'ALL GOOD, MOM.', '23:41')], ev=[('type', 6.30, 6.58, 'FEES PAID \u2764'), ('send', 6.72, '23:58'), ('ticks', 6.82, 1), ('ticks', 6.90, 2)])
CHAT2 = dict(clock='23:58', batt=.09, show=(6.86, 7.50), rise=False, H=1740, at=(540, 960), tilt=-.4, old=[('them', 'ARE YOU OK?', '23:40'), ('me', 'ALL GOOD, MOM.', '23:41', 3)], ev=[('in', 6.90, 'FEES PAID \u2764', '23:58')], cam=[(6.89, 1.01, 'card'), (7.07, 1.86, 'last'), (7.27, 1.92, 'last'), (7.42, .965, 'card')])
STREET_CHAT = dict(clock='23:41', batt=.14, show=(2.96, 5.75), wet=.8, blood=4.66, old=[('them', 'ARE YOU OK?', '23:40')], cam=[(3.06, 1.06, 'card'), (3.32, 1.9, 'bar'), (3.93, 1.95, 'bar'), (4.22, 1.35, 'write'), (4.90, 1.5, 'last')], ev=[('type', 3.22, 3.48, 'I fell'), ('del', 3.97, 4.09), ('type', 4.15, 4.55, 'ALL GOOD, MOM.'), ('send', 4.66, '23:41'), ('ticks', 4.76, 1), ('ticks', 4.86, 2), ('ticks', 5.03, 3)])   # of the first opening (scene.s_street); that scene is only a memory in the mirror now
# places on screen
SETS = [(START, -14.106, 'hook'), (-14.106, -10.083, 'mom'), (-10.083, FOG, 'crushed'), (FOG, 0, 'mirror'), (0, 1.95, 'burst'), (1.95, 31, 'grind'), (31, 44, 'pay'), (44, END, 'home')]
if __name__ == '__main__':
    json.dump(dict(bpm=60 / BEAT, beats=[round(time(b), 4) for b in range(-24, 72)]), open(os.path.join(HERE, 'beats.json'), 'w'))
    json.dump(dict(dur=round(time(END), 3), max_dur=50, hero='hero', beats='beats.json', sets=[[0. if a == START else round(time(a), 3), round(time(b), 3), n] for a, b, n in SETS], flashes=[], ramps=[], swings=[], hits=[], closeups=[], size=[.1, .5], montage=[], fx=False, detail=0, human={}), open(os.path.join(HERE, 'plan.json'), 'w'), indent=1)
    json.dump({}, open(os.path.join(HERE, 'gates.json'), 'w'))
