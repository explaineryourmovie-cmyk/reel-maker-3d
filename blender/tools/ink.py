# ink outlines from object-index + depth passes (multilayer EXR) over the graded PNG
import sys, numpy as np, OpenEXR
from PIL import Image, ImageOps, ImageFilter
exr, png, dst = sys.argv[1:4]; mirror = '--mirror' in sys.argv; dark = 0.92; Z0 = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4][0].isdigit() else 9.0
f = OpenEXR.File(exr)
P = {}
for p in f.parts:
    for k, c in p.channels.items(): P[k] = c.pixels
idx = np.asarray(P['ViewLayer.Object Index.X'], np.float64)
if '--fid' in sys.argv:
    k = [k for k in P if '.fid' in k]
    if k: idx = idx * 1e6 + np.round(np.asarray(P[k[0]], np.float64))
z = np.minimum(np.asarray(P['ViewLayer.Depth.Z'], np.float32), 1e4)
def lone(x, tol):   # one pixel that fits none of its 8 neighbours while those agree = a ray slipped through a mesh point. It would become a black dot on a head for one frame
    N = np.stack([np.roll(x, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]); m = np.sort(N, 0)[4]; same = (np.abs(N - m) <= tol * np.abs(m) + 1e-9).sum(0) >= 7; return same & (np.abs(x - m) > tol * np.abs(m) + 1e-9), m
bad, mi = lone(idx, 0); idx = np.where(bad, mi, idx); bz, mz = lone(z, .025); z = np.where((bz | bad) & (mz < 1e3), mz, z).astype(np.float32)
if '--zout' in sys.argv: np.save(sys.argv[sys.argv.index('--zout') + 1], z[::4, ::4])
if '--zout' in sys.argv and __import__('os').environ.get('ZFULL'): np.save(sys.argv[sys.argv.index('--zout') + 1].replace('.z.npy', '.zf.npy'), z)   # fogfx.py needs every pixel: from the quarter-size file the mist made stairs round every figure
OVER = __import__('os').environ.get('INK_OVER'); ink = np.zeros(idx.shape, bool); NOINK = 999   # pass index 999 = never outlined (confetti, flames, gems, letters)
for ax in (0, 1):
    b = np.roll(idx, 1, ax); zb = np.roll(z, 1, ax)
    any_ = ((idx > 0) | (b > 0)) & (idx != NOINK) & (b != NOINK)
    if OVER: any_ |= ((idx >= 1000) & (b == NOINK) & (z < zb * .85)) | ((b >= 1000) & (idx == NOINK) & (zb < z * .85))   # a person clearly in front of an unlined thing (gold, far crowd) keeps his whole outline, or it breaks into dashes
    if OVER: any_ &= ~(((idx == 997) & (b < 1000)) | ((b == 997) & (idx < 1000)))   # 997 = ground: only people get a line against it, its own lumps never do
    e = any_ & ((idx != b) | (np.abs(z - zb) > 0.03 * np.minimum(z, zb)))
    e[(slice(None),) * ax + (0,)] = False   # np.roll compares the first row/column with the LAST one: it drew a false black line along the picture edge
    na = z <= zb
    ink |= e & na; ink |= np.roll(e & ~na, -1, ax)
THIN = None
if '--thin' in sys.argv:   # line hierarchy (2026-12-22): set/prop edges get a thin soft line, only characters (id >= 1000) the bold one
    fg_ = np.zeros(ink.shape, bool)
    for ax in (0, 1):
        for sh in (1, -1): fg_ |= np.roll(idx, sh, ax) >= 1000
    fg_ |= idx >= 1000; tw = int(sys.argv[sys.argv.index('--thin') + 1])
    THIN = np.asarray(Image.fromarray(((ink & ~fg_) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(tw)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) * 0.62; ink &= fg_
W0 = int(sys.argv[sys.argv.index('--ink') + 1]) if '--ink' in sys.argv else (3 if idx.shape[1] < 1000 else 7)
BL = ImageFilter.GaussianBlur(0.6 if idx.shape[1] < 1000 else 1.0)
if '--inkz' in sys.argv:  # outline width shrinks with distance (W0 at <= inkz metres, ~W0*inkz/z beyond): far crowds stay readable, not black blobs
    ZR = float(sys.argv[sys.argv.index('--inkz') + 1]); wz = W0 * ZR / np.maximum(z, 1e-3); mm = np.zeros(idx.shape, np.uint8)
    wo = np.clip(np.round((np.minimum(wz, W0) - 1) / 2) * 2 + 1, 1, W0 if W0 % 2 else W0 - 1)  # nearest odd width
    for w in np.unique(wo[ink]).astype(int):
        band = ink & (wo == w); b8 = Image.fromarray((band * 255).astype(np.uint8))
        mm = np.maximum(mm, np.asarray(b8.filter(ImageFilter.MaxFilter(int(w))) if w > 1 else b8))
    m = Image.fromarray(mm).filter(BL)
else:
    m = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(W0)).filter(BL)
ZS = float(sys.argv[sys.argv.index('--hz') + 1]) if '--hz' in sys.argv else 14.0
zz = np.clip((z - Z0) / ZS, 0, 1)[..., None] ** 0.8
ma = np.asarray(m, np.float32); ma = ma if THIN is None else np.maximum(ma, THIN)
if (idx == NOINK).any():   # an unlined thing in front (ring rope) must cover the outlines behind it: fat lines of the crowd spilled over it and it looked cut into dashes
    zi = np.where(ink if THIN is None else ink | (THIN > 0), z, 1e4).astype(np.float32); R_ = W0 // 2 + 2
    for ax in (0, 1): zi = np.min([np.roll(zi, k, ax) for k in range(-R_, R_ + 1)], 0)
    ma = np.where((idx == NOINK) & (z < zi * .97), 0, ma)
a = ma[..., None] / 255 * dark * (1 - 0.75 * zz)
im = np.asarray(Image.open(png).convert('RGB'), np.float32)
IC = [float(v) for v in sys.argv[sys.argv.index('--inkc') + 1].split(',')] if '--inkc' in sys.argv else [3, 3, 5]
out = im * (1 - a) + np.array(IC) * a
HC = [float(v) for v in sys.argv[sys.argv.index('--haze') + 1].split(',')] if '--haze' in sys.argv else [10, 11, 17, 0.55]
out = out * (1 - zz * HC[3]) + np.array(HC[:3]) * zz * HC[3]
out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
if mirror: out = ImageOps.mirror(out)
sz = sys.argv[sys.argv.index('--size') + 1].split('x') if '--size' in sys.argv else None
if sz: out = out.resize((int(sz[0]), int(sz[1])), Image.LANCZOS)
elif out.size[0] > 720: out = out.resize((720, 1280), Image.LANCZOS)
out.save(dst)
