"""Sound of the reel with the new opening. python open9_sfx.py OUT.wav OLD_MIX.wav [packs]. f(n) = second of new frame n; the song starts on the punch (frame 48 of open6 = its beat 2), so everything of the old mix is 24 + E frames later.
open9.py (slow motion): the glove lands on picture 80 and cuts the dull song dead; for 2.2 s only a deep boom, his heart, a ringing ear and the hall far away; he hits the canvas on picture 146 = the song's beat 3 and there the song itself comes in. Everything from the landing on is E = 86 frames later than in open6. No line at the start."""
import os, sys
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'part1_sfx.py')).read(); A = S.split("peak(s(C + '001-whoosh-fast.wav', .62), .30, .8)")[0].replace('DUR = 21.6', 'DUR = 10.0'); A = A.replace("sys.argv[2] if len(sys.argv) > 2 else '/tmp/packs'", "sys.argv[3] if len(sys.argv) > 3 else '/tmp/packs'"); exec(A)
E = 86; f = lambda n: n / 30 + E / 30; g_ = lambda n: n / 30; nrm = lambda x: x / max(1e-4, abs(x).max()); cut = lambda x, a, z: x[int(a * SR):int(z * SR)].copy()
def say(x, t, v, wet, low, sec=1.1): x[:240] *= np.linspace(0, 1, 240)[:, None]; x[-1200:] *= np.linspace(1, 0, 1200)[:, None]; at(room(nrm(x), sec, wet, low), t, v, 'voice')
def blow(t, v, deep, bone):
    for p, r, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, r, lo), t, a * v)
# ---------- the crowd: rises with every blow, explodes at the big one, holds its breath, dead after the fall
cr = s(G + 'crowd-1.mp3'); cr = np.tile(cr, (N // len(cr) + 1, 1))[:N]; cr = cr / np.sqrt((cr ** 2).mean()); k_ = [(0, 1.7), (5, .8), (20, .6), (34, .6), (42, 1.0), (45, 2.1), (58, 1.9), (66, .9), (73, 1.2), (79, 1.9), (81, .9), (84, .55), (144, .45), (147, .7), (156, .35), (175, .08), (236, 0)]; lvl = np.interp(T, [g_(a) for a, _ in k_], [b for _, b in k_])[:, None]; hall = np.interp(T, [g_(80), g_(83)], [1, 0])[:, None]; B['dry'] += (cr * hall + fil(cr, 500) * (1 - hall) * 1.2) * .10 * lvl
blow(g_(0) + .03, 1.0, .50, .66)      # the first picture is a hit
peak(s(C + '019-hit-low.wav', .8, 900), g_(10), .8); peak(s(F + 'sfx/impact/plank-medium-2.mp3', .6, 1800), g_(10), .5)      # his back in the ropes
peak(s(C + '001-whoosh-fast.wav', .55), g_(18), .5)      # and off them again
for n, v, deep, bone in ((31, .85, .52, .74), (43, 1.30, .48, .62)): peak(s(C + '001-whoosh-fast.wav', .62), g_(n) - .08, .7 * v); blow(g_(n) + .012, v, deep, bone)      # ribs, the big one
peak(s(C + '001-whoosh-fast.wav', .50), g_(29) - .02, .9)      # the giant's hook goes over his head
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .55, 400), g_(52), .7); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .5, 400), g_(69), .6)      # the giant's steps
peak(s(C + '001-whoosh-fast.wav', .46), g_(76), 1.3)
hit = g_(80); blow(hit + .012, 1.2, .38, .48)      # deeper and slower than every blow before
for p, r, v in ((G + 'chop_food-1.mp3', .55, 2.2), (F + 'sfx/impact/punch-heavy-2.mp3', .85, 1.8), (F + 'sfx/impact/plank-medium-2.mp3', .45, 1.6)): peak(s(p, r), hit + .012, v)      # the crack, for small phone speakers
for p, r, v, lo in ((F + 'drums/acoustic/41.mp3', .26, 1.2, 160), (C + '019-hit-low.wav', .36, .9, 420), (F + 'sfx/impact/soft-heavy-2.mp3', .35, .9, 900)): peak(s(p, r, lo), hit + .11, v)      # the boom that hangs in the air
wv = s(C + '001-whoosh-fast.wav', .20, 900); peak(wv, g_(112), .7)      # his head goes
tt = T - hit; ring = np.sin(2 * np.pi * 3150 * T) * .7 + np.sin(2 * np.pi * 3163 * T) * .3; B['dry'] += (ring * np.interp(tt, [0, .10, .45, 1.6, 2.15, 2.2], [0, 0, .11, .085, .03, 0]))[:, None]      # the ringing ear
for n in (92, 114, 134): at(s(G + 'heartbeat-1.mp3', .62, 900)[:int(.6 * SR)], g_(n), 2.6)
peak(s(C + '001-whoosh-fast.wav', .34, 1400), g_(143), 1.0)      # he drops
for p, r, v, lo in ((C + '019-hit-low.wav', .62, 1.1, 700), (F + 'drums/acoustic/41.mp3', .38, 1.2, 220), (F + 'sfx/impact/plank-medium-2.mp3', .5, 1.2, 1500), (F + 'sfx/impact/punch-heavy-2.mp3', .7, 3.0, 5000), (G + 'chop_food-1.mp3', .6, 2.4, 6000)): peak(s(p, r, lo), f(60), v)      # his face on the canvas
peak(s(F + 'sfx/foley/drop-leather.mp3', .8), f(64), .4)
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .6, 500), f(96), 1.1); peak(s(F + 'sfx/foley/drop-leather.mp3', .7), f(96), .7)      # the glove drops
for n in (68, 80, 95): at(s(G + 'heartbeat-1.mp3', .75, 300)[:int(.42 * SR)], f(n), .9)      # his heart: three beats, then none
b, dd = load(VO + 'boy.wav'), load(VO + 'raw/boy_dad.mp3'); say(cut(dd, .20, 1.02), f(73), .80, .22, 6000); say(cut(b, 0, .62), f(99), 1.0, .22, 7500); say(cut(b, 2.0, 2.75), f(118), 1.05, .28, 7500, 1.6)
fi = s(G + 'campfire-1.mp3'); fi = np.tile(fi, (N // len(fi) + 1, 1))[:N]; B['dry'] += fi / np.sqrt((fi ** 2).mean()) * .16 * np.interp(T, [f(k) for k in (124, 132, 150, 164, 172)], [0, .8, 1, .4, 0])[:, None]; peak(s(C + '001-whoosh-fast.wav', .34, 1800), f(134), .5)
# ---------- the song from the punch, under water once dad is down
kv = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])[:, None]
sg = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-t', '9'); d = int(round((24 + E) / 30 * SR)); x = np.zeros((N, 2), np.float32); x[d:] = sg[:N - d]; kt = g_(80); pre = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-ss', '%.4f' % (16.02 - kt), '-t', '%.4f' % kt); pre = fil(fil(pre, 1700), 130, 'high'); pt = np.arange(len(pre)) / SR; pre *= np.interp(pt, [0, 1.4, kt], [.55, .66, .90])[:, None]; pre[-240:] *= np.linspace(1, 0, 240)[:, None]      # 16.02 = a beat of the song: the cut falls on the beat
mu = kv((f(66), 0), (f(74), 1), (f(126), 1), (f(150), 0)); x = x * (1 - mu) + fil(x, 900) * mu * 1.2
x = x * kv((f(59.7), 0), (f(60), 1.), (f(66), 1.), (f(74), 1.25), (f(96), 1.0), (f(130), .8), (f(150), .75), (f(162), .48), (f(200), .44))
x[:len(pre)] += pre
o = np.tanh((x + B['dry'] * .83 + B['voice']) * 1.05) * .92
# ---------- the old mix, .8 s later, taken over inside the fire
import wave; w = wave.open(sys.argv[2]); old = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.; assert w.getframerate() == SR and w.getnchannels() == 2
M = np.zeros((len(old) + d, 2)); M[d:] = old; a, z = int(f(156) * SR), int(f(166) * SR); k = np.linspace(0, 1, z - a)[:, None]; M[:a] = o[:a]; M[a:z] = o[a:z] * np.sqrt(1 - k) + M[a:z] * np.sqrt(k)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M, -1, 1) * 32700).astype(np.int16).tobytes()); w.close(); print('%.2f s' % (len(M) / SR), 'peak %.2f' % abs(M).max(), 'rms per .2 s', ' '.join('%.2f' % np.sqrt((M[i:i + 9600] ** 2).mean()) for i in range(0, 9 * SR, 9600)))
