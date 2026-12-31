import numpy as np, collections, sys
from table import *
d=[p for p in sorted(CACHE.glob('burst_*')) if (p/'burst_p.npy').exists() and (p/'burst_p.npy').stat().st_size>150e6][-1]; z=np.load(d/'burst.npz'); t=z['t']; print(d.name,len(t),t[-1])
T=load(); P=np.load(d/'burst_p.npy',mmap_mode='r'); S=np.load(d/'shards_p.npy',mmap_mode='r'); s=np.load(d/'shards.npz')
for f in (625,640,650,660,670,680,690,700,715):
    ph=float(fc.phys(f)); i=min(int(np.searchsorted(t,ph))-1,len(t)-2); h=t[i+1]-t[i]; v=np.linalg.norm(P[i+1].astype(float)-P[i],axis=1)/h; w=np.linalg.norm(S[i+1].astype(float)-S[i],axis=1)/h
    m=(v>.03)&(z['toff']>90)&(T['strand']>=0); mm=(v>.03)&(T['strand']<0); q=(w>.03)&(s['ton']<90)
    print(f,round(ph-fc.T_HIT,2),'loose',m.sum(),'metal',mm.sum(),'shards',q.sum(),'h',round(h,4),'z of movers',np.percentile(P[i][m][:,2],[5,50,95]).round(3) if m.any() else '', 'speeds',np.percentile(v[m],[50,95]).round(2) if m.any() else '', collections.Counter(T['name'][m]).most_common(3))
