"""Observed displacement and residual change on rendered frames using tracked features.
Nothing from this audit is used to alter the timing or generate intermediate frames.
"""
import os,sys,math,json,argparse
from pathlib import Path
import cv2
cv2.setNumThreads(1)
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[1];sys.path.insert(0,str(root/'common'))
import ct as c
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('name');a=p.parse_args()
out=root/'board/preview';assert a.name.isalnum()
def frame(f):
    name=a.source/f'f{f:04d}.png'
    return cv2.imread(str(name),cv2.IMREAD_GRAYSCALE) if name.is_file() else None
def quality(A,B):
    H,W=A.shape
    roi=np.zeros_like(A);roi[int(.28*H):int(.72*H),int(.37*W):int(.63*W)]=255
    p=cv2.goodFeaturesToTrack(A,90,.009,4,mask=roi,blockSize=3)
    if p is None or len(p)<3:return
    q,v,e=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(15,15),maxLevel=2)
    back,w,u=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(15,15),maxLevel=2)
    ok=(v.ravel()>0)&(w.ravel()>0)&(e.ravel()<12)&(np.linalg.norm((p-back)[:,0],axis=1)<.45)
    if sum(ok)<3:return
    disp=(q-p)[ok,0]*np.array([c.RES[0]/W,c.RES[1]/H])
    n=np.linalg.norm(disp,axis=1)
    return dict(tracks=int(sum(ok)),dx=round(float(np.median(disp[:,0])),2),dy=round(float(np.median(disp[:,1])),2),
                median_step_px=round(float(np.median(n)),3),upper_quartile_px=round(float(np.percentile(n,75)),3),
                median_track_error=round(float(np.median(e[ok])),3))
def track(first,last):
    rows=[];A=frame(first)
    if A is None:return
    for f in range(first+1,last+1):
        B=frame(f)
        if B is None:return
        d=quality(A,B)
        if d:rows.append(dict(f=f-1,**d))
        A=B
    step={row['f']:row['median_step_px'] for row in rows}
    good=[step.get(f,100)<6 for f in range(first,last)]
    changes=np.flatnonzero(np.diff(np.r_[False,good,False].astype(int)))
    i,j=max(zip(changes[::2],changes[1::2]),key=lambda v:v[1]-v[0],default=(0,0))
    return dict(steps=rows,hold=[int(i+first),int(j+first)],duration_s=round(float(j-i)/c.FPS,3),
                median_px=round(float(np.median([step[f] for f in range(i+first,j+first)])),3) if j>i else None)
r={}
for k,u,v in [('DIRECTORY',170,246),('RECORD',289,331),('TV',360,403),('FASHION',432,477),('ARCADE',506,548),('BOOTH',656,719),('HERO',745,824),('POSTERS',838,878),('PALM',896,952),('CUP',1260,1440)]:
    analysis=track(u,v)
    if analysis:
        r[k]=analysis;print(k,analysis['hold'],analysis['duration_s'],analysis['median_px'])
sample=frame(next(f for f in range(1,1441) if (a.source/f'f{f:04d}.png').is_file()))
height,width=sample.shape
doc=dict(method=f'KLT with forward/backward check. Centre 26% of frame width, 44% height. Median stable feature motion in equivalent 1920x1080 pixels. Longest unbroken span below 6 pixels/frame. {width}x{height} input resolution. Reduced resolution can underrepresent fine motion.',source=str(a.source),measurements=r)
(out/(a.name+'_measured_motion.json')).write_text(json.dumps(doc,indent=1),encoding='utf8')
