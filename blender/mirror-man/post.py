"""python3 post.py <size suffix e.g. 45> <outW> <out.mp4> : joins shots, zoom links, badges, captions, sound"""
import sys,subprocess,json,math,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SFX_,OW,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3]; OH=OW*16//9; k=OW/1080; IN='/home/user/reel-maker-3d/blender/mirror-man/out/'
SH=[('mopen',0,69),('pz',69,147),('nose',147,266),('pf',266,305),('even',305,369),('mend',369,453)]
w=json.load(open('/tmp/work/words.json')); w=[[a,float(b),float(c)] for a,b,c in w]
ft=lambda s,W='Bold': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{W}.otf',max(4,int(round(s*k))))
YE=(255,221,51); ease=lambda t,a,b:(lambda u:u*u*u*(u*(6*u-15)+10))(min(1,max(0,(t-a)/(b-a))))
def pop(t,a,d=.22):
    u=(t-a)/d
    if u<=0: return 0
    if u>=1: return 1
    c=1.9; return 1+(c+1)*(u-1)**3+c*(u-1)**2
# captions: groups by word index, * = yellow
G=["Two signs","you're *better *looking","than you think.","*One:","you still look good","with the *face *zoom filter.","Your selfie camera","makes your *nose","look *bigger,","so this is closer","to the *real *you.","*Two:","*flip your selfie.","Still looks good?","Your face","is *balanced.","Got *both?","You've been","*underrating yourself."]
C=[];i=0
for g in G:
    ws=g.split(' '); C.append([w[i][1]-.05,0,[(x.lstrip('*'),x[0]=='*') for x in ws]]); assert [x.lstrip('*') for x in ws]==[q[0] for q in w[i:i+len(ws)]],(g,w[i:i+len(ws)]); i+=len(ws)
for a,b in zip(C,C[1:]): a[1]=b[0]
C[-1][1]=15.1; C[0][0]=-1
CY={'mopen':1330,'pz':1660,'nose':1690,'pf':1660,'even':1700,'mend':1380}
def caption(im,t,shot):
    for a,b,ws in C:
        if a<=t<b:
            s=.82+.18*pop(t,a,.16); F=ft(78*s,'ExtraBold'); L=ImageDraw.Draw(im); sp=L.textlength(' ',font=F); W=sum(L.textlength(x,font=F) for x,_ in ws)+sp*(len(ws)-1); x=OW/2-W/2; y=CY[shot]*k
            sh=Image.new('L',im.size,0); d=ImageDraw.Draw(sh); xx=x
            for q,_ in ws: d.text((xx,y+5*k),q,font=F,fill=150,anchor='ls',stroke_width=int(9*k)); xx+=d.textlength(q,font=F)+sp
            box=(0,int(y-120*k),OW,int(y+60*k)); im.paste((0,0,0),box,sh.crop(box).filter(ImageFilter.GaussianBlur(7*k))); d=ImageDraw.Draw(im); xx=x
            for q,c in ws: d.text((xx,y),q,font=F,fill=YE if c else 'white',anchor='ls',stroke_width=max(1,int(5*k)),stroke_fill=(18,18,18)); xx+=d.textlength(q,font=F)+sp
def ov(im): return ImageDraw.Draw(im,'RGBA')
def layer(im,fn,ss=2):
    L=Image.new('RGBA',(im.width*ss,im.height*ss),(0,0,0,0)); d=ImageDraw.Draw(L); fn(d,k*ss); L=L.resize(im.size,Image.LANCZOS); im.paste(L,(0,0),L)
def badge(d,K,cx,cy,r,txt,s,tick=0):
    r*=s*K; cx*=K; cy*=K
    if r<2: return
    c=(*YE,255) if tick>0 or txt else (255,255,255,255); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    if tick:
        P_=[(-.42,.02),(-.12,.34),(.46,-.32)]; P_=[(cx+a*r,cy+b*r) for a,b in P_]; q=min(1,tick*2)
        d.line([P_[0],(P_[0][0]+(P_[1][0]-P_[0][0])*q,P_[0][1]+(P_[1][1]-P_[0][1])*q)],fill=(22,22,20,255),width=int(r*.2))
        if tick>.5: q=tick*2-1; d.line([P_[1],(P_[1][0]+(P_[2][0]-P_[1][0])*q,P_[1][1]+(P_[2][1]-P_[1][1])*q)],fill=(22,22,20,255),width=int(r*.2)); d.ellipse((P_[1][0]-r*.1,P_[1][1]-r*.1,P_[1][0]+r*.1,P_[1][1]+r*.1),fill=(22,22,20,255))
    else: d.text((cx,cy),txt,font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',max(4,int(r*1.25))),fill=(22,22,20,255),anchor='mm')
LMK=json.load(open('/tmp/work/even.json'))
def overlay(im,shot,f):
    t=f/30
    if shot in('pz','pf'):
        n='1' if shot=='pz' else '2'; s=pop(t,.04 if n=='1' else .08); layer(im,lambda d,K: badge(d,K,150,230,74,n,s))
    if shot=='nose':
        g=ease(t,2.45,2.75); 
        def fn(d,K):
            s=pop(t,.12); W_=(250+(-20)*g)*s; H_=52*s; c=tuple(int(a*(1-g)+b*g) for a,b in zip((18,22,21),YE)); tx=(255,255,255) if g<.5 else (22,22,20)
            if s<.05: return
            d.rounded_rectangle(((540-W_)*K,(250-H_)*K,(540+W_)*K,(250+H_)*K),H_*K,fill=(*c,232)); d.text((540*K,250*K),'selfie camera' if g<.5 else 'the real you',font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',max(4,int(54*K*s*(.6+.4*abs(2*g-1))))),fill=(*tx,255),anchor='mm')
        layer(im,fn)
    if shot=='even':
        P={q:(v[min(f,len(v)-1)][0]*1080,(1-v[min(f,len(v)-1)][1])*1920) for q,v in LMK.items()}; ex=(P['eyeL'][0]+P['eyeR'][0])/2; ey=(P['eyeL'][1]+P['eyeR'][1])/2
        a=ease(t,.10,.60); b=ease(t,.40,.80); c=ease(t,.60,1.0); ok=ease(t,1.45,1.75); fade=1-ease(t,1.95,2.12)
        def fn(d,K):
            A=int(255*fade); y0=ey-330; y1=P['chin'][1]+40; X=lambda y: ex+(P['chin'][0]-ex)*(y-ey)/max(1,P['chin'][1]-ey); col=(*[int(255*(1-ok)+q*ok) for q in YE],A)
            if a>0: ye=y0+(y1-y0)*a; d.line((X(y0)*K,y0*K,X(ye)*K,ye*K),fill=(*YE,A),width=int(6*K))
            for (l,r,u,ext) in((P['eyeL'],P['eyeR'],b,62),(P['mouL'],P['mouR'],c,10)):
                if u<=0: continue
                mx,my=(l[0]+r[0])/2,(l[1]+r[1])/2
                for q in(l,r):
                    dx,dy=q[0]-mx,q[1]-my; L_=math.hypot(dx,dy) or 1; e=(q[0]+dx/L_*ext,q[1]+dy/L_*ext); z=(mx+(e[0]-mx)*u,my+(e[1]-my)*u); d.line((mx*K,my*K,z[0]*K,z[1]*K),fill=col,width=int(5*K)); R=13*u*K; d.ellipse((z[0]*K-R,z[1]*K-R,z[0]*K+R,z[1]*K+R),fill=col)
        layer(im,fn)
        s=pop(t,1.50); 
        if s>0: layer(im,lambda d,K: badge(d,K,540,215,84,'',s,ease(t,1.55,1.85)))
    if shot=='mend':
        def fn(d,K):
            for i_,x in enumerate((430,650)): 
                a=.10+.22*i_; badge(d,K,x,215,80,str(i_+1) if t<a+.24 else '',pop(t,a)*(1-ease(t,1.35,1.6)),ease(t,a+.24,a+.5))
        layer(im,fn)
def push(im,f,n,N,ctr,rot,S=2.0):
    """last N frames of a phone shot dive into the screen"""
    u=(f-(n-N)+1)/N
    if u<=0: return im
    e=u*u*(1.6*u-.6) if u>.4 else u*u*.1; e=max(0,min(1,e)); prev=max(0,(u-1/N)); e0=prev*prev*(1.6*prev-.6) if prev>.4 else prev*prev*.1; acc=None; M=20
    for j in range(M):
        q=e0+(e-e0)*(j+1)/M; s=1+(S-1)*q; cx,cy=OW/2+(ctr[0]*k-OW/2)*1,OH/2+(ctr[1]*k-OH/2)*1; tx,ty=OW/2*q+cx*(1-q),OH*.47*q+cy*(1-q); a=math.radians(rot*q); co,si=math.cos(a)/s,math.sin(a)/s
        g=np.asarray(im.transform(im.size,Image.AFFINE,(co,si,cx-co*tx-si*ty,-si,co,cy+si*tx-co*ty),Image.BICUBIC),np.uint16); acc=g.copy() if acc is None else acc+g
    return Image.fromarray((acc//M).astype(np.uint8))
def audio():
    sr=48000; n=int(15.1*sr); v=np.fromfile('/tmp/work/vo48.f32',np.float32); mix=np.zeros(n); mix[:min(n,len(v))]+=v[:n]
    S='/mnt/project-files/app/vendor/sfx/'
    for t,name,g in json.load(open('/tmp/work/sfx.json')):
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+name,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); x=x/max(1e-6,abs(x).max())*g; st=np.argmax(abs(x)>.05*g); x=x[max(0,st-240):][:int(1.0*sr)].copy(); x[-2400:]*=np.linspace(1,0,min(2400,len(x)))[-2400:]; a=int(t*sr); mix[a:a+len(x)]+=x[:max(0,n-a)]
    if os.path.exists('/tmp/work/bed.f32'): b=np.fromfile('/tmp/work/bed.f32',np.float32)[:n]; mix[:len(b)]+=b
    np.clip(mix,-1,1).astype(np.float32).tofile('/tmp/work/mix.f32')
if __name__=='__main__':
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/work/vo.wav','-ac','1','-ar','48000','-f','f32le','/tmp/work/vo48.f32']); audio()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-f','f32le','-ar','48000','-ac','1','-i','/tmp/work/mix.f32','-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF','18'),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-af','alimiter=limit=0.89','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for s,a,b in SH:
        F=f'{IN}{s}_{SFX_}.mp4'; n=b-a; r=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf',f'scale={OW}:{OH}:flags=lanczos:in_color_matrix=bt601','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        for f in range(n):
            q=r.stdout.read(OW*OH*3); assert len(q)==OW*OH*3,(s,f); im=Image.frombytes('RGB',(OW,OH),q)
            if s=='pz': im=push(im,f,n,8,(590,770),-7)
            if s=='pf': im=push(im,f,n,6,(590,770),-7)
            if s in('mopen','mend'): z=1.2; cw,ch=OW/z,OH/z; x0,y0=(OW-cw)*.35,(OH-ch)*.7; im=im.resize((OW,OH),Image.LANCZOS,box=(x0,y0,x0+cw,y0+ch))
            overlay(im,s,f); caption(im,(a+f)/30,s); p.stdin.write(im.tobytes())
        r.kill()
    p.stdin.close(); p.wait()
