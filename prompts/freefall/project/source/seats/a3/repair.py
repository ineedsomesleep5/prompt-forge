"""Compare complete rendered plates, then install a reviewed repair, with rollback.
The compare command writes proof images only. No masks or compositing in the film.
"""
import argparse, json, shutil, csv
from a3io import *
import finish, render_final as render, snapshot

STAGE=REVIEW/'spark_repair'
BASE=STAGE/'p4_original'
NEW=STAGE/'rerender'
REPORT=STAGE/'comparison.json'

def verify(root,frame,expected):
    p=f'{frame:04d}'
    s,_=render.check_existing(root/'raw',frame,(1920,1080))
    if s['snapshot']!=expected or s['settings'].get('mode')!='--final':
        raise ValueError(f'Plate {frame} has an unexpected source')
    g=render.load_json(root/'finished/_stamps'/f'{p}.json')
    image=root/'finished'/f'{p}.png'
    if g['sha256']!=sha(image) or g['input']!=s['sha256'] or g['fingerprint']!=s['fingerprint']:
        raise ValueError(f'Grade and source mismatch {frame}')
    if g['grade']!=finish.revision() or g['frame']!=frame:raise ValueError(f'Bad grade {frame}')
    return s,g

def plate_files(ids):
    for n in ids:
        p=f'{n:04d}'
        for suffix in (f'raw/{p}.exr',f'raw/_stamps/{p}.json',f'raw/_thumbs/{p}.png',
                       f'finished/{p}.png',f'finished/_stamps/{p}.json'):
            yield suffix

def compare(ids,lock):
    a,b=(snapshot.verify(snapshot.tree(name))['files'] for name in ('part3',lock))
    changes=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
    if changes!=['seats/a2/air.py']:
        raise ValueError(f'Unexpected new inputs: {changes}')
    bounds=ROOT/'review/a2/spark_bounds.csv'
    rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(bounds.read_text(encoding='utf-8-sig').splitlines())]
    if len(rows)!=35 or sorted({r['frame'] for r in rows})!=ids or {r['spark'] for r in rows}!={0,11,12}:
        raise ValueError('Different particles or frame range')
    report=dict(changes=changes,lock=lock,ids=ids,frames={},bounds=sha(bounds))
    crops=[]
    for n in ids:
        src,dst=ROOT/'frames',NEW
        old,g1=verify(src,n,'part3')
        new,g2=verify(dst,n,lock)
        same=lambda data:{k:v for k,v in data.items() if k!='source'}
        if same(old['settings'])!=same(new['settings']) or old['cycles']!=new['cycles']:
            raise ValueError(f'Render settings changed at {n}')
        name=f'{n:04d}.png'
        left,right=(cv2.imread(str(root/'finished'/name)) for root in (src,dst))
        delta=cv2.absdiff(left,right)
        err=delta.max(axis=2)
        # A little shot noise is expected in independent path-traced samples.
        # Identify deltas large enough to read, and account for smaller halo changes.
        hot=(err>14).astype('uint8')
        s,_,stats,_=cv2.connectedComponentsWithStats(cv2.dilate(hot,np.ones((9,9),'uint8')))
        components=[]
        for x,y,w,h,total in stats[1:]:
            patch=hot[y:y+h,x:x+w]
            count=int(patch.sum())
            if count<10:continue
            components.append(dict(box=list(map(int,(x,y,w,h))),changed=count,peak=int(err[y:y+h,x:x+w].max())))
        components.sort(key=lambda x:-x['changed'])
        outside=cv2.dilate(hot,np.ones((41,41),'uint8'))==0
        row=dict(old=g1['sha256'],new=g2['sha256'],old_linear=old['sha256'],new_linear=new['sha256'],
                 image_pixels=err.size,changed_gt14=int(hot.sum()),changed_gt4=int((err>4).sum()),
                 delta_mean=float(delta.mean()),delta_max=int(err.max()),
                 components=components,away_from_changes_pct=round(100*float(outside.mean()),4),
                 background_mae=round(float(delta[outside].mean()),4) if outside.any() else None)
        target=np.zeros(err.shape,dtype=bool)
        regions=[]
        for r in (r for r in rows if r['frame']==n):
            x,y,x1,y1=[r[k] for k in ('x0','y0','x1','y1')]
            target[y:y1,x:x1]=True
            part=err[y:y1,x:x1]
            regions.append(dict(particle=r['spark'],peak=int(part.max()),pixels_gt14=int((part>14).sum())))
        away=~target
        y,x=np.unravel_index((err*away).argmax(),err.shape)
        tile=cv2.boxFilter((delta.mean(axis=2)*away).astype('f'),-1,(48,48))
        row['outside_projected_sparks']=dict(max=int(err[away].max()),max_xy=[int(x),int(y)],
            mae=round(float(delta[away].mean()),5),p999=round(float(np.percentile(err[away],99.9)),3),
            pixels=int(away.sum()),pixels_gt4=int((err[away]>4).sum()),pixels_gt14=int((err[away]>14).sum()),
            max_48px_mean=round(float(tile.max()),4))
        row['within_projected_sparks']=regions
        if n in [427,428,431]:
            x,y=(750,526) if n!=431 else (290,725)
            crops.append(np.hstack([im[y:y+350,x:x+450] for im in (left,right,cv2.convertScaleAbs(delta,alpha=2.))]))
        report['frames'][n]=row
        print(n,'changed >14 codes:',row['changed_gt14'],'largest patch:',components[:4],
              'background',row['away_from_changes_pct'],'% MAE',row['background_mae'])
        delta_image=cv2.convertScaleAbs(delta,alpha=3.)
        layout=np.vstack([cv2.resize(img,(880,495),interpolation=cv2.INTER_AREA) for img in (left,right,delta_image)])
        if not cv2.imwrite(str(STAGE/f'review_{name}'),layout):raise OSError('comparison')
    if not cv2.imwrite(str(STAGE/'spark_detail.png'),np.vstack(crops)):raise OSError('detail')
    print('Only changed input:',changes)
    for key in ('mae','max','p999','pixels_gt14','max_48px_mean'):
        print(key,max((row['outside_projected_sparks'][key],n) for n,row in report['frames'].items()))
    save_json(REPORT,report)

def atomic_copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    tmp=dst.with_name('.repair_'+dst.name+'.tmp')
    shutil.copyfile(src,tmp)
    if sha(tmp)!=sha(src):raise ValueError('Copy mismatch '+str(src))
    tmp.replace(dst)

def publish(ids,lock):
    report=render.load_json(REPORT)
    if sha(ROOT/'review/a2/spark_bounds.csv')!=report['bounds']:raise ValueError('Bounds changed')
    if report['ids']!=ids or report['lock']!=lock:raise ValueError('Wrong comparison')
    if not all((FINISHED/f'{i:04}.png').is_file() for i in range(1,721)):raise ValueError('Complete initial film first')
    for n in ids:
        row=report['frames'][str(n)]
        a,old=verify(ROOT/'frames',n,'part3')
        b,new=verify(NEW,n,lock)
        if (a['sha256'],b['sha256'],old['sha256'],new['sha256'])!=(row['old_linear'],row['new_linear'],row['old'],row['new']):
            raise ValueError('Stale comparison')
    files=list(plate_files(ids))
    for rel in files:
        dst=BASE/rel
        if dst.exists() and sha(dst)!=sha(ROOT/'frames'/rel):raise ValueError('Do not overwrite originals')
        atomic_copy(ROOT/'frames'/rel,dst)
    # The driver records log basenames for later inspection alongside the images.
    for f in (NEW/'raw/_logs').iterdir():
        if f.is_file():atomic_copy(f,RAW/'_logs'/f.name)
    try:
        for rel in files:atomic_copy(NEW/rel,ROOT/'frames'/rel)
        for n in ids:verify(ROOT/'frames',n,lock)
    except BaseException:
        for rel in files:atomic_copy(BASE/rel,ROOT/'frames'/rel)
        raise
    print('Installed complete source and finished plates',ranges(ids),'after archiving originals in',BASE)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('compare','publish'))
    p.add_argument('frames')
    p.add_argument('--lock',default='spark')
    a=p.parse_args()
    ids=frames(a.frames)
    if ids!=list(range(418,432)):raise ValueError('Use only the approved spark repair frames')
    (compare if a.action=='compare' else publish)(ids,a.lock)