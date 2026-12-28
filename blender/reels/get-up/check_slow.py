"""python check_slow.py   the slow punch without drawing it (10 s): camera jumps between two pictures, joints that leap, feet under the floor. The line at 151 is only the kit renaming near and far arm, nothing moves."""
import os, sys; sys.argv = ['x']; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../tools')]
import open9 as o; from open9 import *
S_=setup(54,96,1,1); O=o.Open9(coll('k')); prev=None; P=None
for t in range(54,172):
    J=O.at(t); O.J=J; c=O.cam(t); v=[V(c[0]),V(c[1]),c[2],c[3]]
    out=[]
    if prev:
        a=[(v[0]-prev[0]).length,(v[1]-prev[1]).length,abs(v[2]-prev[2]),abs(v[3]-prev[3])]
        if a[0]>.06 or a[1]>.075 or a[2]>.9 or a[3]>.5: out.append('CAM '+' '.join('%.3f'%x for x in a))
        for w,(X,Y) in enumerate(zip(J,P)):
            for k in X:
                if hasattr(X[k],'__len__') and len(X[k])==3 and (V(X[k])-V(Y[k])).length>.13: out.append('%d %s %.2f'%(w,k,(V(X[k])-V(Y[k])).length))
        hs=[(k,round(V(J[0][k]).z-RH,2)) for k in J[0] if hasattr(J[0][k],'__len__') and len(J[0][k])==3 and V(J[0][k]).z<RH-.03]
        if hs: out.append('FLOOR %s'%hs)
    if out: print(t,'; '.join(out))
    prev=v; P=[{k:tuple(x[k]) for k in x if hasattr(x[k],'__len__') and len(x[k])==3} for x in J]
