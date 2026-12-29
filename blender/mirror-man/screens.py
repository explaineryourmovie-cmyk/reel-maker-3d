"""plate mp4 -> phone screen frames. python3 screens.py plate.mp4 outroot"""
import sys,subprocess,math,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
W,H=1080,2340; Y=(255,214,40); ft=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
P=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); R=sys.argv[2]; raw2=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1].replace('plate_','plate2_'),'-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; P2=np.frombuffer(raw2,np.uint8).reshape(-1,H,W,3)
ez=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
SH=Image.new('L',(1,H)); SH.putdata([int(min(200,max(0,1-y/330)*110+max(0,(y-1560)/780)*200)) for y in range(H)]); SH=SH.resize((W,H))
def status(d):
    d.ellipse((W/2-26,48,W/2+26,100),fill=(0,0,0)); d.text((92,52),'7:42',font=ft('SemiBold',46),fill='white')
    d.rounded_rectangle((905,58,975,94),9,outline=(255,255,255,230),width=4); d.rounded_rectangle((912,65,952,87),4,fill='white'); d.rounded_rectangle((978,69,984,83),3,fill='white')
    for i in range(4): d.rounded_rectangle((820+i*17,82-i*8,831+i*17,94),3,fill='white')
def pill(d,label,on,press,toggle=True):
    x0,x1,y0,y1=170,910,1790,1930; k=press*5; col=tuple(int(a*(1-on)+b*on) for a,b in zip((16,20,19),Y)); tx=tuple(int(a*(1-on)+b*on) for a,b in zip((255,255,255),(20,20,16)))
    d.rounded_rectangle((x0+k,y0+k,x1-k,y1-k),70,fill=(*col,225),outline=(255,255,255,int(70*(1-on))),width=3)
    return tx
def zoomframe(i):
    t=(i-10)/30; f=Image.fromarray(P[min(i,len(P)-1)]); f.paste((6,9,9),(0,0),SH); d=ImageDraw.Draw(f,'RGBA'); status(d); on=ez(t,.72,.86); pr=max(0,1-abs(t-.75)/.12)
    g=ez(t,.75,1.45); s=60*(1-g)      # brackets tighten on the face
    for cx,sx in((150-s,1),(930+s,-1)):
        for cy,sy in((560-s,1),(1560+s,-1)):
            c=(255,255,255,235) if g<.98 else (*Y,255); d.line((cx,cy,cx+sx*90,cy),fill=c,width=10); d.line((cx,cy-sy*4,cx,cy+sy*90),fill=c,width=10)
    tx=pill(d,'',on,pr); cx,cy=275,1860
    for r in(34,): d.arc((cx-r,cy-r,cx+r,cy+r),0,360,fill=tx,width=7)
    d.line((cx-14,cy,cx+14,cy),fill=tx,width=7); d.line((cx,cy-14,cx,cy+14),fill=tx,width=7); d.line((cx+25,cy+25,cx+42,cy+42),fill=tx,width=9)
    d.text((570,1860),'Face Zoom',font=ft('Bold',68),fill=tx,anchor='mm')
    z='%.1fx'%(1+2*g) if 0<g<1 else ('3x' if g else '1x'); d.rounded_rectangle((W/2-85,1660,W/2+85,1750),45,fill=(10,14,13,190)); d.text((W/2,1705),z,font=ft('Bold',50),fill=Y if on>.5 else 'white',anchor='mm')
    cx,cy=W/2,2110; d.ellipse((cx-100,cy-100,cx+100,cy+100),outline='white',width=11); d.ellipse((cx-79,cy-79,cx+79,cy+79),fill='white')
    return f
def flipframe(i):
    t=(i-10)/30; f=Image.new('RGB',(W,H),(14,18,18)); d=ImageDraw.Draw(f,'RGBA'); status(d); d.text((W/2,215),'My selfie',font=ft('Bold',60),fill='white',anchor='mm'); d.line((100,190,75,215),fill='white',width=8); d.line((75,215,100,240),fill='white',width=8)
    ph=Image.fromarray(P2[0]).crop((60,310,1020,1660)); w,h=960,1350
    g=ez(t,.42,.92); a=math.pi*g; cw=max(4,int(w*abs(math.cos(a)))); 
    if g>.5: ph=ImageOps.mirror(ph)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),56,fill=255); sk=math.sin(a)*60*(1 if g<.5 else -1)
    ph=ph.point(lambda v:int(v*(1-.35*math.sin(a))))
    # perspective: near edge taller
    hh=[h*(1+.10*math.sin(a)),h*(1-.10*math.sin(a))]; hh=hh if g<.5 else hh[::-1]; bw,bh=cw,int(h*1.12); x0=(W-cw)//2; y0=300+h//2-bh//2
    q=[(0,(bh-hh[0])/2),(0,(bh+hh[0])/2),(bw,(bh+hh[1])/2),(bw,(bh-hh[1])/2)]; src=[(0,0),(0,h),(w,h),(w,0)]
    A=[]; B=[]
    for (X,Y_),(u,v) in zip(q,src): A+= [[X,Y_,1,0,0,0,-u*X,-u*Y_],[0,0,0,X,Y_,1,-v*X,-v*Y_]]; B+=[u,v]
    co=np.linalg.solve(np.array(A,float),np.array(B,float)); f.paste(ph.transform((bw,bh),Image.PERSPECTIVE,co,Image.BICUBIC),(x0,y0),m.transform((bw,bh),Image.PERSPECTIVE,co,Image.BICUBIC))
    on=ez(t,.40,.52); pr=max(0,1-abs(t-.43)/.12); tx=pill(d,'',on,pr); cx,cy=275,1860
    d.line((cx,cy-40,cx,cy+40),fill=tx,width=6); d.polygon([(cx-14,cy-28),(cx-14,cy+28),(cx-46,cy+28)],outline=tx,width=6); d.polygon([(cx+14,cy-28),(cx+14,cy+28),(cx+46,cy+28)],fill=tx)
    d.text((570,1860),'Flipped' if t>.62 else 'Flip selfie',font=ft('Bold',68),fill=tx,anchor='mm')
    return f
import json
LM=json.load(open('/tmp/work/plate2.json')); FX=(LM['eyeL'][89][0]+LM['eyeR'][89][0])/2*W-60    # nose line inside the photo
def mirrorframe(i,T0=float(os.environ.get('MT','.42'))):
    """mirror test: the half of the face on the left folds over onto the other half"""
    t=(i-10)/30; f=Image.new('RGB',(W,H),(14,18,18)); d=ImageDraw.Draw(f,'RGBA'); status(d); d.text((W/2,215),'Mirror test',font=ft('Bold',60),fill='white',anchor='mm'); d.line((100,190,75,215),fill='white',width=8); d.line((75,215,100,240),fill='white',width=8)
    w,h=960,1350; ph=Image.fromarray(P2[0]).crop((60,310,1020,1660)); c=int(FX); hw=min(c,w-c); ph=ph.crop((c-hw,0,c+hw,h)).resize((w,h),Image.LANCZOS) if abs(2*hw-w)>4 else ph; c=w//2
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),56,fill=255); half=ph.crop((0,0,c,h)); hm=m.crop((0,0,c,h)); g=ez(t,T0,T0+.62); a=math.pi*g; x0,y0=60,300; f.paste(ph,(x0,y0),m)
    if g>0:
        sh=int(110*math.sin(a)); f.paste((0,0,0),(x0+c,y0),m.crop((c,0,w,h)).point(lambda v:v*sh//255)) if g<1 else None
        cw=max(2,int(c*abs(math.cos(a)))); gr=1+.10*math.sin(a); p=half if g<.5 else ImageOps.mirror(half); q=hm if g<.5 else ImageOps.mirror(hm); p=p.point(lambda v:int(v*(1-.30*math.sin(a))))
        bh=int(h*gr)+2; o=(bh-h)/2; quad=[(0,0),(0,bh),(cw,h+o),(cw,o)] if g<.5 else [(0,o),(0,h+o),(cw,bh),(cw,0)]; src=[(0,0),(0,h),(c,h),(c,0)]; A=[];B=[]
        for (X,Y_),(u,v) in zip(quad,src): A+=[[X,Y_,1,0,0,0,-u*X,-u*Y_],[0,0,0,X,Y_,1,-v*X,-v*Y_]]; B+=[u,v]
        co=np.linalg.solve(np.array(A,float),np.array(B,float)); f.paste(p.transform((cw,bh),Image.PERSPECTIVE,co,Image.BICUBIC),(int(x0+c-(cw if g<.5 else 0)),int(y0-o)),q.transform((cw,bh),Image.PERSPECTIVE,co,Image.BICUBIC))
    d=ImageDraw.Draw(f,'RGBA'); u=ez(t,.0,.30)
    for y in range(int(y0),int(y0+h*u),46): d.line((x0+c,y,x0+c,min(y+28,y0+h*u)),fill=(*Y,255),width=8)
    on=ez(t,T0-.02,T0+.10); pr=max(0,1-abs(t-T0-.01)/.12); tx=pill(d,'',on,pr); cx,cy=275,1860
    d.line((cx,cy-40,cx,cy+40),fill=tx,width=6); d.polygon([(cx-14,cy-28),(cx-14,cy+28),(cx-46,cy+28)],outline=tx,width=6); d.polygon([(cx+14,cy-28),(cx+14,cy+28),(cx+46,cy+28)],fill=tx)
    d.text((570,1860),'Mirrored' if t>T0+.2 else 'Mirror face',font=ft('Bold',68),fill=tx,anchor='mm'); return f
for n,fn,N in(('pz',zoomframe,98),('pf',(flipframe if not os.environ.get("MIRRORTEST") else mirrorframe),59)):
    os.makedirs(f'{R}/{n}',exist_ok=True)
    for i in range(N): fn(i).resize((810,1755),Image.LANCZOS).save(f'{R}/{n}/f{i+1:05d}.jpg',quality=88)
