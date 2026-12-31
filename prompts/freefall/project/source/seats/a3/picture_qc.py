"""Spatial and temporal quality checks independent of Blender. Detect lost shader tiles,
missing or damaged plates, duplicates and abrupt residual changes after camera motion.
"""
from a3io import *
from freefall_common import tonemap
import json

def measure(path,size):
    rgb=read(path)
    signature=validate(rgb,size)
    # Undamaged glazed facets can have almost black values. Use exact zeros for tile faults.
    mask=((rgb[...,0]==0)&(rgb[...,1]==0)&(rgb[...,2]==0)).astype(np.uint8)
    total=cv2.countNonZero(mask)
    w,h=size
    tiny=cv2.resize(tonemap(rgb[::2,::2]),(320,180),interpolation=cv2.INTER_AREA)
    thumb=cv2.transform(cv2.convertScaleAbs(tiny,alpha=255.),np.array([[.2126,.7152,.0722]],dtype='f'))
    issues=[]
    largest=0
    box=None
    if total>max(10,w*h//12000):
        _,_,stats,_=cv2.connectedComponentsWithStats(mask,connectivity=8)
        x,y,bw,bh,largest=map(int,stats[1:][stats[1:,4].argmax()])
        box=[x,y,bw,bh]
        if largest>max(60,w*h//1600) or total>w*h*.008:issues.append('black_patch')
        # Plain rectangular missing tiles have a very high exact-zero fill fraction.
        if largest>.976*bw*bh and min(bw,bh)>=10 and largest>max(w*h*.003,220):
            raise ValueError(f'Dead rectangular tile {box}, {largest} pixels exactly zero')
        if total>.90*w*h:raise ValueError('Over 90 percent exact RGB zero')
    if thumb.mean()<3 or np.count_nonzero(thumb>20)<len(thumb)*.25:issues.append('very_dark')
    if thumb.mean()>243 or np.count_nonzero(thumb<220)<len(thumb)*.5:issues.append('very_bright')
    if np.std(thumb)<1.:issues.append('flat')
    stats=dict(sha256=sha(path),rgb=signature,bytes=path.stat().st_size,zero=total,area=largest,box=box,
               mean=round(float(thumb.mean()),3),dark=round(float(np.mean(thumb<=4)),5),
               p95=int(np.percentile(thumb,95)),issues=issues)
    return stats,thumb

uy,ux=np.mgrid[:180,:320].astype('f')
def align(a,b):
    """Inverse flow warps the previous frame into the next. Use a small uncertainty band
    around the projected location for fast specular glints and disocclusion.
    """
    flow=cv2.calcOpticalFlowFarneback(b,a,None,.5,4,19,3,5,1.1,0)
    x=ux+flow[...,0]
    y=uy+flow[...,1]
    valid=(x>=1)&(x<=318)&(y>=1)&(y<=178)
    warped=cv2.remap(a,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    er=cv2.erode(warped,np.ones((3,3),np.uint8))
    di=cv2.dilate(warped,np.ones((3,3),np.uint8))
    error=np.minimum(cv2.absdiff(a,b),cv2.subtract(er,b)+cv2.subtract(b,di)).astype('f')
    error[~valid]=0.
    tiles=error.reshape(9,20,16,20).mean((1,3))
    return float(error.mean()),float(tiles.max()),float(np.mean(error>26)),float(np.percentile(np.linalg.norm(flow,axis=-1),65))

def compare(a,b,sa,sb,pixels):
    mean,maximum,share,flow=align(a,b)
    raw=float(cv2.absdiff(a,b).mean())
    step=float(b.mean()-a.mean())
    loss=abs(sb['zero']-sa['zero'])/pixels
    alerts=[]
    if loss>.003:alerts.append('black_change')
    if abs(step)>29 or (mean>12 and share>.135) or (maximum>98 and mean>3.75):alerts.append('motion_residual')
    if raw<.045:alerts.append('static')
    return dict(raw=round(raw,4),delta=round(step,3),residual=round(mean,4),
                max_tile=round(maximum,3),share=round(share,4),motion=round(flow,3),issues=alerts)

class Tracker:
    def __init__(self,folder,size,reporter,write=True):
        self.folder=folder
        self.thumbdir=folder/'_thumbs'
        self.size=size
        self.images={}
        self.records={}
        self.pairs={}
        self.alerts={}
        self.seen={}
        self.status=reporter
        self.write=write
        if write:self.thumbdir.mkdir(parents=True,exist_ok=True)

    def alert(self,n,keys):
        if not keys:return
        keys=[k for k in keys if k not in self.alerts.get(n,[])]
        if keys:
            self.status('REVIEW',n,','.join(keys))
            self.alerts.setdefault(n,[]).extend(keys)
            if self.write:save_json(self.folder/'_alerts.json',self.alerts)

    def add(self,n,rec,im):
        h=rec['rgb']
        if h in self.seen and self.seen[h]!=n:raise ValueError(f'exact RGB duplicate of frame {self.seen[h]}')
        self.seen[h]=n
        self.images[n]=im
        self.records[n]=rec
        if self.write:cv2.imwrite(str(self.thumbdir/f'{n:04d}.png'),im)
        self.alert(n,rec['issues'])
        for j in [n,n+1]:
            if j-1 not in self.images or j not in self.images:continue
            pair=compare(self.images[j-1],self.images[j],self.records[j-1],self.records[j],self.size[0]*self.size[1])
            self.pairs[j]=pair
            self.alert(j,pair['issues'])
            # One bad frame: both edges have high error, the two outside frames agree.
            for c in [j-1,j]:
                if c not in self.pairs or c+1 not in self.pairs:continue
                left,right=(self.pairs[k] for k in (c,c+1))
                low=min(left['residual'],right['residual'])
                if low>3.5 and (abs(left['delta']-right['delta'])>7 or low>7):
                    skip=align(self.images[c-1],self.images[c+1])[0]
                    if low>max(3.5,skip*1.7+1.5):self.alert(c,['single_frame_jump'])
    def save(self,key='audit'):
        data=dict(checked=ranges(self.records),alerts=self.alerts,between=self.pairs,frames=self.records)
        if self.write:save_json(self.folder/f'_{key}.json',data)
        return data
