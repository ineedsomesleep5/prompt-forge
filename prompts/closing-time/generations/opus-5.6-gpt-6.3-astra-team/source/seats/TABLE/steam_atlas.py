"""work/steam_a/s####.npz -> three RGB atlases (three film frames per texel). sqrt-coded optical depth.  python steam_atlas.py work/steam_a"""
import numpy as np,cv2,sys,os,json,math
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); d=os.path.join(H,sys.argv[1]); fr=sorted(int(f[1:5]) for f in os.listdir(d) if f.startswith('s') and f.endswith('.npz')); F0,F1=fr[0],fr[-1]; SPLIT=int(sys.argv[2]) if len(sys.argv)>2 else 1236
CODE=60.0
def rd(f):
    z=np.load(f'{d}/s{min(max(f,F0),F1):04d}.npz'); return z['card'].astype(np.float32),z['disc'].astype(np.float32),float(z['az'])
def pack(frames,w,h,cols,key,name):
    n=math.ceil(len(frames)/3); rows=math.ceil(n/cols); A=np.zeros((rows*h,cols*w,3),np.uint8); rng=np.random.default_rng(1)
    def one(i):
        c=rd(frames[i])[key]; c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA); e=np.zeros((h,w),np.float32)+1; k=6; ramp=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/k,0,1); e*=ramp[None]; r2=np.clip(np.arange(h)[::-1]/k,0,1); e*=r2[:,None]*(np.clip(np.arange(h)/2,0,1)[:,None])
        q=np.sqrt(np.clip(c/CODE,0,1))*e; q=np.clip(q*255+rng.uniform(-.5,.5,q.shape)*(q>.004)+.5,0,255).astype(np.uint8); t=i//3; y,x=(t//cols)*h,(t%cols)*w; A[y:y+h,x:x+w,2-i%3]=q
    with ThreadPoolExecutor(3) as ex: list(ex.map(one,range(len(frames))))
    cv2.imwrite(f'{H}/tex/{name}.png',A[::-1],[cv2.IMWRITE_PNG_COMPRESSION,2]); print(name,A.shape); return dict(cols=cols,rows=rows,n=len(frames),f0=frames[0],name=name)
wide=list(range(F0,SPLIT)); near=list(range(SPLIT,F1+1)); out=dict(split=SPLIT,f0=F0,f1=F1,code=CODE)
if wide: out['wide']=pack(wide,320,448,25,0,'steam_wide')
if near: out['near']=pack(near,512,716,16,0,'steam_near')
out['disc']=pack(list(range(F0,F1+1)),192,192,20,1,'steam_disc'); out['az']=[rd(f)[2] for f in range(F0,F1+1)]; json.dump(out,open(H+'/tex/steam.json','w'))
