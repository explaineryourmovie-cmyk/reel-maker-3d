"""python part1_join.py HOOK_DIR TRAIN_DIR FIGHT_DIR OUT.mp4 [1|0 words]: 0:00-0:21.6. hook 0-167 (fire and words of hook_join.py), mom's line 168-227, training 228-371, black 372-383, ring 384-647"""
import sys, os, subprocess, glob
H = os.path.dirname(os.path.abspath(__file__)); HD, TD, FD, O = sys.argv[1:5]; WORDS = int(sys.argv[5]) if len(sys.argv) > 5 else 1; J = '/tmp/p1'; os.makedirs(J, exist_ok=True)
sys.argv = ['hook_join.py', HD, O, str(WORDS)]; sys.path.insert(0, H); import hook_join as hj
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
hj.J = J; K = hj.K
def line(p, rows, a):
    """what is being said, small and quiet, low in the picture but above Instagram's own text"""
    im = Image.open(p).convert('RGB'); W, Hh = im.size; F = ImageFont.truetype(hj.FT, int(W * .066)); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, r in enumerate(rows): d.text((W / 2, Hh * (.115 + .042 * i)), r, font=F, fill=(255, 255, 255, int(255 * a)), anchor='mm', stroke_width=max(1, int(W * .004)), stroke_fill=(0, 0, 0, int(255 * a)))
    im.paste(L, (0, 0), L); return im
def one(f):
    out = '%s/%03d.png' % (J, f)
    if f < 168: return hj.one(f)
    if f < 372:
        im = Image.open('%s/%s_%03d.png' % (TD, 'bury' if f < 228 else 'train', f)).convert('RGB')
        if WORDS and 173 <= f < 222: im.save(out); im = line(out, ('DO I HAVE TO',) if f < 200 else ('DO I HAVE TO', 'BURY YOU TOO?'), K(f, (173, .3), (176, 1.), (217, 1.), (222, 0.)))
    elif f < 384: im = Image.new('RGB', Image.open(glob.glob(TD + '/train_*.png')[0]).size)
    else: im = Image.open('%s/%s_%03d.png' % (FD, 'duel' if f < 576 else 'kill', f - 384)).convert('RGB')
    im.save(out)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as P: list(P.map(one, range(648), chunksize=8))
    subprocess.run([sys.executable, H + '/part1_sfx.py', '/tmp/p1.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%03d.png', '-i', '/tmp/p1.wav', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
