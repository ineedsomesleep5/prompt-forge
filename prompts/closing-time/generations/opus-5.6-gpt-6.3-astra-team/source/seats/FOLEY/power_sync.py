"""Independent picture check of on/off banks and the flash train on a pinned build.
Register adjacent frames by robust affine fit, then measure signed broad-field and bright
pixel response. This is a screen-space proxy, not a direct test of individual lamps.
"""
from check import *
import cv2
cv2.setNumThreads(1)
from functools import lru_cache
from pathlib import Path
def read(p):return json.loads(p.read_bytes())
def compare(folder):
    @lru_cache(12)
    def frame(f):
        p=folder/f'f{f:04d}.png'
        if not p.is_file():return None
        im=cv2.imread(str(p),cv2.IMREAD_GRAYSCALE)
        if im is None:return None
        if im.shape[1]>768:im=cv2.resize(im,(768,432),interpolation=cv2.INTER_AREA)
        return im
    @lru_cache(None)
    def diff(f,sign):
        a,b=frame(f-1),frame(f)
        if a is None or b is None:return None
        h,w=b.shape
        pts=cv2.goodFeaturesToTrack(a,300,.011,9,blockSize=5)
        xfm=None
        if pts is not None and len(pts)>10:
            track,ok,err=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(23,23),maxLevel=3)
            good=(ok[:,0]>0)&(err[:,0]<23)
            if good.sum()>12:
                xfm,inliers=cv2.estimateAffinePartial2D(pts[good],track[good],ransacReprojThreshold=2.4)
                if xfm is not None and (np.linalg.norm(xfm[:,2])>w*.10 or inliers.sum()<10):xfm=None
        if xfm is not None:
            a=cv2.warpAffine(a,xfm,(w,h),borderMode=cv2.BORDER_REPLICATE)
        gap=(b.astype('f4')-a)*sign
        # Keep the extremes of the field from dominating edge matches.
        gap=gap[6:-6,6:-6]
        mean=float(gap.mean())
        pd=np.percentile(gap,[98.,99.7])
        return float(mean+.115*pd[0]+.036*pd[1]),mean
    return diff
def main(folder):
    qc=SOUND/'qc'
    record=read(qc/'last_build.json');proj=BASE.parents[1]/record['assembly']
    efile=proj/'events.json'
    assert hashlib.sha256(efile.read_bytes()).hexdigest()==record['sources']['events.json']
    positions={r['id']:r for r in read(qc/'placement.json') if r['priority']}
    events=read(efile)['events']
    diff=compare(folder)
    summary=[]
    for e in events:
        if e['type'] not in ('bank','bank_off','flash'):continue
        frame=e['frame'];k=e['id']
        data={f:diff(f,-1 if e['type']=='bank_off' else 1) for f in range(frame-4,frame+5)}
        if not all(data.values()):continue
        pre=np.array([s[0] for f,s in data.items() if f<frame])
        threshold=np.median(pre)+max(1.2,3.7*np.median(np.abs(pre-np.median(pre))))
        peak=max(data,key=lambda f:data[f][0])
        detected=next((f for f,y in data.items() if f>=frame and y[0]>threshold),None)
        ms=positions[k]['onset_ms']
        assert positions[k]['frame']==frame
        row=dict(id=k,frame=frame,visual_proxy=detected,dominant_jump=peak,
            threshold=round(threshold,2),cue_score=round(data[frame][0],2),mean_change=round(data[frame][1],2),direct_ms=ms,
            audio_vs_proxy_frames=round(frame+ms*ct.FPS/1000-detected,3) if detected else None,
            registration_scores='/'.join('%.2f'%s[0] for s in data.values()))
        summary.append(row)
        print(k,frame,'picture',detected,'peak',peak,'cue score',row['cue_score'],'direct',ms)
    if summary:savecsv('cue_images_'+record['version']+'.csv',summary)
if __name__=='__main__':main(Path(sys.argv[1]))
