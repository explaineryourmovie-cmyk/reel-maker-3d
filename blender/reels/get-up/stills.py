from look import *
from rich import _im
IDLE = dict(nth=10, nkn=8, fth=-12, fkn=8)
def s_punch(c):
    """0:01 dad's punch lands, the giant does not move"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; g = giant(c); d = Man(c, 'dad', DAD)
    J = g.pose(P(lean=16, nk=8, nth=24, nkn=20, fth=-16, fkn=16), (.92, 0), PI, rz=RH + 1.12, nh=(.52, -.34, RH + 1.22), fh=(.42, .30, RH + 1.40)); H = J['head']; T = H + V((-.27, -.05, -.10))
    d.pose(P(lean=12, nk=-16, tw=-30, nth=26, nkn=10, fth=-26, fkn=6, ftoe=-30), (-.22, 0), 0, rz=RH + .88, nh=tuple(T), fh=(.0, .14, RH + 1.28))
    m = mom(c); m.pose(P(lean=6, nk=-6, **IDLE), (-1.15, 2.95), -PI / 2, rz=RH + .35, nh=(-1.35, 2.75, RH + 1.35), fh=(-.95, 2.75, RH + 1.35)); b = Actor('boy', c, **BOY); b.pose(P(lean=4, nk=-6, **IDLE), (-.62, 2.85), -PI / 2, rz=RH + .32, nh=(-.76, 2.7, RH + .98), fh=(-.48, 2.7, RH + .98), breath=0)
    return dict(cam=((-.55, -4.4, RH + .62), (.12, 0, RH + 1.16), 40), roll=-4, pre=[lambda p: splat_(p, T + V((.04, -.12, .02)))])
def splat_(p, w):
    from PIL import Image, ImageDraw
    x, y = proj(w); im = Image.open(p).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(4); x *= W; y *= H
    pts = []
    for i in range(26): a = i / 26 * 2 * PI; q = W * (.13 * r.uniform(.7, 1.5) if i % 2 else .035); pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    d.polygon(pts, fill=(255, 246, 226, 235)); im.save(p)
def s_getup(c):
    """0:03 dad on the floor, his arm under the ropes, mom and the boy scream"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; [setattr(o, 'hide_render', True) for o in rg['corners'][0][:1]]
    d = Man(c, 'dad', DAD); l = lying(-1.86, -.95, PI, sc=1.06); l['p'].update(nk=-14); d.pose(l['p'], l['root'], l['yaw'], rz=l['rz'], nh=(-2.86, -1.15, RH - .18), fh=(-1.75, -.3, RH + .10), bend=-1)
    g = giant(c); g.pose(P(lean=2, nk=14, nth=8, nkn=4, fth=-10, fkn=4), (.35, 1.1), PI, nh=(.05, .75, RH + .85), fh=(.15, 1.4, RH + .85), rz=RH + 1.2)
    m = mom(c); m.pose(P(lean=24, nk=-10, **IDLE), (-3.72, -.85), 0, nh=(-3.06, -1.15, 1.42), fh=(-3.10, -.62, 1.46)); b = Actor('boy', c, **BOY); b.pose(P(lean=16, nk=-12, **IDLE), (-3.30, -1.55), 0, nh=(-3.0, -1.72, 1.16), fh=(-3.0, -1.4, 1.14), breath=0)
    light('SPOT', (-3.4, -4.2, 4.2), (-3.0, -.9, 1.0), 700, (1, .95, .88), .2, c, 44)
    return dict(cam=((-3.05, -5.6, 1.75), (-2.78, 0, 1.50), 39), caps=cap('GET UP! GET UP!', .09, 1.6))
def s_lace(c):
    """0:00 mom pulls the lace of his glove tight, his other hand on hers"""
    rg = ring(c, crowd=False); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; d = Man(c, 'dad', DAD, gl='n'); m = mom(c); G_ = V((-.16, -.30, RH + 1.06))
    d.pose(P(lean=4, nk=16, **IDLE), (-.62, 0), 0, rz=RH + .885, nh=tuple(G_), fh=(.12, -.30, RH + 1.10)); m.pose(P(lean=8, nk=20, **IDLE), (.48, 0), PI, rz=RH + .81, nh=(-.06, -.52, RH + .86), fh=(.03, -.42, RH + 1.16)); J = d.a.J
    lc = Lace(c); [setattr(o, 'pass_index', 999) for L in lc.x + lc.e + lc.b for o in ([L.o] if hasattr(L, 'o') else L.t + L.b)]; lc.put(J['nh'], J['ne'], (m.J['nh'], m.J['fh']), DAD['sc']); light('AREA', (-.6, -2.6, RH + 2.2), (0, 0, RH + 1), 60, (1, .82, .6), .8, c)
    return dict(cam=((-.08, -3.0, RH + 1.45), (-.06, 0, RH + 1.12), 31), roll=3, caps=cap("I'LL COME BACK.", .09, 1.4))
def s_fall(c):
    """0:01.8 the giant's right hand, dad drops like a light that goes out"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; g = giant(c); d = Man(c, 'dad', DAD)
    J = d.pose(P(lean=-20, nk=-34, nth=42, nkn=78, fth=20, fkn=86), (-.45, 0), 0, rz=RH + .66, nh=(-.42, -.30, RH + .62), fh=(-.62, .22, RH + .58)); H = J['head']
    g.pose(P(lean=26, nk=2, tw=-40, nth=30, nkn=20, fth=-36, fkn=6, ftoe=-30), (.42, 0), PI, rz=RH + 1.05, nh=tuple(H + V((.22, -.10, .06))), fh=(.15, .34, RH + 1.5))
    light('SPOT', (-1.6, -3.4, RH + 2.6), (-.4, 0, RH + 1), 520, (1, .93, .85), .15, c, 40)
    return dict(cam=((-1.25, -3.9, RH + .30), (-.16, 0, RH + 1.05), 43), roll=7, pre=[lambda p: smear_(p, H + V((.75, -.2, .32)), H + V((.12, -.2, .05)))])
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
    return dict(cam=((-3.0, -4.6, 1.30), (-3.10, 0, 1.18), 33), air=dict(top=.7, sat=.9))
def street_(c, x0=-8, x1=8, y=5.2):
    world((.05, .08, .20), .5); city(c, x0, x1, y=y, seed=5, lit=.35, skyk=dict(lo=(.10, .13, .30), mid=(.05, .06, .18), hi=(.02, .025, .09), e=.6))
def s_walk(c):
    """0:05 the floating walk home: behind them the ring, before them the street, one world"""
    street_(c); m = mom(c); b = Actor('boy', c, **BOY); wet_ = MATS
    J = b.pose(P(lean=5, nk=20, nth=24, nkn=8, fth=-20, fkn=26), (.52, -.55), 0, nh=(.72, -.68, .66), fh=(.72, -.40, .66), breath=0); H = J['head']
    m.pose(P(lean=9, nk=24, nth=-18, nkn=22, fth=24, fkn=8), (.08, -.35), 0, nh=tuple(H + V((.05, -.12, .03))), fh=(.34, -.2, .82))
    for q in (0, 1): g = Glove(c, RED_GLOVE, 'gld', .92); g.put((.78 + .03 * q, -.62 + .16 * q, .64 + .03 * q), (.70, -.60, .84))
    # what is left of the ring behind them: post, ropes, white floor that runs out into the road, its lamp
    B = Batch(c, 42); ir = metal('iron', (.07, .075, .09), .35, .1); B.tube((-.92, .6, 0), (-.92, .6, 1.9), .06, ir, 14); [B.blob((-.89, .55, z), (.09, .09, .15), gloss('padw', (.62, .03, .05), .35), 18) for z in (.55, 1.0, 1.45)]; B.done()
    for k, z in enumerate((.55, 1.0, 1.45)): B = Batch(c, 43 + k); m_ = gloss('ropw%d' % k, ((.10, .16, .50), (.72, .72, .74), (.62, .03, .05))[k], .35); B.tube((-.92, .55, z), (-6, .9, z), .026, m_, 10); B.tube((-.92, .5, z), (-2.4, -3.0, z), .026, m_, 10); B.done()
    g = G('floorw', (.5, .5, .54), .45, .3); g.set('Alpha', g.ramp(g.add(g.mul(g.sep(g.pos(True))[0], -1.), g.mul(g.noise(g.pos(True), 2.2, 4), .9)), -.1, 1.3)); o = rbox((-2.2, -1.3, .012), (8.4, 5.2, .012), g.m, c, idx=4, r=0)
    light('SPOT', (-1.7, -.4, 5.2), (-1.3, -.4, 0), 1500, (1, .96, .9), .2, c, 46); op.cone(c, (-1.7, -.4, 5.2), (-1.5, -.4, .05), .2, 1.7, (1, .95, .88), .06, 'wb')
    P0 = [lamp(c, x, 1.5, 3.1, 620)[1] for x in (1.35, 3.8)]; light('AREA', (.3, -5, 3), (0, 0, .9), 70, (.65, .75, 1), 2, c)
    return dict(cam=((.0, -6.6, 1.25), (.0, 0, 1.42), 42), air=dict(halos=[(p, .24, (1, .66, .34), .5) for p in P0], focus=8.5, blur=1.6))
def home(c, old):
    rich_room(c, wall=(.20, .17, .20), stripe=(.15, .12, .15), floor=(.16, .09, .06), win_e=.9); world((.10, .12, .24), .5)
    L = light('SPOT', (.35, -1.2, 3.3), (.2, -.2, .5), 420, (1, .74, .46), .15, c, 62); light('AREA', (-1.6, -4.5, 2.8), (0, 0, 1), 55, (.55, .66, 1), 2, c)
    frame(c, (.45, 1.55, 1.92), .52, .62, pic_dad()); r = Batch(c, 999); rb = cloth('ribbon', (.008, .008, .01)); r.box((.60, 1.47, 2.17), (.34, .012, .055), rb, rot=(0, .75, 0), r=.002); r.done(); light('SPOT', (.45, .2, 2.9), (.45, 1.55, 1.9), 60, (1, .82, .55), .05, c, 26)
def pic_dad():
    from PIL import ImageDraw
    im = _im(400, 480, (150, 160, 168), 5, .2); d = ImageDraw.Draw(im); K_ = (20, 18, 24); d.rounded_rectangle((95, 262, 305, 480), 60, fill=(28, 100, 108), outline=K_, width=7); d.ellipse((115, 70, 285, 240), fill=(245, 243, 238), outline=K_, width=9); d.line((200, 238, 200, 268), fill=(245, 243, 238), width=26)
    for x in (92, 308): d.ellipse((x - 58, 262, x + 58, 372), fill=(190, 14, 18), outline=K_, width=8); d.rectangle((x - 40, 362, x + 40, 392), fill=(235, 230, 220), outline=K_, width=6)
    return picture('dadpic', im, .4, .10, .3)
def box_(c, p, open_=True, dust=0.):
    """old wooden box with dad's gloves in it"""
    x, y, z = p; w = wood('boxw', (.24, .125, .06), 0, True, .5, .9); b = Batch(c, 60); [b.box((x, y + s * .20, z + .13), (.66, .025, .26), w, r=.004) for s in (-1, 1)]; [b.box((x + s * .32, y, z + .13), (.025, .40, .26), w, r=.004) for s in (-1, 1)]; b.box((x, y, z + .015), (.64, .40, .03), w); a = 1.95 if open_ else 0.; b.box((x, y + .20 + .21 * math.cos(a), z + .275 + .21 * math.sin(a)) if open_ else (x, y, z + .275), (.70, .44, .03), w, rot=(a, 0, 0), r=.004)
    ir = metal('hasp', (.4, .3, .14), .4, .4); b.box((x, y - .218, z + .2), (.07, .015, .1), ir); b.done()
    if open_:
        for q in (0, 1): g = Glove(c, RED_GLOVE, 'glb', 1.06); g.put((x - .12 + .25 * q, y - .06 + .05 * q, z + .27 + .02 * q), (x - .30 + .25 * q, y - .02, z + .20))
def s_box(c):
    """0:07 ten years later: grown hands open the box, the gloves are there"""
    home(c, True); table2(c, .25, -.35, w=1.25, d=.7, h=.62); box_(c, (.30, -.35, .63)); h = Actor('hero', c, **SON)
    h.pose(P(lean=16, nk=22, **IDLE), (-.52, -.45), 0, nh=(.02, -.58, .98), fh=(.02, -.18, 1.04), breath=0); rn = random.Random(3); q = Batch(c, 999); dm = mat('dustm', (1, .85, .6), 1.2); [q.blob((rn.uniform(-.2, .8), rn.uniform(-.8, .1), rn.uniform(.95, 1.9)), rn.uniform(.002, .006), dm, 6) for _ in range(70)]; q.done()
    return dict(cam=((.05, -4.9, 1.62), (.06, 0, 1.36), 33), caps=cap('10 YEARS LATER', .09, 1.5))
def s_never(c):
    """0:08.5 mom, grey now, slams it shut"""
    home(c, True); table2(c, .10, -.35, w=1.25, d=.7, h=.62); box_(c, (.10, -.35, .63), False); h = Actor('hero', c, **SON); m = mom(c, True)
    h.pose(P(lean=-8, nk=6, nth=16, nkn=6, fth=-14, fkn=10), (-.78, -.45), 0, nh=(-.42, -.62, 1.18), fh=(-.44, -.3, 1.20), breath=0); m.pose(P(lean=26, nk=-16, nth=22, nkn=14, fth=-18, fkn=8), (.92, -.40), PI, nh=(.26, -.56, .955), fh=(.20, -.2, .955))
    return dict(cam=((.05, -5.6, 1.55), (.06, 0, 1.36), 40), roll=-3, caps=cap('NEVER OPEN IT AGAIN!', .09, 1.35))
def bag_(c, x, top, a=0., z=1.25):
    """the sack: canvas, tape, the giant's poster, on a chain"""
    old = set(c.objects); P_ = V((0, 0, 0)); m = cloth('sackm', (.20, .13, .075)); b = Batch(c, 61); b.tube((0, 0, -2.15), (0, 0, -1.10), .23, m, 26); b.blob((0, 0, -2.15), (.23, .23, .09), m, 20); b.blob((0, 0, -1.10), (.23, .23, .09), m, 20); tp = mat('tapeb', (.42, .36, .28)); [b.tube((0, 0, zz), (0, 0, zz + .06), .234, tp, 26) for zz in (-2.09, -1.22)]; [b.tube((.0, 0, -1.03 + .055 * k), (.0, 0, -.985 + .055 * k), .012 + .006 * (k % 2), metal('iron', (.07, .075, .09), .35, .1), 8) for k in range(19)]; b.done()
    cv = card(c, (0, -.245, -1.62), .36, .50, pic_giant(), idx=62, curl=.0); M_ = Matrix.Translation((x, -.30, top)) @ Matrix.Rotation(a, 4, 'Y')
    bpy.context.view_layer.update()
    for o in [o for o in c.objects if o not in old]: o.matrix_world = M_ @ o.matrix_world
def pic_giant():
    from PIL import ImageDraw
    im = _im(360, 500, (205, 184, 140), 8, .8); d = ImageDraw.Draw(im); K_ = (20, 18, 24); d.rectangle((14, 14, 346, 486), outline=(120, 16, 20), width=10); d.rounded_rectangle((70, 250, 290, 470), 50, fill=(34, 34, 42), outline=K_, width=7); d.ellipse((90, 70, 270, 250), fill=(238, 234, 224), outline=K_, width=9); d.line((205, 78, 232, 140, 218, 200), fill=(170, 20, 22), width=10); [d.line((206 + i * 5, 100 + i * 28, 240 + i * 3, 92 + i * 28), fill=(170, 20, 22), width=5) for i in range(4)]
    for x in (70, 290): d.ellipse((x - 48, 280, x + 48, 372), fill=(24, 24, 30), outline=K_, width=7)
    return picture('giantp', im, .8, .03)
def yard_(c, snow=False):
    world((.10, .14, .30) if not snow else (.22, .28, .42), .6); street_(c, -7, 7, 4.6)
    b = Batch(c, 63); wd = wood('beam', (.17, .10, .06), 2, True, .6, .9); [b.box((x, .35, 1.45), (.14, .14, 2.9), wd) for x in (-1.75, 1.75)]; b.box((0, .0, 2.92), (3.9, .16, .16), wd); [b.box((x, .17, 2.92), (.14, .5, .14), wd) for x in (-1.75, 1.75)]; b.done()
    light('SPOT', (-2.3, -2.6, 4.3), (0, -.3, 1.1), 900, (1, .74, .42), .12, c, 56); light('SPOT', (2.6, 1.8, 4.0), (0, -.3, 1.3), 700, (.35, .5, 1), .12, c, 56); light('AREA', (0, -5, 2.6), (0, 0, 1.1), 40, (.7, .8, 1), 2, c)
def flakes(p, n=260, rain=False):
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(p).convert('RGB'); W, H = im.size; L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L); r = random.Random(5)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, H); q = r.uniform(.6, 4.2) * W / 540
        d.line((x, y, x - q * 3, y + q * 14), fill=r.randint(60, 150), width=max(1, int(q * .4))) if rain else d.ellipse((x - q, y - q, x + q, y + q), fill=r.randint(120, 240))
    im.paste((235, 240, 255), (0, 0), L.filter(ImageFilter.GaussianBlur(W / 900))); im.save(p)
def s_train(c):
    """0:09.5 every day a hit: the sack with the giant's poster, red tape"""
    yard_(c, True); bag_(c, .12, 2.84, -.36); h = Actor('hero', c, **SON); w = [Wrap(c), Wrap(c)]
    J = h.pose(P(lean=22, nk=-14, tw=-30, nth=34, nkn=18, fth=-36, fkn=8, ftoe=-30), (-.42, -.30), 0, nh=(.40, -.44, 1.36), fh=(-.22, -.12, 1.20), breath=0); [q.put(J[k + 'h'], J[k + 'e']) for q, k in zip(w, 'nf')]; [setattr(h.hand[k], 'hide_render', True) for k in 'nf']; T = V((.44, -.5, 1.38)); B = Blood3D
    return dict(cam=((-.25, -5.2, .95), (.10, 0, 1.36), 39), roll=5, pre=[lambda p: splat_(p, T), lambda p: flakes(p)])
def s_caught(c):
    """0:12.2 mom grabs his arm, the music stops"""
    yard_(c); bag_(c, .92, 2.84, -.05); h = Actor('hero', c, **SON); m = mom(c, True); w = [Wrap(c), Wrap(c)]
    J = h.pose(P(lean=4, nk=-4, nth=16, nkn=8, fth=-16, fkn=8), (.10, -.30), 0, nh=(-.22, -.62, 1.42), fh=(.42, -.12, 1.28), breath=0, bend=1); [q.put(J[k + 'h'], J[k + 'e']) for q, k in zip(w, 'nf')]; [setattr(h.hand[k], 'hide_render', True) for k in 'nf']; H = J['nh']
    m.pose(P(lean=10, nk=-10, nth=16, nkn=8, fth=-18, fkn=8), (-.86, -.40), 0, nh=tuple(H + V((-.07, -.07, -.09))), fh=tuple(H + V((-.10, .09, -.05))))
    return dict(cam=((-.10, -5.6, 1.35), (.02, 0, 1.36), 41), caps=cap('YOU WANT TO DIE LIKE HIM?!', .09, 1.15), pre=[lambda p: flakes(p, 330, True)])
S_ = {k[2:]: v for k, v in list(globals().items()) if k.startswith('s_') and k not in ('s_ring',)}
if __name__ == '__main__': picture_of(S_[sys.argv[1]], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 6)
