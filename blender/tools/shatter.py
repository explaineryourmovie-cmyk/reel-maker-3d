"""Breaking mirror (2026-12-23, person: "the mirror splashes into pieces and the transition hits like that").
crack(path, c, unit, n): cracks on the glass, n = how many rings are broken so far (one more per beat). Every piece shows the picture a little shifted, like real broken glass.
burst(path, asset, d): d seconds after the cut the pieces of the old picture fly at the viewer and the new shot is seen between them.
c = crack centre on screen in 0-1, unit = one metre on the glass as a share of the picture width, so the cracks stay on the glass while the camera moves.
The burst needs the last mirror picture: render that frame once with GLASS_OUT=<reel folder>, it writes glass.jpg + glass.json. Use it once per reel, it is the loudest cut there is."""
import json, math, os, random
RING = (0, .07, .17, .32, .55, .9, 1.45, 2.3, 3.6); NA = 13
def cells(seed=4):
    rn = random.Random(seed); A = [2 * math.pi * (k + rn.uniform(-.3, .3)) / NA for k in range(NA)]
    P = [[(R * rn.uniform(.82, 1.2) * math.cos(a + (j % 2) * .1), R * rn.uniform(.82, 1.2) * math.sin(a + (j % 2) * .1)) for a in A] for j, R in enumerate(RING)]
    return P, [(j, k, [P[j][k], P[j][(k + 1) % NA], P[j + 1][(k + 1) % NA], P[j + 1][k]] if j else [(0, 0), P[1][k], P[1][(k + 1) % NA]]) for j in range(len(RING) - 1) for k in range(NA)]
def crack(path, c, unit, n, seed=4):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    if n <= 0: return
    im = Image.open(path).convert('RGB'); W, H = im.size; X = lambda p: (c[0] * W + p[0] * unit * W, c[1] * H + p[1] * unit * W); P, C = cells(seed); rn = random.Random(seed + 1); u = W / 1080
    ids = Image.new('I', (W, H), 0); d = ImageDraw.Draw(ids); sh = [(0, 0, 1.)]
    for j, k, q in C:
        o = (rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(.86, 1.16)); g = max(0, min(1, n - j)); sh.append((o[0] * 13 * u * g, o[1] * 13 * u * g, 1 + (o[2] - 1) * g))
        if g > 0: d.polygon([X(p) for p in q], fill=len(sh) - 1)
        else: sh[-1] = (0, 0, 1.)
    I = np.asarray(ids); T = np.array(sh, np.float32)[I]; a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:H, 0:W]; a = a[np.clip(yy + T[..., 1], 0, H - 1).astype(int), np.clip(xx + T[..., 0], 0, W - 1).astype(int)] * T[..., 2:3]
    L = Image.new('L', (W, H), 0); K_ = Image.new('L', (W, H), 0); dl, dk = ImageDraw.Draw(L), ImageDraw.Draw(K_)
    def line(p, q, w, f=1.):   # a crack is a dark gap with a bright edge beside it
        a_, b_ = X(p), X(q); b_ = (a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f); w = max(1, w * u); dk.line((*a_, *b_), fill=190, width=int(round(w * 1.5))); dl.line((a_[0] + w, a_[1] - w, b_[0] + w, b_[1] - w), fill=255, width=int(round(w)))
    for j in range(len(RING) - 1):
        g = max(0, min(1, n - j))
        if g <= 0: break
        for k in range(NA):
            line(P[j][k] if j else (0, 0), P[j + 1][k], max(1.2, 4.2 - .55 * j) * rn.uniform(.6, 1.2), g)
            if g > .6 and rn.random() < .85: line(P[j + 1][k], P[j + 1][(k + 1) % NA], rn.uniform(1, 2.6))
    k = np.asarray(K_, np.float32)[..., None] / 255; l = np.asarray(L, np.float32)[..., None] / 255; gl = np.asarray(L.filter(ImageFilter.GaussianBlur(7 * u)), np.float32)[..., None] / 255
    a = a * (1 - .8 * k) + 235 * l * .85 + a * gl * .5 + 26 * gl; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path); G = os.environ.get('GLASS_OUT')
    if G: Image.open(path).save(G + '/glass.jpg', quality=93); json.dump(dict(c=list(c), unit=unit, seed=seed), open(G + '/glass.json', 'w'))
def burst(path, asset, d, dur=.5, subs=3):
    """the pieces leave from the middle outwards, tumble, grow (they come at the viewer) and are gone after dur seconds"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    if not os.path.exists(asset + '/glass.jpg') or d >= dur: return
    base = Image.open(path).convert('RGB'); W, H = base.size; old = Image.open(asset + '/glass.jpg').convert('RGB').resize((W, H), Image.LANCZOS); q = json.load(open(asset + '/glass.json')); c, unit = q['c'], q['unit']; cx, cy = c[0] * W, c[1] * H; u = W / 1080; acc = np.zeros((H, W, 3), np.float32)
    for s in range(subs):
        im = base.copy(); rn = random.Random(9); t = max(0, d + (s / subs) / 30)
        for j, k, pts in reversed(cells(q['seed'])[1]):   # outer pieces first, the middle ones are nearest
            v, ro, tu, ph, dr = rn.uniform(.75, 1.35), rn.uniform(-1, 1), rn.uniform(3, 9), rn.uniform(-.4, .4), rn.uniform(-.12, .12); P = [(cx + x * unit * W, cy + y * unit * W) for x, y in pts]; mx, my = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            x0, y0, x1, y1 = int(max(0, min(p[0] for p in P))), int(max(0, min(p[1] for p in P))), int(min(W, max(p[0] for p in P)) + 1), int(min(H, max(p[1] for p in P)) + 1)
            if x1 - x0 < 3 or y1 - y0 < 3: continue
            tt = max(0, t - .012 * j); g = 3.2 * v * tt + 15 * v * tt * tt; z = 1 + .9 * g; ang = ro * 5 * tt; sq = math.cos(min(1.35, tu * tt) if j > 0 else .8 * tu * tt); a_ = max(0, min(1, (dur - t) / .16))
            ox, oy = mx + (mx - cx) * g + dr * W * g + (0 if j else W * .25 * math.cos(k) * g), my + (my - cy) * g + ph * W * .3 * g + 900 * u * tt * tt
            if a_ <= 0 or not -W < ox < 2 * W or not -H < oy < 2 * H: continue
            w, h = x1 - x0, y1 - y0; R = int(math.hypot(w, h) * z / 2) + 6
            if R > 2.2 * W: continue
            m = Image.new('L', (w, h), 0); D_ = ImageDraw.Draw(m); LP = [(p[0] - x0, p[1] - y0) for p in P]; D_.polygon(LP, fill=255); tile = old.crop((x0, y0, x1, y1)); e = ImageDraw.Draw(tile); e.line(LP + [LP[0]], fill=(238, 248, 255), width=max(2, int(4 * u)))
            if sq < .97: tile = Image.blend(tile, Image.new('RGB', tile.size, (225, 238, 250) if ro > 0 else (12, 18, 26)), min(.45, (1 - sq) * .6))   # a tilted piece catches the light or goes dark
            ca, sa = math.cos(ang) / z, math.sin(ang) / z; sq = max(.12, abs(sq)); lx, ly = mx - x0, my - y0; M = (ca, sa, lx - (ca + sa) * R, -sa / sq, ca / sq, ly - (-sa + ca) / sq * R)
            T = tile.transform((2 * R, 2 * R), Image.AFFINE, M, Image.BILINEAR); mk = m.transform((2 * R, 2 * R), Image.AFFINE, M, Image.BILINEAR)
            if a_ < 1: mk = mk.point(lambda v_: int(v_ * a_))
            px, py = int(ox - R), int(oy - R); im.paste((6, 8, 14), (px + int(14 * u * z), py + int(20 * u * z)), mk.point(lambda v_: int(v_ * .4))); im.paste(T, (px, py), mk)
        acc += np.asarray(im, np.float32)
    Image.fromarray(np.clip(acc / subs, 0, 255).astype(np.uint8)).save(path)
if __name__ == '__main__':
    assert len(cells()[1]) == NA * (len(RING) - 1); print('shatter OK')
