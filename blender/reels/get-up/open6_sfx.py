"""Sound of the reel with the new opening. python open6_sfx.py OUT.wav OLD_MIX.wav [packs]. f(n) = second of new frame n; the song starts on the punch (new frame 48 = its beat 2), so everything of the old mix is 24 frames (.8 s) later.
Before the punch there is no music at all: crowd, dad's breath, his line. After the fall the crowd dies in half a second and only the boy is left."""
import os, sys
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'part1_sfx.py')).read(); A = S.split("peak(s(C + '001-whoosh-fast.wav', .62), .30, .8)")[0].replace('DUR = 21.6', 'DUR = 8.0'); A = A.replace("sys.argv[2] if len(sys.argv) > 2 else '/tmp/packs'", "sys.argv[3] if len(sys.argv) > 3 else '/tmp/packs'"); exec(A)
f = lambda n: n / 30; nrm = lambda x: x / max(1e-4, abs(x).max()); cut = lambda x, a, z: x[int(a * SR):int(z * SR)].copy()
def say(x, t, v, wet, low, sec=1.1): x[:240] *= np.linspace(0, 1, 240)[:, None]; x[-1200:] *= np.linspace(1, 0, 1200)[:, None]; at(room(nrm(x), sec, wet, low), t, v, 'voice')
def blow(t, v, deep, bone):
    for p, r, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, r, lo), t, a * v)
# ---------- the crowd: loud at once, louder while the fist is up, dead after the fall
cr = s(G + 'crowd-1.mp3'); cr = np.tile(cr, (N // len(cr) + 1, 1))[:N]; cr = cr / np.sqrt((cr ** 2).mean()); lvl = np.interp(T, [f(k) for k in (0, 8, 30, 47, 49, 58, 64, 84, 150)], [.9, .55, .7, 1.5, 1.7, 1.2, .35, .08, 0])[:, None]; hall = np.interp(T, [f(56), f(74)], [1, 0])[:, None]; B['dry'] += (cr * hall + fil(cr, 500) * (1 - hall) * 1.2) * .10 * lvl
# ---------- his line sits right on the first picture; the word "son" is over before the fist comes
dw = load(VO + 'raw/dad_watch_me.mp3'); say(cut(dw, .38, 1.60), f(1), 1.0, .10, 8000, .6)
peak(s(F + 'sfx/foley/drop-leather.mp3', .7), f(33), .45); peak(s(C + '001-whoosh-fast.wav', .50), f(46), 1.2)
blow(f(48) + .012, 1.5, .45, .58)
for p, r, v, lo in ((C + '019-hit-low.wav', .62, 1.1, 700), (F + 'drums/acoustic/41.mp3', .45, 1.5, 200), (F + 'sfx/impact/plank-medium-2.mp3', .5, .7, 1500)): peak(s(p, r, lo), f(60), v)      # his face on the canvas
peak(s(F + 'sfx/foley/drop-leather.mp3', .8), f(64), .4)
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .6, 500), f(96), 1.1); peak(s(F + 'sfx/foley/drop-leather.mp3', .7), f(96), .7)      # the glove drops
for n in (68, 80, 95): at(s(G + 'heartbeat-1.mp3', .75, 300)[:int(.42 * SR)], f(n), .9)      # his heart: three beats, then none
b, dd = load(VO + 'boy.wav'), load(VO + 'raw/boy_dad.mp3'); say(cut(dd, .20, 1.02), f(73), .80, .22, 6000); say(cut(b, 0, .62), f(99), 1.0, .22, 7500); say(cut(b, 2.0, 2.75), f(118), 1.05, .28, 7500, 1.6)
fi = s(G + 'campfire-1.mp3'); fi = np.tile(fi, (N // len(fi) + 1, 1))[:N]; B['dry'] += fi / np.sqrt((fi ** 2).mean()) * .16 * np.interp(T, [f(k) for k in (124, 132, 150, 164, 172)], [0, .8, 1, .4, 0])[:, None]; peak(s(C + '001-whoosh-fast.wav', .34, 1800), f(134), .5)
# ---------- the song from the punch, under water once dad is down
kv = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])[:, None]
sg = load('/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3', '-t', '8'); d = int(.8 * SR); x = np.zeros((N, 2), np.float32); x[d:] = sg[:N - d]
mu = kv((f(56), 0), (f(62), 1), (f(126), 1), (f(150), 0)); x = x * (1 - mu) + fil(x, 420) * mu * 1.2
x = x * kv((f(47.4), 0), (f(48), .75), (f(50), .55), (f(62), 1.0), (f(96), .75), (f(130), .8), (f(150), .75), (f(162), .48), (f(200), .44))
o = np.tanh((x + B['dry'] * .83 + B['voice']) * 1.05) * .92
# ---------- the old mix, .8 s later, taken over inside the fire
import wave; w = wave.open(sys.argv[2]); old = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.; assert w.getframerate() == SR and w.getnchannels() == 2
M = np.zeros((len(old) + d, 2)); M[d:] = old; a, z = int(f(156) * SR), int(f(166) * SR); k = np.linspace(0, 1, z - a)[:, None]; M[:a] = o[:a]; M[a:z] = o[a:z] * np.sqrt(1 - k) + M[a:z] * np.sqrt(k)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M, -1, 1) * 32700).astype(np.int16).tobytes()); w.close(); print('%.2f s' % (len(M) / SR), 'peak %.2f' % abs(M).max(), 'rms per .2 s', ' '.join('%.2f' % np.sqrt((M[i:i + 9600] ** 2).mean()) for i in range(0, 7 * SR, 9600)))
