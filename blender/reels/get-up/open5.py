"""GET UP! new hook (28 Dec, Anisagi): one shot from behind the little boy. Dad kneels at the ropes, glove on his boy's head, "WATCH ME, SON.", the giant already swings behind him; dad crashes down in front of the boy, his glove drops just short of him.
python open5.py OUT.png watch|down [rs]   (stills)"""
import part4 as p4
from hook import *
from look import fan
from PIL import ImageFont
BX, BY = -.42, -1.90; STEP = .60; BZH = STEP + .84 * .62      # the boy stands on the step outside the ring
class Open:
    air = dict(focus=60, blur=0, top=.95, sat=1.2, gain=1.5)
    def __init__(s, c):
        me = dc_hall(c); canvas_(dict(canvas=me)); s.g = giant(c); s.d = Man(c, 'dad', DAD); s.b = Actor('boy', c, **BOY); Jd, Jg, _ = s.pose('watch')
        s.rp = [Limb(41, gloss('orope%d' % k, ((.10, .16, .50), (.72, .72, .74), (.62, .03, .05))[k], .35), c, 43 + k) for k in range(3)]
        st_ = Batch(c, 47); st_.box((BX, BY - .05, STEP / 2), (.9, .40, STEP), gloss('stepm', (.03, .035, .06), .5)); st_.done()
        dirty(c, 'dad', DAD, 1.2, .8); dirty(c, 'giant', GIANT, 1.2, .45); leather(c, 'gldad', RED_GLOVE); leather(c, 'glgiant', (.022, .022, .028)); REC.clear()
        dress_man(c, 'dad', s.d, Jd, (.035, .24, .27), (.30, .135, .014), (.55, .52, .45), (0, 0, 0), True, .30, 1., 1., .55, gloss('dadunder', (.02, .12, .14), .8, .05), True); s.cd = Cloth(1., 1., 1., True)
        dress_man(c, 'giant', s.g, Jg, (.050, .050, .060), (.23, .012, .022), (.55, .33, .06), (0, 0, 0), False, .50, GB, 3., .30); s.cg = Cloth(GSC, GB, 3., False)
        rn = random.Random(3); vs = [V((.10, -1.12, RH + .004))] + [V((.10 + math.cos(a) * r_, -1.12 + math.sin(a) * r_ * .8, RH + .004)) for i in range(60) for a, r_ in ((i * PI / 30, .30 + .05 * math.sin(i * PI / 30 * 3 + 1) + .035 * math.sin(i * PI / 30 * 7) + .02 * rn.random()),)]
        me = bpy.data.meshes.new('pool'); me.from_pydata(vs, [], [(0, i + 1, (i + 1) % 60 + 1) for i in range(60)]); me.materials.append(gloss('poolm', (.085, .002, .004), .06, .0)); s.pool = bpy.data.objects.new('pool', me); s.pool.pass_index = 40; c.objects.link(s.pool)
        s.w = p4.Wound(c, s.d, 'son')
        light('SPOT', (-1.5, -4.2, 3.9), (-.05, -1.0, RH + .75), 900, (1, .86, .68), .25, c, 30); light('SPOT', (1.9, .4, RH + 2.7), (0, -.9, RH + .9), 1500, (1, .62, .36), .10, c, 40); light('SPOT', (-2.6, 1.6, RH + 3.0), (.1, .45, RH + 2.0), 2600, (.50, .66, 1), .12, c, 44); light('SPOT', (-2.4, -2.0, 2.6), (BX, BY, 1.2), 160, (.55, .70, 1), .1, c, 40); light('SPOT', (-1.6, .9, RH + 2.4), (.4, -.8, RH + 1.25), 900, (.60, .74, 1), .08, c, 30); s.A = finish_air(lamps=False)
    def pose(s, m):
        F = -PI / 2; f = V((0, -1, 0))
        if m == 'watch':
            Jb = s.b.pose(P(lean=2, nk=-24, **IDLE), (BX, BY), PI / 2, rz=BZH, nh=(BX + .17, BY + .16, 1.22), fh=(BX - .17, BY + .16, 1.22), breath=0); H = V(Jb['head'])
            Jd = s.d.pose(P(lean=46, nk=-6, nth=6, nkn=94, fth=80, fkn=84, ntoe=30, ftoe=0), (-.04, -.80), F, rz=RH + .47, nh=tuple(H + V((.05, .04, .155))), fh=(.34, -1.34, RH + .50))
            yw = -2.72; gx, gy = 1.24, -.34; Jg = s.g.pose(P(lean=44, nk=-22, tw=52, **legs((0, 1.04), (.46, 0.), (-.60, 0.), 0., GSC)), (gx, gy), yw, rz=RH + 1.04, nh=(.44, -.78, RH + 1.27), fh=(gx + .10, gy + .62, RH + .95))
        else:
            Jb = s.b.pose(P(lean=40, nk=-20, nth=-8, nkn=4, fth=-22, fkn=18), (BX - .06, BY), PI / 2 - .55, rz=BZH, nh=(BX + .24, BY + .40, 1.10), fh=(BX - .10, BY + .52, 1.09), breath=0)
            Jd = s.d.pose(P(lean=93, nk=8, nth=-84, nkn=8, fth=-78, fkn=20, ntoe=50, ftoe=50), (.70, -.50), F - .80, rz=RH + .17, nh=(-.17, -1.42, RH + .08), fh=(.62, -1.36, RH + .08))
            gx, gy = .06, .80; Jg = s.g.pose(P(lean=6, nk=22, tw=8, **legs((0, 1.18), (.20, 0.), (-.20, 0.), 0., GSC)), (gx, gy), F, rz=RH + 1.18, nh=(gx - .55, gy - .15, RH + 1.15), fh=(gx + .55, gy - .15, RH + 1.15))
        return Jd, Jg, Jb
    def still(s, m):
        J = s.pose(m); s.cd.put(J[0], J[0]); s.cg.put(J[1], J[1]); s.pool.hide_render = m == 'watch'; s.w.put(.80 if m == 'watch' else 1.); s.ropes(J[0] if m == 'watch' else None)
        return (V((-1.05, -4.85, 1.75)), V((.40, 0, 2.16)), 43, 3) if m == 'watch' else (V((-.80, -4.6, 1.95)), V((.12, -.6, 1.98)), 42, 3)
    def ropes(s, J):
        """he leans through: the two upper ropes ride on his back"""
        for k, L in enumerate(s.rp):
            Q = []
            for i in range(41):
                x = -XR + 2 * XR * i / 40; z = RZ[k]
                if J and k: n, h = V(J['neck']), V(J['hip']); m_ = n.lerp(h, .30 if k == 1 else .55); w = max(0., 1 - abs(x - m_.x) / 1.5) ** 1.5; z += max(0., (m_.z - RH + (.15 if k == 1 else .27)) - z) * w
                Q.append(V((x, YF, RH + z)))
            L.put(Q if k < 2 else [q - V((0, 0, 30)) for q in Q], .021)      # no top rope at the front: it cut through the giant's fist
    def finish(s, m, p, zp):
        z = np.load(zp) - 1.5; np.save(zp, z); far_(p, zp); [q(p) for q in s.A['post']]; grade(p, 1.18, 1.10, .40); clouds(p, zp, k=.40); depth_(p, zp)
        im = Image.open(p).convert('RGB'); W, H = im.size
        if m == 'watch': swoosh(p, zp + '', s.pose(m)[1]['nh'])
        im = Image.open(p).convert('RGB')
        for t, y in ((('WATCH ME, SON.', .130),) if m == 'watch' else (('DAD?', .108),)): ImageDraw.Draw(im).text((W / 2, H * y), t, font=ImageFont.truetype(FT_, int(W * .085)), fill='white', anchor='mm', stroke_width=int(W * .008), stroke_fill='black')
        im.save(p)
def swoosh(p, zp, h):
    """the way the giant's fist has come: a pale curved smear behind the glove, behind the men"""
    im = Image.open(p).convert('RGB'); W, H = im.size; L = Image.new('L', (W, H)); D = ImageDraw.Draw(L); h = V(h)
    for i in range(40):
        u = i / 39; q = h + V((1.25 * u, .30 * u, .62 * math.sin(u * PI * .60))); x, y = proj(tuple(q)); r_ = W * .062 * (1 - .75 * u); D.ellipse((x * W - r_, y * H - r_, x * W + r_, y * H + r_), fill=int(255 * (1 - u) ** 1.2))
    z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.asarray(L.filter(ImageFilter.GaussianBlur(W * .010)), np.float32) / 255 * (z > np.percentile(z, 60)); a = np.asarray(im, np.float32) / 255; a = 1 - (1 - a) * (1 - (m * .75)[..., None] * np.array((.80, .88, 1.))); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
FT_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/MontserratXB.ttf')
if __name__ == '__main__':
    os.environ['ZFULL'] = '1'; out, m = sys.argv[1:3]; rs = float(sys.argv[3]) if len(sys.argv) > 3 else 1; full = rs >= 1; cam = setup(int(540 * rs), int(960 * rs), 1, 4 if full else 2); o = Open(coll('b')); o.frame = o.still; render(o, cam, m, out, rs, full) if False else None
    NOW['t'] = 0.; lo, tg, fv, ro = o.still(m); look_(cam, tuple(lo), tuple(tg), fv, ro); shoot(out, ink=5 if full else 3, inkz=9, thin=3); zp = '/tmp/hz_%d.npy' % os.getpid()
    if full: shutil.copy(out + '.zf.npy', out + '.z.npy'); shutil.copy(out + '.zf.npy', zp); [q(out) for q in o.A['pre']]; air(out, **o.air); o.finish(m, out, zp); finish(out, [])
    print('ok')
