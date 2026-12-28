"""Sound of the whole reel, 0:00-0:43.8. python part3_sfx.py OUT.wav [packs folder]. Takes everything part2_sfx.py does up to the water; r(R) = second of reel frame R (part3.py numbers).
Shape: the song goes under water, his heart gets slower, the screams get clearer, NOTHING for .8 s, her real voice, and the second drop of the song exactly when he breaks the surface"""
import sys, os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'part2_sfx.py')).read().split("x = load('/mnt")[0]
def sw(a, b):
    global S; assert S.count(a) == 1, a; S = S.replace(a, b)
sw('DUR = 21.6', 'DUR = 43.8'); sw('F_ = lambda f: 12.8 + f / 30', 'F_ = lambda f: 12.8 + (f + 24 * (f >= 170)) / 30')      # the link shot pushed everything after the uppercut back by two beats
exec(S)
r = lambda R: R / 30
A_ = VO + 'raw/'; nrm = lambda x: x / abs(x).max(); H1 = G + 'heartbeat-1.mp3'
def thump(R, rate, v, n=.6, lo=300): at(s(H1, rate, lo)[:int(n * SR)], r(R), v)
# the giant catches himself, turns, winds up
peak(s(F + 'sfx/impact/plank-medium-2.mp3', .55, 1400), r(549), .6); peak(s(C + '019-hit-low.wav', .8, 600), r(549), .6); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .7, 600), r(562), .5); peak(s(C + '001-whoosh-fast.wav', .34), r(572), .7)
# under water
wt = s(G + 'water_flow-1.mp3', .5, 500); wt = np.tile(wt, (N // len(wt) + 1, 1))[:N]; B['dry'] += wt / np.sqrt((wt ** 2).mean()) * .05 * np.interp(T, [r(620), r(640), r(850), r(864)], [0, 1, .7, 0])[:, None]
for R, k, v in ((664, .60, 1.2), (686, .58, 1.2), (710, .55, 1.25), (762, .54, 1.0), (790, .52, 1.0), (820, .50, 1.1), (850, .47, 1.2)): thump(R, k, v, .7, 240)
def ref(p, a, z, R, v, lo, wet):
    x = load(A_ + p)[int(a * SR):int(z * SR)]; x[-900:] *= np.linspace(1, 0, 900)[:, None]; at(room(nrm(fil(x, lo)), 1.8, wet, lo), r(R), v, 'voice')
ref('ref.mp3', .18, .80, 676, .42, 900, .55); ref('ref.mp3', 1.40, 2.10, 706, .36, 750, .6)
# into dad's head: the same hit once more, as a dream
for p, k, v in ((F + 'sfx/impact/punch-heavy-2.mp3', .5, .9), (F + 'drums/acoustic/41.mp3', .45, 1.1)): peak(s(p, k, 700), r(738), v)
peak(s(C + '001-whoosh-fast.wav', .30, 1200), r(732), .8); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .5, 500), r(754), .9)
def scream(x, a, z, R, v, lo, wet):
    x = x[int(a * SR):int(z * SR)].copy(); x[-900:] *= np.linspace(1, 0, 900)[:, None]; y = fil(x, 200, 'high'); y = fil(y, lo) if lo else y; at(room(nrm(y), 1.7, wet, 3000), r(R), v, 'voice')
scream(dd, .20, 1.02, 756, .70, 1300, .55); scream(m, 0, .62, 780, .72, 1900, .5); scream(b, 0, .68, 782, .55, 1700, .5)
scream(b, 1.0, 1.55, 804, .70, 4200, .42); scream(m, .90, 1.48, 805, .72, 4200, .42); scream(m, 1.70, 2.36, 828, 1.0, 9000, .30); scream(b, 2.0, 2.75, 829, .28, 1500, .6)
# 864-887 nothing at all. Then she is there
real = load(VO + 'mom_real_1.wav'); real = np.concatenate([real[int(.06 * SR):]]); at(nrm(real), r(888), 1.35, 'voice')
peak(s(F + 'sfx/impact/plank-medium-2.mp3', .6, 1500), r(889), .7); peak(s(F + 'sfx/impact/plank-medium-2.mp3', .66, 1500), r(906), .5)
ref('ref_78.mp3', .18, .80, 912, .30, 1200, .5)
for p, k, v in ((F + 'sfx/impact/soft-heavy-2.mp3', .55, 1.0), (F + 'sfx/foley/drop-leather.mp3', .6, .9), (F + 'drums/acoustic/41.mp3', .42, 1.2)): peak(s(p, k, 900), r(930), v)
for p, k, v in ((G + 'splash-1.mp3', .55, 1.1), (G + 'splash-5.mp3', .45, 1.0), (F + 'drums/acoustic/41.mp3', .42, 1.3)): peak(s(p, k), r(943), v)
ref('ref_78.mp3', 1.12, 1.78, 956, .95, 6000, .25)
crowd = s(G + 'crowd-1.mp3'); crowd = np.tile(crowd, (N // len(crowd) + 1, 1))[:N]; crowd = crowd / np.sqrt((crowd ** 2).mean()); B['dry'] += crowd * .07 * np.interp(T, [r(945), r(960), r(1040), r(1046), r(1112), r(1120), r(1150), r(1180)], [0, 1, 1, .3, .4, 1.6, .5, 0])[:, None]
def blow(R, v, deep, bone):
    peak(s(C + '001-whoosh-fast.wav', .62), r(R) - .10, .6 * v)
    for p, k, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, k, lo), r(R) + .012, a * v)
peak(s(C + '001-whoosh-fast.wav', .36), r(984), 1.4); blow(1008, 1.05, .58, .74); blow(1020, 1.15, .56, .70); blow(1044, 1.6, .40, .52); peak(s(C + '019-hit-low.wav', .5, 700), r(1044), 1.0)
for p, k, v in ((F + 'drums/acoustic/41.mp3', .38, 1.5), (F + 'sfx/impact/plank-medium-2.mp3', .42, .9), (C + '019-hit-low.wav', .5, 1.0)): peak(s(p, k, 900), r(1116), v)
# quiet: cloth, his line, leather in her hands
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .9, 900), r(1134), .55); peak(s(F + 'sfx/foley/drop-leather.mp3', .8, 2500), r(1218), .40)
v_ = nrm(load(VO + 'son_i_came_back.wav')); at(room(v_[int(.80 * SR):], 1.1, .14, 4000), r(1214), .95, 'voice')
for R in (1150, 1176, 1202, 1254, 1282): thump(R, .85, .45, .42)
SG = '/mnt/project-files/reels/get-up/song/caramel_jester_umbrella.mp3'; kv = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])[:, None]
x = load(SG, '-t', '30')[:int(29.0 * SR)]; x = np.concatenate([x, np.zeros((N - len(x), 2), np.float32)])
d2 = load(SG, '-ss', '%.4f' % (64.02 - .30), '-t', '13'); i0 = int((r(936) - .30) * SR); y = np.zeros((N, 2), np.float32); y[i0:i0 + len(d2)] = d2[:N - i0]      # second drop = beat 160
mu = kv((1.95, 0), (2.02, 1), (3.7, 1), (4.2, 0), (5.55, 0), (5.7, 1), (7.1, 1), (7.25, 0), (11.6, 0), (12.05, 1), (12.70, 1), (12.79, 0), (r(600), 0), (r(624), .85), (r(627), 1)); x = x * (1 - mu) + fil(x, 400) * mu * 1.2
G1 = [(0, 1.5), (.36, 1.5), (.42, .5), (.9, 1.4), (2, 1.3), (2.1, .8), (3.8, .8), (4.4, .9), (4.6, .6), (5.5, .55), (5.7, .22), (7.1, .22), (7.22, .7), (7.6, .85), (10.4, .95), (10.55, .45), (11.3, .45), (11.7, .60), (12.1, .22), (12.75, .16), (12.79, .16)]
G2 = [(384, .75), (390, 1.0), (419, 1.0), (420, .55), (428, 1.0), (479, 1.0), (480, .6), (488, 1.0), (515, 1.0), (516, .55), (524, 1.0), (560, 1.0), (580, .6), (598, .12), (600, .45), (612, .8), (626, .75), (672, .7), (730, .45), (756, .30), (840, .26), (862, 0), (900, 0)]
x = x * kv(*([(a, b * .8) for a, b in G1] + [(r(a), b * .62) for a, b in G2]))
m2 = kv((r(1044), 0), (r(1047), .9), (r(1100), .75), (r(1116), .3), (r(1134), 1)); y = y * (1 - m2) + fil(y, 420) * m2 * 1.2
y = y * kv((r(927), 0), (r(935.5), .15), (r(936), .66), (r(955), .66), (r(957), .42), (r(970), .62), (r(1007), .62), (r(1008), .40), (r(1013), .6), (r(1019), .6), (r(1020), .38), (r(1026), .6), (r(1043), .62), (r(1044), .22), (r(1060), .5), (r(1115), .55), (r(1118), .35), (r(1150), .26), (r(1212), .16), (r(1246), .16), (r(1260), .34), (r(1296), .34), (r(1313), 0))
o = x + y + B['dry'] * .83 + B['voice']; q = kv((r(862), 1), (r(866), 0), (r(887.3), 0), (r(887.8), 1)); o = np.tanh(o * q * 1.05) * .92; o[-900:] *= np.linspace(1, 0, 900)[:, None]
import wave; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32000).astype(np.int16).tobytes()); w.close(); print('peak %.2f' % abs(o).max()); L = [np.sqrt((o[i:i + 19200] ** 2).mean()) for i in range(0, N, 19200)]
for i in range(0, len(L), 10): print('%5.1f s' % (i * .4), ' '.join('%.2f' % v for v in L[i:i + 10]))
