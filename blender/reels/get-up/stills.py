from look import *
IDLE = dict(nth=10, nkn=8, fth=-12, fkn=8)
def s_punch(c):
    """0:01 dad's punch lands, the giant does not move"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; g = giant(c); d = Man(c, 'dad', DAD)
    J = g.pose(P(lean=16, nk=8, nth=24, nkn=20, fth=-16, fkn=16), (.92, 0), PI, rz=RH + 1.12, nh=(.52, -.34, RH + 1.22), fh=(.42, .30, RH + 1.40)); H = J['head']; T = H + V((-.27, -.05, -.10))
    d.pose(P(lean=12, nk=-16, tw=-30, nth=26, nkn=10, fth=-26, fkn=6, ftoe=-30), (-.22, 0), 0, rz=RH + .88, nh=tuple(T), fh=(.0, .14, RH + 1.28))
    m = mom(c); m.pose(P(lean=6, nk=-6, **IDLE), (-1.15, 2.95), -PI / 2, rz=RH + .35, nh=(-1.35, 2.75, RH + 1.35), fh=(-.95, 2.75, RH + 1.35)); b = Actor('boy', c, **BOY); b.pose(P(lean=4, nk=-6, **IDLE), (-.62, 2.85), -PI / 2, rz=RH + .32, nh=(-.76, 2.7, RH + .98), fh=(-.48, 2.7, RH + .98), breath=0)
    return dict(cam=((-.55, -4.4, RH + .62), (.12, 0, RH + 1.16), 40), roll=-4, caps=cap("I'LL COME BACK.", .09, 1.4), pre=[lambda p: splat_(p, T + V((.04, -.12, .02)))])
def splat_(p, w):
    from PIL import Image, ImageDraw
    x, y = proj(w); im = Image.open(p).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(4); x *= W; y *= H
    pts = []
    for i in range(26): a = i / 26 * 2 * PI; q = W * (.13 * r.uniform(.7, 1.5) if i % 2 else .035); pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    d.polygon(pts, fill=(255, 246, 226, 235)); im.save(p)
def s_getup(c):
    """0:03 dad on the floor, his arm under the ropes, mom and the boy scream"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; [setattr(o, 'hide_render', True) for o in rg['corners'][0][:1]]
    d = Man(c, 'dad', DAD); l = lying(-1.55, -.75, PI, sc=1.06); l['p'].update(nk=-14); d.pose(l['p'], l['root'], l['yaw'], rz=l['rz'], nh=(-2.74, -1.05, RH - .16), fh=(-1.75, -.3, RH + .10), bend=-1)
    g = giant(c); g.pose(P(lean=2, nk=14, nth=8, nkn=4, fth=-10, fkn=4), (.35, 1.1), PI, nh=(.05, .75, RH + .85), fh=(.15, 1.4, RH + .85), rz=RH + 1.2)
    m = mom(c); m.pose(P(lean=24, nk=-10, **IDLE), (-3.62, -.95), 0, nh=(-2.92, -1.22, 1.42), fh=(-2.96, -.62, 1.46)); b = Actor('boy', c, **BOY); b.pose(P(lean=16, nk=-12, **IDLE), (-3.12, -1.45), 0, nh=(-2.80, -1.62, 1.16), fh=(-2.80, -1.3, 1.14), breath=0)
    light('SPOT', (-3.4, -4.2, 4.2), (-3.0, -.9, 1.0), 700, (1, .95, .88), .2, c, 44)
    return dict(cam=((-2.75, -6.4, 1.75), (-2.35, 0, 1.62), 40), caps=cap('GET UP! GET UP!', .09, 1.6))
def s_lace(c):
    """0:00 mom pulls the lace of his glove tight, his other hand on hers"""
    ring(c, crowd=False); d = Man(c, 'dad', DAD, gl='n'); m = mom(c); G_ = V((-.02, -.30, RH + 1.02))
    d.pose(P(lean=4, nk=16, **IDLE), (-.62, 0), 0, rz=RH + .885, nh=tuple(G_), fh=(.02, -.02, RH + .84)); m.pose(P(lean=8, nk=20, **IDLE), (.60, 0), PI, rz=RH + .81, nh=(.10, -.36, RH + .80), fh=(.10, -.02, RH + .88)); J = d.a.J
    lc = Lace(c); lc.put(J['nh'], J['ne'], (m.J['nh'], m.J['fh']), DAD['sc']); light('AREA', (-.6, -2.6, RH + 2.2), (0, 0, RH + 1), 60, (1, .82, .6), .8, c)
    return dict(cam=((-.05, -2.75, RH + 1.35), (-.02, 0, RH + 1.10), 27), roll=3, caps=cap("I'LL COME BACK.", .09, 1.4))
def s_fall(c):
    """0:01.8 the giant's right hand, dad drops like a light that goes out"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; g = giant(c); d = Man(c, 'dad', DAD)
    J = d.pose(P(lean=-20, nk=-34, nth=42, nkn=78, fth=20, fkn=86), (-.45, 0), 0, rz=RH + .66, nh=(-.42, -.30, RH + .62), fh=(-.62, .22, RH + .58)); H = J['head']
    g.pose(P(lean=26, nk=2, tw=-40, nth=30, nkn=20, fth=-36, fkn=6, ftoe=-30), (.72, 0), PI, rz=RH + 1.05, nh=tuple(H + V((.22, -.10, .06))), fh=(.42, .34, RH + 1.5))
    light('SPOT', (-1.6, -3.4, RH + 2.6), (-.4, 0, RH + 1), 520, (1, .93, .85), .15, c, 40)
    return dict(cam=((-1.15, -3.9, RH + .30), (-.02, 0, RH + 1.02), 44), roll=7, pre=[lambda p: smear_(p, H + V((.75, -.2, .32)), H + V((.12, -.2, .05)))])
def smear_(p, a, b):
    """speed lines along the punch"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(p).convert('RGB'); W, H = im.size; L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L); (x0, y0), (x1, y1) = proj(a), proj(b); x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H; n = V((y1 - y0, x0 - x1)).normalized(); r = random.Random(2)
    for i in range(22): o = r.uniform(-.10, .10) * W; k = r.uniform(.0, .35); e = r.uniform(.8, 1.35); d.line((x0 + (x1 - x0) * k + n.x * o, y0 + (y1 - y0) * k + n.y * o, x0 + (x1 - x0) * e + n.x * o, y0 + (y1 - y0) * e + n.y * o), fill=r.randint(90, 230), width=max(1, int(W * r.uniform(.002, .008))))
    im.paste((255, 246, 230), (0, 0), L.filter(ImageFilter.GaussianBlur(W / 900))); im.save(p)
def s_cover(c):
    """0:04 the arm does not move, mom's hand covers the boy's eyes"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; [setattr(o, 'hide_render', True) for o in rg['corners'][0][:1]]
    d = Man(c, 'dad', DAD); l = lying(-1.45, -.75, PI, sc=1.06); d.pose(l['p'], l['root'], l['yaw'], rz=l['rz'], nh=(-2.74, -1.0, RH - .16), fh=(-1.75, -.3, RH + .10), bend=-1)
    m = mom(c); b = Actor('boy', c, **BOY); J = b.pose(P(lean=2, nk=2, **IDLE), (-3.12, -1.25), 0, nh=(-2.98, -1.45, .60), fh=(-2.98, -1.1, .62), breath=0); H = J['head']
    m.pose(P(lean=10, nk=22, **IDLE), (-3.50, -1.05), 0, nh=tuple(H + V((.045, -.115, .015))), fh=(-3.18, -.95, .85)); light('SPOT', (-3.0, -4.2, 3.6), (-3.1, -.9, 1.0), 520, (.78, .86, 1), .2, c, 44)
    return dict(cam=((-2.85, -4.6, 1.30), (-2.92, 0, 1.24), 30), air=dict(top=.7, sat=.9))
S_ = {k[2:]: v for k, v in list(globals().items()) if k.startswith('s_') and k not in ('s_ring',)}
if __name__ == '__main__': picture_of(S_[sys.argv[1]], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 6)
