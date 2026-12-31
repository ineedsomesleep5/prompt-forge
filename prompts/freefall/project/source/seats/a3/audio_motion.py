"""Read the same cache and lamp timings as O2 without importing Blender or modifying the physics tree."""
from a3io import *
import freefall_common as fc
import json, ast

def seconds_to_frame(t):
    # Invert the actual shared time table, which retains subframe precision around impact.
    return float(np.interp(t,fc._T,fc._S)*fc.FPS+1)

def track(root,p,t):
    t.records[p.relative_to(ROOT).as_posix()]=sha(p)

def read_caches(root):
    base=root/'seats/o2/cache'
    path=base/'current.json'
    if not path.exists():return {}
    return {k:base/v for k,v in json.loads(path.read_text()).items()}

def positions(table,data,t,ids):
    i=int(np.clip(np.searchsorted(table,t,side='right')-1,0,len(table)-2))
    u=np.clip((t-table[i])/(table[i+1]-table[i]),0.,1.)
    return data[i,ids]*(1.-u)+data[i+1,ids]*u

def glints(t,root,folder,lo=1,hi=720):
    D=folder['fall']
    p=np.load(D/'fall_p.npy',mmap_mode='r')
    fall=np.load(D/'fall.npz')
    tx=fall['t']
    kinds=json.loads((D/'kinds.json').read_text())
    table=np.load(D/'pieces.npz')
    glass=np.flatnonzero(np.array([k['material']=='crystal' for k in kinds])[table['kind']])
    if p.shape[1]!=len(table['kind']):raise ValueError('Fall/geometry row count changed')
    for name in ('fall.npz','fall_p.npy','pieces.npz','kinds.json'):track(root,D/name,t)
    def at(frame,rows):
        u=float(fc.phys(frame))
        return positions(tx,p,u,rows)+np.array([0,0,fc.fall_z(frame)])
    if lo<=206<=hi and 'fx_t' in fall and 'fx_row' in fall:
        row=int(fall['fx_row'])
        fr=seconds_to_frame(float(fall['fx_t']))
        xyz=at(fr-.06,row)
        t.markers['chip']=fr
        t.chip_pan=float(t.pan(fr,xyz,.92))
        print('Chip',round(fr,4),'row',row,'pan',round(t.chip_pan,3),flush=True)
    # A2 added a second electrical arc at the bowl. Keep the initial tearing
    # sound on the cable and let the sparks scatter out to the lamp on screen.
    cup=np.flatnonzero((table['lamp']==20)&np.array([k['name']=='lampcup' for k in kinds])[table['kind']])
    if lo<=418<=hi and len(cup):
        source=at(418,cup[0])+np.array([-.045,-.056,-.084])
        t.arc_pan=float(t.pan(418,source,.93))
    # Spatially resolve one close crystal per pass. Several inaudible beads per chain
    # are skipped so they cannot create a flanging comb. Nearer strands are louder.
    played=set()
    rng=np.random.default_rng(6119)
    for f in np.arange(131,344,2):
        if not lo<=f<=hi:continue
        points=at(f,glass)
        vec=points-t.pos[f-1]
        d=np.linalg.norm(vec,axis=1)
        azimuth=np.sum(vec*t.forward[f-1],axis=1)/np.maximum(.001,d)
        order=d+.25*np.maximum(.0,.3-azimuth)
        options=np.argpartition(order,80)[:80]
        options=options[~np.isin(glass[options],list(played))]
        if not len(options):continue
        j=int(rng.choice(options))
        idx=int(glass[j])
        played.add(idx)
        distance=float(d[j])
        if distance>1.35:continue
        near=float(f)
        start=near-rng.uniform(1.,2.4)
        end=near+6.5
        pl=t.pan(start,at(start,idx),.94)
        pr=t.pan(end,at(end,idx),.94)
        speed=np.linalg.norm(at(near+.5,idx)-at(near-.5,idx))*24
        db_gain=np.clip(-10*np.log10(max(.15,distance)/.28)+rng.uniform(-6.5,1.4)+.55*speed,-11.,1.)
        t.glints.append((float(start),near,float(pl),float(pr),float(db_gain)))
        t.nearest.append(dict(frame=near,row=idx,distance=round(distance,3),speed=round(float(speed),3),
                         pan=[round(float(pl),3),round(float(pr),3)],gain=round(float(db_gain),2)))
    print('Close passes',len(t.glints),flush=True)

def lamps(t,root,folder):
    fall,D=folder['fall'],folder['burst']
    data=np.load(D/'burst.npz')
    frames=data['t']
    loc=np.load(D/'burst_p.npy',mmap_mode='r')
    table=np.load(fall/'pieces.npz')
    if loc.shape[1]!=len(table['kind']):
        if t.events:
            print('Preview only: event locations used while burst geometry updates',flush=True)
            return
        raise ValueError('Burst and camera tables differ')
    kinds=json.loads((fall/'kinds.json').read_text())
    glow=np.array([k['material']=='lamp_glow' for k in kinds])[table['kind']]
    if 'ev' in data and data['ev'].size:
        impacts(t,data['ev'])
    if 'lamp_t' not in data:return
    for name in ('burst.npz','burst_p.npy'):track(root,D/name,t)
    track(root,fall/'pieces.npz',t)
    for lamp,u in enumerate(data['lamp_t']):
        ids=np.flatnonzero((table['lamp']==lamp)&glow)
        if not len(ids): ids=np.flatnonzero(table['lamp']==lamp)
        if not len(ids):raise ValueError(f'No piece for lamp {lamp}')
        f=seconds_to_frame(float(u))
        loc0=positions(frames,loc,u,ids[0])
        if 447<=f<=540:t.lamps.append((f,loc0))
    print('Lamp timings',len(t.lamps),[round(a[0],2) for a in t.lamps[:6]],flush=True)

def impacts(t,events):
    # These are the physical contact times, horizontal world coordinates and impulses
    # of the moving debris. Select a sparse set, otherwise a single collision can be
    # audible once for every point the solver found on one brass piece.
    rng=np.random.default_rng(341029)
    u,x,impulse=events.T
    frames=np.interp(u,fc._T,fc._S)*fc.FPS+1
    valid=np.flatnonzero((frames>=615)&(frames<642)&(impulse>0))
    if len(valid)<128:return
    biggest=valid[int(np.argmax(impulse[valid]))]
    rock=float(frames[biggest])
    if 620<=rock<=634:
        t.markers['rock']=rock
        t.markers['debris']=float(frames[valid].min())
        after=valid[(frames[valid]>rock+2)&(frames[valid]<rock+7)]
        if len(after):t.markers['brass']=float(frames[after[np.argmax(impulse[after])]])
    # Alternate between nearby and distant sounds. The impulse is power-weighted
    # within each time bin and its stereo position follows the camera orbit.
    for start,stop,n in [(617,622,10),(622,628,37),(628,634,34),(634,641,24),(641,647,9),(647,682,8)]:
        rows=np.flatnonzero((frames>=start)&(frames<stop)&(impulse>0))
        if len(rows)<n:continue
        weights=impulse[rows]**.40
        if start>=647:
            bins=np.linspace(start,stop,n+1)
            chosen=[]
            for a,b in zip(bins,bins[1:]):
                rr=rows[(frames[rows]>=a)&(frames[rows]<b)]
                if len(rr):chosen.append(int(rng.choice(rr)))
        else:chosen=rng.choice(rows,n,replace=False,p=weights/weights.sum())
        for i in sorted(chosen,key=lambda j:frames[j]):
            f=float(frames[i])
            pan=float(t.pan(f,[x[i],0.,.035],.95))
            level=float(np.clip(4.*np.log10(impulse[i]/.05),-5.,3.))
            (t.rain if start<647 else t.ticks).append((f,pan,level))
    print('Stage contacts',len(events),'largest',round(rock,4),'rain',len(t.rain),'ticks',len(t.ticks),flush=True)

def hero(t,root):
    path=root/'seats/o2/hero.py'
    if not path.is_file():return
    track(root,path,t)
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    # These are O2's native contact keys, used until events.json arrives.
    values={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and getattr(node.targets[0],'id',None) in ('PP','TT'):
            try:
                raw=node.value
                if isinstance(raw,ast.BinOp) and isinstance(raw.op,ast.Sub) and getattr(raw.left,'id',None)=='T1':
                    values[node.targets[0].id]=fc.phys(t.markers['stop'])-np.array(ast.literal_eval(raw.right.args[0]))
                else:values[node.targets[0].id]=np.array(ast.literal_eval(raw.args[0]))
            except (AttributeError,ValueError,SyntaxError):pass
    if set(values)=={'TT','PP'}:
        path=root/'layout/hero_path.npz'
        curve=None
        if path.is_file():
            track(root,path,t)
            curve=np.load(path)
        for time,xy in zip(values['TT'],values['PP']):
            f=seconds_to_frame(time)
            point=np.r_[xy,.019]
            if curve is not None:
                cached=np.array([np.interp(f,curve['frame'],row) for row in curve['pos'].T])
                if np.linalg.norm(cached-point)<.06:point=cached
            p=float(t.pan(f,point))
            t.hits.append([f,p])
        t.markers.update(bounce=t.hits[0][0],skid=t.hits[-1][0],spin=t.hits[-1][0]+1.3)
        print('Hero contact frames',t.hits,flush=True)

def track_motion(t,burst,ending):
    t.glints=[]
    t.chip_pan=-.38
    t.arc_pan=.39
    t.rain=[]
    t.ticks=[]
    t.nearest=[]
    for lo,hi,path in t.ranges:
        if lo>418:continue
        cache=read_caches(path)
        if 'fall' in cache:glints(t,path,cache,lo,hi)
    b=read_caches(burst)
    if 'fall' in b and 'burst' in b:lamps(t,burst,b)
    if ending!=burst:
        path=read_caches(ending)['burst']/'burst.npz'
        track(ending,path,t)
        # Reuse the full contact cache only when it is the same bake as in the final exposure.
        if sha(path)!=sha(b['burst']/'burst.npz'):
            t.rain=[];t.ticks=[]
            with np.load(path) as data:impacts(t,data['ev'])
    hero(t,ending)
