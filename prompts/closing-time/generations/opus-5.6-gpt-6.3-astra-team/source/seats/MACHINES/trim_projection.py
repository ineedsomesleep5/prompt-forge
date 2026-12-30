"""Project evaluated section bounds in every frame, 12-frame handles, and primary floor and storefront mirrors.
Uses the pinned camera. Conservatively includes geometry occluded by intervening objects."""
from pathlib import Path
import json,numpy as np,itertools,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
master=ROOT/'master/v2'
cam=load(master/'camera.json')['frames']
def project(k):
    r=load(HERE/'tests'/('inventory_'+k+'.json'))
    start,last=(277,420) if k=='C' else (421,576)
    ob=r['objects']
    lo=np.array([o['lo'] for o in ob]);hi=np.array([o['hi'] for o in ob])
    pts=lo[:,None,:]+(hi-lo)[:,None,:]*np.array(list(itertools.product((0.,1.),repeat=3)))
    rec=[]
    for f in range(start-12,last+13):
        q=cam[f-1];a,b,c,d=q['quat']
        R=np.array([[1-2*c*c-2*d*d,2*b*c-2*d*a,2*b*d+2*c*a],[2*b*c+2*d*a,1-2*b*b-2*d*d,2*c*d-2*b*a],[2*b*d-2*c*a,2*c*d+2*b*a,1-2*b*b-2*c*c]])
        rec.append((f,np.array(q['pos']),R,q['lens']*1920/36))
    for key,axis,plane in [('direct',-1,0),('wet',2,0),('north',1,6.1),('south',1,-6.1)]:
        p=pts.copy()
        if axis>=0:p[:,:,axis]=2*plane-p[:,:,axis]
        p=p.reshape(-1,3)
        widths=[]
        for f,eye,rot,lens in rec:
            g=(p-eye)@rot
            z=-g[:,2]
            front=z.reshape(-1,8).max(1)>.02
            if axis>=0:front&=((p[:,axis]-plane)*(eye[axis]-plane)).reshape(-1,8).min(1)<=0
            depth=np.maximum(z,.02)
            x=(g[:,0]*lens/depth+960).reshape(-1,8)
            y=(540-g[:,1]*lens/depth).reshape(-1,8)
            w=np.minimum(1920,x.max(1))-np.maximum(0,x.min(1))
            h=np.minimum(1080,y.max(1))-np.maximum(0,y.min(1))
            ok=front&(w>0)&(h>0)
            widths.append(np.where(ok,np.ceil(np.maximum(w,h)),0).astype(np.int16))
        a=np.array(widths)
        for j,o in enumerate(ob):
            v=a[:,j]
            o[key]=[int(v.max()),int(v[12:-12].max()),int(v.argmax())+start-12 if v.max() else -1]
    out=HERE/'tests'/('pix_'+k+'.json')
    out.write_text(json.dumps(r))
    print(k,out,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or 'CD':project(k)
