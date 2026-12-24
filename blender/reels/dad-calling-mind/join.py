"""python join.py PART.mp4 FRAMES_DIR OUT.mp4 : frames 564-631 of the finished part become the memory frames. Same length, same beats."""
import sys, os, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../tools'))
from PIL import Image
F0, N = 564, 68
if __name__ == '__main__':
    part, fr, out = sys.argv[1:4]; d = tempfile.mkdtemp()
    W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', part], text=True).strip().split(',')[:2])
    for i in range(N): Image.open('%s/f%05d.png' % (fr, i)).convert('RGB').resize((W, H), Image.LANCZOS).save(d + '/%05d.png' % i)
    A = "[0]trim=end_frame=%d,setpts=PTS-STARTPTS[a];[1]format=yuv420p,setpts=PTS-STARTPTS[b];[0]trim=start_frame=%d,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1[v]" % (F0, F0 + N)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', part, '-framerate', '30', '-i', d + '/%05d.png', '-filter_complex', A, '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], check=True); shutil.rmtree(d)
