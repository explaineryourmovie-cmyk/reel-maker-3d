"""joins the hook: frames of hook.py + the fire that eats one picture into the next + words + song + voices. python hook_join.py FRAMES OUT.mp4 [words 1|0]"""
import sys, os, subprocess, glob, shutil, numpy as np
from concurrent.futures import ProcessPoolExecutor
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from filmburn import through
D, OUT = sys.argv[1], sys.argv[2]; WORDS = (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'; J = D + '/join'; END = 192; P = '/mnt/project-files/reels/'
def K(f, *k):
    if f <= k[0][0]: return k[0][1]
    for (a, u), (b, v) in zip(k, k[1:]):
        if f <= b: w = (f - a) / (b - a); return u + (v - u) * w
    return k[-1][1]
def one(f):
    """no fire round the edges: it starts at one spot and eats across. 44-66 from behind the giant over to dad, 102-146 out of the hand on the boy's eyes"""
    out = '%s/%03d.png' % (J, f); P_ = lambda n, k: '%s/%s_%03d.png' % (D, n, k)
    if 34 < f < 44: heat(P_('fall', f), out, (f - 34) / 10)      # the film warms up slowly: no jump in colour when the burn starts
    elif f < 44: shutil.copy(P_('fall', f), out)
    elif f < 66: through(P_('fall', f), P_('dream', f), out, r=K(f, (44, -.06), (50, .22), (57, .60), (66, 1.75)), c=(1.02, .40), sy=1.3, seed=9)
    elif 91 < f < 103: heat(P_('dream', f), out, (f - 91) / 12)
    elif f < 103: shutil.copy(P_('dream', f), out)
    elif f < 146: through(P_('dream', min(f, 115)), P_('room', f), out, r=K(f, (103, -.08), (112, .16), (124, .46), (134, .72), (146, 1.35)), c=(.50, .49), sy=1.25, seed=12)
    else: shutil.copy(P_('room', f), out)
    if WORDS and 61 <= f < 104: call(out, *(('DAD!!', f - 61, 20) if f < 82 else ('GET UP!', f - 83, 20)))
    if WORDS and f >= 136: words(out, '10 YEARS LATER', K(f, (136, .72), (139, 1.1), (142, 1.)))
def heat(src, out, k):
    through(src, src, out, r=-.5); a, b = Image.open(src).convert('RGB'), Image.open(out).convert('RGB'); Image.blend(a, b, k).save(out)
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/MontserratXB.ttf')
def words(p, txt, k):
    im = Image.open(p).convert('RGB'); W, H = im.size; F = ImageFont.truetype(FT, int(W * .072 * k)); ImageDraw.Draw(im).text((W / 2, H * .145), txt, font=F, fill=(255, 255, 255), anchor='mm', stroke_width=max(1, int(W * .004)), stroke_fill=(0, 0, 0)); im.save(p)
def call(p, txt, t, n):
    """a word he only half hears: soft, glowing, a second one drifts off it, it swells and melts"""
    if not 0 <= t < n: return
    im = Image.open(p).convert('RGB'); W, H = im.size; L = Image.new('L', (W, H)); G = Image.new('L', (W, H)); k = K(t, (0, .82), (3, 1.06), (6, 1.), (n, 1.12)); F = ImageFont.truetype(FT, int(W * .150 * k)); x, y = W * .5, H * .20 + math.sin(t * .3) * W * .006
    ImageDraw.Draw(L).text((x, y), txt, font=F, fill=255, anchor='mm'); ImageDraw.Draw(G).text((x + W * (.008 + .0016 * t), y - W * .0012 * t), txt, font=F, fill=255, anchor='mm'); al = K(t, (0, .5), (2, 1.), (n - 7, 1.), (n, 0.)); so = K(t, (0, .008), (3, .0015), (n - 8, .0015), (n, .014)); f_ = lambda q, r: np.asarray(q.filter(ImageFilter.GaussianBlur(r * W)), np.float32)[..., None] / 255
    a = np.asarray(im, np.float32) / 255; a = a * (1 - .45 * al * f_(L, .02)); a = 1 - (1 - a) * (1 - np.clip((f_(L, so) + .35 * f_(G, .004) + .8 * f_(L, .03)) * al * np.array((1., .93, .80)), 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
if __name__ == '__main__':
    os.makedirs(J, exist_ok=True); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, range(END)))
    subprocess.run([sys.executable, 'hook_sfx.py', J + '/a.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%03d.png', '-i', J + '/a.wav', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', OUT], check=True)
