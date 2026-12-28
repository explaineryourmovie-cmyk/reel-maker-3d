"""python final_join.py FINAL_FRAMES OUT.mp4|- [i/n] [FROM-TO]: the whole film in 1080x1920. FINAL_FRAMES = out/final + out/final2 unpacked with unpack(): <shot>_<file number>.png, all shots in one folder.
Words, fire, tears of paper and water are laid on here. n = 0: only the film from /tmp/jf"""
import sys, os, subprocess
AF = sys.argv[1:]; DF = AF[0]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = ['part5_join.py', *[DF] * 5, '-']; import part5_join as j5, final as fi, final2 as fi2; from part5_join import *
J = '/tmp/jf'; os.makedirs(J + '/a', exist_ok=True); O = AF[1]; PART = AF[2] if len(AF) > 2 else '0/1'; p1 = p2.p1; j4.J = j5.J = J; p1.J = p1.hj.J = J + '/a'; p1.HD = p1.TD = DF
j5.SCR = {}      # here the scratches go out of the pictures themselves: clean(), numbers in final_scratch.json
def unpack(src, dst):
    """every film of out/final* back into pictures, named by its .lst"""
    os.makedirs(dst, exist_ok=True)
    for q in sorted(os.listdir(src)):
        if not q.endswith('.lst'): continue
        m = q[:-4]; N = open('%s/%s' % (src, q)).read().split(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '%s/%s.mp4' % (src, m), dst + '/raw_' + m + '_%04d.png'], check=True)
        for i, f in enumerate(N): os.replace('%s/raw_%s_%04d.png' % (dst, m, i + 1), '%s/%s_%s.png' % (dst, m, f))
def clean1(q): f, L = q; heal(Image.open(f).convert('RGB'), L).save(f)
def clean(d):
    """once after unpack(): pictures of out/final were rendered before hook.py threw out the drops at the lens"""
    Q = [('%s/%s.png' % (d, k), L) for k, L in json.load(open(H + '/final_scratch.json')).items()]
    with ProcessPoolExecutor(4) as P: list(P.map(clean1, Q))
def missing(d): return [(m, f) for _, m, a, b, _ in fi.T + fi2.T for f in range(a, b) if not os.path.exists('%s/%s_%03d.png' % (d, m, f))]
def one(R):
    out = '%s/%04d.png' % (J, R)
    if R < 228: p1.one(R); return os.replace('%s/a/%03d.png' % (J, R), out)
    if R < 377: return Image.open('%s/%s_%03d.png' % (DF, 'power' if R < 276 else 'blood' if R < 312 else 'death' if R < 348 else 'ride', R)).convert('RGB').save(out)
    if R < 384: return p2.tear('%s/ride_%03d.png' % (DF, R), P4('duel', R), out, R)
    j5.one(R)
if __name__ == '__main__':
    i, n = map(int, PART.split('/')); a, b = map(int, AF[3].split('-')) if len(AF) > 3 else (0, END); m = missing(DF); print('missing', len(m), m[:8])
    if n:
        with ProcessPoolExecutor(4) as P: list(P.map(one, [R for R in range(a, b) if R % n == i], chunksize=4))
    if O != '-': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', str(a), '-i', J + '/%04d.png', '-ss', str(a / 30), '-t', str((b - a) / 30), '-i', '/tmp/p5.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', O], check=True)
