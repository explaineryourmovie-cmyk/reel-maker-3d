#!/usr/bin/env python3
"""Light judge (2026-12-22): what light does a still have, does it point at the story, and what to change.
Two parts that check different things:
1. NUMBERS (no AI, runs anywhere): is the story point the place the eye goes, is the picture flat, does warm fight cool, is white burnt out.
2. FILM EYE (--vl URL): ShotVL-7B (github.com/Vchitect/ShotBench, Apache-2.0), trained on film shots, names the light type and condition. It is right
   about 64-70 % of the time on real films and never saw stickmen, so it is a second opinion, NOT a gate.
usage: python3 light_judge.py stills.json [--vl http://127.0.0.1:8080] [--out notes.md]
stills.json: [{"name": "her empty plate", "img": "a.png", "focus": [x, y, radius], "want": "lamp pool on the plate, rest dark", "look": "low|high|any", "temp": "warm|cool|mix|any"}]
focus = the story point in fractions of the frame (radius in frame widths). Every fix names a light from lightkit.py."""
import base64, io, json, os, sys, urllib.request
import numpy as np
from PIL import Image
LT = 'daylight, artificial light, practical light, moonlight, firelight, overcast, sunny, mixed light, fluorescent, LED'
LC = 'high contrast, low contrast, silhouette, side light, back light, edge light, top light, underlight, hard light, soft light'
def load(p, w=270): im = Image.open(p).convert('RGB'); return np.asarray(im.resize((w, round(im.height * w / im.width)), Image.BOX), np.float32) / 255
def numbers(a, focus):
    lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); Y = lin @ np.array([.2126, .7152, .0722], np.float32); H, W = Y.shape; yy, xx = np.mgrid[0:H, 0:W]
    fx, fy, fr = focus; d = np.hypot(xx - fx * W, yy - fy * H); f = d < fr * W; body = yy > .2 * H; rest = body & (d > fr * W * 1.35)   # top fifth = captions
    st = lambda p, q: float(np.log2((p + .004) / (q + .004))); wc = (a[..., 0] - a[..., 2])
    k = max(1, W // 18); blk = Y[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k).mean((1, 3)); blk[:int(.2 * H / k)] = 0; by, bx = np.unravel_index(blk.argmax(), blk.shape)
    return dict(focus_stops=st(np.percentile(Y[f], 75), np.median(Y[rest])), range_stops=st(np.percentile(Y[body], 95), np.percentile(Y[body], 10)), eye=((bx + .5) * k / W, (by + .5) * k / H), eye_on=bool(np.hypot((bx + .5) * k - fx * W, (by + .5) * k - fy * H) < fr * W * 1.35),
                warm=float((wc[body] > .08).mean()), cool=float((wc[body] < -.04).mean()), burnt=float((a.min(2) > .97)[body & ~f].mean()), focus_warm=float(wc[f].mean()), rest_warm=float(wc[rest].mean()), eye_lead=st(blk.max(), np.percentile(Y[f], 85)))
def notes(n, s):
    o = []; low = s.get('look', 'any') == 'low'; need = 1.6 if low else .8; place = 'the ' + ('left' if n['eye'][0] < .36 else 'right' if n['eye'][0] > .64 else 'middle') + (' top' if n['eye'][1] < .45 else ' bottom' if n['eye'][1] > .75 else ' centre')
    if n['focus_stops'] < need: o.append('STORY NOT LIT: the story point is only %.1f stops above the room, wants %.1f. dim() the fill, then one pool() on it' % (n['focus_stops'], need))
    if not n['eye_on'] and n['eye_lead'] > .35: o.append('EYE GOES ELSEWHERE: the brightest spot is in %s of the picture. Turn that down or move the pool()' % place)
    if n['range_stops'] < (4.0 if low else 3.0): o.append('FLAT: only %.1f stops between light and dark. Less fill, add a rim() from the window or lamp side' % n['range_stops'])
    if s.get('temp') == 'mix' and min(n['warm'], n['cool']) < .08: o.append('ONE COLOUR: warm %d%%, cool %d%% of the picture. Warm on the story, cool rim() or room behind' % (100 * n['warm'], 100 * n['cool']))
    if s.get('temp') == 'warm' and n['focus_warm'] < .05: o.append('TOO COLD for this beat: give the story point WARM or GOLD')
    if s.get('temp') == 'cool' and n['rest_warm'] > .06: o.append('TOO WARM for this beat: the room should be COLD')
    if n['burnt'] > .02: o.append('BURNT OUT: %.0f%% pure white outside the story point' % (100 * n['burnt']))
    return o
def ask(url, img, q, n=90):
    im = Image.open(img).convert('RGB'); im.thumbnail((420, 756)); b = io.BytesIO(); im.save(b, 'JPEG', quality=92); body = dict(temperature=0, max_tokens=n, messages=[dict(role='user', content=[dict(type='image_url', image_url=dict(url='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())), dict(type='text', text=q)])])
    return json.loads(urllib.request.urlopen(urllib.request.Request(url + '/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'}), timeout=900).read())['choices'][0]['message']['content'].strip().replace('\n', ' ')
def main():
    a = sys.argv; arg = lambda k: a[a.index(k) + 1] if k in a else None; base = os.path.dirname(os.path.abspath(a[1])); out = []; bad = 0
    for s in json.load(open(a[1])):
        p = os.path.join(base, s['img']); n = numbers(load(p), s['focus']); o = notes(n, s); bad += bool(o)
        out += ['## %s%s' % (s['name'], '' if o else '  OK'), 'story: %s' % s.get('want', '-'), 'story point %+.1f stops over the room, light-dark range %.1f stops, warm %d%% cool %d%%' % (n['focus_stops'], n['range_stops'], 100 * n['warm'], 100 * n['cool'])] + ['- ' + x for x in o]
        if arg('--vl'):
            out += ['film eye, light type: ' + ask(arg('--vl'), p, 'What is the lighting type of this shot? Choose from: %s. Answer with the option only.' % LT, 24), 'film eye, light condition: ' + ask(arg('--vl'), p, 'What are the lighting conditions of this shot? Choose one or two from: %s. Answer with the options only.' % LC, 24),
                    'film eye, critique: ' + ask(arg('--vl'), p, 'You are a cinematographer. In two short sentences: where does the light come from in this shot, and what does it make the viewer look at first?')]
        out.append(''); 
    t = '\n'.join(out); arg('--out') and open(arg('--out'), 'w').write(t); print(t); print('LIGHT JUDGE: %d stills need work' % bad)
if __name__ == '__main__': main()
