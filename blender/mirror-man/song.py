# puts a song under the finished video without touching the pictures: song.py <song> <second of its drop> <second in the video> <in.mp4> <out.mp4>
import sys,json,subprocess,numpy as np
song,drop,at,vin,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
sr=48000; n=int(15.1*sr); t=np.arange(n)/sr
dec=lambda p,ch,*a:np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-i',p,'-ac',str(ch),'-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
v=np.zeros(n); q=np.fromfile('/tmp/work/vo48.f32',np.float32)[:n]; v[:len(q)]=q
m=dec(song,2,'-ss',f'{drop-at:.4f}','-t','15.1').reshape(-1,2)[:n].astype(float); m=np.pad(m,((0,n-len(m)),(0,0)))
ref=np.sqrt((m[int((at+.1)*sr):]**2).mean()); m/=ref                       # level of the heavy part = 1
def env(x,w): c=np.cumsum(np.pad(x**2,(w,0))); return np.sqrt((c[w:]-c[:-w])/w)
e=np.interp(t,t[::240],env(np.pad(v,(0,3600)),7200)[3600-3600:][:n][::240]); talk=np.clip((e/.10),0,1)
k=np.hanning(9600); k/=k.sum(); g=np.convolve(np.pad(talk[::48],100,mode='edge'),np.hanning(200)/np.hanning(200).sum(),'same')[100:-100]; talk=np.interp(t,t[::48],g)
F=np.fft.rfft(m,axis=0); f=np.fft.rfftfreq(n,1/sr); dip=1-.45*np.exp(-(np.log2(np.maximum(f,1)/2000)/1.1)**2); md=np.fft.irfft(F*dip[:,None],n,axis=0)
db=lambda x:10**(x/20)
GAP,UND=db(-21),db(-29)
mix=(m*(1-talk)[:,None]*GAP+md*talk[:,None]*UND)
pre=t<at; mix*=np.where(pre,db(3),1)[:,None]                                  # quiet build-up before the drop
mix[:1440]*=np.linspace(0,1,1440)[:,None]; mix[-24000:]*=(np.linspace(1,0,24000)**1.3)[:,None]
mus=mix.copy(); fx=np.zeros(n)
for a0,name,gg in json.load(open('/tmp/work/sfx.json')):
    x=dec('/mnt/project-files/app/vendor/sfx/'+name,1); x=x/abs(x).max()*gg; st=np.argmax(abs(x)>.05*gg); x=x[max(0,st-240):][:sr].copy(); w=min(2400,len(x)); x[-w:]*=np.linspace(1,0,w); a=int(a0*sr); fx[a:a+len(x)]+=x[:n-a]
tot=(mix+(v+fx)[:,None])
tot.astype(np.float32).tofile('/tmp/work/songmix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-i',vin,'-f','f32le','-ar','48000','-ac','2','-i','/tmp/work/songmix.f32','-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.80:level=false','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); mm=mus.mean(1)
print('voice minus music, per second:',[round(r(v[i*sr:(i+1)*sr])-r(mm[i*sr:(i+1)*sr])) for i in range(15)],'peak',abs(tot).max().round(2))
hop=480; d=np.array([r(mm[i:i+hop]) for i in range(int(2.0*sr),int(2.6*sr),hop)]); print('drop lands at',2.0+.01*int(np.argmax(np.diff(d))+1))
bp=(f>300)&(f<4000); B=lambda x:np.fft.irfft(np.fft.rfft(x)*bp,n); vb,mb=B(v),B(mm); hop=2400
P=lambda x:np.array([r(x[i:i+hop]) for i in range(0,n-hop,hop)]); a,b=P(vb),P(mb); on=a>-28
print('speech band, voice over music while talking: median',np.median((a-b)[on]).round(1),'worst 10%',np.percentile((a-b)[on],10).round(1),'| music in gaps vs voice level',(np.median(P(mm)[~on])-np.median(P(v)[on])).round(1))
