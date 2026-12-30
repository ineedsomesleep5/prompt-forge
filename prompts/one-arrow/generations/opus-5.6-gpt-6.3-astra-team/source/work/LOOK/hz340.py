import sys; sys.path[:0]=["post","work/LOOK"]; import numpy as np,cv2,grade,importlib.util as iu; from lg import load
sp=iu.spec_from_file_location("haze_new","work/LOOK/haze_new.py"); hn=iu.module_from_spec(sp); sp.loader.exec_module(hn); hn.ROOT=grade.haze.ROOT; ho=grade.haze
f=340; G,m=load(f'render/preview/v2f/F_{f:04d}.exr'); S={}
o0=hn.bound
def b(*a): r=o0(*a); S['m']=a[0]; S['mz']=a[1]; S['nm'],S['nz']=r; return r
hn.bound=b; Q=[]; q0=hn.air_of
def aq(*a,**k): r=q0(*a,**k); S['T']=r[...,0]; return r
hn.air_of=aq
c=lambda i:cv2.resize(i[330:530,600:940],None,fx=1.9,fy=1.9,interpolation=cv2.INTER_NEAREST); v=lambda q:cv2.cvtColor(np.uint8(np.clip(q,0,1)*255),cv2.COLOR_GRAY2BGR)
grade.haze=hn; new=grade.grade(np.ascontiguousarray(G['']),m,f,{}); raw=np.uint8(np.clip(G[''][...,::-1]*1.6,0,1)**.45*255)
cv2.imwrite('tmp/LOOK/hz340.png',np.vstack([np.hstack([c(raw),c(new),c(v(S['T']))]),np.hstack([c(v(S['m'])),c(v(S['nm'])),c(v(S['nz']))])]))
