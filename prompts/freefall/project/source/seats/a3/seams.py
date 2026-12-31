"""Check the locked cameras, clocks and visible geometry across each assembly boundary.
Uses separate interpreters so motion cannot cache data from the wrong snapshot.
"""
import sys, json, argparse, subprocess, os
from pathlib import Path

if len(sys.argv)>1 and sys.argv[1]=='--extract':
    root=Path(sys.argv[2])
    target=Path(sys.argv[3])
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
    sys.path[:0]=[str(root/'common'),str(root/'seats/o2')]
    import numpy as np
    import freefall_common as clock
    import motion
    clock.low_priority()
    info={}
    for n in (170,171,336,337,417,418,431,432,440,441,599,600):
        t=float(clock.phys(n))
        p,q,s=motion.state(t)
        pieces=np.column_stack([p,q,s]).astype('f')
        match=motion.shards(t)
        if match is not None:
            pieces=np.vstack([pieces,np.column_stack(match[:3]).astype('f')])
        info[f'f{n}']=pieces
        info[f't{n}']=np.float64(t)
        info[f'lamps{n}']=motion.lamp_level(t)
    info['kind']=np.r_[motion.T['kind'],motion.shard_info()['kind']]
    np.savez(target,**info)
    raise SystemExit(0)

from a3io import *
from picture_qc import align
import snapshot

def project(pos,cam):
    m=np.array(cam['matrix'])
    points=(pos-m[:3,3])@m[:3,:3]
    depth=-points[:,2]
    xy=points[:,:2]*(1920*cam['lens']/36)/np.maximum(.0001,depth[:,None])
    return xy,(depth>.002)&np.all(abs(xy)<np.array([990,570]),axis=1)

def pose(n,frames,caches):
    a,b=[c[n-1] for c in frames]
    points=[c[f'f{n}'] for c in caches]
    clock=[float(c[f't{n}']) for c in caches]
    brightness=[x[f'lamps{n}'] for x in caches]
    row=dict(max_lamp_delta=float(np.max(np.abs(brightness[0]-brightness[1]))),clock_delta_s=abs(clock[0]-clock[1]),
        cam_max=float(np.max(abs(np.array(a['matrix'])-b['matrix']))),
        focus_delta_mm=round(float(1000.*abs(a['focus']-b['focus'])),5),
        lens_delta_mm=abs(a['lens']-b['lens']),camera_equal=a==b)
    if points[0].shape!=points[1].shape:
        return dict(row,scene_changed='Different row counts')
    pix=[project(p[:,:3],cam) for p,cam in zip(points,(a,b))]
    visible=[info[1]&(p[:,7]>0.) for info,p in zip(pix,points)]
    any_visible=visible[0]|visible[1]
    common=visible[0]&visible[1]
    if not common.any():return dict(row,visible=0)
    xyz=np.linalg.norm(points[0][:,:3]-points[1][:,:3],axis=1)
    distance=np.linalg.norm(pix[0][0]-pix[1][0],axis=1)
    q1,q2=[p[:,3:7] for p in points]
    rotation=np.minimum(np.linalg.norm(q1-q2,axis=1),np.linalg.norm(q1+q2,axis=1))
    row.update(visible=int(common.sum()),visibility_changed=int(np.sum(visible[0]^visible[1])),
        kind_changed=int(np.sum((caches[0]['kind']!=caches[1]['kind'])&any_visible)),
        moved_gt_half_px=int(np.sum(common&(distance>.5))),max_px=round(float(distance[common].max()),3),
        p99_px=round(float(np.percentile(distance[common],99)),3),
        max_mm=round(float(xyz[common].max()*1000),4),
        rotated=int(np.sum(common&(rotation>.002))),
        resized=int(np.sum(common&(abs(points[0][:,7]-points[1][:,7])>.0001))))
    return row

def exact_transition(n):
    files=[FINISHED/f'{k:04d}.png' for k in [n,n+1]]
    if not all(p.is_file() for p in files):return None
    a,b=[read(p) for p in files]
    for x in (a,b):validate(x,(1920,1080),True)
    luma=[cv2.transform(im,np.asarray([[.2126,.7152,.0722]],dtype='f')) for im in (a,b)]
    light=[float(np.mean((y.astype('f')/255.)**2.2)) for y in luma]
    level=np.log2(max(1e-7,light[1])/max(1e-7,light[0]))
    return dict(pair=[n,n+1],size=[1920,1080],means=[round(float(y.mean()),3) for y in luma],
       linear_display_mean_stops_change=round(float(level),4),
       mean_absolute_luma_change_8bit=round(float(np.mean(cv2.absdiff(*luma))),3),
       mean_rgb_change_8bit=(b.mean((0,1))-a.mean((0,1))).round(3).tolist(),
       white_pct=[round(float(np.mean(y>249)*100),3) for y in luma],
       black_pct=[round(float(np.mean(y<=3)*100),3) for y in luma],
       sha256=[sha(p) for p in files])

def plates(n):
    files=[FINISHED/f'{k:04d}.png' for k in range(n-3,n+5)]
    if not all(f.is_file() for f in files):return None
    images=[cv2.resize(read(f),(320,180),interpolation=cv2.INTER_AREA) for f in files]
    y=[cv2.transform(im,np.asarray([[.2126,.7152,.0722]],dtype='f')) for im in images]
    pairs=[]
    for j in range(1,len(images)):
        p,q=images[j-1],images[j]
        e,mt,share,mag=align(y[j-1],y[j])
        pairs.append(dict(frame=n-3+j,delta_8bit=round(float(y[j].mean()-y[j-1].mean()),3),
         delta_fstop=round(float(2.2*np.log2((y[j].mean()+.5)/(y[j-1].mean()+.5))),4),
         delta_rgb=(q.mean((0,1))-p.mean((0,1))).round(3).tolist(),
         residual=round(e,4),motion=round(mag,3)))
    rgb=np.vstack([np.hstack(images[:4]),np.hstack(images[4:])])
    cv2.imwrite(str(REVIEW/f'join_{n}.png'),cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
    return dict(transition=pairs[3],neighbourhood=pairs)

def main(a):
    folders=[snapshot.tree(k) for k in (a.first,a.second)]
    data=[]
    cameras=[]
    for folder in folders:
        path=HERE/'test'/('seams_'+folder.name+'.npz')
        subprocess.run([sys.executable,str(Path(__file__).resolve()),'--extract',str(folder),str(path)],check=True)
        data.append(np.load(path))
        cameras.append(json.loads((folder/'layout/camera.json').read_text(encoding='utf-8-sig'))['frames'])
    scene={}
    for n in a.joins:
        row={k:pose(k,cameras,data) for k in [n,n+1]}
        key=lambda r:max([item.get(r,0) for item in row.values()])
        pixel=plates(n)
        print(n,'cam',key('cam_max'),'focus mm',key('focus_delta_mm'),'lens mm',key('lens_delta_mm'),
            'change',key('visibility_changed'),'moved',key('moved_gt_half_px'),'rotated',key('rotated'),
            'p99',key('p99_px'),'max',key('max_px'),'grade',pixel and pixel['transition'])
        detail=exact_transition(n)
        if detail:print('Native',n,detail['means'],'delta stops',detail['linear_display_mean_stops_change'])
        scene[n]=dict(boundary=row,grade=pixel,native=detail)
    save_json(a.report,dict(first=a.first,second=a.second,seams=scene))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first')
    parser.add_argument('second')
    parser.add_argument('--report',type=local,default=REVIEW/'seams.json')
    parser.add_argument('--joins',type=int,nargs='+',default=[170,336,440,599],choices=[170,336,417,431,440,599])
    main(parser.parse_args())
