"""Measure television warm-up independently of the electrical cue.
Project the glass centres, not the object pivot on the base of each TV.
At 480 pixels the pilot lamp may cover much less than a pixel. Measure
beam expansion and bright screen area, never infer relay time from either.
"""
from mux_sync import *
from scipy.spatial.transform import Rotation
from PIL import Image
from functools import lru_cache
from collections import Counter
ROOT=BASE.parents[1]
NATIVE='--native' in sys.argv
FRAMES=ROOT/'frames'/'final' if NATIVE else BASE.parent/'CAMERA'/'out'/'v2lockframes'
STEM='native' if NATIVE else 'v2'

@lru_cache(12)
def image(f):
    with Image.open(FRAMES/f'f{f:04d}.png') as im:
        a=np.array(im.convert('RGB'),dtype='f4')
        return a[:,:,0]*.2126+a[:,:,1]*.7152+a[:,:,2]*.0722,(a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2])).astype('i2')

def measure(cam,place,f):
    # Offset and curvature per MACHINES/screens.py and tube.py, sample only
    # the common interior of all five tube sizes. Centre glass at x=.247 m.
    a,g=image(f)
    h,w=a.shape
    theta=np.radians(place['yaw'])
    v,z=np.meshgrid(np.linspace(-.16,.16,81 if NATIVE else 23),np.linspace(-.11,.11,57 if NATIVE else 17))
    u=.247-.025*(.57*(v/.25)**2+.43*(z/.186)**2)
    world=np.stack((u*np.cos(theta)-v*np.sin(theta),v*np.cos(theta)+u*np.sin(theta),z+.286),axis=-1).reshape(-1,3)+place['pos']
    p=cam['frames'][f-1]
    u,v,z=Rotation.from_quat(np.roll(p['quat'],-1)).inv().apply(world-p['pos']).T
    xs=np.floor(w*(.5-u*p['lens']/cam['sensor']/z)).astype(int)
    ys=np.floor(h*.5+w*v*p['lens']/cam['sensor']/z).astype(int)
    visible=(z<0)&(xs>=0)&(ys>=0)&(xs<w)&(ys<h)
    i=len(xs)//2
    sample=np.unique((ys*w+xs)[visible])
    y=a.ravel()[sample]
    pilot_world=np.array([.248*np.cos(theta)+.064*np.sin(theta),.248*np.sin(theta)-.064*np.cos(theta),.056])+place['pos']
    u,v,z=Rotation.from_quat(np.roll(p['quat'],-1)).inv().apply(pilot_world-p['pos'])
    left=int(w*(.5-u*p['lens']/cam['sensor']/z))
    top=int(h*.5+w*v*p['lens']/cam['sensor']/z)
    r=max(2,w//240)
    green=g[max(0,top-r):top+r+1,max(0,left-r):left+r+1] if 0<=left<w else np.empty(0)
    return dict(pilot_x=left,pilot_y=top,green=int(np.max(green)) if green.size else None,centre_x=int(xs[i]),centre_y=int(ys[i]),inside=bool(visible[i]),pixels=len(sample),
        fraction=round(float(visible.mean()),3),bright=round(float(np.max(y)),1) if len(y) else None,
        avg=round(float(np.mean(y)),1) if len(y) else None,
        pct=round(float(np.mean(y>151)),3) if len(y) else None)

def run():
    plan=load(ROOT/'master'/'v2lock'/'take.json')['sections']['C']
    source=ROOT/'master'/plan['version']
    cam=load(source/'camera.json')
    assert digest(source/'camera.json')==plan['conform']['camera']
    event={r['id']:r for r in load(source/'events.json')['events'] if r['type']=='crt'}
    mounts={r['event']:r for r in load(BASE.parent/'SHOPS'/'placement.json')['placements'] if r['asset']=='TV'}
    log={r['id']:r for r in load(SOUND/'qc'/'v5_placement.json') if r['priority']}
    assert set(event)==set(mounts) and len(event)==28
    records=[];summary=[]
    for name,e in event.items():
        f=e['frame']
        assert f==log[name]['frame']
        assert np.linalg.norm(np.subtract(e['pos'][:2],mounts[name]['pos'][:2]))<.01
        rows=[dict(id=name,frame=k,relative=k-f,**measure(cam,mounts[name],k)) for k in range(f-2,f+10)]
        records.extend(rows)
        row=rows[2]
        def first(test):
            return next((r['relative'] for r in rows if r['pixels']>=5 and r['inside'] and test(r)),None)
        peak=first(lambda r:r['bright']>=164)
        line=first(lambda r:r['pct']>=.085)
        broad=first(lambda r:r['pct']>=.57)
        summary.append(dict(id=name,relay=f,onset_ms=log[name]['onset_ms'],centre_x=row['centre_x'],centre_y=row['centre_y'],
            in_frame=row['inside'],fraction=row['fraction'],green_prev=rows[1]['green'],green_relay=rows[2]['green'],green_next=rows[3]['green'],peak=peak,line=line,broad=broad))
    savecsv(f'tube_pixels_{STEM}.csv',records)
    savecsv(f'tube_warmup_{STEM}.csv',summary)
    print('Glass centres in frame at switch',sum(r['in_frame'] for r in summary))
    for k in ('peak','line','broad'):
        print(k,Counter(r[k] for r in summary))
if __name__=='__main__':run()
