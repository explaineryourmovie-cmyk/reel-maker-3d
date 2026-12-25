"""Breaking mirror, version 2 (2026-12-23, person on version 1: "cartoonish, it is just cracking from the middle, no impact").
What made version 1 a cartoon: a regular white spider web, over his face, and nobody touched the glass. Rules now:
  1. Something HITS the glass (a fist), the cracks start there, off the middle, and cross the whole picture in 2-3 frames.
  2. Real glass breaks into long splinters that are not lined up, and every piece is a small mirror of its own: it shows the picture shifted and a bit lighter or darker.
  3. Edges are thin and uneven, never one white line. Chips spray, pieces slip more with every beat and some fall out.
  4. The burst is real 3D (perspective, thickness, light on each piece) and hangs in slow motion for one beat before it flies off.
crack(path, c, unit, t, reach, slip, hits, falls): t = seconds since the hit, reach = how far the cracks are (metres), slip = 0-1, keep = (x, y, radius) where no piece falls out (his face), hits = seconds when glass jumps (chips), falls = seconds when pieces drop out.
burst(path, asset, d, hold): d = seconds after the cut, hold = seconds of slow motion (one beat).
c = where it was hit on screen in 0-1, unit = one metre on the glass as a share of the picture width, so the cracks stay on the glass while the camera moves.
The burst needs the last mirror picture: render that frame once with GLASS_OUT=<reel folder>, it writes glass.jpg + glass.json. Use it once per reel, it is the loudest cut there is."""
import json, math, os, random
RMAX = 4.2; _C = {}
def cells(seed=4):
    """list of pieces: (radius of its middle, its points in metres from the hit). Neighbours share their edges."""
    if seed in _C: return _C[seed]
    rn = random.Random(seed); N = 17; A = sorted(2 * math.pi * (k + rn.uniform(-.38, .38)) / N for k in range(N)); out = []
    def wob(amp):
        q = [(rn.uniform(2, 9), rn.uniform(0, 6.3), amp * rn.uniform(.3, 1)) for _ in range(3)]; return lambda r: sum(a * math.sin(f * math.sqrt(r) * 2 + p) for f, p, a in q)
    def top(a, g): w = wob(.055 * g); return lambda r: a + w(r)
    L = [top(A[k], (2 * math.pi / N)) for k in range(N)]; pt = lambda f, r: (r * math.cos(f(r)), r * math.sin(f(r)))
    def path(f, a, b): n = max(1, int(math.log(max(b / max(a, .01), 1.01)) * 3)); return [pt(f, a * (b / a) ** (i / n)) for i in range(n + 1)]
    def sector(f, g, rf, rg, dep=0):
        while min(rf, rg) < RMAX:
            r = (rf + rg) / 2; gap = abs(g(r) - f(r)); w = max(.012, gap * r); ln = w * rn.uniform(.7, 3.2) + .012; nf, ng = rf + ln * rn.uniform(.75, 1.25), rg + ln * rn.uniform(.75, 1.25); r2 = (nf + ng) / 2; split = gap * r2 > .1 + .16 * r2 * rn.random() and dep < 5 and gap > .06
            m = None
            if split: u, w_ = rn.uniform(.34, .66), wob(.07 * gap); m = (lambda f, g, u, w_, r0: lambda x: f(x) + (g(x) - f(x)) * u + w_(x) * min(1, max(0, x - r0) / r0))(f, g, u, w_, r2)
            out.append(path(f, rf, nf) + ([pt(m, r2)] if m else []) + path(g, rg, ng)[::-1]); rf, rg = nf, ng
            if m: sector(f, m, rf, r2, dep + 1); sector(m, g, r2, rg, dep + 1); return
    for k in range(N):
        f = L[k]; g = L[(k + 1) % N] if k < N - 1 else (lambda h: lambda r: h(r) + 2 * math.pi)(L[0]); out.append([(0, 0), pt(f, .012), pt(g, .012)]); sector(f, g, .012, .012)
    o2 = []
    for P in out: x, y = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); o2.append((math.hypot(x, y), P))
    _C[seed] = o2; return o2
def pane(im, c, unit, big):
    """one or two big clean pieces that show a memory, so it reads at once (person 2026-12-23: mom in many small pieces was hard to recognise). They glow by themselves, everything else goes dark.
    big = dict(pic=picture, box=(x0, y0, x1, y1), polys=[(points, amount 0-1, dx, dy)], tear=(x, y, size) or None, dim=0-1). box, points and shifts in metres from the hit, y down; the tear in 0-1 of the picture"""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = im.size; u = W / 1080; sc = unit * W; X = lambda p: (c[0] * W + p[0] * sc, c[1] * H + p[1] * sc); x0, y0, x1, y1 = big['box']
    if big.get('dim'): im = im.point(lambda v: int(v * (1 - big['dim'])))
    pic = Image.open(big['pic']).convert('RGB'); pw, ph = pic.size
    if big.get('tear'):
        tx, ty, tz = big['tear']; tx, ty, tz = tx * pw, ty * ph, tz * pw; lay = Image.new('L', (pw, ph), 0); d = ImageDraw.Draw(lay); d.ellipse((tx - tz, ty - tz, tx + tz, ty + tz), fill=255); d.polygon([(tx - tz * .9, ty - tz * .4), (tx, ty - tz * 2.6), (tx + tz * .9, ty - tz * .4)], fill=255); pic.paste((24, 34, 48), (0, 0), lay.filter(ImageFilter.MaxFilter(5))); pic.paste((150, 212, 250), (0, 0), lay); ImageDraw.Draw(pic).ellipse((tx - tz * .55, ty - tz * .5, tx, ty + tz * .1), fill=(255, 255, 255))
    for P, k, dx, dy in big['polys']:
        if k <= 0: continue
        Q = [X((x + dx, y + dy)) for x, y in P]; (ax, ay), (bx, by) = X((x0 + dx, y0 + dy)), X((x1 + dx, y1 + dy)); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(Q, fill=int(255 * min(1, k))); sh = m.filter(ImageFilter.GaussianBlur(16 * u)).point(lambda v: int(v * .8)); im.paste((4, 6, 10), (int(6 * u), int(12 * u)), sh)
        fx, fy = pw / (bx - ax), ph / (by - ay); t = pic.transform((W, H), Image.AFFINE, (fx, 0, -ax * fx, 0, fy, -ay * fy), Image.BILINEAR); g = 1 + .9 * max(0, 1 - k) + .12; t = t.point(lambda v: min(255, int(v * g))); im.paste(t, (0, 0), m)
        d = ImageDraw.Draw(im); n = len(Q); mx, my = sum(q[0] for q in Q) / n, sum(q[1] for q in Q) / n
        for i in range(n):   # ground edge: light where it faces the lamp, dark on the other side
            a, b = Q[i], Q[(i + 1) % n]; up = (a[1] + b[1]) / 2 - my + ((a[0] + b[0]) / 2 - mx) * .5 < 0; d.line((a, b), fill=(222, 238, 248) if up else (120, 146, 162), width=max(1, int((4.2 if up else 3) * u * min(1, k))))
    return im
def _chips(im, X, u, t, hits, seed=2):
    """little splinters that spray away from the hit and fall"""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im, 'RGBA')
    for h, (t0, n, pw) in enumerate(hits):
        s = t - t0
        if not 0 <= s < .75: continue
        rn = random.Random(seed + h)
        for _ in range(n):
            a = rn.uniform(0, 6.283); v = pw * rn.uniform(.25, 1) ** 1.5 * 2.6; r0 = rn.uniform(.02, .1 if h == 0 else .7); life = rn.uniform(.3, .75); sz = rn.uniform(.002, .0085); sp = rn.uniform(-25, 25); br = rn.randint(150, 255)
            if s > life: continue
            f = lambda q: (math.cos(a) * (r0 + v * q * (1 - .5 * q)), math.sin(a) * (r0 + v * q * (1 - .5 * q)) + 3.2 * q * q); p, p0 = f(s), f(max(0, s - .018)); al = int(255 * min(1, (life - s) / .15) * (.55 + .45 * math.sin(sp * s * 2)))
            q0, q1 = X(p0), X(p); e = X((p[0] + sz * math.cos(sp * s), p[1] + sz * math.sin(sp * s))); g = X((p[0] - sz * .8 * math.sin(sp * s), p[1] + sz * .5 * math.cos(sp * s))); d.polygon([q0, e, q1, g], fill=(br, min(255, br + 8), 255, max(30, al)))
def crack(path, c, unit, t, reach, slip=0., hits=(), falls=(), seed=4, keep=(9, 9, 0), mem=None, blood=(), big=None, through=False):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    if t < 0 or reach <= 0: return
    im = Image.open(path).convert('RGB'); im = pane(im, c, unit, big) if big and through else im; W, H = im.size; u = W / 1080; X = lambda p: (c[0] * W + p[0] * unit * W, c[1] * H + p[1] * unit * W); C = cells(seed); rn = random.Random(seed + 1)
    ids = Image.new('I', (W, H), 0); d = ImageDraw.Draw(ids); T = [(0, 0, 0, 0, 1, 0, 1., 0, 0, 0, 0)]; drop = []
    for i, (r, P) in enumerate(C):
        q = [rn.uniform(-1, 1) for _ in range(6)]; e = rn.random(); f_ = rn.random(); on = min(1, max(0, (reach - r) / (.12 + .1 * r)) + .0); Q = [X(p) for p in P]
        if max(p[0] for p in Q) < -40 or min(p[0] for p in Q) > W + 40 or max(p[1] for p in Q) < -40 or min(p[1] for p in Q) > H + 40 or on <= 0: continue
        mx, my = X((sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))); near = 1 / (1 + 1.4 * r); s = (.35 + .65 * slip) * on; sc = unit * W
        fall = None
        if .1 < r < .75 and f_ < .3 and falls and not ((my - c[1] * H) / sc < keep[1] and min(p[0] for p in P) < keep[0] + keep[2] and max(p[0] for p in P) > keep[0] - keep[2]) and min(math.hypot(p[0] - keep[0], p[1] - keep[1]) for p in P + [((mx - c[0] * W) / sc, (my - c[1] * H) / sc)]) > keep[2]:
            k = int(f_ / .3 * len(falls)); fall = t - falls[k]
            if fall > 0: drop.append((i, fall, q, Q, mx, my))
        hole = 1 if fall is not None and fall > 0 else 0; d.polygon(Q, fill=len(T)); sz = max(20 * u, max(abs(p[0] - mx) + abs(p[1] - my) for p in Q))
        T.append((mx, my, q[0] * .034 * sc * s * near, (q[1] * .03 + .012 * slip) * sc * s * near, 1 + .07 * q[2] * s, .05 * q[3] * s, 1 + (.3 * q[4] - .04) * s * (.5 + near * .7), .22 * q[5] * s / sz, .22 * q[0] * s / sz, min(1, .16 + 1. * e ** 1.4) * on, hole))
    I = np.asarray(ids).astype(np.int32); T = np.array(T, np.float32); a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); V_ = T[I]; dx, dy = xx - V_[..., 0], yy - V_[..., 1]; act = I > 0
    sx = np.where(act, V_[..., 0] + dx * V_[..., 4] - dy * V_[..., 5] + V_[..., 2], xx); sy = np.where(act, V_[..., 1] + dy * V_[..., 4] + dx * V_[..., 5] + V_[..., 3], yy); src = a[np.clip(sy, 0, H - 1).astype(int), np.clip(sx, 0, W - 1).astype(int)]
    b = src * np.where(act, V_[..., 6] + dx * V_[..., 7] + dy * V_[..., 8], 1)[..., None] + (np.maximum(0, V_[..., 6] - 1.08) * 90 * act)[..., None]
    if mem and mem[1] > 0:   # (picture, amount 0-1, (x, y, rx, ry) on screen that stays free, shift up): the pieces show a memory instead of him. It glows by itself, so it stays when the light goes out
        mi = np.asarray(Image.open(mem[0]).convert('RGB').resize((W, H)), np.float32); kx, ky, krx, kry = mem[2]; rs = np.random.RandomState(8).rand(len(T) + 1); cxn, cyn = T[:, 0] / W, T[:, 1] / H; fr = ((cxn - kx) / krx) ** 2 + ((cyn - ky) / kry) ** 2; al = np.clip((mem[1] * 1.35 - rs[:len(T)]) * 6, 0, 1) * (fr > 1) * np.clip((.6 - cyn) * 14, 0, 1); al[0] = 0
        ms = mi[np.clip(sy + mem[3] * H, 0, H - 1).astype(int), np.clip(sx, 0, W - 1).astype(int)] * np.clip(V_[..., 6], .8, 1.3)[..., None] * 1.12; al = al[I][..., None] * .93; b = b * (1 - al) + ms * al
    hole = V_[..., 10] > 0; sh_ = np.asarray(Image.fromarray(((~hole) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9 * u)), np.float32) / 255; sh_ = np.roll(sh_, (int(7 * u), int(7 * u)), (0, 1)); gn = .94 + .06 * np.sin((xx - c[0] * W) / (unit * W) * 190 + 3 * np.sin((yy - c[1] * H) / (unit * W) * 5)); b[hole] = (np.array((44, 37, 35), np.float32) * (gn * (1 - .85 * sh_))[..., None])[hole]   # the board behind the mirror, in the shadow of the glass around it
    def edge(w, sg): return I != np.roll(I, (sg * w, sg * w), (0, 1))
    w1 = max(1, int(round(1.6 * u))); w2 = max(1, int(round(2.6 * u))); hi = edge(w1, 1) * V_[..., 9]; dk = edge(w2, -1).astype(np.float32); hi[:3] = hi[:, :3] = 0; dk[-6:] = dk[:, -6:] = 0
    sm = lambda m, s_: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s_ * u)), np.float32)[..., None] / 255
    b = b * (1 - .72 * sm(dk, .7)); h_ = sm(hi, .6); b = b * (1 - .5 * h_) + np.array((205, 226, 240), np.float32) * h_ * .95 + np.array((120, 160, 190), np.float32) * sm(hi, 5) * .35
    rr = np.hypot(xx - c[0] * W, yy - c[1] * H) / (unit * W); gr = np.random.RandomState(5).rand(H // 3 + 1, W // 3 + 1); gr = np.kron(gr, np.ones((3, 3)))[:H, :W]; cr = np.clip(1 - rr / (.05 + .05 * gr), 0, 1)[..., None] * min(1, reach * 4); b = b * (1 - .75 * cr) + np.array((206, 222, 232), np.float32) * cr * (.45 + .4 * gr[..., None])   # crushed white glass where it was hit
    if blood:   # (x, y, size, seconds since) in metres from the hit: a small smear and a few slow drips, on the glass
        m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
        for h, (bx, by, sz, tb) in enumerate(blood):
            if tb < 0: continue
            q = random.Random(40 + h); g = min(1, .55 + tb * 3); ra = [sz * g * q.uniform(.55, 1.15) for _ in range(14)]; dm.polygon([X((bx + ra[k] * math.cos(k * .4488), by + ra[k] * .85 * math.sin(k * .4488))) for k in range(14)], fill=235)
            for _ in range(11): a_, d_ = q.uniform(0, 6.283), sz * q.uniform(1.1, 2.9) * g; z = sz * q.uniform(.04, .15); cx_, cy_ = X((bx + d_ * math.cos(a_), by + d_ * math.sin(a_))); z *= unit * W; dm.ellipse((cx_ - z, cy_ - z, cx_ + z, cy_ + z), fill=220)
            for _ in range(3): x_ = bx + sz * q.uniform(-.6, .6); ln = sz * q.uniform(1.2, 4.2) * (1 - math.exp(-max(0, tb - .1) * q.uniform(.8, 1.8))); w_ = sz * q.uniform(.09, .15) * unit * W; (x1, y1), (x2, y2) = X((x_, by)), X((x_, by + sz * .5 + ln)); dm.rectangle((x1 - w_ * .7, y1, x1 + w_ * .7, y2), fill=215); dm.ellipse((x2 - w_, y2 - w_, x2 + w_, y2 + w_ * 1.4), fill=235)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.3 * u)), np.float32)[..., None] / 255; lum = b.mean(2, keepdims=True) / 255; b = b * (1 - .86 * m) + np.array((150, 10, 14), np.float32) * m * (.42 + .5 * lum)
    im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); old = Image.fromarray(a.astype(np.uint8))
    for i, s, q, Q, mx, my in drop:   # pieces that let go: tip forward, slide down
        oy = 4.9 * s * s * unit * W; an = q[2] * 5 * s; k = 1 + .25 * s; x = [(mx + ((p[0] - mx) * math.cos(an) - (p[1] - my) * math.sin(an)) * k + q[0] * .2 * s * W * unit, my + oy + ((p[0] - mx) * math.sin(an) + (p[1] - my) * math.cos(an)) * k * max(.35, math.cos(3 * s))) for p in Q]
        if min(p[1] for p in x) > H: continue
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(x, fill=255); g = .8 + .45 * q[4]; im.paste(tuple(int(z * .3) for z in (20, 26, 34)), (int(5 * u), int(8 * u)), m.filter(ImageFilter.GaussianBlur(3 * u)).point(lambda v: v // 2)); t_ = old.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -oy)).point(lambda v: min(255, int(v * g + 14))); im.paste(t_, (0, 0), m); ImageDraw.Draw(im).line(x + [x[0]], fill=(196, 218, 232), width=max(1, int(1.6 * u)))
    im = pane(im, c, unit, big) if big and not through else im   # through = the last hit breaks the big pieces too
    _chips(im, X, u, t, hits); im.save(path); G = os.environ.get('GLASS_OUT')
    if G: im.save(G + '/glass.jpg', quality=94); json.dump(dict(c=list(c), unit=unit, seed=seed), open(G + '/glass.json', 'w'))
def _time(d, hold): return d if d < .075 else .075 + (d - .075) * .2 if d < hold else .075 + (hold - .075) * .2 + (d - hold) * .2 + 3.4 * (d - hold) ** 2   # bang, slow motion for one beat, then everything flies off
def burst(path, asset, d, hold=.5, dur=.85, subs=6, at=None):
    """real 3D pieces: they leave the hit first, turn, catch the light and pass the lens. at = burst centre on screen if it is not the crack centre"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    if not os.path.exists(asset + '/glass.jpg') or d >= dur: return
    base = Image.open(path).convert('RGB'); W, H = base.size; old = Image.open(asset + '/glass.jpg').convert('RGB').resize((W, H), Image.LANCZOS); q = json.load(open(asset + '/glass.json')); c, unit = q['c'], q['unit']; at = at or q.get('at') or c; cx, cy = c[0] * W, c[1] * H; sc = unit * W; u = W / 1080
    D0 = 1.15 / unit; ax, ay = at[0] * W, at[1] * H; acc = np.zeros((H, W, 3), np.float32); lt = np.array((-.45, -.6, .66)); PC = []; rn = random.Random(9)
    for r, P in cells(q['seed']):
        S = [(cx + x * sc, cy + y * sc) for x, y in P]; v = [rn.uniform(-1, 1) for _ in range(6)]
        if max(p[0] for p in S) < 0 or min(p[0] for p in S) > W or max(p[1] for p in S) < 0 or min(p[1] for p in S) > H: continue
        PC.append((S, v))
    for s in range(subs):
        t = _time(d + s / subs / 30 * .8, hold); im = base.copy(); L = []
        for S, v in PC:
            mx, my = sum(p[0] for p in S) / len(S), sum(p[1] for p in S) / len(S); X, Y_ = (mx - ax) / sc, (my - ay) / sc; R = math.hypot(X, Y_); tt = max(0, t - .02 * R); pw = 1 / (.35 + R * unit * 1.6)
            ux, uy = X / (R + 1e-6), Y_ / (R + 1e-6); vz = (2.6 + 1.5 * v[0]) * pw * D0 * .52; vr = (.9 + .5 * v[1]) * pw * D0 * .55; x, y, z = X + (ux * vr + .25 * v[2] * D0 * .3) * tt, Y_ + (uy * vr + .25 * v[3] * D0 * .3) * tt + 2.6 * tt * tt, vz * tt
            if z > D0 * .8: continue
            k = 1 / (1 - z / D0); w = 9 * tt * pw * (.5 + abs(v[4])); axs = np.array((v[2], v[3], .5 * v[5])); axs = axs / (np.linalg.norm(axs) + 1e-6); K = np.array(((0, -axs[2], axs[1]), (axs[2], 0, -axs[0]), (-axs[1], axs[0], 0))); M = np.eye(3) + math.sin(w) * K + (1 - math.cos(w)) * K @ K; L.append((z, x, y, k, M, S, mx, my, v))
        for z, x, y, k, M, S, mx, my, v in sorted(L, key=lambda e: e[0]):
            def pr(px, py, dz=0.):   # a point of the piece (screen pixels of the old picture) to the screen
                q3 = M @ np.array(((px - mx) / sc, (py - my) / sc, dz)); kk = 1 / max(.12, 1 - (z + q3[2]) / D0); return ax + (x + q3[0]) * sc * kk, ay + (y + q3[1]) * sc * kk
            F = [pr(*p) for p in S]; x0, y0, x1, y1 = min(p[0] for p in F), min(p[1] for p in F), max(p[0] for p in F), max(p[1] for p in F)
            if x1 < 0 or y1 < 0 or x0 > W or y0 > H or x1 - x0 > 2.4 * W: continue
            bk = [pr(*p, -.013) for p in S]; n = M[:, 2]; fr = n[2] > 0; dif = max(0, float(n @ lt)) if fr else max(0, float(-n @ lt)); spec = max(0., 1 - abs(float(n @ np.array((-.24, -.33, .91))) - 1) * 9) * (1 if v[1] > -.2 else .3) * min(1, tt * 14)
            bl = max(0, (z / D0 - .42)) * 26 * u; pad = int(bl * 3 + 6 * u); X0, Y0 = int(max(0, min(x0, min(p[0] for p in bk)) - pad)), int(max(0, min(y0, min(p[1] for p in bk)) - pad)); X1, Y1 = int(min(W, max(x1, max(p[0] for p in bk)) + pad + 1)), int(min(H, max(y1, max(p[1] for p in bk)) + pad + 1)); w_, h_ = X1 - X0, Y1 - Y0
            if w_ < 2 or h_ < 2: continue
            lay = Image.new('RGB', (w_, h_), (84, 112, 116)); m = Image.new('L', (w_, h_), 0); dm = ImageDraw.Draw(m); O = lambda A_: [(p[0] - X0, p[1] - Y0) for p in A_]; dl = ImageDraw.Draw(lay); f_, b_ = O(F), O(bk)
            for i in range(len(f_)): j = (i + 1) % len(f_); Q = [f_[i], f_[j], b_[j], b_[i]]; e = .35 + .65 * abs(math.sin(math.atan2(f_[j][1] - f_[i][1], f_[j][0] - f_[i][0]) + v[0])); dl.polygon(Q, fill=(int(150 * e), int(196 * e), int(200 * e))); dm.polygon(Q, fill=255)
            fm = Image.new('L', (w_, h_), 0); ImageDraw.Draw(fm).polygon(f_, fill=255); m.paste(255, (0, 0), fm)
            if fr and abs(n[2]) > .1:
                sx0, sy0, sx1, sy1 = min(p[0] for p in S), min(p[1] for p in S), max(p[0] for p in S), max(p[1] for p in S); so = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)]; de = O([pr(*p) for p in so]); A, B = [], []
                for (X_, Yy), (xs, ys) in zip(de, so): A += [[X_, Yy, 1, 0, 0, 0, -xs * X_, -xs * Yy], [0, 0, 0, X_, Yy, 1, -ys * X_, -ys * Yy]]; B += [xs, ys]
                try: tx = old.transform((w_, h_), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(A), np.array(B))), Image.BILINEAR)
                except np.linalg.LinAlgError: tx = Image.new('RGB', (w_, h_), (120, 130, 140))
                fl = min(1, tt * 12); g = 1 + (.42 + .75 * dif - 1) * fl; ad = (70 * spec + 14 * v[4]) * fl; tx = tx.point(lambda p_: int(min(255, max(0, p_ * g + ad))))
            else: tx = Image.new('RGB', (w_, h_), tuple(int(p_ * (.5 + dif)) for p_ in (70, 76, 86)))   # the dull back of a mirror
            lay.paste(tx, (0, 0), fm); dl.line(f_ + [f_[0]], fill=(198, 220, 232) if v[5] > 0 else (120, 142, 156), width=max(1, int(1.5 * u * min(2.5, k))))
            if bl > .8: lay = lay.filter(ImageFilter.GaussianBlur(bl)); m = m.filter(ImageFilter.GaussianBlur(bl))
            im.paste(lay, (X0, Y0), m)
        acc += np.asarray(im, np.float32)
    im = Image.fromarray(np.clip(acc / subs, 0, 255).astype(np.uint8)); _chips(im, lambda p: (ax + p[0] * sc, ay + p[1] * sc), u, _time(d, hold) * 1.6, [(0, 150, 1.6)], 11); im.save(path)
LID = (7, 8, 13)
def lids(path, k, mid=.5, slit=.03):
    """black bars close from top and bottom like an eye that shuts. k = 0 open .. 1 only a slit left around mid"""
    from PIL import Image, ImageDraw
    if k <= 0: return
    im = Image.open(path).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im); t, b = H * (mid - slit / 2) * k, H * (1 - (1 - mid - slit / 2) * k); d.rectangle((0, 0, W, t), fill=LID); d.rectangle((0, b, W, H), fill=LID); im.save(path)
def lids_burst(path, asset, d, hold=.1, dur=.6):
    """boom: the closed picture is black glass and flies open from the hit. asset = folder with glass.jpg (the closed frame) and glass.json (c = hit on screen)"""
    burst(path, asset, d + .02, hold, dur)
if __name__ == '__main__':
    C = cells(); assert 150 < len(C) < 2500, len(C)
    ar = sum(abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2 for r, P in C); assert ar > 3 * RMAX ** 2 * .9, ar   # the pieces fill the glass without holes
    print('shatter OK', len(C), 'pieces')
