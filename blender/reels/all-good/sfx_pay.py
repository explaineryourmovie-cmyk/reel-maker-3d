"""Sounds of beats 31 to 50 (scene_pay.py), on the same beats as the picture. sfx.py calls part(...) with its own tools, and chat(...) for the two conversations on his phone:
    import sfx_pay; sfx_pay.part(globals(), at, add, fx, t, R, imp, paper, splash, rain); sfx_pay.chat(fx)
at(sound, beat, loudness), add(sound, second, loudness), fx = the track, t / R = seconds / beats of every sample."""
import os
import numpy as np
def chat(fx, gains=(1.9, .93)):
    """typing, sending, the buzz of the missed calls. The script of both conversations is read out of scene_pay.py, which itself can only be loaded inside Blender"""
    from PIL import Image
    from live_chat import Chat, chat_sound
    import timing
    here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'scene_pay.py')).read(); g = dict(os=os, Chat=Chat, at_=timing.time, PHOTO=os.path.join(here, 'pics', 'pay_photo.jpg'), pic_mom=lambda *a, **k: Image.new('RGB', (400, 400), (200, 200, 200)))
    exec(src[src.index('def chats():'):src.index('# ---------- the scene ----------')], g)
    for C, k in zip(g['chats'](), gains): c = chat_sound(C, len(fx) / 48000)[:len(fx)]; fx[:len(c)] += c * k
def part(X, at, add, fx, t, R, imp, paper, splash, rain):
    M, SR, click, breath, buzz, plop, hp, T_ = (X[k] for k in ('M', 'SR', 'click', 'breath', 'buzz', 'plop', 'hp', 'T_')); cut = lambda x, a, b: x[int(a * SR):int(b * SR)]
    # ---- the pay lands on his chest, the notes spring up
    at(M.lp(M.slap(24), 3200), 31, .80); at(imp, 31, .40); at(M.boom(.5, 58), 31, .42); at(cut(paper, .2, .75), 31.02, .60); at(M.cloth(.3), 31.1, .18); at(M.cloth(.3), 31.6, .14); at(cut(paper, .55, 1.0), 31.68, .34)
    for k in range(9): at(hp(M.noise(.03, 1800, 8000), 1800) * np.exp(-T_(.03) * 110)[:, None], 32 + .035 * k, .30 - .015 * k)   # nine notes, one after the other
    # ---- he jumps off, lands in the puddle, takes the photo
    at(M.cloth(.35), 32.5, .16); at(M.whoosh(.34, 300, 3000), 32.86, .20); at(clank(M, T_), 32.95, .10); at(splash, 34, .55); at(M.lp(M.slap(20), 1500), 34, .60); at(M.boom(.25, 80), 34, .34); at(M.cloth(.25), 34.1, .14)
    at(click(2600, .025), 34.47, .55); at(click(1700, .035), 34.47 + .11, .50)
    # ---- evening, the lamp comes on, the first drops, the rain
    at(click(3400, .05), 40.10, .22); at(click(3400, .05), 40.31, .16); at(click(3400, .05), 40.51, .20)
    lev = np.interp(R, [40.2, 41.5, 44, 46.9, 47.2, 49.6, 50], [0, .12, .34, .34, .30, .30, .22]) * (R >= 40.2) * (R < 50); dull = np.interp(R, [40.75, 41.1, 46.9, 47.2], [0, .6, .6, 0])[:, None]; fx += (rain * (1 - dull) + M.lp(rain, 420) * 1.5 * dull) * lev[:, None]
    at(buzz(.42, 4.8), 45.35, .26); at(buzz(.30, 4.8), 46.35, .18)
    # ---- he runs: knee and shoe on the kerb, the pay flies, his steps go away in the rain
    at(M.cloth(.4), 46.95, .20); at(breath(.30, 600, 3000), 47.05, .20); at(M.lp(M.slap(26), 2400), 47.47, 1.0); at(M.boom(.2, 90), 47.47, .22); at(cut(paper, .2, .75), 47.47, 1.0); at(M.whoosh(.25, 400, 4000), 47.5, .12)
    at(splash, 48, .46); at(M.lp(M.slap(24), 1700), 48, .50); at(plop(), 48.34, .40)
    for r, g, f in ((47.78, .60, 5200), (48.23, .46, 3600), (48.72, .32, 2500), (49.18, .22, 1800), (49.62, .15, 1300)): at(M.lp(plop(), f), r, g)
    for r, g in ((48.7, .10), (48.95, .09), (49.2, .10), (49.35, .08)): at(cut(paper, .6, .75), r, g)   # notes come down on the water
def clank(M, T_): t = T_(.3); return M.st(sum(a * np.sin(2 * np.pi * v * t) * np.exp(-t * k) for v, a, k in ((410, .8, 22), (980, .5, 30), (2210, .3, 42))))   # the stand of the scooter
