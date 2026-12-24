"""python join.py PART.mp4 FRAMES_DIR OUT.mp4 [HUG.mp4] : frames 556-639 of the finished part become the memory frames. Same length, same beats. HUG.mp4 = a later render of the last frames (876 to the end), put in at the same time, so there is only one encode."""
import sys, os, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../tools'))
from PIL import Image
F0, N, MELT = 556, 84, 9   # in the first MELT frames the ring itself burns away into the first memory
def melt(ring, mem, i):
    import numpy as np, flash
    W, H = ring.size; up = lambda a, m=Image.BICUBIC: np.asarray(Image.fromarray(a.astype(np.uint8)).resize((W, H), m), np.float32); D = np.hypot(flash._X - .72, flash._Y - .40 * flash.ASP) + .34 * flash.FR - (2.6 * (i + .6) / 30 * (1 + 2.6 * i / 30) - .10)
    z = np.zeros(D.shape + (3,), np.float32); wt = np.zeros_like(z) + 255; f0 = flash.fire(z, z, D); f1 = flash.fire(wt, z, D); f2 = flash.fire(z, wt, D); a = up(np.clip(f1 - f0, 0, 255)) / 255; b = up(np.clip(f2 - f0, 0, 255)) / 255; return Image.fromarray(np.clip(up(np.clip(f0, 0, 255)) + a * np.asarray(ring, np.float32) + b * np.asarray(mem, np.float32), 0, 255).astype(np.uint8))   # both pictures keep their full sharpness, only the edge is soft
if __name__ == '__main__':
    part, fr, out = sys.argv[1:4]; d = tempfile.mkdtemp()
    W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', part], text=True).strip().split(',')[:2])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', part, '-vf', 'trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS' % (F0, F0 + MELT), d + '/r%05d.png'], check=True)
    for i in range(N):
        im = Image.open('%s/f%05d.png' % (fr, i)).convert('RGB').resize((W, H), Image.LANCZOS)
        if i < MELT: im = melt(Image.open(d + '/r%05d.png' % (i + 1)).convert('RGB'), im, i)
        im.save(d + '/%05d.png' % i)
    hug = sys.argv[4] if len(sys.argv) > 4 else None; H0 = 876; n = 4 if hug else 3
    A = "[0]trim=end_frame=%d,setpts=PTS-STARTPTS[a];[1]format=yuv420p,setpts=PTS-STARTPTS[b];[0]trim=start_frame=%d%s,setpts=PTS-STARTPTS[c];" % (F0, F0 + N, ':end_frame=%d' % H0 if hug else '') + ("[2]setpts=PTS-STARTPTS[d];" if hug else '') + '[a][b][c]' + ('[d]' if hug else '') + 'concat=n=%d:v=1[v]' % n
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', part, '-framerate', '30', '-i', d + '/%05d.png'] + (['-i', hug] if hug else []) + ['-filter_complex', A, '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], check=True); shutil.rmtree(d)
