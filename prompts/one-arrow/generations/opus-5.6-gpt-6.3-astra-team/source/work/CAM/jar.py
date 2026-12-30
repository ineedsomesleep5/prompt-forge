"""jar.py DIR  finds what jars: brightness steps, picture jumps that the optical flow cannot explain, per frame"""
import sys, cv2, glob, re, numpy as np
from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1] if len(sys.argv)>1 else 'render/preview/v1'; fs=sorted(glob.glob(d+'/F_*.png')); N=[int(re.findall(r'\d+',f)[-1]) for f in fs]
rd=lambda f: cv2.resize(cv2.imread(f),(320,180),interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(8) as ex: I=list(ex.map(rd,fs))
G=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY) for i in I]; L=np.array([g.mean() for g in G]); yy,xx=np.mgrid[0:180,0:320].astype(np.float32)
def one(k):
    fl=cv2.calcOpticalFlowFarneback(G[k+1],G[k],None,.5,4,21,3,7,1.5,0); w=cv2.remap(I[k],xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return np.abs(w.astype(float)-I[k+1]).mean(), np.linalg.norm(fl,axis=2).mean()
with ThreadPoolExecutor(8) as ex: R=np.array(list(ex.map(one,range(len(I)-1))))
res=R[:,0]; med=np.array([np.median(res[max(0,k-8):k+9]) for k in range(len(res))]); rat=res/np.maximum(med,.8)
print('residual jumps (frame, times normal):',[(N[k+1],round(float(rat[k]),1)) for k in np.argsort(-rat)[:24] if rat[k]>1.5])
dL=np.diff(L); print('brightness steps over 3 %:',[(N[k+1],round(float(dL[k]/L[k]*100),1)) for k in range(len(dL)) if abs(dL[k])/L[k]>.03])
z=[k for k in range(1,len(dL)) if dL[k]*dL[k-1]<0 and min(abs(dL[k]),abs(dL[k-1]))/L[k]>.012]; print('flicker (up/down over 1.2 %):',[N[k] for k in z])
m=R[:,1]; print('motion px/2f (320 wide):',[(N[k],round(float(m[k]),1)) for k in range(0,len(m),12)]); print('mean brightness:',[(N[k],int(L[k])) for k in range(0,len(L),20)])
