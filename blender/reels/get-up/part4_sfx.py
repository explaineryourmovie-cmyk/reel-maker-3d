"""Sound of rough v2, 0:00-0:48.4. python part4_sfx.py OUT.wav [packs folder]. Everything of part3_sfx.py up to the water breaking (R 942); r(R) = second of reel frame R (part4.py numbers).
Shape: he bursts out and the song is still under water; the referee counts, he slips, the song opens up under his feet and drops when he STANDS (R 1020 = second 64.02 of the song). The win gets quiet, he cries, dad's voice from far away, embers"""
import os, sys
S3 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'part3_sfx.py')).read(); a, b = S3.split("ref('ref_78.mp3', 1.12, 1.78, 956"); mix = "SG = '/mnt" + b.split("SG = '/mnt")[1]
for x, y in (("sw('DUR = 21.6', 'DUR = 43.8')", "sw('DUR = 21.6', 'DUR = 48.4')"), ("ref('ref_78.mp3', .18, .80, 912", "ref('ref_56.mp3', .15, .55, 912")): assert a.count(x) == 1, x; a = a.replace(x, y)
exec(a)
# ---------- 942-1020 he comes back to life
gasp = load(A_ + 'son_gasp.mp3')
def his(a, z, R, v, lo=9000, wet=.12): x = gasp[int(a * SR):int(z * SR)].copy(); x[-700:] *= np.linspace(1, 0, 700)[:, None]; at(room(nrm(x), .9, wet, lo), r(R), v, 'voice')
his(0, .45, 943, .95); his(.68, 1.42, 950, .75); his(1.95, 2.55, 956, .62); his(3.0, 3.8, 966, .45); his(.68, 1.3, 982, .45); his(3.0, 3.7, 992, .5); his(4.65, 5.5, 1000, .95, 9000, .2)
for R, v in ((944, .8), (958, .7), (971, .75), (985, .8), (998, .9), (1009, 1.0)): thump(R, .66, v, .6, 260)
ref('ref_56.mp3', 1.22, 1.62, 962, .80, 5000, .3); ref('ref_78.mp3', .18, .80, 986, .9, 6000, .25); ref('ref_78.mp3', 1.12, 1.78, 1019, 1.0, 7000, .25)
peak(s(F + 'sfx/foley/drop-leather.mp3', 1.1, 3000), r(964), .5); peak(s(C + '001-whoosh-fast.wav', .8, 2500), r(973), .4)
for p, k, v, lo in ((F + 'sfx/impact/soft-heavy-2.mp3', .6, 1.0, 1200), (F + 'drums/acoustic/41.mp3', .5, .9, 400), (G + 'splash-5.mp3', 1.1, .45, None)): peak(s(p, k, lo), r(977.5), v)
peak(s(F + 'sfx/foley/drop-leather.mp3', .8, 2500), r(999), .6); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .8, 900), r(1013), .6)
for p, k, v in ((F + 'drums/acoustic/41.mp3', .42, 1.3), (F + 'sfx/impact/plank-medium-2.mp3', .5, .7)): peak(s(p, k), r(1020), v)
crowd = s(G + 'crowd-1.mp3'); crowd = np.tile(crowd, (N // len(crowd) + 1, 1))[:N]; crowd = crowd / np.sqrt((crowd ** 2).mean()); cl = np.interp(T, [r(945), r(955), r(1012), r(1021), r(1100), r(1106), r(1172), r(1180), r(1205), r(1240), r(1300)], [0, .35, .5, 1.5, 1., .3, .4, 1.6, .8, .22, .10])[:, None]
hall = np.interp(T, [r(945), r(1012), r(1020), r(1185), r(1236)], [0, .1, 1, 1, 0])[:, None]; B['dry'] += (crowd * hall + fil(crowd, 500) * (1 - hall) * 1.2) * .07 * cl * np.interp(T, [r(1400), r(1440)], [1, 0])[:, None]
def blow(R, v, deep, bone):
    peak(s(C + '001-whoosh-fast.wav', .62), r(R) - .10, .6 * v)
    for p, k, a, lo in ((G + 'chop_food-1.mp3', .75, .9, None), (F + 'sfx/impact/punch-heavy-2.mp3', bone, 1.1, None), (F + 'drums/acoustic/41.mp3', deep, 1.3, 240), (F + 'drums/acoustic/36.mp3', .7, .9, 300), (F + 'sfx/foley/drop-leather.mp3', .75, .6, None)): peak(s(p, k, lo), r(R) + .012, a * v)
peak(s(C + '001-whoosh-fast.wav', .36), r(1044), 1.4); blow(1068, 1.05, .58, .74); blow(1080, 1.15, .56, .70); blow(1104, 1.6, .40, .52); peak(s(C + '019-hit-low.wav', .5, 700), r(1104), 1.0)
for p, k, v in ((F + 'drums/acoustic/41.mp3', .38, 1.5), (F + 'sfx/impact/plank-medium-2.mp3', .42, .9), (C + '019-hit-low.wav', .5, 1.0)): peak(s(p, k, 900), r(1176), v)
# ---------- she climbs in, runs; his knees, her knees
for R, v in ((1169, .35), (1179, .4), (1190, .45), (1198, .5), (1206, .55), (1213, .6)): peak(s(F + 'sfx/impact/soft-heavy-2.mp3', 1.35, 1800), r(R), v)
peak(s(F + 'sfx/impact/plank-medium-2.mp3', 1.5, 2500), r(1181), .22); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .62, 900), r(1209), .85); peak(s(F + 'sfx/impact/soft-heavy-2.mp3', .85, 1100), r(1225), .6); peak(s(F + 'sfx/foley/drop-leather.mp3', .8, 2500), r(1228), .35); his(3.0, 3.8, 1196, .4)
# ---------- he breaks
cry = load(A_ + 'son_cry_came_back.mp3'); cry = nrm(cry); fd = np.linspace(1, 0, 1500)[:, None]
def sob_(a, z, R, v): x = cry[int(a * SR):int(z * SR)].copy(); x[-1500:] *= fd; at(room(x, 1.0, .14, 5000), r(R), v, 'voice')
sob_(1.0, 1.78, 1242, 1.7); sob_(1.0, 1.78, 1278, 1.7); sob_(0, 3.1, 1272, 1.05); sob_(1.0, 1.78, 1380, 1.1); sob_(1.0, 1.78, 1410, .8)      # each on one of his sobs (part4.SOBS)
dad = nrm(load(A_ + 'dad_you_did_it.mp3')); at(room(fil(dad, 3400), 2.6, .62, 2400), r(1358), .80, 'voice')
for R, v in ((1240, .55), (1266, .5), (1292, .48), (1320, .45), (1350, .42), (1382, .40), (1416, .36)): thump(R, .82, v, .45)
fi = load(G + 'campfire-1.mp3'); fi = np.tile(fi, (N // len(fi) + 1, 1))[:N]; B['dry'] += fil(fi, 250, 'high') / np.sqrt((fi ** 2).mean()) * .085 * np.interp(T, [r(1312), r(1330), r(1350), r(1382), r(1396), r(1424), r(1446)], [0, .5, .12, .12, 1, .8, 0])[:, None]; peak(s(C + '001-whoosh-fast.wav', .30, 1500), r(1396), .45)
# ---------- the song
m0, m1 = mix.split("d2 = load("); m1 = m1.split("\n", 1)[1]; exec(m0)
i0 = int(r(930) * SR); d2 = load(SG, '-ss', '%.4f' % (64.02 - 3.0), '-t', '18'); y = np.zeros((N, 2), np.float32); y[i0:i0 + len(d2)] = d2[:N - i0]      # its quiet bars before the drop lie under the count
m1a, m1b = m1.split("m2 = kv("); exec(m1a)
op = kv((r(936), 1), (r(985), .95), (r(1012), .35), (r(1019.5), 0)); m2 = kv((r(1104), 0), (r(1107), .9), (r(1160), .75), (r(1176), .3), (r(1200), 1), (r(1386), 1), (r(1410), .55)); lo_ = fil(y, 420); mm = np.maximum(op, m2); y = y * (1 - mm) + lo_ * mm * 1.2
y = y * kv((r(936), 0), (r(944), .45), (r(961), .34), (r(984), .34), (r(1000), .45), (r(1017), .62), (r(1019), .30), (r(1020), .68), (r(1067), .62), (r(1068), .40), (r(1073), .6), (r(1079), .6), (r(1080), .38), (r(1086), .6), (r(1103), .62), (r(1104), .22), (r(1120), .5), (r(1175), .55), (r(1178), .35), (r(1210), .26), (r(1240), .17), (r(1350), .15), (r(1384), .20), (r(1404), .34), (r(1424), .30), (r(1450), 0))
exec("o = x + y" + m1b.split("o = x + y", 1)[1])
