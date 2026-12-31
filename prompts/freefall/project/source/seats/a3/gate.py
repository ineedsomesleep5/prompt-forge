"""Measure a graded sequence at native resolution, before publishing the final audit."""
from a3io import *
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from picture_qc import Tracker,measure
from freefall_common import tonemap

def summary(src,dst,ids):
    tracker=Tracker(dst,(1920,1080),print,False)
    data={}
    def get(n):
        raw=src/f'{n:04d}.exr'
        plate=dst/f'{n:04d}.png'
        im=read(plate)
        validate(im,(1920,1080),True)
        luma=cv2.transform(im,np.array([[.2126,.7152,.0722]],np.float32))
        thumb=cv2.resize(luma,(320,180),interpolation=cv2.INTER_AREA)
        rec,_=measure(raw,(1920,1080))
        y=read(raw)
        ref=tonemap(y[::3,::3])*255.
        err=im[::3,::3].astype('f')-ref
        levels=np.percentile(luma,[1,5,50,90,99]).tolist()
        return n,rec,thumb,dict(mean=round(luma.mean(),2),percentiles=levels,
          hot_pct=round(100.*np.mean(luma>245),3),white_pct=round(100.*np.mean(np.min(im,axis=-1)>250),3),
          black_pct=round(100.*np.mean(luma<=4),3),mean_colour_change=np.mean(err,axis=(0,1)).round(3).tolist(),
          mean_abs_change=round(float(np.mean(np.abs(err))),3))
    with ThreadPoolExecutor(3) as pool:
        for n,rec,tiny,stats in pool.map(get,ids):
            tracker.add(n,rec,tiny)
            data[n]=stats
    audit=tracker.save()
    result={'grade':data,'review':audit['alerts'],'flow':audit['between'],'raw':audit['frames']}
    save_json(dst/'inspection.json',result)
    buckets=ranges(ids).split(',')
    for group in buckets:
        rows=frames(group)
        avg=lambda key:round(float(np.mean([data[x][key] for x in rows])),3)
        pairs=[tracker.pairs[n] for n in rows[1:]]
        score=max([x['residual'] for x in pairs] or [0])
        print(group,'luma',avg('mean'),'hot',avg('hot_pct'),'white',avg('white_pct'),
              'black',avg('black_pct'),'grade mean difference',avg('mean_abs_change'),'max motion residual',score)
    print('Review',tracker.alerts)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=local)
    p.add_argument('graded',type=local)
    p.add_argument('ids')
    a=p.parse_args()
    summary(a.source,a.graded,frames(a.ids))
