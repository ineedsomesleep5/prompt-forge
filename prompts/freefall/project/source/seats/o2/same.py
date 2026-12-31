"""is the approved burst still the same up to the end of the frozen shot? python same.py (needs the staged or current bake)"""
import numpy as np
from table import *
a=H/'approved_081704/burst_081704'; b=cdir('burst'); za,zb=np.load(a/'burst.npz'),np.load(b/'burst.npz'); t=za['t']; tb=zb['t']; T=load(); A,B=np.load(a/'burst_p.npy',mmap_mode='r'),np.load(b/'burst_p.npy',mmap_mode='r'); SA,SB=np.load(a/'shards_p.npy',mmap_mode='r'),np.load(b/'shards_p.npy',mmap_mode='r'); s=np.load(a/'shards.npz'); fin=np.array([ 'finial' in str(n) for n in s['names']])[s['kind']] if 'names' in s.files else np.zeros(SA.shape[1],bool); print(b.name, A.shape,B.shape,SA.shape,SB.shape)
for f in (450,470,496,520,545,570,590,605,611):
    i=int(np.searchsorted(t,fc.phys(f))); d=np.linalg.norm(A[i].astype(float)-B[i],axis=1); e=np.linalg.norm(SA[i].astype(float)-SB[i],axis=1); print(f,'whole pieces moved >1 mm:',int((d>.001).sum()),'max %.3f'%d.max(),'| broken pieces (without the ball) >1 mm:',int((e[~fin]>.001).sum()),'max %.3f'%e[~fin].max(),'| ball',round(float(e[fin].max()),2) if fin.any() else '')
print('hidden times equal',np.array_equal(za['toff'],zb['toff']))
