"""The zoom that hits on every beat, laid over the finished pictures (2026-12-24, person: "that zoom with beat sync ... even crazier"). No 3D render needed.
r = beats after the drop. The picture snaps in ON the beat (one frame of run-up), eases back out until the next one, kicks a little left / right in the fight, and climbs step by step before a big hit.
RANGES: first beat, last beat, beats between two zooms, amount, climb per beat, tilt. The strongest range wins. 60.5 to 66 is the flashback he punches through (MUTE): it has its own hits. Quiet scenes have no range: crying, call, hug, scooter, BOY, last card.
python3 beatzoom.py <in.mp4> <out.mp4> <first beat> [skip from] [skip to]      = one part (skip = song bars left out)
Words that must stay steady: put them on AFTER this (words.py), or list them in ANCHOR: the zoom then grows out of the caption."""
import math, subprocess, sys, numpy as np
BEAT = .508
RANGES = [(-36, -27.6, 1, .055, 0, 0), (-21, -14.2, 1, .06, 0, 5), (-14, -12.2, 1, .06, 0, 0),
          (0, .4, 1, .12, 0, 6), (1, 1.4, 1, .09, 0, 6), (2, 3.4, 1, .07, 0, 6), (12, 14.4, 1, .075, .02, 0), (15, 15.9, 1, .13, 0, 0),
          (16, 23.4, 1, .075, 0, 10), (24, 26.9, 1, .095, .022, 12), (32, 32.4, 1, .05, 0, 0), (36, 37.4, 1, .07, 0, 0),
          (38, 46.4, 1, .10, 0, 13), (47, 50.4, 1, .12, .02, 14), (58.5, 59.6, .5, .12, .02, 14), (60, 60.4, 1, .19, 0, 14), (66, 67.4, 1, .12, .03, 13), (68, 68.4, 1, .15, 0, 10)]
ANCHOR = [(-13.75, -12.0, (.5, .765))]
FOCUS = [(48.96, 49.95, .75), (59.96, 60.95, .75), (67.96, 68.95, .4)]   # where the hit lands: the zoom keeps that side of the picture, the one who is hit flies there
MUTE = (60.45, 65.9)
def at(r):
    """(zoom, tilt in degrees, sharpness of the hit 0-1) at beat r"""
    z = t = h = base = 0.
    if MUTE[0] <= r < MUTE[1]: return 0., 0., 0.
    for a, b, st, amt, up, ti in RANGES:
        if not a - .2 <= r <= b + 1.6: continue
        n = math.floor((r - a) / st + 1e-6); last = math.floor((b - a) / st + 1e-6)
        if up and r >= a: g = up * (min(n, last) + 1); base = max(base, g if r < b + .6 else g * max(0, 1 - (r - b - .6) / .4))
        for k in (n, n + 1):
            if not 0 <= k <= last: continue
            d = (r - a - k * st) * BEAT; q = math.exp(-d * 8.5) if d >= -1e-6 else max(0, 1 + d / .034) * .45
            if amt * q > z: z, h, t = amt * q, q * min(1, amt / .12), ti * amt * q * (1 if (k + int(a)) % 2 else -1)
    return z + base, t, h
def frame(a, r, hold=False):
    """a = uint8 picture, r = its beat"""
    from PIL import Image
    H, W = a.shape[:2]; half = .5 / 30 / BEAT; q0, q1, qm = at(r), at(r + half), at(r)
    if q0[2] < .9: q0 = at(r - half)   # the hit itself is sharp, only the way back is blurred
    if max(q0[0], q1[0]) < .003: return a
    im = Image.fromarray(a); n = 1 + min(8, int(abs(q0[0] - q1[0]) * W * .5 / (5 * W / 1080))); o = np.zeros((H, W, 3), np.float32); cx, cy = next(((x * W, y * H) for p, q, (x, y) in ANCHOR if p <= r < q), (W * next((x for p, q, x in FOCUS if p <= r < q), .5), H * .43)); still = cy > H * .7
    for i in range(n):
        f = (i + .5) / n if n > 1 else 0; z = q0[0] + (q1[0] - q0[0]) * f if n > 1 else qm[0]; w = 0 if still else math.radians(q0[1] + (q1[1] - q0[1]) * f if n > 1 else qm[1]); m = 1 / (1 + z); c, s = math.cos(w) * m, math.sin(w) * m
        o += np.asarray(im.transform((W, H), Image.AFFINE, (c, s, cx - c * cx - s * cy, -s, c, cy + s * cx - c * cy), Image.BICUBIC), np.float32)
    o = (o / n + .5).astype(np.uint8); p = int(round(qm[2] ** 3 * 5 * W / 1080)) if qm[2] > .6 and not still else 0   # a breath of colour split on the strong hits
    if p: o[:, p:, 0], o[:, :-p, 2] = o[:, :-p, 0].copy(), o[:, p:, 2].copy()
    return o
def edges(a, n=8):
    """takes away the dark line ink.py used to draw down the left / right picture edge (fixed there 2026-12-24; for frames rendered before that)"""
    a = a.copy()
    for b in (a, a[:, ::-1]):
        ref = b[:, n:n + 1].astype(int); bad = (ref.sum(2)[:, 0] - b[:, :n - 1].astype(int).sum(2).min(1)) > 40; b[bad, :n] = b[bad, n:n + 1]
    return a
def beats(first, ca=None, cb=None):
    """frame number -> beat, jumping over the bars that are left out"""
    def f(i): r = first + i / 30 / BEAT; return r + cb - ca if ca is not None and r >= ca - 1e-6 else r
    return f
def run(src, dst, f, args=('-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p'), after=None):
    from concurrent.futures import ThreadPoolExecutor
    W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().strip(',').split(',')[:2])
    I = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); O = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', *args, dst], stdin=subprocess.PIPE); i = 0
    def one(q): j, b = q; o = frame(edges(np.frombuffer(b, np.uint8).reshape(H, W, 3), max(3, round(8 * W / 1080))), f(j)); return after(o, j) if after else o
    with ThreadPoolExecutor(4) as ex:
        while True:
            L = []
            while len(L) < 16:
                b = I.stdout.read(W * H * 3)
                if len(b) < W * H * 3: break
                L.append((i, b)); i += 1
            for o in ex.map(one, L): O.stdin.write(np.ascontiguousarray(o).tobytes())
            if len(L) < 16: break
    O.stdin.close(); O.wait(); I.wait(); return i
if __name__ == '__main__': v = [float(q) for q in sys.argv[3:]]; print(run(sys.argv[1], sys.argv[2], beats(*v)), 'frames')
