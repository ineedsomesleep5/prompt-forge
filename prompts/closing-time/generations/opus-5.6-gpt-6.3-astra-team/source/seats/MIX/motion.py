"""Measure escalator timing from tread edges, with no supplied motion curve.

Rectify the inclined part of the track through the current lens. Estimate the
pitch phase of the yellow edge across all resolvable steps by averaging their
vertical colour response. Compare the measured turning points with the sounds.
"""
from picture import *
sys.path.insert(0,str(ROOT/'seats'/'MACHINES'))
import drive_chain as path

div=240
def lattice():
    # The only inputs from MACHINES are the static chain pitch, inclination
    # and deck dimensions. No call to drive_chain.motion or to a baked key.
    lower=path.flat+path.arc
    upper=lower+path.slope
    k0=int(np.ceil(lower/path.pitch))
    k1=int(np.floor(upper/path.pitch))
    stations=(np.arange(k0*div,k1*div)/div)*path.pitch
    xx,zz,ang=np.array([path.track(s) for s in stations]).T
    Y=np.linspace(-.355,.355,21)[None,:]+ct.ESC_Y_UP
    p=np.stack(np.broadcast_arrays((xx-.18)[:,None],Y,(zz+.01)[:,None]),axis=2)
    return p
def phase(img,cam,f,grid):
    h,w=img.shape[:2]
    q=cam['frames'][f-1]
    rot=Rotation.from_quat(np.roll(q['quat'],-1))
    x,y,z=rot.inv().apply((grid-q['pos']).reshape((-1,3))).T
    scale=q['lens']/cam['sensor']*w/-z
    u=(w*.5+x*scale).reshape(grid.shape[:2])
    v=(h*.5-y*scale).reshape(grid.shape[:2])
    step_px=abs(np.gradient(v,axis=0))*div
    valid=(u>=4)&(u<w-4)&(v>=4)&(v<h-4)&(z.reshape(u.shape)<0)&(step_px>=h/37)
    support=valid.all(axis=1).reshape(-1,div).all(axis=1)
    if support.sum()<2:return None
    # Bright ochre edge against skirting and dusty grey steel.
    bands=cv2.remap(img,u.astype(F),v.astype(F),cv2.INTER_LINEAR).astype(F)
    b,g,r=bands.transpose((2,0,1))
    edge=(.75*r+.25*g-b)+.29*g
    trace=np.median(edge,axis=1).reshape(-1,div)[support]
    contrast=trace-np.median(trace,axis=1)[:,None]
    score=np.mean(contrast/np.maximum(8,np.std(trace,axis=1)[:,None]),axis=0)
    sm=ndimage.gaussian_filter1d(score,3.5,mode='wrap')
    k=int(np.argmax(sm))
    q=sm[[k-1,k,(k+1)%div]]
    fine=.5*(q[0]-q[2])/(q[0]-2*q[1]+q[2]+1.e-10)
    return float((k+fine)/div),int(support.sum()),float(sm[k]/max(np.std(sm),1e-8))

def measure_motion(folder,tag):
    files=index_frames(folder)
    timeline,cam,pinned=matching_timeline(print_info())
    ev={e['id']:e['frame'] for e in timeline}
    start,jam,slip,run=[ev['ESC_'+i] for i in ('START','JAM','SLIP','RUN')]
    src={r['id']:r for r in placements() if r['priority']}
    frames=[k for k in range(start-8,run+23) if k in files]
    grid=lattice()
    reverse=grid.copy()
    reverse[:,:,1]+=ct.ESC_Y_DOWN-ct.ESC_Y_UP
    records=[]
    return_side={}
    for f in frames:
        img=cv2.imread(str(files[f]))
        if img is None:continue
        m=phase(img,cam,f,grid)
        if m is None:continue
        records.append([f,*m])
        down=phase(img,cam,f,reverse)
        if down is not None:return_side[f]=down
    if len(records)<4:
        print('Too few measurable moving tread frames')
        return
    phi=np.unwrap(np.array([r[1] for r in records])*TAU)/TAU
    mm=phi*path.pitch*1000
    pre=[v for v,r in zip(mm,records) if r[0]<start]
    mm-=np.median(pre if pre else mm[:2])
    measured={r[0]:round(float(v),3) for r,v in zip(records,mm)}
    detail={str(r[0]):dict(edge_mm=round(float(v),3),treads=r[2],contrast=round(r[3],3)) for r,v in zip(records,mm)}
    # Both escalators share one drive. The return moves the opposite way.
    # The half-difference cancels common camera errors. Keep both independent
    # measurements, including any first-threshold difference at low resolution.
    up_pre=np.asarray(pre)-np.median(pre) if pre else []
    up_jitter=float(np.std(up_pre)) if pre else None
    up_first=next((i for i in range(start-4,start+6) if up_jitter is not None and
        i in measured and measured[i]>max(2.5,3*up_jitter)),None)
    paired=False
    if len(return_side)==len(records) and len(pre)>=5:
        down_mm=np.unwrap(np.array([return_side[r[0]][0] for r in records])*TAU)*path.pitch*1000/TAU
        down_mm-=np.median(down_mm[:len(pre)])
        dual=.5*(mm-down_mm)
        for r,down,up,v in zip(records,down_mm,mm,dual):
            detail[str(r[0])].update(ascending_mm=round(float(up),3),descending_mm=round(float(down),3),
                edge_mm=round(float(v),3),descending_treads=return_side[r[0]][1])
        measured={r[0]:round(float(v),3) for r,v in zip(records,dual)}
        pre=dual[:len(pre)].tolist()
        paired=True
    selected={}
    for key in ('ESC_START','ESC_JAM','ESC_SLIP','ESC_RUN'):
        f=ev[key]
        window={i:measured[i] for i in range(f-4,f+6) if i in measured}
        visual=None
        if len(window)>=8:
            if key=='ESC_JAM':visual=max(window,key=window.get)
            elif key=='ESC_RUN':visual=min(window,key=window.get)
            elif key=='ESC_SLIP':
                # First unambiguous retreat relative to the nearly stopped chain.
                base=np.median([v for i,v in window.items() if i<f])
                visual=next((i for i in window if window[i]<base-3.5),None)
            elif pre:
                jitter=np.std(pre)
                visual=next((i for i in window if window[i]>max(jitter*3,2.5)),None)
        ms=src[key]['onset_ms'] if key in src else None
        lag=round(f-visual+ms*.001*ct.FPS,3) if visual is not None and ms is not None else None
        selected[key]=dict(frame=f,first_or_turning_frame=visual,onset_ms=ms,audio_minus_picture_f=lag,region=window)
    result=dict(assembly_inputs=pinned,observed_steps=detail,events=selected,pre_roll_count=len(pre),
        jitter_mm=round(float(np.std(pre)),3) if pre else None,
        paired=paired,ascending_first=up_first,ascending_jitter_mm=up_jitter,
        note='Measured from yellow edge phase in the rendered image, relative to the pre-roll median. When complete, use half the difference between the two opposite drives to reduce common camera error. Start and slip are gradual, jam is the crest and restart the trough. Camera, antialiasing, tread debris and partial motion blur contribute uncertainty.')
    writejson(QC/(tag+'_motion.json'),result)
    print(len(records),'frames. Pre-roll jitter',result['jitter_mm'],'mm')
    for key,item in selected.items():print(key,item)
    return result
if __name__=='__main__':measure_motion(Path(sys.argv[1]).resolve(),sys.argv[2])
