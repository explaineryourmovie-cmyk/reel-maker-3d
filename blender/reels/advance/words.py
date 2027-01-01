"""The words of ADVANCE as film titles, laid on the finished wordless pictures (scene.py draws none unless WORDS=1), so a new style never costs a render.
python3 words.py in.mp4 out.mp4 [audio] [--crf 17] [--size 1080]   |   python3 words.py --still in.png seconds out.png"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/Cinzel.ttf')
T = lambda k: 15.18 + (k - 28) * 8.585 / 16; HB = lambda k: .07 + .5385 * k
# Instagram: nothing above 250 px, nothing right of 930 px (its buttons), so a line is at most 780 px wide in the middle
# (text, y of the middle 0-1, size in px at 1080, from, to, loud 0-1). Quiet lines fade, loud ones hit
W_ = [('Stay behind me,', .152, 92, HB(3), 2.96, 0), ('son.', .200, 92, HB(4) - .10, 2.96, 0),
      ('KNEEL.', .172, 200, HB(11), 7.0, .55), ('Advance.', .165, 104, 10.62, 11.55, 0),
      ('I SAID', .755, 150, 12.60, 13.32, .5), ('ADVANCE,', .755, 196, 13.32, 13.91, 1), ('GOD', .755, 230, 13.91, 14.19, 1), ('DAMMIT!', .755, 214, 14.19, 14.95, 1),
      ('YOUR KING', .155, 116, 28.0, 29.72, .35), ('IS DEAD.', .212, 146, 29.06, 29.72, .6),
      ('HE SAID', .156, 124, T(59.5), T(61.15), .5), ('ADVANCE!', .216, 200, T(60), T(61.15), 1),
      ('Stay behind me,', .154, 92, T(70.5), T(72.6), 0), ('son.', .202, 92, T(71.4), T(72.6), 0),
      ('Never kneel,', .154, 104, 43.62, 45.78, 0), ('son.', .208, 128, 44.93, 45.78, 0),
      # the end is about the king: first half when he is dead, second half on the beat on which the whole army goes down, held to the last picture
      ('A king kneels', .152, 112, 47.35, 49.40, .3), ('to no one.', .208, 128, 47.85, 49.40, .3),
      ('NOT EVEN', .152, 124, T(92.05), 60, .6), ('DEATH.', .214, 190, T(92.05) + .27, 60, .9)]
_c = {}
def letters(txt, px, loud):
    """the line as a mask, letters set apart like on a film poster"""
    k = (txt, px, loud > 0)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FONT, px); f.set_variation_by_axes([900 if loud else 760]); tr = px * (.035 if loud else .055); w = sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1); m = Image.new('L', (int(w) + px, int(px * 2)), 0); d = ImageDraw.Draw(m); x = px / 2
    for c in txt: d.text((x, px), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + tr
    _c[k] = m; return m
def lay(im, t):
    W, H = im.size; u = W / 1080
    for i, (txt, y, px, a, b, loud) in enumerate(W_):
        if not a - .001 <= t < b: continue
        s = t - a; m = letters(txt, px, loud); fit = min(1, .70 * 1080 / (m.width - px)); hit = math.exp(-s * 16); z = fit * u * (1 + .022 * s / max(.6, b - a) * 2 + (.05 + .11 * loud) * hit * (loud > 0)); al = min(1, (s + .034) / (.034 if loud else .16)) * min(1, (b - t) / (.05 if loud else .14))
        m = m.resize((max(1, int(m.width * z)), max(1, int(m.height * z))), Image.LANCZOS); jx = loud * 11 * u * math.exp(-s * 9) * math.cos(s * 95); jy = loud * 8 * u * math.exp(-s * 9) * math.sin(s * 81 + 1); x0, y0 = int(W / 2 - m.width / 2 + jx), int(y * H - m.height / 2 + jy)
        L = Image.new('L', (W, H), 0); L.paste(m, (x0, y0)); box = (0, max(0, y0 - int(60 * u)), W, min(H, y0 + m.height + int(60 * u))); L = L.crop(box); R = im.crop(box)
        sm = L.resize((L.width // 4, L.height // 4), Image.BILINEAR); sh = sm.filter(ImageFilter.GaussianBlur(7 * u)).resize(L.size, Image.BILINEAR); tight = L.filter(ImageFilter.GaussianBlur(5 * u)); dark = ImageChops.lighter(sh.point(lambda v: min(255, int(v * 1.9))), tight.point(lambda v: min(255, int(v * 1.6)))); R.paste((6, 4, 5), (0, 0), dark.point(lambda v: int(v * .80 * al)))
        g = np.linspace(0, 1, m.height, dtype=np.float32)[:, None]; g = np.clip((g - .26) / .48, 0, 1); top, low = np.array((255, 250, 238), np.float32), np.array((226, 196, 150) if loud else (238, 224, 200), np.float32); col = Image.new('RGB', (W, H)); col.paste(Image.fromarray((top + (low - top) * g ** 1.5).astype(np.uint8)[:, None].repeat(W, 1)), (0, y0)); face = L
        if loud >= .5:   # worn metal: a few scratches and chips, always the same ones
            r = random.Random(i); ch = Image.new('L', L.size, 255); d = ImageDraw.Draw(ch)
            for _ in range(46): cx, cy = r.random() * L.width, r.random() * L.height; q = r.uniform(5, 46) * u; an = r.uniform(-.5, .5); d.line((cx, cy, cx + q * math.cos(an), cy + q * math.sin(an)), fill=r.randint(120, 190), width=max(1, int(r.uniform(1, 2.6) * u)))
            face = ImageChops.multiply(L, ch.filter(ImageFilter.GaussianBlur(.6 * u)))
        R.paste(col.crop(box), (0, 0), face.point(lambda v: int(v * al)))
        if loud: # sparks jump off the letters on the hit, and a warm glow that dies
            gl = sh.point(lambda v: int(min(255, v * 1.3) * .42 * loud * math.exp(-s * 6))); R = Image.composite(ImageChops.screen(R, Image.new('RGB', R.size, (255, 150, 60))), R, gl); im.paste(R, box[:2]); r = random.Random(i + 9); d = ImageDraw.Draw(im)
            for _ in range(int(34 * loud)):
                x = W / 2 + r.uniform(-.5, .5) * (m.width - px * z); yy = y * H + r.uniform(-.3, .3) * px * z; vx, vy = r.uniform(-190, 190) * u, r.uniform(-330, -40) * u; life = r.uniform(.25, .75)
                if s < life: q = s; X, Y = x + vx * q, yy + vy * q + 260 * u * q * q; e = (1 - s / life); w_ = r.uniform(1.6, 4.2) * u * (.5 + .5 * e); d.ellipse((X - w_, Y - w_, X + w_, Y + w_), fill=(255, int(150 + 80 * e), int(60 + 90 * e)))
        else: im.paste(R, box[:2])
    return im
def busy(t): return any(a - .001 <= t < b for _, _, _, a, b, _ in W_)
def main():
    A = sys.argv[1:]
    if A[0] == '--still': lay(Image.open(A[1]).convert('RGB').resize((1080, 1920), Image.LANCZOS), float(A[2])).save(A[3]); return
    size = int(A[A.index('--size') + 1]) if '--size' in A else 1080; crf = A[A.index('--crf') + 1] if '--crf' in A else '17'; h = size * 16 // 9; aud = A[2] if len(A) > 2 and not A[2].startswith('--') else None
    I = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', A[0], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-vf', 'scale=%d:%d' % (size, h), '-'], stdout=subprocess.PIPE)
    t0 = float(A[A.index('--t0') + 1]) if '--t0' in A else 0.
    O = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (size, h), '-r', '30', '-i', '-'] + (['-i', aud, '-c:a', 'aac', '-b:a', '192k', '-shortest'] if aud else []) + ['-c:v', 'libx264', '-crf', crf, '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', A[1]], stdin=subprocess.PIPE); n = 0
    while True:
        q = I.stdout.read(size * h * 3)
        if len(q) < size * h * 3: break
        O.stdin.write(lay(Image.frombytes('RGB', (size, h), q), t0 + n / 30).tobytes() if busy(t0 + n / 30) else q); n += 1
    O.stdin.close(); O.wait(); I.wait(); print(n, 'pictures')
if __name__ == '__main__': main()
