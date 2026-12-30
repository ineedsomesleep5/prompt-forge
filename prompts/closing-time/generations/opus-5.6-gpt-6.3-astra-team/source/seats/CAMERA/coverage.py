"""Conservative per-section AABB/frustum audit. For visual review only.
Tests each saved camera frame including three-frame handles. A nonzero count proves
only a potential intersection, never that the object is actually visible.
No lights or reflection decisions are made here.
"""
from pathlib import Path
import os,sys,json,argparse
import numpy as np
from scipy.spatial.transform import Rotation
here=Path(__file__).resolve().parent
root=here.parents[1];pc=argparse.ArgumentParser()
pc.add_argument('--profile',default='master/audit/master_profile.json')
pc.add_argument('--camera',default='common/camera.json')
pc.add_argument('--output',type=Path,default=here/'out/coverage.json')
opt=pc.parse_args()
profile=json.loads(Path(opt.profile).read_text(encoding='utf8'))
camera=json.loads(Path(opt.camera).read_text(encoding='utf8'))
cfg=json.loads((root/'master/sections.json').read_text(encoding='utf-8-sig'))
ps=np.array([r['pos'] for r in camera['frames']])
rot=Rotation.from_quat([r['quat'] for r in camera['frames']],scalar_first=True)
right,up,fwd=[rot.apply(d) for d in [(1,0,0),(0,1,0),(0,0,-1)]]
tan=np.array([18/r['lens'] for r in camera['frames']])[:,None]*1.08
planes=np.stack((fwd*tan+right,fwd*tan-right,fwd*tan*9/16+up,fwd*tan*9/16-up,fwd),axis=1)
# Change from world to plane coordinates by a dot product. A box is culled if it lies
# entirely outside any plane. Project its half-width along the normal analytically.
n=len(planes);offset=(planes*ps[:,None,:]).sum(-1)
scan=[v for v in profile['objects'] if v['tris']>=750 or v['name'].startswith('DECAY')]
result={};parts={}
for k,v in cfg.items():
    sl=slice(max(0,v['first']-4),min(n,v['last']+3));part=[];norm=planes[sl]
    for i in range(0,len(scan),96):
        b=scan[i:i+96];bb=np.array([[v['lo'],v['hi']] for v in b])
        c=bb.mean(1);r=(bb[:,1]-bb[:,0])*.5+.015
        # einsum keeps this modest CPU job off the BLAS thread pool.
        test=np.einsum('ijk,lk->ijl',norm,c)+np.einsum('ijk,lk->ijl',abs(norm),r)-offset[sl,:,None]
        hit=np.all(test>0,axis=1)
        hit[:,~np.all(np.isfinite(bb),axis=(1,2))]=True
        near=np.maximum(abs(ps[sl,None,:]-c[None,:,:])-r[None,:,:],0)
        dist=np.linalg.norm(near,axis=-1)
        for idx,obj in enumerate(b):
            frame=np.flatnonzero(hit[:,idx])
            if not obj['unique'] and not len(frame):continue
            first=int(sl.start+1+frame[0]) if len(frame) else None
            last=int(sl.start+1+frame[-1]) if len(frame) else None
            part.append(dict(name=obj['name'],group=obj['group'],tris=obj['tris'],unique=obj['unique'],count=len(frame),first=first,last=last,min_m=round(float(np.min(dist[:,idx])),2)))
    parts[k]=part
    dropped=lambda o:any(o['group']==g or o['group'].startswith(g+'.') for g in v['omit']) or o['name'].startswith(tuple(v['omit_prefix']))
    unseen=sorted([o for o in part if not dropped(o) and not o['count'] and o['unique']],key=lambda o:-o['tris'])
    print(k,[(o['name'],o['tris']) for o in unseen[:4]])
result.update(view='8% guard band, three frame handles, static AABBs. Excludes shadows and reflections.',camera=camera['version'],source=profile['version'],sections=parts)
opt.output.write_text(json.dumps(result,indent=1),encoding='utf8')
