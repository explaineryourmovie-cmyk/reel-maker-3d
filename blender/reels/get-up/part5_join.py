"""python part5_join.py PART2_FRAMES HOOK_FRAMES PART3_FRAMES PART4_FRAMES PART5_FRAMES OUT.mp4|- [i/n]: rough v3, 1434 frames = 0:00-0:47.8. Same numbers as part4_join.py.
Until R 1019 everything is rough v2 (part4_join.py draws it again). 1020-1040 and 1083-1433 = part5.py, 1041-1082 = back of part4.py. Final: the same call with 1080x1920 frames"""
import sys, os, subprocess, json, math
A5 = sys.argv[1:]; A = A5; sys.argv = ['part4_join.py', *A[:4], '-']
import part4_join as j4; from part4_join import *
J = j4.J = '/tmp/j5'; os.makedirs(J, exist_ok=True); END = 1434; TH = 1248; D5, O = A5[4:6]; PART = A5[6] if len(A5) > 6 else '0/1'
def P5(R): return '%s/back_%03d.png' % (D5, R - 400) if R < TH else '%s/weep_%d.png' % (D5, R + 1600)
def unpack5(src, dst):
    """out/part5_fix: the numbers of the pictures stand in <shot>.lst"""
    t = dst + '/raw'; os.makedirs(t, exist_ok=True)
    for n in ('back', 'weep'):
        N = open('%s/%s.lst' % (src, n)).read().split(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (src, n), '%s/%s_%%04d.png' % (t, n)], check=True); k = len([q for q in os.listdir(t) if q.startswith(n)]); assert k == len(N), (n, k, len(N))
        for i, f in enumerate(N): os.replace('%s/%s_%04d.png' % (t, n, i + 1), '%s/%s_%s.png' % (dst, n, f))
def calm(im):
    """her wine red dress shouts pink under the ring lamp: only that colour (some blue in the red, hardly any green) is held down, so it meets the next shot"""
    a = np.asarray(im, np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; q = b / np.maximum(r, .02); s = lambda x, u, v: np.clip((x - u) / (v - u), 0, 1); m = s(q, .24, .32) * s(-q, -.80, -.70) * s(-g / np.maximum(r, .02), -.50, -.38) * (r > .2); k = np.where(r > .30, (.30 + .34 * (r - .30)) / np.maximum(r, .02), 1.)[..., None]; m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.size[0] / 700)), np.float32)[..., None] / 255
    return Image.fromarray((np.clip(a * (1 - m + m * k), 0, 1) * 255).astype(np.uint8))
def heal(im, L):
    """wipes out the scratch of a drop that flew past the lens (part5_scratch.json, numbers in picture widths): the pixels of the line are filled from both sides. Pictures made after 28 Dec don't have them, hook.py throws such drops out"""
    a = np.asarray(im, np.float32).copy(); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = w / 540
    for ax, ay, bx, by in L:
        ax, ay, bx, by = [v * w for v in (ax, ay, bx, by)]; l = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / l, (bx - ax) / l; d = (xx - ax) * nx + (yy - ay) * ny; t = ((xx - ax) * (bx - ax) + (yy - ay) * (by - ay)) / l / l; m = np.clip(3.6 - np.abs(d) / u, 0, 1) * (t > -.01) * (t < 1.01)
        g = lambda o: a[np.clip(np.round(yy + (o * u - d) * ny), 0, h - 1).astype(int), np.clip(np.round(xx + (o * u - d) * nx), 0, w - 1).astype(int)]
        k = np.clip((d / u + 4) / 8, 0, 1)[..., None]; a = a * (1 - m[..., None]) + (g(-4.6) * (1 - k) + g(4.6) * k) * m[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
SCR = json.load(open(H + '/part5_scratch.json'))
def one(R):
    out = '%s/%04d.png' % (J, R)
    if R < 1020: j4.one(R); return heal(Image.open(out).convert('RGB'), SCR[str(R)]).save(out) if str(R) in SCR else None
    im = Image.open(P4('back', R) if 1041 <= R < 1083 else P5(R)).convert('RGB'); im = heal(im, SCR[str(R)]) if str(R) in SCR else im; im = calm(im) if 1200 <= R < TH else im; im.save(out)
    if 1020 <= R < 1040: hj.words(out, '8!', K(R, (1020, 3.2), (1023, 2.3), (1036, 2.4), (1039, 1.6)))
    if 1308 <= R < 1338: line(out, 'I CAME BACK.', .15, .105, K(R, (1307, 0.), (1312, 1.), (1331, 1.), (1338, 0.)))
    if 1344 <= R < 1382: ghostline(out, 'YOU DID IT.', .15, .105, K(R, (1343, 0.), (1351, 1.), (1369, 1.), (1382, 0.)), (R - 1344) / 30)
if __name__ == '__main__':
    i, n = map(int, PART.split('/'))
    if n:
        a0 = int(os.environ.get('FROM', 0))
        with ProcessPoolExecutor(4) as P: list(P.map(one, [R for R in range(a0, int(os.environ.get('TO', END))) if R % n == i], chunksize=6))
    if O != '-': subprocess.run([sys.executable, H + '/part5_sfx.py', '/tmp/p5.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%04d.png', '-i', '/tmp/p5.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
