"""python part5_join.py PART2_FRAMES HOOK_FRAMES PART3_FRAMES PART4_FRAMES PART5_FRAMES OUT.mp4|- [i/n]: rough v3, 1434 frames = 0:00-0:47.8. Same numbers as part4_join.py.
Until R 1019 everything is rough v2 (part4_join.py draws it again). 1020-1040 and 1083-1433 = part5.py, 1041-1082 = back of part4.py. Final: the same call with 1080x1920 frames"""
import sys, os, subprocess
A = sys.argv[1:]; D5, O = A[4:6]; PART = A[6] if len(A) > 6 else '0/1'; sys.argv = ['part4_join.py', *A[:4], '-']
import part4_join as j4; from part4_join import *
J = j4.J = '/tmp/j5'; os.makedirs(J, exist_ok=True); END = 1434; TH = 1248
def P5(R): return '%s/back_%03d.png' % (D5, R - 400) if R < TH else '%s/weep_%d.png' % (D5, R + 1600)
def unpack5(src, dst):
    """out/part5_fix: the film of `back` has a hole (620-640, then 683-847)"""
    os.makedirs(dst, exist_ok=True); t = dst + '/raw'; os.makedirs(t, exist_ok=True)
    for n, N in (('back', [*range(620, 641), *range(683, 848)]), ('weep', [*range(2848, 3034)])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (src, n), '%s/%s_%%04d.png' % (t, n)], check=True); k = len([q for q in os.listdir(t) if q.startswith(n)]); assert k == len(N), (n, k, len(N))
        for i, f in enumerate(N): os.replace('%s/%s_%04d.png' % (t, n, i + 1), '%s/%s_%03d.png' % (dst, n, f))
def one(R):
    if R < 1020: return j4.one(R)
    out = '%s/%04d.png' % (J, R); Image.open(P4('back', R) if 1041 <= R < 1083 else P5(R)).convert('RGB').save(out)
    if 1020 <= R < 1040: hj.words(out, '8!', K(R, (1020, 3.2), (1023, 2.3), (1036, 2.4), (1039, 1.6)))
    if 1308 <= R < 1338: line(out, 'I CAME BACK.', .15, .105, K(R, (1307, 0.), (1312, 1.), (1331, 1.), (1338, 0.)))
    if 1344 <= R < 1382: ghostline(out, 'YOU DID IT.', .15, .105, K(R, (1343, 0.), (1351, 1.), (1369, 1.), (1382, 0.)), (R - 1344) / 30)
if __name__ == '__main__':
    i, n = map(int, PART.split('/'))
    if n:
        a0 = int(os.environ.get('FROM', 0))
        with ProcessPoolExecutor(4) as P: list(P.map(one, [R for R in range(a0, END) if R % n == i], chunksize=6))
    if O != '-': subprocess.run([sys.executable, H + '/part5_sfx.py', '/tmp/p5.wav'], check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', J + '/%04d.png', '-i', '/tmp/p5.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
