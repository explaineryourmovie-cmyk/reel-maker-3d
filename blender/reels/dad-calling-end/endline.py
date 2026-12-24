"""The last words over the hug, laid on AFTER rendering, so they can change without a new render.
python endline.py IN.mp4 OUT.mp4 "WHO STAYED WHEN SHE LEFT?" [start second] [frames per second]
Start = beat 86 of this part by default. Works on the part and on the joined reel (then give the start second)."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FONT = os.path.join(HERE, '..', '..', 'tools', 'fonts', 'MontserratXB.ttf')


def lines(text, font, wide):
    """break the text into lines that fit"""
    out = ['']
    for w in text.split():
        t = (out[-1] + ' ' + w).strip()
        if font.getlength(t) <= wide or not out[-1]: out[-1] = t
        else: out.append(w)
    return out


def card(text, W, H, y=.70):
    """white words with a soft dark shadow, low over the legs: the sign and both heads stay free, and it is still above the app buttons"""
    f = ImageFont.truetype(FONT, int(W * .083)); L = lines(text, f, W * .84); lh = int(W * .098)
    im = Image.new('RGBA', (W, H)); sh = Image.new('L', (W, H)); d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, t in enumerate(L):
        p = (W // 2, int(H * y) + i * lh)
        s.text(p, t, font=f, fill=255, anchor='mm', stroke_width=int(W * .012))
        d.text(p, t, font=f, fill=(255, 250, 240, 255), anchor='mm', stroke_width=max(1, int(W * .004)), stroke_fill=(20, 16, 18, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(W * .014)).point(lambda v: int(v * .8))
    base = Image.new('RGBA', (W, H), (8, 6, 10, 0)); base.putalpha(sh); return Image.alpha_composite(base, im)


if __name__ == '__main__':
    src, dst, text = sys.argv[1:4]
    q = ['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]
    W, H = map(int, subprocess.check_output(q, text=True).strip().split(',')[:2])
    if len(sys.argv) > 4: t0 = float(sys.argv[4])
    else: t0 = (86 - 16 - 8) * .508
    p = dst + '.words.png'; card(text, W, H).save(p)
    # the words fade in while they settle 2 % upwards
    fx = f"[1]format=rgba,fade=in:st={t0}:d=0.25:alpha=1[w];[0][w]overlay=0:'if(lt(t,{t0}),0,{H * .02}*pow(max(0,1-(t-{t0})/.35),3))':enable='gte(t,{t0})':shortest=1"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-framerate', '30', '-i', p, '-filter_complex', fx,
                    '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], check=True)
    os.remove(p)
