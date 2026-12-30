"""Polar photometry of the shutdown, using the photographed liquid surface.

A change in reflection cannot prove a particular physical cause. Keep this
report independent of lamp timing and never count it as a lamp detection.
"""
from picture import *
sys.path.insert(0,str(ROOT/'seats'/'TABLE'))
import cupgeo as cup

def patch(img,f,cam):
    # Measure on the far part of the surface so the near lip cannot cover it.
    # Origin and radial reference are in millimetres in the TABLE assembly.
    base=np.array(ct.CUP)+np.array([.0045,-.003,1.])*cup.LEVEL*.001
    radius=float(cup.rinner(cup.LEVEL))
    alpha=np.linspace(np.pi*.525,np.pi*1.475,91)
    rr=np.linspace(.4,radius-1.25,60)[:,None]
    xx=1.8+np.cos(alpha)*rr
    yy=-1.1+np.sin(alpha)*rr
    offsets=np.concatenate((xx[:,:,None],yy[:,:,None],np.zeros_like(xx[:,:,None])),axis=2)
    q=cam['frames'][f-1]
    r=Rotation.from_quat(np.roll(q['quat'],-1))
    z=(base+offsets*.001-q['pos']).reshape((-1,3))
    local=r.inv().apply(z)
    X,Y,Z=local.T
    h,w=img.shape[:2]
    sc=q['lens']/cam['sensor']*w/-Z
    u=(w*.5+X*sc).reshape(xx.shape)
    v=(h*.5-Y*sc).reshape(xx.shape)
    good=(u>1)&(u<w-2)&(v>1)&(v<h-2)&(np.hypot(xx,yy)<radius-1.2)
    patch=cv2.remap(img,u.astype(F),v.astype(F),cv2.INTER_LINEAR)
    full=patch.astype(F)@np.array([.114,.587,.299],F)
    full[~good]=np.nan
    return dict(y=full,radius_mm=rr[:,0],visible=float(good.mean()),span_xy=[float(np.ptp(p)) for p in (u,v)])

def measure_surface(folder,tag):
    index=index_frames(folder)
    timeline,cam,pinned=matching_timeline(print_info())
    events=[e for e in timeline if e['type']=='ring']
    if not events:return
    first=events[0]['frame'];last=events[-1]['frame']
    f0=first-8
    f1=min(ct.F_END,last+20)
    measurements={}
    for f in range(f0,f1+1):
        if f not in index:continue
        img=cv2.imread(str(index[f]))
        if img is None:continue
        measurements[f]=patch(img,f,cam)
    if not measurements:
        print('No liquid close-up frames in this set yet')
        return
    area=next(iter(measurements.values()))['radius_mm']
    length=len(area)
    surface=np.full((length,f1-f0+1),np.nan,F)
    values={}
    for f,row in measurements.items():
        if f-1 not in measurements:continue
        d=row['y']-measurements[f-1]['y']
        if np.isfinite(d).mean()<.40:continue
        # Remove a change of the entire image, preserving a local reflection.
        d=np.abs(d-np.nanmedian(d))
        profile=np.nanpercentile(d,78,axis=1)
        surface[:,f-f0]=profile
        outer=profile[(area>=float(cup.rinner(cup.LEVEL))*.68)&(area<float(cup.rinner(cup.LEVEL))*.96)]
        values[f]=dict(outer=float(np.nanmean(outer)),surface=float(np.nanmean(profile)),
            projected_px=[round(v,2) for v in row['span_xy']],visible_fraction=round(row['visible'],3))
    direct={r['id']:r for r in placements() if r['priority']}
    results=[]
    for e in events:
        f=e['frame']; key=e['id']
        if f not in values:continue
        data={k:values[k]['outer'] for k in range(f-6,f+6) if k in values}
        before=np.array([data[k] for k in range(f-6,f-1) if k in data])
        if len(before)<4:continue
        baseline=float(np.median(before))
        threshold=baseline+max(1.6,2.8*1.4826*float(np.median(abs(before-baseline))))
        candidate=next((k for k in range(f-1,f+6) if k in data and data[k]>=threshold),None)
        delay=direct.get(key,{}).get('onset_ms')
        signed=round(f-candidate+ct.FPS*delay/1000,3) if candidate and delay is not None else None
        results.append(dict(id=key,frame=f,onset_ms=delay,first_candidate=candidate,
            audio_minus_picture_f=signed,projected_px=values[f]['projected_px'],
            baseline=round(baseline,2),threshold=round(threshold,2),luma_change={k:round(v,2) for k,v in data.items()}))
    samples=[r for r in results if r['first_candidate'] is not None]
    outside=[r['id'] for r in samples if abs(r['audio_minus_picture_f'])>1]
    report=dict(tag=tag,first=f0,last=f1,mix=print_info()['version'],frames=len(measurements),matched_common_timeline=pinned,
        total=len(events),observed=len(results),candidates=len(samples),inspect=outside,events=results,
        note='Local absolute change in rectified far half of coffee surface after removing the median lighting delta. Camera motion, steam, grain and lamp reflections can affect this test. Missing or weak evidence is inconclusive.')
    np.savez_compressed(QC/(tag+'_polar.npz'),surface=surface,area=area,events=[e['frame'] for e in events],first=f0)
    writejson(QC/(tag+'_coffee.json'),report)
    print('Coffee surface',len(measurements),'frames,',len(samples),'candidate changes of',len(results),'observed, inspect',outside)
    for r in results:print(r['id'],r['frame'],r['first_candidate'],r['audio_minus_picture_f'],r['projected_px'])
    if np.isfinite(surface).any():
        graph(surface,area,events,tag,f0,report['mix'])
    return report

def graph(surface,area,ev,tag,f0,mix):
    sx=8;sy=4;left=78;top=108
    w,h=surface.shape[1]*sx,surface.shape[0]*sy
    base='#0e1a1c'
    im=Image.new('RGB',(left+w+28,top+h+116),base)
    draw=ImageDraw.Draw(im)
    def label(x,y,s,size=14,color='#dce4df',anchor='la'):
        draw.text((x,y),s,font=ImageFont.load_default(size),fill=color,anchor=anchor)
    label(left,19,'CLOSING TIME   /   Coffee surface motion',23)
    label(left+w,26,tag+'   /   '+mix,15,'#8cd7cb','ra')
    label(left,55,'First difference in luma after camera correction    /    nearest edge of the cup excluded',14,'#afbfc3')
    high=max(1,float(np.nanpercentile(surface,97)))
    v=np.clip(np.nan_to_num(surface,nan=0)/high,0,1)**.68
    ramp=np.array([[18,31,36],[27,74,83],[60,163,156],[187,222,176],[255,196,101]])
    rgb=np.stack([np.interp(v,np.linspace(0,1,5),ramp[:,j]) for j in range(3)],axis=2)
    rgb[~np.isfinite(surface)]=[12,17,19]
    im.paste(Image.fromarray(rgb.astype('uint8')).resize((w,h),Image.Resampling.NEAREST),(left,top))
    for e in ev:
        x=left+(e['frame']-f0)*sx+sx//2
        label(x,top-21,'f'+str(e['frame']),12,'#ffc682','ma')
        draw.line((x,top-6,x,top+h+7),fill='#ffdeaa')
    for r in range(0,37,6):
        y=top+int(np.argmin(abs(area-r)))*sy
        label(left-10,y,'%d mm'%r,12,'#b5bebe','rm')
    label(left,top+h+21,'Vertical lines mark ring cues. The top row is near the centre and the bottom row is near the wall.',14)
    label(left,top+h+46,'Colour saturates at %.1f luma units. Dark columns indicate missing frames. Steam and reflections can also cause changes.'%high,13,'#b5bebe')
    label(left,top+h+72,'A moving highlight is supporting evidence only. Optical measurements in this graph.',13,'#b5bebe')
    im.save(QC/(tag+'_coffee.png'))
if __name__=='__main__':measure_surface(Path(sys.argv[1]).resolve(),sys.argv[2])
