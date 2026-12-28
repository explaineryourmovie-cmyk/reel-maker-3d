"""joins the hook: frames of hook.py + the fire that eats from the dark into the room + words + song + voices. python hook_join.py FRAMES OUT.mp4 [words 1|0]"""
import sys, os, subprocess, glob, shutil, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from filmburn import through
D, OUT = sys.argv[1], sys.argv[2]; WORDS = (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'; J = D + '/join'; END = 192; P = '/mnt/project-files/reels/'
def K(f, *k):
    if f <= k[0][0]: return k[0][1]
    for (a, u), (b, v) in zip(k, k[1:]):
        if f <= b: w = (f - a) / (b - a); return u + (v - u) * w
    return k[-1][1]
def one(f):
    out = '%s/%03d.png' % (J, f)
    if f < 60: shutil.copy('%s/fall_%03d.png' % (D, f), out)
    elif f < 114: shutil.copy('%s/dream_%03d.png' % (D, f), out)
    elif f < 160: through('%s/dream_%03d.png' % (D, min(f, 119)), '%s/room_%03d.png' % (D, f), out, r=K(f, (114, -.10), (122, .20), (134, .46), (150, .60), (160, 1.15)), c=(.50, .47), sy=1.5)
    else: shutil.copy('%s/room_%03d.png' % (D, f), out)
    if WORDS and f >= 136:
        words(out, '10 YEARS LATER', K(f, (136, .72), (139, 1.1), (142, 1.)))
def words(p, txt, k):
    from PIL import ImageFont
    im = Image.open(p).convert('RGB'); W, H = im.size; ft = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fonts/MontserratXB.ttf'); F = ImageFont.truetype(ft, int(W * .072 * k))
    d = ImageDraw.Draw(im); d.text((W / 2, H * .145), txt, font=F, fill=(255, 255, 255), anchor='mm', stroke_width=max(1, int(W * .004)), stroke_fill=(0, 0, 0)); im.save(p)
if __name__ == '__main__':
    os.makedirs(J, exist_ok=True); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, range(END)))
    subprocess.run([sys.executable, 'hook_sfx.py', J + '/a.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%03d.png', '-i', J + '/a.wav', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', OUT], check=True)
