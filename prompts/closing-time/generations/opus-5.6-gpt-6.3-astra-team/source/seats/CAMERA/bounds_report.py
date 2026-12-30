"""Check spatial scope of proposed omissions with the actual filmback and full 3-frame handles."""
from pathlib import Path
import numpy as np,json,sys
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[2]
ver=sys.argv[1];parts=sys.argv[2] if len(sys.argv)>2 else 'CD'
out=root/'seats/CAMERA/out'
cam=json.loads((root/'master/v2/camera.json').read_text(encoding='utf8'))
for k in parts:
    cfg=json.loads((root/f'master/{ver}/sec_{k}.json').read_text(encoding='utf8'))
    ref=json.loads((root/f'master/audit/sec_{k}_profile.json').read_text(encoding='utf8'))
    omitted=set(cfg['removed'])
    objects=[r for r in ref['objects'] if r['name'] in omitted and r['unique']]
    r=cam['frames'][cfg['first']-4:cfg['last']+3]
    T=np.array([v['pos'] for v in r]);Q=Rotation.from_quat([v['quat'] for v in r],scalar_first=True)
    x,y,z=[Q.apply(i) for i in [(1,0,0),(0,1,0),(0,0,-1)]]
    lens=np.array([v['lens'] for v in r]);tan=18/lens[:,None]
    planes=np.stack((z*tan+x,z*tan-x,z*tan*9/16+y,z*tan*9/16-y,z),axis=1)
    delta=np.einsum('ijk,ik->ij',planes,T)
    result=[]
    for ob in objects:
        a,b=np.array(ob['lo']),np.array(ob['hi'])
        c=(a+b)*.5;rad=(b-a)*.5
        v=(np.einsum('ijk,k->ij',planes,c)+np.einsum('ijk,k->ij',abs(planes),rad)-delta>0).all(1)
        if not v.any():continue
        depth=np.einsum('ij,ij->i',c-T,z)
        px=(lens*1920/36*max(b-a)/np.maximum(depth,.02))
        frames=np.flatnonzero(v);f=r[frames[0]]['f'];g=r[frames[-1]]['f']
        result.append(dict(name=ob['name'],diameter=round(px[v].max(),2),tris=ob['tris'],start=f,last=g))
    result.sort(key=lambda d:-d['diameter'])
    print(k,len(result),'potentially visible /',len(objects),'discarded independent meshes')
    print([(o['name'],int(o['diameter']),o['start'],o['last'])for o in result[:24]])
    (out/(ver+k+'_culled.json')).write_text(json.dumps(result,indent=1),encoding='utf8')
