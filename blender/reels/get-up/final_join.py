"""python final_join.py FINAL_FRAMES OUT.mp4|- [i/n] [FROM-TO]: the film in 1080x1920. FINAL_FRAMES = out/final unpacked with unpack(): <shot>_<file number>.png, all shots of final.py in one folder. Words, fire, tears of paper and water are laid on here.
Until R 947 now; the comeback (R 942-1433) comes in from part5_join.py as soon as it is approved and rendered big"""
import sys, os, subprocess
AF = sys.argv[1:]; D = AF[0]; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); J = '/tmp/jf'; os.makedirs(J, exist_ok=True)
sys.argv = ['part4_join.py', D, D, D, D, '-']; import part4_join as j4, final as fi; from part4_join import *
A = AF; O = A[1]; PART = A[2] if len(A) > 2 else '0/1'; J = '/tmp/jf'; H = os.path.dirname(os.path.abspath(__file__)); p1 = p2.p1; j4.J = J; p1.J = p1.hj.J = J + '/a'; os.makedirs(J + '/a', exist_ok=True); p1.HD = p1.TD = D; END = 942
def unpack(src, dst):
    """every film of out/final back into pictures, named by its .lst"""
    os.makedirs(dst, exist_ok=True)
    for m in sorted({t[1] for t in fi.T}):
        N = open('%s/%s.lst' % (src, m)).read().split(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (src, m), dst + '/raw_%04d.png'], check=True)
        for i, f in enumerate(N): os.replace('%s/raw_%04d.png' % (dst, i + 1), '%s/%s_%s.png' % (dst, m, f))
def missing(d): return [(m, f) for _, m, a, b, _ in fi.T for f in range(a, b) if not os.path.exists('%s/%s_%03d.png' % (d, m, f))]
def one(R):
    out = '%s/%04d.png' % (J, R)
    if R < 228: p1.one(R); return os.replace('%s/a/%03d.png' % (J, R), out)
    if R < 377: return Image.open('%s/%s_%03d.png' % (D, 'power' if R < 276 else 'blood' if R < 312 else 'death' if R < 348 else 'ride', R)).convert('RGB').save(out)
    if R < 384: return p2.tear('%s/ride_%03d.png' % (D, R), P4('duel', R), out, R)
    j4.one(R)
if __name__ == '__main__':
    i, n = map(int, PART.split('/')); a, b = map(int, A[3].split('-')) if len(A) > 3 else (0, END); m = missing(D); print('missing', len(m), m[:8])
    if n:
        with ProcessPoolExecutor(4) as P: list(P.map(one, [R for R in range(a, b) if R % n == i], chunksize=4))
    if O != '-': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', str(a), '-i', J + '/%04d.png', '-ss', str(a / 30), '-t', str((b - a) / 30), '-i', '/tmp/p5.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], check=True)
