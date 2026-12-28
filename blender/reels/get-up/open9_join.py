"""The new opening joined to the finished reel. python open9_join.py OPEN_FRAMES(open_%03d.png, open8's) NEW(open_%03d.png, open9's) OLD_FRAMES(%04d.png, 0-1433) RAW(room_/deep_ frames) OUT_DIR WIDTH [i/n]
open9 (the killing punch in slow motion): reel picture t 0-57 = open8's PLAY, 58-165 = open9's picture t, from 166 on open8's t - 32. Up to t 212 the opening, then fire out of dad's glove into the room, from 256 on the old picture t - 110. The memory under water shows this same slow punch. No spoken line at the start any more (Anisagi: it is understandable without)."""
import sys, os, shutil, numpy as np
A = sys.argv[1:]; NEW = A.pop(1); OP, OLD, RAW, OUT, W = A[:5]; W = int(W); H_ = W * 16 // 9; pi, pn = map(int, (A[5] if len(A) > 5 else '0/1').split('/')); sys.argv = ['x', RAW, OUT, '1']; os.makedirs(OUT + '/t', exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
import hook_join as hj; from filmburn import through; from PIL import Image, ImageDraw, ImageFont, ImageFilter
E = 54; PLAY = [*range(14, 36), *range(36, 47, 2), *range(47, 77)]; T0, T1 = 58, 166; SHIFT = 110; END = 1434 + SHIFT; K = hj.K
def rs(src, out): im = Image.open(src).convert('RGB'); (im if im.size == (W, H_) else im.resize((W, H_), Image.LANCZOS)).save(out)
assert len(PLAY) == T0
def op(t): return '%s/open_%03d.png' % ((OP, PLAY[t]) if t < T0 else (NEW, t) if t < T1 else (OP, min(t - 32, 170 + E)))
def memory_():
    s = open(HERE + '/part3_join.py').read(); a = s.index('def memory(R):'); b = s.index('def shout('); t = s[a:b]
    x = "'%s/fall_%03d.png' % (HD, round(K(R, (724, 0), (738, 12), (742, 14), (755, 42))))"; assert t.count(x) == 1; t = t.replace(x, "op(round(K(R, (724, 64), (735, 79), (748, 108), (755, 132))))")
    ns = dict(np=np, Image=Image, ImageFilter=ImageFilter, K=K, op=op, P3=lambda n, R: '%s/%s_%03d.png' % (RAW, n, R - 400))
    def rd(p): im = Image.open(p).convert('RGB'); return np.asarray(im if im.size == (W, H_) else im.resize((W, H_), Image.LANCZOS), np.float32) / 255
    ns['rd'] = rd; exec(s[s.index('def zoom('):a] + t, ns); return ns['into']
into = memory_()
def one(n):
    out = '%s/%04d.png' % (OUT, n); R = n - SHIFT; m = n; n = m - 86      # m = the reel's picture, n = open6's clock (from the landing on)
    if n < 127:
        if n > 116: hj.heat(op(m), out, (n - 116) / 11)
        else: rs(op(m), out)
    elif n < 170:
        t = '%s/t/%04d' % (OUT, m); rs(op(m), t + 'a.png'); rs('%s/room_%03d.png' % (RAW, R), t + 'b.png'); through(t + 'a.png', t + 'b.png', out, r=K(n, (127, -.08), (135, .14), (147, .46), (158, .80), (170, 1.75)), c=(.42, .77), sy=1.25, seed=12)
    elif 724 <= R < 756: Image.fromarray((np.clip(into(R), 0, 1) * 255).astype(np.uint8)).save(out)
    else: rs('%s/%04d.png' % (OLD, R), out); return
    if 73 <= n < 94: hj.call(out, 'DAD?', n - 73, 21)
    if 98 <= n < 134: hj.call(out, 'GET UP!', n - 98, 18) if n < 116 else hj.call(out, 'GET UP!', n - 116, 18)
    if 160 <= n < 170: hj.words(out, '10 YEARS LATER', K(n, (160, .72), (163, 1.1), (166, 1.)))
if __name__ == '__main__':
    for n in range(pi, int(os.environ.get('GU_END', END)), pn):
        if not os.path.exists('%s/%04d.png' % (OUT, n)): one(n)
