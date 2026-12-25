"""The film that runs in the mirror after the third wipe (scene_open.s_kidfilm): frames 327 to 366, the picture covers the whole glass.
python3 scene_kid.py --beats=-2,-1,-.4,-.05 --rs 1 --spp 6 --out /tmp/k       bake: python3 scene_kid.py --bake <folder with f*.png>  -> pics/mem/4_<nn>.jpg"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F0, F1 = 327, 366
if '--bake' in sys.argv:
    from PIL import Image
    src = sys.argv[sys.argv.index('--bake') + 1]; [Image.open(os.path.join(src, 'f%05d.png' % f)).convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pics', 'mem', '4_%02d.jpg' % (f - F0)), quality=91) for f in range(F0, F1 + 1)]; sys.exit()
from scene_open import *
import scene_open as SO
R = Part([(-24, -2.45, 'o_kid'), (-2.45, .25, 'o_kid')], dict(o_kid=s_kidfilm), dict(cuts=[], hits=[], pulse=[], bursts=[]))
if __name__ == '__main__':
    beats_arg(); R.main()
