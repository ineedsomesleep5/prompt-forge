"""Lock check: true distance from O1's lens to the nearest metal (or lamp part) and the nearest crystal (whole or broken), on O2's baked motion, live table, half frames.
First: blender -b --factory-startup --python dumptri.py   Then: python nearlens.py [first last] ...   (default 100 346 447 700; 6 processes)"""
import sys, os, numpy as np, json
from multiprocessing import Pool
ME=os.path.dirname(os.path.abspath(__file__)); H=(os.path.abspath(os.environ['NEARROOT'])+'/seats/o3') if os.environ.get('NEARROOT') else ME; sys.path[:0]=[H+'/../o2',H+'/../../common']


def tri_dist(P, T):
    """exact distance from point P to triangles T (n,3,3)"""
    a,b,c=T[:,0],T[:,1],T[:,2]; ab,ac,bc=b-a,c-a,c-b; n=np.cross(ab,ac); nn=np.einsum('ij,ij->i',n,n); ap=P-a; w=np.einsum('ij,ij->i',np.cross(ab,ap),n)/np.maximum(nn,1e-30); v=np.einsum('ij,ij->i',np.cross(ap,ac),n)/np.maximum(nn,1e-30); ins=(w>=0)&(v>=0)&(v+w<=1)&(nn>1e-24)
    d=np.where(ins,abs(np.einsum('ij,ij->i',ap,n))/np.sqrt(np.maximum(nn,1e-30)),9.)
    for o,e in ((a,ab),(a,ac),(b,bc)): u=np.clip(np.einsum('ij,ij->i',P-o,e)/np.maximum(np.einsum('ij,ij->i',e,e),1e-30),0,1); d=np.minimum(d,np.linalg.norm(P-o-u[:,None]*e,axis=1))
    return d.min()


def work(fs):
    import motion, freefall_common as fc
    z=np.load(H+'/../../layout/pieces.npz'); KJ=json.load(open(H+'/../../layout/kinds.json')); T=np.load(ME+'/stage/tris.npz'); have=set(T.files); tri={}
    def get(n):
        if n not in tri: tri[n]=T[n].astype(float) if n in have else None
        return tri[n]
    R=lambda n:0 if get(n) is None else np.linalg.norm(get(n).reshape(-1,3),axis=1).max()
    rk=np.array([R(k['object']) for k in KJ]); cry=np.array([k['material'].startswith('crystal') for k in KJ]); kind=z['kind']; info=motion.shard_info(); sn=info['names'] if info else []; sk=np.asarray(info['kind']) if info else None; rs=np.array([R(n) for n in sn]); miss={n for n in list(sn)+[k['object'] for k in KJ] if n not in have}
    c=np.load(H+'/../o1/camera.npz'); out=[]
    for f in fs:
        C=c['pos'][int(np.argmin(abs(c['frame']-f)))]; t=float(fc.phys(f)); p,q,s=motion.state(t)[:3]; s=np.asarray(s,float); sets=[('metal',p,q,s,rk[kind],kind,[k['object'] for k in KJ],~cry[kind]),('crystal',p,q,s,rk[kind],kind,[k['object'] for k in KJ],cry[kind])]
        if sk is not None:
            r=motion.shards(t)
            if r is not None: sets.append(('crystal',r[0],r[1],np.asarray(r[2],float),rs[sk],sk,sn,np.ones(len(sk),bool)))
        best={'metal':(9.,'',-1),'crystal':(9.,'',-1)}
        for cls,pp,qq,ss,rr,kk,nn,m in sets:
            lo=np.linalg.norm(pp-C,axis=1)-rr*ss; lo=np.where(m&(ss>0),lo,99.)
            for i in np.argsort(lo)[:400]:
                if lo[i]>=best[cls][0]: break
                g=get(nn[kk[i]])
                if g is None: continue
                w,x,y,u=qq[i]; M=np.array([[1-2*(y*y+u*u),2*(x*y-u*w),2*(x*u+y*w)],[2*(x*y+u*w),1-2*(x*x+u*u),2*(y*u-x*w)],[2*(x*u-y*w),2*(y*u+x*w),1-2*(x*x+y*y)]]); d=tri_dist((C-pp[i])@M/ss[i],g)*ss[i]
                if d<best[cls][0]: best[cls]=(float(d),nn[kk[i]].replace('O3_',''),int(i))
        out.append((float(f),best['metal'],best['crystal']))
    return out,miss


if __name__=='__main__':
    a=[int(x) for x in sys.argv[1:]] or [100,346,447,700]; cam=H+'/../o1/camera.npz'; m0=os.path.getmtime(cam); cur=open(H+'/../o2/cache/current.json').read(); import time; t0=time.time()
    for lo,hi in zip(a[::2],a[1::2]):
        F=np.arange(lo,hi+.1,.5); 
        with Pool(6) as P: r=P.map(work,[F[i::24] for i in range(24)],1)
        o=sorted(x for y in r for x in y[0]); miss=set().union(*[y[1] for y in r])
        for j,n in ((1,'metal'),(2,'crystal')):
            s=sorted(o,key=lambda x:x[j][0]); b=s[0]; pk=[]
            for x in s:
                if all(abs(x[0]-y[0])>6 for y in pk): pk.append(x)
                if len(pk)==4: break
            print(f"LOCK {lo}-{hi} nearest {n}: "+' | '.join(f"{x[j][0]*100:.1f} cm {x[j][1]} f{x[0]:g}" for x in pk))
        if miss: print('NOT MEASURED (no mesh found):',sorted(miss)[:8],len(miss))
    print('root',H,'| camera saved',time.strftime('%H:%M:%S',time.localtime(m0)),'| bake',cur,'| changed while measuring:',m0!=os.path.getmtime(cam) or cur!=open(H+'/../o2/cache/current.json').read(),'|',round(time.time()-t0),'s')
