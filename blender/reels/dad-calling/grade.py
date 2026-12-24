"""Warmer, richer, a little brighter: laid over a finished shot (last hug of the reel). White heads stay white, blacks stay black, nothing new clips.
python3 grade.py <in.mp4> <out.mp4> <first frame of the shot> <frame where it is fully on> [share at the first frame]"""
import os, subprocess, sys
import numpy as np
W=np.array([.2126,.7152,.0722],np.float32)
def grade(a,w=1.,gam=1.22,sat=1.75,warm=.05):
    """a uint8 RGB. lifts the middle (white stays white), richer colours (greys barely move), warm in the middle tones"""
    x=a.astype(np.float32)/255; y=(x@W)[...,None]; q=np.clip(y/.14,0,1); yn=y+(y**(1/gam)-y)*q*q*(3-2*q); x=x*(yn/np.maximum(y,1e-3)); y=yn
    c=x-y; s=np.abs(c).max(2,keepdims=True)/np.maximum(y,.05); r,g,b=x[...,:1],x[...,1:2],x[...,2:]; pk=np.where((r>=g)&(r>=b),np.clip((g-b)/np.maximum(r-np.minimum(g,b),1e-3)/.2,0,1),1); k=1+(sat-1)*pk*np.clip(s/.25,0,1)**.7*np.clip(1.35-s*.45,0.25,1); x=y+c*k
    x=x+np.array([1,.25,-1],np.float32)*warm*(4*y*(1-y))**1.2*.8
    m=x.max(2,keepdims=True); top=np.maximum(.975,a.max(2,keepdims=True)/255); x=np.where((m>top)&(y<top),y+(x-y)*np.clip((top-y)/np.maximum(m-y,1e-4),0,1),x)   # rich colours stop before they clip
    x=np.clip(x,0,1); return ((a/255*(1-w)+x*w)*255+.5).astype(np.uint8)

if __name__ == '__main__':
    src, dst, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); s0 = float(sys.argv[5]) if len(sys.argv) > 5 else .35; W_, H_ = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], text=True).strip().split(',')[:2])
    I = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); O = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W_, H_), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE); n = 0
    while len(b := I.stdout.read(W_ * H_ * 3)) == W_ * H_ * 3:
        if n >= f0: u = min(1, max(0, (n - f0) / max(1, f1 - f0))); a = np.frombuffer(b, np.uint8).reshape(H_, W_, 3); b = grade(a, s0 + (1 - s0) * u * u * (3 - 2 * u)).tobytes()
        O.stdin.write(b); n += 1
    O.stdin.close(); O.wait(); print('graded', n - f0, 'of', n, 'frames')
