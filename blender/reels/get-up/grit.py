"""Fight-night grit for GET UP! (look level: ADVANCE). from grit import * after look.
dirty(fig, blood): used, wet skin and shirt.  leather(c): scuffed gloves.  canvas_(rg): grime, old blood, sweat puddles on the floor.
back_light(c): the wall of lamps behind the fighters.  air_(...): smoke in those lamps, camera flashes, floating dust.  sweat(...): the sheet of sweat off a hit."""
from look import *
import fogfx, numpy as np
from PIL import Image, ImageDraw, ImageFilter
def swap(c, a, m):
    for o in c.objects:
        for s in getattr(o, 'material_slots', []):
            if s.material and s.material.name.split('.')[0] == a: s.material = m
def skin_(name, col, wet=1., bruise=.5, seed=0.):
    g = G(name, col, .34, .5, .02); v = g.pos(True); n = g.noise(v, 7., 5); f = g.noise(v, 34., 4); d = g.noise(v, 2.6, 4)
    k = g.mix(g.ramp(n, .40, .66), col, mul(col, .50)); k = g.mix(g.mul(g.ramp(d, .54, .70), bruise), k, (.40, .17, .14)); sp = g.mul(g.ramp(g.noise(v, 19., 6, .7), .615, .635), g.ramp(d, .42, .56)); k = g.mix(g.mul(sp, .9), k, (.13, .006, .008)); k = g.mix(g.mul(g.ramp(f, .60, .72), .5), k, (.22, .18, .165)); g.set('Base Color', k); g.set('Coat Weight', .55 * wet); g.set('Coat Roughness', .16); g.set('Roughness', g.add(.10, g.mul(n, .42))); g.bump(g.add(g.mul(f, .5), g.mul(g.ramp(g.cell(v, 70.), .12, .30), -.8)), .30, .006); return g.m
def shirt_(name, col, wet=1.):
    g = G(name, col, .6, .3); v = g.pos(True); n = g.noise(v, 4.2, 5); fo = g.noise(v, 11., 3); st = g.ramp(g.noise(v, 6., 5), .60, .68)
    k = g.mix(g.ramp(n, .38, .66), mul(col, 1.25), mul(col, .34)); k = g.mix(g.mul(st, .75), k, (.17, .008, .010)); g.set('Base Color', k); g.set('Roughness', g.add(.28, g.mul(n, .5))); g.set('Coat Weight', .25 * wet); g.bump(g.add(fo, g.mul(g.noise(v, 60., 2), .25)), .75, .03); return g.m
def dirty(c, name, spec, wet=1., bruise=.5):
    B, F = spec.get('body', (.80, .78, .75)), spec.get('far', (.42, .42, .46)); swap(c, name + 'B', skin_(name + 'Bg', B, wet, bruise)); swap(c, name + 'F', skin_(name + 'Fg', F, wet, bruise)); swap(c, name + 'tee', shirt_(name + 'teeg', spec['tee'], wet))
    for k, q in (('n', .55), ('f', .33)): swap(c, name + 'slv' + k, shirt_(name + 'slvg' + k, mul(spec['tee'], q * 1.5), wet)); swap(c, name + 'sh' + k, shirt_(name + 'shg' + k, mul(spec['shorts'], q * 1.5), wet))
def leather(c, name, col):
    g = G(name + 'L', col, .30, .5); v = g.pos(True); n = g.noise(v, 9., 5); cr = g.cell(v, 55.); sc = g.ramp(g.noise(v, 23., 5), .60, .67)
    k = g.mix(g.ramp(n, .35, .7), mul(col, 1.15), mul(col, .42)); k = g.mix(g.mul(sc, .6), k, tuple(min(1, x * .6 + .16) for x in col)); g.set('Base Color', k); g.set('Coat Weight', .65); g.set('Coat Roughness', .12); g.set('Roughness', g.add(.18, g.mul(sc, .5))); g.bump(g.add(g.mul(cr, .5), n), .35, .008); swap(c, name, g.m)
def canvas_(rg):
    g = G('canvasg', (.30, .31, .34), .5, .4); v = g.pos(True); n = g.noise(v, 1.6, 6); f = g.noise(v, 16., 5); s = g.noise(v, 3.4, 6); w = g.noise(v, 2.1, 4)
    k = g.mix(g.ramp(n, .35, .68), (.080, .082, .092), (.024, .025, .030)); k = g.mix(g.mul(g.ramp(f, .54, .66), .55), k, (.022, .022, .026)); k = g.mix(g.mul(g.ramp(s, .60, .645), .88), k, (.060, .004, .006)); g.set('Base Color', k); pud = g.ramp(w, .56, .62); g.set('Roughness', g.add(.52, g.mul(pud, -.46))); g.bump(g.add(g.mul(f, .6), g.noise(v, 110., 2)), .5, .012); rg['canvas'].materials.clear(); rg['canvas'].materials.append(g.m)
BACK = [(x, 5.3, z) for x in (-2.5, -1.5, -.5, .5, 1.5, 2.5) for z in (5.0, 5.75)]
def back_light(c, col=(1, .86, .66), e=1.):
    """a rig with twelve big lamps behind the crowd that shines into the lens"""
    b = Batch(c, 64); ir = MATS['iron']; q = Batch(c, 999)
    for x, y, z in BACK: b.tube((x, y + .02, z), (x, y + .30, z), .36, ir, 22); q.tube((x, y, z), (x, y + .015, z), .30, gloss('backl', col, .3, 30 * e), 22)
    b.box((0, 5.5, 5.38), (6.2, .06, .06), ir); b.box((0, 5.5, 4.5), (6.2, .06, .06), ir); b.done(); q.done(); [light('SPOT', (x, 5.1, 5.3), (x * .15, 0, RH + .9), 2300 * e, col, .25, c, 44) for x in (-2., 0., 2.)]
def drops_(c, t, items, col=(.86, .93, 1.), blood=False, seed=1):
    """items: (pos, direction, number, speed, spread, biggest)"""
    m = gloss('sweatm', col, .02, .55) if not blood else gloss('bloodw', (.30, .004, .008), .06, .015); k = Blood3D(c, m, RH, (-XR, XR, YF, YB)); [k.burst(0., p, d, n, v, seed + i, sp, big) for i, (p, d, n, v, sp, big) in enumerate(items)]; k.done(); k(t); return k
def finish_air(bodies=(), k=1., flashes=10, seed=4, col=(1, .84, .62), lamps=True):
    """returns dict(pre, post) for picture_of: real mist lit by the back rig, flashes in the crowd, dust in the light"""
    mist = fogfx.Mist(density=.20, low=(1.3, .10), tint=(.008, .010, .020), far=13., n=16, seed=seed)
    L = [fogfx.source((.1, .35, 5.9), (1, .95, .88), 3.2 * k, to=(-.25, .05, RH), ang=46), fogfx.source((-4., 6.5, 7.6), (.3, .46, 1), 2.4 * k, to=(-2.0, 1.2, 1.2), ang=26), fogfx.source((4., 6.5, 7.6), (.3, .46, 1), 2.4 * k, to=(2.4, 1.4, 1.2), ang=26)] if not lamps else [fogfx.source((x, 5.2, 5.35), col, .85 * k, to=(x * .2, -1.2, RH + .4), ang=40, reach=11) for x in (-2., 0., 2.)] + [fogfx.source((0, .2, 5.8), (1, .97, .92), .55 * k, to=(0, .2, RH), ang=52)]
    def fl(p):
        im = Image.open(p).convert('RGB'); W, H = im.size; r = random.Random(seed); a = np.asarray(im, np.float32); add = np.zeros_like(a); z = Z['z']; z_ = np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), 0)); yy, xx = np.mgrid[0:H, 0:W]
        for _ in range(flashes):
            q = V((r.uniform(-4, 4), r.choice((3.4, 4.0, 4.6)), r.uniform(1.65, 2.3))); x, y = proj(q)
            if not (0 < x < 1 and 0 < y < 1) or z[min(z.shape[0] - 1, int(y * z.shape[0])), min(z.shape[1] - 1, int(x * z.shape[1]))] < 6.2: continue
            d = np.hypot(xx - x * W, yy - y * H) / W; s = r.uniform(.5, 1.3); add += (np.exp(-(d / (.010 * s)) ** 2) * 255 + 90 * np.exp(-d / (.035 * s)))[..., None] * np.array((.85, .93, 1.)); add += (np.exp(-np.abs(yy - y * H) / (W * .0016)) * np.exp(-np.abs(xx - x * W) / (W * .05 * s)) * 200)[..., None]
        soft = np.asarray(Image.fromarray((np.clip((z_ - 6.6) / .6, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.6 * W / 540)), np.float32) / 255
        for q in BACK if lamps else ():   # the lamps burn into the lens where nothing stands before them
            x, y = proj(V(q))
            if not (-.1 < x < 1.1 and -.1 < y < 1.1): continue
            d = np.hypot(xx - x * W, yy - y * H) / W; open_ = soft; add += ((np.exp(-(d / .040) ** 4) * 330 + np.exp(-d / .075) * 105) * (.12 + .88 * open_) + np.exp(-d / .20) * 13)[..., None] * np.array(col)
        for _ in range(90): x, y, q = r.uniform(0, W), r.uniform(0, H * .85), r.uniform(.4, 1.6) * W / 540; x0, x1, y0, y1 = int(max(0, x - 5 * q)), int(min(W, x + 5 * q)), int(max(0, y - 5 * q)), int(min(H, y + 5 * q)); add[y0:y1, x0:x1] += (np.exp(-((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (q * q)) * r.uniform(40, 150))[..., None] * np.array(col)
        Image.fromarray(np.clip(a + add * (1 - a / 400), 0, 255).astype(np.uint8)).save(p)
    Z = {}
    def keep(p): Z['z'] = np.load(p + '.z.npy').copy()
    return dict(pre=[keep, mist.grab], post=[lambda p: mist.paint(p, 0., L, bodies), fl])
def grade(p, con=1.15, sat=.92, vig=.42):
    """hard contrast, dirty blacks, dark edges, film grain"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; g = a.mean(2, keepdims=True); a = g + (a - g) * sat; a = np.clip((a - .42) * con + .40, 0, 1.2); yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx / W - .5) * 1.1, (yy / H - .46)); a *= (1.12 - vig * np.clip((d - .28) / .45, 0, 1) ** 1.4)[..., None]; a += np.random.default_rng(2).normal(0, .009, (H, W, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def s_kill(c):
    """0:01.8 the punch that kills dad"""
    rg = ring(c); [setattr(o, 'hide_render', True) for o, _ in rg['front']]; [setattr(o, 'hide_render', True) for k in (0, 1) for o in rg['corners'][k]]; rg['light']['fill'].data.energy = 26; rg['light']['key'].data.energy = 1500; canvas_(rg); back_light(c)
    g = giant(c); d = Man(c, 'dad', DAD)
    J = d.pose(P(lean=-38, nk=-58, nth=62, nkn=34, fth=34, fkn=52, ntoe=40, ftoe=25), (-.72, 0), 0, rz=RH + .78, nh=(-1.10, -.42, RH + .74), fh=(-.95, .40, RH + .50)); H = J['head']; C = H + V((.19, -.05, -.02))
    G1 = g.pose(P(lean=34, nk=-4, tw=-55, nth=44, nkn=34, fth=-44, fkn=4, ftoe=-34), (.10, .04), PI, rz=RH + 1.0, nh=tuple(C + V((.06, -.10, .02))), fh=(.10, .50, RH + 1.62))
    dirty(c, 'dad', DAD, 1., .6); dirty(c, 'giant', GIANT, 1., .15); leather(c, 'gldad', RED_GLOVE); leather(c, 'glgiant', BLACK_GLOVE)
    drops_(c, .055, [(C, (-1, -.25, .55), 170, 7.5, .55, .013), (H, (-.5, -.3, 1), 90, 5.5, .7, .010)], seed=3); drops_(c, .06, [(C + V((-.05, -.1, -.03)), (-1, -.3, .25), 46, 6.0, .42, .024)], blood=True, seed=9)
    light('SPOT', (-2.6, -3.0, RH + 2.4), (-.4, 0, RH + 1.1), 1300, (.70, .82, 1), .15, c, 46)
    A = finish_air(); return dict(cam=((-1.75, -3.0, RH + .12), (-.62, 0, RH + 1.12), 55), roll=8, air=dict(focus=4.6, blur=2.2, top=.9, sat=1.0, gain=1.3), pre=A['pre'], post=[lambda p: splat_(p, C)] + A['post'] + [grade])
def splat_(p, w):   # small torn flash right at the contact, not a star sticker
    im = Image.open(p).convert('RGB'); W, H = im.size; x, y = proj(w); x *= W; y *= H; L = Image.new('L', im.size, 0); d = ImageDraw.Draw(L); r = random.Random(7)
    for i in range(16): a = r.uniform(0, 2 * PI); q0, q1 = W * r.uniform(.045, .08), W * r.uniform(.11, .30); w_ = r.uniform(.004, .016); d.polygon([(x + math.cos(a - w_) * q0, y + math.sin(a - w_) * q0), (x + math.cos(a + w_) * q0, y + math.sin(a + w_) * q0), (x + math.cos(a) * q1, y + math.sin(a) * q1)], fill=r.randint(70, 170))
    im.paste((255, 240, 214), (0, 0), L.filter(ImageFilter.GaussianBlur(W / 800))); im.save(p)
if __name__ == '__main__': picture_of({'kill': s_kill}[sys.argv[1]], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, int(sys.argv[4]) if len(sys.argv) > 4 else 6)
