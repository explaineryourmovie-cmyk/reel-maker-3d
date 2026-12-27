"""Joins the 43 s of GET UP!: a still now, a clip as soon as there is one.
    python3 edit_join.py <stills folders, comma separated> <clips folder or -> <sound.wav> <out.mp4> --song song.json [--size 540] [--still 13.9 out.png]
Clips: WITHOUT words, 30 fps, named by the second they start at, e.g. 13.70_fight.mp4. A clip covers the timeline from there for its whole length;
of two clips on the same second the one with the later start wins. Nothing else has to change."""
import glob, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from edit_map import *
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 540, 960
FONT = H_ + '/../../tools/fonts/MontserratXB.ttf'
_f = {}
def font(px):
    if px not in _f: _f[px] = ImageFont.truetype(FONT, px)
    return _f[px]
def text(im, txt, y, px, al=1.):
    d = ImageDraw.Draw(im, 'RGBA'); px = int(px * W / 1080)
    while font(px).getlength(max(txt.split('\n'), key=len)) > W * .80: px -= 1
    d.multiline_text((W / 2, y * H), txt, font=font(px), fill=(255, 255, 255, int(255 * al)), anchor='mm', align='center', stroke_width=max(1, px // 14), stroke_fill=(8, 8, 12, int(255 * al)))
class Clips:
    """frames of the finished clips, read one after the other"""
    def __init__(s, folder):
        s.c = []; s.p = {}
        for f in sorted(glob.glob(folder + '/*.mp4')) if folder != '-' else []:
            try: a = float(os.path.basename(f).split('_')[0])
            except ValueError: continue
            n = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout); s.c.append((a, a + n, f))
    def at(s, t):
        o = [c for c in s.c if c[0] - 1e-3 <= t < c[1] - 1e-3]
        if not o: return None
        a, z, f = max(o)
        if f not in s.p: s.p[f] = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0, t - a), '-i', f, '-vf', 'fps=%d,scale=%d:%d,setsar=1' % (FPS, W, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        b = s.p[f].stdout.read(W * H * 3); return Image.frombytes('RGB', (W, H), b) if len(b) == W * H * 3 else None
def run(stills, clips, wav, out, S, one=None):
    find = lambda n: next((p for p in ('%s/%s.png' % (d, n) for d in stills.split(',')) if os.path.exists(p)), None)
    hits = [(snap(t, S), k, v) for t, k, v, _ in HITS]; base = {}; C = Clips(clips); used = set()
    dark = Image.open(find('punch')).convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .42)) if find('punch') else Image.new('RGB', (W, H), (18, 18, 26))
    def picture(i, t):
        n, a, still, crop, z0, z1, ph = SHOTS[i]; z = SHOTS[i + 1][1] if i + 1 < len(SHOTS) else DUR; c = C.at(t); kick = sum(BIG[k] * v * math.exp(-(t - h) * 11) for h, k, v in hits if 0 <= t - h < .5)
        if c is not None: used.add(n); return c, None
        if n not in base:
            p = find(still) if still else None; im = Image.open(p).convert('RGB') if p else dark
            if p and crop: im = im.crop((int(crop[0] * im.width), int(crop[1] * im.height), int(crop[2] * im.width), int(crop[3] * im.height)))
            base[n] = (im, bool(p))
        im, ok = base[n]; g = (z0 + (z1 - z0) * (t - a) / (z - a)) * (1 + .07 * min(kick, 1.5)); w, h = im.width / g, im.height / g; dx = im.width * .012 * kick * math.cos(t * 95); x, y = min(max(0, (im.width - w) / 2 + dx), im.width - w), (im.height - h) / 2
        im = im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
        if not ok: text(im, ph or n, .47, 92 * (1 + .12 * min(kick, 1.5))); text(im, 'NOT DRAWN YET', .60, 36, .6)
        return im, (still if ok and not crop else None)
    def frame(t):
        i = max(k for k, s in enumerate(SHOTS) if s[1] <= t + 1e-3); im, baked = picture(i, t)
        for txt, a, z, y, px, loud, on in WORDS:
            if a <= t < z and baked not in on: e = t - a; text(im, txt, y, px * (1 + .16 * loud * math.exp(-e * 16)), min(1, (e + .034) / (.034 if loud else .16)))
        return im
    if one is not None: frame(one[0]).save(one[1]); return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): enc.stdin.write(frame(k / FPS).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    print(out, '| clips in:', sorted(used) or 'none', '| not drawn yet:', [s[0] for s in SHOTS if s[0] not in used and not (s[2] and find(s[2]))])
if __name__ == '__main__':
    A = sys.argv; W = int(A[A.index('--size') + 1]) if '--size' in A else 540; H = W * 16 // 9; k = A.index('--still') if '--still' in A else 0
    run(*A[1:5], song(A[A.index('--song') + 1]), (float(A[k + 1]), A[k + 2]) if k else None)
