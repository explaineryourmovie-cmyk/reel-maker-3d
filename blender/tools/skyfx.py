"""A sky that takes part in the story, and air one can see. Both are painted on the finished picture with the depth of the scene, about 1 s a picture at 1080 x 1920.
cruelsky: torn storm clouds in real perspective, one wound of light in them. air: ash, embers and low smoke in three depths, all blown by one wind.
gust(t, hits) is the wind for everything: it swells before a hit and falls to nothing where the story stands still."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_T = {}
def _tex(seed=3, n=512):
    """cloud noise that repeats without a seam, 0 to 1"""
    if seed not in _T:
        r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; f[0, 0] = 1; q = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * f ** -1.62 * (f > 1.5)).real; q = np.argsort(np.argsort(q.ravel())).reshape(n, n) / (n * n - 1.); _T[seed] = q.astype(np.float32)
    return _T[seed]
def _at(T, u, v):
    n = T.shape[0]; u = (u % 1) * n; v = (v % 1) * n; i = u.astype(np.int32); j = v.astype(np.int32); a = u - i; b = v - j; i %= n; j %= n; i1 = (i + 1) % n; j1 = (j + 1) % n; return (T[j, i] * (1 - a) + T[j, i1] * a) * (1 - b) + (T[j1, i] * (1 - a) + T[j1, i1] * a) * b
def gust(t, hits=(), still=1e9, calm=2.6):
    """0 = dead still, 1 = storm. hits = seconds of the big blows; from still on the wind dies"""
    g = .42 + .16 * math.sin(t * 1.9) + .10 * math.sin(t * 4.3 + 1)
    for h in hits: s = t - h; g += .55 * math.exp(-(s / .55) ** 2) if s < 0 else .55 * math.exp(-s * 2.2)
    return max(0., min(1.25, g)) * (1 if t < still else math.exp(-(t - still) * calm))
def cruelsky(path, z, t, warm, cool, k=1., wound=(.12, .30), size=.16, flash=0., close=0., wind=1., dark=.30, far=900):
    """z = depth of the picture (900 and more = sky). wound = (right of the middle, above the horizon) in picture widths. close 0 to 1: the clouds shut it. flash = lightning inside them"""
    from stick_stage import S, proj
    if k <= .01: return
    im = Image.open(path).convert('RGB'); W, H = im.size; z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.NEAREST)); sky = z > far
    if sky.mean() < .01: return
    w, h = W // 2, H // 2; C = S.camera.matrix_world.translation; hx, hy = proj((C.x, C.y + 4000, C.z)); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = X / w - hx; e = np.maximum(0, (hy - Y / h) * H / W); q = 1 / (e + .16); T1, T2 = _tex(3), _tex(8); d = t * .011 * wind; wx = _at(T2, u * q * .10 + d, q * .055) - .5; wy = _at(T2, u * q * .10 + .37, q * .055 + d) - .5
    n = lambda du, de: .62 * _at(T1, (u + du) * q * .085 + d + .035 * wx, (1 / (e + de + .16)) * .075 + .035 * wy) + .38 * _at(T1, (u + du) * q * .31 + d * 2.1 + .05 * wx, (1 / (e + de + .16)) * .26 + .5 + .05 * wy)
    ux, uy = wound; r = np.hypot((u - ux) / 1.5 + .10 * wx, e - uy + .16 * wy); hole = np.exp(-(r / size) ** 2) * (1 - close); N0 = n(0, 0); L = np.stack([ux - u, uy - e]); L /= np.hypot(*L) + .12; N1 = n(L[0] * .035, L[1] * .035); body = np.clip((N0 - .30) / .34, 0, 1); body = body * body * (3 - 2 * body); body = np.clip(body * (1 - .85 * hole) + .25 * close, 0, 1); lit = np.clip((N0 - N1) * 3.6 + .20, 0, 1.2) * (np.exp(-(r / (size * 3.6))) * (1 - .6 * close) + .12)
    lin = lambda c: (np.array(c, np.float32) / 255) ** 2.2; wa, co = lin(warm), lin(cool); hi = np.minimum(1, wa * 1.15 + .03); top = np.clip(e / 1.1, 0, 1)[..., None]
    back = co * (.75 - .45 * top) + wa * (.55 * np.exp(-r / (size * 2.2)))[..., None] + (hi * 1.35 + .05) * (hole ** 1.6)[..., None]; cloud = co * dark * (1.15 - .75 * top) * (.55 + .9 * np.clip(N0 * 1.2 - .1, 0, 1))[..., None] + hi * (lit * 1.05)[..., None]; fl = flash * np.exp(-np.hypot(u + .10, e - .42) / .30) * (.35 + 1.1 * np.clip(N0 - .25, 0, 1)); a = back * (1 - body[..., None]) + cloud * body[..., None] + fl[..., None] * np.array((1., .80, .74), np.float32)
    a = a / (1 + np.maximum(0, a - .75) * .8); a = (np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); a = np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC), np.float32); m = np.asarray(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 1400)), np.float32) / 255; ev = np.clip((hy * H - np.arange(H, dtype=np.float32)) / W, 0, 1); m = m * (k * np.clip(ev / .13, 0, 1) ** .8)[:, None]; o = np.asarray(im, np.float32); Image.fromarray(np.clip(o * (1 - m[..., None]) + a * m[..., None], 0, 255).astype(np.uint8)).save(path)
def air(path, z, t, g, way=-1, ash=(176, 166, 160), smoke=(96, 60, 52), k=1., embers=1., drift=0., clear=()):
    """g = the wind now (gust), drift = the way the air has come so far (the sum of the wind, so a dying wind really stops). way -1 = blown to the left. clear = (x, y, radius) round the faces, there stays no large flake"""
    im = Image.open(path).convert('RGB'); W, H = im.size
    if z is not None:   # low smoke that crawls over the ground, behind and in front of people
        z = z if z.shape == (H, W) else np.asarray(Image.fromarray(z.astype(np.float32)).resize((W, H), Image.NEAREST)); w, h = W // 4, H // 4; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X /= w; Y = Y / h * H / W; T = _tex(8); zz = z[::4, ::4][:h, :w]
        for dz, sp, sc, a_ in ((3.6, .16, .30, .34), (6.5, .09, .45, .40)):
            n = .6 * _at(T, X * sc - way * drift * sp, Y * sc * 2.4 + t * .006) + .4 * _at(T, X * sc * 2.7 - way * drift * sp * 1.3 * 2.7, Y * sc * 5. - t * .01); gz = zz[min(h - 1, int(h * .97))].mean(); low = np.clip((zz - dz) / 1.2, 0, 1) * (zz < 60); m = np.clip((n - .50) * 3.2, 0, 1) * low * a_ * k * (.55 + .5 * min(1, g)); m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; o = np.asarray(im, np.float32); im = Image.fromarray(np.clip(o * (1 - m[..., None]) + np.array(smoke, np.float32) * m[..., None], 0, 255).astype(np.uint8))
    r = random.Random(41)
    for n_, sz, sp, bl, al, hot in ((90, .0015, .30, 0, .55, 0), (34, .0034, .55, .0010, .50, 0), (9, .0125, 1.0, .0060, .30, 0), (int(26 * embers), .0017, .50, 0, .95, 1)):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for i in range(int(n_ * min(1.4, k))):
            x0, y0, ph, q = r.random(), r.random(), r.uniform(0, 6.3), r.uniform(.6, 1.4); x = (x0 + way * drift * sp * q + .02 * math.sin(t * 1.7 * q + ph)) % 1.1 - .05; y = (y0 + (.030 if not hot else -.05) * q * t + .05 * drift * sp + .018 * math.sin(t * 2.3 * q + ph)) % 1.06 - .03
            if sz > .003 and any(math.hypot(x - a, (y - b) * H / W) < c for a, b, c in clear): continue
            s = sz * q * W * 1.7; l = s * (1 + (5. if hot else 2.6) * g * sp); f = s * (.45 + .4 * math.sin(t * 2.6 * q + ph)); c = int(255 * al)
            if sz < .003: d.line((x * W, y * H, x * W - way * l, y * H - l * .12), fill=c, width=max(1, round(s * .8)))
            else: d.ellipse((x * W - l, y * H - abs(f) - s * .25, x * W + l, y * H + abs(f) + s * .25), fill=c)
        if hot:
            e = np.asarray(m, np.float32)[..., None] / 255; e2 = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 170)), np.float32)[..., None] / 255; im = Image.fromarray(np.clip(np.asarray(im, np.float32) + (e * 1.1 + e2 * 2.2) * np.array((255, 140, 56), np.float32), 0, 255).astype(np.uint8))
        else: im.paste(ash, (0, 0), m.filter(ImageFilter.GaussianBlur(bl * W)) if bl else m)
    im.save(path)
