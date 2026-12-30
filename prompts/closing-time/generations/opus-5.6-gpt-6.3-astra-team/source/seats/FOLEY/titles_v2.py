"""Confirm the two title transitions in the graded native and preview frames.
Use the same centre glass grid as boot_check.py. Compare title structure
with the stable later title on the same set at start+12. A blank white
screen has neither local contrast nor the title's colour.
"""
from mux_sync import *
from scipy.spatial.transform import Rotation
from PIL import Image
ROOT=BASE.parents[1]
def check():
    plan=load(ROOT/'master'/'v2lock'/'take.json')['sections']['D']
    camera=ROOT/'master'/plan['version']/'camera.json'
    reference=ROOT/'master'/'v2b'/'camera.json'
    assert digest(reference)==plan['conform']['camera']
    cam=load(camera)
    ref=load(reference)
    a,b=plan['conform']['checked_with_handles']
    assert ref['sensor']==cam['sensor'] and cam['frames'][a-1:b]==ref['frames'][a-1:b]
    mounts={r['event']:r for r in load(BASE.parent/'SHOPS'/'placement.json')['placements'] if r['asset']=='CAB'}
    version=sys.argv[sys.argv.index('--candidate')+1] if '--candidate' in sys.argv else 'v5'
    assert version.isalnum()
    events=load(CHECKS/f'front17_{version}.json')['observations']
    rows=[]
    for record in events:
        name=record['id']
        f=record['title_target']
        q=mounts[name];yaw=np.radians(q['yaw'])
        sy,sz=np.meshgrid(np.linspace(-.202,.202,48),np.linspace(-.147,.147,32))
        sx=.067-.219*sz
        world=np.column_stack([(sx*np.cos(yaw)-sy*np.sin(yaw)).ravel(),(sx*np.sin(yaw)+sy*np.cos(yaw)).ravel(),(1.325+.976*sz).ravel()])+np.array(q['pos'])
        for folder in (ROOT/'frames'/'final',BASE.parent/'CAMERA'/'out'/'v2lockframes'):
            patches={}
            for k in range(f-3,f+5):
                pose=cam['frames'][k-1]
                u,v,z=Rotation.from_quat(np.roll(pose['quat'],-1)).inv().apply(world-pose['pos']).T
                with Image.open(folder/f'f{k:04}.png') as im:rgb=np.asarray(im.convert('RGB'))
                h,w=rgb.shape[:2]
                px=np.floor(w/2+u*pose['lens']*w/(-cam['sensor']*z)).astype(int)
                py=np.floor(h/2-v*pose['lens']*w/(-cam['sensor']*z)).astype(int)
                assert (px>=0).all() and (px<w).all() and (py>=0).all() and (py<h).all()
                patches[k]=rgb[py,px].astype('f4')
            for k,p in patches.items():
                l=p.mean(axis=1)
                rows.append(dict(source=folder.name,id=name,frame=k,target=f,offset=k-f,
                    contrast=round(float(l.std()),2),colour=round(float(np.ptp(p,axis=1).mean()),2),
                    correlation=round(float(np.corrcoef(p.ravel(),patches[f+4].ravel())[0,1]),4)))
            seq=rows[-8:]
            onset=max(seq[1:],key=lambda r:r['contrast']-seq[r['offset']+2]['contrast'])['frame']
            print(name,folder.name,'peak increase',onset,'target',f,'corr at target',seq[3]['correlation'])
    savecsv('titles_v2.csv' if version=='v5' else f'titles_{version}.csv',rows)
if __name__=='__main__':check()
