# punch impact layer (post, no render): decaying camera kick + tiny punch-in + 1 faint light frame on the beat (--burst adds a cartoon star burst), on the ref fight beats.
# usage: python3 post_hits.py frames_dir hits.json   (hits.json: frame -> {t, head, cam} from the motion engine export)
import sys, json, math, random, numpy as np
from PIL import Image, ImageDraw
HITS = [(23.29, 0.5), (25.10, 1.0), (26.94, 0.8), (27.54, 1.0), (29.98, 0.9), (33.65, 0.9), (34.85, 0.9)]
D, J = sys.argv[1], json.load(open(sys.argv[2]))
for fk, r in J.items():
    t = r['t']; hs = [(t - h, s) for h, s in HITS if 0 <= t - h < 0.32]
    if not hs: continue
    dt, st = hs[0]; k = math.exp(-dt * 11) * st; png = '%s/f%05d.png' % (D, int(fk))
    if not __import__('os').path.exists(png): continue  # partial render (seconds test) or step-2 gap
    im = Image.open(png).convert('RGB'); W, H = im.size
    M = np.array(r['cam']['m']).reshape(4, 4).T; p = np.linalg.inv(M) @ np.array([r['head'][0], r['head'][1] - 0.35, r['head'][2], 1.0])
    th = math.tan(math.radians(r['cam']['fov']) / 2); cx = (p[0] / -p[2] / (th * W / H) + 1) / 2 * W; cy = (1 - p[1] / -p[2] / th) / 2 * H
    ov = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(ov); R = W * (0.05 + 0.16 * (1 - math.exp(-dt * 14))); rnd = random.Random(int(t * 1000))
    for i in range(12 if '--burst' in sys.argv else 0):  # cartoon burst off by default (person: too cartoonish)
        a = i / 12 * 2 * math.pi + rnd.uniform(-0.15, 0.15); r0 = R * 0.35; r1 = R * rnd.uniform(0.8, 1.25)
        dr.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=255, width=max(2, int(W * 0.006)))
    if '--burst' in sys.argv: dr.ellipse([cx - R * 0.55, cy - R * 0.55, cx + R * 0.55, cy + R * 0.55], outline=255, width=max(2, int(W * 0.004)))
    a = np.asarray(im, np.float32); o = np.asarray(ov, np.float32)[..., None] / 255 * min(1, 1.3 * k)
    a = a * (1 - o) + np.array([255, 246, 225]) * o
    if dt < 0.04: a = a + (255 - a) * 0.08 * st  # one subtle frame of light on the hit
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); z = 1.0 + 0.025 * k; sh = W * 0.009 * k  # weight: short camera kick + tiny punch-in, no drawn effects
    dx = sh * rnd.uniform(-1, 1); dy = sh * rnd.uniform(-1, 1); nw, nh = W / z, H / z; x0 = (W - nw) / 2 - dx; y0 = (H - nh) / 2 - dy
    im.crop((int(max(0, x0)), int(max(0, y0)), int(min(W, x0 + nw)), int(min(H, y0 + nh)))).resize((W, H), Image.LANCZOS).save(png)
print('hit fx on', len(J), 'frames')
