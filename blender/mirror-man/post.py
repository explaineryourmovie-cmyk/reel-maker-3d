"""python3 post.py <size suffix e.g. 45> <outW> <out.mp4> : joins shots, zoom links, badges, captions, sound"""
import sys,subprocess,json,math,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SFX_,OW,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3]; OH=OW*16//9; k=OW/1080; IN=os.environ.get('INDIR','/home/user/reel-maker-3d/blender/mirror-man/out/')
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
CY={'mopen':1330,'pz':1660,'nose':1690,'pf':1660,'even':1700,'mend':1600}
def caption(im,t,shot):
    for a,b,ws in C:
        if a<=t<b:
            s=.82+.18*pop(t,a,.16); F=ft(78*s,'ExtraBold'); L=ImageDraw.Draw(im); sp=L.textlength(' ',font=F); W=sum(L.textlength(x,font=F) for x,_ in ws)+sp*(len(ws)-1); x=OW/2-W/2; y=CY[shot_at(int(min(452,max(0,(a+b)/2*30))))[0]]*k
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
        g=ease(t,2.2,2.5); 
        def fn(d,K):
            s=pop(t,.12); W_=(250+(-20)*g)*s; H_=52*s; c=tuple(int(a*(1-g)+b*g) for a,b in zip((18,22,21),YE)); tx=(255,255,255) if g<.5 else (22,22,20)
            if s<.05: return
            d.rounded_rectangle(((540-W_)*K,(250-H_)*K,(540+W_)*K,(250+H_)*K),H_*K,fill=(*c,232)); d.text((540*K,250*K),'selfie camera' if g<.5 else 'the real you',font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',max(4,int(54*K*s*(.6+.4*abs(2*g-1))))),fill=(*tx,255),anchor='mm')
        layer(im,fn)
    if shot=='even':
        s=pop(t,1.62); 
        if s>0: layer(im,lambda d,K: badge(d,K,540,215,84,'',s,ease(t,1.66,1.92)))
    if shot=='mend':
        def fn(d,K):
            for i_,x in enumerate((430,650)): 
                a=.10+.22*i_; badge(d,K,x,215,80,str(i_+1) if t<a+.24 else '',pop(t,a)*(1-ease(t,1.35,1.6)),ease(t,a+.24,a+.5))
        layer(im,fn)
OFF=10; HW=int(os.environ.get('HW','9'))
J=lambda n: json.load(open(f'/tmp/work/{n}'))
def homo(q):
    A=[];B=[]
    for (u,v),(x,y) in zip(((0,0),(1,0),(1,1),(0,1)),q): A+=[[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]]; B+=[x,y]
    h=np.linalg.solve(np.array(A,float),np.array(B,float)); return lambda u,v:((h[0]*u+h[1]*v+h[2])/(h[6]*u+h[7]*v+1),(h[3]*u+h[4]*v+h[5])/(h[6]*u+h[7]*v+1))
def tracks():
    """per shot, per file frame: eye middle + chin in output pixels -> (x,y,size,angle)"""
    T={}
    def g(e,c): e=np.array([e[0]*OW,e[1]*OH]); c=np.array([c[0]*OW,c[1]*OH]); d=c-e; return (*(e+d*.45),float(np.hypot(*d)),math.atan2(d[0],d[1]))
    for n in('mopen','mend'): T[n]=[g(e,c) for e,c in J(n+'.face.json')]
    for n in('nose','even'):
        L=J(n+'.json'); fx=(lambda x:1-x) if n=='even' else (lambda x:x); T[n]=[g((fx((a[0]+b[0])/2),1-(a[1]+b[1])/2),(fx(c[0]),1-c[1])) for a,b,c in zip(L['eyeL'],L['eyeR'],L['chin'])]
    L=J('plate.json'); pt=lambda i:(((L['eyeL'][i][0]+L['eyeR'][i][0])/2,(L['eyeL'][i][1]+L['eyeR'][i][1])/2),tuple(L['chin'][i]))
    r=[]
    for i,q in enumerate(J('pz.quad.json')): h=homo(q); e,c=pt(min(i,len(L['chin'])-1)); r.append(g(h(*e),h(*c)))
    T['pz']=r; r=[]
    for i,q in enumerate(J('pf.quad.json')):
        h=homo(q); e,c=pt(len(L['chin'])-8); fl=(i-OFF)/30>.67; f=lambda p:(1-p[0] if fl else p[0],1-((1-p[1])*2340-10)/2340); r.append(g(h(*f(e)),h(*f(c))))
    T['pf']=r; return T
def lines(im,f):
    t=f/30
    if t<.9: return im
    if 1:
        P={q:((1-v[min(f+OFF,len(v)-1)][0])*1080,(1-v[min(f+OFF,len(v)-1)][1])*1920) for q,v in LMK.items()}; ex=(P['eyeL'][0]+P['eyeR'][0])/2; ey=(P['eyeL'][1]+P['eyeR'][1])/2
        a=ease(t,1.0,1.42); b=ease(t,1.18,1.5); c=ease(t,1.28,1.58); ok=ease(t,1.62,1.85); fade=1-ease(t,1.98,2.2)
        def fn(d,K):
            A=int(255*fade); y0=ey-330; y1=P['chin'][1]+40; X=lambda y: ex+(P['chin'][0]-ex)*(y-ey)/max(1,P['chin'][1]-ey); col=(*[int(255*(1-ok)+q*ok) for q in YE],A)
            if a>0: ye=y0+(y1-y0)*a; d.line((X(y0)*K,y0*K,X(ye)*K,ye*K),fill=(*YE,A),width=int(6*K))
            for (l,r,u,ext) in((P['eyeL'],P['eyeR'],b,62),(P['mouL'],P['mouR'],c,10)):
                if u<=0: continue
                mx,my=(l[0]+r[0])/2,(l[1]+r[1])/2
                for q in(l,r):
                    dx,dy=q[0]-mx,q[1]-my; L_=math.hypot(dx,dy) or 1; e=(q[0]+dx/L_*ext,q[1]+dy/L_*ext); z=(mx+(e[0]-mx)*u,my+(e[1]-my)*u); d.line((mx*K,my*K,z[0]*K,z[1]*K),fill=col,width=int(5*K)); R=13*u*K; d.ellipse((z[0]*K-R,z[1]*K-R,z[0]*K+R,z[1]*K+R),fill=col)
        layer(im,fn)
    return im
def smooth(u): u=min(1,max(0,u)); return u*u*u*(u*(6*u-15)+10)
def feather():
    y,x=np.mgrid[0:OH,0:OW]; e=np.minimum(np.minimum(x,OW-1-x)/(.16*OW),np.minimum(y,OH-1-y)/(.10*OH)); e=np.clip(e,0,1); return Image.fromarray((255*e*e*(3-2*e)).astype(np.uint8))
def warp(im,a,b,fill=None):
    """move face a -> face b (similarity)"""
    s=b[2]/a[2]; r=b[3]-a[3]; co,si=math.cos(r)/s,math.sin(r)/s      # inverse map
    p=(im.width-OW)//2; q_=(im.height-OH)//2; M=(co,-si,a[0]-co*b[0]+si*b[1]+p,si,co,a[1]-si*b[0]-co*b[1]+q_); return im.transform((OW,OH),Image.AFFINE,M,Image.BICUBIC)
def padr(im):
    """mirror the picture outwards so a shrinking frame never shows a black edge"""
    return Image.fromarray(np.pad(np.asarray(im),((OH//3,OH//3),(OW//2-2,OW//2-2),(0,0)),'reflect'))
def join(A,B,ga,gb,u0,u1,M=9):
    """one camera move from face A to face B; A/B cross over in the middle"""
    big_is_b=gb[2]>ga[2]; acc=np.zeros((OH,OW,3),np.float32); F=FE; A,B=padr(A),padr(B)
    for j in range(M):
        u=u0+(u1-u0)*(j+.5)/M; g=smooth(u); ls=math.log(ga[2])*(1-g)+math.log(gb[2])*g; s=math.exp(ls); q=(s-ga[2])/(gb[2]-ga[2]) if abs(math.log(gb[2]/ga[2]))>.15 else g
        t=(ga[0]*(1-q)+gb[0]*q,ga[1]*(1-q)+gb[1]*q,s,ga[3]*(1-g)+gb[3]*g); wb=smooth((u-.30)/.40)
        big,sm,gB,gS,w=(B,A,gb,ga,wb) if big_is_b else (A,B,ga,gb,1-wb)
        S=np.asarray(warp(sm,gS,t),np.float32); 
        if w>0:
            G=np.asarray(warp(big,gB,t),np.float32); shr=t[2]/gB[2]; m=np.asarray(warp(F,gB,t),np.float32)[...,None]/255 if shr<.995 else 1; soft=min(1,(1-shr)/.12) if shr<1 else 0; m=m*soft+(1-soft) if shr<.995 else 1
            S=S*(1-w*m)+G*(w*m)
        acc+=S
    return Image.fromarray(np.clip(acc/M+.5,0,255).astype(np.uint8))
def grade(im):
    a=np.asarray(im,np.float32)/255; q=im.resize((OW//4,OH//4),Image.BOX); h=np.asarray(q,np.float32)/255; h=np.clip((h.max(2,keepdims=True)-.72)/.28,0,1)*h
    b=Image.fromarray((h*255).astype(np.uint8)); g=(np.asarray(b.filter(ImageFilter.GaussianBlur(5*k+1)).resize((OW,OH),Image.BILINEAR),np.float32)*.5+np.asarray(b.filter(ImageFilter.GaussianBlur(26*k+1)).resize((OW,OH),Image.BILINEAR),np.float32)*.8)/255*np.array([1,.84,.60]); 
    a=1-(1-a)*(1-.17*g); return Image.fromarray((np.clip(a*VIG,0,1)*255+.5).astype(np.uint8))
WM=os.environ.get('WM','')      # watermark for a client preview
def wmask():
    L=Image.new('L',(OW*2,OH*2),0); d=ImageDraw.Draw(L); F=ft(46,'Bold')
    for r,y in enumerate(range(0,OH*2,int(620*k))):
        for x in range(-int(490*k)*(r%2),OW*2,int(980*k)): d.text((x,y),WM,font=F,fill=46)
    L=L.rotate(24,Image.BICUBIC); return L.crop((OW//2,OH//2,OW//2+OW,OH//2+OH))
def shot_at(i): return next(q for q in SH if q[1]<=i<q[2] or (q is SH[-1] and i>=q[1]))
def get(s,f):
    n=len(RAW[s]); im=Image.fromarray(np.array(RAW[s][min(max(f+OFF,0),n-1)])); 
    if s=='even': im=lines(im.transpose(Image.FLIP_LEFT_RIGHT),f)
    return im
def frame(i):
    s,a,b=shot_at(i); c=min((q[1] for q in SH[1:]),key=lambda c:abs(i+.5-c))
    if abs(i+.5-c)<HW:
        k_=next(n for n,q in enumerate(SH) if q[1]==c); A,B=SH[k_-1],SH[k_]; fa,fb=i-A[1],i-B[1]; cl=lambda T,f:T[min(max(f+OFF,0),len(T)-1)]; u0=(i-(c-HW))/(2*HW)
        im=join(get(A[0],fa),get(B[0],fb),cl(TR[A[0]],fa),cl(TR[B[0]],fb),max(0,u0),min(1,u0+.55/(2*HW)))
    else: im=get(s,i-a)
    im=grade(im); overlay(im,s,i-a); caption(im,i/30,s)
    if WM: im.paste((255,255,255),(0,0),WMK)
    return im.tobytes()
def audio():
    sr=48000; n=int(15.1*sr); v=np.fromfile('/tmp/work/vo48.f32',np.float32); mix=np.zeros(n); mix[:min(n,len(v))]+=v[:n]
    S='/mnt/project-files/app/vendor/sfx/'
    for t,name,g in json.load(open('/tmp/work/sfx.json')):
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+name,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); x=x/max(1e-6,abs(x).max())*g; st=np.argmax(abs(x)>.05*g); x=x[max(0,st-240):][:int(1.0*sr)].copy(); x[-2400:]*=np.linspace(1,0,min(2400,len(x)))[-2400:]; a=int(t*sr); mix[a:a+len(x)]+=x[:max(0,n-a)]
    if os.path.exists('/tmp/work/bed.f32'): b=np.fromfile('/tmp/work/bed.f32',np.float32)[:n]; mix[:len(b)]+=b
    np.clip(mix,-1,1).astype(np.float32).tofile('/tmp/work/mix.f32')

def load(s):
    p=f'/tmp/work/raw_{s}_{OW}.rgb'; subprocess.run(['ffmpeg','-v','error','-y','-i',f'{IN}{s}_{SFX_}.mp4','-vf',f'scale={OW}:{OH}:flags=lanczos:in_color_matrix=bt601','-f','rawvideo','-pix_fmt','rgb24',p],check=True); return np.memmap(p,np.uint8,'r').reshape(-1,OH,OW,3)
if __name__=='__main__':
    from multiprocessing import Pool; from concurrent.futures import ThreadPoolExecutor
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/work/vo.wav','-ac','1','-ar','48000','-f','f32le','/tmp/work/vo48.f32']); audio(); TR=tracks(); FE=feather(); WMK=wmask()
    y,x=np.mgrid[0:OH,0:OW]; VIG=(1-.16*np.clip(np.hypot((x/OW-.5)*1.0,(y/OH-.5)*1.15)-.28,0,1)**1.4*2.2)[...,None].astype(np.float32)
    with ThreadPoolExecutor(6) as ex: RAW=dict(zip([q[0] for q in SH],ex.map(load,[q[0] for q in SH])))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-','-f','f32le','-ar','48000','-ac','1','-i','/tmp/work/mix.f32','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','18'),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-af','alimiter=limit=0.89','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame,range(453),chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait()
