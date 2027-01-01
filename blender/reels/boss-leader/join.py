"""clips in out/ at their picture numbers -> one silent film. Last sound step: -af "volume=-1.5dB,aresample=192000,alimiter=limit=0.80:level=false:attack=2:release=60,volume=-2.7dB,aresample=48000" (measured: -12.3 LUFS, true peak +0.4 dB after AAC; lower the last volume by 1.5 dB more for a peak under -1)"""
import subprocess, os, sys
O='/home/user/reel-maker-3d/blender/reels/boss-leader/out/'
F=[(n+'.mp4',a,b) for n,a,b in (('main_a',0,84),('fix_walk',85,212),('main_b',213,244),('fix_sky1',245,389),('fix_run',390,454),('fix_run2',390,421),('main_c',455,661),('fix_rise',662,871),('fix_scream',792,871),('fix_sky2',872,1001),('main_d',1002,1098),('fix_end2',1099,1309))]
use={}
for n,a,b in F:
    p=O+n
    if not os.path.exists(p): print('MISSING',n); continue
    k=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(',')); print(n,k,b-a+1); assert k==b-a+1
    for i in range(a,b+1): use[i]=(p,i-a)
use[422]=(O+'fix_422.mp4',0)
assert all(i in use for i in range(1310)), 'pictures missing'
seg=[]; 
for i in range(1310):
    p,k=use[i]
    if seg and seg[-1][0]==p and seg[-1][2]==k-1: seg[-1][2]=k
    else: seg.append([p,k,k])
P=sorted({s[0] for s in seg}); cmd=['ffmpeg','-nostdin','-v','error','-y']
for p in P: cmd+=['-framerate','30','-start_number','792','-i','/tmp/w/sc/f%05d.png'] if p=='SC' else ['-i',p]
fc=''.join('[%d:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[s%d];'%(P.index(p),a,b+1,i) for i,(p,a,b) in enumerate(seg))+''.join('[s%d]'%i for i in range(len(seg)))+'concat=n=%d:v=1[v]'%len(seg)
print(seg); subprocess.run(cmd+['-filter_complex',fc,'-map','[v]','-r','30','-c:v','libx264','-preset','fast','-crf','12',sys.argv[1]],check=True)
