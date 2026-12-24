"""DAD CALLING, comeback + ending. Story and beats: mkplan.py. One file per place: grind.py (yard, one camera round the bag), bedroom.py (gloves + window), ring.py (final fight, girl, dad's sign on the screen)."""
from common import *
def lazy(mod, fn):
    def build(c, cam): return getattr(__import__(mod), fn)(c, cam)
    return build
def s_card(c, cam):
    """last picture, under a second"""
    world((0, 0, 0), 0); rbox((0, 3, 0), (9, .1, 9), mat('blackc', (.004, .004, .006), 0, 1), c, idx=999)
    def upd(t, a): r = rr(t); return dict(cam=((0, -4, 0), (0, 0, 0), 40), air=dict(top=1, blur=0), caps=[('CALL HIM BACK.', (.5, .5), 2.0 * K(r, (58, .94), (58.25, 1.04), (59.5, 1.09, 'l')))], figs={})
    return upd
for i_, q_ in enumerate(sys.argv):   # --beats=26,27.5 = stills at these beats
    if q_.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(bt_(float(v)) * 30) / 30) for v in q_[8:].split(','))]
R = Reel(__file__, {'grind': lazy('grind', 's_grind'), 'bedroom': lazy('bedroom', 's_bedroom'), 'ring': lazy('ring', 's_ring'), 'card': s_card}, max_smear=.0)
if __name__ == '__main__': R.main()
