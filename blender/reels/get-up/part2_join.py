"""python part2_join.py HOOK_DIR BURY_DIR PART2_DIR OUT.mp4 [1|0 words]: 0:00-0:21.6. hook 0-167, mom's line 168-227 (train.py), new training 228-383, ring 384-647 (part2.py).
tear() 377-383: the fist goes through the giant's poster and the ring stands behind the paper. dive() 598-606: the black water comes up over the lens"""
import sys, os, subprocess, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
ARGS = sys.argv[1:]; HD, TD, PD, O = ARGS[:4]; WORDS = ARGS[4] if len(ARGS) > 4 else '1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); J = '/tmp/p2'; os.makedirs(J, exist_ok=True)
sys.argv = ['part1_join.py', HD, TD, PD, O, WORDS]; import part1_join as p1
from concurrent.futures import ProcessPoolExecutor
p1.J = p1.hj.J = J; K = p1.K
def P_(n, k): return '%s/%s_%03d.png' % (PD, n, k)
def tear(front, back, out, f):
    """paper, not fire: a star of rips runs out from the knuckles, the strips curl outwards and show their pale back, scraps fly at the lens, the white light of the ring bursts through"""
    a, b = [Image.open(q).convert('RGB') for q in (front, back)]; W, Hh = a.size; r = random.Random(12); cx, cy = K(f, (377, .40), (383, .42)) * W, K(f, (377, .52), (383, .44)) * Hh; R = K(f, (376, 0.), (377, .13), (378, .30), (379, .46), (380, .62), (381, .86), (382, 1.2), (383, 2.2)) * W; n = 10; S = 2
    an = [2 * math.pi * (i + r.uniform(-.28, .28)) / n for i in range(n)]; far = [r.uniform(.95, 1.28) for _ in range(n)]; near = [r.uniform(.66, .86) for _ in range(n)]; mid = [(an[i] + (an[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0))) / 2 for i in range(n)]
    pt = lambda t, q: ((cx + math.cos(t) * q) * S, (cy + math.sin(t) * q * 1.18) * S)
    def rag(p, q, m=7):      # torn paper never runs straight
        L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / (L + 1e-6), (q[0] - p[0]) / (L + 1e-6); return [(p[0] + (q[0] - p[0]) * k / m + nx * w, p[1] + (q[1] - p[1]) * k / m + ny * w) for k in range(m) for w in [r.uniform(-.030, .030) * L if k else 0]]
    pts = [];
    for i in range(n): pts += rag(pt(an[i], R * far[i]), pt(mid[i], R * near[i])) + rag(pt(mid[i], R * near[i]), pt(an[(i + 1) % n], R * far[(i + 1) % n]))
    M = Image.new('L', (W * S, Hh * S), 0); ImageDraw.Draw(M).polygon(pts, fill=255); m = np.asarray(M.resize((W, Hh), Image.BOX), np.float32)[..., None] / 255
    A, B = np.asarray(a, np.float32) / 255, np.asarray(b, np.float32) / 255; sh = np.asarray(M.resize((W, Hh)).filter(ImageFilter.GaussianBlur(W * .03)), np.float32)[..., None] / 255; A = A * (1 - .45 * sh); k = K(f, (377, .55), (383, 0.)); B = B + (1 - B) * k * .35 * np.array((1., .97, .9)); X = A * (1 - m) + B * m
    im = Image.fromarray((np.clip(X, 0, 1) * 255).astype(np.uint8)); L = Image.new('RGBA', (W * S, Hh * S)); d = ImageDraw.Draw(L)
    for i in range(n):      # a strip hangs between two rips: its root is the line between them, its tip is bent back over the paper
        p, q = pt(an[i], R * far[i]), pt(an[(i + 1) % n], R * far[(i + 1) % n]); u = .34; ro = [pt(mid[i], R * near[i])]; tip = pt(mid[i] + r.uniform(-.10, .10), R * (near[i] + .34 + .22 * r.random())); w1 = (ro[0][0] + (p[0] - ro[0][0]) * u, ro[0][1] + (p[1] - ro[0][1]) * u); w2 = (ro[0][0] + (q[0] - ro[0][0]) * u, ro[0][1] + (q[1] - ro[0][1]) * u); c = r.uniform(.72, 1.) * (.70 + .30 * max(0, -math.sin(mid[i]))); g = tuple(int(v * c) for v in (232, 212, 172))
        if .9 < mid[i] % (2 * math.pi) < 2.35: continue      # the arm comes in from below
        d.polygon([(x + 7 * S, y + 9 * S) for x, y in (w1, tip, w2)], fill=(0, 0, 0, 90)); d.polygon([w1] + rag(w1, tip, 6) + rag(tip, w2, 6) + [w2], fill=g + (255,)); e = ((w1[0] + tip[0]) / 2, (w1[1] + tip[1]) / 2); d.polygon([w1, e, w2], fill=tuple(int(v * .80) for v in g) + (255,))
    t = (f - 376) / 7
    for i in range(46):
        th, v, q = r.uniform(0, 6.3), r.uniform(.25, 1.7), r.uniform(.006, .030) * W * S * (1 + 1.3 * t); x, y = (cx + math.cos(th) * v * t * W) * S, (cy + math.sin(th) * v * t * W + .35 * t * t * W) * S; ph = r.uniform(0, 6) + 5 * t; c = r.choice(((226, 206, 168), (200, 178, 140), (150, 18, 20), (90, 70, 60))); d.polygon([(x + math.cos(ph + z) * q * w_, y + math.sin(ph + z) * q * w_ * abs(math.cos(ph))) for z, w_ in ((0, 1.), (1.3, .7), (2.8, 1.1), (4.4, .6))], fill=c + (255,))
    L = L.resize((W, Hh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 1100)); im.paste(L, (0, 0), L); im.save(out)
def dive(top, sea, out, f):
    """he goes in, and so do we: the surface climbs over the lens"""
    a, b = [np.asarray(Image.open(q).convert('RGB'), np.float32) / 255 for q in (top, sea)]; Hh, W = a.shape[:2]; u_ = W / 540; yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32); x = xx / W; l = K(f, (598, 1.06), (600, .86), (603, .42), (606, -.10)); y = yy / Hh - (l + .020 * np.sin(x * 8 + f * .9) + .011 * np.sin(x * 19 - f * 1.4)); m = np.clip(y * Hh / (2.5 * u_) + .5, 0, 1)[..., None]
    rf = a[np.clip(yy + 10 * u_ * np.sin(xx / (21 * u_) + f), 0, Hh - 1).astype(int), np.clip(xx + 8 * u_ * np.sin(yy / (17 * u_) + f * 1.3), 0, W - 1).astype(int)] * np.array((.35, .62, .70)); u = np.clip(y / .20, 0, 1)[..., None]; low = rf * (1 - u) + b * u; X = a * (1 - m) + low * m; ln = np.exp(-(y * Hh / (W * .008)) ** 2) * .75 + np.exp(-np.clip(y, 0, 9) / .020) * (y > 0) * .28; X = 1 - (1 - np.clip(X, 0, 1)) * (1 - ln[..., None] * np.array((.80, .97, 1.))); Image.fromarray((np.clip(X, 0, 1) * 255).astype(np.uint8)).save(out)
def one(f):
    out = '%s/%03d.png' % (J, f)
    if f < 228: return p1.one(f)
    if f < 384:
        n = 'power' if f < 276 else 'blood' if f < 312 else 'death' if f < 348 else 'ride'
        if f >= 377: return tear(P_(n, f), P_('duel', f - 374), out, f)
        return Image.open(P_(n, f)).convert('RGB').save(out)
    F = f - 374
    if 598 <= f < 606: return dive(P_('kill', F), P_('sea', F), out, f)
    Image.open(P_('duel' if F < 178 else 'kill' if f < 598 else 'sea', F)).convert('RGB').save(out)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: list(P.map(one, range(648), chunksize=6))
    subprocess.run([sys.executable, H + '/part2_sfx.py', '/tmp/p2.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%03d.png', '-i', '/tmp/p2.wav', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
