"""the photo mom sends him on the hill (scene_grind.py s_gpush): the same table, two plates, his own under a steel bowl, dad waves, her hand lies on the bowl.
python3 dev/photo.py [rs] [samples]  ->  pic_photo_home.jpg, the finished picture that lies on the screen of his phone (needed once, the jpg is in the repo)"""
import os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H); sys.path.insert(0, H); AV = sys.argv[1:]; sys.argv = ['scene_grind.py']
from scene_grind import *
from scene_grind import Part
def s_photo(c, cam):
    home(c, 'ill'); d = people(c, 0); m = Mum('mom', c, dress=TEAL_, emit=0.); bothsides(m); quiet_skin(('mom', 'dad'), .5, .3); photo(c, x=.09, gone=False, im=pic_family()); MI = Mist(.04, far=8.); yM, yD = -PI / 2 + .02, -PI / 2 + .20
    pool(c, (0, -.05, 2.10), (.05, .02, .8), 190, (1, .66, .30), 104, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.1), 240, COOL, 56); light('AREA', (-.6, -3.2, 2.0), (0, 0, 1.0), 96, (1, .70, .42), 1.3, c)
    dinner(c, (-.50, -.14, .76), .36, True, 1); dinner(c, (.0, -.16, .76), .36, True, 2); q = V((.50, -.14, .76)); dinner(c, tuple(q), .40, False, 3); st = metal('steelb', (.86, .87, .90), .20, .0)
    b = Batch(c); b.turn(tuple(q + V((0, 0, .022))), [(0, .158), (.012, .160), (.060, .148), (.105, .112), (.132, .062), (.140, .024), (.141, .0)], st, 40); b.turn(tuple(q + V((0, 0, .163))), [(0, .012), (.012, .010), (.020, .020), (.034, .021), (.042, .012), (.043, 0)], st, 20); b.done()
    def upd(t, a):
        J = m.pose(add(SITF, lean=7, nk=2), (.02, .46), yM, rz=.60, nh=(-.16, .0, .84), fh=(.40, -.04, .93)); DJ = d.pose(add(SITF, lean=5, nk=2), (-.50, .46), yD, rz=.60, nh=(-.665, .12, 1.44), fh=(-.30, .02, .84)); cm = ((-.01, -3.30, 1.60), (-.02, 0, 1.24), 49.)
        LA = [source((0, -.02, 2.10), (1, .70, .40), .6, to=(0, 0, .7), ang=92, reach=3.2)]
        return dict(cam=cm, air=dict(focus=3.4, blur=.2, top=.9, sat=1.28, gain=1.50), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J, .94) + capsules(DJ, 1.06))], figs=dict(hero=m, dad=d))
    return upd
if __name__ == '__main__':
    from PIL import Image
    rs, spp = int(AV[0]) if AV else 2, int(AV[1]) if len(AV) > 1 else 20; os.makedirs('/tmp/photo', exist_ok=True); o = '/tmp/photo/p.png'; Part([(2, 4, 'x')], dict(x=s_photo), {}).frame(AT(3), rs, spp, o); im = Image.open(o).convert('RGB'); W, h = im.size; w_ = int(h * 360 / 728)
    im.crop(((W - w_) // 2, 0, (W - w_) // 2 + w_, h)).resize((720, 1456), Image.LANCZOS).save(os.path.join(H, 'pic_photo_home.jpg'), quality=90); print('ok', im.size)
