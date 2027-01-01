"""Joins the finished sections, lays the words and the sound on: python3 join.py <sound.wav> <out.mp4> [--size 1080] [--crf 17] [--from 5.0 --to 17.6]"""
import os, subprocess, sys
H_ = os.path.dirname(os.path.abspath(__file__)); O = H_ + '/out/'
PARTS = [(0, 34, 'hook_v3', 0), (35, 47, 'hook_v4b', 35), (48, 90, 'f0', 48), (91, 149, 'hook_v4b', 35), (150, 527, 'f1', 150), (528, 891, 'f2', 528), (892, 973, 'f3', 892), (974, 1002, 'f3b', 974), (1003, 1085, 'f4', 1003), (1086, 1173, 'f6', 1086), (1174, 1556, 'f7', 1174)]      # first picture, last picture, file, number of the file's first picture
def join(wav, out, size=1080, crf=17, a=0, b=1556):
    inp, fl = [], []
    for f, l, n, z in PARTS:
        f, l = max(f, a), min(l, b)
        if f > l: continue
        inp += ['-i', O + n + '.mp4']; fl.append('[%d:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,scale=1080:1920,setsar=1,format=yuv420p[v%d]' % (len(fl), f - z, l - z + 1, len(fl)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fl) + ';' + ''.join('[v%d]' % i for i in range(len(fl))) + 'concat=n=%d:v=1[v]' % len(fl), '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '/tmp/joined.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a / 30), '-i', wav, '-t', str((b - a + 1) / 30), '/tmp/joined.wav'], check=True)
    subprocess.run([sys.executable, H_ + '/words.py', '/tmp/joined.mp4', out, '/tmp/joined.wav', '--size', str(size), '--crf', str(crf), '--t0', str(a / 30)], check=True)
if __name__ == '__main__':
    A = sys.argv; g = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d; join(A[1], A[2], g('--size', 1080), g('--crf', 17), round(g('--from', 0.) * 30), round(g('--to', 1556 / 30) * 30))
