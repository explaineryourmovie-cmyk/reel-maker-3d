import json,sys,math
D=json.load(open(sys.argv[1])); f0=lambda q:int(round(q['t']*30))
def ang(q):   # where the camera looks, degrees, plus zoom
    v=[b-a for a,b in zip(q['cam'],q['tgt'])]; return math.degrees(math.atan2(v[0],v[1])), math.degrees(math.atan2(v[2],math.hypot(v[0],v[1]))), q['lens']
rows=[]
for i in range(1,len(D)-1):
    a,b,c=D[i-1],D[i],D[i+1]
    if not a['set']==b['set']==c['set']: continue
    A,B,C=ang(a),ang(b),ang(c); j=math.hypot(A[0]-2*B[0]+C[0],A[1]-2*B[1]+C[1]); p=math.sqrt(sum((x-2*y+z)**2 for x,y,z in zip(a['cam'],b['cam'],c['cam'])))
    rows.append((b['set'],f0(b),j,p,(A[2]-2*B[2]+C[2])/B[2]))
S={}
for s,f,j,p,z in rows: S.setdefault(s,[]).append((j,p,abs(z),f))
for s,L in S.items():
    L.sort(reverse=True); print(s,'turn jerk deg/frame^2:',[(round(j,2),f) for j,p,z,f in L[:4]],'| move jerk m:',[(round(p,3),f) for j,p,z,f in sorted(L,key=lambda q:-q[1])[:3]])
