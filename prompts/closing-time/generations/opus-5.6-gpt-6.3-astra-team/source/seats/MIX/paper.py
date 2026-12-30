"""Look for a local visible change at the paper sound without confusing it with coffee motion."""
from coffee import *

def pixels(cam,f,image,mid):
    s,z=np.meshgrid(np.linspace(-4.5,4.5,24),np.linspace(12.,77.,104))
    phi=mid+s/34.
    rel=(phi-cup.SEAM)%(2*np.pi)/(2*np.pi)
    q=np.clip(((1.-rel)*213.-cup.LAP+1.5)/3.,0.,1.)
    lap=cup.STEP*(1.-q*q*(3.-2.*q))
    lap=np.where(rel<.0012,cup.STEP*(1.-np.clip(rel/.0012,0.,1.))**2,lap)
    r=cup.router(z)+lap
    x,y,z=cup.deform(r*np.cos(phi),r*np.sin(phi),z)
    xyz=np.stack((x,y,z),axis=-1)*.001+np.array(ct.CUP)
    rec=cam['frames'][f-1]
    local=Rotation.from_quat(np.roll(rec['quat'],-1)).inv().apply(xyz.reshape(-1,3)-np.array(rec['pos']))
    xx,yy,zz=local.T
    scale=image.shape[1]*rec['lens']/cam['sensor']/-zz
    u=(image.shape[1]*.5+xx*scale).reshape(z.shape)
    v=(image.shape[0]*.5-yy*scale).reshape(z.shape)
    assert (u>=0.).all() and (v>=0.).all() and (u<image.shape[1]-1).all() and (v<image.shape[0]-1).all()
    values=cv2.remap(image,u.astype(F),v.astype(F),cv2.INTER_LINEAR).astype(F)
    return values@np.array([.114,.587,.299],F),[round(float(a),2) for a in [u.min(),u.max(),v.min(),v.max()]]
def monitor(folder,tag):
    images=index_frames(folder)
    events,cam,ref=matching_timeline(print_info())
    cue=next(e for e in events if e['id']=='CUP_PAPER')
    f0=cue['frame'];end=cue['end']
    onset=next(p for p in placements() if p['id']==cue['id'] and p['priority'])
    assert onset['frame']==f0
    values={}; bbox={}
    for f in range(f0-10,end+5):
        if f not in images:continue
        img=cv2.imread(str(images[f]))
        a,b=pixels(cam,f,img,cup.SEAM)
        c,_=pixels(cam,f,img,cup.SEAM-np.radians(68.))
        values[f]=[a,c]
        bbox[f]=b
    if f0 not in values or not all(f in values for f in range(f0-10,end)):return
    rows={}
    for f in sorted(values):
        if f-1 not in values:continue
        d=np.abs(np.array(values[f])-np.array(values[f-1]))
        q=np.percentile(d,80,axis=(1,2))
        rows[f]=dict(seam_p80=round(float(q[0]),3),front_p80=round(float(q[1]),3),
                     excess=round(float(q[0]-q[1]),3),seam_bbox_xy=bbox[f])
    baseline=np.array([r['excess'] for f,r in rows.items() if f<f0])
    med=np.median(baseline)
    threshold=float(med+max(1.5,3.0*1.4826*np.median(abs(baseline-med))))
    candidates=[k for k,v in rows.items() if f0-1<=k<end and v['excess']>=threshold]
    out=dict(audio=print_info()['version'],event=f0,end_exclusive=end,
        direct_ms=onset['onset_ms'],assembly_inputs=ref,threshold=round(threshold,3),
        at_event=rows[f0]['excess'],candidates=candidates,
        scope='Absolute luma change (80th percentile, 8-bit) on two 9 by 65 mm projected wall strips. The seam minus the control strip is compared with the nine preceding changes. A highlight, steam or parallax can create a hit. No inferred animation of the paper from this test.',frames=rows)
    print({k:v for k,v in out.items() if k not in ('frames','scope')})
    writejson(QC/(tag+'_paper.json'),out)

if __name__=='__main__':monitor(Path(sys.argv[1]).resolve(),sys.argv[2])
