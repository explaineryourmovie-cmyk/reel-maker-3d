import sys, os
sys.path.insert(0, '/home/user/reel-maker-3d/blender/reels/all-good'); sys.argv = [sys.argv[0]] + sys.argv[1:]
import scene_grind as SG_
from scene_grind import *
from wear import Wear
def mk(mode):
    def fn(c, cam):
        world((.10, .12, .16), .8); b = Batch(c, 1); b.box((0, 2.2, 1.5), (8, .1, 5), paint('tw', (.16, .20, .24)), r=0); b.box((0, 0, -.05), (8, 6, .1), gloss('tf', (.12, .13, .15), .4), r=0); b.done(); light('AREA', (-1.5, -3, 3), (0, 0, 1), 160, (.9, .95, 1), 1.2, c); light('SPOT', (2, 2, 3), (0, 0, 1), 500, (1, .8, .5), .2, c, 60, .5)
        A = []
        for k in range(4): h = Actor('hero%d' % k, c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin((h.name,)); A.append((h, Wear(h, c), k + 1))
        def upd(t, a):
            figs = {}
            for i, (h, w, lv) in enumerate(A):
                x = (-.84 + .56 * i); 
                if mode == 0: J = body(h, (x, 0, .84), -PI / 2 + (.10 if i % 2 else -.15), 4 + 5 * i, 4 + 6 * i, LH=(x + .22, -.30, 1.0 - .06 * i), RH=(x - .22, -.22, .95), LF=(x + .1, 0, 0), RF=(x - .1, 0, 0)); yaw = -PI / 2 + (.10 if i % 2 else -.15)
                else: yaw = PI + .1 if i % 2 else .1; f_ = -1 if i % 2 else 1; J = body(h, (x, 0, .80), yaw, 12, 6, LH=(x + f_ * .35, -.1 * f_ + .02, 1.1), RH=(x + f_ * .30, .1, .9), LF=(x + f_ * .15, .06, 0), RF=(x - f_ * .12, 0, 0))
                w.put(lv, yaw, 0, t, wind=(1.2, 0, .1) if mode and i % 2 else (0, 0, 0)); figs['h%d' % i] = h
            return dict(cam=((0, -4.2, 1.2), (0, 0, .88), 33.), air=dict(focus=4.2, blur=0., top=1, sat=1.05, gain=1.2), figs=figs)
        return upd
    return fn
SG_.SETS[:] = [(0, 1, 'a'), (1, 2, 'b')]; R = Part([(0, 1, 'a'), (1, 2, 'b')], dict(a=mk(0), b=mk(1)), FX)
for i_, q in enumerate(sys.argv):
    if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (math.ceil((AT(float(v)) - .017) * 30) / 30) for v in q[8:].split(','))]
R.main()
