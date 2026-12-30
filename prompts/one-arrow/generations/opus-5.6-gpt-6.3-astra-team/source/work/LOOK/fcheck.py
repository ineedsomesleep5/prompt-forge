"""fcheck.py dir f0 f1 : numbers of every graded frame -> tmp/LOOK/fc_f0.npz : size, mean rgb, 16x9 luma, white %, black %, channel clip, grain sigma in smooth places, grain correlation with the next frame"""
import sys,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R={}
def one(f):
    p=f"{d}/{f:04d}.png"; i=cv2.imread(p,cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
    if i is None: return f,None
    s=257. if i.dtype==np.uint16 else 1.; x=i.astype(np.float32)/s; y=x@np.float32([.0722,.7152,.2126]); hp=y-cv2.GaussianBlur(y,(0,0),1.6); g=cv2.resize(np.abs(hp),(48,27),interpolation=cv2.INTER_AREA)
    q=np.argsort(g.ravel())[:130]; low=cv2.resize(y,(32,18),interpolation=cv2.INTER_AREA); pk=x[::1].max(-1)>=254.5
    return f,(x.shape[0],x.shape[1],s,*x.reshape(-1,3).mean(0),float(pk.mean()*100),float((x.min(-1)>=250).mean()*100),float((x.max(-1)<=3).mean()*100),float((x.max(-1)<=9).mean()*100),float(np.median(g.ravel()[q])*1.2533),float((x[...,2]+x[...,0]-2*x[...,1]>150).mean()*100)),low,hp[200:328:1,300:556].copy()
with ThreadPoolExecutor(5) as P:
    for r in P.map(one,range(a,b+1)):
        if r[1] is not None: R[r[0]]=r
f=np.array(sorted(R)); np.savez(f"tmp/LOOK/fc_{a}.npz",f=f,v=np.array([R[k][1] for k in f]),low=np.array([R[k][2] for k in f])); c=[float(np.corrcoef(R[k][3].ravel(),R[k+1][3].ravel())[0,1]) for k in f if k+1 in R]
print(a,b,"files",len(f),"grain corr with next frame median %.3f max %.3f"%(np.median(c),max(c)))
