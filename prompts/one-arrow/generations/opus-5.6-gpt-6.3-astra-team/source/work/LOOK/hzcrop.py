import sys; sys.path[:0]=["post","work/LOOK"]; import numpy as np,cv2,grade,importlib.util as iu; from lg import load
sp=iu.spec_from_file_location("haze_new","work/LOOK/haze_new.py"); hn=iu.module_from_spec(sp); sp.loader.exec_module(hn); hn.ROOT=grade.haze.ROOT; ho=grade.haze; T=[]
for f,x,y in ((271,430,220),(277,430,220),(283,430,220),(340,600,330)):
    G,m=load(f'render/preview/v2f/F_{f:04d}.exr'); r=[]
    for h in (ho,hn): grade.haze=h; r.append(cv2.resize(grade.grade(np.ascontiguousarray(G[""]),m,f,{})[y:y+200,x:x+340],None,fx=2.8,fy=2.8,interpolation=cv2.INTER_CUBIC))
    T.append(np.hstack([cv2.putText(q,str(f),(8,22),0,.6,(255,255,255),1) for q in r]))
cv2.imwrite('tmp/LOOK/hzcrop.png',np.vstack(T))
