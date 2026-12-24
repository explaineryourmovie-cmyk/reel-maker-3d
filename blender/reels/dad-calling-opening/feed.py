"""The live picture on the giant screen: the same girl and star, the same movement as on the stage (moves.stage_act), filmed from the front. 15 pictures a second.
python3 feed.py 0 137  ->  feed/f000.jpg (screen) and feed/p000.jpg (the same picture on the phones)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
from hallkit import *
from moves import *
from PIL import Image, ImageDraw
FN = 138
def put_act(r, g, s, h, q, m, o=(0, 0, 0)):
    A, B = stage_act(r); o = V(o); J = []
    for f, d in ((g, A), (s, B)): J.append(f.pose(P(**d['p']), (d['root'][0] + o.x, d['root'][1] + o.y), d['yaw'], rz=d['rz'] + o.z, nh=tuple(V(d['nh']) + o), fh=tuple(V(d['fh']) + o)))
    fw = front(A['look']); h.put(J[0], fw, A['wind']); q.put(J[1], (-1, 0, 0)); n = V(J[0]['nh']); k = K(r, (2.4, 0.), (3.4, 1.), (8.2, 1.), (8.9, .7), (11.4, .7), (12, 1.)); up_ = (V(J[0]['head']) + fw * .13 - n).normalized(); d = up_.lerp(V((.25, -.1, 1)).normalized(), k).normalized(); m(n + V((0, -.03, .05)), d.to_track_quat('Z', 'Y').to_euler()); return J
def mic_(c): return group(c, lambda: mic(c, (0, 0, 0), (0, 0, 1), 1.1), (0, 0, 0))
def pair(c):
    g = Fig('girl', c, **GIRL); s = Fig('star', c, **STAR); h = Hair(c, sc=.97); q = Quiff(c, 1.05); [setattr(o, 'hide_render', True) for o in q.g]; return g, s, h, q, mic_(c)
def main(a, b_, out=os.path.join(HERE, 'feed')):
    os.makedirs(out, exist_ok=True); cam_ = setup(660, 440, 1, 8); c = coll('b'); world((.2, .16, .3), .34); feed_back(c); T = pair(c)
    pool(c, (.6, -2.8, 3.9), (0, 0, 1.4), 300, (1, .76, .54), 44); rim(c, (-1.8, 2.2, 3.0), (0, 0, 1.4), 420, (1, .46, .3), 48); rim(c, (2, 2.1, 2.9), (0, 0, 1.4), 330, (.7, .62, .8), 48)
    for i in range(a, b_ + 1):
        r = rt0(i / 15); put_act(r, *T); x = Sp(r, (0, .06), (3.2, .10), (4.2, .02), (8, .02), (9.4, -.12), (11.4, -.12), (12.4, .02)); f = Sp(r, (0, 15.5), (3, 16.), (4.1, 14.), (7.5, 12.5), (9.4, 13.), (11.4, 12.5), (13, 14.), (18, 13.)); z = Sp(r, (0, 1.42), (4, 1.45), (8, 1.45), (9.4, 1.36), (11.4, 1.36), (13, 1.45))
        look(cam_, (x, -4.4, z + .04), (x, 0, z), f); p = '/tmp/feed%03d.png' % i; shoot(p, ink=5, inkz=9); air(p, focus=5.2, blur=4, top=1, sat=1.18); im = Image.open(p).convert('RGB'); os.remove(p); W, H = im.size; im.crop((int(W * .33), 0, int(W * .33 + H * .49), H)).resize((108, 220), Image.LANCZOS).save(out + '/p%03d.jpg' % i, quality=85)
        im = im.resize((960, 640), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA'); [d.line((960 * k / 8, 0, 960 * k / 8, 640), fill=(0, 0, 0, 70), width=2) for k in range(1, 8)]; [d.line((0, 640 * k / 5, 960, 640 * k / 5), fill=(0, 0, 0, 70), width=2) for k in range(1, 5)]; im.save(out + '/f%03d.jpg' % i, quality=86); print(i, round(r, 2), flush=True)
if __name__ == '__main__': main(int(sys.argv[1]), int(sys.argv[2]), *sys.argv[3:4])
