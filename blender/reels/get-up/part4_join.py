"""python part4_join.py PART2_FRAMES HOOK_FRAMES PART3_FRAMES PART4_FRAMES OUT.mp4|- [i/n]: rough v2, 1452 frames = 0:00-0:48.4, numbers = R of part4.py. i/n = only every n-th frame, no film; then OUT with 0/0 = only sound + film.
PART4_FRAMES = out/part4 unpacked by unpack(): <shot>_<file number>.png"""
import sys, os, subprocess, math
A = sys.argv[1:]; A2, HD, D3, D4, O = A[:5]; PART = A[5] if len(A) > 5 else '0/1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = ['part3_join.py', A2, HD, D3, O]
import part3_join as j3; from part3_join import *
J = '/tmp/j4'; os.makedirs(J, exist_ok=True); END = 1452
BASE = dict(duel=(1100, 374), kill=(1300, 398), sea=(1600, 398), weep=(2000, 400))      # the same table as in part4.py
S4 = dict(duel=(374, 540), turn1=(448, 464), turn2=(494, 514), link=(540, 576), kill=(576, 630), sea=(622, 672), deep=(672, 732), dark=(864, 888), wake=(924, 948), rise=(942, 1020), back=(1020, 1236), weep=(1236, 1452))
def P4(n, R): b, r = BASE.get(n, (0, 400)); return '%s/%s_%03d.png' % (D4, n, R - r + b)
def unpack(src, dst):
    os.makedirs(dst, exist_ok=True)
    for n in S4: a = int(open('%s/%s.txt' % (src, n)).read().split()[0]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (src, n), '-start_number', str(a), '%s/%s_%%03d.png' % (dst, n)], check=True)
_P3 = j3.P3; j3.P3 = lambda n, R: P4(n, R) if n == 'deep' else _P3(n, R)
def line(p, txt, y, w, k):
    """quiet words, low in the picture or in the dark above them"""
    if k <= 0: return
    im = Image.open(p).convert('RGB'); W, Hh = im.size; F = ImageFont.truetype(hj.FT, int(W * w)); S_ = Image.new('L', (W, Hh)); ImageDraw.Draw(S_).text((W / 2, Hh * y), txt, font=F, fill=255, anchor='mm'); g = np.asarray(S_.filter(ImageFilter.GaussianBlur(W * .022)), np.float32)[..., None] / 255; m = np.asarray(S_, np.float32)[..., None] / 255; a = np.asarray(im, np.float32); a = a * (1 - np.clip(g * 1.3, 0, .75) * k); a = a * (1 - m * k) + 255 * m * k; Image.fromarray(a.astype(np.uint8)).save(p)
def ghostline(p, txt, y, w, k, t):
    """dad's words: cold light, a little out of breath, no hard edge"""
    if k <= 0: return
    im = Image.open(p).convert('RGB'); W, Hh = im.size; F = ImageFont.truetype(hj.FT, int(W * w)); S_ = Image.new('L', (W, Hh)); ImageDraw.Draw(S_).text((W / 2, Hh * (y - .006 * t)), txt, font=F, fill=255, anchor='mm'); a = np.asarray(im, np.float32) / 255; f = lambda r: np.asarray(S_.filter(ImageFilter.GaussianBlur(W * r)), np.float32)[..., None] / 255; a = a * (1 - np.clip(f(.02) * 1.2, 0, .6) * k); a = 1 - (1 - a) * (1 - np.clip((f(.0022) * .95 + f(.016) * .75 + f(.05) * .5) * np.array((.74, .92, 1.)) * k, 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def one(R):
    out = '%s/%04d.png' % (J, R); n = next((n for n in ('turn1', 'turn2') if S4[n][0] <= R < S4[n][1]), None) or next((n for n, (a, b) in S4.items() if a <= R < b and n != 'duel' or n == 'duel' and 384 <= R < 540), None)
    if 377 <= R < 384: p2.tear('/tmp/p2ride/%03d.png' % R, P4('duel', R), out, R)
    elif 622 <= R < 630: p2.dive(P4('kill', R), P4('sea', R), out, R - 24)
    elif 724 <= R < 756: wr(into(R), out)
    elif 942 <= R < 948: p2.dive(P4('rise', R), P4('wake', R), out, 606 - (R - 941) * 8 / 6.5)
    else:
        src = P4(n, R) if n else _P3('echo' if R < 864 else 'real', R) if 756 <= R < 924 else '%s/%03d.png' % (A2, R)
        if 756 <= R < 762 or 858 <= R < 874: wr(rd(src) * K(R, (755, .10), (761, 1.), (858, 1.), (863, .15), (865, .18), (874, 1.)), out)
        else: Image.open(src).convert('RGB').save(out)
    for a, t, m in ((756, 'DAD!!', 21), (780, 'GET UP!', 21), (804, 'GET UP!', 21), (828, 'GET UP!', 24)):
        if a <= R < a + m: hj.call(out, t, R - a, m)
    if 888 <= R < 922: shout(out, R - 888)
    for a, t in ((962, '6...'), (987, '7...')):
        if a <= R < a + 14: line(out, t, .16, .16, K(R, (a - 1, 0.), (a + 2, 1.), (a + 9, 1.), (a + 14, 0.)))
    if 1020 <= R < 1040: hj.words(out, '8!', K(R, (1020, 3.2), (1023, 2.3), (1036, 2.4), (1039, 1.6)))
    if 1316 <= R < 1350: line(out, 'I CAME BACK.', .15, .105, K(R, (1315, 0.), (1320, 1.), (1343, 1.), (1350, 0.)))
    if 1360 <= R < 1400: ghostline(out, 'YOU DID IT.', .15, .105, K(R, (1359, 0.), (1367, 1.), (1386, 1.), (1400, 0.)), (R - 1360) / 30)
if __name__ == '__main__':
    i, n = map(int, PART.split('/'))
    if n:
        miss = [P4(k, R) for k, (a, b) in S4.items() for R in range(a, b) if not os.path.exists(P4(k, R))]; assert not miss, (len(miss), miss[:5])
        with ProcessPoolExecutor(4) as P: list(P.map(one, range(i, END, n), chunksize=6))
    if O != '-': subprocess.run([sys.executable, H + '/part4_sfx.py', '/tmp/p4.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%04d.png', '-i', '/tmp/p4.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
