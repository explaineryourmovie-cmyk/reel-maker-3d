"""Anime impact on the finished picture (2026-12-24, the person: "the punches should feel like he's in an anime fight").
manga2(path, c, far, ..)   one frame of three flat tones with speed lines into c. At most two of these per second
burst_lines(path, c, k, seed)      speed lines round the hit, the middle stays clear
ring(path, p, age, k, col)         shock wave that runs over the ground from the world point p
whip(path, dx, dy, zoom, far)      shutter blur of a thrown camera (dx, dy in picture widths/heights). What is nearer than far metres stays much sharper, so the fighter can be read
Panel(files).paint(path, n, r0, r1, side)   a slanted manga panel with a memory slams in on beat r0 and is smashed by the punch on r1"""
import math, os, random
from stickfig import *
from stick_stage import proj, S
V = Vector
def jag(im, c, rad, col, seed, wide=.05):
    """shock ring made of spikes, rad in picture widths"""
    from PIL import ImageDraw
    W, H = im.size; d = ImageDraw.Draw(im); rn = random.Random(seed); cx, cy = c[0] * W, c[1] * H
    for i in range(110): a = 2 * math.pi * (i + rn.random()) / 110; r0 = W * rad * rn.uniform(.88, 1.0); r1 = W * (rad + wide * rn.uniform(.4, 2.4)); w = .035; d.polygon([(cx + r0 * math.cos(a - w), cy + r0 * math.sin(a - w)), (cx + r0 * math.cos(a + w), cy + r0 * math.sin(a + w)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=col)
def splat(path, c, fi, k=1.0, seed=1, col=(255, 252, 244), dirx=-1):
    """white torn burst on the contact, 5 frames: full, wider, then it breaks up into pieces that fly off"""
    from PIL import Image, ImageDraw, ImageFilter
    if not 0 <= fi < 5: return
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); rn = random.Random(seed); cx, cy = c[0] * W, c[1] * H; R0 = W * .17 * k * (.8, 1.0, 1.12, 1.22, 1.3)[fi]; s_ = 1 if dirx >= 0 else -1
    for i in range(70):   # torn streaks, long where the punch goes, short behind it
        a = rn.uniform(0, 2 * math.pi); f = .55 + .75 * max(0, math.cos(a) * s_); r1 = R0 * f * rn.uniform(.5, 1.7); r0 = R0 * (0, .05, .38, .72, 1.0)[fi] * f * rn.uniform(.6, 1.1); w = rn.uniform(.03, .13)
        if r1 > r0: rm = r0 + (r1 - r0) * rn.uniform(.2, .5); d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + rm * math.cos(a - w), cy + rm * math.sin(a - w)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + rm * math.cos(a + w), cy + rm * math.sin(a + w))], fill=255)
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W * .0018)).point(lambda v: int(v * (1, .95, .9, .8, .6)[fi]))); im.save(path)
def fog(path, t, z0, col, k=.6, low=1.5, seed=2):
    """fog that lies on the ground and thickens behind the fighters (from z0 metres on). It takes the light away, it never glows"""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.z.npy'); h, w = z.shape; M = S.camera.matrix_world.normalized(); hh = math.tan(S.camera.data.angle_y / 2); v = (1 - 2 * (np.arange(h) + .5) / h) * hh; u = (2 * (np.arange(w) + .5) / w - 1) * hh * W / H; Z = np.minimum(z, 14.); tall = M.translation.z + Z * (-M[2][2] + M[2][1] * v[:, None] + M[2][0] * u[None])
    g = np.random.default_rng(seed); up = lambda n: np.asarray(Image.fromarray((g.random((n * 2, n * 3)) * 255).astype(np.uint8)).resize((w * 2, h), Image.BICUBIC), np.float32) / 255; n_ = np.zeros((h, w), np.float32)
    for q, sp, am in ((3, .035, .6), (7, .07, .4)): n_ += am * np.roll(up(q), int(sp * t * w), 1)[:, :w]
    a = k * (1 - np.exp(-np.maximum(0, Z - z0) / 2.6)) * np.clip(1.15 - tall / (2 * low), .25, 1.) * (.45 + 1.1 * n_); a = np.asarray(Image.fromarray((np.clip(a, 0, .92) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255
    x = np.asarray(im, np.float32); Image.fromarray(np.clip(x * (1 - a) + np.array(col) * 255 * a, 0, 255).astype(np.uint8)).save(path)
def smear(path, pts, col, wid, k=1.0):
    """the fist drawn as one stretched stroke along its way, wid = metres at the fist, thin at the tail"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; M = S.camera.matrix_world.normalized().inverted(); foc = .5 / math.tan(S.camera.data.angle_y / 2) * H; Q = []
    for i, p in enumerate(pts):
        z = -(M @ V(p)).z
        if z < .4: return
        x, y = proj(p); Q.append((x * W, y * H, wid * foc / z * (i / (len(pts) - 1)) ** .7))
    if math.hypot(Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1]) < .05 * W: return
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); n = len(Q); rn = random.Random(3)
    for j in range(9):
        o = (j / 8 - .5) * 2; st_ = rn.randint(0, 3)
        for i in range(st_, n - 1):
            a, b = Q[i], Q[i + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L; d.line((a[0] + nx * a[2] * o, a[1] + ny * a[2] * o, b[0] + nx * b[2] * o, b[1] + ny * b[2] * o), fill=int(235 * k * ((i + 1) / n) ** 1.1), width=max(1, int(b[2] * .30)))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W * .002))); im.save(path)
def burst_lines(path, c, k, seed=1, col=(255, 250, 236), n=80, inner=.34):
    from PIL import Image, ImageDraw, ImageFilter
    if k <= .02: return
    im = Image.open(path).convert('RGB'); W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); rn = random.Random(seed); cx, cy = c[0] * W, c[1] * H; R = 1.5 * H
    for i in range(n):
        a = 2 * math.pi * (i + rn.random()) / n; r0 = W * inner * rn.uniform(.9, 2.3); w = rn.uniform(.0012, .0075)
        d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + R * math.cos(a - w), cy + R * math.sin(a - w)), (cx + R * math.cos(a + w), cy + R * math.sin(a + w))], fill=int(255 * min(1, k) * rn.uniform(.3, 1)))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W / 1080))); im.save(path)
def keepz(path):
    """goes into pre: keeps the depth picture for manga2, which is painted in post"""
    import shutil; shutil.copy(path + '.z.npy', path + '.far.npy')
def manga2(path, c, far, dark=(14, 6, 12), lit=(255, 244, 226), mid=(206, 26, 30), seed=1, flip=0, rad=0):
    """three flat tones: everything beyond far metres turns dark with speed lines, the fighters stay bright with their ink lines, so the pose reads in one frame"""
    import numpy as np
    from PIL import Image, ImageFilter
    dark, lit = (lit, dark) if flip else (dark, lit); im = Image.open(path).convert('RGB'); W, H = im.size; z = np.load(path + '.far.npy'); os.remove(path + '.far.npy'); h_, w_ = z.shape; M = S.camera.matrix_world.normalized(); hh = math.tan(S.camera.data.angle_y / 2); v_ = (1 - 2 * (np.arange(h_) + .5) / h_) * hh; u_ = (2 * (np.arange(w_) + .5) / w_ - 1) * hh * W / H; tall = M.translation.z + z * (-M[2][2] + M[2][1] * v_[:, None] + M[2][0] * u_[None]) > .03; up = lambda m: np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) > 127; fg = up((z < far) & tall)
    Image.new('RGB', (W, H), dark).save(path); burst_lines(path, c, 1, seed, lit, 120, .22); o = np.array(Image.open(path)); a = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 900))).astype(np.int16); l = a.mean(2); red = (a[..., 0] - a[..., 2] > 45) & (a[..., 1] < .72 * a[..., 0]); t = np.where((l < 42)[..., None], np.array(dark), np.where(red[..., None], np.array(lit if flip else mid), np.array(lit)))
    o[fg] = t[fg]; im = Image.fromarray(o.astype(np.uint8)); rad and jag(im, c, rad, lit, seed); im.save(path)
def ring(path, p, age, k=1.0, col=(255, 240, 215), T=.42, R=3.2):
    from PIL import Image, ImageDraw, ImageFilter
    if not 0 <= age < T: return
    im = Image.open(path).convert('RGB'); W, H = im.size; u = age / T; M = S.camera.matrix_world.normalized().inverted(); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); rn = random.Random(4); e = 1 - (1 - u) ** 2.4
    for w, al in ((1., 1.), (.80, .45)):
        q = []
        for i in range(73):
            a = 2 * math.pi * i / 72; v = V(p) + V((math.cos(a), math.sin(a), 0)) * (R * e * w + .1 + .05 * math.sin(a * 9 + 3 * w)); q.append(None if (M @ v).z > -.3 else proj(v))
        for a, b in zip(q, q[1:]):
            if a and b: d.line((a[0] * W, a[1] * H, b[0] * W, b[1] * H), fill=int(255 * al * k * (1 - u) ** 1.2), width=max(1, int(W * .011 * (1 - .6 * u))))
    im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(W * .0035))); im.save(path)
def whip(path, dx, dy, zoom=1.0, far=3.0, shutter=.34, hero=.10):
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size; L = math.hypot(dx * W, dy * H) + abs(zoom - 1) * W * .5
    if L * shutter < .006 * W: return
    def go(sh):
        n = int(max(2, min(26, L * sh / (.005 * W)))); s = np.zeros((H, W, 3), np.float32)
        for i in range(n): f = ((i + .5) / n - .5) * sh; z = 1 + (zoom - 1) * f; s += np.asarray(im.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 - W / 2 / z - dx * W * f, 0, 1 / z, H / 2 - H / 2 / z - dy * H * f), Image.BICUBIC), np.float32)
        return s / n
    z = np.load(path + '.z.npy'); m = np.asarray(Image.fromarray(((z < far) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W * .006)), np.float32)[..., None] / 255
    a = go(shutter); Image.fromarray(np.clip(a + (go(shutter * hero) - a) * m, 0, 255).astype(np.uint8)).save(path)
class Panel:
    def __init__(s, file, quad, tint=(255, 60, 50)): s.f, s.q, s.t = file, quad, tint   # quad = 4 corners in picture parts, clockwise from top left
    def _card(s, W, H, zoom):
        from PIL import Image, ImageDraw, ImageEnhance, ImageOps
        im = Image.open(s.f).convert('RGB'); x0, x1 = min(p[0] for p in s.q), max(p[0] for p in s.q); y0, y1 = min(p[1] for p in s.q), max(p[1] for p in s.q); w, h = int((x1 - x0) * W), int((y1 - y0) * H); k = max(w / im.width, h / im.height) * zoom; im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS); a, b = (im.width - w) // 2, (im.height - h) // 2; im = im.crop((a, b, a + w, b + h)); g = ImageOps.colorize(ImageOps.autocontrast(im.convert('L')), (18, 4, 10), (255, 236, 226), mid=s.t); im = ImageEnhance.Contrast(Image.blend(im, g, .55)).enhance(1.15)
        P = [((x - x0) * W, (y - y0) * H) for x, y in s.q]; m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(P, fill=255); d = ImageDraw.Draw(im); u = W / 1080
        for wd, c in ((34, (8, 6, 10)), (22, (250, 246, 238))): d.line(P + [P[0], P[1]], fill=c, width=int(wd * u), joint='curve')
        o = Image.new('RGBA', (w, h)); o.paste(im, (0, 0), m); return o, int(x0 * W), int(y0 * H)
    def paint(s, path, sec, dur, side=-1):
        """sec since it slammed in, dur = seconds until the punch that smashes it"""
        from PIL import Image, ImageDraw
        if not 0 <= sec < dur + .30: return
        im = Image.open(path).convert('RGB'); W, H = im.size
        if sec < dur:
            o, x, y = s._card(W, H, 1.18 - .10 * min(1, sec / .5)); k = (1.0, .32, -.05, .02, 0)[min(4, int(round(sec * 30)))]; sh = .012 * W * math.sin(sec * 90) * math.exp(-sec * 14); im.paste(o, (int(x + side * k * W), int(y + sh)), o)
        else:
            o, x, y = s._card(W, H, 1.08); a = sec - dur + .034; rn = random.Random(7); w, h = o.size; nx, ny = 5, 3; G = {(i, j): (w * (i + (rn.uniform(-.34, .34) if 0 < i < nx else 0)) / nx, h * (j + (rn.uniform(-.34, .34) if 0 < j < ny else 0)) / ny) for i in range(nx + 1) for j in range(ny + 1)}; hx, hy = w * .5, h * 1.2
            for i in range(nx):
                for j in range(ny):
                    for tr in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1), (i, j + 1))):
                        P = [G[q] for q in tr]; cx, cy = sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3; x0, y0, x1, y1 = [int(v) for v in (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P) + 1, max(p[1] for p in P) + 1)]; m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(p[0] - x0, p[1] - y0) for p in P], fill=255); t = o.crop((x0, y0, x1, y1)); t.putalpha(Image.composite(t.getchannel('A'), Image.new('L', t.size, 0), m)); an = math.atan2(cy - hy, cx - hx) + rn.uniform(-.3, .3); v = W * rn.uniform(1.6, 3.8); e = (1 - math.exp(-5 * a)) / 5 * 1.6; z = 1 + 1.6 * a * rn.uniform(.2, 1.5); t = t.resize((max(1, int(t.width * z)), max(1, int(t.height * z)))).rotate(rn.uniform(-500, 500) * a, expand=True); im.paste(t, (int(x + cx + math.cos(an) * v * e - t.width / 2), int(y + cy + math.sin(an) * v * e + .9 * H * a * a - t.height / 2)), t)
        im.save(path)
