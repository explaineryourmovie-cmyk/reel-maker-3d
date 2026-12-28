"""The new opening joined to the finished reel. python open8_join.py OPEN_FRAMES(open_%03d.png) OLD_FRAMES(%04d.png, 0-1433) RAW(room_/deep_ frames) OUT_DIR WIDTH [i/n]
open8 (the fight never stops): OPEN_FRAMES are numbered on open7's clock (E = 54 in front of open6's), PLAY says which are shown; the reel is CUT = 28 pictures shorter than open7's. Up to clock E + 126 the opening + words, then fire out of dad's glove into the room, from E + 170 on the old picture. The memory under water shows this same killing punch."""
import sys, os, shutil, numpy as np
A = sys.argv[1:]; OP, OLD, RAW, OUT, W = A[:5]; W = int(W); H_ = W * 16 // 9; pi, pn = map(int, (A[5] if len(A) > 5 else '0/1').split('/')); sys.argv = ['x', RAW, OUT, '1']; os.makedirs(OUT + '/t', exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
import hook_join as hj; from filmburn import through; from PIL import Image, ImageDraw, ImageFont, ImageFilter
E = 54; PLAY = [*range(14, 36), *range(36, 47, 2), *range(47, 77), *range(78, 95, 2), *range(95, 225)]; CUT = 225 - len(PLAY); SHIFT = 24 + E - CUT; END = 1434 + SHIFT; K = hj.K
def rs(src, out): im = Image.open(src).convert('RGB'); (im if im.size == (W, H_) else im.resize((W, H_), Image.LANCZOS)).save(out)
op = lambda n: '%s/open_%03d.png' % (OP, min(n, 170 + E))
def line(p, rows, t, n, x=.285, y=.335):
    """what he says stands beside HIS head (on top of the picture viewers gave the line to the giant), white on a soft dark bed, so no lamp of the hall shines inside a letter"""
    im = Image.open(p).convert('RGB'); F = ImageFont.truetype(hj.FT, int(W * .066 * K(t, (0, .94), (3, 1.03), (5, 1.)))); al = K(t, (0, 1.), (n - 4, 1.), (n, 0.)); L = Image.new('L', im.size); D = ImageDraw.Draw(L); bed = Image.new('L', im.size)
    for i, txt in enumerate(rows): c = (W * x, H_ * y + i * W * .078); D.text(c, txt, font=F, fill=255, anchor='mm'); x0, y0, x1, y1 = D.textbbox(c, txt, font=F, anchor='mm'); m = W * .025; ImageDraw.Draw(bed).rounded_rectangle((x0 - m, y0 - m, x1 + m, y1 + m), m, fill=255)
    k = lambda *q: K(t + 4, *q); hx = k((4, .216), (8, .20), (12, .21), (16, .29), (20, .38), (24, .47), (28, .51), (31, .49)); hy = k((4, .373), (8, .375), (12, .39), (16, .373), (20, .353), (24, .425), (28, .485))      # dad's head on screen, picture by picture
    a_ = np.array([W * hx, H_ * hy]); b_ = np.array([W * min(max(hx, x - .08), x + .12), H_ * y + W * .122]); d = b_ - a_; d /= np.hypot(*d); tip = a_ + d * W * .135; w_ = np.array([d[1], -d[0]]) * W * .017; tl = Image.new('L', im.size); K(t, (22, 1.), (25, 0.)) > 0 and ImageDraw.Draw(tl).polygon([tuple(b_ + w_), tuple(b_ - w_), tuple(tip)], fill=int(255 * K(t, (22, 1.), (25, 0.)))); L = Image.fromarray(np.maximum(np.asarray(L), np.asarray(tl)))      # the tail reaches to HIS head and follows it: a short one that pointed into the gap gave the line to the giant
    b = np.asarray(bed.filter(ImageFilter.GaussianBlur(W * .045)), np.float32)[..., None] / 255; a = np.asarray(im, np.float32) * (1 - .82 * al * b); l = np.asarray(L, np.float32)[..., None] / 255 * al; Image.fromarray(np.clip(a * (1 - l) + 255 * l, 0, 255).astype(np.uint8)).save(p)
def memory_():
    s = open(HERE + '/part3_join.py').read(); a = s.index('def memory(R):'); b = s.index('def shout('); t = s[a:b]
    x = "'%s/fall_%03d.png' % (HD, round(K(R, (724, 0), (738, 12), (742, 14), (755, 42))))"; assert t.count(x) == 1; t = t.replace(x, "op(round(K(R, (724, 84), (738, 100), (742, 102), (755, 116))))")
    ns = dict(np=np, Image=Image, ImageFilter=ImageFilter, K=K, op=op, P3=lambda n, R: '%s/%s_%03d.png' % (RAW, n, R - 400))
    def rd(p): im = Image.open(p).convert('RGB'); return np.asarray(im if im.size == (W, H_) else im.resize((W, H_), Image.LANCZOS), np.float32) / 255
    ns['rd'] = rd; exec(s[s.index('def zoom('):a] + t, ns); return ns['into']
into = memory_()
def one(n):
    out = '%s/%04d.png' % (OUT, n); R = n - SHIFT; t_ = n; m = PLAY[n] if n < len(PLAY) else n + CUT; n = m - E      # m = open7's clock, n = open6's
    if n < 127:
        if n > 116: hj.heat(op(m), out, (n - 116) / 11)
        else: rs(op(m), out)
    elif n < 170:
        t = '%s/t/%04d' % (OUT, m); rs(op(m), t + 'a.png'); rs('%s/room_%03d.png' % (RAW, R), t + 'b.png'); through(t + 'a.png', t + 'b.png', out, r=K(n, (127, -.08), (135, .14), (147, .46), (158, .80), (170, 1.75)), c=(.42, .77), sy=1.25, seed=12)
    elif 724 <= R < 756: Image.fromarray((np.clip(into(R), 0, 1) * 255).astype(np.uint8)).save(out)
    else: rs('%s/%04d.png' % (OLD, R), out); return
    if 4 <= t_ < 34: line(out, ('WATCH ME,', 'SON.'), t_ - 4, 30, .30, .15)
    if 73 <= n < 94: hj.call(out, 'DAD?', n - 73, 21)
    if 98 <= n < 134: hj.call(out, 'GET UP!', n - 98, 18) if n < 116 else hj.call(out, 'GET UP!', n - 116, 18)
    if 160 <= n < 170: hj.words(out, '10 YEARS LATER', K(n, (160, .72), (163, 1.1), (166, 1.)))
if __name__ == '__main__':
    for n in range(pi, int(os.environ.get('GU_END', END)), pn):
        if not os.path.exists('%s/%04d.png' % (OUT, n)): one(n)
