# usage: python3 cam_shake.py cam.json (from cam_smooth.cjs). Shake = camera pos residual from a 9-frame quadratic fit (cm); >0.5 cm = visible jitter.
import json,numpy as np,sys
C=np.array(json.load(open(sys.argv[1]))['C']); s=C[:,0]; P=C[:,1:4]
out=[]
for f in range(4,len(C)-4):
  if len(set(s[f-4:f+5]))>1: continue
  k=np.arange(f-4,f+5); rp=0
  for j in range(3):
    c=np.polyfit(k-f,P[k,j],2); rp+=(P[f,j]-np.polyval(c,0))**2
  out.append((f/30, np.sqrt(rp)*100))
o=np.array(out); bad=o[o[:,1]>0.5]; h={}
for t,_ in bad: h[int(t)]=h.get(int(t),0)+1
print('shake frames',len(bad),'max cm',o[:,1].max().round(2),'at',o[o[:,1].argmax(),0].round(2)); print(h)
