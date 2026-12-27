"""Two memories (young mom and the boy at the ropes) and the room ten years later. python3 memory.py shout|cover|room out.png [rs] [spp]"""
from killshot import *
import stills as st
from filmburn import through
from stills import home, box_, pic_dad
IDLE = dict(nth=10, nkn=8, fth=-12, fkn=8)
def warmth(p, k=.18):
    im = Image.open(p).convert('RGB'); a = np.asarray(im, np.float32) / 255; g = a.mean(2, keepdims=True); a = a * (1 - k) + k * g * np.array((1.35, .90, .52)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def stage_(c):
    """ringside, dark hall, one hard lamp over the ring in front of them, warm rim from behind"""
    me = dc_hall(c); canvas_(dict(canvas=me)); light('SPOT', (.6, -1.6, RH + 3.2), (-3.2, -1.1, 1.3), 1500, (1, .95, .86), .06, c, 40); light('SPOT', (-5.2, 1.6, 3.4), (-3.2, -1.1, 1.3), 1500, (1, .46, .18), .10, c, 40)
Z2 = '/tmp/mem_z.npy'; ST_ = '/mnt/project-files/reels/boxing-mom/stills/'; BURN = os.environ.get('BURN', '1') == '1'
def dim(p, zp, z0=5.7, z1=6.7, k=.50):
    """the wall sinks back into the night, the two people stay"""
    im = Image.open(p).convert('RGB'); W, H = im.size; z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); m = np.asarray(Image.fromarray((np.clip((z - z0) / (z1 - z0), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 900)), np.float32)[..., None] / 255; Image.fromarray((np.asarray(im, np.float32) * (1 - (1 - k) * m)).astype(np.uint8)).save(p)
def lampdust(p, zp, top=V((.55, -.75, 3.1)), foot=V((.12, -.60, .7)), rad=.95):
    """the light of the one lamp hangs in old air: a soft cone with slow wisps, dust grains that shine only inside it"""
    from filmburn import _fbm
    from PIL import ImageDraw
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; z = np.asarray(Image.fromarray(np.load(zp).astype(np.float32)).resize((W, H), 0)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); A, B, C = [np.array(proj(q)) * (W, H) for q in (top, foot, foot + V((rad, 0, 0)))]; L = np.hypot(*(B - A)); u = (B - A) / L; al = ((xx - A[0]) * u[0] + (yy - A[1]) * u[1]) / L; of = np.abs((xx - A[0]) * -u[1] + (yy - A[1]) * u[0]); w = np.maximum(4, np.hypot(*(C - B)) * al); cone = np.exp(-(of / w) ** 4) * (al > 0) * np.exp(-np.clip(al, 0, 9) * 1.1); n = _fbm(W, H, 21, 3, 5)
    beh = np.asarray(Image.fromarray(((z > 5.4) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 600)), np.float32) / 255; k = cone * (.25 + 1.2 * n) * (.35 + .65 * beh); r = random.Random(5); D = Image.new('L', (W, H)); d = ImageDraw.Draw(D)
    for i in range(520): X, Y, q = r.uniform(0, W), r.uniform(0, H), (.7 + 2.4 * r.random() ** 5) * W / 1080; d.ellipse((X - q, Y - q, X + q, Y + q), fill=r.randint(60, 230))
    k = k * .42 + np.asarray(D, np.float32) / 255 * np.clip(cone * 1.5 + .06, 0, 1) * .8; a = 1 - (1 - a) * (1 - np.clip(k[..., None] * np.array((1., .74, .42)), 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def out_(cam, roll=0, blur=.012, dark=.45, gain=1.0): full = lambda p: (shutil.copy(p + '.zf.npy', p + '.z.npy'), shutil.move(p + '.zf.npy', Z2)); return dict(cam=cam, roll=roll, air=dict(focus=60, blur=0, top=.9, sat=1.15, gain=gain), pre=[full], post=[lambda p: far_(p, Z2, -cam[0][1] - .35, -cam[0][1] + .5, blur, dark), lambda p: grade(p, 1.2, 1.1, .4), warmth])
def room(c):
    """ten years later: the grown son sits over dad's gloves, one hard lamp; mom simply stands there behind him in the cold light"""
    os.environ['ZFULL'] = '1'; pc = st.picture
    def old_photo(name, im, *a, **k):
        q = np.asarray(im.convert('RGB').filter(ImageFilter.GaussianBlur(2.5)), np.float32); H, W = q.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; g = q.mean(2, keepdims=True); v = 1 - .75 * np.clip(np.hypot(xx / W - .5, yy / H - .5) - .18, 0, 1)[..., None] * 1.5; q = (q * .45 + .55 * g * np.array((1.06, .92, .72))) * v + np.random.default_rng(1).normal(0, 7, (H, W, 1)); return pc(name, Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), *a, **k)
    st.picture = old_photo; rr = st.rich_room; st.rich_room = lambda *a, **k: rr(*a, **{**k, 'hall_e': .07, 'win_e': .45, 'wall': (.13, .115, .14), 'stripe': (.095, .08, .105)}); home(c, True); st.rich_room = rr; st.picture = pc
    for o in list(c.objects):
        if o.type == 'LIGHT': o.data.energy *= .10
    table2(c, .36, -.55, w=1.15, d=.7, h=.62); 
    n = []; put0 = st.Glove.put
    def put(g, a, b, *k, **kk): n.append(1); return put0(g, (.235, -.64, 1.235), (.13, -.62, 1.03), side=(.35, -1, 0)) if len(n) == 1 else put0(g, (.46, -.52, .925), (.30, -.44, .84))
    st.Glove.put = put; box_(c, (.55, -.45, .63)); st.Glove.put = put0; leather(c, 'glb', RED_GLOVE); h = Man(c, 'son', {**SON, 'emit': .0}, gl=''); J = h.pose(P(lean=20, nk=34, **IDLE), (-.36, -.60), 0, nh=(.10, -.82, 1.10), fh=(.13, -.42, 1.12)); dirty(c, 'son', SON, .4, 0.); dress_man(c, 'son', h, J, (.62, .105, .008), (.030, .032, .045), (.75, .72, .66), (.03, 0, .02), True, 0., 1., 5., 0., None, True)
    m = mom(c, True); m.pose(P(lean=3, nk=8, nth=2, nkn=2, fth=-2, fkn=2), (-.92, .55), 0, nh=(-.70, .36, .93), fh=(-.69, .60, .95))
    swap(c, 'momB', skin_('momBg', (.74, .74, .76), .4, 0.)); swap(c, 'momF', skin_('momFg', (.42, .43, .48), .4, 0.))
    light('SPOT', (.55, -.75, 3.1), (.12, -.60, .9), 620, (1, .70, .38), .05, c, 50); light('AREA', (-2.4, -.6, 2.3), (-.9, .5, 1.2), 34, (.42, .60, 1), .6, c); light('SPOT', (-1.7, 1.3, 2.6), (-.8, .5, 1.3), 160, (.45, .65, 1), .1, c, 50)
    full = lambda p: (shutil.copy(p + '.zf.npy', p + '.z.npy'), shutil.move(p + '.zf.npy', Z2)); return dict(cam=((-.16, -5.5, 1.45), (-.20, 0, 1.36), 35), roll=2, air=dict(focus=60, blur=0, top=.9, sat=1.1, gain=1.15), pre=[full], post=[lambda p: far_(p, Z2, 6.7, 7.5, .008, .75), lambda p: dim(p, Z2), lambda p: lampdust(p, Z2), lambda p: grade(p, 1.25, 1.05, .5), lambda p: through(ST_ + 'kill_punch_v4.jpg', p, p, r=.51, c=(.49, .55), sy=1.5)][:5 if BURN else 4], caps=cap('10 YEARS LATER', .125, 1.35) if BURN else [])
def shout(c):
    """young mom and the boy scream at the man on the floor: her hands at her mouth, he pulls at the rope"""
    os.environ['ZFULL'] = '1'; stage_(c); m = mom(c); b = Actor('boy', c, **BOY); J = m.pose(P(lean=20, nk=-14, **IDLE), (-3.62, -.70), 0, nh=(-3.20, -.98, 1.60), fh=(-3.18, -.56, 1.60)); H = J['head']; f = V((.17, 0, -.05)); m.pose(P(lean=20, nk=-14, **IDLE), (-3.62, -.70), 0, nh=tuple(H + f + V((.02, -.11, 0))), fh=tuple(H + f + V((.02, .11, 0))))
    b.pose(P(lean=20, nk=-20, nth=10, nkn=10, fth=-22, fkn=16), (-3.20, -1.42), 0, nh=(-2.66, -1.55, 1.44), fh=(-2.70, -1.22, 1.22), breath=0)
    for n, s_, br in (('momy', MOM, 0.), ('boy', BOY, 0.)): swap(c, n + 'B', skin_(n + 'Bg', (.80, .78, .75), .6, br)); swap(c, n + 'F', skin_(n + 'Fg', (.46, .45, .48), .6, br))
    return out_(((-2.95, -4.9, 1.30), (-3.12, 0, 1.26), 34), -5)
def cover(c):
    """mom's hand over the boy's eyes, she turns him away"""
    os.environ['ZFULL'] = '1'; stage_(c); m = mom(c); b = Actor('boy', c, **BOY); J = b.pose(P(lean=2, nk=4, **IDLE), (-3.06, -1.25), 0, nh=(-2.80, -1.42, .86), fh=(-2.82, -1.05, .84), breath=0); H = J['head']; b.pose(P(lean=2, nk=4, **IDLE), (-3.06, -1.25), 0, nh=tuple(H + V((.10, -.16, -.12))), fh=(-2.90, -1.02, .82), breath=0)
    m.pose(P(lean=16, nk=26, **IDLE), (-3.52, -1.05), 0, nh=tuple(H + V((.075, -.10, .02))), fh=(-3.06, -.92, .80))
    for n in ('momy', 'boy'): swap(c, n + 'B', skin_(n + 'Bg', (.80, .78, .75), .6, 0.)); swap(c, n + 'F', skin_(n + 'Fg', (.46, .45, .48), .6, 0.))
    return out_(((-2.95, -4.3, 1.22), (-3.26, 0, 1.16), 33), 4)
if __name__ == '__main__': picture_of(globals()[sys.argv[1]], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 8)
