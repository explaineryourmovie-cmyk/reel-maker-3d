"""The words of the hug and the taping. They are laid over the finished pictures (join / draft), so they can be swapped without rendering anything again.
LINES = text, (x centre, y top) 0-1, size, first beat, last beat (0 = the grab).   python3 words.py <folder with f00000.*> puts them on frames in place"""
import glob, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'tools'))
LINES = [('"SORRY, DAD.', (.5, .67), 1.75, 4.9, 7.95), ('I FAILED."', (.5, .72), 1.75, 5.9, 7.95),
         ('"NO, SON.', (.5, .67), 1.75, 8.2, 11.9), ('YOU JUST FELL."', (.5, .72), 1.75, 9.5, 11.9),
         ('"NOW HIT BACK."', (.5, .72), 1.8, 13, 16.5)]
def lines(t):
    from reelkit import pop
    b = lambda q: 7.1 + q * .508
    return [c for x, p, k, a, z in LINES for c in pop(x, p, k, t, b(a), b(z))]
def put(im, t):
    """draws the words of time t on a picture, the same letters as captions.finish"""
    from PIL import ImageDraw
    from captions import place
    u = im.width / 1080; d = ImageDraw.Draw(im)
    for x, p, k in lines(t): f, px, py, _ = place(x, p, k, im.width, im.height); d.text((px, py), x, font=f, fill=(255, 255, 255), stroke_width=int(7 * u), stroke_fill=(10, 10, 16))
    return im
NO_CUT, NO_HOLD = 183, 15   # opening: first frame of the crying shot, frames her "NO." stands on into it
def put_no(im, j):
    """her NO. does not end with the cut: it lifts off her picture, stands over his head while the first tear runs, then goes out"""
    d = j - NO_CUT
    if not 0 <= d < NO_HOLD + 5: return im
    from PIL import Image, ImageDraw, ImageFont
    from captions import FONT
    W, H_ = im.size; e = 1 - (1 - min(1, (d + 1) / 6)) ** 3; f = ImageFont.truetype(FONT, int(W * .228)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).text((W * .5, H_ * (.375 - .175 * e)), 'NO.', font=f, fill=int(255 * min(1, max(0, (NO_HOLD + 5 - d) / 5))), anchor='mm'); im = im.copy(); im.paste((255, 247, 240), (0, 0), m); return im
if __name__ == '__main__':
    from PIL import Image
    for q in sorted(glob.glob(sys.argv[1] + '/f*.*')):
        t = int(re.findall(r'f(\d+)', os.path.basename(q))[0]) / 30
        if lines(t): put(Image.open(q).convert('RGB'), t).save(q, quality=95)
