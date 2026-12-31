"""Flashing of the small beads between neighbouring frames, after moving the neighbours onto the frame: python shimmer.py <root of bake and camera> <pattern with %04d> first last"""
import sys, os, json, numpy as np, cv2
R,pat,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); R=os.path.abspath(R); H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R+'/seats/o2',R+'/common']
import motion, freefall_common as fc
from collections import Counter
z=np.load(R+'/layout/pieces.npz'); KJ=json.load(open(R+'/layout/kinds.json')); nm=np.array([k['name'] for k in KJ]); half=np.array([np.sort(k['half'])[1] for k in KJ]); c=np.load(R+'/seats/o1/camera.npz'); dis=cv2.DISOpticalFlow_create(2); F_=Counter(); S=Counter(); tot=[]; cv2.setNumThreads(6)
def load(f):
    p=pat%f; i=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if i is None: sys.exit('missing '+p)
    return i[...,:3]
G={f:cv2.cvtColor(load(f).astype(np.uint8),cv2.COLOR_BGR2GRAY) for f in range(a,b+1)}
for f in range(a+1,b):
    g=G[f]; h,w=g.shape; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); W=[]
    for o in (G[f-1],G[f+1]): fl=dis.calc(g,o,None); W.append(cv2.remap(o.astype(np.float32),gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR))
    x=g.astype(np.float32); m=(np.minimum(abs(x-W[0]),abs(x-W[1]))*(np.sign(x-W[0])==np.sign(x-W[1])))>60; tot.append(100*m.mean())
    i=int(np.argmin(abs(c['frame']-f))); p,q,s=motion.state(float(fc.phys(f)))[:3]; X=(p-c['pos'][i])@c['rot'][i]; d=-X[:,2]; L=c['lens'][i]/36*w; dd=np.maximum(d,.02); u=w/2+X[:,0]/dd*L; v=h/2-X[:,1]/dd*L; r=half[z['kind']]*z['scale']*L/dd; I=np.flatnonzero((d>.1)&(np.asarray(s)>0)&(u>-50)&(u<w+50)&(v>-50)&(v<h+50)); own=np.full((h,w),-1,np.int32)
    for j in I[np.argsort(-d[I])]: cv2.circle(own,(int(u[j]),int(v[j])),max(1,int(round(r[j]))),int(z['kind'][j]),-1)
    for k,n in Counter(own[m].tolist()).items(): F_[k]+=n
    for k,n in Counter(own.ravel().tolist()).items(): S[k]+=n
bead=[i for i,n in enumerate(nm) if n in ('oct14','oct20','oct26')]; print(f'SHIMMER {a}-{b} {w}x{h}: all pixels {np.mean(tot):.2f} % | small beads together {100*sum(F_[k] for k in bead)/max(1,sum(S[k] for k in bead)):.2f} % of their area |',', '.join(f'{nm[k]} {100*F_[k]/S[k]:.2f} %' for k in sorted((k for k in S if k>=0 and S[k]>.002*sum(S.values())),key=lambda k:-F_[k]/S[k])[:8]))
