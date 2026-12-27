"""The one picture: the punch that kills dad. Hall, key light and grade of the DAD CALLING fight (its ring.py), then grit.py on top. python3 killshot.py out.png [rs] [spp]"""
from grit import *
from garb import *
import shutil
def dc_hall(c):
    """DAD CALLING's fight hall without its people of the story: one hard lamp above the ring, steel towers, FINAL ROUND, a deep crowd"""
    S.cycles.transparent_max_bounces = 24; S.cycles.sample_clamp_indirect = 3; rn = random.Random(21); world((.10, .13, .26), .035); pr = pic_round(); keep = op.feed_mat; op.feed_mat = lambda w, e: (pr, gloss('phs', (.2, .3, .5), .3, .4))
    try: b, pm, sl = op.hall(c, 's1.jpg', 'kiss')
    finally: op.feed_mat = keep
    ir = MATS['iron']; Z = 6.35; RX, RY, cy = 1.55, 1.35, .55
    for p, q in (((-RX, cy - RY, Z), (RX, cy - RY, Z)), ((-RX, cy + RY, Z), (RX, cy + RY, Z)), ((-RX, cy - RY, Z), (-RX, cy + RY, Z)), ((RX, cy - RY, Z), (RX, cy + RY, Z))): op.truss(b, p, q, ir, .2)
    b.tube((-RX, .15, Z), (RX, .15, Z), .05, ir, 10)
    for k, (x, y, tx, ty, e) in enumerate(((-1.3, cy + RY, -.5, .2, 700), (1.3, cy + RY, 1.2, .2, 700), (.10, .35, -.25, .05, 6200))):
        q = op.head_(c, b, (x, y, Z - .42), (tx, ty, RH), WHT, 14, .15 if k < 2 else .24); light('SPOT', q, (tx, ty, RH + .3), e, WHT, .04, c, 52 if k < 2 else 37, .5 if k < 2 else .55); op.cone(c, q, V(q).lerp(V((tx, ty, RH)), .95), .12 if k < 2 else .2, .8 if k < 2 else 1.95, WHT, .05 if k < 2 else .16, 'ringbeam%d' % (k == 2))
    BL = (.3, .46, 1); op.lamps(c, b, [((-4.0, op.YS + .2, 8.1), (-2.6, 1.6, .8), BL, 1100, 24, .12), ((4.1, op.YS + .2, 8.1), (2.9, 1.8, .8), BL, 1100, 24, .12)]); b.done(); sl.data.energy = 260; sl.data.color = (1, .55, .45)
    me, base, right, fr, corners = ring_set(c); [put_rope(L, k, 0, 0, 0, 0) for k, L in enumerate(right)]
    for o in c.objects:
        if o.pass_index == 25 or (o.type == 'FONT' and o.data.body == 'CLUB 24' and o.location.y > 4): o.hide_render = True
    i = 0; old = set(c.objects)
    for y, n_, st, z in ((3.35, 11, .56, 0), (3.95, 12, .56, .16), (4.55, 12, .58, .34)):
        for k in range(n_): i += 1; fan(c, (k - (n_ - 1) / 2) * st + rn.uniform(-.1, .1), y, i, rn, -PI / 2, i % 3 == 0, .8, z)
    for x in (3.35, 3.95):
        for y in (.5, 1.3, 2.1): i += 1; fan(c, -x, y, i, rn, 0, i % 3 == 0, .7)
    for o in c.objects:   # the crowd shares one number, so only a thin line that far_() blurs away: two men own the picture
        if o not in old and o.type == 'MESH': o.pass_index = 90
    fl = light('AREA', (-1.0, -5.5, 3.6), (0, 0, 1.9), 60, (.80, .86, 1), 2.6, c); fl.visible_glossy = False; w = light('AREA', (0, 5.0, 4.6), (0, 0, 2.0), 230, (1, .50, .38), 3.0, c); w.visible_glossy = False
    [setattr(o, 'hide_render', True) for o, _ in fr]; [setattr(o, 'hide_render', True) for k in (0, 1) for o in corners[k]]; return me
def clouds(p, zp=None, lampx=.80, k=1.):
    """rolling smoke behind the fighters, lit from the lamp above, uses the depth, needs no new render"""
    from PIL import ImageFilter
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; z = np.load(zp or p + '.z.npy').astype(np.float32); z = np.asarray(Image.fromarray(z).resize((W, H), 0)); r = np.random.default_rng(8); n = np.zeros((H, W), np.float32)
    for o in range(6): f = 2 ** o; q = Image.fromarray(r.random((4 * f + 1, 3 * f + 1)).astype(np.float32)).resize((W, H), 3); n += np.asarray(q) * .5 ** o
    n = (n - n.min()) / (n.max() - n.min()); n = np.clip((n - .30) / .50, 0, 1) ** 1.3; yy, xx = np.mgrid[0:H, 0:W]; x, y = xx / W, yy / H
    m = np.asarray(Image.fromarray((np.clip((z - 4.6) / 1.6, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(W / 500)), np.float32) / 255
    lit = np.exp(-(((x - lampx + .30 * y) / (.16 + .55 * y)) ** 2)) * np.exp(-((y - .22) / .42) ** 2); blue = np.exp(-(((x - .1) / .5) ** 2 + ((y - .16) / .25) ** 2)); low = np.exp(-((y - .66) / .10) ** 2)
    s = (n * m * k)[..., None] * (lit[..., None] * np.array((.62, .57, .50)) + blue[..., None] * np.array((.10, .17, .34)) + low[..., None] * np.array((.34, .20, .16))); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(s, 0, .9))
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def far_(p, zp, z0=5.2, z1=6.4, blur=.013, dark=.22):
    """crowd and hall behind the ring: soft and dark. The blur never pulls the light of the men into the dark behind them"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32); z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.clip((z - z0) / (z1 - z0), 0, 1); B = lambda q: np.asarray(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur * W)), np.float32)
    w = B(m * 255)[..., None] / 255; b = B(a * m[..., None]) / np.maximum(w, .02); m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 1080)), np.float32)[..., None] / 255; low = np.clip((np.mgrid[0:H, 0:W][0] / H - .50) / .14, 0, 1)[..., None]; b = b * (1 - (1 - dark) * low); Image.fromarray(np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)).save(p)
def depth_(p, zp):
    """the hall goes on: two rows of lamps that run far back into the smoke, and hundreds of small phone lights in the dark"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.asarray(Image.fromarray(((z > 5.2) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 700)), np.float32)[..., None] / 255; add = np.zeros((H, W, 3), np.float32); yy, xx = np.mgrid[0:H, 0:W]; rn = random.Random(12)
    # the stands: rows of dark people with their arms up, lit smoke between the rows, so every row further back is paler
    ms = np.asarray(Image.fromarray(((z > 9) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 500)), np.float32)[..., None] / 255
    for y in (21, 17, 13.5, 10.8, 8.6):
        L = Image.new('L', (W, H)); D = ImageDraw.Draw(L); u = W * .92 / (y + 3); base = RH + .25 + (y - 7) * .34; x = -.62 * (y + 3)
        while x < .75 * (y + 3):
            X, Y = proj((x, y, base + rn.uniform(-.14, .22))); X, Y = X * W, Y * H; q = .125 * u; D.ellipse((X - q, Y - q, X + q, Y + q), fill=255); D.rounded_rectangle((X - q * 1.9, Y + q * 1.05, X + q * 1.9, Y + q * 14), q * 1.3, fill=255)
            for s_ in (-1, 1):
                if rn.random() < .30: ex, ey = X + s_ * q * rn.uniform(1.8, 2.6), Y - q * rn.uniform(.2, 1.2); hx, hy = ex + s_ * q * rn.uniform(-1.2, .6), ey - q * rn.uniform(1.6, 2.6); D.line((X + s_ * q * 1.2, Y + q * 1.6, ex, ey, hx, hy), fill=255, width=max(2, int(q * .62)), joint='curve'); D.ellipse((hx - q * .5, hy - q * .5, hx + q * .5, hy + q * .5), fill=255)
            x += rn.uniform(.30, .50)
        l = np.asarray(L.filter(ImageFilter.GaussianBlur(W * (.0022 + .0026 * abs(y - 10) / 6))), np.float32)[..., None] / 255 * ms; f = math.exp(-(y - 7) * .075); _, Y0 = proj((0, y, base)); Y0 *= H
        glow = np.exp(-((yy - Y0 - .01 * H) / (.085 * H)) ** 2)[..., None] * (.35 + .65 * np.exp(-((xx / W - .72) / .33) ** 2))[..., None]; a = 1 - (1 - a) * (1 - glow * ms * np.array((.22, .19, .20)) * (.55 + .45 * f)); a = a * (1 - l) + l * (np.array((.012, .013, .022)) * f + np.array((.060, .066, .105)) * (1 - f))
    def dot(x, y, q, k, col):
        x, y, q = x * W, y * H, q * W; R = int(q * 4 + 2); x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R)), int(max(0, y - R)), int(min(H, y + R))
        if x1 > x0 and y1 > y0: d = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y) / q; add[y0:y1, x0:x1] += ((np.exp(-d ** 4) + .30 * np.exp(-(d / 1.9) ** 2)) * k)[..., None] * np.array(col)
    bm = np.zeros((H, W, 3), np.float32)
    for i in range(15):
        y = 5.5 + 2.2 * i ** 1.18; f = math.exp(-i * .13)
        for x in (-5.6, -2.3, 1.0, 4.3, 7.6):
            for j in (-.22, .22): X, Y = proj((x + j, y, RH + 6.0)); dot(X, Y, .16 / (y + 3), 1.15 * f, (1, .80, .52))
            X, Y = proj((x, y, RH + 6.0)); X1, Y1 = proj((x * .92, y, RH + 1.2)); X, Y, X1, Y1 = X * W, Y * H, X1 * W, Y1 * H; L = max(1., math.hypot(X1 - X, Y1 - Y)); ux, uy = (X1 - X) / L, (Y1 - Y) / L; al = ((xx - X) * ux + (yy - Y) * uy) / L; of = np.abs((xx - X) * -uy + (yy - Y) * ux) / L; w = .015 + .11 * np.clip(al, 0, 2); bm += (np.exp(-(of / w) ** 2) * (al > 0) * np.exp(-np.clip(al, 0, 9) * 1.7) * .11 * f)[..., None] * np.array((.62, .74, 1.0) if i % 3 else (1, .74, .48))
    add += bm
    for i in range(420): y = rn.uniform(7, 26); X, Y = proj((rn.uniform(-9, 9) * y / 10, y, RH + .2 + (y - 7) * .13 + rn.uniform(0, .5))); dot(X, Y, rn.uniform(.016, .034) / (y + 3) * 2.2, rn.uniform(.10, .55) * math.exp(-(y - 7) * .05), rn.choice(((.75, .88, 1), (1, .85, .62))))
    a = 1 - (1 - a) * (1 - np.clip(add * m, 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def build(c):
    me = dc_hall(c); canvas_(dict(canvas=me)); g = giant(c); [setattr(o, 'hide_render', True) for t in g.scar.x for l in t for o in l.t + l.b]; d = Man(c, 'dad', DAD)
    J = d.pose(P(lean=-36, nk=-46, nth=62, nkn=26, fth=22, fkn=64, ntoe=40, ftoe=25), (-.80, 0), 0, rz=RH + .97, nh=(-1.26, -.36, RH + .86), fh=(-.62, .42, RH + .80)); H = J['head']; C = H + V((.17, -.05, -.01))
    Jg = g.pose(P(lean=33, nk=-6, tw=-55, nth=40, nkn=30, fth=-46, fkn=4, ftoe=-34), (.06, .16), PI, rz=RH + 1.04, nh=tuple(C + V((.06, -.08, .02))), fh=(.12, .62, RH + 1.62))
    [setattr(o, 'hide_render', True) for o in g.a.arm['f'].t + g.a.arm['f'].b + g.g['f'].objs]   # from here his far shoulder is only a white lump on the chest
    dirty(c, 'dad', DAD, 1.2, .8); dirty(c, 'giant', GIANT, 1.2, .45); leather(c, 'gldad', RED_GLOVE); leather(c, 'glgiant', (.022, .022, .028))
    dress_man(c, 'dad', d, J, (.035, .20, .23), (.30, .135, .014), (.55, .52, .45), (.10, 0, .02), True, 0., 1., 1., .22, None, True)
    dress_man(c, 'giant', g, Jg, (.050, .050, .060), (.23, .012, .022), (.55, .33, .06), (.15, 0, .03), False, .50, GB, 3., .30)
    light('SPOT', (-3.0, 1.8, RH + 2.6), (-.5, 0, RH + 1.2), 2200, (.45, .62, 1), .12, c, 40); light('SPOT', (2.6, 2.0, RH + 2.8), (.2, 0, RH + 1.4), 2200, (1, .42, .26), .12, c, 40)
    A = finish_air(lamps=False); full = lambda p: (shutil.copy(p + '.zf.npy', p + '.z.npy'), shutil.copy(p + '.zf.npy', '/tmp/kill_z.npy'))   # every pixel of depth: the quarter file makes stairs round the men
    wet = spray([(H + V((-.08, 0, .10)), (-1, -.15, .75), 520, 9., .40, 0), (H + V((0, 0, .14)), (-.4, -.2, 1), 260, 5.5, .50, 0), (C + V((-.04, -.12, -.03)), (-1, -.25, .30), 150, 6.5, .40, 1), (H + V((.05, -.14, -.02)), (-.6, -.2, -.5), 46, 1.6, .5, 1)], .060)
    return dict(cam=((-1.50, -2.95, RH + .20), (-.64, 0, RH + 1.27), 56), roll=7, air=dict(focus=4.9, blur=1.5, top=.86, sat=1.22, gain=1.4), pre=[full] + A['pre'], post=[lambda p: far_(p, '/tmp/kill_z.npy')] + A['post'] + [lambda p: grade(p, 1.22, 1.16, .40), lambda p: clouds(p, '/tmp/kill_z.npy', k=.45), lambda p: depth_(p, '/tmp/kill_z.npy'), wet])
if __name__ == '__main__': picture_of(build, sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[3]) if len(sys.argv) > 3 else 8)
