"""Five second test of the anime punches: beats 15.5 to 28 of the comeback (r = beats after dad's grab), local time 0 = r 15.5."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../dad-calling-end'))
from common import *
from fury import s_fury
for i_, q_ in enumerate(sys.argv):   # --beats=20,20.5 = stills at these beats
    if q_.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round((float(v) - 15.5) * BEAT * 30) / 30) for v in q_[8:].split(','))]
def shifted(c, cam): u = s_fury(c, cam); return lambda t, a: u(t + bt_(15.5), a)
R = Reel(__file__, {'fury': shifted}, max_smear=.0)
if __name__ == '__main__': R.main()
