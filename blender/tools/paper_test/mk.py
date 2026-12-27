import sys,random
from sheets import S
names,seeds,tag=sys.argv[1].split(','),int(sys.argv[2]),sys.argv[3]
for r in range(seeds):
    n=names[:];random.Random(tag+str(r)).shuffle(n)
    open(f'{tag}_{r}.txt','w').write('\n\n'.join(f'===== REEL {chr(65+i)} =====\n{S[k]}' for i,k in enumerate(n)))
    print(tag,r,{chr(65+i):k for i,k in enumerate(n)})
