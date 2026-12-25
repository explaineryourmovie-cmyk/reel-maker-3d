"""two or three of him side by side with different damage: weartest.py --beats=.5,1.5,2.5 --rs 2 --spp 4 --out DIR"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.chdir(sys.path[0])
import scene_grind as SG_
from scene_grind import *
from wear import Wear
def mk(LV, mode):
    def fn(c, cam):
        world((.10, .12, .16), .8); b = Batch(c, 1); b.box((0, 2.2, 1.5), (8, .1, 5), paint('tw', (.16, .20, .24)), r=0); b.box((0, 0, -.05), (8, 6, .1), gloss('tf', (.12, .13, .15), .4), r=0); b.done(); light('AREA', (-1.5, -3, 3), (0, 0, 1), 110, (.9, .95, 1), 1.2, c); light('SPOT', (2, 2, 3), (0, 0, 1), 500, (1, .8, .5), .2, c, 60, .5); A = []
        for k, lv in enumerate(LV): h = Actor('hero%d' % k, c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin((h.name,)); A.append((h, Wear(h, c), lv))
        def upd(t, a):
            figs = {}; n = len(A)
            for i, (h, w, lv) in enumerate(A):
                x = (i - (n - 1) / 2) * .62
                if mode == 0: yaw = -PI / 2 + (.12 if i % 2 else -.15); body(h, (x, 0, .84 - .02 * i), yaw, 2 + 3 * lv, 3 + 5 * lv, LH=(x + .24, -.30, 1.02 - .06 * i), RH=(x - .24, -.24, .95), LF=(x + .1, 0, 0), RF=(x - .1, 0, 0))
                elif mode == 1: yaw = .15 if i % 2 else PI - .15; f_ = 1 if i % 2 else -1; body(h, (x, 0, .80), yaw, 6 + 5 * lv, 6 + 5 * lv, LH=(x + f_ * .34, .16 * f_, .95), RH=(x + f_ * .30, -.16 * f_, 1.05), LF=(x + f_ * .17, .06 * f_, 0), RF=(x - f_ * .14, -.06 * f_, 0))
                w.put(lv, yaw, 0, t, wind=(-1.2 * f_, 0, .1) if mode == 1 and i % 2 else (0, 0, 0), wet=float(mode == 2)); figs['h%d' % i] = h
            return dict(cam=((0, -4.2, 1.15), (0, 0, .82), 25.), air=dict(focus=4.2, blur=0., top=1, sat=1.05, gain=1.15), figs=figs)
        return upd
    return fn
S = [(0, 1, 'a'), (1, 2, 'b'), (2, 3, 'c')]; SG_.SETS[:] = S; R = Part(S, dict(a=mk((1, 2), 0), b=mk((3, 4), 0), c=mk((2, 4), 1)), FX)
for i_, q in enumerate(sys.argv):
    if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (math.ceil((AT(float(v)) - .017) * 30) / 30) for v in q[8:].split(','))]
R.main()
