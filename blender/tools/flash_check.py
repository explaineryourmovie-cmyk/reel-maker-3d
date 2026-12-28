# one-frame flashes: frame differs from both neighbours much more than the neighbours differ from each other
import sys,glob,re; import numpy as np; from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
def L(p): return np.asarray(Image.open(p).convert('RGB').resize((68,120),Image.BOX)).astype(np.float32)
if __name__=='__main__':
    for s in sys.argv[2:]:
        F=sorted(glob.glob(f'{sys.argv[1]}/{s}_*.png')); 
        with P(3) as x: A=list(x.map(L,F,chunksize=8))
        for i in range(1,len(F)-1):
            d=lambda a,b: np.abs(a-b).mean((0,1,2)); m=(A[i-1]+A[i+1])/2; e=d(A[i],m); n=d(A[i-1],A[i+1]); 
            if e>1.2 and e>.75*n: print(F[i][-12:-4],round(float(e),1),round(float(n),1))
