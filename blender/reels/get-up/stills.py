from look import *
IDLE = dict(nth=10, nkn=8, fth=-12, fkn=8)
def s_punch(c):
    """0:01 dad's punch lands, the giant does not move"""
    rg = ring(c); rope_alpha(rg, .25); g = giant(c); d = Man(c, 'dad', DAD); GY = 0.
    J = g.pose(P(lean=-4, nk=-8, nth=14, nkn=12, fth=-16, fkn=12), (.78, GY), PI, rz=RH + 1.17, nh=(.35, -.30, RH + 1.50), fh=(.50, .24, RH + 1.62)); H = J['head']
    d.pose(P(lean=20, nk=-14, tw=-25, nth=30, nkn=16, fth=-34, fkn=10, ntoe=0), (-.28, 0), 0, rz=RH + .80, nh=tuple(H + V((-.33, -.06, -.02))), fh=(-.05, .14, RH + 1.24))
    return dict(cam=((-.35, -4.2, RH + .75), (.12, 0, RH + 1.22), 40), roll=-4, pre=[lambda p: splat_(p, H + V((-.26, -.1, 0)))])
def splat_(p, w):
    from PIL import Image, ImageDraw
    x, y = proj(w); im = Image.open(p).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(4); x *= W; y *= H
    pts = []
    for i in range(26): a = i / 26 * 2 * PI; q = W * (.13 * r.uniform(.7, 1.5) if i % 2 else .035); pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    d.polygon(pts, fill=(255, 246, 226, 235)); im.save(p)
def s_getup(c):
    """0:03 dad on the floor, his arm under the ropes, mom and the boy scream"""
    rg = ring(c); rope_alpha(rg, .25); d = Man(c, 'dad', DAD); l = lying(-1.72, -.45, PI, sc=1.06); d.pose(l['p'], l['root'], l['yaw'], rz=l['rz'], nh=(-2.80, -.62, RH - .22), fh=(-1.95, .10, RH + .10))
    g = giant(c); g.pose(P(lean=2, nk=10, nth=8, nkn=4, fth=-10, fkn=4), (.55, .9), PI, nh=(.25, .55, RH + .75), fh=(.35, 1.2, RH + .75), rz=RH + 1.2)
    m = mom(c); m.pose(P(lean=20, nk=-10, **IDLE), (-3.48, -.75), 0, nh=(-3.02, -.95, 1.62), fh=(-3.02, -.50, 1.55)); b = Actor('boy', c, **BOY); b.pose(P(lean=16, nk=-12, **IDLE), (-3.18, -1.15), 0, nh=(-2.86, -1.25, 1.12), fh=(-2.84, -1.05, 1.10), breath=0)
    light('SPOT', (-3.4, -3.6, 4.2), (-2.9, -.7, 1.0), 620, (1, .95, .88), .2, c, 40); [setattr(o, 'visible_camera', False) for o in rg['corners'][0][:1]]
    return dict(cam=((-3.0, -4.9, 1.30), (-2.42, 0, 1.52), 40), caps=cap('GET UP!', .10, 1.9))
S_ = {k[2:]: v for k, v in list(globals().items()) if k.startswith('s_') and k not in ('s_ring', 's_')}
if __name__ == '__main__': picture_of(S_[sys.argv[1]], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 6)
