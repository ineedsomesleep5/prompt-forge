import os
os.environ['O2_STAGE']='1'
import numpy as np
from table import *
from scipy.ndimage import gaussian_filter1d
d=cdir('fall'); z=np.load(d/'fall.npz'); t=z['t']; P=np.load(d/'fall_p.npy',mmap_mode='r'); T=load(); L=T['loose']; i=np.flatnonzero((t>.36)&(t<.90)); A=np.asarray(P[i][:,L],float); tt=t[i]
dt=tt[1]-tt[0]; R=A-gaussian_filter1d(A,int(.06/dt),axis=0); a=np.linalg.norm(R,axis=2); print(d.name)
for f in (225,230,234,238,242,246,250,254,258,262,268): j=int(np.argmin(abs(tt-float(fc.phys(f))))); print(f,'shake mm p50/90/99',(np.percentile(a[max(j-6,0):j+7].max(0),[50,90,99])*1000).round(1))
