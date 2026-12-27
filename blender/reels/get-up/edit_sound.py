"""Sound of GET UP!: song option + voices + recorded CC0 hits, no sound made by code.
    python3 edit_sound.py <song.json from edit_song.py> <reels folder> <packs folder> <out.wav>
Packs (registry.npmjs.org, CC0): game-sound-effects 0.2.6, @nice2dev/assets-audio 1.1.0, media-cut-workbench-sounds-sfx 0.1.0, unpacked to
<packs>/game-sound-effects, <packs>/_nice2dev_assets-audio, <packs>/media-cut-workbench-sounds-sfx. Songs and voices stay out of the repo."""
import subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
from edit_map import *
SR = 48000; N = int(DUR * SR); R = np.arange(N) / SR; rn = np.random.default_rng(7)
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
lp = lambda x, f: sosfilt(butter(3, f, fs=SR, output='sos'), x, axis=0).astype(np.float32)
hp = lambda x, f: sosfilt(butter(3, f, 'high', fs=SR, output='sos'), x, axis=0).astype(np.float32)
rms = lambda x: float(np.sqrt((x ** 2).mean()) + 1e-9)
db = lambda v: 10 ** (v / 20)
def song_track(s):
    x = load(s['file']); b = s['beat']; o = np.zeros((N, 2), np.float32)
    def put(src, a, z, level, fi=.01, fo=.05, low=None, grow=0.):
        i, m = int(src * SR), int((z - a) * SR); y = x[max(0, i):max(0, i) + m].copy()
        if low: y = lp(y, low)
        q = np.arange(len(y)) / SR; y *= db(level) / rms(y); y *= (np.minimum(1, q / fi) * np.minimum(1, np.maximum(0, (len(y) / SR - q) / fo)) * db(grow * (q / max(q[-1], 1e-6) - 1)))[:, None]; j = int(a * SR); o[j:j + len(y)] += y
    B0 = 9.5
    first = s['build'] - (STOP - B0)                                  # the build-up ends exactly at the stop
    put(s['soft'], 0, B0 + .02, -24, .05, .04)
    put(first, B0, STOP, -14, .02, .04, grow=7)
    put(s['d1'], D1, HUSH, -13.5, .002, .03)
    put(s['d1'] + 4 * b * round((BACK - D1) / (4 * b)), BACK, SILENT, -12.5, .002, .03)      # comes back on a first beat
    put(s['soft'], 26.0, 30.0, -36, 1.0, .5, low=700)                 # far away, under the echo
    put(s['d2'], D2, OUT, -11, .002, .03)
    put(s['end'], 38.8, DUR, -25, .8, 1.2)
    return o
def main(name, reels, packs, out):
    S = song(name)
    G = packs + '/game-sound-effects/package/public/sounds/'; F = packs + '/_nice2dev_assets-audio/package/files/'
    A = {'og': G + 'opengameart/', 'fo': F + 'sfx/foley/', 'im': F + 'sfx/impact/', 'dr': F + 'drums/acoustic/', 'st': F + 'sfx/footsteps/', 'cu': packs + '/media-cut-workbench-sounds-sfx/package/audio/'}; mem = {}
    def s(n, rate=1., a=0., z=None, low=None, high=None, fo=.03):
        if n not in mem: k, f = n.split(':'); y = load(A[k] + f + ('.wav' if k == 'cu' else '.mp3')); mem[n] = y / max(1e-4, abs(y).max())
        x = mem[n][int(a * SR):None if z is None else int(z * SR)]
        if rate != 1: q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], -1)
        x = x.astype(np.float32).copy(); x = lp(x, low) if low else x; x = hp(x, high) if high else x; m = min(len(x), int(fo * SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]; return x / max(1e-4, abs(x).max())
    fx, room, voice = (np.zeros((N, 2), np.float32) for _ in range(3)); dk = np.ones(N, np.float32)
    def at(x, t, v=1., p=0., bus=None):
        bus = fx if bus is None else bus; i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; bus[i:i + len(x)] += x * np.array([min(1, 1 - p), min(1, 1 + p)], np.float32) * v
    def peak(x, t, v=1., p=0.): at(x, t - np.argmax(abs(x).max(1)) / SR, v, p)      # the loudest moment of the recording on the contact
    def duck(t, v): i = int(t * SR); dk[i:] = np.minimum(dk[i:], 1 - min(.92, v * 1.35) * np.exp(-((R[i:] - t) / .14) ** 2))
    pick = lambda n, k: '%s-%d' % (n, 1 + int(rn.integers(k)))
    weight = lambda t, v: (peak(s('dr:41', .72, low=260), t, v), peak(s('dr:36', .8, low=300), t, v * .8))
    flesh = lambda t, v, p, r=.85: (peak(s('og:chop_food-1', r - .05), t, v, p), peak(s(pick('im:punch-heavy', 5), r), t, v * .9, p), at(s('og:chop_food-3', r - .15), t + .03, v * .5, p))
    leather = lambda t, v, p, r=.8: (peak(s('fo:drop-leather', r), t, v, p), peak(s(pick('im:soft-heavy', 5), r + .05), t, v * .7, p))
    air = lambda t, v, p, r=1.: peak(s('cu:%s' % ('001-whoosh-fast', '002-whoosh-fast', '003-whoosh-fast')[int(rn.integers(3))], r), t - .09, v, p)
    floor = lambda t, v, p: (peak(s('cu:019-hit-low', .8, low=1200), t, v, p), peak(s(pick('im:plank-medium', 5), .6, low=2500), t, v * .5, p), weight(t, v * .8))
    smack = lambda t, v, p: peak(s(pick('im:punch-medium', 5), .8, high=900), t, v, p)      # the glove's own dry smack, what a phone speaker can play
    def hit(k, t, v, p):
        if k not in ('grab', 'step', 'miss'): smack(t, {'arms': .9, 'knee': .5, 'fall': .5}.get(k, .75) * v, p)
        if k == 'punch': air(t, .4 * v, p); flesh(t, 1.0 * v, p); leather(t, .7 * v, p); weight(t, .5 * v); duck(t, .5)
        if k == 'killer': air(t, .8 * v, p, .8); flesh(t, 1.3 * v, p, .75); leather(t, 1.0 * v, p, .65); weight(t, 1.2 * v); duck(t, .8)
        if k == 'body': air(t, .3 * v, p); flesh(t, .9 * v, p, .72); leather(t, 1.0 * v, p, .65); weight(t, .9 * v); at(s('og:breath-3', .85, .1, .55, high=250), t + .06, .35 * v, p); duck(t, .6)
        if k == 'elbow': flesh(t, 1.0 * v, p, 1.0); peak(s('og:wood_chop-4', .75, low=3000), t, .5 * v, p); weight(t, .6 * v); duck(t, .6)
        if k == 'arms': leather(t, 1.0 * v, p, .85); flesh(t, .45 * v, p); weight(t, .35 * v); duck(t, .4)
        if k == 'sack': air(t, .3 * v, p); leather(t, 1.1 * v, p, .7); peak(s(pick('im:punch-heavy', 5), .7), t, .8 * v, p); weight(t, .6 * v); at(s(pick('og:chain', 4), .9, 0, .5), t + .05, .22 * v, p); duck(t, .4)
        if k in ('fall', 'knee'): floor(t, 1.2 * v, p); at(s(pick('fo:cloth', 4), .8), t - .10, .35 * v, p); leather(t + .10, .45 * v, p); duck(t, .7)
        if k == 'grab': at(s(pick('fo:cloth', 4), .9), t, .7 * v, p); at(s('fo:handle-small-leather', .8), t, .5 * v, p)
        if k == 'step': peak(s('cu:020-hit-low', .85, low=900), t, .6 * v, p); at(s('st:wood-2', .8), t, .4 * v, p)
        if k == 'miss': air(t + .05, 1.0 * v, p, .75); at(s('fo:cloth-2', .8), t, .4 * v, p)
    for t, k, v, p in HITS: hit(k, snap(t, S), v, p)
    # small real sounds of the things on screen
    at(s('fo:handle-small-leather', .8), .0, .28); at(s('fo:cloth-belt', .9), .62, .35); at(s('im:bell-heavy-1', 1.), 1.0, .22, 0)
    for q in range(6): at(s('st:concrete-%d' % (1 + q % 5), .85), 5.15 + q * .34, .16, (-.2, .2)[q % 2])
    peak(s('fo:book-close', .7), 7.3, .7); at(s('og:unlock-1', .9), 7.75, .25); peak(s('fo:book-close', .55), 8.75, 1.2); weight(8.75, .5)
    at(s('fo:cloth-3', .8), 27.9, .10); at(s('fo:handle-small-leather', .7), 31.45, .6)
    peak(s('st:wood-3', .7), 38.05, .4); at(s('fo:handle-small-leather', .85), 39.2, .4); at(s('fo:cloth-1', .8), 40.45, .35)
    at(s('og:breath-1', .9, high=250), 23.6, .28); at(s('og:breath-3', .8, high=250), 29.9, .25)
    def bed(n, a, z, v, fi, fo, **k):
        x = s(n, **k); c = int(.4 * SR); w = np.linspace(0, 1, c)[:, None] ** .5; m = int((z - a) * SR); o = np.zeros((m + len(x), 2), np.float32); i = 0
        while i < m: y = x.copy(); y[:c] *= w if i else 1; y[-c:] *= w[::-1]; o[i:i + len(y)] += y; i += len(x) - c
        q = np.arange(m) / SR; at(o[:m] * np.minimum(1, np.minimum(q / fi, (m / SR - q) / fo))[:, None], a, v, 0, room)
    bed('og:crowd-1', 0, 2.38, .20, .05, .10); bed('og:crowd-1', 2.38, 5.6, .06, .05, .8, low=900); bed('og:rain-1', 5.2, 7.0, .05, .6, .3); bed('og:rain-1', 12.2, 13.6, .10, .02, .08)
    bed('og:crowd-1', 13.7, HUSH, .24, .02, .02, rate=.9); bed('og:crowd-1', BACK, SILENT, .34, .02, .02, rate=1.05)
    bed('og:crowd-1', 23.1, 30.05, .10, .8, .05, rate=.75, low=500)                                       # the hall far away, like under water
    bed('og:crowd-1', 30.05, D2, .13, .02, .02); bed('og:crowd-1', D2, OUT - .9, .30, .1, .1)
    for r, v, p in ((.92, .55, 0), (1.07, .45, .1)): bed('og:crowd-1', 38.0, 41.6, v, .08, 3.0, rate=r)     # the hall explodes, then steps back for the two of them
    bed('og:applause-1', 38.0, 41.4, .30, .1, 2.8); bed('og:crowd-1', 40.5, DUR, .05, .8, 1., rate=.8, low=900)
    mus = song_track(S); step = np.zeros(N, np.float32)
    for f, t, a, z, fo, v, back in VOICES:
        x = load('%s/boxing-mom/audio/%s.wav' % (reels, f)); x = (x / abs(x).max())[int(a * SR):int(z * SR)].copy(); m = int(fo * SR); x[-m:] *= np.linspace(1, 0, m)[:, None]; at(x, t, v, 0, voice)
        if back: step = np.maximum(step, np.interp(R, [t - .1, t, t + len(x) / SR * .8, t + len(x) / SR], [0, 1, 1, 0]).astype(np.float32))
    for a, z in ((HUSH, BACK), (SILENT, 22.98), (OUT, 37.98)):                                                # these seconds are really empty
        w = np.interp(R, [a, a + .04, z - .01, z], [1, 0, 0, 1]).astype(np.float32)[:, None]; fx *= w; room *= w
    q = (dk * (1 - .55 * step))[:, None]; mus *= q; room *= dk[:, None]; room *= (1 - .5 * step)[:, None]; fx *= 1.15
    mix = np.tanh((mus + fx + room + voice * .8) * 1.05) * .95
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out], input=mix.astype(np.float32).tobytes(), check=True)
    mid = lambda x: hp(lp(x, 4000), 1000); e = lambda x, a, z: 20 * np.log10(rms(x[int(a * SR):int(z * SR)])); ms, mf, mv = mid(mus + room), mid(fx), mid(voice * .8)
    print(' hits over the song at 1-4 kHz:', '  '.join('%s %.2fs %+.0f' % (k, snap(t, S), e(mf, snap(t, S), snap(t, S) + .1) - e(ms, snap(t, S), snap(t, S) + .1)) for t, k, *_ in HITS))
    print(' voices over the rest:', '  '.join('%s %+.0f' % (f, max(e(mv, t + q, t + q + .2) - e(ms + mf, t + q, t + q + .2) for q in (.1, .3, .5, .9, 1.1) if t + q + .2 < DUR)) for f, t, *_ in VOICES))
    print(' level dB:', '  '.join('%g-%g: %.0f' % (a, z, e(mix, a, z)) for a, z in ((0, 1), (1, 3), (3, 5), (5, 9.5), (9.5, 12.2), (12.25, 13.6), (13.7, 18.8), (18.9, 19.9), (20, 22), (22.1, 22.9), (23.1, 26), (26, 30), (30.2, 31.4), (31.5, 37.5), (37.6, 37.9), (38, 39), (39, 43))))
if __name__ == '__main__': main(*sys.argv[1:5])
