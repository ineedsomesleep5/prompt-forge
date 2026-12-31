import numpy as np
from table import *
d=cdir('burst'); z=np.load(d/'burst.npz'); t=z['t']; T=load(); P=np.load(d/'burst_p.npy',mmap_mode='r'); Q=np.load(d/'burst_q.npy',mmap_mode='r'); i0=int(np.searchsorted(t,fc.T_HIT+.30)); TL=t[i0]
seen={}
for i in range(i0,len(t)-2):
    h=t[i+1]-t[i]; v=(np.asarray(P[i+1],float)-P[i])/h; w=(np.asarray(P[i+2],float)-P[i+1])/(t[i+2]-t[i+1]); s=np.linalg.norm(v,axis=1); j=np.linalg.norm(w-v,axis=1); vis=z['toff']>t[i+1]; dq=2*np.arccos(np.clip(abs((np.asarray(Q[i],float)*Q[i+1]).sum(1)),0,1))
    bad=np.flatnonzero(vis&((s>16)|((T['strand']<0)&((j>9)|(dq>.6)))|((T['strand']>=0)&(j>22))))
    for r in bad: seen.setdefault(int(r),[]).append((round(float(t[i]-fc.T_HIT),3),round(float(s[r]),1),round(float(j[r]),1),round(float(dq[r]),2)))
import collections; print(len(seen),collections.Counter(T['name'][r] for r in seen)); 
for r in sorted(seen,key=lambda r:-max(max(a[1],a[2]) for a in seen[r]))[:14]: print(r,T['name'][r],'strand',T['strand'][r]>=0,len(seen[r]),seen[r][:3])
