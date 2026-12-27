"""GET UP! edit: the whole 43 s timeline in one place. Picture, words, sounds and song all read their seconds from here.
Times are the ones of the story sheet; hits inside a loud part of the song move to the nearest half beat (snap)."""
import json, sys
FPS, DUR = 30, 43.0
D1, STOP, HUSH, BACK, SILENT, D2, OUT = 13.7, 12.2, 18.8, 20.0, 22.0, 31.5, 37.5
# name, start, still (None = not drawn yet), crop of the still (x0, y0, x1, y1; 0-1), zoom from, zoom to, placeholder text
SHOTS = [
    ('lace', 0.0, 'lace', None, 1.00, 1.07, ''),
    ('dad_hits', 1.0, 'punch', None, 1.00, 1.05, ''),
    ('dad_dies', 1.8, 'fall', None, 1.02, 1.10, ''),
    ('scream', 3.0, 'getup', None, 1.00, 1.05, ''),
    ('cover', 4.2, 'cover', None, 1.00, 1.08, ''),
    ('walk', 5.0, 'walk', None, 1.00, 1.12, ''),
    ('box', 7.0, 'box', None, 1.00, 1.05, ''),
    ('never', 8.5, 'never', None, 1.06, 1.10, ''),
    ('train', 9.5, 'train', None, 1.00, 1.15, ''),
    ('caught', 12.2, 'caught', None, 1.00, 1.04, ''),
    ('fight_head', 13.7, None, None, 1, 1, "THE SACK BECOMES\nTHE GIANT'S HEAD"),
    ('fight_body', 14.6, None, None, 1, 1, 'BODY SHOT\nFEET LEAVE THE FLOOR'),
    ('fight_ribs', 15.6, None, None, 1, 1, 'RIBS. RIBS. RIBS.'),
    ('fight_elbow', 17.0, None, None, 1, 1, 'ELBOW\nEYEBROW OPENS'),
    ('fight_ropes', 17.6, None, None, 1, 1, 'PRESSED INTO\nTHE ROPES'),
    ('mom_home', 18.8, 'never', (.0, .25, .75, 1.0), 1.0, 1.04, ''),
    ('fight_drive', 20.0, None, None, 1, 1, 'FROM ABOVE\nACROSS THE RING'),
    ('fight_knee', 21.5, None, None, 1, 1, "THE GIANT'S KNEE\nTOUCHES THE FLOOR"),
    ('fight_punch', 22.0, None, None, 1, 1, "THE PUNCH THAT\nKILLED DAD"),
    ('down', 23.0, 'count', (.12, .28, .84, 1.0), 1.00, 1.04, ''),
    ('count', 24.9, 'count', None, 1.00, 1.03, ''),
    ('echo', 26.0, 'echo', None, 1.00, 1.08, ''),
    ('turn', 29.6, 'turn', None, 1.08, 1.08, ''),
    ('real', 30.1, 'real', None, 1.06, 1.12, ''),
    ('fist', 31.5, 'fist', None, 1.00, 1.08, ''),
    ('last_step', 32.5, None, None, 1, 1, 'SAME PUNCH\nHE STEPS INSIDE'),
    ('last_ribs', 33.5, None, None, 1, 1, 'RIBS. RIBS.'),
    ('last_jaw', 34.5, None, None, 1, 1, 'THE JAW\nFROM BELOW'),
    ('last_fall', 35.6, None, None, 1, 1, "THE GIANT FALLS\nON DAD'S SPOT"),
    ('knees', 37.5, 'knees', None, 1.00, 1.06, ''),
    ('hand', 39.0, 'hand', None, 1.00, 1.06, ''),
    ('hug', 40.4, 'hug', None, 1.00, 1.06, ''),
]
# text, from, to, height of the middle (0-1), size at 1080, loud 0-1, stills that already carry this line
WORDS = [
    ("I'LL COME BACK.", .10, 1.0, .115, 84, 0, {'lace'}),
    ('GET UP!', 3.05, 3.55, .115, 130, 1, {'getup'}), ('GET UP!', 3.55, 4.05, .115, 145, 1, {'getup'}), ('GET UP!', 4.05, 4.75, .115, 160, 1, {'getup'}),
    ('10 YEARS LATER.', 7.55, 8.45, .115, 84, 0, {'box'}),
    ('NEVER OPEN IT AGAIN!', 8.55, 9.5, .115, 78, .6, {'never'}),
    ('YOU WANT TO DIE LIKE HIM?!', 12.3, 13.55, .115, 64, .7, {'caught'}),
    ('1', 23.55, 24.2, .13, 230, .3, set()), ('2', 24.4, 25.0, .13, 230, .3, set()), ('3', 25.2, 25.9, .13, 230, .3, {'count'}),
    ('get up...', 26.5, 29.4, .115, 110, 0, {'echo'}),
    ('5', 26.4, 26.9, .055, 80, 0, {'echo'}), ('6', 27.5, 28.0, .055, 80, 0, {'echo'}), ('7', 28.6, 29.1, .055, 80, 0, {'echo'}),
    ('GET UP!', 30.25, 31.4, .115, 190, 1, {'real'}), ('8', 30.7, 31.3, .045, 80, 0, {'real'}),
    ('9', 31.5, 32.1, .13, 260, .8, {'fist'}),
    ('I CAME BACK.', 40.9, 43.0, .115, 92, 0, {'hug'}),
]
# second on the sheet, kind (see edit_sound.py), strength, left/right
HITS = [
    (1.15, 'punch', .8, .2), (2.35, 'killer', 1.25, 0), (2.85, 'fall', 1.0, 0),
    (9.6, 'sack', .7, .2), (10.1, 'sack', .75, .2), (10.6, 'sack', .8, .2), (11.1, 'sack', .85, .2), (11.45, 'fall', .6, -.2), (11.9, 'sack', 1.0, .2),
    (12.2, 'grab', .7, -.2), (13.35, 'grab', .5, .1),
    (13.7, 'killer', 1.1, .1), (14.7, 'body', 1.2, -.1), (15.25, 'step', .8, 0),
    (15.75, 'body', .9, .2), (16.2, 'body', 1.0, .2), (16.65, 'body', 1.1, .2), (17.15, 'elbow', 1.1, -.2),
    (17.7, 'arms', .8, -.3), (17.95, 'arms', .8, .3), (18.2, 'arms', .9, -.3), (18.5, 'arms', 1.0, .3),
    (20.0, 'punch', 1.0, -.3), (20.5, 'punch', 1.0, -.1), (21.0, 'punch', 1.1, .1), (21.35, 'body', 1.1, .3), (21.7, 'knee', 1.0, .3),
    (32.95, 'miss', 1.0, .3), (33.6, 'body', 1.1, .2), (34.1, 'body', 1.2, .2), (34.9, 'killer', 1.4, 0), (35.9, 'fall', 1.5, 0),
]
BIG = {'killer': 1.0, 'fall': .7, 'punch': .55, 'body': .6, 'elbow': .6, 'sack': .4, 'arms': .3, 'knee': .4, 'step': .2, 'grab': .2, 'miss': .15}   # how hard the picture kicks
# file, second on the reel, cut from-to inside the file, fade out, loudness, song and room step back
VOICES = [
    ('dad_ill_come_back', 0.0, 0, 1.28, .05, 1.0, 1), ('getup_memory_dry', 3.0, 0, 3.2, .3, .9, 1),
    ('referee_123', 23.30, .20, 1.10, .2, .7, 0), ('referee_123', 24.20, 1.40, 2.30, .2, .7, 0), ('referee_123', 25.05, 2.60, 3.90, .5, .7, 0),
    ('getup_memory_echo', 26.3, 0, 3.4, 1.2, .6, 0), ('mom_real_1', 30.2, 0, 2.57, .1, 1.0, 1), ('son_i_came_back', 40.2, 0, 2.0, .1, .95, 1)]
def song(p):
    """what edit_song.py found: file, beat, first and second drop, soft part, second where the build-up stops, quiet end"""
    return p if isinstance(p, dict) else json.load(open(p))
def beats(s):
    """all beats of the loud parts, in seconds of the reel"""
    b = s['beat']; out = []
    for a, z in ((D1, HUSH), (BACK, SILENT), (D2, OUT)):
        k = 0
        while a + k * b < z - .05: out.append(round(a + k * b, 3)); k += 1
    return out
def snap(t, s):
    """a hit in a loud part goes to the nearest half beat"""
    b = s['beat'] / 2
    for a, z in ((D1, HUSH), (BACK, SILENT), (D2, OUT)):
        if a - .01 <= t < z: return a + round((t - a) / b) * b
    return t
if __name__ == '__main__':
    s = song(sys.argv[1]); print('beats', beats(s)); print('hits', [(k, round(snap(t, s), 2)) for t, k, *_ in HITS])
