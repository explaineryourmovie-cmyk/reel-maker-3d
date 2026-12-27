"""Melting film (GET UP! hook, 28 Dec): the memory is a strip of film that got too hot. Not memfx (paper and embers of DAD CALLING): blisters, amber stains, white-hot light where the film is gone.
burn(path, k, seed, t): k 0 = none, .3 = only the edges, 1 = all gone. The middle stays clean until k > .5. t = seconds, the blisters creep"""
import numpy as np, math
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageFilter
def _fbm(W, H, seed, base=3, o=6):
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for i in range(o): n = base * 2 ** i; a += .55 ** i * np.asarray(Image.fromarray(r.random((n * H // W + 2, n + 1)).astype(np.float32)).resize((W, H), Image.BICUBIC))
    a -= a.min(); return a / a.max()
def _cells(W, H, n, seed, t=0.):
    """distance to the nearest and second nearest blister, worked out at a quarter of the size"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); p = r.random((n, 2)) * (1.1, 1.1 * H / W) - .05; p += .004 * np.sin(t * 2 + r.random((n, 2)) * 6.3); y, x = np.mgrid[0:H // 2, 0:W // 2] / (W / 2); d, i = cKDTree(p).query(np.stack([x, y], -1), k=2); up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((W, H), Image.BILINEAR)); return up(d[..., 0]), up(d[..., 1]), up(r.random(n)[i[..., 0]])
def burn(p, k=.3, seed=4, t=0., out=None, keep=()):
    """keep = [(x, y, radius)] in picture widths: heads the melting must not reach yet"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H; u = W / 1080
    n = _fbm(W, H, seed); n2 = _fbm(W, H, seed + 1, 11, 4); e = np.minimum(np.minimum(x, 1 - x) * 1.0, np.minimum(y, 1 - y) * 1.55); cx = np.hypot((x - .5) / .5, (y - .5) / .5); e = e + .10 * np.clip(1.25 - cx, 0, 1)   # corners go first
    f = e / .62 + (n - .5) * .34 + (n2 - .5) * .05 - (k * 1.02 - .10)       # below 0 = the film is gone; metres of film left otherwise
    for kx, ky, kr in keep: f = f + .30 * np.exp(-((x - kx) ** 2 + ((y - ky) * H / W) ** 2) / kr ** 2)
    d1, d2, rn = _cells(W, H, 900, seed + 2, t); near = np.clip(1 - f / .20, 0, 1) * (f > -.02); bl = np.clip((d2 - d1) / .016, 0, 1); dome = bl * (1 - np.clip(d1 / .030, 0, 1) ** 2) * near ** 1.2 * (rn > .25)
    gy, gx = np.gradient(gaussian_filter(dome, 2 * u)); sag = near ** 2 * 26 * u   # the picture sags and swims where the film softens
    X = np.clip(xx + gx * 620 * u * u + (n2 - .5) * sag * 1.6, 0, W - 1).astype(np.int32); Y = np.clip(yy + gy * 620 * u * u - sag * (.4 + n), 0, H - 1).astype(np.int32); a = a[Y, X]
    stain = np.clip(1 - f / .30, 0, 1)[..., None] ** 1.6; g = a.mean(2, keepdims=True); a = a * (1 - stain * .85) + stain * .85 * (g * 1.25 + .05) * np.array((1.0, .50, .16)); a = a * (1 - .55 * near[..., None] * (1 - bl[..., None]))
    hi = np.clip(-gx - gy, 0, 1) * 9 * u; a += (np.clip(hi, 0, .8) * near)[..., None] * np.array((1, .80, .50))
    ch = np.clip(1 - f / .045, 0, 1)[..., None]; a = a * (1 - ch) + ch * np.array((.045, .016, .008)) * (.5 + n2[..., None])                     # charred lip
    rim = np.exp(-np.abs(f + .004) / .007)[..., None] * (.35 + .9 * n2[..., None]); hole = np.clip(-f / .010, 0, 1)[..., None]; deep = np.clip(-f / .16, 0, 1)[..., None]
    lamp = np.array((1., .60, .20)) * (1 - deep) + np.array((1., .93, .74)) * deep; lamp = lamp * (.80 + .35 * n[..., None]); a = a * (1 - hole) + lamp * hole; a += rim * np.array((1., .34, .05))
    s = Image.fromarray((np.clip(hole[..., 0] * (.35 + deep[..., 0]), 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4)); b = sum(np.asarray(s.filter(ImageFilter.GaussianBlur(q * W / 4)).resize((W, H), Image.BICUBIC), np.float32) / 255 * w for q, w in ((.03, .45), (.10, .30))); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b[..., None] * np.array((1., .48, .14)), 0, 1))
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out or p)
def _lip(a, f, n, n2, warm=.5):
    """a thin burnt edge: browned, a black lip, a hair of ember that glows only here and there. f = 0 at the edge, in picture widths of film left"""
    st = np.clip(1 - f / .10, 0, 1)[..., None] ** 1.5; g = a.mean(2, keepdims=True); a = a * (1 - warm * st) + warm * st * g * np.array((1.15, .62, .26)); ch = np.clip(1.3 - f / .026, 0, 1)[..., None]; a = a * (1 - ch) + ch * .010 * (.4 + n2[..., None])
    hot = (np.clip(n * 3.0 - 1.25, 0, 1) * np.clip(n2 * 2.6 - .55, .12, 1))[..., None]; q = np.exp(-(f - .0035) ** 2 / .0032 ** 2)[..., None] * hot; a = np.clip(a + np.exp(-np.abs(f) / .020)[..., None] * hot * np.array((.60, .15, .02)), 0, 1); return a * (1 - q) + q * np.array((1., .60, .16)), hot
def sparks(a, f, seed, n=260, up=.10, k=1.):
    """embers torn off the edge: short bright streaks that rise, big ones soft"""
    from PIL import ImageDraw
    H, W = f.shape; r = np.random.default_rng(seed); Y, X = np.nonzero((f[::4, ::4] > -.01) & (f[::4, ::4] < .008)); L = Image.new('RGB', (W, H)); d = ImageDraw.Draw(L); u = W / 1080
    if not len(X): return a
    for i in range(n):
        j = r.integers(len(X)); t = r.random() ** 1.6; x = X[j] * 4 + (r.normal(0, .05 + .10 * t)) * W * .6; y = Y[j] * 4 - t * up * H * r.uniform(.3, 2.2) + r.normal(0, 8 * u); q = (1.0 + 3.6 * r.random() ** 4) * u * (1 - .5 * t); an = r.normal(-1.57, .55); le = q * r.uniform(1.2, 5); d.line((x, y, x + np.cos(an) * le, y + np.sin(an) * le), fill=[(255, 196, 96), (255, 140, 36), (240, 84, 14)][r.integers(3)], width=max(1, round(q)))
    s = np.asarray(L, np.float32) / 255; b = np.stack([gaussian_filter(s[..., i], 9 * u) for i in range(3)], -1); return 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip((s + b * 1.5) * k, 0, 1))
def edges(p, out, k=.12, seed=4, keep=()):
    """the hook: only the rim of the picture burns. Behind it is the dark with a glow of fire, not a white wall"""
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / W; hh = H / W; n = _fbm(W, H, seed, 4, 7); n2 = _fbm(W, H, seed + 1, 18, 4)
    e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, hh - y) * .72); cx = np.hypot((x - .5) / .5, (y - hh / 2) / (hh / 2)); f = e + .05 * np.clip(1.25 - cx, 0, 1) + (n - .5) * .26 + (n2 - .5) * .022 - k * .6
    for kx, ky, kr in keep: f = f + .16 * np.exp(-((x - kx) ** 2 + (y - ky * hh) ** 2) / kr ** 2)
    a, hot = _lip(a, f, n, n2); hole = np.clip(-f / .0025, 0, 1)[..., None]; fl = _fbm(W, H, seed + 7, 6, 5)[..., None]; back = np.array((.030, .010, .004)) + np.exp(-np.clip(-f, 0, 1) / .035)[..., None] * (hot * .8 + .10) * fl * np.array((1.1, .36, .06)); a = a * (1 - hole) + back * hole
    gl = gaussian_filter((np.exp(-np.abs(f) / .010) * hot[..., 0])[::4, ::4], W * .035 / 4); gl = np.asarray(Image.fromarray(gl).resize((W, H), Image.BICUBIC))[..., None]; a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(gl * np.array((1.1, .42, .08)) * 1.3, 0, 1)); a = sparks(a, f, seed)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
def through(front, back, out, r=.40, c=(.5, .52), sy=1.45, seed=9):
    """the memory burns open from the middle: front = the film that is left round the rim, back = what is really there. r = size of the hole in widths"""
    im = Image.open(front).convert('RGB'); W, H = im.size; a = np.asarray(im, np.float32) / 255; b = np.asarray(Image.open(back).convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H; hh = H / W; n = _fbm(W, H, seed, 4, 7); n2 = _fbm(W, H, seed + 1, 18, 4)
    d = np.hypot(x - c[0], (y - c[1]) * hh / sy); f = d - r + (n - .5) * .24 + (n2 - .5) * .022; d1, d2, rn = _cells(W, H, 700, seed + 2); near = np.clip(1 - f / .13, 0, 1) * (f > 0); m = near * 14 * W / 1080; a = a[np.clip(yy - m * (n2 - .3) * 3, 0, H - 1).astype(int), np.clip(xx + m * (n - .5) * 4, 0, W - 1).astype(int)]
    a = a * .80 * np.array((1.12, .90, .66)); a, hot = _lip(a, f, n, n2, .75); hole = np.clip(-f / .0025, 0, 1)[..., None]; sh = np.exp(-np.clip(-f, 0, 1) / .05)[..., None]; b = b * (1 - .55 * sh); a = a * (1 - hole) + b * hole      # the film throws a thin shadow on what lies behind it
    gl = gaussian_filter((np.exp(-np.abs(f) / .010) * hot[..., 0])[::4, ::4], W * .040 / 4); gl = np.asarray(Image.fromarray(gl).resize((W, H), Image.BICUBIC))[..., None]; a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(gl * np.array((1.1, .42, .08)) * 1.5, 0, 1)); a = sparks(a, f, seed, 320)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
def scrap(src, out, k=.3, seed=4, W=720, box=None):
    """a drifting piece of the burnt memory: RGBA, gone where it burnt. Thin black lip, a hair of ember, no blisters"""
    im = Image.open(src).convert('RGB'); im = im.crop(box) if box else im; H = int(W * im.height / im.width); im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H
    g = a.mean(2, keepdims=True); a = a * .80 + .20 * g * np.array((1.5, .86, .42)) + np.array((.060, .030, .014))   # an old warm memory
    n = _fbm(W, H, seed, 3, 7); n2 = _fbm(W, H, seed + 1, 14, 4); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y) * H / W); f = e / .5 + (n - .5) * .48 + (n2 - .5) * .10 - k
    st = np.clip(1 - f / .30, 0, 1)[..., None] ** 1.5; g = a.mean(2, keepdims=True); a = a * (1 - .7 * st) + .7 * st * g * np.array((1., .55, .25)) * 1.2; ch = np.clip(1.25 - f / .13, 0, 1)[..., None]; a = a * (1 - ch) + ch * .012; a = a * np.clip(f / .34 + .45, 0, 1)[..., None]
    hot = np.clip(n2 * 1.9 - .55, 0, 1)[..., None]; q = np.exp(-(f - .014) ** 2 / .012 ** 2)[..., None] * hot; a = np.clip(a + np.exp(-np.abs(f - .014) / .07)[..., None] * hot * np.array((.55, .13, .015)), 0, 1) * (1 - q) + q * np.array((1., .46, .08)); al = np.clip(f / .008, 0, 1)
    al = al * np.clip(f / .05 + .35, 0, 1); Image.fromarray((np.clip(np.dstack([a, al]), 0, 1) * 255).astype(np.uint8), 'RGBA').save(out)
def ghost(src, out, seed=4, W=900, box=None):
    """a memory that glows in the water: no edge at all, it melts away; the dark parts are water, only what the light hit stays"""
    im = Image.open(src).convert('RGB'); im = im.crop(box) if box else im; H = int(W * im.height / im.width); im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H; n = _fbm(W, H, seed, 3, 6)
    a = a[np.clip(yy + 7 * np.sin(x * 9 + n * 8), 0, H - 1).astype(int), np.clip(xx + 9 * np.sin(y * 11 + n * 9), 0, W - 1).astype(int)]; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y) * H / W); q = np.clip((e + (n - .5) * .22) / .20, 0, 1); q = q * q * (3 - 2 * q); lum = gaussian_filter(a.max(2), W / 220); al = q * (.74 + .26 * np.clip(lum / .22, 0, 1)); g = a.mean(2, keepdims=True); a = a * .85 + .15 * g * np.array((1.5, .85, .45)) + np.array((.035, .018, .010))
    Image.fromarray((np.clip(np.dstack([a, al * .95]), 0, 1) * 255).astype(np.uint8), 'RGBA').save(out)
if __name__ == '__main__': import sys; edges(sys.argv[1], sys.argv[2], float(sys.argv[3]), keep=[(.15, .405, .17), (.13, .56, .12), (.96, .66, .19)])
