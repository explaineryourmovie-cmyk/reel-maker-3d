"""Final fight, r 32 to 58 (2026-12-23). Same arena as the opening. He stands right and faces left, the champion left. Every hit lands on its beat, gloves are solved onto the other man's head or body,
feet are planted by autostep(). The ropes on his side are real curves: his back and his arm bend them, then they swing out.
33 straight  34 slip  35 body  36 block  37 37.5 jabs  38 takes one  39 counter  40-43.5 pushed onto the ropes  44 misses  45 hook  45.6 fall in the hush  48 arm over the rope  50 uppercut  51 canvas  53 she reaches, he looks past her  54 dad on the screen"""
from common import *
from bloodkit import Blood3D, Cut
import importlib.util, bisect as _b
_s = importlib.util.spec_from_file_location('dc_opening', os.path.join(HERE, '../dad-calling-opening/hallkit.py')); op = importlib.util.module_from_spec(_s); _s.loader.exec_module(op)
from handkit import Grip, Taped
import shatter
from hitfx import *
from animefx import *
# ---------- the clock. q = beats of the song, r = the older clock all poses below are written in. Between two hits the pose creeps, then it snaps: slow, FAST, slow ----------
WQ = [(36, 32), (37.1, 32.6), (38, 33), (38.35, 33.35), (39.3, 33.6), (40, 34), (40.3, 34.3), (40.6, 34.55), (41, 35), (41.3, 35.3), (41.6, 35.5), (42, 36), (42.3, 36.3), (42.65, 36.62), (43, 37), (43.5, 37.5), (43.8, 37.7), (44.65, 37.76), (45, 38), (45.35, 38.35), (46.45, 38.6), (46.75, 38.75), (47, 39), (47.15, 39.08), (47.35, 39.32), (48.4, 39.6), (49, 40), (49.5, 40.5), (50, 41), (50.4, 41.4), (51.4, 41.6), (52, 42), (52.5, 42.5), (53, 43), (53.5, 43.5), (54.3, 43.68), (55, 44), (55.4, 44.4), (56.5, 44.55), (59.73, 44.74), (60, 45), (60.27, 45.04), (60.5, 45.25), (61.6, 45.6), (63.75, 48), (64.15, 48.5), (64.75, 48.92), (65.9, 49.35), (66.6, 49.6), (67.73, 49.76), (68, 50), (68.27, 50.03), (68.6, 50.3), (70.2, 50.62), (71, 51), (71.4, 51.4), (72, 51.75), (73.4, 52.7), (74, 53.93), (75, 54.6), (78, 56.4), (90, 58)]
def W(q):
    i = min(max(_b.bisect_right([p[0] for p in WQ], q) - 1, 0), len(WQ) - 2); (a, u), (b, v) = WQ[i], WQ[i + 1]; return u + (v - u) * (q - a) / (b - a)
QH = {33: 38, 35: 41, 36: 42, 37: 43, 37.5: 43.5, 38: 45, 39: 47, 40: 49, 40.5: 49.5, 41: 50, 42: 52, 42.5: 52.5, 43: 53, 43.5: 53.5, 45: 60, 48: 63.75, 50: 68, 51: 71}
#        from  azimuth (0 = from the front ropes, + = from his side) dist height look at (x, y, above the canvas) lens roll creep
SHOT = [(39.4, -58., 2.35, -.10, (.30, .0, 1.42), 46., 5., .05), (41., 24., 2.50, -.55, (.05, .0, 1.22), 48., -6., .05), (42., 58., 2.30, .10, (-.15, .0, 1.46), 46., 5., .04), (43., -18., 2.80, -.45, (-.05, .0, 1.44), 48., -5., .05), (44.4, -52., 2.30, -.35, (.35, .0, 1.20), 46., 6., .05), (46., 14., 3.15, -.80, (-.16, .0, 1.34), 50., -5., .04), (48.3, 40., 2.40, -.25, (.25, .0, 1.40), 46., 4., .05), (50., -30., 2.45, -.55, (.45, .0, 1.18), 48., -6., .05),
        (58.3, -24., 1.75, -.12, (1.34, .0, 1.42), 42., 4., .28), (59.35, 4., 3.25, -.75, (.95, .0, 1.34), 48., 3., .02),
        (64., -46., 2.60, -.35, (1.45, .0, 1.05), 46., 5., .05), (65.9, -62., 1.55, -.12, (.98, .0, 1.05), 40., -5., .10), (66.4, 26., 2.60, -.70, (.35, .0, 1.24), 50., 5., .10), (67.72, 8., 3.10, -.85, (.18, .0, 1.38), 52., -4., .0), (70.6, -34., 3.10, -.75, (-.75, .0, .80), 50., 5., .02),
        (72., 172., 1.35, .02, (.36, .0, 1.52), 40., 0., .08), (78., 168., 1.05, .04, (.36, .0, 1.56), 38., 0., .06), (81.5, -7., 3.70, -.35, (.35, .0, 1.15), 44., 0., .08)]
def shot_i(q): return -1 if q < SHOT[0][0] else -2 if 61.6 <= q < 64. else -3 if 74. <= q < 78. else max(j for j, s in enumerate(SHOT) if s[0] <= q + 1e-6)
RH = 1.0; XR, YF, YB = 2.05, -1.25, 2.35; RZ = (.42, .82, 1.22)      # canvas height, ropes: right/left at x = +-XR, front, back, heights
WHT = (1, .94, .86)
def pulse(r, r0, amp, at=.07, d=3.2):
    r0 += .05   # one frame after the contact, so the glove is seen ON him first
    if r < r0: return 0.
    q = r - r0; return amp * (min(1, q / at) if q < at else math.exp(-(q - at) * d))
# ---------- where the bodies are ----------
HX = [(32, .72), (32.6, .70), (33, .46), (33.6, .74), (34, .70), (34.4, .74), (35, .44), (35.6, .78), (36, .76), (36.35, .88), (36.6, .80), (37, .44), (37.5, .43), (38, .66), (38.45, .84), (39, .42), (39.6, .72), (40, .68), (40.5, .84), (41, .98), (41.4, 1.20), (41.95, 1.72), (42.3, 1.80), (43.5, 1.80), (44, 1.58), (44.5, 1.50), (45, 1.46)]
OX = [(32, -.50), (33, -.44), (33.35, -.66), (34, -.40), (34.6, -.46), (35, -.44), (35.4, -.60), (36, -.36), (36.6, -.44), (37, -.42), (37.2, -.50), (37.5, -.46), (38, -.20), (38.6, -.44), (39, -.44), (39.35, -.80), (39.7, -.70), (40, -.38), (40.5, -.24), (41, -.02), (41.5, .22), (42, .60), (43.5, .62), (44, .40), (44.5, .34), (45, .42), (45.6, .48), (46.6, .36), (47.6, .30), (49.1, .28), (49.6, .02), (50, -.06)]
HF = [(45, (1.46, .79)), (45.08, (1.53, .84)), (45.25, (1.60, .87)), (45.6, (1.57, .80)), (46.3, (1.50, .72)), (47.0, (1.46, .60)), (47.75, (1.42, .48)), (48, (1.42, .45)), (48.3, (1.55, .37)), (48.7, (1.57, .36)), (49.0, (1.50, .42)), (49.35, (1.22, .60)), (49.7, (.90, .66)), (50, (.60, .87)), (50.35, (.60, .90)), (51, (.68, .83)), (51.6, (.66, .82)), (52.8, (.36, .84)), (60, (.36, .85))]
HITS = [(33, 'h', 'n', 'head', 's'), (34, 'o', 'n', 'miss', 's'), (35, 'h', 'n', 'body', 'h'), (36, 'o', 'n', 'glove', 'h'), (37, 'h', 'f', 'head', 's'), (37.5, 'h', 'n', 'head', 's'), (38, 'o', 'n', 'body', 'h'), (39, 'h', 'n', 'head', 'h'), (40, 'o', 'f', 'head', 's'), (40.5, 'o', 'n', 'head', 's'), (41, 'o', 'n', 'body', 'u'),
        (42, 'o', 'n', 'glove', 's'), (42.5, 'o', 'f', 'glove', 's'), (43, 'o', 'n', 'glove', 'h'), (43.5, 'o', 'f', 'glove', 's'), (44, 'h', 'n', 'miss', 'h'), (45, 'o', 'n', 'head', 'h'), (50, 'h', 'n', 'head', 'u')]
def drive(who, r):
    """whole body behind a punch: (twist in degrees, + = near shoulder in front; load 0-1; drive 0-1). The feet stay, hips and shoulders turn first, the arm comes last"""
    tw_ = ld = dv = 0.
    for r0, w, h_, kind, cv in HITS:
        if w != who or not r0 - .6 < r < r0 + .62: continue
        a = K(r, (r0 - .6, 0.), (r0 - .22, -1.), (r0 - .02, 1., 'i'), (r0 + .14, 1.), (r0 + .60, 0.)); k = (1.35 if r0 == 45 else 1. if r0 in (33, 39, 50) else 1.1 if w == 'o' else .8); tw_ += a * 58 * k * (1 if h_ == 'n' else -1); ld = max(ld, -a * k); dv = max(dv, a * k)
    return max(-74, min(74, tw_)), ld, dv
def foot_fx(who, r):
    """footwork on top of the planted steps: (dx, dz, toe angle) for the front and the back foot. Light on the toes between hits, front foot stamps into the punch, back heel turns up and drives, a hit makes him stagger"""
    s = -1 if who == 'h' else 1; nx = nz = fx = fz = act = tp = 0.
    for r0, w, h_, kind, cv in HITS:
        if not r0 - .6 < r < r0 + .9: continue
        if w == who:
            k = 1. if r0 in (33, 39, 45, 50) else .75; st = K(r, (r0 - .22, 0.), (r0 - .02, 1., 'i'), (r0 + .22, 1.), (r0 + .62, 0.)); ld = K(r, (r0 - .6, 0.), (r0 - .22, 1.), (r0 - .02, 0.)); up = lambda a, b: math.sin(PI * max(0., min(1., (r - a) / (b - a))))
            nx = max(nx, .13 * k * st) if st else nx; nx -= .05 * k * ld; nz = max(nz, .09 * k * up(r0 - .24, r0 - .01), .04 * up(r0 + .24, r0 + .60)); fx = max(fx, .08 * k * st); fz = max(fz, .10 * k * st); tp = max(tp, 14 * k * ld); act = max(act, st, ld)
        elif kind in ('head', 'body'):
            d = pulse(r, r0, 1., .09, 4.5); fx -= .10 * d; fz = max(fz, .05 * d * (1 - d) * 4); nz = max(nz, .07 * d); act = max(act, d)
    b = 1 - min(1., act); w = math.sin(r * 2 * PI); nz += .034 * b * max(0., w); fz += .040 * b * max(0., -w); nx += .022 * b * w; fx -= .022 * b * w
    return (s * nx, nz, (tp if nz < .01 else 0) - min(44., nz * 420)), (s * fx, fz, -min(46., fz * 430))
def h_hip(r):
    if r >= 45: x, z = Sp(r, *HF); return x, z + .006 * math.sin((r - 51) * PI) * (r > 51.5)
    z = .785 + .020 * math.cos(r * 2 * PI) - pulse(r, 33.9, .13, .12, 3) - sum(pulse(r, q, k, .1, 2.6) for q, k in ((34.85, .08), (36, .04), (38, .09), (38.85, .05), (41, .09), (42, .05), (43, .05)))
    _, ld, dv = drive('h', r); return Sp(r, *HX) + .07 * ld - .05 * dv + sum(pulse(r, q, k, .1, 3) for q, k in ((38, .08), (40, .09), (40.5, .10), (41, .10))), z - .06 * ld
def h_lean(r):
    if r >= 45: return Sp(r, (45, 12.), (45.07, -20.), (45.25, -36.), (45.6, -44.), (46.3, -46.), (47.0, -50.), (47.75, -55.), (48, -58.), (48.3, -66.), (48.7, -65.), (49.0, -52.), (49.35, -18.), (49.7, 30.), (49.9, 24.), (50, 14.), (50.35, -8.), (51, 4.), (51.6, 12.), (52.8, 6.), (60, 2.))
    b = Sp(r, (32, 8.), (32.7, 2.), (33, 22.), (33.6, 12.), (34, 34.), (34.6, 20.), (35, 30.), (35.6, 12.), (36, 2.), (36.6, 8.), (37, 20.), (37.5, 22.), (38, 16.), (38.7, 6.), (39, 24.), (39.7, 10.), (40, 6.), (41, 14.), (41.6, 4.), (42, -4.), (43.6, -5.), (44, 26.), (44.5, 14.), (45, 12.))
    _, ld, dv = drive('h', r); return b - 9 * ld + 8 * dv + sum(pulse(r, q, k) for q, k in ((36, -7), (38, 24), (40, -24), (40.5, -26), (41, 34), (42, -5), (42.5, -5), (43, -6), (43.5, -6)))
def h_nk(r):
    if r >= 45: return Sp(r, (45, 0.), (45.07, -52.), (45.35, -30.), (45.6, 4.), (46.3, 14.), (47.75, 20.), (48, 22.), (48.14, 0.), (48.4, 34.), (48.9, 26.), (49.35, 30.), (49.8, 6.), (50, -16.), (51, 4.), (51.6, 24.), (52.4, 14.), (53.4, -20.), (54.4, -26.), (60, -24.))
    return Sp(r, (32, 6.), (33, -4.), (34, 12.), (35, 4.), (36, 16.), (37, -4.), (39, -4.), (40, 0.), (41.6, 12.), (42, 22.), (43.6, 22.), (44, 0.), (45, 0.)) + sum(pulse(r, q, k) for q, k in ((38, 14), (40, -36), (40.5, -40), (41, 18)))
def o_hip(r):
    if r >= 50: return Sp(r, (50, (-.06, .97)), (50.12, (-.10, 1.16)), (50.4, (-.36, 1.44)), (50.7, (-.66, 1.10)), (50.88, (-.82, .62)), (51, (-.90, .185)), (51.22, (-.95, .27)), (51.45, (-.98, .17)), (51.65, (-.99, .19)), (51.8, (-.99, .165)), (60, (-.99, .165)))
    _, ld, dv = drive('o', r); return Sp(r, *OX) - .08 * ld + .05 * dv, .925 - .06 * ld + .020 * math.cos(r * 2 * PI + 1) - sum(pulse(r, q, k, .1, 2.6) for q, k in ((35, .08), (38, .06), (39, .05), (41, .05)))
def o_lean(r):
    if r >= 50: return Sp(r, (50, -2.), (50.1, -30.), (50.4, -62.), (50.75, -84.), (51, -90.), (60, -90.))
    b = Sp(r, (32, 8.), (33, 4.), (34, 20.), (34.6, 8.), (35, 10.), (36, 18.), (36.6, 8.), (37, 6.), (38, 26.), (38.5, 10.), (39, 6.), (40, 18.), (40.5, 18.), (41, 28.), (41.6, 10.), (42, 20.), (43.6, 20.), (44, -20.), (44.5, -4.), (45, 24.), (45.6, 14.), (46.6, -6.), (48.6, -6.), (49.2, 6.), (49.6, -4.), (50, -2.))
    _, ld, dv = drive('o', r); return b - 9 * ld + 7 * dv + sum(pulse(r, q, k) for q, k in ((33, -26), (35, 22), (37, -14), (37.5, -14), (39, -30)))
def o_nk(r):
    if r >= 50: return Sp(r, (50, -8.), (50.08, -48.), (50.5, -30.), (51, -4.), (51.1, 16.), (51.5, 4.), (60, 2.))
    return Sp(r, (32, 2.), (45.6, 0.), (46.6, -14.), (48.8, -14.), (49.2, 8.), (50, 4.)) + sum(pulse(r, q, k) for q, k in ((33, -40), (35, 14), (37, -26), (37.5, -28), (39, -46)))
def tors(who, r):
    """hip, neck, head in the world without posing: gloves are aimed with it"""
    s, sc, (x, z), L, n = (-1, 1.0, h_hip(r), h_lean(r), h_nk(r)) if who == 'h' else (1, 1.18, o_hip(r), o_lean(r), o_nk(r))
    f = V((s, 0, 0)); u = V((0, 0, 1)); hip = V((x, 0, RH + z)); neck = hip + (f * math.sin(L * D) + u * math.cos(L * D)) * .52 * sc; a = (L + n) * D; return hip, neck, neck + (f * math.sin(a) + u * math.cos(a)) * .2 * sc
# ---------- feet: planted until the hips have gone too far, then one quick step ----------
def autostep(hipx, r0, r1, offs, dur=.30, thr=.12):
    out = []
    for i, o in enumerate(offs): out.append([hipx(r0) + o, []])
    r = r0; busy = r0
    while r < r1 - dur:
        if r >= busy:
            e = [abs(hipx(r + dur) + o - (F[1][-1][2] if F[1] else F[0])) for o, F in zip(offs, out)]; i = 0 if e[0] >= e[1] else 1
            if e[i] > thr: out[i][1].append((r, r + dur, hipx(r + dur * 1.2) + offs[i], 0.)); busy = r + dur
        r += .02
    return out
hfoot = autostep(lambda r: Sp(r, *HX) if r < 45 else h_hip(r)[0], 32, 45.2, (-.24, .24)); ofoot = autostep(lambda r: Sp(r, *OX), 32, 49.9, (.27, -.28), .32, .13)
FT = lambda F, r, h=.07: steps(r, F[0], F[1], h=h) if F[1] else (F[0], 0.)
PN, PF = FT(hfoot[0], 45.3)[0], FT(hfoot[1], 45.3)[0]; QN, QF = FT(ofoot[0], 49.95)[0], FT(ofoot[1], 49.95)[0]
def h_feet(r):
    if r < 45: return FT(hfoot[0], r), FT(hfoot[1], r)
    n = Sp(r, (45, (PN, 0.)), (45.08, (PN - .02, .10)), (45.25, (PN - .08, .30)), (45.6, (PN - .14, .27)), (46.3, (PN - .20, .08)), (47.2, (.80, .22)), (47.8, (.76, .13)), (48.1, (.80, 0.)), (49.4, (.80, 0.)), (49.62, (.62, .09)), (49.85, (.44, 0.)), (51.9, (.44, 0.)), (52.15, (.40, .06)), (52.4, (.31, 0.)), (60, (.31, 0.))); f = Sp(r, (45, (PF, 0.)), (45.1, (PF + .04, .05)), (45.3, (PF + .12, .06)), (45.6, (PF + .13, 0.)), (47.75, (PF + .13, 0.)), (50.1, (PF, 0.)), (50.35, (1.3, .10)), (50.6, (.92, 0.)), (51.6, (.92, 0.)), (51.85, (.66, .06)), (52.1, (.44, 0.)), (60, (.44, 0.))); return n, f
def o_feet(r):
    if r < 50: return FT(ofoot[0], r), FT(ofoot[1], r)
    x, z = o_hip(r); a = K(r, (50.35, 0.), (51, 1.)); n0 = Sp(r, (50, (QN, 0.)), (50.15, (QN - .02, .12)), (50.45, (x + .35, .95)), (50.8, (x + .55, 1.0)), (51.02, (x + .72, .24)), (51.25, (x + .74, .14)), (51.5, (x + .75, 0.)), (60, (x + .75, 0.))); f0 = Sp(r, (50, (QF, 0.)), (50.12, (QF + .02, .08)), (50.45, (x + .22, .62)), (50.8, (x + .50, .72)), (51.0, (x + .55, .1)), (51.12, (x + .56, 0.)), (60, (x + .56, 0.))); return n0, f0
# ---------- punches: (beat, who, hand, 'head' | 'body' | 'glove' | 'miss', curve) curve: s straight, h hook toward the lens, u uppercut ----------
def guard(who, r, k):
    s, sc = (-1, 1.) if who == 'h' else (1, 1.18); hip, nk, hd = tors(who, r); y = -.095 if k == 'n' else .095; b = .012 * math.sin(r * 2 * PI + (k == 'n'))
    g = hd + V((s * (.27 if k == 'n' else .19) * sc, y * sc, (-.085 + b) * sc))
    if who == 'h': c = K(r, (35.6, 0.), (35.95, 1.), (36.3, 1.), (36.7, 0.), (41.5, 0.), (41.95, 1.), (43.6, 1.), (43.8, 0.)); g = g.lerp(hd + V((s * (.215 if k == 'n' else .19), y * .8, .015)), c)
    return g
def target(who, r, kind, k):
    s, sc = (-1, 1.) if who == 'h' else (1, 1.18); foe = 'o' if who == 'h' else 'h'; fs = 1.18 if foe == 'o' else 1.; hip, nk, hd = tors(foe, r); R = .115 * sc
    if kind == 'head': return hd + V((-s * (.155 * fs + R * .92) * .93, -.15 if k == 'n' else -.02, -.02))
    if kind == 'body': return hip.lerp(nk, .52) + V((-s * (.125 * fs + R), -.05, 0))
    if kind == 'glove': return guard(foe, r, 'n') + V((-s * (.10 * fs + R * .85), .02, .01))
    return hd + V((s * .16, -.16 if who == 'h' else .10, .30 if who == 'o' else .02))      # passes beside or over the head
def hand(who, r, k):
    act = 0.; p = guard(who, r, k); s, sc = (-1, 1.) if who == 'h' else (1, 1.18)
    for r0, w, h_, kind, cv in HITS:
        if w != who or h_ != k or not r0 - .6 < r < r0 + .62: continue
        big = r0 in (33, 39, 45, 50); cock = -.80 if big else -.55; a = K(r, (r0 - .6, 0.), (r0 - .24, cock), (r0 - .035, 1., 'i'), (r0 + .10, 1.), (r0 + .60, 0.)); q = target(who, r, kind, k); m = p.lerp(q, a) + V((s * (.30 if r0 == 45 else .16) * K(r, (r0 - .01, 0.), (r0 + .10, 1.), (r0 + .4, 0.)), 0, 0)) if a >= 0 else p + V((-s * .55 * -a, (-.16 if k == 'n' else .16) * -a / .5, -.14 * -a / .3)); w_ = math.sin(PI * max(0, min(1, a)))
        if cv == 'h': m += V((0, -.20 * w_, .02 * w_))
        if cv == 'u': m += V((-s * .02, -.05, -.34)) * w_ * (1 if r < r0 else .0) + (V((0, 0, -.34)) * (-a / .3) if a < 0 else V((0, 0, 0)))
        p = m; act = max(act, a)
    for r0, w, h_, kind, cv in HITS:   # who gets hit loses his guard: hands knocked down and apart, then back up
        if w != who and kind in ('head', 'body') and r0 - .34 < r < r0 + 1.1: a = K(r, (r0 - .34, 0.), (r0 - .04, .9), (r0 + .14, 1., 'o'), (r0 + .75, 0.)); p = p + V((-s * .05, (-.14 if k == 'n' else .12), -.42 if kind == 'head' else -.10)) * a * sc * (1 - act)
    return p
def h_hands(r):
    if r < 45.05: return hand('h', r, 'n'), hand('h', r, 'f')
    x, z = h_hip(r); o = V((x, 0, RH + z)); g0, g1 = guard('h', 45.05, 'n') - V((h_hip(45.05)[0], 0, RH + h_hip(45.05)[1])), guard('h', 45.05, 'f') - V((h_hip(45.05)[0], 0, RH + h_hip(45.05)[1]))
    n = o + V(Sp(r, (45.05, tuple(g0)), (45.25, (-.44, -.34, .62)), (45.6, (-.40, -.32, .74)), (45.95, (-.24, -.28, .60)), (46.5, (.02, -.26, .84)), (47.2, (.40, -.20, 1.00)), (47.7, (.74, -.12, .84)), (48, (.79, -.08, .69)), (60, (.79, -.08, .69))))
    f = o + V(Sp(r, (45.05, tuple(g1)), (45.25, (-.52, .26, .46)), (45.6, (-.52, .26, .66)), (46.0, (-.44, .22, .60)), (46.8, (-.36, .24, .92)), (47.6, (-.16, .26, 1.0)), (48, (-.05, .26, .86)), (48.35, (-.12, .26, .52)), (48.9, (-.26, .22, .52)), (49.4, (-.10, .2, .60)), (49.8, (-.16, .16, .50)), (50, (-.10, .16, .52)), (50.4, (.14, .2, .42)), (51.4, (.05, .2, .1)), (52.6, (.27, .05, -.02)), (60, (.27, .05, -.02))))
    if r > 47.7: hk = V(Sp(r, (47.7, tuple(n)), (48, (2.215, -.08, RH + 1.13)), (48.3, (2.47, -.08, RH + .985)), (48.7, (2.485, -.08, RH + .975)), (49.0, (2.40, -.08, RH + 1.04)), (49.3, (2.02, -.10, RH + 1.13)))) ; n = hk if r < 49.3 else n
    if r >= 49.3:
        q50 = target('h', r, 'head', 'n'); x5 = V((o.x - .30, -.14, o.z + .82)); n = V(Sp(r, (49.3, (2.02, -.10, RH + 1.13)), (49.6, (1.22, -.22, RH + .72)), (49.8, (.80, -.20, RH + .66)), (50, tuple(target('h', 50, 'head', 'n') + V((.02, 0, -.10)))), (50.14, (.36, -.10, RH + 2.02)), (50.45, (.36, -.10, RH + 2.04)), (51.2, (.52, -.16, RH + 1.25)), (51.8, (.42, -.2, RH + .82)), (52.6, (.14, -.02, RH + .80)), (55.2, (.12, -.02, RH + .82)), (55.7, (.04, .14, RH + 1.36)), (55.98, (.07, .10, RH + 1.69)), (56.2, (.07, .10, RH + 1.66)), (60, (.07, .10, RH + 1.67))))
    return n, f
def o_hands(r):
    n, f = hand('o', min(r, 45.7), 'n'), hand('o', min(r, 45.7), 'f'); x, z = o_hip(r); o = V((x, 0, RH + z))
    if r > 45.7:
        a = lambda p: tuple(V(p) - V((o_hip(45.7)[0], 0, RH + o_hip(45.7)[1])))
        up_ = lambda s_: (45.7, ) and [(46.3, (.12, s_ * .22, .62)), (46.9, (.10, s_ * .26, 1.20)), (47.5, (.05, s_ * .28, 1.16)), (48.0, (.10, s_ * .26, 1.21)), (48.6, (.08, s_ * .28, 1.18)), (49.1, (.20, s_ * .30, .80)), (49.5, (.06, s_ * .36, .22)), (50, (-.14, s_ * .44, .08)), (50.15, (.52, s_ * .3, .66)), (50.5, (.62, s_ * .34, .62)), (50.85, (.20, s_ * .42, .66)), (51.0, (-.48, s_ * .52, .10)), (51.2, (-.46, s_ * .54, .05)), (51.45, (-.45, s_ * .54, -.06)), (60, (-.45, s_ * .54, -.06))]
        n = o + V(Sp(r, (45.7, a(n)), *up_(-1))); f = o + V(Sp(r, (45.7, a(f)), *up_(1)))
    return n, f
# ---------- pictures ----------
def pic_round():
    from PIL import Image, ImageDraw, ImageFilter
    W, H_ = 1500, 1000; im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im)
    for y in range(H_): k = y / H_; d.line((0, y, W, y), fill=(int(70 + 80 * k), int(8 + 14 * k), int(14 + 14 * k)))
    for i in range(-6, 16): d.polygon([(i * 150, 0), (i * 150 + 60, 0), (i * 150 - 340, H_), (i * 150 - 400, H_)], fill=(118, 16, 24))
    d.rectangle((0, 110, W, 122), fill=(250, 200, 90)); d.rectangle((0, H_ - 122, W, H_ - 110), fill=(250, 200, 90)); g = Image.new('L', im.size, 0); q = ImageDraw.Draw(g); q.text((W / 2, 370), 'FINAL', font=F_('MontserratXB.ttf', 330), fill=255, anchor='mm'); q.text((W / 2, 660), 'ROUND', font=F_('MontserratXB.ttf', 330), fill=255, anchor='mm'); sh = g.filter(ImageFilter.GaussianBlur(14)); im.paste((20, 2, 6), (10, 14), sh); im.paste((255, 244, 224), (0, 0), g)
    for i in range(1, 8): d.line((W * i / 8, 0, W * i / 8, H_), fill=(40, 4, 10), width=2)
    for i in range(1, 5): d.line((0, H_ * i / 5, W, H_ * i / 5), fill=(40, 4, 10), width=2)
    return picture('roundp', im, .5, .42)
def pic_boy():
    """the sign from the first second of the reel: shoe print, taped tear, GIRL struck out, a new strip of cardboard taped under it with BOY"""
    from PIL import Image, ImageDraw, ImageFilter
    keep = op.picture; op.picture = lambda name, im, *a: im
    try: im = op.pic_sign('tmpsign').convert('RGB')
    finally: op.picture = keep
    W = 1500; out = Image.new('RGB', (W, 1530), (196, 158, 108)); r = random.Random(4); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(34): x, y = r.uniform(60, W - 60), r.uniform(60, 950); q = r.uniform(8, 46); d.ellipse((x - q, y - q * .5, x + q, y + q * .5), fill=(120, 96, 70, r.randint(14, 40)))
    d.polygon([(1130, 330), (1430, 300), (1440, 860), (1130, 850)], fill=(250, 246, 236, 255))   # the arrow to her is painted over
    ink = (24, 24, 34, 255)
    for (x0, y0, x1, y1) in ((96, 720, 1130, 560), (110, 590, 1120, 742), (90, 655, 1140, 640)):
        P_ = [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24 + r.uniform(-9, 9)) for i in range(25)]; d.line(P_, fill=ink, width=46, joint='curve'); [d.ellipse((a - 23, b - 23, a + 23, b + 23), fill=ink) for a, b in (P_[0], P_[-1])]
    out.paste(im, (0, 0)); st = Image.new('RGB', (W - 60, 580), (252, 248, 238)); s = ImageDraw.Draw(st); f = F_('MontserratXB.ttf', 560); x = 90
    for ch, a in zip('BOY', (-3, 2.5, -2)):
        w = f.getlength(ch); g = Image.new('L', (int(w + 120), 640), 0); ImageDraw.Draw(g).text((g.width / 2, 320), ch, font=f, fill=255, anchor='mm', stroke_width=9, stroke_fill=255); g = g.rotate(a, Image.BICUBIC); c_ = Image.new('RGB', g.size, (222, 74, 10)); e = ImageDraw.Draw(c_); [e.line((0, yy, g.width, yy + r.uniform(-50, 50)), fill=(240, 104, 30), width=4) for yy in range(0, 640, 23)]; st.paste(c_, (int(x - 60), -30), g); x += w + 22
    out.paste(st.rotate(-.8, Image.BICUBIC, fillcolor=(196, 158, 108)), (30, 936)); d = ImageDraw.Draw(out, 'RGBA')
    for x, y, a in ((150, 945, 84), (760, 950, 92), (1360, 945, 88), (1130, 90, 60)): t = Image.new('RGBA', (240, 84), (*[int(255 * q) for q in (.93, .74, .42)], 235)).rotate(a, Image.BICUBIC, expand=True); out.paste(t, (int(x - t.width / 2), int(y - t.height / 2)), t)
    return picture('boysign', out, .85, .0)
# ---------- the place ----------
def fan(c, x, y, i, rn, yaw, up_=False, dark=1.0, z=0.0):
    old = set(c.objects); COL = [(.05, .09, .17), (.10, .06, .15), (.05, .13, .13), (.16, .16, .19), (.07, .07, .09), (.17, .13, .07), (.06, .11, .08), (.13, .07, .10)]; sc = rn.uniform(.94, 1.06); f = V((math.cos(yaw), math.sin(yaw), 0)); s = V((-f.y, f.x, 0)); k = i % 7
    F = Fig('p%d' % i, c, sc=sc, body=mul((.84, .82, .81), dark), far=mul((.6, .6, .64), dark), tee=mul(COL[(i * 5 + 1) % 8], dark * 1.5), shorts=mul(COL[(i * 3) % 8], dark), pants=True, shoes=(.12, .12, .14), hair=[(.10, .05, .03), (.03, .025, .03), (.34, .2, .08)][i % 3] if k in (1, 4, 6) else None, cap=mul(COL[(i + 3) % 8], 1.6) if k == 2 else None, emit=.0)
    h = 1.30 * sc + z; o = V((x, y, h)); a = rn.uniform(-.04, .04); nh, fh = (o + f * .1 + s * .24 + V((0, 0, .52 + a)), o + f * .1 - s * .24 + V((0, 0, .50 - a))) if up_ else (o + f * .22 + s * .13 + V((0, 0, -.12 + a)), o + f * .22 - s * .13 + V((0, 0, -.14)))
    if s.y > 0 or (abs(s.y) < .1 and s.x < 0): nh, fh = fh, nh
    F.pose(P(lean=rn.uniform(0, 7), nk=rn.uniform(-6, 6), nth=3, nkn=5, fth=-4, fkn=3), (x, y), yaw, rz=.835 * sc + z, nh=nh, fh=fh); return [(q, q.location.copy()) for q in c.objects if q not in old], rn.random()
def ring_set(c):
    ir = metal('iron', (.07, .075, .09), .35, .1); cv = G('canvasm', (.50, .50, .52), .42, .35); v = cv.pos(True); X, Y, _ = cv.sep(v)[:3]; n = cv.noise(v, 1.4, 5); fine = cv.noise(v, 60, 2); st = cv.ramp(cv.noise(v, 3.1, 3), .60, .72)
    lg = cv.m_('SUBTRACT', cv.m_('SQRT', cv.add(cv.mul(cv.add(X, 0), X), cv.mul(cv.add(Y, -.55), cv.add(Y, -.55)))), .92); rg = cv.mul(cv.m_('LESS_THAN', cv.m_('ABSOLUTE', lg), .05), .85); col = cv.mix(n, (.15, .165, .21), (.30, .32, .36)); col = cv.mix(cv.mul(st, .62), col, (.095, .085, .09)); col = cv.mix(cv.mul(cv.ramp(cv.noise(v, 7.5, 6), .60, .66), .5), col, (.10, .05, .045)); col = cv.mix(cv.mul(cv.ramp(cv.noise(v, 26, 2), .66, .70), .55), col, (.055, .055, .065)); col = cv.mix(rg, col, (.40, .02, .03)); cv.set('Base Color', col); cv.bump(cv.add(cv.mul(fine, .3), n), .25, .01)
    N = 44; x0, x1, y0, y1 = -XR - .62, XR + .82, YF - .45, YB + .45; vs = [(x0 + (x1 - x0) * i / N, y0 + (y1 - y0) * j / N, RH) for j in range(N + 1) for i in range(N + 1)]; me = bpy.data.meshes.new('canvas'); me.from_pydata(vs, [], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]); me.shade_smooth(); me.materials.append(cv.m); o = bpy.data.objects.new('canvas', me); o.pass_index = 40; c.objects.link(o)
    ap = cloth('apron', (.05, .06, .13)); ed = gloss('edgep', (.55, .02, .04), .4, .02); b = Batch(c, 41); cx = (x0 + x1) / 2; b.box((cx, (y0 + y1) / 2, RH / 2 - .06), (x1 - x0 - .06, y1 - y0 - .06, RH - .06), ap); b.box((cx, y0 - .004, RH - .045), (x1 - x0 + .03, .05, .10), ed, r=.02); b.box((cx, y1 + .004, RH - .045), (x1 - x0 + .03, .05, .10), ed, r=.02); [b.box((q, (y0 + y1) / 2, RH - .045), (.05, y1 - y0 + .03, .10), ed, r=.02) for q in (x0, x1)]; b.done()
    t = text('CLUB 24', (0, y0 + .02, .5), .5, mat('aprt', (.85, .82, .76), .10), c, FONT); t.pass_index = 999
    # posts and pads, back and left ropes as they hang
    RC = [gloss('rope%d' % k, q, .35, .02) for k, q in enumerate(((.10, .16, .50), (.72, .72, .74), (.62, .03, .05)))]; b = Batch(c, 42); pd = [gloss('pad%d' % k, q, .35, .02) for k, q in enumerate(((.62, .03, .05), (.10, .16, .50)))]; pc = {}
    corners = {}   # things at the two front corners: out of the lens in shots taken from there
    for i, (px, py) in enumerate(((-XR - .16, YF - .14), (XR + .16, YF - .14), (XR + .16, YB + .14), (-XR - .16, YB + .14))):
        if i < 2: b = Batch(c, 42)
        b.tube((px, py, RH - .5), (px, py, RH + 1.42), .055, ir, 14); b.blob((px, py, RH + 1.44), .06, ir, 12); [b.blob((px * .965, py * .965 if py > 0 else py + .05, RH + z), (.085, .085, .15), pd[i % 2], 18) for z in RZ]
        if i < 2: corners[i] = [b.done()]; b = Batch(c, 42)
    b.done()
    for k, z in enumerate(RZ): b = Batch(c, 43 + k); b.tube((-XR, YB, RH + z), (XR, YB, RH + z), .023, RC[k], 10); b_ = Batch(c, 43 + k); b_.tube((-XR, YF - .1, RH + z), (-XR, YB, RH + z), .023, RC[k], 10); b_.tube((-XR, YF - .1, RH + z), (-XR - .14, YF - .14, RH + z), .016, ir, 8); corners[0].append(b_.done()); [b.tube((sx, YB, RH + z), (sx * 1.07, YB + .13, RH + z), .016, ir, 8) for sx in (-XR, XR)]; b.done()
    b = Batch(c, 46); [b.box((x, YB, RH + .82), (.035, .02, .84), RC[1], r=.005) for x in (-.7, .7)]; b.done()
    right = [Limb(21, RC[k], c, 47 + k) for k in range(3)]
    # rope at our side: near the lens it goes ghostly, the way a real lens loses it
    fr = []
    for k, z in enumerate(RZ):
        g = G('ropeF%d' % k, ((.10, .16, .50), (.72, .72, .74), (.62, .03, .05))[k], .35); b = Batch(c, 999); b.tube((-XR, YF, RH + z), (XR, YF, RH + z), .021, g.m, 10); o = b.done(); o.visible_shadow = False; fr.append((o, g.b.inputs['Alpha']))
    return me, vs, right, fr, corners
def put_rope(L, k, y0_, dx, dz, wob):
    P_ = []; ya, yb = YF - .1, YB
    for i in range(19):
        y = ya + (yb - ya) * i / 18; w = (y - ya) / (y0_ - ya) if y < y0_ else (yb - y) / (yb - y0_); w = max(0, w); w = w * (1.25 - .25 * w) if w < 1 else 1.; e = math.sin(PI * i / 18); P_.append(V((XR + dx * w + wob * e, y, RH + RZ[k] + dz * w - .3 * wob * e)))
    L.put([V((XR + .14, YF - .14, RH + RZ[k]))] + P_ + [V((XR + .14, YB + .13, RH + RZ[k]))], .023)
def smack(path, q, pt, k):
    """the hit on the picture: the first frame flips to hard two-tone, then the edges of the frame are pulled out of the contact point and thin light streaks fly off. q = beats since the hit"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H_ = im.size; x, y = pt[0] * W, pt[1] * H_; e = math.exp(-q * 7) * k
    if q < .06 and k > .7: g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(W / 700)), np.float32) / 255; g = np.clip((g - .30) / .16, 0, 1)[..., None]; col = np.array((14, 8, 12), np.float32) * (1 - g) + np.array((255, 240, 226), np.float32) * g; im = Image.fromarray(np.clip(np.asarray(im, np.float32) * .30 + col * .70, 0, 255).astype(np.uint8))
    a = np.asarray(im, np.float32); n = max(4, int(W * .034 * e) + 4); acc = np.zeros_like(a)
    for i in range(n): z = 1 + .11 * e * i / n; acc += np.asarray(im.transform((W, H_), Image.AFFINE, (1 / z, 0, x - x / z, 0, 1 / z, y - y / z), Image.BILINEAR), np.float32)
    yy, xx = np.mgrid[0:H_, 0:W]; m = np.clip((np.hypot(xx - x, yy - y) / W - .16) / .28, 0, 1)[..., None]; a = a * (1 - m) + acc / n * m
    L = Image.new('L', (W, H_), 0); d = ImageDraw.Draw(L); rn = random.Random(int(pt[0] * 1e4))
    for i in range(int(46 * k)): an = rn.uniform(0, 2 * PI); r0 = W * (rn.uniform(.16, .34) + q * 1.5); r1 = r0 + W * rn.uniform(.08, .5) * math.exp(-q * 3); c, s_ = math.cos(an), math.sin(an); w = max(1, W * rn.uniform(.0012, .005)); d.polygon([(x + c * r0, y + s_ * r0), (x + c * r1 - s_ * w, y + s_ * r1 + c * w), (x + c * r1 + s_ * w, y + s_ * r1 - c * w)], fill=int(230 * min(1, e * 1.3)))
    l = np.asarray(L.filter(ImageFilter.GaussianBlur(W / 1500)), np.float32)[..., None] / 255; a = a + (255 - a) * l * .85; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path)
def s_ring(c, cam):
    S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; rn = random.Random(21); world((.10, .13, .26), .05)
    pr = pic_round(); op_feed = op.feed_mat; op.feed_mat = lambda which, e: (pr, gloss('phs', (.2, .3, .5), .3, .4))
    try: b, pm, sl = op.hall(c, 's1.jpg', 'kiss')
    finally: op.feed_mat = op_feed
    truss = op.truss; ir = MATS['iron']; Z = 6.35; RX, RY = 1.55, 1.35; cy = .55
    for p, q in (((-RX, cy - RY, Z), (RX, cy - RY, Z)), ((-RX, cy + RY, Z), (RX, cy + RY, Z)), ((-RX, cy - RY, Z), (-RX, cy + RY, Z)), ((RX, cy - RY, Z), (RX, cy + RY, Z))): truss(b, p, q, ir, .2)
    RE = (0, 0, 420, 420, 3300); b.tube((-RX, .15, Z), (RX, .15, Z), .05, ir, 10); [b.tube((sx * RX, cy + sy * RY, Z), (sx * RX, cy + sy * RY, 10), .012, ir, 6) for sx in (-1, 1) for sy in (-1, 1)]; RL = []
    for k, (x, y, tx, ty) in enumerate(((-1.3, cy - RY, -.3, .1), (1.3, cy - RY, 1.55, .3), (-1.3, cy + RY, -.5, .2), (1.3, cy + RY, 1.2, .2), (.30, .15, .30, .30))):
        q = op.head_(c, b, (x, y, Z - .42), (tx, ty, RH), WHT, 14 if k > 1 else 1, .15 if k < 4 else .24); RL.append(light('SPOT', q, (tx, ty, RH + .3), RE[k], WHT, .05, c, 52 if k < 4 else 46, .5 if k < 4 else .22)); k > 1 and op.cone(c, q, V(q).lerp(V((tx, ty, RH)), .95), .12 if k < 4 else .2, .8 if k < 4 else 1.95, WHT, .03 if k < 4 else .11, 'ringbeam%d' % (k == 4))
    BL = (.3, .46, 1); op.lamps(c, b, [((-4.0, op.YS + .2, 8.1), (-2.6, 1.6, .8), BL, 700, 24, .08), ((4.1, op.YS + .2, 8.1), (2.9, 1.8, .8), BL, 700, 24, .08)]); b.done(); sl.data.energy = 260; sl.data.color = (1, .55, .45)
    me, base, right, fr, corners = ring_set(c)
    # the screen opens for dad's live picture: take the panel behind the picture out, put a lit booth with the real man there
    for o in list(c.objects):
        if o.type == 'MESH' and o.pass_index == 22 and len(o.data.vertices) > 60:
            import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.y > 8.665 and abs(q.co.x) < 2.801 and abs(q.co.z - 6) < 1.876 and q.co.y < 8.735], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for o in c.objects:
        if o.pass_index == 25 or (o.type == 'FONT' and o.data.body == 'CLUB 24' and o.location.y > 4): o.hide_render = True   # no drums on fight night
    pic = [o for o in c.objects if o.pass_index == 23]; g = G('boothb', (0, 0, 0), 1, 0, 1); v = g.pos(True); X, Y, Z_ = g.sep(v)[:3]; nz = g.noise(v, .6, 4); g.set('Emission Color', g.mix(g.ramp(g.add(Z_, g.mul(nz, 1.4)), 4.6, 8.6), (.36, .12, .05), (.05, .03, .07))); booth = [rbox((0, 9.9, 6), (5.9, .02, 4.0), g.m, c, idx=60, r=0)]; q = Batch(c, 999)
    for i in range(16): x = rn.uniform(-2.6, 2.6); z = rn.uniform(5.6, 7.8); q.tube((x, 9.86, z), (x, 9.85, z), rn.uniform(.06, .2), gloss('bokd%d' % (i % 3), ((1, .62, .28), (1, .8, .5), (.8, .4, .2))[i % 3], 1, .5), 24)
    booth.append(q.done()); q = Batch(c, 999); lm = mat('ledl', (.02, .015, .02), 0, 1); [q.box((-2.8 + 5.6 * i / 8, 8.64, 6), (.007, .003, 3.75), lm, r=0) for i in range(1, 8)]; [q.box((0, 8.64, 4.125 + 3.75 * i / 5), (5.6, .003, .007), lm, r=0) for i in range(1, 5)]; booth.append(q.done()); booth[-1].visible_shadow = False
    rbox((0, 8.46, 7.96), (6.0, .02, .20), mat('ledl2', (.012, .012, .018), 0, 1), c, idx=22, r=0)   # matt strip: a bent piece of light sat on the frame above the screen
    rbox((0, 8.73, 3.05), (6.4, .05, 1.95), paint('skirtw', (.030, .036, .062), (.05, .045, .06), age=.5), c, idx=20)   # cloth under the screen: he stands behind it
    old = set(c.objects); dS = Actor('dadS', c, **{**DADK, 'sc': 2.3, 'emit': .06}); wS = [Wrap(c), Wrap(c)]; SW = 2.62; SHH = SW * 1530 / 1500
    def fnS(): card(c, (0, -.03, 0), SW, SHH, pic_boy(), idx=61); rbox((0, 0, 0), (SW * 1.006, .04, SHH * 1.004), cloth('board2', (.42, .27, .14)), c, idx=61, r=.006)
    sgS = group(c, fnS, (0, 0, 0)); booth += [o for o in c.objects if o not in old]; bothsides(dS, DADK); lgs = [q for k in 'nf' for L_ in (dS.leg[k], dS.foot[k], dS.sole[k], dS.sho[k]) for q in L_.t + L_.b] + [dS.strp[k] for k in 'nf']; [setattr(q, 'hide_render', True) for q in lgs]; booth = [q for q in booth if q not in lgs]; sgo = set(sgS.objs); dSo = [q for q in booth if q not in sgo and q.name in {o.name for o in c.objects if o not in old}]
    bl1 = light('AREA', (-1.2, 8.75, 7.75), (0, 9.0, 5.6), 0, (1, .84, .64), 1.0, c); bl2 = light('AREA', (0, 7.4, 5.2), (0, 9.2, 6), 0, (1, .9, .78), 2.0, c); bl2.visible_glossy = False
    # people
    h = Actor('hero', c, **HEROK); o_ = Actor('opp', c, sc=1.18, tee=(.035, .037, .05), shorts=(.03, .03, .045), pants=True, shoes=(.05, .05, .065), emit=.03, far=(.5, .5, .55)); dad = Actor('dad', c, **DADK)
    G_ = {('h', k): Glove(c, RED_GLOVE, 'glR') for k in 'nf'} | {('o', k): Glove(c, (.03, .07, .30), 'glB', 1.18) for k in 'nf'}; [setattr(F.hand[k], 'hide_render', True) for F in (h, o_) for k in 'nf']; bd = mat('band', (.62, .55, .20), .02); band = new(tube(), bd, c, fid())
    gd = Grip('dh', c, MATS['dadB'], wrap=mat('tape', TAPE, .03)); tp = Taped(dad, c); dad.hand['n'].hide_render = True; tw = [Limb(5, cloth('towel', (.78, .77, .74)), c, i) for i in [fid()] for _ in range(4)]
    girl = op.Fig('girl', c, **{**op.GIRL, 'emit': .05}); hair = op.Hair(c, sc=.97); gset = set()
    gobj = [o for F in (girl,) for o in c.objects if o.name.startswith('x')]
    crowd = []; i = 0
    for y, n_, st in ((3.35, 9, .6), (3.95, 9, .62), (4.5, 9, .62)):
        for k in range(n_): i += 1; crowd.append(fan(c, (k - (n_ - 1) / 2) * st + (.3 if y == 3.95 else 0) + rn.uniform(-.08, .08), y, i, rn, -PI / 2, i % 4 == 0, .8))
    for sx in (-1, 1):
        for x in (3.35, 3.95, 4.55):
            for y in (-.3, .5, 1.3, 2.1): i += 1; crowd.append(fan(c, sx * x + (.42 if sx > 0 else 0), y + rn.uniform(-.1, .1), i, rn, PI if sx > 0 else 0, i % 5 == 0, .7))
    front = [fan(c, x, y, 90 + k, rn, PI / 2, False, .45) for k, (x, y) in enumerate(((-1.75, -4.3), (1.95, -4.5), (-2.5, -3.6), (2.8, -3.6)))]; crowd += front
    fb = Batch(c, 62); [fb.tube((-3.4, -3.9, z), (3.4, -3.9, z), .022, ir, 10) for z in (.98, .2)]; [fb.tube((-3.4 + k * .17, -3.9, .2), (-3.4 + k * .17, -3.9, .98), .009, ir, 6) for k in range(41)]; fb.done()
    # soft bounce from the white canvas and a front follow light under the balcony
    fl = light('AREA', (-1.0, -5.5, 3.6), (.4, 0, 1.9), 85, (.80, .86, 1), 2.6, c); fl.visible_glossy = False; wrm = light('AREA', (0, 5.0, 4.6), (.4, 0, 2.0), 160, (1, .52, .40), 3.0, c); wrm.visible_glossy = False
    scr = light('AREA', (0, 7.6, 5.0), (.3, 0, 2.3), 0, (1, .62, .34), 4.0, c); scr.visible_glossy = False   # the big screen lights his face
    amber = [(q, q.data.energy) for q in c.objects if q.type == 'LIGHT' and q.data.energy > 1 and 4 < q.location.y < 5.5 and 2.5 < q.location.z < 4.2]
    floor = lambda x, y: RH
    def mgf(): b_ = Batch(c, fid()); m_ = gloss('mguard', (.92, .92, .95), .25, .05); b_.path([V((.045 * math.cos(q * PI / 8), .055 * math.sin(q * PI / 8) - .02, 0)) for q in range(9)], .017, m_, 10); [b_.blob((.045 * math.cos(q * PI / 8), .055 * math.sin(q * PI / 8) - .02, 0), .017, m_, 8) for q in range(9)]; b_.done()
    mgo = group(c, mgf, (0, 0, 0))
    def slow(r): return r if r < 45.6 else 45.6 + (r - 45.6) * .22 if r < 48 else 45.6 + 2.4 * .22 + (r - 48)
    def cam_at(r):
        g0 = tors('h', 32)[2]; gp = guard('h', 32, 'n')
        L = Sp(r, (32, (gp.x - .36, -.50, gp.z + .04)), (32.35, (-.05, -1.95, 2.46)), (33, (-.10, -3.3, 2.42)), (34, (-.75, -5.9, 2.85)), (35, (-.6, -6.3, 2.75)), (36.4, (.75, -5.0, 2.25)), (37.5, (1.55, -4.1, 2.0)), (39, (1.7, -3.9, 1.85)), (40.2, (1.05, -4.3, 1.95)), (41.5, (.10, -4.2, 2.25)), (43, (-.15, -3.7, 2.25)), (44.2, (.15, -3.9, 2.0)), (45, (.85, -3.8, 1.65)), (45.8, (1.25, -4.0, 1.38)), (46.9, (1.05, -4.1, 1.30)), (47.5, (1.12, -3.35, 1.55)), (48, (1.35, -2.55, 1.88)), (48.35, (1.15, -3.2, 1.75)), (49, (.75, -4.4, 1.6)), (50, (.0, -4.0, 1.42)), (50.4, (-.35, -4.5, 1.5)), (51, (-.62, -5.0, 1.7)), (52, (-.72, -6.5, 1.98)), (52.6, (-.30, -6.45, 2.0)), (53.2, (.12, -6.1, 2.04)), (54, (.27, -5.75, 2.08)), (58, (.25, -5.15, 2.14)))
        T = Sp(r, (32, tuple(gp)), (32.35, (.12, -.06, 2.42)), (33, (.02, 0, 2.24)), (34, (.05, 0, 2.85)), (35, (.05, 0, 2.75)), (36.4, (.15, 0, 2.05)), (37.5, (.05, 0, 2.0)), (39, (-.08, 0, 2.0)), (40.2, (.22, 0, 2.0)), (41.5, (.95, 0, 1.98)), (43, (1.32, 0, 2.02)), (44.2, (1.05, 0, 2.0)), (45, (1.05, 0, 2.05)), (45.8, (1.35, 0, 1.95)), (46.9, (1.68, 0, 1.92)), (47.5, (1.90, -.05, 1.98)), (48, (2.06, -.06, 2.06)), (48.35, (1.95, -.05, 1.88)), (49, (1.35, 0, 1.84)), (50, (.14, 0, 2.12)), (50.4, (-.08, 0, 2.15)), (50.7, (-.40, 0, 1.95)), (51, (-.92, 0, 1.72)), (52, (-.10, 0, 1.98)), (52.6, (.06, 0, 1.98)), (53.2, (.18, .6, 2.45)), (54, (.12, 3.0, 3.42)), (58, (.08, 3.0, 3.52)))
        f = Sp(r, (32, 38.), (32.35, 47.), (33, 41.), (34, 52.), (35, 50.), (36.4, 38.), (37.5, 39.), (39, 38.), (40.2, 36.), (41.5, 38.), (43, 41.), (44.2, 41.), (45, 38.), (45.8, 40.), (46.9, 41.), (47.5, 33.), (48, 23.), (48.35, 34.), (49, 44.), (50, 38.), (50.4, 53.), (51, 51.), (52, 42.), (52.6, 41.), (53.2, 40.), (54, 36.), (58, 30.))
        ro = Sp(r, (32, 0.), (33, -3.), (35, 0.), (39, 3.), (41.5, 0.), (44.5, 0.), (45, 4.), (46.9, 6.), (48, 9.), (48.4, -3.), (49.4, 3.), (50, -5.), (50.6, -3.), (51, 2.), (52, 0.), (58, 0.))
        for q, k in ((33, .05), (35, .03), (36, .025), (37, .025), (37.5, .025), (38, .03), (39, .05), (40, .03), (40.5, .03), (41, .03), (42, .02), (42.5, .02), (43, .025), (43.5, .025), (45, .07), (48, .06), (50, .10), (51, .07), (54, .03)): f *= 1 - k * math.exp(-(r - q) * 6) * (r >= q)
        for q in (45.6, 46.2, 46.9, 47.4): f *= 1 - .02 * math.exp(-(r - q) * 6) * (r >= q)
        return L, T, f, ro
    tears = Tears(c)
    LF = lambda Q: .19 * K(Q, (84.35, 0.), (85.05, 1.)) + .008 * math.sin((Q - 85) * PI) * K(Q, (85., 0.), (85.6, 1.))   # dad lifts him off the floor
    HS = ([(81.5, 81.92, -.52, 0.), (82.34, 82.76, .06, 0.), (83.2, 83.5, .20, 0.)], [(81.92, 82.34, -.24, 0.), (82.76, 83.2, .34, 0.)])
    def cry_h(Q):
        """he sees BOY: breaks down, then runs into dad's arms"""
        if Q < 81.5:
            s_ = K(Q, (78.6, 0.), (79.6, 1.)); sob = 1.8 * s_ * math.sin(Q * 11) * (.6 + .4 * math.sin(Q * 2.3)); dn = K(Q, (79.8, 0.), (80.9, 1.)); hip = (.36, .845 - .02 * dn); o = V((.36, 0, RH + hip[1])); up_ = .30 * K(Q, (80.4, 0.), (81.3, 1.)); return h.pose(P(lean=2 + 7 * dn + .5 * sob, nk=-16 + 34 * dn + sob, **legs(hip, (.31, 0.), (.44, 0.), PI / 2, 1.0)), (.36, 0), PI / 2, rz=RH + hip[1], nh=tuple(o + V((.25, .08 + .1 * up_, -.03 + up_ * .5))), fh=tuple(o + V((-.25, .08 + .1 * up_, -.03 + up_ * .5))), breath=0)
        cl = K(Q, (83.0, 0.), (83.75, 1.)); x = Sp(Q, (81.4, -1.02), (82.2, -.55), (83.0, .02), (83.6, .27), (84.1, .24), (90, .24)); hip = (x, .83 - .02 * math.cos((Q - 81.5) * 2 * PI / .84) * (1 - cl)); nf, ff = steps(Q, -1.15, HS[0], h=.12), steps(Q, -.85, HS[1], h=.12); sob = 1.3 * cl * math.sin(Q * 10) * math.exp(-max(0, Q - 86) * .8)
        lf = LF(Q); hip = (hip[0], hip[1] + lf); sg = lf / .19; nf = (nf[0] - (.13 + .03 * math.sin(Q * 2.2)) * sg, nf[1] + lf + .05 * sg); ff = (ff[0] - (.03 - .03 * math.sin(Q * 2.2 + .6)) * sg, ff[1] + lf + .01 * sg)
        o = V((x, -.07 * cl, RH + hip[1])); sw = math.sin((Q - 81.5) * PI / .84); run = lambda s: o + V((.20 + .20 * s * sw, -.17 if s > 0 else .17, .40 + .06 * s * sw)); b1, b2 = DB(Q) + V((.13, -.17, -.17 + .6 * lf)), DB(Q) + V((.15, .13, -.30 + .6 * lf)); return h.pose(P(lean=19 - 6 * cl + sob * .5, nk=-10 + 26 * cl + sob, **legs(hip, nf, ff, 0., 1.0)), (x, -.07 * cl), 0, rz=RH + hip[1], nh=tuple(run(1).lerp(b1, cl)), fh=tuple(run(-1).lerp(b2, cl)), breath=0)
    DP = lambda Q: (Sp(Q, (81.4, .80), (83.3, .78), (83.7, .86), (84.2, .80), (90, .80)), Sp(Q, (81.4, 2.), (83.2, 6.), (83.7, -2.), (84.3, 11.), (85.05, 2.), (90, 3.5)))
    def DB(Q): x, l = DP(Q); return V((x - math.sin(l * D) * .55, .09, RH + .885 + math.cos(l * D) * .55))
    def cry_d(Q):
        x, l = DP(Q); cl = K(Q, (83.15, 0.), (83.95, 1.)); hx_, hl = Sp(Q, (81.4, -1.02), (83.6, .27), (84.1, .24), (90, .24)), 13.; nk_ = V((hx_ + .12, -.07, RH + .83 + .50 + LF(Q))); o = V((x, .09, RH + .885)); pat = .035 * max(math.exp(-abs(Q - q) * 7) for q in (85, 86, 87)); op_ = K(Q, (81.6, .35), (82.5, 1.))
        a = o + V((-.36, -.32 * op_, .40 + .08 * op_)); b = o + V((-.36, .32 * op_, .42 + .08 * op_)); return dad.pose(P(lean=l, nk=2 + 12 * cl, **legs((x, .885), (x - .04, 0.), (x + .16, 0.), PI, 1.06)), (x, .09), PI, rz=RH + .885, nh=tuple(a.lerp(nk_ + V((-.13 - pat, -.18, -.16)), cl)), fh=tuple(b.lerp(nk_ + V((-.14, .13, -.30)), cl)), breath=.6)
    # blood: thrown by the big hits, dripping from his brow, staying on the canvas. TA = seconds with the slow motion in them
    TA = lambda Q: slow(W(Q)) * BEAT; bm_ = gloss('bloodw', (.42, .006, .012), .08, .02); BK = Blood3D(c, bm_, RH, (-XR, XR, YF, YB), gloss('bloodf', (.24, .006, .010), .16, .0)); cut = Cut(c, bm_)
    for i_, (q, w, d_, n_, v_, sp_) in enumerate(((38, 'o', (-1, -.15, .45), 14, 2.4, .5), (43, 'o', (-1, -.3, .4), 8, 2.0, .5), (43.5, 'o', (-1, -.2, .6), 10, 2.2, .5), (45, 'h', (.6, -.5, .6), 8, 1.6, .5), (47, 'o', (-1, -.25, .7), 34, 3.4, .5), (49, 'h', (1, -.35, .5), 22, 2.8, .5), (49.5, 'h', (1, -.2, .7), 24, 3.0, .5), (50, 'h', (.5, -.5, .4), 10, 1.8, .6), (60, 'h', (1, -.25, .75), 80, 4.4, .5), (63.75, 'h', (.4, -.3, .7), 18, 1.9, .7), (68, 'o', (-.55, -.25, 1.), 80, 4.6, .45), (71.02, 'o', (-.1, -.4, 1.), 22, 1.7, .8))):
        sg = 1 if w == 'h' else -1; BK.burst(TA(q), tors(w, W(q))[2] + V((-sg * .10, -.13, 0)), d_, n_, v_, 40 + i_, sp_, .017 if n_ < 30 else .023)
    for q in [50.2, 58.55, 58.9, 59.2, 64.6, 65.4, 66.2, 66.9, 67.5, 70.2, 71.6, 72.4, 73.1, 73.7, 75, 76, 77.2]:
        yw_ = K(W(q), (51.7, PI), (52.6, PI / 2)); hd_ = tors('h', W(q))[2]; BK.drip(TA(q), hd_ + V((math.cos(yw_) * .10 + math.sin(yw_) * -.05, math.sin(yw_) * .10 - (.06 if q < 71 else 0), -.135)))
    BK.done()
    def cam_q(q, r):
        i = shot_i(q)
        if i < 0:
            lo, tg, fv, ro = cam_at(r); lo, tg = V(lo), V(tg); w = K(q, (36.25, 0.), (36.8, 1.), (37.85, .8), (38.4, 0.)) if q < 39 else 0.; o_ = V((.32 * w, -.35 * w, 0)); return lo + o_, tg + V((o_.x, 0, 0)), fv, ro   # both of them in the picture from the start
        s_ = SHOT[i]; n = q - s_[0]; az = s_[1] + 4 * n * (1 if (i + (q >= 59.3)) % 2 else -1); ds = s_[2] * (1 - s_[7] * n); tg = V((s_[4][0], s_[4][1], RH + s_[4][2]))
        if q < 52: tg.x = .15 * tg.x + .85 * sum((h_hip(W(max(s_[0], q + .15 * j_)))[0] + o_hip(W(max(s_[0], q + .15 * j_)))[0]) / 2 for j_ in range(-3, 4)) / 7 + .06; ds = max(ds * 1.05, .95 + 1.75 * abs(h_hip(r)[0] - o_hip(r)[0]))   # both men in the picture, so the wind-up is seen
        fv, ro = s_[5], s_[6]
        for r0, h0 in QH.items():
            if 0 <= q - h0 < 1.5 and r0 not in (36, 42, 42.5, 43, 43.5): ds *= 1 - (.13 if r0 in (39, 45, 50) else .08) * math.exp(-(q - h0) * 7)
        for h0, h1, dx_, dd in ((49., 50., .30, .45), (60., 61.7, .55, .35)):   # he gets knocked to the side: the camera goes with him, his head stays in the picture
            if h0 - .05 < q < h1: w = K(q, (h0 - .05, 0.), (h0 + .14, 1., 'o')); tg.x += dx_ * w; ds += dd * w
        if 60.2 < q < 61.7: w = K(q, (60.27, 0.), (60.7, 1., 'o')); ds += .7 * w - .12 * (q - 60.2)
        if 68.2 < q < 70.6: w = K(q, (68.27, 0.), (68.7, 1., 'o')); ds += 1.75 * w + .08 * (q - 68.2); tg = tg + V((-.58 * w - .05 * (q - 68.2), 0, .12 * w))
        if q >= 81.5: w = K(q, (83.6, 0.), (89.5, 1.)); ds = 3.7 - 1.12 * w - .05 * (q - 81.5); tg = tg.lerp(V((.34, 0, RH + 1.22)), w); az = -7 + 9 * w; tg.z += .55 * LF(q)
        ph = az * D; lo = tg + V((math.sin(ph) * ds, -math.cos(ph) * ds, s_[3])); lo.z = max(RH + .14, lo.z); return lo, tg, fv, ro
    # the hug: the hall answers with its phone lights, gold paper comes down on him this time
    lamp = mat('phonel', (1, .93, .80), 9, 1); lr = random.Random(77); PHL = []; GOLD = [gloss('goldp%d' % i, q, .25, .55) for i, q in enumerate(((1, .70, .22), (1, .86, .55), (.95, .45, .16)))]; PAP = []
    for i in range(90): o = new(ball(), lamp, c, 999); o.visible_shadow = False; PHL.append((o, V((lr.uniform(-3.8, 3.8), lr.choice((3.05, 3.65, 4.2, 4.8, 5.4)), lr.uniform(1.75, 2.5))), 82. + 4. * lr.random() ** 1.3, lr.uniform(0, 6.3), lr.uniform(.020, .040)))
    qm = bpy.data.meshes.new('paper'); qm.from_pydata([(-1, 0, -.6), (1, 0, -.6), (1, .25, .6), (-1, .25, .6)], [], [(0, 1, 2, 3)])
    for i in range(300): o = bpy.data.objects.new('paper', qm.copy()); o.data.materials.append(GOLD[i % 3]); o.pass_index = 999; c.objects.link(o); PAP.append((o, lr.uniform(-1.9, 2.3), lr.uniform(.18, 2.9), lr.uniform(0, 3.4), lr.uniform(.42, .72), [lr.uniform(0, 6.3) for _ in range(3)], lr.uniform(.014, .027)))
    def party(Q):
        for o, p, q0, ph, z in PHL: w = max(0., min(1., (Q - q0) / .25)) if Q >= 81.5 else 0.; o.hide_render = w <= 0; o.matrix_world = Matrix.Translation(p + V((.05 * math.sin(Q * 1.57 + ph * .3), 0, .02 * math.sin(Q * PI + ph)))) @ Matrix.Scale(z * w + 1e-5, 4)
        for o, x, y, z0, sp, a, z in PAP:
            t_ = (Q - 83.75) * BEAT; h_ = 3.05 + z0 - sp * 1.15 * t_ - 1.2 * (1 - math.exp(-max(0, t_) * 2.2)); o.hide_render = t_ < 0 or h_ < .012; o.matrix_world = Matrix.Translation((x + .10 * math.sin(t_ * 2.6 + a[0]), y + .07 * math.sin(t_ * 2.1 + a[1]), RH + h_)) @ Matrix.Rotation(a[2] + t_ * (3 + a[0] * .5), 4, 'X') @ Matrix.Rotation(a[1] + t_ * 1.7, 4, 'Z') @ Matrix.Scale(z, 4)
    clear = {}
    def in_lens(i, side):   # does a shot start at that front corner? decided once per shot, so nothing pops during it
        if (i, side) not in clear: q = SHOT[i][0] + .3; p = cam_q(q, W(q))[0]; clear[i, side] = p.x * (1 if side else -1) > 1.25 and p.y < .4
        return clear[i, side]
    def upd(t, a):
        Q = rr(t); r = W(Q); figs = {}
        for side in (0, 1):
            seen = shot_i(Q) < 0 or not in_lens(shot_i(Q), side)
            for o in corners[side] + ([L.o for L in right] if side else []): o.visible_camera = seen
        party(Q)
        # him
        (x, z), nf, ff = h_hip(r), *h_feet(r); toes = {}
        if r < 45: a_, b_ = foot_fx('h', r); nf, ff = (nf[0] + a_[0], nf[1] + a_[1]), (ff[0] + b_[0], ff[1] + b_[1]); toes = dict(ntoe=a_[2], ftoe=b_[2])
        yaw = K(r, (51.7, PI), (52.6, PI / 2 + .002));   # never exactly 90 degrees: there near and far arm change sides and cross behind his back
        nh, fh = h_hands(r); J = cry_h(Q) if Q >= 78 else h.pose(P(lean=h_lean(r) + (1.6 * math.sin((r - 51) * 2 * PI * .5) if r > 51 else 0), nk=h_nk(r), tw=drive('h', r)[0], **toes, **legs((x, z), nf, ff, yaw, 1.0)), (x, 0), yaw, rz=RH + z, nh=tuple(nh), fh=tuple(fh), breath=0); BK(TA(Q)); cut(J['head'], J['neck'], yaw if Q < 78 else PI / 2 if Q < 81.5 else 0., (Q - 49) * BEAT * (.5 if Q < 60 else 1)); figs['hero'] = h; free = Q >= 81.5; [setattr(h.hand[k], 'hide_render', True) for k in 'nf']; tears(J['head'], PI / 2 if Q < 81.5 else 0., (Q - 78.5) if Q < 81.5 else Q - 81.0, 78.5 <= Q < 81.5, .0)
        [G_['h', k].put(J[k + 'h'], J[k + 'e'], side=(0, -1 if k == 'n' else 1, .3)) for k in 'nf']
        # him over there
        (ox, oz), nf, ff = o_hip(r), *o_feet(r); toeo = {}
        if r < 50: a_, b_ = foot_fx('o', r); q_ = K(r, (49.6, 1.), (49.95, 0.)); nf, ff = (nf[0] + a_[0] * q_, nf[1] + a_[1] * q_), (ff[0] + b_[0] * q_, ff[1] + b_[1] * q_); toeo = dict(ntoe=a_[2] * q_, ftoe=b_[2] * q_)
        on, of = o_hands(r); Jo = o_.pose(P(lean=o_lean(r) + (1.2 * math.sin(r * 2) if r > 51.8 else 0), nk=o_nk(r), tw=drive('o', r)[0], **toeo, **legs((ox, oz), nf, ff, 0., 1.18)), (ox, 0), 0, rz=RH + oz, nh=tuple(on), fh=tuple(of), breath=0); figs['opp'] = o_
        [G_['o', k].put(Jo[k + 'h'], Jo[k + 'e'], side=(0, -1 if k == 'n' else 1, .3)) for k in 'nf']; ax = (V(Jo['neck']) - V(Jo['hip'])).normalized(); along(band, V(Jo['hip']) + ax * .02, V(Jo['hip']) + ax * .085, .145, .160)
        # dad at the corner, one step from him the whole fight
        dx_ = Sp(r, (32, 2.62), (45.2, 2.62), (46.4, 2.58), (47, 2.60), (48, 2.72), (60, 2.72)); dl = Sp(r, (32, 8.), (41, 10.), (42, 16.), (45, 8.), (45.7, 14.), (46.5, 21.), (47.0, 20.), (47.6, 6.), (48, 2.), (49.2, 8.), (50, -4.), (51, -6.), (52, 2.), (60, 2.)); dy = .72; dz = Sp(r, (32, .885), (45.8, .885), (46.5, .83), (47, .83), (47.8, .89), (60, .89)); hop = .10 * abs(math.sin((r - 50) * PI)) * K(r, (50, 0.), (50.3, 1.), (52.6, 1.), (53, 0.)); dh = V((dx_, dy, RH + dz + hop)); beat_ = .02 * math.sin(r * 2 * PI)
        n_ = dh + V(Sp(r, (32, (-.30, -.16, .48)), (45.2, (-.30, -.16, .48)), (45.8, (-.40, -.2, .60)), (46.5, (-.54, -.42, .64)), (46.95, (-.59, -.43, .60)), (47.6, (-.17, -.20, .36)), (49.3, (-.17, -.20, .36)), (50, (-.12, -.22, 1.02)), (52, (-.12, -.22, 1.0)), (53, (-.17, -.20, .36)), (60, (-.17, -.20, .36)))) + V((0, 0, beat_ * (r < 45)))
        Jd = cry_d(Q) if free else dad.pose(P(lean=dl, nk=Sp(r, (32, 4.), (46.5, -8.), (47.6, 14.), (49, 4.), (60, 0.)), **legs((dx_, dz + hop), (dx_ - .15, hop), (dx_ + .10, hop), PI, 1.06)), (dx_, dy), PI, rz=RH + dz + hop, nh=tuple(n_), fh=tuple(dh + V((-.12, .2, .12))), breath=.8); figs['dad'] = dad; dw = V(Jd['nh']); fa = (dw - V(Jd['ne'])).normalized(); cl = Sp(r, (32, .95), (45.7, .95), (46.3, .12), (46.9, .12), (47.25, 1.), (60, 1.)); sd = V((0, -1, 0)) - fa * -fa.y; sd = sd.normalized() if sd.length > .1 else V((0, 0, 1)); ax_ = fa.cross(sd).normalized(); gd.wrap(dw + fa * .10, ax_, -fa, sd, .035, dw, cl, tip=fa); gd.fine(False); tp.put(dw, -fa, V(Jd['ne']), V(Jd['ns']), r)
        sh_ = V(Jd['neck']) + V((-.02, -.10, .03)); [L.put([sh_ + V((.10, .035 * q, -.17)), sh_ + V((.07, .035 * q, .0)), sh_ + V((0, .035 * q, .045)), sh_ + V((-.075, .035 * q - .01, -.04)), sh_ + V((-.115, .035 * q - .02, -.27 + .012 * (q % 2)))], .021) for q, L in enumerate(tw)]
        # ropes: pushed by his back, dragged by his arm, swinging out afterwards
        hip, nk_, hd = V(J['hip']), V(J['neck']), V(J['head']); hook = 47.97 <= r < 49.3
        for k, L in enumerate(right):
            zz = RH + RZ[k]; dx = dz_ = 0.
            for p, q, rad in ((hip, nk_, .135), (nk_, hd, .15)):
                if min(p.z, q.z) - .08 < zz < max(p.z, q.z) + .10: w = max(0, min(1, (zz - p.z) / ((q.z - p.z) or 1e-3))); dx = max(dx, p.x + (q.x - p.x) * w + rad + .02 - XR)
            wob = 0.
            for r0, A in ((43.65, .05), (49.3, .16)): q = (r - r0) * BEAT; wob += A * math.exp(-q * 4.2) * math.cos(q * 2 * PI * 4.6 + k * .5) * (q > 0) * min(1, q / .05)
            if hook and k == 2: p = V(J['ne']).lerp(V(J['nh']), .52); dx, dz_ = p.x - XR, p.z - .078 - zz
            put_rope(L, k, -.08, max(-.05, dx) if hook and k == 2 else max(0, dx), dz_, wob)
        # canvas gives under the fall
        co = [];
        def wave(d, tau, A): return -A * math.exp(-tau * 5) * math.exp(-max(0, d - tau * 5.5) * 2.2) * math.cos(d * 7 - tau * 26) * min(1, tau / .03) if tau > 0 else 0
        t1, t2 = (r - 51) * BEAT, (r - 48.15) * BEAT; press = .035 * (min(1, max(0, t1) / .04) if r < 60 else 0)
        for X, Y, Z__ in base:
            e = min(1, (min(X - base[0][0], base[-1][0] - X, Y - base[0][1], base[-1][1] - Y)) / .5); dz_ = 0
            if e > 0: dz_ = e * (wave(math.hypot(X + 1.1, Y), t1, .075) + wave(math.hypot(X - .8, Y), t2, .02) - press * math.exp(-((X + 1.15) ** 2 / .35 + Y * Y / .12)))
            co += (X, Y, Z__ + dz_)
        me.vertices.foreach_set('co', co); me.update()
        # crowd: small nods on the beat, up in the air when the champion goes down
        big = K(r, (50.6, 0.), (51, 1.), (57, .75)); e_ = K(r, (32, .7), (45, .6), (45.7, .05), (48, .1), (48.3, .8), (50, 1.))
        for O, ph in crowd: dz_ = (.035 * e_ + .13 * big * (.6 + .4 * ph)) * abs(math.sin((r + ph * .22) * PI)); [setattr(q, 'location', (l.x, l.y, l.z + dz_)) for q, l in O]
        [setattr(q, 'hide_render', 44.5 < r < 51.9) for O, _ in front for q, l in O]
        # the girl at the barrier
        if False:
            gx, gy, gz = -.30, -4.75, .42; kr = K(r, (51.9, .2), (52.7, 1.)); kd = K(r, (52.95, 0.), (53.6, 1.)); gw = .62; Jg = girl.pose(P(lean=6 + 9 * kr, nk=-8, nth=3, nkn=4, fth=-3, fkn=3), (gx, gy), gw, rz=gz + .80, nh=(gx + .36 + .22 * kr, gy + .22 + .18 * kr, gz + 1.36 + .12 * kr - .62 * kd), fh=(gx + .22, gy + .30, gz + .98)); hair.put(Jg, (math.cos(gw), math.sin(gw), 0), .05); figs['girl'] = girl
        else: Jg = girl.pose(P(), (0, 0), 0, rz=-40); hair.put(Jg, (1, 0, 0), 0)
        # the screen
        live = Q >= 73.99; [setattr(q, 'hide_render', live) for q in pic]; [setattr(q, 'hide_render', not live) for q in booth]; bl1.data.energy, bl2.data.energy = (26, 25) if live else (0, 0); sl.data.color = (1, .74, .5) if live else (1, .5, .42)
        if live:
            up = Sp(r, (53.9, -1.5), (54.15, -.75), (54.5, .10), (54.8, -.03), (55.1, 0.), (56, .02), (56.25, .09), (56.6, 0.), (57, .02), (57.25, .08), (57.6, 0.), (60, 0.)); ti = .025 * math.sin(r * 1.7) + Sp(r, (53.9, .12), (54.6, -.04), (55.2, 0.), (60, 0.)); C = V((0, 8.98, 5.44 + up)); sgS(C, (0, ti, 0)); rot = Matrix.Rotation(ti, 3, 'Y'); hz = 6.02; q = lambda x: C + rot @ V((x, .10, SHH / 2 - .08))
            Js = dS.pose(P(lean=2, nk=2 + 4 * math.sin(r * PI) * (r > 55), nth=2, fth=-2), (0, 9.52), -PI / 2, rz=5.56 + .35 * min(0, up), nh=tuple(q(-.98)), fh=tuple(q(.98)), breath=1.0); [W_.put(Js[k + 'h'], Js[k + 'e'], 2.3) for W_, k in zip(wS, 'nf')]
        [setattr(o, 'hide_render', o.hide_render or free) for o in dSo]
        # light
        h_ = K(r, (45.0, 1.), (45.7, .62), (47.95, .55), (48, 1.15), (48.6, 1.)); fin = K(r, (53.2, 1.), (54.2, .42)); hit = sum(math.exp(-(r - q) * 5) * (r >= q) for q in (33, 39, 45, 48, 50, 51)) * .22
        for L_, e in zip(RL, RE): L_.data.energy = e * h_ * fin * (1 + hit) * (.22 if 78 <= Q < 81.5 else .11 if 71.9 <= Q < 74 else 1)   # face shots: less of the same lamp, so the skin keeps its shape
        for q, e in amber: q.data.energy = e * (.05 if 71.9 <= Q < 74 or 78 <= Q < 81.5 else .35)
        fl.data.energy = 7; wrm.data.energy = 0; sl.data.energy = (420 if Q < 78 else 60) if live else 60; scr.data.energy = 26 * K(Q, (73.95, 0.), (74.1, 1.))
        loc, tg, fv, ro = cam_q(Q, r); near = 0. if Q >= 78 or shot_i(Q) in (0, 2, 4) else .10 if shot_i(Q) >= 0 else Sp(r, (32, 0.), (33.2, .0), (34, .75), (35.2, .75), (36.2, .10), (45, .08), (45.5, 0.), (51.3, 0.), (52, .5), (53, .3), (53.8, 0.), (60, 0.))
        for o, al in fr: o.hide_render = True   # painted instead, see ghost_rope
        # sweat: thrown off by every hit, hanging in the light while he falls
        sm = Storm([(V(q.location), WHT, 5.0) for q in RL] + [(V((x, -1.2, 3.0)), WHT, 1.2) for x in (-.6, 1.4)], floor, n=0, amb=(.6, .62, .7)); sk = []
        for q, w, k in ((33, 'o', .5), (35, 'o', .15), (36, 'h', .2), (37, 'o', .22), (37.5, 'o', .25), (38, 'h', .2), (39, 'o', .55), (40, 'h', .25), (40.5, 'h', .3), (41, 'h', .2), (42.5, 'h', .15), (43.5, 'h', .2), (45, 'h', 1.0), (48.02, 'r', .8), (50, 'o', 1.1), (51.03, 'c', .7)):
            age = (slow(r) - slow(q)) * BEAT
            if 0 <= age < .5 and r - q < 3: p = V(J['nh']) if w == 'r' else V((-1.2, -.1, RH + .06)) if w == 'c' else tors(w, q)[2] + V((0, -.1, .02)); sk.append((p, age + .02, k * (1 - age / .55)))
        kbar = K(r, (45.6, 0.), (45.72, .16, 'o'), (46.2, .16), (46.32, .28, 'o'), (46.9, .28), (47.02, .38, 'o'), (47.4, .38), (47.52, .52, 'o'), (47.98, .52), (48.0, .30), (48.14, 0., 'o'))
        pre = [lambda path: [ghost_rope(path, (-XR, YF, RH + z_), (XR, YF, RH + z_), .021, q_, near) for z_, q_ in zip(RZ, ((92, 104, 190), (196, 194, 198), (176, 22, 30)))], lambda path: sm.paint(path, t, V(loc), [], shock=sk)]; post = [lambda path: shatter.lids(path, kbar)]
        if r > 51.8 and r < 54: post.insert(0, lambda path: None)
        for q, k in ((33, .6), (35, .4), (37, .45), (37.5, .5), (38, .5), (39, .8), (40, .4), (40.5, .45), (41, .5), (45, 1.), (48, 1.), (50, 1.)):
            n_ = Q - QH[q]; fi = int(round(n_ * BEAT * 30)); fl_n = {33: 2, 39: 3, 45: 4, 50: 4}.get(q, 0)
            if n_ > -.02 and n_ < .6:
                who = 'o' if q in (33, 35, 37, 37.5, 39, 50) else 'h'; sgn = 1 if who == 'h' else -1; P0 = V(J['nh']) if q == 48 else (tors(who, r)[2] if q not in (35, 38, 41) else tors(who, r)[0].lerp(tors(who, r)[1], .55)) - V((sgn * .16, .1, 0))
                if fi < fl_n: pre.append(keepz); post.append(lambda path, P0=P0, fi=fi, q=q: manga2(path, proj(P0), FAR, seed=int(q * 2) + fi, flip=fi % 2, rad=.10 + .13 * fi))
                else: fi - fl_n < 5 and q != 48 and post.append(lambda path, P0=P0, fi=fi - fl_n, q=q, k=k, sgn=sgn: splat(path, proj(P0), fi, (.55 + .8 * k) * 2.1 / DS, int(q * 2), dirx=sgn * SX)); post.append(lambda path, k=k, P0=P0, n_=n_: smack(path, n_ + .07, proj(P0), k * .8))
        FAR = (V(loc) - V(tg)).length + 1.5; DS = max(1., FAR - 1.5); SX = 1 if tg[1] - loc[1] > 0 else -1
        fxl = []
        for i_, (q, w, k_, kind, cv) in enumerate(HITS):
            if -.11 < r - q < .035 and r > 32.6: fxl.append(lambda p, q=q, w=w, k_=k_, i_=i_: rip(p, [(h_hands(r - .15 + .15 * j / 7)[0 if k_ == 'n' else 1] if w == 'h' else o_hands(r - .15 + .15 * j / 7)[0 if k_ == 'n' else 1]) for j in range(8)], .115 if w == 'h' else .135, 1.15 if q in (33, 39, 45, 50) else .7, seed=i_ + 1))
        for q, p_, k_, d_ in ((48.3, (.95, -.1, RH + .03), .5, (0, -.3, .5)), (51, (-1.15, -.12, RH + .03), .30, (0, -.4, .12))):
            if 0 <= (r - q) * BEAT < 1.3: fxl.append(lambda p, q=q, p_=p_, k_=k_, d_=d_: dust(p, p_, (r - q) * BEAT, k_, d_, (.50, .50, .55), T=1.3, spread=1.1))
        for q, w, k_ in ((45, 'h', .5), (50, 'o', .6)):
            if 0 <= (r - q) * BEAT < .6: fxl.append(lambda p, q=q, w=w, k_=k_: drops(p, tors(w, q)[2] + V((0, -.12, -.03)), (slow(r) - slow(q)) * BEAT, k_, (1 if w == 'h' else -1, -.2, .5)))
        post = fxl + post; gt = (r - 50) * BEAT   # his mouthguard flies out and spins in the light
        mgo(V(tors('o', 50)[2]) + V((-.10 - .95 * gt, -.16 - .55 * gt, .02 + 3.3 * gt - 4.0 * gt * gt)) if 0 <= gt < .32 else V((0, 0, -40)), (gt * 9, gt * 13, .4))
        dist = (V(loc) - V((tg[0], 0, tg[2]))).length; foc = Sp(r, (32, 1.6), (33.5, dist + 1.4), (47, dist + 1.4), (48, dist + 1.0), (49, dist + 1.5), (60, dist + 1.6)) if r < 53.4 else 60 if Q < 78 else dist + 1.2; bl = Sp(r, (32, 3.), (33.5, 1.6), (47, 1.8), (48, 5.), (49, 2.), (52, 1.6), (53.3, .8), (60, .0)) if Q < 78 else 4.0
        shake = kick(t, [bt_(QH[q]) for q in (33, 35, 38, 39, 41, 45)], .03, 18, 9) + kick(t, [bt_(QH[48])], .04, 19, 7) + kick(t, [bt_(QH[50]), bt_(QH[51])], .055, 17, 8)
        halos = [(RL[4].location, .10, WHT, .20)]
        return dict(cam=(tuple(loc), tuple(tg), fv), roll=ro, caps=[], shake=shake, sub=shot_i(Q) + 5, air=dict(halos=halos, focus=foc, blur=bl, top=.86, sat=1.05, gain=1.12), pre=pre, post=post, figs=figs, travel=1 if shot_i(Q) in (-1, -2) and not 47.95 < r < 48.1 else 0)
    return upd
