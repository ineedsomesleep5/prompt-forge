"""Occlusion and the moving air displaced by the live camera path."""
from space import *
import re

def field(s):
    p=SOUND/'qc'/'geometry.json'
    geometry=readjson(p)
    source=ct.load('camera.json')
    if geometry['camera']!=source['version']:
        raise RuntimeError('Camera updated. Run tools/bl.py build MIX seats/MIX/near.py before the next master.')
    response=np.zeros((ct.F_END,2),F)
    reports=[]
    for obj in geometry['objects']:
        name=obj['name']
        if obj['group']=='rail' and not re.search('rail|laminated glass|skirt cover|newel|balustrade|comb plate',name,re.I):
            continue
        if 'water' in name.lower() or max(obj['size'])<.18:continue
        w=dict(rail=.64,chair=.69,table=.78,sign=.81,water=1.,bench=1.,planter=.85,display=.89)[obj['group']]
        values=np.asarray(obj['samples'])
        frames,dist,pan,speed=values[:,:4].T
        z=values[:,6]
        rx=frames.astype(int)-1
        u=np.argmin(dist)
        amount=(ramp(dist,2.0,.15)**1.23)*ramp(speed,.15,1.25)
        # A surface straight under the operator has less effect than one near the ear.
        dz=np.minimum(1,abs(z-s.xyz[rx,2])/dist)
        amount*=w*(1-.48*dz**2)
        for i,sign in enumerate((-1,+1)):
            occ=amount*(.54+.46*sign*pan)
            response[rx,i]=np.maximum(response[rx,i],occ)
        reports.append(dict(object=name,kind=obj['group'],frame=int(frames[u]),m=float(dist[u]),pan=float(pan[u])))
    response=gaussian_filter1d(response,.084*ct.FPS,axis=0)
    # The camera slows to a locked close-up. Return to the unoccluded macro mix.
    fade_end=s.cue['shutdown'][0]-4.
    response*=ramp(FRAME_SEC,fade_end,fade_end-.88)[:,None]
    if not getattr(s,'candidate',False):
        writejson(SOUND/'qc'/'near_passes.json',dict(camera=geometry['camera'],assembly=geometry['build'],
            objects=sorted(reports,key=lambda r:r['frame']),strength=np.round(response,4).tolist()))
    return response

def travel(direct,s):
    response=field(s)
    # Different shadow strengths on the two ears, preserving arrival direction.
    smooth=np.stack([ampframes(response[:,i]) for i in (0,1)],axis=1)
    for key in ('atmosphere','plant','reverb','music','machines','fixtures'):
        src=direct[key]
        lo=filt(src,960,n=1)
        damp={'music':.83,'fixtures':.69,'machines':.58}.get(key,1.)
        src-=smooth*damp*(lo*.25+(src-lo)*.80)
    # Air movement follows the rate of change of the solid angle. No hard event
    # across a continuous rail and no added rush during the cup hold.
    rng=np.random.default_rng(191717)
    for i in (0,1):
        v=response[:,i]
        activity=gaussian_filter1d(abs(np.gradient(v))*ct.FPS,.058*ct.FPS)
        air_active=ramp(FRAME_SEC,s.cue['food'][0]+1,s.cue['food'][0])
        sweep=ampframes(v*(.35+.91*ramp(activity,.18,1.32))*air_active)
        nz=rng.standard_normal(N,dtype=F)
        wind=norm(band(nz,93,524),-34.45)+norm(band(nz,605,2140),-43.1)
        direct['atmosphere'][:,i]+=wind*sweep
        direct['atmosphere'][:,1-i]+=wind*sweep*.27
