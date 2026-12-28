"""python fight2_join.py FRAMES_DIR OUT.mp4: .4 s black (the sack scene stops on black) + the 264 frames + sound"""
import sys, os, subprocess
from PIL import Image
D, O = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); L = sorted(q for q in os.listdir(D) if q.endswith('.png')); L.sort(key=lambda q: int(q[-7:-4])); assert [int(q[-7:-4]) for q in L] == list(range(264)), len(L)
subprocess.run([sys.executable, H + '/fight2_sfx.py', '/tmp/f2.wav'], check=True); W, Hh = Image.open(D + '/' + L[0]).size
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, Hh), '-r', '30', '-i', '-', '-i', '/tmp/f2.wav', '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', O], stdin=subprocess.PIPE)
for _ in range(12): p.stdin.write(bytes(W * Hh * 3))
for q in L: p.stdin.write(Image.open(D + '/' + q).convert('RGB').tobytes())
p.stdin.close(); sys.exit(p.wait())
