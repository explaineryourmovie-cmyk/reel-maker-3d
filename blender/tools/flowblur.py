"""Real motion blur on finished pictures (half a picture of shutter), from the movement between neighbours. python3 flowblur.py INDIR OUTDIR n1,n2,... | needs opencv-python-headless
A picture without a neighbour, or on a cut, keeps its own side sharp. Black outlines stay clean: movement is measured at half size and smoothed."""
import sys, os, numpy as np, cv2
cv2.setNumThreads(1); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); SH = .22; CAP = 46.
def flow(a, b):
    """a -> b in full pixels, None when b is another shot"""
    f = D.calc(a, b, None); h, w = a.shape; g = np.mgrid[0:h, 0:w].astype(np.float32); back = cv2.remap(b, g[1] + f[..., 0], g[0] + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); er = float(np.abs(back.astype(float) - a).mean()); e0 = float(np.abs(b.astype(float) - a).mean())
    return None if er > 9 or (e0 > 25 and er > 6) else f * 2
def blur(im, prv, nxt, sh=SH):
    g = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); c = g(im); H, W = im.shape[:2]; sides = []
    for q in (prv, nxt):
        f = None if q is None else flow(c, g(q))
        if f is not None:
            m = np.hypot(f[..., 0], f[..., 1]); k = np.minimum(1, CAP / np.maximum(m * sh, 1e-3)); f = f * k[..., None]; big = cv2.dilate(m, np.ones((9, 9))); f = cv2.GaussianBlur(f, (0, 0), 3); sides.append((cv2.resize(f, (W, H)), big))
    if not sides or max(float(np.percentile(m, 99.5)) for f, m in sides) * sh < 1.0: return im
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); lin = (im.astype(np.float32) / 255) ** 1.5; s = lin.copy(); n = 1.
    N = int(np.clip(max(float(np.percentile(m, 99.5)) for f, m in sides) * sh / 3, 2, 9))
    for f, m in sides:
        for i in range(1, N + 1): t = sh * i / N; s += cv2.remap(lin, x + f[..., 0] * t, y + f[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); n += 1
    return (np.clip(s / n, 0, 1) ** (1 / 1.5) * 255 + .5).astype(np.uint8)
def main(I, O, L):
    os.makedirs(O, exist_ok=True); R = {}
    def rd(n):
        if n not in R: p = f'{I}/f{n:04d}.png'; R[n] = cv2.imread(p) if os.path.exists(p) else None; [R.pop(k) for k in list(R) if abs(k - n) > 3]
        return R[n]
    for n in L:
        if rd(n) is not None: cv2.imwrite(f'{O}/f{n:04d}.png', blur(rd(n), rd(n - 1), rd(n + 1)), [cv2.IMWRITE_PNG_COMPRESSION, 1])
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',') if x])
