# install mpfb as extension zip into bpy; convert npz->obj for all mhclo
import numpy as np,glob,os
D='/tmp/mhd/d/usr/share/makehuman/data/'
for f in glob.glob(D+'**/*.npz',recursive=True):
    if 'targets' in f or '3dobjs' in f: continue
    z=np.load(f,allow_pickle=True)
    if 'coord' not in z.files: continue
    with open(f[:-3]+'obj','w') as o:
        for v in z['coord']: o.write('v %f %f %f\n'%tuple(v))
        for v in z['texco']: o.write('vt %f %f\n'%tuple(v))
        nf=z['nfaces'] if False else None
        for fv,fu in zip(z['fvert'],z['fuvs']):
            idx=list(range(4))
            if len(fv)==4 and fv[3]==fv[0]: idx=[0,1,2]
            o.write('f '+' '.join('%d/%d'%(fv[i]+1,fu[i]+1) for i in idx)+'\n')
