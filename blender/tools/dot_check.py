"""Lists frames of a finished 1080x1920 clip with a small dark dot on a white head: python3 dot_check.py clip.mp4 -> frame x y size. Confetti and manga frames are listed too: look at them."""
import subprocess,sys,numpy as np
from scipy import ndimage as nd
W,H=1080,1920
p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
i=0
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    a=np.frombuffer(b,np.uint8).reshape(H,W); c=nd.grey_closing(a,size=(13,13)); d=(c.astype(int)-a>70)&(c>140); l,n=nd.label(d)
    if n:
        for k,s in enumerate(nd.find_objects(l)):
            h,w=s[0].stop-s[0].start,s[1].stop-s[1].start; m=(l[s]==k+1).sum()
            if 6<=m<=120 and max(h,w)<=13 and max(h,w)<2.2*min(h,w):
                y0,x0=max(0,s[0].start-25),max(0,s[1].start-25); r=a[y0:s[0].stop+25,x0:s[1].stop+25]
                if (r>135).mean()>.96: print(i,s[1].start,s[0].start,m)
    i+=1
print('frames',i)
