import numpy as np
from table import *
T=load(); M=np.load(cdir('metal')/'metal.npz'); t=M['t']-fc.T_HIT; P=M['p']; F=T['fixed']; nm=T['name'][F]; import metal
for x in (.1,.2,.26,.3,.35,.5,.8,1.1,1.5,2,2.5,3,3.5,4.4):
    i=min(int(np.searchsorted(t,x)),len(t)-3); v=np.diff(P[i-1:i+3].astype(float),axis=0)/np.diff(t[i-1:i+3])[:,None,None]; jit=np.linalg.norm(v[2]-v[1],axis=1)/(t[i+2]-t[i+1]); s=np.linalg.norm(v[1],axis=1); print(x,'speed 50/95/max',np.percentile(s,[50,95,100]).round(3),nm[int(s.argmax())],'accel/g 50/95',(np.percentile(jit,[50,95])/9.81).round(1),'lean',np.interp(x,metal._t,metal.LEAN).round(3))
