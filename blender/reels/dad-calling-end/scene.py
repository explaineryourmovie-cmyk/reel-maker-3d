"""DAD CALLING, comeback + ending. Story and beats: mkplan.py. One file per place: grind.py (yard, one camera round the bag), bedroom.py (gloves + window), ring.py (final fight, girl, dad's sign on the screen)."""
from common import *
def lazy(mod, fn):
    def build(c, cam): return getattr(__import__(mod), fn)(c, cam)
    return build
for i_, q_ in enumerate(sys.argv):   # --beats=26,27.5 = stills at these beats
    if q_.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(bt_(float(v)) * 30) / 30) for v in q_[8:].split(','))]
R = Reel(__file__, {'grind': lazy('fury', 's_fury'), 'bedroom': lazy('bedroom', 's_bedroom'), 'ring': lazy('ring', 's_ring')}, max_smear=.0)
if __name__ == '__main__': R.main()
