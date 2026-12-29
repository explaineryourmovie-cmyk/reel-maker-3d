"""lays the redone eye boxes over the full size shot. eyecomp.py shot last"""
import sys,subprocess,json,numpy as np
from PIL import Image,ImageFilter,ImageDraw
s,n=sys.argv[1],int(sys.argv[2]); O='/home/user/reel-maker-3d/blender/mirror-man/out/'; J=json.load(open(s+'.face.json'))
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',O+s+'_100.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,1920,1080,3)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','9','-pix_fmt','yuv444p',f'ind/{s}_100.mp4'],stdin=subprocess.PIPE)
m=Image.new('L',(224,96),0); ImageDraw.Draw(m).rounded_rectangle((14,14,210,82),24,fill=255); m=m.filter(ImageFilter.GaussianBlur(6)); D=[]; K=set()
for i in range(len(raw)):
    f=Image.fromarray(raw[i])
    if i<n:
        e=Image.open(f'ey_{s}/f{i+1:05d}.png').convert('RGB'); ex,ey=J[i][0]; x,y=round(ex*1080)-112,round(ey*1920)-48; w,h=e.size; E=np.array(e).astype(float); best=(1e9,)
        for dx in(-2,-1,0,1,2):
            for dy in(-2,-1,0,1,2):
                q=raw[i][y+dy:y+dy+h,x+dx:x+dx+w].astype(float); d=np.abs(q-E); v=(d[:14].mean()+d[-14:].mean())/2
                if v<best[0]: best=(v,dx,dy)
        D.append(best[0]); K.add(best[1:]); f.paste(e,(x+best[1],y+best[2]),m.resize((w,h)))
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(s,len(raw),'border difference',round(np.mean(D),2),round(max(D),2),K)
