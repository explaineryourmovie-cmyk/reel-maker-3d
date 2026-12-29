"""client preview: python3 wm.py clean.mp4 out.mp4 ; studio name from the logo file, laid over the finished video"""
import sys,subprocess; from PIL import Image,ImageFilter
v,o=sys.argv[1:3]; W,H=1080,1920
A=Image.open('/mnt/project-files/brand/elysoir/elysoir_full_transparent.png').convert('RGBA').split()[3]; s=A.width/2160
word=A.crop((int(590*s),int(1390*s),int(1570*s),int(1665*s))); mark=A.crop((int(720*s),int(545*s),int(1450*s),int(1245*s)))
u=Image.new('L',(620,190),0); m=mark.resize((160,154),Image.LANCZOS); w=word.resize((420,118),Image.LANCZOS); u.paste(m,(0,18)); u.paste(w,(190,40))
w2=u.filter(ImageFilter.MaxFilter(3))      # thin letters need a little weight to stay readable
L=Image.new('L',(2200,2600),0)
for r,y in enumerate(range(60,2600,640)):
    for x in range(-(r%2)*500,2200,1000): L.paste(w2,(x,y))
L=L.rotate(24,Image.BICUBIC).crop((560,340,560+W,340+H)); al=L.point(lambda q:int(q*.26)); sh=L.filter(ImageFilter.GaussianBlur(5)).point(lambda q:int(q*.22))
P=Image.new('RGBA',(W,H),(0,0,0,0)); P.putalpha(sh); T=Image.new('RGBA',(W,H),(255,255,255,0)); T.putalpha(al); P.alpha_composite(T); P.save('/tmp/work/wm.png')
subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i','/tmp/work/wm.png','-filter_complex','[1][0]scale2ref=w=iw:h=ih[w][v];[v][w]overlay=format=auto,format=yuv420p','-c:v','libx264','-preset','slow','-crf',sys.argv[3] if len(sys.argv)>3 else '18','-c:a','copy','-movflags','+faststart',o],check=True)
