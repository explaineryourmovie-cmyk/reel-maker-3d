"""python part3_join.py PART2_FRAMES HOOK_FRAMES PART3_FRAMES OUT.mp4 [1|0 words]: the whole reel, 1314 frames = 0:00-0:43.8, numbers = R of part3.py.
PART2_FRAMES = the 648 joined pictures of 0:00-0:21.6 (part2_join.py); from R 540 on they sit 24 frames later, because the link shot is new.
into() 724-737: through dad's forehead into what he remembers. up() 942-947: the surface runs down over the lens"""
import sys, os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A2, HD, D3, O = sys.argv[1:5]; WORDS = (sys.argv[5] if len(sys.argv) > 5 else '1') == '1'; H = os.path.dirname(os.path.abspath(__file__)); J = '/tmp/j3'; os.makedirs(J, exist_ok=True); END = 1314
sys.argv = ['part2_join.py', HD, HD, HD, O]; sys.path.insert(0, H); import part2_join as p2
from concurrent.futures import ProcessPoolExecutor
K = p2.K; hj = p2.p1.hj
SHY = .79      # over the canvas; at .138 it covered her head (Anisagi, v1)
SHOTS = (('turn1', 448, 464), ('turn2', 494, 514), ('link', 540, 576), ('deep', 672, 732), ('echo', 756, 864), ('dark', 864, 888), ('real', 888, 924), ('wake', 924, 948), ('back', 942, 1128), ('hug', 1128, 1200), ('give', 1200, 1248), ('top', 1248, 1314))
def P3(n, R): return '%s/%s_%03d.png' % (D3, n, R - 400)
rd = lambda p: np.asarray(Image.open(p).convert('RGB'), np.float32) / 255
def wr(a, out): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out)
def zoom(a, z): h, w = a.shape[:2]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); cw, ch = w / z, h / z; return np.asarray(im.resize((w, h), Image.BICUBIC, ((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)), np.float32) / 255
def memory(R):
    """the punch that killed him, the frames of the hook, a little out of breath: soft light, the picture swims"""
    a = rd('%s/fall_%03d.png' % (HD, round(K(R, (724, 0), (738, 12), (742, 14), (755, 42))))); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u_ = w / 540; q = K(R, (724, 9), (755, 4)) * u_; a = a[np.clip(yy + q * np.sin(xx / (60 * u_) + R * .35), 0, h - 1).astype(int), np.clip(xx + q * np.sin(yy / (75 * u_) + R * .28), 0, w - 1).astype(int)]
    g = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * .02)), np.float32) / 255; a = 1 - (1 - a) * (1 - .45 * g); a = (a * .82 + a.mean(-1, keepdims=True) * .18) * np.array((1.06, .98, .86)); r = np.hypot(xx / w - .5, (yy / h - .5) * 1.2)[..., None]
    return a * (1 - np.clip((r - .30) / .45, 0, 1) ** 1.4 * .8) * K(R, (750, 1.), (755, .10))
def into(R):
    b = memory(R)
    if R >= 738: return b
    a = zoom(rd(P3('deep', min(R, 731))), K(R, (723, 1.), (731, 1.16), (737, 2.3))); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / w - .5, (yy - h / 2) / w; t = np.arctan2(y, x); d = np.hypot(x, y) * (1 + .06 * np.sin(t * 5 + R * .5) + .035 * np.sin(t * 11 - R * .7)); l = K(R, (724, -.10), (731, .26), (737, 1.30)); m = np.clip((l - d) / .16 + .5, 0, 1)[..., None]; m = m * m * (3 - 2 * m); e = np.exp(-((d - l) / .07) ** 2)[..., None] * K(R, (724, 0), (728, .5), (737, .3))
    return 1 - (1 - np.clip(a * (1 - m) + b * m, 0, 1)) * (1 - np.clip(e * np.array((1., .93, .80)), 0, 1))
def shout(p, t):
    """her real voice: no glow, no drift, hard and white, it hits and stands"""
    im = Image.open(p).convert('RGB'); W, Hh = im.size; k = K(t, (0, 1.55), (3, .96), (5, 1.02), (17, 1.0), (18, 1.16), (22, 1.03), (35, 1.06)); F = ImageFont.truetype(hj.FT, int(W * .150 * k)); j = 9 * W / 540 * math.exp(-min(t, abs(t - 18) if t >= 18 else 99) / 4); x, y = W * .5 + j * math.sin(t * 5.1), Hh * SHY + j * math.cos(t * 4.3)
    S_ = Image.new('L', (W, Hh)); ImageDraw.Draw(S_).text((x, y), 'GET UP!!', font=F, fill=255, anchor='mm'); s_ = np.asarray(S_.filter(ImageFilter.GaussianBlur(W * .02)), np.float32)[..., None] / 255; a = np.asarray(im, np.float32) * (1 - .6 * s_); im = Image.fromarray(a.astype(np.uint8)); ImageDraw.Draw(im).text((x, y), 'GET UP!!', font=F, fill=(255, 255, 255), anchor='mm', stroke_width=int(W * .006), stroke_fill=(0, 0, 0)); im.save(p)
def one(R):
    out = '%s/%04d.png' % (J, R)
    if 724 <= R < 756: wr(into(R), out)
    elif 942 <= R < 948: p2.dive(P3('back', R), P3('wake', R), out, 606 - (R - 941) * 8 / 6.5)
    else:
        n = next((n for n, a, b in SHOTS if a <= R < b), None); src = P3(n, R) if n else '%s/%03d.png' % (A2, R - 24 * (R >= 540))
        if n in ('echo', 'dark') and (756 <= R < 762 or 858 <= R < 874): wr(rd(src) * K(R, (755, .10), (761, 1.), (858, 1.), (863, .15), (865, .18), (874, 1.)), out)      # his eyes: they open on the canvas, they close
        else: Image.open(src).convert('RGB').save(out)
    if not WORDS: return
    for a, t, n in ((756, 'DAD!!', 21), (780, 'GET UP!', 21), (804, 'GET UP!', 21), (828, 'GET UP!', 24)):
        if a <= R < a + n: hj.call(out, t, R - a, n)
    if 888 <= R < 922: shout(out, R - 888)
    if 956 <= R < 976: hj.words(out, '8!', K(R, (956, 3.2), (959, 2.3), (972, 2.4), (975, 1.6)))
    if 1214 <= R < 1246: hj.words(out, 'I CAME BACK.', K(R, (1214, .82), (1217, 1.04), (1220, 1.), (1245, 1.)))
if __name__ == '__main__':
    miss = [P3(n, R) for n, a, b in SHOTS for R in range(a, b) if not os.path.exists(P3(n, R))]; assert not miss, (len(miss), miss[:5])
    with ProcessPoolExecutor(4) as P: list(P.map(one, range(END), chunksize=6))
    subprocess.run([sys.executable, H + '/part3_sfx.py', '/tmp/p3.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%04d.png', '-i', '/tmp/p3.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
# PART2_FRAMES and the hook's fall frames are kept as near lossless films in the project files: reels/boxing-mom/work/part1_v2_frames_0-647.mp4 (%03d.png from 0), hook_fall_frames_0-65.mp4 (fall_%03d.png from 0). PART3_FRAMES = out/part3 unpacked by the .lst files, then out/part3_fix on top.
