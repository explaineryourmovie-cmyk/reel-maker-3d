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
def scrap(src, out, k=.3, seed=4, W=720, box=None):
    """a drifting piece of the burnt memory: RGBA, gone where it burnt. Thin black lip, a hair of ember, no blisters"""
    im = Image.open(src).convert('RGB'); im = im.crop(box) if box else im; H = int(W * im.height / im.width); im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H
    g = a.mean(2, keepdims=True); a = a * .55 + .45 * g * np.array((1.5, .86, .42))   # an old warm memory
    n = _fbm(W, H, seed, 3, 7); n2 = _fbm(W, H, seed + 1, 14, 4); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y) * H / W); f = e / .5 + (n - .5) * .75 + (n2 - .5) * .10 - k
    st = np.clip(1 - f / .30, 0, 1)[..., None] ** 1.5; g = a.mean(2, keepdims=True); a = a * (1 - .7 * st) + .7 * st * g * np.array((1., .55, .25)) * 1.2; ch = np.clip(1.25 - f / .13, 0, 1)[..., None]; a = a * (1 - ch) + ch * .012; a = a * np.clip(f / .34 + .45, 0, 1)[..., None]
    hot = np.clip(n2 * 1.9 - .55, 0, 1)[..., None]; q = np.exp(-(f - .014) ** 2 / .012 ** 2)[..., None] * hot; a = np.clip(a + np.exp(-np.abs(f - .014) / .07)[..., None] * hot * np.array((.55, .13, .015)), 0, 1) * (1 - q) + q * np.array((1., .46, .08)); al = np.clip(f / .008, 0, 1)
    Image.fromarray((np.clip(np.dstack([a, al]), 0, 1) * 255).astype(np.uint8), 'RGBA').save(out)
if __name__ == '__main__': import sys; burn(sys.argv[1], float(sys.argv[3]), out=sys.argv[2], keep=[(.15, .405, .17), (.13, .56, .12), (.93, .72, .10)])
