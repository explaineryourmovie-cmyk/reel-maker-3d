import json,sys,math
D=json.load(open(sys.argv[1])); lim=float(sys.argv[2]) if len(sys.argv)>2 else .12
f0=lambda q: int(round(q['t']*30)); d_=math.dist
PR=[('nh','fh'),('ne','fe'),('nf','ff'),('nk','fk'),('nt','ft'),('ns','fs')]
def norm(D):   # follow each limb through a change of names
    last={}; 
    for q in D:
        for k,J in q['figs'].items():
            key=(q['set'],k); p=last.get(key)
            for a,b in PR:
                if a in J and b in J and p and a in p:
                    if d_(J[a],p[b])+d_(J[b],p[a]) < d_(J[a],p[a])+d_(J[b],p[b])-1e-6: J[a],J[b]=J[b],J[a]
            last[key]={**J}
norm(D); n=0
for i in range(2,len(D)-1):
    a,b,c,d=D[i-2],D[i-1],D[i],D[i+1]
    if not a['set']==b['set']==c['set']==d['set']: continue
    for k in c['figs']:
        for j in ('head','neck','hip','nh','fh','ne','fe','nf','ff','nk','fk','ns','fs'):
            try: P=[q['figs'][k][j] for q in (a,b,c,d)]
            except KeyError: continue
            v=[d_(P[x],P[x+1]) for x in range(3)]
            if v[1]>lim and v[1]>1.9*max(v[0],v[2],.03): print(f0(c),c['set'],k,j,*[round(x,3) for x in v]); n+=1
print(n,'spikes after following the limbs')
