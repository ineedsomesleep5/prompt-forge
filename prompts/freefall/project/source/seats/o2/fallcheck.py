"""staged fall: jerks near the lens, brass near the drop that falls along, start of the snap"""
import numpy as np
from table import *
d=cdir('fall'); b=np.load(d/'fall.npz'); t=b['t']; P=np.load(d/'fall_p.npy',mmap_mode='r'); T=load(d); print(d.name); Z=np.load(ROOT/'seats/o1/camera.npz'); fr=Z['frame']; tc=fc.phys(fr); C=Z['pos']-np.stack([0*tc,0*tc,12-fc.drop(np.minimum(tc,fc.T_HIT))],1); F_=lambda x: float(np.interp(x,tc[fr<=447],fr[fr<=447])); R=T['half'].max(1)
A=np.load(ROOT/'seats/o2/approved_081704/fall_081542/fall_p.npy',mmap_mode='r'); print('end equal to the approved fall:', np.array_equal(P[-1],A[-1]), 'max', float(np.abs(P[-1]-A[-1]).max()))
bad={}
for i in range(1,len(t)-1):
    if t[i]<-.05 or t[i]>1.5: continue
    h0,h1=t[i]-t[i-1],t[i+1]-t[i]; j=np.linalg.norm((np.asarray(P[i+1],float)-P[i])/h1-(np.asarray(P[i],float)-P[i-1])/h0,axis=1); c=np.array([np.interp(t[i],tc,C[:,k]) for k in range(3)]); dd=np.linalg.norm(P[i]-c,axis=1); q=np.flatnonzero(j*min(h1,.004)/np.maximum(dd,.05)>.012)      # a step of more than 1 % of the distance
    for k in q: bad.setdefault(int(k),[]).append((round(F_(t[i]),1),round(float(j[k]),1),round(float(dd[k]),2)))
print(len(bad),'pieces with a visible jerk'); [print('  ',k,T['name'][k],v[:4]) for k,v in sorted(bad.items(),key=lambda a:-max(x[1]/x[2] for x in a[1]))[:14]]
M=np.flatnonzero(T['strand']<0)
for row in (30321,):
    out=[]
    for f in range(212,300,4): k=int(np.searchsorted(t,fc.phys(f))); dm=np.linalg.norm(P[k,M]-P[k,row],axis=1)-R[M]; ds=np.linalg.norm(P[k]-P[k,row],axis=1); ds[max(row-12,0):row+12]=9; j=int(dm.argmin()); out.append((f,round(float(dm[j]),3),str(T['name'][M[j]]),round(float(ds.min()),3)))
    print(row,out)
