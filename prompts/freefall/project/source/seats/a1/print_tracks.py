"""Identify a few long floor contacts worth representing as scored varnish."""
from pathlib import Path
import numpy as np,sys
folder=Path(__file__).resolve().parent
sys.path[:0]=[str(folder.parent/'o2'),str(folder.parents[1]/'common')]
import freefall_common as fc
import motion
f=np.arange(612,649)
P=[];alive=[]
for i in f:
    p,q,s,w=motion.shards(fc.phys(i))
    P.append(p)
    alive.append(s>.01)
P=np.array(P);alive=np.array(alive)
low=((P[:,:,2]>-.004)&(P[:,:,2]<.024)&alive)
ok=low[:-1]&low[1:]
V=np.diff(P[:,:,:2],axis=0)
speed=np.linalg.norm(V,axis=2)
pick=ok&(speed>.067)&(speed<.51)
pool=[]
for row,idx in np.column_stack(np.nonzero(pick)):
    if row>0 and pick[row-1,idx]:continue
    r=row+1
    while r+1<len(f) and pick[r,idx] and r-row<5:r+=1
    a,b=P[[row,r],idx,:2]
    if a[1]>2.4 or b[1]<-9 or abs(b[0])>5.57 or b[1]>a[1]+.04: continue
    d=np.linalg.norm(b-a)
    if d<.16:continue
    pool.append((float(d*w[idx]),int(f[row]),int(f[r]),int(idx),*map(float,(*a,*b))))
seen=[]
for v in sorted(pool,reverse=True):
    score,fa,fb,idx,x,y,X,Y=v
    if not all(np.hypot(x-a,y-b)>1.15 for a,b in seen):continue
    if len(seen)>19:break
    print('    (%d,%d,%+.3f,%+.3f,%+.3f,%+.3f),  # shard %d'%(fa,fb,x,y,X,Y,idx))
    seen.append((x,y))
print('hero')
for i in range(648,685,3):
    p,q,s=motion.state(fc.phys(i))
    print(i,p[motion.T['hero']][:3])

