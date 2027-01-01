"""Mirror voice samples: the voice on the last 10 s of the teaser. Times = teaser seconds (drop at 18.20 = song 35.13). python3 mk_samples.py"""
import subprocess, os, numpy as np, wave
H=os.path.dirname(os.path.abspath(__file__)); SR=44100; P=60/118.69; DROP=18.20; S0=35.13-DROP; A,B=8.6,21.2
def rd(f,ch=2):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,ch).copy()
song=rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3')
b=lambda n:DROP+n*P
rng=np.random.default_rng(3)
def drum(g):
    n=int(1.1*SR); t=np.arange(n)/SR; f=52+70*np.exp(-t*28); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5); x+=.5*np.sin(2*np.pi*np.cumsum(f*1.62)/SR)*np.exp(-t*11); nz=np.cumsum(rng.normal(size=n))*.02; nz-=np.convolve(nz,np.ones(200)/200,'same'); x+=1.5*nz*np.exp(-t*30); return np.tanh(1.6*x)*g
# (from, to in the take): lied / wasted / said+different
CUT=dict(a_villain=[(.12,1.66),(2.12,3.89),(4.25,7.52)],b_rugged=[(.0,1.30),(1.88,3.29),(3.43,6.15)],c_demon=None)
def room(x):   # voice comes out of a tiled bathroom: short bright echoes, and a second layer one fifth lower under it
    y=x.copy()
    for d,g in((.021,.28),(.037,.22),(.061,.17),(.093,.12),(.14,.08),(.21,.05)): k=int(d*SR); y[k:]+=g*x[:-k]
    return y
def low(x):
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','rubberband=pitch=0.72','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True); q=np.frombuffer(p.stdout,np.float32); q=np.pad(q,(0,max(0,len(x)-len(q))))[:len(x)] if len(q) else 0*x; return q
import sys
for n,cs in CUT.items():
    if cs is None: cs=[tuple(map(float,q.split('-'))) for q in sys.argv[1].split(',')]
    v=rd(H+'/raw/'+n+'.mp3',1)[:,0]; out=np.zeros(int((B+1)*SR)); parts=[]
    for s,e in cs: q=v[int(s*SR):int(e*SR)].copy(); f=int(.012*SR); q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); parts.append(q)
    L=[len(q)/SR for q in parts]; e3=b(-4)-.05; s3=e3-L[2]; s2=s3-.18-L[1]; s1=s2-.35-L[0]; print(n,'lines start %.2f %.2f %.2f, last word ends %.2f'%(s1,s2,s3,e3),'total %.2f'%(e3-s1))
    for q,s,g in zip(parts,(s1,s2,s3),(.85,1.,1.15)):
        q=q*g/np.sqrt((q[abs(q)>.02]**2).mean())*.17; i=int(s*SR); out[i:i+len(q)]+=q
    r=room(out); vv=r+.35*low(r)*(n!='c_demon')
    i0=int(S0*SR); m=song[i0:i0+len(out)].copy()*.42; env=np.ones(len(out)); env[int(s1*SR):int(e3*SR)]=.5; w=int(.08*SR); env=np.convolve(env,np.ones(w)/w,'same'); m*=env[:len(m),None]; m[int(DROP*SR):]*=1.25
    d=np.zeros(len(out))
    for k,g in((-3,.5),(-2,.6),(-1,.72)): q=drum(g); i=int(b(k)*SR); d[i:i+len(q)]+=q[:len(d)-i]
    x=(m+(vv+d)[:len(m),None])[int(A*SR):int(B*SR)]; f=int(.4*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; x[:f]*=np.linspace(0,1,f)[:,None]; x=np.tanh(x*1.1)*.9
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','192k',H+'/voice_'+n+'.mp3'],input=x.astype(np.float32).tobytes(),check=True); print('  peak %.2f'%abs(x).max(), 'voice rms/music rms %.1f dB'%(20*np.log10(np.sqrt((vv[int(s1*SR):int(e3*SR)]**2).mean())/np.sqrt((m[int(s1*SR):int(e3*SR)]**2).mean()))))
    # version for picking the voice: no song at all (Anisagi is choosing the song), only the voice, then 3-2-1 on drums
    y=(vv+d)[int((s1-.25)*SR):int((DROP+.3)*SR)]; y=np.tanh(y*1.7)*.9; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k',H+'/mirror_voice_'+{'a':'1_dark','b':'2_rough','c':'3_monster'}[n[0]]+'.mp3'],input=y.astype(np.float32).tobytes(),check=True); print('  solo %.1f s peak %.2f'%(len(y)/SR,abs(y).max()))
