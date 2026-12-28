"""Sound of rough v3. python part5_sfx.py OUT.wav. part4_sfx.py up to the water breaking; then NO BEAT while he coughs and drags himself up: heart, count, a far crowd, a rising wind of the song without its drums.
Anisagi, 28 Dec: the drop may only come when he HITS. It lands on his first rib punch, R 1068 (second 64.02 of the song). The crushing punch 1104 cuts the song dead for 1.2 s; the jaw 1140 brings it back; every hit sits on a beat (12 frames)"""
import os, sys
S4 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'part4_sfx.py')).read(); a = S4.split("ref('ref_56.mp3', 1.22")[0]
def sw_(x, y):
    global a; assert a.count(x) == 1, x; a = a.replace(x, y)
sw_("'DUR = 48.4'", "'DUR = 47.8'"); exec(a)
DROP, HIT, JAW, LAND_, TH = 1068, 1104, 1140, 1188, 1248
for R, v in ((1021, 1.0), (1032, 1.05), (1042, 1.1), (1052, 1.15), (1060, 1.2)): thump(R, .66, v, .6, 260)
ref('ref_56.mp3', 1.22, 1.62, 962, .85, 5000, .3); ref('ref_78.mp3', .18, .80, 986, .95, 6000, .25); ref('ref_78.mp3', 1.12, 1.78, 1019, 1.1, 7000, .25)
peak(s(F + 'sfx/foley/drop-leather.mp3', 1.1, 3000), r(964), .5); peak(s(C + '001-whoosh-fast.wav', .8, 2500), r(973), .4)
for p, k, v, lo in ((F + 'sfx/impact/soft-heavy-2.mp3', .6, 1.0, 1200), (F + 'drums/acoustic/41.mp3', .5, .9, 400), (G + 'splash-5.mp3', 1.1, .45, None)): peak(s(p, k, lo), r(977.5), v)
peak(s(F + 'sfx/foley/drop-leather.mp3', .8, 2500), r(999), .6); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .8, 900), r(1013), .6); peak(s(F + 'sfx/impact/plank-medium-2.mp3', .5, 1500), r(1020), .5)
for R in (1025, 1030): peak(s(F + 'sfx/foley/drop-leather.mp3', .55, 2600), r(R), .8); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .7, 900), r(R), .6)      # he beats his gloves together
crowd = s(G + 'crowd-1.mp3'); crowd = np.tile(crowd, (N // len(crowd) + 1, 1))[:N]; crowd = crowd / np.sqrt((crowd ** 2).mean()); cl = np.interp(T, [r(k) for k in (945, 955, 1012, 1021, 1050, 1066, 1069, 1102, 1105, 1138, 1142, 1186, 1192, 1215, 1250, 1300)], [0, .35, .5, .9, .7, .35, 1.3, 1.2, .10, .10, 1.0, .5, 1.8, .9, .22, .10])[:, None]
hall = np.interp(T, [r(945), r(1012), r(1021), r(1060), r(1068), r(1104), r(1105), r(1139), r(1140), r(1197), r(1248)], [0, .1, .6, .25, 1, 1, 0, 0, 1, 1, 0])[:, None]; B['dry'] += (crowd * hall + fil(crowd, 500) * (1 - hall) * 1.2) * .07 * cl * np.interp(T, [r(1385), r(1425)], [1, 0])[:, None]
def blow(R, v, deep, bone):
    peak(s(C + '001-whoosh-fast.wav', .62), r(R) - .10, .6 * v)
    for p, k, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, k, lo), r(R) + .012, a * v)
peak(s(C + '001-whoosh-fast.wav', .36), r(1044), 1.5); blow(1068, 1.25, .50, .68); blow(1080, 1.15, .56, .70)
# the ribs: wind up, the blow, then bones, and nothing but his ears ringing
peak(s(C + '001-whoosh-fast.wav', .45), r(1101), 1.2); blow(HIT, 1.8, .36, .48); peak(s(C + '019-hit-low.wav', .42, 600), r(HIT), 1.2)
for k, (R, q, v) in enumerate(((1105, 1.25, 1.1), (1106.4, 1.6, .9), (1107.6, 1.05, 1.0), (1109.2, 1.9, .7), (1111, 1.45, .5))): peak(s(F + 'sfx/impact/plank-medium-2.mp3', q * 1.5), r(R), v * .9); peak(s(G + 'chop_food-1.mp3', q * 1.3), r(R) + .01, v * .7)      # cracks
tt = np.arange(int(1.25 * SR)) / SR; ring_ = np.sin(2 * np.pi * 3150 * tt) * np.minimum(1, tt / .05) * np.interp(tt, [0, .2, .9, 1.25], [.4, 1, .7, 0]); at(np.stack([ring_, ring_ * .8], 1).astype(np.float32), r(1106), .045); thump(1118, .5, 1.3, .7, 200); thump(1131, .5, 1.3, .6, 200); his(3.0, 3.6, 1120, .5)
peak(s(C + '001-whoosh-fast.wav', .40), r(1136), 1.4); blow(JAW, 1.8, .38, .50); peak(s(C + '019-hit-low.wav', .45, 700), r(JAW), 1.2)
for p, k, v, lo in ((F + 'drums/acoustic/41.mp3', .32, 1.9, 900), (F + 'sfx/impact/plank-medium-2.mp3', .38, 1.3, 1400), (C + '019-hit-low.wav', .42, 1.4, 900), (F + 'sfx/impact/soft-heavy-2.mp3', .45, 1.2, 1200)): peak(s(p, k, lo), r(LAND_), v)
peak(s(F + 'sfx/impact/plank-medium-2.mp3', .55, 1200), r(1198), .6); [peak(s(F + 'sfx/impact/plank-medium-2.mp3', 1.1 + .15 * k, 2200), r(1191 + 5 * k), .30 - .05 * k) for k in range(4)]      # he bounces once, the ropes rattle
for R, v in ((1181, .35), (1191, .4), (1202, .45), (1210, .5), (1218, .55), (1225, .6)): peak(s(F + 'sfx/impact/soft-heavy-2.mp3', 1.35, 1800), r(R), v)
peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .62, 900), r(1221), .85); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .85, 1100), r(1237), .6); peak(s(F + 'sfx/foley/drop-leather.mp3', .8, 2500), r(1240), .35); his(3.0, 3.8, 1208, .4)
# ---------- he breaks (part5's SOBS: TH + 10 + 0, 34, 66, 98, 128)
cry = nrm(load(A_ + 'son_cry_came_back.mp3')); fd = np.linspace(1, 0, 1500)[:, None]
def sob_(a, z, R, v): x = cry[int(a * SR):int(z * SR)].copy(); x[-1500:] *= fd; at(room(x, 1.0, .14, 5000), r(R), v, 'voice')
sob_(1.0, 1.78, 1254, 2.1); sob_(0, 3.1, 1262, 1.15); sob_(1.0, 1.78, 1352, 1.3); sob_(1.0, 1.78, 1382, 1.0)
dad = nrm(load(A_ + 'dad_you_did_it.mp3')); at(room(fil(dad, 3600), 2.6, .55, 2600), r(1342), .95, 'voice')
for R, v in ((1252, .55), (1278, .5), (1304, .48), (1332, .45), (1362, .42), (1392, .38), (1414, .32)): thump(R, .82, v, .45)
fi = load(G + 'campfire-1.mp3'); fi = np.tile(fi, (N // len(fi) + 1, 1))[:N]; B['dry'] += fil(fi, 250, 'high') / np.sqrt((fi ** 2).mean()) * .085 * np.interp(T, [r(1306), r(1324), r(1342), r(1370), r(1384), r(1408), r(1428)], [0, .5, .12, .12, 1, .8, 0])[:, None]; peak(s(C + '001-whoosh-fast.wav', .30, 1500), r(1384), .45)
# ---------- the song
m0, m1 = mix.split("d2 = load("); m1 = m1.split("\n", 1)[1]; exec(m0)
i0 = int((r(DROP) - .02) * SR); d2 = load(SG, '-ss', '%.4f' % (64.02 - .02), '-t', '14'); y = np.zeros((N, 2), np.float32); y[i0:i0 + len(d2)] = d2[:N - i0]
m1a, m1b = m1.split("m2 = kv("); exec(m1a)
# under the struggle: only the air of the song (no lows, no drums: far room, smeared), swelling, and gone a breath before the blow
pre = load(SG, '-ss', '%.4f' % (64.02 - (DROP - 944) / 30), '-t', '%.4f' % ((DROP - 944) / 30)); pre = fil(fil(pre, 900, 'high'), 5200); pre = room(pre, 2.4, 1., 4200)[:len(pre)]; pre = pre / (np.sqrt((pre ** 2).mean()) + 1e-6); z_ = np.zeros((N, 2), np.float32); j0 = int(r(944) * SR); z_[j0:j0 + len(pre)] = pre[:N - j0]
ns = np.random.default_rng(4).standard_normal((N, 2)).astype(np.float32); ns = fil(fil(ns, 300, 'high'), 1800); ns /= np.sqrt((ns ** 2).mean()); z_ = z_ * .055 * kv((r(944), 0), (r(975), .5), (r(1030), .9), (r(1062), 1.5), (r(1065.5), 0)) + ns * .05 * kv((r(1020), 0), (r(1062), 1), (r(1065.5), 0)) ** 2
m2 = kv((r(HIT), 0), (r(HIT + 1), 1), (r(JAW - .5), 1), (r(JAW), 0), (r(1180), 0), (r(1190), .8), (r(1212), 1), (r(1370), 1), (r(1392), .55)); y = y * (1 - m2) + fil(y, 420) * m2 * 1.2
y = y * kv((r(DROP - 1), .74), (r(1079), .74), (r(1080), .50), (r(1086), .72), (r(HIT - 1), .74), (r(HIT + .6), .0), (r(JAW - .6), 0), (r(JAW), .74), (r(1180), .66), (r(1190), .35), (r(1222), .26), (r(1252), .17), (r(1334), .15), (r(1370), .20), (r(1388), .34), (r(1408), .30), (r(1432), 0)) + z_
exec("o = x + y" + m1b.split("o = x + y", 1)[1])
