"""What lies behind the mirror (scene_open.s_burst): the first picture of the grind (frame 394, scene_grind.g_lift) once more with a very wide lens, BK times the field. Run it again when that picture changes, and save the new picture 394 as pics/f394.png.
python3 scene_beyond.py --rs 2 --spp 10 --out /tmp/w   ->  pics/wide394.jpg"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_grind as G
BK = 2.1
def wide(fn):
    def build(c, cam):
        u = fn(c, cam)
        def upd(t, a): r = dict(u(t, a)); l, g, f = r['cam']; r['cam'] = (l, g, math.degrees(2 * math.atan(BK * math.tan(math.radians(f / 2))))); r['caps'] = []; r['mb'] = 0; r['travel'] = 0; return r
        return upd
    return build
R = G.Part(G.SETS, {k: wide(v) for k, v in G.SHOTS.items()}, dict(cuts=[], hits=[], pulse=[], bursts=[]))
if __name__ == '__main__':
    a = sys.argv; out = a[a.index('--out') + 1]; f = next(f for f in range(390, 400) if f / 30 >= G.AT(2) - .017); sys.argv = a[:1] + ['--times', '%.4f' % (f / 30)] + a[1:]; R.main()
    from PIL import Image
    Image.open(os.path.join(out, 'f%05d.png' % f)).convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pics', 'wide394.jpg'), quality=93); print('picture', f)
