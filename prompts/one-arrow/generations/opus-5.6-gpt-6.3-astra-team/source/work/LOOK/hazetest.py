"""python work/LOOK/hazetest.py out.png exr:frame ... : live haze | work/LOOK/haze_new.py | difference x4 ; prints steps that the picture itself does not have"""
import sys; sys.path.insert(0,"post"); import grade, haze, cv2, numpy as np, importlib.util, time
sp=importlib.util.spec_from_file_location("haze_new","work/LOOK/haze_new.py"); new=importlib.util.module_from_spec(sp); sys.modules["haze_new"]=new; sp.loader.exec_module(new); new.ROOT=haze.ROOT; old=haze.add; R=[]
def steps(i,n):      # edges the haze adds: gradient of (with - without) where the picture without haze is smooth
    d=(i.astype(np.float32)-n).mean(-1); g=lambda x: cv2.dilate(x,np.ones((3,3)))-cv2.erode(x,np.ones((3,3))); q=g(cv2.GaussianBlur(n.astype(np.float32).mean(-1),(0,0),1)); return int(((g(d)>7)&(cv2.dilate(q,np.ones((7,7)))<9)).sum())
for t in sys.argv[2:]:
    p,f=t.rsplit(":",1); f=int(f); a,m=grade.read(p); n=grade.grade(a.copy(),m,f,{"grain":0,"haze":0}); r=[]
    for fn in (old,new.add): grade.haze.add=fn; grade.calm=__import__('kernels').calm if fn is old else (lambda m,a,k: m); t0=time.time(); r.append(grade.grade(a.copy(),m,f,{"grain":0})); dt=time.time()-t0
    print(p,"false steps px: live",steps(r[0],n),"new",steps(r[1],n),f"{dt:.2f}s",flush=True); R.append(np.hstack([r[0],r[1],np.clip((r[1].astype(np.float32)-r[0])*4+128,0,255).astype(np.uint8)]))
w=max(x.shape[1] for x in R); o=np.vstack([cv2.resize(x,(1920,1920*x.shape[0]//x.shape[1]),interpolation=cv2.INTER_AREA) for x in R]); cv2.imwrite(sys.argv[1],o)
