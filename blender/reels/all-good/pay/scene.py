"""Films only the payday part (scene_pay.py), for clips and checks. All times are the times of the full reel: frame 834 = beat 31, frame 1121 = just before beat 50.
stills: python3 scene.py --beats=31,33.5 --rs 1 --spp 8 --out /tmp/s     his photo of the pay (pics/pay_photo.jpg): python3 scene.py --photo --rs 2 --spp 24"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import scene_pay as SP_
from scene_pay import *
import timing
fr = lambda b: round(round(at_(float(b)) * 30) / 30, 4)
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % fr(v) for v in q[8:].split(','))]
    if '--write' in sys.argv:
        D_ = os.path.dirname(os.path.abspath(__file__)); a, b = at_(B0), at_(B1); json.dump(dict(bpm=60 / timing.BEAT, beats=[round(at_(k), 4) for k in range(-24, 72)]), open(os.path.join(D_, 'beats.json'), 'w')); json.dump({}, open(os.path.join(D_, 'gates.json'), 'w'))
        json.dump(dict(dur=round(b, 3), max_dur=50, hero='hero', beats='beats.json', sets=[[round(a, 3), round(b, 3), 'pay']], flashes=[], ramps=[], swings=[], hits=[], closeups=[], size=[.1, .5], montage=[], fx=FX, detail=0, human={}), open(os.path.join(D_, 'plan.json'), 'w'), indent=1); sys.exit()
    if '--photo' in sys.argv:   # the picture that he sends: his hand with the envelope in front of the golden street
        i = sys.argv.index('--photo'); SP_.PHOTOCAM.append(1); os.environ['CARRY'] = '%d:../pics/pay_photo.jpg' % round(at_(34.42) * 30 - 1); sys.argv[i:i + 1] = ['--times', '%.4f' % (round(at_(34.42) * 30 - 1) / 30), '--out', '/tmp/photo']
R = Reel(__file__, dict(pay=s_pay), max_smear=.0)
if __name__ == '__main__': R.main()
