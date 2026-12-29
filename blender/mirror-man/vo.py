import subprocess,numpy as np,json
A='/mnt/project-files/reels/looksguruu/audio/'
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'vo_take1.mp3','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); sr=48000
h=480; db=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(h)/h,'same')[::h])+1e-9); q=db<-38
W=[(w,a,b) for w,a,b in [l.split('|') for l in """Two|.085|.165
signs|.325|.645
you're|.685|.885
better|1.005|1.125
looking|1.205|1.365
than|1.445|1.525
you|1.605|1.685
think.|1.765|2.285
One:|2.565|3.005
you|3.205|3.285
still|3.445|3.605
look|3.685|3.765
good|3.845|3.925
with|4.005|4.085
the|4.165|4.245
face|4.365|4.485
zoom|4.605|4.725
filter.|4.81|5.09
Your|5.552|5.605
selfie|5.685|6.005
camera|6.125|6.245
makes|6.325|6.485
your|6.565|6.645
nose|6.685|6.885
look|6.965|7.045
bigger,|7.085|7.405
so|7.445|7.685
this|7.725|7.765
is|7.845|7.925
closer|8.005|8.325
to|8.365|8.405
the|8.485|8.565
real|8.685|8.805
you.|8.885|9.525
Two:|9.805|10.125
flip|10.165|10.325
your|10.405|10.485
selfie.|10.605|11.245
Still|11.285|11.445
looks|11.525|11.605
good?|11.685|12.218
Your|12.272|12.325
face|12.405|12.485
is|12.565|12.725
balanced.|12.965|13.525
Got|13.765|14.005
both?|14.085|14.725
You've|14.765|14.885
been|14.965|15.125
underrating|15.205|15.685
yourself.|15.765|16.405""".split('\n')]]
runs=[];s=None
for i,v in enumerate(list(q)+[False]):
    if v and s is None: s=i
    if not v and s is not None:
        if i-s>=9: runs.append((s*.01,i*.01))
        s=None
print('silences',[(round(a,2),round(b,2)) for a,b in runs])
KEEP=.13; out=[];pos=0;cuts=[]; f=int(.006*sr)
for a,b in runs:
    k=0 if a<.02 else (.27 if b-a>.3 else KEEP)
    if b-a<=k+.02: continue
    if b>=len(x)/sr-.05: out.append(x[pos:int((a+.12)*sr)]); cuts.append((a+.12,b)); pos=len(x); break
    c0,c1=a+k/2,b-k/2; seg=x[pos:int(c0*sr)].copy()
    if len(seg)>f: seg[-f:]*=np.linspace(1,0,f)
    out.append(seg); pos=int(c1*sr); x=x.copy(); x[pos:pos+f]*=np.linspace(0,1,f); cuts.append((c0,c1))
out.append(x[pos:]); y=np.concatenate(out)
def m(t): return max(0,t-sum(min(t,b)-a for a,b in cuts if t>a))
w2=[(w,round(m(float(a)),3),round(m(float(b)),3)) for w,a,b in W]; print(len(x)/sr,'->',len(y)/sr); print(w2)
json.dump(w2,open('words.json','w')); y.astype(np.float32).tofile('vo.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','vo.f32','-af','highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=7','-ar','48000','vo.wav'])
